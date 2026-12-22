"""Missed bite into pursuit. Source motion is local, the actor track is a study only."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[-1]).resolve()
assert (
    hashlib.sha256((WORK / "turn.py").read_bytes()).hexdigest()
    == "60589115dd748bf7d808f36d1edeaebbf75cb6b2115b711ae875bc256d4b0be8"
)
sys.path.insert(0, str(WORK))
import turn
from turn import BITE, END, TAGS, check, linear, pair, phase, rot, smooth, track

BASE = "5b517bce7b9a41ddbd12005f0e03c458359cebc387900665ca15ed096e1872d7"
A = "A_Crawler_TurnMoving"
B = "B_Crawler_Pursuit"
MARKS = {f: v for f, v in turn.MARKS.items() if f <= 36}
MARKS.update(
    {
        34: "First pursuit step",
        37: "Pursuit lift (36.5)",
        44: "First tripod (43.5)",
        54: "Second tripod",
        62: "Second stride",
        70: "Brake",
        78: "First tripod home",
        81: "Reach regained",
        86: "Six feet planted",
        96: "Recovery aligned",
        108: "Rest",
    }
)
REACH = 1.4
SPEED = 1.8


def load():
    turn.HERE = HERE
    return turn.load()


def trajectory():
    # Fixed 60 Hz. Player first. The strike tick returns without a sweep.
    x = y = 0.0
    points = []
    for i in range(END + 1):
        a, b, _ = track(i)
        dx, dy = a - x, b - y
        radius = math.hypot(dx, dy)
        if i > BITE and radius > REACH:
            k = min(SPEED / 60, radius - REACH) / radius
            x += dx * k
            y += dy * k
        points.append((x, y, 0.0))
    return points


PATH = trajectory()


def actor(f):
    i = min(int(f), END - 1)
    return Vector(PATH[i]).lerp(Vector(PATH[i + 1]), f - i)


def yaw(f):
    x, y, _ = Vector(track(f)) - actor(f)
    return math.atan2(x, -y)


BEARING = yaw(END)
FORWARD = rot(BEARING)
DEST = actor(END)
REST = Vector((0, 0.03, 0.38))

# World-space progression over the recoil and return. Retain the bite and endpoint.
CLOCK = [38, 42, 46, 54, 62, 70, 78, 82, 88, 96]
PROGRESS = PchipInterpolator(
    CLOCK, [0.583, 0.62, 0.702, 0.867, 1.034, 1.195, 1.365, 1.421, 1.413, 1.416]
)


def shift(f, bones):
    root = bones["root"]
    m = root.matrix @ root.bone.matrix_local.inverted()
    local = m @ REST
    old = rot(turn.yaw(f)) @ local
    if f > 38:
        body = local.copy()
        body.y = 0.03 - float(PROGRESS(f))
        # Compress at each load, rise at mid-swing. Match the first recoil and final rest.
        body.z = (
            0.343
            - 0.012 * math.cos(math.pi * (f - 38) / 4)
            + 0.008 * smooth((f - 70) / 11)
        )
        body.x = 0.016 * math.cos(math.pi * (f - 38) / 8)
        target = DEST + FORWARD @ (body - Vector((0, -1.416, 0)))
        old = old.lerp(target, smooth((f - 38) / 5))
        old = old.lerp(DEST + FORWARD @ local, smooth((f - 82) / 14))
    return rot(-yaw(f)) @ (old - actor(f)) - local


def step(f, tag, foot):
    ankle = foot.head
    rest = foot.bone.head_local
    if f <= 36:
        target = rot(turn.yaw(f)) @ ankle
        heading = turn.plant(f, tag)
    else:
        target = Vector((*turn.PRINTS[tag][1], rest.z))
        heading = turn.plant(36, tag)
        early = turn.group(tag)
        steps = (
            [(36.5, 0.790), (54, 1.11), (70, 1.416)]
            if early
            else [(43.5, 0.946), (62, 1.276), (78, 1.416)]
        )
        for start, distance in steps:
            if f <= start:
                break
            if start == 36.5 and tag == "_-1_2":
                distance = 0.558
            if start == 43.5 and tag == "_-1_1":
                distance = 0.938
            length = 7 if start == 36.5 else 10.5 if start == 43.5 else 8
            goal = DEST + FORWARD @ (rest + Vector((0, 1.416 - distance, 0)))
            u = phase(f, start + 0.47, start + length - 0.47)
            target = target.lerp(goal, u)
            heading += u * (BEARING - heading)
            if f < start + length:
                target.z += (0.056 if start < 70 else 0.038) * math.sin(
                    math.pi * (f - start) / length
                ) ** 2
                break
    return rot(-yaw(f)) @ (target - actor(f)), heading - yaw(f)


def pursuit(f, bones, qs):
    root = bones["root"]
    loc = root.location.copy()
    if not BITE < f < 96:
        return loc
    delta = shift(f, bones)
    parent_rotation = root.matrix.to_3x3() @ root.bone.matrix_local.to_3x3().inverted()
    for tag in TAGS:
        up, shin, foot = [bones[n + tag] for n in ("upper", "shin", "foot")]
        hip, knee, ankle = [b.head.copy() for b in (up, shin, foot)]
        target, angle = step(f, tag, foot)
        old = ankle - hip
        new = target - hip - delta
        axis = new.normalized()
        pole = old.rotation_difference(new) @ (knee - hip)
        pole = (pole - axis * axis.dot(pole)).normalized()
        along = (
            (knee - hip).length_squared
            - (ankle - knee).length_squared
            + new.length_squared
        ) / (2 * new.length)
        bend = (knee - hip).length_squared - along**2
        assert bend > 0, (tag, f, bend)
        joint = hip + axis * along + math.sqrt(bend) * pole
        parent = parent_rotation
        for bone, desired in (
            (up, (knee - hip).rotation_difference(joint - hip).to_matrix()),
            (
                shin,
                (ankle - knee).rotation_difference(target - delta - joint).to_matrix(),
            ),
            (foot, None),
        ):
            ref = bone.bone.matrix_local.to_3x3()
            world = (
                rot(angle)
                if desired is None
                else desired @ bone.matrix.to_3x3() @ ref.inverted()
            )
            qs[bone.name] = (
                ref.inverted() @ parent.transposed() @ world @ ref
            ).to_quaternion()
            parent = world
    return loc + root.bone.matrix_local.to_3x3().inverted() @ delta


def create():
    s, r = load()
    with bpy.data.libraries.load(check(WORK / "Turn.blend", BASE)) as (_, lib):
        lib.actions = [turn.B]
    source = lib.actions[0]
    source.name = A
    source.use_fake_user = True
    r.animation_data.action = source
    bones = r.pose.bones
    stream = []
    for i in range(END * 4 + 1):
        f = i / 4
        s.frame_set(i // 4, subframe=f % 1)
        qs = {b.name: b.rotation_quaternion.copy() for b in bones}
        stream.append((pursuit(f, bones, qs), qs))
    action = bpy.data.actions.new(B)
    action.use_fake_user = True
    r.animation_data.action = action
    prev = {}
    for i, (loc, qs) in enumerate(stream):
        for n, q in qs.items():
            b = bones[n]
            if BITE * 4 < i < 96 * 4:
                q.normalize()
            if n in prev and q.dot(prev[n]) < 0:
                q.negate()
            prev[n] = q
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion = q
            b.keyframe_insert("rotation_quaternion", frame=i / 4, group=n)
        bones["root"].location = loc
        bones["root"].keyframe_insert("location", frame=i / 4, group="root")
    linear(action)
    for t in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(t)
    for a in list(bpy.data.actions):
        if a.name not in (A, B):
            bpy.data.actions.remove(a)
    for f, msg in MARKS.items():
        s.timeline_markers.new(msg, frame=f)
    s.frame_set(0)
    return s, r


def build():
    s, r = create()
    bpy.context.preferences.filepaths.save_version = 0
    r.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Pursuit.blend"), compress=True)
    k = pair(s)
    k.hide_set(True)
    r.rotation_mode = "XYZ"
    for i in range(4 * END + 1):
        f = i / 4
        r.rotation_euler.z = yaw(f)
        r.location = actor(f)
        r.keyframe_insert("location", frame=f, group="Studio")
        r.keyframe_insert("rotation_euler", index=2, frame=f, group="Studio")
        k.location = track(f)
        k.keyframe_insert("location", frame=f, group="Studio")
    linear(r.animation_data.action)
    linear(k.animation_data.action)
    s.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "Pursuit_R02.blend"), compress=True)


if __name__ == "__main__":
    build()
