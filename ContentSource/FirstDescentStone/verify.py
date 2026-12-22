"""Reopen the four sources, four visuals and four proxy GLBs with Blender."""

import json
import struct
import sys
from hashlib import sha256
from math import isfinite
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
MODULES = {
    "Arco": ("env_asset_door_frame", (377.6, 83.76, 300), 5),
    "Parete": ("env_asset_wall_stone", (400, 50, 300), 1),
    "Pilastro": ("env_asset_catacomb_pier", (80, 80, 300), 1),
    "Lastricato": ("env_asset_floor_stone", (200, 200, 18), 1),
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(name):
    return sha256((ROOT / name).read_bytes()).hexdigest()


def validate_glb(name):
    raw = (ROOT / name).read_bytes()
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", raw)
    check((magic, version, size, kind) == (b"glTF", 2, len(raw), b"JSON"), name)
    doc = json.loads(raw[20 : 20 + n])
    binary = memoryview(raw)[28 + n :]
    check(len(doc["meshes"]) == len(doc["nodes"]) == 1, "Expected one static mesh")
    check("uri" not in doc["buffers"][0] and len(doc["buffers"]) == 1, "External buffer")
    check(not {"scale", "matrix", "translation", "rotation"} & doc["nodes"][0].keys(), "Transform")

    def content(index):
        v = doc["bufferViews"][index]
        pos = v.get("byteOffset", 0)
        return binary[pos : pos + v["byteLength"]]

    def stream(index, count):
        acc = doc["accessors"][index]
        check(acc["componentType"] == 5126 and acc["type"] == "VEC" + str(count), "Wrong stream")
        return struct.iter_unpack("<" + str(count) + "f", content(acc["bufferView"]))

    imgs = doc["images"]
    check(len(imgs) == 6 and len(doc["samplers"]) == 1, "Images/sampler")
    for img in imgs:
        path = ROOT / "textures" / (img["name"] + ".png")
        check(content(img["bufferView"]) == path.read_bytes(), str(path))

    def channel(texture):
        return imgs[doc["textures"][texture["index"]]["source"]]["name"]

    total = 0
    for p in doc["meshes"][0]["primitives"]:
        attrs = p["attributes"]
        m = doc["materials"][p["material"]]
        family = "Metal" if m["name"].endswith("Bronzo") else "Stone"
        pbr = m["pbrMetallicRoughness"]
        check(
            channel(m["normalTexture"]) == family + "_Normal"
            and channel(pbr["metallicRoughnessTexture"]) == family + "_ORM"
            and channel(pbr["baseColorTexture"]) == family + "_BaseColor",
            m["name"],
        )
        count = doc["accessors"][attrs["POSITION"]]["count"]
        check(
            all(
                doc["accessors"][attrs[k]]["count"] == count
                for k in ("NORMAL", "TEXCOORD_0", "TANGENT")
            ),
            "Attribute counts",
        )
        for nrm, tan in zip(stream(attrs["NORMAL"], 3), stream(attrs["TANGENT"], 4), strict=True):
            a, b = Vector(nrm), Vector(tan[:3])
            check(
                abs(a.length - 1) < 0.001
                and abs(b.length - 1) < 0.001
                and abs(a.dot(b)) < 0.001
                and abs(tan[3]) == 1,
                "Invalid tangent basis",
            )
        total += doc["accessors"][p["indices"]]["count"]
    return total // 3


def source_check(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    check(
        all(e.is_manifold and e.is_contiguous for e in bm.edges), o.name + " open edge or winding"
    )
    check(all(f.calc_area() > 1e-10 for f in bm.faces), o.name + " zero area")
    check(bm.calc_volume(signed=True) > 0, o.name + " volume")
    bm.free()


def read_glb(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / name))
    objects = list(bpy.context.scene.objects)
    for o in objects:
        check(
            o.type == "MESH"
            and o.location.length < 1e-6
            and (o.scale - Vector((1, 1, 1))).length < 1e-6,
            "Pivot, scale or object type",
        )
    return objects


def positions(objects):
    return {tuple(o.matrix_world @ v.co) for o in objects for v in o.data.vertices}


def bounds(points):
    return [[round(fn(axis) * 100, 4) for axis in zip(*points)] for fn in (min, max)]


def clear_path(mesh):
    # Clip every face to the forbidden XZ rectangle (open interior).
    for tri in mesh.loop_triangles:
        poly = [mesh.vertices[v].co for v in tri.vertices]
        for axis, sign, limit in ((0, 1, 0.99999), (0, -1, 0.99999), (2, 1, 2.39999)):
            cut = []
            for j, b in enumerate(poly):
                a = poly[j - 1]
                fa, fb = sign * a[axis] - limit, sign * b[axis] - limit
                if (fa < 0) != (fb < 0):
                    cut.append(a.lerp(b, fa / (fa - fb)))
                if fb < 0:
                    cut.append(b)
            poly = cut
            if not poly:
                break
        check(not poly, "Obstructed opening")


def measure(key):
    asset_id, expected, hull_count = MODULES[key]
    name = "SM_A01_" + key
    blend, glb, ucx = name + ".blend", name + ".glb", "UCX_" + name + ".glb"
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / blend), load_ui=False)
    check(bpy.context.scene.unit_settings.scale_length == 1, "Expected metres")
    scene = list(bpy.context.scene.objects)
    parts = [o for o in scene if not o.name.startswith("UCX_")]
    hulls = [o for o in scene if o not in parts]
    for o in scene:
        source_check(o)
    source = positions(parts)
    source_tris = sum(len(o.data.loop_triangles) for o in parts)
    hull_pts = {o.name: positions([o]) for o in hulls}
    check(len(hull_pts) == hull_count and all(o.hide_render for o in hulls), "Proxies")
    images = [im for im in bpy.data.images if im.source == "FILE"]
    check(
        len(images) == 6
        and all(im.packed_file and im.filepath.startswith("//textures/") for im in images),
        "Unpacked image",
    )
    for im in images:
        check(im.packed_file.data == (ROOT / im.filepath[2:]).read_bytes(), im.name)
    triangles = validate_glb(glb)
    (obj,) = read_glb(glb)
    data = obj.data
    coords = positions([obj])
    check(source == coords, "Source vs GLB vertex positions")
    check(len(data.loop_triangles) == triangles == source_tris, "Triangle count")
    check(len(data.uv_layers) == 1 and len(data.materials) > 1, "UV0/materials")
    check(
        all(
            len([n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]) == 3
            for m in data.materials
        ),
        "Unlinked maps after reimport",
    )
    uv = data.uv_layers.active.data
    density = []
    for t in data.loop_triangles:
        a, b, c = [uv[i].uv for i in t.loops]
        area = abs((b - a).cross(c - a)) * 0.5
        check(t.area > 1e-10 and isfinite(area) and area > 1e-11, "Degenerate face or UV")
        pixels = 512 if data.materials[t.material_index].name.endswith("Bronzo") else 1024
        density.append(pixels * (area / t.area) ** 0.5)
    low, high = bounds(coords)
    size = [round(b - a, 4) for a, b in zip(low, high)]
    print(key, size, low, high, triangles, min(density), max(density), flush=True)
    check(all(abs(a - b) < 0.02 for a, b in zip(size, expected)), "Metric envelope")
    check(
        all(abs(a + b) < 0.01 for a, b in zip(low[:2], high[:2])) and low[2] == 0,
        "Pivot",
    )
    if key == "Arco":
        clear_path(data)
    if key == "Parete":
        # PR 111, hypothetical palm patch centred on (2500,250,136) cm.
        # Wall centre at (2490,232,0), local -Y facing world +Y in UE.
        for x in range(4, 17, 2):
            for z in range(130, 143, 2):
                hit, p, normal, _ = obj.ray_cast((x / 100, -0.6, z / 100), (0, 1, 0))
                check(hit and abs(p.y + 0.18) < 1e-5 and normal.y < -0.999, "Palm patch")
        print("Parete: 49/49 palm samples on the same plane")
    proxies = read_glb(ucx)
    check({o.name: positions([o]) for o in proxies} == hull_pts, "Proxy reimport mismatch")
    for o in proxies:
        pts = positions([o])
        check(
            len(pts) == 8
            and all(len(set(axis)) == 2 for axis in zip(*pts))
            and len(o.data.loop_triangles) == 12,
            "Expected a separate box",
        )
        if key == "Arco":
            clear_path(o.data)
    return {
        "id": asset_id,
        "variant": name,
        "bounds_cm": [low, high],
        "dimensions_cm": size,
        "editable_parts": len(parts),
        "triangles": triangles,
        "texel_density_px_m": [round(min(density), 1), round(max(density), 1)],
        "convex_boxes_cm": {o.name: bounds(positions([o])) for o in proxies},
        "sha256": {k: digest(k) for k in (blend, glb, ucx)},
        "close": f"proof/{key}_vicino.jpg",
        "distance": f"proof/{key}_gioco.jpg",
    }


def baseline():
    """Read-only cross-check of the public integrated files without UE packages."""
    repo = ROOT.parents[1]
    sys.path.insert(0, str(repo / "scripts"))
    import first_descent_art as art
    import first_descent_rig as rig

    layout = repo / "Source/Eidolon/Dungeons/Data/abyss_001_authored.json"
    check(art.PLAN.read_bytes() == layout.read_bytes(), "Layout mismatch")
    kit_dir = repo / "Content/Eidolon/Environment/FirstDescent"
    kit = json.loads((kit_dir / "kit-manifest.json").read_bytes())
    specs = {entry["id"]: entry for entry in kit["assets"]}
    for key, (asset_id, size, _) in MODULES.items():
        check(specs[asset_id]["pivot"] == "bottom_center", "Pivot contract")
        if key != "Arco":
            check(specs[asset_id]["size_cm"] == list(size), "Kit contract")
    assembly = json.loads((kit_dir / "assembly-studies.json").read_bytes())
    floor = [
        i["position_cm"][2] for i in assembly["shell"] if i["asset_id"] == "env_asset_floor_stone"
    ]
    check(floor and set(floor) == {-18}, "Floor placement")

    legacy = art.verify()
    rig.verify_rig()
    for part in ("Catacombs", "Grate", "Crawler", "Descent", "Hall", "Court"):
        entry = legacy["meshes"][part]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(art.SOURCE / entry["file"]))
        (obj,) = bpy.context.scene.objects
        triangles = len(obj.data.loop_triangles)
        check(triangles == entry["triangles"] and len(obj.data.uv_layers) > 0, part)
        print(part, triangles, entry["sha256"])
    print("PASS: baseline manifest, rig and six static reimports")


if __name__ == "__main__":
    if "--baseline" in sys.argv:
        baseline()
    report = {
        "scene": "ch_02_sc_002",
        "storyboard": "ch_02_sb_002",
        "location": "env_abyss",
        "layout": "abyss_001",
        "pivot": "bottom_center",
        "floor_placement_z_cm": -18,
        "clear_width_height_cm": [200, 240],
        "wall_patch_local_cm": {"x": [4, 16], "y": -18, "z": [130, 142], "sample_count": 49},
        "route_studies": ["proof/asse_2055.jpg", "proof/asse_2500.jpg", "proof/spalla_parete.jpg"],
        "units": "cm in report, m in Blender and glTF",
        "rights": "Original Eidolon geometry and procedural textures. All rights reserved.",
        "owner": "Simone",
        "verified_with": bpy.app.version_string,
        "blender": "PASS",
        "unreal_5_9_0_import": "NON ESEGUITO",
        "gameplay": "NON ESEGUITO",
        "approved": False,
        "assets": [measure(k) for k in MODULES],
    }
    manifest = ROOT / "manifest.json"
    if "--write" in sys.argv:
        manifest.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf8")
    else:
        check(json.loads(manifest.read_bytes()) == report, "Manifest mismatch")
    print("PASS: 4 sources, 4 GLBs, 4 collision files")
