"""Surface check in the frame of the stationary enemy. Sample both deformed rigs."""
from pathlib import Path
import sys
import json
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b

W,H,m=b.W,b.HERE,b.m
s,k,c=b.setup()
src=H/'studio.blend'
with bpy.data.libraries.load(str(src)) as (_, lib):
    lib.actions=[b.name(*case) for case in b.CASES]
obj=s.objects['Crawler']
fs=b.faces(obj)
teeth=np.unique(fs[[p.material_index==6 for p in obj.data.polygons]])
layers=b.parts(s,k)
sole=s.objects['Kael | Guardolo']
sv=np.array([v.co[:] for v in sole.data.vertices])
ids=np.array([np.flatnonzero((sg*sv[:,0]>0)&(abs(sv[:,2])<1e-5)) for sg in (1,-1)])
assert ids.shape==(2,97)
for o in s.objects:
    o.hide_viewport=o not in [c,k,sole,obj]+[x[0] for x in layers]
keys=[bone.name for bone in k.data.bones]
names=[bone.name for bone in c.data.bones]
feet=[names.index('foot'+t) for t in b.TAGS]
def mat(r,n):
    return np.array([r.pose.bones[key].matrix for key in n])
def inv(r,n):
    return np.linalg.inv(np.array([r.data.bones[key].matrix_local for key in n]))
ki,ci=inv(k,keys),inv(c,names)
cache={'Knames':keys,'names':names}
info=dict(blender=bpy.app.version_string,source=b.sha(src),body=m.PILOT,crawler=m.CRAWLER,
          reaction=b.sha(b.HIT),enamel_vertices=len(teeth),surfaces={o.name:len(t) for o,ix,t in layers},cases=[])
def frame(f):
    s.frame_set(int(f),subframe=f%1)
def nearest(p,dst):
    return float(min(dst.find_nearest(q)[3] for q in p[teeth])*1000)

# First check the full reaction with the two paired meshes. Cache the invariant
# target in Kael space and compare reach along the line of sight.
samples=sorted(set(range(64*8,173*8,8))|set(range(82*8,117*8+1,2))|set(range(92*8,102*8+1)))
targets={}
kmats=[]; soles=[]; old={}; feetA={}
for n in samples:
    f=n/8
    frame(f)
    targets[n]=b.target(layers,0,0)[0]
    feetA[n]=mat(c,names)[feet]
    if n%8==0:
        kmats.append(mat(k,keys)@ki)
        q=b.vertices(sole)[ids]
        soles.append(np.stack([q[:,:,0].mean(1),q[:,:,1].mean(1),q[:,:,2].min(1)],axis=1))
    if 92<=f<=102:
        old[n]=b.vertices(obj)
_,tri=b.target(layers,0,0)
cache['K']=np.array(kmats)
cache['feet']=np.array(soles)
for index,(d,deg) in enumerate(b.CASES):
    label=b.name(d,deg)
    c.animation_data.action=bpy.data.actions[label]
    err=0.; cross=[]; gaps=[]; baseline=[]; mats=[]; gapA=[]
    rot=np.array(b.Matrix.Rotation(b.math.radians(deg),3,'Z'))
    for n in samples:
        f=n/8
        frame(f)
        p=b.vertices(obj)
        q=targets[n]@rot.T+[0,-d,0]
        M=mat(c,names)
        err=max(err,float(np.max(np.abs(M[feet]-feetA[n]))))
        if n%8==0:
            mats.append(M@ci)
        y=q[:,1].max()
        if p[:,1].min()>y and n not in old:
            continue
        tree=b.tree(q,tri)
        def overlaps(x):
            front=fs[x[fs,1].min(1)<=y]
            return len(front)>0 and bool(tree.overlap(b.tree(x,front)))
        if overlaps(p):
            cross.append(f)
        if n in old:
            if overlaps(old[n]):
                baseline.append(f)
            if 95<=f<=99 or n%8==0:
                gaps.append([f,nearest(p,tree)])
        if index==0 and n%8==0 and n in old:
            gapA.append([f,nearest(old[n],tree)])
    record=dict(distance_cm=round(100*d),angle_deg=deg,retreat_mm=round(1000*b.reduction(d,deg),3),
                A_overlap_92_102=baseline,B_overlap=cross,
                min_gap=min(gaps,key=lambda t:t[1]),gap_frame_mm=gaps,foot_matrix_error=err)
    print(label,len(baseline),cross[:3],cross[-3:],record['min_gap'],err,flush=True)
    info['cases'].append(record)
    if index==0:
        cache['B']=np.array(mats)
        info['A_130_gap']=gapA
        c.animation_data.action=bpy.data.actions[b.A]
        am=[]
        for f in range(64,173):
            frame(f)
            am.append(mat(c,names)@ci)
        cache['A']=np.array(am)
        np.savez(W/'pair.npz',**cache)
(H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')

# Q at F82. Kael is facing away from the enemy. Use the complete physical
# departure of #208, from the end of braking to return to rest.
sys.path.insert(0,str(W))
import continuity
assert b.sha(W/'KaelArms.blend')=='200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4'
with bpy.data.libraries.load(str(W/'KaelArms.blend')) as (_,lib):
    lib.actions=['Kael_Arms_R02_17']
dodge=bpy.data.actions['Kael_Arms_R02_17']
for fc in dodge.fcurves:
    for pt in fc.keyframe_points:
        pt.co.x-=20
    fc.update()
k.animation_data.action=dodge
c.animation_data.action=bpy.data.actions[b.A]
clear=[]
for n in range(64*4,148*4+1):
    f=n/4
    frame(f)
    d,z,_=continuity.track(f+20)
    dist=1.40+d-continuity.D1
    # In this orientation the lower layers face -Y, away from the mandibles.
    nearest_y=max(b.vertices(o)[ix,1].max() for o,ix,_ in layers)-dist
    sep=b.vertices(obj)[:,1].min()-nearest_y
    clear.append([f,float(dist),float(z),float(sep)])
    assert sep>0
by_f={t[0]:t for t in clear}
info['outbound']=dict(command=82,rate=240,trial='Q / #208, full reach, Kael facing away',
                       min_y_separation_mm=1000*min(t[3] for t in clear),
                       frames=[by_f[f] for f in (64,82,83,94,97,98,102,148)],
                       fields=['F','distance_m','lift_m','lower_layer_clearance_m'])
# Playback selection only. Combat outcomes are inputs, not inferred from a
# visual marker or from mesh intersection. No armoured recoil proposed here.
def response(events, stopped=None):
    playing=m.A
    first=None
    for f,kind in events:
        if stopped is not None and f>=stopped:
            break
        if first is None and kind=='hurt_alive_unguarded':
            first=f
            playing=m.B
    return playing, first
info['branch_tests']={}
for case,events,interrupt,expected in [
    ('early_destroy',[(97,'hurt_alive_unguarded')],96,None),
    ('cover',[(97,'blocked_line')],None,None),
    ('invulnerable',[(97,'invulnerable')],None,None),
    ('dodge_60',[(97,'miss')],None,None),
    ('dodge_30',[(98,'miss')],None,None),
    ('guard',[(97,'guarded')],None,None),
    ('reenter',[(96,'out'),(97,'hurt_alive_unguarded'),(98,'hurt_alive_unguarded')],None,97)]:
    result=response(events,interrupt)
    assert result==(m.A if expected is None else m.B,expected)
    info['branch_tests'][case]=dict(unguarded_recoil_start=result[1],stop=interrupt)
assert min(by_f[f][1] for f in (97,98))>1.5
for record in info['cases']:
    assert record['min_gap'][0]==97 and record['min_gap'][1]<.5
    assert record['foot_matrix_error']<.0001 and not record['B_overlap']
    assert record['gap_frame_mm'][-1][-1]>5
assert info['cases'][0]['A_overlap_92_102']
(H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
print(info['outbound'])
