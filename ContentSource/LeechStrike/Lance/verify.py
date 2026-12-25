"""Measure the signal separately from the animated surface of the proposed lance."""

from pathlib import Path
import json
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, ref

SOURCE = b.sha(H / "studio.blend")


def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["MortarLeech_Rig"], s.objects["Kael"], s.objects["MortarLeech"]


def tree(x, t):
    return BVHTree.FromPolygons(x.tolist(), t.tolist(), all_triangles=True)


def matrix(r):
    return np.array([p.matrix for p in r.pose.bones])


def inv(r):
    return np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))


def tris(o):
    o.data.calc_loop_triangles()
    return np.array([p.vertices[:] for p in o.data.loop_triangles])


s, r, k, o = read(W / "Lancia_Kael.blend")
names = [p.name for p in r.pose.bones] + [p.name for p in k.pose.bones]
assert len(names) == 29
parts, _, faces, _ = ref.extract(ref.load(W / "Leech.glb"))
tip = s["Filament_vertex"]
assert tip in range(parts["Filament point"].start, parts["Filament point"].stop)
pads = [p for n, p in parts.items() if n.startswith("Adhesion")]
assert len(pads) == 8
layers = {obj: tris(obj) for obj in s.objects if obj.type == "MESH" and obj.find_armature() == k}
g = bpy.context.evaluated_depsgraph_get()


def get(obj):
    return ref.xyz(obj.evaluated_get(g))


def film():
    ir, ik = inv(r), inv(k)
    buf = dict(names=names)
    components = [s.objects[n] for n in b.ELEMENTS]
    for j, obj in enumerate(components):
        buf["v" + str(j)] = np.array([v.co[:] for v in obj.data.vertices])
        buf["t" + str(j)] = tris(obj)
        buf["c" + str(j)] = list(obj.data.materials[0].diffuse_color)[:3]
    b.activate(s, b.B)
    for ob in [*layers, o]:
        ob.hide_viewport = True
    mats = []
    pose = []
    for f in range(135):
        s.frame_set(f)
        pose.append(np.concatenate([matrix(r), matrix(k)]))
        mats.append(
            np.concatenate(
                [
                    np.array(r.matrix_world) @ matrix(r) @ ir,
                    np.array(k.matrix_world) @ matrix(k) @ ik,
                    [np.array(p.matrix_world) for p in components],
                ]
            )
        )
    buf["poses"] = np.array(pose)
    buf["world"] = np.array(mats)
    np.savez(W / "pair.npz", **buf)
    for ob in [*layers, o]:
        ob.hide_viewport = False


def clipped(v, t, lo, hi):
    if (v.min(0) > hi).any() or (v.max(0) < lo).any():
        return None
    ids = t[(v[:, 1][t].max(1) >= lo[1]) & (v[:, 1][t].min(1) <= hi[1])]
    q = v[ids]
    ids = ids[((q.min(1) <= hi) & (q.max(1) >= lo)).all(1)]
    if not len(ids):
        return None
    idx, remap = np.unique(ids.ravel(), return_inverse=True)
    return tree(v[idx], remap.reshape(-1, 3))


def check(label):
    b.activate(s, label)
    volume, left, right, shaft, wall = [s.objects[n] for n in b.ELEMENTS]
    meshes = {obj: tris(obj) for obj in [volume, left, right, shaft, wall]}
    origin = None
    drift = 0.0
    closest = []
    hits = []
    source_err = 0.0
    axis = 0.0
    before = []
    guide = []
    back = []
    screen = []
    speed = []
    fset = sorted(
        set(
            list(range(135))
            + [i / 10 for i in range(460, 620)]
            + [i / 100 for i in range(5090, 5111)]
        )
    )
    for f in fset:
        b.at(s, f)
        v = get(o)
        if origin is None:
            origin = v
        drift = max(drift, max(float(abs(v[p] - origin[p]).max()) for p in pads))
        assert np.isfinite(v).all()
        shapes = {obj: get(obj) for obj in meshes}
        cue = shapes[volume]
        displayed = f < 61.8
        length = 2.4 if label == b.WALL and f >= 51 else 4.8
        thickness = 0.12 if f >= 51 else 0.03
        size = np.array([0.6, length, thickness]) if displayed else np.zeros(3)
        axis = max(axis, float(abs(np.ptp(cue, axis=0) - size).max()))
        assert abs(cue[:, 2].mean() - 0.45) < 1.0e-6
        if displayed:
            assert (
                abs(float(cue[:, 1].min()) + length) < 1e-6 and abs(float(cue[:, 1].max())) < 1e-6
            )
        if not (45 <= f <= 63 or f in (0, 34, 81, 104, 134)):
            continue
        pos = shapes[shaft]
        active = 46 < f < 61.8
        if active:
            source_err = max(source_err, float(np.linalg.norm(pos[:10].mean(0) - v[tip])))
            if f == 51:
                target = pos[-1].tolist()
                point = v[tip].tolist()
                strike_z = float(b.track(label, f)[2])
            speed.append([f, float(np.linalg.norm(pos[-1] - v[tip]))])
            if label == b.WALL and f >= 51:
                separation = float((pos[:, 1].min() + 2.4) * 1000)
                screen.append([separation, f])
        # Each candidate surface uses the deformed body, including clothing.
        body = {ob: get(ob) for ob in layers}
        nearest = []

        def intersections(obj, margin):
            p = shapes[obj]
            a = tree(p, meshes[obj])
            lo, hi = p.min(0) - margin, p.max(0) + margin
            overlaps = []
            for ob, q in body.items():
                target = clipped(q, layers[ob], lo, hi)
                if not target:
                    continue
                if a.overlap(target):
                    overlaps.append(ob.name)
                if obj == shaft:
                    nearest.append(
                        [1000 * float(target.find_nearest(pos[-1])[3]), float(f), ob.name]
                    )
            return overlaps

        if displayed and f == int(f):
            observed = intersections(volume, 0.00001)
            if observed:
                before.append([f, observed])
            for obj in (left, right):
                blocked = intersections(obj, 0.00001)
                if blocked:
                    guide.append([f, obj.name, blocked])
        if active:
            blocked = intersections(shaft, 0.035 if abs(f - 51) < 0.5 else 0.0001)
            if blocked:
                hits.append([f, blocked])
            if nearest:
                closest.append(min(nearest))
            if f >= 53:
                q = np.vstack(list(body.values()))
                back.append(
                    float(1000 * np.max(np.maximum(pos.min(0) - q.max(0), q.min(0) - pos.max(0))))
                )
        if f == 51:
            p = np.vstack(list(body.values()))
            bound = float(1000 * np.max(np.maximum(v.min(0) - p.max(0), p.min(0) - v.max(0))))
            if label == b.Q:
                avoidance = float(1000 * np.min(abs(p[:, 0])) - 300)
            else:
                avoidance = None
    rec = dict(
        source=SOURCE,
        lock_m=b.CASES[label][0],
        yaw=b.CASES[label][1],
        axis_error=axis,
        anchor_m=drift,
        socket_mm=source_err * 1000,
        tip=point,
        endpoint=target,
        body_bound_mm=bound,
        foot_lift=strike_z,
        hit=min(closest) if closest else None,
        intersections=hits,
        signal_contacts=before,
        edges=guide,
        after_53_min_mm=min(back),
        cover_gap_mm=min(screen) if screen else None,
        lateral_clearance_mm=avoidance,
        peak_length=max(x[1] for x in speed),
    )
    (W / (label + ".case")).write_text(json.dumps(rec))
    print(
        label,
        rec["hit"],
        len(hits),
        hits[:1],
        len(before),
        len(guide),
        guide[:1],
        rec["cover_gap_mm"],
        rec["socket_mm"],
        bound,
        min(back),
        avoidance,
        flush=True,
    )


if "--case" in sys.argv:
    check(sys.argv[-2])
    sys.exit(0)
if "--cache" in sys.argv:
    film()
    sys.exit(0)


def detail(label):
    b.activate(s, label)
    sole = s.objects["Kael | Guardolo"]
    boot = np.flatnonzero(abs(np.array([p.co.z for p in sole.data.vertices])) < 1e-5)
    assert len(boot) == 194
    shaft = s.objects["Punta"]
    head = tris(shaft)
    clips = []
    shoes = []
    joints = []
    wrists = []
    angles = []
    travel = []
    for ob in layers:
        ob.hide_viewport = ob != sole
    for i in range(1341):
        f = i / 10
        b.at(s, f)
        shoes.append(get(sole)[boot])
        travel.append(np.array(k.matrix_world)[:3, 3])
        wrists.append([np.array(k.pose.bones["Hand." + side].head) for side in "LR"])
        if i % 10 == 0:
            joints.append(np.concatenate([matrix(r), matrix(k)]))
        if not 46 < f < 61.8:
            continue
        pos = get(shaft)
        tip_mesh = tree(pos, head)
        points = get(o)
        # Classify overlaps by the original named patches, including the socket.
        low = pos.min(0) - 0.0002
        high = pos.max(0) + 0.0002
        eligible = faces[points[:, 1][faces].min(1) <= high[1]]
        pieces = points[eligible]
        overlap = ((pieces.max(1) >= low) & (pieces.min(1) <= high)).all(1)
        subset = eligible[overlap]
        if len(subset):
            ids, t = np.unique(subset.ravel(), return_inverse=True)
            shell = tree(points[ids], t.reshape(-1, 3))
            colliding = tip_mesh.overlap(shell)
            if colliding:
                hit = subset[[j for _, j in colliding]]
                zone = [
                    n
                    for n, sl in parts.items()
                    if ((hit[:, 0] >= sl.start) & (hit[:, 0] < sl.stop)).any()
                ]
                clips.append([f, zone])
        angles.append([f, *pos[-1]])
    p = np.array(shoes)
    drift = []
    for v in p.transpose(1, 0, 2):
        for a, end in np.flatnonzero(np.diff(np.r_[False, v[:, 2] < 0.002, False])).reshape(-1, 2):
            drift.append(float(np.linalg.norm(v[a:end, :2] - v[a, :2], axis=1).max() * 1000))
    travel = np.array(travel)
    data = dict(
        source=SOURCE,
        boot_min_mm=1000 * float(p[:, :, 2].min()),
        sole_max_mm=max(drift),
        wrist_step_600_mm=float(1000 * np.linalg.norm(np.diff(wrists, axis=0), axis=-1).max()),
        player_at_hit_m=travel[510].tolist(),
        player_speed_at_hit_cm_s=((travel[511] - travel[509]) * 30000).tolist(),
        point_step_600_mm=float(
            1000 * np.linalg.norm(np.diff(np.array(angles)[:, 1:], axis=0), axis=1).max()
        ),
        socket_cross=clips,
    )
    (W / (label + ".detail")).write_text(json.dumps(data))
    np.save(W / (label + ".npy"), np.array(joints))
    print(
        label,
        {k: v for k, v in data.items() if k not in ("source", "socket_cross")},
        len(clips),
        clips[:1],
        set(x for _, z in clips for x in z),
        flush=True,
    )
    for ob in layers:
        ob.hide_viewport = False


if "--detail" in sys.argv:
    detail(sys.argv[-2])
    sys.exit(0)


def rules():
    import subprocess

    program = r"""
#include "rules.h"
#include <iostream>
using namespace EidolonMortarLeech;
int main(){
    int hz,id,player,view,expected;
    double initial,along,side,z,clear,cover;
    while(std::cin>>hz>>id>>initial>>along>>side>>z>>clear>>cover>>player>>view>>expected){
        Attack a;
        if(a.Begin(0,51,480)||a.Begin(481,51,480)||a.Begin(300,81,480)||a.Begin(300,51,240))return 1;
        if(!a.Begin(initial,51,clear)||a.Begin(initial,51,clear))return 2;
        int signals=0,tick=0,ready=0,applied=0;
        double reach=0;
        for(int i=1;i<=hz*3;++i){
            if(a.Advance(1.f/hz)){
                ++signals;
                tick=i;
                if(player){
                    a.LengthCm=std::min(a.LengthCm,cover);
                    if(a.Contains(along,side,z)&&view)++applied;
                }
                reach=a.LengthCm;
            }
            if(a.Current==Phase::Ready){ready=i;break;}
        }
        if(!ready||signals!=1||applied!=expected||a.Contains(0,0,0)||a.LengthCm!=0.)return 3;
        if(!a.Begin(300,51,480))return 4;
        std::cout<<hz<<" "<<id<<" "<<tick<<" "<<ready<<" "<<signals<<" "<<applied<<" "<<reach<<"\n";
    }
}
"""
    subprocess.run(
        ["c++", "-std=c++17", "-x", "c++", "-", "-o", "lane"],
        input=program,
        cwd=W,
        check=True,
        text=True,
    )
    inputs = []
    params = []
    for hz in [30, 60, 120]:
        real_frame = 52 if hz == 30 else 51
        cases = {}
        for name, (dist, *_) in b.CASES.items():
            pos = b.track(name, real_frame)
            cases[name] = [
                round(100 * dist, 2),
                round(-pos.y * 100, 3),
                round(pos.x * 100, 3),
                round(51 + pos.z * 100, 3),
                480,
                240 if name == b.WALL else 480,
                1,
                1,
                int(name not in (b.Q, b.WALL)),
            ]
        cases.update(
            edge=[300, 480, 30, 80, 480, 480, 1, 1, 1],
            edge_minus=[300, 480, -30, -80, 480, 480, 1, 1, 1],
            beyond=[300, 480.1, 0, 51, 480, 480, 1, 1, 0],
            sidestep=[300, 300, 30.1, 51, 480, 480, 1, 1, 0],
            lost_view=[300, 300, 0, 51, 480, 480, 1, 0, 0],
            unavailable=[300, 300, 0, 51, 480, 240, 0, 1, 0],
            cover_removed=[180, 300, 0, 51, 240, 480, 1, 1, 0],
        )
        for name, values in cases.items():
            inputs.append(" ".join(map(str, [hz, len(params), *values])))
            params.append((name, values))
    rows = subprocess.check_output(
        [W / "lane"], input="\n".join(inputs) + "\n", text=True
    ).splitlines()
    result = []
    assert len(rows) == len(inputs)
    for row in rows:
        hz, i, fire, ready, n, hit, reach = map(int, row.split())
        name, values = params[i]
        result.append(
            dict(
                hz=hz,
                label=name,
                initial_cm=values[0],
                along_side_z_cm=values[1:4],
                clear_cm=values[4],
                cover_cm=values[5],
                available=bool(values[6]),
                visibility=bool(values[7]),
                strike_tick=fire,
                ready_tick=ready,
                signals=n,
                accepted=bool(hit),
                length_cm=reach,
            )
        )
    return result


def register():
    scene, rig, hero, mesh = read(H / "studio.blend")
    mesh.hide_viewport = True
    saved = np.load(W / "pair.npz")
    out = {}
    for name in b.CASES:
        b.activate(scene, name)
        expected = np.load(W / (name + ".npy"))
        diffs = []
        for f in range(135):
            scene.frame_set(f)
            p = np.concatenate([matrix(rig), matrix(hero)])
            diffs.append(abs(p - expected[f]).max())
            if name == b.B:
                assert abs(p - saved["poses"][f]).max() < 2.0e-6
                for j, part in enumerate(b.ELEMENTS):
                    assert (
                        abs(
                            np.array(scene.objects[part].matrix_world) - saved["world"][f, 29 + j]
                        ).max()
                        < 2.0e-6
                    )
        out[name] = dict(reload_max=float(max(diffs)))
    bpy.ops.wm.open_mainfile(filepath=str(H.parent / "Leech.blend"), load_ui=False)
    scene = bpy.context.scene
    rig = scene.objects["MortarLeech_Rig"]
    scene.objects["MortarLeech"].hide_viewport = True
    origin = []
    for f in range(135):
        scene.frame_set(f)
        origin.append(matrix(rig))
    bpy.ops.wm.open_mainfile(filepath=str(W / "Ram.blend"), load_ui=False)
    scene = bpy.context.scene
    scene.objects["MarrowRam19"].hide_viewport = True
    hero = scene.objects["Kael"]
    for name, (_, yaw, old, dt) in b.CASES.items():
        expected = np.load(W / (name + ".npy"))
        hero.animation_data.action = bpy.data.actions["Kael_" + old]
        pose = []
        for f in range(135):
            b.at(scene, 78 if name == b.WALL else f + dt)
            pose.append(matrix(hero))
        out[name].update(
            original_leech_max=float(abs(expected[:, :12] - origin).max()),
            original_kael_max=float(abs(expected[:, 12:] - pose).max()),
        )
    return out


def finish():
    data = dict(
        source=SOURCE,
        blender=bpy.app.version_string,
        origin=b.BASE,
        nominal_impact=51,
        nominal_recovery=61.8,
        nominal_ready=133.8,
        reference=ref.rules(W),
        lanes=rules(),
        evaluated_hz=600,
        near_hz=6000,
        tip_vertex=tip,
        tests={},
        anchor_count=len(pads),
        inputs={
            file: b.sha(W / file)
            for file in [
                "Leech.glb",
                "rules.h",
                "../Kael.glb",
                "Ram.blend",
                "stage.py",
                "paired.py",
                "Floor.glb",
                "continuity.py",
            ]
        },
    )
    for label in b.CASES:
        t = json.loads((W / (label + ".case")).read_text())
        d = json.loads((W / (label + ".detail")).read_text())
        assert t["source"] == d["source"] == SOURCE
        t["motion"] = d
        data["tests"][label] = t
        assert t["anchor_m"] < 1e-6 and t["axis_error"] < 2e-6 and t["socket_mm"] < 0.01
        assert not t["intersections"] and t["after_53_min_mm"] > 30
        assert t["body_bound_mm"] > 100
        assert not any(n != "Filament point" for _, parts in d["socket_cross"] for n in parts)
        assert d["boot_min_mm"] > -0.5 and d["sole_max_mm"] < (0.53 if label == b.Q else 0.25)
        assert d["point_step_600_mm"] < 120 and d["wrist_step_600_mm"] < 10
        if label not in (b.WALL, b.Q):
            gap, f, kind = t["hit"]
            assert 0 < gap < 0.5 and f == 51 and kind == "Kael | Panno"
            assert not t["edges"] and 0.38 < t["endpoint"][2] < 0.62
        elif label == b.Q:
            assert t["lateral_clearance_mm"] > 100 and t["hit"] is None
        else:
            assert (
                t["hit"] is None
                and 0 < t["cover_gap_mm"][0] < 0.5
                and d["wrist_step_600_mm"] < 1e-4
            )
        if label == b.B:
            assert d["player_speed_at_hit_cm_s"][1] > 45
    data["reload"] = register()
    print(data["reload"], flush=True)
    assert max(x for terms in data["reload"].values() for x in terms.values()) < 5e-6
    (H / "proof/checks.json").write_text(json.dumps(data, indent=2) + "\n")
    print("OK", SOURCE, len(data["tests"]), len(data["lanes"]))


if "--assemble" not in sys.argv:
    film()
    for label in b.CASES:
        check(label)
        detail(label)
finish()
