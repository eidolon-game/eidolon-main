"""Independent GLB inspection, evaluated skin samples and contact checks in Blender."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import read,VIEWS


def costs(path,revision):
    raw=path.read_bytes()
    mag,ver,length,n=struct.unpack_from('<4sIII',raw)
    assert (mag,ver,length)==(b'glTF',2,len(raw))
    d=json.loads(raw[20:20+n])
    buf=raw[28+n:]
    def view(i):
        spec=d['bufferViews'][i]
        start=spec.get('byteOffset',0)
        return buf[start:start+spec['byteLength']]
    def floats(i):
        a=d['accessors'][i]
        assert a['componentType']==5126 and not a.get('byteOffset',0)
        return np.frombuffer(view(a['bufferView']),'<f4')
    png=sorted(sha256(view(im['bufferView'])).hexdigest() for im in d['images'])
    def resolve(node):
        if isinstance(node,dict):
            if 'index' in node:
                texture=d['textures'][node['index']]
                im=d['images'][texture['source']]
                item=dict(node,index=sha256(view(im['bufferView'])).hexdigest())
                item['sampler']=d['samplers'][texture['sampler']] if 'sampler' in texture else None
                return item
            return {key:resolve(v) for key,v in node.items()}
        return node
    materials_by_name={m['name']:resolve(m) for m in d['materials']}
    shared=sha256(json.dumps(materials_by_name,sort_keys=True).encode()).hexdigest()
    prim=[p for m in d['meshes'] for p in m['primitives']]
    for p in prim:
        if 'normalTexture' in d['materials'][p['material']]:
            assert {'TANGENT','NORMAL','TEXCOORD_0'}<=p['attributes'].keys()
    tracks=[]
    if revision:
        skin,=d['skins']
        anim,=d['animations']
        assert len(skin['joints'])==15 and anim['name']=='Ram19_TwoScrapes_115'
        for ch in anim['channels']:
            sm=anim['samplers'][ch['sampler']]
            target=ch['target']
            name=d['nodes'][target['node']]['name']
            assert name!='Root' and sm['interpolation']=='LINEAR'
            times=floats(sm['input'])
            assert np.max(np.abs(times-np.arange(70)/60))<1e-6
            data=floats(sm['output'])
            assert np.isfinite(data).all()
            if target['path']=='rotation':
                q=data.reshape(70,4)
                assert np.max(np.abs(np.linalg.norm(q,axis=1)-1))<1e-5
                assert np.min(np.sum(q[:-1]*q[1:],axis=1))>.98
            else:
                assert target['path']=='translation' and name=='Barrel'
            tracks.append(name+'.'+target['path'])
        assert len(set(tracks))==len(tracks)==15
    else:
        assert not d.get('animations') and not d.get('skins')
    return dict(bytes=len(raw),sha256=sha256(raw).hexdigest(),meshes=len(d['meshes']),primitives=len(prim),
                triangles=sum(d['accessors'][p['indices']]['count']//3 for p in prim),
                vertices=sum(d['accessors'][p['attributes']['POSITION']]['count'] for p in prim),
                material_slots=[m['name'] for m in d['materials']],materials_sha256=shared,
                image_sha256=png,tracks=tracks)


def xyz(o):
    data=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',data)
    m=np.array(o.matrix_world)
    return data.reshape(-1,3)@m[:3,:3].T+m[:3,3]


def tree(x,faces):
    return BVHTree.FromPolygons(x.tolist(),faces.tolist(),all_triangles=True)


FEET=('Fore_L','Fore_R','Hind_L','Hind_R')


def source(path):
    _,_,objects=read(path,False)
    points={o.name:xyz(o) for o in objects}
    toes={k:float(1000*v[:,2].min()) for k,v in points.items() if k.startswith('Cloven hoof')}
    assert len(toes)==8
    return np.vstack([v for k,v in points.items() if k not in toes and not k.startswith("Knee strain")]),toes


def projection(point):
    eye,target,lens=VIEWS['lane']
    rot=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_matrix()
    cam=(point-np.array(eye))@np.array(rot)
    return 360-float(cam[1]/-cam[2]*1280*lens/36)


def inspect(path,original,rows):
    sc,arm,(skin,)=read(path,True)
    assert len(arm.pose.bones)==15
    assert all(len(v.groups)==1 and v.groups[0].weight==1 for v in skin.data.vertices)
    names=np.array([skin.vertex_groups[v.groups[0].group].name for v in skin.data.vertices])
    tri=np.array([f.vertices[:] for f in skin.data.polygons])
    assert np.all(names[tri]==names[tri[:,0],None])
    labels=names[tri[:,0]]
    ids={g:np.flatnonzero(names==g) for g in sorted(set(names))}
    assert len(ids)==14
    local={}
    for g,idx in ids.items():
        remap=np.full(len(names),-1)
        remap[idx]=np.arange(len(idx))
        local[g]=remap[tri[labels==g]]
    poses=[]
    still=[]
    scratches=[]
    contacts={}
    strikes=[]
    projections=[]
    feet=[ids['Hoof_'+g] for g in FEET]
    for h in range(139):
        sc.frame_set(h//2,subframe=(h%2)*.5)
        dep=bpy.context.evaluated_depsgraph_get()
        x=xyz(skin.evaluated_get(dep))
        assert np.isfinite(x).all()
        assert arm.pose.bones['Root'].matrix.translation.length<1e-6
        if h==0:
            x0=x.copy()
            kd=KDTree(len(x))
            for i,v in enumerate(x):
                kd.insert(v,i)
            kd.balance()
            retained=max(kd.find(v)[2] for v in original)*1000
            nose=ids['Head'][np.argmin(x[ids['Head'],1])]
            toe=[i[np.argmin(x[i,2])] for i in feet]
            sole=[i[x[i,2]<1e-5] for i in feet]
        # Compare the actual deformed vertices, including the sole during the rake.
        support=[j for j in range(4) if j!=(0 if h<72 else 1)]
        shift=max(np.linalg.norm(x[feet[j]]-x0[feet[j]],axis=1).max() for j in support)
        still.append(shift*1000)
        rake=0 if 42<=h<=66 else (1 if 112<=h<=134 else None)
        if rake is not None:
            scratches.append(np.max(np.abs(x[sole[rake],2]))*1000)
        data=[x[i,2].min() for i in feet]+[float(np.mean(x[i,1]-x0[i,1])) for i in feet[:2]]
        data.extend([x[nose,2],x[:,2].min(),shift,np.abs(x[:,0]).max(),x[:,2].max()])
        poses.append(np.array(data)*1000.)
        rows.append([h,round(h/120,8)]+[round(float(v),5) for v in poses[-1]])
        projections.append([projection(x[j]) for j in [*toe[:2],nose]])
        if h%2:
            continue
        bvh={g:tree(x[idx],local[g]) for g,idx in ids.items()}
        adjacent=[('Barrel','Head')]
        for g in FEET:
            u,l,f=['Upper_'+g,'Shank_'+g,'Hoof_'+g]
            adjacent.extend([('Barrel',u),(u,l),(l,f)])
            for part in ('Head','Barrel'):
                if bvh[part].overlap(bvh[f]):
                    strikes.append([h,f,part])
            for other in FEET:
                if g<other and bvh[f].overlap(bvh['Hoof_'+other]):
                    strikes.append([h,f,other])
        for a,b in adjacent:
            key=a+'--'+b
            contacts[key]=contacts.get(key,0)+int(bool(bvh[a].overlap(bvh[b])))
    x=np.asarray(poses)
    pix=np.asarray(projections)
    strokes=[]
    for j,(a,b,c,d) in enumerate([(0,42,66,72),(72,112,134,138)]):
        high=int(np.argmax(x[a:d+1,j]))+a
        strokes.append(dict(hoof=FEET[j],peak_seconds=round(high/120,6),clearance_mm=float(x[high,j]),
            rake_frames=[b//2,c//2],rake_mm=float(x[c,4+j]-x[b,4+j]),
            minimum_step_mm=float(np.diff(x[b:c+1,4+j]).min()),
            toe_lift_projected_px=float(pix[0,j]-pix[high,j])))
    return dict(clip_seconds=1.15,keys_per_channel=70,poses=len(poses),sampling_hz=120,
        vertices_except_hooves_and_fibres_max_nearest_mm=retained,strokes=strokes,
        max_inactive_hoof_drift_mm=float(max(still)),max_sole_offset_during_rake_mm=float(max(scratches)),
        floor_min_mm=float(x[:,7].min()),peak_half_width_mm=float(x[:,9].max()),height_mm=float(x[:,10].max()),
        minimum_planted_vertices_per_hoof=min(map(len,sole)),
        wedge_tip_z_mm_frames_0_11_36_46_69=x[[0,22,72,92,138],6].tolist(),
        wedge_tip_drop_from_rest_mm=float(x[0,6]-x[-1,6]),
        wedge_tip_drop_projected_px=float(pix[-1,2]-pix[0,2]),
        joint_overlap_out_of_70=contacts,hoof_clashes_at_keys=strikes)


def check(a,b,out):
    ref=costs(a,False)
    new=costs(b,True)
    assert ref['sha256']=='e16c48dacbdb8269de3afd28d0ae8fb5fb76ea6ef29e6cc965222dc010a7b946'
    for key in ('image_sha256','materials_sha256','material_slots'):
        assert ref[key]==new[key],key
    assert new['triangles']-ref['triangles']<=4000 and new['bytes']-ref['bytes']<=4*1024**2
    original,source_toes=source(a)
    rows=[['sample','seconds','fore_L_z_mm','fore_R_z_mm','hind_L_z_mm','hind_R_z_mm',
           'fore_L_dy_mm','fore_R_dy_mm','wedge_z_mm','floor_min_mm','planted_shift_mm',
           'half_width_mm','top_mm']]
    result=inspect(b,original,rows)
    report=dict(blender=bpy.app.version_string,reference=ref,candidate=new,
                source_toe_minima_mm=source_toes,readback=result)
    out.mkdir(parents=True,exist_ok=True)
    (out/'checks.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    with (out/'samples.csv').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
    print(result)
    assert result['vertices_except_hooves_and_fibres_max_nearest_mm']<.1
    assert result['max_inactive_hoof_drift_mm']<1 and result['max_sole_offset_during_rake_mm']<1
    assert result['floor_min_mm']>-1 and result['wedge_tip_drop_from_rest_mm']>200
    assert min(result['joint_overlap_out_of_70'].values())==70 and not result['hoof_clashes_at_keys']
    for stroke in result['strokes']:
        assert stroke['rake_mm']>185 and stroke['clearance_mm']>130 and stroke['minimum_step_mm']>-.1


if __name__=='__main__':
    check(*(Path(p) for p in sys.argv[sys.argv.index('--')+1:]))
