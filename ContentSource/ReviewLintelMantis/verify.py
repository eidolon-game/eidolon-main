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
    eye=materials_by_name.pop('Amber compound eyes')['pbrMetallicRoughness']
    shared=sha256(json.dumps(materials_by_name,sort_keys=True).encode()).hexdigest()
    prim=[p for m in d['meshes'] for p in m['primitives']]
    materials=sorted(m['name'] for m in d['materials'])
    for p in prim:
        if 'COLOR_0' in p['attributes']:
            color=d['accessors'][p['attributes']['COLOR_0']]
            assert color['normalized'] and color['componentType']==5121 and color['type']=='VEC4'
            values=np.frombuffer(view(color['bufferView']),'u1').reshape(color['count'],4)
            assert np.all(values[:,3]==255) and np.ptp(values[:,:3],axis=0).min()>50
        if 'normalTexture' in d['materials'][p['material']]:
            assert {'TANGENT','NORMAL','TEXCOORD_0'}<=p['attributes'].keys()
    motion=None
    if revision:
        skin,=d['skins']
        a,=d['animations']
        assert len(skin['joints'])==7 and len(a['channels'])==6
        assert a['name']=='Mantis18_Lower_095'
        # Include rest transforms, skeleton order, inverse bind matrices, targets,
        # interpolation, timestamps and every rotation key in this signature.
        payload=sha256(json.dumps([d['nodes'],skin['joints'],a['name']],sort_keys=True).encode())
        payload.update(floats(skin['inverseBindMatrices']).tobytes())
        for ch in a['channels']:
            sm=a['samplers'][ch['sampler']]
            assert ch['target']['path']=='rotation' and sm['interpolation']=='LINEAR'
            assert d['nodes'][ch['target']['node']]['name']!='Root'
            times=floats(sm['input'])
            assert np.max(np.abs(times-np.arange(58)/60))<1e-6
            q=floats(sm['output']).reshape(58,4)
            assert np.max(np.abs(np.linalg.norm(q,axis=1)-1))<1e-5
            payload.update(json.dumps([ch['target'],sm['interpolation']],sort_keys=True).encode())
            payload.update(times.tobytes())
            payload.update(q.tobytes())
        motion=payload.hexdigest()
    else:
        assert not d.get('animations') and not d.get('skins')
    return dict(bytes=len(raw),sha256=sha256(raw).hexdigest(),meshes=len(d['meshes']),primitives=len(prim),
                triangles=sum(d['accessors'][p['indices']]['count']//3 for p in prim),
                vertices=sum(d['accessors'][p['attributes']['POSITION']]['count'] for p in prim),
                materials=materials,image_sha256=png,rig_and_motion_sha256=motion,
                mapped_materials_sha256=shared,eye_pbr=eye,
                color0=[d['materials'][p['material']]['name'] for p in prim if 'COLOR_0' in p['attributes']])


def xyz(o):
    data=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',data)
    m=np.array(o.matrix_world)
    return data.reshape(-1,3)@m[:3,:3].T+m[:3,3]


def tree(x,faces):
    return BVHTree.FromPolygons(x.tolist(),faces.tolist(),all_triangles=True)


def pixel_top(x):
    eye,target,lens=VIEWS['distance']
    rot=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_matrix()
    cam=(x-np.array(eye))@np.array(rot)
    return round(360-float(np.max(cam[:,1]/-cam[:,2]*1280*lens/36)),4)


def before(path):
    _,_,objects=read(path,False)
    points={o.name:xyz(o) for o in objects}
    def bvh(o):
        return tree(points[o.name],np.array([p.vertices[:] for p in o.data.polygons]))
    blades=[o for o in objects if o.name.startswith('Curved raptorial blade')]
    tests={}
    for blade in blades:
        side=blade.name.split()[-1]
        surface=bvh(blade)
        for o in objects:
            if o.name.startswith('Blade tooth '+side+' '):
                tests[o.name]=len(surface.overlap(bvh(o)))>0
    assert len(tests)==8
    body=np.vstack([x for name,x in points.items() if not name.startswith(('Curved raptorial','Blade tooth','Clinging foot'))])
    feet={name:float(x[:,2].min()*1000) for name,x in points.items() if name.startswith('Clinging foot')}
    assert len(feet)==6
    tips=[float(points[o.name][:,2].max()*1000) for o in blades]
    retained={name:x for name,x in points.items() if not name.startswith((
        'Curved raptorial','Blade tooth','Clinging foot','Compound eye','Beveled ommatidia',
        'Ventral keel','Laminar Thoracic','Raptorial upper arm','Raptorial elbow'))}
    assert len([name for name in retained if name.startswith('Antennal')])==4
    return body,np.vstack(list(retained.values())),sorted(retained),dict(source_teeth_intersect_blade=tests,blade_tops_mm=tips,feet_lowest_mm=feet,
                      highest_pixel_at_distance=pixel_top(np.vstack(list(points.values()))))


def inspect(path,original,rows):
    sc,arm,(skin,)=read(path,True)
    assert len(arm.pose.bones)==7
    assert all(len(v.groups)==1 and v.groups[0].weight==1 for v in skin.data.vertices)
    names=np.array([skin.vertex_groups[v.groups[0].group].name for v in skin.data.vertices])
    tri=np.array([f.vertices[:] for f in skin.data.polygons])
    assert np.all(names[tri]==names[tri[:,0],None])
    labels=names[tri[:,0]]
    rootidx=np.flatnonzero(names=='Root')
    groups=['Blade_L','Blade_R','Upper_L','Upper_R','Fold_L','Fold_R']
    ids={g:np.flatnonzero(names==g) for g in groups}
    triangles={g:tri[labels==g] for g in groups}
    local={}
    for g in groups:
        idx=ids[g]
        remap=np.full(len(names),-1)
        remap[idx]=np.arange(len(idx))
        local[g]=remap[triangles[g]]
    track=sha256()
    samples=[]
    hits=[]
    for h in range(115):
        sc.frame_set(h//2,subframe=(h%2)*.5)
        dep=bpy.context.evaluated_depsgraph_get()
        x=xyz(skin.evaluated_get(dep))
        assert np.isfinite(x).all()
        if h==0:
            x0=x.copy()
            base=tree(x,tri[labels=='Root'])
            kd=KDTree(len(x))
            for i,v in enumerate(x):
                kd.insert(v,i)
            kd.balance()
            retained=max(kd.find(v)[2] for v in original)*1000
            ends=[idx[np.argmax(x[idx,2])] for idx in (ids['Blade_L'],ids['Blade_R'])]
            near=rootidx[x[rootidx,2]<.035]
            feet={}
            for s in (-1,1):
                for i in range(3):
                    center=(s*(.753-i*.042),-.468+i*.535)
                    tips=near[np.linalg.norm(x[near,:2]-center,axis=1)<.025]
                    feet[f'Clinging foot {s} {i}']=float(1000*x[tips,2].min())
            assert max(abs(v) for v in feet.values())<.01
            joints={}
            blade_digest=sha256()
            for g in ('Blade_L','Blade_R'):
                blade_digest.update(x[triangles[g]].astype('<f4').tobytes())
        for g in ('Blade_L','Blade_R'):
            track.update(x[triangles[g]].astype('<f4').tobytes())
        trees={g:tree(x[ids[g]],local[g]) for g in groups}
        for side in 'LR':
            for name1,name2 in [('Root','Upper'),('Upper','Fold'),('Fold','Blade')]:
                start=base if name1=='Root' else trees[name1+'_'+side]
                if start.overlap(trees[name2+'_'+side]):
                    k=name1+'_'+name2+'_'+side
                    joints[k]=joints.get(k,0)+1
        tests=[('Blade_L','Blade_R'),('Fold_L','Fold_R')]
        for left,right in (('L','R'),('R','L')):
            blade='Blade_'+left
            tests.extend([(blade,'Root'),(blade,'Upper_'+left),(blade,'Upper_'+right),
                          (blade,'Fold_'+right),('Fold_'+left,'Root')])
        trees['Root']=base
        for g,k in tests:
            cross=trees[g].overlap(trees[k])
            if cross:
                hits.append([h,g,k,len(cross)])
        fixed=np.linalg.norm(x[rootidx]-x0[rootidx],axis=1).max()
        span=np.linalg.norm(x[ends[0]]-x[ends[1]])
        data=[x[ends[0],2],x[ends[1],2],span,x[:,2].min(),.875-np.abs(x[:,0]).max(),
              .875-x[:,1].max(),2.4-x[:,2].max(),x[:,1].min()+1,fixed]
        samples.append(np.array(data)*1000)
        rows.append([h,round(h/120,8)]+[round(float(v),6) for v in samples[-1]])
        if h==92:
            top=pixel_top(x)
    samples=np.array(samples)
    return dict(sampling_hz=120,poses=len(samples),clip_seconds=.95,animated_rotations=6,
        blade_triangles_at_rest_sha256=blade_digest.hexdigest(),blade_triangles_all_poses_sha256=track.hexdigest(),
        max_original_retained_vertex_distance_mm=retained,static_body_max_shift_mm=float(samples[:,8].max()),
        feet_lowest_mm=feet,joint_overlap_counts=joints,tip_z_mm_start_frame46_end=samples[[0,92,114],:2].tolist(),
        tip_drop_at_frame46_mm=(samples[0,:2]-samples[92,:2]).tolist(),minimum_distance_between_tips_mm=float(samples[:,2].min()),
        floor_min_mm=float(samples[:,3].min()),min_wall_margin_mm=float(samples[:,4].min()),
        min_back_margin_mm=float(samples[:,5].min()),min_ceiling_margin_mm=float(samples[:,6].min()),
        min_front_edge_margin_mm=float(samples[:,7].min()),highest_pixel_at_distance_frame46=top,
        non_adjacent_intersections=hits)


def validate(result):
    assert result['static_body_max_shift_mm']<.01 and result['max_original_retained_vertex_distance_mm']<.1
    assert min(result['tip_drop_at_frame46_mm'])>600
    assert min(result[k] for k in ('min_wall_margin_mm','min_back_margin_mm','min_ceiling_margin_mm','min_front_edge_margin_mm'))>0
    assert list(result['joint_overlap_counts'].values())==[115]*6
    assert not result['non_adjacent_intersections']


def check(a,b,c,out):
    ref=costs(a,False)
    draft=costs(b,True)
    new=costs(c,True)
    assert ref['sha256']=='badfda4214d42405495935931c41fcf8303c48b2f6e50a4eec032e238fd676f8'
    assert draft['sha256']=='34a8d910da0e7d03fa31328b1411c1623774cfac2d39871b57e84c8949e370fc'
    for k in ('materials','image_sha256','mapped_materials_sha256'):
        assert ref[k]==draft[k]==new[k]
    assert len(new['image_sha256'])==14 and len(new['materials'])==7
    assert new['rig_and_motion_sha256']==draft['rig_and_motion_sha256']
    assert new['triangles']-ref['triangles']<=4000 and new['bytes']-ref['bytes']<=3*1024**2
    assert all(new[k]<=draft[k] for k in ('vertices','triangles','bytes','primitives','meshes'))
    assert set(new['color0'])=={'Slate-green thoracic chitin','Calcified rib ridge','Amber compound eyes'}
    original,conserved,names,source=before(a)
    rows=[['version','sample','seconds','left_tip_z_mm','right_tip_z_mm','span_mm','floor_mm',
           'side_mm','back_mm','ceiling_mm','front_edge_mm','body_shift_mm']]
    b_rows,c_rows=[],[]
    prior=inspect(b,original,b_rows)
    result=inspect(c,conserved,c_rows)
    rows.extend([['B',*r] for r in b_rows])
    rows.extend([['C',*r] for r in c_rows])
    report=dict(blender=bpy.app.version_string,reference=ref,draft=draft,candidate=new,A=source,B=prior,C=result,
                C_retained_from_A=names,sample_metrics_identical=b_rows==c_rows)
    out.mkdir(parents=True,exist_ok=True)
    (out/'checks.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    with (out/'samples.csv').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
    validate(prior)
    validate(result)
    assert prior['blade_triangles_at_rest_sha256']==result['blade_triangles_at_rest_sha256']
    assert prior['blade_triangles_all_poses_sha256']==result['blade_triangles_all_poses_sha256']
    assert prior['feet_lowest_mm']==result['feet_lowest_mm']
    assert b_rows==c_rows
    print('B/C: identical motion, blade triangles, feet and all sampled metrics.')


if __name__=='__main__':
    check(*(Path(p) for p in sys.argv[sys.argv.index('--')+1:]))
