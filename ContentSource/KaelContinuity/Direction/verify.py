"""Rebind and sample the carriage separately from the local action."""
import hashlib
from pathlib import Path
import sys
import bpy
import numpy as np
import json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b
from build import m,H,W
import verify as v

def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    return bpy.context.scene,bpy.data.objects['Kael']
def frame(f):
    s.frame_set(int(f),subframe=f%1)
def mat(r):
    return np.array([p.matrix for p in r.pose.bones])
def diag(p):
    return float(np.max(np.abs(p)))
s,r=read(H/'studio.blend')
times=np.arange(96*8,168*8+1)/8
ref=[]
for f in times:
    frame(f)
    ref.append(mat(r))
s,r=read(W/'Direzione_R02.blend')
sole=s.objects['Kael | Guardolo']
sv=v.coords(sole)
groups=np.array([np.where((sg*sv[:,0]>0)&(abs(sv[:,2])<1e-5))[0] for sg in (1,-1)])
assert groups.shape==(2,97)
names=[p.name for p in r.pose.bones]
rest=np.array([p.matrix_local for p in r.data.bones])
inv=np.linalg.inv(rest)
for o in s.objects:
    o.hide_viewport=o not in [r,sole,r.parent]
graph=bpy.context.evaluated_depsgraph_get()
cache=dict(names=names)
info=dict(source=hashlib.sha256((H/'studio.blend').read_bytes()).hexdigest(),
          reference=b.SOURCE,blender=bpy.app.version_string,hz=480)
table={}
for label in [b.upper.B,b.A,b.B]:
    r.animation_data.action=bpy.data.actions[label]
    poses=[];points=[]
    for f in times:
        frame(f)
        poses.append(mat(r))
        points.append(v.coords(sole.evaluated_get(graph))[groups])
    table[label]=(np.array(poses),np.array(points))
    if label==b.upper.B:
        continue
    local,soles=table[label]
    orig,foot=table[b.upper.B]
    late=times>=114
    early=times<=102
    arm=local[:,:,:,3][:,[names.index('Hand.L'),names.index('Hand.R')],:3]
    speed=np.linalg.norm(np.diff(arm,axis=0),axis=-1)*1000
    data=info[label]=dict(peak_wrist_local_mm=float(speed.max()),peak_at=times[np.argmax(speed)//2],
        landing_pose_error=diag(local[late]-orig[late]),landing_foot_delta_mm=1000*diag(soles[late]-foot[late]),
        idle_error=diag(local[early]-orig[-1]),directions={})
    if label==b.B:
        data['reopen_error']=diag(local-ref)
    for angle in b.ANGLES:
        b.stage(s,angle)
        world=[]
        for f in times:
            frame(f)
            world.append(np.array(r.matrix_world))
        world=np.array(world)
        pos=np.array([b.transform(f,angle)[0] for f in times])
        yaw=np.unwrap(np.arctan2(world[:,1,0],world[:,0,0]))
        step=np.diff(pos[(times>=102)&(times<=114),:2],axis=0)*480
        feet=np.einsum('tij,tkvj->tkvi',world[:,:3,:3],soles)+world[:,None,None,:3,3]
        air=feet[(times>102)&(times<m.LAND)]
        tests=[]
        for j,side in enumerate('LR'):
            for first,last in [(96,102)]+[(lo,hi) for lo,hi in m.CONTACTS[side] if lo>=m.LAND]:
                samples=feet[(times>=first)&(times<=last),j]
                flat=samples[np.ptp(samples[:,:,2],axis=1).argmin()]
                ids=samples[:,:,2].argmin(1)
                low=samples[np.arange(len(samples)),ids]
                slip=np.linalg.norm(low[:,:2]-flat[ids,:2],axis=1)
                tests.append([side,first,last,float(slip.max()*1000),float(low[:,2].max()*1000)])
        data['directions'][angle]=dict(
            carriage_error=diag(world[:,:3,3]-pos),max_yaw_speed=float(np.max(abs(np.diff(yaw)))*480*180/np.pi),
            xy_speed_error=diag(np.linalg.norm(step,axis=1)-8.5),min_ground_mm=float(feet[:,:,:,2].min()*1000),
            min_air_mm=float(air[:,:,:,2].min()*1000),low_air_at=times[times>102][np.argmin(air[:,:,:,2].min((1,2)))],
            plants=tests)
        if angle==90:
            cache[label[0]]=(world[:,None]@local@inv)[::8]
            cache[label[0]+'foot']=feet[::8,:,:,2].min((1,2))*1000
            cache['path']=world[::8,:3,3]
            print(label,data['peak_wrist_local_mm'],data['peak_at'],data['landing_pose_error'],data['directions'][angle],flush=True)
    np.savez(W/'pair.npz',**cache)
    (H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
v.ref.END=114
hits=v.hits(s,r,step=4)
info['self_120hz']=dict(pairs=len(hits['pairs']),cross=hits['intersections'])
(H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
a,d=info[b.A],info[b.B]
assert not info['self_120hz']['cross']
assert d['peak_wrist_local_mm']<16<a['peak_wrist_local_mm']
assert d['idle_error']<5e-6 and d['reopen_error']<5e-6
assert d['landing_foot_delta_mm']<.01 and d['landing_pose_error']<5e-6
assert len(d['directions'])==5
for angle,row in d['directions'].items():
    assert row['carriage_error']<2e-6 and row['max_yaw_speed']<=540.01
    assert row['xy_speed_error']<1e-5 and row['min_air_mm']>0
    assert row['min_ground_mm']>-.5
    assert max(x[3] for x in row['plants'])<.2
    assert max(x[4] for x in row['plants'])<2
prev=bpy.data.actions[b.upper.B]
active=bpy.data.actions[b.B]
assert len(prev.fcurves)==len(active.fcurves)==187
assert not any('Root' in fc.data_path for fc in active.fcurves)
count=0
for old,new in zip(prev.fcurves,active.fcurves):
    assert (old.data_path,old.array_index)==(new.data_path,new.array_index)
    for p,q in zip(old.keyframe_points,new.keyframe_points):
        if p.co.x>=114:
            assert p.co[:]==q.co[:]
            count+=1
info['untouched_from_F114']=count
(H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
print('OK · posa, cinque direzioni, ricezione e rientro',count)
