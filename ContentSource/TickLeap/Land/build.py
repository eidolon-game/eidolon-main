"""Simulate the cosmetic stop on a vertical stone patch, leaving the actor at Land."""
import sys
import types
from pathlib import Path
import math
import hashlib
import bpy
import numpy as np
from mathutils import Quaternion
from scipy.spatial.transform import Rotation
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path.insert(0,str(H.parent))
import motion as m
BASE='c34a55fb20dbf5b8ebb23c50f2e0bbf0c2b0667309ab4e9ec17b42db83410235'
STONE='cf9fd3777c64db804dac7560faa4f426e8371bb23982de4351ffa540b5e6e110'
A=m.TAKE
B='B_Land'
CASES={A:(48.6,0),B:(48.6,0),'B_Prima':(47.4,-2),'B_Dopo':(51,2)}
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def at(s,f):
    s.frame_set(int(f),subframe=f%1)
def surface(s,r,o,hit,angle):
    r.animation_data.action=bpy.data.actions[A]
    at(s,hit)
    mesh=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=np.empty(len(mesh.data.vertices)*3,dtype='f')
    mesh.data.vertices.foreach_get('co',v)
    n=Rotation.from_euler('z',angle,degrees=True).apply([0,1,0])
    tangent=np.cross(n,[0,0,1])
    space=-(v.reshape(-1,3)@n).min()+.00065
    anchor=np.array([0,-m.distance(hit),-1.10])-n*(space+.18)+tangent*.10
    return anchor,math.radians(180+angle)
def track(f,hit):
    return min(m.distance(f),m.distance(hit))
def alarm(f,hit):
    # No pre-echo. Absorb within the 81 frames counted from the blocking sweep.
    age=f-hit
    if age<=0:
        return f,0.
    compress=m.smooth((age-15)/61)
    mapped=min(144,f+(m.LAND-hit)*compress)
    recoil=.080*(1-math.exp(-age/2.1))*m.smooth((hit+80-f)/59)
    return mapped,recoil
def insert(action,name,channel,times,values):
    data=np.array(values)
    if channel=='rotation_quaternion':
        dot=(data[1:]*data[:-1]).sum(1)
        data[1:]*=np.cumprod(np.where(dot<0,-1.,1.))[:,None]
    for j,col in enumerate(data.T):
        fc=action.fcurves.new(f'pose.bones["{name}"].'+channel,index=j,action_group=name)
        pts=fc.keyframe_points
        pts.add(len(times))
        pts.foreach_set('co',np.c_[times,col].astype('f').ravel())
        for pt in pts:
            pt.interpolation='LINEAR'
        fc.update()
def variant(s,r,hit,label):
    bones=list(r.pose.bones)
    bases={b.name:np.array(b.bone.matrix_local.to_3x3()) for b in bones}
    rest={b.name:np.array(b.bone.head_local) for b in bones}
    parents={b.name:b.parent.name for b in bones if b.parent}
    frames=[]
    source=bpy.data.actions[A]
    r.animation_data.action=source
    def displaced(t):
        curve=m.curve(t).copy()
        curve[0]+=push
        return curve
    # Reuse the eight-leg solver with an independent body curve. No module edits.
    solve=types.FunctionType(m.rotations.__code__,dict(vars(m),curve=displaced))
    for i in range(1441):
        f=i/10
        if i%2 and not 55<=f<=66:
            continue
        if f<=35 and i%10:
            continue
        if f<=hit:
            at(s,f)
            q={b.name:b.rotation_quaternion.copy() for b in bones if b.parent}
            loc=np.array(r.pose.bones['Shield'].location)
        else:
            t,push=alarm(f,hit)
            rots,delta=solve(t,rest)
            q={}
            for n,p in parents.items():
                mat=bases[n].T@rots[p].T@rots[n]@bases[n]
                x,y,z,w=Rotation.from_matrix(mat).as_quat()
                q[n]=Quaternion((w,x,y,z))
            loc=bases['Shield'].T@delta
        frames.append((f,q,loc))
    act=bpy.data.actions.new(label)
    act.use_fake_user=True
    time=[f for f,_,_ in frames]
    for name in parents:
        insert(act,name,'rotation_quaternion',time,[q[name] for _,q,_ in frames])
    insert(act,'Shield','location',time,[loc for _,_,loc in frames])
def build():
    assert digest(H.parent/'Tick.blend')==BASE and digest(W/'Wall.glb')==STONE
    bpy.ops.wm.open_mainfile(filepath=str(H.parent/'Tick.blend'),load_ui=False)
    s=bpy.context.scene
    r=s.objects['TickRig']
    obj=s.objects['SK_OssuaryTick_S06']
    bpy.data.actions[A].use_fake_user=True
    for label,(hit,angle) in list(CASES.items())[1:]:
        variant(s,r,hit,label)
    anchor,yaw=surface(s,r,obj,*CASES[B])
    bpy.ops.import_scene.gltf(filepath=str(W/'Wall.glb'))
    wall=s.objects['SM_A01_Parete']
    wall.rotation_mode='XYZ'
    wall.rotation_euler.z=yaw
    wall.location=anchor
    r.animation_data.action=bpy.data.actions[B]
    # External travel is a separate parent. It is not a root channel.
    travel=bpy.data.objects.new('Movimento esterno',None)
    s.collection.objects.link(travel)
    travel.empty_display_size=.05
    for item in (obj,r):
        if not item.parent:
            item.parent=travel
    for f in (0,39,48.6,144):
        travel.location.y=-track(f,48.6)
        travel.keyframe_insert('location',index=1,frame=f)
    for fc in travel.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation='LINEAR'
    s.timeline_markers.clear()
    for f,name in [(0,'Carico'),(39,'Balzo'),(49,'Land a 48,6'),(59,'Anteriori'),(62,'Otto appoggi'),(130,'Ready dopo muro')]:
        s.timeline_markers.new(name,frame=f)
    s.frame_set(49)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()

def inspect_case(label):
    """Call from Blender in an opened copy of studio.blend, without saving."""
    s=bpy.context.scene
    r=s.objects['TickRig']
    t=s.objects['Movimento esterno']
    hit,yaw=CASES[label]
    center,turn=surface(s,r,s.objects['SK_OssuaryTick_S06'],hit,yaw)
    wall=s.objects['SM_A01_Parete']
    wall.location=center
    wall.rotation_euler.z=turn
    r.animation_data.action=bpy.data.actions[label]
    fc=t.animation_data.action.fcurves[0]
    for pt,f in zip(fc.keyframe_points,(0,39,hit,144)):
        pt.co=(f,-track(f,hit))
    fc.update()
    at(s,hit)
