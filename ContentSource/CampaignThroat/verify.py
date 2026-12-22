"""Verify byte ranges, round-trip 109 poses, save/reopen the packed editable study."""

import json
import struct
import sys
from hashlib import sha256
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "FirstDescentRig/SK_CrawlerStrike.glb"
NEW = ROOT / "SK_CrawlerThroatStudy.glb"
BLEND = NEW.with_suffix(".blend")


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def decode(p):
    r = p.read_bytes()
    sig, v, n, l, t = struct.unpack_from("<4sIII4s", r)
    assert (sig, v, n, t) == (b"glTF", 2, len(r), b"JSON")
    return json.loads(r[20 : 20 + l]), r[28 + l :]


def streams():
    a, old = decode(OLD)
    b, new = decode(NEW)
    assert sha(OLD) == json.loads(OLD.with_name("rig.json").read_text())["sha256"]
    assert new[: len(old)] == old
    for k in a.keys() - {"asset", "materials", "bufferViews", "buffers", "images", "textures"}:
        assert a[k] == b[k], k
    for k in ("bufferViews", "images", "textures"):
        assert a[k] == b[k][:-3]
    assert len(a["materials"]) == len(b["materials"]) == 12
    assert [i for i in range(12) if a["materials"][i] != b["materials"][i]] == [1]
    m = b["materials"][1]
    assert m["name"] == "Exposed throat" and "emissiveTexture" not in m
    pbr = m["pbrMetallicRoughness"]
    for field, suffix in [
        (m["normalTexture"], "Normal"),
        (pbr["baseColorTexture"], "BaseColor"),
        (pbr["metallicRoughnessTexture"], "ORM"),
    ]:
        im = b["images"][b["textures"][field["index"]]["source"]]
        view = b["bufferViews"][im["bufferView"]]
        pos = view["byteOffset"]
        assert (
            new[pos : pos + view["byteLength"]]
            == (ROOT / "textures" / ("Throat_" + suffix + ".png")).read_bytes()
        )
    prim = b["meshes"][0]["primitives"]
    assert all(
        {"WEIGHTS_0", "JOINTS_0", "POSITION", "NORMAL", "TEXCOORD_0", "TANGENT"}
        <= p["attributes"].keys()
        for p in prim
    )
    return sum(b["accessors"][p["indices"]]["count"] // 3 for p in prim)


def read(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    bpy.ops.import_scene.gltf(filepath=str(p))
    s.frame_start, s.frame_end = 0, 108
    (ob,) = [o for o in s.objects if o.type == "MESH" and o.find_armature()]
    assert len(ob.find_armature().data.bones) == 22 and len(ob.data.uv_layers) == 1
    return ob


def sequence(ob):
    s = bpy.context.scene
    feet = [g for g in ob.vertex_groups if g.name.startswith("foot_")]
    assert len(feet) == 6
    ids = [
        [
            v.index
            for v in ob.data.vertices
            if any(g.group == f.index and g.weight > 0.999 for g in v.groups)
        ]
        for f in feet
    ]
    assert min(map(len, ids)) > 0
    motion = []
    for j in range(109):
        s.frame_set(j)
        deformed = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pts = np.empty((len(deformed.data.vertices), 3), np.float32)
        deformed.data.vertices.foreach_get("co", pts.ravel())
        matrix = np.array(deformed.matrix_world)
        world = pts @ matrix[:3, :3].T + matrix[:3, 3]
        assert np.isfinite(world).all()
        motion.append(world)
    xyz = np.array(motion)
    drift = max(np.linalg.norm(xyz[:, i, :2] - xyz[:1, i, :2], axis=2).max() for i in ids) * 1000
    height = max(abs(xyz[:, i, 2].min(axis=1)).max() for i in ids) * 1000
    assert drift < 0.1 and height < 0.1, (drift, height)
    return xyz, float(drift), float(height)


tris = streams()
before, _, _ = sequence(read(OLD))
ob = read(NEW)
assert len(ob.data.loop_triangles) == tris
triangles = [
    t
    for t in ob.data.loop_triangles
    if ob.data.materials[t.material_index].name == "Exposed throat"
]
uv = ob.data.uv_layers.active.data


def uv_area(t):
    a, b, c = (uv[i].uv for i in t.loops)
    return abs((b - a).cross(c - a)) / 2


assert min(t.area for t in triangles) > 0 and min(map(uv_area, triangles)) > 1e-12
uv_min = min(map(uv_area, triangles))
assert uv_min > 1e-12
ob.data.calc_tangents()
assert all(abs(ob.data.loops[j].tangent.length - 1) < 0.001 for t in triangles for j in t.loops)
uv_count = len(triangles)
after, slide, contact = sequence(ob)
delta = np.linalg.norm(after - before, axis=-1).max() * 1000
assert delta < 0.001
assert np.max(np.abs(after[-1] - after[0])) < 1e-5
assert max(np.linalg.norm(after[33] - after[0], axis=1)) > 0.04
if "--save" in sys.argv:
    bpy.context.scene.frame_set(21)
    for im in bpy.data.images:
        if im.source == "FILE":
            assert im.packed_file
            im.filepath_raw = "//embedded/" + im.name
            im.packed_files[0].filepath = im.filepath_raw
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND), load_ui=False)
assert all(i.packed_file for i in bpy.data.images if i.source == "FILE")
assert all(i.has_data or i.size[0] > 0 for i in bpy.data.images if i.source == "FILE")
reopened, _, _ = sequence(next(o for o in bpy.context.scene.objects if o.type == "MESH"))
assert np.max(abs(reopened - after)) < 1e-6
report = {
    "id": "mat_abyss_crawler_throat",
    "host": "abyss_catacomb_crawler",
    "material": "Exposed throat",
    "source": "ContentSource/FirstDescentRig/SK_CrawlerStrike.glb",
    "source_sha256": sha(OLD),
    "author": "Team Simone / Eidolon",
    "license": "Eidolon original, all rights reserved. See COPYRIGHT.md.",
    "blender": bpy.app.version_string,
    "units": "metres, source pivot unchanged, existing collision only",
    "triangles": tris,
    "unchanged_slots": 11,
    "throat_triangles": uv_count,
    "min_uv_area": uv_min,
    "textures": {p.name: sha(p) for p in sorted((ROOT / "textures").glob("*.png"))},
    "new_textures": 3,
    "bones": 22,
    "frames_at_60hz": 109,
    "duration_s": 1.8,
    "impact_s": 0.55,
    "max_vertex_delta_mm": float(delta),
    "foot_drift_mm": slide,
    "max_abs_contact_z_mm": contact,
    "sha256": {p.name: sha(p) for p in (BLEND, NEW)},
    "UE_5_9_0": "NON ESEGUITO",
    "in_game": "NON ESEGUITO",
}
print(report)
(ROOT / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
