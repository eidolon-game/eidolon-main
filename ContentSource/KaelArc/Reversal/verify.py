"""Confronto delle due pose sullo stesso percorso esterno."""

from pathlib import Path
import sys, json, subprocess
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import H, W, at, START, END, CASES
import verify as v

SHA = b.digest(H / "studio.blend")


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


def pose(r):
    return np.array(r.matrix_world) @ np.array(
        [p.matrix @ p.bone.matrix_local.inverted() for p in r.pose.bones]
    )


def cache():
    s, r = scene(H / "studio.blend")
    p = dict(
        names=[x.name for x in r.pose.bones],
        sha=SHA,
        bind=np.array([x.bone.matrix_local for x in r.pose.bones]),
    )
    for key in CASES:
        for side in "AB":
            b.place(s, key, side)
            arr = []
            for f in b.T:
                at(s, f)
                arr.append(pose(r))
            p[side + key] = np.array(arr)
    np.savez(W / "pair.npz", **p)


def gait(key, side, rate):
    s, r = scene(b.STUDY)
    sole = s.objects["Kael | Guardolo"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != sole
    graph = bpy.context.evaluated_depsgraph_get()
    ids = np.flatnonzero(abs(v.coords(sole)[:, 2]) < 1e-5)
    assert len(ids) == 194
    b.place(s, key, side)
    samples = []
    stamp = 0
    cache = np.load(W / "pair.npz")
    assert str(cache["sha"]) == SHA
    stream = cache[side + key]
    for i in range(START * rate, END * rate + 1):
        at(s, i / rate)
        val = v.coords(sole.evaluated_get(graph))[ids]
        tr = np.array(sole.matrix_world)
        samples.append(val @ tr[:3, :3].T + tr[:3, 3])
        if i * 4 % rate == 0:
            stamp = max(stamp, np.max(abs(pose(r) - stream[i * 4 // rate - 4 * START])))
    points = np.array(samples)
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
                worst = [start / rate + START, (end - 1) / rate + START]
    z = points[:, :, 2].min(1)
    air = [
        [START + i / rate, START + (j - 1) / rate]
        for i, j in np.flatnonzero(np.diff(np.r_[False, z >= 0.002, False])).reshape(-1, 2)
        if 73 < START + i / rate < 123
    ]
    save(
        "gait" + side + key,
        dict(
            min_z_mm=1000 * z.min(),
            min_at=int(z.argmin()) / rate + START,
            drift_mm=peak,
            worst=worst,
            air=air,
            reopen=stamp,
            hz=rate * 60,
        ),
    )


def skin(s, r, key, quick=False):
    b.place(s, key, "B")
    groups = {} if quick else v.split(s.objects)
    for n in ("Guardolo", "Pelle ingrassata", "Cuoio", "Panno"):
        ob = s.objects["Kael | " + n]
        all_tri = np.array([p.vertices[:] for p in ob.data.polygons])
        centers = v.coords(ob)[all_tri].mean(1)
        for tag, sign in zip("LR", (1, -1)):
            tris = all_tri[
                (centers[:, 0] * sign > 0.001) & (centers[:, 2] < (0.69 if n == "Panno" else 0.48))
            ]
            if len(tris):
                ids, t = np.unique(tris.ravel(), return_inverse=True)
                groups["leg" + tag + n] = (ob, ids, t.reshape(-1, 3).tolist())
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o not in [g[0] for g in groups.values()]
    pairs = [(l, z) for l in groups if l.startswith("legL") for z in groups if z.startswith("legR")]
    if not quick:
        for side in "LR":
            arms = ["hand" + side] + [
                n + side for n in ("Lino", "Costa tinta", "Cuoio") if n + side in groups
            ]
            pairs += [
                (arm, body)
                for arm in arms
                for body in (
                    "Panno",
                    "Pelle ingrassata",
                    "Lino",
                    "Cuoio",
                    "Costa tinta",
                    "Ottone",
                    "Spalle",
                    "faceL",
                    "faceR",
                )
                if body in groups
            ]
        pairs.append(("handL", "handR"))
    graph = bpy.context.evaluated_depsgraph_get()
    strikes = {}
    ticks = range(72 * 2, 124 * 2 + 1, 2 if quick else 1)
    for i in ticks:
        at(s, i / 2)
        xyz = {}
        bounds = {}
        trees = {}

        def mesh(n):
            if n not in bounds:
                o, ids, faces = groups[n]
                if o not in xyz:
                    xyz[o] = v.coords(o.evaluated_get(graph))
                p = xyz[o][ids]
                bounds[n] = p.min(0), p.max(0), p, faces
            return bounds[n]

        def tree(n):
            if n not in trees:
                _, _, p, t = mesh(n)
                trees[n] = BVHTree.FromPolygons(p.tolist(), t, all_triangles=True)
            return trees[n]

        for x, y in pairs:
            l, h, _, _ = mesh(x)
            lo, hi, _, _ = mesh(y)
            if (h < lo).any() or (hi < l).any():
                continue
            if tree(x).overlap(tree(y)):
                strikes.setdefault(x + "/" + y, []).append(i / 2)
    save(
        ("quick" if quick else "skin") + key,
        dict(pairs=len(pairs), hits={k: [len(v), min(v), max(v)] for k, v in strikes.items()}),
    )


if "--cache" in sys.argv:
    cache()
if "--gait" in sys.argv:
    for key in CASES:
        for side in "BA":
            gait(key, side, 16)
if "--test" in sys.argv:
    for key in list(CASES)[::2]:
        gait(key, "B", 4)
if "--skin" in sys.argv or "--quick" in sys.argv:
    s, r = scene(b.STUDY)
    for key in list(CASES)[::2] if "--quick" in sys.argv else CASES:
        skin(s, r, key, "--quick" in sys.argv)


def input_tests():
    path = W / "Character.cpp"
    digest = b.digest(path)
    assert digest == "2bbfd2a39bb5f17c26049f8ab5263766791d27356f18066f8e7a37bfc7b1f1dc"
    code = path.read_text()
    for name in ["Forward", "Right"]:
        assert (
            f"BindAction({name}Action, ETriggerEvent::Triggered, this, &AEidolonCharacter::Move{name})"
            in code
        )
    assert "Movement->RotationRate = FRotator(0.f, 540.f, 0.f)" in code
    cpp = (
        r"""
#include <cassert>
#include <cmath>
#include <iostream>
constexpr double RAD=3.141592653589793/180.;
struct FVector {double x,y;};
struct FRotator {
    float Yaw;
    FRotator(float,float y,float):Yaw(y){}
    FVector Vector() const {return {cos(Yaw*RAD),sin(Yaw*RAD)};}
};
enum class EAxis{Y};
struct FRotationMatrix {
    FRotator r;
    FRotationMatrix(FRotator rot):r(rot){}
    FVector GetUnitAxis(EAxis) const {auto a=r.Vector();return {-a.y,a.x};}
};
struct Control{float yaw;FRotator GetControlRotation() const {return FRotator(0,yaw,0);}};
struct FInputActionValue{float f;template<class T> T Get()const{return f;}};
struct AEidolonCharacter{
    Control *Controller;
    bool defeated;
    bool IsDefeated() const {return defeated;}
    FVector pending{};
    void AddMovementInput(FVector u,float amount){pending.x+=amount*u.x;pending.y+=amount*u.y;}
    void MoveRight(const FInputActionValue&);
    void MoveForward(const FInputActionValue&);
};
"""
        + code[
            code.index("void AEidolonCharacter::MoveForward(") : code.index(
                "void AEidolonCharacter::MouseYaw("
            )
        ]
        + r"""
int main(){
    int tests=0;
    for(int hz:{30,60,120}) for(float yaw:{0.f,37.f}) for(int state:{0,1,2}) {
        for(int angle:{90,-90,135,-135,180,-180}) for(bool release:{false,true}){
            if(release && abs(angle)!=180)continue;
            Control ctrl{yaw};
            AEidolonCharacter hero{state==2?nullptr:&ctrl,state==1};
            const double switchTime=0.6, releaseTime=53./60;
            for(int i=0;i<2*hz;++i){
                hero.pending={};
                double t=double(i)/hz;
                float f= t<switchTime?1:abs(angle)>90?-1:0;
                float r= t<switchTime||abs(angle)==180?0:angle>0?-1:1;
                if(release && t>=releaseTime) f=r=0;
                hero.MoveForward({f});
                hero.MoveRight({r});
                double x=hero.pending.x,y=hero.pending.y,len=hypot(x,y);
                if(state||(release && t>=releaseTime)) assert(len==0);
                else {
                    double heading=(yaw-(t<switchTime?0:angle))*RAD;
                    assert(len>0 && std::abs(x/len-cos(heading))<1e-6 && std::abs(y/len-sin(heading))<1e-6);
                }
            }
            tests++;
        }
    }
    std::cout<<tests;
}
"""
    )
    unit = W / "inputs.cpp"
    unit.write_text(cpp)
    exe = W / "inputs"
    subprocess.run(["g++", "-std=c++17", str(unit), "-o", str(exe)], check=True)
    count = int(subprocess.check_output([exe]))
    assert count == 144
    return dict(
        sha256=digest,
        scenarios=count,
        tick_hz=[30, 60, 120],
        camera_degrees=[0, 37],
        scope="MoveForward + MoveRight, input only, no CharacterMovement",
    )


def measure():
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    names = list(p["names"])
    assert len(names) == 17 and names[0] == "Root"
    tests = {}
    for key, angle in CASES.items():
        release = key.startswith("Lascia")
        ref = p["A" + key]
        pose = p["B" + key]
        assert np.array_equal(ref[:145], pose[:145])
        assert np.array_equal(ref[:, 0], pose[:, 0])
        if release:
            assert np.array_equal(pose[:213], p["B" + key.replace("Lascia", "Inverso")][:213])
        local = np.linalg.inv(pose[:, 0:1]) @ pose
        match = np.max(abs(local[348:] - (local[:145] if not release else local[348:349])))
        assert match < 0.000005
        path = np.array([list(b.arrival(t - 72, angle, release)[0]) for t in b.T])
        trajectory = np.max(abs(path - pose[:, 0, :3, 3]))
        az = np.degrees(np.unwrap(np.arctan2(pose[:, 0, 1, 0], pose[:, 0, 0, 0])))
        yaw_step = 240 * abs(np.diff(az)).max()
        assert trajectory < 0.000002 and yaw_step <= 540 and abs(az[-1] - angle) < 0.001
        assert np.max(np.linalg.norm(np.diff(path, axis=0), axis=-1)) * 240 <= 4.001
        assert abs(az[144]) < 0.001 and abs(az[145]) > 0
        test = tests[key] = dict(
            cycle_error=match,
            path_error_m=trajectory,
            yaw_peak_deg_s=yaw_step,
            input_deg=angle,
            skin=read("skin" + key),
        )
        assert not test["skin"]["hits"] and test["skin"]["pairs"] == 89
        trailing = names.index("Foot.R" if angle > 0 else "Foot.L")
        hands = [names.index("Hand." + z) for z in "LR"]
        for label, stream in [("A", ref), ("B", pose)]:
            foot = read("gait" + label + key)
            points = (stream @ p["bind"])[:, :, :3, 3]
            step = 1000 * np.linalg.norm(np.diff(points, axis=0), axis=-1)
            change = 1000 * np.linalg.norm(np.diff(points, n=2, axis=0), axis=-1)
            wrist = step[:, hands].max()
            seam = change[[143, 347], trailing]
            rot = stream[:, :, :3, :3]
            deg = np.degrees(
                np.arccos(np.clip(((rot[1:] * rot[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1))
            )
            test[label] = dict(
                sole=foot,
                wrist_step_mm=wrist,
                max_step_mm=step.max(),
                max_rotation_step_deg=deg.max(),
                max_second_diff_mm=change.max(),
                trailing_ankle_join_second_diff_mm=seam.tolist(),
            )
            assert foot["reopen"] < 0.000005
            assert foot["hz"] == 960
            if label == "B":
                assert foot["drift_mm"] < 0.55 and foot["min_z_mm"] > -0.25
                assert len(foot["air"]) == (0 if release else 1)
                assert seam.max() < 1.5 and step.max() < 45 and wrist < 33 and change.max() < 10
                assert deg.max() < 6.6
    return tests


if "--assemble" in sys.argv:
    data = dict(
        studio_sha256=SHA,
        tests=measure(),
        input=input_tests(),
        blender=bpy.app.version_string,
        units="m, 60 fps, kinematics 240 Hz, BVH 120 Hz",
    )
    (H / "proof" / "checks.json").write_text(json.dumps(data, indent=2) + "\n")
