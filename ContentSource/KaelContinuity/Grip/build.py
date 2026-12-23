"""Study a reversible hand-off against #115. All target positions in metres."""
import sys
import hashlib
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector,Matrix
from scipy.interpolate import CubicSpline
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path[:0]=[str(H.parent/'Wall'),str(H.parent/'UpperBody')]
import importlib.util
spec=importlib.util.spec_from_file_location("wall",H.parent/"Wall/build.py")
wall=importlib.util.module_from_spec(spec)
spec.loader.exec_module(wall)
ik,rot,smooth=wall.ik,wall.rot,wall.smooth
import motion as m
MODEL='0a13146b06a84069ce42aa4d5371b2740f8ae306d8cd7c79fe63809997804dff'
A='A_Riposo'
B='B_Presa'
END=108
CASES={A:(0,0),B:(0,0),'B_Vicino':(.024,-5),'B_Lontano':(-.024,5),'B_Interrotto':(0,0),'B_Mancato':(0,0)}
# In the rest frame of the right hand, proximal to distal. Measured on R02.
CENTER=Vector((-.330442,-.083063,.798733))
AXIS=rot('Z',7.709)@rot('X',89.861)@rot('Z',87.255)
THUMB=(-9.806,12.154,-6.372,7.74,6.993)
FLEX=[(7.792,71.996,41.008,-3.199),(20.800,70.793,36.295,.586),(20.998,61.351,39.756,.120),(2.191,56.310,32.820,-1.432)]
def fingers(f,dist,abort,miss):
    opening=smooth(dist/.024)
    opposition=smooth((f-20)/9)*smooth((88-f)/7)
    if abort:
        opposition*=smooth((30-f)/8)
    if miss:
        opposition=0
    a,b,c,d,e=THUMB
    result=[rot('Z',a)@rot('X',b)@rot('Y',c-12*opening-2*(1-opposition)),rot('X',d*opposition),rot('X',e*opposition)]
    for i,(a,b,c,spread) in enumerate(FLEX):
        for j,angle in enumerate([a,b,c]):
            # Little and ring finger start taking the load first.
            t=smooth((f-16-(3-i)*.8-j*.7)/9)*smooth((92-f-i*.7-j*.6)/8)
            if abort:
                t*=smooth((30-f)/8)
            if miss:
                t=0
            rad=np.radians(angle*t-(0 if j else (24,16,12,10)[i]*opening))
            result.append(rot('Z',spread*t if not j else 0)@Matrix.Rotation(rad,3,Vector((.27,-.963,0)).normalized()))
    return result

def make(r,holder):
    bases={b.name:b.matrix_local.to_3x3() for b in r.data.bones}
    rest={b.name:b.head_local.copy() for b in r.data.bones}
    idle={b.name:b.rotation_quaternion.copy() for b in r.pose.bones}
    pick=Vector((-.402,-.334,1.08))
    X=Matrix.Identity(3)
    lift=CubicSpline([0,5,11,18,24,32,39,47,50],[[0,0,0,0],[.005,-.011,1,-1],[.028,.002,6,2],[.076,.086,14,7],[.102,.125,18,12],[.095,.108,14,10],[.053,.052,6,5],[.002,.002,0,0],[0,0,0,0]],bc_type='clamped')
    def key(action,name,values,group=None):
        for j,seq in enumerate(np.array(values).T):
            curve=action.fcurves.new(name,index=j,action_group=group or 'Valdris')
            pts=curve.keyframe_points
            pts.add(len(seq))
            pts.foreach_set('co',np.c_[np.arange(len(seq))*.5,seq].astype('f').ravel())
            for pt in pts:
                pt.interpolation='LINEAR'
            curve.update()
    def sample(f,label):
        q=idle.copy()
        delta,yaw=CASES[label]
        abort=label=='B_Interrotto'
        miss=label=='B_Mancato'
        hold=1-smooth((f-31)/17) if abort or miss else smooth((108-f)/16)
        u=smooth(f/16)*hold
        dist=.145*(1-u)+(.077*u if miss else 0)
        dx,dz,pitch,sweep=lift(0 if abort or miss else np.clip(f-30,0,50))
        aim=rot('Z',yaw-5+sweep)@rot('X',-52-pitch)@rot('Y',6)
        anchor=pick+Vector((dx,delta,dz))
        wrist=anchor+aim@Vector((0,0,dist))
        torso=smooth(f/19)*smooth((106-f)/19) if not abort and not miss else u
        spine=rot('X',2*torso-dz*10)
        chest=rot('Z',5*torso-sweep*.45)@rot('X',4*torso-dz*22)
        def local(n,a,parent):
            q[n]=(bases[n].inverted()@parent.transposed()@a@bases[n]).to_quaternion().normalized()
        local('Spine',spine,X)
        local('Chest',chest,spine)
        local('Head',rot('X',11*torso-pitch*.35)@rot('Z',-12*torso),chest)
        shoulder=rest['Spine']+spine@(rest['Chest']-rest['Spine'])+chest@(rest['Arm.R']-rest['Chest'])
        upper,fore=ik(rest['Arm.R'],rest['Forearm.R'],rest['Hand.R'],shoulder,wrist,Vector((-.73,.56,-.63)))
        local('Arm.R',upper,chest)
        local('Forearm.R',fore,upper)
        local('Hand.R',aim,fore)
        if label!=A:
            for n,turn in zip(m.digits('R'),fingers(f,dist,abort,miss)):
                local(n,turn,X)
        return q,anchor+aim@(CENTER-rest['Hand.R']), (aim@AXIS).to_quaternion()
    for label in CASES:
        act=bpy.data.actions.new(label)
        sword=bpy.data.actions.new('Spada_'+label)
        act.use_fake_user=sword.use_fake_user=True
        poses=list(zip(*(sample(i/2,label) for i in range(END*2+1))))
        for n in bases:
            if n!='Root':
                m.insert(act,n,[q[n] for q in poses[0]],step=.5)
        key(sword,'location',poses[1])
        values=np.array(poses[2])
        for i in range(1,len(values)):
            if np.dot(values[i-1],values[i])<0:
                values[i]*=-1
        key(sword,'rotation_quaternion',values)
    r.animation_data.action=bpy.data.actions[B]
    holder.animation_data_create().action=bpy.data.actions['Spada_'+B]

def build():
    assert hashlib.sha256((W.parent/'Sword.glb').read_bytes()).hexdigest()==MODEL
    s,r=m.prior().load_pilot(W.parent/'Kael.glb')
    m.add_digits(r)
    with bpy.data.libraries.load(str(H.parent/'UpperBody/KaelArms.blend')) as (_,lib):
        lib.actions=[m.B]
    r.animation_data.action=bpy.data.actions[m.B]
    s.frame_set(162)
    body=list(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(W.parent/'Sword.glb'))
    holder=bpy.data.objects.new('Valdris',None)
    s.collection.objects.link(holder)
    holder.rotation_mode='QUATERNION'
    holder.empty_display_size=.03
    for o in s.objects:
        if o not in body and o!=holder:
            o.parent=holder
    make(r,holder)
    for tr in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(tr)
    for act in list(bpy.data.actions):
        if act.name.removeprefix('Spada_') not in CASES:
            bpy.data.actions.remove(act)
    s.render.fps=30
    s.frame_end=END
    for f,tag in [(0,'Ingresso'),(16,'Palmo'),(30,'Presa'),(54,'Sollevamento'),(80,'Posa'),(93,'Apertura'),(108,'Uscita')]:
        s.timeline_markers.new(tag,frame=f)
    s.frame_set(54)
    bpy.context.preferences.filepaths.save_version=0
    m.frame_model()
    r.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Presa_R02.blend'),compress=True)
    for o in body:
        if o!=r:
            bpy.data.objects.remove(o,do_unlink=True)
    r.hide_set(False)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()
