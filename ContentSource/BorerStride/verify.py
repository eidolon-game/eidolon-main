"""Measure evaluated surfaces, independent loading and the preview's timing."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import (
    BODY,
    END,
    HERE,
    LEGS,
    NAMES,
    OPEN,
    PIV,
    READY,
    RIG,
    STEPS,
    STOP,
    TAKE,
    baseline,
    bind,
    clusters,
    path,
    pose,
    read,
)


def timing():
    header = HERE.parents[1] / "Source/Eidolon/Dungeons/EidolonMineBorerRules.h"
    assert (
        hashlib.sha256(header.read_bytes()).hexdigest()
        == "479a540807a0067eac9fb9ba58d84521d028bb2103b8acfd57350770c62a5f52"
    )
    code = """
#include "EidolonMineBorerRules.h"
#include <iostream>
using namespace EidolonMineBorer;
int main(){
for(int hz: {30,60,120})for(double limit:{770.,435.}) {
    Attack a;
    if(!a.Begin(true,890,0,0))return 1;
    const float dt=1.f/hz;
    int tick=0;
    double progress=0;
    std::cout<<hz<<" "<<limit;
    while(a.Current!=Phase::Ready && tick<10*hz){
        tick++;
        Phase before=a.Current;
        if(before==Phase::Approach)progress+=ApproachSpeedCm*std::min<double>(dt,a.Remaining);
        if(before==Phase::Charge){
            double left=limit-progress;
            double step=std::min(left,a.ChargeDistance(dt));
            progress+=step;
            if(step>=left)a.Stop();
        }
        if(before==a.Current)a.Advance(dt);
        if(a.Current!=before){
            std::cout<<" "<<tick;
            if(a.Current==Phase::Impact && (!a.DebrisCanHit(238,225,150) || a.DebrisCanHit(574,0,0)))return 2;
            if(a.Current==Phase::Recovery && (a.DamageMultiplier(-.41)!=1.65 || a.DamageMultiplier(-.40)!=.80))return 3;
        }
    }
    if(std::abs(progress-limit)>.001 || a.Current!=Phase::Ready)return 4;
    std::cout<<"\\n";
}}
"""
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-I",
            str(header.parent),
            "-x",
            "c++",
            "-",
            "-o",
            "test_borer",
        ],
        cwd=WORK,
        input=code,
        text=True,
        check=True,
    )
    rows = []
    for row in subprocess.check_output([WORK / "test_borer"], text=True).splitlines():
        hz, cm, start, go, stop, recovery, ready = map(int, row.split())
        rows.append(
            {
                "hz": hz,
                "stop_at_cm": cm,
                "windup": start,
                "charge": go,
                "impact": stop,
                "recovery": recovery,
                "ready": ready,
            }
        )
    assert len(rows) == 6
    return rows


def setf(f):
    bpy.context.scene.frame_set(int(f), subframe=f - int(f))


def matrices(rig):
    return np.array([rig.pose.bones[n].matrix for n in NAMES])


def world(obj, graph):
    obj = obj.evaluated_get(graph)
    p = np.empty(3 * len(obj.data.vertices), "f")
    obj.data.vertices.foreach_get("co", p)
    return p.reshape(-1, 3).astype(float) + np.array(obj.location)


def norm(x):
    return np.linalg.norm(x, axis=-1)


def area(p, t):
    a, b, c = p[t].transpose(1, 0, 2)
    return np.cross(b - a, c - a)


def groups(v, tri, mat, labels, objects):
    # Body, four muscles, separate tendons, ten individual digits, original components.
    out = {"shell": tri[labels[tri[:, 0]] < 0]}
    for j, name in enumerate(LEGS):
        for slot, tag in ((1, ""), (4, "digit"), (0, "tendon")):
            fs = tri[(mat == slot) & (labels[tri[:, 0]] == j)]
            if not len(fs):
                continue
            if not tag:
                out[name] = fs
            else:
                ids, local = np.unique(fs, return_inverse=True)
                cc = clusters(v[ids], local.reshape(-1, 3))[local.reshape(-1, 3)[:, 0]]
                for k in set(cc):
                    out[name + " " + tag + str(k)] = fs[cc == k]
    offset = len(v)
    for name, obj in list(objects.items())[1:]:
        out[name] = offset + np.array([p.vertices[:] for p in obj.data.polygons])
        offset += len(obj.data.vertices)
    result = {}
    for name, fs in out.items():
        ids, idx = np.unique(fs, return_inverse=True)
        result[name] = (ids, idx.reshape(-1, 3).tolist())
    return result


def contacts(g, p):
    box = {}
    cache = {}
    for n, (idx, _) in g.items():
        arr = p[idx]
        box[n] = (arr.min(0), arr.max(0))

    def mesh(n):
        if n not in cache:
            idx, faces = g[n]
            cache[n] = BVHTree.FromPolygons(p[idx].tolist(), faces, all_triangles=True)
        return cache[n]

    results = set()
    for i, n in enumerate(g):
        lo, hi = box[n]
        for other in list(g)[i + 1 :]:
            a, b = box[other]
            if (hi < a).any() or (b < lo).any():
                continue
            if mesh(n).overlap(mesh(other)):
                results.add(n + " / " + other)
    return results


def spans(j):
    window = STEPS[j]
    return [
        (a, b)
        for a, b in zip(
            [0] + [item[1] for item in window], [item[0] for item in window] + [END - 1]
        )
        if b > a
    ]


def analyze():
    src = HERE / "Borer.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src))
    saved = bpy.data.objects[RIG]
    assert len(saved.data.bones) == 17 and saved.animation_data.action.name == TAKE
    assert all(img.packed_file for img in bpy.data.images if img.source == "FILE")
    ref = np.array([saved.data.bones[n].matrix_local for n in NAMES])
    frames = np.unique(
        np.r_[
            np.arange((END - 1) * 12 + 1) / 12,
            STOP,
            OPEN,
            READY,
            *[np.array(s)[:, :2].ravel() for s in STEPS],
        ]
    )
    raw = []
    for f in frames:
        setf(f)
        raw.append(matrices(saved))
    objects, v, tri, mat, w, labels, low = read(WORK)
    rig = bind(objects, w)
    with bpy.data.libraries.load(str(src)) as (_, dest):
        dest.actions = [TAKE]
    rig.animation_data.action = bpy.data.actions[TAKE]
    assert np.array_equal(
        ref, np.array([rig.data.bones[n].matrix_local for n in NAMES])
    )
    graph = bpy.context.evaluated_depsgraph_get()
    g = groups(v, tri, mat, labels, objects)
    rest = np.concatenate(
        [
            np.array([vert.co[:] for vert in o.data.vertices]) + np.array(o.location)
            for o in objects.values()
        ]
    )
    assert np.allclose(rest[: len(v)], v)
    weights = w
    for k, obj in enumerate(list(objects.values())[1:]):
        rigid = np.zeros((len(obj.data.vertices), len(NAMES)))
        rigid[:, k + 2] = 1
        weights = np.vstack([weights, rigid])
    idxs = np.argsort(weights, axis=1)[:, -4:]
    cache = {
        "track": np.array([path(f) for f in range(END)]),
        "groups": idxs,
        "weights": np.take_along_axis(weights, idxs, axis=1),
    }
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "bones": NAMES,
        "body_vertices": len(v),
        "vertices": len(rest),
        "surface_hz": 60,
        "stance_hz": 720,
        "stop": STOP,
        "opening": OPEN,
        "ready": READY,
        "phase_ticks": timing(),
    }
    inv = np.linalg.inv(ref)
    blocks = [(i, np.where(weights[:, i] > 0)[0]) for i in range(len(NAMES))]

    def deform(m):
        p = np.zeros_like(rest)
        for i, ids in blocks:
            p[ids] += (rest[ids] @ m[i, :3, :3].T + m[i, :3, 3]) * weights[ids, i, None]
        return p

    active = tri[labels[tri[:, 0]] >= 0]
    reference = norm(area(v, active))
    assert reference.min() > 0
    soles = [np.where((labels == j) & (v[:, 2] < low[j] + 0.005))[0] for j in range(4)]
    leg = [np.where(labels == j)[0] for j in range(4)]
    assert all(np.all(w[sole, 7 + 3 * j] > 0.99999) for j, sole in enumerate(soles))
    info["sole_counts"] = [len(k) for k in soles]
    info["rest_clearance_mm"] = (low * 1000).tolist()
    exact = []
    error = []
    skin = []
    pivots = []
    model = []
    root = []
    keys = {}
    sets = {}
    for mode in "AB":
        transforms = []
        feet = []
        body = []
        first = None
        ratios = []
        flips = 0
        hit = []
        lowest = []
        nose = []
        previous = None
        for fi, f in enumerate(frames):
            if mode == "A" and not f.is_integer():
                continue
            if mode == "B":
                setf(f)
                mx = matrices(rig)
                error.append(abs(mx - raw[fi]).max())
                m = mx @ inv
                root.append(abs(m[0] - np.eye(4)).max())
                p = world(objects["Body"], graph)
                exact.append([p[q] - [0, path(f), 0] for q in soles])
                lowest.append(p[:, 2].min())
                if f in (
                    0,
                    30,
                    75,
                    84,
                    88.5,
                    92,
                    104,
                    115,
                    138,
                    STOP,
                    145,
                    OPEN,
                    164,
                    READY,
                    280,
                ):
                    keys[str(round(f, 4))] = (mx[1, :3, 3] * 100).round(4).tolist()
                if not f.is_integer():
                    continue
                model.append(abs(m - pose(f, low)).max())
                p = np.concatenate(
                    [p, *[world(o, graph) for o in list(objects.values())[1:]]]
                )
                skin.append(abs(deform(m) - p).max())
                for i, piv in enumerate(list(PIV.values())[1:], 2):
                    pivots.append(norm((m[i] - m[1])[:3] @ np.r_[piv, 1]))
            else:
                m = baseline(f)
                p = deform(m)
                lowest.append(p[:, 2].min())
            if first is None:
                first = p
            n = area(p, active)
            if previous is not None:
                flips += int(((n * previous).sum(1) <= 0).sum())
            previous = n
            r = norm(n) / reference
            ratios.append([r.min(), r.max(), np.percentile(r, 1), np.percentile(r, 99)])
            if mode == "A" and f not in (0, 30, 141, 156, 270):
                hit.append(hit[-1])
            else:
                hit.append(contacts(g, p))
            locs = []
            for j, k in enumerate(leg):
                locs.append([*p[soles[j], :2].mean(0), p[k, 2].min()])
            feet.append(locs - np.array([0, path(f), 0]))
            body.append(m[1, :3, :3] @ BODY + m[1, :3, 3])
            nose.append(-p[g["Head"][0], 1].min() * 100)
            for i, key in enumerate(PIV):
                m[1 + i, :3, 3] += m[1 + i, :3, :3] @ PIV[key]
            m[5:, :3, 3] += m[5:, :3, :3] @ BODY
            transforms.append(m)
        assert len(transforms) == END
        cache[mode] = np.array(transforms)
        cache[mode + "body"] = np.array(body)
        cache[mode + "feet"] = np.array(feet)
        sets[mode] = set.union(*hit)
        a = np.array(ratios)
        counts = {k: sum(k in h for h in hit) for k in sorted(sets[mode])}
        stats = info[mode] = {
            "floor_min_mm": float(min(lowest) * 1000),
            "return_mm": float(norm(first - p).max() * 1000),
            "head_forward_cm": [float(min(nose)), float(max(nose))],
            "head_at_charge_cm": float(nose[84]),
            "limb_area_ratio": [float(a[:, 0].min()), float(a[:, 1].max())],
            "limb_area_inner_98pct": [float(a[:, 2].min()), float(a[:, 3].max())],
            "normal_flips": flips,
            "contact_frames": counts,
        }
        print(
            mode,
            "flips",
            flips,
            "pairs",
            len(counts),
            "area",
            stats["limb_area_ratio"],
            "floor",
            stats["floor_min_mm"],
            flush=True,
        )
    stats["new_pairs"] = sorted(sets["B"] - sets["A"])
    stats["lost_pairs"] = sorted(sets["A"] - sets["B"])
    stats["torso_local_cm"] = keys
    stats["max_errors"] = {
        "reopened_matrix": float(max(error)),
        "root": float(max(root)),
        "plan_matrix_integer_frames": float(max(model)),
        "skin_mm": float(max(skin) * 1000),
        "hinges_mm": float(max(pivots) * 1000),
    }
    drift = []
    stance = []
    height = []
    for j, name in enumerate(LEGS):
        values = np.array([x[j] for x in exact])
        for a, b in spans(j):
            sample = values[(frames >= a) & (frames <= b)]
            xy = norm(sample[:, :, :2] - sample[0, :, :2]).max() * 1000
            z = abs(sample[:, :, 2].min(1)).max() * 1000
            drift.append(xy)
            height.append(z)
            stance.append(
                {
                    "leg": name,
                    "start": a,
                    "end": b,
                    "drift_mm": float(xy),
                    "height_mm": float(z),
                }
            )
    contacts_per_frame = np.zeros(len(frames), int)
    for row in stance:
        contacts_per_frame += (frames >= row["start"]) & (frames <= row["end"])
    stats["approach_min_support"] = int(contacts_per_frame[frames < 76].min())
    stats["settling_min_support"] = int(contacts_per_frame[frames >= 146.8].min())
    stats["support"] = stance
    stats["max_drift_mm"] = float(max(drift))
    stats["max_stance_height_mm"] = float(max(height))
    print(
        stats["new_pairs"],
        stats["lost_pairs"],
        stats["max_errors"],
        max(drift),
        max(height),
        stats["return_mm"],
        flush=True,
    )
    (HERE / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
    np.savez(WORK / "poses.npz", **cache)
    assert not flips and max(error) < 1e-5 and max(root) < 1e-6
    assert max(model) < 0.0001 and max(pivots) < 0.00001 and max(skin) < 0.00001
    assert max(drift) < 0.15 and max(height) < 1 and stats["floor_min_mm"] > -0.5
    assert stats["approach_min_support"] >= 2 and stats["settling_min_support"] >= 3
    assert stats["return_mm"] < 0.01
    assert not stats["new_pairs"] and not stats["lost_pairs"]
    for pair, count in stats["contact_frames"].items():
        if pair != "HindRight / RearRight":
            assert count == END
    assert stats["limb_area_ratio"][0] > 0.3 and stats["limb_area_ratio"][1] < 2.1


if __name__ == "__main__":
    WORK = Path(sys.argv[-1]).resolve()
    analyze()
