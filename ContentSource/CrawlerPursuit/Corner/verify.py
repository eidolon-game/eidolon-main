"""Controlli della rincorsa con seconda schivata."""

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

from prior.verify import get, tree, polys, world, model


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
    save(
        "gait" + key,
        dict(
            min_z_mm=1000 * points[:, :, 2].min(),
            min_when=START + int(points[:, :, 2].argmin() // 194) / 16,
            drift_mm=peak,
            worst=worst,
        ),
    )


if "--gait" in args:
    for key in CASES:
        gait(key)


def exchange(key):
    END = b.trajectory(key)[3]
    s, r, e = v.read(b.STUDY)
    b.place(s, key)
    C = s.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()

    cache = np.load(W / "pair.npz")
    assert str(cache["sha"]) == SHA
    names = list(cache["names"])
    hand = names.index("Hand.R")
    get_label = lambda v: C.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
    groups = np.array([get_label(x) for x in C.data.vertices])
    tri = polys(C)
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
    body = [o for o in s.objects if o.type == "MESH" and o.find_armature() == r]
    verts, triangles, _ = model(s)
    normal, point = None, None
    if key == "Pietra":
        point, normal = map(np.array, b.wall(key))
    gap = 5000
    barrier = 5000
    when = 0
    wall_hero = 5000
    hits = []
    contact = []
    grips = []
    source_error = 0.0
    feet = []

    clear = 5000
    wallbox = s.objects["Ostacolo"]
    for i in range(START * 4, END * 4 + 1):
        f = i / 4
        frame(s, f)
        M = pose(r, e, s)
        source_error = max(source_error, np.max(abs(cache["B" + key][i - START * 4] - M)))
        grips.append(np.linalg.inv(M[-1]) @ M[hand])
        z = get(C, graph)
        feet.append(z[ids])
        ht = tree(z[head], headtri)
        other = []
        for j, (limb, t) in enumerate(limbs):
            lt = tree(z[limb], t)
            if lt.overlap(ht):
                hits.append([f, j, "head"])
            for k, old in enumerate(other):
                if lt.overlap(old):
                    hits.append([f, j, k])
            other.append(lt)
        blade = world(verts, M[-1])
        direction = np.array(r.matrix_world.translation) - np.array(e.matrix_world.translation)
        direction[2] = 0
        direction /= np.linalg.norm(direction)
        clear = min(clear, (blade @ direction).min() - (z @ direction).max())
        if point is not None:
            vtx = (point - z) @ normal
            if vtx.min() < barrier:
                barrier = vtx.min()
                when = f
                tip = z[vtx.argmin()]
                local = np.array(wallbox.matrix_world.inverted()) @ np.r_[tip, 1]
                contact = [float(x) for x in local[:3]]
        if i % 4 == 0 or point is not None:
            allpts = np.vstack([get(o, graph) for o in body])
            gap = min(gap, (allpts @ direction).min() - (z @ direction).max())
            if point is not None:
                slab = get(wallbox, graph)
                basis = np.vstack([normal, [normal[1], -normal[0], 0], np.eye(3)])
                cuts = slab @ basis.T
                for cloud in (allpts, blade):
                    test = cloud @ basis.T
                    wall_hero = min(
                        wall_hero,
                        max(np.max(cuts.min(0) - test.max(0)), np.max(test.min(0) - cuts.max(0))),
                    )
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

    A = raw_feet(cache["A" + key])
    rec = dict(
        A=drift(A),
        B=drift(feet),
        self=hits,
        body_bound_mm=1000 * gap,
        blade_bound_mm=1000 * clear,
        reopen=source_error,
        grip_mm=float(1000 * np.linalg.norm((np.array(grips) - grips[0])[:, :3, 3], axis=1).max()),
    )
    if point is not None:
        rec["wall"] = dict(
            mm=1000 * barrier, at=when, relative=contact, kael_bound_mm=1000 * wall_hero
        )
    save("pair" + key, rec)


if "--wall" in args:
    exchange("Pietra")
if "--pairs" in args:
    for key in reversed(CASES):
        exchange(key)


def rules():
    cpp = inputs().replace(
        "FVector GetActorLocation(){return {};}",
        "FVector here,input; FVector GetActorLocation(){return here;}",
    )
    cpp = cpp.replace(
        "namespace FMath{", "namespace FMath{ double Min(double a,double b){return std::min(a,b);}"
    )
    cpp = cpp.replace(
        "GetLastMovementInputVector(){return {-1,0,0};}",
        "GetLastMovementInputVector(){return input;}",
    )
    cpp = cpp.replace("d.X==-850&&d.Y==0", "(d-input*850).Size2D()<.0001")
    cpp = cpp.replace(
        "void AddActorWorldOffset(FVector v,bool){where.X+=v.X;where.Y+=v.Y;}",
        r"""
    bool blocked=false;
    int requests=0;
    void AddActorWorldOffset(FVector v,bool sweep){
     assert(sweep);
     if(blocked){ requests++; return; }
     where=where+v;
    }""",
    )
    # Start during the existing recovery and after the first launch has settled.
    cpp += r"""
int main(){
 int hz,delay,stop;
 double angle,x,y,u,v;
 while(scanf("%d %d %d %lf %lf %lf %lf %lf",&hz,&delay,&stop,&angle,&x,&y,&u,&v)==8){
    AEidolonCharacter k;
    AEidolonArenaEnemy e;
    hero=&k;
    k.scene.enemies={&e};
    k.here={x,y};
    k.input={-sin(angle),cos(angle)};
    k.Stamina=75;
    e.where={u,v};
    e.AttackCooldown=1.25f-47.f/60;
    float dt=1.f/hz;
    int last=0,rearm=0;
    double initial=(e.where-k.here).Size2D(),dist=0;
    for(int t=1;t<=hz*3;t++){
        k.tick(dt);
        if(t==delay){
            float old=k.Stamina;
            k.Dodge();
            assert(k.launch && k.Stamina==old-25);
            k.launch=false;
            k.Dodge();
            assert(!k.launch && k.Stamina==old-25);
        }
        double elapsed=std::max(0,t-delay)/double(hz),land=2./9.8;
        double a=std::max(0.,1.-(elapsed-land)/.25);
        double move=elapsed<land?850*elapsed:850*land+850*.25*(1-a*a*a)/3;
        k.here=FVector{x,y}+k.input*move;
        auto prev=e.where;
        e.blocked=stop>0&&t>stop;
        e.Tick(dt);
        double step=(e.where-prev).Size2D();
        dist=(e.where-k.here).Size2D();
        assert(step<=180*dt+.0001);
        if(step>1e-6)last=t;
        if(e.bWindingUp){rearm=t;break;}
    }
    assert(k.attempts==0&&k.Health==100);
    if(stop>0)assert(!rearm&&last==stop&&e.requests>0&&dist>140.);
    else assert((!rearm || rearm>last)&&std::abs(dist-140.)<.0001);
    printf("%.8f %.17g %.17g %.17g %d %d %d %.17g\n",initial,dist,e.where.X,e.where.Y,last,rearm,e.requests,(e.where-k.here).SizeSquared2D()-19600.);
 }
}
"""
    (W / "CoreMinimal.h").write_text("#pragma once\n")
    (W / "curve.cpp").write_text(cpp)
    subprocess.run(["g++", "-std=c++17", "curve.cpp", "-o", "curve"], cwd=W, check=True)
    data = []
    for key, (angle, fire, stop) in CASES.items():
        for offset in [0] if stop else [0, -0.1, 0.1, -100, 100, 1500, 3000]:
            for hz in (30, 60, 120):
                c, y, last, end = b.trajectory(key)
                command = int(0.5 + (fire - START) * hz / 60)
                limit = int(0.5 + (stop - START) * hz / 60) if stop else 0
                inp = [
                    hz,
                    command,
                    limit,
                    np.radians(angle),
                    *list(b.player(key, START)[0][:2] * 100),
                    *list(c[START, :2] * 100),
                ]
                inp[4] += offset
                inp[6] += offset
                answer = subprocess.check_output(
                    [str(W / "curve")], cwd=W, text=True, input=" ".join(map(str, inp)) + "\n"
                )
                initial, dist, x, y, finish, rearm, blocks, diff = map(float, answer.split())
                delta = np.linalg.norm(c[last, :2] * 100 - [x - offset, y])
                if hz == 60:
                    assert delta < 0.001 and finish + START == last, (key, answer, delta)
                data.append(
                    dict(
                        key=key,
                        offset_cm=offset,
                        hz=hz,
                        command=command,
                        start_cm=initial,
                        final_cm=dist,
                        last_step=int(finish),
                        warning=int(rearm),
                        blocked=int(blocks),
                        excess_sq_cm=diff,
                        difference_cm=delta,
                    )
                )
    return data


if "--rules" in args:
    result = rules()
    print(
        [
            (a["key"], a["hz"], a["warning"], a["excess_sq_cm"])
            for a in result
            if a["offset_cm"] == 0
        ]
    )
    print(
        [
            (
                hz,
                len([x for x in result if x["hz"] == hz and not x["warning"] and not x["blocked"]]),
            )
            for hz in [30, 60, 120]
        ]
    )


def between(key):
    # Re-evaluate the six support patches between animation samples after file reload.
    s, r, e = v.read(H / "studio.blend")
    b.place(s, key)
    C = s.objects["Crawler"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    pts = v.upper.coords(C)
    groups = np.array(
        [C.vertex_groups[max(p.groups, key=lambda g: g.weight).group].name for p in C.data.vertices]
    )
    order = [o.name for o in e.pose.bones]
    feet = [order.index("foot" + n) for n in b.TAGS]
    patches = np.stack([pts[(groups == "foot" + n) & (pts[:, 2] < 1e-4)] for n in b.TAGS])
    offsets = v.inv(e)
    track = []
    for i in range(START * 16, b.trajectory(key)[3] * 16 + 1):
        frame(s, i / 16)
        track.append(np.array(e.matrix_world) @ v.mat(e) @ offsets)
    M = np.array(track)
    P = M[:, feet]
    z = np.einsum("flij,lvj->flvi", P[:, :, :3, :3], patches) + P[:, :, None, :3, 3]
    stance = z[:, :, :, 2].min(2) < 0.0005
    slip = 0.0
    for leg in range(6):
        for start, end in np.flatnonzero(np.diff(np.r_[False, stance[:, leg], False])).reshape(
            -1, 2
        ):
            slip = max(
                slip,
                float(
                    np.linalg.norm(z[start:end, leg, :, :2] - z[start, leg, :, :2], axis=2).max()
                ),
            )
    ang = np.rad2deg(
        np.arccos(np.clip(((M[1:, :, :3, :3] * M[:-1, :, :3, :3]).sum((2, 3)) - 1) * 0.5, -1, 1))
    )
    i, j = np.unravel_index(ang.argmax(), ang.shape)
    save(
        "between" + key,
        dict(
            support=int(stance.sum(1).min()),
            slip_mm=1000 * slip,
            min_z_mm=float(1000 * z[:, :, :, 2].min()),
            max_deg=ang.max(),
            at=START + i / 16,
            name=order[j],
            change=abs(np.diff(ang, axis=0)).max(),
        ),
    )


if "--between" in args:
    for key in CASES:
        between(key)


def assemble():
    cpp = rules()
    assert len(cpp) == 66
    free = [t for t in cpp if t["key"] != "Pietra"]
    failures = [t for t in free if not t["warning"]]
    assert all(abs(t["final_cm"] - 140) < 0.0001 and abs(t["excess_sq_cm"]) < 1e-8 for t in free)
    by_rate = {str(hz): sum(t["hz"] == hz for t in failures) for hz in (30, 60, 120)}
    data = dict(
        blender=bpy.app.version_string, source=SHA, cpp=cpp, no_warning_after_3s=by_rate, cases={}
    )
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    for key in CASES:
        C = read("pair" + key)
        S = read("skin" + key)
        F = read("gait" + key)
        G = read("between" + key)
        assert not C["self"] and C["reopen"] < 5e-6 and C["grip_mm"] < 0.005
        assert C["A"][0] > 70 and C["B"][0] < 0.001 and C["B"][1] >= 3
        assert min(C["body_bound_mm"], C["blade_bound_mm"]) > 500
        assert (
            G["support"] >= 3
            and G["slip_mm"] < 0.05
            and G["min_z_mm"] > -0.08
            and G["max_deg"] < 2
            and G["change"] < 0.65
        )
        assert F["drift_mm"] < 0.55 and F["min_z_mm"] > -0.5
        assert not S["blade"] and not S["fixed_hand"] and S["socket_error"] < 5e-6
        if key == "Pietra":
            obs = C["wall"]
            assert 0.1 < obs["mm"] < 0.5 and obs["at"] == 187 and obs["kael_bound_mm"] > 200
            assert abs(obs["relative"][0]) < 1 and abs(obs["relative"][2]) < 1
        m, z = p["A" + key], p["B" + key]
        assert np.array_equal(m[:, :47], z[:, :47]) and np.array_equal(m[:, -1], z[:, -1])
        c, y, last, end = b.trajectory(key)
        stats = {}
        for side, M in [("A", m), ("B", z)]:
            q = M[:, 47:69, :3, :3]
            ang = np.rad2deg(np.arccos(np.clip(((q[1:] * q[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1)))
            stats[side] = dict(step_deg=ang.max(), change_deg=abs(np.diff(ang, axis=0)).max())
        assert np.max(abs(z[-1, 47:69] - z[-34, 47:69])) < 5e-6
        rec = dict(
            pair=C,
            skin=S,
            sole=F,
            between=G,
            angle_240=stats,
            final_yaw=float(np.degrees(y[last]) - 180),
            stop=last,
            gap_cm=float(100 * np.linalg.norm(c[last] - b.player(key, last)[0])),
        )
        data["cases"][key] = rec
    (H / "proof/checks.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print("Casi senza preavviso", by_rate, flush=True)


if "--assemble" in args:
    assemble()
