"""Verifica della coppia sulla timeline comune a 60 Hz."""

import sys, json, subprocess
from pathlib import Path
import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, heavy, frame, glb, CASES, START, END

args = sys.argv
sys.argv = [args[0], args[-1]]
sys.modules["build"] = heavy
from Heavy import verify as hv
from Heavy.verify import v, model, get, tree, polys, world, trimmed

sys.modules["build"] = b
sys.argv = args
SHA = glb.digest(H / "studio.blend")


def save(key, data):
    print(key, data, flush=True)
    (W / (key + ".json")).write_text(json.dumps(dict(source=SHA, tests=data)))


def read(key):
    d = json.loads((W / (key + ".json")).read_text())
    assert d["source"] == SHA
    return d["tests"]


def blade(key, side):
    s, r, e = v.read(H / "studio.blend")
    b.place(s, key, side)
    C = s.objects["Crawler"]
    V, T, parts = model(s)
    p, t = parts["Blade"]
    tri = polys(C)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != C
    graph = bpy.context.evaluated_depsgraph_get()
    hits = []
    gap = 0.011
    when = None
    count = 0
    fire = CASES[key][2]

    def sample(f, all_parts=False):
        nonlocal gap, when, count
        frame(s, f)
        if not s.objects["Bersaglio"].scale.x:
            return
        m = np.array(s.objects["Valdris"].matrix_world)
        z = get(C, graph)
        count += 1
        if all_parts:
            x = world(V, m)
            small = trimmed(z, tri, x.min(0), x.max(0))
            if small and tree(x, T).overlap(small):
                hits.append(float(f))
        hit, val = hv.distance(world(p, m), t, z, tri, min(0.011, gap + 0.0001))
        if hit:
            hits.append(float(f))
        if val < gap:
            gap = val
            when = float(f)

    for i in range(START * 2, END * 2 + 1):
        sample(i / 2, True)
    if key not in ("Letale", "Rifiuto"):
        for i in range(1000, 1901, 2):
            if i % 50:
                sample(fire + i / 100)
        if when:
            center = round(when * 1000)
            for i in range(center - 32, center + 33):
                if i % 20:
                    sample(i / 1000)
    save(
        "blade" + side + key,
        dict(
            count=count,
            intersections=len(set(hits)),
            window=[min(hits), max(hits)] if hits else [],
            gap=1000 * gap if when else None,
            at=when,
        ),
    )


if "--blade" in args:
    for side in args[-2]:
        for key in CASES:
            blade(key, side)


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
                arr.append(hv.pose(r, e, s))
            p[side + key] = np.array(arr)
    np.savez(W / "pair.npz", **p)


if "--cache" in args:
    cache()


def exchange(key):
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
    fire = CASES[key][2]
    frames = set(range(START * 4, END * 4 + 1))
    for ix in sorted({i * 2 for i in frames} | set(range(92 * 8, 102 * 8 + 1))):
        f = ix / 8
        frame(s, f)
        M = hv.pose(r, e, s)
        if ix % 2 == 0:
            source_error = max(source_error, np.max(abs(cache["B" + key][ix // 2 - START * 4] - M)))
        grips.append(np.linalg.inv(M[-1]) @ M[hand])
        if key == "Letale" and f >= fire:
            assert np.max(abs(M[47:69, :3, :3])) == 0
            continue
        z = get(C, graph)
        if ix % 2 == 0:
            feet.append(z[ids])
        if f <= fire + 14:
            h = z[head]
            for j, (ids2, T) in enumerate(limbs):
                patch = trimmed(z[ids2], T, h.min(0), h.max(0))
                if patch and patch.overlap(tree(h, headtri)):
                    head_hits.append([f, j])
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
    stance = feet[:, :, :, 2].min(2) < 0.0005
    slip = 0.0
    for leg in range(6):
        for start, end in np.flatnonzero(np.diff(np.r_[False, stance[:, leg], False])).reshape(
            -1, 2
        ):
            run = feet[start:end, leg, :, :2] - feet[start, leg, :, :2]
            slip = max(slip, 1000 * np.linalg.norm(run, axis=2).max())
    save(
        "pair" + key,
        dict(
            pairs=coll,
            self=head_hits,
            tooth_mm=gap[0] * 1000 if gap[1] else None,
            at=gap[1],
            exit_mm=1000 * separation,
            stance_mm=slip,
            min_support=int(stance.sum(1).min()),
            reopen=source_error,
            drift_mm=1000 * np.linalg.norm((np.array(grips) - grips[0])[:, :3, 3], axis=1).max(),
        ),
    )


if "--exchange" in args:
    for key in args[args.index("--exchange") + 1 : -1]:
        exchange(key)


def skin(key):
    import types

    s, r, e = v.read(b.STUDY)
    # F97–172 is the same B_Hit in all five nonlethal cases.
    # A full test on Avvio, separate checks of each distinct entrance.
    first = START
    last = END if key == "Avvio" else 97 if key != "Letale" else 106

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


def harness():
    # Keep both production damage routines and both checks of reach, simulating only the engine API.
    cpp = hv.CPP.split("int main()")[0]
    cpp = cpp.replace(
        " double X=",
        """ double Size2D()const{return sqrt(SizeSquared2D());}
 FVector operator*(double k)const{return {X*k,Y*k,Z*k};}
 double X=""",
    )
    cpp = cpp.replace(
        "struct AEidolonArenaEnemy{",
        """struct Scene;
struct Super {static void Tick(float){}};
struct AEidolonArenaEnemy:AActor{
 float Windup=0,WindupDuration=.55f,AttackCooldown=0,Recovery=1.25f,Reach=140.f,Speed=180.f,Damage=12.f;
 void Tick(float);
 Scene* GetWorld();
 void AddActorWorldOffset(FVector v,bool){where.X+=v.X;where.Y+=v.Y;}
""",
    ).replace("bWindingUp=true", "bWindingUp=false")
    cpp = cpp.replace("FHitResult{AEidolonArenaEnemy* actor", "FHitResult{AActor* actor")
    cpp = cpp.replace(
        " bool IsDefeated(){return dead;}",
        """ float Health=100;
 int attempts=0;
 struct Movement{ bool stopped=false;void DisableMovement(){stopped=true;} } movement;
 Movement* GetCharacterMovement(){return &movement;}
 bool IsDefeated(){return dead||Health<=0;}
 float TakeDamage(float,const FDamageEvent&,AController*,AActor*);""",
    )
    cpp = cpp.replace(
        " // METHODS",
        r"""
AEidolonCharacter* hero;
Scene* AEidolonArenaEnemy::GetWorld(){return hero->GetWorld();}
template<class T>T* Cast(T* p){return p;}
namespace UGameplayStatics{
 AEidolonCharacter* GetPlayerCharacter(AActor*,int){return hero;}
 void ApplyDamage(AEidolonCharacter* target,float d,AController* ac,AActor* c,void*){
   target->attempts++;target->TakeDamage(d,{},ac,c);
 }
}
// METHODS""",
    )
    for n, h in [
        ("Reach.h", "fce60a60f66ac7e819cb56359a44bd3f109775b1ab66cc10f533b598f965eb78"),
        ("Character.cpp", "2bbfd2a39bb5f17c26049f8ab5263766791d27356f18066f8e7a37bfc7b1f1dc"),
        ("Enemy.cpp", "e8c6a206f3ad0c924ee9e6a1702f8c5b533092ed28ef18f97e2ffbb72976387d"),
    ]:
        assert glb.digest(W / n) == h
    src = (W / "Character.cpp").read_text()
    npc = (W / "Enemy.cpp").read_text()
    methods = src[
        src.index("float AEidolonCharacter::TakeDamage(") : src.index(
            "void AEidolonCharacter::Dodge("
        )
    ]
    methods += npc[
        npc.index("void AEidolonArenaEnemy::Tick(") : npc.index(
            "void AEidolonArenaEnemy::OnLethalDamage("
        )
    ]
    tick = src[
        src.index("AttackCooldown = FMath::Max") : src.index("float AEidolonCharacter::TakeDamage(")
    ].strip()[:-1]
    return cpp.replace("// METHODS", methods).replace("// TIMER", tick)


def rules():
    loop = r"""
int main(){
 for(int hz:{30,60,120}){
    for(int test=0;test<10;test++){
        AEidolonCharacter k;
        AEidolonArenaEnemy e;
        hero=&k;
        k.scene.enemies={&e};
        int fire[]={0,4,6,2,14,4,16,24,28,30};
        double pos[]={140,125,130,130,135,130,130,130,130,130};
        double angle[]={0,0,12,-12,0,0,0,0,0,0};
        double theta=angle[test]*acos(-1)/180.;
        e.where={pos[test]*cos(theta),pos[test]*sin(theta)};
        if(test==4)e.Health=20.f;
        e.Tick(1.f/hz);
        assert(e.bWindingUp);
        int resolved=-1;
        for(int i=0;i<2*hz/3;i++){
            if(i==fire[test]*hz/60){
                if(test==5)k.Stamina=11.99f;
                if(test==6)k.scene.cover=true;
                auto time=e.Windup;
                k.LightAttack();
                assert(e.hits==int(test!=5&&test!=6));
                assert(e.dead==(test==4));
                assert(e.Windup==time&&e.bWindingUp);
                if(test==4)break;
                if(test==6)k.scene.cover=false;
                if(test==7)e.where.X=150;
                if(test==8)k.scene.cover=true;
                if(test==9)k.InvulnerableTime=.30f;
            }
            k.tick(1.f/hz);
            e.Tick(1.f/hz);
            if(!e.bWindingUp&&resolved==-1){resolved=i+1;assert(e.AttackCooldown==1.25f);}
        }
        assert(k.attempts==int(test!=4&&test!=7&&test!=8));
        assert(k.Health==((test!=4&&test<7)?88.f:100.f));
        assert(test==4?resolved==-1:fabs(resolved-.55*hz)<=1.00001);
        printf("%d %d %d %d %d %.1f\n",hz,test,e.hits,k.attempts,resolved,k.Health);
    }
 }
}
"""
    (W / "CoreMinimal.h").write_text("#pragma once\n")
    (W / "response.cpp").write_text(harness() + loop)
    subprocess.run(["g++", "-std=c++17", "response.cpp", "-o", "response"], cwd=W, check=True)
    data = subprocess.check_output([str(W / "response")], cwd=W, text=True)
    return [
        dict(zip(["hz", "test", "cuts", "bites", "resolve", "health"], map(float, line.split())))
        for line in data.splitlines()
    ]


if "--rules" in args:
    print(rules()[:2])


def regression():
    from scipy.spatial.transform import Rotation

    archive = np.load(W / "pair.npz")
    ns = list(archive["names"])
    unchanged = [ns.index(n) for n in ns[47:69] if n not in ("head", "jaw_1", "jaw_-1")]

    def step(track, n):
        rot = Rotation.from_matrix(track[:, ns.index(n), :3, :3])
        return (rot[1:] * rot[:-1].inv()).magnitude() * 180 / np.pi

    data = {}
    for key in CASES:
        A = archive["A" + key]
        B = archive["B" + key]
        if key == "Letale":

            def vanish(m):
                return START + np.flatnonzero(abs(m[:, 47, :3, :3]).max((1, 2)) < 1e-8)[0] / 4

            assert vanish(B) == 78 and vanish(A) == 92
            data[key] = dict(
                disappearance_A=vanish(A),
                disappearance_B=vanish(B),
                unchanged_hero=abs(A[:, :47] - B[:, :47]).max(),
            )
            continue
        if key == "Rifiuto":
            assert np.array_equal(A, B)
        trigger = 4 * (CASES[key][2] - START)
        delta = np.linalg.norm(
            B[:, ns.index("head"), :3, 3] - A[:, ns.index("head"), :3, 3], axis=1
        )
        mid = 4 * (97 - START)
        left, right = [ns.index("Foot." + k) for k in "LR"]
        wr = step(B, "Hand.R")
        head = step(B, "head")
        degrees = Rotation.from_matrix(A[:, 48, :3, :3]).inv() * Rotation.from_matrix(
            B[:, 48, :3, :3]
        )
        rec = dict(
            segment_deg=degrees.magnitude().max() * 180 / np.pi,
            head_offset_mm=1000 * delta.max(),
            body_and_legs=abs(A[:, unchanged] - B[:, unchanged]).max(),
            restored_mouth=abs(A[trigger + 13 * 4 :, 47:69] - B[trigger + 13 * 4 :, 47:69]).max(),
            foot_return=abs(B[0, [left, right]] - B[-1, [left, right]]).max(),
            hand_deg=wr.max(),
            wrist_at_bite=wr[mid - 1 : mid + 1].max(),
            head_deg=head.max(),
            hero_response=abs(B[mid:, :47] - archive["BAvvio"][mid:, :47]).max(),
        )
        assert (
            max(rec[k] for k in ("body_and_legs", "restored_mouth", "foot_return", "hero_response"))
            < 5e-6
        )
        assert rec["hand_deg"] < 5.6 and rec["wrist_at_bite"] < 0.25 and rec["head_deg"] < 2.5
        data[key] = rec
    return data


def assemble():
    data = dict(
        blender=bpy.app.version_string,
        source=SHA,
        contact={k: read("pair" + k) for k in CASES},
        blade={tag + k: read("blade" + tag + k) for tag in "AB" for k in CASES},
        skin={k: read("skin" + k) for k in CASES},
        regression=regression(),
        cpp=rules(),
    )
    assert len(data["cpp"]) == 30
    for key in CASES:
        c = data["contact"][key]
        sword = data["blade"]["B" + key]
        rec = data["skin"][key]
        assert not c["pairs"] and not c["self"] and c["reopen"] < 5e-6
        assert c["stance_mm"] < 0.5 and c["min_support"] >= 3 and c["drift_mm"] < 0.1
        assert not rec["blade"] and not rec["fixed_hand"] and rec["socket_error"] < 5e-6
        assert sword["intersections"] == 0
        if key not in ("Letale", "Rifiuto"):
            assert 0.12 < sword["gap"] < 0.7 and data["blade"]["A" + key]["gap"] is None
            assert 4 < data["regression"][key]["segment_deg"] < 9
        if key != "Letale":
            assert c["tooth_mm"] < 0.31 and c["at"] == 97 and c["exit_mm"] > 400
        else:
            assert c["tooth_mm"] is None
    (H / "proof/checks.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(data["regression"]["Avvio"], flush=True)


if "--assemble" in args:
    assemble()
