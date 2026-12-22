"""Reopen the saved action, drive an independently imported R02 and measure skinned geometry."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import CONTACTS, END, HERE, LAND, TAKE, load_pilot, track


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


def measure(path, work):
    bpy.ops.wm.open_mainfile(filepath=str(HERE / "Kael.blend"))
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
    for i in range(END * 8 + 1):
        bpy.context.scene.frame_set(i // 8, subframe=(i % 8) / 8)
        raw.append(np.array([rig.pose.bones[n].matrix for n in names]))
    scene, rig = load_pilot(path)
    with bpy.data.libraries.load(str(HERE / "Kael.blend")) as (_, data):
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
        grp("Spalle", lambda x, y, z: z > 1.3),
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
        "source_sha256": hashlib.sha256((HERE / "Kael.blend").read_bytes()).hexdigest(),
        "rate_hz": 480,
        "bones": names,
        "sole_vertices_per_side": 97,
        "land_frame": LAND,
    }
    cache = {"names": names, "track": np.array([track(f) for f in range(END + 1)])}
    for mode in ("A", "B"):
        frames, soles, heights = [], [], []
        hits = {"boots": [], "shirt_cuffs_vs_body": []}
        current, phase = "", 0.0
        if mode == "B":
            for obj, _ in groups:
                obj.hide_viewport = False
            hits.update({o.name: [] for o, _ in groups[1:]})
            info["hand_test_hz"] = 120
            info["bvh_hand_triangles"] = {o.name: len(t) for o, t in groups}
        for i in range(END * 8 + 1):
            f = i / 8
            d, z, v = track(f)
            # Hold the original proxy clock on its 240 Hz grid for an identical A.
            if i % 2:
                v = track(f - 0.125)[2]
            label = TAKE if mode == "B" else ("Walk_Kael" if v >= 0.05 else "Idle_Kael")
            if label != current:
                phase, current = 0.0, label
                rig.animation_data.action = bpy.data.actions[label]
            if mode == "B":
                u = f
            else:
                start, finish = rig.animation_data.action.frame_range
                u = start + phase % (finish - start)
                phase += 0.125 * (
                    min(2, max(0.35, v / 0.872)) if label == "Walk_Kael" else 1
                )
            scene.frame_set(int(u), subframe=u % 1)
            mats = np.array([rig.pose.bones[n].matrix for n in names])
            assert np.isfinite(mats).all()
            frames.append(mats)
            shift = np.array([0, -d, z])
            soles.append(positions(sole, graph)[ids] + shift)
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
            if i % 8 == 0:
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
        cache[mode] = (mats[::8] @ inv).astype("f")
        cache[mode + "z"] = heights[::8]
        cache[mode + "feet"] = soles[::8]
        stat = info[mode] = {
            "min_sole_mm": round(float(low.min() * 1000), 4),
            "min_at_f": np.unravel_index(low.argmin(), low.shape)[0].item() / 8,
            "bvh_frame_hits": hits,
            "detected_contacts": [],
        }
        peak = np.zeros(len(soles))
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
                        delta = np.linalg.norm(pts[a:b, :2] - pts[a, :2], axis=1)
                        run = peak[first + a : first + b]
                        np.maximum(run, delta, out=run)
                        worst = max(worst, delta.max())
                stat["detected_contacts"].append(
                    [side, first / 8, (last - 1) / 8, round(1000 * float(worst), 3)]
                )
        cache[mode + "peak"] = 1000 * np.maximum.accumulate(peak)[::8]
        print(mode, stat, flush=True)
        if mode == "B":
            stat.update(
                reload_max_matrix_error=float(abs(mats - raw).max()),
                root_error=float(
                    abs(mats[:, names.index("Root")] - ref[names.index("Root")]).max()
                ),
                cycle_max_matrix_error=float(abs(mats[:289] - mats[288:577]).max()),
                pelvis_cm={
                    str(f): round(float(100 * heights[8 * f]), 2)
                    for f in (
                        0,
                        4,
                        13,
                        72,
                        81,
                        90,
                        100,
                        102,
                        109,
                        115,
                        118,
                        125,
                        142,
                        162,
                    )
                },
                max_pelvis_delta_cm_60hz=round(
                    float(abs(np.diff(heights[::8])).max() * 100), 3
                ),
            )
            stat["plants"] = []
            for j, side in enumerate("LR"):
                for first, last in CONTACTS[side]:
                    block = soles[int(np.ceil(first * 8)) : int(last * 8) + 1, j]
                    # Compare the planted heel or toe to its position during full support.
                    flat = block[np.argmin(np.ptp(block[:, :, 2], axis=1))]
                    pts = block[np.arange(len(block)), block[:, :, 2].argmin(axis=1)]
                    anchor = flat[block[:, :, 2].argmin(axis=1)]
                    drift = np.linalg.norm(pts[:, :2] - anchor[:, :2], axis=1)
                    stat["plants"].append(
                        {
                            "side": side,
                            "frames": [first, last],
                            "xy_m": [
                                round(float(t), 4) for t in flat[:, :2].mean(axis=0)
                            ],
                            "drift_mm": round(1000 * float(max(drift)), 4),
                            "high_mm": round(1000 * float(max(pts[:, 2])), 4),
                            "low_mm": round(1000 * float(min(pts[:, 2])), 4),
                        }
                    )
            rig.animation_data.action = bpy.data.actions["Idle_Kael"]
            scene.frame_set(2, subframe=0.5)
            idle = np.array([rig.pose.bones[n].matrix for n in names])
            print(
                "idle",
                [
                    (n, round(np.linalg.norm((mats[-1] - idle)[i, :3, 3]) * 1000, 3))
                    for i, n in enumerate(names)
                ],
            )
            stat["idle_joint_error_mm"] = float(
                np.linalg.norm((mats[-1] - idle)[:, :3, 3], axis=1).max() * 1000
            )
            print(stat["plants"], flush=True)
    np.savez(work / "poses.npz", **cache)
    (HERE / "proof/checks.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False) + "\n"
    )
    assert max(c[-1] for c in stat["detected_contacts"]) < 1
    assert not any(stat["bvh_frame_hits"].values())
    assert stat["reload_max_matrix_error"] < 1e-5 and stat["root_error"] < 1e-6
    assert stat["cycle_max_matrix_error"] < 1e-5 and stat["idle_joint_error_mm"] < 0.1
    assert stat["min_sole_mm"] > -1 and max(p["high_mm"] for p in stat["plants"]) < 1
    assert max(p["drift_mm"] for p in stat["plants"]) < 1


if __name__ == "__main__":
    measure(*(Path(x).resolve() for x in sys.argv[sys.argv.index("--") + 1 :]))
