"""Fresh rebind and support tests on both adjacent feet through the complete chase."""

import sys, json
from pathlib import Path
import numpy as np
import bpy

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import build as b
from build import H, W, frame, CASES, glb, START

args = sys.argv
sys.argv = [args[0], args[-1]]
from Breakaway import verify as ref
from Breakaway.verify import save, read, v, get, polys

sys.argv = args
SHA = glb.digest(H / "studio.blend")
assert ref.H == H and ref.SHA == SHA and ref.b == b
if "--poses" in args:
    ref.cache()
if "--exchange" in args:
    for key in args[args.index("--exchange") + 1 : -1]:
        ref.exchange(key)


def crossing(key, side):
    s, r, e = v.read(H / "studio.blend")
    b.place(s, key, side)
    C = s.objects["Crawler"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != C
    graph = bpy.context.evaluated_depsgraph_get()
    tri = polys(C)
    groups = np.array(
        [C.vertex_groups[max(p.groups, key=lambda a: a.weight).group].name for p in C.data.vertices]
    )

    def region(ns):
        ids = np.flatnonzero(np.isin(groups, ns))
        return ids, np.searchsorted(ids, tri[np.isin(tri, ids).all(1)])

    limbs = [region([n + suffix for n in ("upper", "shin", "foot")]) for suffix in b.TAGS]
    limbs.append(region(["head", "jaw_1", "jaw_-1"]))
    end = b.trajectory(key)[3]
    counts = []
    times = range(8 * START, 8 * end + 1)
    for i in times:
        frame(s, i / 8)
        z = get(C, graph)
        regions = [z[ids] for ids, t in limbs]
        lo = [p.min(0) for p in regions]
        hi = [p.max(0) for p in regions]
        hits = []
        for j in range(len(limbs)):
            for k in range(j):
                if (lo[j] > hi[k]).any() or (lo[k] > hi[j]).any():
                    continue
                a = ref.trimmed(regions[j], limbs[j][1], lo[k] - 0.00001, hi[k] + 0.00001)
                if not a:
                    continue
                other = ref.trimmed(regions[k], limbs[k][1], lo[j] - 0.00001, hi[j] + 0.00001)
                if other:
                    n = len(a.overlap(other))
                    if n:
                        hits.append([j, k, n])
        if hits:
            counts.append([i / 8, hits])
    result = dict(instants=len(times), n=len(counts), crossings=counts)
    save("step" + side + key, result)


if "--legs" in args:
    from Corner import verify as corner

    for key in args[args.index("--legs") + 1 : -1]:
        corner.between(key)
        for side in "BA":
            crossing(key, side)


def assemble():
    sys.argv = [args[0], args[-1]]
    from Corner import verify as corner

    sys.argv = args
    import types

    # Keep one definition of support for both variants.
    options = vars(b).copy()
    options["place"] = lambda scene, key: b.place(scene, key, "A")
    old = types.FunctionType(
        corner.between.__code__,
        dict(
            corner.between.__globals__,
            b=types.SimpleNamespace(**options),
            save=lambda name, data: save("old" + name, data),
        ),
    )
    for key in CASES:
        old(key)
    pair = np.load(W / "pair.npz")
    assert str(pair["sha"]) == SHA
    base = b.BASE.parent / "proof/checks.json"
    assert glb.digest(base) == "7a3f98337c248b6e3cf9ce247169b905375d3115feb69ee098d8b34c4aa10793"
    rules = json.loads(base.read_text())
    assert glb.digest(b.BASE) == rules["source"] and len(rules["cpp"]) == 12
    s, r, e = v.read(b.BASE)
    result = dict(
        source=SHA, reference=rules["source"], inherited_cpp=rules["cpp"], cases={}, joins={}
    )
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    for k in CASES:
        b.place(s, k)
        A, B = pair["A" + k], pair["B" + k]
        original = []
        for i in range(len(A)):
            frame(s, START + i / 4)
            original.append(ref.pose(r, e, s))
        D = abs(A - B)
        checks = dict(
            original=abs(A - original).max(),
            kael=D[:, :47].max(),
            valdris=D[:, 69].max(),
            head=D[:, 47:51].max(),
            before=D[:69].max(),
            end=D[-1].max(),
        )
        a, c = [read("step" + side + k) for side in "AB"]
        stance, prev = read("between" + k), read("oldbetween" + k)
        rec = read("pair" + k)
        assert max(checks.values()) < 5e-6 and checks["kael"] == checks["valdris"] == 0
        assert a["instants"] == c["instants"] == 2 * len(B) - 1 and a["n"] > 0 and not c["n"]
        assert not (rec["pairs"] or rec["self"] or rec["sword_hits"])
        assert rec["reopen"] < 5e-6 and rec["drift_mm"] < 0.005 and rec["exit_mm"] > 634
        if k == "Mancato":
            assert rec["margin_y_at_97_mm"] > 1295
        else:
            assert rec["at"] == 97 and 0.019 < rec["tooth_mm"] < 0.0192
        assert rec["stance_mm"] < 0.001 and stance["support"] >= 3
        assert stance["min_z_mm"] > -0.09 and stance["slip_mm"] < 0.15 and stance["max_deg"] < 1.6
        result["cases"][k] = dict(
            delta=checks, exchange=rec, stance_a=prev, stance_b=stance, reference=a, corrected=c
        )
    turn = H.parent / "Corner/studio.blend"
    assert glb.digest(turn) == "28793ddbb3cc7dcde6b8a852814e089a77031e2f137e58903ca8ee7179f41176"
    s, r, e = v.read(turn)
    for k in ["Destra", "Sinistra", "Diagonale", "Pietra"]:
        for obj, prefix in [(r, "Gesto_"), (r.parent, "Lancio_"), (e, "B_"), (e.parent, "Mira_")]:
            obj.animation_data.action = bpy.data.actions[prefix + k]
        frame(s, 143.25)
        diff = abs(pair["BMancato"][253] - ref.pose(r, e, s))
        # The two rigs finish the first Dodge at different instants.
        x = pair["BMancato"]
        mix = list(x[251:253])
        for j in range(253, 267):
            frame(s, START + j / 4)
            pose = ref.pose(r, e, s)
            if j < 264:
                pose[:47] = x[j, :47]
                pose[69] = x[j, 69]
            elif j == 264:
                late = abs(pose - x[j])
            mix.append(pose)
        rot = np.array(mix)[:, 47:69, :3, :3]
        angular = np.rad2deg(
            np.arccos(np.clip(((rot[1:] * rot[:-1]).sum((2, 3)) - 1) * 0.5, -1, 1))
        )
        result["joins"][k] = dict(
            kael_at_143=diff[:47].max(),
            blade_at_143=diff[69].max(),
            crawler_at_143=diff[47:69].max(),
            kael_at_146=late[:47].max(),
            blade_at_146=late[69].max(),
            step_deg=angular.max(),
        )
        assert max(diff[47:69].max(), late[:47].max(), late[69].max()) < 5e-6
        assert angular.max() < 8
    print(result["joins"], flush=True)
    (H / "proof/checks.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if "--assemble" in args:
    assemble()
