"""Resume a run from the low left plant of Kael #208. Blender 4.3.2, no game export."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import CubicHermiteSpline, CubicSpline

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[-1]).resolve()
for name, digest in {
    "reference.py": "58af4c2e9b9c8f023ebab83df5e7518d2ecc1b5f9b620353e65ddcca62f6c15d",
    "Kael.blend": "f3c51dffdc98205f18932f67bc2c23d3a7a72a73c2fef62a959e457e21684c47",
}.items():
    assert hashlib.sha256((WORK / name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(WORK))
import reference as ref

TAKE = "B_Kael_Reentry"
BLEND = "A_Kael_Crossfade"
PRESS, RUN, END = 120, 146, 218
D0, _, V0 = ref.track(PRESS)
CONTACTS = {
    "L": [(0, 11), (36, 47), (72, 100), (ref.LAND, 124), (146, 157), (182, 193)],
    "R": [(18, 29), (54, 65), (85, 102), (128, 139), (164, 175), (200, 211)],
}
MARKS = {f: s for f, s in ref.MARKS.items() if f < PRESS}
MARKS.update(
    {
        120: "W / simulated",
        124: "Left push ends",
        126: "400 cm per s",
        128: "Right plant",
        132: "Load right",
        139: "Right lift",
        146: "Left / run",
        182: "Next cycle",
        218: "Seam",
    }
)


def load_pilot(path):
    scene, rig = ref.load_pilot(path)
    scene.frame_end = END
    return scene, rig


def track(f):
    if f <= PRESS:
        return ref.track(f)
    elapsed = (f - PRESS) / 60
    u = min(1, elapsed / 0.1)
    v = V0 + (4 - V0) * u * u * (3 - 2 * u)
    d = (
        D0
        + V0 * elapsed
        + (4 - V0) * (0.1 * (u**3 - 0.5 * u**4) + max(0, elapsed - 0.1))
    )
    return d, 0.0, v


# Cubic body motion with matching slopes at both splice points.
poses = [
    [120, *ref.body(120)],
    [123, 0.739, 0.065, -0.014, 5, -10, 37, 11, -21, 51, 56, 59, 0.13],
    [126, 0.824, 0.026, 0.011, 9, -15, 29, 6, -31, 56, 68, 70, 0.114],
    [128, 0.811, -0.006, 0.012, 10, -15, 24, 5, -33, 51, 76, 69, 0.103],
    [132, 0.751, -0.039, 0.014, 6, -9, 26, 6, -22, 33, 73, 62, 0.097],
    [137, 0.833, -0.030, 0.009, -1, 3, 20, 4, 4, 2, 61, 66, 0.087],
    [141, 0.879, -0.005, 0.003, -7, 11, 14, 2, 43, -26, 56, 76, 0.071],
    [146, *ref.period(0)],
]
body = CubicSpline(
    np.array(poses)[:, 0],
    np.array(poses)[:, 1:],
    bc_type=((1, ref.body(120, 1)), (1, ref.period(0, 1))),
)

L0 = ref.left(120)[0]
R0 = track(128)[0] + 0.245
# Distances in world space, support on the same toe even as the heel lifts.
left = ref.curve(
    [
        [120, *ref.left(120)],
        [121, L0, 0, 2, 0.146],
        [124, L0, 0, 35, 0.146],
        [124.5, L0, 0.006, 40, 0.146],
        [128, track(128)[0] - 0.585, 0.163, 78, 0.132],
        [132, track(132)[0] - 0.337, 0.146, 60, 0.119],
        [136, track(136)[0] + 0.173, 0.101, 21, 0.105],
        [140, track(140)[0] + 0.46, 0.088, -8, 0.091],
        [143, track(143)[0] + 0.433, 0.064, -14, 0.083],
        [146, track(146)[0] + 0.29, 0, -9, 0.078],
        [147, track(146)[0] + 0.29, 0, -3, 0.078],
    ]
)
rrows = np.array(
    [
        [120, *ref.right(120)],
        [122, 7.618, 0.097, 5, 0.125],
        [125, 8.044, 0.073, -12, 0.117],
        [128, R0, 0, -8, 0.102],
        [130, R0, 0, 0, 0.102],
        [136, R0, 0, 0, 0.102],
        [139, R0, 0, 33, 0.102],
        [139.5, R0, 0.006, 39, 0.102],
        [142, track(142)[0] - 0.629, 0.079, 62, 0.105],
        [146, track(146)[0] - 0.59, 0.18, 79, 0.108],
    ]
)
rslopes = ref.curve(rrows)(rrows[:, 0], 1)
rslopes[0] = ref.right(120, 1)
rslopes[-1] = ref.swing(18, 1) + [1 / 15, 0, 0, 0]
right = CubicHermiteSpline(rrows[:, 0], rrows[:, 1:], rslopes)


def foot(f, side):
    y, h, angle, x = (left if side == "L" else right)(f)
    # Match the left heel to the next running stride while it is still airborne.
    if side == "L" and 124 < f < RUN:
        u = ref.swing_clock(f, 124, RUN, 0.25, 0.55)
        y, _, _, x = left(u)
    # Decelerate the heel before the first sample within 2 mm of the floor.
    if side == "R" and 126 < f < 128:
        u = min(1.0, (f - 126) / 1.75)
        w = u * u * (3 - 2 * u)
        y += w * (R0 - y)
        x += w * (0.102 - x)
    return y - track(f)[0], h, angle, x


def rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis)


def pose(f, rest):
    h, x, y, p, c, l, g, a, b, e, k, w = body(f)
    pelvis = Vector((x, -y, h))
    R = {
        "Root": Matrix.Identity(3),
        "Pelvis": rot("Z", p) @ rot("X", 0.24 * l) @ rot("Y", -x * 55),
        "Spine": rot("Z", 0.43 * c) @ rot("X", 0.82 * l) @ rot("Y", x * 53),
        "Chest": rot("Z", c) @ rot("X", l) @ rot("Y", x * 82),
        "Head": rot("Z", 0.16 * c) @ rot("X", g) @ rot("Y", x * 28),
    }
    for side, sign, angle, flex in (("L", 1, a, e), ("R", -1, b, k)):

        def name(part, side=side):
            return part + "." + side

        thigh, shin, boot = map(name, ("Thigh", "Shin", "Foot"))
        upper, lower = rest[shin] - rest[thigh], rest[boot] - rest[shin]
        dist, clear, alpha, width = foot(f, side)
        pivot = -0.213 if alpha >= 0 else 0.079
        # Carry the toe-to-heel roll through neutral in the air.
        start, end = (136, 141) if side == "L" else (121, 124.5)
        if start < f < end:
            pivot = -0.213 + 0.292 * ref.ease((f - start) / (end - start))
        sole = Vector((rest[boot].x, pivot, 0))
        R[boot] = rot("X", alpha)
        ankle = Vector((sign * width, pivot - dist, clear)) + R[boot] @ (
            rest[boot] - sole
        )
        hip = pelvis + R["Pelvis"] @ (rest[thigh] - rest["Pelvis"])
        axis = ankle - hip
        length = axis.length
        if length >= upper.length + lower.length:
            raise ValueError(f"{side} f{f} target out of reach {length:.5f}")
        u = axis.normalized()
        pole = Vector((sign * (0.09 + abs(x) * 1.3), -1, 0))
        pole = (pole - u * pole.dot(u)).normalized()
        along = (upper.length_squared - lower.length_squared + length**2) / (2 * length)
        knee = hip + u * along + pole * math.sqrt(upper.length_squared - along**2)
        R[thigh] = upper.rotation_difference(knee - hip).to_matrix()
        R[shin] = lower.rotation_difference(ankle - knee).to_matrix()
        arm, fore, hand = map(name, ("Arm", "Forearm", "Hand"))

        # Shoulder and elbow point independently. Keep the wrist clear of the hip.
        def aim(bone, child, sideways, pitch, sign=sign):
            direction = rot("X", pitch) @ Vector((sign * sideways, 0, -1))
            return (rest[child] - rest[bone]).rotation_difference(direction).to_matrix()

        # On the catch the rear hand passes the folding hip. Give the cuff more room.
        flare = 0.042 * math.sin(math.pi * (f - 114) / 12) ** 2 if 114 < f < 126 else 0
        R[arm] = aim(arm, fore, (w + 0.018 + flare) / 0.28, angle)
        R[fore] = aim(fore, hand, 0.145 - 0.17 * flex / 90, angle - flex - 14)
        R[hand] = R[fore] @ rot("Z", sign * 19) @ rot("X", 8)
    return pelvis, R


def build(source, work):
    s, rig = load_pilot(source)
    bones = rig.pose.bones
    rest = {b.name: b.head_local.copy() for b in rig.data.bones}
    with bpy.data.libraries.load(str(work / "Kael.blend")) as (_, data):
        data.actions = [ref.TAKE]
    original = bpy.data.actions[ref.TAKE]
    assert len(original.fcurves) == 67
    frames = np.arange(END * 4 + 1) / 4
    phase = (frames - RUN) % 36
    u = np.clip((frames - PRESS) / 12, 0, 1)
    weight = u * u * (3 - 2 * u)
    transition = np.flatnonzero((frames > PRESS) & (frames < RUN))
    authored = {}
    for i in transition:
        pelvis, delta = pose(frames[i], rest)
        for b in bones:
            if b.name == "Root":
                continue
            base = b.bone.matrix_local.to_3x3()
            q = (
                base.inverted()
                @ delta[b.parent.name].transposed()
                @ delta[b.name]
                @ base
            ).to_quaternion()
            q.normalize()
            key = b.path_from_id("rotation_quaternion")
            authored.setdefault(key, []).append(q[:])
            if b.name == "Pelvis":
                authored.setdefault(b.path_from_id("location"), []).append(
                    (base.inverted() @ (pelvis - rest[b.name]))[:]
                )
    actions = {t: bpy.data.actions.new(t) for t in (BLEND, TAKE)}
    for act in actions.values():
        act.use_fake_user = True
    for path, keys in authored.items():
        rotcurve = path.endswith("rotation_quaternion")
        fc = [original.fcurves.find(path, index=k) for k in range(len(keys[0]))]

        def sample(times, fc=fc):
            arrays = []
            for curve in fc:
                pts = np.array([k.co[:] for k in curve.keyframe_points])
                arrays.append(np.interp(times, *pts.T))
            return np.stack(arrays, axis=1)

        idle = sample(frames)
        run = sample(phase)
        if rotcurve:
            run *= np.where((idle * run).sum(axis=1, keepdims=True) < 0, -1, 1)
        # A is a phase-aligned local crossfade with normalized quaternion interpolation.
        cross = idle + (run - idle) * weight[:, None]
        if rotcurve:
            cross /= np.linalg.norm(cross, axis=1, keepdims=True)
        splice = np.where((frames <= PRESS)[:, None], idle, run)
        splice[transition] = np.array(keys)
        for name, block in ((BLEND, cross), (TAKE, splice)):
            if rotcurve:
                for i in range(1, len(block)):
                    if np.dot(block[i - 1], block[i]) < 0:
                        block[i] *= -1
            for k, col in enumerate(block.T):
                ch = actions[name].fcurves.new(
                    path, index=k, action_group=fc[k].group.name
                )
                ch.keyframe_points.add(len(col))
                ch.keyframe_points.foreach_set(
                    "co", np.column_stack((frames, col)).astype("f").ravel()
                )
                for key in ch.keyframe_points:
                    key.interpolation = "LINEAR"
                ch.update()
    for f, label in MARKS.items():
        s.timeline_markers.new(label, frame=f)
    for side, rows in CONTACTS.items():
        for a, b in rows:
            if a > 146:
                s.timeline_markers.new("Plant " + side, frame=a)
                s.timeline_markers.new("Lift " + side, frame=b)
    rig.animation_data.action = actions[TAKE]
    bpy.data.actions.remove(original)
    s.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    rig.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "Reentry_R02.blend"), compress=True)
    rig.hide_set(False)
    for o in list(s.objects):
        if o != rig:
            bpy.data.objects.remove(o, do_unlink=True)
    for tr in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(tr)
    for act in list(bpy.data.actions):
        if act.name not in actions:
            bpy.data.actions.remove(act)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Reentry.blend"), compress=True)


if __name__ == "__main__":
    build(*(Path(x).resolve() for x in sys.argv[sys.argv.index("--") + 1 :]))
