"""Layered deckle-edged sheets, with independent face and edge UVs. Coordinates in cm."""

from math import cos, sin

import bmesh
import bpy


def page(label, m, size, shape, nx=24, ny=28, edge=0.035, uv_box=(0, 0, 1, 1), smooth=True):
    w, h = size
    verts, faces, coords = [], [], []
    for top in (0, 1):
        for j in range(ny + 1):
            v = j / ny
            for i in range(nx + 1):
                u = i / nx
                x, y, z = shape((u - 0.5) * w, (v - 0.5) * h, u, v)
                verts.append((0.01 * x, 0.01 * y, 0.01 * (z + edge * top)))
    k = (nx + 1) * (ny + 1)

    def corner(i, j):
        return i + (nx + 1) * j

    def uv(i, j):
        a, b, c, d = uv_box
        return (a + (c - a) * i / nx, b + (d - b) * j / ny)

    for j in range(ny):
        for i in range(nx):
            pairs = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            ids = tuple(corner(*t) for t in pairs)
            faces.extend((ids[::-1], tuple(a + k for a in ids)))
            tex = tuple(uv(*t) for t in pairs)
            coords.extend((tuple((u, 0.965 + 0.025 * v) for u, v in tex[::-1]), tex))
    loop = (
        [corner(i, 0) for i in range(nx)]
        + [corner(nx, j) for j in range(ny)]
        + [corner(i, ny) for i in range(nx, 0, -1)]
        + [corner(0, j) for j in range(ny, 0, -1)]
    )
    for i, a in enumerate(loop):
        b = loop[(i + 1) % len(loop)]
        faces.append((a, b, b + k, a + k))
        u, v = i / len(loop), (i + 1) / len(loop)
        coords.append(((u, 0.014), (v, 0.014), (v, 0.023), (u, 0.023)))
    data = bpy.data.meshes.new(label)
    data.from_pydata(verts, [], faces)
    data.update()
    layer = data.uv_layers.new(name="UVMap")
    for p, c in zip(data.polygons, coords, strict=True):
        p.use_smooth = smooth and p.index < 2 * nx * ny
        for i, pt in zip(p.loop_indices, c, strict=True):
            layer.data[i].uv = pt
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    if m:
        data.materials.append(m)
    o = bpy.data.objects.new(label, data)
    bpy.context.collection.objects.link(o)
    return o


def rotate(x, y, a):
    return x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)
