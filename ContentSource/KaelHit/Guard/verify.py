"""Reopen the body and creature. Sample support and response in their common frame."""
import sys
import json
from pathlib import Path
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b
from build import H,W,reach as g
def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    return bpy.context.scene,bpy.data.objects['Kael'],bpy.data.objects['CrawlerRig']
def mat(r):
    return np.array([p.matrix for p in r.pose.bones])
def inv(r):
    return np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))
def frame(f):
    s.frame_set(int(f),subframe=f%1)
s,k,c=read(H/'studio.blend')
ref=[]
for f in range(64,173):
    frame(f)
    ref.append(np.concatenate([mat(k),mat(c)]))
s,k,c=read(W/'Guardia_R02.blend')
obj=s.objects['Crawler']
fs=g.faces(obj)
teeth=np.unique(fs[[p.material_index==6 for p in obj.data.polygons]])
layers=g.parts(s,k)
sole=s.objects['Kael | Guardolo']
sv=np.array([v.co[:] for v in sole.data.vertices])
ids=np.flatnonzero(abs(sv[:,2])<1e-5)
assert len(ids)==194
keys=[bone.name for bone in k.data.bones]
names=[bone.name for bone in c.data.bones]
assert len(keys)==47 and len(names)==22 and len(set(keys+names))==69
ki,ci=inv(k),inv(c)
cache=dict(names=keys+names)
info=dict(source=g.sha(H/'studio.blend'),blender=bpy.app.version_string,reach=b.SOURCE,
          order=b.CASES,face_samples=len(teeth),poses={})
with bpy.data.libraries.load(str(g.HIT)) as (_,lib):
    lib.actions=[b.m.B]
k.animation_data.action=bpy.data.actions[b.m.B]
original=[]
for i in range(64,173):
    frame(i)
    original.append(mat(k))
origids=[i for i,n in enumerate(keys) if n not in b.upper.digits('L')+b.upper.digits('R')]
for o in s.objects:
    o.hide_viewport=o not in [c,k,sole,obj]+[x[0] for x in layers]
for label in b.CASES:
    k.animation_data.action=bpy.data.actions[label]
    c.animation_data.action=bpy.data.actions[g.name(1.3,0)]
    poses=[];soles=[];render=[];close={};diff=0.
    for n in range(64*4,172*4+1):
        f=n/4
        frame(f)
        current=mat(k)
        poses.append(current)
        soles.append(g.vertices(sole)[ids])
        if n%4==0:
            world=np.array(k.matrix_world)
            if label==b.B:
                diff=max(diff,float(abs(ref[int(f)-64]-np.concatenate([current,mat(c)])).max()))
            render.append(np.concatenate([world@current@ki,mat(c)@ci]))
    if label in [b.A,b.B]:
        cache[label[0]]=np.array(render)
        np.savez(W/'pair.npz',**cache)
    p=np.array(poses)
    foot=np.array(soles)
    if label==b.A:
        info['base_error']=float(abs(np.array(original)[:,origids]-p[::4,origids]).max())
    if label==b.B:
        info['reopen_error']=diff
    wrist=np.linalg.norm(np.diff(p[:,:,:3,3][:,[keys.index('Hand.'+side) for side in 'LR']],axis=0),axis=2)*1000
    record=info['poses'][label]=dict(peak_wrist_mm=float(wrist.max()),peak_at=int(np.argmax(wrist)//2)/4+64,
                sole_delta_mm=float(np.linalg.norm(foot-foot[0],axis=2).max()*1000),
                floor_min_mm=float(foot[:,:,2].min()*1000),
                hand_y_cm=float(-p[(97-64)*4,keys.index('Hand.L'),1,3]*100),
                pelvis_low_cm=float(p[:,keys.index('Pelvis'),2,3].min()*100),
                end_error=float(abs(p[-1,origids]-original[-1][origids]).max()),contact=[])
    print(label,record,flush=True)
    for n in (range(92*8,102*8+1) if label!=b.B else sorted(set(range(64*8,173*8,8))|set(range(82*8,117*8,2))|set(range(92*8,102*8+1)))):
        frame(n/8)
        close[n]=g.target(layers,0,0)[0]
    _,tri=g.target(layers,0,0)
    for d,deg in (g.CASES if label==b.B else g.CASES[:1]):
        c.animation_data.action=bpy.data.actions[g.name(d,deg)]
        R=np.array(g.Matrix.Rotation(g.math.radians(deg),3,'Z'))
        overlaps=[];gaps=[]
        for n,v in close.items():
            f=n/8
            frame(f)
            other=g.vertices(obj)
            dst=v@R.T+[0,-d,0]
            y=dst[:,1].max()
            if other[:,1].min()>y and not 95<=f<=99:
                continue
            tree=g.tree(dst,tri)
            ahead=fs[other[fs,1].min(1)<=y]
            if len(ahead) and tree.overlap(g.tree(other,ahead)):
                overlaps.append(f)
            if 95<=f<=99:
                gaps.append([f,float(min(tree.find_nearest(pt)[3] for pt in other[teeth])*1000)])
        data=dict(cm=round(100*d),deg=deg,cross=overlaps,closest=min(gaps,key=lambda x:x[1]))
        print('bite',data,flush=True)
        record['contact'].append(data)
    (H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
sys.modules['motion']=b.upper
upper=b.load('check_arm',W/'UpperBody/verify.py')
upper.ref.END=172
for label in [b.B,b.DRY,b.OFF,b.LATE]:
    k.animation_data.action=bpy.data.actions[label]
    pairs=upper.hits(s,k,step=8)
    info['poses'][label]['self']=dict(pairs=len(pairs['pairs']),cross=pairs['intersections'])
(H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
info['selection']=[]
for start,stop,stamina,label in [(None,None,100,b.A),(66,127,12,b.B),(66,127,11.99,b.DRY),
                                 (66,80,40,b.OFF),(66,None,40,b.HOLD),(95,127,12,b.LATE)]:
    result=b.selection(start,stop,stamina)
    assert result==label
    info['selection'].append(dict(pressed=start,released=stop,at_hit=stamina,action=label))
(H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
assert info['base_error']<5e-6 and info['reopen_error']<5e-6
for label,row in info['poses'].items():
    assert not row.get('self',{}).get('cross')
    assert all(not c['cross'] and c['closest'][0]==97 and c['closest'][1]<.5 for c in row['contact'])
    assert row['floor_min_mm']>-.25 and row['peak_wrist_mm']<22,(label,row)
    if label in [b.B,b.HOLD,b.LATE]:
        assert row['sole_delta_mm']<.1
    if label!=b.HOLD:
        assert row['end_error']<5e-6
assert info['poses'][b.LATE]['hand_y_cm']<info['poses'][b.B]['hand_y_cm']-15
print('OK · selezione, 6 azioni, 6 contatti di guardia, regressioni')
