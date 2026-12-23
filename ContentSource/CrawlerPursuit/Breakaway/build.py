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

STUDY = W / "Fuga_R02.blend"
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
    r.animation_data.action = bpy.data.actions[tag]
    s.frame_start, s.frame_end = START, trajectory(key)[3]
    s.frame_set(CASES[key][1] + 9)


def creature(s, rig, key, base):
    d, fire, turn = CASES[key]
    _, ext, first, end = trajectory(key)
    print(key, first, end, ext[end], flush=True)
    for side in "AB":
        act = base.copy()
        act.name = "Morso_" + side + "_" + key
        act.use_fake_user = True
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
    count = round((end - first) / 6.7)
    edges = np.linspace(first, end, count + 1)

    def target(tag, f):
        at = bones["foot" + tag].bone.head_local
        pt = origin[tag].copy()
        for i in range(TAGS.index(tag) % 2, count, 2):
            lo, hi = edges[i : i + 2]
            if f <= lo:
                break
            goal = ext[end] if i >= count - 2 else float(curve(min(end, hi + 0.5 * (hi - lo))))
            pt = pt.lerp(at - Vector((0, goal, 0)), a.ease((f - lo - 0.49) / (hi - lo - 0.98)))
            if f < hi:
                pt.z += 0.052 * math.sin(math.pi * (f - lo) / (hi - lo)) ** 2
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
        set_key("root", "location", i, loc)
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


if "--test" in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=str(W / "Exit.blend"))
    s = bpy.context.scene
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    for k, (d, t, ang) in CASES.items():
        creature(s, s.objects["CrawlerRig"], k, bpy.data.actions[f"K_{d}_+0"])

END = 201


def depart(D, rest, pelvis, origin, t, turn):
    if not 0 < t < 3:
        return
    carriage, yaw = turn
    T = Matrix.Rotation(-yaw, 3, "Z")
    lag = (1 - a.ease((t - 0.125) / 2.875)) * min(1, 0.125 / t)
    for tag in "LR":
        thigh, shin, foot = [n + "." + tag for n in ("Thigh", "Shin", "Foot")]
        hip = pelvis + D["Pelvis"] @ (rest[thigh] - rest["Pelvis"])
        up = D[thigh] @ (rest[shin] - rest[thigh])
        lo = D[shin] @ (rest[foot] - rest[shin])
        tip = hip + up + lo
        fix = T @ (origin[tag] - carriage)
        fix.z = tip.z
        chord = tip.lerp(fix, lag) - hip
        axis = chord.normalized()
        pole = (up - axis * axis.dot(up)).normalized()
        along = (up.length_squared - lo.length_squared + chord.length_squared) / (2 * chord.length)
        assert along < up.length, (tag, t, along, up.length)
        knee = axis * along + pole * math.sqrt(up.length_squared - along**2)
        D[thigh] = up.rotation_difference(knee).to_matrix() @ D[thigh]
        D[shin] = lo.rotation_difference(chord - knee).to_matrix() @ D[shin]
        D[foot] = Matrix.Rotation(-yaw * lag, 3, "Z") @ D[foot]


def hero(s, r, key, grip):
    d, fire, turn = CASES[key]
    base = "B_180" + ("_opposto" if turn < 0 else "")
    launch = bpy.data.actions["Moto_" + base].copy()
    launch.name = "Lancio_" + key
    launch.use_fake_user = True
    for fc in launch.fcurves:
        for pt in fc.keyframe_points:
            pt.co.x += fire - 102
        fc.update()
    _, ext, first, end = trajectory(key)
    follow = bpy.data.actions.new("Insegui_" + key)
    follow.use_fake_user = True
    a.keys(
        follow,
        "location",
        [(0, -d / 100 + ext[i], 0) for i in range(START, end + 1)],
        range(START, end + 1),
    )
    steps = sorted(
        set(np.arange(START * 4, end * 4 + 1) / 4)
        | {fire + i / 16 for i in range(1, 48)}
        | {fire + i / 8 for i in range(92, 188)}
    )
    rest = {p.name: p.head_local.copy() for p in r.data.bones}
    axes = {p.name: p.matrix_local.to_3x3() for p in r.data.bones}
    names = [n for n in axes if n not in grip and n != "Root"]

    def pose():
        return {
            p.name: p.matrix.to_3x3() @ axes[p.name].inverted() for p in r.pose.bones
        }, r.pose.bones["Pelvis"].head.copy()

    wound = []
    r.animation_data.action = bpy.data.actions["B_Hit"]
    for f in steps:
        if f > fire:
            break
        frame(s, max(0, f - 97))
        wound.append(pose())
    origin = {tag: r.pose.bones["Foot." + tag].head.copy() for tag in "LR"}
    r.animation_data.action = bpy.data.actions[base]
    for side in "AB":
        act = bpy.data.actions.new(side + "_" + key)
        act.use_fake_user = True
        rotations = {n: [] for n in names}
        locs = []
        for i, f in enumerate(steps):
            t = f - fire
            if t < 0:
                D, pelvis = wound[i]
            else:
                frame(s, t + 102)
                D, pelvis = pose()
                a.adapt("Dodge", t, D)
                if side == "B" and t < 12:
                    old, hip = wound[-1]
                    for n in names:
                        delay = {
                            "Spine": 0.25,
                            "Chest": 0.5,
                            "Arm": 0.75,
                            "Forearm": 1.25,
                            "Hand": 1.65,
                            "Head": 1.1,
                        }.get(n.split(".")[0], 0)
                        alpha = a.ease((t - delay) / (9 if delay else 7))
                        D[n] = old[n].to_quaternion().slerp(D[n].to_quaternion(), alpha).to_matrix()
                    pelvis = hip.lerp(pelvis, a.ease(t / 7))
                    if key == "Mancato":
                        pelvis.z += 0.011 * a.pulse(t, 1, 4.2, 5, 8)
                    tr = [fc.evaluate(f) for fc in launch.fcurves]
                    depart(D, rest, pelvis, origin, t, (Vector(tr[:3]), tr[3]))
            locs.append(axes["Pelvis"].inverted() @ (pelvis - rest["Pelvis"]))
            for n in names:
                par = r.pose.bones[n].parent.name
                q = (
                    (axes[n].inverted() @ D[par].transposed() @ D[n] @ axes[n])
                    .to_quaternion()
                    .normalized()
                )
                if rotations[n] and q.dot(rotations[n][-1]) < 0:
                    q.negate()
                rotations[n].append(q)
        for n, qs in rotations.items():
            a.keys(act, f'pose.bones["{n}"].rotation_quaternion', qs, steps)
        a.keys(act, 'pose.bones["Pelvis"].location', locs, steps)
        for n, q in grip.items():
            a.keys(act, f'pose.bones["{n}"].rotation_quaternion', [q, q], [START, end])


def build():
    s, r, enemy, player, target, grip = prior.setup()
    for path, sha, labels in [
        (
            "Rear.blend",
            "a0510edce93d384c37753b5826227582f52b7a601b9a713a7411a0bc924b70d3",
            [x + "B_180" + y for x in ("", "Moto_") for y in ("", "_opposto")],
        ),
        (
            "Exit.blend",
            "8b709059cb9ca2211ca7f7de6d62321b44464ac7549c81f1e839cbdb7e38cc01",
            [f"K_{d}_+0" for d in (125, 130, 140)],
        ),
    ]:
        assert glb.digest(W / path) == sha
        with bpy.data.libraries.load(str(W / path)) as (_, lib):
            lib.actions = labels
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
        hero(s, r, k, grip)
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


if __name__ == "__main__" and "--test" not in sys.argv:
    build()
