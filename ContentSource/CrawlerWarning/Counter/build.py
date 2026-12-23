"""Interruzione letale e preavviso conservato. F64–172 a 60 Hz."""

import sys, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W / "k"))
from Armed import build as a
from Armed.build import glb, frame as frame
from Heavy import build as heavy

STUDY = W / "Preavviso_R02.blend"
START, END = 64, 172
# centimetres, yaw of the hero relative to the line of sight, input, correction.
CASES = dict(
    Avvio=(140, 0, 64, -5.50925),
    Stretto=(125, 0, 68, -4.45325),
    Destra=(130, 12, 70, -7.55740),
    Sinistra=(130, -12, 66, -4.45735),
    Letale=(135, 0, 78, 0.0),
    Rifiuto=(130, 0, 68, 0.0),
)


def place(s, key, side="B"):
    tag = side + "_" + key
    r = s.objects["Kael"]
    c = s.objects["CrawlerRig"]
    t = s.objects["Bersaglio"]
    t.animation_data.action = bpy.data.actions["Distanza_" + tag]
    c.animation_data.action = bpy.data.actions["Morso_" + tag]
    r.animation_data.action = bpy.data.actions[tag]
    s.frame_set(CASES[key][2] + 14)


def react(source, key, side):
    act = source.copy()
    act.name = "Morso_" + side + "_" + key
    act.use_fake_user = True
    if key in ["Letale", "Rifiuto"] or side == "A":
        return
    rig = bpy.data.objects["CrawlerRig"]
    command = CASES[key][2]
    # Local, additive recoil. Never phase-shift the signal, the thorax or the leg chains.
    for n in ("head", "jaw_1", "jaw_-1"):
        channels = sorted(
            [fc for fc in act.fcurves if fc.data_path == f'pose.bones["{n}"].rotation_quaternion'],
            key=lambda x: x.array_index,
        )
        assert len(channels) == 4
        basis = rig.data.bones[n].matrix_local.to_3x3()
        for i in range(4 * command + 1, 4 * (command + 13)):
            u = i / 4 - command
            snap = a.pulse(u, 0, 3.8, 4, 10)
            rebound = a.pulse(u, 4, 8, 8.5, 13)
            roll = 5.4 * snap - 1.6 * rebound
            axis = (
                (a.R("Y", roll) @ a.R("Z", -4.1 * snap + 1.3 * rebound) @ a.R("X", -3.1 * snap))
                if n == "head"
                else a.R("Z", (1 if n == "jaw_1" else -1) * (5 * snap - 2 * rebound))
            )
            delta = (basis.inverted() @ axis @ basis).to_quaternion()
            before = Vector([fc.keyframe_points[i].co.y for fc in channels])
            from mathutils import Quaternion

            after = delta @ Quaternion(before).normalized()
            for fc, val in zip(channels, after):
                fc.keyframe_points[i].co.y = val
        for fc in channels:
            fc.update()


def play(key, side, grip):
    fire = CASES[key][2]
    attack = bpy.data.actions["B_Light"]
    hit = bpy.data.actions["B_Hit"]
    light = {(fc.data_path, fc.array_index): fc for fc in attack.fcurves}
    recoil = {(fc.data_path, fc.array_index): fc for fc in hit.fcurves}
    assert set(light) == set(recoil)
    act = bpy.data.actions.new(side + "_" + key)
    act.use_fake_user = True
    times = np.arange(START * 4, END * 4 + 1) / 4
    for name in sorted(set(k[0] for k in light)):
        cols = []
        for j in range(3 if name.endswith(".location") else 4):
            cut = light[name, j]
            wounded = recoil[name, j]
            cols.append(
                [
                    wounded.evaluate(f - 97)
                    if f >= 97 and key != "Letale"
                    else cut.evaluate(0 if key == "Rifiuto" else min(27, max(0, f - fire)))
                    for f in times
                ]
            )
        vals = np.array(cols).T
        if name.endswith(".rotation_quaternion"):
            vals[1:] *= np.cumprod(np.where((vals[:-1] * vals[1:]).sum(1) < 0, -1.0, 1.0))[:, None]
        a.keys(act, name, vals, times)
    for name, q in grip.items():
        a.keys(act, f'pose.bones["{name}"].rotation_quaternion', [q, q], [START, END])


def adjust(s, r, fire, el, act):
    if not el:
        return
    r.animation_data.action = act
    keys = sorted(
        [fc for fc in act.fcurves if fc.data_path == 'pose.bones["Hand.R"].rotation_quaternion'],
        key=lambda x: x.array_index,
    )
    changes = []
    for i in range(8 * 4 + 1, 20 * 4):
        t = i / 4
        frame(s, t + fire)
        p = r.pose.bones["Hand.R"]
        hand = p.matrix.to_3x3()
        direction = (hand @ a.socket(r).to_3x3()).col[2]
        axis = direction.cross(Vector((0, 0, 1))).normalized()
        turn = Matrix.Rotation(math.radians(el * a.pulse(t, 8, 12, 16, 20)), 3, axis)
        changes.append(
            (
                i + (fire - START) * 4,
                p.rotation_quaternion @ (hand.inverted() @ turn @ hand).to_quaternion(),
            )
        )
    for index, q in changes:
        for fc, val in zip(keys, q):
            fc.keyframe_points[index].co.y = val
    for fc in keys:
        fc.update()


def setup():
    assert (
        glb.digest(W / "Reach.blend")
        == "96c916b2e36606bfbd7666134244eff2a51556b4f52f161e9dab8071f39e14b1"
    )
    assert (
        glb.digest(heavy.H / "studio.blend")
        == "f3987cfe5fa03a0a155002aa2ab32e09130b12d4875b23a35820119caacefbb4"
    )
    assert (
        glb.digest(a.H / "studio.blend")
        == "118ce0ecc363124396786c76ac9adb0cb21281765d265e1bb033fa7d51f48119"
    )
    assert (
        glb.digest(W / "ValdrisRecruitSword.glb") == a.BLADE
        and glb.digest(W / "Crawler.glb") == a.CRAWLER
    )
    s, r = a.m.load_pilot(W.parent / "Kael.glb")
    r.name = "Kael"
    player = list(s.objects)
    for tr in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(tr)
    old = set(r.data.bones.keys())
    a.upper.add_digits(r)
    for path, labels in [
        (a.H / "studio.blend", ["B_Light", "B_Hit"]),
        (heavy.H / "studio.blend", ["B_Centro"]),
        (W / "Reach.blend", [f"B_{d}_{ang:+d}" for d, ang, _, _ in CASES.values()]),
    ]:
        with bpy.data.libraries.load(str(path)) as (_, lib):
            lib.actions = labels
    r.animation_data.action = bpy.data.actions["B_Centro"]
    s.frame_set(0)
    grip = {p.name: p.rotation_quaternion.copy() for p in r.pose.bones if p.name not in old}

    def empty(name):
        o = bpy.data.objects.new(name, None)
        s.collection.objects.link(o)
        o.empty_display_size = 0.04
        return o

    sword = empty("Valdris")
    sword.parent = r
    sword.parent_type = "BONE"
    sword.parent_bone = "Hand.R"
    sword.matrix_basis = Matrix.Translation((0, -r.data.bones["Hand.R"].length, 0)) @ a.socket(r)
    prev = set(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(W / "ValdrisRecruitSword.glb"))
    for o in set(s.objects) - prev:
        o.parent = sword
    target = empty("Bersaglio")
    target.animation_data_create()
    parts, enemy, _ = a.load(s, W / "Crawler.glb")
    for o in parts:
        if not o.parent:
            o.parent = target
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    return s, r, enemy, player, target, grip


def build():
    s, r, enemy, player, target, grip = setup()
    for key, (d, ang, fire, el) in CASES.items():
        for side in "AB":
            play(key, side, grip)
            if side == "B":
                adjust(s, r, fire, el, bpy.data.actions[side + "_" + key])
            react(bpy.data.actions[f"B_{d}_{ang:+d}"], key, side)
            bearing = math.radians(-ang)
            path = bpy.data.actions.new("Distanza_" + side + "_" + key)
            path.use_fake_user = True
            pos = Vector((math.sin(bearing), -math.cos(bearing), 0)) * float(d / 100)
            a.keys(path, "location", [pos, pos], [START, END])
            a.keys(path, "rotation_euler", [[0, 0, bearing + math.pi]] * 2, [START, END])
            if key == "Letale":
                stop = fire if side == "B" else fire + 14
                a.keys(path, "scale", [[1] * 3, [0] * 3], [stop - 1, stop])
                for fc in path.fcurves:
                    if fc.data_path == "scale":
                        for pt in fc.keyframe_points:
                            pt.interpolation = "CONSTANT"
            else:
                a.keys(path, "scale", [[1] * 3] * 2, [START, END])
    for o in s.objects:
        o.hide_viewport = False
    place(s, "Avvio")
    for act in list(bpy.data.actions):
        if act.name.split("_")[-1] not in CASES:
            bpy.data.actions.remove(act)
    for rig in [enemy, r]:
        rig.hide_set(True)
    s.frame_start, s.frame_end = START, END
    for f, tag in [(64, "Preavviso"), (97, "Esito"), (172, "Recupero")]:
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
