"""Sample the reopened rig, then repeat on a newly imported body and deformed soles."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import (
    CONTACT,
    END,
    FIT,
    HERE,
    HOME,
    MARKS,
    PILOT,
    WORK,
    A,
    B,
    load,
    pair,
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


def center(m):
    # Approximate body mass using human adult segment fractions, centroids from joint locations.
    pos = m[:, :, :3, 3]
    mass = [
        0.4346 * (0.5 * pos[:, 1] + 0.5 * pos[:, 4]),
        0.0694 * (pos[:, 4] + 0.13 * m[:, 4, :3, 1]),
    ]
    for a, t in [(5, 11), (8, 14)]:
        for k, weight, u in [
            (a, 0.0271, 0.5772),
            (a + 1, 0.0162, 0.4574),
            (t, 0.1416, 0.4095),
            (t + 1, 0.0433, 0.4459),
        ]:
            mass.append(weight * ((1 - u) * pos[:, k] + u * pos[:, k + 1]))
        mass.extend(
            [
                0.0061 * (pos[:, a + 2] + 0.085 * m[:, a + 2, :3, 1]),
                0.0137 * (pos[:, t + 2] + 0.072 * m[:, t + 2, :3, 1]),
            ]
        )
    return np.sum(mass, axis=0)


def spans(mask):
    return np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2)


def supports(feet, mat, cache, m):
    low = feet[:, :, :, 2].min(2)
    marker = np.zeros((len(feet), 2, 3))
    mid = feet.mean(2)
    mid[:, :, 2] = low
    cache[m + "feet"] = mid[::4]
    contacts = []
    for j, tag in enumerate("LR"):
        for start, stop in spans(low[:, j] < 0.002):
            step = feet[start:stop, j]
            flattest = np.ptp(step[:, :, 2], axis=1).argmin()
            marker[start:stop, j, :2] = step[flattest, :, :2].mean(0)
            marker[start:stop, j, 2] = 1
            worst = 0.0
            for v in step.transpose(1, 0, 2):
                for a, b in spans(v[:, 2] < 0.002):
                    worst = max(
                        worst, np.linalg.norm(v[a:b, :2] - v[a, :2], axis=1).max()
                    )
            contacts.append(
                [tag, start / 4, (stop - 1) / 4, round(float(worst * 1000), 4)]
            )
    cache[m + "markers"] = marker[::4]
    com = center(mat)
    cache[m + "cx"] = com[::4, 0]
    cache[m + "z"] = mat[::4, 1, 2, 3]
    margin = []
    for body, sole in zip(com, feet):
        hull = ConvexHull(sole[sole[:, :, 2] < 0.002][:, :2])
        margin.append(-(hull.equations @ np.r_[body[:2], 1]).max() * 1000)
    print(
        m,
        contacts,
        "minimum Z",
        low.min() * 1000,
        "margin",
        min(margin),
        np.argmin(margin) / 4,
        flush=True,
    )
    return {
        "sole_min_mm": round(float(low.min() * 1000), 5),
        "side_f0_f1_drift_mm": contacts,
        "estimated_support_margin_min_mm": round(float(min(margin)), 3),
        "min_margin_frame": np.argmin(margin) / 4,
        "outside_support_frames": [
            [a / 4, (b - 1) / 4] for a, b in spans(np.array(margin) < 0)
        ],
        "pelvis_xyz_cm_estimated_center_x_cm_left_clearance_mm_margin_mm": {
            str(f): np.r_[
                mat[4 * f, 1, :3, 3] * 100,
                com[4 * f, 0] * 100,
                low[4 * f, 0] * 1000,
                margin[4 * f],
            ]
            .round(3)
            .tolist()
            for f in sorted(set(MARKS) | {98, 101, 109, 116, 124, 141, 146, 152, 160})
        },
    }


def subset(obj, fn):
    p = np.array([v.co[:] for v in obj.data.vertices])
    tri = faces(obj)
    chosen = tri[fn(*p[tri].mean(1).T)]
    ids, t = np.unique(chosen.ravel(), return_inverse=True)
    return obj, ids, t.reshape(-1, 3)


def hem(obj, vertical):
    t = faces(obj)
    p = np.array([v.co[:] for v in obj.data.vertices])[t]
    z = p[:, :, 2].mean(1)
    mask = (0.28 <= z) & (z <= 0.45)
    if vertical:
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        mask &= abs(n[:, 2]) < 0.75 * np.linalg.norm(n, axis=1)
    ids, tri = np.unique(t[mask].ravel(), return_inverse=True)
    return obj, ids, tri.reshape(-1, 3)


def snapshot(rig, names):
    return (
        np.array([rig.data.bones[n].matrix_local for n in names]),
        [
            b.parent.name if b.parent else None
            for b in [rig.data.bones[n] for n in names]
        ],
    )


def sample(s, r, names, action):
    r.animation_data.action = bpy.data.actions[action]
    stream = []
    for i in range(4 * END + 1):
        frame(s, i / 4)
        stream.append(poses(r, names))
    return np.array(stream)


def check():
    fit = "--fit" in sys.argv
    src = HERE / "Hit.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False)
    rig = bpy.data.objects["Kael"]
    names = [b.name for b in rig.data.bones]
    rest, parents = snapshot(rig, names)
    assert len(names) == 17 and list(bpy.data.actions.keys()) == [A, B]
    assert np.allclose(rig.matrix_world, np.eye(4), atol=1e-6)
    raw = {}
    for m, n in zip("AB", (A, B)):
        curves = bpy.data.actions[n].fcurves
        assert len(curves) == 67 and all(
            "Root" not in c.data_path
            and "scale" not in c.data_path
            and len(c.keyframe_points) == 4 * END + 1
            for c in curves
        )
        raw[m] = sample(bpy.context.scene, rig, names, n)
    path, digest = (
        (WORK / "Kael_Guild15_Fit.glb", FIT)
        if fit
        else (WORK.parent / "Kael.glb", PILOT)
    )
    s, r = load(path, digest)
    ref, parent = snapshot(r, names)
    assert np.array_equal(rest, ref) and parents == parent
    objs = {
        o.name.split(" | ")[-1]: o
        for o in s.objects
        if o.type == "MESH" and o.find_armature() == r
    }
    for obj in objs.values():
        obj.hide_viewport = True
    idle = sample(s, r, names, "Idle_Kael")
    before = float(abs(raw["A"][: 4 * CONTACT + 1] - raw["B"][: 4 * CONTACT + 1]).max())
    after = float(abs(raw["A"][4 * HOME :] - raw["B"][4 * HOME :]).max())
    orig = float(abs(idle - raw["A"]).max())
    print(
        "through contact, after recovery, idle errors:", before, after, orig, flush=True
    )
    assert max(before, after, orig) < 1e-5
    with bpy.data.libraries.load(str(src)) as (_, lib):
        lib.actions = [A, B]
    enemy = pair(s, r)
    enemy.hide_set(False)
    mesh = bpy.data.objects["Crawler"]
    mesh.hide_set(False)
    en = [b.name for b in enemy.data.bones]
    ei = np.linalg.inv(snapshot(enemy, en)[0])
    fs = faces(mesh)
    teeth = np.unique(fs[np.array([p.material_index == 6 for p in mesh.data.polygons])])
    assert len(teeth) == 1056 and mesh.data.materials[6].name == "Worn tooth enamel"
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "body_sha256": digest,
        "bones": names,
        "rest_and_hierarchy_equal": True,
        "rate_hz": 240,
        "errors": {"through_f97": before, "from_f165": after, "idle": orig},
        "enamel_samples": len(teeth),
        "contact_hz": 480,
        "bvh_body_hz": 60,
    }
    cache = {
        "Knames": names,
        "names": en,
        "track": np.array([travel(f) for f in range(END + 1)]),
    }
    instances = {}
    sole = objs["Guardolo"]
    q = np.array([v.co[:] for v in sole.data.vertices])
    ids = [
        np.flatnonzero((q[:, 0] * sign > 0) & (abs(q[:, 2]) < 1e-5)) for sign in (1, -1)
    ]
    assert [len(i) for i in ids] == [97, 97]
    for obj in objs.values():
        obj.hide_viewport = False
    graph = bpy.context.evaluated_depsgraph_get()
    frame(s, CONTACT)
    parts = []
    for obj in objs.values():
        v = xyz(obj, graph)
        if v[:, 2].min() > 0.55:
            continue
        t = faces(obj)
        t = t[v[t, 2].min(1) < 0.55]
        idx, tri = np.unique(t.ravel(), return_inverse=True)
        parts.append((obj, idx, tri.reshape(-1, 3)))
    info["target_triangles"] = {o.name: len(t) for o, _, t in parts}
    print(info["target_triangles"], flush=True)
    boots = objs["Pelle ingrassata"]
    shirt = objs["Lino"]
    hand = subset(objs["Oliva"], lambda x, y, z: (abs(x) > 0.27) & (z < 1))
    tests = {
        "boots": tuple(
            subset(boots, lambda x, y, z, sign=sign: (x * sign > 0.001) & (z < 0.47))
            for sign in [-1, 1]
        ),
        "cuffs_torso": (
            subset(shirt, lambda x, y, z: (abs(x) > 0.27) & (z < 1.13)),
            subset(shirt, lambda x, y, z: abs(x) < 0.185),
        ),
        "hand_pants": (hand, subset(objs["Panno"], lambda x, y, z: z > 0.5)),
        "hand_tunic": (
            hand,
            subset(objs["Cuoio"], lambda x, y, z: (abs(x) < 0.197) & (z > 0.85)),
        ),
        "hand_leather": (hand, subset(boots, lambda x, y, z: z > 0.85)),
        "hand_shoulders": (hand, subset(objs["Spalle"], lambda x, y, z: z > 1.3)),
        "hem_leather": (hem(objs["Panno"], False), hem(boots, True)),
        "hem_cuff": (hem(objs["Panno"], False), hem(objs["Cuoio"], True)),
    }
    info["bvh_body_triangles"] = {
        k: [len(t) for _, _, t in v] for k, v in tests.items()
    }
    active = (
        {o for test in tests.values() for o, _, _ in test}
        | {o for o, _, _ in parts}
        | {sole}
    )
    for obj in objs.values():
        obj.hide_viewport = obj not in active
    for m, act in zip("AB", (A, B)):
        r.animation_data.action = bpy.data.actions[act]
        mats, feet, gaps, cross, cm = [], [], [], [], []
        hits = {k: [] for k in tests}
        external = 10
        for i in range(8 * END + 1):
            f = i / 8
            near = 92 <= f <= 102
            if i % 2 and not near:
                continue
            frame(s, f)
            data = {}

            def points(obj, data=data):
                if obj not in data:
                    data[obj] = xyz(obj, graph)
                return data[obj]

            def tree(obj, idx, t):
                return bvh(points(obj)[idx], t)

            p = points(mesh)
            shift = np.array([0, travel(f) - 2.84, 0])
            gap = (
                p[:, 1].min()
                + min(points(o)[idx, 1].min() for o, idx, _ in parts)
                - shift[1]
            )
            if not near:
                external = min(external, gap)
            if near or gap < 0:
                targets = [points(o)[idx] * [-1, -1, 1] + shift for o, idx, _ in parts]
                offset = np.cumsum([0] + [len(v) for v in targets])
                tri = np.vstack([t + offset[j] for j, (_, _, t) in enumerate(parts)])
                dst = bvh(np.vstack(targets), tri)
                front = fs[p[fs, 1].min(1) <= max(x[:, 1].max() for x in targets)]
                if len(front) and dst.overlap(bvh(p, front)):
                    cross.append(f)
                if near:
                    d, j, q, k = min(
                        (dist, int(j), pt, k)
                        for j in teeth
                        for pt, _, k, dist in [dst.find_nearest(p[j])]
                    )
                    gaps.append([f, round(1000 * d, 5)])
                    if f == CONTACT:
                        layers = [o.name for o, _, t in parts for _ in t]
                        contact = {
                            "target": layers[k],
                            "enamel_vertex": j,
                            "tooth_m": p[j].round(7).tolist(),
                            "nearest_m": np.array(q).round(7).tolist(),
                            "gap_mm": 1000 * d,
                            "intersections_0_1_mm_further": sorted(
                                {
                                    layers[h]
                                    for h, _ in dst.overlap(bvh(p - [0, 0.0001, 0], fs))
                                }
                            ),
                        }
            if i % 2:
                continue
            mats.append(poses(r, names))
            feet.append(points(sole)[ids])
            if i % 8 == 0:
                cm.append(poses(enemy, en) @ ei)
                for key, (one, two) in tests.items():
                    if tree(*one).overlap(tree(*two)):
                        hits[key].append(int(f))
            if i % 320 == 0:
                print(m, f, flush=True)
        mat = np.array(mats)
        cache[m] = (mat[::4] @ np.linalg.inv(rest)).astype("f")
        cache[m + "gap"] = np.array(gaps)[::8, 1]
        instances[m] = np.array(cm).astype("f")
        stat = info[m] = supports(np.array(feet), mat, cache, m)
        stat.update(
            reload_max_error=float(abs(mat - raw[m]).max()),
            root_error=float(abs(mat[:, 0] - ref[0]).max()),
            contact=contact,
            enamel_distance_mm=gaps,
            nearest_frame=min(gaps, key=lambda t: t[1])[0],
            crawler_intersections=cross,
            minimum_y_separation_elsewhere_mm=round(float(1000 * external), 4),
            bvh_hits=hits,
        )
        print(
            m,
            contact,
            cross,
            {k: len(v) for k, v in hits.items()},
            stat["reload_max_error"],
            flush=True,
        )
    assert np.array_equal(instances["A"], instances["B"])
    cache["crawler"] = instances["B"]
    out = WORK / "fit.json" if fit else HERE / "proof/checks.json"
    out.write_text(json.dumps(info, indent=2, allow_nan=False) + "\n")
    if not fit:
        np.savez(WORK / "poses.npz", **cache)
    for m in "AB":
        x = info[m]
        assert x["reload_max_error"] < 1e-5 and x["root_error"] < 1e-5
        assert (
            x["nearest_frame"] == CONTACT
            and x["contact"]["gap_mm"] < 0.05
            and not x["crawler_intersections"]
        )
        assert x["estimated_support_margin_min_mm"] > 0 and x["sole_min_mm"] > -0.01
        assert max(row[-1] for row in x["side_f0_f1_drift_mm"]) < 0.2
        assert not any(
            v for k, v in x["bvh_hits"].items() if fit or not k.startswith("hem_")
        )


if __name__ == "__main__":
    check()
