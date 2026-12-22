"""Blender 4.3. All profiles in cm, data in m. One UV seam per sweep."""

from math import cos, sin, tau

import bmesh
import bpy
from mathutils import Vector

RIGHTS = "EIDOLON project rights holders, 2026. All rights reserved."


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.length_unit = "CENTIMETERS"


def surface(root, name):
    m = bpy.data.materials.new("M_Veyr_" + name)
    m.use_nodes = True
    m.use_backface_culling = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    shader = nodes.get("Principled BSDF")

    def node(t, x, y):
        a = nodes.new("ShaderNode" + t)
        a.location = (x, y)
        return a

    def tex(ch, y):
        path = root / "textures" / (name + "_" + ch + ".png")
        a = node("TexImage", -880, y)
        im = bpy.data.images.load(str(path))
        im.colorspace_settings.name = "sRGB" if ch == "BaseColor" else "Non-Color"
        im.filepath = "//textures/" + path.name
        data = path.read_bytes()
        im.pack(data=data, data_len=len(data))
        a.image = im
        return a.outputs["Color"]

    base = tex("BaseColor", 430)
    link(base, shader.inputs["Base Color"])
    separate = node("SeparateColor", -510, 20)
    link(tex("ORM", 20), separate.inputs[0])
    for a, b in (("Green", "Roughness"), ("Blue", "Metallic")):
        link(separate.outputs[a], shader.inputs[b])
    normal = node("NormalMap", -510, -340)
    link(tex("Normal", -380), normal.inputs["Color"])
    link(normal.outputs[0], shader.inputs["Normal"])
    return m


def sweep(label, material, rings, *, uv=None, wrap=False, smooth=True, repeat=1):
    """Close each end with a triangle fan, or join the profile back to its start."""
    n, k = len(rings[0]), len(rings)
    verts = [Vector(p) * 0.01 for r in rings for p in r]
    faces, coords = [], []
    if uv is None:
        lengths = [0]
        for j in range(k - 1 + int(wrap)):
            lengths.append(
                lengths[-1]
                + sum((verts[(j + 1) % k * n + i] - verts[j * n + i]).length for i in range(n)) / n
            )
        uv = [v / lengths[-1] for v in lengths]
    for j in range(k - 1 + int(wrap)):
        a, b = j * n, (j + 1) % k * n
        for i in range(n):
            l = (i + 1) % n
            faces.append((a + i, a + l, b + l, b + i))
            u, w = repeat * i / n, repeat * (i + 1) / n
            coords.append(((u, uv[j]), (w, uv[j]), (w, uv[j + 1]), (u, uv[j + 1])))
    sides = len(faces)
    if not wrap:
        for j in (0, k - 1):
            idx = len(verts)
            verts.append(sum(verts[j * n : (j + 1) * n], Vector()) / n)
            for i in range(n):
                ids = (i + 1, i) if j == 0 else (i, i + 1)
                faces.append((idx, *(j * n + r % n for r in ids)))
                coords.append(
                    [(0.5, 0.5)]
                    + [
                        (0.5 + 0.485 * cos(tau * r / n), 0.5 + 0.485 * sin(tau * r / n))
                        for r in ids
                    ]
                )
    me = bpy.data.meshes.new(label)
    me.from_pydata(verts, [], faces)
    me.update()
    layer = me.uv_layers.new(name="UVMap")
    for p, c in zip(me.polygons, coords, strict=True):
        p.use_smooth = smooth and p.index < sides
        for l, val in zip(p.loop_indices, c, strict=True):
            layer.data[l].uv = val
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    if material:
        me.materials.append(material)
    obj = bpy.data.objects.new(label, me)
    bpy.context.collection.objects.link(obj)
    return obj


def turn(name, m, profile, n=32, origin=(0, 0, 0), wall=False, deform=None, phase=0, **kw):
    rings = []
    for j, (r, h) in enumerate(profile):
        ring = []
        for i in range(n):
            a = tau * i / n + phase
            x, y, z = r * cos(a), r * sin(a), h
            if deform:
                x, y, z = deform(x, y, z, a, j)
            ring.append(Vector(origin) + Vector((x, -z, y) if wall else (x, y, z)))
        rings.append(ring)
    return sweep(name, m, rings, **kw)


def tube(name, m, path, width, n=8, axis=(1, 0, 0), ratio=1, **kw):
    pts = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(pts):
        tangent = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        v = tangent.cross(Vector(axis)).normalized()
        u = v.cross(tangent)
        w = width[i] if isinstance(width, list) else width
        rings.append(
            [p + w * (u * cos(tau * j / n) + v * ratio * sin(tau * j / n)) for j in range(n)]
        )
    return sweep(name, m, rings, **kw)


def deliver(root, name, asset_id, hulls):
    def select(objects):
        bpy.ops.object.select_all(action="DESELECT")
        for ob in objects:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]

    def export(label, visual):
        bpy.ops.export_scene.gltf(
            filepath=str(root / (label + ".glb")),
            use_selection=True,
            export_format="GLB",
            export_animations=False,
            export_texcoords=visual,
            export_tangents=visual,
            export_copyright=RIGHTS,
            export_image_format="AUTO",
        )

    parts = [o for o in bpy.context.scene.objects if o not in hulls]
    radius = max(v.co.length for o in parts for v in o.data.vertices)
    mid = (
        max(v.co.z for o in parts for v in o.data.vertices)
        + min(v.co.z for o in parts for v in o.data.vertices)
    ) / 2
    for i, o in enumerate(hulls):
        o.name = "UCX_" + name + f"_{i:02d}"
    select(hulls)
    export("UCX_" + name, False)
    for o in hulls:
        o.hide_set(True)
        o.hide_render = True
    select(parts)
    bpy.context.scene["asset_id"] = asset_id
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                sp = area.spaces.active
                sp.region_3d.view_distance = 1.7 * radius
                sp.region_3d.view_location = (0, 0, mid)
                sp.region_3d.view_rotation = Vector((0.27, -1, 0.16)).to_track_quat("Z", "Y")
                sp.clip_start = 0.001
                sp.shading.color_type = "TEXTURE"
                sp.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(
        filepath=str(root / (name + ".blend")), compress=True, relative_remap=False
    )
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = obj.data.name = name
    export(name, True)
