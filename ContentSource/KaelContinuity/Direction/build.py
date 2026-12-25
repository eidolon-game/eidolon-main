"""Instant launch from rest. Keep the #208 reception untouched."""
import sys
import hashlib
from pathlib import Path
import math
import bpy
import numpy as np
from mathutils import Quaternion
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path.insert(0,str(H.parent/'UpperBody'))
import motion as upper
m=upper.prior()
SOURCE='200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4'
A='A_Taglio'
B='B_DaFermo'
ANGLES=[90,-90,45,-45,0]
def smooth(t):
    x=np.clip(t,0.,1.)
    return x**3*(10+x*(-15+x*6))
def accelerate(t):
    # A shorter acceleration phase spreads the arm swing across the flight.
    z=min(1.,max(0.,t))
    if z<.2:
        return 3.125*z*z
    if z>.8:
        return 1-3.125*(1-z)**2
    return (z-.1)/.8

def transform(f,angle):
    # Translation and orientation are inputs. Trapezoidal velocity, capped at 540°/s.
    move=max(m.Q,f)
    d,h,_=m.track(move)
    elapsed=move-m.Q
    u=min(12,elapsed)
    area=.25*u*u if u<2 else u-1 if u<=10 else 10-.25*(12-u)**2
    yaw=math.radians(angle)*area/10
    a=math.radians(angle)
    return (np.array([math.sin(a)*(d-m.D1),-math.cos(a)*(d-m.D1),h]),yaw)
def stage(s,angle):
    parent=s.objects['Spostamento esterno']
    parent.animation_data_clear()
    for i in range(8*96,8*169):
        f=i/8
        pos,yaw=transform(f,angle)
        parent.location=pos
        parent.rotation_euler.z=yaw
        parent.keyframe_insert('location',frame=f)
        parent.keyframe_insert('rotation_euler',index=2,frame=f)
    for fc in parent.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation='LINEAR'
    s.frame_set(111)
def build():
    source=H.parent/'UpperBody/KaelArms.blend'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    s,r=m.load_pilot(W.parent/'Kael.glb')
    upper.add_digits(r)
    for o in s.objects:
        o.hide_viewport=o!=r
    with bpy.data.libraries.load(str(source)) as (_,lib):
        lib.actions=[upper.B]
    base=bpy.data.actions[upper.B]
    base.use_fake_user=True
    r.animation_data.action=base
    names=[p.name for p in r.pose.bones if p.name!='Root']
    def pose(f):
        s.frame_set(int(f),subframe=f%1)
        return r.pose.bones['Pelvis'].location.copy(),{n:r.pose.bones[n].rotation_quaternion.copy() for n in names}
    start,idle=pose(162)
    for label in (A,B):
        act=base.copy()
        act.name=label
        act.use_fake_user=True
        curves={(fc.data_path.split('"')[1],fc.array_index,fc.data_path.endswith('location')):fc for fc in act.fcurves}
        for i in range(4*114):
            f=i/4
            if label==A and f>=102:
                break
            if f<=102:
                loc,q=start,idle
            else:
                land,goal=pose(f)
                u=f-102
                # Fold the knees before dropping the pelvis. Hands follow the upper arms.
                loc=start.lerp(land,smooth((u-.9)/9.6))
                _,intercept=pose(f+5*(1-smooth(u/11)))
                q={}
                for n in names:
                    part=n.split('.')[0]
                    onset,end={
                        'Thigh':(0,8.5),'Shin':(0,8.4),'Foot':(.5,8.6),
                        'Pelvis':(0,9.5),'Spine':(0,10),'Chest':(0,10.5),'Head':(.4,10.8),
                        'Arm':(0,10.1),'Forearm':(.5,10.7),'Hand':(1.0,11.1)
                    }.get(part,(1.5,11.8))
                    fraction=(u-onset)/(end-onset)
                    if part in ('Arm','Forearm','Hand','Spine','Chest','Head'):
                        q[n]=idle[n].slerp(intercept[n],accelerate(fraction))
                    else:
                        q[n]=idle[n].slerp(goal[n],smooth(fraction))
            for n in names:
                for j in range(4):
                    curves[n,j,False].keyframe_points[i].co.y=q[n][j]
            for j in range(3):
                curves['Pelvis',j,True].keyframe_points[i].co.y=loc[j]
        for fc in act.fcurves:
            fc.update()
    r.animation_data.action=bpy.data.actions[B]
    for tr in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(tr)
    for a in list(bpy.data.actions):
        if a.name not in [A,B,upper.B]:
            bpy.data.actions.remove(a)
    for o in s.objects:
        o.hide_viewport=False
    parent=bpy.data.objects.new('Spostamento esterno',None)
    s.collection.objects.link(parent)
    parent.empty_display_size=.05
    for o in list(s.objects):
        if o!=parent and not o.parent:
            o.parent=parent
    s.frame_start=96
    s.frame_end=168
    stage(s,90)
    for f,tag in [(96,'Fermo'),(102,'Q'),(114,'Raccordo'),(115,'Primo appoggio intero'),(125,'Destro'),(162,'Riposo')]:
        s.timeline_markers.new(tag,frame=f)
    bpy.context.preferences.filepaths.save_version=0
    upper.frame_model()
    r.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Direzione_R02.blend'),compress=True)
    for o in list(s.objects):
        if o not in (r,parent):
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()
