"""Kael, nonlethal left boot reaction. Build local keys on the existing pilot rig."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[-1]).resolve()
PILOT = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
FIT = "2225dd9454c879133f364a24a4d8cc270a4782c055d372a63872a720b4f876c7"
CRAWLER = "1bd4462d4675f6bdef019dc2cdb0b61562ee7799dca0a6513ef28f7b47cc0d69"
A = "A_Kael_Breath"
B = "B_Kael_Recoil"
END = 172
CONTACT = 97
HOME = 165
MARKS = {
    0: "Approach",
    16: "Walk 1",
    32: "Walk 2",
    48: "Brake",
    64: "Windup",
    85: "200 ms to contact",
    97: "Bite",
    99: "Unload",
    105: "Left toe off",
    112: "Retraction",
    119: "Left heel down",
    125: "Receive",
    134: "Return toe off",
    149: "Foot home",
    154: "Settle",
    165: "Idle restored",
    172: "End",
}


def curve(rows):
    v = np.array(rows, dtype=float)
    return PchipInterpolator(v[:, 0], v[:, 1:])


# Frame, local pelvis dx/back/drop in cm, yaw, bank, chest pitch/yaw/bank,
# head pitch/yaw, left and right upper arm swing, elbow flexion, arm spread.
# All entries are offsets from the running respiratory cycle.
response = curve(
    [
        [96, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [97, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [99, -0.3, 0.23, 0.35, 1, 0.2, -0.3, -0.3, 0, -0.1, 0, 0, 0, 0.4, 0.3, 0.6],
        [102, -3.8, 2.5, 3.7, 4, 2, -5, -3, -3, 1, 2, 6, -4, 9, 4, 5],
        [105, -7.4, 5.1, 7.2, 8, 3, -4, -8, -6, 6, 6, 18, -16, 18, 10, 11],
        [109, -9, 7.4, 11.8, 13, 1, 5, -12, -7, 15, 10, 29, -28, 23, 19, 18],
        [112, -8.7, 8.9, 12.7, 15, -2, 13, -10, -5, 23, 12, 31, -30, 28, 25, 21],
        [116, -7.7, 10.5, 11.1, 14, -2, 18, -5, -1, 29, 13, 29, -26, 34, 31, 19],
        [119, -6.2, 11.4, 10.3, 12, -1, 19, 0, 3, 31, 13, 23, -18, 36, 31, 16],
        [124, -1.3, 12.3, 12.5, 10, 1, 17, 4, 6, 28, 10, 13, -6, 31, 24, 13],
        [129, -2.2, 10.6, 10.4, 8, 0, 14, 5, 5, 25, 8, 8, -3, 23, 19, 10],
        [134, -6.1, 6.2, 7.7, 6, 1, 11, 3, 1, 19, 6, 6, -3, 18, 13, 8],
        [141, -7.2, 3.1, 5.8, 1, 0, 6, -3, -3, 13, 4, -3, 4, 11, 8, 6],
        [149, -3.8, 1.4, 3.3, -2, -1, 2, -3, -2, 6, 2, -7, 6, 7, 5, 5],
        [154, -0.3, 0.6, 4, -1, 0, 3, -1, 0, 5, 1, -2, 3, 4, 3, 3],
        [160, 0.6, -0.1, 0.8, 0.4, 0, 0.5, 0.4, 0, 1, 0, 1, -0.5, 1, 0, 0.6],
        [165, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [166, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]
)


def rot(axis, degrees):
    return Matrix.Rotation(math.radians(degrees), 3, axis)


# Lateral motion, backward motion, sole clearance (cm) and pitch (degrees).
# Roll about the toe or the heel while it is in contact.
withdraw = curve(
    [
        [97, 0, 0, 0, 0],
        [101, 0, 0, 0, 0],
        [105, 0, 0, 0, 8],
        [108, 1.6, 2, 3.5, 16],
        [112, 4.3, 9.5, 11.8, 12],
        [116, 4.8, 18.8, 5.6, 1],
        [119, 4.5, 21, 0, -5],
        [123, 4.5, 21, 0, 0],
        [130, 4.5, 21, 0, 0],
        [134, 4.5, 21, 0, 6],
        [138, 3.7, 16.5, 4.5, 10],
        [142, 1.6, 8, 6, 4],
        [146, 0.3, 1.7, 2.4, -2],
        [149, 0, 0, 0, -3],
        [152, 0, 0, 0, 0],
        [165, 0, 0, 0, 0],
    ]
)


def ease(t):
    t = max(0, min(t, 1))
    return t * t * (3 - 2 * t)


def travel(f):
    if f < 16:
        return 0.24 * (f / 16) ** 2
    if f < 48:
        return 0.24 + 0.03 * (f - 16)
    return 1.44 - 0.24 * max(0, (64 - f) / 16) ** 2


def load(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(path), bone_heuristic="BLENDER")
    r = bpy.data.objects["Kael"]
    for t in r.animation_data.nla_tracks:
        t.mute = True
    r.animation_data.action = bpy.data.actions["Idle_Kael"]
    assert len(r.data.bones) == 17
    return s, r


def pair(s, r):
    path = WORK / "Warning.blend"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == CRAWLER
    with bpy.data.libraries.load(str(path)) as (_, lib):
        lib.objects = ["CrawlerRig", "Crawler"]
    for obj in lib.objects:
        s.collection.objects.link(obj)
    enemy = bpy.data.objects["CrawlerRig"]
    assert enemy.animation_data.action.name == "B_Crawler_Warning"
    assert len(enemy.data.bones) == 22
    assert bpy.data.objects["Crawler"].find_armature() == enemy
    r.location = (0, -2.84, 0)
    r.rotation_mode = "QUATERNION"
    r.rotation_quaternion = (0, 0, 0, 1)
    return enemy


def reaction(f, bones, rest):
    dx, y, down, yaw, bank, lean, twist, side, nod, look, left, right, lf, rf, wide = (
        response(f)
    )
    idle = {
        b.name: b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted()
        for b in bones
    }
    pelvis = bones["Pelvis"].head + Vector((dx, y, -down)) * 0.01
    R = {
        "Root": Matrix.Identity(3),
        "Pelvis": rot("Z", yaw)
        @ rot("Y", bank)
        @ rot("X", lean * 0.17)
        @ idle["Pelvis"],
        "Spine": rot("Z", (twist + yaw) * 0.46)
        @ rot("X", lean * 0.68)
        @ rot("Y", side * 0.66)
        @ idle["Spine"],
        "Chest": rot("Z", twist) @ rot("X", lean) @ rot("Y", side) @ idle["Chest"],
        "Head": rot("Z", look) @ rot("X", nod) @ rot("Y", side * 0.4) @ idle["Head"],
    }
    for tag, sign, swing, flex in [(".L", 1, left, lf), (".R", -1, right, rf)]:
        thigh, shin, foot = [p + tag for p in ("Thigh", "Shin", "Foot")]
        hip = pelvis + R["Pelvis"] @ (rest[thigh] - rest["Pelvis"])
        ankle = rest[foot].copy()
        R[foot] = Matrix.Identity(3)
        if sign == 1:
            x, back, h, angle = withdraw(f)
            # Avoid a switch of pivot as the ankle passes through neutral in flight.
            if 105 < f < 119 or 134 < f < 149:
                a, b, c, d = (105, 119, 115, 118) if f < 119 else (134, 149, 142, 146.5)
                u = ease((f - c) / (d - c))
                pivot_y = -0.213 + 0.292 * u
                # Lift before sliding away. The horizontal track finishes before the heel lands.
                x, back = withdraw(
                    max(a, min(b, a + (b - a) * (f - a - 0.8) / (b - a - 1.6)))
                )[:2]
            else:
                pivot_y = -0.213 if angle >= 0 else 0.079
            pivot = Vector((ankle.x, pivot_y, 0))
            R[foot] = rot("X", angle)
            ankle = pivot + Vector((x, back, h)) * 0.01 + R[foot] @ (ankle - pivot)
        a, b = rest[shin] - rest[thigh], rest[foot] - rest[shin]
        vec = ankle - hip
        length = vec.length
        assert abs(a.length - b.length) < length < a.length + b.length, (f, tag, length)
        axis = vec.normalized()
        pole = Vector((sign * down * 0.017, -1, 0))
        pole = (pole - axis * pole.dot(axis)).normalized()
        along = (length * length + a.length_squared - b.length_squared) / (2 * length)
        knee = hip + axis * along + pole * math.sqrt(a.length_squared - along * along)
        R[thigh] = a.rotation_difference(knee - hip).to_matrix()
        R[shin] = b.rotation_difference(ankle - knee).to_matrix()
        for part, angle, spread in [
            ("Arm", swing, wide),
            ("Forearm", swing - flex, wide * 0.36),
            ("Hand", swing - flex * 0.88, wide * 0.22),
        ]:
            n = part + tag
            R[n] = (
                rot("Z", twist * 0.4)
                @ rot("X", angle)
                @ rot("Y", -sign * spread)
                @ idle[n]
            )
    pose = {}
    for b in bones:
        if b.name == "Root":
            continue
        basis = b.bone.matrix_local.to_3x3()
        pose[b.name] = (
            basis.inverted() @ R[b.parent.name].transposed() @ R[b.name] @ basis
        ).to_quaternion()
    local = bones["Pelvis"].bone.matrix_local.to_3x3().inverted() @ (
        pelvis - rest["Pelvis"]
    )
    return local, pose


def build():
    s, r = load(WORK.parent / "Kael.glb", PILOT)
    bones = r.pose.bones
    rest = {b.name: b.head_local.copy() for b in r.data.bones}
    stream = {A: [], B: []}
    for i in range(END * 4 + 1):
        f = i / 4
        s.frame_set(int(f), subframe=f % 1)
        idle = (
            bones["Pelvis"].location.copy(),
            {b.name: b.rotation_quaternion.copy() for b in bones if b.name != "Root"},
        )
        stream[A].append(idle)
        stream[B].append(reaction(f, bones, rest) if CONTACT < f < HOME else idle)
    for name, poses in stream.items():
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        r.animation_data.action = act
        prev = {}
        for i, (loc, qs) in enumerate(poses):
            for n, q in qs.items():
                q = q.copy()
                if n in prev:
                    q.make_compatible(prev[n])
                prev[n] = q
                bone = bones[n]
                bone.rotation_mode = "QUATERNION"
                bone.rotation_quaternion = q
                bone.keyframe_insert("rotation_quaternion", frame=i / 4, group=n)
            bones["Pelvis"].location = loc
            bones["Pelvis"].keyframe_insert("location", frame=i / 4, group="Pelvis")
        for fc in act.fcurves:
            for pt in fc.keyframe_points:
                pt.interpolation = "LINEAR"
    for f, msg in MARKS.items():
        s.timeline_markers.new(msg, frame=f)
    s.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    r.hide_set(True)
    enemy = pair(s, r)
    enemy.hide_set(True)
    for f in range(65):
        enemy.location.y = -travel(f)
        enemy.keyframe_insert("location", index=1, frame=f, group="Studio")
    for fc in enemy.animation_data.action.fcurves:
        if fc.data_path == "location":
            for pt in fc.keyframe_points:
                pt.interpolation = "LINEAR"
    s.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "Hit_R02.blend"), compress=True)
    r.hide_set(False)
    r.location = (0, 0, 0)
    r.rotation_quaternion = (1, 0, 0, 0)
    for o in list(s.objects):
        if o != r:
            bpy.data.objects.remove(o, do_unlink=True)
    for t in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(t)
    for act in list(bpy.data.actions):
        if act.name not in (A, B):
            bpy.data.actions.remove(act)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    s.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Hit.blend"), compress=True)


if __name__ == "__main__":
    build()
