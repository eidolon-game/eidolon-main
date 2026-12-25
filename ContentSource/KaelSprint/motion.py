"""Blender 4.3.2. Build the editable study from R02, leaving the pilot untouched."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import CubicHermiteSpline, CubicSpline, PchipInterpolator

HERE = Path(__file__).resolve().parent
PILOT = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
FPS, END = 60, 270
TAKE = "B_Kael_Sprint"
DOWN, FAST, UP, NORMAL = 72, 105, 165, 198
# Times on the 60 Hz clock. These four anchor events carry full steps across both ramps.
BEATS = np.array(
    [
        -36,
        -18,
        0,
        18,
        36,
        54,
        72,
        89.25,
        105,
        120,
        135,
        150,
        165,
        180.75,
        198,
        216,
        234,
        252,
        270,
        288,
        306,
    ],
    float,
)


def ramp(f):
    u = min(1.0, max(0.0, (f - DOWN) / 33))
    y = min(1.0, max(0.0, (f - UP) / 33))
    return u * u * (3 - 2 * u) - y * y * (3 - 2 * y)


def integrated(f, entry):
    u = min(1.0, max(0.0, (f - entry) / 33))
    return 33 * (u**3 - 0.5 * u**4) + max(0.0, f - entry - 33)


def track(f):
    d = (4 * f + 2.5 * (integrated(f, DOWN) - integrated(f, UP))) / FPS
    return d, 0.0, 4.0 + 2.5 * ramp(f)


def duration(f):
    return round(4 * (11 - 3.5 * ramp(f + (4 if DOWN < f < FAST else 0)))) / 4


def interval(f, side):
    beats = BEATS[1::2] if side == "R" else BEATS[::2]
    i = np.searchsorted(beats, f, side="right") - 1
    return beats[i], beats[i + 1]


CONTACTS = {
    s: [(float(f), float(f + duration(f))) for f in BEATS[i::2] if 0 <= f < END]
    for i, s in enumerate("LR")
}
MARKS = {
    DOWN: "Shift down",
    FAST: "650 cm/s",
    UP: "Shift up",
    NORMAL: "400 cm/s",
    END: "Cycle seam",
}
# One smoothly varying phase for trunk, legs and arms, measured in ordinary running frames.
phase = CubicHermiteSpline(
    BEATS, 18 * np.arange(-2, len(BEATS) - 2), [1 + 0.2 * ramp(f) for f in BEATS]
)


def curve(rows, smooth=False):
    a = np.array(rows, dtype=float)
    return (CubicSpline if smooth else PchipInterpolator)(a[:, 0], a[:, 1:])


# f, height, lateral, forward bias, hip yaw, shoulder yaw, lean, gaze,
# left/right upper arm swing (positive back), left/right elbow flexion, spread.
# Pose columns describe the whole gesture, with alternate shoulder and pelvic rotations.
run = [
    [0, 0.834, 0.016, 0, -8, 12, 14, 2, 48, -31, 68, 80, 0.070],
    [4, 0.782, 0.029, 0, -4, 7, 17, 4, 33, -20, 59, 76, 0.079],
    [9, 0.843, 0.022, 0, 2, -2, 15, 3, 3, 12, 64, 62, 0.076],
    [13, 0.881, 0.003, 0, 7, -10, 12, 1, -26, 43, 78, 56, 0.066],
]


def opposite(r):
    f, h, x, y, p, c, l, g, a, b, e, k, w = r
    return [f + 18, h, -x, y, -p, -c, l, g, b, a, k, e, w]


# Each plant uses a fixed floor anchor. The toe or heel stays still through roll.
# Swing arcs are specified relative to the moving frame only during the run.
swing = curve(
    [
        [0, 0.29, 0, -9, 0.078],
        [2, 0.29 - 2 / 15, 0, 0, 0.078],
        [8, 0.29 - 8 / 15, 0, 0, 0.078],
        [11, 0.29 - 11 / 15, 0, 32, 0.078],
        [14, -0.615, 0.072, 60, 0.089],
        [18, -0.59, 0.18, 79, 0.108],
        [22, -0.324, 0.138, 59, 0.113],
        [26, 0.18, 0.091, 18, 0.102],
        [30, 0.46, 0.088, -8, 0.091],
        [33, 0.433, 0.064, -14, 0.083],
        [36, 0.29, 0, -9, 0.078],
    ]
)
stride = np.array(run + [opposite(r) for r in run] + [[36, *run[0][1:]]])
period = CubicSpline(stride[:, 0], stride[:, 1:], bc_type="periodic")


sprint = [
    [0, 0.829, 0.014, 0, -10, 15, 20, 4, 57, -39, 75, 87, 0.075],
    [3.8, 0.786, 0.025, 0, -5, 8, 22, 5, 42, -26, 67, 81, 0.084],
    [8.8, 0.851, 0.019, 0, 3, -3, 20, 4, 1, 14, 71, 69, 0.084],
    [13.1, 0.885, 0.002, 0, 9, -12, 17, 3, -35, 52, 85, 62, 0.073],
]
fast = np.array(sprint + [opposite(row) for row in sprint] + [[36, *sprint[0][1:]]])
high = CubicSpline(fast[:, 0], fast[:, 1:], bc_type="periodic")
# Foot distances relative to the actor for the swing only. The first seven and a half physical
# frames at 6.5 m/s use a world-space anchor while the boot rolls over the toe.
kick = curve(
    [
        [0, 0.255, 0, 6, 0.074],
        [1.5, 0.125, 0, 0, 0.074],
        [7, -0.32, 0, 0, 0.074],
        [11, 0.255 - 6.5 * 7.5 / 60, 0, 40, 0.074],
        [14, -0.737, 0.143, 73, 0.088],
        [18, -0.67, 0.288, 91, 0.095],
        [22, -0.34, 0.287, 70, 0.098],
        [26, 0.16, 0.201, 35, 0.098],
        [30, 0.47, 0.156, 8, 0.082],
        [33, 0.414, 0.099, 0, 0.077],
        [36, 0.255, 0, 6, 0.074],
    ]
)


def stride_target(f, side):
    a, _ = interval(f, side)
    w = ramp(f)
    start = ramp(a)
    t = float(phase(f) - phase(a))
    t_end = float(phase(a + duration(a)) - phase(a))
    lead = 0.29 - 0.035 * start
    width = 0.078 - 0.004 * start
    if f <= a + duration(a):
        u = 11 * t / t_end
        angle = (1 - start) * swing(u)[2] + start * kick(u)[2]
        return lead + track(a)[0] - track(f)[0], 0.0, angle, width
    # Ease the change in support time into free flight before the midpoint.
    blend = min(1.0, (t - t_end) / (18 - t_end))
    u = t + (11 - t_end) * (1 - blend) ** 2
    d, h, angle, lateral = (1 - w) * swing(u) + w * kick(u)
    reach = lead + track(a)[0] - track(a + duration(a))[0]
    startval = (1 - w) * swing(11) + w * kick(11)
    fade = (1 - blend) ** 2
    d += (reach - startval[0]) * fade
    angle += (32 + 8 * start - startval[2]) * fade
    lateral += (width - startval[3]) * fade
    return d, h, angle, lateral


def ease(x):
    t = max(0.0, min(1.0, x))
    return t * t * (3 - 2 * t)


# At the beginning and end of a swing, hold the XY print while the toe clears
# or the heel approaches the ground. The vertical arc and launch clock are unchanged.
def swing_clock(f, a, b, up, down):
    first, last = a + up, b - down
    span = min(3.0, (last - first) * 0.5)
    if f <= first:
        return a
    if f >= last:
        return b
    return (
        f - up * (1 - ease((f - first) / span)) + down * (1 - ease((last - f) / span))
    )


def foot(f, side):
    a, b = interval(f, side)
    d, h, angle, width = stride_target(f, side)
    lift = a + duration(a)
    if lift < f < b:
        # Re-time the planar swing, keeping the vertical clearance and roll clock.
        u = swing_clock(f, lift, b, 0.65, 0.55)
        d, _, _, width = stride_target(u, side)
        d += track(u)[0] - track(f)[0]
        t = phase(f) - phase(a)
        if ramp(b) < 0.6 and t > 26:
            # Transfer from toe to heel in flight only for a heel-first landing.
            pivot = -0.213 + 0.292 * ease((t - 26) / 5)
        else:
            pivot = -0.213
    else:
        pivot = -0.213 if angle >= 0 else 0.079
    return d, h, angle, width, pivot


def rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis)


def pose(f, rest):
    t = float(phase(f) % 36)
    blend = ramp(f)
    h, x, y, p, c, l, g, a, b, e, k, w = (1 - blend) * period(t) + blend * high(t)
    # Accelerate by inclining the torso, release by lifting the chest.
    l += (4.5 if f < FAST else -3.5) * math.sin(math.pi * blend) ** 2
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
        dist, clear, alpha, width, pivot = foot(f, side)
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

        R[arm] = aim(arm, fore, (w + 0.018) / 0.28, angle)
        R[fore] = aim(fore, hand, 0.145 - 0.17 * flex / 90, angle - flex - 14)
        R[hand] = R[fore] @ rot("Z", sign * 19) @ rot("X", 8)
    return pelvis, R


def load_pilot(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PILOT:
        raise ValueError("Expected the public R02 pilot from #88")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = FPS
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(path), bone_heuristic="BLENDER")
    (rig,) = [o for o in s.objects if o.type == "ARMATURE"]
    assert len(rig.data.bones) == 17
    for t in rig.animation_data.nla_tracks:
        t.mute = True
    return s, rig


def build(path, work):
    s, rig = load_pilot(path)
    bones = rig.pose.bones
    rest = {b.name: b.head_local.copy() for b in rig.data.bones}
    action = bpy.data.actions.new(TAKE)
    action.use_fake_user = True
    rig.animation_data.action = action
    prev = {}
    for i in range(END * 4 + 1):
        f = i * 0.25
        pelvis, delta = pose(f, rest)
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
            if b.name in prev and q.dot(prev[b.name]) < 0:
                q.negate()
            prev[b.name] = q.copy()
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion = q
            b.keyframe_insert("rotation_quaternion", frame=f, group=b.name)
            if b.name == "Pelvis":
                b.location = base.inverted() @ (pelvis - rest[b.name])
                b.keyframe_insert("location", frame=f, group=b.name)
    for fc in action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"
    for side, rows in CONTACTS.items():
        for plant, lift in rows:
            for label, f in [("Plant", plant), ("Lift", lift)]:
                s.timeline_markers.new(f"{label} {side} / {f:g}", frame=round(f))
    for f, label in MARKS.items():
        s.timeline_markers.new(label, frame=f)
    s.frame_set(0)
    # A local, self-contained rig + body for the artist. Do not republish the pilot.
    bpy.context.preferences.filepaths.save_version = 0
    rig.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "Sprint_R02.blend"), compress=True)
    rig.hide_set(False)
    for o in list(s.objects):
        if o != rig:
            bpy.data.objects.remove(o, do_unlink=True)
    for tr in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(tr)
    for act in list(bpy.data.actions):
        if act != action:
            bpy.data.actions.remove(act)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Sprint.blend"), compress=True)


if __name__ == "__main__":
    build(*(Path(x).resolve() for x in sys.argv[sys.argv.index("--") + 1 :]))
