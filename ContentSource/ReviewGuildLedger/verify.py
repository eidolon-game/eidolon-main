"""Check the GLB streams and measure the reimported geometry with Blender, off engine."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import sys

import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
from PIL import Image

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import VIEWS,pair,COUNTER_SHA


def measure(book,desk,colors):
    mesh=desk.data
    pts=[desk.matrix_world@v.co for v in mesh.vertices]
    tree=BVHTree.FromPolygons(pts,[tuple(f.vertices) for f in mesh.polygons],all_triangles=True)
    # Base at local Z=0. Interior of the lower board only, not the rounded corners.
    gaps=[]
    seams={-170:[],20:[]}
    for x in np.linspace(-.236,.236,49):
        for y in np.linspace(-.159,.159,33):
            board=book.matrix_world@Vector((x,y,0))
            hit=tree.ray_cast(board+Vector((0,0,.035)),(0,0,-1))[0]
            assert hit
            gaps.append(round(1000*(board.z-hit.z),4))
            if gaps[-1]>=.01:
                key=min(seams,key=lambda k:abs(board.y*1000-k))
                seams[key].append(round(board.y*1000,2))
    seam_report={str(k):dict(samples=len(v),y_mm=[min(v),max(v)]) for k,v in seams.items()}
    assert all(abs(y-k)<10 for k,v in seams.items() for y in v)
    bookpts=[book.matrix_world@v.co for v in book.data.vertices]
    body=BVHTree.FromPolygons(bookpts,[tuple(f.vertices) for f in book.data.polygons],all_triangles=True)
    high=[(a,b) for a,b in body.overlap(tree)
          if max(pts[k].z for k in mesh.polygons[b].vertices)>1.0501]
    # Base-colour atlas only. Exclude the margin, lining, cut edges and ribbon.
    pct={}
    for name,lo,hi in [('head',143,231),('body',250,900)]:
        area=np.hstack([colors[lo:hi,offset+120:offset+904] for offset in (0,1024)])
        pct[name]=round(100*float((area[:,:,1]<105).mean()),3)
    return dict(board_samples=len(gaps),minimum_gap_mm=min(gaps),
                seams_by_nominal_y_mm=seam_report,hits_below_counter=sum(d>55 for d in gaps),
                near_contact_0_01mm=sum(abs(x)<.01 for x in gaps),
                overlaps_with_desk_faces_above_1050_1mm=len(high),
                page_pct_green_below_105=pct)


def projection(pts):
    out={}
    for key,(eye,target,lens) in VIEWS.items():
        delta=Vector(target)-Vector(eye)
        x,y,z=((pts-eye)@np.array(delta.to_track_quat('-Z','Y').to_matrix())).T
        assert np.max(z)<0
        x,y=640-1280*lens*x/(36*z),360+1280*lens*y/(36*z)
        out[key]=dict(eye_m=eye,target_m=target,lens_mm=lens,distance_m=round(delta.length,3),
                      bounds_px=np.round([x.min(),y.min(),x.max(),y.max()],1).tolist())
    return out


def verify(path,desk,revision):
    raw=path.read_bytes()
    magic,version,count,n,tag=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,count,tag)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+n])
    binary=raw[28+n:]
    assert len(doc['nodes'])==len(doc['meshes'])==len(doc['buffers'])==1
    assert not any(key in doc for key in ('animations','skins','cameras','extensionsRequired'))
    assert set(doc['nodes'][0])=={'mesh','name'} and doc['nodes'][0]['mesh']==0

    def buf(i):
        v=doc['bufferViews'][i]
        assert v['buffer']==0 and 'byteStride' not in v
        start=v.get('byteOffset',0)
        return binary[start:start+v['byteLength']]

    def data(i):
        a=doc['accessors'][i]
        fmt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
        arity=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]
        arr=np.frombuffer(buf(a['bufferView']),fmt,a['count']*arity,a.get('byteOffset',0))
        assert np.isfinite(arr).all()
        return arr.reshape(a['count'],arity).astype(float if fmt=='<f4' else int)

    pictures={}
    assert len(doc['textures'])==3 and len(doc['materials'])==1
    for item in doc['images']:
        img=buf(item['bufferView'])
        with Image.open(BytesIO(img)) as im:
            im.load()
            if item['name'].endswith('_BC'):
                colors=np.asarray(im).copy()
            assert im.size==(2048,2048) and im.format==('JPEG' if revision else 'PNG') and im.mode=='RGB'
        pictures[item['name']]=sha256(img).hexdigest()
    assert len(pictures)==len(doc['images'])==3*len(doc['materials'])
    points=[]
    groups={}
    for group in doc['meshes'][0]['primitives']:
        assert group.get('mode',4)==4
        mat=doc['materials'][group['material']]
        pbr=mat['pbrMetallicRoughness']
        assert mat['occlusionTexture']['index']==pbr['metallicRoughnessTexture']['index']
        assert mat.get('alphaMode','OPAQUE')=='OPAQUE'
        for slot,key in [(pbr['baseColorTexture'],'BC'),(mat['normalTexture'],'N'),
                         (mat['occlusionTexture'],'ORM')]:
            source=doc['textures'][slot['index']]['source']
            assert doc['images'][source]['name'].endswith('_'+key)
        attr={k:data(i) for k,i in group['attributes'].items()}
        pos=attr['POSITION']
        points.append(pos)
        assert np.all((attr['TEXCOORD_0']>=0)&(attr['TEXCOORD_0']<=1))
        for key in ('NORMAL','TANGENT'):
            assert np.max(abs(np.linalg.norm(attr[key][:,:3],axis=1)-1))<.001
        triangles=data(group['indices']).reshape(-1,3)
        assert triangles.max()<len(pos)
        a,b,c=pos[triangles].transpose(1,0,2)
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
        assert min(area)>1e-12
        u,v,w=attr['TEXCOORD_0'][triangles].transpose(1,0,2)
        du,dv=v-u,w-u
        flat=int((abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])<1e-12).sum())
        # Weld coincident positions within this primitive only, to ignore splits for UVs and normals.
        _,index=np.unique(pos,axis=0,return_inverse=True)
        ff=index.reshape(-1)[triangles]
        edges=np.vstack([ff[:,[i,(i+1)%3]] for i in range(3)])
        _,uses=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        groups[mat['name']]=dict(vertices=len(pos),triangles=len(triangles),
            double_sided=mat.get('doubleSided',False),flat_uv_triangles=flat,
            min_area_m2=float(min(area)),open_edges=int((uses==1).sum()),edges_over_two=int((uses>2).sum()))
    xyz=np.vstack(points)[:,[0,2,1]]*[1,-1,1]
    obj,counter=pair(path,desk)
    pts=np.array([v.co for v in obj.data.vertices])
    faces=sum(g['triangles'] for g in groups.values())
    assert len(groups)==len(doc['meshes'][0]['primitives'])==1
    assert len(obj.data.polygons)==faces and len(pts)==len(xyz)
    assert set(groups)=={slot.name for slot in obj.data.materials}
    assert np.array_equal(np.unique(xyz,axis=0),np.unique(pts,axis=0))
    stats=measure(obj,counter,colors)
    if revision:
        assert all(g['open_edges']==g['edges_over_two']==g['flat_uv_triangles']==0
                   for g in groups.values())
        assert stats['minimum_gap_mm']>=-.01 and stats['near_contact_0_01mm']>0
        assert stats['overlaps_with_desk_faces_above_1050_1mm']==0
        assert len(raw)<=4*1024**2 and faces<=12000
        assert np.all(abs(pts[:,:2])<=[.2491,.194]) and pts[:,2].min()==0 and pts[:,2].max()<.054
    world=np.array([obj.matrix_world@v.co for v in obj.data.vertices])
    return dict(sha256=sha256(raw).hexdigest(),bytes=len(raw),node=doc['nodes'][0]['name'],
        size_cm=np.round(np.ptp(pts,axis=0)*100,4).tolist(),
        min_cm=np.round(pts.min(axis=0)*100,4).tolist(),max_cm=np.round(pts.max(axis=0)*100,4).tolist(),
        vertices=len(pts),triangles=faces,primitives=groups,images_2048=pictures,
        format='JPEG' if revision else 'PNG',positions_equal_on_import=True,
        measurements=stats,projection_1280x720=projection(world))


if __name__=='__main__':
    a,b,desk,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    before=verify(a,desk,False)
    after=verify(b,desk,True)
    ref=Path(__file__).resolve().parents[2]/'Studio/Tools/recovery/guild-ledger/proof/binary.json'
    old=json.loads(ref.read_text())['SM_Guild_Ledger_S05']
    textures={k:v['sha256'] for k,v in old['textures'].items()}
    assert all(before['images_2048']['T_S05_'+k]==v for k,v in textures.items())
    assert old['triangles']==before['triangles']
    assert np.allclose(np.array(old['size_m'])*100,before['size_cm'],atol=.0001)
    for key in ('min_cm','max_cm'):
        assert before[key][:2]==after[key][:2]
    report=dict(blender=bpy.app.version_string,counter_sha256=COUNTER_SHA,
                pose_m=[-.33,-.06,1.05],z_deg=7,
                historical=dict(sha256=old['sha256'],vertices=old['vertices_split'],
                                byte_match=old['sha256']==before['sha256'],
                                texture_match=True,triangles_match=True,size_match=True),
                before=before,after=after)
    out.write_text(json.dumps(report,indent=2)+'\n')
