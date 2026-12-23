"""Combat gate #246. Sprint is a studio action, gate state is external."""

import sys
import math
import hashlib
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(H.parent))
import motion as gate

SOURCE = W / "Armed.blend"
QA = "118ce0ecc363124396786c76ac9adb0cb21281765d265e1bb033fa7d51f48119"
GRATE = "cd8f83982d2592721c794fac2ab4603b1603217142f86e2ce85c06e3d97c58a7"
TIME = np.arange(241) / 4


def frame(s, f):
    s.frame_set(int(f), subframe=f % 1)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def R(axis, degrees):
    return Matrix.Rotation(math.radians(degrees), 3, axis)


def pose(f):
    if f < 0:
        return ((0.0, 0.0, 0.0), 0.0)
    if f < 3:
        return gate.offset(24 + 4 * f / 3)
    if f <= 40:
        return gate.offset(28 + 56 * (f - 3) / 37)
    return gate.offset(84 + f - 40)


def curve(a, path, values, t=TIME):
    for j, x in enumerate(np.array(values).T):
        c = a.fcurves.new(path, index=j)
        pts = c.keyframe_points
        pts.add(len(t))
        pts.foreach_set("co", np.c_[t, x].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        c.update()


def transfer(a):
    for fc in a.fcurves:
        for pt in fc.keyframe_points:
            pt.co.x -= 105
        fc.update()
    return a


# Individual rhythms of humerus, forearm and wrist. One period per two strides.
def carry(f):
    p = 2 * math.pi * f / 30
    return {
        "Arm.R": R("X", 20 - 12 * math.cos(p + 0.47)) @ R("Y", -4),
        "Forearm.R": R("X", -93 - 14 * math.cos(p + 0.27)) @ R("Y", -1),
        "Hand.R": R("Z", 2 * math.sin(p)) @ R("X", -94 - 5 * math.cos(p + 0.07)) @ R("Z", -7.709),
    }


def adapt(s, k, a):
    act = a.copy()
    act.name = "B_Transito"
    paths = {n: 'pose.bones["' + n + '"].rotation_quaternion' for n in carry(0)}
    for fc in list(act.fcurves):
        if fc.data_path in paths.values():
            act.fcurves.remove(fc)
    mats = {n: p.matrix_local.to_3x3() for n, p in k.data.bones.items()}
    curves = {n: [] for n in paths}
    for f in TIME:
        frame(s, f)
        rot = carry(f)
        rot["Chest"] = k.pose.bones["Chest"].matrix.to_3x3() @ mats["Chest"].inverted()
        for n in paths:
            parent = k.pose.bones[n].parent.name
            q = (mats[n].inverted() @ rot[parent].transposed() @ rot[n] @ mats[n]).to_quaternion()
            if curves[n]:
                q.make_compatible(curves[n][-1])
            curves[n].append(q.copy())
    for n, path in paths.items():
        curve(act, path, curves[n])
    return act


def choose(s, side="B", y=500, start=-3.5, reverse=False, delay=0.0):
    s.objects["Kael"].animation_data.action = bpy.data.actions[
        side + ("_Transito" if side == "B" else "_Sprint")
    ]
    o = s.objects["Percorso"]
    o.animation_data_clear()
    o.rotation_euler.z = 0 if reverse else math.pi
    for f in [0, 60]:
        o.location = ((y - 500) * 0.01, start + (-1 if reverse else 1) * 6.5 * f / 60, 0)
        o.keyframe_insert("location", frame=f)
    for fc in o.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
    g = s.objects["SM_Descent_Grate"]
    g.animation_data_clear()
    for f in TIME:
        g.location, g.rotation_euler.z = pose(f + delay)
        g.keyframe_insert("location", frame=f)
        g.keyframe_insert("rotation_euler", index=2, frame=f)
    for fc in g.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
    s.frame_set(30)


def build():
    assert digest(SOURCE) == QA
    assert (
        digest(W / "Sprint.blend")
        == "1581b16902b9ae6d17732a0a9f3c076bce204c2d1d922fd2ad26c812724dccf9"
    )
    assert (
        digest(W / "ValdrisRecruitSword.glb")
        == "0a13146b06a84069ce42aa4d5371b2740f8ae306d8cd7c79fe63809997804dff"
    )
    assert (
        digest(W.parent / "Kael.glb")
        == "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
    )
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, 60
    bpy.ops.import_scene.gltf(filepath=str(W.parent / "Kael.glb"), bone_heuristic="BLENDER")
    player = list(s.objects)
    k = s.objects["Kael"]
    for tr in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(tr)
    with bpy.data.libraries.load(str(W / "Sprint.blend")) as (_, lib):
        lib.actions = ["B_Kael_Sprint"]
    a = transfer(bpy.data.actions["B_Kael_Sprint"])
    a.name = "A_Sprint"
    a.use_fake_user = True
    k.animation_data.action = a
    for o in player:
        o.hide_viewport = o.type == "MESH"
    b = adapt(s, k, a)
    b.use_fake_user = True
    for o in player:
        o.hide_viewport = False
    parent = bpy.data.objects.new("Percorso", None)
    s.collection.objects.link(parent)
    for o in player:
        if not o.parent:
            o.parent = parent
    with bpy.data.libraries.load(str(SOURCE)) as (_, lib):
        lib.objects = ["Valdris"]
    fixture = lib.objects[0]
    assert fixture.parent_bone == "Hand.R"
    socket = fixture.matrix_basis.copy()
    sword = bpy.data.objects.new("Spada", None)
    s.collection.objects.link(sword)
    sword.parent = k
    sword.parent_type = "BONE"
    sword.parent_bone = "Hand.R"
    sword.matrix_basis = socket
    prev = set(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(W / "ValdrisRecruitSword.glb"))
    for o in set(s.objects) - prev:
        o.parent = sword
    g = gate.load(W / "Grate.glb", GRATE)
    assert g.name == "SM_Descent_Grate"
    g.rotation_mode = "XYZ"
    for o in [sword, parent]:
        o.empty_display_size = 0.035
    choose(s)
    for act in list(bpy.data.actions):
        if act not in [a, b, g.animation_data.action, parent.animation_data.action]:
            bpy.data.actions.remove(act)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for f, n in [(0, "Sgancio"), (3, "Rotazione"), (32, "Passaggio"), (40, "Battuta")]:
        s.timeline_markers.new(n, frame=f)
    k.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Varco_R02.blend"), compress=True)
    for o in player:
        if o != k:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
