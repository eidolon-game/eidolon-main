"""Rebind to #112 and measure actual hook, anchor and filament motion."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import CYCLE, END, HERE, STRIKE, TAKE, read

sys.path.insert(0, str(HERE.parents[1] / "Studio/Tools/scripts/review_visual"))
from leech_readback import extract, xyz
from leech_rig import arr, load

BAND = "Filament vulnerability band"
HOOKS = ["Upper hook sheath " + str(i) for i in [1, 2, 3]]


def rules(work):
    assert (
        hashlib.sha256((work / "rules.h").read_bytes()).hexdigest()
        == "e5cda53e837d7514cd861015f7bb566b823ffdd3b20eb7f9f4e021520d68d610"
    )
    src = r"""
#include "rules.h"
#include <iostream>
using namespace EidolonMortarLeech;
int main(){
for (int hz:{30,60,120}) {
    Attack a;
    if(!a.Begin(300,0,480))return 1;
    const float dt=1.f/hz;
    int event=0,end=0,ready=0,signals=0;
    for(int tick=1;tick<=hz*4;++tick){
        Phase before=a.Current;
        if(a.Advance(dt)){
            ++signals;
            event=tick;
            if(!a.Contains(155.6,0,0)|| !a.Contains(300,0,0)||!a.Contains(480,30,80)
             ||a.Contains(481,0,0)||a.Contains(300,31,0)||a.Contains(300,0,81))return 2;
            auto blocked=a;
            blocked.LengthCm=240;
            if(blocked.Contains(300,0,0))return 3;
        }
        if(a.Current!=before){
            if(before==Phase::Strike)end=tick;
            if(a.Current==Phase::Ready){ready=tick;break;}
        }
    }
    if(signals!=1 || !ready || a.Contains(300,0,0))return 4;
    std::cout<<hz<<" "<<event<<" "<<end<<" "<<ready<<" "<<signals<<"\n";
}}
"""
    subprocess.run(
        ["c++", "-std=c++17", "-x", "c++", "-", "-o", "probe_rules"],
        cwd=work,
        input=src,
        text=True,
        check=True,
    )
    records = []
    for row in subprocess.check_output([work / "probe_rules"], text=True).splitlines():
        hz, event, end, ready, count = map(int, row.split())
        records.append(
            {
                "hz": hz,
                "strike_tick": event,
                "recovery_tick": end,
                "ready_tick": ready,
                "signals": count,
            }
        )
    assert len(records) == 3
    return records


def setf(sc, f):
    sc.frame_set(int(f), subframe=f - int(f))


def matrices(rig, names):
    return np.array([rig.pose.bones[n].matrix for n in names])


def surfaces(pair, faces):
    # Reuse the UV split of #112. Keep the insertion and distal half separate.
    result = {}
    pr = pair[0]["meshes"][0]["primitives"][4]
    uv = arr(pair, pr["attributes"]["TEXCOORD_0"])
    offset = faces[HOOKS[0]].min()
    for name in HOOKS + [BAND]:
        tri = faces[name]
        if name in HOOKS:
            result["distal" + name] = tri[np.max(uv[tri - offset, 1], axis=1) <= 0.5]
    lookup = {}
    for name, fs in {**faces, **result}.items():
        ids, idx = np.unique(fs, return_inverse=True)
        assert len(ids) > 0
        lookup[name] = (ids, idx.reshape(-1, 3).tolist())
    return lookup


def check_surfaces(lookup, p):
    boxes = {}
    for name, (ids, _) in lookup.items():
        v = p[ids]
        boxes[name] = (v.min(0), v.max(0))
    cache = {}

    def bvh(name):
        if name not in cache:
            ids, tri = lookup[name]
            cache[name] = BVHTree.FromPolygons(p[ids].tolist(), tri, all_triangles=True)
        return cache[name]

    def hit(a, b):
        x, y = boxes[a]
        u, v = boxes[b]
        return not ((y < u).any() or (v < x).any()) and bool(bvh(a).overlap(bvh(b)))

    contacts = set()
    distal = []
    for n in HOOKS + [BAND]:
        for other in lookup:
            if other == n or other.startswith("distal"):
                continue
            if hit(n, other):
                contacts.add(n + " / " + other)
                if n in HOOKS and hit("distal" + n, other):
                    distal.append([n, other])
        if n in HOOKS:
            assert n + " / Upper hook hinge " + n[-1] in contacts
    return contacts, distal


def norm(v):
    return np.linalg.norm(v, axis=-1)


def run(work):
    src = HERE / "Leech.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src))
    sc = bpy.context.scene
    rig = bpy.data.objects["MortarLeech_Rig"]
    names = [b.name for b in rig.data.bones]
    ref = np.array([b.matrix_local for b in rig.data.bones])
    take = rig.animation_data.action
    assert (
        len(bpy.data.actions) == 2
        and take.name == TAKE
        and len(take.fcurves) == 44
        and len(names) == 12
    )
    assert all(
        "Root" not in fc.data_path
        and "rotation_quaternion" in fc.data_path
        and len(fc.modifiers) == 1
        for fc in take.fcurves
    )
    assert all(i.packed_file for i in bpy.data.images if i.source == "FILE")
    raw = []
    period = round(CYCLE * 5)
    for i in range(2 * period + 1):
        setf(sc, i / 5)
        raw.append(matrices(rig, names))
    sc, rig, mesh, act = read(work)
    assert np.array_equal(ref, np.array([b.matrix_local for b in rig.data.bones]))
    with bpy.data.libraries.load(str(src)) as (_, dest):
        dest.actions = [TAKE]
    inv = np.linalg.inv(ref)
    pair = load(work / "Leech.glb")
    part, faces, tri, data = extract(pair)
    assert np.array_equal(np.array([p.vertices[:] for p in mesh.data.polygons]), tri)
    rest = np.array([v.co[:] for v in mesh.data.vertices])
    assert abs(rest - data["POSITION"][:, [0, 2, 1]] * [1, -1, 1]).max() < 1e-5
    order = [
        names.index(pair[0]["nodes"][i]["name"]) for i in pair[0]["skins"][0]["joints"]
    ]
    assert order == list(range(12))
    blocks = []
    for j in range(12):
        ids, k = np.where((data["JOINTS_0"] == j) & (data["WEIGHTS_0"] > 0))
        blocks.append((ids, rest[ids], data["WEIGHTS_0"][ids, k, None]))
    base = np.concatenate(
        [
            np.arange(r.start, r.stop)
            for k, r in part.items()
            if k.startswith(("Ground", "Adhesion", "Mineral"))
        ]
    )
    pads = [r for k, r in part.items() if k.startswith("Adhesion")]
    assert len(base) == 6461 and len(pads) == 8
    lookup = surfaces(pair, faces)
    graph = bpy.context.evaluated_depsgraph_get()
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "bones": names,
        "bind_unchanged": True,
        "mesh_triangles": len(tri),
        "contact_hz": 300,
        "bvh_hz": 60,
        "base_vertices": len(base),
        "pads": len(pads),
        "cycle_frames": CYCLE,
        "strike_frame": STRIKE,
        "rules_fixed_delta": rules(work),
    }
    cache = {"names": names}
    soft = faces["Anchored soft column"]

    def normals(p):
        a, b, c = p[soft].transpose(1, 0, 2)
        return np.cross(b - a, c - a)

    reference = norm(normals(rest))
    assert reference.min() > 0
    for mode in "AB":
        rig.animation_data.action = act if mode == "A" else bpy.data.actions[TAKE]
        frames = []
        low = []
        margins = []
        contacts = []
        free = []
        tips = []
        skin_errors = []
        extremes = []
        attachment = []
        areas = []
        marks = []
        bands = []
        spans = []
        flips = 0
        last = None
        start = None
        for i in range(2 * period + 1):
            f = i / 5
            setf(sc, f if mode == "B" else 360 * (i % period) / period)
            m = matrices(rig, names)
            p = xyz(mesh.evaluated_get(graph))
            assert np.isfinite(p).all()
            frames.append(m)
            low.append(p[:, 2].min())
            extremes.append(-p[:, 1].min())
            tips.append(
                p[part["Filament point"]][p[part["Filament point"], 1].argmin()].copy()
            )
            bands.append(p[part[BAND]].mean(axis=0))
            attachment.append(norm(p[base] - rest[base]).max())
            margins.append(max(abs(p[r, 2].min() - 0.001) for r in pads))
            if i % 5 == 0:
                skin = m @ inv
                pred = np.zeros_like(rest)
                for j, (ids, co, wt) in enumerate(blocks):
                    pred[ids] += (co @ skin[j, :3, :3].T + skin[j, :3, 3]) * wt
                skin_errors.append(abs(pred - p).max())
                n = normals(p)
                if i:
                    assert last is not None
                    flips += int(((last * n).sum(axis=1) <= 0).sum())
                last = n
                ratio = norm(n) / reference
                areas.append([ratio.min(), ratio.max()])
                contact, distant = check_surfaces(lookup, p)
                contacts.append(contact)
                if distant:
                    free.append([f, distant])
                marks.append([[*p[r, :2].mean(axis=0), p[r, 2].min()] for r in pads])
            if i in (0, period, 2 * period):
                if not i:
                    start = p
                assert start is not None
                spans.append(float(norm(p - start).max() * 1000))
        mats = np.array(frames)
        reach = -np.array(tips)[:, 1] * 100
        assert len(marks) == END
        cache[mode] = (mats[::5] @ inv).astype("f")
        cache[mode + "body"] = mats[::5, names.index("Mantle"), :3, 3]
        cache[mode + "feet"] = np.array(marks)
        cache[mode + "tip"] = np.array(tips)[::5]
        cache[mode + "band"] = np.array(bands)[::5]
        stats = info[mode] = {
            "floor_min_mm": float(min(low) * 1000),
            "max_skin_error_mm": float(max(skin_errors)) * 1000,
            "anchor_drift_mm": float(max(attachment) * 1000),
            "max_adhesion_height_error_mm": float(max(margins) * 1000),
            "distal_hits": free,
            "contact_pairs": {
                k: sum(k in row for row in contacts)
                for k in sorted(set.union(*contacts))
            },
            "column_flips": flips,
            "column_area_ratio": [float(np.min(areas)), float(np.max(areas))],
            "max_forward_extent_cm": float(max(extremes) * 100),
            "max_tip_reach_cm": float(max(reach)),
            "max_tip_frame": int(reach[:period].argmax()) / 5,
            "tip_xyz_cm": {
                str(f): [round(float(x) * 100, 4) for x in tips[round(f * 5)]]
                for f in [
                    0,
                    20,
                    34,
                    45,
                    50,
                    51,
                    55,
                    58,
                    61.8,
                    66,
                    74,
                    81,
                    91,
                    110,
                    133.8,
                    184.8,
                    267.6,
                ]
            },
            "residual_to_480_at_strike_cm": float(480 - reach[255]),
            "cycle_seam_mm": spans,
            "second_cycle_max_matrix_error": float(
                abs(mats[period:] - mats[: period + 1]).max()
            ),
            "max_root_delta": float(abs(mats[:, 0] - ref[0]).max()),
        }
        if mode == "B":
            stats["reload_matrix_max"] = float(abs(mats - raw).max())
            stats["new_contacts_vs_A"] = sorted(
                set(stats["contact_pairs"]) - set(info["A"]["contact_pairs"])
            )
        print(
            mode,
            stats["max_tip_frame"],
            stats["max_tip_reach_cm"],
            stats["column_area_ratio"],
            len(free),
            stats["column_flips"],
            stats["cycle_seam_mm"],
            stats.get("new_contacts_vs_A"),
            flush=True,
        )
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    np.savez(work / "poses.npz", **cache)
    assert stats["reload_matrix_max"] < 1e-5 and stats["max_root_delta"] < 1e-6
    assert (
        stats["second_cycle_max_matrix_error"] < 0.0001
        and max(stats["cycle_seam_mm"]) < 0.01
    )
    assert (
        stats["anchor_drift_mm"] < 0.01 and stats["max_adhesion_height_error_mm"] < 0.01
    )
    assert stats["max_skin_error_mm"] < 0.01 and not stats["column_flips"] and not free
    assert not stats["new_contacts_vs_A"]
    assert (
        abs(stats["max_tip_frame"] - STRIKE) < 0.21
        and abs(stats["tip_xyz_cm"]["51"][0]) < 1
    )


if __name__ == "__main__":
    run(Path(sys.argv[-1]).resolve())
