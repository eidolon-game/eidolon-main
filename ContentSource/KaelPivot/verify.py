"""Reopen the saved action, drive an independently imported R02 and measure skinned geometry."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import END, HERE, LAND, TAKE, path, read, yaw


def positions(obj, graph):
    o = obj.evaluated_get(graph)
    pts = np.empty(3 * len(o.data.vertices), dtype="f")
    o.data.vertices.foreach_get("co", pts)
    return pts.reshape(-1, 3).astype(float)


def split(obj, kind):
    verts = np.array([v.co[:] for v in obj.data.vertices])
    faces = np.array([tuple(f.vertices) for f in obj.data.polygons])
    mid = verts[faces].mean(axis=1)
    if kind == "wrist":
        masks = [
            (np.abs(mid[:, 0]) > 0.27) & (mid[:, 2] < 1.13),
            np.abs(mid[:, 0]) < 0.185,
        ]
    else:
        masks = [(mid[:, 0] * sign > 0.001) & (mid[:, 2] < 0.47) for sign in (-1, 1)]
    return [faces[m].tolist() for m in masks]


def grp(name, condition):
    o = bpy.data.objects["Kael | " + name]
    faces = np.array([tuple(f.vertices) for f in o.data.polygons])
    verts = np.array([v.co[:] for v in o.data.vertices])
    sel = condition(*verts[faces].mean(axis=1).T)
    return o, faces[sel].tolist()


def measure(model, jump, work):
    bpy.ops.wm.open_mainfile(filepath=str(HERE / "Pivot.blend"))
    rig = bpy.data.objects["Kael"]
    names = [b.name for b in rig.data.bones]
    ref = np.array([b.matrix_local for b in rig.data.bones])
    assert len(bpy.data.actions) == 1 and len(names) == 17
    action = bpy.data.actions[TAKE]
    assert len(action.fcurves) == 67
    assert all(
        "Root" not in fc.data_path and "scale" not in fc.data_path
        for fc in action.fcurves
    )
    raw = []
    for i in range(END * 2 + 1):
        bpy.context.scene.frame_set(i // 2, subframe=(i % 2) * 0.5)
        raw.append(np.array([rig.pose.bones[n].matrix for n in names]))
    scene, rig, _ = read(model, jump)
    with bpy.data.libraries.load(str(HERE / "Pivot.blend")) as (_, data):
        data.actions = [TAKE]
    assert np.array_equal(
        ref, np.array([rig.data.bones[n].matrix_local for n in names])
    )
    inv = np.linalg.inv(ref)
    sole = bpy.data.objects["Kael | Guardolo"]
    boots = bpy.data.objects["Kael | Pelle ingrassata"]
    cloth = bpy.data.objects["Kael | Lino"]
    parts = [(boots, split(boots, "boot")), (cloth, split(cloth, "wrist"))]
    groups = [
        grp("Oliva", lambda x, y, z: (abs(x) > 0.27) & (z < 1)),
        grp("Panno", lambda x, y, z: z > 0.50),
        grp("Cuoio", lambda x, y, z: (abs(x) < 0.197) & (z > 0.85)),
        grp("Pelle ingrassata", lambda x, y, z: z > 0.85),
    ]
    for o in scene.objects:
        o.hide_viewport = o not in (rig, sole, boots, cloth)
    graph = bpy.context.evaluated_depsgraph_get()
    rest = np.array([v.co[:] for v in sole.data.vertices])
    ids = [
        np.flatnonzero((rest[:, 0] * s > 0) & (abs(rest[:, 2]) < 1e-5)) for s in (1, -1)
    ]
    assert [len(x) for x in ids] == [97, 97]
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(
            (HERE / "Pivot.blend").read_bytes()
        ).hexdigest(),
        "rate_hz": 240,
        "bones": names,
        "sole_vertices_per_side": 97,
        "land_frame": LAND,
    }
    cache = {"names": names, "track": np.array([path(f)[:3] for f in range(END + 1)])}
    for mode in ("A", "B"):
        frames, soles, heights = [], [], []
        hits = {"boots": [], "shirt_cuffs_vs_body": []}
        current, phase = "", 0.0
        if mode == "B":
            for obj, _ in groups:
                obj.hide_viewport = False
            hits.update({o.name: [] for o, _ in groups[1:]})
            info["hand_test_hz"] = 60
            info["bvh_hand_triangles"] = {o.name: len(t) for o, t in groups}
        for i in range(END * 4 + 1):
            f = i / 4
            d, z, v, angle = path(f)
            label = TAKE if mode == "B" else ("Walk_Kael" if v >= 0.05 else "Idle_Kael")
            if label != current:
                phase, current = 0.0, label
                rig.animation_data.action = bpy.data.actions[label]
            if mode == "B":
                u = f
            else:
                start, finish = rig.animation_data.action.frame_range
                u = start + phase % (finish - start)
                phase += 0.25 * (
                    min(2, max(0.35, v / 0.872)) if label == "Walk_Kael" else 1
                )
            scene.frame_set(int(u), subframe=u % 1)
            mats = np.array([rig.pose.bones[n].matrix for n in names])
            assert np.isfinite(mats).all()
            frames.append(mats)
            shift = np.array([0, -d, z])
            soles.append(positions(sole, graph)[ids] @ np.array(yaw(angle)).T + shift)
            heights.append(mats[names.index("Pelvis"), 2, 3] + z)
            if mode == "B" and i % 4 == 0:

                def tree(obj, tris):
                    return BVHTree.FromPolygons(
                        positions(obj, graph).tolist(), tris, all_triangles=True
                    )

                hand = tree(*groups[0])
                for obj, tris in groups[1:]:
                    if hand.overlap(tree(obj, tris)):
                        hits[obj.name].append(f)
            if i % 4 == 0:
                for key, (obj, sections) in zip(hits, parts):
                    verts = positions(obj, graph).tolist()
                    a, b = [
                        BVHTree.FromPolygons(verts, tris, all_triangles=True)
                        for tris in sections
                    ]
                    if a.overlap(b):
                        hits[key].append(int(f))
        mats = np.stack(frames)
        soles = np.stack(soles)
        heights = np.array(heights)
        low = soles[:, :, :, 2].min(axis=2)
        world = np.array([yaw(path(i)[3]).to_4x4() for i in range(END + 1)])
        cache[mode] = (world[:, None, :, :] @ mats[::4] @ inv).astype("f")
        cache[mode + "z"] = heights[::4]
        cache[mode + "feet"] = soles[::4]
        stat = info[mode] = {
            "min_sole_mm": round(float(low.min() * 1000), 4),
            "min_at_f": np.unravel_index(low.argmin(), low.shape)[0].item() / 4,
            "bvh_frame_hits": hits,
            "detected_contacts": [],
        }
        # Detect support from each deformed sole independently of B's marker schedule.
        for j, side in enumerate("LR"):
            mask = low[:, j] < 0.002
            for first, last in np.flatnonzero(
                np.diff(np.r_[False, mask, False])
            ).reshape(-1, 2):
                block = soles[first:last, j]
                # Fixed point for each continuous subinterval a vertex is on the floor.
                worst = 0
                for pts in block.transpose(1, 0, 2):
                    for a, b in np.flatnonzero(
                        np.diff(np.r_[False, pts[:, 2] < 0.002, False])
                    ).reshape(-1, 2):
                        worst = max(
                            worst,
                            np.linalg.norm(pts[a:b, :2] - pts[a, :2], axis=1).max(),
                        )
                stat["detected_contacts"].append(
                    [side, first / 4, (last - 1) / 4, round(1000 * float(worst), 3)]
                )
        print(mode, stat, flush=True)
        if mode == "B":
            stat["reload_max_matrix_error"] = float(abs(mats[::2] - raw).max())
            stat["loop_error"] = float(abs(mats[:241] - mats[240:481]).max())
            stat["plant_drift_mm"] = {}
            for j, first, last in (
                (0, 120, 155),
                (1, 147, 180),
                (0, 177, 210),
                (1, 200, 210),
            ):
                block = soles[first * 4 : last * 4 + 1, j]
                stat["plant_drift_mm"][f"{'LR'[j]}_{first}_{last}"] = float(
                    1000
                    * np.linalg.norm(block[:, :, :2] - block[0, :, :2], axis=2).max()
                )
            stat["takeoff_and_landing_mm"] = {
                str(f): [round(float(a) * 1000, 3) for a in low[round(f * 4)]]
                for f in (210, 210.25, 211, 240, 269, 270, 271, 271.25, 272, 277, 300)
            }
            stat["pelvis_cm"] = {
                str(f): round(float(heights[4 * f]) * 100, 2)
                for f in (120, 135, 150, 155, 177, 180, 200, 210, 240, 271, 277, 300)
            }
            stat["max_pelvis_delta_cm_per_frame"] = round(
                float(abs(np.diff(heights[::4])).max()) * 100, 3
            )
            stat["root_error"] = float(
                abs(mats[:, names.index("Root")] - ref[names.index("Root")]).max()
            )
    np.savez(work / "poses.npz", **cache)
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    assert stat["reload_max_matrix_error"] < 1e-5 and stat["root_error"] < 1e-6
    assert stat["loop_error"] < 1e-5 and not any(hits.values())
    assert stat["min_sole_mm"] > -1.0 and max(stat["plant_drift_mm"].values()) < 1.0


if __name__ == "__main__":
    measure(*(Path(x).resolve() for x in sys.argv[-3:]))
