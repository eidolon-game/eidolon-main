"""Verifica del distacco e della rincorsa di #239."""

import sys, json, subprocess
from pathlib import Path
import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, frame, CASES, glb, START

args = sys.argv
sys.argv = [args[0], args[-1]]
from prior import verify as prev
from prior.verify import read, save, v

sys.argv = args
SHA = glb.digest(H / "studio.blend")
prev.SHA = SHA
prev.H = H
prev.b = b
prev.CASES = CASES

from prior.verify import get, tree, polys, trimmed, world, model


def pose(r, e, s):
    return np.concatenate(
        [
            np.array(r.matrix_world) @ v.mat(r) @ v.inv(r),
            np.array(e.matrix_world) @ v.mat(e) @ v.inv(e),
            np.array(s.objects["Valdris"].matrix_world)[None],
        ]
    )


def cache():
    s, r, e = v.read(H / "studio.blend")
    p = dict(names=[x.name for rig in [r, e] for x in rig.pose.bones] + ["Valdris"], sha=SHA)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    for key in CASES:
        for side in "AB":
            b.place(s, key, side)
            arr = []
            for i in range(START * 4, b.trajectory(key)[3] * 4 + 1):
                frame(s, i / 4)
                arr.append(pose(r, e, s))
            p[side + key] = np.array(arr)
    np.savez(W / "pair.npz", **p)


if "--cache" in args:
    cache()


def exchange(key):
    END = b.trajectory(key)[3]
    s, r, e = v.read(b.STUDY)
    b.place(s, key)
    C = s.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()
    tri = polys(C)
    teeth = np.unique(tri[[p.material_index == 6 for p in C.data.polygons]])
    assert len(teeth) == 1056
    cache = np.load(W / "pair.npz")
    assert str(cache["sha"]) == SHA
    names = list(cache["names"])
    hand = names.index("Hand.R")
    get_label = lambda v: C.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
    groups = np.array([get_label(x) for x in C.data.vertices])
    ref = v.upper.coords(C)
    legs = sorted(set(n[4:] for n in groups if n.startswith("foot")))
    ids = np.array([np.flatnonzero((groups == "foot" + n) & (ref[:, 2] < 1e-4)) for n in legs])
    assert ids.shape == (6, 24)

    def region(ns):
        sel = np.flatnonzero(np.isin(groups, ns))
        sub = tri[np.isin(tri, sel).all(1)]
        return sel, np.searchsorted(sel, sub)

    head, headtri = region(["head", "jaw_1", "jaw_-1"])
    limbs = [region([n + suffix for n in ("upper", "shin", "foot")]) for suffix in legs]
    s.frame_set(97)
    shoes = []
    for o in s.objects:
        if o.type == "MESH" and o.find_armature() == r and get(o, graph)[:, 2].min() < 0.55:
            t = polys(o)
            shoes.append((o, t[get(o, graph)[t, 2].min(1) < 0.55]))
    for o in s.objects:
        if o.type == "MESH" and o != C and o not in [x for x, t in shoes]:
            o.hide_viewport = True
    graph = bpy.context.evaluated_depsgraph_get()
    feet = []
    grips = []
    coll = []
    source_error = 0.0
    head_hits = []
    gap = [0.1, None]
    separation = 0.0
    contact_gap = 0.0
    sword_hits = []
    verts, triangles, _ = model(s)

    frames = set(range(START * 4, END * 4 + 1))
    for ix in sorted({i * 2 for i in frames} | set(range(80 * 8, 102 * 8 + 1))):
        f = ix / 8
        frame(s, f)
        M = pose(r, e, s)
        if ix % 2 == 0:
            source_error = max(source_error, np.max(abs(cache["B" + key][ix // 2 - START * 4] - M)))
        grips.append(np.linalg.inv(M[-1]) @ M[hand])

        z = get(C, graph)
        if ix % 2 == 0:
            feet.append(z[ids])
        h = z[head]
        for j, (ids2, T) in enumerate(limbs):
            patch = trimmed(z[ids2], T, h.min(0), h.max(0))
            if patch and patch.overlap(tree(h, headtri)):
                head_hits.append([f, j])
        if ix % 2 == 0:
            blade = world(verts, M[-1])
            patch = trimmed(z, tri, blade.min(0), blade.max(0))
            if patch and patch.overlap(tree(blade, triangles)):
                sword_hits.append(f)
        if f == 97:
            contact_gap = min(get(o, graph)[:, 1].min() for o, t in shoes) - z[:, 1].max()
        if f < 88 or f > 118:
            if ix % 8:
                continue
        hi = z.max(0)
        lo = z.min(0)
        for o, t in shoes:
            shoe = get(o, graph)
            if (hi < shoe.min(0)).any() or (shoe.max(0) < lo).any():
                continue
            patch = trimmed(shoe, t, lo - 0.003, hi + 0.003)
            if not patch:
                continue
            shell = trimmed(z, tri, shoe.min(0), shoe.max(0))
            if shell and shell.overlap(patch):
                coll.append([f, o.name])
            if abs(f - 97) < 0.51:
                points = z[teeth]
                points = points[
                    ((points > shoe.min(0) - 0.003) & (points < shoe.max(0) + 0.003)).all(1)
                ]
                for pt in points:
                    d = patch.find_nearest(pt, gap[0])[-1]
                    if d is not None and d < gap[0]:
                        gap = [d, f]
        if f == END:
            separation = min(get(o, graph)[:, 1].min() for o, t in shoes) - hi[1]
    feet = np.array(feet)
    ref_feet = np.stack([ref[idx] for idx in ids])

    def raw_feet(x):
        m = x[:, [names.index("foot" + n) for n in legs]]
        return np.einsum("flij,lvj->flvi", m[:, :, :3, :3], ref_feet) + m[:, :, None, :3, 3]

    assert np.max(abs(raw_feet(cache["B" + key]) - feet)) < 1e-5

    def drift(feet):
        stance = feet[:, :, :, 2].min(2) < 0.0005
        slip = 0.0
        for leg in range(6):
            for start, end in np.flatnonzero(np.diff(np.r_[False, stance[:, leg], False])).reshape(
                -1, 2
            ):
                run = feet[start:end, leg, :, :2] - feet[start, leg, :, :2]
                slip = max(slip, 1000 * np.linalg.norm(run, axis=2).max())
        return slip, int(stance.sum(1).min())

    slip, minimum = drift(feet)
    raw, _ = drift(raw_feet(cache["A" + key]))
    save(
        "pair" + key,
        dict(
            pairs=coll,
            self=head_hits,
            tooth_mm=gap[0] * 1000 if gap[1] else None,
            at=gap[1],
            exit_mm=1000 * separation,
            stance_mm=slip,
            min_support=minimum,
            raw_stance_mm=raw,
            sword_hits=sword_hits,
            margin_y_at_97_mm=1000 * contact_gap,
            reopen=source_error,
            drift_mm=1000 * np.linalg.norm((np.array(grips) - grips[0])[:, :3, 3], axis=1).max(),
        ),
    )


if "--exchange" in args:
    for key in CASES:
        exchange(key)


def skin(key):
    import types

    s, r, e = v.read(b.STUDY)
    first = CASES[key][1] - 1
    last = b.trajectory(key)[3]

    def select(scene, name, label):
        b.place(scene, name, label)

    check = types.FunctionType(
        v.inspect.__code__,
        dict(
            v.inspect.__globals__,
            s=s,
            r=r,
            frame=lambda s, f: frame(s, f + first),
            END={key: last - first},
            b=types.SimpleNamespace(place=select, socket=b.a.socket),
        ),
    )
    rec = check(key, "B", 2)
    rec["span"] = [first, last]
    save("skin" + key, rec)


if "--skin" in args:
    for key in CASES:
        skin(key)


def inputs():
    src = (W / "Character.cpp").read_text()
    cpp = prev.harness()
    cpp = cpp.replace(
        " double X=0,Y=0,Z=0;",
        """ double X=0,Y=0,Z=0;
 FVector(double a=0,double b=0,double c=0):X(a),Y(b),Z(c){}
 FVector operator+(FVector d)const{return {X+d.X,Y+d.Y,Z+d.Z};}
 bool IsNearlyZero()const{return SizeSquared()<1e-8;}""",
    )
    cpp = cpp.replace(
        " bool stopped=false;",
        " bool ground=true;bool IsMovingOnGround()const{return ground;}bool stopped=false;",
    )
    cpp = cpp.replace(
        " void HeavyAttack();",
        """ void HeavyAttack();
 void StartBlock();void EndBlock();void Dodge();
 bool sprint=true,launch=false;
 void StopSprint(){sprint=false;}
 FVector GetLastMovementInputVector(){return {-1,0,0};}
 void LaunchCharacter(FVector d,bool xy,bool z){assert(xy&&z&&d.X==-850&&d.Y==0&&d.Z==100);launch=true;}""",
    )
    return (
        cpp
        + src[
            src.index("void AEidolonCharacter::Dodge(") : src.index(
                "void AEidolonCharacter::RestartArena("
            )
        ]
    )


def gait(key):
    END = b.trajectory(key)[3]
    s, r, e = v.read(b.STUDY)
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != sole
    graph = bpy.context.evaluated_depsgraph_get()
    ids = np.flatnonzero(abs(v.upper.coords(sole)[:, 2]) < 1e-5)
    assert len(ids) == 194
    b.place(s, key)
    points = []
    for i in range(START * 16, END * 16 + 1):
        frame(s, i / 16)
        points.append(v.get(sole, graph)[ids])
    points = np.array(points)
    peak = 0.0
    worst = None
    for vertex in points.transpose(1, 0, 2):
        for start, end in np.flatnonzero(
            np.diff(np.r_[False, vertex[:, 2] < 0.002, False])
        ).reshape(-1, 2):
            prev_peak = peak
            peak = max(
                peak, 1000 * np.linalg.norm(vertex[start:end, :2] - vertex[start, :2], axis=1).max()
            )

            if peak > prev_peak:
                worst = [start / 16 + START, end / 16 + START]
    save("gait" + key, dict(min_z_mm=1000 * points[:, :, 2].min(), drift_mm=peak, worst=worst))


if "--gait" in args:
    for key in CASES:
        gait(key)


def probe(key):
    s, r, e = v.read(H / "studio.blend")
    b.place(s, key)
    C = s.objects["Crawler"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != C
    graph = bpy.context.evaluated_depsgraph_get()
    tri = polys(C)
    get_label = lambda v: C.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
    groups = np.array([get_label(x) for x in C.data.vertices])

    def region(ns):
        sel = np.flatnonzero(np.isin(groups, ns))
        sub = tri[np.isin(tri, sel).all(1)]
        return sel, np.searchsorted(sel, sub)

    head, ht = region(["head", "jaw_1", "jaw_-1"])
    limbs = [
        region([n + suffix for n in ("upper", "shin", "foot")])
        for suffix in b.TAGS
        if suffix.endswith("_0")
    ]
    hits = []
    for i in range(4 * 97, 4 * s.frame_end + 1):
        frame(s, i / 4)
        z = get(C, graph)
        h = z[head]
        for j, (ids, T) in enumerate(limbs):
            patch = trimmed(z[ids], T, h.min(0), h.max(0))
            if patch and patch.overlap(tree(h, ht)):
                hits.append([i / 4, j])
    print(key, len(hits), hits[:6], hits[-6:], flush=True)


if "--probe" in args:
    for key in CASES:
        probe(key)


def rules():
    loop = r"""
int main(){
 for(int hz:{30,60,120})for(int fire:{86,100,112,123}) {
    AEidolonCharacter k;
    AEidolonArenaEnemy e;
    hero=&k;
    k.scene.enemies={&e};
    double initial=(fire==100?140.:fire==123?125.:130.);
    e.where={initial,0};
    float dt=1.f/hz;
    e.Tick(dt);
    assert(e.bWindingUp);
    // Drive the launch from the tick of damage resolution, even if windup rounds up.
    float w=e.Windup;
    int delay=0;
    while(w>0){w-=dt;delay++;}
    int launch=delay+int(std::round((fire-97)*hz/60.));
    double last=0,advance=0;
    int first=0,finish=0,rearm=0;
    for(int t=1;t<=delay+3*hz;t++){
        double time=std::max(0,t-launch)/double(hz),land=2./9.8;
        double u=std::max(0.,1.-(time-land)/.25);
        double y=time<land?850*time:850*land+850*.25*(1-u*u*u)/3;
        e.where.X+=y-last;
        last=y;
        k.tick(dt);
        double previous=e.where.X;
        e.Tick(dt);
        double step=previous-e.where.X;
        assert(step>=0 && step<=180.*dt+0.0001);
        if(step>1e-6){
            if(!first)first=t-delay;
            finish=t-delay;
            advance+=step;
        }
        if(t==delay){
            assert(!e.bWindingUp&&e.AttackCooldown>0.f);
            assert(k.attempts==(fire==86?0:1));
        }
        if(t==launch){
            k.Dodge();
            assert(k.launch&&k.Stamina==75.f);
        }
        if(t>delay&&e.bWindingUp){rearm=t-delay;break;}
    }
    assert(k.Health==(fire==86?100.f:88.f));
    assert(rearm>finish && first>0 && rearm>=1.25*hz && std::abs(e.where.X-140)<.0001);
    assert(std::abs(initial+last-advance-140.)<.0001);
    printf("%d %d %d %d %d %d %.5f %d\n",hz,fire,delay,first,finish,rearm,advance,k.attempts);
 }
}
"""
    (W / "CoreMinimal.h").write_text("#pragma once\n")
    (W / "follow.cpp").write_text(inputs() + loop)
    subprocess.run(["g++", "-std=c++17", "follow.cpp", "-o", "follow"], cwd=W, check=True)
    data = subprocess.check_output([str(W / "follow")], cwd=W, text=True)
    result = []
    for line in data.splitlines():
        hz, fire, delay, first, finish, rearm, advance, hits = map(float, line.split())
        key = next(k for k, (_, f, _) in CASES.items() if f == fire)
        _, ext, start, end = b.trajectory(key)
        assert abs(100 * ext[end] - advance) < 0.001
        if hz == 60:
            assert (
                first == start - 96 and finish == end - 97 and rearm in (finish + 1, finish + 2)
            ), (key, start, end, line)
        result.append(
            dict(
                key=key,
                hz=int(hz),
                windup_ticks=int(delay),
                first_step=int(first),
                last_step=int(finish),
                next_warning=int(rearm),
                advance_cm=advance,
                damage_attempts=int(hits),
            )
        )
    assert len(result) == 12
    return result


if "--rules" in args:
    print(rules())


def assemble():
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    s, r, e = v.read(H / "studio.blend")
    data = dict(source=SHA, cpp=rules(), pairs={})
    names = list(p["names"])
    hand = names.index("Hand.R")
    bind = np.array(r.data.bones["Hand.R"].matrix_local)
    for key, (d, fire, turn) in CASES.items():
        rec = {name: read(name + key) for name in ["skin", "pair", "gait"]}
        z = rec["pair"]
        assert not z["self"] and not z["pairs"] and not z["sword_hits"]
        assert z["reopen"] < 5e-6 and z["drift_mm"] < 0.005
        assert z["min_support"] >= 3 and z["stance_mm"] < 0.5 and z["raw_stance_mm"] > 500
        assert z["exit_mm"] > 600
        if key == "Mancato":
            assert z["margin_y_at_97_mm"] > 1200 and z["tooth_mm"] is None
        else:
            assert z["at"] == 97 and 0 < z["tooth_mm"] < 0.31
        assert rec["gait"]["drift_mm"] < 0.50 and rec["gait"]["min_z_mm"] > -0.09
        skin = rec["skin"]
        assert (
            not skin["blade"]
            and not skin["fixed_hand"]
            and skin["extent"][0] > 0.46
            and skin["socket_error"] < 5e-6
        )
        path, dist, start, end = b.trajectory(key)
        rec.update(first=start + 1, end=end, turn=turn)
        i = 4 * (fire - START)
        for side in "AB":
            x = p[side + key]
            assert x.shape == (4 * (end - START) + 1, 70, 4, 4)
            assert np.max(abs(x[::4, 0, 1, 3] - path[START : end + 1])) < 5e-6
            peak = lambda points: 1000 * np.linalg.norm(np.diff(points, axis=0), axis=-1).max()
            rec[side] = dict(
                wrist_step_mm=peak((x[:, hand] @ bind)[:, :3, 3]),
                tip_step_mm=peak(x[:, -1, :3, 3] + 0.91 * x[:, -1, :3, 2]),
                prefix_error=abs(x[:i] - p["A" + key][:i]).max(),
                suffix_error=abs(x[i + 48 :, :47] - p["A" + key][i + 48 :, :47]).max(),
            )
            assert rec[side]["prefix_error"] < 5e-6 and rec[side]["suffix_error"] < 5e-6
        print(key, rec["A"], rec["B"], flush=True)
        assert (
            rec["B"]["tip_step_mm"] < 140
            and rec["B"]["tip_step_mm"] < 0.24 * rec["A"]["tip_step_mm"]
        )
        assert rec["B"]["wrist_step_mm"] < 95
        data["pairs"][key] = rec
    (H / "proof/checks.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if "--assemble" in args:
    assemble()
