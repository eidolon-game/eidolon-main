"""R02, continuous walking arc. Blender timeline in frames at 60 Hz."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.integrate import cumulative_simpson
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(WORK))
from pivot import PILOT, mix, sample, smooth, solve, yaw

TAKE = "B_Kael_WalkingArc"
END = 900
SPEED = 0.872
STEP = 0.436
LIFT = 210
BRAKE = 720
RATE = 60


def read(model):
    assert hashlib.sha256(model.read_bytes()).hexdigest() == PILOT
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = RATE
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(model), bone_heuristic="BLENDER")
    (rig,) = [o for o in s.objects if o.type == "ARMATURE"]
    assert len(rig.data.bones) == 17
    for t in rig.animation_data.nla_tracks:
        t.mute = True
    return s, rig


def facing(f):
    return 90 * smooth((f - 540) / 180)


def speed(f):
    return SPEED * min(1, max(0, (f - LIFT) / 30), max(0, (750 - f) / 30))


clock = np.arange(END * 4 + 1) / 4
vel = np.array([speed(f) for f in clock])
heading = np.deg2rad([facing(f) for f in clock])
xy = cumulative_simpson(
    np.column_stack((np.sin(heading), -np.cos(heading))) * vel[:, None],
    x=clock / RATE,
    axis=0,
    initial=0,
)
travel = cumulative_simpson(vel, x=clock / RATE, initial=0)


def path(f):
    i = round(f * 4)
    return Vector((xy[i, 0], xy[i, 1], 0)), facing(f), speed(f), travel[i]


def curve(knots):
    return PchipInterpolator(*np.array(knots).T)


def rx(angle):
    return Matrix.Rotation(math.radians(angle), 3, "X")


def ry(angle):
    return Matrix.Rotation(math.radians(angle), 3, "Y")


# World-space ankle targets on a flat foot. Each footprint is placed on
# the tangent it will cross at mid-stance. The outside foot travels further.
def print_at(f, side):
    sign = 1 if side == "L" else -1
    if f == 0 or f == 750:
        point, angle, *_ = path(f)
    elif f == 720:
        point, angle, *_ = path(750)
    else:
        point, angle, *_ = path(f + 15)
    return point + yaw(angle) @ Vector((sign * 0.098, 0, 0)), angle


def schedule(side):
    starts = [0] + list(range(240 if side == "L" else 270, 721, 60))
    if side == "R":
        starts.append(750)
    stops = []
    for f in starts:
        if not f:
            end = LIFT if side == "L" else 245
        elif f in (720, 750):
            end = END
        else:
            end = f + 35
        stops.append(end)
    return [(a, b, *print_at(a, side)) for a, b in zip(starts, stops)]


CONTACTS = {s: schedule(s) for s in "LR"}


# Negative pitch lifts the toe around the heel. Positive pitch rolls off the toe.
def ankle_goal(f, side, rest):
    sign = 1 if side == "L" else -1
    lifts = CONTACTS[side]
    for k, (a, b, fixed, angle) in enumerate(lifts):
        if f > b:
            continue
        base = fixed
        clearance = 0.0
        pitch = 0.0
        if f < a:
            _, before, previous, oldangle = lifts[k - 1]
            phase = (f - before) / (a - before)
            w = smooth((phase - 0.045) / 0.91)
            base = previous.lerp(fixed, w)
            # Open the outer swing on the turn to keep it clear of the planted boot.
            arc = 0.011 + (0.032 if sign < 0 else 0.004) * smooth(
                abs(angle - oldangle) / 22
            )
            base.x += sign * arc * math.sin(math.pi * w) * math.cos(math.radians(angle))
            base.y += sign * arc * math.sin(math.pi * w) * math.sin(math.radians(angle))
            angle = oldangle + (angle - oldangle) * w
            clearance = (0.051 if a in (240, 750) else 0.064) * math.sin(
                math.pi * phase
            ) ** 1.6
            start = 8 if a == 240 else (13 if a == 750 else 16)
            finish = 4 if a == 750 else 8
            pitch = (
                start
                + (5 if a != 240 else 1) * math.sin(math.pi * min(1, phase / 0.48)) ** 2
                - (start + finish) * smooth((phase - 0.12) / 0.75)
            )
        elif a and f < a + 6:
            pitch = -(4 if a == 750 else 8) * smooth((a + 6 - f) / 6)
        elif b != END and f > b - 10:
            pitch = (8 if b == LIFT else (13 if b == 725 else 16)) * smooth(
                (f - b + 10) / 10
            )
        pivot = -0.213 if pitch >= 0 else 0.079
        local = Vector((rest.x, pivot, 0))
        foot = rx(pitch)
        ankle = base + yaw(angle) @ (
            Vector((0, pivot, clearance)) + foot @ (rest - local)
        )
        return ankle, angle, pitch
    raise ValueError(f)


start_x = curve(
    [
        (180, 0),
        (192, 0.013),
        (202, -0.029),
        (212, -0.062),
        (221, -0.054),
        (233, -0.027),
        (240, 0),
    ]
)
start_h = curve(
    [
        (180, 0.92),
        (192, 0.914),
        (202, 0.89),
        (210, 0.881),
        (220, 0.904),
        (228, 0.898),
        (240, 0.875),
    ]
)
end_x = curve(
    [
        (720, 0),
        (730, 0.045),
        (736, 0.052),
        (747, 0.019),
        (754, -0.018),
        (765, -0.009),
        (782, 0),
    ]
)
end_h = curve(
    [
        (720, 0.875),
        (726, 0.867),
        (735, 0.887),
        (746, 0.903),
        (752, 0.894),
        (760, 0.899),
        (773, 0.917),
        (782, 0.92),
    ]
)


def add_rotation(q, bones, name, rot):
    frame = bones[name].bone.matrix_local.to_3x3()
    q[name] = (frame.inverted() @ rot @ frame).to_quaternion() @ q[name]


def animate(f, s, rig, rest, walk, idle):
    bones = rig.pose.bones
    t = max(0, min(f - 180, END - f))
    weight = smooth((f - 195) / 45) * smooth((767 - f) / 47)
    a = sample(s, rig, idle, 2.5 + f % 180)
    if f <= 180 or f >= 782:
        return a
    b = sample(s, rig, walk, 2.5 + f % 60)
    q, _ = mix(a, b, weight)
    center, angle, _, _ = path(f)
    turn = yaw(angle)
    phase = math.tau * (f - 240) / 60
    if f < 240:
        x, h = start_x(f), start_h(f)
    elif f <= 720:
        x = 0.044 * math.sin(phase)
        h = 0.875 + 0.029 * math.sin(phase) ** 2
    else:
        x, h = end_x(f), end_h(f)
    if f >= 756:
        base = bones["Pelvis"].bone.matrix_local.to_3x3()
        idle_height = rest["Pelvis"].z + (base @ a[1]).z
        h = h + (idle_height - h) * smooth((f - 756) / 26)
    lead = facing(f + 25) - angle
    pelvis = Vector((float(x) + 0.00054 * lead, 0, float(h)))
    # Rotate into the bend from the gaze through the trunk and finally the hips.
    drop = 3.4 * weight + 4.5 * smooth((f - 182) / 22) * smooth((233 - f) / 23)
    recoil = 3.25 * smooth((f - 707) / 23) * smooth((760 - f) / 30)
    twist = weight * math.cos(phase)
    add_rotation(
        q, bones, "Pelvis", yaw(-4.3 * twist + 0.09 * lead) @ ry(-35 * float(x))
    )
    add_rotation(
        q,
        bones,
        "Spine",
        yaw(4.1 * twist + 0.11 * lead)
        @ ry(37 * float(x) + 0.035 * lead)
        @ rx(0.46 * drop - 0.48 * recoil),
    )
    add_rotation(
        q,
        bones,
        "Chest",
        yaw(1.7 * twist + 0.20 * lead)
        @ ry(0.055 * lead)
        @ rx(0.54 * drop - 0.52 * recoil),
    )
    add_rotation(
        q,
        bones,
        "Head",
        yaw(-1.5 * twist + 0.60 * lead)
        @ ry(-0.035 * lead)
        @ rx(-0.74 * drop + 0.6 * recoil),
    )
    for side, sign in (("L", 1), ("R", -1)):
        room = 3.2 * smooth((f - 530) / 52) * smooth((738 - f) / 48)
        add_rotation(q, bones, "Arm." + side, ry(-sign * room))
    basis = bones["Pelvis"].bone.matrix_local.to_3x3()
    rot = {"Pelvis": basis @ q["Pelvis"].to_matrix() @ basis.inverted()}
    for side, sign in (("L", 1), ("R", -1)):
        ankle, foot_angle, pitch = ankle_goal(f, side, rest["Foot." + side])
        ankle = turn.transposed() @ (ankle - center)
        orient = yaw(foot_angle - angle) @ rx(pitch)
        direction = yaw(0.4 * (foot_angle - angle)) @ Vector(
            (sign * 0.095 * smooth(t / 25) * smooth((782 - f) / 30), -1, 0)
        )
        try:
            solve(bones, rest, q, pelvis, rot, side, ankle, orient, direction)
        except ValueError as err:
            raise RuntimeError((f, side, ankle, pelvis)) from err
    return q, basis.inverted() @ (pelvis - rest["Pelvis"])


def build(model, work):
    s, rig = read(model)
    rest = {b.name: b.head_local.copy() for b in rig.data.bones}
    walk, idle = bpy.data.actions["Walk_Kael"], bpy.data.actions["Idle_Kael"]
    bones = rig.pose.bones
    for obj in s.objects:
        obj.hide_viewport = obj != rig
    poses = []
    for i in range(END * 2 + 1):
        f = i * 0.5
        poses.append((f, animate(f, s, rig, rest, walk, idle)))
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
        (0, "Idle"),
        (180, "Prepare"),
        (210, "First step"),
        (300, "Steady"),
        (540, "Arc"),
        (720, "Brake"),
        (750, "Stop"),
        (782, "Idle again"),
    ]:
        s.timeline_markers.new(label, frame=f)
    for side, windows in CONTACTS.items():
        for start, end, _, _ in windows:
            if start:
                s.timeline_markers.new("Plant " + side, frame=start)
            if end < END:
                s.timeline_markers.new("Lift " + side, frame=end)
    for obj in s.objects:
        obj.hide_viewport = False
    s.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    rig.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "Arc_R02.blend"), compress=True)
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
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Arc.blend"), compress=True)


if __name__ == "__main__":
    build(*(Path(x).resolve() for x in sys.argv[-2:]))
