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
from render import VIEWS,read


def measure(obj,colors):
    mesh=obj.data
    pts=[obj.matrix_world@v.co for v in mesh.vertices]
    groups=[m.name.split("M_")[-1] for m in mesh.materials]
    names=[groups[p.material_index] for p in mesh.polygons]
    tris=[tuple(f.vertices) for f in mesh.polygons]
    tree=BVHTree.FromPolygons(pts,tris,all_triangles=True)
    def group_tree(name):
        tri=[t for i,t in enumerate(tris) if names[i]==name]
        return BVHTree.FromPolygons(pts,tri,all_triangles=True)
    wood=group_tree('OakPolished')
    gaps={}
    for name,mat,x,y in [('inkwell','Ceramic',.24,-.04),('seal','Bronze',.42,.06),('wax','Wax',.43,-.07)]:
        # Measure the seating plane at the centre of each separate object.
        top=wood.ray_cast((x,y,1.066),(0,0,-1))[0].z
        base=min(pts[v].z for i,t in enumerate(tris) if names[i]==mat for v in t
                 if abs(pts[v].x-x)<.055 and abs(pts[v].y-y)<.035 and pts[v].z>1.04)
        gaps[name]=round((base-top)*1000,4)
    # Continuous vertical reads at the side panels, away from fittings.
    bands=[]
    for x in (-.74,.74):
        hits=[wood.ray_cast((x,-1,z),(0,1,0))[0] for z in np.linspace(.204,.864,331)]
        d=[round(-p.y*1000,2) for p in hits if p]
        bands.append(dict(x_cm=round(x*100),samples=len(d),depth_mm=round(max(d)-min(d),2),
                          inner_mm=min(d),outer_mm=max(d)))
    # Inspect actual base colour at 9504 points on the blank plaque.
    from mathutils.geometry import barycentric_transform
    tex=mesh.uv_layers.active.data
    vals=[]
    for z in np.linspace(.576,.664,66):
        for x in np.linspace(-.141,.141,144):
            hit,_,idx,_=tree.ray_cast((x,-1,z),(0,1,0))
            assert names[idx]=='Bronze'
            coords=[Vector((*tex[i].uv,0.)) for i in mesh.polygons[idx].loop_indices]
            uv=barycentric_transform(hit,*[pts[v] for v in tris[idx]],*coords)
            vals.append(colors[int((1-uv.y)%1*512)%512,int(uv.x%1*512)%512])
    red,green,blue=np.array(vals,dtype=int).T
    cold=int((green>red).sum())
    return dict(center_gap_mm=gaps,side_panel_depth=bands,
                plaque_samples=len(vals),plaque_green_gt_red=cold,
                plaque_green_gt_red_pct=round(100*cold/len(vals),3),
                quill_ceramic_intersections=len(group_tree('Feather').overlap(group_tree('Ceramic'))))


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


def verify(path,revision):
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
    assert all(t['sampler']==0 for t in doc['textures']) and len(doc['samplers'])==1
    for item in doc['images']:
        img=buf(item['bufferView'])
        with Image.open(BytesIO(img)) as im:
            im.load()
            if item['name'].endswith('T_Bronze_BC'):
                colors=np.asarray(im).copy()
            assert im.size==(512,512) and im.format=='JPEG' and im.mode=='RGB'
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
            assert doc['images'][source]['name']==mat['name'].replace('M_','T_')+'_'+key
        attr={k:data(i) for k,i in group['attributes'].items()}
        pos=attr['POSITION']
        points.append(pos)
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
            open_edges=int((uses==1).sum()),edges_over_two=int((uses>2).sum()))
    xyz=np.vstack(points)[:,[0,2,1]]*[1,-1,1]
    obj=read(path)
    pts=np.array([obj.matrix_world@v.co for v in obj.data.vertices])
    faces=sum(g['triangles'] for g in groups.values())
    assert len(obj.data.polygons)==faces and len(pts)==len(xyz)
    assert set(groups)=={slot.name for slot in obj.data.materials}
    assert np.array_equal(np.unique(xyz,axis=0),np.unique(pts,axis=0))
    assert all(abs(v)<1.e-6 for v in obj.location)
    stats=measure(obj,colors)
    if revision:
        assert all(g['open_edges']==g['edges_over_two']==g['flat_uv_triangles']==0
                   for g in groups.values())
        assert all(abs(x)<.01 for x in stats['center_gap_mm'].values())
        assert stats['quill_ceramic_intersections']==0
        assert len(raw)<=3*1024**2 and faces<=18000 and len(groups)<=6 and len(pictures)<=18
        assert np.all(abs(pts[:,:2])<=[1.205,.409]) and pts[:,2].min()==0 and pts[:,2].max()<=1.344
    return dict(sha256=sha256(raw).hexdigest(),bytes=len(raw),node=doc['nodes'][0]['name'],
        size_cm=np.round(np.ptp(pts,axis=0)*100,4).tolist(),
        min_cm=np.round(pts.min(axis=0)*100,4).tolist(),max_cm=np.round(pts.max(axis=0)*100,4).tolist(),
        vertices=len(pts),triangles=faces,primitives=groups,images_jpeg_512=pictures,
        sampler=doc['samplers'][0],positions_equal_on_import=True,
        bvh=stats,projection_1280x720=projection(pts))


if __name__=='__main__':
    a,b,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    report=dict(blender=bpy.app.version_string,before=verify(a,False),after=verify(b,True))
    for key in ('min_cm','max_cm'):
        assert np.allclose(report['before'][key],report['after'][key],atol=.001,rtol=0)
    out.write_text(json.dumps(report,indent=2)+'\n')
