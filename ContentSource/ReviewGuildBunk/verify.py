"""Check the GLB streams and measure the reimported geometry with Blender, off engine."""
from hashlib import sha256
from io import BytesIO
from itertools import combinations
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
from render import VIEWS,PLACEMENTS,read,setup


def contacts(obj):
    mesh=obj.data
    pts=[obj.matrix_world@v.co for v in mesh.vertices]
    names=[slot.name.split("M_")[-1] for slot in mesh.materials]
    faces={n:[] for n in names}
    for face in mesh.polygons:
        faces[names[face.material_index]].append(tuple(face.vertices))
    bvh={n:BVHTree.FromPolygons(pts,fs,all_triangles=True) for n,fs in faces.items()}
    pairs={k+'/'+v:len(bvh[k].overlap(bvh[v])) for k,v in combinations(sorted(names),2)}
    textile_self={}
    for n in ('Wool','StrawTicking','Linen'):
        # Ignore adjacent triangles including the UV seams duplicated on export.
        vf=[{tuple(pts[i]) for i in f} for f in faces[n]]
        textile_self[n]=sum(1 for a,b in bvh[n].overlap(bvh[n])
                            if a<b and vf[a].isdisjoint(vf[b]))
    gaps={}
    for n in ('Wool','Linen'):
        over=[p for j in {j for f in faces[n] for j in f} if abs((p:=pts[j]).y)<.27]
        gaps[n]=[]
        for i in range(2 if max(v.z for v in pts)>1 else 1):
            dist=[bvh['StrawTicking'].find_nearest(p)[3]*1000
                  for p in over if (p.z>1)==bool(i)]
            gaps[n].append(round(min(dist),3))
    # Three plumb lines through the lower berth, between its bedding and the next deck.
    clearance=[]
    if max(p.z for p in pts)>1:
        all_faces=[face for group in faces.values() for face in group]
        tree=BVHTree.FromPolygons(pts,all_faces,all_triangles=True)
        for x in (-.60,0.,.70):
            down,up=[tree.ray_cast((x,0,1.),(0,0,direction))[0] for direction in (-1,1)]
            assert down and up and down.z<1<up.z
            clearance.append(dict(x_cm=round(x*100),y_cm=0,bed_z_cm=round(down.z*100,2),
                                  underside_z_cm=round(up.z*100,2),
                                  clear_cm=round((up.z-down.z)*100,2)))
    return dict(non_adjacent_pairs=textile_self,triangle_pairs=pairs,closest_sample_mm=gaps,
                lower_berth_samples=clearance)


def projected_height(points):
    # Bounds of the two projected meshes before occlusion, not a coverage mask.
    study,=[s for s in json.loads(PLACEMENTS.read_text())['studies']
            if s['id']=='env_study_dormitory']
    locations=[p for p in study['placements'] if p['asset_id']=='env_asset_dorm_bunk']
    assert len(locations)==2 and all(p['yaw_deg']==90 for p in locations)
    xyz=points[:,[1,0,2]]*[-1,1,1]
    report={}
    for view,(eye,target,lens) in VIEWS.items():
        delta=Vector(target)-Vector(eye)
        to_camera=np.array(delta.to_track_quat('-Z','Y').to_matrix())
        bounds=[]
        for p in locations:
            world=xyz+np.array(p['position_cm'])*.01
            x,y,z=((world-eye)@to_camera).T
            if min(-z)<=0:
                bounds.append(None)
                continue
            x,y=(640-1280*lens*x/(36*z),360+1280*lens*y/(36*z))
            bounds.append(dict(x_cm=p['position_cm'][0],y_min_px=round(float(y.min()),1),
                y_max_px=round(float(y.max()),1),height_px=round(float(np.ptp(y)),1),
                entirely_in_frame=bool(x.min()>=0 and x.max()<=1280 and y.min()>=0 and y.max()<=720)))
        report[view]=dict(eye=eye,target=target,lens_mm=lens,
                          target_distance_m=round(delta.length,3),unclipped_bounds=bounds)
    return report


def set_contacts(path):
    # Intersections in the lighting rig only, with modifiers applied to the trim.
    sc=setup(path,False)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    beds=[]
    blocks=[]
    for o in sc.objects:
        if o.type!='MESH':
            continue
        if len(o.data.materials)>1:
            beds.append(o)
        elif o.location.z>0:
            blocks.append(o)
    assert len(beds)==2 and blocks
    result=[]
    for bed in sorted(beds,key=lambda x:x.location.x):
        def world_bvh(o):
            ob=o.evaluated_get(deps)
            data=ob.data
            data.calc_loop_triangles()
            return BVHTree.FromPolygons([ob.matrix_world @ v.co for v in data.vertices],
                [tuple(f.vertices) for f in data.loop_triangles],all_triangles=True)
        tree=world_bvh(bed)
        hits=[len(tree.overlap(world_bvh(o))) for o in blocks]
        result.append(dict(x_cm=round(bed.location.x*100),rig_pieces_above_floor=len(blocks),
                           intersected_pieces=sum(bool(i) for i in hits),triangle_pairs=sum(hits)))
    return result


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
    stats=contacts(obj)
    rig=set_contacts(path)
    if revision:
        assert not any(x['intersected_pieces'] for x in rig)
        assert not any(stats['non_adjacent_pairs'].values())
        assert all(g['open_edges']==g['edges_over_two']==g['flat_uv_triangles']==0
                   for g in groups.values())
        assert len(raw)<=4*1024**2 and faces<=25000 and len(groups)<=5 and len(pictures)<=15
        assert np.all(abs(pts[:,:2])<=[1,.45]) and pts[:,2].min()==0 and pts[:,2].max()<=1.90001
        assert not any(n for k,n in stats['triangle_pairs'].items() if k!='IronForged/OakWorn')
        assert all(0<d<3 for ds in stats['closest_sample_mm'].values() for d in ds)
    return dict(sha256=sha256(raw).hexdigest(),bytes=len(raw),node=doc['nodes'][0]['name'],
        size_cm=np.round(np.ptp(pts,axis=0)*100,4).tolist(),
        min_cm=np.round(pts.min(axis=0)*100,4).tolist(),max_cm=np.round(pts.max(axis=0)*100,4).tolist(),
        vertices=len(pts),triangles=faces,primitives=groups,images_jpeg_512=pictures,
        sampler=doc['samplers'][0],positions_equal_on_import=True,
        bvh=stats,lighting_rig=rig,projection_1280x720=projected_height(pts))


if __name__=='__main__':
    a,b,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    report=dict(blender=bpy.app.version_string,before=verify(a,False),after=verify(b,True))
    out.write_text(json.dumps(report,indent=2)+'\n')
