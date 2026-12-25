"""Measure both posed rigs at common time including external movement."""

from pathlib import Path
import sys, json
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import W, H, u, CASES, frame

source = u.sha(H / "studio.blend")


def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    s = bpy.context.scene
    return s, s.objects["Kael"], s.objects["CrawlerRig"]


def mat(r):
    return np.array(r.matrix_world) @ np.array([p.matrix for p in r.pose.bones])


def inv(r):
    return np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))


def world(verts, M):
    A = np.array(M)
    return verts @ A[:3, :3].T + A[:3, 3]


def movie():
    s, k, c = read(H / "studio.blend")
    ki, ci = inv(k), inv(c)
    p = dict(names=list(k.pose.bones.keys()) + list(c.pose.bones.keys()))
    s.objects["Crawler"].hide_viewport = True
    for side in "AB":
        b.use(s, 0, side)
        poses = []
        for f in range(64, 173):
            frame(s, f)
            poses.append(np.concatenate([mat(k) @ ki, mat(c) @ ci]))
        p[side] = np.stack(poses)
        print(side, p[side][33, 0, :3, 3], p[side][33, 17, :3, 3], flush=True)
    np.savez(W / "pair.npz", **p)


def spans(x):
    return np.flatnonzero(np.diff(np.r_[False, x, False])).reshape(-1, 2)


def contact(i):
    s, k, c = read(W / "Bersaglio_R02.blend")
    b.use(s, i)
    layers = u.parts(s, k)
    obj = s.objects["Crawler"]
    sole = s.objects["Kael | Guardolo"]
    v = np.array([v.co[:] for v in sole.data.vertices])
    ids = np.array([np.flatnonzero((sg * v[:, 0] > 0) & (abs(v[:, 2]) < 1e-5)) for sg in (1, -1)])
    assert ids.shape == (2, 97)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o not in [sole, obj] + [x[0] for x in layers]
    fs = u.faces(obj)
    teeth = np.unique(fs[[p.material_index == 6 for p in obj.data.polygons]])
    _, tri = u.target(layers, 0, 0)
    feet = [list(c.pose.bones.keys()).index("foot" + t) for t in u.TAGS]
    with bpy.data.libraries.load(str(W / "Warning.blend")) as (_, lib):
        lib.actions = [u.A]
    c.animation_data.action = bpy.data.actions[u.A]
    # The source rig acts without yaw. Compare feet in world space.
    times = sorted(
        set(range(64 * 8, 172 * 8 + 1, 8))
        | set(range(64 * 8, 130 * 8 + 1, 2))
        | set(range(92 * 8, 103 * 8 + 1))
        | set(np.arange(96.5 * 8, 97.5 * 8 + 0.01, 0.125))
    )
    ref = {}
    for n in times:
        frame(s, n / 8)
        ref[n] = np.array([c.pose.bones[key].matrix for key in c.pose.bones.keys()])[feet]
    report = dict(sha=source, case=CASES[i], samples=len(times))
    for label in ("A", "B"):
        b.use(s, i, label)
        error = 0.0
        delta = 0.0
        slip = 0.0
        hits = []
        dist = []
        soles = []
        chest = []
        actor = []
        step = []
        speed = []
        for n in times:
            f = n / 8
            frame(s, f)
            C = mat(c)
            error = max(error, abs(C[feet] - ref[n]).max())
            delta = max(
                delta, np.linalg.norm(C[feet, :3, 3] - ref[n][:, :3, 3], axis=1).max() * 1000
            )
            if n % 2 == 0:
                chest.append(C[0, :3, 3])
                step.append(f)
                soles.append(world(u.vertices(sole)[ids], sole.matrix_world))
                actor.append(np.array(k.matrix_world)[:3, 3])
            if not (82 <= f <= 130) and label == "A":
                continue
            mob = world(u.vertices(obj), obj.matrix_world)
            player = np.vstack([world(u.vertices(o)[ix], o.matrix_world) for o, ix, _ in layers])
            front = player[:, 1].max()
            if mob[:, 1].min() > front and not 96 <= f <= 98:
                continue
            target = u.tree(player, tri)
            subset = fs[mob[fs, 1].min(1) <= front]
            if len(subset) and target.overlap(u.tree(mob, subset)):
                hits.append(f)
            if 96 <= f <= 98 or n % 8 == 0:
                d, j = min((target.find_nearest(mob[x])[-1], x) for x in teeth)
                dist.append((d * 1000, f, int(j)))
        pts = np.array(soles)
        for side in range(2):
            for vert in pts[:, side].transpose(1, 0, 2):
                for a, c0 in spans(vert[:, 2] < 0.002):
                    slip = max(slip, np.linalg.norm(vert[a:c0, :2] - vert[a, :2], axis=1).max())
        mid = step.index(97.0)
        speed = np.linalg.norm(actor[mid + 1] - actor[mid - 1]) * 120
        times_a = np.array(step)
        rate = np.linalg.norm(np.diff(chest, axis=0), axis=1) * 60 / np.diff(times_a)
        test = dict(
            foot_matrix_error=error,
            foot_position_error_mm=delta,
            player_slip_mm=slip * 1000,
            min_ground_mm=pts[:, :, :, 2].min() * 1000,
            speed_at_contact=speed,
            root_peak_m_s=rate.max(),
            distance97=np.linalg.norm(actor[mid][:2]),
            shorten_m=c.animation_data.action["shorten_m"],
            initial_distance=np.linalg.norm(actor[0][:2]),
            cross=len(hits),
            window=[hits[0], hits[-1]] if hits else [],
            closest=min(dist),
            at97=next(x for x in dist if x[1] == 97.0),
            hit_frames=[int(x) for x in hits if x % 1 == 0],
        )
        print(i, label, test, flush=True)
        report[label] = test
    (W / f"{i}.json").write_text(json.dumps(report))


if "--cache" in sys.argv:
    movie()
if "--case" in sys.argv:
    contact(int(sys.argv[-2]))


def control():
    # Test the original reach function. Tick order, visibility and interruption are fixture inputs.
    import subprocess

    ref = "85f59d4f70c459d58480673b0439415c10b3e83c:Source/Eidolon/"
    for name, digest in [
        (
            "EidolonArenaEnemy.cpp",
            "c320cd3d7366aa90e6ca7944b40e29fcba45c136bc239ab66aff8ac0042522b9",
        ),
        ("EidolonMeleeReach.h", "fce60a60f66ac7e819cb56359a44bd3f109775b1ab66cc10f533b598f965eb78"),
    ]:
        copy = W / name
        copy.write_bytes(subprocess.check_output(["git", "show", ref + name], cwd=H))
        assert u.sha(copy) == digest
    (W / "CoreMinimal.h").write_text("""
#include <cmath>
struct FVector{
    double X,Y,Z;
    double SizeSquared2D()const{return X*X+Y*Y;}
};
namespace FMath{
    float Square(float x){return x*x;}
    double Abs(double a){return std::abs(a);}
}
""")
    source = r"""
#include "EidolonMeleeReach.h"
#include <iostream>
#include <cassert>
int main(){
    int hz,i;
    double x,y,speed;
    while(std::cin>>hz>>i>>x>>y>>speed){
        bool within=EidolonMelee::IsWithinReach({x,y,41.},140.f);
        assert(within==(i<3));
        assert(!EidolonMelee::IsWithinReach({x,y,180.},140.f));
        assert(!EidolonMelee::IsWithinReach({x,y,-180.},140.f));
        for(int mode=0;mode<5;mode++){
            // 0 open, 1 wall, 2 destroyed before impact, 3 guard, 4 invulnerable.
            bool alive=mode!=2;
            int attempts=0,damage=0,hit=0;
            float age=.55f;
            for(int step=1;step<=hz;step++){
                age-=1.f/hz;
                if(!alive||age>0||attempts)continue;
                attempts++;
                if(within && mode!=1 && mode!=4) damage=mode==3?3:12;
                hit=damage>0 && mode!=3 && speed<5.;
                std::cout<<hz<<" "<<i<<" "<<mode<<" "<<step<<" "<<damage<<" "<<hit<<"\n";
            }
            assert(attempts==int(alive)&&!hit);
            if(!alive)std::cout<<hz<<" "<<i<<" "<<mode<<" -1 0 0\n";
        }
    }
}
"""
    exe = W / "scope"
    subprocess.run(
        ["c++", "-Wall", "-Werror", "-std=c++17", "-I", str(W), "-x", "c++", "-", "-o", str(exe)],
        input=source,
        text=True,
        check=True,
    )
    lines = []
    for hz in [30, 60]:
        for i in range(len(CASES)):
            # Use the true input position at the fixture decision, including integer-tick lag.
            left = np.float32(0.55)
            n = 0
            while left > 0:
                n += 1
                left -= np.float32(1 / hz)
            f = 64 + 60 * n / hz
            p = b.track(i, f)[0] * 100
            speed = (b.track(i, f + 0.125)[0] - b.track(i, f - 0.125)[0]).length * 24000
            lines.append(f"{hz} {i} {p.x} {p.y} {speed}")
    result = subprocess.check_output([str(exe)], input="\n".join(lines) + "\n", text=True)
    rows = [list(map(int, t.split())) for t in result.splitlines()]
    assert len(rows) == 40
    return dict(
        ref=ref,
        fields="Hz, case, mode 0 open 1 wall 2 destroyed 3 guard 4 immune, decision tick or -1, predicted hp loss, static Hit",
        rows=rows,
    )


if "--control" in sys.argv:
    (W / "rules.json").write_text(json.dumps(control()))


def poses(path):
    s, k, c = read(path)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    records = []
    for i in range(len(CASES)):
        for side in "AB":
            b.use(s, i, side)
            for f in [64, 78, 91, 96.75, 97, 97.25, 99, 110, 115, 130, 172]:
                frame(s, f)
                records.append(np.concatenate([mat(k), mat(c)]))
    return np.array(records)


def assemble():
    rows = []
    for i in range(len(CASES)):
        row = json.loads((W / f"{i}.json").read_text())
        assert row.pop("sha") == source and row["case"] == list(CASES[i])
        A, B = row["A"], row["B"]
        assert B["foot_position_error_mm"] < 0.15 and B["foot_matrix_error"] < 0.00015
        assert B["min_ground_mm"] > -0.01 and B["player_slip_mm"] < 0.01
        assert B["cross"] == 0 and B["speed_at_contact"] > 0.05
        assert B["initial_distance"] < 1.4
        if i < 3:
            assert A["cross"] > 0 and B["distance97"] < 1.25
            assert B["closest"][1] == 97.0 and 0 < B["closest"][0] < 0.5
        else:
            assert B["distance97"] > 1.4 and B["at97"][0] > 100 and B["shorten_m"] == 0.0
        rows.append(row)
    diff = abs(poses(H / "studio.blend") - poses(W / "Bersaglio_R02.blend")).max()
    assert diff < 0.000005
    report = dict(
        source=source,
        blender=bpy.app.version_string,
        kael=b.m.PILOT,
        crawler=b.m.CRAWLER,
        reopen_error=diff,
        tests=rows,
        control=control(),
        fields="closest and at97 are mm, frame, enamel index",
    )
    (H / "proof/checks.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print("OK", sum(row["A"]["cross"] for row in rows), "-> 0", diff, flush=True)


if "--assemble" in sys.argv:
    assemble()
