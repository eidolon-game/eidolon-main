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
STUDY = "B_Crawler_Load"
CONTACT = 97
END = 172
TAGS = [f"_{s}_{i}" for s in (-1, 1) for i in range(3)]
# Attack-local frames. Forward, lift and lateral displacement in metres,
# pitch / bank / yaw in degrees. Rotation around the thorax, not the floor.
PEAK = 0.4184


def curve(peak):
    rows = np.array(
        [
            [0, 0, 0, 0, 0, 0, 0],
            [5, -0.014, -0.021, 0.009, 1.5, 2, -1],
            [12, -0.056, -0.070, 0.019, -4, 4, -3],
            [15, 0.002, -0.079, 0.015, -5, 2, -2],
            [19, 0.138, -0.06, -0.018, -3, -3, 1],
            [24, 0.225, -0.032, -0.027, 0, -3, 2],
            [28, 0.300, -0.042, 0.006, 2, 2, 1],
            [31, peak - 0.058, -0.017, 0.012, -2, 2, 0],
            [33, peak, 0.008, 0, -6, 0, 0],
            [36, peak - 0.032, -0.016, -0.009, -4, -1, -1],
            [41, 0.332, -0.06, -0.017, 4, -3, -2],
            [48, 0.292, -0.038, 0.017, 2, 3, 1],
            [55, 0.191, -0.014, 0.028, -2, 3, 2],
            [63, 0.121, -0.037, -0.019, 1, -2, -1],
            [72, 0.021, -0.052, -0.008, 4, -1, -1],
            [79, -0.025, -0.025, 0.004, 1, 1, 1],
            [89, 0.009, 0.006, 0, -1, 0, 0],
            [101, 0, -0.004, 0, 0.4, 0, 0],
            [108, 0, 0, 0, 0, 0, 0],
        ]
    )
    return PchipInterpolator(rows[:, 0], rows[:, 1:], axis=0)


def step(f, tag):
    """Tripods alternate every five frames. Return in reverse order after the contact."""
    _, sign, index = tag.split("_")
    group = (int(index) + (sign == "-1")) % 2
    distance, height = 0.0, 0.0
    for a, b, delta in (
        (13 + 5 * group, 18 + 5 * group, 0.178),
        (23 + 5 * group, 28 + 5 * group, 0.178),
        (49 - 7 * group, 56 - 7 * group, -0.178),
        (63 - 7 * group, 70 - 7 * group, -0.178),
    ):
        u = np.clip((f - a) / (b - a), 0.0, 1.0)
        distance += delta * (3 - 2 * u) * u**2
        height += (0.073 if delta > 0 else 0.064) * math.sin(math.pi * u) ** 2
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


def source(f):
    if f < 16:
        return "CrawlerStart", f
    if f < 48:
        return "CrawlerWalk", (f - 16) % 16
    if f < 64:
        return "CrawlerStop", f - 48
    return "Animation", f - 64


def travel(f):
    if f < 16:
        return 0.24 * (f / 16) ** 2
    if f < 48:
        return 0.24 + 0.03 * (f - 16)
    return 1.44 - 0.24 * max(0, (64 - f) / 16) ** 2


def load(f, rest, profile):
    d, h, x, p, r, y = profile(f)
    body = Matrix.Identity(3)
    for angle, axis in ((p, "X"), (r, "Y"), (y, "Z")):
        body = body @ Matrix.Rotation(math.radians(angle), 3, axis)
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


def build(path):
    s, rig = prepare(path)
    profile = curve(PEAK)
    bones = rig.pose.bones
    rest = {b.name: b.head_local.copy() for b in rig.data.bones}
    poses = []
    for i in range(END * 2 + 1):
        f = i / 2
        name, local = source(f)
        rig.animation_data.action = bpy.data.actions[name + "_CrawlerRig"]
        s.frame_set(int(local), subframe=local % 1)
        pose = {b.name: b.rotation_quaternion.copy() for b in bones}
        origin = bones["root"].location.copy()
        if f >= 64:
            origin, R = load(local, rest, profile)
            for k, delta in R.items():
                bone = bones[k]
                base = bone.bone.matrix_local.to_3x3()
                parent = R[bone.parent.name] if bone.parent else Matrix.Identity(3)
                pose[k] = (
                    base.inverted() @ parent.transposed() @ delta @ base
                ).to_quaternion()
        poses.append((origin, pose))
    # Clear channels not driven by this action. Head and jaw rotations remain original.
    action = bpy.data.actions.new(STUDY)
    rig.animation_data.action = action
    for b in bones:
        b.matrix_basis = Matrix.Identity(4)
    previous = {}
    for i, (origin, pose) in enumerate(poses):
        f = i / 2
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
        (77, "Drive 1"),
        (87, "Drive 2"),
        (97, "Impact"),
        (106, "Withdraw"),
        (172, "Rest"),
    ]:
        s.timeline_markers.new(label, frame=f)
    s.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    rig.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Crawler.blend"), compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[-1]).resolve())
