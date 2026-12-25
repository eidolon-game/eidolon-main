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
from motion import CHAINS, END, HERE, LAND, READY, TAKE, path, read, upgrade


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
        == "53c2611735805fa5227e338641e22af510a6c7eb69c0150585088bca58b65759"
    )
    src = r"""
#include "rules.h"
#include <iostream>
using namespace EidolonLintelMantis;
int main(){
for (int hz:{30,60,120}) for (int stop:{0,1,2}){
    Attack a;
    if(!a.Begin(true,400))return 1;
    const float dt=1.f/hz;
    int start=0,land=0,ready=0;
    double d=0,m=0;
    for(int tick=1;tick<=hz*5;++tick){
        Phase before=a.Current;
        if(before==Phase::Dive){
            d+=a.DiveDistance(dt);
            if(stop && d>=320){d=320;a.Land(stop==2);}
        }
        if(a.Current==before)a.AdvanceTime(dt);
        if(before!=a.Current){
            if(before==Phase::Windup)start=tick;
            if(before==Phase::Dive){land=tick;m=a.DamageMultiplier();}
            if(a.Current==Phase::Ready){ready=tick;break;}
        }
    }
    std::cout<<hz<<" "<<stop<<" "<<start<<" "<<land<<" "<<ready<<" "<<d<<" "<<DropProgress(d,165,480)<<" "<<m<<"\n";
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
        hz, mode, leave, land, ready, cm, drop, mult = map(float, row.split())
        records.append(
            {
                "hz": int(hz),
                "case": ["free", "wall_example", "player_example"][int(mode)],
                "launch_tick": int(leave),
                "land_tick": int(land),
                "ready_tick": int(ready),
                "travel_cm": cm,
                "drop_fraction": drop,
                "damage_multiplier": mult,
            }
        )
    assert len(records) == 9
    return records


def vertex_order(work, rest, groups):
    raw = (work / "Mantis.glb").read_bytes()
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
    src = HERE / "Mantis.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src))
    sc = bpy.context.scene
    rig = bpy.data.objects["Mantid"]
    names = [b.name for b in rig.data.bones]
    ref = np.array([b.matrix_local for b in rig.data.bones])
    take = rig.animation_data.action
    assert (
        len(bpy.data.actions) == 2
        and take.name == TAKE
        and len(take.fcurves) == 109
        and len(names) == 26
    )
    assert all(
        "Root" not in fc.data_path and "scale" not in fc.data_path
        for fc in take.fcurves
    )
    assert all(i.packed_file for i in bpy.data.images if i.source == "FILE")
    saved = bpy.data.objects["Mantis18"]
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
    prior = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
    graph = bpy.context.evaluated_depsgraph_get()
    old = []
    for f in range(58):
        setf(sc, f)
        old.append(pts(mesh.evaluated_get(graph)))
    upgrade(rig, mesh)
    assert np.array_equal(ref, np.array([b.matrix_local for b in rig.data.bones]))
    for n, parent in prior.items():
        b = rig.data.bones[n]
        assert (b.parent.name if b.parent else None) == parent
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
        np.flatnonzero((labels == "Toe_" + leg) & (rest[:, 2] < 0.0001))
        for leg in CHAINS
    ]
    assert all(len(i) > 0 for i in tips)

    def patch(mask):
        idx = np.flatnonzero(mask)
        remap = np.full(len(labels), -1)
        remap[idx] = np.arange(len(idx))
        tri = remap[faces]
        return idx, tri[(tri >= 0).all(axis=1)].tolist()

    parts = CHAINS + ["Sickle_L", "Sickle_R", "Thorax"]
    patches = (
        [patch(np.char.endswith(labels, "_" + n)) for n in CHAINS]
        + [patch(np.isin(labels, ["Blade_" + s, "Fold_" + s])) for s in "LR"]
        + [patch(labels == "Thorax")]
    )
    lower = [patch(np.isin(labels, ["Shin_" + n, "Toe_" + n])) for n in CHAINS]
    graph = bpy.context.evaluated_depsgraph_get()
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "bones": names,
        "old_hierarchy": prior,
        "bind_unchanged": True,
        "mesh_triangles": len(faces),
        "rigid_triangles": True,
        "contact_hz": 600,
        "bvh_hz": 60,
        "tip_vertices": [len(i) for i in tips],
        "travel_m": path(END)[0],
        "land_f": LAND,
        "ready_f": READY,
        "rules_fixed_delta": probe(work),
    }
    d, h = np.array([path(f) for f in range(END + 1)]).T
    cache = {
        "names": names,
        "track": d,
        "height": h,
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
        space = []
        differences = []
        skin_errors = []
        for i in range(END * 10 + 1):
            f = i / 10
            setf(sc, f if mode == "B" else min(f, 57) if f < LAND else 0)
            p = pts(mesh.evaluated_get(graph))
            assert np.isfinite(p).all()
            m = np.array([rig.pose.bones[n].matrix for n in names])
            frames.append(m)
            if i % 10 == 0:
                if mode == "A" and i <= 570:
                    differences.append(abs(old[i // 10] - p).max())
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
                for leg, idx in zip(CHAINS, lower):
                    if tree(idx).overlap(trees[8]):
                        crossings.append([f, "Lower_" + leg, "Thorax"])
                for j, a in enumerate(trees):
                    for k, b in enumerate(trees[:j]):
                        if j == 8 and k < 6:
                            continue  # attached hips
                        if a.overlap(b):
                            crossings.append([f, parts[j], parts[k]])
            travel, height = path(f)
            p += [0, -travel, height]
            niche = p[:, 1] >= -1
            floor = 1.8 * (niche & (p[:, 1] <= 1) & (abs(p[:, 0]) <= 1))
            p[:, 2] -= floor
            low.append(p[:, 2].min())
            if niche.any():
                space.append(
                    [
                        0.875 - abs(p[niche, 0]).max(),
                        0.875 - p[niche, 1].max(),
                        4.2 - (p[:, 2] + floor).max(),
                    ]
                )
            for j, ids in enumerate(tips):
                feet[j].append(p[ids])
            if f < 53 or f >= 86:
                hull = ConvexHull([leg[-1].mean(axis=0)[:2] for leg in feet])
                center = m[names.index("Thorax"), :2, 3] - [0, travel]
                margins.append(
                    float(-max(hull.equations[:, :2] @ center + hull.equations[:, 2]))
                )
        mats = np.array(frames)
        z = np.array(low)
        cache[mode] = (mats[::10] @ inv).astype("f")
        cache[mode + "body"] = mats[::10, names.index("Thorax"), :3, 3]
        cache[mode + "feet"] = np.stack([np.mean(leg, axis=1) for leg in feet], axis=1)[
            ::10
        ]
        contacts = {}
        for leg, positions in zip(CHAINS, feet):
            pos = np.array(positions)
            windows = []
            for a, b in intervals(abs(pos[:, :, 2].min(1)) < 0.0005):
                block = pos[round(a * 10) : round(b * 10) + 1]
                worst = np.linalg.norm(block[:, :, :2] - block[0, :, :2], axis=2).max()
                windows.append([a, b, round(float(worst) * 1000, 4)])
            contacts[leg] = windows
        stat = info[mode] = {
            "support_frames_and_xy_drift_mm": contacts,
            "floor_min_mm": float(z.min() * 1000),
            "min_at_frame": z.argmin().item() / 10,
            "max_skin_error_mm": float(max(skin_errors)) * 1000,
            "niche_side_rear_overhead_mm": list(np.min(space, axis=0) * 1000),
            "min_stable_support_margin_mm": min(margins) * 1000,
            "bvh_pairs_crossings": crossings,
            "thorax_local_cm": {
                str(f): [
                    round(float(x) * 100, 3)
                    for x in mats[round(f * 10), names.index("Thorax"), :3, 3]
                ]
                for f in [0, 46, 52, 57, 64, 76, 82.2, 86, 89, 105, 118, 159, 206, 212]
            },
        }
        if mode == "A":
            initial = mats
            stat["master_max_vertex_error_mm"] = float(max(differences)) * 1000
        else:
            stat["reload_matrix_max"] = float(abs(mats - raw).max())
            stat["max_root_delta"] = float(
                abs(mats[:, names.index("Root")] - ref[names.index("Root")]).max()
            )
            stat["windup_0_to_46_matrix_max"] = float(
                abs(mats[:461] - initial[:461]).max()
            )
            stat["return_matrix_max"] = float(abs(mats[-1] - initial[0]).max())
            stat["air_gap_frames"] = intervals(z > 0.0005)
            stat["interrupted_at_320cm_lowest_z_cm"] = float(z[738]) * 100
        print(
            mode,
            contacts,
            stat["floor_min_mm"],
            stat["niche_side_rear_overhead_mm"],
            len(crossings),
            crossings[:3],
            flush=True,
        )
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    np.savez(work / "poses.npz", **cache)
    assert stat["reload_matrix_max"] < 1e-5 and stat["max_root_delta"] < 1e-6
    assert stat["windup_0_to_46_matrix_max"] < 1e-5 and stat["return_matrix_max"] < 1e-5
    assert (
        stat["min_stable_support_margin_mm"] > 0
        and min(stat["niche_side_rear_overhead_mm"]) > 0
    )
    assert (
        info["A"]["master_max_vertex_error_mm"] < 0.01
        and stat["max_skin_error_mm"] < 0.01
    )
    assert len(contacts) == 6 and all(len(w) == 2 for w in contacts.values())
    assert not crossings and stat["floor_min_mm"] > -0.5
    assert (
        len(stat["air_gap_frames"]) == 1
        and max(a[2] for w in contacts.values() for a in w) < 0.5
    )


if __name__ == "__main__":
    run(Path(sys.argv[-1]).resolve())
