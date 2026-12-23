"""Rebind and sample the carriage separately from the local action."""

import hashlib
from pathlib import Path
import sys
import bpy
import numpy as np
import json

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import m, H, W
import verify as v


def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    return bpy.context.scene, bpy.data.objects["Kael"]


def frame(f):
    s.frame_set(int(f), subframe=f % 1)


def mat(r):
    return np.array([p.matrix for p in r.pose.bones])


def diag(p):
    return float(np.max(np.abs(p)))


def permissions():
    import subprocess

    ref = "e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/EidolonCharacter.cpp"
    raw = subprocess.check_output(["git", "show", ref], cwd=H)
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == "2bbfd2a39bb5f17c26049f8ab5263766791d27356f18066f8e7a37bfc7b1f1dc"
    code = raw.decode()
    body = code[
        code.index("void AEidolonCharacter::Dodge()") : code.index(
            "void AEidolonCharacter::StartBlock()"
        )
    ]
    tick = "\n".join(
        line
        for line in code.splitlines()
        if "InvulnerableTime = FMath::Max" in line or "Stamina + 18.f * DeltaSeconds" in line
    )
    assert len(tick.splitlines()) == 2
    source = r"""
#include <cassert>
#include <cmath>
#include <algorithm>
#include <iostream>
namespace FMath {
    float Max(float x,float y){return std::max(x,y);}
    float Min(float x,float y){return std::min(x,y);}
}
struct FVector {
    float x,y,z;
    FVector(float a=0,float b=0,float c=0): x(a),y(b),z(c) {}
    FVector operator+(FVector v) const {return {x+v.x,y+v.y,z+v.z};}
    FVector operator*(float v) const {return {v*x,v*y,v*z};}
    bool IsNearlyZero() const {return std::abs(x)+std::abs(y)+std::abs(z)<.00001f;}
    FVector GetSafeNormal2D() const {
        float len=std::hypot(x,y);
        if(len==0.f)return {};
        return {x/len,y/len,0.f};
    }
};
struct AEidolonCharacter {
    bool dead=false,ground=true,bBlocking=false;
    float Stamina=100.f,InvulnerableTime=0.f;
    int count=0;
    FVector input,velocity;
    bool IsDefeated() const{return dead;}
    bool IsMovingOnGround() const{return ground;}
    AEidolonCharacter *GetCharacterMovement(){return this;}
    FVector GetLastMovementInputVector() const{return input;}
    FVector GetActorForwardVector() const{return {1,0,0};}
    void LaunchCharacter(FVector d,bool xy,bool z) {
        assert(xy&&z&&d.z==100.f&&std::abs(std::hypot(d.x,d.y)-850.f)<.001f);
        velocity=d;
        ++count;
    }
    void Dodge();
    void Tick(float DeltaSeconds){ STEP }
};
METHOD
int main(){
    for(int hz:{30,60}) {
        int n=(hz==30?10:18);
        for(int kind=0;kind<10;kind++) {
            AEidolonCharacter c;
            c.Dodge();
            assert(c.count==1&&c.velocity.x==850.f&&c.Stamina==75.f);
            int k=(kind==0?n-1:kind==9?24*hz/60:n);
            for(int i=1;i<=k;i++) c.Tick(1.f/hz);
            assert((c.InvulnerableTime>0.f)==(k<n));
            if(kind==2)c.dead=true;
            if(kind==3)c.bBlocking=true;
            if(kind==4)c.ground=false;
            if(kind==5)c.Stamina=24.99f;
            if(kind==6)c.Stamina=25.f;
            if(kind==7)c.input=FVector(3,4,0);
            float old=c.Stamina;
            if(kind!=8) c.Dodge();  // Held input has no new Started.
            bool valid=kind==1||kind==6||kind==7||kind==9;
            assert(c.count==1+int(valid));
            assert(c.Stamina==old-(valid?25.f:0.f));
            if(kind==7)assert(std::abs(c.velocity.x-510.f)<.001f&&std::abs(c.velocity.y-680.f)<.001f);
            std::cout<<hz<<" "<<kind<<" "<<102+60*k/hz<<" "<<c.count<<" "<<old<<" "<<c.Stamina<<"\n";
            for(int j=0;j<hz;j++)c.Tick(1.f/hz);
            assert(c.count==1+int(valid));  // No later launch behind the caller.
        }
    }
}
"""
    exe = W / "gate"
    subprocess.run(
        ["c++", "-std=c++17", "-Wall", "-Werror", "-x", "c++", "-", "-o", str(exe)],
        input=source.replace("STEP", tick).replace("METHOD", body),
        text=True,
        check=True,
    )
    records = subprocess.check_output([str(exe)], text=True)
    tests = [list(map(float, line.split())) for line in records.splitlines()]
    assert len(tests) == 20
    return dict(
        reference=ref,
        sha256=sha,
        fields="Hz, index, F, launches, stamina before and after second input",
        index=[
            "early",
            "expiry",
            "defeated",
            "guard",
            "air",
            "below",
            "exact",
            "diagonal",
            "held",
            "later",
        ],
        cases=tests,
    )


def paths(phase, times, local_feet):
    rows = []
    for accel, stop in [(0, 115)] + [
        (a, f) for a in (-5.12, -2.56, 2.56, 5.12) for f in (109, 115)
    ]:
        track = [b.track(f, phase, accel, stop) for f in times]
        xyz = np.array([p for p, a in track])
        yaw = np.array([a for p, a in track])
        R = np.repeat(np.eye(3)[None], len(yaw), axis=0)
        R[:, 0, 0] = R[:, 1, 1] = np.cos(yaw)
        R[:, 0, 1] = -np.sin(yaw)
        R[:, 1, 0] = np.sin(yaw)
        x = np.einsum("tij,tkvj->tkvi", R, local_feet) + xyz[:, None, None, :]
        slips = []
        for j, side in enumerate("LR"):
            for a, c in m.CONTACTS[side]:
                if a < m.LAND:
                    continue
                samples = x[(times >= a) & (times <= c), j]
                flat = samples[np.ptp(samples[:, :, 2], axis=1).argmin()]
                ids = samples[:, :, 2].argmin(1)
                low = samples[np.arange(len(samples)), ids]
                slips.append(np.linalg.norm(low[:, :2] - flat[ids, :2], axis=1).max() * 1000)
        vel = np.diff(xyz[(times >= 105) & (times <= 114)], axis=0) * 480
        assert np.max(abs(vel[:, 1] + 8.5)) < 1e-8
        if stop == 109:
            assert np.ptp(vel[32:, 0]) < 1e-8
        assert np.all(yaw[times <= 105] == 0) and np.ptp(yaw[times >= m.LAND]) == 0
        assert max(slips) < 0.2 and abs(xyz[-1, 2]) < 1e-7
        rows.append(
            dict(
                accel=accel,
                stop=stop,
                final_xy_m=xyz[-1, :2].tolist(),
                heading=float(np.degrees(yaw[-1])),
                max_yaw_deg_s=float(np.degrees(abs(np.diff(yaw))).max() * 480),
                slip_mm=max(slips),
            )
        )
    return rows


s, r = read(H / "studio.blend")
times = np.arange(72 * 8, 168 * 8 + 1) / 8
ref = []
for f in times:
    frame(f)
    ref.append(mat(r))
s, r = read(W / "Doppia_R02.blend")
sole = s.objects["Kael | Guardolo"]
sv = v.coords(sole)
groups = np.array([np.where((sg * sv[:, 0] > 0) & (abs(sv[:, 2]) < 1e-5))[0] for sg in (1, -1)])
assert groups.shape == (2, 97)
names = [p.name for p in r.pose.bones]
rest = np.array([p.matrix_local for p in r.data.bones])
inv = np.linalg.inv(rest)
for o in s.objects:
    o.hide_viewport = o not in [r, sole, r.parent]
graph = bpy.context.evaluated_depsgraph_get()
cache = dict(names=names)
info = dict(
    permissions=permissions(),
    source=hashlib.sha256((H / "studio.blend").read_bytes()).hexdigest(),
    reference=b.d.SOURCE,
    blender=bpy.app.version_string,
    hz=480,
)
with bpy.data.libraries.load(str(b.REF)) as (_, lib):
    lib.actions = [b.upper.B]
r.animation_data.action = base = bpy.data.actions[b.upper.B]
original = {}
for n in range(72 * 8, 168 * 8 + 1):
    frame(n / 8)
    original[n] = mat(r), v.coords(sole.evaluated_get(graph))[groups]
for label, phase in [(b.A, 120)] + [(b.name(p), p) for p in b.PHASES]:
    b.stage(s, phase, 5.12, 115, label != b.A)
    r.animation_data.action = act = bpy.data.actions[label]
    poses = []
    local_feet = []
    points = []
    world = []
    before = 0.0
    after = 0.0
    soles_error = 0.0
    for f in times:
        frame(f)
        now = mat(r)
        poses.append(now)
        xyz = v.coords(sole.evaluated_get(graph))[groups]
        local_feet.append(xyz)
        world.append(np.array(r.matrix_world))
        points.append(xyz @ world[-1][:3, :3].T + world[-1][:3, 3])
        if f <= 102:
            old, foot = original[int((f - 102 + phase) * 8)]
            before = max(before, diag(now - old))
        if f >= 114:
            old, foot = original[int(f * 8)]
            after = max(after, diag(now - old))
            soles_error = max(soles_error, diag(xyz - foot))
    local = np.array(poses)
    feet = np.array(points)
    world = np.array(world)
    wrist = local[:, :, :, 3][:, [names.index("Hand.L"), names.index("Hand.R")], :3]
    speed = np.linalg.norm(np.diff(wrist, axis=0), axis=-1) * 1000
    step = np.linalg.norm(np.diff(world[:, :2, 3], axis=0), axis=1) * 480
    flight = step[(times[:-1] >= 102) & (times[:-1] < 105)]
    tests = []
    for j, side in enumerate("LR"):
        ranges = []
        for a, c in m.CONTACTS[side]:
            if a < phase and c >= phase - 30:
                ranges.append((max(72, a + 102 - phase), min(102, c + 102 - phase)))
            if a >= m.LAND:
                ranges.append((a, c))
        for first, last in ranges:
            if first >= last:
                continue
            samples = feet[(times >= first) & (times <= last), j]
            flat = samples[np.ptp(samples[:, :, 2], axis=1).argmin()]
            ids = samples[:, :, 2].argmin(1)
            low = samples[np.arange(len(samples)), ids]
            slip = np.linalg.norm(low[:, :2] - flat[ids, :2], axis=1)
            tests.append(
                [side, first, last, float(slip.max() * 1000), float(low[:, 2].max() * 1000)]
            )
    z = feet[:, :, :, 2].min((1, 2)) * 1000
    record = info[label] = dict(
        q_reference_frame=phase,
        incoming_cm_s=m.track(phase)[2] * 100,
        speed_error_cm_s=diag(flight - 8.5) * 100,
        peak_local_wrist_mm=float(speed.max()),
        peak_at=times[np.argmax(speed) // 2],
        peak_entry_mm=float(speed[(times[:-1] >= 101.5) & (times[:-1] < 114)].max()),
        before_error=before,
        after_error=after,
        after_sole_mm=soles_error * 1000,
        plants=tests,
        ground_mm=float(z.min()),
        min_air_mm=float(z[(times > 102) & (times < m.LAND)].min()),
        low_at=times[z.argmin()],
    )
    if label != b.A:
        record["steering"] = paths(phase, times, np.array(local_feet))
        assert max(p["max_yaw_deg_s"] for p in record["steering"]) < 540
        record["preserved_keys"] = len(act.fcurves) * (1 + 4 * (102 - 72) + 1 + 4 * (168 - 114))
    if phase == 120:
        cache[label[0]] = (world[:, None] @ local @ inv)[::8]
        cache[label[0] + "foot"] = z[::8]
        cache["path"] = world[::8, :3, 3]
        if label != b.A:
            info["reopen_error"] = diag(local - ref)
            np.savez(W / "pair.npz", **cache)
    print(
        label,
        tests,
        {k: v for k, v in record.items() if k != "plants"},
        max(x[3] for x in tests),
        flush=True,
    )
    (H / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")


class Window:
    objects = s.objects

    def frame_set(self, f, subframe):
        s.frame_set(102 + f, subframe=subframe)


v.ref.END = 12
for phase in b.PHASES:
    label = b.name(phase)
    r.animation_data.action = bpy.data.actions[label]
    hits = v.hits(Window(), r, step=4)
    info[label]["self_120hz"] = dict(pairs=len(hits["pairs"]), cross=hits["intersections"])
(H / "proof/checks.json").write_text(json.dumps(info, indent=2) + "\n")
assert info["reopen_error"] < 5e-6 and info[b.A]["peak_local_wrist_mm"] > 100
for phase in b.PHASES:
    label = b.name(phase)
    row = info[label]
    assert not row["self_120hz"]["cross"]
    assert row["speed_error_cm_s"] < 0.01 and row["peak_local_wrist_mm"] < 16
    assert row["before_error"] < 5e-6 and row["after_error"] < 5e-6 and row["after_sole_mm"] < 0.01
    assert row["min_air_mm"] > 0 and row["ground_mm"] > -0.5
    assert max(x[3] for x in row["plants"]) < 0.2 and max(x[4] for x in row["plants"]) < 2
    for old, new in zip(base.fcurves, bpy.data.actions[label].fcurves):
        for lo, hi, offset in [(72, 102, phase - 102), (114, 168, 0)]:
            assert all(
                old.keyframe_points[j + offset * 4].co.y == new.keyframe_points[j].co.y
                for j in range(lo * 4, hi * 4 + 1)
            )
print("OK · secondo impulso, impronte, ingresso e ricezione")
