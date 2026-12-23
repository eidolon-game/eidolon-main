"""Land(true) and non-lethal recoil. Geometry calibration in a separate pass."""
import sys
import types
from pathlib import Path
import math
import hashlib
import bpy
import numpy as np
from mathutils import Matrix,Vector
from scipy.interpolate import PchipInterpolator
import importlib.util
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path[:0]=[str(H.parent),str(W)]
def module(key,path):
    spec=importlib.util.spec_from_file_location(key,path)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj
wall=module('stone',H.parent/'Land/build.py')
import continuity as hero
m=wall.m
A=wall.A
B='B_Centro'
MISS='Q_Lato'
HIT='B_Kael_Recoil'
CASES={B:(55.8,0,.60067),'B_Anticipo':(54.6,-7,.61121),'B_Tardi':(57,7,.58587)}
def shift(f):
    return .15*m.smooth((f-13)/29)
def sidestep(s,k,act,yaw):
    # Local offset of each ankle cancels carriage travel until that foot lifts.
    k.animation_data.action=act
    bones=k.pose.bones
    inv=Matrix.Rotation(math.radians(-180-yaw),3,'Z')
    basis={p.name:p.bone.matrix_local.to_3x3() for p in bones}
    bank=PchipInterpolator([0,5,14,24,34,41,49,52,53],[0,0,-.061,-.036,.067,.053,.005,0,0])
    sink=PchipInterpolator([0,4,13,20,28,37,44,52,53],[0,0,.022,.021,.047,.022,.024,0,0])
    keys={}
    for i in range(531):
        f=i/10
        wall.at(s,f)
        stretch=inv@Vector((float(bank(f)),0,-float(sink(f))))
        R={p.name:p.matrix.to_3x3()@basis[p.name].inverted() for p in bones}
        step=shift(f)
        for tag,start,end in [('R',12,29),('L',32,49)]:
            thigh,shin,foot=[n+'.'+tag for n in ('Thigh','Shin','Foot')]
            hip=bones[thigh].head+stretch
            h=max(0,min(1,(f-start)/(end-start)))
            slide=.15*m.smooth((f-start-1.6)/(end-start-3.2))
            rise=.045*math.sin(math.pi*h)**2
            ankle=bones[foot].head+inv@Vector((slide-step,0,rise))
            upper=bones[shin].head-bones[thigh].head
            lower=bones[foot].head-bones[shin].head
            line=ankle-hip
            axis=line.normalized()
            pole=Vector((0,-1,0))
            pole=(pole-axis*pole.dot(axis)).normalized()
            a=(line.length_squared+upper.length_squared-lower.length_squared)/(2*line.length)
            assert a<upper.length,(f,tag,a,upper.length)
            knee=hip+axis*a+pole*math.sqrt(upper.length_squared-a*a)
            # Swing around the original axes. Keep the rig's ankle orientation.
            t=upper.rotation_difference(knee-hip).to_matrix()@R[thigh]
            u=lower.rotation_difference(ankle-knee).to_matrix()@R[shin]
            damp=m.smooth(f/4)*m.smooth(53-f)
            for name,rotation in [(thigh,t),(shin,u)]:
                R[name]=R[name].to_quaternion().slerp(rotation.to_quaternion(),damp).to_matrix()
        for name in ('Chest','Head','Arm.L','Arm.R','Forearm.L','Forearm.R','Hand.L','Hand.R'):
            direction=1 if name.endswith('.L') else -1
            if name in ('Chest','Head'):
                angle=-float(bank(f))*(1.3 if name=='Chest' else .5)
            else:
                angle=-direction*.13*(m.smooth((f-6)/12)*m.smooth((53-f)/18))
            R[name]=Matrix.Rotation(angle,3,'Y')@R[name]
        for name in ('Thigh.L','Thigh.R','Shin.L','Shin.R','Foot.L','Foot.R','Chest','Head',
                     'Arm.L','Arm.R','Forearm.L','Forearm.R','Hand.L','Hand.R'):
            mat=basis[name].inverted()@R[bones[name].parent.name].transposed()@R[name]@basis[name]
            keys.setdefault((name,'rotation_quaternion'),[]).append(mat.to_quaternion())
        keys.setdefault(('Pelvis','location'),[]).append(bones['Pelvis'].location+basis['Pelvis'].inverted()@stretch)
    for (name,channel),values in keys.items():
        path='pose.bones["'+name+'"].'+channel
        curves=[act.fcurves.find(path,index=i) for i in range(len(values[0]))]
        tail=[j for j,p in enumerate(curves[0].keyframe_points) if p.co.x>53]
        frames=[i/10 for i in range(531)]+[curves[0].keyframe_points[j].co.x for j in tail]
        stream=[tuple(v) for v in values]+[[fc.keyframe_points[j].co.y for fc in curves] for j in tail]
        for fc in curves:
            act.fcurves.remove(fc)
        wall.insert(act,name,channel,frames,stream)
def recover(f,hit):
    elapsed=f-hit
    if elapsed<=0:
        return f,0.
    # Absorb sooner after the sweep. Settle the idle by 650 ms from Land.
    warp=PchipInterpolator([hit,hit+.6,hit+3.4,hit+9,hit+29,hit+38,hit+39],[hit,hit+.64,62.4,71,112,138,139.2])
    t=float(warp(min(hit+39,f))) if elapsed<39 else min(144,139.2+elapsed-39)
    recoil=.028*m.smooth(elapsed/3.8)*m.smooth((hit+34-f)/20)
    return t,recoil
def travel(f,phase):
    return min(m.distance(f),m.distance(phase))
def hero_matrix(f,case):
    hit,yaw,depth=CASES[case] if case!=MISS else CASES[B]
    result=Matrix.Rotation(math.radians(180+yaw),4,'Z')
    result.translation=(shift(f),-m.distance(hit)-depth,0)
    if case==MISS:
        d,z,_=hero.track(max(86,62+f))
        result=Matrix.Rotation(-math.pi/2,4,'Z')
        result.translation=(-(d-hero.D1),-m.distance(hit)-depth,z)
    return result
def target(s,k):
    surfaces=[]
    for o in s.objects:
        if o.type!='MESH' or o.find_armature()!=k:
            continue
        v=coords(o)
        if v[:,2].min()>.72:
            continue
        tri=np.array([p.vertices[:] for p in o.data.polygons])
        mask=v[tri,2].min(1)<.72
        ids,remap=np.unique(tri[mask].ravel(),return_inverse=True)
        surfaces.append((o,ids,remap.reshape(-1,3)))
    return surfaces
def coords(o):
    v=np.empty(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
def activate(s,case):
    rig=s.objects['TickRig']
    k=s.objects['Kael']
    miss=case==MISS
    label=B if case in (A,MISS) else case
    hit,yaw,depth=CASES[label]
    rig.animation_data.action=bpy.data.actions[A if miss else case]
    k.animation_data.action=bpy.data.actions[MISS if miss else 'Kael_'+label]
    k.rotation_mode='XYZ'
    k.rotation_euler.z=-math.pi/2 if miss else math.radians(180+yaw)
    k.location=hero_matrix(0,label).translation
    for name in ['Traiettoria','Corsa']:
        t=s.objects[name]
        t.animation_data.action=bpy.data.actions[name+('_'+MISS if miss else '_'+label)]
    wall.at(s,hit)
def build():
    assert wall.digest(H.parent/'Tick.blend')==wall.BASE
    assert wall.digest(W/'Hit.blend')=='e7a6abcf3fa35d1219d3d8371b1171619e7f46bdf808d898d99d4cd6293fbb72'
    assert wall.digest(W/'KaelArms.blend')=='200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4'
    s,k=hero.load_pilot(W.parent/'Kael.glb')
    s.frame_end=144
    player=list(s.objects)
    with bpy.data.libraries.load(str(H.parent/'Tick.blend')) as (_,lib):
        lib.objects=['TickRig','SK_OssuaryTick_S06']
    for obj in lib.objects:
        s.collection.objects.link(obj)
    rig=s.objects['TickRig']
    enemy=s.objects['SK_OssuaryTick_S06']
    assert enemy.find_armature()==rig
    for o in s.objects:
        o.hide_viewport=o.type=='MESH'
    for tr in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(tr)
    with bpy.data.libraries.load(str(W/'Hit.blend')) as (_,lib):
        lib.actions=[HIT]
    with bpy.data.libraries.load(str(W/'KaelArms.blend')) as (_,lib):
        lib.actions=['Kael_Arms_R02_17']
    carrier={}
    for name,group in [('Traiettoria',[rig,enemy]),('Corsa',player)]:
        t=bpy.data.objects.new(name,None)
        s.collection.objects.link(t)
        t.empty_display_size=.05
        t.animation_data_create()
        carrier[name]=t
        for o in group:
            if not o.parent:
                o.parent=t
    bpy.data.actions[A].use_fake_user=True
    variant=types.FunctionType(wall.variant.__code__,dict(vars(wall),alarm=recover))
    keep=[A]
    for label in [*CASES,MISS]:
        miss=label==MISS
        hit,yaw,depth=CASES[B if miss else label]
        if not miss:
            variant(s,rig,hit,label)
            keep.append(label)
        source=bpy.data.actions['Kael_Arms_R02_17' if miss else HIT]
        act=source.copy()
        act.name=MISS if miss else 'Kael_'+label
        keep.append(act.name)
        act.use_fake_user=True
        for fc in act.fcurves:
            for pt in fc.keyframe_points:
                pt.co.x-=62 if miss else 97-hit
            if miss:
                for pt in fc.keyframe_points:
                    if pt.co.x<24:
                        pt.co.y=fc.evaluate(24)
            fc.update()
        if not miss:
            sidestep(s,k,act,yaw)
        for name,t in carrier.items():
            action=bpy.data.actions.new(name+'_'+label)
            t.animation_data.action=action
            action.use_fake_user=True
            keep.append(action.name)
            for i in range(144*10+1):
                f=i/10
                if name=='Traiettoria':
                    t.location=(0,-travel(f,m.LAND if miss else hit),0)
                else:
                    t.location=hero_matrix(f,label).translation-hero_matrix(0,B if miss else label).translation
                t.keyframe_insert('location',frame=f)
            for fc in action.fcurves:
                for pt in fc.keyframe_points:
                    pt.interpolation='LINEAR'
    for o in s.objects:
        o.hide_viewport=False
    activate(s,B)
    for act in list(bpy.data.actions):
        if act.name not in keep:
            bpy.data.actions.remove(act)
    for f,tag in [(0,'Carico'),(39,'Balzo'),(56,'Land a 55,8'),(62,'Appoggi'),(95,'Ready'),(124,'Riposo Kael')]:
        s.timeline_markers.new(tag,frame=f)
    s.frame_start=0
    s.frame_set(62)
    bpy.context.preferences.filepaths.save_version=0
    rig.hide_set(True);k.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Zecca_Kael.blend'),compress=True)
    for o in player:
        if o!=k:
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()
