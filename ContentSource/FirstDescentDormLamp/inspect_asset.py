"""Fail on broken sources, art streams, topology, collision or GLB round trip."""

import json
import struct
from hashlib import sha256
from math import isfinite

import bmesh
import bpy
from mathutils import Vector

from workshop import RIGHTS


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read_glb(path):
    data = path.read_bytes()
    signature, v, size, length, kind = struct.unpack_from("<4sIII4s", data)
    check((signature, v, size, kind) == (b"glTF", 2, len(data), b"JSON"), path.name)
    doc = json.loads(data[20 : 20 + length])
    check(doc["asset"]["copyright"] == RIGHTS, "copyright")
    check(not any(k in doc for k in ("skins", "animations", "cameras")), "nonstatic")
    check(len(doc["buffers"]) == 1 and "uri" not in doc["buffers"][0], "external buffer")
    check(
        all(not {"matrix", "scale", "rotation", "translation"} & x.keys() for x in doc["nodes"]),
        "transform",
    )
    return doc, memoryview(data)[28 + length :]


def validate_maps(path, families):
    doc, data = read_glb(path)
    check(len(doc["nodes"]) == len(doc["meshes"]) == 1, "visual count")
    images = doc["images"]

    def blob(index):
        v = doc["bufferViews"][index]
        offset = v.get("byteOffset", 0)
        return data[offset : offset + v["byteLength"]]

    def stream(index, n):
        a = doc["accessors"][index]
        check(a["componentType"] == 5126 and a["type"] == "VEC" + str(n), "format")
        return struct.iter_unpack("<" + str(n) + "f", blob(a["bufferView"]))

    def image(field):
        return images[doc["textures"][field["index"]]["source"]]["name"]

    check(len(images) == 3 * len(families), "image count")
    for im in images:
        png = path.parent / "textures" / (im["name"] + ".png")
        check(
            im["mimeType"] == "image/png" and blob(im["bufferView"]) == png.read_bytes(), png.name
        )
    tris = 0
    used = set()
    for part in doc["meshes"][0]["primitives"]:
        m = doc["materials"][part["material"]]
        family = m["name"].removeprefix("M_Dorm_")
        used.add(family)
        p = m["pbrMetallicRoughness"]
        check(
            image(p["baseColorTexture"]) == family + "_BaseColor"
            and image(p["metallicRoughnessTexture"]) == family + "_ORM"
            and image(m["normalTexture"]) == family + "_Normal",
            family,
        )
        if family == "Mica":
            check(
                image(m["emissiveTexture"]) == "Mica_BaseColor"
                and abs(
                    m["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] - 3.1
                )
                < 1e-5,
                "mica emission",
            )
        attrs = part["attributes"]
        for n, t in zip(stream(attrs["NORMAL"], 3), stream(attrs["TANGENT"], 4), strict=True):
            check(
                abs(Vector(n).length - 1) < 0.001
                and abs(Vector(t[:3]).length - 1) < 0.001
                and abs(Vector(n).dot(Vector(t[:3]))) < 0.001
                and abs(t[3]) == 1,
                "tangent",
            )
        tris += doc["accessors"][part["indices"]]["count"] // 3
    check(used == set(families), "material list")
    return tris


def mesh(o, hull=False, reimport=False):
    check(
        o.type == "MESH"
        and o.location.length < 1e-7
        and (o.scale - Vector((1, 1, 1))).length < 1e-7,
        "type/units",
    )
    bm = bmesh.new()
    bm.from_mesh(o.data)
    if reimport:
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-7)
    bm.normal_update()
    check(
        all(e.is_manifold and e.is_contiguous for e in bm.edges), o.name + " winding or open edge"
    )
    check(
        bm.calc_volume(signed=True) > 0 and min(f.calc_area() for f in bm.faces) > 1e-11,
        o.name + " area or volume",
    )
    if hull:
        for f in bm.faces:
            check(
                max(f.normal.dot(v.co - f.verts[0].co) for v in bm.verts) < 1e-5,
                o.name + " concave proxy",
            )
    else:
        (uv,) = o.data.uv_layers
        for t in o.data.loop_triangles:
            a, b, c = [uv.data[i].uv for i in t.loops]
            check(t.area > 1e-11 and abs((b - a).cross(c - a)) > 1e-10, "degenerate triangle or UV")
    bm.free()
    coords = {tuple(o.matrix_world @ v.co) for v in o.data.vertices}
    check(all(isfinite(val) for p in coords for val in p), "non-finite coordinates")
    return coords


def reopen(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    return list(bpy.context.scene.objects)


def inspect(root, name, asset, families, count, expected, pivot):
    blend, glb, ucx = [root / x for x in (name + ".blend", name + ".glb", "UCX_" + name + ".glb")]
    bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False)
    s = bpy.context.scene
    check(s.unit_settings.scale_length == 1 and s["asset_id"] == asset, "scale/id")
    parts = [o for o in s.objects if not o.name.startswith("UCX_")]
    hulls = [o for o in s.objects if o not in parts]
    check(len(hulls) == count and all(o.hide_render for o in hulls), "proxy count")
    proxy = {o.name: mesh(o, True) for o in hulls}
    source = set().union(*(mesh(o) for o in parts))
    source_tris = sum(len(o.data.loop_triangles) for o in parts)
    maps = [i for i in bpy.data.images if i.source == "FILE"]
    check(len(maps) == 3 * len(families), "packed count")
    for im in maps:
        check(
            im.filepath.startswith("//textures/")
            and im.packed_file
            and im.packed_file.data == (root / im.filepath[2:]).read_bytes(),
            im.name,
        )
        check(
            im.colorspace_settings.name == ("sRGB" if "BaseColor" in im.filepath else "Non-Color"),
            im.name,
        )
    tris = validate_maps(glb, families)
    (obj,) = reopen(glb)
    pts = mesh(obj, reimport=True)
    check(source == pts and tris == source_tris == len(obj.data.loop_triangles), "round trip")
    check({m.name for m in obj.data.materials} == {"M_Dorm_" + f for f in families}, "materials")
    limits = [[round(fn(a) * 100, 4) for a in zip(*pts)] for fn in (min, max)]
    dims = [round(b - a, 4) for a, b in zip(*limits)]
    check(
        all(abs(a - b) < 0.08 for a, b in zip(expected, dims, strict=True)), f"dimensions cm {dims}"
    )
    read_glb(ucx)
    objects = reopen(ucx)
    check(proxy == {o.name: mesh(o, True, True) for o in objects}, "hull roundtrip")
    report = {
        "asset_id": asset,
        "rights": RIGHTS,
        "author": "Team Simone / Eidolon",
        "blender": bpy.app.version_string,
        "editable_parts": len(parts),
        "visual_triangles": tris,
        "materials": families,
        "embedded_png": len(maps),
        "uv_channels": 1,
        "bounds_cm": limits,
        "size_cm": dims,
        "pivot": pivot,
        "collision_triangles": {o.name: len(o.data.loop_triangles) for o in objects},
        "sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in (blend, glb, ucx)},
        "checks": "PASS: closed parts, winding, area, UV area, tangent basis, packed PNG bytes, PBR slots, identity transforms, exact positions and triangle count after import, convex proxies",
        "unreal_5_9_0": "NON ESEGUITO",
        "game": "NON ESEGUITO",
    }
    print(report)
    (root / "manifest.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
