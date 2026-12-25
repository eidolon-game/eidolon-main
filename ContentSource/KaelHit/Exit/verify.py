"""Verifica di uscite sulla scena di #236."""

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
if "--contact" in args:
    for key in CASES:
        prev.blade(key, "B")
if "--cache" in args:
    prev.cache()
if "--exchange" in args:
    for key in CASES:
        prev.exchange(key)


def skin(key):
    import types

    s, r, e = v.read(b.STUDY)
    first = CASES[key][2]
    last = min(first + 43, END)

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
    for key in ["F112", "Volo", "F123", "Piede", "F100", "Presto"]:
        skin(key)


def limits():
    s, r, e = v.read(H / "studio.blend")
    C = s.objects["Crawler"]
    graph = bpy.context.evaluated_depsgraph_get()
    tri = v.polys(C)
    labels = np.array(
        [C.vertex_groups[max(x.groups, key=lambda g: g.weight).group].name for x in C.data.vertices]
    )

    def part(ns):
        sel = np.flatnonzero(np.isin(labels, ns))
        sub = tri[np.isin(tri, sel).all(1)]
        return sel, np.searchsorted(sel, sub)

    head, ht = part(["head", "jaw_1", "jaw_-1"])
    leg, lt = part(["upper_1_0", "shin_1_0", "foot_1_0"])
    out = {}
    for d, ang, _, _ in b.prior.CASES.values():
        reference = []
        for tag in "BK":
            key = f"{tag}_{d}_{ang:+d}"
            e.animation_data.action = bpy.data.actions[key]
            hits = []
            drift = 0.0
            peak = 0.0
            for i, f in enumerate(np.arange(80 * 8, 97 * 8 + 1) / 8):
                frame(s, f)
                x = v.upper.coords(C.evaluated_get(graph))
                if v.tree(x[head], ht).overlap(v.tree(x[leg], lt)):
                    hits.append(float(f))
                check = np.array(
                    [p.matrix for p in e.pose.bones if p.name not in ("upper_1_0", "shin_1_0")]
                )
                knee = np.array(e.pose.bones["shin_1_0"].head)
                if tag == "B":
                    reference.append((check, knee))
                else:
                    drift = max(drift, abs(check - reference[i][0]).max())
                    peak = max(peak, 1000 * np.linalg.norm(knee - reference[i][1]))
            out[key] = dict(
                samples=137,
                hits=len(hits),
                window=[min(hits), max(hits)] if hits else [],
                untouched=drift,
                knee_mm=peak,
            )
            print(key, out[key], flush=True)
    save("limits", out)


if "--knee" in args:
    limits()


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


def rules():
    loop = r"""
int main(){
 for(int hz:{30,60,120}){
  for(int f:{100,112,123})for(int kind=0;kind<9;kind++){
    AEidolonCharacter k;
    AEidolonArenaEnemy e;
    hero=&k;
    k.scene.enemies={&e};
    e.where={f==100?140.:f==112?130.:125.,0};
    e.Tick(1.f/hz);
    for(int t=0;t<hz;t++){
      if(k.attempts)break;
      e.Tick(1.f/hz);
    }
    assert(k.attempts==1&&k.Health==88.f);
    int delay=((f-97)*hz+59)/60;
    for(int t=0;t<delay;t++){k.tick(1.f/hz);e.Tick(1.f/hz);}
    assert(!e.bWindingUp&&e.AttackCooldown>0.f&&k.attempts==1);
    if(kind==0){
      k.StartBlock();assert(k.bBlocking&&!k.sprint);
      k.LightAttack();k.Dodge();assert(!e.hits&&!k.launch);
      k.EndBlock();assert(!k.bBlocking);
    }
    if(kind==1){k.LightAttack();assert(e.hits==1&&k.Stamina==88.f);}
    if(kind==2){k.Dodge();assert(k.launch&&k.Stamina==75.f);}
    if(kind==3){k.Stamina=11.99f;k.LightAttack();assert(!e.hits);}
    if(kind==4){k.AttackCooldown=.01f;k.LightAttack();assert(!e.hits);}
    if(kind==5){k.movement.ground=false;k.Dodge();assert(!k.launch);}
    if(kind==6){k.Stamina=24.99f;k.Dodge();assert(!k.launch);}
    if(kind==7){k.InvulnerableTime=.01f;k.Dodge();assert(!k.launch);}
    if(kind==8){k.HeavyAttack();assert(e.hits==1&&k.Stamina==72.f);}
    assert(k.Health==88.f&&k.attempts==1);
    if(!kind)printf("%d %d %d\n",hz,f,delay);
  }
 }
}
"""
    (W / "CoreMinimal.h").write_text("#pragma once\n")
    (W / "exit.cpp").write_text(inputs() + loop)
    subprocess.run(["g++", "-std=c++17", "exit.cpp", "-o", "exit"], cwd=W, check=True)
    data = subprocess.check_output([str(W / "exit")], cwd=W, text=True)
    return dict(
        cases=9 * len(data.splitlines()),
        rates_frames_wait=[list(map(int, line.split())) for line in data.splitlines()],
    )


if "--rules" in args:
    print(rules())


def gait():
    p = np.load(W / "pair.npz")
    ns = list(p["names"])
    joints = [
        ns.index(x)
        for x in ("Pelvis", "Thigh.L", "Thigh.R", "Shin.L", "Shin.R", "Foot.L", "Foot.R")
    ]
    s, r, e = v.read(b.STUDY)
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != sole
    graph = bpy.context.evaluated_depsgraph_get()
    ids = np.flatnonzero(abs(v.upper.coords(sole)[:, 2]) < 1e-5)
    assert len(ids) == 194
    b.place(s, "Presto")
    points = []
    for i in range(START * 8, END * 8 + 1):
        frame(s, i / 8)
        points.append(v.get(sole, graph)[ids])
    points = np.array(points)
    peak = 0.0
    for vertex in points.transpose(1, 0, 2):
        for start, end in np.flatnonzero(
            np.diff(np.r_[False, vertex[:, 2] < 0.002, False])
        ).reshape(-1, 2):
            peak = max(
                peak, 1000 * np.linalg.norm(vertex[start:end, :2] - vertex[start, :2], axis=1).max()
            )
    report = dict(min_z_mm=1000 * points[:, :, 2].min(), drift_mm=peak, entries={})
    with bpy.data.libraries.load(str(b.a.H / "studio.blend")) as (_, lib):
        lib.actions = ["B_Hit"]
    r.animation_data.action = lib.actions[0]
    original_error = 0.0
    for i in range(START * 8, END * 8 + 1):
        frame(s, min(68, max(0, i / 8 - 97)))
        original_error = max(
            original_error,
            1000 * np.linalg.norm(v.get(sole, graph)[ids] - points[i - START * 8], axis=1).max(),
        )
    report["sole_delta_mm"] = original_error
    ref = []
    for i in range(START * 4, END * 4 + 1):
        frame(s, min(68, max(0, i / 4 - 97)))
        ref.append((v.mat(r) @ v.inv(r))[joints])
    for key in CASES:
        hand = ns.index("Hand.R")
        i = (CASES[key][2] - START) * 4
        for side in "AB":
            x = p[side + key]
            step = lambda arr: 1000 * np.linalg.norm(np.diff(arr, axis=0), axis=-1).max()
            rec = dict(
                legs=abs(x[:, joints] - ref).max(),
                grip=step(x[:, -1, :3, 3]),
                tip=step(x[:, -1, :3, 3] + x[:, -1, :3, 2] * 0.91),
                wrist=step((x[:, hand] @ np.array(r.data.bones["Hand.R"].matrix_local))[:, :3, 3]),
                first_step=step(x[i : i + 2, -1, :3, 3]),
                complete=abs(x[-1, :47] - p["BPresto"][-1, :47]).max(),
                prefix=abs(x[:i, :47] - p["A" + key][:i, :47]).max(),
            )
            report["entries"][side + key] = rec
    save("gait", report)


if "--gait" in args:
    gait()


def assemble():
    limits = read("limits")
    gait = read("gait")
    report = dict(
        blender=bpy.app.version_string,
        source=SHA,
        cpp=rules(),
        knee=limits,
        gait=gait,
        exchange={k: read("pair" + k) for k in CASES},
        skin={k: read("skin" + k) for k in CASES},
        blade={k: read("bladeB" + k) for k in CASES},
    )
    assert report["cpp"]["cases"] == 81
    assert sum(r["hits"] for k, r in limits.items() if k.startswith("B_")) == 58
    assert all(
        not rec["hits"] and rec["untouched"] < 0.0008
        for k, rec in limits.items()
        if k.startswith("K_")
    )
    assert gait["sole_delta_mm"] < 0.005 and gait["min_z_mm"] > -0.05 and gait["drift_mm"] < 0.16
    for key in CASES:
        ref, trial = [gait["entries"][p + key] for p in "AB"]
        assert trial["wrist"] < 40 and trial["wrist"] < ref["wrist"] * 0.4 and trial["tip"] < 125
        assert max(trial[x] for x in ("legs", "complete", "prefix")) < 5.0e-6
        blade = report["blade"][key]
        skin = report["skin"][key]
        assert not blade["intersections"] and not skin["blade"] and not skin["fixed_hand"]
        if key.startswith("F"):
            assert blade["gap"] is None
        else:
            assert 0.15 < blade["gap"] < 0.70
        pair = report["exchange"][key]
        assert pair["at"] == 97 and pair["tooth_mm"] < 0.31 and pair["exit_mm"] > 400
        assert (
            not pair["pairs"]
            and not pair["self"]
            and pair["stance_mm"] < 0.5
            and pair["min_support"] >= 3
        )
        assert pair["reopen"] < 5e-6 and pair["drift_mm"] < 0.1
    (H / "proof/checks.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(SHA, "OK")


if "--assemble" in args:
    assemble()
