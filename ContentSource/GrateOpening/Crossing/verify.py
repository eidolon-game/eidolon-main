"""Reopen the pair. Compare swept leaf bounds and actual skinned triangles."""
import json
import sys
from pathlib import Path
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b

W,H=b.W,b.H
def mesh(o):
    v=np.empty(3*len(o.data.vertices),dtype='f')
    o.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3).astype(float),np.array([p.vertices[:] for p in o.data.polygons])
def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def frame(i):
    s.frame_set(i//4,subframe=i%4/4)
def read():
    result=[]
    for i in range(529):
        frame(i)
        result.append(np.array(o.matrix_world))
    return np.array(result)

bpy.ops.wm.open_mainfile(filepath=str(H/'studio.blend'),load_ui=False)
s=bpy.context.scene
o=s.objects['SM_Descent_Grate']
assert o.animation_data.action.name==b.B
orig=read()
bpy.ops.wm.open_mainfile(filepath=str(W/'Passaggio_R02.blend'),load_ui=False)
s=bpy.context.scene
print(list(s.objects.keys())[:8],flush=True)
k=s.objects['Kael']
o=s.objects['SM_Descent_Grate']
room=next(x for x in s.objects if 'Catacombs' in x.name and x.type=='MESH')
objects=[x for x in s.objects if x.type=='MESH' and x.find_armature()==k]
for x in objects:
    x.hide_viewport=True
poses={}
for name,act in [('A',b.A),('B',b.B)]:
    o.animation_data.action=bpy.data.actions[act]
    poses[name]=read()
assert np.max(abs(poses['B']-orig))<1e-6
pin=np.array([*b.gate.PIN,0,1.])
error=np.linalg.norm((orig@pin-pin)[:,:2],axis=1).max()*1000
assert error<.01
v,t=mesh(o)
room_v,room_t=mesh(room)
stone=tree(room_v,room_t)
hits=[]
for i,M in enumerate(orig[96:],96):
    p=v@M[:3,:3].T+M[:3,3]
    cross=stone.overlap(tree(p,t))
    if cross:
        hits.append(i/4)
        assert i/4<27 and room_v[room_t[[j for j,_ in cross]],2].max()<.01

# Continuous-time guard for the sampled envelope. The furthest vertex travels
# at most R * angular_speed. Add translation of player over half a sample.
lo,hi=v[:,:2].min(0),v[:,:2].max(0)
tsec=np.maximum(np.arange(529)/240-.4,0)
def margin(M,x,y):
    xy=np.column_stack([np.broadcast_to(x,y.shape),y])
    local=np.einsum('ni,nij->nj',xy-M[:,:2,3],M[:,:2,:2])
    return np.linalg.norm(np.maximum(0,np.maximum(lo-local,local-hi)),axis=1)-.42
omega=max(abs(np.diff(np.arctan2(orig[:,1,0],orig[:,0,0]))))*240
radius=np.linalg.norm(v[:,:2]-pin[:2],axis=1).max()
def threshold(speed):
    return (speed+omega*radius)/480+.002
cases=[]
for x,speed,d,_,_,overlap,_ in json.loads((H.parent/'proof/checks.json').read_text())['envelope']:
    y=-d/100+tsec*speed/100
    a,c=[float(margin(M,x/100,y).min()) for M in poses.values()]
    bound=threshold(speed/100)
    cases.append(dict(x_cm=x,speed=speed,d_cm=d,A_confirmed=overlap,A_mm=a*1000,B_mm=c*1000,
                      threshold_mm=bound*1000,policy='original' if a>bound else 'short' if c>bound else 'hide'))
from collections import Counter
counts=Counter(r['policy'] for r in cases)
print(counts,cases[27],flush=True)
assert cases[27]['policy']=='short'
paths={}
for desc,y,x in [('retour',-3.5+6.5*np.minimum(tsec,1.9-tsec),0),
                 ('freinage',-3.5+6.5*np.minimum(tsec,.43),0),
                 ('biais',-3.5+6.5*tsec,np.clip((tsec-.2)*.4,0,.2)),
                 ('deviation_perpendiculaire',-3.5+6.5*tsec,np.clip(-1*(tsec-.2),-.35,0))]:
    gap=margin(orig,x,y)
    paths[desc]=dict(min_mm=1000*float(gap.min()),fallback=bool(gap.min()<=threshold(6.6)))
assert not paths['retour']['fallback'] and paths['deviation_perpendiculaire']['fallback']

names=[n.name for n in k.data.bones]
inv=np.linalg.inv(np.array([n.matrix_local for n in k.data.bones]))
mats=[]; overlaps={'A':[],'B':[]}
for o2 in objects:
    o2.hide_viewport=False
graph=bpy.context.evaluated_depsgraph_get()
triangles={obj:np.array([f.vertices[:] for f in obj.data.polygons]) for obj in objects}
def body(x):
    vtx=x.evaluated_get(graph).data.vertices
    p=np.empty(3*len(vtx),dtype='f')
    vtx.foreach_get('co',p)
    M=np.array(x.matrix_world)
    return p.reshape(-1,3)@M[:3,:3].T+M[:3,3]
for i in range(96,337):
    frame(i)
    assert abs(k.location.y-b.distance(i/4))<1e-5
    if i%4==0:
        mats.append(np.array(k.matrix_world)@np.array([p.matrix for p in k.pose.bones])@inv)
    if not 46<=i/4<=77:
        continue
    pts={x:body(x) for x in objects}
    for key,action in poses.items():
        M=action[i]
        p=v@M[:3,:3].T+M[:3,3]
        gate=tree(p,t)
        low,high=p.min(0),p.max(0)
        for obj,q in pts.items():
            if (q.min(0)>high).any() or (q.max(0)<low).any():
                continue
            tri=triangles[obj]
            selected=tri[((q[tri].min(1)<=high)&(q[tri].max(1)>=low)).all(1)]
            if len(selected) and gate.overlap(tree(q,selected)):
                overlaps[key].append([i/4,obj.name])
                break
    if i%40==0:
        print(i,flush=True)
print(overlaps['A'][:2],overlaps['B'][:2],flush=True)
assert overlaps['A'] and not overlaps['B']
np.savez(W/'pair.npz',names=names,K=np.array(mats),A=poses['A'][96:337:4],B=poses['B'][96:337:4])
info=dict(blender=bpy.app.version_string,source=b.sha(H/'studio.blend'),sprint=b.sha(W/'Sprint.blend'),
          pin_mm=float(error),max_deg_s=float(np.degrees(omega)),initial_floor_hits=hits,
          samples_hz=240,counts=counts,additional=paths,body_meshes=len(objects),mesh_hits=overlaps,envelope=cases)
(H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
