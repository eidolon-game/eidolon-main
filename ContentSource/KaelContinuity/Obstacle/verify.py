"""Reopen both files. Measure the actual limiting wall support plane and BVH intersections."""
import bpy
import sys
import json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b
from build import H,W,m
import verify as v
quick='--probe' in sys.argv
def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    s=bpy.context.scene
    return s,s.objects['Kael'],s.objects['SM_A01_Parete']
def mat(r):
    return np.array([p.matrix for p in r.pose.bones])
def tree(x,tri):
    return BVHTree.FromPolygons(x.tolist(),tri.tolist(),all_triangles=True)
def polys(o):
    return np.array([p.vertices[:] for p in o.data.polygons])
def err(x):
    return float(np.max(np.abs(x)))
s,r,w=read(H/'studio.blend')
times=np.arange(96*8,168*8+1)/8
ref=[]
for f in times:
    b.at(s,f)
    ref.append(mat(r))
s,r,w=read(W/'Ostacolo_R02.blend')
sole=s.objects['Kael | Guardolo']
sv=v.coords(sole)
groups=np.array([np.where((sg*sv[:,0]>0)&(abs(sv[:,2])<1e-5))[0] for sg in (1,-1)])
names=[p.name for p in r.pose.bones]
assert groups.shape==(2,97) and len(names)==47
inv=np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))
objects=[o for o in s.objects if o.type=='MESH' and o.find_armature()==r]
surfaces={o:polys(o) for o in objects}
wallmesh=v.coords(w)
graph=bpy.context.evaluated_depsgraph_get()
cache=dict(names=names)
info=dict(source=b.sha(H/'studio.blend'),blender=bpy.app.version_string,
          reference=b.SOURCE,wall=b.WALL,hz=480,mesh_hz=120,objects=len(objects),tests={})
for label in [b.A,*b.CASES]:
    case=b.B if label==b.A else label
    hit,yaw=b.CASES[case]
    b.activate(s,case,label==b.A)
    for o in s.objects:
        o.hide_viewport=o not in (r,sole,r.parent)
    poses=[];points=[];world=[]
    for f in times:
        b.at(s,f)
        poses.append(mat(r))
        world.append(np.array(r.matrix_world))
        points.append(v.coords(sole.evaluated_get(graph))[groups])
    poses=np.array(poses)
    world=np.array(world)
    points=np.array(points)+world[:,None,None,:3,3]
    if label==b.A:
        control=poses.copy()
    wrist=poses[:,:,:,3][:,[names.index('Hand.L'),names.index('Hand.R')],:3]
    deltas=np.linalg.norm(np.diff(wrist,axis=0),axis=-1)*1000
    tests=[]
    for side,intervals in enumerate([[(96,102),(m.LAND,128),(140,168)],
                                     [(96,102),(122,142),(154,168)]]):
        for first,last in intervals:
            samples=points[(times>=first)&(times<=last),side]
            flat=samples[np.ptp(samples[:,:,2],axis=1).argmin()]
            ids=samples[:,:,2].argmin(1)
            low=samples[np.arange(len(samples)),ids]
            slip=np.linalg.norm(low[:,:2]-flat[ids,:2],axis=1)
            tests.append(['LR'[side],first,last,float(slip.max()*1000),float(low[:,2].max()*1000)])
    drift=[]
    for side in range(2):
        for vertex in points[:,side].transpose(1,0,2):
            for i,j in np.flatnonzero(np.diff(np.r_[False,vertex[:,2]<.002,False])).reshape(-1,2):
                run=vertex[i:j,:2]
                drift.append([float(np.linalg.norm(run-run[0],axis=1).max()*1000),times[i],times[j-1]])
    rec=info['tests'][label]=dict(impact=hit,degrees=yaw,travel_cm=100*abs(b.carriage(hit,hit)[1]),
        min_floor_mm=1000*float(points[:,:,:,2].min()),
        min_air_mm=1000*float(points[(times>102)&(times<m.LAND),:,:,2].min()),
        plants=tests,worst_xy_mm=max(drift),wrist_step_mm=float(deltas.max()),wrist_at=times[np.argmax(deltas)//2],
        carriage_error=err(world[:,:3,3]-np.array([b.carriage(f,hit) for f in times])),
        pre_error=err(poses[times<=102]-control[times<=102]),
        exit_error=err(poses[times>=162]-control[times>=162]))
    if label==b.B:
        rec['reopen_error']=err(poses-ref)
    print(label,'soles',max(drift),rec['min_floor_mm'],rec['min_air_mm'],'wrist',rec['wrist_step_mm'],rec['wrist_at'],'plant',max(t[3] for t in tests),max(t[4] for t in tests),flush=True)
    for o in s.objects:
        o.hide_viewport=False
    b.at(s,hit)
    wm=np.array(w.matrix_world)
    stone=wallmesh@wm[:3,:3].T+wm[:3,3]
    face=-wm[:3,1]
    wall_limit=float((stone@face).max())
    mesh=tree(stone,polys(w))
    # Positive half-space clearance excludes all triangle crossings for that instant.
    gaps=[];cross=[];capsule=[]
    for i in range(0,len(times),8 if quick else 4):
        f=times[i]
        b.at(s,f)
        carriage=world[i,:3,3]
        distance=min(mesh.find_nearest(carriage+[0,0,z])[3] for z in np.linspace(.42,1.5,541))
        capsule.append((distance-.42)*1000)
        record=[]
        overlap=False
        for o,tri in surfaces.items():
            body=v.coords(o.evaluated_get(graph))+carriage
            dist=body@face-wall_limit
            record.append([float(dist.min()*1000),f,o.name])
            if not quick and not overlap and dist.min()<0:
                cut=tri[dist[tri].min(1)<0]
                ids,sub=np.unique(cut.ravel(),return_inverse=True)
                overlap=bool(mesh.overlap(tree(body[ids],sub.reshape(-1,3))))
        gaps.append(min(record))
        if overlap:
            cross.append(f)
    rec.update(plane_min_mm=min(gaps),actual_crossings=cross,release_mm=gaps[-1][0],
               capsule_clearance_mm=min(capsule),at_stop_mm=capsule[int((hit-96)*(1 if quick else 2))],before_stop_mm=min(x[0] for x in gaps if x[1]<hit))
    if label in (b.A,b.B):
        slot='A' if label==b.A else 'B'
        cache[slot]=(world[:,None]@poses@inv)[::8]
        cache['wall']=wm
        cache['path']=world[::8,:3,3]
        cache[slot+'gap']=np.array([item[0] for item in gaps])[::1 if quick else 2]
        np.savez(W/'pair.npz',**cache)
    print(label,'gap',min(gaps),len(cross),'capsule',min(capsule),flush=True)
    if not quick and label!=b.A:
        checks=v.hits(s,r,step=4)
        rec['body']=dict(pairs=len(checks['pairs']),cross=checks['intersections'])
        print(label,'body',str(rec['body'])[:250],flush=True)
    if not quick:
        (H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')

def validate(info):
    assert set(info['tests'])=={b.A,*b.CASES}
    a=info['tests'][b.A]
    assert len(a['actual_crossings'])>30 and a['worst_xy_mm'][0]>300
    assert info['tests'][b.B]['reopen_error']<5e-6
    for name in b.CASES:
        t=info['tests'][name]
        assert max(t['pre_error'],t['exit_error'])<5e-6 and t['carriage_error']<2e-6
        assert t['min_air_mm']>0 and t['min_floor_mm']>-.5
        assert t['worst_xy_mm'][0]<.2 and t['wrist_step_mm']<8
        assert all(x[3]<.2 and x[4]<2 for x in t['plants'])
        assert t['release_mm']>100 and not t['actual_crossings']
        assert t['body']['pairs']==103 and not t['body']['cross']
        assert 0<=t['capsule_clearance_mm']<.5 and 0<=t['at_stop_mm']<10
    print('Tre arresti, riposo, stacco, appoggi e parete verificati.')
if not quick:
    validate(info)
