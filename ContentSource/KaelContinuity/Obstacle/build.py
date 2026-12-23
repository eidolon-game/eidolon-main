"""Known obstruction at launch, in-place 47-bone response to an external stop."""
import sys
import types
from pathlib import Path
import math
import hashlib
import bpy
import numpy as np
from mathutils import Matrix,Vector
from scipy.interpolate import PchipInterpolator
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path.insert(0,str(H.parent/'UpperBody'))
import motion as upper
m=upper.prior()
SOURCE='3df92cf2f8bf676c922b92afeb5800c1e60e573e37f2113a4577e402930b848f'
WALL='cf9fd3777c64db804dac7560faa4f426e8371bb23982de4351ffa540b5e6e110'
A='B_DaFermo'
B='B_Centro'
CASES={B:(108,0),'B_Vicino':(105,-5),'B_Lontano':(111,5)}
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def at(s,f):
    s.frame_set(int(f),subframe=f%1)
def carriage(f,hit):
    return (0,-8.5*max(0,min(f,hit)-102)/60,m.track(max(f,102))[1])
def wall_depth(wall):
    # Sphere centres sweep the vertical segment of the nominal 42 x 96 cm capsule.
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons([p.co[:] for p in wall.data.vertices],[t.vertices[:] for t in wall.data.polygons],all_triangles=True)
    lo,hi=.58,.69
    for _ in range(18):
        mid=(lo+hi)/2
        d=min(tree.find_nearest((.10,-mid,z))[3] for z in np.linspace(.42,1.56,1141))
        if d<.42:
            lo=mid
        else:
            hi=mid
    return hi+.0001

def activate(s,label,control=False):
    r=s.objects['Kael']
    wall=s.objects['SM_A01_Parete']
    hit,degrees=CASES[label]
    r.animation_data.action=bpy.data.actions[A if control else label]
    r.parent.animation_data.action=bpy.data.actions['Moto_'+label]
    angle=math.radians(degrees)
    wall.rotation_mode='XYZ'
    wall.rotation_euler.z=math.pi+angle
    wall.location=Vector((0,carriage(hit,hit)[1],0))+m.rot('Z',degrees)@Vector((.10,-wall_depth(wall),0))
    at(s,hit)
def spline(rows):
    a=np.array(rows)
    return PchipInterpolator(a[:,0],a[:,1:],axis=0)
base=spline([
# f pelvis z,x,-y, yaw, chest angle, lean, nod, shoulders, forearm flexion, lateral radius
 [102,.92,0,0,0,0,0,0,0,0,0,0,.078],
 [105,.895,-.012,.003,-2,2,2,2,7,3,7,8,.090],
 [109,.832,-.019,.005,-6,5,6,6,21,15,28,21,.117],
 [112,.802,.010,-.009,-7,4,8,7,27,19,32,28,.130],
 [m.LAND,.79,.035,-.028,-6,3,8,8,29,25,36,31,.134],
 [119,.675,.051,-.079,-3,-5,13,16,34,32,43,38,.148],
 [124,.736,-.009,-.061,4,-7,9,10,26,34,36,35,.135],
 [130,.794,-.058,-.043,5,2,3,3,18,19,22,18,.116],
 [138,.855,-.011,-.014,-2,3,6,2,16,7,18,12,.098],
 [145,.866,.040,-.009,0,-1,4,1,7,12,12,8,.085],
 [153,.906,.004,0,0,0,1,1,2,3,4,2,.079],
 [162,.92,0,0,0,0,0,0,0,0,0,0,.078]])
# Clearances here are relative to the moving rig. No conversion of velocity into root keys.
L=m.LAND
feet={'L':spline([
 [102,0,0,0,.098],[105,.001,.012,0,.10],[109,.043,.063,5,.126],
 [112,.095,.043,-4,.137],[L,.124,0,-6,.14],[117,.124,0,0,.14],
 [128,.124,0,0,.14],[130,.124,.026,1,.14],[134,.037,.068,7,.122],
 [138,0,.016,-3,.098],[140,0,0,-3,.098],[142,0,0,0,.098],[168,0,0,0,.098]]),
 'R':spline([
 [102,0,0,0,.098],[105,-.017,.005,3,.101],[109,-.095,.018,15,.127],
 [113,-.175,.057,23,.145],[117,-.158,.048,12,.143],
 [120,-.12,.016,3,.134],[122,-.12,0,3,.134],[124,-.12,0,0,.134],
 [142,-.12,0,0,.134],[144,-.12,.026,3,.134],[148,-.037,.049,7,.115],
 [152,0,.009,-2,.098],[154,0,0,-2,.098],[156,0,0,0,.098],[168,0,0,0,.098]])}
def pivot(f,side,a):
    windows=[(109,111),(135,137)] if side=='L' else [(149,151)]
    for x,y in windows:
        if x<f<y:
            return -.213+.292*m.ease((f-x)/(y-x))
    return -.213 if a>=0 else .079
def variant(r,label,hit,idle):
    def body(f):
        v=base(f)
        t=f-hit
        push=m.ease(t/3.5)*m.ease((14-t)/10)
        v[2]-=.025*push
        v[5]+=3*push
        v[6]+=5*m.ease((t-.75)/4)*m.ease((18-t)/12)
        v[7:9]+=np.array([6,3])*push
        return v
    solver=types.FunctionType(m.pose.__code__,dict(vars(m),body=body,
        foot=lambda f,side: feet[side](f),fulcrum=pivot))
    act=bpy.data.actions[A].copy()
    act.name=label
    act.use_fake_user=True
    curves={(fc.data_path.split('"')[1],fc.array_index,fc.data_path.endswith('location')):fc for fc in act.fcurves}
    rest={p.name:p.head_local.copy() for p in r.data.bones}
    basis={p.name:p.matrix_local.to_3x3() for p in r.data.bones}
    for i in range(102*4+1,162*4):
        f=i/4
        pelvis,delta=solver(f,rest)
        for bone in r.data.bones:
            n=bone.name
            if n=='Root' or n not in delta:
                continue
            q=(basis[n].inverted()@delta[bone.parent.name].transposed()@delta[n]@basis[n]).to_quaternion()
            if n.split('.')[0] not in ('Pelvis','Thigh','Shin','Foot'):
                t=m.ease((f-102)/6)*m.ease((162-f)/10)
                q=idle[n].slerp(q,t)
            if q.dot(idle[n])<0:
                q.negate()
            for j in range(4):
                curves[n,j,False].keyframe_points[i].co.y=q[j]
            if n=='Pelvis':
                pos=basis[n].inverted()@(pelvis-rest[n])
                for j in range(3):
                    curves[n,j,True].keyframe_points[i].co.y=pos[j]
    for fc in act.fcurves:
        fc.update()
def build():
    source=H.parent/'Direction/studio.blend'
    assert sha(source)==SOURCE and sha(W/'Wall.glb')==WALL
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
    at(s,102)
    idle={p.name:p.rotation_quaternion.copy() for p in r.pose.bones}
    for a in list(bpy.data.actions):
        if a.name!=A:
            bpy.data.actions.remove(a)
    parent=bpy.data.objects.new('Capsula di studio',None)
    s.collection.objects.link(parent)
    parent.empty_display_size=.05
    for o in list(s.objects):
        if o!=parent and not o.parent:
            o.parent=parent
    parent.animation_data_create()
    for label,(hit,degrees) in CASES.items():
        variant(r,label,hit,idle)
        path=bpy.data.actions.new('Moto_'+label)
        path.use_fake_user=True
        parent.animation_data.action=path
        for i in range(96*8,168*8+1):
            parent.location=carriage(i/8,hit)
            parent.keyframe_insert('location',frame=i/8)
        for fc in path.fcurves:
            for pt in fc.keyframe_points:
                pt.interpolation='LINEAR'
    for o in s.objects:
        o.hide_viewport=False
    bpy.ops.import_scene.gltf(filepath=str(W/'Wall.glb'))
    activate(s,B)
    s.frame_start=96
    s.frame_end=168
    for f,tag in [(102,'Q'),(108,'Arresto centrale'),(115,'Primo appoggio intero'),(122,'Destro'),(162,'Riposo')]:
        s.timeline_markers.new(tag,frame=f)
    s.frame_set(119)
    bpy.context.preferences.filepaths.save_version=0
    upper.frame_model()
    r.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Ostacolo_R02.blend'),compress=True)
    for o in list(s.objects):
        if o not in [r,parent,s.objects['SM_A01_Parete']]:
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
if __name__=='__main__':
    build()
