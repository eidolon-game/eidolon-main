"""Verifica della sconfitta in difesa e durante il passo di #235."""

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
    b.place(s, key, "A" if side == "Mix" else side)
    if side == "Mix":
        r.animation_data.action = bpy.data.actions["B_" + key]
    C = s.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()
    tri = polys(C)
    teeth = np.unique(tri[[p.material_index == 6 for p in C.data.polygons]])
    assert len(teeth) == 1056
    cache = np.load(W / "pair.npz")
    assert str(cache["sha"]) == SHA
    stream = cache[("A" if side == "Mix" else side) + key]
    if side == "Mix":
        actual = cache["B" + key]
        stream[:, :47] = actual[:, :47]
        stream[:, -1] = actual[:, -1]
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
            source_error = max(source_error, np.max(abs(stream[ix // 2 - START * 4] - M)))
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
        if f < 88 or f > 132:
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
    for key in ["Passo", "Opposto", "Guardia", "Esaurita"]:
        exchange(key)
    exchange("Passo", "A")


if "--mixed" in args:
    exchange("Passo", "Mix")


def skin(key):
    import types

    s, r, e = v.read(b.STUDY)
    first = START
    last = 156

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
    loop = r"""
int main(){
 for(int hz:{30,60,120})for(int kind=0;kind<4;kind++) for(int outcome=0;outcome<4;outcome++){
    AEidolonCharacter k;
    AEidolonArenaEnemy e;
    hero=&k;
    k.scene.enemies={&e};
    double initial=kind==0?140.:kind==1?125.:kind==2?117.:123.;
    e.where={initial,0};
    float dt=1.f/hz;
    float cost=kind==0?3.f:12.f;
    float stamina=kind==0?12.f:kind==1?11.99f:100.f;
    float hp=cost+(outcome==1?.01f:0);
    k.Health=hp;
    k.Stamina=stamina;
    if(kind<2)k.StartBlock();
    if(outcome==2)k.InvulnerableTime=1.f;
    if(outcome==3)k.scene.cover=true;
    e.Tick(dt);
    assert(e.bWindingUp);
    int delay=0;
    while(e.bWindingUp&&delay<hz){
        k.tick(dt);
        k.Stamina=stamina; // control stamina on the damage tick
        e.Tick(dt);
        ++delay;
    }
    assert(delay<hz&&k.attempts==(outcome==3?0:1));
    float expected=outcome>=2?hp:hp-cost;
    assert(std::abs(k.Health-expected)<1e-5);
    assert(k.Stamina==stamina-(kind==0&&outcome<2?12.f:0));
    if(!outcome){
        assert(k.IsDefeated()&&!k.bBlocking&&k.movement.stopped);
        k.Stamina=100;
        k.StartBlock();k.Dodge();k.LightAttack();k.HeavyAttack();
        assert(!k.bBlocking&&!k.launch&&e.hits==0&&k.Stamina==100);
        assert(k.TakeDamage(12,{},nullptr,&e)==0);
        auto saved=e.AttackCooldown;
        e.where.X+=10;
        for(int i=0;i<2*hz;i++)e.Tick(dt);
        assert(e.where.X==initial+10&&!e.bWindingUp&&e.AttackCooldown==saved&&k.attempts==1);
    }else{
        assert(!k.IsDefeated()&&!k.movement.stopped&&k.bBlocking==(kind<2));
    }
    printf("%d %d %d %d %d %.3f\n",hz,kind,outcome,delay,k.attempts,k.Health);
 }
}
"""
    (W / "CoreMinimal.h").write_text("#pragma once\n")
    (W / "loss.cpp").write_text(inputs() + loop)
    subprocess.run(["g++", "-std=c++17", "loss.cpp", "-o", "loss"], cwd=W, check=True)
    data = subprocess.check_output([str(W / "loss")], cwd=W, text=True)
    result = []
    for line in data.splitlines():
        hz, kind, outcome, delay, hits, hp = map(float, line.split())
        result.append(
            dict(
                key=list(CASES)[int(kind)],
                hz=int(hz),
                outcome=["defeat", "survive", "immune", "cover"][int(outcome)],
                windup_ticks=int(delay),
                hp=hp,
                attempts=int(hits),
            )
        )
    assert len(result) == 48
    return result


if "--rules" in args:
    print(rules())


def assemble():
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    s, r, e = v.read(H / "studio.blend")
    data = dict(
        source=SHA,
        cpp=rules(),
        pairs={},
        reference=read("pairAPasso"),
        interim=read("pairMixPasso"),
    )
    assert data["interim"]["pairs"] and data["reference"]["self"]
    ns = list(p["names"])
    iris = ns.index("Head")
    bind = np.array(r.data.bones["Head"].matrix_local)
    hip = np.array(r.data.bones["Pelvis"].matrix_local)
    i = 4 * (97 - START)
    for key in CASES:
        rec = {name: read(name + key) for name in ["skin", "pairB", "gait"]}
        z = rec["pairB"]
        assert not z["self"] and not z["pairs"] and not z["sword_hits"], key
        assert z["at"] == 97 and 0 < z["tooth_mm"] < 0.31 and z["exit_mm"] > 180
        assert z["reopen"] < 5e-6 and z["drift_mm"] < 0.005
        assert z["min_support"] >= 3 and z["stance_mm"] < 0.5
        assert rec["gait"]["drift_mm"] < 0.01 and rec["gait"]["min_z_mm"] > -0.03
        skin = rec["skin"]
        assert (
            not skin["blade"]
            and not skin["fixed_hand"]
            and skin["extent"][0] > 0.38
            and skin["socket_error"] < 5e-6
        )
        x = p["B" + key]
        ref = p["A" + key]
        assert x.shape == (433, 70, 4, 4)
        after = x[i:]
        assert abs(x[: i + 1, :47] - ref[: i + 1, :47]).max() < 5e-6
        assert abs(after[:, 0] - after[0, 0]).max() < 5e-6
        assert abs(ref[i:, :47] - ref[i, :47]).max() < 5e-6
        assert abs(after[-81:, :47] - after[-1, :47]).max() < 5e-6

        def delta(q):
            q = q[:, :, :3, :3]
            return np.rad2deg(np.arccos(np.clip(((q[1:] * q[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1)))

        def drop(n, bind):
            positions = after[:, n] @ bind
            return 1000 * (positions[0, 2, 3] - positions[-1, 2, 3])

        vtip = np.diff(after[:, -1, :3, 3] + 0.91 * after[:, -1, :3, 2], axis=0)
        rec["loss"] = dict(
            hip_drop_mm=drop(1, hip),
            head_drop_mm=drop(iris, bind),
            peak_tip_step_mm=1000 * np.linalg.norm(vtip, axis=1).max(),
            step_deg=delta(after[:, :47]).max(),
            enemy_return_deg=delta(after[:, 47:69]).max(),
            arrival_cm_s=24000 * abs(x[i, 0, 0, 3] - x[i - 1, 0, 0, 3]),
        )
        q = rec["loss"]
        print(key, q, flush=True)
        assert q["step_deg"] < 1.3 and q["peak_tip_step_mm"] < 20
        assert q["hip_drop_mm"] > 270 and q["head_drop_mm"] > 320
        assert q["enemy_return_deg"] < 7
        data["pairs"][key] = rec
    (H / "proof/checks.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if "--assemble" in args:
    assemble()
