"""Registered surfaces, first obstruction, recovery and return."""

import sys
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import m, H, W

SOURCE = b.sha(H / "studio.blend")
import verify as ref

quick = "--probe" in sys.argv


def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["Ram"], s.objects["Kael"], s.objects["MarrowRam19"]


def tree(x, t):
    return BVHTree.FromPolygons(x.tolist(), t.tolist(), all_triangles=True)


def patch(x, t):
    ids, sub = np.unique(t.ravel(), return_inverse=True)
    return tree(x[ids], sub.reshape(-1, 3))


def matrix(r):
    return np.array([p.matrix for p in r.pose.bones])


def inv(r):
    return np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))


def polys(o):
    return np.array([p.vertices[:] for p in o.data.polygons])


def deform(x, mat):
    return x @ mat[:3, :3].T + mat[:3, 3]


s, r, k, o = read(W / "Ariete_Kael.blend")
labels = np.array(
    [o.vertex_groups[max(p.groups, key=lambda a: a.weight).group].name for p in o.data.vertices]
)
names = [p.name for p in r.pose.bones] + [p.name for p in k.pose.bones]
assert len(names) == 32 and len(k.pose.bones) == 17
rest = ref.pts(o)
faces = polys(o)
layers = {obj: polys(obj) for obj in s.objects if obj.type == "MESH" and obj.find_armature() == k}
g = bpy.context.evaluated_depsgraph_get()


def get(obj):
    return deform(ref.pts(obj.evaluated_get(g)), np.array(obj.matrix_world))


def sub(p, t, mask):
    tri = t[mask[t].any(1)]
    if not len(tri):
        return None
    ids, part = np.unique(tri.ravel(), return_inverse=True)
    return p[ids], part.reshape(-1, 3)


def head_and_body(v, margin):
    # Clip only triangles which cannot cross the opposing range along Y.
    lim = v[:, 1].min()
    best = -999
    items = []
    for ob, tri in layers.items():
        p = get(ob)
        best = max(best, p[:, 1].max())
        if p[:, 1].max() + margin < lim:
            continue
        side = sub(p, tri, p[:, 1] >= lim - margin)
        if side:
            items.append((ob.name, *side))
    if not items:
        return None, [], (lim - best)
    return sub(v, faces, v[:, 1] <= best + margin), items, (lim - best)


def calibrate(label):
    b.activate(s, label)
    c = b.Course(label)
    found = []
    for dt in [-0.1, 0, 0.1, 0.3, 1.0]:
        b.at(s, c.h + dt)
        head, body, clear = head_and_body(get(o), 0.13)
        if not body:
            continue
        v, tri = head
        trim = [(n, tree(p, t)) for n, p, t in body]

        def overlap(d):
            a = tree(v + [0, d, 0], tri)
            return [n for n, t in trim if t.overlap(a)]

        lo, hi = -0.10, 0.23
        if not overlap(lo):
            continue
        for _ in range(13):
            mid = (lo + hi) / 2
            if overlap(mid):
                lo = mid
            else:
                hi = mid
        found.append([c.extra + hi, dt, overlap(lo)])
    print(label, sorted(found, reverse=True)[:6], flush=True)


if quick:
    calibrate(sys.argv[-2])
    sys.exit(0)

ir, ik = inv(r), inv(k)
groups = np.array([names.index(n) for n in labels])
order = ref.vertex_order(W, rest, groups)
assert np.all(np.ptp(groups[faces], axis=1) == 0)
patches = {}
for name in names[1:15]:
    ids, remap = np.unique(faces[labels[faces[:, 0]] == name].ravel(), return_inverse=True)
    patches[name] = (ids, remap.reshape(-1, 3).tolist())
parents = {p.name: p.parent.name for p in r.pose.bones if p.parent}
hooves = {n: np.flatnonzero((labels == "Hoof_" + n) & (rest[:, 2] < 0.0001)) for n in m.LEGS}
sole = s.objects["Kael | Guardolo"]
boot = np.flatnonzero(abs(ref.pts(sole)[:, 2]) < 1e-5)


def self_test(v, f, cross, shoulder):
    prev = {}
    for name, (indices, tri) in patches.items():
        p = v[indices]
        a = BVHTree.FromPolygons(p.tolist(), tri, all_triangles=True)
        for key, x in prev.items():
            hits = a.overlap(x)
            if set((key, name)) in ({"Head", "Upper_Fore_L"}, {"Head", "Upper_Fore_R"}):
                if hits:
                    side = name if name.startswith("Upper") else key
                    shoulder[side] = max(shoulder.get(side, [0, 0]), [len(hits), f])
            elif bool(hits) != (parents[key] == name or parents[name] == key):
                cross.append([f, key, name, len(hits)])
        prev[name] = a


def rigid(label):
    b.activate(s, label)
    c = b.Course(label)
    for ob in layers:
        ob.hide_viewport = True
    tracks = {n: [] for n in m.LEGS}
    low = []
    cross = []
    shoulder = {}
    frame = []
    root = 0.0
    base = None
    last = round(c.end * 10) + 100
    o.hide_viewport = True
    for i in range(last + 1):
        f = i / 10
        b.at(s, f)
        mats = matrix(r)
        if i == 0:
            base = mats
        if i == round(10 * c.ready):
            ready_error = float(np.abs(mats - base).max())
        if i == round(10 * c.end):
            at_home = float(np.abs(mats - base).max())
        root = max(root, float(np.abs(mats[0] - base[0]).max()))
        world = np.array(r.matrix_world)
        skin = world @ mats @ ir
        for n, ids in hooves.items():
            m0 = skin[names.index("Hoof_" + n)]
            tracks[n].append(deform(rest[ids], m0))
        if i % 10 == 0:
            v = np.empty_like(rest)
            for name, (ids, tri) in patches.items():
                v[ids] = deform(rest[ids], skin[names.index(name)])
            low.append(float(v[:, 2].min()) * 1000)
            frame.append(mats)
            if f >= 67:
                self_test(v, f, cross, shoulder)
    info = dict(
        bones=names[:15],
        source=SOURCE,
        root=root,
        ready_pose_change=ready_error,
        at_home_error=at_home,
        home_error=float(np.abs(mats - base).max()),
        start=c.h,
        ready=c.ready,
        end=c.end,
        residual_cm=c.d(c.end) * 100,
        open_or_cross=cross,
        shoulders=shoulder,
        min_z_mm=min(low),
        feet={},
    )
    mats = np.array(frame)
    info["return_min_m"] = float(mats[int(c.ready) :, 1, 2, 3].min())
    info["local_step_mm"] = float(
        1000 * np.linalg.norm(np.diff(mats[66:, 1, :3, 3], axis=0), axis=-1).max()
    )
    for n, pts in tracks.items():
        arr = np.array(pts)
        win = []
        for a, end, y, dx in c.plants[n]:
            part = arr[int(np.ceil(a * 10 - 1e-6)) : int(np.floor(end * 10 + 1e-6)) + 1]
            win.append(
                [
                    a,
                    end,
                    float(1000 * np.linalg.norm(part[:, :, :2] - part[0, :, :2], axis=2).max()),
                    float(1000 * abs(part[:, :, 2]).max()),
                ]
            )
        info["feet"][n] = dict(
            windows=win,
            min_hoof_mm=float(1000 * arr[670:, :, 2].min()),
            min_all_mm=float(1000 * arr[:, :, 2].min()),
        )
    print(
        label,
        "cross",
        len(cross),
        cross[:3],
        "shoulders",
        shoulder,
        "rest",
        ready_error,
        info["home_error"],
        "feet",
        max(w[2] for a in info["feet"].values() for w in a["windows"]),
        min(a["min_hoof_mm"] for a in info["feet"].values()),
        "step",
        info["local_step_mm"],
        flush=True,
    )
    (W / (label + ".rig")).write_text(json.dumps(info))
    np.save(W / (label + ".npy"), mats)
    for ob in [*layers, o]:
        ob.hide_viewport = False


if "--rig" in sys.argv:
    rigid(sys.argv[-2])
    sys.exit(0)


def detect(v, calc):
    head, body, clear = head_and_body(v, 0.015 if calc else 0.0002)
    if not body:
        return [], None, clear
    hv, tri = head
    a = tree(hv, tri)
    hits = []
    samples = []
    for name, p, t in body:
        other = tree(p, t)
        if a.overlap(other):
            hits.append(name)
        if calc:
            # Both directions: a tip can face the interior of a broad plate.
            for pt in p[p[:, 1] >= hv[:, 1].min() - 0.012]:
                xyz, _, j, d = a.find_nearest(pt)
                samples.append([1000 * d, name, list(xyz), pt.tolist()])
            for pt in hv[hv[:, 1] <= p[:, 1].max() + 0.012]:
                xyz, _, j, d = other.find_nearest(pt)
                samples.append([1000 * d, name, pt.tolist(), list(xyz)])
    return hits, min(samples) if samples else None, clear


def pair(label):
    c = b.Course(label)
    b.activate(s, label)
    impacts = []
    near = []
    miss = []
    released = []
    frames = (
        [i / 10 for i in range(round(10 * c.h) - 11, round(10 * c.h) + 38)]
        + [i / 100 for i in range(round(100 * c.h) - 6, round(100 * c.h) + 9)]
        + list(range(int(c.h - 6), int(c.ready) + 18))
    )
    if c.free:
        frames = list(range(68, 426))
    if label == b.A:
        frames = list(range(78, 223)) + [c.h]
    stop_gap = None
    a_gap = None
    for f in sorted(set(frames)):
        b.at(s, f)
        v = get(o)
        if c.free:
            world = np.vstack([get(ob) for ob in layers])
            bound = np.max(np.maximum(v.min(0) - world.max(0), world.min(0) - v.max(0)))
            miss.append([float(bound * 1000), f])
            if bound > 0:
                continue
        if label == b.A and abs(f - c.h) < 1e-5:
            shell = tree(v, faces)
            q = np.vstack([get(ob) for ob in layers])
            a_gap = float(
                1000 * min(shell.find_nearest(pt)[3] for pt in q[q[:, 1] > v[:, 1].min() - 0.5])
            )
        hits, pt, bound = detect(v, label != b.A and abs(f - c.h) < 0.4)
        if abs(f - c.h) < 1.0e-5:
            stop_gap = 1000 * float(bound)
        if hits:
            impacts.append([f, hits])
        if pt:
            near.append([pt[0], f, *pt[1:]])
        if f >= c.h + 8 and not c.free:
            released.append([float(bound * 1000), f])
    info = dict(
        source=SOURCE,
        lock_cm=100 * c.lock,
        yaw=c.yaw,
        speed_at_hit_cm_s=100 * (c.track(c.h + 0.05)[1][1] - c.track(c.h - 0.05)[1][1]) * 600,
        travel_cm=100 * c.total,
        axis_bound_at_stop_mm=stop_gap,
        gap_A_mm=a_gap,
        first_cross=impacts[:4],
        cross=len(impacts),
        nearest=min(near) if near else None,
        miss=min(miss) if miss else None,
        release=next((x for x in released if x[0] > 25), None),
    )
    (W / (label + ".pair")).write_text(json.dumps(info))
    print(label, info, flush=True)


if "--pair" in sys.argv:
    pair(sys.argv[-2])
    sys.exit(0)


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


def body_tests(case):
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
    for label in [case]:
        b.activate(s, label)
        counts = data[label] = {j: [] for j in tests}
        for f in range(64, 137):
            s.frame_set(f)
            positions = {}
            for name, (lhs, rhs) in tests.items():
                pair = []
                for ob, ids, tri in (lhs, rhs):
                    if ob not in positions:
                        positions[ob] = ref.pts(ob.evaluated_get(g))
                    pair.append(tree(positions[ob][ids], tri))
                if pair[0].overlap(pair[1]):
                    counts[name].append(f)
        print(label, {j: len(items) for j, items in counts.items()}, flush=True)
    return data


def player(label):
    o.hide_viewport = True
    groups = body_tests(label)[label]
    b.activate(s, label)
    for ob in layers:
        ob.hide_viewport = ob != sole
    shoes = []
    wrists = []
    for i in range(500, 1431):
        b.at(s, i / 10)
        shoes.append(get(sole)[boot])
        wrists.append([np.array(k.pose.bones["Hand." + side].head) for side in "LR"])
    shoes = np.array(shoes)
    drift = []
    for p in shoes.transpose(1, 0, 2):
        for start, end in ref.intervals(p[:, 2] < 0.002):
            xy = p[round(start * 10) : round(end * 10) + 1, :2]
            drift.append(float(np.linalg.norm(xy - xy[0], axis=1).max() * 1000))
    info = dict(
        source=SOURCE,
        groups=groups,
        wrist_600_mm=float(1000 * np.linalg.norm(np.diff(wrists, axis=0), axis=-1).max()),
        sole_min_mm=float(1000 * shoes[:, :, 2].min()),
        sole_max_mm=max(drift),
    )
    print(
        label,
        "soles",
        max(drift),
        info["sole_min_mm"],
        "wrist step",
        info["wrist_600_mm"],
        flush=True,
    )
    (W / (label + ".hero")).write_text(json.dumps(info))
    for ob in [*layers, o]:
        ob.hide_viewport = False


if "--hero" in sys.argv:
    player(sys.argv[-2])
    sys.exit(0)


def cinema():
    buf = dict(names=names, groups=order)
    for ob in [*layers, o]:
        ob.hide_viewport = True
    for name, label in [("A", b.A), ("B", b.B)]:
        b.activate(s, label)
        frames = []
        local = []
        for f in range(251):
            b.at(s, f + 0.4)
            local.append(np.concatenate([matrix(r), matrix(k)]))
            frames.append(
                np.concatenate(
                    [
                        np.array(r.matrix_world) @ matrix(r) @ ir,
                        np.array(k.matrix_world) @ matrix(k) @ ik,
                    ]
                )
            )
        buf[name] = np.array(frames)
        buf[name + "_pose"] = np.array(local)
    np.savez(W / "pair.npz", **buf)
    for ob in [*layers, o]:
        ob.hide_viewport = False


if "--cache" in sys.argv:
    cinema()
    sys.exit(0)


def probe():
    import subprocess

    program = r"""
#include "rules.h"
#include <iostream>
using namespace EidolonMarrowRam;
int main(){
    for(int hz:{30,60,120})for(double halted:{292.,308.,328.,900.}){
        Attack a;
        const double lock=(halted==292.?458.388:halted==328.?494.211:489.805);
        if(a.Begin(false,lock)||a.Begin(true,23.99)||a.Begin(true,650.01))return 1;
        if(!a.Begin(true,lock)||a.Begin(true,lock)||a.Stop(Impact::Player))return 2;
        const float dt=1.f/hz;
        double d=0;
        int launch=0,stop=0,ready=0,home=0;
        for(int tick=1;tick<=hz*10;++tick){
            auto was=a.Current;
            if(was==Phase::Charge){
                d+=a.ChargeDistance(dt);
                if(halted<900. && d>=halted-1.e-5){
                    d=halted;
                    if(!a.Stop(Impact::Player)||a.Stop(Impact::Obstacle))return 3;
                }
            }
            if(was==Phase::Ready){
                if(d<=6.){
                    home=tick;
                    break;
                }
                d-=std::min(d,210.*dt);
                continue;
            }
            if(a.Current==was)a.AdvanceTime(dt);
            if(a.Current==Phase::Recovery && a.Begin(true,lock))return 4;
            if(a.DamageMultiplier()!=1.)return 5;
            if(a.Current!=was){
                if(a.Current==Phase::Charge)launch=tick;
                if(was==Phase::Charge)stop=tick;
                if(a.Current==Phase::Ready)ready=tick;
            }
        }
        if(!launch||!stop||!ready||!home||!a.Begin(true,lock))return 6;
        if((a.LastImpact==Impact::Player)!=(halted<900.))return 7;
        std::cout<<hz<<" "<<halted<<" "<<launch<<" "<<stop<<" "<<ready<<" "<<home<<" "<<d<<"\n";
    }
}
"""
    subprocess.run(
        ["c++", "-std=c++17", "-x", "c++", "-", "-o", "first"],
        input=program,
        cwd=W,
        check=True,
        text=True,
    )
    records = []
    for row in subprocess.check_output([W / "first"], text=True).splitlines():
        hz, d, launch, stop, ready, home, left = map(float, row.split())
        records.append(
            dict(
                hz=int(hz),
                travel_cm=d,
                launch_tick=int(launch),
                stop_tick=int(stop),
                ready_tick=int(ready),
                first_home_check=int(home),
                remaining_cm=left,
            )
        )
    assert len(records) == 12
    return records


def register():
    # The compressed work file contains both armatures. Verify transform agreement
    # against the full scene and the source of the A/B before checking support.
    scene, rig, hero, mesh = read(H / "studio.blend")
    mesh.hide_viewport = True
    cache = np.load(W / "pair.npz")
    out = {}
    for mode, label in [("A", b.A), ("B", b.B)]:
        b.activate(scene, label)
        local = []
        for f in range(251):
            b.at(scene, f + 0.4)
            local.append(np.concatenate([matrix(rig), matrix(hero)]))
        out["video_pose_error_" + mode] = float(abs(np.array(local) - cache[mode + "_pose"]).max())
        assert out["video_pose_error_" + mode] < 5.0e-6
    assert np.abs(cache["A"][:67] - cache["B"][:67]).max() < 2.0e-6
    assert np.abs(cache["A"][218:] - cache["A"][218]).max() < 2.0e-6
    b.activate(scene, b.A)
    original = []
    for f in range(68):
        scene.frame_set(f)
        original.append(matrix(rig))
    for label in [*b.CASES, b.MISS]:
        b.activate(scene, label)
        c = b.Course(label)
        mats = np.load(W / (label + ".npy"))
        error = abs(mats[:68] - original).max()
        assert error < 2e-6
        worst = 0.0
        zy = 0.0
        steps = []
        err = 0.0
        for f, expected in enumerate(mats):
            scene.frame_set(f)
            err = max(err, float(abs(matrix(rig) - expected).max()))
        assert err < 2e-6
        # Include the exact boundaries of non-integer diagonal supports. Use
        # extremal points of a sole's convex hull for the drift of a rigid part.
        from scipy.spatial import ConvexHull

        for n, ids in hooves.items():
            pts = rest[ids]
            hull = pts[ConvexHull(pts, qhull_options="QJ").vertices]
            idx = names.index("Hoof_" + n)
            for a, end, y, dx in c.plants[n]:
                end = min(end, c.end + 10)
                for f in [a, end] + [
                    round(j / 40, 4) for j in range(int(np.ceil(a * 40)), int(end * 40) + 1, 3)
                ]:
                    b.at(scene, f)
                    mat = np.array(rig.matrix_world @ rig.pose.bones["Hoof_" + n].matrix) @ ir[idx]
                    actual = deform(hull, mat)
                    if f == a:
                        origin = actual
                    worst = max(
                        worst,
                        float(1000 * np.linalg.norm(actual[:, :2] - origin[:, :2], axis=1).max()),
                    )
                    zy = max(zy, float(1000 * abs(actual[:, 2]).max()))
        for i in range(675, round((c.end + 9) * 10) + 1):
            b.at(scene, i / 10)
            steps.append(np.array(rig.pose.bones["Barrel"].head))
        delta = np.linalg.norm(np.diff(steps, axis=0), axis=-1) * 1000
        out[label] = dict(
            reload_max=err,
            original_scrapes_max=float(error),
            drift_extra_mm=worst,
            height_extra_mm=zy,
            step_local_600_mm=float(delta.max()),
            step_return_600_mm=float(delta[round(c.ready * 10) - 675 :].max()),
        )
        print(label, out[label], flush=True)
    (W / "extra.json").write_text(json.dumps(dict(source=SOURCE, out=out)))


if "--registration" in sys.argv:
    register()
    sys.exit(0)


def hind():
    drift = {}
    for mode, label in zip("AB", [b.A, b.B]):
        b.activate(s, label)
        for obj in [*layers, o]:
            obj.hide_viewport = True
        points = []
        j = names.index("Hoof_Hind_L")
        for i in range(844, 859):
            b.at(s, i / 10)
            transform = np.array(r.matrix_world @ r.pose.bones["Hoof_Hind_L"].matrix) @ ir[j]
            points.append(deform(rest[hooves["Hind_L"]], transform))
        pts = np.array(points)
        drift[mode] = dict(
            slip_mm=float(1000 * np.linalg.norm(pts[:, :, :2] - pts[0, :, :2], axis=-1).max()),
            max_z_mm=float(1000 * abs(pts[:, :, 2]).max()),
        )
    return drift


def finish():
    assert b.sha(H.parent / "Ram.blend") == b.BASE and b.sha(W / "Ram.glb") == m.DIGEST
    assert b.sha(W.parent / "Kael.glb") == b.hero.PILOT
    names_in = [
        "../Kael.glb",
        "Ram.glb",
        "continuity.py",
        "stage.py",
        "rules.h",
        "paired.py",
        "Floor.glb",
        "KaelArms.blend",
        "Hit.blend",
    ]
    assert np.load(W / "pair.npz")["B"].shape == (251, 32, 4, 4)
    out = dict(
        source=SOURCE,
        blender=bpy.app.version_string,
        base=b.BASE,
        materials={key: b.sha(W / key) for key in names_in},
        video_range=[47.4, 250.4],
        video_fps=60,
        support_hz=600,
        body_hz=60,
        collision_hz=60,
        impact_hz=600,
        refined_hz=6000,
        hind_L_84_4_to_85_8=hind(),
        examples=ref.probe(W),
        rules=probe(),
        tests={},
    )
    assert out["hind_L_84_4_to_85_8"]["A"]["slip_mm"] > 270
    assert out["hind_L_84_4_to_85_8"]["B"]["slip_mm"] < 0.01
    assert {r["hz"] for r in out["rules"]} == {30, 60, 120}
    assert sorted((r["stop_tick"], r["ready_tick"]) for r in out["rules"] if r["hz"] == 60) == [
        (84, 153),
        (85, 154),
        (86, 155),
        (114, 165),
    ]
    extra = json.loads((W / "extra.json").read_text())
    assert extra["source"] == SOURCE
    out["reopen"] = extra["out"]
    for label in [b.A, *b.CASES, b.MISS]:
        t = out["tests"][label] = {}
        for part in ["pair"] if label == b.A else ["pair", "rig", "hero"]:
            t[part] = json.loads((W / (label + "." + part)).read_text())
            assert t[part]["source"] == SOURCE
        pt = t["pair"]
        if label == b.A:
            assert pt["gap_A_mm"] > 90
            continue
        rig = t["rig"]
        hero = t["hero"]
        reg = extra["out"][label]
        assert not pt["cross"] and not rig["open_or_cross"], (label, pt["first_cross"])
        if label != b.MISS:
            distance, frame, name, tip, target = pt["nearest"]
            assert 0 < distance <= 0.5 and name == "Kael | Panno" and 0.32 < tip[2] < 0.54, pt
            assert abs(frame - rig["start"]) < 0.05 and pt["release"][0] > 25
            assert abs(rig["ready"] - rig["start"] - 69) < 1e-5
        else:
            assert pt["miss"][0] > 100 and rig["ready"] == 165
        if label == b.B:
            assert pt["speed_at_hit_cm_s"] > 40
        assert rig["root"] < 2e-6 and 0 <= rig["residual_cm"] <= 6
        assert rig["at_home_error"] < 5e-6 and rig["home_error"] < 2e-6
        assert rig["return_min_m"] > 0.75 and rig["local_step_mm"] < 90
        for n, results in rig["feet"].items():
            assert results["min_hoof_mm"] > -0.1 and results["min_all_mm"] > -0.3
            for a, end, drift, z in results["windows"]:
                assert drift < 0.01 and z < 0.1
        assert max(p[0] for p in rig["shoulders"].values()) <= 151
        assert reg["drift_extra_mm"] < 0.3 and reg["height_extra_mm"] < 0.5
        assert reg["step_local_600_mm"] < 13 and reg["step_return_600_mm"] < 4
        assert hero["sole_min_mm"] > -0.5 and hero["sole_max_mm"] < (
            0.53 if label == b.MISS else 0.25
        )
        assert hero["wrist_600_mm"] < 10
        assert not any(v for n, v in hero["groups"].items() if not n.startswith("hem_"))
    (H / "proof/checks.json").write_text(json.dumps(out, indent=2) + "\n")
    print("OK", SOURCE, len(out["tests"]), out["hind_L_84_4_to_85_8"])


if "--assemble" not in sys.argv:
    cinema()
    for label in [*b.CASES, b.MISS]:
        rigid(label)
        pair(label)
        player(label)
    pair(b.A)
    register()
    # Restore the full scene for the independent hind-hoof measurement.
    s, r, k, o = read(W / "Ariete_Kael.blend")
    layers = {
        obj: polys(obj) for obj in s.objects if obj.type == "MESH" and obj.find_armature() == k
    }
finish()
