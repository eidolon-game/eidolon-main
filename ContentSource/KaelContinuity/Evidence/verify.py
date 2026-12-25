"""Reopen the combined source, verify each shot and keep its own surface constraints."""

import json, sys, runpy
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import build as b

src = H.parent / "Guild/verify.py"
assert b.sha(src) == "880bddbc24d0407f7778c254439e5a3159e22be76683faf275c44ea9390d4f50"
join = "--assemble" in sys.argv
if join:
    sys.argv.remove("--assemble")
common = runpy.run_path(str(src))
if join:
    steps = common["assemble"]
    combined = {}
    # Retain exactly the same numerical tests. Only the expected object changes per shot.
    scratch = b.W / "inspection"
    (scratch / "proof").mkdir(parents=True, exist_ok=True)
    for key in "JKL":
        steps.__globals__.update(
            CASES={n: p for n, p in b.CASES.items() if b.which(n) == key}, H=scratch
        )
        b.SURFACES = b.zone(key)
        steps()
        report = json.loads((scratch / "proof/checks.json").read_text())
        combined.update(report["mesh"])
    report.update(mesh=combined, cues={k: b.beats(k) for k in "JKL"})
    (H / "proof/checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")


def inspect():
    """Trace to the actual sampled triangles. Report glTF top-down UV coordinates."""
    import bpy
    from mathutils import Vector
    from mathutils.geometry import barycentric_transform
    import numpy as np

    bpy.ops.wm.open_mainfile(filepath=str(b.W / b.FILE), load_ui=False)
    s = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    eyes = s.objects["Kael | Cornea"]
    mask = common["coords"](eyes)[:, 0] > 0
    table = {}
    art = {"J": (-0.84, -1.04, 1.56), "K": (1.20, -0.76, 1.56), "L": (0.91, -1.03, 1.56)}
    for case in b.CASES:
        b.play(s, case, "B")
        tag = b.which(case)
        row = {}
        for f in b.CHECKS[:3]:
            s.frame_set(f)
            obj = eyes.evaluated_get(deps)
            v = common["world"](common["coords"](obj), np.array(obj.matrix_world))
            dest = Vector(b.sample(b.channels(case), f)[:3])
            x, y, a, _ = b.CASES[case]
            az = np.deg2rad(a)
            fore = Vector((np.sin(az), -np.cos(az), 0))
            side = Vector((fore.y, -fore.x, 0))
            mount = Vector((x, y, 1.56)) - 3.5 * fore
            starts = {
                "eyeL": Vector(v[mask].mean(0)),
                "eyeR": Vector(v[~mask].mean(0)),
                "shoulder": mount + 0.45 * side,
                "other": mount - 0.45 * side,
                "art": Vector(art[tag]),
            }
            for h in (0.06, 0.15, 0.25, 0.35):
                starts["near" + str(h)] = Vector(art[tag]).lerp(Vector(b.TARGETS[tag][1]), h)
            shot = {}
            for name, start in starts.items():
                diff = dest - start
                if name.startswith("eye"):
                    start = start + diff.normalized() * 0.03  # step outside the cornea itself
                    diff = dest - start
                ok, p, _, ix, obj, _ = s.ray_cast(
                    deps, start, diff.normalized(), distance=diff.length + 0.03
                )
                item = {"obj": obj.name if ok else None}
                if ok:
                    mesh = obj.data
                    t = mesh.polygons[ix]
                    item["material"] = mesh.materials[t.material_index].name
                    if obj.name in b.ITEMS:
                        tri = [obj.matrix_world @ mesh.vertices[i].co for i in t.vertices]
                        uv = [mesh.uv_layers.active.data[j].uv.to_3d() for j in t.loop_indices]
                        u, vv, _ = barycentric_transform(p, *tri, *uv)
                        item["uv"] = [u, 1 - vv]
                shot[name] = item
            row[f] = shot
        print(
            case,
            {
                t: (r["eyeL"].get("uv"), [k for k, v in r.items() if v["obj"] != b.zone(tag)[t]])
                for t, r in row.items()
            },
            flush=True,
        )
        table[case] = row
    (b.W / "detail.json").write_text(json.dumps(dict(study=b.sha(H / "studio.blend"), data=table)))


if "--detail" in sys.argv:
    inspect()


def reading():
    """For every frame in the 50 mm cut, test the three landmarks, including occluders."""
    import bpy
    from mathutils import Vector

    bpy.ops.wm.open_mainfile(filepath=str(b.W / b.FILE), load_ui=False)
    s = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    art = {"J": (-0.84, -1.04, 1.56), "K": (1.20, -0.76, 1.56), "L": (0.91, -1.03, 1.56)}
    out = {}
    for case in b.CASES:
        tag = b.which(case)
        aim = Vector(b.TARGETS[tag][1])
        for mode in "AB":
            b.play(s, case, mode)
            views = {}
            for f in range(57, 105):
                s.frame_set(f)
                for shift in (0.0, 0.15):
                    start = Vector(art[tag]).lerp(aim, shift)
                    front = (aim - start).normalized()
                    side = front.cross(Vector((0, 0, 1))).normalized()
                    up = side.cross(front)
                    report = views.setdefault(str(shift), dict(count=0, miss=[], extent=0.0))
                    for i, landmark in enumerate(b.TARGETS[tag][:3]):
                        diff = Vector(landmark) - start
                        edge = max(abs(diff.dot(side)), abs(diff.dot(up)) * 16 / 9) / (
                            0.36 * diff.dot(front)
                        )
                        report["extent"] = max(report["extent"], edge)
                        hit, pos, _, j, o, _ = s.ray_cast(
                            deps, start, diff.normalized(), distance=diff.length + 0.03
                        )
                        report["count"] += 1
                        if not hit or o.name != b.zone(tag)[63] or edge >= 1:
                            report["miss"].append(
                                [
                                    f,
                                    i,
                                    o.name if hit else None,
                                    (pos - start).dot(front) if hit else None,
                                ]
                            )
                    for u, v in [(0, 0), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
                        ray = front + 0.36 * (u * side + up * (v * 9 / 16))
                        ok, pos, _, _, o, _ = s.ray_cast(
                            deps, start, ray.normalized(), distance=0.05 * ray.length
                        )
                        if ok:
                            report.setdefault("clip", []).append(
                                [f, u, v, o.name, (pos - start).dot(front)]
                            )
            out[mode + case] = views
            print(mode, case, [len(r["miss"]) for r in views.values()], flush=True)
    (b.W / "reading.json").write_text(json.dumps(dict(study=b.sha(H / "studio.blend"), data=out)))


if "--reading" in sys.argv:
    reading()


def replay():
    """Re-select the actual actions on the same actor. No synthetic quest state."""
    import itertools, numpy as np

    s, k = common["read"](H / "studio.blend")

    def capture(case):
        b.play(s, case, "B")
        data = []
        for f in [0, 45, 63, 79, 93, 105, 123, 149, 179]:
            s.frame_set(f)
            data.append(
                np.stack(
                    [
                        np.asarray(k.matrix_world),
                        *common["pose"](k),
                        *[np.asarray(s.objects[n].matrix_world) for n in b.SET],
                    ]
                )
            )
        return np.stack(data)

    assets = {"J": "Centro", "K": "K", "L": "L"}
    reference = {n: capture(n) for n in b.CASES}
    fixed = reference["Centro"][0, -4:]
    trials = []
    for order in itertools.permutations("JKL"):
        picks = []
        for key in order:
            picks.extend([key + "_Esci", assets[key]])
        picks.extend([assets[order[0]]] * 3)
        worst = 0.0
        for n in picks:
            current = capture(n)
            assert np.array_equal(current[:, -4:], np.broadcast_to(fixed, current[:, -4:].shape))
            worst = max(worst, float(abs(current - reference[n]).max()))
        assert worst < 5e-6
        trials.append({"order": "".join(order), "picks": picks, "max_matrix_delta": worst})
    print("Ordini di selezione", len(trials), "scarto", max(t["max_matrix_delta"] for t in trials))
    (b.W / "replay.json").write_text(json.dumps(dict(study=b.sha(H / "studio.blend"), data=trials)))


if "--replay" in sys.argv:
    replay()

if join:
    for label in ["detail", "reading", "replay"]:
        part = json.loads((b.W / (label + ".json")).read_text())
        assert part["study"] == report["source"]
        report[label] = part["data"]
    assert len(report["replay"]) == 6 and all(
        t["max_matrix_delta"] < 5e-6 for t in report["replay"]
    )
    assert set(report["mesh"]) == set(report["detail"]) == set(b.CASES)
    summary = {}
    for case in b.CASES:
        tag = b.which(case)
        subjects = b.zone(tag)
        samples = report["detail"][case]
        assert set(samples) == {"63", "79", "93"}
        for f, values in samples.items():
            n = int(f)
            for view, test in values.items():
                summary[view] = summary.get(view, 0) + int(test["obj"] == subjects[n])
            for view in ["eyeL", "eyeR", "near0.15"]:
                test = values[view]
                assert test["obj"] == subjects[n]
                u, v = test["uv"]
                if tag == "J":
                    assert test["material"] == "M_Dorm_Drawing"
                    if n == 93:
                        assert 0.82 < u < 0.87 and 0.18 < v < 0.26
                    else:
                        assert 0.47 < u < 0.57 and 0.22 < v < 0.31
                elif tag == "K":
                    assert test["material"] == ("M_Dorm_Linen" if n == 63 else "M_Dorm_Braid")
                else:
                    assert test["material"] == "M_Dorm_Folio"
                    assert 0.19 <= u <= 0.8 and 0.43 <= v <= 0.57
            if tag == "L":
                assert all(
                    samples["63"][v]["uv"][0]
                    < samples["79"][v]["uv"][0]
                    < samples["93"][v]["uv"][0]
                    for v in ["eyeL", "eyeR"]
                )
    assert len(report["reading"]) == 18
    for case, rec in report["reading"].items():
        for offset, view in rec.items():
            assert view["count"] == 144 and view["extent"] < 1.0
            if offset == "0.15":
                assert not view["miss"] and not view.get("clip")
    print("Mire su 27", summary)
    report["detail_visible_of_27"] = summary
    (H / "proof/checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
