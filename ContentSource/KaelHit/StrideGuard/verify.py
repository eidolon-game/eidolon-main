"""Verifica del morso non letale in difesa e durante il passo di #235."""

import sys, json, subprocess
from pathlib import Path
import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, frame, CASES, glb, START, END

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
            for i in range(START * 4, END * 4 + 1):
                frame(s, i / 4)
                arr.append(pose(r, e, s))
            p[side + key] = np.array(arr)
    np.savez(W / "pair.npz", **p)


if "--cache" in args:
    cache()


def exchange(key, side="B"):
    s, r, e = v.read(b.STUDY)
    b.place(s, key, side)
    C = s.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()
    tri = polys(C)
    teeth = np.unique(tri[[p.material_index == 6 for p in C.data.polygons]])
    assert len(teeth) == 1056
    cache = np.load(W / "pair.npz")
    assert str(cache["sha"]) == SHA
    stream = cache[side + key]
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
    instants = (
        {i * 16 for i in frames}
        | set(range(80 * 64, 102 * 64 + 1, 8))
        | set(range(96 * 64 + 32, 97 * 64 + 33))
    )
    miss = 1e9
    for tick in sorted(instants):
        f = tick / 64
        ix = tick // 8
        frame(s, f)
        M = pose(r, e, s)
        if tick % 16 == 0:
            source_error = max(source_error, np.max(abs(stream[ix // 2 - START * 4] - M)))
        grips.append(np.linalg.inv(M[-1]) @ M[hand])

        z = get(C, graph)
        if tick % 16 == 0:
            feet.append(z[ids])
        h = z[head]
        for j, (ids2, T) in enumerate(limbs):
            patch = trimmed(z[ids2], T, h.min(0), h.max(0))
            if patch and patch.overlap(tree(h, headtri)):
                head_hits.append([f, j])
        if tick % 16 == 0:
            blade = world(verts, M[-1])
            patch = trimmed(z, tri, blade.min(0), blade.max(0))
            if patch and patch.overlap(tree(blade, triangles)):
                sword_hits.append(f)
        if f == 97:
            if key == "Fuori":
                for o, t in shoes:
                    mesh = tree(get(o, graph), t)
                    miss = min(miss, min(mesh.find_nearest(pt)[3] for pt in z[teeth]))
            contact_gap = min(get(o, graph)[:, 1].min() for o, t in shoes) - z[:, 1].max()
        if f < 80 or f > 132:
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

    assert np.max(abs(raw_feet(stream) - feet)) < 1e-5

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

    save(
        "pair" + side + key,
        dict(
            pairs=coll,
            self=head_hits,
            tooth_mm=gap[0] * 1000 if gap[1] else None,
            at=gap[1],
            miss_mm=miss * 1000 if key == "Fuori" else None,
            exit_mm=1000 * separation,
            stance_mm=slip,
            min_support=minimum,
            sword_hits=sword_hits,
            margin_y_at_97_mm=1000 * contact_gap,
            reopen=source_error,
            drift_mm=1000 * np.linalg.norm((np.array(grips) - grips[0])[:, :3, 3], axis=1).max(),
        ),
    )


if "--exchange" in args:
    for key in CASES:
        for side in "BA":
            if "--one" not in args or side + key in args:
                exchange(key, side)


def skin(key):
    import types

    s, r, e = v.read(b.STUDY)
    first = START
    last = END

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
    s, r, e = v.read(b.STUDY)
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != sole
    graph = bpy.context.evaluated_depsgraph_get()
    ids = np.flatnonzero(abs(v.upper.coords(sole)[:, 2]) < 1e-5)
    assert len(ids) == 194
    b.place(s, key)
    points = []
    for i in range(START * 8, END * 8 + 1):
        frame(s, i / 8)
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
                worst = [start / 8 + START, end / 8 + START]
    save("gait" + key, dict(min_z_mm=1000 * points[:, :, 2].min(), drift_mm=peak, worst=worst))


if "--gait" in args:
    for key in CASES:
        gait(key)


def rules():
    # Feed the exact Blender centre samples to the isolated production methods.
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    src = inputs().replace(
        "FVector GetActorLocation(){return {};}",
        "FVector position; FVector GetActorLocation(){return position;}",
    )
    src += r"""
int main(){
    int hz, id, trial;
    double y;
    while(scanf("%d %d %d %lf",&hz,&id,&trial,&y)==4){
        AEidolonCharacter k;
        AEidolonArenaEnemy e;
        hero=&k;
        k.scene.enemies={&e};
        k.scene.cover=trial==2;
        if(trial==3) k.InvulnerableTime=1.f;
        e.where={0,y};
        int resolve=0, guard=0;
        double reach=0,damage=-1;
        float dt=1.f/hz;
        const int stop=id==2?80:127;
        const int begin=id==1?95:66;
        int moves=0;
        for(int j=0;j<=hz*3/2;++j){
            assert(scanf("%lf %lf",&k.position.X,&k.position.Y)==2);
            float f=64+60.f*j/hz;
            k.tick(dt);
            if(f>=begin&&f<stop&&!k.bBlocking)k.StartBlock();
            if(f>=stop&&k.bBlocking)k.EndBlock();
            bool winding=e.bWindingUp;
            FVector previous=e.where;
            float stamina=trial==1?11.99f:12.f;
            if(winding)k.Stamina=stamina;
            e.Tick(dt);
            if(j==0)assert(e.bWindingUp);
            if(winding&&!e.bWindingUp){
                assert(!resolve);
                resolve=j;
                reach=(e.where-k.position).Size2D();
                guard=k.bBlocking;
                bool hit=id!=3&&trial<=1;
                damage=hit?((guard&&trial==0)?3:12):0;
                assert(k.Health==100-damage&&k.attempts==((id!=3&&trial!=2)?1:0));
                assert(k.Stamina==stamina-(damage==3?12:0));
                assert(e.AttackCooldown==1.25f && !k.movement.stopped);
            }
            double d=(previous-e.where).Size2D();
            if(d>1e-5){
                assert(id==3&&j>resolve&&d<=180.*dt+.0001);
                moves++;
            }
        }
        assert(resolve>0 && !k.bBlocking && !e.bWindingUp && k.Health==100-damage);
        assert((moves>0)==(id==3));
        if(id==3)assert(std::abs((e.where-k.position).Size2D()-140)<.001);
        printf("%d %d %d %d %d %.5f %.1f %d %.9f %.9f\n",hz,id,trial,resolve,guard,reach,damage,moves,e.where.X,e.where.Y);
    }
}
"""
    (W / "CoreMinimal.h").write_text("#pragma once\n")
    (W / "motion.cpp").write_text(src)
    subprocess.run(["g++", "-std=c++17", "motion.cpp", "-o", "motion"], cwd=W, check=True)
    s, r, e = v.read(H / "studio.blend")
    tests = []
    final = {}
    for idx, key in enumerate(CASES):
        b.place(s, key)
        frame(s, 64)
        d = 100 * s.objects["Bersaglio"].matrix_world.translation.y
        frame(s, 154)
        final[key] = 100 * np.array(s.objects["Bersaglio"].matrix_world.translation[:2])
        for hz in [30, 60, 120]:
            for trial in range(4):
                tests.append(f"{hz} {idx} {trial} {d}")
                for x, y in p["B" + key][: 361 : 240 // hz, 0, :2, 3]:
                    tests.append(f"{x * 100} {y * 100}")
    out = subprocess.check_output([str(W / "motion")], input="\n".join(tests), text=True)
    report = []
    for line in out.splitlines():
        hz, idx, trial, tick, guard, reach, dmg, moves, x, y = map(float, line.split())
        key = list(CASES)[int(idx)]
        error = np.linalg.norm(final[key] - [x, y]) * 10
        if hz == 60:
            assert error < 0.002, (error, key)
        report.append(
            dict(
                case=key,
                hz=int(hz),
                condition=["12", "11.99", "cover", "immune"][int(trial)],
                resolve_tick=int(tick),
                blocking=bool(guard),
                reach_cm=reach,
                damage=dmg,
                pursuit_steps=int(moves),
                enemy_end_vs_60_mm=error,
            )
        )
    assert len(report) == 48
    return report


def retained():
    # Compare against the earlier rig after removing the shared half turn.
    stream = np.load(W / "pair.npz")
    assert str(stream["sha"]) == SHA
    path = H.parent / "Moving" / "studio.blend"
    assert glb.digest(path) == "4cdddc98f62df61ec639fc477148844d96549333a59bac37ebe57c612f0655dc"
    s, r, e = v.read(path)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    names = list(stream["names"])
    tracked = ["Root", "Pelvis"] + [
        bone + "." + side for side in "LR" for bone in ("Thigh", "Shin", "Foot")
    ]
    ids = [names.index(n) for n in tracked]
    source = [list(r.pose.bones.keys()).index(n) for n in tracked]
    inv = v.inv(r)
    result = {}
    for key, (idx, *_) in CASES.items():
        r.animation_data.action = bpy.data.actions["Step" + str(idx)]
        r.parent.animation_data.action = bpy.data.actions["Move" + str(idx)]
        frame(s, 97)
        transform = np.diag([-1.0, -1.0, 1.0, 1.0])
        transform[1, 3] = r.parent.location.y
        vals = []
        for f in b.T:
            frame(s, f)
            matrix = np.array(r.matrix_world) @ v.mat(r) @ inv
            vals.append((transform @ matrix)[source])
        err = max(np.max(abs(np.array(vals) - stream[side + key][:, ids])) for side in "AB")
        print(key, err, flush=True)
        assert err < 0.000005
        result[key] = err
    return result


if "--rules" in args:
    print(rules()[:4])
if "--retained" in args:
    retained()


def gap_at_resolution():
    s, r, e = v.read(b.STUDY)
    C = s.objects["Crawler"]
    enamel = np.unique(polys(C)[[p.material_index == 6 for p in C.data.polygons]])
    graph = bpy.context.evaluated_depsgraph_get()
    out = {}
    for key in CASES:
        b.place(s, key)
        frame(s, 97)
        points = get(C, graph)[enamel]
        nearest = np.inf
        surface = None
        for o in s.objects:
            if o.type != "MESH" or o.find_armature() != r:
                continue
            verts = get(o, graph)
            if verts[:, 2].min() > 0.55:
                continue
            mesh = tree(verts, polys(o))
            d = min(mesh.find_nearest(v)[3] for v in points)
            if d < nearest:
                nearest = d
                surface = o.name
        out[key] = dict(surface=surface, mm=nearest * 1000)
        print(key, out[key], flush=True)
    return out


def assemble():
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    names = list(p["names"])
    s, r, e = v.read(H / "studio.blend")
    wrist = np.array([r.data.bones["Hand." + side].matrix_local for side in "LR"])
    hands = [names.index("Hand." + side) for side in "LR"]
    data = dict(
        studio_sha256=SHA, cpp=rules(), lower_body=retained(), at_f97=gap_at_resolution(), cases={}
    )
    for key, (idx, ang, begin, end, hit) in CASES.items():
        rec = {name: read(name + key) for name in ["skin", "pairB", "pairA", "gait"]}
        z = rec["pairB"]
        assert not z["self"] and not z["pairs"] and not z["sword_hits"], key
        assert z["reopen"] < 5e-6 and z["drift_mm"] < 0.005
        assert z["min_support"] >= 3 and z["stance_mm"] < 0.5
        assert z["exit_mm"] > 180
        gap = data["at_f97"][key]["mm"]
        if hit:
            assert abs(z["at"] - 97) < 0.25 and 0 < z["tooth_mm"] < 0.31 and 0 < gap < 0.31
        else:
            assert z["miss_mm"] > 100 and gap > 100 and rec["pairA"]["stance_mm"] > 100
        assert rec["gait"]["drift_mm"] < 0.01 and rec["gait"]["min_z_mm"] > -0.03
        skin = rec["skin"]
        assert (
            not skin["blade"]
            and not skin["fixed_hand"]
            and skin["extent"][0] > 0.38
            and skin["socket_error"] < 5e-6
        )
        before = p["A" + key]
        after = p["B" + key]
        assert after.shape == (433, 70, 4, 4)
        assert (
            np.max(abs(before[: (begin - 64) * 4, :47] - after[: (begin - 64) * 4, :47])) < 0.000005
        )
        assert np.max(abs(after[-25:, :47] - before[-25:, :47])) < 0.000005

        def delta(q):
            q = q[:, :, :3, :3]
            return np.rad2deg(np.arccos(np.clip(((q[1:] * q[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1)))

        def step(q):
            return 1000 * np.linalg.norm(np.diff(q, axis=0), axis=-1).max()

        for side, x in [("A", before), ("B", after)]:
            rec[side] = dict(
                peak_tip_step_mm=step(x[:, -1, :3, 3] + 0.91 * x[:, -1, :3, 2]),
                wrist_mm=step((x[:, hands] @ wrist)[:, :, :3, 3]),
                player_deg=delta(x[:, :47]).max(),
                monster_deg=delta(x[:, 47:69]).max(),
                head_crossings=len(set(f for f, j in rec["pair" + side]["self"])),
                arrival_cm_s=12000 * np.linalg.norm(x[133, 0, :2, 3] - x[131, 0, :2, 3]),
            )
        q = rec["B"]
        print(key, rec["A"], q, flush=True)
        assert q["player_deg"] < 3.1 and q["peak_tip_step_mm"] < 45 and q["monster_deg"] < 7
        assert q["wrist_mm"] < rec["A"]["wrist_mm"] and q["arrival_cm_s"] > 5
        data["cases"][key] = rec
    (H / "proof/checks.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )


if "--assemble" in args:
    assemble()
