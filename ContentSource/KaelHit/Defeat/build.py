"""Interruzione alla sconfitta. Nessuna traslazione del giocatore dopo F97."""

from pathlib import Path
import math, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W))
from prior import build as prior
from prior.build import glb, a, frame as frame, heavy as heavy

STUDY = W / "Arresto_R02.blend"
START, END = 64, 172
CASES = dict(
    Guardia=(140, 0, None), Esaurita=(125, 0, None), Passo=(117, 12, 0), Opposto=(123, -16, 2)
)
T = np.arange(START * 4, END * 4 + 1) / 4


def place(s, key, side="B"):
    for name, prefix in [
        ("Kael", side),
        ("CrawlerRig", "Morso" if side == "B" or key != "Passo" else "Prima"),
        ("Bersaglio", "Mira"),
        ("Passo", "Centro"),
    ]:
        s.objects[name].animation_data.action = bpy.data.actions[prefix + "_" + key]
    s.frame_set(112)


def action(name):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    return act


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


def enemy_track(s, e, key):
    d, b, i = CASES[key]
    target = action("Mira_" + key)
    path = action("Centro_" + key)
    a.keys(target, "location", [(0, -d / 100, 0)] * 2, [START, END])
    a.keys(path, "rotation_euler", [(0, 0, math.radians(b))] * 2, [START, END])
    if i is None:
        a.keys(target, "rotation_euler", [(0, 0, math.pi)] * 2, [START, END])
        a.keys(path, "location", [(0, 0, 0)] * 2, [START, END])
        act = bpy.data.actions[f"K_{d}_+0"].copy()
    else:

        def curve(name, field, index):
            return next(
                c
                for c in bpy.data.actions[name + str(i)].fcurves
                if c.data_path == field and c.array_index == index
            )

        x = curve("Move", "location", 0)
        rot = curve("Aim", "rotation_euler", 2)
        a.keys(path, "location", [(-x.evaluate(min(f, 97)), 0, 0) for f in T], T)
        # Finish only the existing visual turn. No new target sampling.
        a.keys(target, "rotation_euler", [(0, 0, math.pi + rot.evaluate(f)) for f in T], T)
        ref = bpy.data.actions["B" + str(i)]
        if i == 0:
            previous = ref.copy()
            previous.name = "Prima_" + key
            previous.use_fake_user = True
            # Re-solve the retraction when the lateral step is interrupted.
            e.animation_data.action = ref
            corrected = ref.copy()
            for j, f in enumerate(T):
                if not 103 < f < 140:
                    continue
                frame(s, f)
                amount = 0.081 * a.pulse(f, 103, 119, 122, 140)
                pos, qs = retract(e.pose.bones, 0.0, amount)
                for fc in corrected.fcurves:
                    n = fc.data_path.split('"')[1]
                    value = (pos if fc.data_path.endswith("location") else qs[n])[fc.array_index]
                    fc.keyframe_points[j].co.y = value
            for fc in corrected.fcurves:
                fc.update()
            ref = corrected
        e.animation_data.action = ref
        act = ref.copy()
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
    act.name = "Morso_" + key
    act.use_fake_user = True


def settle(t, D, hip, anchors, rest, direction, stride):
    R = a.R

    def delay(start, end):
        return a.ease((t - start) / (end - start))

    sink = delay(2, 34) + 0.052 * a.pulse(t, 21, 34, 35, 47)
    rock = a.pulse(t, 0, 6, 6.6, 18)
    side = direction * (0.037 * a.pulse(t, 0, 10, 11, 30) + 0.021 * sink)
    after = (0.013 if stride else 0.0) * a.pulse(t, 0, 4, 5, 16)
    hip = hip + Vector(
        (side + direction * after, 0.047 * rock + 0.095 * sink, -0.027 * rock - 0.277 * sink)
    )
    for n, pitch, roll, lag, finish in [
        ("Pelvis", 12, 3, 2, 33),
        ("Spine", 25, 5, 4, 35),
        ("Chest", 33, 6, 6, 40),
        ("Head", 54, 9, 10, 46),
    ]:
        goal = R("Y", direction * roll) @ R("X", pitch)
        early = R(
            "X",
            (-9 if n != "Head" else -14)
            * a.pulse(t, lag * 0.3, 6 + lag * 0.45, 7 + lag * 0.45, 19),
        )
        D[n] = (
            early @ D[n].to_quaternion().slerp(goal.to_quaternion(), delay(lag, finish)).to_matrix()
        )
    for tag, sign in [("L", 1), ("R", -1)]:
        leg, shin, foot = [n + "." + tag for n in ("Thigh", "Shin", "Foot")]
        joint = hip + D["Pelvis"] @ (rest[leg] - rest["Pelvis"])
        up, lo = rest[shin] - rest[leg], rest[foot] - rest[shin]
        axis = anchors[tag] - joint
        normal = axis.normalized()
        pole = D[leg] @ up
        pole = (pole - normal * pole.dot(normal)).normalized()
        target = Vector((sign * 0.29, -1, 0))
        target = (target - normal * target.dot(normal)).normalized()
        pole = pole.lerp(target, delay(0, 21)).normalized()
        along = (axis.length_squared + up.length_squared - lo.length_squared) / (2 * axis.length)
        assert abs(along) < up.length
        knee = normal * along + pole * math.sqrt(up.length_squared - along * along)
        D[leg] = up.rotation_difference(knee).to_matrix()
        D[shin] = lo.rotation_difference(axis - knee).to_matrix()
        for n, start, end, pitch, spread in [
            ("Arm", 3, 28, -1, 20),
            ("Forearm", 5, 36, -23, 10),
            ("Hand", 8, 41, -21, 6),
        ]:
            name = n + "." + tag
            angle = pitch - 9 * a.pulse(t, 12, 31, 34, 49) + 6 * delay(37, 54)
            goal = R("Y", -sign * spread) @ R("X", angle) @ R("Z", -sign * 4)
            turn = D[name].to_quaternion().slerp(goal.to_quaternion(), delay(start, end))
            D[name] = (
                R("X", -8 * a.pulse(t, start, 8 + start, 9 + start, 26 + start)) @ turn.to_matrix()
            )
    return hip


def body(s, r, key, grip):
    d, ang, idx = CASES[key]
    rest = {p.name: p.head_local.copy() for p in r.data.bones}
    axes = {p.name: p.matrix_local.to_3x3() for p in r.data.bones}
    names = [n for n in axes if n not in grip and n != "Root"]
    r.animation_data.action = bpy.data.actions["B_Tenuta" if idx is None else "Step" + str(idx)]
    orig = []
    for f in T[T <= 97]:
        frame(s, f)
        orig.append(
            (
                {p.name: p.matrix.to_3x3() @ axes[p.name].inverted() for p in r.pose.bones},
                r.pose.bones["Pelvis"].head.copy(),
            )
        )
    feet = {tag: r.pose.bones["Foot." + tag].head.copy() for tag in "LR"}
    for side in "AB":
        act = action(side + "_" + key)
        rotations = {n: [] for n in names}
        locs = []
        for j, f in enumerate(T):
            source, hip = orig[min(j, len(orig) - 1)]
            D = source.copy()
            if side == "B" and f > 97:
                hip = settle(
                    f - 97,
                    D,
                    hip,
                    feet,
                    rest,
                    1 if key in ["Guardia", "Opposto"] else -1,
                    idx is not None,
                )
            locs.append(axes["Pelvis"].inverted() @ (hip - rest["Pelvis"]))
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
        ("Guard", "f72d611b6b0d0afee661cc434ff1816cda5c414965e27bb248ca6928e803c88c", ["B_Tenuta"]),
        (
            "Moving",
            "4cdddc98f62df61ec639fc477148844d96549333a59bac37ebe57c612f0655dc",
            [n + i for n in ["Step", "Move", "Aim", "B"] for i in ["0", "2"]],
        ),
        (
            "Exit",
            "8b709059cb9ca2211ca7f7de6d62321b44464ac7549c81f1e839cbdb7e38cc01",
            ["K_125_+0", "K_140_+0"],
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
    for f, tag in [(97, "Sconfitta"), (103, "Risposta"), (131, "Peso"), (151, "Arresto")]:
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
