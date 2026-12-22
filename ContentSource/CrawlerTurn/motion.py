"""Single lateral escape from #208. Keep #234's aim while each tripod replants."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(WORK))
import runner

MASTER = "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
FULL = "f82567b32ac5a265a068937b80256060a82cea55a47f7a661d439267f85cf693"
BASE = "1bd4462d4675f6bdef019dc2cdb0b61562ee7799dca0a6513ef28f7b47cc0d69"
DODGE = "f3c51dffdc98205f18932f67bc2c23d3a7a72a73c2fef62a959e457e21684c47"
A = "A_Crawler_Track"
B = "B_Crawler_Turn"
TAGS = [f"_{s}_{i}" for s in (-1, 1) for i in range(3)]
END = 108
Q = 18
BITE = 33
START = 84
MARKS = {
    0: "Windup",
    9: "First advance",
    18: "Q",
    21: "Tripod 1 down",
    25: "Tripod 2 down",
    29: "Last advance",
    31: "Kael lands (first full frame)",
    33: "Bite out of range",
    36: "Q nominal +300 ms",
    42: "Withdraw",
    54: "Turn complete",
    78: "Feet home",
    108: "Rest",
}


def check(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
    return str(path)


def load():
    check(HERE.parent / "FirstDescentRig/SK_CrawlerStrike.glb", MASTER)
    check(
        WORK / "runner.py",
        "58af4c2e9b9c8f023ebab83df5e7518d2ecc1b5f9b620353e65ddcca62f6c15d",
    )
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(
        filepath=check(WORK / "input.glb", FULL), bone_heuristic="BLENDER"
    )
    r = bpy.data.objects["CrawlerRig"]
    assert len(r.data.bones) == 22
    for t in r.animation_data.nla_tracks:
        t.mute = True
    return s, r


def pair(s):
    bpy.ops.import_scene.gltf(
        filepath=check(WORK.parent / "Kael.glb", runner.PILOT), bone_heuristic="BLENDER"
    )
    k = bpy.data.objects["Kael"]
    for t in k.animation_data.nla_tracks:
        t.mute = True
    with bpy.data.libraries.load(check(WORK / "Kael.blend", DODGE)) as (_, lib):
        lib.actions = [runner.TAKE]
    a = bpy.data.actions[runner.TAKE]
    for fc in a.fcurves:
        for pt in fc.keyframe_points:
            pt.co.x -= START
        fc.update()
    a.name = "Studio_Kael_Exit"
    k.animation_data.action = a
    k.rotation_mode = "XYZ"
    k.rotation_euler.z = math.pi / 2
    s.frame_start, s.frame_end = 0, END
    assert len(k.data.bones) == 17
    s.frame_set(0)
    return k


def track(f):
    d, z, _ = runner.track(START + f)
    return d - runner.D1, -1.40, z


def yaw(f):
    x, y, _ = track(f)
    return math.atan2(x, -y)


def rot(a):
    return Matrix.Rotation(a, 3, "Z")


def phase(f, a, b):
    t = max(0, min(1, (f - a) / (b - a)))
    if t < 0.21:
        return t * t / (2 * 0.21 * 0.79)
    if t > 0.79:
        return 1 - (1 - t) ** 2 / (2 * 0.21 * 0.79)
    return (t - 0.105) / 0.79


def group(tag):
    return (int(tag[-1]) + ("-" in tag)) % 2


def plant(f, tag):
    # Interpolate the orientation of each foot only while its tripod is up.
    first, second, last, cross = map(math.radians, (11, 25, 46, 53))
    end = yaw(END)
    if tag == "_1_0":
        first = math.radians(23)
    if tag == "_1_1":
        second = math.radians(28)
        cross = math.radians(59)
    if tag == "_-1_1":
        first = math.radians(13)
        last = math.radians(43)
    if group(tag) == 0:
        return (
            first * phase(f, Q, 21)
            + (last - first) * phase(f, 25, 29)
            + (end - last) * phase(f, 48.4, 53.6)
        )
    return (
        second * phase(f, 21, 25)
        + (cross - second) * phase(f, 29.35, 35.65)
        + (end - cross) * phase(f, 42.4, 47.6)
    )


# World-space footprints in metres on this particular arc. A foot can only change
# target between unloading and the next plant. Heights come from the source lift.
PRINTS = {
    "_-1_0": ((-0.181, -0.660), (0.315, -0.840)),
    "_-1_1": ((-0.278, -0.420), (-0.008, -0.600)),
    "_-1_2": ((-0.292, -0.224), (-0.001, -0.459)),
    "_1_0": ((0.660, -0.430), (0.921, -0.256)),
    "_1_1": ((0.605, -0.192), (0.690, 0.065)),
    "_1_2": ((0.370, -0.010), (0.453, 0.073)),
}


def smooth(x):
    t = min(1, max(0, x))
    return t * t * (3 - 2 * t)


def step(f, tag, ankle, rest):
    # The source gait advances 178 mm per step. One tripod is already
    # swinging when Kael launches. The other first moves at frame 21.
    late = group(tag) == 1
    start, land, lift, down, back = (
        (21, 25, 29.35, 35.65, 42) if late else (18, 21, 25, 29, 48)
    )
    first, second = PRINTS[tag]
    shift = 0.178
    if f < back:
        u = phase(f, start, land)
        if late:
            origin = (rest.x, rest.y - shift)
        else:
            origin = (rest.x, rest.y - shift * (1 + smooth(0.25)))
        xy = [p + u * (q - p) for p, q in zip(origin, first)]
        if not late and f < 21:
            # Carry over the starting tangent of the previous stride.
            t = (f - 18) / 3
            xy[1] -= shift * 6 * 0.25 * 0.75 / 4 * 3 * t * (1 - t) ** 4
        w = phase(f, lift, down)
        world = Vector((*[p + w * (q - p) for p, q in zip(xy, second)], ankle.z))
        if late and 29 < f < 36:
            arc = math.sin(math.pi * (f - 29) / 7) ** 2
            world.z = rest.z + (0.032 if tag == "_1_1" else 0.064) * arc
        elif late and f >= 36:
            world.z = rest.z
        return rot(-yaw(f)) @ world
    # Return over three six-frame swings. Delay the horizontal part until
    # the sole has cleared the floor, finish before touchdown.
    landing = back + 6
    initial = 3 * shift
    if f < landing:
        u = smooth((f - back - 0.4) / 5.2)
        final = rot(yaw(END)) @ Vector((rest.x, rest.y - initial + shift, rest.z))
        world = Vector((*[p + u * (q - p) for p, q in zip(second, final)], ankle.z))
        return rot(-yaw(f)) @ world
    goal = ankle.copy()
    for a in (back + 12, back + 24):
        if a < f < a + 6:
            edge = min(f - a, a + 6 - f)
            gain = 1 - smooth((edge - 0.25) / 0.5)
            goal.y += (-1 if f < a + 3 else 1) * shift * gain * smooth(edge / 6)
    return goal


def correction(f, bones, qs):
    if not Q < f < 78:
        return
    # Work in rig space. Undo the actor yaw for each individual support.
    root = bones["root"]
    base = root.matrix.to_3x3() @ root.bone.matrix_local.to_3x3().inverted()
    for tag in TAGS:
        turn = plant(f, tag) - yaw(f)
        # After the turn only correct the remaining recovery swings.
        if f >= 54:
            first = 54 if group(tag) else 60
            if not (first < f < first + 6 or first + 12 < f < first + 18):
                continue
        up, shin, foot = [bones[n + tag] for n in ("upper", "shin", "foot")]
        hip, knee, ankle = [b.head.copy() for b in (up, shin, foot)]
        target = step(f, tag, ankle, foot.bone.head_local)
        old = ankle - hip
        new = target - hip
        axis = new.normalized()
        pole = old.rotation_difference(new) @ (knee - hip)
        pole = (pole - axis * axis.dot(pole)).normalized()
        if tag == "_-1_0":
            angle = -15 * phase(f, 18, 21) * (1 - phase(f, 21, 25))
            pole = Matrix.Rotation(math.radians(angle), 3, axis) @ pole
        along = (
            (knee - hip).length_squared
            - (ankle - knee).length_squared
            + new.length_squared
        ) / (2 * new.length)
        bend = (knee - hip).length_squared - along**2
        assert bend > 0, (tag, f)
        joint = hip + axis * along + math.sqrt(bend) * pole
        parent = base
        for bone, delta in (
            (up, (knee - hip).rotation_difference(joint - hip).to_matrix()),
            (shin, (ankle - knee).rotation_difference(target - joint).to_matrix()),
            (foot, rot(turn)),
        ):
            ref = bone.bone.matrix_local.to_3x3()
            world = delta @ bone.matrix.to_3x3() @ ref.inverted()
            qs[bone.name] = (
                ref.inverted() @ parent.transposed() @ world @ ref
            ).to_quaternion()
            parent = world


def linear(a):
    for fc in a.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = "LINEAR"


def build():
    s, r = load()
    with bpy.data.libraries.load(check(WORK / "Warning.blend", BASE)) as (_, lib):
        lib.actions = ["B_Crawler_Warning"]
    r.animation_data.action = bpy.data.actions["B_Crawler_Warning"]
    bones = r.pose.bones
    stream = []
    for i in range(END * 4 + 1):
        f = i / 4
        s.frame_set(64 + int(f), subframe=f % 1)
        loc = bones["root"].location.copy()
        qs = {b.name: b.rotation_quaternion.copy() for b in bones}
        adjusted = qs.copy()
        correction(f, bones, adjusted)
        stream.append((loc, qs, adjusted))
    for j, name in enumerate((A, B)):
        a = bpy.data.actions.new(name)
        a.use_fake_user = True
        r.animation_data.action = a
        prev = {}
        for i, row in enumerate(stream):
            for n, value in row[j + 1].items():
                b = bones[n]
                q = value.normalized()
                if n in prev and q.dot(prev[n]) < 0:
                    q.negate()
                prev[n] = q
                b.rotation_mode = "QUATERNION"
                b.rotation_quaternion = q
                b.keyframe_insert("rotation_quaternion", frame=i / 4, group=n)
            bones["root"].location = row[0]
            bones["root"].keyframe_insert("location", frame=i / 4, group="root")
        linear(a)
    for t in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(t)
    for a in list(bpy.data.actions):
        if a.name not in (A, B):
            bpy.data.actions.remove(a)
    for f, msg in MARKS.items():
        s.timeline_markers.new(msg, frame=f)
    bpy.context.preferences.filepaths.save_version = 0
    r.hide_set(True)
    s.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Turn.blend"), compress=True)
    k = pair(s)
    k.hide_set(True)
    r.rotation_mode = "XYZ"
    for i in range(4 * END + 1):
        f = i / 4
        r.rotation_euler.z = yaw(f)
        r.keyframe_insert("rotation_euler", index=2, frame=f, group="Studio")
        k.location = track(f)
        k.keyframe_insert("location", frame=f, group="Studio")
    linear(r.animation_data.action)
    linear(k.animation_data.action)
    s.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "Turn_R02.blend"), compress=True)


if __name__ == "__main__":
    build()
