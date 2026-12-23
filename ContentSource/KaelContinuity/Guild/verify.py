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


def measure():
    s, k = read(PATH)
    names = list(k.pose.bones.keys())
    data = {"names": names}
    rest = np.linalg.inv(np.array([p.bone.matrix_local for p in k.pose.bones]))

    times = np.arange(END * 8 + 1) / 8
    for n in b.SET:
        data[n] = np.array(s.objects[n].matrix_world)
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
    s, k = read(W / b.FILE)
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o not in (k, sole, k.parent)
    g = bpy.context.evaluated_depsgraph_get()
    sv = coords(sole)
    ids = np.array([np.flatnonzero((sg * sv[:, 0] > 0) & (abs(sv[:, 2]) < 1e-5)) for sg in (1, -1)])
    assert ids.shape == (2, 97)
    result = {}
    for case in CASES:
        c = b.channels(case)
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
            row.update(reopen=diff)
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

            skull = raw[:, names.index("Head")]
            centers = (root @ skull @ rest[names.index("Head")] @ np.r_[b.EYES, 1])[:, :3]
            face = -(root @ skull @ rest[names.index("Head")])[:, :3, 1]
            target = np.stack([b.sample(c, f)[:3] for f in times])
            ray = target - centers
            ray /= np.linalg.norm(ray, axis=1)[:, None]

            def angle(dot):
                return np.degrees(np.arccos(np.clip(dot, -1, 1)))

            face /= np.linalg.norm(face, axis=1)[:, None]
            error = angle((face * ray).sum(1))
            end = CASES[case][-1]
            delta = angle((face[1:] * face[:-1]).sum(1))
            ev = {str(f): float(error[int(f * 8)]) for f in b.CHECKS if f <= end - 12}
            row.update(
                orientation_deg=ev,
                max_head_degrees_step=delta.max(),
                head_peak_at=times[delta.argmax()],
            )
            ref = data["stock" + case] if mode == "B" else raw
            match = (times <= b.START) | (times >= end)
            row["max_diff_outside"] = float(abs(ref[match] - raw[match]).max())
            if mode == "A":
                data["stock" + case] = raw
            else:
                data.pop("stock" + case)
                row["peak_pelvis_shift_mm"] = float(
                    np.linalg.norm(
                        raw[:, names.index("Pelvis"), :3, 3] - ref[:, names.index("Pelvis"), :3, 3],
                        axis=1,
                    ).max()
                    * 1000
                )
            data[key + "Err"] = error[::8]
            result[key] = row
            data[key + "Path"] = root[::8]
            data[key + "Foot"] = pts[::8, :, :, 2].min(2)
            data[key] = root[::8, None] @ raw[::8, :17] @ rest
            print(
                key,
                row["max_slip_mm"],
                row["lowest_mm"],
                row["Hand"],
                row["Foot"],
                np.round(list(ev.values()), 2),
                delta.max(),
                flush=True,
            )
    (W / "measure.json").write_text(json.dumps(dict(source=stamp, cases=result)))
    np.savez(W / "pair.npz", **data)


if "--study" in sys.argv:
    measure()
if "--hit" in sys.argv:
    case = sys.argv[-2]
    s, k = read(W / b.FILE)
    b.play(s, case, "B")
    result = hits(s, k, 4)
    (W / (case + ".json")).write_text(json.dumps(dict(study=stamp, **result)))


def space():
    s, k = read(W / b.FILE)
    g = bpy.context.evaluated_depsgraph_get()
    parts = [o for o in s.objects if o.type == "MESH" and o.find_armature() == k]
    blocks = {}
    for n in b.SET:
        o = s.objects[n]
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
                if gap < 0.05:
                    # Refine only the ambiguous broad-phase samples with the actual skin.
                    exact = np.concatenate(
                        [world(coords(o.evaluated_get(g)), np.array(o.matrix_world)) for o in parts]
                    )
                    gap = lower(exact.min(0), exact.max(0), m)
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
    const Event registered{2,"mq_02",0,{"guild_register",Producer::GuildRegistration,"valdris_guild"}};
    const Event rest{2,"mq_02",5,{"dormitory_night",Producer::StorySequence,"guild_dormitory"}};
    const Event reveal{2,"mq_02",6,{"noah_reveal",Producer::StorySequence,"veyr_house"}};
    auto first=Advance(0,registered);
    assert(first && *first==1);
    assert(!Advance(5,registered));
    assert(!Advance(5,{2,"mq_02",5,registered.Payload}));
    assert(!Advance(5,{2,"mq_02",5,{"report",Producer::StorySequence,"valdris_guild"}}));
    assert(!Advance(5,{2,"mq_02",5,{"dormitory_night",Producer::GuildRegistration,"guild_dormitory"}}));
    assert(!Advance(5,{2,"mq_02",5,{"dormitory_night",Producer::StorySequence,"valdris_guild"}}));
    assert(!Advance(4,rest));
    auto next=Advance(5,rest);
    assert(next && *next==6);
    assert(!Advance(*next,rest));
    assert(!Advance(5,reveal));
    auto end=Advance(*next,reveal);
    assert(end && *end==7);
    assert(!Advance(*end,reveal));
    std::cout<<"1 5 5 5 5 5 4 6 6 5 7 7\n";
}
"""


def assemble():
    assert (
        b.sha(W / "Rules.h") == "11a812e7d7ab4116b449f1b6f065fd5fe23ee43856d99b5d5d1dbcdec0b2b7ae"
    )
    (W / "check.cpp").write_text(CPP)
    subprocess.run(["g++", "-std=c++17", "-O2", W / "check.cpp", "-o", W / "check"], check=True)
    trace = subprocess.check_output([W / "check"], text=True).split()
    assert trace == "1 5 5 5 5 5 4 6 6 5 7 7".split()
    result = json.loads((W / "measure.json").read_text())
    margins = json.loads((W / "space.json").read_text())
    assert result["source"] == margins["study"] == stamp
    assert margins["meshes"] == 17
    pair = dict(np.load(W / "pair.npz"))
    direct = json.loads((W / "sight.json").read_text())
    assert direct["study"] == stamp
    result["rays"] = direct["rays"]
    groups = {}
    for case in CASES:
        observed = result["rays"]["B" + case]
        assert set(observed) == {str(f) for f in b.CHECKS if f <= CASES[case][-1] - 12}
        for tick, rays in observed.items():
            assert len(rays) == 2
            for ray in rays:
                assert ray["surface"] == b.SURFACES.get(int(tick))
                assert ray["axis_error_degrees"] < 4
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
        assert c["max_diff_outside"] < 5e-6 and c["reopen"] < 5e-6 and a["reopen"] < 5e-6
        assert c["max_slip_mm"][0] < 0.1 and c["lowest_mm"] > -0.5
        assert c["Hand"][0] < 6 and c["Foot"][0] < 12 and c["max_head_degrees_step"] < 1.5
        assert max(c["orientation_deg"].values()) < 3
        assert max(a["orientation_deg"].values()) > max(c["orientation_deg"].values())
        assert all(t[0] > 0.035 for t in margins["lower_bound_m"][case].values())
        print(case, c["orientation_deg"], c["Hand"], c["Foot"], c["max_slip_mm"])
    result.update(
        source_sha256=stamp,
        mesh=groups,
        geometry=margins,
        cpp_after_each_fixture=trace,
        rates_hz=dict(curve=120, position=240, contact=60),
        props=b.SET,
        cues=b.CUES,
        placement=b.CASES,
    )
    (H / "proof/checks.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if "--assemble" in sys.argv:
    assemble()


def sight():
    """Occlusion from each cornea to the specified target. No oculomotor controls."""
    from mathutils import Vector

    s, k = read(W / b.FILE)
    graph = bpy.context.evaluated_depsgraph_get()
    eyes = s.objects["Kael | Cornea"]
    side = coords(eyes)[:, 0] > 0
    assert side.any() and not side.all()
    assert np.max(abs(coords(eyes).astype(float).mean(0) - b.EYES)) < 2e-6
    heads = [x.name for x in k.pose.bones]
    head = heads.index("Head")
    cache = dict(np.load(W / "pair.npz"))
    blocks = {}
    for n in b.SET:
        o = s.objects[n]
        geom = world(coords(o), np.array(o.matrix_world))
        faces = [t.vertices[:] for t in o.data.polygons]
        blocks[n] = BVHTree.FromPolygons(geom.tolist(), faces, all_triangles=True)
    result = {}
    for case in CASES:
        ch = b.channels(case)
        for mode in "AB":
            key = mode + case
            b.play(s, case, mode)
            trace = {}
            for f in b.CHECKS:
                if f > CASES[case][-1] - 12:
                    continue
                frame(s, f)
                obj = eyes.evaluated_get(graph)
                centers = world(coords(obj), np.array(obj.matrix_world))
                values = []
                for mask in [side, ~side]:
                    start = Vector(centers[mask].mean(0))
                    dest = Vector(b.sample(ch, f)[:3])
                    diff = dest - start
                    sightline = diff.normalized()
                    candidates = []
                    for n, t in blocks.items():
                        pos, _, tri, d = t.ray_cast(start, sightline, diff.length + 0.07)
                        if pos is not None:
                            mesh = s.objects[n].data
                            material = mesh.materials[mesh.polygons[tri].material_index].name
                            candidates.append((d, n, material, list(pos)))
                    nearest = min(candidates, default=(None, None, None, None))
                    axis = -cache[key][f, head, :3, 1]
                    error = np.degrees(np.arccos(np.clip(axis @ sightline, -1, 1)))
                    values.append(
                        dict(
                            distance_m=diff.length,
                            first_m=nearest[0],
                            surface=nearest[1],
                            material=nearest[2],
                            position=nearest[3],
                            axis_error_degrees=float(error),
                        )
                    )
                trace[str(f)] = values
            print(
                key,
                [
                    [(r["surface"], round(r["axis_error_degrees"], 2)) for r in v]
                    for v in trace.values()
                ],
                flush=True,
            )
            result[key] = trace
    (W / "sight.json").write_text(json.dumps(dict(study=stamp, rays=result)))


if "--sight" in sys.argv:
    sight()
