"""Ready, interrupted sweep and restart."""

import sys
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import m, H, W, at

SOURCE = b.old.sha(H / "studio.blend")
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


s, r, k, o = read(b.STUDY)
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
    tri = t[mask[t[:, 0]] | mask[t[:, 1]] | mask[t[:, 2]]]
    if not len(tri):
        return None
    ids, part = np.unique(tri.ravel(), return_inverse=True)
    return p[ids], part.reshape(-1, 3)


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


def save(name, values):
    print(name, str(values)[:430], flush=True)
    (W / (name + ".json")).write_text(json.dumps(dict(source=SOURCE, result=values)))


def read_result(name):
    data = json.loads((W / (name + ".json")).read_text())
    assert data["source"] == SOURCE
    return data["result"]


def visible(items):
    for ob in s.objects:
        ob.hide_viewport = ob.type == "MESH" and ob not in items


def check_rig(key, side):
    b.activate(s, key, side)
    visible([])
    cross = []
    shoulder = {}
    h, a, phase, gap, hold = b.scenario(key)
    samples = sorted(
        set(
            np.arange(b.START, b.end(key) + 1).tolist()
            + [h + j / 2 for j in range(0, 29)]
            + [h + hold + j / 2 for j in range(0, 29)]
        )
    )
    for f in samples:
        at(s, f)
        skin = matrix(r) @ ir
        v = np.empty_like(rest)
        for n, (ids, tri) in patches.items():
            v[ids] = deform(rest[ids], skin[names.index(n)])
        self_test(v, f, cross, shoulder)
    save("rig" + side + key, dict(cross=cross, shoulder=shoulder, samples=len(samples)))


def front(v, tri, threshold, above):
    keep = (v[:, 1] > threshold) if above else (v[:, 1] < threshold)
    return sub(v, tri, keep)


def fit(key):
    h, a, phase, gap, hold = b.scenario(key)
    visible([o, *layers])
    b.activate(s, key)
    order = []

    def measure(f):
        at(s, f)
        v = get(o)
        limit = v[:, 1].max()
        rear = front(v, faces, limit - 0.175, True)
        bb = tree(*rear)
        for ob, tri in layers.items():
            q = get(ob)
            lo = max(-0.145, max(order)[0] - gap if order else -0.145)
            hi = 0.15
            if q[:, 1].min() + lo > limit:
                continue
            u, ii = front(q, tri, limit - lo + 0.001, False)
            if not bb.overlap(tree(u + [0, lo, 0], ii)):
                continue
            assert not bb.overlap(tree(u + [0, hi, 0], ii))
            for _ in range(15):
                mid = (lo + hi) / 2
                if bb.overlap(tree(u + [0, mid, 0], ii)):
                    lo = mid
                else:
                    hi = mid
            order.append((gap + hi, f, ob.name))

    for f in h + np.r_[4, 0, 1, 2, 3, np.arange(5, 32, 1), np.arange(32, 66, 3)]:
        measure(f)
    print(key, "coarse", sorted(order, reverse=True)[:3], flush=True)
    for f in max(order)[1] + np.arange(-0.95, 1, 0.05):
        measure(f)
    print(key, "fit", sorted(order, reverse=True)[:3], flush=True)


if "--rig" in sys.argv:
    for key in b.CASES:
        if "--one" not in sys.argv or key in sys.argv:
            check_rig(key, "B")
if "--before" in sys.argv:
    check_rig("Diagonale", "A")
if quick:
    fit(sys.argv[-2])


def cache():
    store = dict(names=names, groups=order, source=SOURCE)
    s, r, k, o = read(H / "studio.blend")
    o.hide_viewport = True
    for key in b.CASES:
        for side in "AB":
            b.activate(s, key, side)
            arr = []
            for j in range(b.START * 10, b.end(key) * 10 + 1):
                at(s, j / 10)
                arr.append(
                    np.concatenate(
                        [
                            np.array(r.matrix_world) @ matrix(r) @ ir,
                            np.array(k.matrix_world) @ matrix(k) @ ik,
                        ]
                    )
                )
            store[side + key] = np.array(arr)
        print("cache", key, flush=True)
    np.savez(W / "pair.npz", **store)


def slip(p, z, lo, hi):
    spans = ref.intervals(z)
    out = []
    for a, c in spans:
        u, v = round(a * 10), round(c * 10)
        if c < lo or a > hi:
            continue
        d = np.linalg.norm(p[u : v + 1, ..., :2] - p[u, ..., :2], axis=-1).max()
        out.append([d * 1000, a + b.START, c + b.START])
    return max(out, default=[0, 0, 0])


def gait(key):
    cache = np.load(W / "pair.npz")
    assert str(cache["source"]) == SOURCE
    h, a, phase, gap, hold = b.scenario(key)
    start = b.START
    stream = cache["B" + key]
    base = cache["A" + key]
    assert np.max(abs(stream[:, 15:] - base[:, 15:])) < 2e-6
    assert np.max(abs(stream[:, 0] - base[:, 0])) < 2e-6
    ts = np.arange(len(stream)) / 10 + start
    expected = np.array([b.path(key, f) for f in ts])
    player_error = np.max(abs(stream[:, 15, :3, 3] - expected))
    actor_error = np.max(abs(stream[:, 0, 1, 3] + np.array([b.C.d(b.virtual(key, f)) for f in ts])))
    local = stream[:, :15].copy()
    local[:, :, :3, 3] -= local[:, 0:1, :3, 3]
    assert np.max(abs(local[:, 0] - np.eye(4))) < 1e-5
    feet = {}
    support = np.zeros(len(ts), dtype=int)
    swing = []
    for n, ids in hooves.items():
        bone = names.index("Hoof_" + n)
        v = np.c_[rest[ids], np.ones(len(ids))]
        for label, seq in [("A", base), ("B", stream)]:
            p = (seq[:, bone] @ v.T).transpose((0, 2, 1))[:, :, :3]
            z = p[:, :, 2].min(1)
            mask = p[:, :, 2].max(1) < 0.00025
            on = slip(p, mask, 0, ts[-1])
            if label == "B":
                support += mask
                if b.stance(h, n) and hold:
                    swing.append(
                        [
                            n,
                            float(z[round((h - start) * 10)] * 1000),
                            float(z[round((h + 6 - start) * 10)] * 1000),
                        ]
                    )
            feet[label + n] = dict(plant=on, min_mm=float(z.min() * 1000))
    mats = local @ np.linalg.inv(ir)
    barrel = mats[:, 1, :3, 3]

    def change(q):
        return np.linalg.norm(np.diff(q, axis=0), axis=-1).max() * 1000

    delta = np.diff(mats[:, :, :3, 3], axis=0)
    angle = np.rad2deg(
        np.arccos(
            np.clip(((local[1:, :, :3, :3] * local[:-1, :, :3, :3]).sum((2, 3)) - 1) * 0.5, -1, 1)
        )
    )
    pause = (ts >= h + 6) & (ts < h + hold)
    # Verify the full reconstruction against the matrices used to render the lightweight file.
    visible([sole])
    b.activate(s, key)
    shoes = []
    source = 0.0
    for j, f in enumerate(ts):
        if j > 600 and j % 10 and abs(f - h) >= 8 and abs(f - h - hold) >= 8:
            continue
        at(s, f)
        if j % 10 == 0 or abs(f - h) < 8 or abs(f - h - hold) < 8:
            source = max(
                source,
                abs(
                    np.concatenate(
                        [
                            np.array(r.matrix_world) @ matrix(r) @ ir,
                            np.array(k.matrix_world) @ matrix(k) @ ik,
                        ]
                    )
                    - stream[j]
                ).max(),
            )
        if j <= 600:
            shoes.append(get(sole)[boot])
    solepoints = np.array(shoes)
    low = solepoints[:, :, 2].min()
    drift = max(slip(p, p[:, 2] < 0.002, 0, 60) for p in solepoints.transpose(1, 0, 2))
    home = np.max(abs(local[-81] - local[-1]))
    data = dict(
        groundA=max(k["plant"] for n, k in feet.items() if n[0] == "A"),
        groundB=max(k["plant"] for n, k in feet.items() if n[0] == "B"),
        low_mm=min(k["min_mm"] for n, k in feet.items() if n[0] == "B"),
        support=int(min(support)),
        halt=int(min(support[pause])) if hold else None,
        step_angle=float(angle.max()),
        step_frame=float(ts[np.argmax(angle.max(1))]),
        trunk=change(barrel),
        second_mm=np.max(np.linalg.norm(np.diff(delta, axis=0), axis=-1)) * 1000,
        sole=drift,
        shoe_z=low * 1000,
        home=home,
        source=source,
        player=player_error,
        actor=actor_error,
        minimum_return_z=float(barrel[200:, 2].min()),
        swing=swing,
        feet=feet,
    )
    save("gait" + key, data)


if "--cache" in sys.argv:
    cache()
if "--gait" in sys.argv:
    for key in b.CASES:
        gait(key)


def contact(key):
    h, a, phase, gap, hold = b.scenario(key)
    visible([o, *layers])
    b.activate(s, key)
    frames = set(range(b.START, b.end(key) + 1))
    if hold:
        frames.update(np.round(h + np.arange(-10, 111) / 10, 3))
        frames.update(np.round(h + hold + np.arange(-10, 251) / 10, 3))
        target = {"Sinistra": 3.2, "Diagonale": 5.35, "Destra": 3.3}[key]
        frames.update(np.round(h + target + np.arange(-35, 36) / 100, 3))
    hits = []
    near = []
    bounds = []
    pause = []
    last = []
    for f in sorted(frames):
        at(s, f)
        v = get(o)
        mn = v.min(0)
        mx = v.max(0)
        minimum = np.inf
        for ob, tri in layers.items():
            p = get(ob)
            lo = p.min(0)
            hi = p.max(0)
            sep = max((mn - hi).max(), (lo - mx).max())
            minimum = min(minimum, sep)
            if sep > 0.009:
                continue

            # Include edges that can cross a slab without containing a vertex in it.
            def trim(points, t, low, high):
                # Clip on the axis with the smallest intersection. Keep every straddling face.
                distances = np.r_[
                    high - (mn if points is v else lo), (mx if points is v else hi) - low
                ]
                j = distances.argmin()
                inside = (
                    points[:, j] <= high[j] + 0.010
                    if j < 3
                    else points[:, j - 3] >= low[j - 3] - 0.010
                )
                return sub(points, t, inside)

            u = trim(v, faces, lo, hi)
            w = trim(p, tri, mn, mx)
            if u is None or w is None:
                continue
            left, right = tree(*u), tree(*w)
            count = len(left.overlap(right))
            if count:
                hits.append([f, ob.name, count])
            if h <= f <= h + 15:
                results = [
                    (target_tree.find_nearest(t)[3], direction, t.tolist())
                    for direction, points, target_tree in [
                        ("Kael", w[0], left),
                        ("Ariete", u[0], right),
                    ]
                    for t in points
                ]
                d, direction, pt = min(results)
                near.append([d * 1000, f, ob.name, direction, pt])
        if f <= h - 0.2 or not hold:
            bounds.append([float(minimum * 1000), f])
        if h + hold <= f <= h + hold + 25:
            pause.append([float(minimum * 1000), f])
        if f == b.end(key):
            last = float(minimum * 1000)
    save(
        "contact" + key,
        dict(
            hits=hits[:10],
            hit_frames=len(set(x[0] for x in hits)),
            closest=min(near) if near else None,
            release_box=min(pause),
            start_box=min(bounds),
            last_mm=last,
            count=len(frames),
        ),
    )


if "--pair" in sys.argv:
    for label in b.CASES:
        if "--one" not in sys.argv or label in sys.argv:
            contact(label)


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
        for f in range(240, 300):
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


if "--body" in sys.argv:
    save("skin", body_tests("Diagonale"))


def contract():
    import subprocess

    file = W / "Ram.cpp"
    digest = b.old.sha(file)
    assert digest == "312bb853719cce17d6da90cd10d5b42b8fd2ff3a039fdd984101eb3e6bf3048d"
    phases = ref.probe(W)
    actor = file.read_text()
    speed = actor[actor.index("constexpr double RetreatSpeedCm") :].split(";", 1)[0] + ";"
    ready = actor[actor.index("const FVector ToHome") : actor.index("auto* Player = Cast")]
    code = (
        r"""
#include "rules.h"
#include <iostream>
#include <cassert>
#include <iomanip>
using namespace EidolonMarrowRam;
namespace FMath { using std::min; inline double Min(double a,double b){return min(a,b);} }
struct FVector {
    double y;
    double Size()const{return std::abs(y);}
    FVector operator-(FVector a)const{return {y-a.y};}
    FVector operator*(double a)const{return {y*a};}
    FVector GetSafeNormal()const{return {y/Size()};}
};
"""
        + speed
        + r"""
struct Sim {
    Attack a;
    int first=0,release=0,tick=0,attempt=0,count=0;
    FVector Home{0},pos{-900};
    double limit=0;
    bool permanent=false,locked=false;
    int hold=0;
    FVector GetActorLocation(){return pos;}
    void AddActorWorldOffset(FVector step,bool sweep){
        assert(sweep && a.Current==Phase::Ready);
        if(limit>0 && pos.y+step.y>=limit-900 && (!first || permanent || tick<first+hold)){
            if(!first)first=tick;
            pos.y=limit-900;
            ++count;
            return;
        }
        if(first && !release)release=tick;
        pos.y+=step.y;
    }
    void advance(float DeltaSeconds,bool visible){
        assert(a.Current==Phase::Ready);
"""
        + ready
        + r"""
        if(!attempt)attempt=tick;
        locked=a.Begin(visible,400);
    }
};
int main(){
    int hz,mode,frames;
    double stop;
    while(std::cin>>hz>>mode>>stop>>frames){
        Sim s;
        s.limit=stop;
        s.permanent=mode==1;
        s.hold=std::lround(frames*hz/60.);
        assert(s.a.Begin(true,400));
        const float dt=1.f/hz;
        double travel=0;
        for(int i=0;i<4*hz && s.a.Current!=Phase::Ready;i++){
            travel+=s.a.ChargeDistance(dt);
            s.a.AdvanceTime(dt);
        }
        assert(s.a.Current==Phase::Ready && std::abs(travel-900)<1.e-4);
        for(s.tick=1;s.tick<=8*hz;s.tick++){
            assert(!s.a.Stop(Impact::Player) && s.a.DamageMultiplier()==1.0);
            s.advance(dt,mode!=2 || (s.attempt>0 && s.tick>s.attempt));
            if(s.locked)break;
        }
        if(s.permanent){
            assert(!s.attempt && !s.release && !s.locked && s.count>hz);
        }else{
            assert(s.locked && s.tick-s.attempt==(mode==2?1:0));
            assert(s.pos.Size()<=6 && s.a.Current==Phase::FirstScrape);
            assert(stop==0 || (s.count==s.hold && s.release==s.first+s.hold));
        }
        std::cout<<s.first<<" "<<s.count<<" "<<s.release<<" "<<s.attempt<<" "<<(s.locked?s.tick:0)<<" "<<std::setprecision(10)<<s.pos.Size()<<"\n";
    }
}
"""
    )
    (W / "return.cpp").write_text(code)
    subprocess.run(["g++", "-std=c++17", "return.cpp", "-o", "home"], cwd=W, check=True)
    inputs = []
    for key in b.CASES:
        h, a, phase, gap, hold = b.scenario(key)
        for hz in (30, 60, 120):
            for mode in [0, 1, 2] if hold else [0, 2]:
                inputs.append((key, hz, mode, round((h - b.C.ready) * 3.5, 4) if hold else 0))
    data = "".join(f"{hz} {mode} {d} {b.scenario(key)[4]}\n" for key, hz, mode, d in inputs)
    lines = subprocess.check_output([str(W / "home")], input=data, text=True).splitlines()
    out = []
    for (key, hz, mode, d), line in zip(inputs, lines, strict=True):
        first, count, resumed, attempt, attack, cm = line.split()
        out.append(
            dict(
                key=key,
                hz=hz,
                situation=["visible", "persistent", "occluded_first_tick"][mode],
                distance_to_stop_cm=d,
                first=int(first),
                stopped_ticks=int(count),
                resumed=int(resumed),
                first_check=int(attempt),
                charge_order=int(attack),
                remaining_cm=float(cm),
            )
        )
    assert len(out) == 33 and len(phases) == 12
    return dict(cpp=digest, setup=phases, simulated=out)


if "--cpp" in sys.argv:
    save("cpp", contract())


def early():
    # Keep the player on the same timeline. Only shift the ram through the last 22 frames of waiting.
    key = "Sinistra"
    h, _, _, _, hold = b.scenario(key)
    assert hold == 86
    visible(list(layers))
    b.activate(s, key)
    cache = np.load(W / "pair.npz")
    assert str(cache["source"]) == SOURCE
    seq = cache["B" + key]
    hits = []
    for j in range(251):
        f = round(h + 64 + j / 10, 1)
        at(s, f)
        mv = seq[round((f + 22 - b.START) * 10)]
        v = np.empty_like(rest)
        for n, (ids, tri) in patches.items():
            v[ids] = deform(rest[ids], mv[names.index(n)])
        clip = tree(v, faces)
        limit = v.max(0)
        low = v.min(0)
        for ob, tri in layers.items():
            p = get(ob)
            if np.any(p.min(0) > limit) or np.any(p.max(0) < low):
                continue
            u = sub(p, tri, p[:, 0] <= limit[0])
            if u and clip.overlap(tree(*u)):
                hits.append([f, ob.name])
                break
    assert hits
    save("early", dict(count=len(hits), first=hits[0], last=hits[-1], study_frames=251))


if "--early" in sys.argv:
    early()


def assemble():
    cpp = read_result("cpp")
    control = read_result("rigADiagonale")
    skin = read_result("skin")["Diagonale"]
    assert all(n.startswith("hem_") or not v for n, v in skin.items())
    assert len(control["shoulder"]) == 2
    p = np.load(W / "pair.npz")
    assert str(p["source"]) == SOURCE

    def angular(stream):
        q = stream[:, :15, :3, :3]
        a = np.rad2deg(np.arccos(np.clip(((q[1:] * q[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1)))
        return dict(
            peak=float(a.max()),
            step_change=float(np.abs(np.diff(a, axis=0)).max()),
            head=float(a[:, 2].max()),
        )

    out = {}
    for key in b.CASES:
        h, a, phase, gap, hold = b.scenario(key)
        stats = read_result("gait" + key)
        body = read_result("rigB" + key)
        contact = read_result("contact" + key)
        rotations = {side: angular(p[side + key]) for side in "AB"}
        assert (
            rotations["B"]["peak"] < 2.2
            and rotations["B"]["step_change"] < 0.55
            and rotations["B"]["head"] < 0.2
        )
        assert stats["groundB"][0] < 0.3 and stats["low_mm"] > -0.1 and stats["support"] >= 2
        assert stats["step_angle"] < 2.2 and stats["trunk"] < 2 and stats["second_mm"] < 3.6
        assert stats["sole"][0] < 0.25 and stats["shoe_z"] > -0.5
        assert max(stats["home"], stats["player"], stats["actor"]) < 2e-6 and stats["source"] < 5e-6
        assert stats["minimum_return_z"] > 0.75
        assert not body["cross"] and not body["shoulder"]
        assert not contact["hits"] and not contact["hit_frames"] and contact["last_mm"] > 250
        if hold:
            assert stats["halt"] == 4 and stats["groundA"][0] > 300
            d, t, name, *_ = contact["closest"]
            assert 0 < d < 0.65 and h <= t < h + 6 and name == "Kael | Ottone"
            if key == "Diagonale":
                assert len(stats["swing"]) == 2
                assert all(start > 80 and abs(end) < 0.01 for _, start, end in stats["swing"])
        else:
            assert (
                stats["groundA"][0] < 0.3
                and not contact["closest"]
                and contact["start_box"][0] > 100
            )
        out[key] = dict(
            stop=h if hold else None,
            release=h + hold if hold else None,
            home=b.end(key) - 8,
            gap_cm=100 * gap,
            yaw=b.CASES[key][1],
            travelled_cm=round((h - b.C.ready) * 3.5, 4) if hold else None,
            stats=stats,
            joints=body,
            contact=contact,
            rotations600Hz=rotations,
        )
    dest = dict(
        source=SOURCE,
        study=b.old.sha(b.STUDY),
        blender=bpy.app.version_string,
        cases=out,
        baseline=control,
        earlier_release=read_result("early"),
        player_skin_cycle=skin,
        contract=cpp,
    )
    (H / "proof/checks.json").write_text(
        json.dumps(dest, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print("OK", len(out), "traversals", len(cpp["simulated"]), "simulated returns")


if "--assemble" in sys.argv:
    assemble()
