"""Mantide, interrupted XY. The continued vertical carrier is a separate visual hypothesis."""
import sys
import types
from pathlib import Path
import math
import hashlib
import bpy
import numpy as np
from mathutils import Matrix,Vector,Quaternion
from scipy.interpolate import PchipInterpolator
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path[:0]=[str(H.parent),str(W)]
import motion as m
import continuity as hero
A=m.TAKE
B='B_Centro'
MISS='Q_Lato'
CASES={B:(73.8,0,2.617),'B_Vicino':(73.2,-8,-6.505),'B_Lontano':(74.4,8,5.108)}
BASE='9349a9c48975352c18587f0208434f8e7dc066e8f413465d78c7904a8856d5f4'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def at(s,f):
    s.frame_set(int(f),subframe=f%1)
def distances(case):
    hit,yaw,_=CASES[B if case in (A,MISS) else case]
    total=1.6/(1-(hit-57)/25.2)
    return hit,total,total-.8,total-1.6,yaw
def track(f,case):
    hit,total,aim,stop,yaw=distances(case)
    x=total*min(1,max(0,(f-57)/25.2))
    z=1.8*(1-max(0,(x-1.65)/(total-1.65)))
    d=hero.track(max(86,102+f-57))[0]-hero.D1 if case==MISS else 0
    lift=hero.track(max(86,102+f-57))[1] if case==MISS else 0
    return Vector((0,-(x if case==MISS else min(stop,x)),z)),Vector((-d,-aim,lift))
def activate(s,case):
    label=B if case==A else case
    r,k=s.objects['Mantid'],s.objects['Kael']
    r.animation_data.action=bpy.data.actions[A if case==MISS else case]
    k.animation_data.action=bpy.data.actions['Kael_'+label]
    k.rotation_mode='XYZ'
    k.rotation_euler.z=-math.pi/2 if case==MISS else math.radians(180+distances(case)[-1])
    for name in ['Picchiata','Giocatore']:
        obj=s.objects[name]
        obj.animation_data.action=bpy.data.actions[name+'_'+label]
    at(s,distances(label)[0])
def insert(act,n,kind,frames,values):
    a=np.array(values)
    if kind=='rotation_quaternion':
        dots=(a[1:]*a[:-1]).sum(1)
        a[1:]*=np.cumprod(np.where(dots<0,-1.,1.))[:,None]
    for j,col in enumerate(a.T):
        path=('pose.bones["'+n+'"].' if n else '')+kind
        fc=act.fcurves.new(path,index=j,action_group=n or 'Studio')
        pts=fc.keyframe_points
        pts.add(len(frames))
        pts.foreach_set('co',np.c_[frames,col].astype('f').ravel())
        for pt in pts:
            pt.interpolation='LINEAR'
        fc.update()
def action(label,data):
    a=bpy.data.actions.new(label)
    a.use_fake_user=True
    for kind,j in [('rotation_quaternion',1),('location',2)]:
        for n in data[0][j]:
            insert(a,n,kind,[p[0] for p in data],[p[j][n] for p in data])
    return a
def arc(f,h):
    return m.smooth((f-h+3)/3.4)*m.smooth((h+4.9-f)/2.8)
def reach(f,hit,side,angle):
    flex=m.smooth((f-hit+3)/3.5)*m.smooth((87-f)/5)
    if side=='L':
        return 14*flex
    # Draw away as soon as the front edge has passed the shoulder.
    return (angle*arc(f,hit)+14*m.smooth((f-hit-1.75)/2.3)*m.smooth((87-f)/5))
def variant(s,r,case):
    hit,_,angle=CASES[case]
    old=['Root','Upper_L','Upper_R','Fold_L','Fold_R','Blade_L','Blade_R']
    r.animation_data.action=bpy.data.actions['Mantis18_Lower_095_Mantid']
    def damp(f):
        v=m.curve(f)
        rebound=m.smooth((f-80)/6)*m.smooth((119-f)/24)
        v[0]-=.12*rebound
        v[2]-=6*rebound
        return v
    solve=types.FunctionType(m.pose.__code__,dict(vars(m),curve=damp))
    warp=PchipInterpolator([86,91,hit+35,hit+49,hit+51],[86,96,151,206,208.2])
    frames=[]
    for i in range(1301):
        f=i/10
        if i%10 and f<=46 or i%2 and f<69:
            continue
        t=f if f<=86 else float(warp(min(hit+51,f)))
        q,loc=solve(t,s,r,old)
        for side in 'LR':
            n='Upper_'+side
            base=r.data.bones[n].matrix_local.to_3x3()
            change=m.rot((1,0,0),reach(f,hit,side,angle))
            # Keep each tip outside the player's cuffs as the weapons rise again.
            spread=13*m.smooth((t-144)/19)*m.smooth((201-t)/17)
            change=m.rot((0,0,1),spread*(1 if side=='R' else -1))@change
            q[n]=(base.inverted()@change.to_matrix()@base).to_quaternion()@q[n]
        frames.append((f,q,loc))
    return action(case,frames)
def response(s,k,label):
    if label==MISS:
        a=bpy.data.actions['Kael_Arms_R02_17'].copy()
        a.name='Kael_'+MISS
        a.use_fake_user=True
        for fc in a.fcurves:
            val=fc.evaluate(86)
            for pt in fc.keyframe_points:
                pt.co.x-=45
                if pt.co.x<41:
                    pt.co.y=val
            fc.update()
        return a
    hit=CASES[label][0]
    bones=k.pose.bones
    rest={p.name:p.head_local.copy() for p in k.data.bones}
    bases={p.name:p.matrix_local.to_3x3() for p in k.data.bones}
    k.animation_data.action=bpy.data.actions['B_Kael_Recoil']
    frames=[]
    for i in range(4*174+1):
        f=i/4
        if i%4 and (f<hit-1 or f>hit+52):
            continue
        at(s,97+min(0,f-hit))
        basis={p.name:p.matrix.to_3x3()@bases[p.name].inverted() for p in bones}
        time=f-hit
        def pulse(start,peak,end):
            return m.smooth((time-start)/(peak-start))*m.smooth((end-time)/(end-peak))
        force=pulse(1.5,8,37)
        delay=pulse(3,12,43)
        brace=pulse(3,13,39)
        offset=Vector((.045*force,.085*force,-.116*brace-.025*force))
        R=basis.copy()
        for n,w,t in [('Pelvis',.12,force),('Spine',.65,force),('Chest',1,force),('Head',.82,delay)]:
            R[n]=hero.rot('X',-13*w*t)@hero.rot('Z',-21*w*t)@hero.rot('Y',6*w*t)@basis[n]
        pelvis=bones['Pelvis'].head+offset
        for tag,sign in [('L',1),('R',-1)]:
            thigh,shin,foot=[n+'.'+tag for n in ('Thigh','Shin','Foot')]
            hip=pelvis+R['Pelvis']@(rest[thigh]-rest['Pelvis'])
            ankle=bones[foot].head
            a,c=rest[shin]-rest[thigh],rest[foot]-rest[shin]
            vec=ankle-hip
            u=vec.normalized()
            pole=Vector((sign*.21*brace,-1,0))
            pole=(pole-u*pole.dot(u)).normalized()
            x=(vec.length_squared+a.length_squared-c.length_squared)/(2*vec.length)
            assert x<a.length,(f,x,a.length)
            knee=hip+u*x+pole*math.sqrt(a.length_squared-x*x)
            R[thigh]=a.rotation_difference(knee-hip).to_matrix()
            R[shin]=c.rotation_difference(ankle-knee).to_matrix()
            for part,start,swing in [('Arm',2,14),('Forearm',2.8,-25),('Hand',3.3,-29)]:
                n=part+'.'+tag
                amt=pulse(start,10+start,42+start)
                R[n]=hero.rot('Z',-10*amt)@hero.rot('Y',-sign*18*amt)@hero.rot('X',swing*amt)@basis[n]
        q={}
        for p in bones:
            n=p.name
            if n=='Root':
                continue
            q[n]=(bases[n].inverted()@R[p.parent.name].transposed()@R[n]@bases[n]).to_quaternion()
        frames.append((f,q,{'Pelvis':bases['Pelvis'].inverted()@(pelvis-rest['Pelvis'])}))
    return action('Kael_'+label,frames)
def build():
    assert sha(H.parent/'Mantis.blend')==BASE
    assert sha(W/'KaelArms.blend')=='200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4'
    assert sha(W/'Hit.blend')=='e7a6abcf3fa35d1219d3d8371b1171619e7f46bdf808d898d99d4cd6293fbb72'
    s,k=hero.load_pilot(W.parent/'Kael.glb')
    player=list(s.objects)
    for t in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(t)
    with bpy.data.libraries.load(str(H.parent/'Mantis.blend')) as (_,lib):
        lib.objects=['Mantid','Mantis18']
        lib.actions=[A,'Mantis18_Lower_095_Mantid']
    for o in lib.objects:
        s.collection.objects.link(o)
    with bpy.data.libraries.load(str(W/'Hit.blend')) as (_,lib):
        lib.actions=['B_Kael_Recoil']
    with bpy.data.libraries.load(str(W/'KaelArms.blend')) as (_,lib):
        lib.actions=['Kael_Arms_R02_17']
    r=s.objects['Mantid']
    for o in s.objects:
        o.hide_viewport=o.type=='MESH'
    carriers=[]
    for name,group in [('Picchiata',[r,s.objects['Mantis18']]),('Giocatore',player)]:
        t=bpy.data.objects.new(name,None)
        s.collection.objects.link(t)
        t.animation_data_create()
        t.empty_display_size=.05
        for o in group:
            if not o.parent:
                o.parent=t
        carriers.append(t)
    keep=[A]
    bpy.data.actions[A].use_fake_user=True
    for case in [*CASES,MISS]:
        if case!=MISS:
            keep.append(variant(s,r,case).name)
        keep.append(response(s,k,case).name)
        for j,t in enumerate(carriers):
            a=bpy.data.actions.new(t.name+'_'+case)
            a.use_fake_user=True
            keep.append(a.name)
            times=np.arange(2121)/10
            insert(a,'','location',times,[track(f,case)[j] for f in times])
    for o in s.objects:
        o.hide_viewport=False
    activate(s,B)
    for a in list(bpy.data.actions):
        if a.name not in keep:
            bpy.data.actions.remove(a)
    for f,tag in [(0,'Carico'),(57,'Picchiata'),(74,'Stop XY a 73,8'),(76,'Spalla'),(83,'Suolo ipotizzato'),(125,'Fine recupero breve'),(209,'Fine mancato')]:
        s.timeline_markers.new(tag,frame=f)
    s.frame_start=0
    s.frame_end=212
    s.frame_set(76)
    r.hide_set(True);k.hide_set(True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Mantide_Kael.blend'),compress=True)
    for o in player:
        if o!=k:
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()
