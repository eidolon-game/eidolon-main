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
times=np.arange(90*8,168*8+1)/8
ref=[]
for f in times:
    frame(f)
    ref.append(mat(r))
s,r=read(W/'Freno_R02.blend')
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
          reference=b.d.SOURCE,blender=bpy.app.version_string,hz=480)
with bpy.data.libraries.load(str(b.REF)) as (_,lib):
    lib.actions=[b.upper.B]
r.animation_data.action=base=bpy.data.actions[b.upper.B]
original={}
for n in list(range(61*8,84*8))+list(range(114*8,168*8+1)):
    frame(n/8)
    original[n]=mat(r),v.coords(sole.evaluated_get(graph))[groups]
for label,phase in [(b.A,78)]+[(b.name(p),p) for p in b.PHASES]:
    b.stage(s,phase)
    r.animation_data.action=act=bpy.data.actions[label]
    poses=[];points=[];world=[];before=0.;after=0.;soles_error=0.
    for f in times:
        frame(f)
        now=mat(r)
        poses.append(now)
        xyz=v.coords(sole.evaluated_get(graph))[groups]
        world.append(np.array(r.matrix_world))
        points.append(xyz+world[-1][:3,3])
        if f<=102:
            old,foot=original[int((f-102+phase)*8)]
            before=max(before,diag(now-old))
        if f>=114:
            old,foot=original[int(f*8)]
            after=max(after,diag(now-old))
            soles_error=max(soles_error,diag(xyz-foot))
    local=np.array(poses)
    feet=np.array(points)
    world=np.array(world)
    wrist=local[:,:,:,3][:,[names.index('Hand.L'),names.index('Hand.R')],:3]
    speed=np.linalg.norm(np.diff(wrist,axis=0),axis=-1)*1000
    step=np.linalg.norm(np.diff(world[:,:2,3],axis=0),axis=1)*480
    flight=step[(times[:-1]>=102)&(times[:-1]<=114)]
    tests=[]
    for j,side in enumerate('LR'):
        for first,last in m.CONTACTS[side]:
            if first<m.LAND:
                first=max(90,first+102-phase)
                last=min(102,last+102-phase)
            if first>=last:
                continue
            samples=feet[(times>=first)&(times<=last),j]
            flat=samples[np.ptp(samples[:,:,2],axis=1).argmin()]
            ids=samples[:,:,2].argmin(1)
            low=samples[np.arange(len(samples)),ids]
            slip=np.linalg.norm(low[:,:2]-flat[ids,:2],axis=1)
            tests.append([side,first,last,float(slip.max()*1000),float(low[:,2].max()*1000)])
    z=feet[:,:,:,2].min((1,2))*1000
    record=info[label]=dict(q_reference_frame=phase,incoming_cm_s=m.track(phase)[2]*100,
        speed_error_cm_s=diag(flight-8.5)*100,peak_local_wrist_mm=float(speed.max()),
        peak_at=times[np.argmax(speed)//2],peak_entry_mm=float(speed[(times[:-1]>=101.5)&(times[:-1]<114)].max()),
        before_error=before,after_error=after,
        after_sole_mm=soles_error*1000,plants=tests,ground_mm=float(z.min()),
        min_air_mm=float(z[(times>102)&(times<m.LAND)].min()),low_at=times[z.argmin()])
    if phase==78:
        cache[label[0]]=(world[:,None]@local@inv)[::8]
        cache[label[0]+'foot']=z[::8]
        cache['path']=world[::8,:3,3]
        if label!=b.A:
            info['reopen_error']=diag(local-ref)
            np.savez(W/'pair.npz',**cache)
    print(label,{k:v for k,v in record.items() if k!='plants'},max(x[3] for x in tests),flush=True)
    (H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
class Window:
    objects=s.objects
    def frame_set(self,f,subframe):
        s.frame_set(90+f,subframe=subframe)
v.ref.END=24
for phase in b.PHASES:
    label=b.name(phase)
    r.animation_data.action=bpy.data.actions[label]
    hits=v.hits(Window(),r,step=4)
    info[label]['self_120hz']=dict(pairs=len(hits['pairs']),cross=hits['intersections'])
(H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
assert info['reopen_error']<5e-6 and info[b.A]['peak_local_wrist_mm']>100
for phase in b.PHASES:
    label=b.name(phase)
    row=info[label]
    assert not row['self_120hz']['cross']
    assert row['speed_error_cm_s']<.01 and row['peak_local_wrist_mm']<16
    assert row['before_error']<5e-6 and row['after_error']<5e-6 and row['after_sole_mm']<.01
    assert row['min_air_mm']>0 and row['ground_mm']>-.5
    assert max(x[3] for x in row['plants'])<.2 and max(x[4] for x in row['plants'])<2
    for old,new in zip(base.fcurves,bpy.data.actions[label].fcurves):
        for lo,hi,offset in [(90,102,phase-102),(114,168,0)]:
            assert all(old.keyframe_points[j+offset*4].co.y==new.keyframe_points[j].co.y for j in range(lo*4,hi*4+1))
print('OK · tre fasi di frenata, impronte, ingresso e ricezione')
