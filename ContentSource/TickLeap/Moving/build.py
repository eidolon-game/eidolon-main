"""Incrocio tra mandibola e piede in volo dopo il blocco della mira."""

from pathlib import Path
import math, sys, types
import bpy
import numpy as np
from mathutils import Vector, Matrix

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(H.parent))
from Player import build as old
from Player.build import m, wall, coords as coords, target as target

at = wall.at
CASES = dict(
    Centrale=("B_Centro", 18.5),
    Obliquo=("B_Anticipo", 18.9),
    Uscita=("B_Tardi", 18.2),
    Passaggio=(None, 0),
)
STUDY = W / "Incrocio_R02.blend"
RECOIL = {"Centrale": 0.014, "Obliquo": 0.014, "Uscita": 0.014}


def scenario(key):
    source, delay = CASES[key]
    h, yaw, depth = old.CASES[source or old.B]
    if source is None:
        return m.LAND, 90, 3.35 - m.distance(m.LAND)
    return h, yaw, depth + {"Centrale": 0.04646, "Obliquo": 0.04166, "Uscita": 0.05000}[key]


def center(key, f):
    h, yaw, d = scenario(key)
    x = old.shift(f - CASES[key][1]) if key != "Passaggio" else 0.872 * f / 60
    return Vector((x, -d - m.distance(h), 0))


def activate(s, key, side="B"):
    for ob, act in [
        ("TickRig", side),
        ("Kael", "Kael"),
        ("Traiettoria", "Balzo"),
        ("Corsa", "Passo"),
    ]:
        s.objects[ob].animation_data.action = bpy.data.actions[act + "_" + key]
    s.frame_set(57)


def tracks(key):
    h, yaw, d = scenario(key)
    time = np.arange(1441) / 10
    for name in ["Balzo", "Passo"]:
        path = bpy.data.actions.new(name + "_" + key)
        path.use_fake_user = True
        for field in ["location", "rotation_euler"]:
            vals = []
            for f in time:
                if field == "location":
                    val = center(key, f) if name == "Passo" else (0, -old.travel(f, h), 0)
                else:
                    val = (
                        (0, 0, math.radians(180 + yaw) if key != "Passaggio" else math.pi / 2)
                        if name == "Passo"
                        else (0, 0, 0)
                    )
                vals.append(val)
            for i, data in enumerate(np.array(vals).T):
                fc = path.fcurves.new(field, index=i)
                fc.keyframe_points.add(len(time))
                fc.keyframe_points.foreach_set("co", np.c_[time, data].astype("f").ravel())
                for pt in fc.keyframe_points:
                    pt.interpolation = "LINEAR"
                fc.update()


def moving(s, k, key):
    source, delay = CASES[key]
    h, yaw, _ = scenario(key)
    act = bpy.data.actions.new("Kael_" + key)
    act.use_fake_user = True
    if not source:
        for fc in bpy.data.actions["C_Appoggi"].fcurves:
            out = act.fcurves.new(fc.data_path, index=fc.array_index)
            times = np.arange(144 * 8 + 1) / 8
            vals = [fc.evaluate(f % 60 / 2) for f in times]
            out.keyframe_points.add(len(times))
            out.keyframe_points.foreach_set("co", np.c_[times, vals].astype("f").ravel())
            for pt in out.keyframe_points:
                pt.interpolation = "LINEAR"
            out.update()
        return
    k.animation_data.action = bpy.data.actions["Kael_" + source]
    bones = k.pose.bones
    rest = {q.name: q.bone.head_local.copy() for q in bones}
    axes = {q.name: q.bone.matrix_local.to_3x3() for q in bones}
    world = Matrix.Rotation(math.radians(-180 - yaw), 3, "Z")

    def pose(t):
        at(s, t)
        return (
            {q.name: q.matrix.to_3x3() @ axes[q.name].inverted() for q in bones},
            {name: bones[name].head.copy() for name in ["Pelvis", "Foot.L", "Foot.R"]},
        )

    times = np.arange(1441) / 10
    loc = []
    rot = {n: [] for n in axes if n != "Root"}
    for f in times:
        t = max(0.0, f - delay)
        if f <= h:
            D, P = pose(t)
        elif f >= h + 12:
            D, P = pose(f)
        else:
            S, J = pose(min(53.0, t))
            L, K = pose(f)
            g = m.smooth((f - h) / 12)
            D = {n: S[n].to_quaternion().slerp(L[n].to_quaternion(), g).to_matrix() for n in S}
            P = dict(Pelvis=J["Pelvis"].lerp(K["Pelvis"], g))
            for tag in "LR":
                u, l, z = [part + "." + tag for part in ("Thigh", "Shin", "Foot")]
                ankle = J[z].lerp(K[z] + world @ Vector((0.15 - old.shift(t), 0, 0)), g)
                if tag == "L":
                    ankle.z += 0.004 * m.smooth((f - h - 4) / 3) * m.smooth((h + 12 - f) / 3)
                hip = P["Pelvis"] + D["Pelvis"] @ (rest[u] - rest["Pelvis"])
                chord = ankle - hip
                axis = chord.normalized()
                a = rest[l] - rest[u]
                b = rest[z] - rest[l]
                pole = D[u] @ a
                pole = (pole - axis * axis.dot(pole)).normalized()
                x = (a.length_squared - b.length_squared + chord.length_squared) / (
                    2 * chord.length
                )
                assert a.length_squared > x * x, (key, f, tag)
                knee = hip + axis * x + pole * math.sqrt(a.length_squared - x * x)
                for n, prev, goal in [(u, a, knee - hip), (l, b, ankle - knee)]:
                    D[n] = (D[n] @ prev).rotation_difference(goal).to_matrix() @ D[n]
        loc.append(axes["Pelvis"].inverted() @ (P["Pelvis"] - rest["Pelvis"]))
        for n in rot:
            q = (
                axes[n].inverted() @ D[bones[n].parent.name].transposed() @ D[n] @ axes[n]
            ).to_quaternion()
            rot[n].append(q.normalized())
    for n, rows in rot.items():
        wall.insert(act, n, "rotation_quaternion", times, rows)
    wall.insert(act, "Pelvis", "location", times, loc)


def tick(s, r, key):
    src = CASES[key][0]
    a = bpy.data.actions[src or old.A].copy()
    a.name = "A_" + key
    a.use_fake_user = True
    if not src:
        b = a.copy()
        b.name = "B_" + key
        b.use_fake_user = True
        return

    def advance(f, h):
        elapsed = f - h
        if elapsed <= 0:
            return f, 0.0
        amount = m.smooth((3.75 - elapsed) / 2.0)
        t, recoil = old.recover(
            f + amount * (0.45 if key == "Uscita" else 0.65) * m.smooth(elapsed / 1.6), h
        )
        return t, recoil - m.edge(t, m.LAND) + RECOIL[key] * m.smooth(elapsed / 1.1) * m.smooth(
            (h + 9 - f) / 4
        )

    variant = types.FunctionType(wall.variant.__code__, dict(vars(wall), alarm=advance))
    variant(s, r, scenario(key)[0], "B_" + key)


def build():
    source = H.parent / "Player/studio.blend"
    assert wall.digest(source) == "ce5a0f4a37a55a1952e7645d6fcffe190079da826308e6a56ce9bd8989b427f9"
    assert (
        wall.digest(W / "Walk.blend")
        == "79092c13558558b3007dc1eef6a1a12162c7282afcbc85d6d875bf7deada94ec"
    )
    s, k = old.hero.load_pilot(W.parent / "Kael.glb")
    player = list(s.objects)
    for tr in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(tr)
    with bpy.data.libraries.load(str(H.parent / "Tick.blend")) as (_, lib):
        lib.objects = ["TickRig", "SK_OssuaryTick_S06"]
    for ob in lib.objects:
        s.collection.objects.link(ob)
    r = s.objects["TickRig"]
    for name, group in [("Traiettoria", lib.objects), ("Corsa", player)]:
        obj = bpy.data.objects.new(name, None)
        obj.empty_display_size = 0.04
        s.collection.objects.link(obj)
        obj.animation_data_create()
        for o in group:
            if not o.parent:
                o.parent = obj
    with bpy.data.libraries.load(str(source)) as (_, lib):
        lib.actions = [prefix + tag for tag, d in CASES.values() if tag for prefix in ["", "Kael_"]]
    with bpy.data.libraries.load(str(W / "Walk.blend")) as (_, lib):
        lib.actions = ["C_Appoggi"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    keep = []
    for key in CASES:
        tracks(key)
        moving(s, k, key)
        tick(s, r, key)
        keep.extend(prefix + "_" + key for prefix in ["A", "B", "Kael", "Passo", "Balzo"])
    for o in s.objects:
        o.hide_viewport = False
    activate(s, "Centrale")
    for act in list(bpy.data.actions):
        if act.name not in keep:
            bpy.data.actions.remove(act)
    s.frame_start, s.frame_end = 0, 144
    for f, tag in [
        (0, "Mira"),
        (39, "Balzo"),
        (56, "Centro 55,8"),
        (95, "Disponibile su hit"),
        (140, "Disponibile su mancato"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    r.hide_set(True)
    k.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for ob in player:
        if ob != k:
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
