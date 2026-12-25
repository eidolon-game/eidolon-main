"""Verifiche sulla scena da riaprire, sulle suole e sul bordo della guardia."""

import sys, json, types, subprocess
from pathlib import Path
import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, a, frame, glb, CASES, START, END

args = sys.argv
sys.argv = [args[0], args[-1]]
sys.modules["build"] = a
from Armed import verify as v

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


def scene(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["Kael"]


def skin(key, draft=False):
    s, r = scene(b.STUDY)
    # The imported checker hides an optional target by name.
    s.collection.objects.link(bpy.data.objects.new("Crawler", None))
    first = START if key == "Destro" else CASES[key][0] - 16
    last = END
    check = types.FunctionType(
        v.inspect.__code__,
        dict(
            v.inspect.__globals__,
            s=s,
            r=r,
            frame=lambda s, f: frame(s, f + first),
            END={key: last - first},
            b=types.SimpleNamespace(place=b.place, socket=a.socket),
        ),
    )
    rec = check(key, "B", 1 if draft else 2)
    rec["span"] = [first, last]
    save(("quick" if draft else "skin") + key, rec)


if "--skin" in args or "--quick" in args:
    for key in CASES:
        skin(key, "--quick" in args)


def drift(points):
    peak = 0
    worst = []
    for vertex in points.transpose(1, 0, 2):
        for start, end in np.flatnonzero(
            np.diff(np.r_[False, vertex[:, 2] < 0.002, False])
        ).reshape(-1, 2):
            distance = (
                1000 * np.linalg.norm(vertex[start:end, :2] - vertex[start, :2], axis=1).max()
            )
            if distance > peak:
                peak = distance
                worst = [start / 16 + START, (end - 1) / 16 + START]
    return dict(min_z_mm=1000 * points[:, :, 2].min(), drift_mm=peak, worst=worst)


def gait(key):
    s, r = scene(b.STUDY)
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
    report = drift(np.array(points))
    b.place(s, key, "A")
    first, last = CASES[key][1:]
    points = []
    for i in range(first * 16, last * 16):
        frame(s, i / 16)
        points.append(v.get(sole, graph)[ids])
    report["A_guard_mm"] = drift(np.array(points))["drift_mm"]
    save("gait" + key, report)


if "--gait" in args:
    for key in CASES:
        gait(key)


def cache():
    s, r = scene(H / "studio.blend")
    p = dict(names=[x.name for x in r.pose.bones] + ["Valdris"], sha=SHA)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    for key in CASES:
        for side in "AB":
            b.place(s, key, side)
            arr = []
            for f in b.T:
                frame(s, f)
                arr.append(
                    np.concatenate(
                        [
                            np.array(r.matrix_world) @ v.mat(r) @ v.inv(r),
                            np.array(s.objects["Valdris"].matrix_world)[None],
                        ]
                    )
                )
            p[side + key] = np.array(arr)
    np.savez(W / "pair.npz", **p)


if "--cache" in args:
    cache()


def rules():
    assert (
        glb.digest(W / "Character.h")
        == "7abd6db3c031cc3dbc258e74f3e8cf7115c0c11835245e38f2ce026c977c69b7"
    )
    assert (
        glb.digest(W / "Character.cpp")
        == "2bbfd2a39bb5f17c26049f8ab5263766791d27356f18066f8e7a37bfc7b1f1dc"
    )
    src = (W / "Character.cpp").read_text()
    fields = (W / "Character.h").read_text()
    for action, begin, end in [
        ("Sprint", "StartSprint", "StopSprint"),
        ("Block", "StartBlock", "EndBlock"),
    ]:
        for event, method in [("Started", begin), ("Completed", end), ("Canceled", end)]:
            assert (
                f"BindAction({action}Action, ETriggerEvent::{event}, this, &AEidolonCharacter::{method})"
                in src
            )
    cpp = """#include <cassert>
#include <cstdio>
struct AEidolonCharacter {
 bool bBlocking=false,dead=false;
 bool IsDefeated()const{return dead;}
 struct Movement{float MaxWalkSpeed=400;} m;
 Movement* GetCharacterMovement(){return &m;}
 void StartSprint();void StopSprint();void StartBlock();void EndBlock();
"""
    cpp += "\n".join(
        x for x in fields.splitlines() if "float WalkSpeed =" in x or "float SprintSpeed =" in x
    )
    cpp += "\n};\n" + "\n".join(
        x
        for x in src.splitlines()
        if any(
            "void AEidolonCharacter::" + fn + "()" in x
            for fn in ("StartSprint", "StopSprint", "StartBlock", "EndBlock")
        )
    )
    cpp += r"""
int main(){
 int checks=0;
 for(int hz:{30,60,120})for(int kind=0;kind<4;kind++) for(int route=0;route<4;route++){
    int shift[]={120,135,155,165},f[]={120,135,172,165},release[]={155,143,198,199};
    AEidolonCharacter k;
    auto& speed=k.m.MaxWalkSpeed;
    if(route==3)k.dead=true;
    for(int tick=0;tick<4*hz;tick++){
        auto now=[=](int n){return (n*hz+59)/60==tick;};
        if(now(72)){
            k.StartSprint();
            assert(speed==(k.dead?400:650));
        }
        if(now(shift[kind])&&(kind==2||route==1)){
            k.StopSprint();assert(speed==400);
        }
        if(now(f[kind])){
            k.StartBlock();assert(k.bBlocking==!k.dead&&speed==400);
            k.StartSprint();assert(speed==400);
        }
        if(now(release[kind])){
            if(route==2)k.StartSprint();
            k.EndBlock();assert(!k.bBlocking&&speed==400);
        }
        if(now(release[kind]+4)){
            k.StartSprint();
            assert(speed==(k.dead?400:650));
            k.StopSprint();assert(speed==400);
        }
    }
    checks++;
 }
 printf("%d",checks);
}
"""
    cpp = cpp.replace("#include <cstdio>", "#include <cstdio>\n#include <initializer_list>")
    (W / "sprint.cpp").write_text(cpp)
    subprocess.run(["g++", "-std=c++17", "sprint.cpp", "-o", "sprint"], cwd=W, check=True)
    total = int(subprocess.check_output([str(W / "sprint")], cwd=W, text=True))
    assert total == 48
    return dict(cases=total, rates=[30, 60, 120])


if "--rules" in args:
    print(rules())


def assemble():
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    data = dict(source=SHA, cpp=rules(), clips={})
    s, r = scene(H / "studio.blend")
    ns = list(p["names"])
    joints = [
        ns.index(x)
        for x in ("Pelvis", "Thigh.L", "Thigh.R", "Shin.L", "Shin.R", "Foot.L", "Foot.R")
    ]
    bind = np.array(r.data.bones["Hand.R"].matrix_local)
    ref = H.parent / "Sprint.blend"
    assert glb.digest(ref) == "1581b16902b9ae6d17732a0a9f3c076bce204c2d1d922fd2ad26c812724dccf9"
    with bpy.data.libraries.load(str(ref)) as (_, lib):
        lib.actions = ["B_Kael_Sprint"]
    for ob in s.objects:
        ob.hide_viewport = ob.type == "MESH"
    b.place(s, "Sinistro")
    r.animation_data.action = lib.actions[0]
    master = []
    for f in b.T:
        frame(s, f)
        master.append((np.array(r.matrix_world) @ v.mat(r) @ v.inv(r))[joints])
    for key, (up, start, stop) in CASES.items():
        m = b.clock(key)
        x = p["B" + key]
        orig = p["A" + key]
        metric = {}
        for side in "AB":
            y = p[side + key]
            tip = y[:, -1, :3, 3] + 0.91 * y[:, -1, :3, 2]
            wrist = (y[:, ns.index("Hand.R")] @ bind)[:, :3, 3]
            peak = lambda points: 1000 * np.linalg.norm(np.diff(points, axis=0), axis=-1).max()
            q = y[:, :47, :3, :3]
            angles = np.rad2deg(np.arccos(np.clip(((q[1:] * q[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1)))
            metric[side] = dict(
                peak_tip_mm=peak(tip),
                peak_wrist_mm=peak(wrist),
                max_angle_deg=angles.max(),
                first_wrist_step_mm=peak(wrist[4 * (start - START) : 4 * (start - START) + 2]),
            )
        assert x.shape == (len(b.T), 48, 4, 4)
        match = (b.T <= up) if key != "Sinistro" else np.ones(len(b.T), bool)
        metric["lower_error"] = abs(x[match][:, joints] - np.array(master)[match]).max()
        metric["path_error"] = abs(
            x[:, 0, 1, 3] - np.array([m.track(START)[0] - m.track(f)[0] for f in b.T])
        ).max()
        metric["return_error"] = abs(x[b.T >= stop + 18] - orig[b.T >= stop + 18]).max()
        metric["grip_error_mm"] = (
            1000
            * np.linalg.norm(
                np.diff((np.linalg.inv(x[:, -1]) @ x[:, ns.index("Hand.R")])[:, :3, 3], axis=0),
                axis=-1,
            ).max()
        )
        metric["motion"] = dict(
            top_speed=m.track(105)[2],
            entry=m.track(start)[2],
            shift_up=up if up < start else None,
            guard=start,
            release=stop,
            end_speed=m.track(END)[2],
        )
        for stage in ("gait", "skin"):
            if "--assemble" in args:
                metric[stage] = read(stage + key)
        print(key, metric, flush=True)
        if "--metrics" in args:
            continue
        assert (
            metric["lower_error"] < 5e-6
            and metric["path_error"] < 2e-6
            and metric["return_error"] < 5e-6
        )
        assert metric["grip_error_mm"] < 0.01 and metric["B"]["peak_tip_mm"] < 55
        assert metric["B"]["peak_wrist_mm"] < 45 and metric["B"]["max_angle_deg"] < 6.5
        assert metric["B"]["peak_tip_mm"] < 0.05 * metric["A"]["peak_tip_mm"]
        assert metric["gait"]["drift_mm"] < 0.55 and metric["gait"]["min_z_mm"] > -0.25
        skin = metric["skin"]
        assert not skin["blade"] and not skin["fixed_hand"] and skin["socket_error"] < 5e-6
        data["clips"][key] = metric
    if "--assemble" in args:
        (H / "proof/checks.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if "--assemble" in args or "--metrics" in args:
    assemble()
