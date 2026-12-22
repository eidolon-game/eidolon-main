"""Derivative of Mantis C. Add only the body and six support chains to the seven original joints."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
DIGEST = "b79c215a9381a3c0181949a5e2c3550ee2351a6bb596f5ba0278f191cf54d2cf"
TAKE = "B_Mantis_DiveMiss"
LIFT = 57
LAND = LIFT + 0.42 * 60
READY = LAND + 2.10 * 60
END = 212
PIVOT = Vector((0, 0.185, 0.67))
SIDES = [(-1, "L"), (1, "R")]
CHAINS = [label + str(i + 1) for _, label in SIDES for i in range(3)]


def path(f):
    """Sprint distance and visual ground datum for a level, axial miss."""
    travel = 4.8 * min(1, max(0, (f - LIFT) / (LAND - LIFT)))
    drop = max(0, (travel - 1.65) / (4.8 - 1.65))
    return travel, 1.8 * (1 - drop)


def read(work):
    src = work / "Mantis.glb"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == DIGEST
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(src), bone_heuristic="BLENDER")
    rig = bpy.data.objects["Mantid"]
    mesh = bpy.data.objects["Mantis18"]
    assert len(mesh.data.polygons) == 53928 and len(mesh.data.vertices) == 33249
    assert len(rig.data.bones) == 7
    rig.animation_data.use_nla = False
    (act,) = bpy.data.actions
    assert act.name.startswith("Mantis18_Lower_095")
    rig.animation_data.action = act
    s.frame_set(0)
    return s, rig, mesh, act


def chain(side, i):
    # Same pivots as Studio/Tools/scripts/creatures/make_lintel_mantis.py.
    return (
        Vector((side * 0.146, 0.091 + i * 0.161, 0.814 - i * 0.126)),
        Vector((side * (0.55 + i * 0.018), 0.007 + i * 0.155, 0.613 - i * 0.072)),
        Vector((side * (0.705 - i * 0.042), -0.410 + i * 0.535, 0.051)),
    )


def partition(mesh):
    xyz = np.array([v.co[:] for v in mesh.data.vertices])
    uniq, index = np.unique(np.round(xyz, 6), axis=0, return_inverse=True)
    edge = index[np.array([e.vertices[:] for e in mesh.data.edges])]
    n, comp = connected_components(
        coo_matrix((np.ones(len(edge)), edge.T), shape=(len(uniq), len(uniq))),
        directed=False,
    )
    assert n == 83
    groups = comp[index]
    mid = np.array(
        [(xyz[groups == j].min(0) + xyz[groups == j].max(0)) * 0.5 for j in range(n)]
    )
    parts = {}
    chosen = set()
    for side, label in SIDES:
        for i in range(3):
            hip, knee, foot = chain(side, i)
            stem = label + str(i + 1)
            for name, point, count in [
                ("Femur", (hip + knee) * 0.5, None),
                ("Femur", knee, 1565),
                ("Shin", (knee + foot) * 0.5, None),
                ("Toe", foot, 66),
            ]:
                delta = np.linalg.norm(mid - np.array(point), axis=1)
                j = delta.argmin()
                assert j not in chosen and delta[j] < 0.047, (j, stem, name, delta[j])
                ids = np.flatnonzero(groups == j).tolist()
                assert count is None or count == len(ids)
                chosen.add(j)
                parts.setdefault(name + "_" + stem, []).extend(ids)
    assert len(chosen) == 24
    return parts


def upgrade(rig, mesh):
    parts = partition(mesh)
    original = {b.name: np.array(b.matrix_local) for b in rig.data.bones}
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ed = rig.data.edit_bones

    def bone(name, point, parent):
        b = ed.new(name)
        b.head = point
        b.tail = point + Vector((0, 0.1, 0))
        b.parent = ed[parent]

    bone("Thorax", PIVOT, "Root")
    for side, label in SIDES:
        for i in range(3):
            stem = label + str(i + 1)
            parent = "Thorax"
            for part, point in zip(["Femur", "Shin", "Toe"], chain(side, i)):
                name = part + "_" + stem
                bone(name, point, parent)
                parent = name
    bpy.ops.object.mode_set(mode="OBJECT")
    assert all(
        np.allclose(m, rig.data.bones[n].matrix_local, atol=1e-6)
        for n, m in original.items()
    )
    root = mesh.vertex_groups["Root"]
    used = {j for block in parts.values() for j in block}
    ids = {
        v.index
        for v in mesh.data.vertices
        if any(g.group == root.index and g.weight > 0.999 for g in v.groups)
    }
    assert used <= ids
    parts["Thorax"] = sorted(ids - used)
    root.remove(sorted(ids))
    for name, subset in parts.items():
        mesh.vertex_groups.new(name=name).add(subset, 1, "REPLACE")
    assert len(rig.data.bones) == 26
    bpy.context.view_layer.update()


def smooth(t):
    x = min(1.0, max(0.0, t))
    return x * x * (3 - 2 * x)


# Frame, forward and vertical body shift, pitch, roll, extra sweep of upper arms.
keys = np.array(
    [
        [0, 0, 0, 0, 0, 0],
        [46, 0, 0, 0, 0, 0],
        [52, -0.065, -0.127, 9, 0, 0],
        [55, -0.036, -0.077, 11, 0, 0],
        [57, 0.008, 0.001, 14, 0, -1],
        [60, 0.032, 0.105, 18, 1, -3],
        [64, 0.045, 0.147, 21, 2, -4],
        [66, 0.051, 0.131, 21, 2, -4],
        [72, 0.064, 0.125, 22, 1, -2],
        [78, 0.025, 0.085, 18, 0, 0],
        [82.2, -0.01, -0.012, 13, 0, 0],
        [86, 0.088, -0.187, 21, -4, 4],
        [89, 0.095, -0.242, 24, -5, 9],
        [94, 0.056, -0.192, 21, -3, 15],
        [105, 0.038, -0.153, 17, 1, 18],
        [118, 0.046, -0.175, 19, 2, 16],
        [139, 0.025, -0.143, 16, -1, 17],
        [159, -0.008, -0.099, 13, -2, 14],
        [178, -0.042, -0.067, 8, 1, 8],
        [194, -0.017, -0.016, 3, 0, 1],
        [206, 0, 0, 0, 0, 0],
        [212, 0, 0, 0, 0, 0],
    ]
)
curve = PchipInterpolator(keys[:, 0], keys[:, 1:], axis=0)


def rot(axis, angle):
    return Quaternion(Vector(axis), math.radians(angle))


def solve(hip, foot, old, spread):
    p, k, e = old
    u, v = k - p, e - k
    axis = foot - hip
    d = axis.length
    norm = axis.normalized()
    pole0 = u - (e - p).normalized() * u.dot((e - p).normalized())
    # Open a forward lane for each leading knee under compression.
    pole0.y -= spread * pole0.length
    pole = (pole0 - norm * pole0.dot(norm)).normalized()
    along = (u.length_squared - v.length_squared + d * d) / (2 * d)
    if abs(along) >= u.length:
        raise ValueError((d, u.length + v.length))
    knee = hip + norm * along + pole * math.sqrt(u.length_squared - along * along)
    return u.rotation_difference(knee - hip), v.rotation_difference(foot - knee)


def pose(f, s, rig, old):
    # Action recovery follows the existing folding mechanism in reverse.
    at = min(57, f) * (1 - smooth((f - 154) / 52))
    s.frame_set(int(at), subframe=at % 1)
    q = {n: rig.pose.bones[n].rotation_quaternion.copy() for n in old if n != "Root"}
    forward, z, pitch, roll, sweep = curve(f)

    # Integrate a short ramp around the instantaneous change in horizontal speed.
    def edge(c):
        return 4.8 / 0.42 / 4 * 0.018 * max(0, 1 - abs(f - c) / 1.08) ** 2

    delta = Vector((-0.0038 * roll, -forward - edge(LIFT) + edge(LAND), z))
    shell = rot((0, 1, 0), roll) @ rot((1, 0, 0), pitch)
    q["Thorax"] = shell
    loc = {"Thorax": delta}
    for side, label in SIDES:
        upper = "Upper_" + label
        base = rig.data.bones[upper].head_local
        loc[upper] = PIVOT + delta + shell @ (base - PIVOT) - base
        q[upper] = shell @ rot((0, 0, 1), side * sweep) @ q[upper]
        for i in range(3):
            stem = label + str(i + 1)
            rest = chain(side, i)
            hip = PIVOT + delta + shell @ (rest[0] - PIVOT)
            start = LIFT - [4, 2, 0][i]
            end = LAND + [0, 1.6, 3.8][i]
            u = min(1.0, max(0.0, (f - start) / (end - start)))
            air = math.sin(math.pi * u)
            tuck = air**1.45
            foot = rest[-1] + Vector(
                (
                    -side * [0.083, 0.095, 0.074][i] * tuck,
                    [0.117, 0.106, 0.017][i] * tuck
                    + 0.065 * math.sin(2 * math.pi * u) * air,
                    [0.35, 0.32, 0.27][i] * tuck,
                )
            )
            try:
                thigh, shin = solve(
                    hip, foot, rest, 0.68 * smooth(pitch / 20) if i == 0 else 0
                )
            except ValueError as ex:
                raise ValueError((f, stem, ex)) from ex
            q["Femur_" + stem] = shell.inverted() @ thigh
            q["Shin_" + stem] = thigh.inverted() @ shin
            q["Toe_" + stem] = shin.inverted() @ rot((1, 0, 0), -24 * tuck)
    return q, loc


def build(work):
    s, rig, mesh, act = read(work)
    old = [b.name for b in rig.data.bones]
    upgrade(rig, mesh)
    frames = []
    for i in range(END * 5 + 1):
        f = i / 5
        if i % 5 and not 46 < f < 110:
            continue
        frames.append((f, *pose(f, s, rig, old)))
    for track in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(track)
    act.use_fake_user = True
    rig.animation_data.action = bpy.data.actions.new(TAKE)
    prior = {}
    for f, q, loc in frames:
        for name, value in q.items():
            b = rig.pose.bones[name]
            b.rotation_mode = "QUATERNION"
            if name in prior:
                value.make_compatible(prior[name])
            prior[name] = value.copy()
            b.rotation_quaternion = value
            b.keyframe_insert("rotation_quaternion", frame=f, group=name)
            if name in loc:
                b.location = loc[name]
                b.keyframe_insert("location", frame=f, group=name)
    for fc in rig.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    for f, tag in [
        (0, "Lower blades"),
        (46, "Brace"),
        (57, "Dive"),
        (66, "Descent"),
        (83, "Ground"),
        (89, "Exposed back"),
        (209, "Ready after miss"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    s.frame_set(0)
    rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Mantis.blend"), compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[-1]).resolve())
