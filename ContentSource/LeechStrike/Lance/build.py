"""Lance remains a separate indicator. Visual contact is evaluated in a local study."""

from pathlib import Path
import math
import hashlib
import sys
import bpy
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path[:0] = [str(H.parent), str(W)]
import motion as m
import continuity as hero
import verify as ref

BASE = "2b39c71a892facd9a000900b2e2c9cd7ec8bd951b9b97b6a34525e5ea820af58"
B = "Passo"
A = "Volume"
Q = "Q_Lato"
WALL = "Copertura"
CASES = {
    "Vicino": (2.35, -8, "B_Vicino", 32.6),
    B: (3.20, 0, "B_Passo", 33.4),
    "Limite": (4.80, 9, "B_Lontano", 34.4),
    Q: (3.2, 90, "Q_Lato", 30.0),
    WALL: (3.2, 0, "B_Vicino", 32.6),
}
ELEMENTS = ["Volume", "Guida_S", "Guida_D", "Punta", "Schermo"]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def at(s, f):
    s.frame_set(int(f), subframe=f % 1)


def smooth(t):
    x = np.clip(t, 0, 1)
    return x * x * (3 - 2 * x)


def track(label, f):
    dist, yaw, old, dt = CASES[label]
    v = Vector((0, -dist, 0))
    if label == B:
        v.y += 0.11 * smooth((f + dt - 74) / 20)
    if label == Q:
        x, z, _ = hero.track(max(86, 102 + f - 39))
        v.x = hero.D1 - x
        v.z = z
    return v


def activate(s, label):
    name = B if label == A else label
    k = s.objects["Kael"]
    k.animation_data.action = bpy.data.actions["R02_" + name]
    k.rotation_mode = "XYZ"
    k.rotation_euler.z = -math.pi / 2 if name == Q else math.radians(180 + CASES[name][1])
    for n in ["Giocatore", *ELEMENTS]:
        t = s.objects[n]
        t.animation_data.action = bpy.data.actions[n + "_" + name]
        t.hide_set(n == "Volume" and label != A or n in ELEMENTS[1:4] and label == A)
    at(s, 51)


def insert(act, n, kind, frames, values):
    a = np.array(values)
    if kind == "rotation_quaternion":
        dots = (a[1:] * a[:-1]).sum(1)
        a[1:] *= np.cumprod(np.where(dots < 0, -1.0, 1.0))[:, None]
    for j, col in enumerate(a.T):
        path = ('pose.bones["' + n + '"].' if n else "") + kind
        fc = act.fcurves.new(path, index=j, action_group=n or "Studio")
        pts = fc.keyframe_points
        pts.add(len(frames))
        pts.foreach_set("co", np.c_[frames, col].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        fc.update()


def new(name):
    a = bpy.data.actions.new(name)
    a.use_fake_user = True
    return a


def make_piece(s, name, color):
    if name == "Punta":
        pts = [
            (0.012 * math.cos(j * math.pi / 5), y, 0.012 * math.sin(j * math.pi / 5))
            for y in (0, -0.8)
            for j in range(10)
        ]
        pts.append((0, -1.0, 0))
        faces = [list(range(10))[::-1]]
        for j in range(10):
            k = (j + 1) % 10
            faces += [(j, k, k + 10, j + 10), (j + 10, k + 10, 20)]
    else:
        pts = [
            (x, y, z)
            for z in (-0.5, 0.5)
            for x, y in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
        ]
        faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    data = bpy.data.meshes.new(name)
    data.from_pydata(pts, [], faces)
    data.update()
    o = bpy.data.objects.new(name, data)
    s.collection.objects.link(o)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    o.data.materials.append(mat)
    o.rotation_mode = "QUATERNION"
    o.animation_data_create()
    return o


def solid(layer):
    dep = bpy.context.evaluated_depsgraph_get()
    for obj in layer:
        if obj.type != "MESH" or not obj.find_armature():
            continue
        p = ref.xyz(obj.evaluated_get(dep))
        yield (
            obj.name,
            BVHTree.FromPolygons(
                p.tolist(), [tuple(t.vertices) for t in obj.data.polygons], all_triangles=True
            ),
        )


def shoot(s, label, start, player):
    # The origin and direction are locked. The visual point on the fixed lane
    # is clipped to the surface only if the corresponding branch is a hit.
    if label == WALL:
        return Vector((0.096, -2.39975, 0.45))
    if label == Q:
        return Vector((0.096, -4.8, 0.45))
    at(s, 51)
    end = Vector((0.096, -CASES[label][0], 0.45))
    ray = (end - start).normalized()
    hits = []
    layers = list(solid(player))
    for n, body in layers:
        hit, normal, tri, d = body.ray_cast(start, ray)
        if hit is not None:
            hits.append((d, n, hit))
    if not hits:
        raise ValueError((label, "empty lane"))
    d, n, hit = min(hits)
    print(label, n, list(hit), flush=True)
    return hit - ray * 0.00028


def player_action(s, k, label):
    dist, yaw, old, dt = CASES[label]
    a = bpy.data.actions["Kael_" + old].copy()
    a.name = "R02_" + label
    a.use_fake_user = True
    for fc in a.fcurves:
        v = fc.evaluate(78)
        for pt in fc.keyframe_points:
            pt.co.x -= dt
            if label == WALL:
                pt.co.y = v
        fc.update()
    k.animation_data.action = a
    k.rotation_mode = "XYZ"
    k.rotation_euler.z = -math.pi / 2 if label == Q else math.radians(180 + yaw)
    return a


def component(f, label, name, tip, target):
    active = 51 <= f < 61.8
    length = 2.4 if label == WALL and f >= 51 else 4.8
    scale = (0.60, length, 0.12 if active else 0.03)
    pos = (0, -length * 0.5, 0.45)
    rot = Quaternion()
    if name.startswith("Guida"):
        pos = (0.294 if name == "Guida_D" else -0.294, -length * 0.5, 0.45)
        scale = (0.012, length, scale[-1])
    if f >= 61.8:
        scale = (0, 0, 0)
    if name == "Schermo":
        pos = (0, -2.50, 0.90)
        scale = (1, 0.20, 1.8) if label == WALL and f >= 51 else (0, 0, 0)
    if name == "Punta":
        base = tip
        aim = target - base
        rot = Vector((0, -1, 0)).rotation_difference(aim.normalized())
        out = smooth((f - 46) / 5)
        back = max(0, 1 - max(0, f - 51) / 10.8) ** 1.5
        gain = float(out * back)
        pos = base
        scale = (
            (min(1, 4 * gain), aim.length * gain, min(1, 4 * gain)) if 46 < f < 61.8 else (0, 0, 0)
        )
    return pos, rot, scale


def build():
    assert sha(H.parent / "Leech.blend") == BASE
    assert (
        sha(W / "Ram.blend") == "a1315fc44950a9795bebaedc5c57dd6e48fd3c38dd385556de8aa1a3de2b80bf"
    )
    assert sha(W / "Leech.glb") == m.DIGEST
    s, k = hero.load_pilot(W.parent / "Kael.glb")
    player = list(s.objects)
    for t in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(t)
    with bpy.data.libraries.load(str(H.parent / "Leech.blend")) as (_, lib):
        lib.objects = ["MortarLeech_Rig", "MortarLeech"]
        lib.actions = [m.TAKE]
    for o in lib.objects:
        s.collection.objects.link(o)
    with bpy.data.libraries.load(str(W / "Ram.blend")) as (_, lib):
        lib.actions = ["Kael_" + n for n in ["B_Vicino", "B_Passo", "B_Lontano", "Q_Lato"]]
    rig = s.objects["MortarLeech_Rig"]
    mesh = s.objects["MortarLeech"]
    for obj in player:
        obj.hide_viewport = obj.type == "MESH"
    c = bpy.data.objects.new("Giocatore", None)
    s.collection.objects.link(c)
    c.animation_data_create()
    for obj in player:
        if not obj.parent:
            obj.parent = c
    rig.animation_data.action = bpy.data.actions[m.TAKE]
    parts = ref.extract(ref.load(W / "Leech.glb"))[0]
    tip_ids = np.arange(parts["Filament point"].start, parts["Filament point"].stop)
    at(s, 51)
    dep = bpy.context.evaluated_depsgraph_get()
    tip = tip_ids[np.argmin(ref.xyz(mesh.evaluated_get(dep))[tip_ids, 1])]
    s["Filament_vertex"] = int(tip)
    times = sorted(set(list(range(46)) + [i / 10 for i in range(450, 631)] + list(range(64, 135))))
    tips = []
    for f in times:
        at(s, f)
        tips.append(Vector(mesh.evaluated_get(dep).data.vertices[tip].co))
    print("Tip", tip, list(tips[times.index(51)]), flush=True)
    for obj in player:
        obj.hide_viewport = False
    pieces = [
        make_piece(s, n, col)
        for n, col in zip(
            ELEMENTS,
            [
                (0.58, 0.22, 0.07),
                (0.84, 0.5, 0.13),
                (0.84, 0.5, 0.13),
                (1, 0.19, 0.04),
                (0.24, 0.27, 0.25),
            ],
        )
    ]
    keep = [m.TAKE]
    for label in CASES:
        keep.append(player_action(s, k, label).name)
        a = new("Giocatore_" + label)
        keep.append(a.name)
        ff = np.arange(1341) / 10
        insert(a, "", "location", ff, [track(label, f) for f in ff])
        c.animation_data.action = a
        end = shoot(s, label, tips[times.index(51)], player)
        for obj in pieces:
            a = new(obj.name + "_" + label)
            keep.append(a.name)
            seq = [component(f, label, obj.name, v, end) for f, v in zip(times, tips)]
            for j, kind in enumerate(["location", "rotation_quaternion", "scale"]):
                insert(a, "", kind, times, [t[j] for t in seq])
            if obj.name != "Punta":
                for fc in a.fcurves:
                    for p in fc.keyframe_points:
                        p.interpolation = "CONSTANT"
            obj.animation_data.action = a
    for a in list(bpy.data.actions):
        if a.name not in keep:
            bpy.data.actions.remove(a)
    for f, n in [
        (0, "Preavviso"),
        (39, "Q se laterale"),
        (46, "Raccordo visivo"),
        (51, "Colpo unico"),
        (62, "Recupero"),
        (134, "Nuovo controllo"),
    ]:
        s.timeline_markers.new(n, frame=f)
    s.frame_start = 0
    s.frame_end = 134
    rig.hide_set(True)
    k.hide_set(True)
    activate(s, B)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Lancia_Kael.blend"), compress=True)
    for o in player:
        if o != k:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
