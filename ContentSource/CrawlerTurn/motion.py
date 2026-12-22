"""Single lateral escape from #208. Keep #234's aim while each tripod replants."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(WORK))
import runner

MASTER = "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
FULL = "f82567b32ac5a265a068937b80256060a82cea55a47f7a661d439267f85cf693"
BASE = "1bd4462d4675f6bdef019dc2cdb0b61562ee7799dca0a6513ef28f7b47cc0d69"
DODGE = "8ff597eb84bbaf976ad907382af36340d5e8fc5148a112e7fc6c4c72e149365a"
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
        "0ae5e9eea921db34c21564ce5f79a38a20e1fab6322d29fb9fe53bc4b52ff984",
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
    # Interpolate the direction of the next support only when that tripod is up.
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
            + (end - last) * phase(f, 48, 54)
        )
    return (
        second * phase(f, 21, 25)
        + (cross - second) * phase(f, 29.35, 35.65)
        + (end - cross) * phase(f, 42, 48)
    )


def correction(f, bones, qs):
    if not Q < f < 54:
        return
    # Work in rig space. Undo the actor yaw for each individual support.
    root = bones["root"]
    base = root.matrix.to_3x3() @ root.bone.matrix_local.to_3x3().inverted()
    for tag in TAGS:
        turn = plant(f, tag) - yaw(f)
        if abs(turn) < 1e-8 and not 29 < f < 36:
            continue
        up, shin, foot = [bones[n + tag] for n in ("upper", "shin", "foot")]
        hip, knee, ankle = [b.head.copy() for b in (up, shin, foot)]
        target = rot(turn) @ ankle
        if group(tag) == 1 and 29 < f < 36:
            target.z += (0.028 if tag == "_1_1" else 0.055) * math.sin(
                math.pi * (f - 29) / 7
            ) ** 2
            if tag == "_1_1":
                target.x += 0.03 * math.sin(math.pi * (f - 29) / 7) ** 4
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
