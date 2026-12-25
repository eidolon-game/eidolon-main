"""Marrow Ram on the #149 rig. External lane motion is only applied in the review."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
DIGEST = "01a1ca6f3953324bbb46b734e3536bde89835055e2ad3a608a4d8c104ec88a99"
TAKE = "B_Ram_ChargeBeam"
LAUNCH = 69
HIT = 99.8
READY = HIT + 120
END = 222
BEAM = 7.65
CENTER = Vector((0, 0, 0.87))
HEAD = Vector((0, -0.619, 0.891))
LEGS = ["Fore_L", "Fore_R", "Hind_L", "Hind_R"]


def distance(f):
    return min(HIT - LAUNCH, max(0.0, f - LAUNCH)) * 0.2


def read(work):
    src = work / "Ram.glb"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == DIGEST
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(src), bone_heuristic="BLENDER")
    rig = bpy.data.objects["Ram"]
    mesh = bpy.data.objects["MarrowRam19"]
    assert len(mesh.data.vertices) == 60045 and len(mesh.data.polygons) == 93548
    assert len(rig.data.bones) == 15
    rig.animation_data.use_nla = False
    (act,) = bpy.data.actions
    assert act.name.startswith("Ram19_TwoScrapes_115") and tuple(act.frame_range) == (
        0,
        69,
    )
    rig.animation_data.action = act
    s.frame_set(0)
    return s, rig, mesh, act


def smooth(x):
    t = min(1.0, max(0.0, x))
    return t * t * (3 - 2 * t)


def rot(i, angle):
    return Quaternion(
        Vector((int(i == 0), int(i == 1), int(i == 2))), math.radians(angle)
    )


def solve(anchors, hip, ankle, fold):
    # Same two-segment convention as ReviewMarrowRam/rig.py, without stretching.
    a, b, c = anchors
    u, v = b - a, c - b
    axis = ankle - hip
    span = axis.length
    if not abs(u.length - v.length) < span < u.length + v.length:
        raise ValueError((span, u.length + v.length))
    axis.normalize()
    along = (u.length_squared - v.length_squared + span * span) / (2 * span)
    pole = u - u.project(c - a) + Vector((0, fold, 0))
    normal = (pole - axis * pole.dot(axis)).normalized()
    knee = (
        hip
        + axis * along
        + normal * math.sqrt(max(0, u.length_squared - along * along))
    )
    return u.rotation_difference(knee - hip), v.rotation_difference(ankle - knee)


# Body translation in metres, then body pitch, bank, head pitch, yaw and roll.
# Two staggered bounds end with the rear pair driving and the forefeet reaching.
keys = np.array(
    [
        [67, 0.0017101, -0.0743602, -0.0592568, 2.434283, 0.11401, 19, 0, 0.380018],
        [68.3, 0, -0.073, -0.123, 0.2, 0, 17, 0, 0],
        [69, 0, -0.111, -0.129, -0.5, 0, 16, 0, 0],
        [69.8, 0.002, -0.046, -0.108, -1, 0, 14, 0, 0],
        [71, 0.006, 0.003, -0.041, -2, -0.8, 11, 0, 1],
        [73, 0.008, 0.008, -0.007, 0, -1.2, 12, 0, 1],
        [75, 0, 0.012, -0.094, 3, -0.4, 15, 0, -1],
        [76.9, -0.009, 0.016, -0.166, 5, 1.7, 14, 0, -2],
        [78.4, -0.014, -0.001, -0.120, 2, 2, 12, 0, -1],
        [80, -0.006, -0.022, -0.042, -2, 1.2, 10, 0, 0],
        [81.6, 0, -0.025, -0.042, -4, 0, 12, 0, 1],
        [83.1, 0.011, -0.019, -0.132, -4, -1.8, 16, 0, 1.5],
        [84.5, 0.014, -0.009, -0.15, -3, -2, 16, 0, 1.5],
        [86.4, 0.006, 0.003, -0.041, -2, -0.8, 11, 0, 1],
        [88.4, 0.008, 0.008, -0.007, 0, -1.2, 12, 0, 1],
        [90.4, 0, 0.012, -0.094, 3, -0.4, 15, 0, -1],
        [92.3, -0.009, 0.016, -0.166, 5, 1.7, 14, 0, -2],
        [93.8, -0.014, -0.001, -0.120, 2, 2, 12, 0, -1],
        [95.4, -0.006, -0.022, -0.042, -2, 1.2, 10, 0, 0],
        [97, 0, -0.025, -0.06, -3, 0, 12, 0, 1],
        [98.4, 0.006, -0.017, -0.12, -1, -0.8, 14, 0, 1],
        [99.8, 0.009, -0.074, -0.134, 1, -1, 12, 0, 0],
        [100.4, 0.009, -0.088, -0.147, 2, -1, 14, 0, 0],
        [102, 0.012, -0.064, -0.208, 4, -3, 20, 3, -6],
        [104, 0.025, 0.048, -0.184, 2, -5, 9, 10, -10],
        [108, 0.024, 0.107, -0.126, -4, -5, -9, 15, -18],
        [113, 0.014, 0.062, -0.185, -1, -2, -3, 13, -15],
        [119, -0.011, 0.052, -0.212, 3, 3, 8, 7, -13],
        [127, -0.02, 0.067, -0.168, 1, 3, 5, 9, -12],
        [141, -0.005, 0.046, -0.181, 3, 0, 9, 13, -9],
        [158, 0.017, 0.031, -0.135, 2, -2.5, 6, 9, -7],
        [169, 0.013, 0.024, -0.12, 1, -1, 4, 0, -2],
        [175, 0, 0.021, -0.11, 1, 2, 2, -7, 7],
        [182, -0.006, 0.019, -0.12, 2, 0, 5, 6, -6],
        [189, -0.008, 0.02, -0.116, 1, 0, 4, -3, 3],
        [198, -0.008, 0.007, -0.072, -1, 1, -1, 0, 0],
        [207, 0.005, -0.004, -0.035, -1, 0, -2, 0, 0],
        [217, 0, 0, 0, 0, 0, 0, 0, 0],
        [222, 0, 0, 0, 0, 0, 0, 0, 0],
    ]
)
curve = PchipInterpolator(keys[:, 0], keys[:, 1:], axis=0)

# (first frame of support, last, world Y minus the initial ankle Y, lateral spread)
# The rear pair takes a balancing step after the head rebounds.
plants = {
    "Fore_L": [
        (67, 67.1, 0, 0),
        (76.3, 79.2, -1.61, 0.013),
        (91.7, 94.6, -4.69, 0.013),
        (101.3, 145, -6.27, 0.065),
        (157, END, -6.16, 0),
    ],
    "Fore_R": [
        (67, 67.9, 0, 0),
        (75, 77.9, -1.35, 0.006),
        (90.4, 93.3, -4.43, 0.006),
        (100.5, 126, -6.34, 0.04),
        (139, END, -6.16, 0),
    ],
    "Hind_L": [
        (67, 70.2, 0, 0),
        (82.9, 85.8, -3.08, 0.009),
        (98.2, 115, -6.09, 0.035),
        (127, END, -6.16, 0),
    ],
    "Hind_R": [
        (67, 69.4, 0, 0),
        (81.6, 84.5, -2.82, 0.011),
        (97.1, 105, -5.985, 0.025),
        (114, END, -6.16, 0),
    ],
}


def foot_target(f, leg):
    s = 1 if leg.endswith("L") else -1
    front = leg.startswith("Fore")
    for index, (a, b, y, dx) in enumerate(plants[leg]):
        if a <= f <= b:
            return Vector((s * dx, y + distance(f), 0)), 0, 0
        if f < a:
            _, last, y0, x0 = plants[leg][index - 1]
            t = (f - last) / (a - last)
            air = math.sin(math.pi * t)
            stride = last < HIT
            # Hermite interpolation in body space. Match the planted foot velocity
            # at release and touchdown. Ease-out tangent length is limited in swing.
            m0 = 0.20 * min(a - last, 4.2) if LAUNCH < last < HIT else 0
            m1 = 0.20 * min(a - last, 4.2) if LAUNCH < a < HIT else 0
            rel = (y0 + distance(last)) * (1 - smooth(t)) + (y + distance(a)) * smooth(
                t
            )
            rel += m0 * t * (1 - t) ** 2 - m1 * t * t * (1 - t)
            lift = (0.322 if front else 0.281) if stride else 0.094
            if last > 94 and front:
                lift = 0.208
            z = lift * air**1.43 * (1 + 0.14 * math.cos(math.pi * t))
            xx = x0 + (dx - x0) * smooth(t) + (0.05 if stride else 0.012) * air**2
            pitch = (22 if stride else 6) * air**1.62 * math.cos(math.pi * t)
            return Vector((s * xx, rel, z)), pitch, air**1.5
    raise ValueError(f)


def sample(f, s, rig, chains, headpoints):
    bones = rig.pose.bones
    if f <= 67:
        s.frame_set(int(f), subframe=f % 1)
        return bones["Barrel"].location.copy(), {
            b.name: b.rotation_quaternion.copy() for b in bones if b.name != "Root"
        }
    x, y, z, pitch, roll, bend, yaw, twist = curve(f)
    body = rot(1, roll) @ rot(0, pitch)
    head = rot(2, yaw) @ rot(1, twist) @ rot(0, bend)
    if 98.4 <= f <= 102:
        # Keep the actual leading point on the plane for ten milliseconds.
        anchor = CENTER + body @ (HEAD - CENTER)
        tip = anchor.y + np.min(headpoints @ np.array((body @ head).to_matrix())[1])
        correction = distance(HIT) - BEAM - tip - y
        y += correction * smooth((f - 98.4) / 1.4) * smooth((102 - f) / 1.6)
    delta = Vector((x, y, z))
    targets = {}
    for leg in LEGS:
        rest = chains[leg]
        hip = CENTER + delta + body @ (rest[0] - CENTER)
        off, angle, tuck = foot_target(f, leg)
        ankle = rest[2] + off
        foot = rot(0, angle)
        # Keep a small amount of bend even as the heel reaches forward.
        maxspan = (rest[1] - rest[0]).length + (rest[2] - rest[1]).length - 0.006
        planar = (hip - ankle).xy.length_squared
        allowed = math.sqrt(maxspan**2 - planar)
        if hip.z > ankle.z + allowed:
            delta.z -= hip.z - ankle.z - allowed
        targets[leg] = ankle, foot, tuck
    q = {"Barrel": body, "Head": head}
    for leg, (ankle, foot, tuck) in targets.items():
        front = leg.startswith("Fore")
        rest = chains[leg]
        hip = CENTER + delta + body @ (rest[0] - CENTER)
        fold = (0.025 * smooth((END - 5 - f) / 26) if front else 0) + (
            0.053 if front else -0.12
        ) * tuck
        upper, shank = solve(rest, hip, ankle, fold)
        q["Upper_" + leg] = body.inverted() @ upper
        q["Shank_" + leg] = upper.inverted() @ shank
        q["Hoof_" + leg] = shank.inverted() @ foot
    return delta, q


def build(work):
    s, rig, mesh, act = read(work)
    chains = {
        leg: [
            rig.data.bones[p + "_" + leg].head_local.copy()
            for p in ["Upper", "Shank", "Hoof"]
        ]
        for leg in LEGS
    }
    h = mesh.vertex_groups["Head"].index
    headpoints = np.array(
        [
            v.co[:]
            for v in mesh.data.vertices
            if any(g.group == h and g.weight > 0.999 for g in v.groups)
        ]
    ) - np.array(HEAD)
    frames = []
    for i in range(END * 10 + 1):
        f = i / 10
        if i % 10 and not 67 < f < 116 and not (116 < f < 158 and i % 2 == 0):
            continue
        frames.append((f, *sample(f, s, rig, chains, headpoints)))
    for track in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(track)
    act.use_fake_user = True
    rig.animation_data.action = bpy.data.actions.new(TAKE)
    prior = {}
    for f, delta, q in frames:
        b = rig.pose.bones["Barrel"]
        b.location = delta
        b.keyframe_insert("location", frame=f, group="Barrel")
        for n, r in q.items():
            b = rig.pose.bones[n]
            b.rotation_mode = "QUATERNION"
            if n in prior:
                r.make_compatible(prior[n])
            prior[n] = r.copy()
            b.rotation_quaternion = r
            b.keyframe_insert("rotation_quaternion", frame=f, group=n)
    for fc in rig.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    for f, tag in [
        (0, "First scrape"),
        (36, "Second scrape"),
        (69, "Charge"),
        (100, "Beam"),
        (102, "Absorb"),
        (108, "Rebound"),
        (220, "Ready to retreat"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    s.frame_set(0)
    rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Ram.blend"), compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[-1]).resolve())
