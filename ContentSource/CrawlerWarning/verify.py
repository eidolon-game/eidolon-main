"""World space contacts for two separately bound models."""

import hashlib
import itertools
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import (
    END,
    HERE,
    PREVIOUS,
    STUDY,
    TAGS,
    WORK,
    insert_target,
    prepare,
    travel,
)


def xyz(obj, graph):
    verts = obj.evaluated_get(graph).data.vertices
    x = np.empty(len(verts) * 3, dtype="f")
    verts.foreach_get("co", x)
    return x.reshape(-1, 3).astype(float)


def faces(obj):
    return np.array([p.vertices[:] for p in obj.data.polygons])


def bvh(x, t):
    return BVHTree.FromPolygons(x.tolist(), t.tolist(), all_triangles=True)


def poses(rig, names):
    return np.array([rig.pose.bones[n].matrix for n in names])


def frame(scene, f):
    scene.frame_set(int(f), subframe=f % 1)


def check():
    src = HERE / "Warning.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src))
    rig = bpy.data.objects["CrawlerRig"]
    rig.hide_set(False)
    names = [b.name for b in rig.data.bones]
    assert len(names) == 22
    rest = np.array([b.matrix_local for b in rig.data.bones])
    assert rig.animation_data.action.name == STUDY
    assert all(
        "scale" not in c.data_path and c.data_path != "location"
        for c in rig.animation_data.action.fcurves
    )
    origin = []
    for i in range(4 * END + 1):
        frame(bpy.context.scene, i / 4)
        origin.append(poses(rig, names))
    s, rig = prepare(WORK / "input.glb")
    with bpy.data.libraries.load(str(src)) as (_, data):
        data.actions = [PREVIOUS, STUDY]
    assert np.array_equal(
        rest, np.array([rig.data.bones[n].matrix_local for n in names])
    )
    mesh = bpy.data.objects["Crawler"]
    fs = faces(mesh)
    matid = np.array([p.material_index for p in mesh.data.polygons])
    teeth = np.unique(fs[matid == 6])
    assert mesh.data.materials[6].name == "Worn tooth enamel"
    labels = np.array(
        [
            mesh.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
            for v in mesh.data.vertices
        ]
    )
    jaws = np.flatnonzero(np.char.startswith(labels, "jaw"))
    ref = np.array([v.co[:] for v in mesh.data.vertices])
    toes = [
        np.flatnonzero((labels == "foot" + tag) & (ref[:, 2] < 1e-4)) for tag in TAGS
    ]
    assert set(map(len, toes)) == {24}
    sections = []
    for tag in TAGS:
        indices = np.flatnonzero(
            np.isin(labels, ["upper" + tag, "shin" + tag, "foot" + tag])
        )
        sub = fs[np.isin(fs, indices).all(1)]
        sections.append((indices, np.searchsorted(indices, sub)))
    head_idx = np.flatnonzero(np.isin(labels, ["head", "jaw_1", "jaw_-1"]))
    triangles = fs[np.isin(fs, head_idx).all(1)]
    head_tri = np.searchsorted(head_idx, triangles)
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "rate_hz": 240,
        "bones": names,
        "enamel_vertices": len(teeth),
        "sole_vertices_per_foot": 24,
    }
    cache = {"names": names, "track": np.array([travel(f) for f in range(END + 1)])}
    target = insert_target(s)
    target.hide_set(False)
    kn = [b.name for b in target.data.bones]
    cache["Knames"] = kn
    rest_k = np.array([target.data.bones[n].matrix_local for n in kn])
    graph = bpy.context.evaluated_depsgraph_get()
    frame(s, 97)
    # Select the boot layers from both legs. Check their actual posed triangles.
    parts = []
    for m in s.objects:
        if m.type != "MESH" or m.find_armature() != target:
            continue
        v = xyz(m, graph)
        if v[:, 2].min() > 0.55:
            m.hide_viewport = True
            continue
        t = faces(m)
        t = t[v[t, 2].min(axis=1) < 0.55]
        parts.append((m, t))
    print("parts", [(p.name, len(t)) for p, t in parts], flush=True)
    info["target_triangles"] = {p.name: len(t) for p, t in parts}
    # The paired scene has a fixed target centre. The rig translates externally.
    skins = []
    support = []
    guard = bpy.data.objects["Kael | Guardolo"]
    low = np.flatnonzero(np.abs(np.array([v.co.z for v in guard.data.vertices])) < 1e-5)
    assert len(low) == 194
    maxreach = 0.0
    regions = [(obj, np.unique(t)) for obj, t in parts]
    for i in range(4 * END + 1):
        frame(s, i / 4)
        assert np.allclose(
            np.array(target.matrix_world),
            [[-1, 0, 0, 0], [0, -1, 0, -2.84], [0, 0, 1, 0], [0, 0, 0, 1]],
            atol=1e-6,
        )
        maxreach = max(
            maxreach, max(float(-xyz(obj, graph)[ids, 1].min()) for obj, ids in regions)
        )
        if i % 4:
            continue
        skins.append(poses(target, kn) @ np.linalg.inv(rest_k))
        support.append(xyz(guard, graph)[low])
    info["max_target_extension_m"] = maxreach
    assert maxreach < 0.24
    cache["K"] = np.array(skins).astype("f")
    support = np.array(support)
    info["kael_boot_drift_mm"] = float(
        np.max(np.linalg.norm(support[:, :, :2] - support[0, :, :2], axis=2)) * 1000
    )
    info["kael_max_sole_height_error_mm"] = float(abs(support[:, :, 2]).max() * 1000)
    # Explicitly evaluate deformed boot layers around the bite at 480 Hz.
    targets = {}
    for i in range(92 * 8, 102 * 8 + 1):
        f = i / 8
        frame(s, f)
        points = []
        polys = []
        materials = []
        offset = 0
        for obj, tris in parts:
            world = np.array(obj.evaluated_get(graph).matrix_world)
            p = xyz(obj, graph) @ world[:3, :3].T + world[:3, 3] + [0, 1.44, 0]
            assert p[:, 1].max() < -1.16 or p[tris, 1].max() < -1.16
            points.append(p)
            polys.append(tris + offset)
            materials.extend([obj.name] * len(tris))
            offset += len(p)
        targets[i] = (bvh(np.vstack(points), np.vstack(polys)), materials)
    for obj, _ in parts:
        obj.hide_viewport = True
    for mode, act in [("A", PREVIOUS), ("B", STUDY)]:
        rig.animation_data.action = bpy.data.actions[act]
        hit = []
        leg_hits = []
        head_hits = []
        head_low = []
        gaps = []
        caps = []
        heights = []
        soles = []
        mats = []
        clearances = []
        outside = 10.0
        for i in range(END * 8 + 1):
            if i % 2 and i not in targets:
                continue
            f = i / 8
            frame(s, f)
            p = xyz(mesh, graph)
            if i in targets:
                tree, layers = targets[i]
                # Minimum point-to-triangle distance from sampled enamel, not a 2D estimate.
                d, j, q, which = min(
                    (dist, int(j), pt, k)
                    for j in teeth
                    for pt, _, k, dist in [tree.find_nearest(p[j])]
                )
                gaps.append([f, round(1000 * d, 5)])
                front = fs[p[fs, 1].min(1) < -1.16]
                if len(front) and tree.overlap(bvh(p, front)):
                    hit.append(f)
                if f == 97:
                    contact = {
                        "layer": layers[which],
                        "vertex": j,
                        "tooth_m": p[j].round(7).tolist(),
                        "boot_m": np.array(q).round(7).tolist(),
                        "enamel_distance_mm": 1000 * d,
                    }
                    contact["first_touched_layer_at_extra_0_1mm"] = sorted(
                        {
                            layers[k]
                            for k, _ in tree.overlap(bvh(p - [0, 0.0001, 0], fs))
                        }
                    )
                    for shift in [-0.10, 0, 0.10]:
                        pp = p + [0, shift, 0]
                        num = len(tree.overlap(bvh(pp, fs)))
                        val = min(tree.find_nearest(x)[3] for x in pp[teeth])
                        clearances.append(
                            [round(140 + 100 * shift), num, round(val * 1000, 4)]
                        )
            else:
                # Kael's body lies well within a 25 cm forward half-space at the boots.
                outside = min(outside, float(p[:, 1].min() + 2.84 - travel(f) - 0.25))
            if i % 2:
                continue
            mats.append(poses(rig, names))
            soles.append(p[toes] - [0, travel(f), 0])
            heights.append(float(p[:, 2].min()))
            local = p[jaws] + [0, 2.84 - travel(f), 0]
            local[:, 2] -= np.clip(local[:, 2], 0.42, 1.5)
            caps.append(float(np.linalg.norm(local, axis=1).min() - 0.42))
            head_low.append(float(p[head_idx, 2].min()))
            if i % 2 == 0:
                head_tree = bvh(p[head_idx], head_tri)
                legs = [bvh(p[ids], tr) for ids, tr in sections]
                for j, leg in enumerate(legs):
                    pairs = head_tree.overlap(leg)
                    if pairs:
                        indices, tri = sections[j]
                        parts_by_bone = sorted(
                            {
                                str(b)
                                for b in labels[indices[tri[[v for _, v in pairs], 0]]]
                            }
                        )
                        head_hits.append([f, TAGS[j], len(pairs), parts_by_bone])
                for j, k in itertools.combinations(range(6), 2):
                    if legs[j].overlap(legs[k]):
                        leg_hits.append([f, TAGS[j], TAGS[k]])
        mats = np.array(mats)
        assert np.isfinite(mats).all()
        skin = mats @ np.linalg.inv(rest)
        feet = np.array(soles)
        low = feet[:, :, :, 2].min(2) < 0.0005
        windows = {}
        for j, tag in enumerate(TAGS):
            spans = []
            for a, b in np.flatnonzero(np.diff(np.r_[False, low[:, j], False])).reshape(
                -1, 2
            ):
                block = feet[a:b, j]
                drift = float(
                    1000
                    * np.linalg.norm(block[:, :, :2] - block[0, :, :2], axis=2).max()
                )
                spans.append([a / 4, (b - 1) / 4, round(drift, 5)])
            windows[tag] = spans
        thorax = (skin[:, names.index("root")] @ [0, 0.03, 0.38, 1])[:, :3]
        margins = []
        for i, stance in enumerate(low):
            footprint = feet[i, stance, :, :2].mean(1) + [0, travel(i / 4)]
            eq = ConvexHull(footprint).equations
            margins.append(float(-1000 * (eq @ np.r_[thorax[i, :2], 1]).max()))
        cache[mode] = skin[::4].astype("f")
        cache[mode + "body"] = thorax[::4]
        cache[mode + "feet"] = feet[::4].mean(2)
        cache[mode + "capsule"] = np.array(caps)[::4]
        cache[mode + "gap"] = np.array(gaps)[::8, 1]
        negative = np.flatnonzero(np.array(caps) < 0)
        stat = info[mode] = {
            "impact": contact,
            "enamel_by_frame_mm": gaps,
            "nearest_frame": min(gaps, key=lambda x: x[1])[0],
            "boot_overlaps_480hz": hit,
            "other_frame_clearance_to_25cm_plane_mm": 1000 * outside,
            "separation_cm_triangle_intersections_enamel_gap_mm": clearances,
            "capsule_first_negative_f": negative[0] / 4 if len(negative) else None,
            "capsule_at_impact_mm": caps[388] * 1000,
            "support_frames_and_xy_drift_mm": windows,
            "max_support_drift_mm": max(t[-1] for row in windows.values() for t in row),
            "min_support": int(low.sum(1).min()),
            "min_z_mm": 1000 * min(heights),
            "leg_hits": leg_hits,
            "head_jaws_vs_leg_hits": head_hits,
            "minimum_head_jaws_height_mm": 1000 * min(head_low),
            "minimum_head_jaws_warning_mm": 1000 * min(head_low[66 * 4 : 93 * 4]),
            "bvh_hz": {"full": 240},
            "thorax_margin_mm": min(margins),
            "thorax_min_f": margins.index(min(margins)) / 4,
            "thorax_cm": {
                str(i): (100 * thorax[i * 4]).round(4).tolist()
                for i in (
                    64,
                    73,
                    79,
                    85,
                    91,
                    95,
                    96,
                    97,
                    98,
                    100,
                    106,
                    115,
                    124,
                    133,
                    142,
                    172,
                )
            },
            "loop_delta": float(abs(mats[64:129] - mats[128:193]).max()),
            "end_delta": float(abs(mats[256] - mats[-1]).max()),
        }
        if mode == "A":
            first = mats
            thorax_a = thorax
            feet_a = feet
        if mode == "B":
            untouched = [
                j
                for j in range(len(mats))
                if not (12 < j < 204 or 264 < j < 372 or 460 < j < 508)
            ]
            stat["unchanged_ranges_max_matrix_delta"] = float(
                abs(mats[untouched] - first[untouched]).max()
            )
            # Outside the windup, only the head chain and the two front knees may change.
            locked = [
                k
                for k, n in enumerate(names)
                if n
                not in {
                    "head",
                    "jaw_1",
                    "jaw_-1",
                    "upper_1_0",
                    "upper_-1_0",
                    "shin_1_0",
                    "shin_-1_0",
                }
            ]
            diff = (mats - first)[np.r_[0:265, 372 : len(mats)]]
            stat["locked_bones_max_matrix_delta"] = float(abs(diff[:, locked]).max())
            stat["max_change_to_foot_vertices_mm"] = float(
                1000 * np.linalg.norm(feet - feet_a, axis=-1).max()
            )
            stat["max_change_to_thorax_marker_mm"] = float(
                1000 * np.linalg.norm(thorax - thorax_a, axis=-1).max()
            )
            stat["peak_angular_step_deg_240hz"] = {}
            for name in ("root", "head", "jaw_1", "upper_1_0", "upper_-1_0"):
                r = skin[264:373, names.index(name), :3, :3]
                deg = np.degrees(
                    np.arccos(
                        np.clip(
                            (np.einsum("ijk,ijk->i", r[1:], r[:-1]) - 1) * 0.5,
                            -1.0,
                            1.0,
                        )
                    )
                )
                stat["peak_angular_step_deg_240hz"][name] = [
                    round(float(deg.max()), 5),
                    66 + int(deg.argmax()) / 4,
                ]
            stat["reload_error"] = float(abs(mats - origin).max())
            stat["approach_head_max_step_deg_240hz"] = float(
                np.degrees(
                    np.arccos(
                        np.clip(
                            (
                                np.einsum(
                                    "ijk,ijk->i",
                                    skin[1:257, names.index("head"), :3, :3],
                                    skin[:256, names.index("head"), :3, :3],
                                )
                                - 1
                            )
                            * 0.5,
                            -1,
                            1,
                        )
                    )
                ).max()
            )
        print(
            mode,
            [
                (k, v)
                if k not in ("leg_hits", "head_jaws_vs_leg_hits")
                else (k, len(v), v[:3])
                for k, v in stat.items()
                if k
                not in [
                    "support_frames_and_xy_drift_mm",
                    "enamel_by_frame_mm",
                    "thorax_cm",
                ]
            ],
            flush=True,
        )
    # Compare the two possible 30 Hz phases against the same continuous action.
    stat["sampling_30hz_min_frame_mm"] = {
        label: min(
            (row for row in stat["enamel_by_frame_mm"] if row[0] % 2 == phase),
            key=lambda v: v[1],
        )
        for phase, label in enumerate(("even", "odd"))
    }
    for obj in s.objects:
        if obj.type == "MESH" and obj.find_armature() == target:
            obj.hide_viewport = False
    rig.location.y = -travel(97)
    frame(s, 97)
    tooth = (
        mesh.matrix_world
        @ mesh.evaluated_get(graph).data.vertices[stat["impact"]["vertex"]].co
    )
    visible = stat["impact"]["camera_first_surface"] = {}
    for label, coords in [
        ("game", (0.45, -6.34, 1.56)),
        ("close", (-2.68, -2.28, 0.84)),
    ]:
        eye = Vector(coords)
        ok, point, _, idx, obj, _ = s.ray_cast(graph, eye, tooth - eye)
        assert ok
        visible[label] = {
            "camera_m": coords,
            "first_mesh": obj.name,
            "triangle": idx,
            "distance_to_tooth_mm": round(1000 * (point - tooth).length, 4),
        }
    assert visible["game"]["first_mesh"].startswith("Kael")
    assert visible["close"]["first_mesh"] == "Crawler"
    np.savez(WORK / "poses.npz", **cache)
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    assert stat["nearest_frame"] == 97 and stat["impact"]["enamel_distance_mm"] < 0.1
    assert all(
        not info[m]["boot_overlaps_480hz"]
        and info[m]["other_frame_clearance_to_25cm_plane_mm"] > 0
        for m in "AB"
    )
    assert not leg_hits
    assert not head_hits
    assert stat["unchanged_ranges_max_matrix_delta"] < 1e-5
    assert stat["max_change_to_foot_vertices_mm"] < 0.05
    assert stat["max_change_to_thorax_marker_mm"] < 0.05
    assert (
        abs(
            info["A"]["impact"]["enamel_distance_mm"]
            - stat["impact"]["enamel_distance_mm"]
        )
        < 0.01
    )
    assert stat["min_support"] >= 3 and stat["thorax_margin_mm"] > 0
    assert stat["max_support_drift_mm"] < 0.5 and stat["min_z_mm"] > -0.5
    assert stat["loop_delta"] < 1e-4 and stat["end_delta"] < 1e-4
    assert stat["reload_error"] < 1e-5 and stat["locked_bones_max_matrix_delta"] < 1e-4
    assert info["kael_boot_drift_mm"] < 0.5


if __name__ == "__main__":
    check()
