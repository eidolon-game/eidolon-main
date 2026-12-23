"""Reopen both files. Measure the foot in world space and wrist in actor space."""

import sys, json, subprocess
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, END, OFF, CASES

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


def review():
    s, k = read(PATH)
    names = list(k.pose.bones.keys())
    assert len(names) == 17
    mat = {}
    for case in CASES:
        for mode in "AB":
            b.play(s, case, mode)
            a = k.animation_data.action
            assert len(a.fcurves) == 67
            assert all(
                ("Root" not in x.data_path and "scale" not in x.data_path) for x in a.fcurves
            )
            out = []
            for f in b.clock(case):
                frame(s, f)
                out.append(np.vstack([pose(k), np.array(k.matrix_world)[None]]))
            mat[mode + case] = np.stack(out)
    s, k = read(W / "Salto_R02.blend")
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o not in (k, sole, k.parent)
    g = bpy.context.evaluated_depsgraph_get()
    rest = np.linalg.inv(np.array([p.bone.matrix_local for p in k.pose.bones]))
    sv = coords(sole)
    ids = np.array([np.flatnonzero((sg * sv[:, 0] > 0) & (abs(sv[:, 2]) < 1e-5)) for sg in (1, -1)])
    assert ids.shape == (2, 97)
    data = {"names": names}
    result = {}
    for case in CASES:
        times = b.clock(case)
        contact = b.land(case)
        for label in "AB":
            key = label + case
            b.play(s, case, label)
            pts = []
            diff = 0.0
            for f, test in zip(times, mat[key]):
                frame(s, f)
                origin = np.array(k.matrix_world)
                pts.append(coords(sole.evaluated_get(g))[ids] + origin[:3, 3])
                diff = max(diff, abs(np.vstack([pose(k), origin[None]]) - test).max())
            pts = np.stack(pts)
            row = stats(pts, times)
            row["reopen"] = diff
            row["landing_frame"] = contact
            row["at_contact_mm"] = pts[np.argmin(abs(times - contact)), :, :, 2].min(1).tolist()
            row["precontact_mm"] = (
                1000 * pts[(times > OFF + 0.13) & (times < contact - 0.13), :, :, 2].min()
            )
            row["at_contact_mm"] = [1000 * x for x in row["at_contact_mm"]]
            raw = mat[key][times % 1 == 0]
            data[key] = raw[:, 17, None] @ raw[:, :17] @ rest
            data[key + "Path"] = raw[:, 17, :3, 3]
            data[key + "Foot"] = pts[times % 1 == 0, :, :, 2].min(2)
            dense = mat[key][(8 * times) % 1 == 0]
            for part in ("Hand", "Foot"):
                step = (
                    np.linalg.norm(
                        np.diff(
                            dense[:, :, :3, 3][
                                :, [names.index(part + "." + side) for side in "LR"]
                            ],
                            axis=0,
                        ),
                        axis=-1,
                    ).max(1)
                    * 1000
                )
                row[part] = [step.max(), int(step.argmax()) / 8]
            row["pelvis_mm"] = [
                1000 * mat[key][np.argmin(abs(times - contact - f)), names.index("Pelvis"), 2, 3]
                for f in [0, 4, 10]
            ]
            result[key] = row
            print(
                key,
                "slip",
                row["max_slip_mm"],
                "floor",
                row["lowest_mm"],
                "flight",
                row["precontact_mm"],
                "hand",
                row["Hand"],
                "foot",
                row["Foot"],
                "at",
                row["at_contact_mm"],
                flush=True,
            )
    (W / "measure.json").write_text(json.dumps(dict(source=stamp, cases=result)))
    np.savez(W / "pair.npz", **data)


if "--study" in sys.argv:
    review()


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
    ):
        o = body["Kael | " + name]
        v = coords(o)
        tri = np.array([p.vertices[:] for p in o.data.polygons])
        x, _y, z = v[tri].mean(1).T

        def part(key, mask, tri=tri, o=o):
            ids, remap = np.unique(tri[mask].ravel(), return_inverse=True)
            groups[key] = (o, ids, remap.reshape(-1, 3).tolist())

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


def hits(scene, rig, step=4):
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
        "hz": 480 // step,
        "triangles": {k: len(v[-1]) for k, v in groups.items()},
        "pairs": [a + " / " + b for a, b in pairs],
        "intersections": strikes,
    }


if "--hit" in sys.argv:
    case = sys.argv[-2]
    s, k = read(W / "Salto_R02.blend")
    b.play(s, case, "B")
    result = hits(s, k, 4)
    (W / (case + ".json")).write_text(json.dumps(dict(study=stamp, **result)))

# Use the actual motion sampler alone. The movement bit comes from a fixture.
CPP = r"""
#include "SceneRules.h"
#include <iostream>
#include <cassert>
#include <iomanip>
using namespace FirstDescentScene;
int main(){
    std::cout<<std::setprecision(12);
    int hz,mode;
    double duration;
    while(std::cin>>hz>>duration>>mode){
        Motion run;
        run.Begin(Pose::Jump,0.);
        int touchdown=-1,release=-1;
        double prev=-1.;
        for(int i=0;i<2*hz;i++){
            double t=double(i)/hz;
            bool landed=t>=duration;
            bool moving=mode==0||(mode==1&&t>=duration+.136);
            double clip=run.Sample(t,landed,moving,false);
            if(!i)assert(std::abs(clip-JumpOff)<1.e-7);
            if(!landed)assert(clip<JumpDown);
            if(landed&&touchdown==-1){
                touchdown=i;
                assert(std::abs(clip-JumpDown)<1.e-7);
            }
            if(clip<0.){
                release=i;
                break;
            }
            assert(clip>=prev-1.e-7);
            prev=clip;
        }
        assert(touchdown>0&&release>touchdown);
        double hold=(release-touchdown)/double(hz);
        assert(hold>=5./60.-1.e-7);
        if(mode==0)assert(hold<=5./60.+1.001/hz);
        if(mode==1)assert(release/double(hz)>=duration+.136);
        if(mode==2)assert(hold>=20./60.-1.e-7);
        Motion stop;
        stop.Begin(Pose::Jump,0.);
        assert(stop.Sample(.12,false,true,true)<0.);
        std::cout<<touchdown<<" "<<release<<"\n";
    }
}
"""


def rulecheck():
    src = W / "SceneRules.h"
    assert b.sha(src) == "7300ca82677324fb932e07ea8b2acce4e5ec1049a07804d278f12c8d21f2da69"
    (W / "jump.cpp").write_text(CPP)
    subprocess.run(["g++", "-std=c++17", "-O2", W / "jump.cpp", "-o", W / "rule"], check=True)
    cases = [(hz, d, mode) for hz in [30, 60, 120, 240] for d in [0.6, 0.773] for mode in range(3)]
    logs = subprocess.check_output(
        [W / "rule"], input="".join(" ".join(map(str, c)) + "\n" for c in cases), text=True
    )
    rows = [
        dict(
            hz=hz,
            duration=d,
            mode=mode,
            land_tick=int(x.split()[0]),
            release_tick=int(x.split()[1]),
        )
        for (hz, d, mode), x in zip(cases, logs.splitlines())
    ]
    assert len(rows) == 24
    return rows


def assemble():
    js = json.loads((W / "measure.json").read_text())
    assert js["source"] == stamp
    P = dict(np.load(W / "pair.npz"))
    records = {}
    for case in CASES:
        name = "B" + case
        r = json.loads((W / (case + ".json")).read_text())
        assert r["study"] == stamp and not r["intersections"] and len(r["pairs"]) >= 70
        records[case] = r
        A, B = [js["cases"][v + case] for v in "AB"]
        assert A["reopen"] < 0.000005 and B["reopen"] < 0.000005
        assert A["max_slip_mm"][0] > 200 and B["max_slip_mm"][0] < 1
        assert B["lowest_mm"] > -0.5 and min(B["at_contact_mm"]) < 0.1
        assert B["precontact_mm"] > 1
        assert B["Hand"][0] < 16 and B["Foot"][0] < 18
        assert B["pelvis_mm"][1] < min(B["pelvis_mm"][0], B["pelvis_mm"][2])
        for a, c in [(0, OFF - 1), (int(np.ceil(b.land(case))) + 16, END)]:
            assert abs(P[name][a : c + 1] - P["A" + case][a : c + 1]).max() < 0.000005
        assert abs(P[name + "Path"] - P["A" + case + "Path"]).max() < 0.000005
    vals = []
    for f, t, s, z in [
        (59, 0, 155, 98.2),
        (60, 0.034, 155, 114.3),
        (81, 0.807, 24.2, 98.2),
        (82, 0.910, 0.0, 98.2),
        (83, 0.943, 84.2, 98.2),
        (99, 1.476, 160, 98.2),
    ]:
        d, h, v = b.path("Traccia", OFF + 60 * t)
        assert abs(100 * v - s) < 0.01 and abs(98.2 + 100 * h - z) < 0.01
        vals.append([f, t, s, z, d])
    js.update(
        source_sha256=stamp,
        trace_frame_time_speed_z_estimated_m=vals,
        mesh=records,
        isolated_cpp=rulecheck(),
        sample_rate=480,
        mesh_rate=120,
        rig=b.m.PILOT,
        jump=b.m.JUMP,
    )
    (H / "proof/checks.json").write_text(json.dumps(js, indent=2, ensure_ascii=False) + "\n")
    print(len(js["isolated_cpp"]), len(r["pairs"]), stamp)


if "--assemble" in sys.argv:
    assemble()
