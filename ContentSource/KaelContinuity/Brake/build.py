"""Rebase three interruptions at the same launch instant for comparison."""
from pathlib import Path
import math
import sys
import bpy
import numpy as np
import importlib.util
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
spec=importlib.util.spec_from_file_location('direction',H.parent/'Direction/build.py')
d=importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
m,upper=d.m,d.upper
REF=H.parent/'UpperBody/KaelArms.blend'
PHASES=[78,73,83]
A='A_Taglio_78'
def name(phase):
    return 'B_Freno_'+str(phase)
def track(f,phase):
    if f<=102:
        x,h,speed=m.track(f-102+phase)
        return x-m.track(phase)[0],h,speed
    x,h,speed=m.track(f)
    return x-m.D1,h,speed
def stage(s,phase):
    parent=s.objects['Spostamento esterno']
    parent.animation_data_clear()
    for i in range(90*8,168*8+1):
        f=i/8
        travel,height,_=track(f,phase)
        parent.location=(0,-travel,height)
        parent.keyframe_insert('location',frame=f)
    for fc in parent.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation='LINEAR'
    s.frame_set(106)

def create():
    assert d.hashlib.sha256(REF.read_bytes()).hexdigest()==d.SOURCE
    s,r=m.load_pilot(W.parent/'Kael.glb')
    upper.add_digits(r)
    for o in s.objects:
        o.hide_viewport=o!=r
    with bpy.data.libraries.load(str(REF)) as (_,lib):
        lib.actions=[upper.B]
    base=bpy.data.actions[upper.B]
    r.animation_data.action=base
    names=[p.name for p in r.pose.bones if p.name!='Root']
    def pose(f):
        s.frame_set(int(f),subframe=f%1)
        return r.pose.bones['Pelvis'].location.copy(),{n:r.pose.bones[n].rotation_quaternion.copy() for n in names}
    for phase in PHASES:
        act=base.copy()
        act.name=name(phase)
        act.use_fake_user=True
        for fc,old in zip(act.fcurves,base.fcurves):
            points=fc.keyframe_points
            source=old.keyframe_points
            for i in range(102*4+1):
                points[i].co.y=source[max(0,i+(phase-102)*4)].co.y
            fc.update()
        if phase==78:
            abrupt=act.copy()
            abrupt.name=A
            abrupt.use_fake_user=True
            for fc,old in zip(abrupt.fcurves,base.fcurves):
                fc.keyframe_points[408].co.y=old.keyframe_points[408].co.y
                fc.update()
        curves={(fc.data_path.split('"')[1],fc.array_index,fc.data_path.endswith('location')):fc for fc in act.fcurves}
        for i in range(409,456):
            f=i*.25
            u=f-102
            # Keep the first derivative of the incoming swing, then damp the reference.
            incoming,src=pose(phase+2.25*(1-math.exp(-u/2.25)))
            dst,goal=pose(f)
            _,intercept=pose(f+5*(1-d.smooth(u/11)))
            loc=incoming.lerp(dst,d.smooth((u-.8)/9.6))
            for n in names:
                part=n.split('.')[0]
                if part in ('Thigh','Shin','Foot','Pelvis'):
                    t=d.smooth(u/(9.25 if part=='Pelvis' else 8.6))
                    q=src[n].slerp(goal[n],t)
                else:
                    onset={'Forearm':.4,'Hand':.85}.get(part,0 if part in ('Arm','Spine','Chest','Head') else 1.1)
                    t=d.accelerate((u-onset)/10.7)
                    q=src[n].slerp(intercept[n],t)
                for j in range(4):
                    curves[n,j,False].keyframe_points[i].co.y=q[j]
            for j in range(3):
                curves['Pelvis',j,True].keyframe_points[i].co.y=loc[j]
        for fc in act.fcurves:
            fc.update()
    r.animation_data.action=bpy.data.actions[name(78)]
    for tr in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(tr)
    for act in list(bpy.data.actions):
        if act.name not in [A]+[name(p) for p in PHASES]:
            bpy.data.actions.remove(act)
    parent=bpy.data.objects.new('Spostamento esterno',None)
    s.collection.objects.link(parent)
    parent.empty_display_size=.04
    for o in list(s.objects):
        o.hide_viewport=False
        if o!=parent and not o.parent:
            o.parent=parent
    s.frame_start,s.frame_end=90,168
    stage(s,78)
    for f,tag in [(96,'Freno su F78'),(102,'Q'),(114,'Raccordo'),(115,'Primo appoggio intero'),(162,'Riposo')]:
        s.timeline_markers.new(tag,frame=f)
    upper.frame_model()
    r.hide_set(True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Freno_R02.blend'),compress=True)
    for o in list(s.objects):
        if o not in (r,parent):
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    create()

def inspect_case(phase):
    assert phase in PHASES
    s=bpy.context.scene
    s.objects['Kael'].animation_data.action=bpy.data.actions[name(phase)]
    stage(s,phase)
