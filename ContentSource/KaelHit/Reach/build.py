"""One-way local reach reduction on the original Strisciante. Positions in metres."""
import sys
import math
import hashlib
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import motion as m
W = m.WORK
HIT = HERE.parent / 'Hit.blend'
TAGS = [f'_{s}_{i}' for s in (-1,1) for i in range(3)]
A = 'B_Crawler_Warning'
CASES = [(1.30,0),(1.35,0),(1.40,0),(1.30,12),(1.30,-12),(1.25,0)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def setup():
    assert sha(HIT) == 'e7a6abcf3fa35d1219d3d8371b1171619e7f46bdf808d898d99d4cd6293fbb72'
    s, k = m.load(W.parent/'Kael.glb',m.PILOT)
    with bpy.data.libraries.load(str(HIT)) as (_, lib):
        lib.actions=[m.A, m.B]
    k.animation_data.action=bpy.data.actions[m.B]
    c=m.pair(s,k)
    k.location.y=-1.30
    c.hide_set(False)
    bpy.data.objects['Crawler'].hide_set(False)
    s.frame_set(97)
    return s,k,c


def vertices(obj):
    graph=bpy.context.evaluated_depsgraph_get()
    v=obj.evaluated_get(graph).data.vertices
    p=np.empty(3*len(v),dtype='f')
    v.foreach_get('co',p)
    return p.reshape(-1,3).astype(float)


def faces(obj):
    return np.array([t.vertices[:] for t in obj.data.polygons])


def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)


def parts(s,k):
    targets=[]
    for o in s.objects:
        if o.type!='MESH' or o.find_armature()!=k:
            continue
        v=vertices(o)
        if v[:,2].min()>.55:
            continue
        tri=faces(o)
        ix,remap=np.unique(tri[v[tri,2].min(1)<.55],return_inverse=True)
        targets.append((o,ix,remap.reshape(-1,3)))
    return targets


def target(layers,dist,deg):
    rot=np.array(Matrix.Rotation(math.radians(deg),3,'Z')) @ np.diag([-1.,-1.,1.])
    dst=[]; triangles=[]; count=0
    for o,ix,t in layers:
        dst.append(vertices(o)[ix] @ rot.T + [0,-dist,0])
        triangles.append(t+count)
        count+=len(ix)
    return np.vstack(dst),np.vstack(triangles)


def calibrate(s,k,c):
    layers=parts(s,k)
    obj=s.objects['Crawler']
    v=vertices(obj)
    t=faces(obj)
    enamel=np.unique(t[[p.material_index==6 for p in obj.data.polygons]])
    assert len(enamel)==1056
    for deg in (0,12,-12,25,-25):
        dst,tri=target(layers,1.30,deg)
        ref=tree(dst,tri)
        front=t[v[t,1].min(1) <= dst[:,1].max()]
        lo,hi=0.,.20
        for _ in range(15):
            mid=(lo+hi)*.5
            if ref.overlap(tree(v+[0,mid,0],front)):
                lo=mid
            else:
                hi=mid
        gap,j=min((ref.find_nearest(v[j]+[0,hi,0])[-1],j) for j in enamel)
        print('calibration',deg,hi,gap,j,flush=True)


def correction(bones,dy):
    # Translate the thorax in armature space, preserve ankle orientation and
    # position. Transport the knee plane with the new hip-to-ankle chord.
    shift=Vector((0,dy,0))
    root=bones['root']
    origin=root.location + root.bone.matrix_local.to_3x3().inverted() @ shift
    pose={b.name:b.rotation_quaternion.normalized() for b in bones}
    for tag in TAGS:
        upper,shin,foot=[bones[p+tag] for p in ('upper','shin','foot')]
        u,h,t=[b.head.copy() for b in (upper,shin,foot)]
        chord=t-u-shift
        unit=chord.normalized()
        pole=(t-u).rotation_difference(chord) @ (h-u)
        pole=(pole-unit*pole.dot(unit)).normalized()
        a=((h-u).length_squared-(t-h).length_squared+chord.length_squared)/(2*chord.length)
        b2=(h-u).length_squared-a*a
        assert b2>0,(tag,b2)
        knee=u+shift+a*unit+math.sqrt(b2)*pole
        prev=Matrix.Identity(3)
        for bone,delta in ((upper,(h-u).rotation_difference(knee-u-shift).to_matrix()),
                           (shin,(t-h).rotation_difference(t-knee).to_matrix()),
                           (foot,Matrix.Identity(3))):
            basis=bone.matrix.to_3x3()
            local=basis.inverted() @ prev.transposed() @ delta @ basis
            pose[bone.name]=(pose[bone.name] @ local.to_quaternion()).normalized()
            prev=delta
    return origin,pose


def reduction(d, angle):
    # Explicitly limited to the calibrated stances. Never extend the reach.
    assert angle in (0,-12,12) and 1.25<=d<=1.40
    return max(0.,1.4-d) + (0.0052 if angle else 0.)


def name(d,angle):
    return f'B_{round(100*d)}_{angle:+d}'


def ease(x):
    u=min(1.,max(0.,x))
    return u**3*(10+u*(-15+6*u))


def generate(s,k,c):
    hidden=[o for o in s.objects if o.type=='MESH']
    for o in hidden:
        o.hide_viewport=True
    original=c.animation_data.action
    original.use_fake_user=True
    for d, angle in CASES:
        act=original.copy()
        act.name=name(d,angle)
        act.use_fake_user=True
        amount=reduction(d,angle)
        if not amount:
            continue
        curves={(fc.data_path.split('"')[1], fc.array_index):fc for fc in act.fcurves if 'rotation_quaternion' in fc.data_path}
        for fc in act.fcurves:
            assert len(fc.keyframe_points)==4*m.END+1
        for i in range(4*82+1,4*117):
            f=i/4
            s.frame_set(i//4,subframe=i%4/4)
            loc,q=correction(c.pose.bones,amount*ease((f-82)/12)*ease((117-f)/15))
            for n,rot in q.items():
                if n=='root' or n.startswith(('head','jaw')):
                    continue
                old=sum(curves[n,j].keyframe_points[i].co.y*rot[j] for j in range(4))
                for j in range(4):
                    curves[n,j].keyframe_points[i].co.y=rot[j] if old>=0 else -rot[j]
            for fc in act.fcurves:
                if fc.data_path.endswith('.location'):
                    fc.keyframe_points[i].co.y=loc[fc.array_index]
        for fc in act.fcurves:
            fc.update()
    for o in hidden:
        o.hide_viewport=False
    c.animation_data.action=bpy.data.actions[name(1.3,0)]
    s.frame_set(97)
    for f, msg in m.MARKS.items():
        s.timeline_markers.new(msg,frame=f)
    for rig in [k,c]:
        rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Morso_R02.blend'),compress=True)
    for o in list(s.objects):
        if o not in (k,c,s.objects['Crawler']):
            bpy.data.objects.remove(o,do_unlink=True)
    for t in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(t)
    for action in list(bpy.data.actions):
        if action.name not in [A,m.A,m.B]+[name(*p) for p in CASES]:
            bpy.data.actions.remove(action)
        else:
            action.use_fake_user=True
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'studio.blend'),compress=True)


if __name__=='__main__':
    if '--calibrate' in sys.argv:
        calibrate(*setup())
    else:
        generate(*setup())
