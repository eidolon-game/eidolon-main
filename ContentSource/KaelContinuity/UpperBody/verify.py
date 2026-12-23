"""Rebind to a fresh R02, compare skeletal channels, and sample the skinned surfaces."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motion as m

SOURCE = m.HERE / "KaelArms.blend"
ref = m.prior()


def coords(obj):
    v = np.empty(3 * len(obj.data.vertices), dtype="f")
    obj.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def split(body):
    groups = {}
    for name in (
        "Oliva",
        "Lino",
        "Costa tinta",
        "Cuoio",
        "Pelle ingrassata",
        "Panno",
        "Ottone",
        "Spalle",
    ):
        o = body["Kael | " + name]
        v = coords(o)
        tri = np.array([p.vertices[:] for p in o.data.polygons])
        x, _y, z = v[tri].mean(1).T

        def part(key, mask, tri=tri, o=o):
            ids, remap = np.unique(tri[mask].ravel(), return_inverse=True)
            groups[key] = (o, ids, remap.reshape(-1, 3).tolist())

        if name == "Oliva":
            for k, s in zip([1, -1], "LR"):
                part("hand" + s, (k * x > 0.26) & (z < 0.92))
                part("face" + s, (k * x >= 0) & (z > 1.45))
                # Separate distal digits (beyond the web) from one another and the palm.
                label = np.full(len(v), -1)
                ids, _, _, w = list(m.skin(v))[int(k < 0)]
                label[ids] = np.where(w[:, 0] > 0.4, -1, w[:, 1:].argmax(1) // 3)
                for i, d in enumerate(m.LANDMARKS):
                    part(
                        d + s,
                        (label[tri] == i).all(1) & (z < (0.837 if i == 0 else 0.78)),
                    )
                part(
                    "palm" + s,
                    (k * x > 0.26)
                    & (z < 0.91)
                    & (z > 0.814)
                    & (label[tri] != 0).all(1),
                )
        elif name in ["Lino", "Costa tinta", "Cuoio"]:
            for k, s in zip([1, -1], "LR"):
                part(name + s, (x * k > 0.26) & (z < 1.135))
            part(name, (abs(x) < 0.197) & (z > 0.79))
        else:
            part(name, (z > 0.52) & ((abs(x) < 0.225) if name == "Ottone" else True))
    return {k: v for k, v in groups.items() if len(v[1])}


def hits(scene, rig, step=4):
    groups = split(scene.objects)
    print("triangles", {k: len(v[-1]) for k, v in groups.items()}, flush=True)
    for obj in scene.objects:
        obj.hide_viewport = obj != rig and obj not in [v[0] for v in groups.values()]
    graph = bpy.context.evaluated_depsgraph_get()
    pairs = []
    for side in "LR":
        hand = ["hand" + side]
        cuff = [
            k + side for k in ("Lino", "Costa tinta", "Cuoio") if k + side in groups
        ]
        body = [
            k
            for k in (
                "Panno",
                "Pelle ingrassata",
                "Lino",
                "Cuoio",
                "Costa tinta",
                "Ottone",
                "Spalle",
                "faceL",
                "faceR",
            )
            if k in groups
        ]
        pairs.extend([(a, b) for a in hand + cuff for b in body])
        finger = [d + side for d in m.LANDMARKS] + ["palm" + side]
        pairs.extend([(a, b) for i, a in enumerate(finger) for b in finger[i + 1 :]])
    pairs.append(("handL", "handR"))
    strikes = {}
    for i in range(0, 8 * ref.END + 1, step):
        scene.frame_set(i // 8, subframe=i % 8 / 8)
        xyz = {}
        bounds = {}
        trees = {}

        def mesh(key, bounds=bounds, xyz=xyz):
            if key not in bounds:
                o, ids, faces = groups[key]
                if o.name not in xyz:
                    xyz[o.name] = coords(o.evaluated_get(graph))
                v = xyz[o.name][ids]
                bounds[key] = (v.min(0), v.max(0), v, faces)
            return bounds[key]

        def bvh(key, trees=trees, mesh=mesh):
            if key not in trees:
                _, _, v, faces = mesh(key)
                trees[key] = BVHTree.FromPolygons(v.tolist(), faces, all_triangles=True)
            return trees[key]

        for a, b in pairs:
            lo, hi, _, _ = mesh(a)
            low, high, _, _ = mesh(b)
            if (hi < low).any() or (high < lo).any():
                continue
            n = len(bvh(a).overlap(bvh(b)))
            if n:
                strikes.setdefault(a + " / " + b, []).append([i / 8, n])
        if i % 240 == 0:
            print(
                "frame",
                i / 8,
                {k: [v[0], v[-1]] for k, v in strikes.items()},
                flush=True,
            )
    print("hits", {k: [v[0], v[-1], len(v)] for k, v in strikes.items()}, flush=True)
    return {
        "hz": 480 // step,
        "triangles": {k: len(v[-1]) for k, v in groups.items()},
        "pairs": [a + " / " + b for a, b in pairs],
        "intersections": strikes,
    }


def bind(path):
    scene, r = ref.load_pilot(path)
    m.add_digits(r)
    with bpy.data.libraries.load(str(SOURCE)) as (_, data):
        data.actions = [m.A, m.B]
    r.animation_data.action = bpy.data.actions[m.B]
    return scene, r


def take(scene, rig, action, names, sole=None, check_hand=False, step=1):
    rig.animation_data.action = bpy.data.actions[action]
    skin = scene.objects.get("Kael | Oliva") if check_hand else None
    for o in scene.objects:
        o.hide_viewport = o not in (rig, sole, skin)
    graph = bpy.context.evaluated_depsgraph_get()
    if sole:
        v = coords(sole)
        ids = np.array(
            [np.flatnonzero((k * v[:, 0] > 0) & (abs(v[:, 2]) < 1e-5)) for k in (1, -1)]
        )
        assert ids.shape == (2, 97)
    mats = []
    feet = []
    palms = []
    if check_hand:
        points = coords(skin)
        hands = list(m.skin(points))
        probes = np.concatenate([ids_ for ids_, _, _, _ in hands])
        inv = np.linalg.inv(np.array([rig.data.bones[n].matrix_local for n in names]))
        weights = np.zeros((len(probes), len(names)))
        for offset, (_, _, bones, w) in enumerate(hands):
            weights[
                offset * len(w) : (offset + 1) * len(w), [names.index(a) for a in bones]
            ] = w
        xyz = np.c_[points[probes], np.ones(len(probes))]
    for i in range(0, 8 * ref.END + 1, step):
        scene.frame_set(i // 8, subframe=i % 8 / 8)
        mat = np.array([rig.pose.bones[n].matrix for n in names])
        mats.append(mat)
        if sole:
            d, z, _ = ref.track(i / 8)
            feet.append(coords(sole.evaluated_get(graph))[ids] + [0, -d, z])
        if check_hand and i % 8 == 0:
            real = coords(skin.evaluated_get(graph))[probes]
            predicted = np.einsum(
                "nij,vn,vj->vi", mat @ inv, weights, xyz, optimize=True
            )
            palms.append(
                float(np.linalg.norm(predicted[:, :3] - real, axis=1).max() * 1000)
            )
    return np.stack(mats), np.array(feet), max(palms, default=None)


def channels(a, keep):
    out = {}
    for fc in a.fcurves:
        if fc.data_path.split('"')[1] not in keep:
            continue
        assert all(k.interpolation == "LINEAR" for k in fc.keyframe_points)
        out[fc.data_path, fc.array_index] = [tuple(k.co) for k in fc.keyframe_points]
    return out


def delta(a, b):
    return float(abs(a - b).max())


def main(path, work):
    assert hashlib.sha256(m.ORIGINAL.read_bytes()).hexdigest() == m.DIGEST
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False)
    rig = bpy.data.objects["Kael"]
    scene = bpy.context.scene
    names = [b.name for b in rig.data.bones]
    assert len(names) == 47
    rest = np.array([b.matrix_local for b in rig.data.bones])
    bottom = ["Root", "Pelvis", "Spine"] + [
        n + "." + side for side in "LR" for n in ("Thigh", "Shin", "Foot")
    ]
    lower = [names.index(n) for n in bottom]
    assert scene.render.fps == 60 and scene.frame_start == 0 and scene.frame_end == 168
    assert {mk.frame: mk.name for mk in scene.timeline_markers} == ref.MARKS
    with bpy.data.libraries.load(str(m.ORIGINAL)) as (_, data):
        data.actions = [ref.TAKE]
    base = bpy.data.actions[ref.TAKE]
    original = list(
        dict.fromkeys(fc.data_path.split('"')[1] for fc in base.fcurves)
    ) + ["Root"]
    assert len(original) == 17
    assert channels(bpy.data.actions[m.A], original) == channels(base, original)
    old = channels(base, bottom)
    for key in [m.PORTABLE, m.B]:
        assert channels(bpy.data.actions[key], bottom) == old
        assert all(
            "scale" not in fc.data_path and "Root" not in fc.data_path
            for fc in bpy.data.actions[key].fcurves
        )
    assert channels(bpy.data.actions[m.PORTABLE], original) == channels(
        bpy.data.actions[m.B], original
    )
    reference = take(scene, rig, m.B, names)[0]
    assert np.isfinite(reference).all()
    info = {
        "blender": bpy.app.version_string,
        "base_sha256": m.DIGEST,
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "bones": names,
        "unchanged_bones": bottom,
        "identical_lower_curves": len(old),
        "identical_lower_keys": sum(map(len, old.values())),
        "original_channels_A": len(base.fcurves),
        "rig_and_sole_hz": 480,
        "samples": len(reference),
        "sole_vertices_per_side": 97,
        "cycle_max_matrix_error": delta(reference[:289], reference[288:577]),
    }
    # Direct transfer of the independent, non-finger action onto the unmodified pilot.
    scene, rig = ref.load_pilot(path)
    assert len(rig.data.bones) == 17
    idx = [names.index(n) for n in original]
    assert np.array_equal(
        rest[idx], np.array([rig.data.bones[n].matrix_local for n in original])
    )
    with bpy.data.libraries.load(str(SOURCE)) as (_, data):
        data.actions = [m.PORTABLE]
    portable = take(scene, rig, m.PORTABLE, original)[0]
    info["portable_17_rebind_error"] = delta(portable, reference[:, idx])
    scene, rig = bind(path)
    assert np.array_equal(
        rest, np.array([rig.data.bones[n].matrix_local for n in names])
    )
    sole = scene.objects["Kael | Guardolo"]
    a, fa, _ = take(scene, rig, m.A, names, sole)
    b, fb, err = take(scene, rig, m.B, names, sole, True)
    info.update(
        reimport_max_matrix_error=delta(b, reference),
        lower_max_matrix_error=delta(a[:, lower], b[:, lower]),
        sole_max_position_delta_mm=1000 * delta(fa, fb),
        idle_original_matrix_error=delta(a[162 * 8 :, idx], b[162 * 8 :, idx]),
        relaxed_fingers_hold_error=delta(b[162 * 8 :], b[-1]),
        hand_skinning_max_error_mm_at_60hz=err,
    )
    inv = np.linalg.inv(rest)
    cache = {"names": names, "track": np.array([ref.track(f) for f in range(169)])}
    for label, anim, feet in [("A", a, fa), ("B", b, fb)]:
        cache[label] = anim[::8] @ inv
        cache[label + "xyz"] = anim[::8, :, :3, 3]
        cache[label + "feet"] = feet[::8]

        def pos(bone, anim=anim):
            return anim[:, names.index(bone), :3, 3]

        def rel(bone, anim=anim):
            i = names.index(bone)
            return (anim[:, i] @ inv[i])[:, :3, :3]

        def flex(j):
            # Remove accumulated float scale before measuring rotations near zero.
            u, _, vt = np.linalg.svd(j)
            j = u @ vt
            angle = np.arccos(
                np.clip(
                    ((j.transpose(0, 2, 1) @ j[0]).trace(axis1=1, axis2=2) - 1) / 2,
                    -1,
                    1,
                )
            )
            return round(float(np.degrees(angle.max())), 3)

        measures = {}
        for s in "LR":
            fore = rel("Forearm." + s)
            wrist = rel("Hand." + s)
            digit = rel("Middle2." + s)
            palm = pos("Hand." + s)
            delta_shoulder = 100 * (pos("Arm.L")[:, 2] - pos("Arm.R")[:, 2])
            measures[s] = {
                "run_wrist_from_first_pose_deg": flex(
                    (fore.transpose(0, 2, 1) @ wrist)[:577]
                ),
                "wrist_rotation_from_first_pose_deg": flex(
                    fore.transpose(0, 2, 1) @ wrist
                ),
                "middle_phalanx_rotation_from_first_pose_deg": flex(
                    wrist.transpose(0, 2, 1) @ digit
                ),
                "peak_wrist_step_at_60hz_cm": round(
                    float(
                        np.linalg.norm(np.diff(palm[::8], axis=0), axis=1).max() * 100
                    ),
                    3,
                ),
            }
        info[label] = {
            "arms": measures,
            "shoulder_height_difference_range_cm": [
                round(float(g(delta_shoulder)), 3) for g in (min, max)
            ],
        }
    print("rig", info, flush=True)
    assert (
        max(
            info[k]
            for k in (
                "portable_17_rebind_error",
                "reimport_max_matrix_error",
                "lower_max_matrix_error",
                "cycle_max_matrix_error",
                "idle_original_matrix_error",
                "relaxed_fingers_hold_error",
            )
        )
        < 1e-5
    )
    assert info["sole_max_position_delta_mm"] < 0.001 and err < 0.005
    np.savez(work / "poses.npz", **cache)
    info["B"]["surface_test"] = hits(scene, rig, 4)
    assert not info["B"]["surface_test"]["intersections"]
    # Reopen the local copy with the complete mesh and evaluate both actions.
    body = work / "KaelArms_R02.blend"
    if body.exists():
        bpy.ops.wm.open_mainfile(filepath=str(body), load_ui=False)
        scene = bpy.context.scene
        rig = scene.objects["Kael"]
        assert rig.animation_data.action.name == m.B and all(
            t.mute for t in rig.animation_data.nla_tracks
        )
        assert (
            len(
                [
                    o
                    for o in scene.objects
                    if o.type == "MESH" and o.find_armature() == rig
                ]
            )
            == 17
        )
        errors = {}
        for name, expected in [(m.A, a), (m.B, b)]:
            observed, _, difference = take(
                scene, rig, name, names, check_hand=True, step=8
            )
            errors[name] = {
                "matrix_delta": delta(observed, expected[::8]),
                "hand_delta_mm": difference,
            }
            assert errors[name]["matrix_delta"] < 1e-5 and difference < 0.005
        info["local_reopen_60hz"] = errors
    (m.HERE / "proof/checks.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[-2:]))
