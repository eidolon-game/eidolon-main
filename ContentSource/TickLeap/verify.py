"""Rebind to #145, then measure the actual deformed mesh and the world-space contacts."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import END, HERE, LAND, LAUNCH, LEGS, READY, TAKE, distance, read


def pts(obj):
    co = np.empty(len(obj.data.vertices) * 3, "f")
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3).astype(float)


def setf(s, f):
    s.frame_set(int(f), subframe=f - int(f))


def intervals(mask):
    return np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2)


def probe(work):
    """Run the actual pure phase rules with a fixed float DeltaSeconds, no UE components."""
    import subprocess
    import tempfile

    code = r"""
#include "rules.h"
#include <iostream>
#include <iomanip>
int main() {
    using namespace EidolonOssuaryTick;
    for (int hz : {30,60,120}) {
        for (int stop : {0,1,2}) {
            Attack a;
            if (!a.Begin(true,400.*400.)) return 1;
            const float dt=1.f/hz;
            double distance=0;
            int leave=-1, land=-1, ready=-1;
            for (int i=1;i<=4*hz;++i) {
                const auto before=a.Current;
                if (before==Phase::Leap) {
                    const double step=a.LeapDistance(dt);
                    if (stop && distance+step>=156.8) {
                        distance=156.8;
                        if (!a.Land(stop==2)) return 2;
                        land=i;
                        continue;
                    }
                    distance+=step;
                }
                a.AdvanceTime(dt);
                if (a.Current==Phase::Leap && before==Phase::Windup) leave=i;
                if (a.Current==Phase::Recovery && before==Phase::Leap) land=i;
                if (a.Current==Phase::Ready) {ready=i;break;}
            }
            if (leave<0 || land<=leave || ready<=land) return 3;
            std::cout << hz << ' ' << stop << ' ' << leave << ' ' << land << ' ' << ready
                      << ' ' << std::setprecision(12) << distance << '\n';
        }
    }
}
"""
    header = (work / "rules.h").read_bytes()
    assert (
        hashlib.sha256(header).hexdigest()
        == "90006bc2d1d560683fc0416ed1e74db2d282632db437aa31ef7d7c303a8259c5"
    )
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        exe = Path(tmp) / "phase-test"
        subprocess.run(
            ["g++", "-std=c++17", "-I", str(work), "-x", "c++", "-", "-o", str(exe)],
            input=code,
            text=True,
            check=True,
        )
        results = subprocess.check_output([str(exe)], text=True)
    records = []
    for row in results.splitlines():
        hz, mode, leave, land, ready = map(int, row.split()[:5])
        cm = float(row.split()[5])
        assert abs(cm - (156.8 if mode else 313.6)) < 1e-4
        records.append(
            {
                "hz": hz,
                "case": ["free_miss", "stop_wall", "stop_player"][mode],
                "launch_tick": leave,
                "land_tick": land,
                "ready_tick": ready,
                "travel_cm": cm,
                "land_ms": round(land * 1000 / hz, 3),
                "ready_ms": round(ready * 1000 / hz, 3),
            }
        )
    assert len(records) == 9
    return records


def run(work):
    src = HERE / "Tick.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src))
    sc = bpy.context.scene
    rig = bpy.data.objects["TickRig"]
    names = [b.name for b in rig.data.bones]
    ref = np.array([b.matrix_local for b in rig.data.bones])
    (take,) = bpy.data.actions
    assert take.name == TAKE and len(take.fcurves) == 115 and len(names) == 29
    assert all(
        "Root" not in fc.data_path and "scale" not in fc.data_path
        for fc in take.fcurves
    )
    assert all(i.packed_file for i in bpy.data.images if i.source == "FILE")
    raw = []
    for i in range(END * 10 + 1):
        setf(sc, i / 10)
        raw.append(np.array([rig.pose.bones[n].matrix for n in names]))
    sc, rig, mesh, wind = read(work)
    assert np.array_equal(ref, np.array([b.matrix_local for b in rig.data.bones]))
    with bpy.data.libraries.load(str(src)) as (_, dest):
        dest.actions = [TAKE]
    inv = np.linalg.inv(ref)
    labels = np.array(
        [
            mesh.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
            for v in mesh.data.vertices
        ]
    )
    faces = np.array([p.vertices[:] for p in mesh.data.polygons])
    rest = pts(mesh)
    mixed = np.array(
        [sum(g.weight > 0 for g in v.groups) > 1 for v in mesh.data.vertices]
    )
    flex = faces[mixed[faces].any(axis=1)]

    def areas(p):
        a, b, c = p[flex].transpose(1, 0, 2)
        return np.linalg.norm(np.cross(b - a, c - a), axis=1)

    reference = areas(rest)
    assert reference.min() > 0

    def patch(idx):
        remap = np.full(len(labels), -1)
        remap[idx] = np.arange(len(idx))
        tri = remap[faces]
        return idx, tri[(tri >= 0).all(axis=1)].tolist()

    tips = [
        np.flatnonzero((labels == leg + "_Hook") & (rest[:, 2] < 0.0001))
        for leg in LEGS
    ]
    assert all(len(i) > 0 for i in tips)
    limbs = [patch(np.flatnonzero(np.char.startswith(labels, n + "_"))) for n in LEGS]
    jaws = [patch(np.flatnonzero(labels == "Fang" + s)) for s in "LR"]
    graph = bpy.context.evaluated_depsgraph_get()
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "bones": names,
        "bind_unchanged": True,
        "mesh_triangles": len(faces),
        "contact_hz": 600,
        "bvh_hz": 60,
        "hook_tip_vertices": [len(i) for i in tips],
        "travel_m": distance(END),
        "land_f": LAND,
        "ready_f": READY,
    }
    info["rules_fixed_delta"] = probe(work)
    cache = {"names": names, "track": np.array([distance(f) for f in range(END + 1)])}
    for mode in "AB":
        rig.animation_data.action = wind if mode == "A" else bpy.data.actions[TAKE]
        feet = [[] for _ in tips]
        frames = []
        low = []
        margins = []
        crossings = []
        stretch = []
        for i in range(END * 10 + 1):
            f = i / 10
            setf(sc, f if mode == "B" else min(f, 39) if f < LAND else 0)
            p = pts(mesh.evaluated_get(graph))
            p[:, 1] -= distance(f)
            assert np.isfinite(p).all()
            m = np.array([rig.pose.bones[n].matrix for n in names])
            frames.append(m)
            low.append(p[:, 2].min())
            for j, ids in enumerate(tips):
                feet[j].append(p[ids])
            if i % 10 == 0:

                def tree(section, points=p):
                    idx, tri = section
                    return BVHTree.FromPolygons(
                        points[idx].tolist(), tri, all_triangles=True
                    )

                trees = [tree(x) for x in limbs + jaws]
                parts = LEGS + ["FangL", "FangR"]
                for j, a in enumerate(trees):
                    for k, b in enumerate(trees[:j]):
                        if a.overlap(b):
                            crossings.append([f, parts[j], parts[k]])
                ratio = areas(p) / reference
                stretch.append([ratio.min(), ratio.max()])
            supports = [
                leg[-1].mean(axis=0)[:2] for leg in feet if leg[-1][:, 2].min() < 0.0005
            ]
            if len(supports) >= 4 and (f < 35 or f > 62):
                hull = ConvexHull(supports)
                center = m[names.index("Shield"), :2, 3] - [0, distance(f)]
                margins.append(
                    float(-max(hull.equations[:, :2] @ center + hull.equations[:, 2]))
                )
        mats = np.array(frames)
        z = np.array(low)
        cache[mode] = (mats[::10] @ inv).astype("f")
        cache[mode + "body"] = mats[::10, names.index("Shield"), :3, 3]
        mean = np.stack([np.mean(leg, axis=1) for leg in feet], axis=1)
        cache[mode + "feet"] = mean[::10]
        contacts = {}
        for leg, positions in zip(LEGS, feet):
            pos = np.array(positions)
            windows = []
            for a, b in intervals(pos[:, :, 2].min(1) < 0.0005):
                block = pos[a:b]
                worst = np.linalg.norm(block[:, :, :2] - block[0, :, :2], axis=2).max()
                windows.append(
                    [a.item() / 10, (b.item() - 1) / 10, round(float(worst) * 1000, 4)]
                )
            contacts[leg] = windows
        stat = info[mode] = {
            "support_frames_and_xy_drift_mm": contacts,
            "floor_min_mm": float(z.min() * 1000),
            "flex_min_frame": int(np.argmin(np.array(stretch)[:, 0])),
            "flex_max_frame": int(np.argmax(np.array(stretch)[:, 1])),
            "min_at_frame": z.argmin().item() / 10,
            "in_flight_peak_clearance_mm": float(z.max() * 1000),
            "flex_triangle_area_ratio": [
                float(np.min(stretch)),
                float(np.max(stretch)),
            ],
            "min_stable_support_margin_mm": min(margins) * 1000,
            "bvh_pairs_crossings": crossings,
            "shield_cm": {
                str(f): [
                    round(float(x) * 100, 3)
                    for x in mats[round(f * 10), names.index("Shield"), :3, 3]
                ]
                for f in [0, 33, 35, 39, 49, 58.2, 63, 74, 114, 139.2, 144]
            },
        }
        if mode == "A":
            initial = mats
        else:
            stat["reload_matrix_max"] = float(abs(mats - raw).max())
            stat["max_root_delta"] = float(
                abs(mats[:, names.index("Root")] - ref[names.index("Root")]).max()
            )
            stat["windup_0_to_35_matrix_max"] = float(
                abs(mats[:351] - initial[:351]).max()
            )
            stat["return_matrix_max"] = float(abs(mats[-1] - initial[0]).max())
            stat["air_gap_frames"] = [
                [a.item() / 10, (b.item() - 1) / 10] for a, b in intervals(z > 0.0005)
            ]
            stat["directional_advance_cm"] = {}
            shield = mats[:, names.index("Shield"), :3, 3].copy()
            shield[:, 1] -= np.array([distance(i / 10) for i in range(len(shield))])
            for mark in (0, 35, 39, 49, 58.2, 63, 74, 114, 139.2, 144):
                stat["directional_advance_cm"][str(mark)] = round(
                    float(-100 * shield[round(mark * 10), 1]), 3
                )
            stat["early_stop_examples"] = [
                {
                    "leap_ms": ms,
                    "travel_cm": round(980 * ms / 1000, 2),
                    "unused_cm": round(980 * (0.32 - ms / 1000), 2),
                    "sole_height_mm": round(
                        1000 * float(z[round((LAUNCH + ms * 0.06) * 10)]), 2
                    ),
                }
                for ms in (80, 160, 240, 320)
            ]
        print(mode, stat, flush=True)
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    np.savez(work / "poses.npz", **cache)
    assert stat["reload_matrix_max"] < 1e-5 and stat["max_root_delta"] < 1e-6
    assert stat["windup_0_to_35_matrix_max"] < 1e-5 and stat["return_matrix_max"] < 1e-5
    assert stat["min_stable_support_margin_mm"] > 0
    assert len(contacts) == 8 and all(len(w) == 2 for w in contacts.values())
    assert not crossings and stat["floor_min_mm"] > -0.5
    assert (
        len(stat["air_gap_frames"]) == 1
        and max(a[2] for w in contacts.values() for a in w) < 0.5
    )


if __name__ == "__main__":
    run(Path(sys.argv[-1]).resolve())
