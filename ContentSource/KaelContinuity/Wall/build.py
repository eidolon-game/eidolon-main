"""Ch02 sc002, 30 fps. A uses one shoulder-relative gesture, B solves the moving chain."""
from pathlib import Path
import math
import hashlib
import bpy
import sys
import numpy as np
from mathutils import Vector,Matrix,Quaternion
from scipy.interpolate import CubicSpline
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path.insert(0,str(H.parent/'UpperBody'))
import motion as m
A='A_Spalla'
B='B_Appoggio'
END=330
START,RELEASE=53,243
WALL='cf9fd3777c64db804dac7560faa4f426e8371bb23982de4351ffa540b5e6e110'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def smooth(x):
    u=min(1.,max(0.,x))
    return u**3*(10+u*(-15+6*u))
def rot(axis,angle):
    return Matrix.Rotation(math.radians(angle),3,axis)
def ik(u,h,t,start,end,pole):
    chord=end-start
    axis=chord.normalized()
    pole=(pole-axis*pole.dot(axis)).normalized()
    a=((h-u).length_squared-(t-h).length_squared+chord.length_squared)/(2*chord.length)
    b2=(h-u).length_squared-a*a
    if b2<0:
        raise ValueError((chord.length,b2))
    joint=start+axis*a+math.sqrt(b2)*pole
    return ((h-u).rotation_difference(joint-start).to_matrix(),
            (t-h).rotation_difference(end-joint).to_matrix())

# Weight descends, rebounds, and settles under breath. Frames 120–210 leave
# the camera stable for the voice. The hand stays in the same patch.
KEYS=np.array([
 [0,0,0,0,0,0,0],[12,0,0,0,0,0,0],[22,6,3,-4,.011,.006,11],
 [31,17,7,-10,.039,.018,23],[42,27,6,-17,.056,.031,16],
 [53,34,4,-25,.060,.038,17],[62,40,6,-29,.072,.062,24],
 [77,36,5,-27,.065,.044,18],[94,38,7,-26,.066,.049,20],
 [120,37,5,-27,.062,.047,16],[144,38,6,-26,.064,.045,12],
 [162,36,4,-27,.061,.041,17],[189,39,6,-28,.068,.052,22],
 [210,37,5,-26,.064,.046,18],[226,36,5,-27,.06,.035,11],
 [243,34,4,-25,.060,.038,9],[258,26,6,-16,.043,.027,7],
 [279,10,3,-6,.021,.014,5],[297,-1,-1,2,-.003,.002,-1],
 [311,1,0,-1,.002,.001,0],[325,0,0,0,0,0,0],[330,0,0,0,0,0,0]])
trunk=CubicSpline(KEYS[:,0],KEYS[:,1:],bc_type='clamped')
# Local axes of the R02 left hand. Thumb spreads towards the centre of the body.
normal=Vector((1,-.38,.04)).normalized()
across=Vector((.38,1,0)).normalized()
hand=Matrix([across,normal,across.cross(normal)])
target=Vector((.014,-.77295,1.281))

def body(f,rest,blend=None):
    lean,bend,turn,push,drop,nod=trunk(f) if blend is None else blend
    drop=max(.0,drop)
    shift=Vector((push*.24,-push,-drop))
    spine=rot('X',lean)
    chest=rot('X',lean+bend)@rot('Z',turn)
    shoulder=rest['Spine']+shift+spine@(rest['Chest']-rest['Spine'])+chest@(rest['Arm.L']-rest['Chest'])
    return shift,spine,chest,shoulder,rot('X',nod)@rot('Z',turn*.5)

VARIANTS={A:(.8,0),B:(.8,0),'B_Vicino':(.77,-5),'B_Lato':(.78,5),'B_Uscita':(.8,0)}

def make(rig):
    rest={b.name:b.head_local.copy() for b in rig.data.bones}
    bases={b.name:b.matrix_local.to_3x3() for b in rig.data.bones}
    parents={b.name:b.parent.name for b in rig.data.bones if b.parent}
    idle={b.name:b.rotation_quaternion.copy() for b in rig.pose.bones}
    def local(n,world,parent):
        q=(bases[n].inverted()@parent.transposed()@world@bases[n]).to_quaternion()
        return q.normalized()
    def solve(shoulder,chest,goal,yaw=0):
        arm,fore,palm=[rest[n+'.L'] for n in ('Arm','Forearm','Hand')]
        up,mid=ik(arm,fore,palm,shoulder,goal,Vector((.68,.22,-.86)))
        # Share the pronation along the forearm before aligning the palm.
        axis=mid@(palm-fore).normalized()
        mid=Matrix.Rotation(math.radians(-38),3,axis)@mid
        return [local('Arm.L',up,chest),local('Forearm.L',mid,up),local('Hand.L',rot('Z',yaw)@hand,mid)]
    initial=solve(*body(START,rest)[2:4][::-1],target)
    def pose(f,lock,blend=None):
        q=idle.copy()
        shift,spine,chest,shoulder,head=body(f,rest,blend)
        I=Matrix.Identity(3)
        q['Pelvis']=Quaternion()
        q['Spine']=local('Spine',spine,I)
        q['Chest']=local('Chest',chest,spine)
        q['Head']=local('Head',head,chest)
        for side in 'LR':
            n,h,t=[p+'.'+side for p in ('Thigh','Shin','Foot')]
            u,k,a=[rest[j] for j in (n,h,t)]
            hip,shin=ik(u,k,a,u+shift,a,Vector((.08 if side=='L' else -.08,-1,0)))
            q[n]=local(n,hip,I)
            q[h]=local(h,shin,hip)
            q[t]=local(t,I,shin)
        # Right arm counterbalances while the left takes the weight.
        effort=smooth((f-13)/29)*smooth((306-f)/55)
        up=rot('X',10-6*math.sin(f/23))@rot('Y',13)
        fore=rot('Z',38)@rot('X',-55-8*math.sin(f/23))
        for n,world,parent in [('Arm.R',up,chest),('Forearm.R',fore,up),('Hand.R',fore,fore)]:
            q[n]=q[n].slerp(local(n,world,parent),effort)
        # Continue matching the moving shoulder just before and after the plant.
        sample=max(34,min(273,f))
        reach=smooth((sample-34)/19)*smooth((273-sample)/30)
        distance,yaw=VARIANTS[label]
        guide=rot('Z',yaw)@(target+Vector((0,.8-distance,0)))+Vector((.135,.242,-.10))*(1-reach)
        angles=solve(*body(sample,rest,blend)[2:4][::-1],guide,yaw) if lock else initial
        for n,angle,lag in zip(('Arm.L','Forearm.L','Hand.L'),angles,(0,3,6)):
            w=smooth((f-23-lag)/(START-23-lag))*smooth((279+lag-f)/(279+lag-RELEASE))
            if lock:
                w=smooth((f-20-lag*.55)/16)*smooth((291+lag*.5-f)/22)
            q[n]=q[n].slerp(angle,w)
        for name in m.digits('L'):
            w=smooth((f-31)/19)*smooth((292-f)/46)
            delta=rot('Z',24)@rot('X',-9) if name=='Thumb1.L' else I
            q[name]=q[name].slerp(local(name,delta,I),w)
        return bases['Pelvis'].inverted()@shift,q
    for label in VARIANTS:
        action=bpy.data.actions.new(label)
        action.use_fake_user=True
        def sample_at(f):
            if label!='B_Uscita' or f<=120:
                return pose(f,label!=A)
            # Blend weight and shoulder first. Interpolating solved rotations
            # here would pull the hand and both feet away from their supports.
            u=smooth((f-120)/14)
            end=min(330,226+f-120)
            if u==1:
                return pose(end,True)
            return pose(f,True,(1-u)*trunk(f)+u*trunk(end))
        samples=[sample_at(i/2) for i in range(2*END+1)]
        for n in bases:
            if n!='Root':
                m.insert(action,n,[q[n] for _,q in samples],step=.5)
        for j in range(3):
            fc=action.fcurves.new('pose.bones["Pelvis"].location',index=j,action_group='Pelvis')
            pts=fc.keyframe_points
            pts.add(len(samples))
            pts.foreach_set('co',np.array([(i/2,v[j]) for i,(v,_) in enumerate(samples)],dtype='f').ravel())
            for pt in pts:
                pt.interpolation='LINEAR'
            fc.update()

def build():
    assert sha(W/'Wall.glb')==WALL
    s,r=m.prior().load_pilot(W.parent/'Kael.glb')
    m.add_digits(r)
    with bpy.data.libraries.load(str(H.parent/'UpperBody/KaelArms.blend')) as (_,lib):
        lib.actions=[m.B]
    r.animation_data.action=bpy.data.actions[m.B]
    s.frame_set(162)
    make(r)
    r.animation_data.action=bpy.data.actions[B]
    for tr in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(tr)
    for act in list(bpy.data.actions):
        if act.name not in VARIANTS:
            bpy.data.actions.remove(act)
    bpy.ops.import_scene.gltf(filepath=str(W/'Wall.glb'))
    wall=s.objects['SM_A01_Parete']
    wall.rotation_mode='XYZ'
    wall.rotation_euler.z=math.pi
    wall.location=(.10,-.98,0)
    s.render.fps=30
    s.frame_end=END
    for f,tag in [(0,'Osservazione'),(START,'Appoggio'),(120,'Voce'),(210,'Recupero'),(RELEASE,'Rilascio'),(330,'Attesa conferma')]:
        s.timeline_markers.new(tag,frame=f)
    s.frame_set(85)
    bpy.context.preferences.filepaths.save_version=0
    m.frame_model()
    r.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Parete_R02.blend'),compress=True)
    for o in list(s.objects):
        if o not in [r,wall]:
            bpy.data.objects.remove(o,do_unlink=True)
    r.hide_set(False)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()
