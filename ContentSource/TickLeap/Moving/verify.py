"""Measure both skinned participants, never the gap between the actor origins."""

import sys
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import m, H, W
import verify as ref

quick = "--probe" in sys.argv


def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["TickRig"], s.objects["Kael"], s.objects["SK_OssuaryTick_S06"]


def tree(v, t):
    return BVHTree.FromPolygons(v.tolist(), t.tolist(), all_triangles=True)


def matrix(r):
    return np.array([p.matrix for p in r.pose.bones])


def deform(v, a):
    return v @ a[:3, :3].T + a[:3, 3]


def inv(r):
    return np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))


s, r, k, o = read(b.STUDY)
b.wall.at(s, 55.8)
layers = b.target(s, k)
for item in s.objects:
    item.hide_viewport = item not in (o, r, k, k.parent, r.parent) and item not in [
        x for x, _, _ in layers
    ]
graph = bpy.context.evaluated_depsgraph_get()
labels = np.array(
    [o.vertex_groups[max(p.groups, key=lambda a: a.weight).group].name for p in o.data.vertices]
)
rest = b.coords(o)
faces = np.array([p.vertices[:] for p in o.data.polygons])
tips = [np.where((labels == leg + "_Hook") & (rest[:, 2] < 0.0001))[0] for leg in m.LEGS]
assert all(len(x) for x in tips)
names = [p.name for p in r.pose.bones] + [p.name for p in k.pose.bones]
assert len(names) == 46 and len(r.pose.bones) == 29 and len(k.pose.bones) == 17
ti, ki = inv(r), inv(k)
kt = []
count = 0
for obj, ids, tri in layers:
    kt.append(tri + count)
    count += len(ids)
kt = np.vstack(kt)


def positions():
    v = deform(b.coords(o.evaluated_get(graph)), np.array(o.matrix_world))
    q = np.vstack(
        [
            deform(b.coords(body.evaluated_get(graph))[ids], np.array(body.matrix_world))
            for body, ids, _ in layers
        ]
    )
    return v, q


def envelope(v, q, limit=0.095):
    near = faces[v[faces, 1].min(1) < q[:, 1].max() + limit]
    front = kt[q[kt, 1].max(1) > v[:, 1].min() - limit]
    return near, front


def surface(v, q, limit=0.095):
    near, front = envelope(v, q, limit)
    gap = v[:, 1].min() - q[:, 1].max()
    if not len(near) or not len(front):
        return gap * 1000, None, None
    qa = tree(q, front)
    ids = np.unique(near)
    val, i = min((qa.find_nearest(v[j])[3], j) for j in ids)
    return 1000 * val, str(labels[i]), np.array(qa.find_nearest(v[i])[0])


def calibration(v, q):
    # Find the first touching configuration along the locked axis.
    near, front = envelope(v, q, 0.16)
    root = tree(q, front)
    lo, hi = -0.13, 0.17

    def collision(offset):
        return root.overlap(tree(v + [0, offset, 0], near))

    if not collision(lo):
        return lo
    assert not collision(hi)
    for _ in range(13):
        mid = (lo + hi) / 2
        if collision(mid):
            lo = mid
        else:
            hi = mid
    return hi


if quick:
    for label in list(b.CASES)[:3]:
        h, yaw, depth = b.scenario(label)
        for side in "B":
            b.activate(s, label, side)
            values = []
            for f in np.round(np.arange(h + 0.9, h + 3.51, 0.1), 2):
                b.at(s, f)
                v, q = positions()
                values.append([float(f), round(calibration(v, q) * 1000, 3)])
            print(label, side, "fit", sorted(values, key=lambda x: -x[1])[:6], flush=True)

SHA = b.wall.digest(H / "studio.blend")


def save(key, d):
    print(key, str(d)[:380], flush=True)
    (W / (key + ".json")).write_text(json.dumps(dict(source=SHA, tests=d)))


def read_result(key):
    d = json.loads((W / (key + ".json")).read_text())
    assert d["source"] == SHA
    return d["tests"]


def spot(label, side):
    h, yaw, depth = b.scenario(label)
    b.activate(s, label, side)
    samples = []
    hits = []
    bound = []
    miss = label == "Passaggio"
    frames = set(range(145)) | {i / 10 for i in range(390, 681)}
    if not miss:
        frames |= {i / 100 for i in range(round(100 * h) + 100, round(100 * h) + 321)}
    last = 0.0
    for f in sorted(frames):
        b.at(s, f)
        v, q = positions()
        sep = np.max(np.maximum(v.min(0) - q.max(0), q.min(0) - v.max(0)))
        if f <= h - 0.2 or miss:
            bound.append(sep * 1000)
        if sep <= 0:
            near, front = envelope(v, q, 0.003)
            if len(near) and len(front) and tree(v, near).overlap(tree(q, front)):
                hits.append(f)
        if f == 144:
            last = surface(v, q, 0.15)[0] if not miss else 1000 * sep
        if (
            side == "B"
            and not miss
            and h - 0.1 <= f <= h + 6
            and (sep < 0.003 or f in (h, h + 1, h + 3))
        ):
            dist, part, point = surface(v, q, 0.018)
            local = (
                deform(point, np.linalg.inv(np.array(k.matrix_world)))
                if point is not None
                else None
            )
            samples.append([dist, f, part, local.tolist() if local is not None else None])

    def velocity(f):
        values = []
        for t in (f - 0.05, f + 0.05):
            b.at(s, t)
            values.append(
                np.array([k.matrix_world.translation, k.matrix_world @ k.pose.bones["Foot.L"].head])
            )
        return (np.linalg.norm(values[1] - values[0], axis=1) * 60000).tolist()

    best = min(samples) if samples else None
    save(
        "contact" + side + label,
        dict(
            impact=best,
            hits=len(hits),
            first=min(hits) if hits else None,
            last=max(hits) if hits else None,
            land_cm_s=velocity(h),
            contact_cm_s=velocity(best[1]) if best else None,
            release_mm=last,
            bound_mm=min(bound),
            elapsed_ms=(best[1] - h) * 1000 / 60 if best else None,
        ),
    )


if "--contact" in sys.argv:
    for label in b.CASES:
        for side in "BA":
            if "--one" not in sys.argv or side + label in sys.argv:
                spot(label, side)


def pose():
    return np.concatenate(
        [np.array(r.matrix_world) @ matrix(r) @ ti, np.array(k.matrix_world) @ matrix(k) @ ki]
    )


def cache():
    cache = dict(names=names, sha=SHA)
    for o2 in s.objects:
        o2.hide_viewport = o2.type == "MESH"
    for label in b.CASES:
        for side in "AB":
            b.activate(s, label, side)
            arr = []
            for i in range(1441):
                b.at(s, i / 10)
                arr.append(pose())
            cache[side + label] = np.array(arr)
    np.savez(W / "pair.npz", **cache)


if "--cache" in sys.argv:
    s, r, k, o = read(H / "studio.blend")
    cache()
    s, r, k, o = read(b.STUDY)
parts = {}
for name in m.LEGS + ["FangL", "FangR"]:
    inside = np.char.startswith(labels, name)
    ids, remap = np.unique(faces[inside[faces].all(1)].ravel(), return_inverse=True)
    parts[name] = (ids, remap.reshape(-1, 3))
sole = s.objects["Kael | Guardolo"]
sole_rest = b.coords(sole)
ids_shoe = [
    np.flatnonzero((sole_rest[:, 0] * sign > 0) & (abs(sole_rest[:, 2]) < 1e-5)) for sign in [1, -1]
]
assert all(len(u) == 97 for u in ids_shoe)


def gait(key):
    b.activate(s, key)
    h, yaw, depth = b.scenario(key)
    ready = h + (81 if key == "Passaggio" else 39)
    cache = np.load(W / "pair.npz")
    assert str(cache["sha"]) == SHA
    stream = cache["B" + key]
    base = cache["A" + key]
    assert np.max(abs(stream[:, :] - base[:, :])[: round(h * 10) + 1]) < 0.000005
    assert np.max(abs(stream[:, 29:] - base[:, 29:])) < 0.000005
    if key == "Passaggio":
        assert np.max(abs(stream - base)) < 0.000005
    foot = []
    low = []
    shoe = []
    own = []
    diff = 0.0
    carriage = 0.0
    ic = 0
    rest_pose = None
    home = None
    for i in range(1441):
        f = i / 10
        b.at(s, f)
        enemy = np.array(o.matrix_world)
        kael = np.array(k.matrix_world)
        carriage = max(
            carriage,
            float(abs(kael[:3, 3] - np.array(b.center(key, f))).max()),
            float(abs(enemy[1, 3] + b.old.travel(f, h))),
        )
        v = deform(b.coords(o.evaluated_get(graph)), enemy)
        diff = max(diff, np.max(abs(pose() - stream[i])))
        if not i:
            assert abs(kael[0, 3]) < 1e-6 and 0 < -kael[1, 3] <= 4
            rest_pose = matrix(r)
        if abs(f - ready) < 0.01:
            home = np.max(abs(matrix(r) - rest_pose))
        low.append(v[:, 2].min() * 1000)
        foot.append([v[ids] for ids in tips])
        shoe.append(
            deform(
                b.coords(sole.evaluated_get(graph))[np.concatenate(ids_shoe)],
                np.array(sole.matrix_world),
            )
        )
        if not i % 10 or h <= f <= h + 8 and not i % 2:
            by = {}
            for name, (ids, tri) in parts.items():
                limb = tree(v[ids], tri)
                for other, obj in by.items():
                    if limb.overlap(obj):
                        own.append([f, name, other])
                by[name] = limb
            ic += 1

    def slip(points, mask):
        slips = []
        for start, end in ref.intervals(mask):
            drift = float(
                np.linalg.norm(points[start:end, ..., :2] - points[start, ..., :2], axis=-1).max()
                * 1000
            )
            slips.append([drift, start / 10, (end - 1) / 10])
        return max(slips)

    claws = {}
    for name, q in zip(m.LEGS, zip(*foot)):
        a = np.array(q)
        claws[name] = slip(a, a[:, :, 2].min(1) < 0.0005)
    shoe = np.array(shoe)
    sole_mm = max(slip(a, a[:, 2] < 0.002) for a in shoe.transpose(1, 0, 2))

    def speed(q):
        return np.linalg.norm(np.diff(q, axis=0), axis=-1).max() * 1000

    def angle(v):
        z = v[:, :, :3, :3]
        return np.rad2deg(np.arccos(np.clip(((z[1:] * z[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1))).max()

    j = names.index("Shield")
    t = np.array(r.data.bones["Shield"].matrix_local)
    late = (stream[round((h + 5) * 10) : round(ready * 10) + 1, j] @ t)[:, :3, 3]
    movement = (stream[:, 29:] @ np.linalg.inv(ki))[:, :, :3, 3]
    save(
        "gait" + key,
        dict(
            sole=sole_mm,
            shoe_z_mm=1000 * shoe[:, :, 2].min(),
            ground_mm=min(low),
            leg_mm=max(q[0] for q in claws.values()),
            claws=claws,
            crossings=own,
            limb_frames=ic,
            ready=home,
            source=diff,
            carriage=carriage,
            degrees_player=angle(stream[:, 29:]),
            degrees_tick=angle(stream[:, :29]),
            player_step_mm=speed(movement),
            recovery_step_mm=speed(late),
        ),
    )


if "--gait" in sys.argv:
    for label in b.CASES:
        gait(label)


def subset(obj, fn):
    p = np.array([v.co[:] for v in obj.data.vertices])
    tri = np.array([p.vertices[:] for p in obj.data.polygons])
    chosen = tri[fn(*p[tri].mean(1).T)]
    ids, t = np.unique(chosen.ravel(), return_inverse=True)
    return obj, ids, t.reshape(-1, 3)


def hem(obj, vertical):
    t = np.array([p.vertices[:] for p in obj.data.polygons])
    p = np.array([v.co[:] for v in obj.data.vertices])[t]
    z = p[:, :, 2].mean(1)
    mask = (0.28 <= z) & (z <= 0.45)
    if vertical:
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        mask &= abs(n[:, 2]) < 0.75 * np.linalg.norm(n, axis=1)
    ids, tri = np.unique(t[mask].ravel(), return_inverse=True)
    return obj, ids, tri.reshape(-1, 3)


def body_tests():
    objs = {o.name[7:]: o for o in s.objects if o.name.startswith("Kael | ")}
    boots = objs["Pelle ingrassata"]
    shirt = objs["Lino"]
    hand = subset(objs["Oliva"], lambda x, y, z: (abs(x) > 0.27) & (z < 1))
    tests = {
        "boots": tuple(
            subset(boots, lambda x, y, z, sign=sign: (x * sign > 0.001) & (z < 0.47))
            for sign in [-1, 1]
        ),
        "cuffs_torso": (
            subset(shirt, lambda x, y, z: (abs(x) > 0.27) & (z < 1.13)),
            subset(shirt, lambda x, y, z: abs(x) < 0.185),
        ),
        "hand_pants": (hand, subset(objs["Panno"], lambda x, y, z: z > 0.5)),
        "hand_tunic": (
            hand,
            subset(objs["Cuoio"], lambda x, y, z: (abs(x) < 0.197) & (z > 0.85)),
        ),
        "hand_leather": (hand, subset(boots, lambda x, y, z: z > 0.85)),
        "hand_shoulders": (hand, subset(objs["Spalle"], lambda x, y, z: z > 1.3)),
        "hem_leather": (hem(objs["Panno"], False), hem(boots, True)),
        "hem_cuff": (hem(objs["Panno"], False), hem(objs["Cuoio"], True)),
    }
    for ob in objs.values():
        ob.hide_viewport = False
    data = {}
    for label in b.CASES:
        b.activate(s, label)
        counts = data[label] = {j: [] for j in tests}
        for f in range(145):
            s.frame_set(f)
            positions = {}
            for name, (lhs, rhs) in tests.items():
                pair = []
                for ob, ids, tri in (lhs, rhs):
                    if ob not in positions:
                        positions[ob] = b.coords(ob.evaluated_get(graph))
                    pair.append(tree(positions[ob][ids], tri))
                if pair[0].overlap(pair[1]):
                    counts[name].append(f)
        print(label, {j: len(items) for j, items in counts.items()}, flush=True)
    return data


if "--body" in sys.argv:
    save("skin", body_tests())


def contract():
    import subprocess

    digest = b.wall.digest(W / "rules.h")
    assert digest == "90006bc2d1d560683fc0416ed1e74db2d282632db437aa31ef7d7c303a8259c5"
    code = r"""
#include "rules.h"
#include <iostream>
#include <iomanip>
#include <cassert>
int main(){
    using namespace EidolonOssuaryTick;
    int hz,mode;
    double start,limit;
    while(std::cin>>hz>>mode>>start>>limit){
        Attack a;
        const double d2=start*start;
        assert(!a.Begin(false,d2) && !a.Begin(true,401.*401.));
        assert(a.Begin(true,d2) && !a.Begin(true,d2));
        int leap=-1,land=-1,ready=-1,hit=0;
        double travel=0;
        const float dt=1.f/hz;
        for(int i=1;i<=4*hz;++i){
            auto phase=a.Current;
            assert(!a.Begin(true,d2));
            if(phase==Phase::Leap){
                double step=a.LeapDistance(dt);
                if(mode && travel+step>=limit){
                    travel=limit;
                    assert(a.Land(mode==2));
                    hit+=mode==2;
                    land=i;
                    assert(!a.Land(true));
                    continue;
                }
                travel+=step;
            }
            a.AdvanceTime(dt);
            if(phase==Phase::Windup && a.Current==Phase::Leap)leap=i;
            if(phase==Phase::Leap && a.Current==Phase::Recovery)land=i;
            if(a.Current==Phase::Ready){ready=i;break;}
        }
        assert(leap>0 && land>leap && ready>land && hit==(mode==2));
        assert(!a.Land(true) && a.Begin(true,d2));
        std::cout<<leap<<" "<<land<<" "<<ready<<" "<<hit<<" "<<std::setprecision(12)<<travel<<"\n";
    }
}
"""
    (W / "probe.cpp").write_text(code)
    subprocess.run(["g++", "-std=c++17", "probe.cpp", "-o", "probe"], cwd=W, check=True)
    inputs = []
    for key in b.CASES:
        start = -100 * b.center(key, 0).y
        stop = 100 * m.distance(b.scenario(key)[0])
        for hz in [30, 60, 120]:
            for mode in [2, 1, 0] if key != "Passaggio" else [0]:
                inputs.append((key, hz, mode, start, stop))
    data = "".join(f"{h} {m0} {s0} {d}\n" for _, h, m0, s0, d in inputs)
    lines = subprocess.check_output([str(W / "probe")], input=data, text=True).splitlines()
    out = []
    for (key, hz, mode, start, stop), line in zip(inputs, lines, strict=True):
        a, c, d, events, y = map(float, line.split())
        assert abs(y - (stop if mode else 313.6)) < 1e-4
        for elapsed, expected in [
            (a, 0.65),
            (c - a, y / 980),
            (d - c, 0.65 if mode == 2 else 1.35),
        ]:
            assert -1e-4 <= elapsed - expected * hz <= 1.0001
        out.append(
            dict(
                case=key,
                hz=hz,
                start_cm=start,
                stop=["free", "block", "player"][mode],
                leap=int(a),
                land=int(c),
                ready=int(d),
                player_events=int(events),
                cm=y,
            )
        )
    assert len(out) == 30
    return dict(header=digest, simulated=out)


def assemble():
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    skin = read_result("skin")
    result = {
        "sha256": SHA,
        "study": b.wall.digest(b.STUDY),
        "blender": bpy.app.version_string,
        "cases": {},
        "cpp": contract(),
    }

    def changes(arr):
        q = arr[:, :29, :3, :3]
        a = np.rad2deg(np.arccos(np.clip(((q[1:] * q[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1)))
        i, j = np.unravel_index(a.argmax(), a.shape)
        return dict(
            peak=float(a[i, j]),
            bone=names[j],
            frame=i / 10,
            delta=float(np.max(abs(np.diff(a, axis=0)))),
        )

    for label in b.CASES:
        h, yaw, depth = b.scenario(label)
        a, c = [read_result("contact" + side + label) for side in "AB"]
        g = read_result("gait" + label)
        angles = {side: changes(p[side + label]) for side in "AB"}
        assert (
            g["sole"][0] < 0.25
            and g["leg_mm"] < 0.2
            and g["shoe_z_mm"] > -0.5
            and g["ground_mm"] > -0.1
        )
        assert (
            g["ready"] < 2e-6
            and g["recovery_step_mm"] < 2.5
            and g["source"] < 5e-6
            and g["carriage"] < 2e-6
        )
        assert not g["crossings"] and g["limb_frames"] >= 177
        assert g["degrees_player"] < 1 and g["player_step_mm"] < 6
        assert not any(v for k, v in skin[label].items() if not k.startswith("hem_"))
        assert c["hits"] == 0 and c["bound_mm"] > 0 and c["release_mm"] > 30
        assert angles["B"]["peak"] < 3.1 and angles["B"]["delta"] < 1.3
        if label != "Passaggio":
            assert a["hits"] and a["first"] > h
            dist, f, part, point = c["impact"]
            assert 0 < dist < 0.5 and part == "FangL" and point[0] > 0.05 and 0.04 < point[2] < 0.16
            assert (
                0 < c["elapsed_ms"] < 50 and c["contact_cm_s"][0] > 5 and c["contact_cm_s"][1] > 100
            )
            assert angles["B"]["peak"] < angles["A"]["peak"]
        else:
            assert a == c and c["bound_mm"] > 150
        result["cases"][label] = dict(
            land=h,
            yaw_deg=yaw,
            depth_mm=depth * 1000,
            A=a,
            B=c,
            gait=g,
            angular600Hz=angles,
            skin60Hz={k: len(v) for k, v in skin[label].items()},
        )
    (H / "proof/checks.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(
        "OK",
        sum(v["A"]["hits"] for v in result["cases"].values()),
        "to zero,",
        len(result["cpp"]["simulated"]),
        "C++",
    )


if "--assemble" in sys.argv:
    assemble()
