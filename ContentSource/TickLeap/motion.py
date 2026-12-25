"""Ossuary Tick, evasive miss. Build from the original rig and the existing anticipation."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
DIGEST = "5fc55a028c0db2d23222fefee3023c76415d709eef8016bbe8f0a3763354a0b2"
TAKE = "B_Tick_LeapMiss"
LAUNCH = 39
LAND = LAUNCH + 0.32 * 60
READY = LAND + 1.35 * 60
END = 144
LEGS = [side + str(i) for side in "LR" for i in range(1, 5)]


def distance(f):
    return min(0.32, max(0, (f - LAUNCH) / 60)) * 9.8


def read(work):
    src = work / "Tick.glb"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == DIGEST
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(src), bone_heuristic="BLENDER")
    (rig,) = [o for o in s.objects if o.type == "ARMATURE"]
    (mesh,) = [o for o in s.objects if o.type == "MESH" and o.name != "Icosphere"]
    assert len(rig.data.bones) == 29 and len(mesh.data.polygons) == 38888
    anim = rig.animation_data
    anim.use_nla = False
    anim.action = None
    for b in rig.pose.bones:
        b.matrix_basis.identity()
    (action,) = [a for a in bpy.data.actions if a.name.startswith("Tick17_Windup_065")]
    anim.action = action
    assert tuple(action.frame_range) == (0, 39)
    s.frame_set(0)
    return s, rig, mesh, action


def unit(v):
    return v / np.linalg.norm(v)


def basis(d, tangent):
    # S06 joint convention from Studio/Tools/recovery/secondary/tick/build.py
    x = unit(d)
    z = unit(np.cross(x, tangent))
    return np.column_stack((x, np.cross(z, x), z))


def smooth(x):
    t = min(1.0, max(0.0, x))
    return (3 - 2 * t) * t * t


def edge(f, center):
    # Integrate a finite ramp around the instantaneous change in actor speed.
    # This offset affects Shield, never the swept motion of the actor.
    return 0.049 * max(0, 1 - abs(f - center) / 1.2) ** 2


# Column order: local Y, shield height, pitch, roll, head pitch, mandible angle,
# rear brace. Body projection and angle lead the change in support.
keys = np.array(
    [
        [35, 0.071, 0.160, -0.071, 0, 0.090, 0.418, 1],
        [36, 0.071, 0.160, -0.071, 0, 0.090, 0.418, 1],
        [39, 0.059, 0.213, -0.139, 0, -0.076, 0.407, 0.94],
        [43, 0.017, 0.240, -0.134, 0.043, -0.092, 0.361, 0.61],
        [49, -0.007, 0.244, 0.004, 0.055, 0.036, 0.305, 0.33],
        [54, -0.011, 0.233, 0.133, 0.029, 0.151, 0.124, 0.23],
        [56, -0.010, 0.227, 0.152, 0.013, 0.157, 0.046, 0.33],
        [58.2, -0.019, 0.211, 0.125, 0, 0.111, 0.023, 0.37],
        [61, -0.070, 0.152, 0.077, -0.032, 0.024, 0.021, 0.67],
        [63, -0.072, 0.141, 0.032, -0.059, -0.014, 0.042, 0.82],
        [68, -0.042, 0.174, -0.050, -0.028, -0.08, 0.094, 0.52],
        [74, -0.023, 0.197, -0.037, 0.024, -0.085, 0.131, 0.34],
        [83, -0.016, 0.181, -0.012, 0.013, 0.044, 0.086, 0.36],
        [99, 0.006, 0.198, 0.025, -0.022, 0.052, 0.04, 0.22],
        [114, 0.011, 0.217, -0.024, -0.006, -0.05, 0.037, 0.14],
        [128, -0.003, 0.235, 0.011, 0.009, 0.007, 0.012, 0.02],
        [138, 0, 0.232, 0, 0, 0, 0, 0],
        [144, 0, 0.232, 0, 0, 0, 0, 0],
    ]
)
curve = PchipInterpolator(keys[:, 0], keys[:, 1:], axis=0)


def rotations(f, rest):
    y, z, pitch, roll, head, fang, load = curve(f)
    air = min(1.0, max(0.0, (f - LAUNCH) / (LAND - LAUNCH)))
    arc = 4 * air * (1 - air)
    height = 0.12544 * arc
    body = np.array(
        [
            0.011 * math.sin(math.pi * air) - roll * 0.155,
            y - edge(f, LAUNCH) + edge(f, LAND),
            z + height,
        ]
    )
    rx, ry, rz = Rotation.from_rotvec(
        np.array([[pitch, 0, 0], [0, roll, 0], [0, 0, 0.0]])
    ).as_matrix()
    shell = ry @ rx
    neck = Rotation.from_rotvec([head, roll * 0.43, 0]).as_matrix()
    rot = {"Root": rz, "Shield": shell, "Head": neck}
    for side, sign in [("L", -1), ("R", 1)]:
        rot["Fang" + side] = (
            neck @ Rotation.from_rotvec([0, 0, sign * fang]).as_matrix()
        )
        for k in range(4):
            stem = side + str(k + 1) + "_"
            coxa, shin, hook = [stem + x for x in ("Coxa", "Shin", "Hook")]
            hip = body + shell @ (rest[coxa] - rest["Shield"])
            foot = rest[hook].copy()
            # Forelegs rise first and extend before the rear tips touch.
            lift = LAUNCH - [3.4, 2.4, 1.3, 0][k]
            plant = LAND + [0, 1.0, 2.2, 3.8][k]
            u = min(1.0, max(0.0, (f - lift) / (plant - lift)))
            sweep = math.sin(math.pi * u)
            tuck = sweep * sweep
            foot[0] -= sign * [0.034, 0.044, 0.041, 0.031][k] * tuck
            foot[1] += tuck * (
                [0.029, 0.026, 0.008, 0.0][k] + 0.038 * math.cos(math.pi * u)
            )
            foot[2] += height + [0.079, 0.066, 0.052, 0.042][k] * sweep**1.45
            ankle = Rotation.from_rotvec(
                [-0.25 * tuck, 0.055 * sign * tuck, sign * 0.15 * tuck]
            ).as_matrix()
            long = rest[shin] - rest[coxa]
            short = rest[hook] - rest[shin]
            a, b = np.linalg.norm(long), np.linalg.norm(short)
            axis = foot - hip
            length = np.linalg.norm(axis)
            if not abs(a - b) < length < a + b:
                raise ValueError((f, stem, length))
            axis /= length
            pole = np.array(
                [
                    sign * (0.78 + 0.34 * load),
                    [-0.54, -0.22, 0.17, 0.57][k],
                    1.3 - 0.24 * load,
                ]
            )
            out = unit(pole - axis * (pole @ axis))
            along = (a * a - b * b + length * length) / (2 * length)
            knee = hip + axis * along + out * math.sqrt(a * a - along * along)
            tangent = unit(np.cross(axis, out))
            t0 = unit(np.cross(long, short))
            for joint, v, v0 in [(coxa, knee - hip, long), (shin, foot - knee, short)]:
                rot[joint] = basis(v, tangent) @ basis(v0, -t0).T
            rot[hook] = ankle
    return rot, body - rest["Shield"]


def build(work):
    sc, rig, _mesh, _wind = read(work)
    bones = list(rig.pose.bones)
    bases = {b.name: np.array(b.bone.matrix_local.to_3x3()) for b in bones}
    rest = {b.name: np.array(b.bone.head_local) for b in bones}
    parents = {b.name: b.parent.name for b in bones if b.parent}
    frames = []
    for i in range(END * 5 + 1):
        f = i / 5
        if (f <= 35 or f > 70) and i % 5:
            continue
        if f < 37:
            sc.frame_set(i // 5, subframe=i % 5 / 5)
            orig = {b.name: b.rotation_quaternion.copy() for b in bones if b.parent}
            loc = np.array(rig.pose.bones["Shield"].location)
        if f <= 35:
            q = orig
        else:
            rot, delta = rotations(f, rest)
            q = {}
            for n, p in parents.items():
                m = bases[n].T @ rot[p].T @ rot[n] @ bases[n]
                x, y, z, w = Rotation.from_matrix(m).as_quat()
                q[n] = Quaternion((w, x, y, z))
            shift = bases["Shield"].T @ delta
            if f < 37:
                blend = smooth((f - 35) / 2)
                q = {k: orig[k].slerp(v, blend) for k, v in q.items()}
                loc = loc + (shift - loc) * blend
            else:
                loc = shift
        frames.append((f, q, loc))
    anim = rig.animation_data
    for track in list(anim.nla_tracks):
        anim.nla_tracks.remove(track)
    anim.action = bpy.data.actions.new(TAKE)
    prior = {}
    for f, q, loc in frames:
        for b in bones:
            n = b.name
            if not b.parent:
                continue
            if n in prior:
                q[n].make_compatible(prior[n])
            prior[n] = q[n].copy()
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion = q[n]
            b.keyframe_insert("rotation_quaternion", frame=f, group=n)
        b = rig.pose.bones["Shield"]
        b.location = loc
        b.keyframe_insert("location", frame=f, group=b.name)
    for fc in anim.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
    for a in list(bpy.data.actions):
        if a.name != TAKE:
            bpy.data.actions.remove(a)
    for f, label in [
        (0, "Windup"),
        (35, "Release"),
        (39, "Launch"),
        (59, "First full frame on ground"),
        (62, "Rear contact"),
        (63, "Absorb"),
        (140, "Ready after miss"),
    ]:
        sc.timeline_markers.new(label, frame=f)
    sc.frame_set(0)
    rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Tick.blend"), compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[-1]).resolve())
