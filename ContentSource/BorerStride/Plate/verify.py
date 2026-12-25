"""Rebind the approved contact tests to both actors in the paired plate study."""

import sys, json, types
from pathlib import Path
import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as plate
from build import H, W, b, m

sys.modules["build"] = b
args = sys.argv
sys.argv = [args[0], args[-1]]
import verify as ref
from Stop import verify as v

sys.argv = args
SOURCE = b.sha(H / "studio.blend")
assert b.sha(plate.BASE) == plate.SHA
prior = json.loads((b.H / "proof/checks.json").read_text())
assert prior["source_sha256"] == plate.SHA


def save(key, rec):
    (W / (key + ".json")).write_text(json.dumps(dict(source=SOURCE, result=rec), allow_nan=False))


def read(key):
    d = json.loads((W / (key + ".json")).read_text())
    assert d["source"] == SOURCE
    return d["result"]


def paired(label):
    def study(path):
        assert path == W / "Perforatore_Kael.blend"
        return v.read(plate.STUDY)

    sim = types.FunctionType(
        v.paired.__code__,
        dict(
            v.paired.__globals__,
            read=study,
            b=types.SimpleNamespace(**{**vars(b), "activate": plate.activate}),
        ),
    )
    save("touch" + label, sim(label))


if "--pair" in args:
    for label in args[args.index("--pair") + 1 : -1]:
        paired(label)


def geometry():
    g, rest, faces, w, sole, active = v.init()
    groups = {n: (ids, np.array(t)) for n, (ids, t) in g.items()}
    leg, t = groups["HindRight"]
    delta = plate.shape(rest, leg)
    return groups, rest, w, delta


def signatures(path):
    import hashlib

    v.read(path)
    dig = {}
    for name in [p + label for label in b.CASES for p in ("", "Percorso_", "Giocatore_", "R02_")]:
        act = bpy.data.actions[name]
        h = hashlib.sha256()
        for fc in act.fcurves:
            h.update(f"{fc.data_path}/{fc.array_index}/{fc.extrapolation}".encode())
            h.update(np.array([p.co[:] for p in fc.keyframe_points], dtype="f").tobytes())
            assert all(p.interpolation == "LINEAR" for p in fc.keyframe_points)
        dig[name] = h.hexdigest()
    return dig


def cache():
    g, rest, w, delta = geometry()
    before = signatures(plate.BASE)
    after = signatures(H / "studio.blend")
    assert before == after
    save("actions", before)
    s, r, k = v.read(H / "studio.blend")
    obj = s.objects[plate.BODY]
    actual = np.array([p.co[:] for p in obj.data.shape_keys.key_blocks[plate.KEY].data]) - b.points(
        obj
    )
    assert np.max(abs(actual - delta[: len(actual)])) < 1e-6
    idx = np.argsort(w, axis=1)[:, -4:]
    film = dict(
        groups=idx,
        weights=np.take_along_axis(w, idx, axis=1),
        delta=delta,
        names=m.NAMES + [p.name for p in k.pose.bones],
        sha=SOURCE,
    )
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o.name != plate.BODY
    pose = v.kin(r, k)
    key = obj.data.shape_keys.key_blocks[plate.KEY]
    for label in b.CASES:
        c = b.Lane(label)
        plate.activate(s, label)
        frames = np.arange(int(c.end) + 6) + m.STOP % 1
        matrices = []
        coeff = []
        for t in frames:
            b.at(s, t)
            matrices.append(pose())
            coeff.append(key.value)
        film[label] = np.array(matrices)
        film["mix" + label] = np.array(coeff)
    np.savez(W / "pair.npz", **film)


def legtest(label):
    g, rest, w, delta = geometry()
    s, r, k = v.read(H / "studio.blend")
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o.name != plate.BODY
    plate.activate(s, label)
    pose = v.kin(r, k)
    key = s.objects[plate.BODY].data.shape_keys.key_blocks[plate.KEY]
    leg, t = g["HindRight"]
    shield, u = g["RearRight"]
    core, h = g["shell"]
    assert np.all(w[core, 1] > 0.99999)
    base = v.tree(rest[core], h)
    c = b.Lane(label)
    times = np.unique(
        np.r_[
            np.arange(int(c.end) + 4),
            c.h + 15 + np.arange(161) / 20,
            c.ready - 8 + np.arange(161) / 20,
            c.h,
            c.end,
        ]
    )
    chunks = [(j, np.flatnonzero(col > 0)) for j, col in enumerate(w[leg].T) if col.max() > 0]
    stats = dict(
        samples=len(times),
        A=0,
        B=0,
        A_60=0,
        miss=[],
        other={},
        flips=0,
        area=[1, 1],
        shape_error=0,
        opening=[],
        peak_mm=0.0,
    )
    prev = None
    first = None
    ar = ref.norm(ref.area(rest[leg], t))
    gaps = []
    for f in times:
        b.at(s, f)
        value = key.value
        stats["shape_error"] = max(stats["shape_error"], abs(value - plate.weight(c, f)))
        matrices = pose()
        local = np.linalg.inv(matrices[1]) @ matrices
        G = b.apply(rest[shield], local[4])
        hard = v.tree(G, u)

        def limb(pts):
            q = np.zeros_like(pts)
            for j, ids in chunks:
                q[ids] += b.apply(pts[ids], local[j]) * w[leg[ids], j, None]
            return q

        a = limb(rest[leg])
        z = limb(rest[leg] + delta[leg] * value)
        arm = v.tree(z, t)
        count = len(v.tree(a, t).overlap(hard))
        after = len(arm.overlap(hard))
        if count:
            stats["A"] += 1
            if int(f) == f:
                stats["A_60"] += 1
        if after:
            stats["B"] += 1
        if not arm.overlap(base):
            stats["miss"].append(float(f))
        if f < c.h + 24 and f > c.h + 14:
            stats["opening"].append([float(f), value, count, after])
        if f == 0 or c.h + 15 < f < c.h + 23 and abs((f - c.h) * 2 - round((f - c.h) * 2)) < 0.001:

            def near(tree, pts):
                return min(
                    (d for p in pts if (d := tree.find_nearest(p, 0.02)[-1]) is not None),
                    default=0.02,
                )

            gaps.append([float(f), 1000 * min(near(arm, G), near(hard, z))])
        # Every changed triangle must stay joined to the original muscle. Also
        # test the altered patch against every other component in its AABB.
        ids = np.flatnonzero(ref.norm(delta[leg]) > 0)
        changed = t[np.isin(t, ids).any(1)]
        patch = z[np.unique(changed)]
        lo, hi = patch.min(0), patch.max(0)
        for tag, (part, poly) in g.items():
            if tag in ("shell", "RearRight", "HindRight"):
                continue
            if "digit" in tag and tag.startswith("HindRight"):
                continue
            corner = np.array(
                [
                    local[j, :3, :3] @ rest[part].mean(0) + local[j, :3, 3]
                    for j in np.flatnonzero(w[part].max(0))
                ]
            )
            radius = np.max(ref.norm(rest[part] - rest[part].mean(0)))
            if np.any((corner.max(0) + radius < lo) | (corner.min(0) - radius > hi)):
                continue
            other = np.zeros_like(rest[part])
            for j in np.flatnonzero(w[part].max(0)):
                other += b.apply(rest[part], local[j]) * w[part, j, None]
            if np.any((other.min(0) > hi) | (other.max(0) < lo)):
                continue
            if v.tree(z, changed).overlap(v.tree(other, poly)):
                stats["other"][tag] = stats["other"].get(tag, 0) + 1
        area = ref.area(z, t)
        if prev is not None:
            stats["flips"] += int(((area * prev).sum(1) <= 0).sum())
        prev = area
        ratio = ref.norm(area) / ar
        stats["area"] = [min(stats["area"][0], ratio.min()), max(stats["area"][1], ratio.max())]
        stats["peak_mm"] = max(stats["peak_mm"], 1000 * ref.norm(z - a).max())
        if f == 0:
            first = z
        if f == c.end:
            stats["return_mm"] = ref.norm(z - first).max() * 1000
    stats["gaps_below_20mm"] = gaps
    save("leg" + label, stats)
    print(
        label,
        {k: x for k, x in stats.items() if k not in ("opening", "gaps_below_20mm")},
        gaps[:1],
        flush=True,
    )


if "--poses" in args:
    cache()
if "--muscle" in args:
    for label in args[args.index("--muscle") + 1 : -1]:
        legtest(label)


def movie_contacts():
    g, rest, w, delta = geometry()
    clip = np.load(W / "pair.npz")
    assert str(clip["sha"]) == SOURCE
    leg, t = g["HindRight"]
    shield, u = g["RearRight"]
    out = []
    for i in range(45, 376, 2):
        M = clip["Passo"][i]
        hull = v.tree(b.apply(rest[shield], M[4]), u)
        hits = []
        for mix in [0.0, clip["mixPasso"][i]]:
            pts = rest[leg] + mix * delta[leg]
            z = np.zeros_like(pts)
            for j in np.flatnonzero(w[leg].max(0)):
                z += b.apply(pts, M[j]) * w[leg, j, None]
            hits.append(len(hull.overlap(v.tree(z, t))))
        out.append(hits)
    assert all(x[1] == 0 for x in out)
    save("film", out)


if "--counts" in args:
    movie_contacts()


def reopen():
    g, rest, w, delta = geometry()
    s, r, k = v.read(H / "studio.blend")
    body = s.objects[plate.BODY]
    n = len(body.data.vertices)
    for o in s.objects:
        o.hide_viewport = o.type == "MESH" and o != body
    graph = bpy.context.evaluated_depsgraph_get()
    assert not np.any(delta[n:])
    modified = np.flatnonzero(ref.norm(delta[:n]) > 1e-8)
    # Scope: only the rear muscle. Include the anchors at the seam in the comparison.
    observed = g["HindRight"][0]
    assert set(modified) <= set(observed)
    assert rest[modified, 2].min() > 1.12
    sample = v.kin(r, k)
    out = {}
    for label in b.CASES:
        c = b.Lane(label)
        top = 0
        count = 0
        frames = np.r_[
            0, 30, 84, c.h, c.end, np.arange(81) / 10 + c.h + 15, np.arange(81) / 10 + c.ready - 8
        ]
        for side in "AB":
            plate.activate(s, label, side)
            for f in frames:
                b.at(s, f)
                pose = sample()
                true = b.apply(b.points(body.evaluated_get(graph)), np.array(body.matrix_world))[
                    observed
                ]
                value = body.data.shape_keys.key_blocks[plate.KEY].value
                if side == "A":
                    assert value == 0
                pts = rest[observed] + value * delta[observed]
                x = np.zeros_like(pts)
                for j in np.flatnonzero(w[observed].max(0)):
                    x += b.apply(pts, pose[j]) * w[observed, j, None]
                top = max(top, abs(x - true).max())
                count += 1
        out[label] = dict(
            peak_mm=top * 1000, samples=count, vertices=len(observed), moved=len(modified)
        )
    print(out, flush=True)
    save("skin", out)


if "--surfaces" in args:
    reopen()


def assemble():
    actions = read("actions")
    film = read("film")
    test = v.branches()
    assert test == prior["timing"]
    assert len(actions) == 20 and len(film) == 166 and max(n[1] for n in film) == 0
    data = dict(
        blender=bpy.app.version_string,
        source=SOURCE,
        baseline=plate.SHA,
        actions=actions,
        cpp=test,
        film=film,
        cases={},
    )
    skin = read("skin")
    for label in b.CASES:
        d = read("leg" + label)
        u = read("touch" + label)
        z = skin[label]
        old = prior["poses"][label]
        assert u == old["touch"] and u["crossings"] == 0
        assert old["legs"]["stance_mm"] < 0.035
        assert d["A"] > 0 and not d["B"] and not d["miss"] and not d["other"]
        assert d["flips"] == 0 and 0.3 < d["area"][0] and d["area"][1] < 2.25
        assert d["return_mm"] < 0.001 and d["peak_mm"] < 65.01 and d["shape_error"] < 0.0004
        assert 1 < d["gaps_below_20mm"][0][1] < 6
        assert z["moved"] == 562 and z["peak_mm"] < 0.002
        data["cases"][label] = dict(
            plate=d, touch=u, rebind=z, unchanged_stance_mm=old["legs"]["stance_mm"]
        )
    (H / "proof/checks.json").write_text(json.dumps(data, allow_nan=False, indent=2) + "\n")
    print("Verifica completata", SOURCE)


if "--summary" in args:
    assemble()
