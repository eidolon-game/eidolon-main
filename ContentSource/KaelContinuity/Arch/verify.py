"""Reopen both files. Measure the foot in world space and wrist in actor space."""

import sys, json, subprocess
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, END, CASES

PATH = H / "studio.blend"
stamp = b.sha(PATH)


def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["Kael"]


def frame(s, f):
    s.frame_set(int(f), subframe=f % 1)


def coords(o):
    p = np.empty(3 * len(o.data.vertices), dtype="f")
    o.data.vertices.foreach_get("co", p)
    return p.reshape(-1, 3)


def pose(k):
    return np.array([p.matrix for p in k.pose.bones])


def stats(v, t):
    worst = [-1]
    low = v[:, :, :, 2].min((1, 2))
    for j in range(2):
        for vert in v[:, j].transpose(1, 0, 2):
            for a, c in np.flatnonzero(np.diff(np.r_[False, vert[:, 2] < 0.002, False])).reshape(
                -1, 2
            ):
                e = np.linalg.norm(vert[a:c, :2] - vert[a, :2], axis=1) * 1000
                if e.max() > worst[0]:
                    worst = [e.max(), t[a], t[a + e.argmax()], j]
    return dict(
        max_slip_mm=worst,
        lowest_mm=1000 * low.min(),
        at=t[low.argmin()],
        contacts=[
            [
                [float(t[a]), float(t[c - 1])]
                for a, c in np.flatnonzero(np.diff(np.r_[False, f < 0.002, False])).reshape(-1, 2)
            ]
            for f in v[:, :, :, 2].min(2).T
        ],
    )


def split(body):
    groups = {}
    for name in (
        "Oliva",
        "Lino",
        "Costa tinta",
        "Cuoio",
        "Pelle ingrassata",
        "Panno",
        "Ottone",
        "Spalle",
        "Guardolo",
    ):
        o = body["Kael | " + name]
        v = coords(o)
        tri = np.array([p.vertices[:] for p in o.data.polygons])
        x, _y, z = v[tri].mean(1).T

        def part(key, mask, tri=tri, o=o):
            ids, remap = np.unique(tri[mask].ravel(), return_inverse=True)
            groups[key] = (o, ids, remap.reshape(-1, 3).tolist())

        if name in ["Guardolo", "Panno", "Pelle ingrassata"]:
            part(name + "Left", (x > 0.002) & (z < 0.60))
            part(name + "Right", (x < -0.002) & (z < 0.60))
        if name == "Oliva":
            for k, s in zip([1, -1], "LR"):
                part("hand" + s, (k * x > 0.26) & (z < 0.92))
                part("face" + s, (k * x >= 0) & (z > 1.45))
        elif name in ["Lino", "Costa tinta", "Cuoio"]:
            for k, s in zip([1, -1], "LR"):
                part(name + s, (x * k > 0.26) & (z < 1.135))
            part(name, (abs(x) < 0.197) & (z > 0.79))
        else:
            part(name, (z > 0.52) & ((abs(x) < 0.225) if name == "Ottone" else True))
    return {k: v for k, v in groups.items() if len(v[1])}


def hits(scene, rig, step=2):
    groups = split(scene.objects)
    print("triangles", {k: len(v[-1]) for k, v in groups.items()}, flush=True)
    for obj in scene.objects:
        obj.hide_viewport = (
            obj != rig and obj != rig.parent and obj not in [v[0] for v in groups.values()]
        )
    graph = bpy.context.evaluated_depsgraph_get()
    pairs = []
    for side in "LR":
        hand = ["hand" + side]
        cuff = [k + side for k in ("Lino", "Costa tinta", "Cuoio") if k + side in groups]
        body = [
            k
            for k in (
                "Panno",
                "Pelle ingrassata",
                "Lino",
                "Cuoio",
                "Costa tinta",
                "Ottone",
                "Spalle",
                "faceL",
                "faceR",
            )
            if k in groups
        ]
        pairs.extend([(a, b) for a in hand + cuff for b in body])
    pairs.append(("handL", "handR"))
    for a in ("Guardolo", "Panno", "Pelle ingrassata"):
        for c in ("Guardolo", "Panno", "Pelle ingrassata"):
            if a + "Left" in groups and c + "Right" in groups:
                pairs.append((a + "Left", c + "Right"))
    strikes = {}
    for i in range(0, 8 * END + 1, step):
        scene.frame_set(i // 8, subframe=i % 8 / 8)
        xyz = {}
        bounds = {}
        trees = {}

        def mesh(key, bounds=bounds, xyz=xyz):
            if key not in bounds:
                o, ids, faces = groups[key]
                if o.name not in xyz:
                    xyz[o.name] = coords(o.evaluated_get(graph))
                v = xyz[o.name][ids]
                bounds[key] = (v.min(0), v.max(0), v, faces)
            return bounds[key]

        def bvh(key, trees=trees, mesh=mesh):
            if key not in trees:
                _, _, v, faces = mesh(key)
                trees[key] = BVHTree.FromPolygons(v.tolist(), faces, all_triangles=True)
            return trees[key]

        for a, other in pairs:
            lo, hi, _, _ = mesh(a)
            low, high, _, _ = mesh(other)
            if (hi < low).any() or (high < lo).any():
                continue
            n = len(bvh(a).overlap(bvh(other)))
            if n:
                strikes.setdefault(a + " / " + other, []).append([i / 8, n])
        if i % 240 == 0:
            print(
                "frame",
                i / 8,
                {k: [v[0], v[-1]] for k, v in strikes.items()},
                flush=True,
            )
    print("hits", {k: [v[0], v[-1], len(v)] for k, v in strikes.items()}, flush=True)
    return {
        "hz": 240 // step,
        "triangles": {k: len(v[-1]) for k, v in groups.items()},
        "pairs": [a + " / " + b for a, b in pairs],
        "intersections": strikes,
    }


def world(p, M):
    return p @ M[:3, :3].T + M[:3, 3]


def refpose():
    s, k = read(H.parent / "Wall/studio.blend")
    k.animation_data.action = bpy.data.actions["B_Appoggio"]
    frame(s, 330)
    return {p.name: np.array(p.matrix) for p in k.pose.bones}


def measure():
    ref = refpose()
    s, k = read(PATH)
    names = list(k.pose.bones.keys())
    data = {"names": names}
    rest = np.linalg.inv(np.array([p.bone.matrix_local for p in k.pose.bones]))
    base = np.array([ref[n] for n in names])
    times = np.arange(END * 8 + 1) / 8
    for n in ["Parete", "Arco"]:
        data[n] = np.array(s.objects["SM_A01_" + n].matrix_world)
    for case in CASES:
        for mode in "AB":
            b.play(s, case, mode)
            a = k.animation_data.action
            assert len(a.fcurves) == 67
            out = []
            for f in times:
                frame(s, f)
                out.append(np.vstack([pose(k), np.array(k.matrix_world)[None]]))
            M = np.stack(out)
            data[mode + case] = M
    s, k = read(W / "Arco_R02.blend")
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o not in (k, sole, k.parent)
    g = bpy.context.evaluated_depsgraph_get()
    sv = coords(sole)
    ids = np.array([np.flatnonzero((sg * sv[:, 0] > 0) & (abs(sv[:, 2]) < 1e-5)) for sg in (1, -1)])
    assert ids.shape == (2, 97)
    result = {}
    for case in CASES:
        for mode in "AB":
            key = mode + case
            b.play(s, case, mode)
            probes = []
            diff = 0.0
            for f, test in zip(times, data[key]):
                frame(s, f)
                origin = np.array(k.matrix_world)
                probes.append(world(coords(sole.evaluated_get(g))[ids], origin))
                diff = max(diff, abs(np.vstack([pose(k), origin[None]]) - test).max())
            pts = np.stack(probes)
            row = stats(pts, times)
            row.update(reopen=diff, from_wall=abs(data[key][0, :17] - base).max())
            raw = data[key]
            for part in ("Hand", "Foot"):
                step = (
                    np.linalg.norm(
                        np.diff(
                            raw[:, :, :3, 3][:, [names.index(part + "." + side) for side in "LR"]],
                            axis=0,
                        ),
                        axis=-1,
                    ).max(1)
                    * 1000
                )
                row[part] = [step.max(), int(step.argmax()) / 8]
            root = raw[:, 17]
            x, y = root[:, 0, 3], root[:, 1, 3]
            here = (2500 - 100 * x[-1], 330 + 100 * y[-1])
            row.update(
                end=here,
                distance_exit_cm=np.hypot(here[0] - 3100, here[1] - 500),
                speed_max=240 * np.linalg.norm(np.diff(root[:, :2, 3], axis=0), axis=1).max(),
                yaw_peak=240
                * np.degrees(
                    abs(np.diff(np.unwrap(np.arctan2(root[:, 1, 0], root[:, 0, 0])))).max()
                ),
            )
            if x.min() <= -3:
                idx = np.where(x <= -3)[0][0]
                row["cross"] = [float(times[idx]), 330 + 100 * y[idx]]
            result[key] = row
            data[key + "Path"] = root[::8]
            data[key + "Foot"] = pts[::8, :, :, 2].min(2)
            data[key] = root[::8, None] @ raw[::8, :17] @ rest
            print(
                key,
                "slip",
                row["max_slip_mm"],
                "min",
                row["lowest_mm"],
                "seam",
                row["from_wall"],
                "Hand",
                row["Hand"],
                "Foot",
                row["Foot"],
                "speed",
                row["speed_max"],
                "turn",
                row["yaw_peak"],
                flush=True,
            )
    (W / "measure.json").write_text(json.dumps(dict(source=stamp, cases=result)))
    np.savez(W / "pair.npz", **data)


if "--study" in sys.argv:
    measure()
if "--hit" in sys.argv:
    case = sys.argv[-2]
    s, k = read(W / "Arco_R02.blend")
    b.play(s, case, "B")
    result = hits(s, k, 4)
    (W / (case + ".json")).write_text(json.dumps(dict(study=stamp, **result)))


def space():
    s, k = read(W / "Arco_R02.blend")
    g = bpy.context.evaluated_depsgraph_get()
    parts = [o for o in s.objects if o.type == "MESH" and o.find_armature() == k]
    blocks = {}
    for n in ("Arco", "Parete"):
        o = s.objects["SM_A01_" + n]
        v = world(coords(o), np.array(o.matrix_world))
        t = np.array([p.vertices[:] for p in o.data.polygons])
        xyz = v[t]
        blocks[n] = (xyz.min(1), xyz.max(1))

    # A lower bound for all triangle pairs using each triangle's interval and the whole skinned hero box.
    def lower(lo, hi, mesh):
        a, b = mesh
        d = np.maximum(np.maximum(lo - b, a - hi), 0)
        return float(np.sqrt((d * d).sum(1).min()))

    result = {}
    for case in CASES:
        b.play(s, case, "B")
        margins = {n: [99, 0] for n in blocks}
        for f in np.arange(0, END + 0.01, 0.5):
            frame(s, f)
            boxes = np.concatenate(
                [
                    world(np.array(o.evaluated_get(g).bound_box), np.array(o.matrix_world))
                    for o in parts
                ]
            )
            for n, m in blocks.items():
                gap = lower(boxes.min(0), boxes.max(0), m)
                if gap < margins[n][0]:
                    margins[n] = [gap, f]
        print("space", case, len(parts), margins, flush=True)
        result[case] = margins
    (W / "space.json").write_text(
        json.dumps(dict(study=stamp, meshes=len(parts), hz=60, lower_bound_m=result))
    )


if "--space" in sys.argv:
    space()

CPP = r"""
#include "Rules.h"
#include <cassert>
#include <iostream>
using namespace EidolonFirstDescent;
int main(){
    const Event registered{2,"mq_02",4,{"surface_return",Producer::LevelTravel,"valdris_abyss"}};
    assert(!Advance(4,{2,"mq_02",4,{"cross",Producer::LevelTravel,"surface_exit"}}));
    assert(!Advance(4,{2,"mq_02",4,{"surface_return",Producer::LevelTravel,"surface_exit"}}));
    assert(!Advance(4,{2,"mq_02",4,{"surface_return",Producer::StorySequence,"valdris_abyss"}}));
    assert(!Advance(3,registered));
    auto next=Advance(4,registered);
    assert(next && *next==5);
    assert(!Advance(*next,registered));
    std::cout<<"4 4 4 3 5 5\n";
}
"""


def assemble():
    assert (
        b.sha(W / "Rules.h") == "11a812e7d7ab4116b449f1b6f065fd5fe23ee43856d99b5d5d1dbcdec0b2b7ae"
    )
    (W / "check.cpp").write_text(CPP)
    subprocess.run(["g++", "-std=c++17", "-O2", W / "check.cpp", "-o", W / "check"], check=True)
    trace = subprocess.check_output([W / "check"], text=True).split()
    assert trace == "4 4 4 3 5 5".split()
    result = json.loads((W / "measure.json").read_text())
    margins = json.loads((W / "space.json").read_text())
    assert result["source"] == margins["study"] == stamp
    assert margins["meshes"] == 17
    pair = dict(np.load(W / "pair.npz"))
    groups = {}
    for case, (y, n, d) in CASES.items():
        rec = json.loads((W / (case + ".json")).read_text())
        assert (
            rec["study"] == stamp
            and rec["hz"] == 60
            and not rec["intersections"]
            and len(rec["pairs"]) == 82
        )
        groups[case] = rec
        a, c = [result["cases"][v + case] for v in "AB"]
        assert np.array_equal(pair["A" + case + "Path"], pair["B" + case + "Path"])
        assert c["from_wall"] < 5e-6 and c["reopen"] < 5e-6 and a["reopen"] < 5e-6
        assert c["max_slip_mm"][0] < 0.1 and a["max_slip_mm"][0] > 400
        assert c["lowest_mm"] > -0.5 and c["Hand"][0] < 12 and c["Foot"][0] < 20
        assert c["yaw_peak"] < 540
        if n == 14:
            assert abs(c["cross"][1] - 330 - 100 * y) < 0.01 and c["distance_exit_cm"] < 110
        else:
            assert "cross" not in c and c["end"][0] < 2800
        assert all(gap[0] > 0.05 for gap in margins["lower_bound_m"][case].values())
        print(case, c.get("cross"), c["Hand"], c["Foot"], c["max_slip_mm"])
    result.update(
        source_sha256=stamp,
        mesh=groups,
        geometry=margins,
        cpp_after_each_fixture=trace,
        rates_hz=dict(curve=120, position=240, contact=60),
        stone=b.FILES,
    )
    (H / "proof/checks.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if "--assemble" in sys.argv:
    assemble()
