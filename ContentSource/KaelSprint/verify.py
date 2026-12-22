"""Reopen the saved action, drive an independently imported R02 and measure skinned geometry."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import CONTACTS, END, HERE, TAKE, load_pilot, track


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


def playback_test(scene, rig, sole, ids, master):
    """Thin local quaternion/position keys. Simulate Blender linear playback only."""
    for obj in scene.objects:
        obj.hide_viewport = obj not in (rig, sole)
    graph = bpy.context.evaluated_depsgraph_get()
    dense = rig.animation_data.action
    tests = {}
    support = master[:, :, :, 2].min(axis=2) < 0.002
    # Keep the leg chain and pelvis at native resolution in stance plus
    # one quarter-frame on either side. All other channels stay at 60 Hz.
    near = support.copy()
    near[1:] |= support[:-1]
    near[:-1] |= support[1:]
    for rate, protect in ((120, False), (60, False), (30, False), (60, True)):
        key_count = 0
        reduced = bpy.data.actions.new("temporary_probe")
        for fc in dense.fcurves:
            data = np.empty(2 * len(fc.keyframe_points), dtype="f")
            fc.keyframe_points.foreach_get("co", data)
            keep = np.arange(len(master)) % (240 // rate) == 0
            if protect:
                if "Pelvis" in fc.data_path:
                    keep |= near.any(axis=1)
                for side, suffix in enumerate("LR"):
                    if any(
                        f"{bone}.{suffix}" in fc.data_path
                        for bone in ("Thigh", "Shin", "Foot")
                    ):
                        keep |= near[:, side]
            pairs = data.reshape(-1, 2)[keep]
            key_count += len(pairs)
            assert pairs[0, 0] == 0 and pairs[-1, 0] == END
            sample = reduced.fcurves.new(fc.data_path, index=fc.array_index)
            sample.keyframe_points.add(len(pairs))
            sample.keyframe_points.foreach_set("co", pairs.ravel())
            for key in sample.keyframe_points:
                key.interpolation = "LINEAR"
            sample.update()
        rig.animation_data.action = reduced
        result = []
        for i in range(END * 4 + 1):
            scene.frame_set(i // 4, subframe=i % 4 / 4)
            result.append(positions(sole, graph)[ids] + [0, -track(i / 4)[0], 0])
        result = np.stack(result)
        retained = slice(None, None, 240 // rate)
        assert np.max(np.abs(result[retained] - master[retained])) < 1e-5
        # Follow the very same bottom vertex chosen by the original pose, even if
        # a decimated curve loses contact or shifts the point of support.
        i, j = np.where(support)
        k = master[i, j, :, 2].argmin(axis=1)
        diff = result[i, j, k] - master[i, j, k]

        def peak(data, which=np.argmax, i=i, j=j):
            p = which(data)
            return [round(1000 * float(data[p]), 4), float(i[p]) / 4, "LR"[j[p]]]

        heights = result[i, j, :, 2].min(axis=1)
        detected = result[:, :, :, 2].min(axis=2) < 0.002
        label = "60_plus_stance" if protect else str(rate)
        tests[label] = {
            "scalar_keys": key_count,
            "extra_support_samples_240hz": int((detected & ~support).sum()),
            "xy_error_mm_f_side": peak(np.linalg.norm(diff[:, :2], axis=1)),
            "min_height_mm_f_side": peak(heights, np.argmin),
            "max_height_mm_f_side": peak(heights),
            "lost_support_samples_240hz": int((heights >= 0.002).sum()),
        }
        if protect:
            assert np.array_equal(detected, support)
            assert tests[label]["xy_error_mm_f_side"][0] < 0.01
        rig.animation_data.action = dense
        bpy.data.actions.remove(reduced)
    return tests


def measure(path, work):
    bpy.ops.wm.open_mainfile(filepath=str(HERE / "Sprint.blend"))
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
    # Sample the ordinary run in the delivered reference before comparing the two returns.
    pilot = work / "Kael.blend"
    assert (
        hashlib.sha256(pilot.read_bytes()).hexdigest()
        == "8ff597eb84bbaf976ad907382af36340d5e8fc5148a112e7fc6c4c72e149365a"
    )
    with bpy.data.libraries.load(str(pilot)) as (_, data):
        data.actions = ["B_Kael_Continuity"]
    rig.animation_data.action = bpy.data.actions["B_Kael_Continuity"]
    previous = []
    for i in range(144):
        bpy.context.scene.frame_set(i // 2, subframe=(i % 2) * 0.5)
        previous.append(np.array([rig.pose.bones[n].matrix for n in names]))
    rig.animation_data.action = action
    raw = []
    for i in range(END * 4 + 1):
        bpy.context.scene.frame_set(i // 4, subframe=(i % 4) * 0.25)
        raw.append(np.array([rig.pose.bones[n].matrix for n in names]))
    scene, rig = load_pilot(path)
    with bpy.data.libraries.load(str(HERE / "Sprint.blend")) as (_, data):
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
        "source_sha256": hashlib.sha256(
            (HERE / "Sprint.blend").read_bytes()
        ).hexdigest(),
        "rate_hz": 240,
        "bones": names,
        "sole_vertices_per_side": 97,
        "track_f_d_z_v": {
            str(f): track(f)
            for f in (0, 36, 72, 89.25, 105, 135, 165, 180.75, 198, 234, 270)
        },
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
        for i in range(END * 4 + 1):
            f = i / 4
            d, z, v = track(f)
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
            soles.append(positions(sole, graph)[ids] + shift)
            heights.append(mats[names.index("Pelvis"), 2, 3] + z)
            if mode == "B" and i % 2 == 0:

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
        cache[mode] = (mats[::4] @ inv).astype("f")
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
        stat["max_drift_mm"] = max(t[-1] for t in stat["detected_contacts"])
        stat["max_per_phase"] = {}
        for label, start, end in [
            ("run", 0, 72),
            ("acceleration", 72, 105),
            ("sprint", 105, 165),
            ("deceleration", 165, 198),
            ("return", 198, 270),
        ]:
            stat["max_per_phase"][label] = {
                side: drift_mm(soles[start * 4 : end * 4 + 1, j], start)
                for j, side in enumerate("LR")
            }
        print(
            mode,
            stat["max_drift_mm"],
            [(k, len(t), t[:6]) for k, t in hits.items()],
            flush=True,
        )
        if mode == "B":
            stat["reload_max_matrix_error"] = float(abs(mats - raw).max())
            stat["root_error"] = float(
                abs(mats[:, names.index("Root")] - ref[names.index("Root")]).max()
            )
            stat["comparison_208_120hz"] = {
                str(start): float(
                    abs(mats[start * 4 : start * 4 + 288 : 2] - previous).max()
                )
                for start in [0, 198]
            }
            stat["loop_deltas"] = {
                str(start): float(
                    abs(
                        mats[start * 4 : (start + length) * 4 + 1]
                        - mats[(start + length) * 4 : (start + length * 2) * 4 + 1]
                    ).max()
                )
                for start, length in [(0, 36), (105, 30), (198, 36)]
            }
            stat["seam"] = float(abs(mats[0] - mats[-1]).max())
            stat["max_delta_cm_per_frame"] = {}
            for name in ("Pelvis", "Head", "Foot.L", "Foot.R", "Hand.L", "Hand.R"):
                rate = (
                    np.linalg.norm(
                        np.diff(mats[::4, names.index(name), :3, 3], axis=0), axis=1
                    )
                    * 100
                )
                stat["max_delta_cm_per_frame"][name] = [
                    float(rate.max()),
                    int(rate.argmax()),
                ]
            stat["pelvis_cm"] = {
                str(f): (100 * mats[round(4 * f), names.index("Pelvis"), :3, 3])
                .round(3)
                .tolist()
                for f in [
                    0,
                    4,
                    13,
                    72,
                    76,
                    85,
                    89.25,
                    93,
                    97,
                    101,
                    105,
                    108,
                    112.5,
                    116,
                    120,
                    135,
                    165,
                    172.5,
                    180.75,
                    198,
                    202,
                    234,
                    270,
                ]
            }
            stat["stride_extrema_cm"] = {}
            for name, first, last in [("run", 0, 36), ("sprint", 105, 135)]:
                z = heights[first * 4 : last * 4] * 100
                stat["stride_extrema_cm"][name] = [
                    round(float(z.min()), 3),
                    round(float(z.max()), 3),
                    first + int(z.argmin()) / 4,
                    first + int(z.argmax()) / 4,
                ]
            stat["flight"] = []
            for a, b in np.flatnonzero(
                np.diff(np.r_[False, low.min(1) >= 0.002, False])
            ).reshape(-1, 2):
                stat["flight"].append(
                    [a / 4, (b - 1) / 4, round(1000 * float(low[a:b].min(1).max()), 3)]
                )
            print(
                "loops", stat["loop_deltas"], stat["comparison_208_120hz"], flush=True
            )
            stat["plants"] = []
            for j, side in enumerate("LR"):
                for first, last in CONTACTS[side]:
                    block = soles[int(np.ceil(first * 4)) : int(last * 4) + 1, j]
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
    stat["blender_resampling_hz"] = playback_test(scene, rig, sole, ids, soles)
    assert stat["max_drift_mm"] < 1
    np.savez(work / "frames.npz", **cache)
    (work / "frames.npz").replace(work / "poses.npz")
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    assert max(stat["loop_deltas"].values()) < 1e-5 and stat["seam"] < 1e-5
    assert max(stat["comparison_208_120hz"].values()) < 1e-5
    assert not any(stat["bvh_frame_hits"].values())
    assert stat["reload_max_matrix_error"] < 1e-5 and stat["root_error"] < 1e-6
    assert stat["min_sole_mm"] > -1 and max(p["high_mm"] for p in stat["plants"]) < 1
    assert max(p["drift_mm"] for p in stat["plants"]) < 1


if __name__ == "__main__":
    measure(*(Path(x).resolve() for x in sys.argv[sys.argv.index("--") + 1 :]))
