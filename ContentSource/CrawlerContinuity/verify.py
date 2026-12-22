"""Rebind B after a clean import and measure A/B in world space at 240 Hz."""

import itertools
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import CONTACT, END, HERE, STUDY, TAGS, prepare, source, travel


def coords(obj, graph):
    verts = obj.evaluated_get(graph).data.vertices
    v = np.empty(3 * len(verts), dtype="f")
    verts.foreach_get("co", v)
    return v.reshape(-1, 3).astype(float)


def check(full):
    bpy.ops.wm.open_mainfile(filepath=str(HERE / "Crawler.blend"))
    rig = bpy.data.objects["CrawlerRig"]
    rig.hide_set(False)
    names = [b.name for b in rig.data.bones]
    ref = np.array([b.matrix_local for b in rig.data.bones])
    original = []
    for i in range(END * 2 + 1):
        bpy.context.scene.frame_set(i // 2, subframe=i % 2 / 2)
        original.append(np.array([rig.pose.bones[n].matrix for n in names]))
    scene, rig = prepare(full)
    obj = bpy.data.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()
    with bpy.data.libraries.load(str(HERE / "Crawler.blend")) as (_, data):
        data.actions = [STUDY]
    assert np.array_equal(
        ref, np.array([rig.data.bones[n].matrix_local for n in names])
    )
    assert len(obj.data.vertices) == 23829
    v0 = np.array([v.co[:] for v in obj.data.vertices])
    labels = np.array(
        [
            obj.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
            for v in obj.data.vertices
        ]
    )
    faces = np.array([t.vertices[:] for t in obj.data.polygons])
    teeth = np.unique(
        faces[[i for i, t in enumerate(obj.data.polygons) if t.material_index == 6]]
    )
    jaws = np.flatnonzero(np.char.startswith(labels, "jaw"))
    toes = [
        np.flatnonzero((labels == "foot" + tag) & (v0[:, 2] < 1e-4)) for tag in TAGS
    ]
    sections = []
    for tag in TAGS:
        idx = np.flatnonzero(
            np.isin(labels, ["upper" + tag, "shin" + tag, "foot" + tag])
        )
        ids = np.flatnonzero(np.isin(faces, idx).all(axis=1))
        sections.append((idx, np.searchsorted(idx, faces[ids]).tolist()))
    info = {
        "blender": bpy.app.version_string,
        "rate_hz": 240,
        "bones": names,
        "toe_vertex_counts": [len(a) for a in toes],
        "leg_triangles": [len(t) for _, t in sections],
    }

    def boundary(action, frame):
        rig.animation_data.action = bpy.data.actions[action + "_CrawlerRig"]
        scene.frame_set(frame)
        return np.array([rig.pose.bones[n].matrix for n in names]), coords(obj, graph)

    info["seams"] = {}
    for left, right in [
        ("CrawlerStart", "CrawlerWalk"),
        ("CrawlerWalk", "CrawlerWalk"),
        ("CrawlerWalk", "CrawlerStop"),
        ("CrawlerStop", "Animation"),
    ]:
        before, va = boundary(left, 16)
        after, vb = boundary(right, 0)
        info["seams"][left + " -> " + right] = {
            "matrix_delta": float(abs(before - after).max()),
            "largest_bone": names[abs(before - after).max(axis=(1, 2)).argmax()],
            "max_vertex_mm": float(np.linalg.norm(va - vb, axis=1).max() * 1000),
        }
    # Do not let the strike sample fill unkeyed jaw channels in the S2 comparison.
    assert max(t["max_vertex_mm"] for t in info["seams"].values()) < 0.5
    scene, rig = prepare(full)
    obj = bpy.data.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()
    with bpy.data.libraries.load(str(HERE / "Crawler.blend")) as (_, data):
        data.actions = [STUDY]
    print(info, flush=True)
    assert len(set(map(len, toes))) == 1 and len(toes[0]) > 0
    cache = {"names": names, "track": np.array([travel(f) for f in range(END + 1)])}
    for mode in "AB":
        mats, soles, gaps, enamel, mins, hits = [], [], [], [], [], []
        for i in range(END * 4 + 1):
            f = i / 4
            name, local = source(f)
            u = local if mode == "A" else f
            rig.animation_data.action = bpy.data.actions[
                name + "_CrawlerRig" if mode == "A" else STUDY
            ]
            scene.frame_set(int(u), subframe=u % 1)
            mats.append(np.array([rig.pose.bones[n].matrix for n in names]))
            v = coords(obj, graph)
            mins.append(v[:, 2].min())
            soles.append(v[toes] - [0, travel(f), 0])
            p = v + [0, 1.4 + 1.44 - travel(f), 0]
            p[:, 2] -= np.clip(p[:, 2], 0.42, 1.50)
            delta = np.linalg.norm(p, axis=1) - 0.42
            gaps.append(delta[jaws].min())
            enamel.append(delta[teeth].min())
            if i % 2 == 0 and mode == "B":
                trees = [
                    BVHTree.FromPolygons(v[idx].tolist(), fs, all_triangles=True)
                    for idx, fs in sections
                ]
                for a, b in itertools.combinations(range(6), 2):
                    if trees[a].overlap(trees[b]):
                        hits.append([f, TAGS[a], TAGS[b]])
            if i == CONTACT * 4:
                point, _, face, dist = BVHTree.FromObject(obj, graph).find_nearest(
                    (0, -1.4, 0.42)
                )
                offsets = {}
                for separation in [1.30, 1.40, 1.50, 1.90]:
                    test = p[jaws] + [0, separation - 1.40, 0]
                    offsets[str(round(100 * separation))] = round(
                        1000 * (np.linalg.norm(test, axis=1).min() - 0.42), 3
                    )
                impact = {
                    "jaw_gap_mm_by_distance_cm": offsets,
                    "bottom_sphere_gap_mm": 1000 * (dist - 0.42),
                    "point_m": list(point),
                    "material": obj.data.materials[
                        obj.data.polygons[face].material_index
                    ].name,
                }
        mats = np.array(mats)
        assert np.isfinite(mats).all()
        feet = np.array(soles)
        z = feet[:, :, :, 2].min(axis=2)
        low = z < 0.0005
        windows = {}
        for j, tag in enumerate(TAGS):
            rows = []
            for a, b in np.flatnonzero(np.diff(np.r_[False, low[:, j], False])).reshape(
                -1, 2
            ):
                block = feet[a:b, j]
                drift = np.linalg.norm(block[:, :, :2] - block[0, :, :2], axis=2).max()
                rows.append([a / 4, (b - 1) / 4, round(float(drift * 1000), 4)])
            windows[tag] = rows
        skin = mats @ np.linalg.inv(ref)
        thorax = (skin[:, names.index("root")] @ [0, 0.03, 0.38, 1])[:, :3]
        cache[mode] = skin[::4].astype("f")
        cache[mode + "feet"] = feet[::4].mean(axis=2)
        cache[mode + "gap"] = np.array(gaps)[::4]
        cache[mode + "body"] = thorax[::4]
        report = info[mode] = {
            "support_frames_and_xy_drift_mm": windows,
            "min_support_count": int(low.sum(axis=1).min()),
            "min_z_mm": min(mins) * 1000,
            "max_support_drift_mm": max(
                row[-1] for spans in windows.values() for row in spans
            ),
            "max_cycle_delta": float(abs(mats[64:129] - mats[128:193]).max()),
            "end_rest_delta": float(abs(mats[-1] - mats[64 * 4]).max()),
            "attack_body_xyz_m": {
                str(t): thorax[t * 4].round(5).tolist()
                for t in [64, 80, 88, 96, 97, 105, 120, 143, 172]
            },
            "impact": impact,
            "nearest_jaw_frame": int(np.argmin(gaps)) / 4,
            "jaw_clearance_mm": {
                str(t): round(gaps[int(t * 4)] * 1000, 4)
                for t in [64, 80, 96, 96.75, 97, 97.25, 98, 105, 172]
            },
            "enamel_clearance_at_impact_mm": 1000 * enamel[CONTACT * 4],
        }
        if mode == "B":
            # Signed margin from the projected thorax to the hull of planted toe centres.
            margins = []
            for i, planted in enumerate(low):
                contacts = feet[i, planted, :, :2].mean(axis=1) + [0, travel(i / 4)]
                bounds = ConvexHull(contacts).equations
                margins.append(-1000 * (bounds @ np.r_[thorax[i, :2], 1]).max())
            report["thorax_inside_support_min_mm"] = min(margins)
            report["thorax_smallest_margin_frame"] = np.argmin(margins) / 4
            report["leg_bvh_overlaps_120hz"] = hits
            report["reload_error"] = float(abs(mats[::2] - original).max())
            report["shared_locomotion_max_matrix_delta"] = float(
                abs(cache["A"][:65] - cache["B"][:65]).max()
            )
        print(
            mode,
            {
                k: v
                for k, v in report.items()
                if k not in ("support_frames_and_xy_drift_mm", "leg_bvh_overlaps_120hz")
            },
            len(hits),
            hits[:6],
            flush=True,
        )
    np.savez(full.parent / "poses.npz", **cache)
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    assert report["min_support_count"] >= 3 and report["min_z_mm"] > -0.5
    assert (
        report["reload_error"] < 1e-5
        and report["shared_locomotion_max_matrix_delta"] < 1e-4
    )
    assert report["max_cycle_delta"] < 1e-4 and report["end_rest_delta"] < 1e-4
    assert report["thorax_inside_support_min_mm"] > 0
    assert report["max_support_drift_mm"] < 0.5 and not hits
    assert (
        abs(report["impact"]["bottom_sphere_gap_mm"]) < 0.2
        and report["nearest_jaw_frame"] == CONTACT
    )


if __name__ == "__main__":
    check(Path(sys.argv[-1]).resolve())
