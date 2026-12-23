"""Ripresa della rincorsa dopo il morso. Distanze in metri, F a 60 Hz."""

import sys, math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector, Matrix
from scipy.interpolate import CubicSpline

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W))
from prior import build as prior
from prior.build import glb, a, frame as frame, heavy as heavy

STUDY = W / "Passi_R02.blend"
START = 80
CASES = dict(
    Mancato=(130, 86, 180),
    Carico=(140, 100, -180),
    Sollevato=(130, 112, 180),
    Ritorno=(125, 123, -180),
)
TAGS = [f"_{s}_{i}" for s in (-1, 1) for i in range(3)]


def times(key):
    d, fire, turn = CASES[key]
    return np.array([a.m.track(max(102, 102 + f - fire))[0] - a.m.D1 for f in range(230)])


def trajectory(key):
    player = times(key)
    d, fire, turn = CASES[key]
    enemy = np.zeros_like(player)
    for i in range(98, len(player)):
        step = min(0.03, max(0.0, d / 100 + player[i] - enemy[i - 1] - 1.40))
        enemy[i] = enemy[i - 1] + step
    moving = np.where(np.diff(enemy) > 1e-7)[0]
    return player, enemy, int(moving.min()), int(moving.max() + 1)


def place(s, key, side="B"):
    tag = side + "_" + key
    r = s.objects["Kael"]
    c = s.objects["CrawlerRig"]
    t = s.objects["Bersaglio"]
    t.animation_data.action = bpy.data.actions["Insegui_" + key]
    r.parent.animation_data.action = bpy.data.actions["Lancio_" + key]
    c.animation_data.action = bpy.data.actions["Morso_" + tag]
    r.animation_data.action = bpy.data.actions["B_" + key]
    s.frame_start, s.frame_end = START, trajectory(key)[3]
    s.frame_set(CASES[key][1] + 9)


def creature(s, rig, key, base):
    d, fire, turn = CASES[key]
    _, ext, first, end = trajectory(key)
    print(key, first, end, ext[end], flush=True)

    # Preserve a copy of the preceding, already blended animation as the control.
    control = bpy.data.actions["Morso_B_" + key]
    control.name = "Morso_A_" + key
    act = control.copy()
    act.name = "Morso_B_" + key
    act.use_fake_user = control.use_fake_user = True
    rig.animation_data.action = base
    bones = rig.pose.bones
    root = bones["root"]
    frame(s, first)
    origin = {n: bones["foot" + n].head.copy() for n in TAGS}
    # The body retracts after the bite. Smooth the start of the external step in local space.
    mid = Vector((0, 0.03, 0.38))

    def chest():
        return root.matrix @ root.bone.matrix_local.inverted() @ mid

    def progress(f):
        frame(s, f)
        return mid.y - chest().y

    timeline = np.arange(first - 1, end + 1)
    raw = np.array([progress(f) + ext[f] for f in timeline])
    dist = raw.copy()
    for i in range(2, len(raw) - 1):
        radius = min(6, i - 1, len(raw) - 1 - i)
        dist[i] = np.mean(raw[i - radius : i + radius + 1])
    dist[-1] = ext[end]
    speed = raw[1] - raw[0]
    curve = CubicSpline(timeline[1:], dist[1:], bc_type=((1, speed), (1, 0.0)))
    # Alternating tripods. Last two landings finish at the destination.

    # Place the next support so that a trailing tip cannot catch the adjacent heel.
    # Preserve the last two previous anchors at the entry to Corner.
    def span(start, finish, n):
        return list(np.linspace(start, finish, n + 1))

    if key == "Mancato":
        edges = np.array(span(first, 136.5, 8) + [143.25] + span(143.25, end, 7)[1:])
    else:
        edges = np.array(span(first, end, round((end - first) / 4.85)))
    count = len(edges) - 1

    def target(tag, f):
        at = bones["foot" + tag].bone.head_local
        pt = origin[tag].copy()
        for i in range(TAGS.index(tag) % 2, count, 2):
            lo, hi = edges[i : i + 2]
            if f <= lo:
                break
            goal = float(curve(min(end, hi + 0.5 * (hi - lo))))
            spread = 0.05
            if key == "Mancato" and i in (7, 8):
                # Before the hand-off these are the two holds from the twelve-step take.
                goal = float(curve(first + (6.5 if i == 7 else 7.5) * (end - first) / 12))
                spread = 0.0
            if i >= count - 2:
                goal = ext[end]
                spread = 0.0
            elif i == count - 3:
                goal = max(goal, ext[end] - 0.16)
            if i == 0 and key in ("Mancato", "Carico"):
                prev = at.y - pt.y
                goal = min(goal, prev + 0.167)
            elif i == 1 and key in ("Mancato", "Carico"):
                prev = at.y - pt.y
                goal = min(goal, prev + 0.306)
            goal += spread * (1 - int(tag[-1]))
            pt = pt.lerp(at - Vector((0, goal, 0)), a.ease((f - lo - 0.42) / (hi - lo - 0.84)))
            if f < hi:
                pt.z += 0.049 * math.sin(math.pi * (f - lo) / (hi - lo)) ** 2
                break
        return pt + Vector((0, np.interp(f, timeline, ext[timeline]), 0))

    action = bpy.data.actions["Morso_B_" + key]
    keys = {(fc.data_path, fc.array_index): fc for fc in action.fcurves}

    def set_key(name, prop, i, value):
        curves = [keys[f'pose.bones["{name}"].' + prop, j] for j in range(len(value))]
        if len(value) == 4:
            if sum(fc.keyframe_points[i - 1].co.y * q for fc, q in zip(curves, value)) < 0:
                value = -value
        if i < len(curves[0].keyframe_points):
            for fc, val in zip(curves, value):
                fc.keyframe_points[i].co.y = val
        else:
            for fc, val in zip(curves, value):
                pt = fc.keyframe_points.insert(i / 4, val, options={"FAST"})
                pt.interpolation = "LINEAR"

    for i in range(first * 4 + 1, end * 4 + 1):
        f = i / 4
        frame(s, f)
        body = chest()
        delta = Vector(
            (0, mid.y - body.y - float(curve(f)) + np.interp(f, timeline, ext[timeline]), 0)
        )
        loc = root.location + root.bone.matrix_local.to_3x3().inverted() @ delta
        assert (
            max(
                abs(v - keys['pose.bones["root"].location', j].keyframe_points[i].co.y)
                for j, v in enumerate(loc)
            )
            < 5e-6
        )
        torso = root.matrix.to_3x3() @ root.bone.matrix_local.to_3x3().inverted()
        for n in TAGS:
            u, l, z = [bones[p + n] for p in ("upper", "shin", "foot")]
            hip, knee, ankle = [x.head.copy() for x in (u, l, z)]
            dest = target(n, f)
            old = ankle - hip
            chord = dest - hip - delta
            axis = chord.normalized()
            pole = old.rotation_difference(chord) @ (knee - hip)
            pole = (pole - axis * axis.dot(pole)).normalized()
            along = (
                (knee - hip).length_squared - (ankle - knee).length_squared + chord.length_squared
            ) / (2 * chord.length)
            bend = (knee - hip).length_squared - along**2
            assert bend > 0, (key, f, n, bend, delta[:])
            if n.endswith("_0"):
                # Give the front knee room along the flank during the stride.
                angle = (
                    (1 if n.startswith("_-") else -1)
                    * 11
                    * a.pulse(f, first, first + 4, end - 4, end)
                )
                pole = Matrix.Rotation(math.radians(angle), 3, axis) @ pole
            joint = hip + axis * along + math.sqrt(bend) * pole
            parent = torso
            for bone, offset in [
                (u, (knee - hip).rotation_difference(joint - hip).to_matrix()),
                (l, (ankle - knee).rotation_difference(dest - delta - joint).to_matrix()),
                (z, None),
            ]:
                ref = bone.bone.matrix_local.to_3x3()
                world = (
                    Matrix.Identity(3)
                    if offset is None
                    else offset @ bone.matrix.to_3x3() @ ref.inverted()
                )
                q = (ref.inverted() @ parent.transposed() @ world @ ref).to_quaternion()
                set_key(bone.name, "rotation_quaternion", i, q)
                parent = world
    for fc in action.fcurves:
        fc.update()

    # Reuse the exact subframe with all six feet grounded at the branch to Corner.
    if key == "Mancato":
        for fc in action.fcurves:
            point = 573
            old = control.fcurves.find(fc.data_path, index=fc.array_index)
            fc.keyframe_points[point].co.y = old.keyframe_points[point].co.y
    # Some earlier keys describe unit rotations with a near-zero magnitude.
    # Convert the representation before Blender's linear interpolation can bias the landing.
    for n in bones.keys():
        if n.startswith(("head", "jaw")):
            continue
        quats = [keys[f'pose.bones["{n}"].rotation_quaternion', i] for i in range(4)]
        arr = np.array([[p.co.y for p in fc.keyframe_points] for fc in quats])
        length = np.linalg.norm(arr, axis=0)
        assert np.min(length) > 1.0e-9
        arr /= length
        for fc, values in zip(quats, arr):
            for p, d in zip(fc.keyframe_points, values):
                p.co.y = d
            fc.update()
    # Finish the vertical part of lift-off first during retraction, before the launch.
    rig.animation_data.action = action
    for start in range(106, first, 6):
        for f, edge in ((start + 0.25, start), (start + 5.75, start + 6)):
            if f >= first:
                continue
            frame(s, edge)
            endpoints = {n: bones["foot" + n].head.copy() for n in TAGS}
            frame(s, f)
            fixed = {}
            for n in TAGS:
                upper, lower, tip = [bones[p + n] for p in ("upper", "shin", "foot")]
                hip, knee, ankle = [o.head.copy() for o in (upper, lower, tip)]
                dest = endpoints[n].copy()
                if ankle.z - dest.z < 0.0005:
                    continue
                dest.z = ankle.z
                du, dl = a.ik(hip, knee, ankle, hip, dest, knee - hip)
                parent = Matrix.Identity(3)
                for bone, q in [(upper, du), (lower, dl), (tip, Matrix.Identity(3))]:
                    basis = bone.matrix.to_3x3()
                    rot = (basis.inverted() @ parent.transposed() @ q @ basis).to_quaternion()
                    fixed[bone.name] = (bone.rotation_quaternion @ rot).normalized()
                    parent = q
            for n, q in fixed.items():
                set_key(n, "rotation_quaternion", int(f * 4), q)
    for fc in action.fcurves:
        fc.update()


END = 201
BASE = H.parent / "Breakaway/studio.blend"


def build():
    s, r, enemy, player, target, _ = prior.setup()
    assert glb.digest(BASE) == "fec926e6583b9f095269be0893b5ec4fba595244b3ad778380e4f1b758a3f2a8"
    assert (
        glb.digest(W / "Exit.blend")
        == "8b709059cb9ca2211ca7f7de6d62321b44464ac7549c81f1e839cbdb7e38cc01"
    )
    with bpy.data.libraries.load(str(BASE)) as (_, lib):
        lib.actions = [p + k for p in ["B_", "Morso_B_", "Lancio_", "Insegui_"] for k in CASES]
    with bpy.data.libraries.load(str(W / "Exit.blend")) as (_, lib):
        lib.actions = [f"K_{d}_+0" for d in (125, 130, 140)]
    launch = bpy.data.objects.new("Q", None)
    s.collection.objects.link(launch)
    launch.empty_display_size = 0.05
    launch.animation_data_create()
    for ob in player:
        if not ob.parent:
            ob.parent = launch
    target.rotation_euler.z = math.pi
    for k, (d, t, ang) in CASES.items():
        creature(s, enemy, k, bpy.data.actions[f"K_{140 if k == 'Mancato' else d}_+0"])

    for o in s.objects:
        o.hide_viewport = False
    place(s, "Sollevato")
    for act in list(bpy.data.actions):
        if act.name.split("_")[-1] not in CASES:
            bpy.data.actions.remove(act)
        else:
            act.use_fake_user = True
    for rig in [enemy, r]:
        rig.hide_set(True)
    for f, tag in [(97, "Morso")] + [(t, "Q " + k) for k, (d, t, ang) in CASES.items()]:
        s.timeline_markers.new(tag, frame=f)
    a.upper.frame_model()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for o in player:
        if o != r:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
