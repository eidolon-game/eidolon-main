"""Build only an editable Blender study from the unchanged public master and S2."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
MASTER = HERE.parent / "FirstDescentRig/SK_CrawlerStrike.glb"
SHA = "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
PREVIOUS = "B_Crawler_Boot"
STUDY = "B_Crawler_Warning"
WORK = Path(sys.argv[-1]).resolve()
KAEL = WORK.parent / "Kael.glb"
KAEL_HASH = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
BASE_HASH = "94f312e28fe7626c697d5329f5958edeb461498e2aab9373d5b5eac141ed78c7"
CONTACT = 97
END = 172
TAGS = [f"_{s}_{i}" for s in (-1, 1) for i in range(3)]
# Preserve the anchor schedule and translation from #228.
# Attack-local F, thorax distance, rise, lateral shift (m), pitch, bank, yaw,
# last column is the inherited #228 nod, already baked in the source action.
PROFILE = np.array(
    [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [5, -0.025, -0.026, 0.008, 1.5, 2, -1, -2],
        [9, -0.056, -0.072, 0.017, -4, 4, -3, -4],
        [13, 0.091, -0.085, 0.014, -5, 2, -1, -4],
        [15, 0.148, -0.060, -0.007, -3, -1.5, 1, -3],
        [18, 0.185, -0.036, -0.024, 0, -2.5, 2, 0],
        [21, 0.281, -0.033, -0.012, 1, -1, 1, 2],
        [24, 0.344, -0.047, 0.018, 3, 3, 0, 4],
        [27, 0.426, -0.055, 0.021, 1, 2, -2, 6],
        [29, 0.507, -0.052, 0.011, -1, 1, -1, 8],
        [31, 0.611, -0.058, -0.004, -4, -1, 0, 11],
        [32, 0.657, -0.071, -0.002, -5.8, -0.5, 0, 14.5],
        [33, 0.66222, -0.072, 0, -6, 0, 0, 15],
        [34, 0.657, -0.071, 0.002, -5.8, 0.5, 0, 14.5],
        [36, 0.621, -0.065, 0.006, -4, 1, 1, 12],
        [39, 0.57, -0.049, 0.01, -1, 2, 2, 7],
        [42, 0.554, -0.054, 0.013, 2, 1, 2, 4],
        [46, 0.53, -0.067, 0.017, 4, 2, 1, 2],
        [51, 0.469, -0.045, 0.005, 2, 1, -1, -1],
        [56, 0.395, -0.039, -0.023, -2, -3, -2, -3],
        [60, 0.323, -0.048, -0.011, -1, -2, -1, -1],
        [65, 0.234, -0.026, 0.018, -1, 2, 1, 1],
        [69, 0.16, -0.039, 0.012, 2, 2, 2, 2],
        [74, 0.069, -0.056, -0.013, 4, -1, -1, 1],
        [78, 0.011, -0.038, -0.008, 2, -1, -1, 0],
        [83, -0.02, -0.017, 0.004, 1, 1, 1, -1],
        [91, 0.008, 0.005, 0, -1, 0, 0, 0],
        [101, 0, -0.004, 0, 0.4, 0, 0, 0],
        [108, 0, 0, 0, 0, 0, 0, 0],
    ]
)
curve = PchipInterpolator(PROFILE[:, 0], PROFILE[:, 1:], axis=0)


def step(f, tag):
    _, sign, index = tag.split("_")
    group = (int(index) + (sign == "-1")) % 2
    distance = height = 0.0
    for a, duration, delta in [
        (9 + 4 * group, 4, 0.178),
        (17 + 4 * group, 4, 0.178),
        (25 + 4 * group, 4, 0.178),
        (48 - 6 * group, 6, -0.178),
        (60 - 6 * group, 6, -0.178),
        (72 - 6 * group, 6, -0.178),
    ]:
        t = min(1.0, max(0.0, (f - a) / duration))
        distance += delta * (3 - 2 * t) * t * t
        height += (0.061 if delta > 0 else 0.058) * math.sin(math.pi * t) ** 2
    return Vector((0, -distance, height))


def prepare(path):
    if hashlib.sha256(MASTER.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong strike master")
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "f82567b32ac5a265a068937b80256060a82cea55a47f7a661d439267f85cf693"
    ):
        raise ValueError("Expected the full reference from #104")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(path), bone_heuristic="BLENDER")
    rig = bpy.data.objects["CrawlerRig"]
    for tr in rig.animation_data.nla_tracks:
        tr.mute = True
    assert len(rig.data.bones) == 22
    return s, rig


def travel(f):
    if f < 16:
        return 0.24 * (f / 16) ** 2
    if f < 48:
        return 0.24 + 0.03 * (f - 16)
    return 1.44 - 0.24 * max(0, (64 - f) / 16) ** 2


# Additional turn about the thoracic reference. Times local to the windup.
turn = PchipInterpolator(
    [0, 2, 6, 10, 16, 21, 24, 28, 29], [0, 0, 8, 15, 19, 19, 13, 0, 0]
)


def shape(keys):
    return PchipInterpolator(*np.array(keys).T)


# Pull the proximal joints back and let the head lead the return.
fan = shape(
    [
        (0, 0),
        (2, 0),
        (9, -8),
        (14, -10),
        (20, -12.5),
        (25, -10),
        (27, -8),
        (29, 0),
        (30, 0),
    ]
)
tuck = shape(
    [
        (0, 0),
        (2, 0),
        (9, 5),
        (13, 13),
        (17, 15),
        (20.5, 21),
        (24, 11),
        (27, 6),
        (29, 0),
        (30, 0),
    ]
)


def load(f, rest):
    d, h, x, p, r, y, _ = curve(f)
    body = Matrix.Identity(3)
    for euler, axis in ((p, "X"), (r, "Y"), (y, "Z")):
        body = body @ Matrix.Rotation(math.radians(euler), 3, axis)
    angle = float(turn(f))
    body = Matrix.Rotation(math.radians(angle), 3, "Z") @ body
    pivot = Vector((0, 0.03, 0.38))
    origin = pivot - body @ pivot + Vector((x, -d, h))
    R = {"root": body}
    for tag in TAGS:
        upper, shin, foot = [k + tag for k in ("upper", "shin", "foot")]
        u, k, a = [rest[k] for k in (upper, shin, foot)]
        hip = origin + body @ u
        target = a + step(f, tag)
        before = a - u
        chord = target - hip
        axis = chord.normalized()
        pole = before.rotation_difference(chord) @ (k - u)
        pole = (pole - axis * axis.dot(pole)).normalized()
        if tag.endswith("_0"):
            outward = float(fan(f)) * int(tag.split("_")[1])
            pole = Matrix.Rotation(math.radians(outward), 3, axis) @ pole
        along = (
            (k - u).length_squared - (a - k).length_squared + chord.length_squared
        ) / (2 * chord.length)
        bend = (k - u).length_squared - along**2
        if bend <= 0:
            raise ValueError((f, tag, bend))
        knee = hip + axis * along + pole * math.sqrt(bend)
        R[upper] = (k - u).rotation_difference(knee - hip).to_matrix()
        R[shin] = (a - k).rotation_difference(target - knee).to_matrix()
        R[foot] = Matrix.Identity(3)
    return origin, R


def insert_target(s):
    if hashlib.sha256(KAEL.read_bytes()).hexdigest() != KAEL_HASH:
        raise ValueError("Expected the public Kael R02 pilot")
    bpy.ops.import_scene.gltf(filepath=str(KAEL), bone_heuristic="BLENDER")
    target = bpy.data.objects["Kael"]
    for tr in target.animation_data.nla_tracks:
        tr.mute = True
    idle = bpy.data.actions["Idle_Kael"]
    assert len(target.data.bones) == 17
    target.animation_data.action = idle
    target.location = (0, -2.84, 0)
    target.rotation_mode = "QUATERNION"
    target.rotation_quaternion = (0, 0, 0, 1)
    s.frame_start, s.frame_end = 0, END
    return target


def sweep(f):
    if 3 < f < 51:
        pressure = np.cos(np.pi * (f - 14.875) / 8)

        def soft(a, b):
            u = max(0, min(1, (f - a) / (b - a)))
            return (3 - 2 * u) * u * u

        amplitude = (0.45 * soft(3, 6.5) + 0.55 * soft(8, 13.5)) * (1 - soft(48, 51))
        return amplitude * pressure
    if 115 < f < 127:
        return 0.86 * 0.5 * (1 + math.cos(math.pi * (f - 121) / 6))
    return 0


def counterturn(f, bones, pose):
    # Turn away from the advancing shoulder. Spin the chain around the hip–ankle
    # axis and undo that spin on the foot so it retains its full world pose.
    wave = sweep(f)
    if not wave:
        return

    def rotate_world(name, rotation):
        basis = bones[name].matrix.to_3x3()
        pose[name] = pose[name] @ (basis.inverted() @ rotation @ basis).to_quaternion()

    rotate_world("head", Matrix.Rotation(math.radians(5.5 * wave), 3, "Z"))
    tag = "_-1_0" if wave > 0 else "_1_0"
    upper, foot = "upper" + tag, "foot" + tag
    axis = (bones[foot].head - bones[upper].head).normalized()
    pole = Matrix.Rotation(math.radians(4 * wave * abs(wave)), 3, axis)
    rotate_world(upper, pole)
    rotate_world(foot, pole.transposed())


def build(work):
    s, rig = prepare(work / "input.glb")
    src = work / "Contact.blend"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == BASE_HASH
    with bpy.data.libraries.load(str(src)) as (_, data):
        data.actions = [PREVIOUS]
    a = bpy.data.actions[PREVIOUS]
    a.use_fake_user = True
    rig.animation_data.action = a
    rest = {b.name: b.head_local.copy() for b in rig.data.bones}
    bones = rig.pose.bones
    poses = []
    for i in range(END * 4 + 1):
        f = i / 4
        s.frame_set(int(f), subframe=f % 1)
        pose = {b.name: b.rotation_quaternion.copy() for b in bones}
        origin = bones["root"].location.copy()
        counterturn(f, bones, pose)
        if 66 < f < 93:
            origin, R = load(f - 64, rest)
            for name, delta in R.items():
                b = bones[name]
                base = b.bone.matrix_local.to_3x3()
                par = R[b.parent.name] if b.parent else Matrix.Identity(3)
                pose[name] = (
                    base.inverted() @ par.transposed() @ delta @ base
                ).to_quaternion()
            head = bones["head"].bone.matrix_local.to_3x3()
            nod = Matrix.Rotation(math.radians(float(tuck(f - 64))), 3, "X")
            pose["head"] = (head.inverted() @ nod @ head).to_quaternion() @ pose["head"]
        poses.append((origin, pose))
    action = bpy.data.actions.new(STUDY)
    rig.animation_data.action = action
    for b in bones:
        b.matrix_basis = Matrix.Identity(4)
    previous = {}
    for i, (origin, pose) in enumerate(poses):
        f = i / 4
        for name, q in pose.items():
            b = bones[name]
            if name in previous:
                q.make_compatible(previous[name])
            previous[name] = q.copy()
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion = q
            b.keyframe_insert("rotation_quaternion", frame=f, group=name)
        bones["root"].location = origin
        bones["root"].keyframe_insert("location", frame=f, group="root")
    for fc in action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"

    for f, label in [
        (0, "Start"),
        (16, "Walk 1"),
        (32, "Walk 2"),
        (48, "Stop"),
        (64, "Windup"),
        (73, "First tripod"),
        (77, "Second tripod"),
        (80, "Open flank"),
        (85, "200 ms"),
        (92, "Front"),
        (91, "Push"),
        (93, "Contact motion resumes"),
        (97, "Contact"),
        (98, "Recoil"),
        (106, "Withdraw"),
        (142, "Feet home"),
        (172, "Rest"),
    ]:
        s.timeline_markers.new(label, frame=f)
    s.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    rig.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Warning.blend"), compress=True)
    target = insert_target(s)
    target.hide_set(True)
    # Object track only in the local paired scene. No change to root extraction.
    for f in range(65):
        rig.location.y = -travel(f)
        rig.keyframe_insert("location", index=1, frame=f, group="Studio path")
    for fc in action.fcurves:
        for key in fc.keyframe_points:
            key.interpolation = "LINEAR"
    s.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "Warning_R02.blend"), compress=True)


if __name__ == "__main__":
    build(WORK)
