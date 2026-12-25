"""Measure registered mesh contacts and reattach both clips to the master derivative."""

import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial import ConvexHull, cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import BEAM, END, HERE, HIT, LEGS, READY, TAKE, distance, plants, read


def pts(obj):
    co = np.empty(len(obj.data.vertices) * 3, "f")
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3).astype(float)


def setf(s, f):
    s.frame_set(int(f), subframe=f - int(f))


def intervals(mask):
    return [
        (int(a) / 10, (int(b) - 1) / 10)
        for a, b in np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2)
    ]


def probe(work):
    h = work / "rules.h"
    assert (
        hashlib.sha256(h.read_bytes()).hexdigest()
        == "f97cb5dfc7f5599ce17d674c28aeb9e188c261e9c20b734b93c76392aada1da2"
    )
    src = r"""
#include "rules.h"
#include <iostream>
using namespace EidolonMarrowRam;
int main(){
for (int hz:{30,60,120}) for (double target:{900.,616.,692.,400.}){
    Attack a;
    if(!a.Begin(true,400))return 1;
    const float dt=1.f/hz;
    int second=0,start=0,land=0,ready=0;
    double d=0,m=0;
    for(int tick=1;tick<=hz*5;++tick){
        Phase before=a.Current;
        if(before==Phase::Charge){
            d+=a.ChargeDistance(dt);
            if(target<900 && d>=target-1.e-6){d=target;a.Stop(target==400?Impact::Player:Impact::Obstacle);}
        }
        if(a.Current==before)a.AdvanceTime(dt);
        if(before!=a.Current){
            if(before==Phase::FirstScrape)second=tick;
            if(before==Phase::SecondScrape)start=tick;
            if(before==Phase::Charge){land=tick;m=a.DamageMultiplier();}
            if(a.Current==Phase::Ready){ready=tick;break;}
        }
    }
    std::cout<<hz<<" "<<target<<" "<<second<<" "<<start<<" "<<land<<" "<<ready<<" "<<d<<" "<<m<<"\n";
}}
"""
    subprocess.run(
        ["c++", "-std=c++17", "-x", "c++", "-", "-o", "probe"],
        cwd=work,
        input=src,
        text=True,
        check=True,
    )
    records = []
    for row in subprocess.check_output([work / "probe"], text=True).splitlines():
        hz, target, second, leave, land, ready, cm, mult = map(float, row.split())
        records.append(
            {
                "hz": int(hz),
                "case": {
                    900: "free",
                    616: "visible_beam",
                    692: "hypothesis_73cm",
                    400: "player_example",
                }[target],
                "second_scrape_tick": int(second),
                "launch_tick": int(leave),
                "land_tick": int(land),
                "ready_tick": int(ready),
                "travel_cm": cm,
                "damage_multiplier": mult,
            }
        )
    assert len(records) == 12
    return records


def vertex_order(work, rest, groups):
    raw = (work / "Ram.glb").read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + n])
    out = []
    _unique, idx, inverse = np.unique(
        rest, axis=0, return_index=True, return_inverse=True
    )
    assert np.array_equal(groups[idx][inverse], groups)
    tree = cKDTree(rest)
    for pr in doc["meshes"][0]["primitives"]:
        a = doc["accessors"][pr["attributes"]["POSITION"]]
        v = doc["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126 and v.get("byteStride", 12) == 12
        pos = np.frombuffer(
            raw,
            "f",
            3 * a["count"],
            28 + n + v.get("byteOffset", 0) + a.get("byteOffset", 0),
        ).reshape(-1, 3)
        diff, k = tree.query(pos[:, [0, 2, 1]] * [1, -1, 1])
        assert diff.max() < 1e-6
        out.extend(groups[k])
    assert len(out) == len(rest)
    return np.array(out)


def run(work):
    src = HERE / "Ram.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src))
    sc = bpy.context.scene
    rig = bpy.data.objects["Ram"]
    names = [b.name for b in rig.data.bones]
    ref = np.array([b.matrix_local for b in rig.data.bones])
    take = rig.animation_data.action
    assert (
        len(bpy.data.actions) == 2
        and take.name == TAKE
        and len(take.fcurves) == 59
        and len(names) == 15
    )
    assert all(
        "Root" not in fc.data_path and "scale" not in fc.data_path
        for fc in take.fcurves
    )
    assert all(i.packed_file for i in bpy.data.images if i.source == "FILE")
    saved = bpy.data.objects["MarrowRam19"]
    original_groups = [
        saved.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
        for v in saved.data.vertices
    ]
    saved_positions = pts(saved)
    raw = []
    for i in range(END * 10 + 1):
        setf(sc, i / 10)
        raw.append(np.array([rig.pose.bones[n].matrix for n in names]))
    sc, rig, mesh, wind = read(work)
    assert np.array_equal(ref, np.array([b.matrix_local for b in rig.data.bones]))
    with bpy.data.libraries.load(str(src)) as (_, dest):
        dest.actions = [TAKE]
    inv = np.linalg.inv(ref)
    assert all(sum(g.weight > 0 for g in v.groups) == 1 for v in mesh.data.vertices)
    labels = np.array(
        [
            mesh.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
            for v in mesh.data.vertices
        ]
    )
    faces = np.array([p.vertices[:] for p in mesh.data.polygons])
    rest = pts(mesh)
    assert np.array_equal(rest, saved_positions) and np.array_equal(
        labels, original_groups
    )
    groups = np.array([names.index(n) for n in labels])
    assert not np.ptp(groups[faces], axis=1).any()
    tips = [
        np.flatnonzero((labels == "Hoof_" + leg) & (rest[:, 2] < 0.0001))
        for leg in LEGS
    ]
    assert all(len(i) > 0 for i in tips)

    def patch(mask):
        idx = np.flatnonzero(mask)
        remap = np.full(len(labels), -1)
        remap[idx] = np.arange(len(idx))
        tri = remap[faces]
        return idx, tri[(tri >= 0).all(axis=1)].tolist()

    # Detect separated joints and non-adjacent penetration using actual triangles.
    parts = names[1:]
    patches = [patch(labels == name) for name in parts]
    parents = {b.name: b.parent.name for b in rig.data.bones if b.parent}
    graph = bpy.context.evaluated_depsgraph_get()
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "bones": names,
        "parents": parents,
        "bind_unchanged": True,
        "mesh_triangles": len(faces),
        "rigid_triangles": True,
        "contact_hz": 600,
        "bvh_hz": 60,
        "sole_vertices": [len(i) for i in tips],
        "travel_m": distance(END),
        "beam_near_m": BEAM,
        "hit_f": HIT,
        "ready_f": READY,
        "rules_fixed_delta": probe(work),
    }
    cache = {
        "names": names,
        "track": np.array([distance(f) for f in range(END + 1)]),
        "groups": vertex_order(work, rest, groups),
    }
    for mode in "AB":
        for b in rig.pose.bones:
            b.matrix_basis.identity()
        rig.animation_data.action = wind if mode == "A" else bpy.data.actions[TAKE]
        feet = [[] for _ in tips]
        frames = []
        low = []
        margins = []
        crossings = []
        open_joints = []
        space = []
        gaps = []
        skin_errors = []
        shoulders = {leg: [] for leg in LEGS[:2]}
        for i in range(END * 10 + 1):
            f = i / 10
            setf(sc, f if mode == "B" else min(f, 69) if f < HIT else 0)
            p = pts(mesh.evaluated_get(graph))
            assert np.isfinite(p).all()
            m = np.array([rig.pose.bones[n].matrix for n in names])
            frames.append(m)
            if i % 10 == 0:
                skin = m @ inv
                pred = (
                    np.einsum("ijk,ik->ij", skin[groups, :3, :3], rest)
                    + skin[groups, :3, 3]
                )
                skin_errors.append(abs(pred - p).max())

                def tree(section, points=p):
                    idx, tri = section
                    return BVHTree.FromPolygons(
                        points[idx].tolist(), tri, all_triangles=True
                    )

                trees = [tree(x) for x in patches]
                for j, a in enumerate(trees):
                    for k, b in enumerate(trees[:j]):
                        hits = a.overlap(b)
                        overlap = bool(hits)
                        if parts[k] == "Head" and parts[j] in (
                            "Upper_Fore_L",
                            "Upper_Fore_R",
                        ):
                            # Overlapping neck/shoulder surfaces already occur in #149 at rest.
                            # Record separately even when contact is lost in the recoil.
                            shoulders[parts[j][6:]].append(len(hits))
                            continue
                        attached = (
                            parts[k] == parents[parts[j]]
                            or parts[j] == parents[parts[k]]
                        )
                        if attached and not overlap:
                            open_joints.append([f, parts[j], parts[k]])
                        if not attached and overlap:
                            crossings.append([f, parts[j], parts[k]])
            travel = distance(f)
            p[:, 1] -= travel
            # The leading vertex remains inside the lateral and vertical beam span.
            front = p[:, 1].argmin()
            assert (
                abs(p[front, 0]) < 1.2
                and 0 < p[front, 2] < 1.9
                and labels[front] == "Head"
            )
            gaps.append([BEAM + p[front, 1], p[front, 0], p[front, 2]])
            low.append(p[:, 2].min())
            space.append([abs(p[:, 0]).max(), p[:, 2].max()])
            for j, ids in enumerate(tips):
                feet[j].append(p[ids])
            if f >= 102 and all(leg[-1][:, 2].min() < 0.0005 for leg in feet):
                hull = ConvexHull([leg[-1].mean(axis=0)[:2] for leg in feet])
                center = m[names.index("Barrel"), :2, 3] - [0, travel]
                margins.append(
                    float(-max(hull.equations[:, :2] @ center + hull.equations[:, 2]))
                )
        mats = np.array(frames)
        z = np.array(low)
        gap = np.array(gaps)
        cache[mode] = (mats[::10] @ inv).astype("f")
        cache[mode + "body"] = mats[::10, names.index("Barrel"), :3, 3]
        cache[mode + "feet"] = np.stack([np.mean(leg, axis=1) for leg in feet], axis=1)[
            ::10
        ]
        cache[mode + "gap"] = gap[::10]
        contacts = {}
        locks = {}
        rakes = {}
        for leg, positions in zip(LEGS, feet):
            pos = np.array(positions)

            def window(a, b, arr=pos):
                block = arr[round(a * 10) : round(b * 10) + 1]
                worst = np.linalg.norm(block[:, :, :2] - block[0, :, :2], axis=2).max()
                return [a, b, round(float(worst) * 1000, 4)]

            contacts[leg] = [
                window(a, b) for a, b in intervals(abs(pos[:, :, 2].min(1)) < 0.0005)
            ]
            locks[leg] = [window(a, b) for a, b, _, _ in plants[leg]]
            if leg.startswith("Fore"):
                a, b = (21, 33) if leg.endswith("L") else (56, 67)
                rakes[leg] = window(a, b)
        stat = info[mode] = {
            "support_frames_and_xy_drift_mm": contacts,
            "planted_windows_mm": locks,
            "intentional_scrapes_mm": rakes,
            "floor_min_mm": float(z.min() * 1000),
            "min_at_frame": z.argmin().item() / 10,
            "max_skin_error_mm": float(max(skin_errors)) * 1000,
            "half_width_height_mm": list(np.max(space, axis=0) * 1000),
            "min_four_hoof_recovery_margin_mm": min(margins) * 1000,
            "bvh_pairs_crossings": crossings,
            "open_joints": open_joints,
            "head_shoulder_triangle_pairs": {
                leg: {
                    "frames_in_contact": int(np.count_nonzero(c)),
                    "rest": c[0],
                    "max": max(c),
                    "max_at_f": int(np.argmax(c)),
                    "max_f0_to_f67": max(c[:68]),
                }
                for leg, c in shoulders.items()
            },
            "min_beam_gap_mm": float(gap[:, 0].min() * 1000),
            "beam_contact_0_5mm_f": intervals(abs(gap[:, 0]) < 0.0005),
            "beam_contact_0_01mm_f": intervals(abs(gap[:, 0]) < 0.00001),
            "beam_gap_x_z_mm": {
                str(f): [round(float(x) * 1000, 4) for x in gap[round(f * 10)]]
                for f in [0, 67, 69, 99, 99.8, 100, 100.4, 102, 108, 119, 150, 217]
            },
            "barrel_local_cm": {
                str(f): [
                    round(float(x) * 100, 3)
                    for x in mats[round(f * 10), names.index("Barrel"), :3, 3]
                ]
                for f in [
                    0,
                    67,
                    69,
                    73,
                    76.9,
                    84.5,
                    92.3,
                    99.8,
                    100.4,
                    102,
                    108,
                    119,
                    141,
                    175,
                    217,
                ]
            },
        }
        if mode == "A":
            initial = mats
        else:
            stat["reload_matrix_max"] = float(abs(mats - raw).max())
            stat["max_root_delta"] = float(
                abs(mats[:, names.index("Root")] - ref[names.index("Root")]).max()
            )
            stat["scrape_0_to_67_matrix_max"] = float(
                abs(mats[:671] - initial[:671]).max()
            )
            stat["return_matrix_max"] = float(abs(mats[-1] - initial[0]).max())
            stat["air_gap_frames"] = intervals(z > 0.0005)
            stat["lowest_after_scrapes_mm"] = float(z[670:].min() * 1000)
            stat["impact_window_f"] = [round(HIT, 1), round(READY, 1)]
            for leg, ids in zip(LEGS, feet):
                for a, b, _, _ in plants[leg]:
                    contact = np.array(ids[round(10 * a) : round(10 * b) + 1])[:, :, 2]
                    assert abs(contact).max() < 0.0005
            assert np.max(np.abs(gap[998:1005, 0])) < 1e-5
            assert np.min(gap[:998, 0]) > 0
            assert np.min(gap[1005:, 0]) > 0

            stat["max_plant_xy_drift_mm"] = max(
                w[2] for spans in locks.values() for w in spans
            )
        print(
            mode,
            "floor",
            stat["floor_min_mm"],
            "gap",
            stat["min_beam_gap_mm"],
            "joint gaps",
            len(open_joints),
            open_joints[:3],
            "crossings",
            len(crossings),
            crossings[:3],
            flush=True,
        )
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    np.savez(work / "poses.npz", **cache)
    assert stat["reload_matrix_max"] < 1e-5 and stat["max_root_delta"] < 1e-6
    assert stat["scrape_0_to_67_matrix_max"] < 1e-5 and stat["return_matrix_max"] < 1e-5
    assert (
        stat["min_four_hoof_recovery_margin_mm"] > 0
        and stat["max_skin_error_mm"] < 0.01
    )
    assert stat["max_plant_xy_drift_mm"] < 0.5 and stat["floor_min_mm"] > -0.5
    assert (
        stat["beam_contact_0_01mm_f"] == [(HIT, 100.4)]
        and stat["min_beam_gap_mm"] > -0.1
    )
    assert not open_joints and not crossings


if __name__ == "__main__":
    run(Path(sys.argv[-1]).resolve())
