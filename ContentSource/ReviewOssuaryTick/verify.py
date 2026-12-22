"""Binary invariants and evaluated Blender skin samples for the two delivered actions."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import read,VIEWS
from mathutils import Vector


def binary(path):
    raw=path.read_bytes()
    magic,v,size,n=struct.unpack_from('<4sIII',raw)
    assert (magic,v,size)==(b'glTF',2,len(raw))
    d=json.loads(raw[20:20+n])
    data=raw[28+n:]
    def view(i):
        spec=d['bufferViews'][i]
        start=spec.get('byteOffset',0)
        return data[start:start+spec['byteLength']]
    def array(i):
        a=d['accessors'][i]
        assert not a.get('byteOffset',0) and 'byteStride' not in d['bufferViews'][a['bufferView']]
        return np.frombuffer(view(a['bufferView']),{5123:'<u2',5126:'<f4'}[a['componentType']])
    return d,view,array,dict(bytes=len(raw),sha256=sha256(raw).hexdigest())


def audit(a,b):
    d,v,x,r=binary(a)
    e,w,y,s=binary(b)
    for key in ('nodes','skins','scenes','meshes','materials','textures'):
        assert d[key]==e[key]
    assert d['animations']==e['animations'][:1] and len(e['animations'])==2
    assert d['accessors']==e['accessors'][:len(d['accessors'])]
    mesh,=e['meshes']
    prim,=mesh['primitives']
    attr=prim['attributes']
    j=attr['JOINTS_0']
    for i,view in enumerate(d['bufferViews']):
        assert all(e['bufferViews'][i][k]==val for k,val in view.items())
        if i!=d['accessors'][j]['bufferView']:
            assert v(i)==w(i)
    diff=x(j)!=y(j)
    assert np.all(x(attr['WEIGHTS_0'])[diff]==0) and np.all(y(j)[diff]==0)
    png={}
    assert len(d['images'])==len(e['images'])==3
    for im,im2 in zip(d['images'],e['images']):
        assert im2==dict(im,name=im['name'].replace('T_S06_','T_Tick17_'))
        data=v(im['bufferView'])
        assert struct.unpack_from('>II',data,16)==(2048,2048)
        png[im2['name']]=sha256(data).hexdigest()
    cost=dict(triangles=e['accessors'][prim['indices']]['count']//3,
              split_vertices=e['accessors'][attr['POSITION']]['count'],bones=len(e['skins'][0]['joints']),
              materials=len(e['materials']),embedded_png_2048=png,extra_bytes=s['bytes']-r['bytes'])
    assert (cost['triangles'],cost['split_vertices'],cost['bones'],cost['materials'])==(38888,25265,29,1)
    assert cost['extra_bytes']<=128*1024
    animation=e['animations'][1]
    for ch in animation['channels']:
        t=ch['target']
        assert t['node']>=2 and (t['path']=='rotation' or t==dict(node=2,path='translation'))
        sampler=animation['samplers'][ch['sampler']]
        assert sampler['interpolation']=='LINEAR'
        assert np.array_equal(y(sampler['input']),(np.arange(40)/60).astype('<f4'))
        out=y(sampler['output']).reshape(40,-1)
        assert np.isfinite(out).all()
        if t['path']=='rotation':
            assert np.max(abs(np.linalg.norm(out,axis=1)-1))<1e-6
            assert np.min((out[1:]*out[:-1]).sum(axis=1))>0
    return dict(reference=r,candidate=s,budget=cost,cleared_inert_joint_indices=int(diff.sum()),
                walk_identical=True,mesh_skin_and_active_weights_identical=True,
                windup=dict(name=animation['name'],channels=len(animation['channels']),samples=40,
                            seconds=.65,fps=60,scale_channels=0,root_channels=0))


def positions(skin):
    coords=np.empty(3*len(skin.data.vertices),np.float32)
    skin.data.vertices.foreach_get('co',coords)
    m=np.array(skin.matrix_world)
    return coords.reshape(-1,3)@m[:3,:3].T+m[:3,3]


def areas(coords,tri):
    f=coords[tri]
    return np.linalg.norm(np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]),axis=1)/2


def projected(coords):
    result={}
    for key in ('profile','niche','distance'):
        eye,target,lens=VIEWS[key]
        rotation=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_matrix()
        xyz=(coords-np.array(eye))@np.array(rotation)
        assert np.all(xyz[:,2]<0)
        uv=(1280*lens/36)*xyz[:,:2]/-xyz[:,2:]
        top=360-uv[:,1].max()
        bottom=360-uv[:,1].min()
        result[key]=dict(top_px=round(float(top),3),height_px=round(float(bottom-top),3))
    return result


def sample(path,revision,rows):
    sc,arm,skin=read(path,revision)
    legs=[side+str(i) for side in 'LR' for i in range(1,5)]
    names=np.array([skin.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in skin.data.vertices])
    mixed=np.array([sum(g.weight>0 for g in v.groups)>1 for v in skin.data.vertices])
    faces=np.array([p.vertices[:] for p in skin.data.polygons])
    flex=faces[mixed[faces].any(axis=1)]
    assert len(faces)==38888 and len(flex)>0
    limbs=[]
    for name in legs:
        idx=np.flatnonzero(np.char.startswith(names,name+'_'))
        remap=np.full(len(names),-1)
        remap[idx]=np.arange(len(idx))
        f=remap[faces]
        limbs.append((idx,f[np.all(f>=0,axis=1)].tolist()))
    slides=[]
    bounds=[]
    ratios=[]
    shield=[]
    gaps=[]
    crossings=[]
    roots=[]
    for h in range(79):
        sc.frame_set(h//2,subframe=(h%2)/2)
        deps=bpy.context.evaluated_depsgraph_get()
        x=positions(skin.evaluated_get(deps))
        rig=arm.evaluated_get(deps)
        assert np.isfinite(x).all()
        if h==0:
            start=x.copy()
            tips=[np.flatnonzero((names==leg+'_Hook')&(x[:,2]<.0001)) for leg in legs]
            assert all(len(tip)>0 for tip in tips)
            # Track the most forward vertex on each mandible throughout.
            fangs=[int(np.where(names=='Fang'+k,x[:,1],np.inf).argmin()) for k in 'LR']
            assert all(names[i]=='Fang'+k for i,k in zip(fangs,'LR'))
            area0=areas(x,flex)
        if h==66:
            frame33=projected(x)
        delta=[np.linalg.norm(x[tip]-start[tip],axis=1).max()*1000 for tip in tips]
        slides.append(delta)
        ratios.append(areas(x,flex)/area0)
        shield.append(np.array(rig.matrix_world@rig.pose.bones['Shield'].head))
        roots.append(np.array(rig.matrix_world@rig.pose.bones['Root'].matrix))
        gaps.append(np.linalg.norm(x[fangs[0]]-x[fangs[1]])*1000)
        bounds.append([x.min(0),x.max(0)])
        trees=[BVHTree.FromPolygons(x[idx].tolist(),tri,all_triangles=True) for idx,tri in limbs]
        for i,tree in enumerate(trees):
            for j,other in enumerate(trees[:i]):
                pairs=tree.overlap(other)
                if pairs:
                    crossings.append([h,legs[i],legs[j],len(pairs)])
        rows.append(['B' if revision else 'A',h]+[round(float(t),7) for t in
                     (h/120,x[:,2].min()*1000,x[:,2].max()*1000,*((shield[-1]-shield[0])*1000),gaps[-1],*delta)])
    bounds=np.array(bounds)*1000
    change=(np.array(shield)-shield[0])*1000
    return start,dict(projected_at_550ms_1280x720=frame33,pose_samples=79,hz=120,hook_tip_vertex_count=[len(v) for v in tips],
        maximum_tip_shift_mm=float(np.max(slides)),floor_min_mm=float(bounds[:,0,2].min()),
        max_root_matrix_change=float(np.abs(np.array(roots)-roots[0]).max()),
        centred_margin_mm=dict(side=float(550-np.max(abs(bounds[:,:,0]))),top=float(1100-bounds[:,1,2].max())),
        maximum_drop_shield_mm=float(-change[:,2].min()),maximum_retraction_shield_mm=float(change[:,1].max()),
        apex_mm_at_0_550_650ms=bounds[[0,66,78],1,2].tolist(),jaw_span_mm_at_0_550_650ms=[float(gaps[k]) for k in (0,66,78)],
        mixed_weight_vertices=int(mixed.sum()),sampled_faces_touching_mixed_vertex=len(flex),
        relative_area_min_max=[float(np.min(ratios)),float(np.max(ratios))],
        between_distinct_legs_overlap_samples=crossings)


def verify(a,b,out):
    report=audit(a,b)
    report['blender']=bpy.app.version_string
    rows=[['clip','sample','seconds','floor_min_mm','apex_mm','shield_dx_mm','shield_dy_mm',
           'shield_dz_mm','jaw_span_mm']+[side+str(i)+'_tip_shift_mm' for side in 'LR' for i in range(1,5)]]
    first,report['A']=sample(a,False,rows)
    second,report['B']=sample(b,True,rows)
    report['initial_pose_max_delta_mm']=float(np.max(np.linalg.norm(first-second,axis=1))*1000)
    out.mkdir(parents=True,exist_ok=True)
    with (out/'contacts.csv').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
    (out/'checks.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(report['B'])
    z=report['B']
    assert report['initial_pose_max_delta_mm']<.01
    assert z['maximum_tip_shift_mm']<.5 and z['floor_min_mm']>-.2
    assert z['maximum_drop_shield_mm']>60 and z['max_root_matrix_change']<1e-6
    assert not z['between_distinct_legs_overlap_samples'] and z['relative_area_min_max'][0]>.4


if __name__=='__main__':
    verify(*(Path(p) for p in sys.argv[sys.argv.index('--')+1:]))
