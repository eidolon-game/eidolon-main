"""Rebind and compare both clocks including the first 1/24 s and the seam."""

import sys, json, subprocess
from pathlib import Path
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import W, H, at, PERIOD, TAKES, sha

stamp = sha(H / "studio.blend")


def read(p):
    bpy.ops.wm.open_mainfile(filepath=str(p), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["Kael"]


def vertices(o):
    v = np.empty(3 * len(o.data.vertices), dtype="f")
    o.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def pose(k):
    return np.array([p.matrix for p in k.pose.bones])


def capture():
    s, k = read(H / "studio.blend")
    names = list(k.pose.bones.keys())
    data = {"names": names}
    rest = np.linalg.inv(np.array([p.bone.matrix_local for p in k.pose.bones]))
    mats = {}
    for mode, name in TAKES.items():
        a = bpy.data.actions[name]
        assert len(a.fcurves) == 67
        k.animation_data.action = a
        out = []
        for i in range(1921):
            at(s, i / 16)
            out.append(np.vstack([pose(k), np.array(k.matrix_world)[None]]))
        mats[mode] = np.stack(out)
    s, k = read(W / "Passo_R02.blend")
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o not in (k, k.parent, sole)
    sv = vertices(sole)
    ids = np.array([np.flatnonzero((sg * sv[:, 0] > 0) & (abs(sv[:, 2]) < 1e-5)) for sg in (1, -1)])
    assert ids.shape == (2, 97)
    graph = bpy.context.evaluated_depsgraph_get()
    for mode, name in TAKES.items():
        k.animation_data.action = bpy.data.actions[name]
        points = []
        error = 0.0
        for i, m in enumerate(mats[mode]):
            at(s, i / 16)
            points.append(vertices(sole.evaluated_get(graph))[ids] + m[17, :3, 3])
            error = max(
                error, abs(pose(k) - m[:17]).max(), abs(np.array(k.matrix_world) - m[17]).max()
            )
        p = np.stack(points)
        M = mats[mode]
        data[mode] = M[::16, 17, None] @ M[::16, :17] @ rest
        data[mode + "ankle"] = M[:, [names.index("Foot.L"), names.index("Foot.R")], 2, 3]
        data[mode + "feet"] = p
        data[mode + "reopen"] = error
        data[mode + "seam"] = abs(M[: 1921 - PERIOD[mode], :17] - M[PERIOD[mode] :, :17]).max()
        print(mode, error, data[mode + "seam"], p[0, :, :, 2].min(1), flush=True)
    data["source"] = stamp
    data["match"] = abs(mats["A"][20:501, :17] - mats["B"][:481, :17]).max()
    # Independent clean import. Ensure key-for-key correspondence in the original sample range.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(W.parent / "Kael.glb"), bone_heuristic="BLENDER")
    k = s.objects["Kael"]
    for tr in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(tr)
    for o in s.objects:
        o.hide_viewport = o != k
    k.animation_data.action = bpy.data.actions["Walk_Kael"]
    err = 0.0
    for i in range(481):
        at(s, 1.25 + i / 16)
        err = max(err, abs(mats["B"][i, :17] - pose(k)).max())
    data["master"] = err
    print("master", err, "pair", data["match"], flush=True)
    np.savez(W / "pair.npz", **data)


if "--study" in sys.argv:
    capture()
HEADER = r"""
#include <cassert>
#include <array>
#include <cmath>
#include <iostream>
using FName=int;
using int32=int;
constexpr int INDEX_NONE=-1;
constexpr int FootBones[]={0,1};
struct FVector{double Z;};
namespace EBoneSpaces{enum {WorldSpace};}
namespace Sfx{enum class Point{LeftFoot,RightFoot};}
struct Player {
    double z[2]={8.5,8.5};
    Player* GetMesh(){return this;}
    int GetBoneIndex(int i){return i;}
    FVector GetBoneLocation(int i,int){return {z[i]};}
    FVector GetComponentLocation(){return {0.};}
};
struct Sound {
    int Step(std::array<int,3>,Sfx::Point p,bool,bool){return int(p);}
};
struct UFirstDescentSceneComponent{
    int StepId=0,errors=0;
    bool bFootLow[2]={};
    Sound Audio;
    Player pawn,*Hero=&pawn;
    void Footfalls(bool);
    void Emit(int side,const FVector*){if(side!=StepId%2)++errors;}
};
"""
DRIVE = r"""
int main(){
    int n;
    while(std::cin>>n) {
        double z[501][2]{};
        for(int i=0;i<n;++i)std::cin>>z[i][0]>>z[i][1];
        for(int hz:{30,60,120})for(int rate:{1,2}) {
            int complete=0,shortbyone=0,errors=0,continuous=0,early=0;
            for(int phase=0;phase<100;phase++){
                UFirstDescentSceneComponent test;
                test.Footfalls(false);
                bool counted=false;
                for(int i=0;;i++){
                    double t=(i+phase/100.)*rate*480./hz;
                    if(!counted&&t>=8*n){
                        counted=true;
                        if(test.StepId==16)++complete;
                        else if(test.StepId==15)++shortbyone;
                        else ++errors;
                    }
                    if(t>8*n+48.)break;
                    const int j=int(t)%n;
                    const double u=t-std::floor(t);
                    for(int k=0;k<2;k++)
                        test.pawn.z[k]=(1-u)*z[j][k]+u*z[(j+1)%n][k];
                    test.Footfalls(true);
                }
                errors+=test.errors;
                continuous+=test.StepId;
            }
            std::cout<<n<<" "<<hz<<" "<<rate<<" "<<complete<<" "<<shortbyone<<" "<<continuous<<" "<<errors<<"\n";
        }
    }
}
"""


def cues(p):
    src = W / "Scene.cpp"
    assert sha(src) == "f6718bcd72c0845b73169107455dc0e31da0c992fee38d12f5a5452849c6aa44"
    text = src.read_text()
    block = text[
        text.index("void UFirstDescentSceneComponent::Footfalls(") : text.index(
            "void UFirstDescentSceneComponent::Opened("
        )
    ]
    (W / "steps.cpp").write_text(HEADER + block + DRIVE)
    subprocess.run(["g++", "-std=c++17", "-O2", W / "steps.cpp", "-o", W / "steps"], check=True)
    records = ""
    for mode, n in PERIOD.items():
        records += (
            str(n) + "\n" + "".join(f"{a * 100} {c * 100}\n" for a, c in p[mode + "ankle"][:n])
        )
    log = subprocess.check_output([W / "steps"], text=True, input=records)
    print(log)
    lines = []
    for j, line in enumerate(log.splitlines()):
        n, hz, rate, complete, short, events, errors = map(int, line.split())
        assert errors == 0 and events == 1600 and complete + short == 100
        lines.append(
            dict(
                action=list(PERIOD)[j // 6],
                ticks=n,
                hz=hz,
                rate=rate,
                full_at_stop=complete,
                one_missing_at_stop=short,
                events_with_tail=events,
                order_errors=errors,
            )
        )
    assert len(lines) == 18
    return lines


from mathutils.bvhtree import BVHTree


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
        v = vertices(o)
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
    for i in range(0, 8 * 30 + 1, step):
        scene.frame_set(i // 8, subframe=i % 8 / 8)
        xyz = {}
        bounds = {}
        trees = {}

        def mesh(key, bounds=bounds, xyz=xyz):
            if key not in bounds:
                o, ids, faces = groups[key]
                if o.name not in xyz:
                    xyz[o.name] = vertices(o.evaluated_get(graph))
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


def measure():
    p = dict(np.load(W / "pair.npz"))
    assert str(p["source"]) == stamp
    out = dict(
        source_sha256=stamp,
        pilot=b.PILOT,
        master=float(p["master"]),
        match=float(p["match"]),
        cases={},
        cpp=cues(p),
    )
    assert max(out["master"], out["match"]) < 0.000005
    for mode, n in PERIOD.items():
        v = p[mode + "feet"]
        ankles = p[mode + "ankle"]
        result = {}
        for foot in range(2):
            intervals = []
            for first in range(0 if foot == 0 else n - 240, len(v), n):
                end = first + n - 240
                if end >= len(v):
                    break
                sole = v[first : end + 1, foot]
                tangent = np.linalg.norm(sole[:, :, :2] - sole[0, :, :2], axis=2) * 1000
                low = sole[:, :, 2].min(1) * 1000
                intervals.append([first, end, tangent.max(), low.min(), low.max()])
            peak = max(t[2] for t in intervals)
            assert all(-0.6 < t[3] <= t[4] < 0.1 for t in intervals)
            assert 36.2 < peak < 36.5 if mode == "A" else peak < 0.1
            y = v[:, foot, :, 2].min(1)
            observed = []
            for t0, t1 in np.flatnonzero(np.diff(np.r_[False, y < 0.002, False])).reshape(-1, 2):
                block = v[t0:t1, foot, :, :2]
                observed.append(
                    [int(t0), int(t1 - 1), np.linalg.norm(block - block[0], axis=2).max() * 1000]
                )
            worst = 0.0
            for sole in v[:, foot].transpose(1, 0, 2):
                for i0, i1 in np.flatnonzero(
                    np.diff(np.r_[False, sole[:, 2] < 0.002, False])
                ).reshape(-1, 2):
                    worst = max(
                        worst, np.linalg.norm(sole[i0:i1, :2] - sole[i0, :2], axis=1).max() * 1000
                    )
            if mode == "C":
                assert worst < 0.5
            signal = int(
                np.flatnonzero((ankles[1:, foot] < 0.11) & (ankles[:-1, foot] >= 0.11))[0] + 1
            )
            contact = int(signal + np.flatnonzero(y[signal:] < 0.002)[0])
            result["LR"[foot]] = dict(
                stance=intervals,
                identical_vertex_2mm=worst,
                within_2mm=observed,
                peak_mm=peak,
                ankle_tick=signal,
                contact_tick=contact,
                height_at_signal_mm=1000 * y[signal],
                lead_ms=1000 * (contact - signal) / 480,
            )
            print(mode, foot, peak, max(t[2] for t in observed), signal, contact, 1000 * y[signal])
        result.update(seam=float(p[mode + "seam"]), reopened=float(p[mode + "reopen"]))
        assert max(result["seam"], result["reopened"]) < 0.000005
        out["cases"][mode] = result
    assert np.array_equal(p["B"][:, :11], p["C"][:, :11])
    out["max_delta_feet_mm"] = np.linalg.norm(p["Cfeet"] - p["Bfeet"], axis=3).max() * 1000
    out["fixed_top"] = p["names"][:11].tolist()
    for mode in "ABC":
        high = np.linalg.norm(np.diff(p[mode + "feet"], axis=0), axis=-1).max() * 1000
        out["cases"][mode]["peak_step_mm"] = high
        print(mode, "peak", high)
    s, k = read(W / "Passo_R02.blend")
    k.animation_data.action = bpy.data.actions[TAKES["C"]]
    out["contacts"] = hits(s, k, 2)
    assert not out["contacts"]["intersections"]
    assert out["cases"]["C"]["peak_step_mm"] < 6.0
    (H / "proof/checks.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")


if "--assemble" in sys.argv:
    measure()
