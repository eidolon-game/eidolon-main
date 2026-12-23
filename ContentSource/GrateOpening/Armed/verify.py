"""Measure the visual gate against the sword and body independently of the capsule."""

import sys, json
import bpy
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, frame

source = b.digest(H / "studio.blend")


def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["Kael"], s.objects["Spada"], s.objects["SM_Descent_Grate"]


def coords(o):
    v = np.empty(3 * len(o.data.vertices), dtype="f")
    o.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def mat(r):
    return np.array([p.matrix for p in r.pose.bones])


def inv(r):
    return np.linalg.inv(np.array([p.bone.matrix_local for p in r.pose.bones]))


def world(p, M):
    return p @ M[:3, :3].T + M[:3, 3]


def polys(o):
    return np.array([p.vertices[:] for p in o.data.polygons])


def tree(v, t):
    return BVHTree.FromPolygons(v.tolist(), t.tolist(), all_triangles=True)


def get(o, graph):
    return world(coords(o.evaluated_get(graph)), np.array(o.matrix_world))


def trimmed(v, tri, lo, hi):
    for j in (2, 1, 0):
        xyz = v[tri, j]
        tri = tri[~((xyz < lo[j]).all(1) | (xyz > hi[j]).all(1))]
        if not len(tri):
            return None
    ids, part = np.unique(tri.ravel(), return_inverse=True)
    return tree(v[ids], part.reshape(-1, 3))


def model(s):
    objs = [o for o in s.objects if o.parent == s.objects["Spada"]]
    assert len(objs) == 12
    verts = []
    faces = []
    groups = {}
    start = 0
    for o in objs:
        p = world(coords(o), np.array(o.matrix_local))
        tri = polys(o)
        groups[o.name] = (p, tri)
        verts.append(p)
        faces.append(tri + start)
        start += len(p)
    verts = np.concatenate(verts)
    assert abs(verts[:, 2].max() - 0.91) < 0.00001
    return verts, np.vstack(faces), groups


def cache():
    s, k, w, g = read(H / "studio.blend")
    print(w.matrix_basis, flush=True)
    data = {"names": list(k.pose.bones.keys())}
    rest = inv(k)
    for side in "AB":
        b.choose(s, side)
        poses = []
        for f in b.TIME:
            frame(s, f)
            poses.append(
                np.concatenate(
                    [
                        np.array(k.matrix_world) @ mat(k) @ rest,
                        np.array([w.matrix_world, g.matrix_world]),
                    ]
                )
            )
        data[side] = np.stack(poses)
        print(side, poses[0][17], flush=True)
    np.savez(W / "pair.npz", **data)


if "--cache" in sys.argv:
    cache()


def body(side):
    s, k, w, g = read(W / "Varco_R02.blend")
    b.choose(s, side)
    room = b.gate.load(H.parents[1] / "FirstDescent/SM_Descent_Catacombs.glb", b.gate.ROOM)
    roomtree = tree(coords(room), polys(room))
    graph = bpy.context.evaluated_depsgraph_get()
    parts = [(o, polys(o)) for o in s.objects if o.type == "MESH" and o.find_armature() == k]
    V, T, G = model(s)
    gv, gt = coords(g), polys(g)
    sole = s.objects["Kael | Guardolo"]
    sv = coords(sole)
    ids = np.array([np.flatnonzero((sg * sv[:, 0] > 0) & (abs(sv[:, 2]) < 1e-5)) for sg in (1, -1)])
    assert ids.shape == (2, 97)
    hits = {}
    grip = []
    low = 999.0
    high = -999.0
    feet = []
    tip = []
    wrist = []
    rest = inv(k)
    cache = np.load(W / "pair.npz")[side]
    diff = 0.0
    for i, f in enumerate(b.TIME):
        frame(s, f)
        M = np.array(w.matrix_world)
        vert = world(V, M)
        root = np.array(k.matrix_world)
        diff = max(
            diff,
            abs(
                cache[i]
                - np.concatenate([root @ mat(k) @ rest, np.array([w.matrix_world, g.matrix_world])])
            ).max(),
        )
        feet.append(get(sole, graph)[ids])
        tip.append(world((M[:3, 3] + 0.91 * M[:3, 2])[None], np.linalg.inv(root))[0])
        wrist.append(np.array(k.pose.bones["Hand.R"].head))
        low = min(low, vert[:, 2].min())
        high = max(high, vert[:, 2].max())
        bar = world(gv, np.array(g.matrix_world))
        a = tree(vert, T)
        c = tree(bar, gt)
        if roomtree.overlap(a):
            hits.setdefault("stone/sword", []).append(f)
        if c.overlap(a):
            hits.setdefault("gate/sword", []).append(f)
        for obj, t in parts:
            box = world(np.array(obj.evaluated_get(graph).bound_box), np.array(obj.matrix_world))
            val = None
            for mesh, target, key in [(bar, c, "gate"), (vert, a, "sword")]:
                lo, hi = mesh.min(0), mesh.max(0)
                if (box.max(0) < lo).any() or (box.min(0) > hi).any():
                    continue
                if val is None:
                    val = get(obj, graph)
                near = trimmed(val, t, lo, hi)
                if not near or not target.overlap(near):
                    continue
                if key == "gate":
                    hits.setdefault("gate/" + obj.name, []).append(f)
                else:
                    for part, (verts, tris) in G.items():
                        if not near.overlap(tree(world(verts, M), tris)):
                            continue
                        if part == "Grip core" and obj.name == "Kael | Oliva":
                            grip.append(f)
                        else:
                            hits.setdefault(part + "/" + obj.name, []).append(f)
    feet = np.stack(feet)
    slip = 0.0
    for j in range(2):
        for v in feet[:, j].transpose(1, 0, 2):
            for a, c in np.flatnonzero(np.diff(np.r_[False, v[:, 2] < 0.002, False])).reshape(
                -1, 2
            ):
                slip = max(slip, np.linalg.norm(v[a:c, :2] - v[a, :2], axis=1).max())
    hit = {n: [len(v), min(v), max(v)] for n, v in hits.items()}
    row = dict(
        source=source,
        side=side,
        contact=hit,
        grip=len(grip),
        reopen=diff,
        foot_xy_mm=slip * 1000,
        foot_min_mm=feet[:, :, :, 2].min() * 1000,
        bounds=[low, high],
        peak_tip_mm=np.linalg.norm(np.diff(tip, axis=0), axis=1).max() * 1000,
        peak_wrist_mm=np.linalg.norm(np.diff(wrist, axis=0), axis=1).max() * 1000,
    )
    print(row, flush=True)
    (W / (side + ".json")).write_text(json.dumps(row))


if "--body" in sys.argv:
    body(sys.argv[-2])

# Compare marker timing to the scene and evaluate the analytic safety test at tick rate.
CPP = r"""
#include "SceneRules.h"
#include <iostream>
#include <iomanip>
using namespace FirstDescentScene;
int main() {
 int hz,mode;
 double start,y,v;
 std::cout<<std::setprecision(15);
 while(std::cin>>hz>>start>>y>>v>>mode) {
    int fallback=-1;
    for(int n=0;n<=(mode>=2?2:1)*hz;n++) {
      double age=double(n)/hz;
      auto p=Gate(age+(mode>0?2.:0.));
      if(mode==-1){std::cout<<p.AngleDeg<<" "<<p.LiftCm<<"\n";continue;}
      double a=p.AngleDeg*acos(-1.)/180.,s=sin(a),c=cos(a);
      double dx=start+v*(mode>=2&&age>1?2-age:age)-1.5;
      double dy=(mode==3&&age<=1?0:y-500)+72;
      double x=dx*c-s*dy+1.5;
      double t=dx*s+dy*c-72;
      if(Overlaps(x,t,46.)) {fallback=n;break;}
    }
    std::cout<<fallback<<"\n";
 }
}
"""


def rules():
    import subprocess

    assert (
        b.digest(W / "SceneRules.h")
        == "7300ca82677324fb932e07ea8b2acce4e5ec1049a07804d278f12c8d21f2da69"
    )
    (W / "check.cpp").write_text(CPP)
    subprocess.run(["g++", "-std=c++17", "-O2", W / "check.cpp", "-o", W / "check"], check=True)

    def run(rows):
        return subprocess.check_output(
            [W / "check"], text=True, input="".join(" ".join(map(str, row)) + "\n" for row in rows)
        ).splitlines()

    tests = {}
    for mode in [2, 3]:
        cases = [
            (hz, -100, y, v, mode)
            for hz in [30, 60, 120, 240]
            for v in [400, 650]
            for y in range(467, 534)
        ]
        ans = [int(a) for a in run(cases)]
        assert all(
            (n >= 0) == (c[2] <= 489) and (mode != 3 or n < 0 or n > c[0])
            for c, n in zip(cases, ans)
        )
        tests[str(mode)] = {
            "sampled": len(cases),
            "hidden": len(cases) - ans.count(-1),
            "visible": ans.count(-1),
        }
    return tests, run


def sweep():
    s, k, w, g = read(H / "studio.blend")
    room = b.gate.load(H.parents[1] / "FirstDescent/SM_Descent_Catacombs.glb", b.gate.ROOM)
    V, T, G = model(s)
    gv, gt = coords(g), polys(g)
    rv, rt = coords(room), polys(room)
    blade = tree(V, T)
    low, high = V.min(0), V.max(0)

    def bounded(v, t):
        xyz = v[t]
        return v, t, xyz.min(1), xyz.max(1)

    def collide(M, lo, hi, obj):
        v, t, a, d = obj
        cand = t[(a <= hi).all(1) & (d >= lo).all(1)]
        if len(cand) == 0:
            return False
        ids, c = np.unique(cand.ravel(), return_inverse=True)
        local = (v[ids] - M[:3, 3]) @ M[:3, :3]
        crop = trimmed(local, c.reshape(-1, 3), low - 0.00002, high + 0.00002)
        return bool(crop and blade.overlap(crop))

    # Limit the static search to the doorway and both approaches.
    rv, rt, rl, rh = bounded(rv, rt)
    roomset = bounded(rv, rt[((rl < [1.5, 4.7, 2.4]) & (rh > [-1.5, -4.7, 0.3])).all(1)])
    p = dict(np.load(W / "pair.npz"))
    tests, run = rules()
    # Read the lifting and rotation law from the exact header, including the rebound.
    r = np.array([[float(a) for a in row.split()] for row in run([(240, 0, 500, 0, -1)])[:-1]])
    raw = p["A"][:, 18]
    err = []
    for f, m in zip(b.TIME, raw):
        xyz, a = b.pose(f)
        err.append(max(abs(m[:3, 3] - xyz).max(), abs(np.arctan2(m[1, 0], m[0, 0]) - a)))
    assert max(err) < 2e-6
    law = np.array([[np.degrees(np.arctan2(m[1, 0], m[0, 0])), 100 * m[2, 3]] for m in raw])
    assert abs(r - law).max() < 2e-5
    D = np.eye(4)
    D[:3, 3], a = b.pose(120)
    D[:3, :3] = np.array(b.R("Z", np.degrees(a)))
    vs = [world(gv, m) for m in [*raw, D]]
    bars = [bounded(v, gt) for v in vs]
    lanes = [467, 484, 489, 490, 500, 510, 516, 526, 533]
    cases = [
        (240, -d, y, 650, 0)
        for d in [100, 170, 215, 240, 255, 270, 300, 310, 320, 350]
        for y in lanes
    ]
    cases += [(240, 350, y, -650, 1) for y in lanes]
    first = list(map(int, run(cases)))
    table = []
    for label in "AB":
        cache = []
        for mode in [0, 1]:
            cur = p[label][:, 17].copy()
            if mode:
                cur[:, :2] *= -1
            cache.append([(m, world(V, m).min(0), world(V, m).max(0)) for m in cur])
        for num, ((hz, x, y, v, mode), hide) in enumerate(zip(cases, first)):
            shift = np.array([0.01 * (y - 500), 0.01 * x + (3.5 if not mode else -3.5), 0])
            hit = {"bar": [], "room": []}
            for i, (base, a, d) in enumerate(cache[mode]):
                M = base.copy()
                M[:3, 3] += shift
                lo, hi = a + shift - 0.00002, d + shift + 0.00002
                if collide(M, lo, hi, roomset):
                    hit["room"].append(i)
                if (hide < 0 or i < hide) and hi[1] >= -0.2 and lo[1] <= 1.6:
                    if collide(M, lo, hi, bars[-1 if mode else i]):
                        hit["bar"].append(i)
            row = dict(side=label, x=x, y=y, hide=hide, **hit)
            table.append(row)
            if hit["bar"] or hit["room"]:
                print(
                    label,
                    x,
                    y,
                    hide,
                    [(n, len(t), t[0] if t else None) for n, t in hit.items()],
                    flush=True,
                )
    counts = {
        label: {q: sum(bool(t[q]) for t in table if t["side"] == label) for q in ["room", "bar"]}
        for label in "AB"
    }
    print("counts", counts, flush=True)
    result = dict(
        source=source,
        roundtrips=tests,
        law_error=abs(law - r).max(0).tolist(),
        count=counts,
        trajectories=table,
    )
    (W / "arms.json").write_text(json.dumps(result))


if "--sweep" in sys.argv:
    sweep()


def assemble():
    rows = [json.loads((W / (n + ".json")).read_text()) for n in ("A", "B", "arms")]
    for r in rows:
        assert r["source"] == source
    a, c, measure = rows
    for side in [a, c]:
        assert side["reopen"] < 0.000002 and not side["contact"]
        assert side["grip"] == 241
        assert side["foot_xy_mm"] < 0.5 and side["foot_min_mm"] > -0.01
    assert c["peak_tip_mm"] < a["peak_tip_mm"] / 4 and c["peak_wrist_mm"] < a["peak_wrist_mm"] / 2
    P = dict(np.load(W / "pair.npz"))
    joints = [i for i, name in enumerate(P["names"]) if name not in b.carry(0)]
    assert len(joints) == 14
    unchanged = abs(P["A"][:, joints] - P["B"][:, joints]).max()
    assert unchanged < 0.000002
    # Compare one complete cycle, removing external travel.
    delta = P["B"][120:, :18] - P["B"][:-120, :18]
    delta[:, :, 1, 3] -= 3.25
    assert abs(delta).max() < 2e-5, abs(delta).max()
    assert measure["count"] == {"A": {"bar": 41, "room": 0}, "B": {"bar": 0, "room": 0}}
    for label in "AB":
        t = [r for r in measure["trajectories"] if r["side"] == label]
        assert len(t) == 99 and sum(r["hide"] >= 0 for r in t) == 69
        assert [r["hide"] for r in t if r["x"] == 350 and r["y"] in (489, 490)] == [73, -1]
        assert sum(len(r["bar"]) for r in t) == (312 if label == "A" else 0)
    out = dict(
        studio=source,
        room=b.gate.ROOM,
        grate=b.GRATE,
        scene=b.digest(W / "SceneRules.h"),
        fps=60,
        samples_hz=240,
        other_14_matrices_max=unchanged,
        cycle_max=abs(delta).max(),
        central=[a, c],
        sweep=measure,
    )
    print(unchanged, abs(delta).max(), measure["count"])
    (H / "proof/checks.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")


if "--assemble" in sys.argv:
    assemble()
