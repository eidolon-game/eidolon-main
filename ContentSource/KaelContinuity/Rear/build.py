"""Rear launches from Direction. The actor is still turning at first contact."""
import sys
import math
from pathlib import Path
import hashlib
import bpy
import numpy as np
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path.insert(0,str(H.parent/'UpperBody'))
import motion as upper
m=upper.prior()
SOURCE='3df92cf2f8bf676c922b92afeb5800c1e60e573e37f2113a4577e402930b848f'
A='B_DaFermo'
B='B_180'
CASES={B:180,'B_135':135,'B_135_opposto':-135,'B_180_opposto':-180}
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def at(s,f):
    s.frame_set(int(f),subframe=f%1)
def yaw(f,a):
    # Two frames of acceleration and braking around a constant-rate turn.
    t=max(0,f-102)
    n=abs(a)/9
    area=.25*t*t if t<2 else t-1 if t<n else n-.25*max(0,n+2-t)**2
    return math.copysign(9*area,a)
def track(f,a):
    y,z,_=m.track(max(102,f))
    return m.rot('Z',a)@Vector((0,m.D1-y,z)),math.radians(yaw(f,a))
def activate(s,label,control=False):
    r=s.objects['Kael']
    r.animation_data.action=bpy.data.actions[A if control else label]
    r.parent.animation_data.action=bpy.data.actions['Moto_'+label]
    at(s,115)
def solve(rest,rot,hip,tag,lead,f,remaining,a,sign):
    thigh,shin,foot=[n+'.'+tag for n in ('Thigh','Shin','Foot')]
    slot='L' if lead else 'R'
    dist,clear,pitch,width=m.foot(f,slot)
    transition=m.ease((f-123)/15)
    angle=-.36*(a-yaw(m.LAND,a))*(1-transition) if lead else 0
    if not lead:
        dist+=.115*abs(a-yaw(m.LAND,a))/80*m.ease((124-f)/8)
    pivot=m.fulcrum(f,slot,pitch)
    R=m.rot('Z',angle)
    sole=Vector((rest[foot].x,pivot,0))
    rot[foot]=R@m.rot('X',pitch)
    ankle=Vector((sign*width,-dist,clear))+R@Vector((0,pivot,0))+rot[foot]@(rest[foot]-sole)
    upper,lower=rest[shin]-rest[thigh],rest[foot]-rest[shin]
    axis=ankle-hip
    length=axis.length
    assert length<upper.length+lower.length,(a,f,tag,length,upper.length+lower.length)
    u=axis.normalized()
    pole=m.rot('Z',-.38*remaining)@Vector((sign*.18*m.ease((162-f)/14),-1,0))
    pole=(pole-u*pole.dot(u)).normalized()
    along=(upper.length_squared-lower.length_squared+length**2)/(2*length)
    knee=hip+u*along+pole*math.sqrt(upper.length_squared-along**2)
    rot[thigh]=upper.rotation_difference(knee-hip).to_matrix()
    rot[shin]=lower.rotation_difference(ankle-knee).to_matrix()
def variant(s,r,rest,basis,label,a):
    side=1 if a>0 else -1
    act=bpy.data.actions[A].copy()
    act.name=label
    act.use_fake_user=True
    curves={(fc.data_path.split('"')[1],fc.array_index,fc.data_path.endswith('location')):fc for fc in act.fcurves}
    bones=r.pose.bones
    prev={}
    extra=[]
    # Unload the departing foot in world space before the shoe follows the launch.
    at(s,102)
    start={u:bones['Foot.'+u].head.copy() for u in 'LR'}
    for j in range(1,48):
        f=102+j/16
        at(s,f)
        translation,turn=track(f,a)
        T=Matrix.Rotation(-turn,3,'Z')
        lag=(1-m.ease((f-102.125)/2.875))*(1 if j<3 else 2/j)
        for tag in 'LR':
            names=['Thigh.'+tag,'Shin.'+tag,'Foot.'+tag]
            root,joint,end=[bones[n].head.copy() for n in names]
            target=T@(start[tag]-translation)
            target.z=end.z
            target=end.lerp(target,lag)
            axis=target-root
            u=axis.normalized()
            base_axis=(end-root).normalized()
            pole=(joint-root)-base_axis*(joint-root).dot(base_axis)
            pole=(pole-u*pole.dot(u)).normalized()
            leg=joint-root
            shin=end-joint
            along=(leg.length_squared-shin.length_squared+axis.length_squared)/(2*axis.length)
            assert along<leg.length
            knee=root+u*along+pole*math.sqrt(leg.length_squared-along*along)
            upper=leg.rotation_difference(knee-root).to_matrix()
            lower=shin.rotation_difference(target-knee).to_matrix()
            parent=Matrix.Identity(3)
            for n,change in zip(names,[upper,lower,Matrix.Rotation(-turn*lag,3,'Z')]):
                old=bones[n].matrix.to_3x3()
                q=bones[n].rotation_quaternion@(old.inverted()@parent.transposed()@change@old).to_quaternion()
                for axis in range(4):
                    curve=curves[n,axis,False]
                    if j%4:
                        extra.append((curve,f,q[axis]))
                    else:
                        curve.keyframe_points[408+j//4].co.y=q[axis]
                parent=change
    for i in range(8*105,8*162):
        f=i/8
        if i%2 and not 113.5<f<125.5:
            continue
        def put(curve,value):
            if i%2:
                extra.append((curve,f,value))
            else:
                curve.keyframe_points[i//2].co.y=value
        at(s,f)
        remaining=float(np.clip(a-yaw(f,a),-83,83))
        gain=m.ease((f-105)/8.5)
        height,x,y,twist=m.body(f)[:4]
        pelvis=Vector((x*side,-y,height))
        # Orient the hips before the shoulders finish following through.
        delta=bones['Pelvis'].matrix.to_3x3()@basis['Pelvis'].inverted()
        rot={'Pelvis':m.rot('Z',-.62*remaining+(side-1)*twist)@delta}
        for tag,sign in [('L',1),('R',-1)]:
            hip=pelvis+rot['Pelvis']@(rest['Thigh.'+tag]-rest['Pelvis'])
            solve(rest,rot,hip,tag,sign==side,f,remaining,a,sign)
        if a==180 and 106<f<118 and i%2==0:
            n='Arm.L'
            flare=9*m.ease((f-106)/5)*m.ease((118-f)/5)
            q=(basis['Arm.L'].inverted()@m.rot('Y',-flare)@basis['Arm.L']).to_quaternion()@bones[n].rotation_quaternion
            for j in range(4):
                put(curves[n,j,False],q[j])
        actor=m.rot('Z',remaining)
        for n in rot:
            original=bones[n].rotation_quaternion.copy()
            parent=actor.transposed() if n=='Pelvis' else rot[bones[n].parent.name]
            q=(basis[n].inverted()@parent.transposed()@rot[n]@basis[n]).to_quaternion()
            q=original.slerp(q,gain)
            if q.dot(prev.get(n,original))<0:
                q.negate()
            prev[n]=q
            for j in range(4):
                put(curves[n,j,False],q[j])
        loc=bones['Pelvis'].location.lerp(basis['Pelvis'].inverted()@(actor@pelvis-rest['Pelvis']),gain)
        for j in range(3):
            put(curves['Pelvis',j,True],loc[j])
    for fc,f,value in extra:
        pt=fc.keyframe_points.insert(f,value,options={'FAST'})
        pt.interpolation='LINEAR'
    for fc in act.fcurves:
        fc.update()
def build():
    source=H.parent/'Direction/studio.blend'
    assert sha(source)==SOURCE
    s,r=m.load_pilot(W.parent/'Kael.glb')
    upper.add_digits(r)
    for o in s.objects:
        o.hide_viewport=o!=r
    for t in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(t)
    with bpy.data.libraries.load(str(source)) as (_,lib):
        lib.actions=[A]
    r.animation_data.action=bpy.data.actions[A]
    bpy.data.actions[A].use_fake_user=True
    for act in list(bpy.data.actions):
        if act.name!=A:
            bpy.data.actions.remove(act)
    rest={b.name:b.head_local.copy() for b in r.data.bones}
    basis={b.name:b.matrix_local.to_3x3() for b in r.data.bones}
    parent=bpy.data.objects.new('Moto esterno',None)
    s.collection.objects.link(parent)
    parent.empty_display_size=.05
    for o in list(s.objects):
        if o!=parent and not o.parent:
            o.parent=parent
    parent.animation_data_create()
    for label,a in CASES.items():
        variant(s,r,rest,basis,label,a)
        path=bpy.data.actions.new('Moto_'+label)
        path.use_fake_user=True
        parent.animation_data.action=path
        for i in range(96*16,168*16+1):
            parent.location,parent.rotation_euler.z=track(i/16,a)
            parent.keyframe_insert('location',frame=i/16)
            parent.keyframe_insert('rotation_euler',index=2,frame=i/16)
        for fc in path.fcurves:
            for pt in fc.keyframe_points:
                pt.interpolation='LINEAR'
    for o in s.objects:
        o.hide_viewport=False
    activate(s,B)
    s.frame_start=96
    s.frame_end=168
    for f,tag in [(102,'Q'),(115,'Primo appoggio intero'),(124,'Fine giro'),(125,'Secondo appoggio'),(162,'Riposo')]:
        s.timeline_markers.new(tag,frame=f)
    s.frame_set(115)
    bpy.context.preferences.filepaths.save_version=0
    upper.frame_model()
    r.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Retro_R02.blend'),compress=True)
    for o in list(s.objects):
        if o not in [r,parent]:
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()
