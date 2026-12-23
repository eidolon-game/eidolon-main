"""Pesante. Coordinate in metri, +Z verticale, −Y avanti. Nessun export."""

import sys, json, math, types
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector, Matrix

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(H.parent))
from Armed import build as a
from Armed.build import glb, frame as frame

STUDY = W / "Pesante_R02.blend"
END = 57
RATE = 4
# start frame of #240, bearing, constant range if static, blade correction (degrees).
CASES = dict(
    Centro=(None, 0, 1.4, 0.14411),
    Stretto=(None, -6, 1.26, -2.52600),
    Lato=(None, 7, 1.37, -0.83478),
    Incontro=(51, 0, None, -3.70832),
    Diagonale=(49, -5, None, -6.83291),
    Vuoto=(None, 0, 2.7, 0.0),
)
CLOCK = a.curve(
    [
        [0, 0],
        [5, 2.8],
        [11, 5.9],
        [15, 7.3],
        [18, 8.6],
        [22, 10.96],
        [26, 13.63],
        [30, 16.3],
        [35, 18.3],
        [40, 19.5],
        [49, 23.8],
        [57, 27],
    ]
)


def weight(t):
    early = a.pulse(t, 0, 5.5, 8, 12.6)
    late = a.pulse(t, 14.4, 17.4, 19.2, 25.8)
    return (
        a.LOAD(t)
        + early * np.array([0.015, 0.026, 0.032, -8, -4, 8, 3])
        + late * np.array([-0.012, -0.015, 0.018, 6, 3, -4, -1])
    )


def blade(t):
    early = a.pulse(t, 1, 6.6, 8.2, 12.4)
    late = a.pulse(t, 15.2, 17.6, 19.8, 24.5)
    return (
        a.CUT(t)
        + early * np.array([0.051, 0.045, 0.217, 14, 18, -6])
        + late * np.array([0.05, -0.012, -0.043, 5, 4, 3])
    )


def pose(s, r, side, key, grip):
    base = bpy.data.actions["A_Light"]
    params = CASES[key]

    def height(t):
        return a.ELEVATION(t) + params[-1] * a.pulse(t, 10, 12.5, 15.5, 18.5)

    # Share the original two-bone IK and the reference grip frame without changing #244.
    def arm(t):
        # C2 soft stop over 60 mm around full extension. Before t=4 the FK blend is shared.
        cut = blade(t)
        if t <= 4:
            return cut
        dx, y, down, yaw, lean, back, flex = weight(t)
        shoulder = r.pose.bones["Pelvis"].head.copy() + Vector((dx, y, -down))
        for par, child, twist, tilt in [
            ("Pelvis", "Spine", 0.3, 0.2),
            ("Spine", "Chest", 0.6, 0.65),
            ("Chest", "Arm.R", 1, 1),
        ]:
            axis = r.pose.bones[par].matrix.to_3x3() @ axes[par].inverted()
            shoulder += (
                a.R("Z", yaw * twist) @ a.R("X", lean * tilt) @ axis @ (rest[child] - rest[par])
            )
        delta = Vector(cut[:3]) - shoulder
        d = delta.length
        if 0.514 < d < 0.574:
            x = (d - 0.514) / 0.060
            reach = 0.514 + 0.060 * (x - x**3 + 0.5 * x**4)
            cut[:3] = shoulder + delta * (reach / d)
        return cut

    solve = types.FunctionType(
        a.light.__code__, dict(a.light.__globals__, LOAD=weight, CUT=arm, ELEVATION=height)
    )
    action = bpy.data.actions.new(side + "_" + key)
    action.use_fake_user = True
    axes = {p.name: p.matrix_local.to_3x3() for p in r.data.bones}
    rest = {p.name: p.head_local.copy() for p in r.data.bones}
    core = [n for n in axes if n != "Root" and n not in grip]
    rotations = {n: [] for n in core}
    locs = []
    r.animation_data.action = base
    s.frame_set(0)
    times = np.arange(END * RATE + 1) / RATE
    for f in times:
        t = 27 * f / END if side == "A" else float(CLOCK(f)[0])
        pelvis = r.pose.bones["Pelvis"].head.copy()
        D = {p.name: p.matrix.to_3x3() @ axes[p.name].inverted() for p in r.pose.bones}
        pelvis = (a.light if side == "A" else solve)(r, t, D, pelvis, rest)
        locs.append(axes["Pelvis"].inverted() @ (pelvis - rest["Pelvis"]))
        for n in rotations:
            par = r.pose.bones[n].parent.name
            q = (axes[n].inverted() @ D[par].transposed() @ D[n] @ axes[n]).to_quaternion()
            rotations[n].append(q.normalized())
    for n, qs in rotations.items():
        a.upper.insert(action, n, qs, step=1 / RATE)
    for n, q in grip.items():
        a.upper.insert(
            action, n, [q if side == "B" else Matrix.Identity(3).to_quaternion()] * 2, step=END
        )
    a.keys(action, 'pose.bones["Pelvis"].location', locs, times)


def place(s, key, side="B"):
    s.objects["Kael"].animation_data.action = bpy.data.actions[side + "_" + key]
    s.objects["CrawlerRig"].animation_data.action = bpy.data.actions["Zampe_" + key]
    s.objects["Bersaglio"].animation_data.action = bpy.data.actions["Linea_" + key]
    s.frame_set(26)


def build():
    assert (
        glb.digest(H.parent / "Armed/studio.blend")
        == "118ce0ecc363124396786c76ac9adb0cb21281765d265e1bb033fa7d51f48119"
    )
    assert (
        glb.digest(H.parent / "Grip/studio.blend")
        == "964b01024cf81c9da2fc7489647f0d6eb3e45ab72b5e1f63cc19f3c4bbcd6bb4"
    )
    assert glb.digest(W / "ValdrisRecruitSword.glb") == a.BLADE
    assert glb.digest(W / "Crawler.glb") == a.CRAWLER
    assert (
        glb.digest(W / "pursuit.json")
        == "747a547d5ee11711a26027792a5ada83c128eb8fd80abbf7e6a92a35d784036f"
    )
    saved = json.loads((W / "pursuit.json").read_text())
    assert glb.digest(W / "Pursuit.blend") == saved["source_sha256"]
    s, r = a.m.load_pilot(W.parent / "Kael.glb")
    r.name = "Kael"
    player = list(s.objects)
    for t in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(t)
    old = set(r.data.bones.keys())
    a.upper.add_digits(r)
    for path, name in [
        (H.parent / "Armed/studio.blend", "A_Light"),
        (H.parent / "Grip/studio.blend", "B_Presa"),
        (W / "Pursuit.blend", "B_Crawler_Pursuit"),
    ]:
        with bpy.data.libraries.load(str(path)) as (_, lib):
            lib.actions = [name]
    r.animation_data.action = bpy.data.actions["B_Presa"]
    s.frame_set(54)
    grip = {p.name: p.rotation_quaternion.copy() for p in r.pose.bones if p.name not in old}
    assert len(grip) == 30
    for n in grip:
        r.pose.bones[n].rotation_mode = "QUATERNION"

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
    parts, enemy, bite = a.load(s, W / "Crawler.glb")
    for o in parts:
        if not o.parent:
            o.parent = target
    times = np.arange(END + 1)
    for key, (f0, angle, d, el) in CASES.items():
        for side in "AB":
            pose(s, r, side, key, grip)
        pose_enemy = bpy.data.actions["B_Crawler_Pursuit"].copy()
        pose_enemy.name = "Zampe_" + key
        pose_enemy.use_fake_user = True
        for fc in pose_enemy.fcurves:
            val = fc.evaluate(108)
            for pt in fc.keyframe_points:
                pt.co.x -= f0 or 0
                if f0 is None:
                    pt.co.y = val
                pt.interpolation = "LINEAR"
            fc.update()
        path = bpy.data.actions.new("Linea_" + key)
        path.use_fake_user = True
        bearing = math.radians(angle)
        normal = Vector((math.sin(bearing), -math.cos(bearing), 0))
        a.keys(
            path,
            "location",
            [normal * (d or saved["pursuit"]["radius_m"][f0 + i]) for i in times],
            times,
        )
        a.keys(path, "rotation_euler", [[0, 0, bearing + math.pi]] * 2, [0, END])
    place(s, "Incontro")
    for action in list(bpy.data.actions):
        if not (
            action.name.split("_")[0] in ("A", "B", "Zampe", "Linea")
            and action.name.split("_", 1)[1] in CASES
        ):
            bpy.data.actions.remove(action)
    s.frame_start = 0
    s.frame_end = END
    for f, tag in [
        (0, "Comando e danno"),
        (17, "Carico"),
        (26, "Taglio"),
        (35, "Freno"),
        (57, "Rientro nominale"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    for rig in [enemy, r]:
        rig.hide_set(True)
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
