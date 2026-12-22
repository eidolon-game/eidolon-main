"""Combine existing Walk and Jump on R02 via an in-place stop and left step turn."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
TAKE = "B_Kael_Pivot"
END = 306
LIFT = 210
LAND = LIFT + 600 / 9.8
PILOT = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
JUMP = "0b07061c3b97fed3d272fc934865d4d318bc7fab1ae236d3fa70a09b21615b27"


def smooth(t):
    x = min(1.0, max(0.0, t))
    return (3 - 2 * x) * x * x


def path(f):
    """Distance, height, speed and facing. External to the baked local pose."""
    u = max(0.0, (150 - f) / 30)
    d = f * 0.872 / 60 if f <= 120 else 1.962 - 0.218 * u * u
    t = max(0.0, (f - LIFT) / 60)
    return (
        d,
        max(0.0, 5 * t - 4.9 * t * t),
        0.872 * min(1.0, u),
        90 * smooth((f - 151) / 49),
    )


def yaw(angle):
    return Matrix.Rotation(math.radians(angle), 3, "Z")


def read(model, jump):
    assert hashlib.sha256(model.read_bytes()).hexdigest() == PILOT
    assert hashlib.sha256(jump.read_bytes()).hexdigest() == JUMP
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(jump), bone_heuristic="BLENDER")
    (proto,) = [o for o in s.objects if o.type == "ARMATURE"]
    (action,) = bpy.data.actions
    assert tuple(action.frame_range) == (0, 96)
    action.use_fake_user = True
    target = {b.name: np.array(b.matrix_local) for b in proto.data.bones}
    for o in list(s.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=str(model), bone_heuristic="BLENDER")
    (rig,) = [o for o in s.objects if o.type == "ARMATURE"]
    assert len(target) == len(rig.data.bones) == 17
    for b in rig.data.bones:
        assert np.allclose(target[b.name], b.matrix_local, atol=1e-6)
    for t in rig.animation_data.nla_tracks:
        t.mute = True
    return s, rig, action


def sample(scene, rig, act, f):
    rig.animation_data.action = act
    scene.frame_set(int(f), subframe=f % 1)
    return {
        b.name: b.rotation_quaternion.copy() for b in rig.pose.bones
    }, rig.pose.bones["Pelvis"].location.copy()


def mix(a, b, u):
    qa, pa = a
    qb, pb = b
    return {k: q.slerp(qb[k], u) for k, q in qa.items()}, pa.lerp(pb, u)


# Relative to the point where walking stops. Side transfer precedes the next lift.
rows = np.array(
    [
        [120, 0, 0.887],
        [131, 0.043, 0.865],
        [141, 0.042, 0.885],
        [147, 0.004, 0.898],
        [155, -0.062, 0.865],
        [164, -0.074, 0.89],
        [171, -0.048, 0.875],
        [177, -0.018, 0.853],
        [182, 0.005, 0.866],
        [190, 0.028, 0.893],
        [197, 0.018, 0.88],
        [203, 0, 0.904],
        [210, 0, 0.92],
    ]
)
bias = PchipInterpolator(rows[:, 0], rows[:, 1:], axis=0)


def solve(bones, rest, q, pelvis, rot, side, ankle, orient, direction):
    thigh, shin, foot = (k + "." + side for k in ("Thigh", "Shin", "Foot"))
    hip = pelvis + rot["Pelvis"] @ (rest[thigh] - rest["Pelvis"])
    u, l = rest[shin] - rest[thigh], rest[foot] - rest[shin]
    axis = ankle - hip
    norm = axis.normalized()
    pole = direction
    pole = (pole - norm * pole.dot(norm)).normalized()
    along = (u.length_squared - l.length_squared + axis.length_squared) / (
        2 * axis.length
    )
    if along >= u.length:
        raise ValueError((side, along, u.length))
    knee = hip + norm * along + pole * math.sqrt(u.length_squared - along**2)
    rot[thigh] = u.rotation_difference(knee - hip).to_matrix()
    rot[shin] = l.rotation_difference(ankle - knee).to_matrix()
    rot[foot] = orient
    for k in (thigh, shin, foot):
        base = bones[k].bone.matrix_local.to_3x3()
        q[k] = (
            base.inverted() @ rot[bones[k].parent.name].transposed() @ rot[k] @ base
        ).to_quaternion()


def stabilize(pose, bones, rest, f=None):
    """Use the original trunk and arm keys. Ease world-space swing away from each footprint."""
    q, loc = pose
    base = bones["Pelvis"].bone.matrix_local.to_3x3()
    pelvis = rest["Pelvis"] + base @ loc
    rot = {"Pelvis": base @ q["Pelvis"].to_matrix() @ base.inverted()}
    for side, sign in (("L", 1), ("R", -1)):
        ankle = rest["Foot." + side].copy()
        orient = Matrix.Identity(3)
        if f is not None:
            phase = (f - (0 if sign == 1 else 30)) % 60
            u = max(0, (phase - 30) / 30)
            swing = math.sin(math.pi * u) ** 2
            # Keep each edge of support quiet before lifting the heel.
            w = smooth((u - 0.065) / 0.87)
            ankle.y += phase * 0.872 / 60 - 0.218 - 0.872 * w
            ankle.z += 0.108 * swing**0.69
            ankle.x += sign * 0.007 * swing
            orient = Matrix.Rotation(0.10 * math.sin(2 * math.pi * u) * swing, 3, "X")
        solve(bones, rest, q, pelvis, rot, side, ankle, orient, Vector((0, -1, 0)))
    return q, loc


def pivot(f, bones, rest, walk, idle):
    mixin = smooth((f - 120) / 28)
    q, _ = mix(walk, idle, mixin)
    d, _z, _v, angle = path(f)
    turn = yaw(angle)
    x, h = bias(f)
    # Weight is carried by R as L opens. Project it onto L as R catches up.
    sway = Vector((x, 0.066 * math.sin(math.pi * smooth((f - 168) / 36)), 0))
    pelvis = Vector((0, 0, h)) + turn.transposed() @ sway
    phase = smooth((f - 143) / 27) - smooth((f - 169) / 31)
    lag = smooth((f - 167) / 26) - smooth((f - 189) / 18)
    for name, degrees in [
        ("Spine", 6 * phase - 3 * lag),
        ("Chest", 10 * phase - 5 * lag),
        ("Head", 21 * phase - 10 * lag),
    ]:
        base = bones[name].bone.matrix_local.to_3x3()
        q[name] = (base.inverted() @ yaw(degrees) @ base).to_quaternion() @ q[name]
    q["Pelvis"] = q["Pelvis"] @ Quaternion(
        (1, 0, 0), math.radians(3.2 * phase - 2 * lag)
    )
    basis = bones["Pelvis"].bone.matrix_local.to_3x3()
    rot = {"Pelvis": basis @ q["Pelvis"].to_matrix() @ basis.inverted()}
    for side, sign in (("L", 1), ("R", -1)):
        clock = max(
            0, min(1, (f - (155 if sign == 1 else 180)) / (22 if sign == 1 else 20))
        )
        t = smooth((clock - 0.055) / 0.89)
        arc = math.sin(math.pi * t)
        origin = Vector((sign * 0.098, 0, 0.085))
        world = origin.lerp(yaw(90) @ origin, t)
        world += Vector(
            (sign * 0.064 * arc, 0, 0.083 * math.sin(math.pi * clock) ** 1.5)
        )
        if sign == -1:
            step = min(1, (f - 120) / 27)
            stop = smooth((step - 0.05) / 0.90)
            world += Vector(
                (0, 0.436 * (1 - stop), 0.078 * math.sin(math.pi * step) ** 1.5)
            )
        ankle = turn.transposed() @ (world + Vector((0, d - 1.962, 0)))
        direction = yaw(0.40 * (90 * t - angle)) @ Vector(
            (sign * 0.11 * math.sin(math.pi * (f - 120) / 90), -1, 0)
        )
        solve(bones, rest, q, pelvis, rot, side, ankle, yaw(90 * t - angle), direction)
    return q, basis.inverted() @ (pelvis - rest["Pelvis"])


def build(model, jump, work):
    s, rig, action = read(model, jump)
    bones = rig.pose.bones
    rest = {b.name: b.head_local.copy() for b in rig.data.bones}
    walk, at_rest = bpy.data.actions["Walk_Kael"], bpy.data.actions["Idle_Kael"]
    first = sample(s, rig, walk, 2.5)
    idle = sample(s, rig, at_rest, 2.5)
    poses = []
    for i in range(END * 4 + 1):
        f = i / 4
        if i % 2 and not 268 < f < 296:
            continue
        if f <= 120:
            pose = stabilize(sample(s, rig, walk, 2.5 + f % 60), bones, rest, f)
        elif f < LIFT:
            pose = pivot(f, bones, rest, first, idle)
        else:
            local = (
                15 + (f - LIFT) * 61 / (LAND - LIFT) if f < LAND else 76 + f - 271.25
            )
            air = sample(s, rig, action, min(96, local))
            if f < LAND:
                pose = mix(idle, air, smooth((f - LIFT) / 9))
            else:
                # The jump ends in two-foot support. Blend the upper body while the
                # knees still absorb the load, then match the original Idle height.
                pose = mix(air, idle, smooth((local - 89) / 10))
                q, loc = pose
                q["Pelvis"] = air[0]["Pelvis"]
                t = smooth((local - 96) / 10)
                loc = air[1].lerp(idle[1], t)
                for k in q:
                    if k.split(".")[0] in ("Thigh", "Shin", "Foot"):
                        q[k] = air[0][k].slerp(idle[0][k], t)
                pose = stabilize((q, loc), bones, rest) if local >= 96 else (q, loc)
        poses.append((f, pose))
    rig.animation_data.action = bpy.data.actions.new(TAKE)
    prior = {}
    for f, (quats, loc) in poses:
        for b in bones:
            name = b.name
            if name == "Root":
                continue
            q = quats[name]
            if name in prior:
                q.make_compatible(prior[name])
            prior[name] = q.copy()
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion = q
            b.keyframe_insert("rotation_quaternion", frame=f, group=name)
        bones["Pelvis"].location = loc
        bones["Pelvis"].keyframe_insert("location", frame=f, group="Pelvis")
    for fc in rig.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
    for f, label in [
        (0, "Walk 1"),
        (60, "Walk 2"),
        (120, "Brake L"),
        (150, "Stop"),
        (155, "Lift L"),
        (177, "Plant L"),
        (180, "Lift R"),
        (200, "Plant R"),
        (210, "Jump input"),
        (272, "Ground"),
        (302, "Idle"),
    ]:
        s.timeline_markers.new(label, frame=f)
    s.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    rig.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "Pivot_R02.blend"), compress=True)
    rig.hide_set(False)
    for obj in list(s.objects):
        if obj != rig:
            bpy.data.objects.remove(obj, do_unlink=True)
    for t in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(t)
    for a in list(bpy.data.actions):
        if a.name != TAKE:
            bpy.data.actions.remove(a)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Pivot.blend"), compress=True)


if __name__ == "__main__":
    build(*(Path(x).resolve() for x in sys.argv[-3:]))
