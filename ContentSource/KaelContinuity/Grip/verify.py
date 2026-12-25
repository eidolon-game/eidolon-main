"""Measure the skinned hand in the rigid sword's moving frame."""
import sys
import hashlib
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b
from build import W,H,m
spec=b.importlib.util.spec_from_file_location('upper',H.parent/'UpperBody/verify.py')
upper=b.importlib.util.module_from_spec(spec)
spec.loader.exec_module(upper)
quick='--probe' in sys.argv
def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    return bpy.context.scene,bpy.data.objects['Kael'],bpy.data.objects['Valdris']
def matrix():
    return np.array([p.matrix for p in r.pose.bones]+[sword.matrix_world])
def at(f):
    scene.frame_set(int(f),subframe=f%1)
def transform(v,a):
    return v@a[:3,:3].T+a[:3,3]
def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),t,all_triangles=True)
def faces(o):
    return [p.vertices[:] for p in o.data.polygons]
scene,r,sword=read(H/'studio.blend')
refs=[]
for f in range(b.END+1):
    at(f)
    refs.append(matrix())
scene,r,sword=read(W/'Presa_R02.blend')
names=[p.name for p in r.pose.bones]
inv=np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]+[np.eye(4)]))
idx=names.index('Hand.R')
groups=upper.split(scene.objects)
meshes=[]
for o in sword.children:
    v=transform(upper.coords(o),np.array(o.matrix_local))
    meshes.append((o.name,tree(v,faces(o)),v.min(0),v.max(0)))
assert len(meshes)==12
handle=next(x[1] for x in meshes if x[0]=='Grip core')
skin=scene.objects['Kael | Oliva']
rest=upper.coords(skin)
skinids,_,_,weights=list(m.skin(rest))[1]
labels=np.zeros(len(rest),dtype=int)
labels[skinids]=np.where(weights[:,0]>.4,0,1+weights[:,1:].argmax(1)//3)
hand_ids=groups['handR'][1]
lab=labels[hand_ids]
def clearance(v):
    # Radial lower bound on distance to the core avoids distant queries.
    radial=np.linalg.norm(v[:,:2],axis=1)
    result=[]
    for i in range(6):
        ids=np.where(lab==i)[0]
        best=handle.find_nearest(v[ids[radial[ids].argmin()]])[3]
        ids=ids[radial[ids]<best+.021]
        for j in ids:
            best=min(best,handle.find_nearest(v[j])[3])
        result.append(best*1000)
    return result
cache=dict(names=names)
report=dict(source=hashlib.sha256((H/'studio.blend').read_bytes()).hexdigest(),
            model=b.MODEL,blender=bpy.app.version_string,hz=60,parts=len(meshes),
            order=['palmo',*m.LANDMARKS],hold=[30,80])
for o in scene.objects:
    o.hide_viewport=(o not in (skin,r,sword) and o not in [g[0] for g in groups.values()])
graph=bpy.context.evaluated_depsgraph_get()
for label in [b.B,b.A,*list(b.CASES)[2:]]:
    scene.frame_set(0)
    r.animation_data.action=bpy.data.actions[label]
    sword.animation_data.action=bpy.data.actions['Spada_'+label]
    samples=[];hits={};dist=[];wrist=[];max_error=0
    for f in ([0,6,9,12,15,16,19,22,25,26,27,28,30,54,80,81,82,83,84,85,86,87,88,92,96,98,108] if quick else np.arange(217)/2):
        at(f)
        current=matrix()
        pose=current@inv
        samples.append(pose)
        if label==b.B and f%1==0:
            max_error=max(max_error,float(np.max(abs(current-refs[int(f)]))))
        sinv=np.linalg.inv(pose[-1])
        wrist.append(sinv@pose[idx])
        coords={}
        for name,(o,ids,t) in groups.items():
            if name not in ('handR','handL','LinoR','Costa tintaR','CuoioR','Panno','Pelle ingrassata','Lino','Cuoio','Costa tinta','Ottone','Spalle','faceL','faceR'):
                continue
            if quick and name!='handR':
                continue
            if o.name not in coords:
                coords[o.name]=upper.coords(o.evaluated_get(graph))
            v=transform(coords[o.name][ids],sinv)
            lo,hi=v.min(0),v.max(0)
            surface=None
            for part,solid,mi,ma in meshes:
                if np.any(lo>ma) or np.any(hi<mi):
                    continue
                if surface is None:
                    surface=tree(v,t)
                cross=solid.overlap(surface)
                if cross:
                    hits.setdefault(name+'/'+part,[]).append(float(f))
            if name=='handR':
                if quick or f in (0,30,54,80,108):
                    d=clearance(v)
                    dist.append(d)
                    if quick and label==b.B:
                        print('pose',f,np.round(d,3),flush=True)
    print(label,'overlap',{k:(len(a),min(a),max(a)) for k,a in hits.items()},'gap',np.round(dist[len(dist)//2],3),flush=True)
    if quick and label in (b.A,b.B):
        cache[label[0]]=np.array(samples)
        cache["frames"]=np.array([0,6,9,12,15,16,19,22,25,26,27,28,30,54,80,81,82,83,84,85,86,87,88,92,96,98,108])
        np.savez(W/"probe.npz",**cache)
    if quick:
        continue
    samples=np.array(samples)
    if label in [b.B,b.A]:
        cache[label[0]]=samples[::2]
    wrist=np.array(wrist)
    span=wrist[60:161]
    report[label]=dict(overlap=hits,gap_frames=[0,30,54,80,108],gap_mm=dist,
               drift_mm=float(np.linalg.norm(span[:,:3,3]-span[0,:3,3],axis=1).max()*1000),
               rotation_error=float(np.max(abs(span[:,:3,:3]-span[0,:3,:3]))),
               pose_return=float(abs(samples[0]-samples[-1]).max()),
               wrist_step_mm=float(np.linalg.norm(np.diff(np.array([transform(np.array([[-.365,-.082,.903]]),p[idx])[0] for p in samples]),axis=0),axis=1).max()*1000),
               tip_step_mm=float(np.linalg.norm(np.diff(np.array([transform(np.array([[0,0,.91]]),p[-1])[0] for p in samples]),axis=0),axis=1).max()*1000))
    if label==b.B:
        report['reopen_error']=max_error
        np.savez(W/'pair.npz',**cache)
    if label==b.A:
        np.savez(W/'pair.npz',**cache)
    (H/'proof/checks.json').write_text(json.dumps(report,indent=2)+'\n')
if not quick:
    r.animation_data.action=bpy.data.actions[b.B]
    sword.animation_data.action=bpy.data.actions['Spada_'+b.B]
    upper.ref.END=b.END
    selfhit=upper.hits(scene,r,step=8)
    report['self_30hz']=dict(pairs=len(selfhit['pairs']),overlap=selfhit['intersections'])
    (H/'proof/checks.json').write_text(json.dumps(report,indent=2)+'\n')
    assert report['reopen_error']<5e-6 and not selfhit['intersections']
    assert report[b.A]['overlap']
    for label in list(b.CASES)[1:]:
        data=report[label]
        assert not data['overlap'],(label,list(data['overlap']))
        assert data['pose_return']<5e-6
        assert data['wrist_step_mm']<12 and data['tip_step_mm']<65
        gap=np.array(data['gap_mm'])
        assert gap[[0,-1]].min()>40
        if label in (b.B,'B_Vicino','B_Lontano'):
            assert data['drift_mm']<.1 and data['rotation_error']<1e-5
            assert gap[1:-1,1:].max()<1 and gap[1:-1,0].max()<2
        if label=='B_Mancato':
            assert gap.min()>20
