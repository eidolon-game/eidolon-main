"""Verifica in Blender. Le prove isolate di C++ non sono test del motore."""

import sys, json, subprocess
from pathlib import Path
import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, a, frame, glb, CASES, END

# Import the unchanged review helpers with their own build module and CLI disabled.
sys.modules["build"] = a
args = sys.argv
sys.argv = [args[0], args[-1]]
from Armed import verify as v
from Armed.verify import model, get, tree, polys, world, trimmed, mat, inv

sys.argv = args
sys.modules["build"] = b
SHA = glb.digest(H / "studio.blend")


def save(key, data):
    print(key, data, flush=True)
    (W / (key + ".json")).write_text(json.dumps(dict(source=SHA, tests=data)))


def read(key):
    d = json.loads((W / (key + ".json")).read_text())
    assert d["source"] == SHA
    return d["tests"]


def distance(p, q, z, faces, limit):
    lo, hi = p.min(0), p.max(0)
    if (z.max(0) < lo - limit).any() or (z.min(0) > hi + limit).any():
        return False, limit
    patch = trimmed(z, faces, lo - limit, hi + limit)
    if not patch:
        return False, limit
    tool = tree(p, q)
    if tool.overlap(patch):
        return True, 0.0
    best = limit
    for x in z[((z >= lo - limit) & (z <= hi + limit)).all(1)]:
        hit = tool.find_nearest(x, best)[-1]
        if hit is not None:
            best = min(best, hit)
    for x in p[p[:, 2] < z[:, 2].max() + best]:
        hit = patch.find_nearest(x, best)[-1]
        if hit is not None:
            best = min(best, hit)
    return False, best


def contact(key, side):
    s, r, e = v.read(H / "studio.blend")
    b.place(s, key, side)
    C = s.objects["Crawler"]
    parts = model(s)[2]
    blade, t = parts["Blade"]
    tri = polys(C)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != C
    graph = bpy.context.evaluated_depsgraph_get()
    hits = []
    gap = 0.011
    when = None
    count = 0
    bound = 999.0

    def sample(f):
        nonlocal gap, when, count, bound
        frame(s, f)
        m = np.array(s.objects["Valdris"].matrix_world)
        p = world(blade, m)
        z = get(C, graph)
        d = np.maximum(0, np.maximum(z.min(0) - p.max(0), p.min(0) - z.max(0)))
        bound = min(bound, np.linalg.norm(d))
        count += 1
        hit, val = distance(p, t, z, tri, min(0.011, gap + 0.0001))
        if hit:
            hits.append(float(f))
        if val < gap:
            gap = val
            when = float(f)

    for i in range(END * 4 + 1):
        sample(i / 4)
    if key != "Vuoto":
        for i in range(2350, 3251):
            if i % 25:
                sample(i / 100)
        if when:
            center = round(when * 1000)
            for i in range(center - 22, center + 23):
                if i % 10:
                    sample(i / 1000)
    f0, yaw, d, el = CASES[key]

    def at(f):
        frame(s, f)
        return float(s.objects["Bersaglio"].location.length)

    result = dict(
        samples=count,
        intersections=len(hits),
        first_last=([min(hits), max(hits)] if hits else []),
        lower_bound_mm=1000 * bound,
        gap_mm=1000 * gap if when else None,
        at_frame=when,
        start_m=at(0),
        reach_m=at(when) if when else None,
        yaw=yaw,
        offset_deg=el if side == "B" else 0.0,
    )
    save(side + key, result)


if "--contact" in args:
    for side in args[-2]:
        for key in args[args.index("--contact") + 1 : -2]:
            contact(key, side)


def body(key, side):
    s, r, e = v.read(b.STUDY)
    # Reuse the full weapon / skin and hand / clothing test of #244 at twice display rate.
    import types

    def select(scene, name, label):
        b.place(scene, name, label)

    check = types.FunctionType(
        v.inspect.__code__,
        dict(
            v.inspect.__globals__,
            s=s,
            r=r,
            END={key: END},
            b=types.SimpleNamespace(place=select, socket=a.socket),
        ),
        argdefs=(2,),
    )
    rec = check(key, side)
    v.upper.ref.END = END
    checks = v.upper.hits(s, r, step=4)
    rec["self_120hz"] = dict(pairs=len(checks["pairs"]), overlap=checks["intersections"])
    save("body" + side + key, rec)


if "--skin" in args:
    for label in args[args.index("--skin") + 1 : -1]:
        body(label[1:], label[0])


def pose(r, e, s):
    return np.concatenate(
        [
            mat(r) @ inv(r),
            np.array(e.matrix_world) @ mat(e) @ inv(e),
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
            for i in range(END * 4 + 1):
                frame(s, i / 4)
                arr.append(pose(r, e, s))
            p[side + key] = np.array(arr)
    np.savez(W / "pair.npz", **p)


if "--cache" in args:
    cache()


def gait():
    s, r, e = v.read(b.STUDY)
    sole = s.objects["Kael | Guardolo"]
    skin = s.objects["Kael | Oliva"]
    C = s.objects["Crawler"]
    V, T, G = model(s)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o not in (skin, sole, C)
    graph = bpy.context.evaluated_depsgraph_get()
    ids = np.flatnonzero(abs(v.upper.coords(sole)[:, 2]) < 1e-5)
    assert len(ids) == 194
    toes = {}
    for vert in C.data.vertices:
        group = C.vertex_groups[max(vert.groups, key=lambda g: g.weight).group].name
        if group.startswith("foot") and vert.co.z < 1e-4:
            toes.setdefault(group, []).append(vert.index)
    toes = np.array(list(toes.values()))
    assert toes.shape == (6, 24)
    hand = v.upper.split(s.objects)["handR"][1]
    sel, _, _, w = list(a.upper.skin(v.upper.coords(skin)))[1]
    lab = np.zeros(len(skin.data.vertices), dtype=int)
    lab[sel] = np.where(w[:, 0] > 0.4, 0, 1 + w[:, 1:].argmax(1) // 3)
    core = tree(*G["Grip core"])
    cache = np.load(W / "pair.npz")
    assert str(cache["sha"]) == SHA
    ns = list(cache["names"])
    wrist = [ns.index("Hand." + x) for x in "LR"]
    data = {}
    for key in ["ACentro", *["B" + k for k in CASES]]:
        b.place(s, key[1:], key[0])
        soles = []
        feet = []
        grips = []
        arms = []
        tips = []
        skin_gap = []
        reopen = 0.0
        for i in range(END * 4 + 1):
            frame(s, i / 4)
            x = pose(r, e, s)
            reopen = max(reopen, abs(cache[key][i] - x).max())
            M = x[-1]
            soles.append(get(sole, graph)[ids])
            feet.append(get(C, graph)[toes])
            arms.append(mat(r)[wrist, :3, 3])
            tips.append(M[:3, 3] + 0.91 * M[:3, 2])
            rel = np.linalg.inv(M)
            grips.append(rel @ x[wrist[1]])
            if i % 16 == 0 or i in [101, 104, 111, 228]:
                pts = world(get(skin, graph)[hand], rel)
                row = []
                for j in range(6):
                    part = pts[lab[hand] == j]
                    radial = np.linalg.norm(part[:, :2], axis=1)
                    d = core.find_nearest(part[radial.argmin()])[3]
                    row.append(
                        1000 * min(core.find_nearest(y)[3] for y in part[radial < d + 0.021])
                    )
                skin_gap.append(row)
        feet = np.array(feet)
        support = feet[:, :, :, 2].min(2) < 0.0005
        slip = 0.0
        for leg in range(6):
            for start, end in np.flatnonzero(np.diff(np.r_[False, support[:, leg], False])).reshape(
                -1, 2
            ):
                run = feet[start:end, leg, :, :2] - feet[start, leg, :, :2]
                slip = max(slip, 1000 * np.linalg.norm(run, axis=2).max())
        arr = cache[key]
        step = lambda poses: float(1000 * np.linalg.norm(np.diff(poses, axis=0), axis=-1).max())
        rec = dict(
            reopen=reopen,
            hero_return=abs(arr[0, :47] - arr[-1, :47]).max(),
            root=abs(arr[:, ns.index("Root")] - np.eye(4)).max(),
            sole_mm=1000 * np.linalg.norm(np.array(soles) - soles[0], axis=2).max(),
            min_z_mm=1000 * np.array(soles)[:, :, 2].min(),
            foot_mm=slip,
            min_support=int(support.sum(1).min()),
            wrist_step_mm=step(arms),
            tip_step_mm=step(tips),
            grip_drift_mm=1000
            * np.linalg.norm((np.array(grips) - grips[0])[:, :3, 3], axis=1).max(),
            grip_max_mm=np.max(skin_gap, axis=0).tolist(),
            grip_min_mm=np.min(skin_gap, axis=0).tolist(),
        )
        data[key] = rec
        print(key, rec, flush=True)
    save("gait", data)


if "--gait" in args:
    gait()


def continuity():
    from scipy.spatial.transform import Rotation

    data = np.load(W / "pair.npz")
    out = {}
    for key in ["ACentro", *["B" + k for k in CASES]]:
        out[key] = {}
        for n in ("Hand.R", "Forearm.R", "Arm.R", "Chest", "Hand.L"):
            x = Rotation.from_matrix(data[key][:, list(data["names"]).index(n), :3, :3])
            rot = (x[1:] * x[:-1].inv()).as_rotvec(degrees=True)
            out[key][n] = dict(
                step_deg=np.linalg.norm(rot, axis=1).max(),
                step_change_deg=np.linalg.norm(np.diff(rot, axis=0), axis=1).max(),
            )
    return out


CPP = r"""
#include <cmath>
#include <cassert>
#include <cstdio>
#include <vector>
#include <algorithm>
#include <iterator>
struct FVector{
 double X=0,Y=0,Z=0;
 FVector operator-(FVector b)const{return {X-b.X,Y-b.Y,Z-b.Z};}
 double SizeSquared2D()const{return X*X+Y*Y;}
 double SizeSquared()const{return SizeSquared2D()+Z*Z;}
 FVector GetSafeNormal2D()const{double d=sqrt(SizeSquared2D());return d>0?FVector{X/d,Y/d}:FVector{};}
 static double DotProduct(FVector a,FVector b){return a.X*b.X+a.Y*b.Y;}
};
namespace FMath{
double Square(double x){return x*x;}
double Abs(double x){return fabs(x);}
float Max(float x,float y){return std::max(x,y);}
float Min(float x,float y){return std::min(x,y);}
}
#include "Reach.h"
struct FDamageEvent{};
struct AController{};
struct AActor{};
struct AEidolonArenaEnemy{
 FVector where;
 float Health=60.4f;
 bool dead=false,bAutoCreditObjective=false,bWindingUp=true;
 int hits=0,credits=0;
 float TakeDamage(float,const FDamageEvent&,AController*,AActor*);
 bool IsActorBeingDestroyed()const{return dead;}
 FVector GetActorLocation()const{return where;}
 void OnLethalDamage(){credits++;}
 struct Observer{void Broadcast(AEidolonArenaEnemy&){};} OnEncounterDefeated;
 void Destroy(){dead=true;}
};
struct FHitResult{AEidolonArenaEnemy* actor=nullptr; auto GetActor(){return actor;}};
struct FCollisionQueryParams{void AddIgnoredActor(void*){}};
constexpr int ECC_Visibility=0;
struct Scene {
 std::vector<AEidolonArenaEnemy*> enemies;
 bool cover=false;
 bool LineTraceSingleByChannel(FHitResult&,FVector,FVector,int,FCollisionQueryParams){return cover;}
};
template<class T>struct TActorIterator{
 Scene* w;
 size_t n=0;
 TActorIterator(Scene* x):w(x){}
 operator bool(){return n<w->enemies.size();}
 void operator++(){n++;}
 T* operator->(){return w->enemies[n];}
 T* operator*(){return w->enemies[n];}
};
namespace UGameplayStatics{
 void ApplyDamage(AEidolonArenaEnemy* target,float d,AController* ac,AActor* c,void*){
   target->hits++;target->TakeDamage(d,{},ac,c);
 }
}
struct AEidolonCharacter:AActor{
 Scene scene;
 float Stamina=100.f,AttackCooldown=0.f,InvulnerableTime=0.f;
 bool dead=false,bBlocking=false;
 bool IsDefeated(){return dead;}
 Scene* GetWorld(){return &scene;}
 AController* GetController(){return nullptr;}
 FVector GetActorLocation(){return {};}
 FVector GetActorForwardVector(){return {1,0,0};}
 void HeavyAttack();
 void LightAttack();
 void Attack(float,float,float);
 void tick(float DeltaSeconds){
 // TIMER
 }
};
 // METHODS
"""
CPP += r"""
int main(){
 int checks=0;
 auto run=[&](FVector pos, bool hit, bool allowed=true,bool cover=false,int reject=0,bool lethal=false){
    AEidolonCharacter k;
    AEidolonArenaEnemy e{pos};
    e.Health=lethal?40.f:60.4f;
    if(reject==1)k.Stamina=27.99f;
    if(reject==2)k.bBlocking=true;
    if(reject==3)k.AttackCooldown=.01f;
    if(reject==4)k.dead=true;
    if(reject==5)e.dead=true;
    if(reject==6)k.Stamina=28.f;
    if(reject==7)k.InvulnerableTime=.1f;
    auto stamina=k.Stamina,cool=k.AttackCooldown,hp=e.Health;
    k.scene.enemies={&e};
    k.scene.cover=cover;
    k.HeavyAttack();
    assert(e.hits==int(hit)&&e.Health==hp-(hit?40.f:0));
    assert(e.dead==(lethal||reject==5)&&e.bWindingUp);
    assert(k.Stamina==stamina-(allowed?28.f:0.f)&&k.AttackCooldown==(allowed?.95f:cool));
    if(allowed){k.HeavyAttack();k.LightAttack();assert(e.hits==int(hit)&&k.Stamina==stamina-28.f);}
    checks++;
 };
 // STARTS
 run({260,0,179.9},true);
 run({260.001,0},false);
 run({140,0,-180},false);
 run({140,0,180},false);
 run({25,96.8},true);
 run({25,96.9},false);
 run({-80,0},false);
 run({140,0},false,true,true);
 for(int j=1;j<=7;j++)run({140,0},j>=6,j>=5,false,j);
 run({140,0},true,true,false,0,true);
 AEidolonCharacter a;
 AEidolonArenaEnemy one{{140,0,120}},two{{165,0}};
 a.scene.enemies={&one,&two};
 a.HeavyAttack();
 assert(!one.hits&&two.hits==1);
 checks++;
 for(int hz:{30,60,120}){
    AEidolonCharacter k;
    AEidolonArenaEnemy e{{140,0}};
    k.scene.enemies={&e};
    k.HeavyAttack();
    int tick=0;
    while(e.hits<2&&tick<hz+2){
        ++tick;
        k.tick(1.f/hz);
        k.HeavyAttack();
    }
    assert(e.dead&&e.hits==2&&fabs(tick-.95*hz)<=1.00001);
    printf("%d %d\n",hz,tick);
 }
 printf("%d\n",checks);
}
"""


def rules(tests):
    hashes = {
        "Reach.h": "fce60a60f66ac7e819cb56359a44bd3f109775b1ab66cc10f533b598f965eb78",
        "Character.cpp": "2bbfd2a39bb5f17c26049f8ab5263766791d27356f18066f8e7a37bfc7b1f1dc",
        "Enemy.cpp": "e8c6a206f3ad0c924ee9e6a1702f8c5b533092ed28ef18f97e2ffbb72976387d",
    }
    for n, h in hashes.items():
        assert glb.digest(W / n) == h
    src = (W / "Character.cpp").read_text()
    npc = (W / "Enemy.cpp").read_text()
    methods = src[
        src.index("void AEidolonCharacter::Attack(") : src.index("void AEidolonCharacter::Dodge(")
    ]
    methods += npc[
        npc.index("float AEidolonArenaEnemy::TakeDamage(") : npc.index(
            "void AEidolonArenaEnemy::OnLethalDamage("
        )
    ]
    tick = src[
        src.index("AttackCooldown = FMath::Max") : src.index("float AEidolonCharacter::TakeDamage(")
    ].strip()[:-1]
    cases = []
    for key in CASES:
        info = tests["B" + key]
        d = info["start_m"] * 100
        x, y = np.radians(info["yaw"]), key != "Vuoto"
        cases.append("run({%.6f,%.6f},%s);" % (d * np.cos(x), d * np.sin(x), str(y).lower()))
    code = (
        CPP.replace("// METHODS", methods)
        .replace("// TIMER", tick)
        .replace("// STARTS", "\n".join(cases))
    )
    (W / "CoreMinimal.h").write_text("#pragma once\n")
    (W / "heavy.cpp").write_text(code)
    subprocess.run(["g++", "-std=c++17", "heavy.cpp", "-o", "heavy"], cwd=W, check=True)
    lines = subprocess.check_output([str(W / "heavy")], cwd=W, text=True).splitlines()
    return dict(
        first_command_tests=int(lines[-1]),
        first_repeat_tick=dict([list(map(int, k.split())) for k in lines[:-1]]),
        hashes=hashes,
    )


if "--rules" in args:
    print(rules({"B" + k: read("B" + k) for k in CASES}))


def assemble():
    contacts = {side + k: read(side + k) for side in "AB" for k in CASES}
    body_data = {tag: read("body" + tag) for tag in ["ACentro", *["B" + k for k in CASES]]}
    gaps = read("gait")
    motion = continuity()
    commands = rules(contacts)
    report = dict(
        blender=bpy.app.version_string,
        source=SHA,
        body=body_data,
        contact=contacts,
        gait_240hz=gaps,
        motion_240hz=motion,
        order=["palm", *a.upper.LANDMARKS],
        isolated_cpp=commands,
    )
    assert commands["first_command_tests"] == 23 and commands["first_repeat_tick"] == {
        30: 29,
        60: 58,
        120: 115,
    }
    assert body_data["ACentro"]["fixed_hand"] and max(gaps["ACentro"]["grip_max_mm"]) > 13
    assert contacts["ACentro"]["intersections"] > 0
    for k in CASES:
        tag = "B" + k
        c = contacts[tag]
        assert c["intersections"] == 0
        if k == "Vuoto":
            assert c["lower_bound_mm"] > 600
        else:
            assert 0.15 < c["gap_mm"] < 0.7 and 24 < c["at_frame"] < 28
        rec = body_data[tag]
        assert not rec["blade"] and not rec["fixed_hand"] and rec["socket_error"] < 0.000005
        assert rec["self_120hz"] == {"pairs": 103, "overlap": {}}
        rec = gaps[tag]
        assert max(rec["hero_return"], rec["reopen"], rec["root"]) < 0.000005
        assert rec["sole_mm"] < 0.1 and rec["min_z_mm"] > -0.1
        assert rec["foot_mm"] < 0.5 and rec["min_support"] >= 3
        assert (
            rec["grip_drift_mm"] < 0.1
            and max(rec["grip_max_mm"][1:]) < 1
            and rec["grip_max_mm"][0] < 2
        )
        assert rec["wrist_step_mm"] < 36 and rec["tip_step_mm"] < 100
        assert max(d["step_deg"] for d in motion[tag].values()) < 5
        assert max(d["step_change_deg"] for d in motion[tag].values()) < 0.85
        print(tag, c["at_frame"], c["gap_mm"], motion[tag]["Forearm.R"])
    (H / "proof/checks.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if "--assemble" in args:
    assemble()
