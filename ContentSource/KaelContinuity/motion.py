"""Blender 4.3.2. Build the editable study from R02, leaving the pilot untouched."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import CubicSpline, PchipInterpolator

HERE = Path(__file__).resolve().parent
PILOT = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
FPS, END = 60, 168
TAKE = "B_Kael_Continuity"
Q = 102
LAND = Q + FPS * 2 / 9.8
D1 = 5.2
D2 = D1 + 8.5 * (LAND - Q) / FPS
D3 = D2 + 8.5 * 0.25 / 3
MARKS = {
    0: "FootLeft",
    18: "FootRight",
    36: "FootLeft",
    54: "FootRight",
    72: "Brake • FootLeft",
    84: "Stop",
    85: "FootRight",
    Q: "Q • Launch",
    115: "Ground • FootLeft (first full frame)",
    120: "Q gate • conditional",
    125: "FootRight",
    142: "FootLeft",
    155: "FootRight",
    162: "Idle",
}
# Intervals include both ends. Coordinates are in metres, +distance along -Y.
CONTACTS = {
    "L": [(0, 11), (36, 47), (72, 100), (LAND, 122), (142, END)],
    "R": [(18, 29), (54, 65), (85, Q), (125, 145), (155, END)],
}


def track(f):
    """External test carriage, never keyed on the rig. Free flight follows LaunchCharacter."""
    if f < 72:
        return f / 15, 0.0, 4.0
    if f < 84:
        u = (84 - f) / 12
        return D1 - 0.4 * u * u, 0.0, 4 * u
    if f < Q:
        return D1, 0.0, 0.0
    if f < LAND:
        t = (f - Q) / FPS
        return D1 + 8.5 * t, t - 4.9 * t * t, 8.5
    u = max(0, 1 - (f - LAND) / 15)
    return D3 - (D3 - D2) * u**3, 0.0, 8.5 * u * u


def curve(rows, smooth=False):
    a = np.array(rows, dtype=float)
    return (CubicSpline if smooth else PchipInterpolator)(a[:, 0], a[:, 1:])


# f, height, lateral, forward bias, hip yaw, shoulder yaw, lean, gaze,
# left/right upper arm swing (positive back), left/right elbow flexion, spread.
# Pose columns describe the whole gesture, including the counter-swing through the brakes.
run = [
    [0, 0.834, 0.016, 0, -8, 12, 14, 2, 48, -31, 68, 80, 0.070],
    [4, 0.782, 0.029, 0, -4, 7, 17, 4, 33, -20, 59, 76, 0.079],
    [9, 0.843, 0.022, 0, 2, -2, 15, 3, 3, 12, 64, 62, 0.076],
    [13, 0.881, 0.003, 0, 7, -10, 12, 1, -26, 43, 78, 56, 0.066],
]


def opposite(r):
    f, h, x, y, p, c, l, g, a, b, e, k, w = r
    return [f + 18, h, -x, y, -p, -c, l, g, b, a, k, e, w]


body = curve(
    run
    + [opposite(r) for r in run]
    + [[r[0] + 36, *r[1:]] for r in run]
    + [opposite([r[0] + 36, *r[1:]]) for r in run]
    + [
        [72, 0.834, 0.016, 0, -8, 12, 14, 2, 48, -31, 68, 80, 0.070],
        [76, 0.749, 0.048, -0.042, -5, 6, 6, 0, 33, -17, 47, 69, 0.099],
        [81, 0.701, 0.064, -0.048, -1, -3, 3, 1, 7, 17, 42, 49, 0.129],
        [85, 0.756, 0.025, -0.022, 5, -11, 11, 5, -23, 34, 52, 43, 0.12],
        [90, 0.822, -0.022, 0.008, 6, -9, 17, 4, -15, 21, 50, 45, 0.096],
        [95, 0.802, -0.027, 0, 5, -3, 18, 3, 2, 13, 44, 48, 0.09],
        [100, 0.721, -0.055, 0.019, 3, 8, 31, 9, 38, 5, 45, 56, 0.119],
        [102, 0.742, -0.057, 0.069, 1, 13, 37, 11, 54, -8, 47, 63, 0.121],
        [105, 0.795, -0.038, 0.082, -4, 16, 45, 14, 66, -28, 51, 80, 0.093],
        [109, 0.807, 0.003, 0.013, -11, 17, 47, 14, 58, -32, 62, 86, 0.086],
        [112, 0.778, 0.024, -0.019, -12, 13, 37, 10, 37, -12, 66, 79, 0.108],
        [LAND, 0.764, 0.036, -0.033, -9, 7, 26, 6, 21, 12, 70, 69, 0.143],
        [118, 0.628, 0.073, -0.064, -4, 2, 34, 14, 2, 31, 65, 58, 0.161],
        [121, 0.669, 0.075, -0.036, 2, -6, 39, 13, -13, 46, 57, 51, 0.142],
        [125, 0.751, 0.022, 0.016, 7, -13, 33, 7, -21, 48, 54, 49, 0.121],
        [129, 0.742, -0.038, 0.049, 8, -11, 24, 3, -11, 32, 46, 53, 0.119],
        [135, 0.796, -0.073, 0.04, 5, -2, 14, 1, 14, 11, 38, 48, 0.104],
        [142, 0.853, -0.036, 0.016, 3, 4, 8, -1, 18, -6, 30, 31, 0.095],
        [147, 0.864, 0.026, 0.004, 1, 3, 5, 0, 8, -4, 19, 14, 0.084],
        [155, 0.898, 0.021, 0, 0, -2, 3, 1, -5, 2, 9, 7, 0.079],
        [162, 0.92, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.078],
        [168, 0.92, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.078],
    ],
    True,
)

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
# f, world footprint, clearance of lowest sole point, pitch, unsigned lateral stance
left = curve(
    [
        [72, 5.09, 0, -9, 0.078],
        [74, 5.09, 0, 0, 0.078],
        [94, 5.09, 0, 0, 0.078],
        [100, 5.09, 0, 22, 0.078],
        [102, 5.18, 0.049, 42, 0.083],
        [105, 5.62, 0.175, 61, 0.092],
        [109, 6.40, 0.199, 30, 0.112],
        [112, 7.05, 0.114, -5, 0.139],
        [LAND, D2 + 0.34, 0, -10, 0.146],
        [116, D2 + 0.34, 0, 0, 0.146],
        [120, D2 + 0.34, 0, 0, 0.146],
        [122, D2 + 0.34, 0, 24, 0.146],
        [127, D2 + 0.34, 0.073, 42, 0.156],
        [132, D3 - 0.29, 0.096, 29, 0.167],
        [138, D3 - 0.036, 0.034, 1, 0.118],
        [142, D3, 0, -5, 0.098],
        [144, D3, 0, 0, 0.098],
        [END, D3, 0, 0, 0.098],
    ]
)
right = curve(
    [
        [65, 3.89, 0, 32, 0.078],
        [68, 3.93, 0.072, 60, 0.089],
        [72, 4.21, 0.18, 79, 0.108],
        [76, 4.61, 0.145, 58, 0.138],
        [81, 5.16, 0.071, 7, 0.148],
        [85, 5.322, 0, -7, 0.14],
        [87, 5.322, 0, 0, 0.14],
        [100, 5.322, 0, 0, 0.14],
        [102, 5.322, 0, 16, 0.14],
        [105, 5.353, 0.043, 47, 0.144],
        [109, 5.715, 0.103, 70, 0.151],
        [112, 6.072, 0.125, 74, 0.136],
        [LAND, 6.35, 0.157, 69, 0.115],
        [118, 6.878, 0.16, 51, 0.119],
        [122, D3 - 0.085, 0.087, 3, 0.126],
        [125, D3 + 0.12, 0, -10, 0.125],
        [127, D3 + 0.12, 0, 0, 0.125],
        [143, D3 + 0.12, 0, 0, 0.125],
        [145, D3 + 0.12, 0, 8, 0.125],
        [150, D3 + 0.079, 0.034, 11, 0.12],
        [155, D3, 0, 0, 0.098],
        [END, D3, 0, 0, 0.098],
    ]
)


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
    d, z, _ = track(f)
    if f >= 72:
        table = left if side == "L" else right
        windows = (
            [(100, LAND, 0.55, 0.45), (122, 142, 0.9, 1.0)]
            if side == "L"
            else [(65, 85, 0.6, 0.8), (102, 125, 0.8, 0.6), (145, 155, 1.0, 1.0)]
        )
        u = f
        for first, last, start, end in windows:
            if first < f < last:
                u = swing_clock(f, first, last, start, end)
        y, _, _, x = table(u)
        _, h, a, _ = table(f)
        return y - d, h - z, a, x
    t = (f - (18 if side == "R" else 0)) % 36
    _, h, a, _ = swing(t)
    u = swing_clock(t, 11, 36, 0.65, 0.55)
    y, _, _, x = swing(u)
    return y + (u - t) / 15, h, a, x


def fulcrum(f, side, alpha):
    # Smooth the change from toe to heel when the foot rotates through neutral in air.
    if f < 72:
        t = (f - (18 if side == "R" else 0)) % 36
        if 26 < t < 31:
            return -0.213 + 0.292 * ease((t - 26) / 5)
    else:
        windows = ((110, 113.5), (136, 141)) if side == "L" else ((79, 84), (121, 124))
        for a, b in windows:
            if a < f < b:
                return -0.213 + 0.292 * ease((f - a) / (b - a))
    return -0.213 if alpha >= 0 else 0.079


def rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis)


def pose(f, rest):
    h, x, y, p, c, l, g, a, b, e, k, w = body(min(162, f))
    if f < 72:
        # Exact periodic cubic for the common stride and its boundary derivatives.
        h, x, y, p, c, l, g, a, b, e, k, w = period(f % 36)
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
        pivot = fulcrum(f, side, alpha)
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
        pole = Vector(
            (sign * (0.09 + abs(x) * 1.3) * min(1, max(0, (162 - f) / 12)), -1, 0)
        )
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


stride = np.array(run + [opposite(r) for r in run] + [[36, *run[0][1:]]])
period = CubicSpline(stride[:, 0], stride[:, 1:], bc_type="periodic")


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
    rig.animation_data.action = bpy.data.actions["Idle_Kael"]
    s.frame_set(2, subframe=0.5)
    idle = {b.name: b.rotation_quaternion.copy() for b in bones}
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
            if f >= 152 and b.name.split(".")[0] not in {
                "Thigh",
                "Shin",
                "Foot",
                "Pelvis",
            }:
                t = min(1.0, (f - 152) / 10)
                q = q.slerp(idle[b.name], t * t * (3 - 2 * t))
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
    for f, label in MARKS.items():
        s.timeline_markers.new(label, frame=f)
    s.frame_set(0)
    # A local, self-contained rig + body for the artist. Do not republish the pilot.
    bpy.context.preferences.filepaths.save_version = 0
    rig.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "Kael_R02.blend"), compress=True)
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
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Kael.blend"), compress=True)


if __name__ == "__main__":
    build(*(Path(x).resolve() for x in sys.argv[sys.argv.index("--") + 1 :]))
