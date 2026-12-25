"""Audit the entire warning, including the interval after the original local recoil."""

from pathlib import Path
import sys, json
import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b
from build import CASES, H, W, START, END, frame

args = sys.argv
sys.argv = [args[0], args[-1]]
from Counter import verify as ref

sys.argv = args
from Counter.verify import v, tree, polys, get, hv

assert ref.H == H and ref.CASES is CASES
SHA = b.glb.digest(H / "studio.blend")


def test_rig(key, side):
    s, r, e = v.read(H / "studio.blend")
    b.place(s, key, side)
    C = s.objects["Crawler"]
    for ob in s.objects:
        ob.hide_viewport = ob.type == "MESH" and ob != C
    graph = bpy.context.evaluated_depsgraph_get()
    tri = polys(C)
    groups = np.array(
        [C.vertex_groups[max(x.groups, key=lambda a: a.weight).group].name for x in C.data.vertices]
    )
    legs = sorted(set(n[4:] for n in groups if n.startswith("foot")))

    def region(ns):
        sel = np.flatnonzero(np.isin(groups, ns))
        sub = tri[np.isin(tri, sel).all(1)]
        return sel, np.searchsorted(sel, sub)

    head, t = region(["head", "jaw_1", "jaw_-1"])
    limbs = [region([n + suffix for n in ("upper", "shin", "foot")]) for suffix in legs]
    assert len(limbs) == 6
    collisions = []
    between = []
    times = sorted(set(range(8 * START, 8 * END + 1, 2)) | set(range(8 * 80, 8 * 97 + 1)))
    for i in times:
        f = i / 8
        frame(s, f)
        z = get(C, graph)
        h = z[head]
        ht = tree(h, t)
        prev = []
        for j, (ids, faces) in enumerate(limbs):
            p = z[ids]
            a = tree(p, faces)
            n = len(a.overlap(ht))
            if n:
                collisions.append([f, legs[j], n])
            for k, other in enumerate(prev):
                if a.overlap(other):
                    between.append([f, legs[j], legs[k]])
            prev.append(a)
    ref.save("limb" + side + key, dict(count=len(times), head=collisions, between=between))


def diff():
    # A must remain the tagged B from Counter without a second retiming of the light attack.
    b.sources()
    p = np.load(W / "pair.npz")
    assert str(p["sha"]) == SHA
    names = list(p["names"])
    s, r, e = v.read(b.OLD)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    ids = [names.index(n) for n in ("upper_1_0", "shin_1_0", "foot_1_0")]
    fixed = [i for i in range(len(names)) if i not in ids]
    out = {}
    for key in CASES:
        b.place(s, key)
        a = p["A" + key]
        z = p["B" + key]
        err = 0.0
        for j in range(len(a)):
            frame(s, START + j / 4)
            err = max(err, abs(hv.pose(r, e, s) - a[j]).max())

        def maximum(values):
            return float(np.max(abs(values)))

        angles = {}
        for label, seq in [("A", a), ("B", z)]:
            q = seq[:, ids, :3, :3]
            ang = np.rad2deg(np.arccos(np.clip(((q[1:] * q[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1)))
            angles[label] = dict(
                step=float(ang.max()), change=float(abs(np.diff(ang, axis=0)).max())
            )
        dt = np.arange(len(a)) / 4 + START
        palm = names.index("Hand.R")
        wrist = (z[:, palm] @ np.array(r.data.bones["Hand.R"].matrix_local))[:, :3, 3]
        tip = z[:, ids[2]]
        foot = a[:, ids[2]]
        out[key] = dict(
            old=err,
            untouched=maximum(a[:, fixed] - z[:, fixed]),
            outside=maximum((a - z)[(dt <= 80) | (dt >= 97)]),
            foot=maximum(tip - foot),
            angles=angles,
            wrist_mm=float(1000 * np.linalg.norm(np.diff(wrist, axis=0), axis=-1).max()),
        )
    ref.save("diff", out)


if "--poses" in args:
    ref.cache()
    diff()
if "--test" in args:
    for key in args[args.index("--test") + 1 : -1]:
        for side in "AB":
            test_rig(key, side)
        ref.exchange(key)
        ref.blade(key, "B")
        ref.skin(key)


def assemble():
    b.sources()
    previous = json.loads((b.OLD.parent / "proof/checks.json").read_text())
    assert previous["source"] == b.glb.digest(b.OLD) and len(previous["cpp"]) == 30
    d = dict(
        blender=bpy.app.version_string,
        source=SHA,
        baseline=previous["source"],
        cpp_reference="../Counter/proof/checks.json#cpp",
        regression=ref.read("diff"),
        cases={},
    )
    for key, hits in zip(CASES, [23, 12, 12, 11]):
        c = ref.read("pair" + key)
        sword = ref.read("bladeB" + key)
        skin = ref.read("skin" + key)
        a, z = [ref.read("limb" + side + key) for side in "AB"]
        diff = d["regression"][key]
        assert a["count"] == z["count"] == 501
        assert len(a["head"]) == hits and not z["head"] and not a["between"] and not z["between"]
        assert max(diff[k] for k in ("old", "untouched", "outside", "foot")) < 5e-6
        for metric in ("step", "change"):
            assert diff["angles"]["B"][metric] <= diff["angles"]["A"][metric] + 0.01
        assert not c["pairs"] and not c["self"] and c["reopen"] < 5e-6
        assert c["stance_mm"] < 0.5 and c["min_support"] >= 3 and c["drift_mm"] < 0.1
        assert not skin["blade"] and not skin["fixed_hand"] and skin["socket_error"] < 5e-6
        assert sword["intersections"] == 0
        assert c["tooth_mm"] < 0.31 and c["at"] == 97 and c["exit_mm"] > 400
        assert abs(c["tooth_mm"] - previous["contact"][key]["tooth_mm"]) < 0.001
        old = previous["blade"]["B" + key]
        if key != "Rifiuto":
            assert 0.12 < sword["gap"] < 0.7 and abs(sword["gap"] - old["gap"]) < 0.001
            assert sword["at"] == old["at"]
        else:
            assert sword["gap"] is old["gap"] is None
        d["cases"][key] = dict(A=a, B=z, contact=c, blade=sword, skin=skin)
    (H / "proof/checks.json").write_text(json.dumps(d, indent=2, allow_nan=False) + "\n")
    print("OK", SHA)


if "--assemble" in args:
    assemble()
