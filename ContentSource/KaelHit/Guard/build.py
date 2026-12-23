"""Resist a non-lethal bite in place. The damage outcome is an input."""
import sys
import types
from pathlib import Path
import importlib.util
import bpy
import numpy as np
from mathutils import Quaternion
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
def load(key,file):
    spec=importlib.util.spec_from_file_location(key,file)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj
reach=load('reach',H.parent/'Reach/build.py')
m=reach.m
upper=load('digits',W/'UpperBody/motion.py')
A='A_SenzaGuardia'
B='B_Guardia'
DRY='B_Esaurito'
OFF='B_Rilascio'
HOLD='B_Tenuta'
LATE='B_UltimoIstante'
CASES=[A,B,DRY,OFF,HOLD,LATE]
SOURCE='96c916b2e36606bfbd7666134244eff2a51556b4f52f161e9dab8071f39e14b1'
def weight(label,f):
    if label==A:
        return 0.
    up=reach.ease((f-(95 if label==LATE else 66))/20)
    end={B:127,DRY:97,OFF:80,HOLD:200,LATE:127}[label]
    return up*reach.ease((end+(16 if label==OFF else 20)-f)/(16 if label==OFF else 20))
def response(label,f):
    g=weight(label,f)
    idle=np.array([.50,1.8,4.1,3,-.6,9,-7,1,32,-3,-37,-27,70,69,7])
    if label in (B,HOLD,LATE):
        # The pelvis takes the strain before the upper arms and wrists.
        pull=reach.ease((f-97)/6)*reach.ease((120-f)/17)
        fore=reach.ease((f-99)/7)*reach.ease((126-f)/20)
        return (idle*g+pull*np.array([-3.5,2.4,3.8,3,1,-7,-4,-3,-5,2,0,0,0,0,0])
                +fore*np.array([0,0,0,0,0,0,0,0,0,0,8,-2,9,5,5]))
    return idle*g+m.response(np.clip(f,97,165))*(1-g if f>97 and label==DRY else 1)
def selection(started,stop,stamina):
    if started is None:
        return A
    if stop is not None and stop<=97:
        return OFF
    if stamina<12:
        return DRY
    if started==95:
        return LATE
    return B if stop is not None else HOLD
class Body(dict):
    def __iter__(self):
        return iter(self.values())
def build():
    assert reach.sha(H.parent/'Reach/studio.blend')==SOURCE
    s,k,c=reach.setup()
    with bpy.data.libraries.load(str(H.parent/'Reach/studio.blend')) as (_,lib):
        lib.actions=[reach.name(*x) for x in reach.CASES]
    c.animation_data.action=bpy.data.actions[reach.name(1.30,0)]
    orig=[b.name for b in k.data.bones]
    upper.add_digits(k)
    for o in s.objects:
        o.hide_viewport=o not in (k,c)
    body=Body({name:k.pose.bones[name] for name in orig})
    bases={b.name:b.matrix_local.to_3x3() for b in k.data.bones}
    rest={b.name:b.head_local.copy() for b in k.data.bones}
    start={};finish={}
    for side in 'LR':
        start.update(upper.hand_pose(162,side,bases,m.rot))
        finish.update(upper.hand_pose(0,side,bases,m.rot))
    times=np.arange(4*64,4*172+1)/4
    for label in CASES:
        def curve(f):
            return response(label,f)
        withdraw=m.withdraw if label in [A,OFF,DRY] else lambda f: (0,0,0,0)
        solve=types.FunctionType(m.reaction.__code__,dict(vars(m),response=curve,withdraw=withdraw))
        k.animation_data.action=bpy.data.actions['Idle_Kael']
        samples=[]
        for f in times:
            s.frame_set(int(f),subframe=f%1)
            if (label==LATE and f<=95) or (label==A and f<=97) or (f>=165 and label!=HOLD) or f<=66 or (label==OFF and 96<=f<=97):
                loc=body['Pelvis'].location.copy()
                q={b.name:b.rotation_quaternion.copy() for b in body if b.name!='Root'}
            else:
                loc,q=solve(f,body,rest)
            for i,n in enumerate(start):
                amount=weight(label,f-(i%15)//3*.48)
                q[n]=start[n].slerp(finish[n],amount)
            samples.append((loc,q))
        act=bpy.data.actions.new(label)
        act.use_fake_user=True
        for n in samples[0][1]:
            upper.insert(act,n,[q[n] for _,q in samples])
        for j in range(3):
            fc=act.fcurves.new('pose.bones["Pelvis"].location',index=j,action_group='Pelvis')
            pts=fc.keyframe_points
            pts.add(len(times))
            pts.foreach_set('co',np.c_[times-64,[loc[j] for loc,_ in samples]].astype('f').ravel())
            for pt in pts:
                pt.interpolation='LINEAR'
        for fc in act.fcurves:
            for pt in fc.keyframe_points:
                pt.co.x+=64
            fc.update()
    k.animation_data.action=bpy.data.actions[B]
    for o in s.objects:
        o.hide_viewport=False
    for track in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(track)
    for act in list(bpy.data.actions):
        if act.name not in CASES+[reach.name(*x) for x in reach.CASES]:
            bpy.data.actions.remove(act)
        else:
            act.use_fake_user=True
    for f,tag in [(66,'F'),(86,'Guardia'),(97,'Morso'),(103,'Peso'),(127,'Rilascio'),(147,'Rientro')]:
        s.timeline_markers.new(tag,frame=f)
    s.frame_start=64
    s.frame_set(103)
    k.hide_set(True);c.hide_set(True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Guardia_R02.blend'),compress=True)
    for o in list(s.objects):
        if o not in [s.objects['Crawler'],k,c]:
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()
