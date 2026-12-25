"""Rebind single actions, evaluate deformed surfaces, exercise isolated scene timings."""

import sys, json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, END, NAMES, frame, glb

sys.path.insert(0, str(H.parent / "UpperBody"))
import verify as upper

SOURCE = glb.digest(H / "studio.blend")


def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["Kael"], s.objects["CrawlerRig"]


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
    return world(upper.coords(o.evaluated_get(graph)), np.array(o.matrix_world))


def trimmed(v, tri, lo, hi):
    for j in (2, 1, 0):
        xyz = v[tri, j]
        tri = tri[~((xyz < lo[j]).all(1) | (xyz > hi[j]).all(1))]
        if not len(tri):
            return None
    ids, part = np.unique(tri.ravel(), return_inverse=True)
    return tree(v[ids], part.reshape(-1, 3))


def model(s):
    objs = [o for o in s.objects if o.parent == s.objects["Valdris"]]
    assert len(objs) == 12
    verts = []
    faces = []
    groups = {}
    start = 0
    for o in objs:
        p = world(upper.coords(o), np.array(o.matrix_local))
        tri = polys(o)
        groups[o.name] = (p, tri)
        verts.append(p)
        faces.append(tri + start)
        start += len(p)
    verts = np.concatenate(verts)
    assert abs(verts[:, 2].max() - 0.91) < 0.00001
    return verts, np.vstack(faces), groups


def near_segment(M, center):
    d = M[:3, 2]
    base = M[:3, 3]
    t = np.clip((center - base) @ d, 0.13, 0.91)
    return np.linalg.norm(base + t * d - center)


def inspect(name, side, step=2):
    b.place(s, name, side)
    graph = bpy.context.evaluated_depsgraph_get()
    s.objects["Crawler"].hide_viewport = name not in ("Hit", "Light")
    all_coll = {}
    handle = {}
    ext = [999, -999]
    grip = 0.0
    V, T, G = model(s)
    layers = [(o, polys(o)) for o in s.objects if o.type == "MESH" and o.find_armature() == r]
    if name in ("Hit", "Light"):
        layers.append((s.objects["Crawler"], polys(s.objects["Crawler"])))
    groups = upper.split(s.objects)
    hands = [
        ("hand" + a, part)
        for a in "LR"
        for part in (
            "Panno",
            "Pelle ingrassata",
            "Lino",
            "Cuoio",
            "Spalle",
            "Ottone",
            "faceL",
            "faceR",
        )
        if part in groups
    ]
    hands.append(("handL", "handR"))
    for i in range(step * END[name] + 1):
        f = i / step
        frame(s, f)
        M = np.array(s.objects["Valdris"].matrix_world)
        grip = max(
            grip,
            abs(np.array(r.matrix_world @ r.pose.bones["Hand.R"].matrix @ b.socket(r)) - M).max(),
        )
        v = world(V, M)
        ext = [min(ext[0], float(v[:, 2].min())), max(ext[1], float(v[:, 2].max()))]
        lo = v.min(0)
        hi = v.max(0)
        weapon = tree(v, T)
        cache = {}
        for ob, t in layers:
            box = world(np.array(ob.evaluated_get(graph).bound_box), np.array(ob.matrix_world))
            if np.any(box.max(0) < lo) or np.any(box.min(0) > hi):
                continue
            val = get(ob, graph)
            cache[ob] = val
            a = trimmed(val, t, lo, hi)
            if a is None or not weapon.overlap(a):
                continue
            for key, (p, tri) in G.items():
                x = world(p, M)
                if (x.max(0) < box.min(0)).any() or (x.min(0) > box.max(0)).any():
                    continue
                hits = tree(x, tri).overlap(a)
                if hits:
                    label = key + "/" + ob.name
                    # Fixed fingers of the 17-joint body. Count the handle separately.
                    if ob.name == "Kael | Oliva" and key not in (
                        "Blade",
                        "Centered crossguard",
                        "Wheel pommel",
                    ):
                        handle.setdefault(label, []).append(f)
                    else:
                        all_coll.setdefault(label, []).append(f)
        regions = {}
        for a, bp in hands:
            for n in (a, bp):
                if n in regions:
                    continue
                obj, ids, tri = groups[n]
                if obj not in cache:
                    cache[obj] = get(obj, graph)
                p = cache[obj][ids]
                regions[n] = (p.min(0), p.max(0), p, tri)
            l, h, x, t = regions[a]
            low, high, y, q = regions[bp]
            if (h < low).any() or (high < l).any():
                continue
            small = trimmed(y, np.array(q), l, h)
            if small and small.overlap(tree(x, np.array(t))):
                all_coll.setdefault(a + "/" + bp, []).append(f)
    fmt = lambda z: {n: [len(vals), min(vals), max(vals)] for n, vals in z.items()}
    out = dict(extent=ext, blade=fmt(all_coll), fixed_hand=fmt(handle), socket_error=grip)
    print(name, side, out, flush=True)
    return out


if "--contact" in sys.argv:
    s, r, e = read(b.STUDY)
    tag = sys.argv[-2]
    out = {side: inspect(tag, side) for side in ("B", "A")}
    (W / (tag + ".json")).write_text(json.dumps(dict(sha=SOURCE, tests=out)))


def movie_data():
    s, r, e = read(H / "studio.blend")
    names = [p.name for p in r.pose.bones] + [p.name for p in e.pose.bones] + ["Valdris"]
    print(names, len(names), flush=True)
    data = {"names": names}
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    for name in NAMES:
        for side in "AB":
            b.place(s, name, side)
            frames = []
            for i in range(END[name] * 2 + 1):
                frame(s, i * 0.5)
                enemy = np.array(e.matrix_world) @ mat(e) @ inv(e)
                if name in ("Dodge", "Jump"):
                    enemy[:, 2, 3] -= 30.0
                frames.append(
                    np.concatenate(
                        [
                            np.array(r.matrix_world) @ mat(r) @ inv(r),
                            enemy,
                            np.array(s.objects["Valdris"].matrix_world)[None],
                        ]
                    )
                )
            data[name + side] = np.stack(frames)
    np.savez(W / "pair.npz", **data)


if "--cache" in sys.argv:
    movie_data()


def roundtrip():
    s, r, e = read(H / "studio.blend")
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    out = {}
    for name in NAMES[:3]:
        b.place(s, name)
        source = H / ("A_Kael_" + name + ".glb")
        record = glb.audit(
            W / "A_Kael_Jump.glb", source, b.STEPS[name] * END[name] + 1, b.STEPS[name] * 60
        )
        added, y, action = b.load(s, source)
        for o in added:
            o.hide_viewport = o.type == "MESH"
        assert [p.name for p in y.pose.bones] == [p.name for p in r.pose.bones]
        assert abs(inv(y) - inv(r)).max() < 5.0e-6
        expected = []
        got = []
        for i in range(END[name] * 4 + 1):
            frame(s, i / 4)
            expected.append(mat(r))
            got.append(mat(y))
        expected = np.array(expected)
        got = np.array(got)
        root = got[:, 0]
        record["reopened_240hz"] = float(abs(got - expected).max())
        record["constant_root"] = float(abs(root - root[0]).max())
        print(name, record, flush=True)
        assert record["reopened_240hz"] < 1.0e-5 and record["constant_root"] < 1.0e-7
        out[name] = record
        for o in added:
            bpy.data.objects.remove(o, do_unlink=True)
    return out


if "--check" in sys.argv:
    roundtrip()


def handle():
    s, r, e = read(b.STUDY)
    b.place(s, "Light")
    V, T, G = model(s)
    h, t = G["Grip core"]
    skin = s.objects["Kael | Oliva"]
    ids, _, _, w = list(b.upper.skin(upper.coords(skin)))[1]
    groups = np.zeros(len(skin.data.vertices), dtype=int)
    groups[ids] = np.where(w[:, 0] > 0.4, 0, 1 + w[:, 1:].argmax(1) // 3)
    ob, index, faces = upper.split(s.objects)["handR"]
    graph = bpy.context.evaluated_depsgraph_get()
    obs = []
    for f in [0, 5, 12, 14, 20, 27]:
        frame(s, f)
        p = world(get(ob, graph)[index], np.linalg.inv(np.array(s.objects["Valdris"].matrix_world)))
        obs.append(p)
    p = obs[0]
    a = tree(h, t)
    pair = a.overlap(tree(p, np.array(faces)))
    print(
        "grip",
        len(pair),
        np.unique(groups[index[np.array(faces)[[k for _, k in pair]]]]),
        h.min(0),
        h.max(0),
        flush=True,
    )
    by = {}
    for i, n in enumerate(["palmo", *b.upper.LANDMARKS]):
        x = p[groups[index] == i]
        hi = x[(np.abs(x[:, 2] - 0.015) < 0.064)]
        dmin = np.linalg.norm(hi[:, :2], axis=1).min(initial=1.0)
        nearest = min(a.find_nearest(y)[-1] for y in x)
        by[n] = [1000 * float(nearest), 1000 * float(dmin)]
    print(by, flush=True)
    return dict(
        face_pairs=len(pair),
        hand_groups=np.unique(groups[index[np.array(faces)[[k for _, k in pair]]]]).tolist(),
        finger_axis_mm=by,
    )


def blade_series():
    s, r, e = read(H / "studio.blend")
    b.place(s, "Light")
    c = s.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()
    v = get(c, graph) + [0, 1.4, 0]
    t = polys(c)
    V, T, G = model(s)
    blade, tri = G["Blade"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    Ms = {}
    for f in np.unique(np.r_[np.arange(600, 1261) / 60, np.arange(13400, 13801) / 1000]):
        frame(s, f)
        Ms[f] = np.array(s.objects["Valdris"].matrix_world)
    return Ms, v, t, blade, tri


def lane(M, d, angle):
    theta = np.radians(angle)
    c = np.cos(theta)
    s = np.sin(theta)
    a = np.array([[c, s, 0, 0], [-s, c, 0, d], [0, 0, 1, 0], [0, 0, 0, 1]])
    return a @ M


def cut(Ms, v, t, blade, tri, d, angle, trend=0.0):
    shell = tree(v, t)
    low = v.min(0)
    high = v.max(0)
    overlaps = []
    dist = [1000.0, 0.0]
    trace = []
    for f, M in Ms.items():
        delta = max(0, (14.0 - f) * 0.03) if trend else 0
        A = lane(M, d + delta, angle)
        trace.append((f, near_segment(A, np.array([0, 0, 0.55]))))
        p = world(blade, A)
        if (p.min(0) > high + 0.01).any() or (p.max(0) < low - 0.01).any():
            continue
        tool = tree(p, tri)
        hits = tool.overlap(shell)
        if hits:
            overlaps.append(f)
        low_pts = p[p[:, 2] < high[2] + 0.01]
        for x in low_pts:
            w = shell.find_nearest(x, min(0.010, dist[0]))[-1]
            if w is not None:
                dist = min(dist, [w, f])
        lower = p.min(0)
        upper = p.max(0)
        side = v[((v >= lower - 0.010) & (v <= upper + 0.010)).all(1)]
        for x in side:
            w = tool.find_nearest(x, min(0.010, dist[0]))[-1]
            if w is not None:
                dist = min(dist, [w, f])
    out = dict(
        distance=d,
        yaw=angle,
        moving=bool(trend),
        intersections=len(overlaps),
        window=[overlaps[0], overlaps[-1]] if overlaps else [],
        gap=[1000 * dist[0], dist[1]] if dist[0] < 10 else None,
        sphere_first=next((x for x, y in trace if x >= 12 and y < 0.50), None),
    )
    print(out, flush=True)
    return out


def cuts():
    params = blade_series()
    tests = [
        (1.4, 0),
        (1.4, 0, 1),
        (1.3, -4),
        (1.5, 4),
        (1.25, 4),
        (1.4, 5),
        (1.4, -5),
        (2.3, 0),
        (1.4, 50),
    ]
    out = [cut(*params, *test) for test in tests]
    return dict(sha=SOURCE, samples=len(params[0]), tests=out)


if "--cuts" in sys.argv:
    (W / "cuts.json").write_text(json.dumps(cuts()))


def gait():
    s, r, e = read(b.STUDY)
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != sole
    graph = bpy.context.evaluated_depsgraph_get()
    xyz = upper.coords(sole)
    ids = np.array([np.where((a * xyz[:, 0] > 0) & (abs(xyz[:, 2]) < 1e-5))[0] for a in (1, -1)])
    assert ids.shape == (2, 97)
    names = list(r.pose.bones.keys())
    data = {}
    for name in NAMES:
        times = np.arange(8 * END[name] + 1) / 8
        b.place(s, name)
        poses = []
        soles = []
        tip = []
        for f in times:
            frame(s, f)
            poses.append(mat(r))
            soles.append(get(sole, graph)[ids])
            M = np.array(s.objects["Valdris"].matrix_world)
            tip.append(M[:3, 3] + 0.91 * M[:3, 2])
        soles = np.array(soles)
        poses = np.array(poses)
        arm = poses[:, :, :3, 3][:, [names.index("Hand.L"), names.index("Hand.R")]]
        peak = np.linalg.norm(np.diff(arm, axis=0), axis=-1).max() * 1000
        record = dict(
            step_480hz_wrist_mm=peak,
            step_480hz_tip_mm=np.linalg.norm(np.diff(tip, axis=0), axis=-1).max() * 1000,
            floor_min_mm=soles[:, :, :, 2].min() * 1000,
            return_delta=abs(poses[0] - poses[-1]).max(),
            plants=[],
        )
        if name in ("Dodge", "Jump"):
            b.place(s, name, "A")
            orig = []
            for f in times:
                frame(s, f)
                orig.append(mat(r))
            keep = [
                i
                for i, n in enumerate(names)
                if not n.endswith(".R") or n.split(".")[0] not in ("Arm", "Forearm", "Hand")
            ]
            record["unchanged_bones"] = len(keep)
            record["protected_pose_error"] = abs(np.array(orig)[:, keep] - poses[:, keep]).max()
        for j, side in enumerate("LR"):
            spans = [(0, END[name])]
            if name == "Hit" and side == "L":
                spans = [(0, 8.5), (21.75, 37.5), (51.5, 68)]
            if name == "Dodge":
                spans = [
                    (a - 102, min(c - 102, 60))
                    for a, c in b.m.CONTACTS[side]
                    if a >= b.m.LAND and a <= 162
                ]
            if name == "Jump":
                spans = [(76, 96)]
            for a, c in spans:
                pts = soles[(times >= a) & (times <= c), j]
                flat = pts[np.ptp(pts[:, :, 2], axis=1).argmin()]
                i = pts[:, :, 2].argmin(1)
                low = pts[np.arange(len(pts)), i]
                slip = np.linalg.norm(low[:, :2] - flat[i, :2], axis=1).max()
                record["plants"].append([side, a, c, 1000 * slip, 1000 * low[:, 2].max()])
        print(name, record, flush=True)
        data[name] = record
    return dict(sha=SOURCE, hz=480, tests=data)


if "--gait" in sys.argv:
    (W / "gait.json").write_text(json.dumps(gait()))


def strike():
    s, r, e = read(b.STUDY)
    b.place(s, "Hit")
    foe = s.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()
    parts = [(o, polys(o)) for o in s.objects if o.type == "MESH" and o.find_armature() == r]
    hits = []
    closest = [1.0e4, 0.0, ""]
    separation = []
    # Pair against deformed geometry, not the sphere. Retain all body sections in the bounding box.
    for i in range(0, 137):
        f = i * 0.5
        frame(s, f)
        enemy = get(foe, graph)
        shell = tree(enemy, polys(foe))
        low, high = enemy.min(0), enemy.max(0)
        nearest = 100.0
        for obj, T in parts:
            box = world(np.array(obj.evaluated_get(graph).bound_box), np.array(obj.matrix_world))
            nearest = min(nearest, box[:, 1].min() - high[1])
            if i > 0:
                continue
            rad = min(0.95, closest[0] + 0.001)
            if np.any(box.max(0) < low - rad) or np.any(box.min(0) > high + rad):
                continue
            mob = get(obj, graph)
            solid = trimmed(mob, T, low - rad, high + rad)
            if solid is None:
                continue
            if shell.overlap(solid):
                hits.append([f, obj.name])
            for cloud, target, lo, hi in [
                (mob, shell, low, high),
                (enemy, solid, mob.min(0), mob.max(0)),
            ]:
                rad = min(0.95, closest[0] + 0.001)
                relevant = cloud[((cloud >= lo - rad) & (cloud <= hi + rad)).all(1)]
                for v in relevant:
                    gap = target.find_nearest(v, rad)[-1]
                    if gap is not None:
                        closest = min(closest, [gap, f, obj.name])
        separation.append(float(nearest))
    assert min(separation) > 0 and 0 < closest[0] < 0.95
    return dict(
        sha=SOURCE,
        cross_at_F0=hits,
        min_bbox_separation_y_m=min(separation),
        vertex_face_at_F0_m=closest,
    )


if "--strike" in sys.argv:
    (W / "strike.json").write_text(json.dumps(strike()))


def alternative():
    from mathutils import Vector

    s, r, e = read(b.STUDY)
    G = model(s)[2]
    sv = upper.coords(s.objects["Kael | Oliva"])
    ids, _, _, w = list(b.upper.skin(sv))[1]
    labels = np.zeros(len(sv), int)
    labels[ids] = np.where(w[:, 0] > 0.4, 0, 1 + w[:, 1:].argmax(1) // 3)
    ob, index, faces = upper.split(s.objects)["handR"]
    M = (b.R("Z", 15.038) @ b.R("X", 97.4433) @ b.R("Z", 87.426)).to_4x4()
    M.translation = Vector((-332.4755, -93.5197, 795.7459)) / 1000
    p = world(sv[index], np.linalg.inv(np.array(M)))
    hand = tree(p, np.array(faces))
    hits = {name: len(hand.overlap(tree(v, t))) for name, (v, t) in G.items()}
    gh = tree(*G["Grip core"])
    by = {
        n: 1000 * min(gh.find_nearest(y)[-1] for y in p[labels[index] == i])
        for i, n in enumerate(["palmo", *b.upper.LANDMARKS])
    }
    return dict(study_only=True, bind=np.array(M).tolist(), pairs=hits, grip_gap_mm=by)


HARNESS = r"""
#include "SceneRules.h"
#include <iostream>
#include <cassert>
using namespace FirstDescentScene;
int main() {
    using D=Motion::Decision;
    int hz, k, mode;
    while (std::cin>>hz>>k>>mode) {
        Motion m;
        m.Begin(Pose::Light,0.);
        int strike=0, miss=0, step=-1;
        for(int i=0;i<=hz/2;++i) {
            double t=double(i)/hz;
            int eligible;
            std::cin>>eligible;
            if (i==hz/6) {
                if(mode==1) m.Begin(Pose::Dodge,t);
                // Stop() on guard, explicitly modeled from the component.
                if(mode==2) { m.Pending=false; m.Current=Pose::Locomotion; }
            }
            D decision=m.Resolve(t,eligible && mode!=3);
            if(decision==D::Strike) {strike++;step=i;}
            if(decision==D::Miss) miss++;
        }
        assert(!m.Pending && strike+miss==(mode==1||mode==2?0:1));
        assert(strike==(k<7 && mode==0));
        std::cout<<hz<<" "<<k<<" "<<mode<<" "<<strike<<" "<<miss<<" "<<step<<"\n";
    }
    Motion a;
    a.Begin(Pose::Light,0.);
    assert(a.Resolve(.19999,true)==D::Wait && a.Resolve(.32,true)==D::Strike);
    assert(a.Resolve(.32,true)==D::Wait && a.Sample(.45,false,false,false)<0);
    a.Begin(Pose::Light,0.);
    assert(a.Resolve(.321,true)==D::Miss && !a.Pending);
    a.Begin(Pose::Hit,0.);
    assert(a.Sample(.1,false,false,false)==.1 && a.Sample(.1,false,true,false)<0);
    assert(a.Sample(.1,false,false,true)<0 && a.Sample(HitEnd,false,false,false)<0);
    a.Begin(Pose::Dodge,0.);
    assert(a.Sample(.1,false,true,false)==.1 && a.Sample(.19,true,true,false)<0);
    a.Begin(Pose::Jump,0.);
    assert(a.Sample(0.,false,true,false)==JumpOff && a.Sample(.61,true,true,false)==JumpDown);
    assert(a.Sample(.69,true,true,false)>0 && a.Sample(.70,true,true,false)<0);
}
"""


def rules(tests):
    import subprocess

    assert glb.digest(W / "SceneRules.h") == b.RULES
    exe = W / "motion"
    subprocess.run(
        ["c++", "-std=c++17", "-Wall", "-Werror", "-I", str(W), "-x", "c++", "-", "-o", str(exe)],
        input=HARNESS,
        text=True,
        check=True,
    )
    s, r, e = read(H / "studio.blend")
    b.place(s, "Light")
    lines = []
    for hz in [30, 60, 120]:
        for k, test in enumerate(tests):
            mask = []
            for i in range(hz // 2 + 1):
                f = i * 60 / hz
                frame(s, f)
                d = test["distance"] + (max(0, (14.0 - f) * 0.03) if test["moving"] else 0)
                angle = test["yaw"]
                A = lane(np.array(s.objects["Valdris"].matrix_world), d, angle)
                contact = near_segment(A, np.array([0, 0, 0.55])) <= 0.50
                mask.append(int(contact and d <= 2.6 and np.cos(np.radians(angle)) >= 0.25))
            for mode in [0, 1, 2, 3] if k == 0 else [0]:
                lines.append(" ".join(map(str, [hz, k, mode, *mask])))
    res = subprocess.run(
        [str(exe)], input="\n".join(lines) + "\n", text=True, capture_output=True, check=True
    )
    records = [list(map(int, line.split())) for line in res.stdout.splitlines()]
    assert len(records) == len(lines) == 36
    return dict(
        fields="Hz, index in cuts, mode 0 normal 1 Q 2 guard 3 occluded, strike count, miss count, strike tick (-1 absent)",
        cases=records,
    )


def compare_rates():
    s, r, e = read(H / "studio.blend")
    V, T, G = model(s)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"

    def sample(ts):
        points = []
        for t in ts:
            frame(s, t)
            M = np.array(s.objects["Valdris"].matrix_world)
            points.append(
                [
                    np.array(r.matrix_world @ r.pose.bones[n].head)
                    for n in ("Foot.L", "Foot.R", "Hand.R")
                ]
                + [M[:3, 3] + 0.91 * M[:3, 2]]
            )
        return np.stack(points)

    out = {}
    for name in NAMES[:3]:
        b.place(s, name)
        src = r.animation_data.action
        ts = np.arange(4 * END[name] + 1) / 4
        orig = sample(ts)
        tests = {}
        for rate in (30, 60, 120):
            a = src.copy()
            for fc in a.fcurves:
                pts = fc.keyframe_points
                for i in reversed(range(1, len(pts) - 1)):
                    if i % (b.STEPS[name] * 60 // rate):
                        pts.remove(pts[i], fast=True)
                fc.update()
            r.animation_data.action = a
            sim = sample(ts)
            tests[str(rate)] = list(np.linalg.norm(sim - orig, axis=2).max(0) * 1000)
            r.animation_data.action = src
            bpy.data.actions.remove(a)
        out[name] = tests
    result = {}
    for side in "AB":
        b.place(s, "Jump", side)
        frame(s, 36.56)
        M = np.array(s.objects["Valdris"].matrix_world)
        z = 100 * (world(V, M)[:, 2].max() - float(r.matrix_world.translation.z))
        result[side] = dict(relative_cm=z, at_center_203_273_cm=z + 203.273 - 96)
    print("F36.56", result, "decimation", out, flush=True)
    assert result["A"]["at_center_203_273_cm"] > 330 and result["B"]["at_center_203_273_cm"] < 300
    return dict(
        reference_244_7992656864=result,
        fields="peak mm Foot.L, Foot.R, Hand.R, sword tip at 240 Hz",
        drop_keys_only=out,
    )


def assemble():
    def read_cache(key):
        d = json.loads((W / (key + ".json")).read_text())
        assert d.pop("sha") == SOURCE, key
        return d

    clips = roundtrip()
    grip = handle()
    alt = alternative()
    assert grip["face_pairs"] > 0 and not any(alt["pairs"].values())
    tests = read_cache("cuts")
    assert all(t["intersections"] == 0 for t in tests["tests"])
    assert 0 < tests["tests"][0]["gap"][0] < 0.75 and 0 < tests["tests"][1]["gap"][0] < 1.5
    assert all(t["sphere_first"] is None for t in tests["tests"][-2:])
    geometries = {key: read_cache(key)["tests"] for key in NAMES}
    for key, pair in geometries.items():
        assert not pair["B"]["blade"] and pair["B"]["extent"][0] > 0
        assert pair["B"]["socket_error"] < 2e-6
        assert list(pair["B"]["fixed_hand"]) == ["Grip core/Kael | Oliva"]
    assert geometries["Jump"]["A"]["extent"][1] > 3 > geometries["Jump"]["B"]["extent"][1]
    assert sum(x[0] for x in geometries["Dodge"]["A"]["blade"].values()) == 23
    gait_info = read_cache("gait")
    for key, report in gait_info["tests"].items():
        assert max(x[3] for x in report["plants"]) < 0.2
        assert report["floor_min_mm"] > (-0.55 if key == "Jump" else -0.4)
        assert report["step_480hz_wrist_mm"] < dict(Dodge=13, Hit=6, Light=20, Jump=27)[key]
        if key in ["Dodge", "Jump"]:
            assert report["protected_pose_error"] == 0
    assert gait_info["tests"]["Light"]["return_delta"] < 1.0e-6
    info = dict(
        source_sha256=SOURCE,
        blender=bpy.app.version_string,
        clips=clips,
        contact_120Hz=geometries,
        decimation_test=compare_rates(),
        grip=grip,
        alternative=alt,
        strike=read_cache("strike"),
        cuts=tests,
        rules=rules(tests["tests"]),
        gait=gait_info,
        excluded=[
            "UE",
            "R03Fit",
            "compressed curves",
            "dynamic trace, health or stamina",
            "alternate grip in motion",
        ],
    )
    (H / "proof/checks.json").write_text(json.dumps(info, indent=2, allow_nan=False) + "\n")
    print("OK", SOURCE, flush=True)


if "--assemble" in sys.argv:
    assemble()
