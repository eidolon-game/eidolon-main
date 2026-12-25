"""Reopen both files. Check feet, yaw and joint continuity in both directions."""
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
    return s,s.objects['Kael']
def mat(r):
    return np.array([p.matrix for p in r.pose.bones])
def tree(x,tri):
    return BVHTree.FromPolygons(x.tolist(),tri.tolist(),all_triangles=True)
def polys(o):
    return np.array([p.vertices[:] for p in o.data.polygons])
def err(x):
    return float(np.max(np.abs(x)))
s,r=read(H/'studio.blend')
times=np.arange(96*16,168*16+1)/16
ref=[]
for f in times:
    b.at(s,f)
    ref.append(mat(r))
s,r=read(W/'Retro_R02.blend')
sole=s.objects['Kael | Guardolo']
sv=v.coords(sole)
groups=np.array([np.where((sg*sv[:,0]>0)&(abs(sv[:,2])<1e-5))[0] for sg in (1,-1)])
names=[p.name for p in r.pose.bones]
assert groups.shape==(2,97) and len(names)==47
inv=np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))
graph=bpy.context.evaluated_depsgraph_get()
cache=dict(names=names)
info=dict(source=b.sha(H/'studio.blend'),blender=bpy.app.version_string,
          reference=b.SOURCE,hz=960,mesh_hz=120,tests={})
for label in [b.A,*b.CASES]:
    case=b.B if label==b.A else label
    angle=b.CASES[case]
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
    points=np.einsum("tij,tkvj->tkvi",world[:,:3,:3],np.array(points))+world[:,None,None,:3,3]
    if label==b.A:
        control=poses.copy()
    wrist=poses[:,:,:,3][:,[names.index('Hand.L'),names.index('Hand.R')],:3]
    deltas=np.linalg.norm(np.diff(wrist[::2],axis=0),axis=-1)*1000
    yaw=np.unwrap(np.arctan2(world[:,1,0],world[:,0,0]))
    expected=[b.track(f,angle) for f in times]
    dist=world[:,:3,3]
    speed=np.linalg.norm(np.diff(dist[(times>=102)&(times<=114),:2],axis=0),axis=1)*960
    leg=poses[:,:,:,3][:,[names.index(n+'.'+u) for n in ('Shin','Foot') for u in 'LR'],:3]
    steps=np.linalg.norm(np.diff(leg[::2],axis=0),axis=-1)*1000
    plants=[]
    for canonical,tag in zip('LR','LR' if angle>0 else 'RL'):
        for first,last in [(96,102)]+[(lo,hi) for lo,hi in m.CONTACTS[canonical] if lo>=m.LAND]:
            samples=points[(times>=first)&(times<=last),'LR'.index(tag)]
            flat=samples[np.ptp(samples[:,:,2],axis=1).argmin()]
            ids=samples[:,:,2].argmin(1)
            low=samples[np.arange(len(samples)),ids]
            slip=np.linalg.norm(low[:,:2]-flat[ids,:2],axis=1)
            plants.append([tag,first,last,float(slip.max()*1000),float(low[:,2].max()*1000)])
    drift=[]
    for side in range(2):
        for vertex in points[:,side].transpose(1,0,2):
            for i,j in np.flatnonzero(np.diff(np.r_[False,vertex[:,2]<.002,False])).reshape(-1,2):
                run=vertex[i:j,:2]
                drift.append([float(np.linalg.norm(run-run[0],axis=1).max()*1000),times[i],times[j-1]])
    rec=info['tests'][label]=dict(degrees=angle,yaw_error=err(yaw-np.array([p[1] for p in expected])),
        peak_yaw=float(np.max(abs(np.diff(yaw)))*960*180/np.pi),joint_hz=480,xy_error=err(speed-8.5),
        knee_ankle_step_mm=float(steps.max()),leg_at=times[2*(np.argmax(steps)//4)],
        min_floor_mm=1000*float(points[:,:,:,2].min()),
        min_air_mm=1000*float(points[(times>102)&(times<m.LAND),:,:,2].min()),
        plants=plants,worst_xy_mm=max(drift),wrist_step_mm=float(deltas.max()),wrist_at=times[2*(np.argmax(deltas)//2)],
        carriage_error=err(world[:,:3,3]-np.array([list(p[0]) for p in expected])),
        pre_error=err(poses[times<=102]-control[times<=102]),
        exit_error=err(poses[times>=162]-control[times>=162]))
    if label==b.B:
        rec['reopen_error']=err(poses-ref)
    print(label,'soles',max(drift),rec['min_floor_mm'],rec['min_air_mm'],'wrist',rec['wrist_step_mm'],rec['wrist_at'],'leg',rec['knee_ankle_step_mm'],rec['leg_at'],'plant',max(t[3] for t in plants),max(t[4] for t in plants),flush=True)

    if label in (b.A,b.B):
        slot='A' if label==b.A else 'B'
        cache[slot]=(world[:,None]@poses@inv)[::16]
        cache['path']=dist[::16]
        cache['yaw']=yaw[::16]
        cache[slot+'sole']=points[::16,:,:,2].min((1,2))*1000
        np.savez(W/'pair.npz',**cache)
    if label!=b.A:
        boots=s.objects['Kael | Pelle ingrassata']
        pants=s.objects['Kael | Panno']
        parts=[]
        for ob in (boots,pants):
            ob.hide_viewport=False
            mesh=polys(ob)
            p=v.coords(ob)
            pair=[]
            for sign in (-1,1):
                ids,tri=np.unique(mesh[((sign*p[mesh,0]>.001)&(p[mesh,2]<(.47 if ob==boots else .735))).all(1)].ravel(),return_inverse=True)
                pair.append((ob,ids,tri.reshape(-1,3)))
            parts.append(pair)
        collisions=[]
        for i in range(0,len(times),16 if quick else 8):
            b.at(s,times[i])
            pairs=[]
            for pair in parts:
                xy=v.coords(pair[0][0].evaluated_get(graph))
                pairs.append([(xy[ids],tri) for _,ids,tri in pair])
            for i1,l in enumerate(pairs):
                for i2,rhs in enumerate(pairs):
                    u,t=l[0]
                    w,t2=rhs[1]
                    if not ((u.min(0)>w.max(0)).any() or (w.min(0)>u.max(0)).any()):
                        if tree(u,t).overlap(tree(w,t2)):
                            collisions.append([times[i],i1,i2])
        rec['cross_leg']=collisions
        print(label,'legs',len(collisions),collisions[:3],flush=True)
        if not quick:
            checks=v.hits(s,r,step=4)
            rec['body']=dict(pairs=len(checks['pairs']),cross=checks['intersections'])
            print(label,'body',str(rec['body'])[:250],flush=True)
    (H/'proof/checks.json' if not quick else W/'quick.json').write_text(json.dumps(info,indent=2)+'\n')

def validate(info):
    assert set(info['tests'])=={b.A,*b.CASES}
    reference=info['tests'][b.A]
    assert reference['worst_xy_mm'][0]>500 and info['tests'][b.B]['reopen_error']<5e-6
    for name in b.CASES:
        t=info['tests'][name]
        assert max(t['pre_error'],t['exit_error'])<5e-6
        assert t['carriage_error']<2e-6 and t['yaw_error']<2e-6
        assert t['peak_yaw']<540.02 and t['xy_error']<.00025
        assert t['worst_xy_mm'][0]<.53 and t['min_air_mm']>0 and t['min_floor_mm']>-.5
        assert t['knee_ankle_step_mm']<20 and t['wrist_step_mm']<16
        assert all(j[3]<.1 and j[4]<2 for j in t['plants'])
        assert not t['cross_leg'] and not t['body']['cross'] and t['body']['pairs']==103
    print('Quattro lanci, rientro, piedi e autocontatti verificati.')
if not quick:
    validate(info)
