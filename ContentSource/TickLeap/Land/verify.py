"""Reopen paired scene, sample every 1/600 s and run the previous rule harness."""
import sys
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b
from build import m,H,W
import verify as ref
quick='--probe' in sys.argv
def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),t,all_triangles=True)
def matrix(r):
    return np.array([p.matrix for p in r.pose.bones])
def deform(v,a):
    return v@a[:3,:3].T+a[:3,3]
bpy.ops.wm.open_mainfile(filepath=str(H/'studio.blend'),load_ui=False)
s=bpy.context.scene
r=s.objects['TickRig']
o=s.objects['SK_OssuaryTick_S06']
wall=s.objects['SM_A01_Parete']
basewall=np.array(wall.matrix_world)
names=[p.name for p in r.pose.bones]
inv=np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))
labels=np.array([o.vertex_groups[max(p.groups,key=lambda a:a.weight).group].name for p in o.data.vertices])
rest=ref.pts(o)
faces=np.array([p.vertices[:] for p in o.data.polygons])
tips=[np.where((labels==leg+'_Hook')&(rest[:,2]<.0001))[0] for leg in m.LEGS]
assert len(names)==29 and all(len(x) for x in tips)
parts={}
for name in m.LEGS+['FangL','FangR']:
    inside=np.char.startswith(labels,name)
    ids,remap=np.unique(faces[inside[faces].all(1)].ravel(),return_inverse=True)
    parts[name]=(ids,remap.reshape(-1,3).tolist())
flex=faces[np.array([sum(g.weight>0 for g in p.groups)>1 for p in o.data.vertices])[faces].any(1)]
def area(p):
    u,v,w=p[flex].transpose(1,0,2)
    return np.linalg.norm(np.cross(v-u,w-u),axis=1)
reference=area(rest)
stone=ref.pts(wall)
wallfaces=[p.vertices[:] for p in wall.data.polygons]
graph=bpy.context.evaluated_depsgraph_get()
cache=dict(names=names,wall=basewall)
report=dict(source=b.digest(H/'studio.blend'),reference=b.BASE,stone=b.STONE,blender=bpy.app.version_string,
            hz=600,bvh_hz=60,movement='external',tests={})
assert b.digest(W/'rules.h')=='90006bc2d1d560683fc0416ed1e74db2d282632db437aa31ef7d7c303a8259c5'
if not quick:
    report['phase']=ref.probe(W)
control={}
for label,(hit,angle) in b.CASES.items():
    center,yaw=b.surface(s,r,o,hit,angle)
    wall.location=center
    wall.rotation_euler.z=yaw
    r.animation_data.action=act=bpy.data.actions[label]
    assert all('Root' not in fc.data_path and 'scale' not in fc.data_path for fc in act.fcurves)
    b.at(s,0)
    wm=np.array(wall.matrix_world)
    solid=tree(deform(stone,wm),wallfaces)
    normal=-wm[:3,1]
    if label==b.B:
        assert abs(basewall-wm).max()<2e-6
    patches=[];frames=[];low=[];contacts=[];collisions=[];areas=[];before=0.;gaps=[];dist=[]
    probe_frames=[0,39,hit-.2,hit,hit+.2,hit+1,hit+3,55,57,58.2,60,62,63,64,67,74,83,90,104,121,hit+81,140,144]
    for f in (probe_frames if quick else np.arange(1441)/10):
        b.at(s,f)
        points=ref.pts(o.evaluated_get(graph))
        pose=matrix(r)
        if label==b.A:
            control[round(f,2)]=pose
        elif f<=hit and round(f,2) in control:
            before=max(before,float(np.max(abs(control[round(f,2)]-pose))))
        offset=np.array([0,-b.track(f,hit),0])
        if label in (b.A,b.B):
            assert abs(np.array(o.matrix_world)[:3,3]-offset).max()<1e-5
        points+=offset
        low.append(float(points[:,2].min()*1000))
        patches.append([points[ids] for ids in tips])
        if f%1==0:
            world=np.eye(4);world[:3,3]=offset
            frames.append(world@pose@inv)
        if f%1==0 or abs(f-hit)<.001 or quick:
            near=(points-wm[:3,3])@normal
            zone=near<.251
            if zone.any():
                ix,tri=np.unique(faces[zone[faces].any(1)].ravel(),return_inverse=True)
                contact=solid.overlap(tree(points[ix],tri.reshape(-1,3).tolist()))
                if contact:
                    contacts.append(float(f))
            if abs(f-hit)<.001 or quick or f in (63,74,144):
                ids=np.where(near<near.min()+.085)[0]
                gap,j=min((solid.find_nearest(points[k])[3]*1000,k) for k in ids)
                gaps.append([float(f),gap,str(labels[j])])
            if not quick and f%1==0:
                by={}
                for name,(ids,tri) in parts.items():
                    limb=tree(points[ids],tri)
                    for key,obj in by.items():
                        if limb.overlap(obj):
                            collisions.append([float(f),name,key])
                    by[name]=limb
                ratio=area(points)/reference
                areas.append([ratio.min(),ratio.max()])
        if f%1==0:
            dist.append(float(np.min(near)*1000-180))
        if abs(f-hit-81)<.001:
            ready=float(abs(pose-control[0]).max())
    print(label,'wall',contacts[:8],'before',before,'ready',ready,'self',collisions[:4],flush=True)
    if quick:
        print([(round(f,1),round(g,2),z) for f,g,z in gaps],flush=True)
        continue
    feet={}
    for leg,positions in zip(m.LEGS,zip(*patches)):
        a=np.array(positions)
        windows=[]
        for start,end in ref.intervals(a[:,:,2].min(1)<.0005):
            drift=float(np.linalg.norm(a[start:end,:,:2]-a[start,:,:2],axis=2).max()*1000)
            windows.append([float(start)/10,float(end-1)/10,drift])
        feet[leg]=windows
    if label in (b.A,b.B):
        code='A' if label==b.A else 'B'
        cache[code]=np.array(frames)
        cache[code+'gap']=np.array(dist)
        np.savez(W/'pair.npz',**cache)
    report['tests'][label]=dict(hit=hit,travel_cm=100*m.distance(hit),angle_deg=angle,ready=hit+81,
        frame_error_before=before,pose_error_ready=ready,plant=feet,
        material_gap_mm=gaps,wall_overlap=contacts,self_overlap=collisions,area_range=[min(a[0] for a in areas),max(a[1] for a in areas)],
        min_floor_mm=min(low),air_at_impact_mm=low[round(hit*10)],max_step_mm=float(np.linalg.norm(np.diff(np.array(frames)[60:,names.index('Shield'),:3,3],axis=0),axis=1).max()*1000))
    (H/'proof/checks.json').write_text(json.dumps(report,indent=2)+'\n')
if not quick:
    assert report['tests'][b.A]['wall_overlap']
    assert b.digest(W/'Tick.glb')==m.DIGEST
    assert b.digest(H.parent/'Tick.blend')==b.BASE and b.digest(W/'Wall.glb')==b.STONE
    for label in list(b.CASES)[1:]:
        data=report['tests'][label]
        assert not data['wall_overlap'] and not data['self_overlap']
        assert data['frame_error_before']<2e-6 and data['pose_error_ready']<2e-6
        assert data['material_gap_mm'][0][1]<1 and data['material_gap_mm'][-1][1]>5
        assert data['area_range'][0]>.50 and data['area_range'][1]<1.45
        assert data['min_floor_mm']>-.1 and data['max_step_mm']<30
        for leg,windows in data['plant'].items():
            assert len(windows)==2 and max(x[2] for x in windows)<.2,leg
            assert windows[-1][0]<=62 and windows[-1][1]==144
    print('OK · tre arresti, ripresa, appoggi e fasi C++')
