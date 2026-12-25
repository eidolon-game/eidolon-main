"""Reopen the delivered actions before measuring any stance or overlap."""

import sys, json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, m
import verify as ref

SOURCE = b.sha(H / "studio.blend")


def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False)
    s = bpy.context.scene
    return s, s.objects[m.RIG], s.objects["Kael"]


def polys(o):
    return np.array([p.vertices[:] for p in o.data.polygons])


def kin(r, k):
    ir = np.linalg.inv(np.array([r.data.bones[n].matrix_local for n in m.NAMES]))
    ik = np.linalg.inv(np.array([p.bone.matrix_local for p in k.pose.bones]))

    def pose():
        return np.concatenate(
            [
                np.array(r.matrix_world) @ ref.matrices(r) @ ir,
                np.array(k.matrix_world) @ np.array([p.matrix for p in k.pose.bones]) @ ik,
            ]
        )

    return pose


def init():
    ob, v, tri, mat, w, labels, low = m.read(W)
    g = ref.groups(v, tri, mat, labels, ob)
    rest = np.concatenate([b.points(o) + np.array(o.location) for o in ob.values()])
    faces = []
    length = 0
    for j, obj in enumerate(ob.values()):
        faces.append(length + polys(obj))
        length += len(obj.data.vertices)
        if j:
            rigid = np.zeros((len(obj.data.vertices), 17))
            rigid[:, j + 1] = 1.0
            w = np.vstack([w, rigid])
    sole = [np.flatnonzero((labels == j) & (v[:, 2] < low[j] + 0.005)) for j in range(4)]
    assert all(np.all(w[ids, 7 + 3 * j] > 0.99999) for j, ids in enumerate(sole))
    return g, rest, np.vstack(faces), w, sole, tri[labels[tri[:, 0]] >= 0]


def film():
    g, rest, faces, w, sole, active = init()
    idx = np.argsort(w, axis=1)[:, -4:]
    cache = {"groups": idx, "weights": np.take_along_axis(w, idx, axis=1)}
    s, r, k = read(H / "studio.blend")
    pose = kin(r, k)
    cache["names"] = m.NAMES + [p.name for p in k.pose.bones]
    assert len(cache["names"]) == 34
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    for label, key in [(b.A, "A"), (b.B, "B")]:
        b.activate(s, label)
        frames = []
        for i in range(377):
            ref.setf(i + m.STOP % 1)
            frames.append(pose())
        cache[key] = np.array(frames)
    np.savez(W / "pair.npz", **cache)


def tree(x, t):
    return BVHTree.FromPolygons(x.tolist(), t.tolist(), all_triangles=True)


def crop(p, faces, low, high):
    # Discard only faces with all three corners outside the same half-space.
    t = faces
    for j in (1, 0, 2):
        hit = p[:, j][t]
        keep = ~(((hit < low[j]).all(1)) | ((hit > high[j]).all(1)))
        t = t[keep]
        if not len(t):
            return None
    ids, part = np.unique(t.ravel(), return_inverse=True)
    return p[ids], part.reshape(-1, 3)


def near(a, x):
    return (
        min(d for v in x if (d := a.find_nearest(v, 0.002)[3]) is not None)
        if len(x) and any(a.find_nearest(v, 0.002)[3] is not None for v in x)
        else 999.0
    )


def paired(label):
    g, rest, faces, w, sole, active = init()
    s, r, k = read(W / "Perforatore_Kael.blend")
    c = b.Lane(label)
    b.activate(s, label)
    obs = [s.objects["SM_MineBorer_" + n] for n in m.PIV]
    layers = {o: polys(o) for o in s.objects if o.type == "MESH" and o.find_armature() == k}
    graph = bpy.context.evaluated_depsgraph_get()

    def get(o):
        return b.apply(b.points(o.evaluated_get(graph)), np.array(o.matrix_world))

    tests = np.unique(
        np.round(
            np.r_[
                np.arange(0, 281 if c.hold else c.end + 3),
                np.arange(-20, 151) / 10 + c.h,
                np.arange(-8, 9) / 100 + c.h,
            ],
            6,
        )
    )
    coll = []
    access = []
    closest = 999.0
    gap = None
    wall = 999.0
    capsule = 99999.0
    final = None
    for f in tests:
        ref.setf(f)
        v = np.vstack([get(o) for o in obs])
        if label == b.WALL:
            wall = min(wall, (v[:, 1].min() + c.total + 2.38) * 1000)
        if c.side:
            delta = np.array(k.matrix_world)[:3, 3] - np.array(r.matrix_world)[:3, 3]
            capsule = min(
                capsule,
                1000 * (np.linalg.norm(np.maximum(0, abs(delta[:2]) - [2.05, 2.38])) - 0.42),
            )
        margin = 0.004 if abs(f - c.h) < 0.00001 else 0
        lo = v.min(0)
        hi = v.max(0)
        axis = 999.0
        for o, tri in layers.items():
            box = b.apply(np.array(o.evaluated_get(graph).bound_box), np.array(o.matrix_world))
            clear = max(np.max(box.min(0) - hi), np.max(lo - box.max(0)))
            axis = min(axis, clear)
            if clear > margin:
                continue
            p = get(o)
            u = crop(v, faces, p.min(0) - margin, p.max(0) + margin)
            d = crop(p, tri, lo - margin, hi + margin)
            if not u or not d:
                continue
            left, right = tree(*u), tree(*d)
            if left.overlap(right):
                coll.append([f, o.name])
            if margin:
                dist = 1000 * min(near(right, u[0]), near(left, d[0]))
                if dist < 2:
                    access.append((dist, o.name))
        closest = min(closest, axis)
        if f == tests[-1]:
            final = axis
    if access:
        gap = min(access)
    out = dict(
        frames=len(tests),
        crossings=len(coll),
        first=coll[:4],
        last=coll[-3:],
        contact_mm=gap,
        final_clearance_mm=1000 * final,
        axis_clearance_mm=1000 * closest if c.side else None,
        capsule_clearance_mm=capsule if c.side else None,
        wall_margin_mm=wall if label == b.WALL else None,
    )
    print(label, out, flush=True)
    return out


if "--cache" in sys.argv:
    film()
if "--paired" in sys.argv:
    label = sys.argv[-2]
    data = paired(label)
    (W / (SOURCE + label + ".touch")).write_text(json.dumps({"sha": SOURCE, "touch": data}))


def analyze(label):
    g, rest, faces, w, sole, active = init()
    s, r, k = read(H / "studio.blend")
    b.activate(s, label)
    c = b.Lane(label)
    pose = kin(r, k)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    steps = m.STEPS if c.hold else c.steps
    end = c.end + 2
    times = np.unique(
        np.r_[
            np.arange(int(end * 12) + 1) / 12,
            c.h,
            c.ready,
            c.end,
            *[np.array(t)[:, :2].ravel() for t in steps],
        ]
    )
    samples = []
    for f in times:
        ref.setf(f)
        samples.append(pose())
    samples = np.stack(samples)
    base = samples[0]
    assert np.abs(samples[:, 0, :3, :3] - np.eye(3)).max() < 1.0e-5
    support = []
    for j, seq in enumerate(steps):
        ids = sole[j]
        p = samples[:, 7 + 3 * j]
        track = rest[ids] @ p[:, :3, :3].transpose(0, 2, 1) + p[:, None, :3, 3]
        for x, y in zip([0] + [t[1] for t in seq], [t[0] for t in seq] + [end]):
            if y <= x:
                continue
            u = track[(times >= x) & (times <= y)]
            support.append(
                [
                    m.LEGS[j],
                    x,
                    y,
                    1000 * ref.norm(u - u[0]).max(),
                    1000 * abs(u[:, :, 2].min(1)).max(),
                ]
            )
    landed = samples[np.searchsorted(times, c.end)]
    root_error = max(
        abs(p[0, :3, 3] - np.array(c.track(f)[0])).max() for f, p in zip(times, samples)
    )
    ar = ref.norm(ref.area(rest, active))
    floor = 999
    seen = {}
    known = json.loads((H.parent / "proof/checks.json").read_text())["B"]["contact_frames"]
    prev = None
    flips = 0
    peak = 0
    stretch = [999, 0]
    chunks = [(j, np.flatnonzero(col > 0)) for j, col in enumerate(w.T)]
    for f, p in zip(times, samples):
        if f % 1 and f not in [c.h, c.ready, c.end]:
            continue
        x = np.zeros_like(rest)
        for j, ids in chunks:
            x[ids] += b.apply(rest[ids], p[j]) * w[ids, j, None]
        floor = min(floor, x[:, 2].min())
        hits = ref.contacts(g, x)
        for n in hits:
            seen[n] = seen.get(n, 0) + 1
        a = ref.area(x, active)
        if prev is not None:
            flips += int(((a * prev).sum(1) <= 0).sum())
        prev = a
        ratio = ref.norm(a) / ar
        stretch = [min(stretch[0], ratio.min()), max(stretch[1], ratio.max())]
    h = samples[:, 1]
    core = m.BODY @ h[:, :3, :3].transpose(0, 2, 1) + h[:, :3, 3]
    peak = 1000 * ref.norm(np.diff(core, axis=0)).max()
    change = ref.norm(np.diff(samples[:, :17, :3, 3], axis=0))
    worst = np.unravel_index(change.argmax(), change.shape)
    out = dict(
        impact=c.h,
        ready=c.ready,
        home=c.end,
        yaw=c.yaw,
        distance_cm=c.total * 100,
        root_mm=1000 * root_error,
        stance_mm=max(a[3] for a in support),
        height_mm=max(a[4] for a in support),
        stance=support,
        floor_mm=1000 * floor,
        flips=flips,
        area=stretch,
        peak_body_step_mm=peak,
        max_skin_step=[1000 * change.max(), times[worst[0]], m.NAMES[worst[1]]],
        contacts=seen,
        extra_pairs=sorted(set(seen) - set(known)),
        lost_pairs=sorted(set(known) - set(seen)),
        final_error=float(abs(landed[:17] - base[:17]).max()),
        R02_world_change=float(abs(landed[17:] - base[17:]).max()),
    )
    print(label, {k: v for k, v in out.items() if k not in ("contacts", "stance")}, flush=True)
    return out


if "--legs" in sys.argv:
    label = sys.argv[-2]
    data = analyze(label)
    (W / (SOURCE + label + ".stride")).write_text(json.dumps({"sha": SOURCE, "legs": data}))


def branches():
    import subprocess

    header = H.parents[2] / "Source/Eidolon/Dungeons/EidolonMineBorerRules.h"
    assert b.sha(header) == "479a540807a0067eac9fb9ba58d84521d028bb2103b8acfd57350770c62a5f52"
    code = r"""
#include "EidolonMineBorerRules.h"
#include <iostream>
using namespace EidolonMineBorer;
int main() {
for (int hz:{30,60,120}) for(int drop:{0,1,2}) {
    const double limit=770.-drop*23*770./1.05/60;
    const float dt=1.f/hz;
    Attack attack;
    if (attack.Begin(false,690,-56,0)||attack.Begin(true,690,226,0)) return 1;
    if (!attack.Begin(true,drop?limit+280:690,0,0)) return 2;
    double distance=0;
    std::cout<<hz<<" "<<drop;
    int tick=0;
    while(attack.Current!=Phase::Ready&&tick<10*hz) {
        ++tick;
        auto prev=attack.Current;
        if(prev==Phase::Approach) distance+=ApproachSpeedCm*std::min<double>(dt,attack.Remaining);
        if(prev==Phase::Charge) {
            double left=limit-distance;
            double step=std::min(left,attack.ChargeDistance(dt));
            distance+=step;
            if(step>=left)attack.Stop();
        }
        if(prev==attack.Current)attack.Advance(dt);
        if(prev!=attack.Current) {
            std::cout<<" "<<tick;
            if(attack.Current==Phase::Impact) {
                if(!attack.DebrisCanHit(238,-225,150)||!attack.DebrisCanHit(573,225,-150)||
                    attack.DebrisCanHit(237,0,0)||attack.DebrisCanHit(574,0,0)||
                    attack.DebrisCanHit(280,226,0)||attack.DebrisCanHit(280,0,151))return 3;
            }else if(attack.DebrisCanHit(280,0,0))return 4;
            if(attack.DamageMultiplier(-.40)!=.8||
               attack.DamageMultiplier(-.41)!=(attack.Current==Phase::Recovery?1.65:.8))return 5;
        }
    }
    if(std::abs(distance-limit)>.001||attack.Current!=Phase::Ready)return 6;
    std::cout<<"\n";
}}
"""
    subprocess.run(
        ["c++", "-std=c++17", "-I", str(header.parent), "-x", "c++", "-", "-o", "test_stop"],
        cwd=W,
        input=code,
        text=True,
        check=True,
    )
    keys = "hz strides_removed windup charge stop recovery ready".split()
    rows = [
        dict(zip(keys, map(int, row.split()), strict=True))
        for row in subprocess.check_output([W / "test_stop"], text=True).splitlines()
    ]
    assert len(rows) == 9
    return rows


def assemble():
    out = {
        "source_sha256": SOURCE,
        "base_sha256": b.BASE,
        "blender": bpy.app.version_string,
        "timing": branches(),
        "contact_hz": [60, 600, 6000],
        "stance_hz": 720,
        "poses": {},
    }
    for label in [b.A, *b.CASES]:
        values = {}
        for ext, mode in [("touch", "touch"), ("stride", "legs")]:
            record = json.loads((W / (SOURCE + label + "." + ext)).read_text())
            assert record["sha"] == SOURCE
            values[mode] = record[mode]
        out["poses"][label] = values
        d = values["legs"]
        v = values["touch"]
        print(
            label,
            v["crossings"],
            d["stance_mm"],
            d["height_mm"],
            d["peak_body_step_mm"],
            d["area"],
            d["extra_pairs"],
            d["final_error"],
            flush=True,
        )
        if label == b.A:
            assert v["crossings"] > 0 and d["stance_mm"] > 1000
            continue
        assert not v["crossings"] and v["final_clearance_mm"] > 1000
        if label in [b.Q, b.WALL]:
            assert v["axis_clearance_mm"] > 300 and v["capsule_clearance_mm"] > 400
            if label == b.WALL:
                assert 0.1 < v["wall_margin_mm"] < 0.5
        else:
            assert 0.1 < v["contact_mm"][0] < 0.5 and v["contact_mm"][1].endswith("Panno")
        assert (
            d["stance_mm"] < 0.5
            and d["height_mm"] < 0.5
            and d["root_mm"] < 0.5
            and d["floor_mm"] > -0.5
        )
        assert not d["flips"] and not d["extra_pairs"] and not d["lost_pairs"]
        assert d["final_error"] < 5e-6 and d["peak_body_step_mm"] < 15.0
        assert d["area"][0] > 0.30 and d["area"][1] < 2.25
    out["player"] = json.loads((W / "player.json").read_text())
    assert out["player"]["sha"] == SOURCE
    for key in b.CASES:
        v = out["player"][key]
        assert (
            v["drift_mm"] < (0.55 if key in (b.Q, b.WALL) else 0.25)
            and v["height_mm"] > -0.5
            and v["wrist_step_mm"] < 10
        )
    (H / "proof/checks.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")


if "--assemble" in sys.argv:
    assemble()


def player():
    s, r, k = read(W / "Perforatore_Kael.blend")
    sole = s.objects["Kael | Guardolo"]
    ids = np.flatnonzero(abs(b.points(sole)[:, 2]) < 1e-5)
    assert len(ids) == 194
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != sole
    graph = bpy.context.evaluated_depsgraph_get()
    out = {"sha": SOURCE}
    for label in b.CASES:
        b.activate(s, label)
        c = b.Lane(label)
        shoes = []
        wrists = []
        for i in range(-400, 821):
            f = (84 if c.side else c.h) + i / 10
            ref.setf(f)
            shoes.append(
                b.apply(b.points(sole.evaluated_get(graph))[ids], np.array(sole.matrix_world))
            )
            wrists.append([np.array(k.pose.bones["Hand." + side].head) for side in "LR"])
        shoes = np.stack(shoes)
        steps = []
        for foot in shoes.transpose(1, 0, 2):
            on = np.flatnonzero(foot[:, 2] < 0.002)
            for win in np.split(on, np.flatnonzero(np.diff(on) > 1) + 1):
                if len(win):
                    steps.append(1000 * ref.norm(foot[win, :2] - foot[win[0], :2]).max())
        out[label] = dict(
            drift_mm=max(steps),
            height_mm=1000 * shoes[:, :, 2].min(),
            wrist_step_mm=1000 * ref.norm(np.diff(wrists, axis=0)).max(),
        )
        print(label, out[label], flush=True)
    (W / "player.json").write_text(json.dumps(out))


if "--player" in sys.argv:
    player()
