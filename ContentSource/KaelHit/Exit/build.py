"""Uscite da una ferita senza spostare gli appoggi prima del comando."""

import sys, math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector, Matrix

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W))
from prior import build as prior

heavy = prior.heavy
from prior.build import glb, a, frame as frame

START, END = 64, 172
STUDY = W / "Uscite_R02.blend"
CASES = dict(
    Presto=(140, 0, 100, -3.35469),
    Volo=(130, 12, 112, -9.877),
    Piede=(125, 0, 123, -7.14043),
    F100=(140, 0, 100, 0.0),
    F112=(130, 12, 112, 0.0),
    F123=(125, 0, 123, 0.0),
)


def place(s, key, side="B"):
    d, ang, fire, _ = CASES[key]
    r = s.objects["Kael"]
    c = s.objects["CrawlerRig"]
    t = s.objects["Bersaglio"]
    bearing = math.radians(-ang)
    t.location = Vector((math.sin(bearing), -math.cos(bearing), 0)) * float(d / 100)
    t.rotation_euler.z = bearing + math.pi
    c.animation_data.action = bpy.data.actions[("K" if side == "B" else "B") + f"_{d}_{ang:+d}"]
    r.animation_data.action = bpy.data.actions[side + "_" + key]
    s.frame_set(fire + 14)


def collect(s, r, name, times):
    r.animation_data.action = bpy.data.actions[name]
    stream = []
    for f in times:
        frame(s, f)
        stream.append(
            (
                {p.name: p.matrix.to_quaternion() for p in r.pose.bones},
                r.pose.bones["Pelvis"].location.copy(),
            )
        )
    return stream


def knee(s, e, d, ang):
    # Rotate the bend plane without displacing the hip or the toes.
    base = bpy.data.actions[f"B_{d}_{ang:+d}"]
    e.animation_data.action = base
    act = base.copy()
    act.name = f"K_{d}_{ang:+d}"
    act.use_fake_user = True
    if d == 140:
        return
    poses = e.pose.bones
    chain = ["upper_1_0", "foot_1_0"]
    curves = {
        (fc.data_path.split('"')[1], fc.array_index): fc
        for fc in act.fcurves
        if "rotation_quaternion" in fc.data_path
    }
    for i in range(80 * 4 + 1, 97 * 4):
        t = i / 4
        frame(s, t)
        axis = (poses[chain[1]].head - poses[chain[0]].head).normalized()
        first = a.pulse(t, 80, 84.5, 85.5, 89)
        last = a.pulse(t, 88.5, 92, 93.5, 97)
        r = (140 - d) / 15
        amount = -r * (3.25 * first + 6.6 * last)
        for n, sign in zip(chain, [1, -1]):
            p = poses[n]
            axis_rotation = Matrix.Rotation(math.radians(sign * amount), 3, axis)
            basis = p.matrix.to_3x3()
            q = p.rotation_quaternion @ (basis.inverted() @ axis_rotation @ basis).to_quaternion()
            for j in range(4):
                curves[n, j].keyframe_points[i].co.y = q[j]
    for fc in act.fcurves:
        fc.update()


def build():
    s, r, enemy, player, target, grip = prior.setup()
    assert (
        glb.digest(H.parent / "Guard/studio.blend")
        == "f72d611b6b0d0afee661cc434ff1816cda5c414965e27bb248ca6928e803c88c"
    )
    with bpy.data.libraries.load(str(H.parent / "Guard/studio.blend")) as (_, lib):
        lib.actions = ["B_Tenuta"]
    for d, ang, _, _ in prior.CASES.values():
        knee(s, enemy, d, ang)
    rest = {p.name: p.matrix_local.to_quaternion() for p in r.data.bones}
    names = [n for n in rest if n not in grip and n != "Root"]
    times = np.arange(START * 4, END * 4 + 1) / 4
    wound = collect(s, r, "B_Hit", np.clip(times - 97, 0, 68))
    light = collect(s, r, "B_Light", np.arange(109) / 4)
    holding = collect(s, r, "B_Tenuta", [150])[0]
    for key, (d, ang, fire, el) in CASES.items():
        guard = key.startswith("F")
        for side in "AB":
            action = bpy.data.actions.new(side + "_" + key)
            action.use_fake_user = True
            rotations = {n: [] for n in names}
            locations = []
            for i, f in enumerate(times):
                u = f - fire
                original, loc = wound[i]
                target_q, base = holding if guard else light[min(108, max(0, int(u * 4)))]
                current = original.copy()
                if side == "A":
                    if 0 <= u < (25 if guard else 27):
                        current = target_q.copy()
                        loc = base
                elif u > 0:
                    for n in [
                        "Spine",
                        "Chest",
                        "Head",
                        "Arm.L",
                        "Arm.R",
                        "Forearm.L",
                        "Forearm.R",
                        "Hand.L",
                        "Hand.R",
                    ]:
                        delay = {
                            "Spine": 0,
                            "Chest": 0.35,
                            "Head": 1.4,
                            "Arm": 0.25,
                            "Forearm": 0.6,
                            "Hand": 1.0,
                        }.get(n.split(".")[0], 0)
                        mix = (
                            a.pulse(u, delay, 14 + delay, 25, 40 + delay)
                            if guard
                            else a.pulse(u, delay, 8 + delay, 20, 31 + delay)
                        )
                        goal = target_q[n]
                        current[n] = original[n].slerp(goal, mix)
                locations.append(loc)
                for n in names:
                    parent = r.pose.bones[n].parent.name
                    q = rest[n].inverted() @ rest[parent] @ current[parent].inverted() @ current[n]
                    rotations[n].append(q.normalized())
            for n, qs in rotations.items():
                a.upper.insert(action, n, qs, step=0.25)
            for fc in action.fcurves:
                for pt in fc.keyframe_points:
                    pt.co.x += START
                fc.update()
            a.keys(action, 'pose.bones["Pelvis"].location', locations, times)
            for name, q in grip.items():
                a.keys(action, f'pose.bones["{name}"].rotation_quaternion', [q, q], [START, END])
            if side == "B" and not guard:
                prior.adjust(s, r, fire, el, action)
    for o in s.objects:
        o.hide_viewport = False
    place(s, "Volo")
    keep = {f"{tag}_{d}_{ang:+d}" for d, ang, _, _ in prior.CASES.values() for tag in "BK"}
    for act in list(bpy.data.actions):
        if act.name.split("_")[-1] not in CASES and act.name not in keep:
            bpy.data.actions.remove(act)
        else:
            act.use_fake_user = True
    for rig in [enemy, r]:
        rig.hide_set(True)
    s.frame_start, s.frame_end = START, END
    for f, tag in [
        (64, "Preavviso"),
        (97, "Danno"),
        (100, "Carico"),
        (112, "Distacco"),
        (123, "Appoggio"),
        (172, "Recupero"),
    ]:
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
