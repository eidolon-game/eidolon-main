"""Guardia in movimento con risposta non letale e presa su Valdris."""

from pathlib import Path
import math, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W))
from prior import build as prior
from prior.build import glb, a, frame as frame, heavy as heavy

STUDY = W / "Passo_F_R02.blend"
START, END = 64, 172
# Moving index, yaw, start and release of F, effective damage.
CASES = dict(
    Passo=(0, 12, 66, 127, 3),
    Tarda=(1, 7, 95, 127, 3),
    Lascia=(2, -16, 66, 80, 12),
    Fuori=(3, 0, 66, 127, 0),
)
T = np.arange(START * 4, END * 4 + 1) / 4


def place(s, key, side="B"):
    for name, prefix in [
        ("Kael", side),
        ("CrawlerRig", "Morso" if side == "B" else "Prima"),
        ("Bersaglio", "Mira"),
        ("Passo", "Centro"),
    ]:
        s.objects[name].animation_data.action = bpy.data.actions[prefix + "_" + key]
    s.frame_set(112)


def action(name):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    return act


def enemy_track(s, e, key):
    i, b, *_ = CASES[key]
    target = action("Mira_" + key)
    path = action("Centro_" + key)

    def curve(name, field, index):
        return next(
            c
            for c in bpy.data.actions[name + str(i)].fcurves
            if c.data_path == field and c.array_index == index
        )

    x = curve("Move", "location", 0)
    y = curve("Move", "location", 1)
    rot = curve("Aim", "rotation_euler", 2)
    # In the missed bite the enemy can close the gap during cooldown.
    track = {64: Vector((0, y.evaluate(97), 0))}
    for n in range(65, END + 1):
        next_position = track[n - 1]
        if i == 3 and n > 97:
            direction = Vector((-x.evaluate(n), y.evaluate(97) - y.evaluate(n), 0)) - next_position
            next_position = next_position + direction.normalized() * min(
                0.03, max(0.0, direction.length - 1.40)
            )
        track[n] = next_position
    a.keys(target, "location", list(track.values()), list(track))
    a.keys(path, "rotation_euler", [(0, 0, math.radians(b))] * 2, [START, END])
    a.keys(path, "location", [(-x.evaluate(f), y.evaluate(97) - y.evaluate(f), 0) for f in T], T)
    a.keys(target, "rotation_euler", [(0, 0, math.pi + rot.evaluate(f)) for f in T], T)
    ref = bpy.data.actions["B" + str(i)]
    previous = ref.copy()
    previous.name = "Prima_" + key
    previous.use_fake_user = True
    e.animation_data.action = ref
    if i == 1:
        ahead = ref.copy()
        for j, f in enumerate(T):
            if not 86 < f < 97:
                continue
            frame(s, f)
            amount = -0.052 * a.pulse(f, 86, 92, 93, 97)
            pos, qs = retract(e.pose.bones, 0.0, amount)
            for fc in ahead.fcurves:
                n = fc.data_path.split('"')[1]
                vec = pos if fc.data_path.endswith("location") else qs[n]
                if len(vec) == 4 and vec.dot(e.pose.bones[n].rotation_quaternion) < 0:
                    vec = -vec
                fc.keyframe_points[j].co.y = vec[fc.array_index]
        for fc in ahead.fcurves:
            fc.update()
        e.animation_data.action = ahead
        ref = ahead
    act = ref.copy()
    if i != 3:
        q = {
            (fc.data_path.split('"')[1], fc.array_index): fc
            for fc in act.fcurves
            if fc.data_path.endswith("quaternion")
        }
        for j, f in enumerate(T):
            if not 77 < f < 136:
                continue
            frame(s, f)
            for tag, sign in [("_1_0", -1), ("_-1_0", 1)]:
                u, z = [e.pose.bones[n + tag] for n in ("upper", "foot")]
                axis = (z.head - u.head).normalized()
                angle = sign * 11 * a.pulse(f, 77, 85, 101, 116)
                if i == 0 and sign < 0:
                    angle -= 10 * a.pulse(f, 84, 91, 94, 100) + 20 * a.pulse(f, 103, 111, 125, 136)
                if i == 1:
                    angle += sign * 10 * a.pulse(f, 78, 84, 108, 116)
                    if sign < 0:
                        angle -= 13 * a.pulse(f, 78, 86, 111, 125)

                for bone, sense in [(u, 1), (z, -1)]:
                    basis = bone.matrix.to_3x3()
                    spin = Matrix.Rotation(math.radians(sense * angle), 3, axis)
                    corrected = (
                        bone.rotation_quaternion @ (basis.inverted() @ spin @ basis).to_quaternion()
                    )
                    for index, val in enumerate(corrected):
                        q[bone.name, index].keyframe_points[j].co.y = val
        for fc in act.fcurves:
            fc.update()
    else:
        pursue(s, e, act, track, rot)
    act.name = "Morso_" + key
    act.use_fake_user = True


def local(bones, pelvis, D, base):
    qs = {}
    for p in bones:
        n = p.name
        if n == "Root":
            continue
        axis = p.bone.matrix_local.to_3x3()
        up = D[p.parent.name] if p.parent else Matrix.Identity(3)
        qs[n] = (axis.inverted() @ up.transposed() @ D[n] @ axis).to_quaternion()
    a = bones[base].bone
    return a.matrix_local.to_3x3().inverted() @ (pelvis - a.head_local), qs


def retract(bones, angle, amount):
    # Solve local feet so yaw of the whole actor never sweeps a planted foot.
    shift = Vector((0, amount, 0))
    undo = Matrix.Rotation(-angle, 3, "Z")
    D = {p.name: p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted() for p in bones}
    for tag in [f"_{s}_{i}" for s in (-1, 1) for i in range(3)]:
        a, b, c = [p + tag for p in ("upper", "shin", "foot")]
        top, knee, end = [bones[n].head.copy() for n in (a, b, c)]
        prev = end - top
        start = top + shift
        target = undo @ end
        axis = target - start
        unit = axis.normalized()
        pole = prev.rotation_difference(axis) @ (knee - top)
        pole = (pole - unit * pole.dot(unit)).normalized()
        x = ((knee - top).length_squared - (end - knee).length_squared + axis.length_squared) / (
            2 * axis.length
        )
        h2 = (knee - top).length_squared - x * x
        assert h2 > 0, (tag, h2, amount)
        joint = start + x * unit + math.sqrt(h2) * pole
        D[a] = (knee - top).rotation_difference(joint - start).to_matrix() @ D[a]
        D[b] = (end - knee).rotation_difference(target - joint).to_matrix() @ D[b]
        D[c] = undo @ D[c]
    return local(bones, bones["root"].head + shift, D, "root")


def pursue(s, e, act, track, rot):
    final = track[END] - track[97]
    bones = e.pose.bones
    for j, f in enumerate(T):
        if f <= 97 or f >= 116:
            continue
        frame(s, f)
        undo = Matrix.Rotation(-math.pi - rot.evaluate(f), 3, "Z")
        now = track[int(f)].lerp(track[int(f) + 1], f % 1) - track[97]
        shift = undo @ (final * a.ease((f - 98) / 18) - now)
        D = {p.name: p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted() for p in bones}
        for index, tag in enumerate([f"_{sign}_{n}" for sign in (-1, 1) for n in range(3)]):
            u, l, z = [part + tag for part in ("upper", "shin", "foot")]
            hip, knee, ankle = [bones[n].head.copy() for n in (u, l, z)]
            # Two alternating tripods, keeping the support phase through each handoff.
            t = f - (98 if index % 2 else 106)
            offset = undo @ (final * a.ease((t - 0.6) / (6.8 if index % 2 else 4.8)) - now)
            if index % 2 and 0 < t < 8:
                offset.z += 0.038 * math.sin(math.pi * t / 8) ** 2
            start = hip + shift
            dest = ankle + offset
            axis = dest - start
            unit = axis.normalized()
            pole = (ankle - hip).rotation_difference(axis) @ (knee - hip)
            pole = (pole - unit * pole.dot(unit)).normalized()
            x = (
                (knee - hip).length_squared - (ankle - knee).length_squared + axis.length_squared
            ) / (2 * axis.length)
            h2 = (knee - hip).length_squared - x * x
            assert h2 > 0, (f, tag, h2)
            joint = start + x * unit + math.sqrt(h2) * pole
            D[u] = (knee - hip).rotation_difference(joint - start).to_matrix() @ D[u]
            D[l] = (ankle - knee).rotation_difference(dest - joint).to_matrix() @ D[l]
        pos, qs = local(bones, bones["root"].head + shift, D, "root")
        for fc in act.fcurves:
            name = fc.data_path.split('"')[1]
            val = pos if fc.data_path.endswith("location") else qs[name]
            if len(val) == 4 and val.dot(bones[name].rotation_quaternion) < 0:
                val = -val
            fc.keyframe_points[j].co.y = val[fc.array_index]
    for fc in act.fcurves:
        fc.update()


def body(s, r, key, grip):
    i, ang, begin, end, hit = CASES[key]
    axes = {p.name: p.matrix_local.to_3x3() for p in r.data.bones}
    names = [n for n in axes if n not in grip and n != "Root"]

    def read(f):
        frame(s, f)
        return {p.name: p.matrix.to_3x3() @ axes[p.name].inverted() for p in r.pose.bones}

    r.animation_data.action = bpy.data.actions["B_Tenuta"]
    raised = read(90)
    r.animation_data.action = bpy.data.actions["A_SenzaGuardia" if hit == 12 else "B_Tenuta"]
    before = read(97)
    response = {f: read(f) for f in T if 97 < f < 165 and hit}
    r.animation_data.action = bpy.data.actions["Step" + str(i)]
    step = [(read(f), r.pose.bones["Pelvis"].location.copy()) for f in T]
    for side in "AB":
        act = action(side + "_" + key)
        rotations = {n: [] for n in names}
        locs = []
        for j, f in enumerate(T):
            source, loc = step[j]
            locs.append(loc)
            D = source.copy()
            for n, angle, spread, gain in [
                ("Arm.R", 7, 18, 0.53),
                ("Forearm.R", -36, 15, 0.31),
                ("Hand.R", -19, 4, 0.10),
            ]:
                rest = a.R("Y", spread) @ a.R("X", angle) @ a.R("Z", -6)
                D[n] = rest.to_quaternion().slerp(D[n].to_quaternion(), gain).to_matrix()
            for group, delay in [
                ("Spine", 0),
                ("Chest", 0.5),
                ("Head", 1.25),
                ("Arm", 0.5),
                ("Forearm", 1.0),
                ("Hand", 1.75),
            ]:
                for n in [group] if group in D else [group + ".L", group + ".R"]:
                    if side == "A":
                        if begin <= f < end:
                            D[n] = raised[n]
                        continue
                    w = a.ease((f - begin - delay) / 13) - a.ease((f - end - delay) / 16)
                    strength = 0.58 if group in ("Spine", "Head") else 0.93
                    D[n] = (
                        D[n]
                        .to_quaternion()
                        .slerp(raised[n].to_quaternion(), strength * w)
                        .to_matrix()
                    )
                    if f in response:
                        delta = response[f][n] @ before[n].transposed()
                        decay = a.ease((165 - f) / 15)
                        amount = decay * (0.80 if hit == 3 else 0.57)
                        D[n] = (
                            Matrix.Identity(3)
                            .to_quaternion()
                            .slerp(delta.to_quaternion(), amount)
                            .to_matrix()
                            @ D[n]
                        )
            for n in names:
                par = r.pose.bones[n].parent.name
                q = (
                    (axes[n].inverted() @ D[par].transposed() @ D[n] @ axes[n])
                    .to_quaternion()
                    .normalized()
                )
                if rotations[n]:
                    q.make_compatible(rotations[n][-1])
                rotations[n].append(q)
        for n, qs in rotations.items():
            a.keys(act, f'pose.bones["{n}"].rotation_quaternion', qs, T)
        a.keys(act, 'pose.bones["Pelvis"].location', locs, T)
        for n, q in grip.items():
            a.keys(act, f'pose.bones["{n}"].rotation_quaternion', [q, q], [START, END])


def build():
    s, r, enemy, player, target, grip = prior.setup()
    for name, sha, labels in [
        (
            "Guard",
            "f72d611b6b0d0afee661cc434ff1816cda5c414965e27bb248ca6928e803c88c",
            ["B_Tenuta", "A_SenzaGuardia"],
        ),
        (
            "Moving",
            "4cdddc98f62df61ec639fc477148844d96549333a59bac37ebe57c612f0655dc",
            [n + i for n in ["Step", "Move", "Aim", "B"] for i in ["0", "1", "2", "3"]],
        ),
    ]:
        path = H.parent / name / "studio.blend"
        assert glb.digest(path) == sha
        with bpy.data.libraries.load(str(path)) as (_, lib):
            lib.actions = labels
    launch = bpy.data.objects.new("Passo", None)
    s.collection.objects.link(launch)
    launch.empty_display_size = 0.05
    launch.animation_data_create()
    for ob in player:
        if not ob.parent:
            ob.parent = launch
    for key in CASES:
        enemy_track(s, enemy, key)
        body(s, r, key, grip)
    for o in s.objects:
        o.hide_viewport = False
    place(s, "Passo")
    for act in list(bpy.data.actions):
        if act.name.split("_")[-1] not in CASES:
            bpy.data.actions.remove(act)
        else:
            act.use_fake_user = True
    for rig in [enemy, r]:
        rig.hide_set(True)
    for f, tag in [
        (80, "Rilascio anticipato"),
        (95, "Guardia tardiva"),
        (97, "Decisione"),
        (127, "Rilascio"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    s.frame_start, s.frame_end = START, END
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
