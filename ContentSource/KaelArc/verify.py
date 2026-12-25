"""Reopen the saved action, drive an independently imported R02 and measure skinned geometry."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import CONTACTS, END, HERE, TAKE, path, read, yaw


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


def drift_mm(block, offset=0):
    # Reset the reference when this particular vertex leaves the 2 mm band.
    # Clip first so that a plant across a boundary counts only inside the test.
    best = -1
    record = {}
    for index, pts in enumerate(block.transpose(1, 0, 2)):
        for a, b in np.flatnonzero(
            np.diff(np.r_[False, pts[:, 2] < 0.002, False])
        ).reshape(-1, 2):
            dist = np.linalg.norm(pts[a:b, :2] - pts[a, :2], axis=1)
            k = int(dist.argmax())
            if dist[k] > best:
                best = dist[k]
                record = {
                    "mm": round(1000 * float(best), 3),
                    "sole_index": index,
                    "from_f": offset + int(a) / 4,
                    "peak_f": offset + (int(a) + k) / 4,
                    "start_xy_m": pts[a, :2].round(7).tolist(),
                    "peak_xy_m": pts[a + k, :2].round(7).tolist(),
                }
    return record


def measure(model, work):
    bpy.ops.wm.open_mainfile(filepath=str(HERE / "Arc.blend"))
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
    scene, rig = read(model)
    with bpy.data.libraries.load(str(HERE / "Arc.blend")) as (_, data):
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
        "source_sha256": hashlib.sha256((HERE / "Arc.blend").read_bytes()).hexdigest(),
        "rate_hz": 240,
        "bones": names,
        "sole_vertices_per_side": 97,
        "walk_speed_cm_s": 87.2,
        "arc_degrees": 90,
        "arc_frames": [540, 720],
    }
    cache = {
        "names": names,
        "track": np.array(
            [
                [*path(f)[0][:2], path(f)[1], path(f)[2], path(f)[3]]
                for f in range(END + 1)
            ]
        ),
    }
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
            point, angle, v, _ = path(f)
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
            shift = np.array(point)
            soles.append(positions(sole, graph)[ids] @ np.array(yaw(angle)).T + shift)
            heights.append(mats[names.index("Pelvis"), 2, 3])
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
        world = np.array([yaw(path(i)[1]).to_4x4() for i in range(END + 1)])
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
                worst = drift_mm(block)["mm"]
                stat["detected_contacts"].append(
                    [side, first / 4, (last - 1) / 4, worst]
                )
        stat["max_drift_mm"] = max(c[3] for c in stat["detected_contacts"])
        stat["arc_worst_vertex"] = {
            side: drift_mm(soles[540 * 4 : 720 * 4 + 1, j], 540)
            for j, side in enumerate("LR")
        }
        stat["foot_slip_arc_mm"] = max(
            v["mm"] for v in stat["arc_worst_vertex"].values()
        )
        print(
            mode,
            stat["min_sole_mm"],
            stat["max_drift_mm"],
            stat["foot_slip_arc_mm"],
            [(k, len(ls), ls[:6]) for k, ls in hits.items()],
            flush=True,
        )
        if mode == "B":
            stat["reload_max_matrix_error"] = float(abs(mats[::2] - raw).max())
            stat["loop_error"] = float(abs(mats[1200:1441] - mats[1440:1681]).max())
            stat["idle_seam_matrix_error"] = float(abs(mats[0] - mats[-1]).max())
            stat["pelvis_cm"] = {
                str(f): [
                    round(float(v) * 100, 2)
                    for v in mats[f * 4, names.index("Pelvis"), :3, 3]
                ]
                for f in (
                    0,
                    180,
                    192,
                    202,
                    210,
                    212,
                    230,
                    240,
                    255,
                    300,
                    540,
                    570,
                    600,
                    615,
                    630,
                    645,
                    660,
                    690,
                    720,
                    726,
                    736,
                    750,
                    754,
                    782,
                    900,
                )
            }
            stat["contact_windows"] = []
            for j, side in enumerate("LR"):
                for first, last, pos, heading in CONTACTS[side]:
                    start = first + 6 if first else first
                    end = last - 10 if last != END else last
                    flat = soles[start * 4 : end * 4 + 1, j]
                    block = soles[first * 4 : last * 4 + 1, j]
                    # Use the closest point, compare it against the same vertex
                    # in the flat stance. Heel and tip may exchange support.
                    k = block[:, :, 2].argmin(axis=1)
                    e = block[np.arange(len(k)), k, :2] - flat[0, k, :2]
                    stat["contact_windows"].append(
                        {
                            "side": side,
                            "min_z_mm": round(float(block[:, :, 2].min()) * 1000, 5),
                            "max_low_z_mm": round(
                                float(block[:, :, 2].min(axis=1).max()) * 1000, 5
                            ),
                            "plant": first,
                            "flat": [start, end],
                            "lift": last,
                            "heading_deg": round(heading, 3),
                            "origin_cm": [round(100 * a, 3) for a in pos[:2]],
                            "drift_loaded_mm": round(
                                1000 * float(np.linalg.norm(e, axis=1).max()), 5
                            ),
                            "flat_drift_mm": round(
                                1000
                                * float(
                                    np.linalg.norm(
                                        flat[:, :, :2] - flat[0, :, :2], axis=2
                                    ).max()
                                ),
                                5,
                            ),
                            "max_height_error_mm": round(
                                float(abs(block[:, :, 2].min(1)).max()) * 1000, 5
                            ),
                        }
                    )
            stat["max_loaded_mm"] = max(
                c["drift_loaded_mm"] for c in stat["contact_windows"]
            )
            stat["max_flat_mm"] = max(
                c["flat_drift_mm"] for c in stat["contact_windows"]
            )
            stat["max_loaded_height_error_mm"] = max(
                c["max_height_error_mm"] for c in stat["contact_windows"]
            )
            stat["max_flight_height_mm"] = float(low.min(1).max() * 1000)
            stat["trajectory"] = {
                str(f): cache["track"][f].round(6).tolist()
                for f in (0, 180, 210, 240, 300, 540, 600, 630, 660, 720, 750, 900)
            }
            stat["yaw_deg"] = {}
            for f in (515, 530, 540, 570, 600, 630, 660, 690, 720, 750):
                actual = {}
                for name in ("Head", "Chest", "Pelvis"):
                    k = names.index(name)
                    direction = cache["B"][f, k, :3, :3] @ [0, -1, 0]
                    actual[name] = round(
                        float(np.rad2deg(np.arctan2(direction[0], -direction[1]))), 3
                    )
                stat["yaw_deg"][str(f)] = dict(actor=round(path(f)[1], 3), **actual)
            stat["max_origin_delta_cm_per_frame"] = {}
            for key in ("Head", "Pelvis", "Hand.L", "Hand.R", "Foot.L", "Foot.R"):
                offsets = mats[::4, names.index(key), :3, 3]
                vel = np.linalg.norm(np.diff(offsets, axis=0), axis=1)
                stat["max_origin_delta_cm_per_frame"][key] = [
                    round(float(vel.max() * 100), 3),
                    int(vel.argmax()),
                ]
            print(
                "loaded",
                stat["max_loaded_mm"],
                stat["max_flat_mm"],
                stat["max_flight_height_mm"],
                "loop",
                stat["loop_error"],
                stat["idle_seam_matrix_error"],
                flush=True,
            )
            stat["max_pelvis_delta_cm_per_frame"] = round(
                float(abs(np.diff(heights[::4])).max()) * 100, 3
            )
            stat["root_error"] = float(
                abs(mats[:, names.index("Root")] - ref[names.index("Root")]).max()
            )
    np.savez(work / "poses.npz", **cache)
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    assert stat["foot_slip_arc_mm"] < 1 and stat["max_drift_mm"] < 1
    assert stat["reload_max_matrix_error"] < 1e-5 and stat["root_error"] < 1e-6
    assert stat["loop_error"] < 1e-5 and not any(hits.values())
    assert stat["min_sole_mm"] > -1.0 and stat["max_loaded_mm"] < 1.0
    assert stat["max_flight_height_mm"] < 0.25 and stat["idle_seam_matrix_error"] < 1e-5


if __name__ == "__main__":
    measure(*(Path(x).resolve() for x in sys.argv[-2:]))
