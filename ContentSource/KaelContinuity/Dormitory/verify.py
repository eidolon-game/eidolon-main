"""Repeat the common entry, weight transfer and ray tests, then identify the surface."""

from pathlib import Path
import sys, json, runpy

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import build as b

src = H.parent / "Guild/verify.py"
assert b.sha(src) == "880bddbc24d0407f7778c254439e5a3159e22be76683faf275c44ea9390d4f50"
runpy.run_path(str(src))
if "--assemble" in sys.argv:
    d = json.loads((H / "proof/checks.json").read_text())
    for case in b.CASES:
        for tick, rays in d["rays"]["B" + case].items():
            for r in rays:
                if r["surface"] == "Right":
                    assert "Linen" in r["material"] and r["position"][2] < 0.7
                elif r["surface"] == "Lamp":
                    assert r["position"][2] > 1.15
    print("Cuscino inferiore e lume confermati dai raggi di entrambe le cornee")


def camera():
    """Probe the exact centre and a patch on the actual lower pillow, including the actor."""
    import bpy
    from mathutils import Vector

    bpy.ops.wm.open_mainfile(filepath=str(b.W / b.FILE), load_ui=False)
    s = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    out = {}
    for case in b.CASES:
        b.play(s, case, "B")
        trace = {}
        for f, subject in b.SURFACES.items():
            if f > b.CASES[case][-1] - 12:
                continue
            s.frame_set(f)
            x, y, _ = s.objects["Kael"].matrix_world.translation
            key = []
            sweep = {}
            for lateral in [45, 35, 25, 15, 5, 55, 65]:
                eye = Vector((x + lateral / 100, y - 3.5, 1.56))
                forward = (Vector((x + lateral / 100, y + 0.99, 1.06)) - eye).normalized()
                right = Vector((1, 0, 0))
                up = right.cross(forward)
                rows = []
                for u in (-1, 0, 1):
                    for v in (-1, 0, 1):
                        target = Vector(b.LAMP if subject == "Lamp" else b.PILLOW)
                        target += Vector(
                            (u * 0.025, 0, v * 0.027)
                            if subject == "Lamp"
                            else (u * 0.107, v * 0.085, 0)
                        )
                        ray = target - eye
                        ndc = [
                            ray.dot(right) / ray.dot(forward),
                            ray.dot(up) / ray.dot(forward) * 16 / 9,
                        ]
                        assert max(abs(n) for n in ndc) < 1
                        ok, pos, _, tri, obj, _ = s.ray_cast(
                            deps, eye, ray.normalized(), distance=ray.length + 0.24
                        )
                        label = (
                            obj.data.materials[obj.data.polygons[tri].material_index].name
                            if ok
                            else None
                        )
                        rows.append(
                            dict(
                                point=[u, v],
                                ndc=ndc,
                                first=obj.name if ok else None,
                                material=label,
                                expected=bool(
                                    ok
                                    and obj.name == subject
                                    and (subject == "Lamp" or ("Linen" in label and pos.z < 0.7))
                                ),
                            )
                        )
                count = sum(r["expected"] for r in rows)
                key.append(count)
                sweep[lateral] = dict(visible=count, center=rows[4]["expected"])
                if lateral == 45:
                    trace[f] = dict(rays=rows, offset_cm=sweep)
            print(case, f, key, flush=True)
        out[case] = trace
    (b.W / "camera.json").write_text(json.dumps(dict(study=b.sha(H / "studio.blend"), data=out)))


if "--camera" in sys.argv:
    camera()
if "--assemble" in sys.argv:
    extra = json.loads((b.W / "camera.json").read_text())
    assert extra["study"] == d["source"]
    assert set(extra["data"]) == set(b.CASES)
    total = 0
    for case, trace in extra["data"].items():
        expected = {str(f) for f in b.SURFACES if f <= b.CASES[case][-1] - 12}
        assert set(trace) == expected
        for f, group in trace.items():
            angles = group["offset_cm"]
            assert len(angles) == 7 and len(group["rays"]) == 9
            assert angles["15"]["visible"] == 9
            assert angles["45"]["visible"] == (9 if f == "76" or case == "Sinistra" else 6)
            assert angles["45"]["center"] == (f == "76" or case != "Testata")
            total += len(angles) * 9
        assert any(r["material"] == "M_Dorm_Mica" for r in d["rays"]["B" + case]["76"])
    assert total == 1008
    d["camera_rays"] = extra["data"]
    d["total_camera_rays"] = total
    (H / "proof/checks.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print("Studio di visibilità", total)
