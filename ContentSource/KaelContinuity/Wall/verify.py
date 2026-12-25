"""Measure the skinned hand against the actual stone, in the local shot basis."""
from pathlib import Path
import sys
import json
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b

W,H=b.W,b.H
quick='--probe' in sys.argv
def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    return bpy.context.scene,bpy.data.objects['Kael'],bpy.data.objects['SM_A01_Parete']
def verts(obj):
    v=np.empty(len(obj.data.vertices)*3,dtype='f')
    obj.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
def pose(r):
    return np.array([p.matrix for p in r.pose.bones])
def at(f):
    s.frame_set(int(f),subframe=f%1)
s,r,wall=read(H/'studio.blend')
assert s.render.fps==30 and s.frame_end==330 and len(r.pose.bones)==47
refs=[]
for f in range(331):
    at(f)
    refs.append(pose(r))
s,r,wall=read(W/'Parete_R02.blend')
wm=np.array(wall.matrix_world)
stone=verts(wall)@wm[:3,:3].T+wm[:3,3]
tree=BVHTree.FromPolygons(stone.tolist(),[p.vertices[:] for p in wall.data.polygons],all_triangles=True)
skin=s.objects['Kael | Oliva']
sole=s.objects['Kael | Guardolo']
sv=verts(sole)
ids=np.flatnonzero(abs(sv[:,2])<1e-5)
assert len(ids)==194
points=verts(skin)
x,y,z=points.T
mask=(x>.26)&(z<.915)
hand=np.flatnonzero(mask)
palm=np.flatnonzero(mask&(z>.812)&(z<.895)&(x>.334))
ht=np.array([p.vertices[:] for p in skin.data.polygons])
ht=ht[mask[ht].all(1)]
ix,ht=np.unique(ht.ravel(),return_inverse=True)
ht=ht.reshape(-1,3)
for o in s.objects:
    o.hide_viewport=o not in (skin,sole,r,wall)
graph=bpy.context.evaluated_depsgraph_get()
names=[p.name for p in r.pose.bones]
inv=np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))
cache=dict(names=names,wall=wm)
info=dict(source=b.sha(H/'studio.blend'),blender=bpy.app.version_string,wall=b.WALL,
          hz=60,plant=[b.START,b.RELEASE],samples=661,hand_triangles=len(ht))
for key,act in [('B',b.B),('A',b.A)]+[(x,x) for x in list(b.VARIANTS)[2:]]:
    distance,angle=b.VARIANTS[act]
    R=np.array(b.rot('Z',-angle))
    final=137 if act=='B_Uscita' else b.RELEASE
    r.animation_data.action=bpy.data.actions[act]
    mats=[]; gaps=[]; crossings=[]; soles=[]; planted=[]; contacts=[]
    for f in ([0,27,42,45,49,52,53,62,90,120,165,243,245,247,251,260,280,330] if quick else np.arange(661)/2):
        at(f)
        skin_xyz=verts(skin.evaluated_get(graph))@R.T+[0,distance-.8,0]
        soles.append(verts(sole.evaluated_get(graph))[ids])
        if f%1==0:
            mats.append(pose(r))
        near=skin_xyz[hand]
        j=hand[np.argmin(near[:,1])]
        d=1000*(float(skin_xyz[j,1])+.8)
        contacts.append(d)
        if b.START<=f<=final:
            planted.append(skin_xyz[palm])
        if quick:
            print(key,f,round(d,2),points[j].round(3),skin_xyz[j].round(4),round(1000*(skin_xyz[palm,1].min()+.8),2),flush=True)
            continue
        if d<40:
            other=BVHTree.FromPolygons(skin_xyz[ix].tolist(),ht.tolist(),all_triangles=True)
            if tree.overlap(other):
                crossings.append(float(f))
        if f%1==0 and b.START<=f<=final:
            gaps.append(min(tree.find_nearest(q)[3] for q in near)*1000)
    if quick:
        continue
    mats=np.array(mats)
    soles=np.array(soles)
    palm_xyz=np.array(planted)
    cache[key]=mats@inv
    cache[key+'dist']=np.array(contacts)[::2]
    info[key]=dict(min_plane_mm=min(contacts),crossing_frames=crossings,
                   nearest_stone_mm=[min(gaps),max(gaps)],
                   palm_drift_mm=float(np.linalg.norm(palm_xyz-palm_xyz[0],axis=2).max()*1000),
                   foot_drift_mm=float(np.linalg.norm(soles-soles[0],axis=2).max()*1000),
                   sole_min_mm=float(soles[:,:,2].min()*1000),
                   return_error=float(abs(mats[0]-mats[-1]).max()),
                   end_gap_mm=contacts[-1])
    if key=='A':
        np.savez(W/'pair.npz',**cache)
    if key=='B':
        info['rig_reopen_error']=float(abs(mats-refs).max())
    print(key,{k:v if k!='crossing_frames' else len(v) for k,v in info[key].items()},flush=True)
if not quick:
    np.savez(W/'pair.npz',**cache)
    (H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
if not quick:
    import importlib.util
    spec=importlib.util.spec_from_file_location('upper_checks',H.parent/'UpperBody/verify.py')
    v=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    v.ref.END=b.END
    r.animation_data.action=bpy.data.actions[b.B]
    body=v.hits(s,r,step=8)
    info['self_contact_30hz']=dict(pairs=len(body['pairs']),intersections=body['intersections'])
    (H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
    assert not body['intersections']
    assert info['rig_reopen_error']<5e-6
    assert len(info['A']['crossing_frames'])>0
    for key in ('B','B_Vicino','B_Lato','B_Uscita'):
        d=info[key]
        assert not d['crossing_frames'] and d['nearest_stone_mm'][1]<.5, key
        assert d['palm_drift_mm']<.1 and d['foot_drift_mm']<.1
        assert d['return_error']<5e-6 and d['end_gap_mm']>300
