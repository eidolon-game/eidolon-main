"""Eidolon, Catacombe 01. Blender 4.3.2, factory startup. Units are metres."""

import random
import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
RIGHTS = "EIDOLON project rights holders, 2026. All rights reserved."
TONES = {
    "Calcare": (1, 0.95, 0.84),
    "Cenere": (0.76, 0.79, 0.79),
    "Ardesia": (0.39, 0.46, 0.52),
    "Malta": (0.21, 0.22, 0.23),
    "Tufo": (0.87, 0.78, 0.65),
    "Bronzo": (1, 1, 1),
}
STONE = ["Calcare", "Cenere", "Tufo", "Cenere"]
rng = random.Random()


def materials():
    images = {}
    for key, tint in TONES.items():
        family = "Metal" if key == "Bronzo" else "Stone"
        mat = bpy.data.materials.new("M_A01_" + key)
        mat.use_nodes = True
        mat.use_backface_culling = True
        mat.diffuse_color = (
            (0.45, 0.23, 0.08, 1) if family == "Metal" else tuple(0.23 * x for x in tint) + (1,)
        )
        nodes, connect = mat.node_tree.nodes, mat.node_tree.links.new
        bs = nodes.get("Principled BSDF")

        def node(kind, x, y, nodes=nodes):
            a = nodes.new("ShaderNode" + kind)
            a.location = (x, y)
            return a

        def tex(channel, y, family=family):
            k = family + "_" + channel
            if k not in images:
                im = bpy.data.images.load(str(ROOT / "textures" / (k + ".png")))
                im.colorspace_settings.name = "sRGB" if channel == "BaseColor" else "Non-Color"
                payload = (ROOT / "textures" / (k + ".png")).read_bytes()
                im.filepath = "//textures/" + k + ".png"
                im.pack(data=payload, data_len=len(payload))
                images[k] = im
            a = node("TexImage", -960, y)
            a.image = images[k]
            return a.outputs["Color"]

        mix = node("Mix", -490, 430)
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        mix.inputs[7].default_value = (*tint, 1)
        connect(tex("BaseColor", 430), mix.inputs[6])
        connect(mix.outputs[2], bs.inputs["Base Color"])
        channels = node("SeparateColor", -510, 40)
        connect(tex("ORM", 40), channels.inputs[0])
        connect(channels.outputs["Green"], bs.inputs["Roughness"])
        connect(channels.outputs["Blue"], bs.inputs["Metallic"])
        normal = node("NormalMap", -480, -330)
        connect(tex("Normal", -330), normal.inputs["Color"])
        connect(normal.outputs[0], bs.inputs["Normal"])


def group(name):
    global label, verts, faces, slots, offset, yaw
    label, verts, faces, slots = name, [], [], []
    offset, yaw = Vector((0, 0, 0)), 0


def pose(x=0, y=0, z=0, angle=0):
    global offset, yaw
    offset, yaw = Vector((x, y, z)), angle


def mesh(collider=False):
    data = bpy.data.meshes.new(label)
    data.from_pydata(verts, [], faces)
    if not collider:
        palette = list(dict.fromkeys(slots))
        for m in palette:
            data.materials.append(bpy.data.materials["M_A01_" + m])
        for p, m in zip(data.polygons, slots):
            p.material_index = palette.index(m)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    if not collider:
        uv = data.uv_layers.new(name="UV0")
        # Dominant plane per facet, continuous across coplanar faces. A
        # material-specific phase avoids stamped repeats between courses.
        phases = {}
        for face in data.polygons:
            n = face.normal
            axis = max(range(3), key=lambda k: abs(n[k]))
            u, v = [(1, 2), (0, 2), (0, 1)][axis]
            sign = (1 if n[axis] > 0 else -1) * (-1 if axis == 1 else 1)
            key = data.materials[face.material_index].name
            rate = 2 if key.endswith("Bronzo") else 1
            if key not in phases:
                phases[key] = (rng.random(), rng.random())
            a, b = phases[key]
            for i in face.loop_indices:
                p = data.vertices[data.loops[i].vertex_index].co
                uv.data[i].uv = (sign * p[u] * rate + a, p[v] * rate + b)
    ob = bpy.data.objects.new(label, data)
    bpy.context.collection.objects.link(ob)
    return ob


def sweep(rings, material):
    """Loft closed profiles in order. All contours have the same topology."""
    start = len(verts)
    n = len(rings[0])
    c, s = cos(yaw), sin(yaw)
    for ring in rings:
        assert len(ring) == n
        for x, y, z in ring:
            verts.append(offset + Vector((x * c - y * s, x * s + y * c, z)))
    before = len(faces)
    faces.append(tuple(reversed(range(start, start + n))))
    for j in range(len(rings) - 1):
        a = start + n * j
        for i in range(n):
            b, d = a + i, a + (i + 1) % n
            faces.append((b, d, d + n, b + n))
    faces.append(tuple(range(len(verts) - n, len(verts))))
    slots.extend([material] * (len(faces) - before))


def bevel(poly, width):
    pts = list(map(Vector, poly))
    result = []
    for i, p in enumerate(pts):
        v = (pts[i - 1] - p).normalized()
        w = (pts[(i + 1) % len(pts)] - p).normalized()
        result.append(p + (v + w) * (width / max(0.28, abs(v.cross(w)))))
    return result


def tablet(poly, front, back, mat, lip=0.006, floor=False):
    # Extrusion in Y for wall relief, in Z for paving (front is then top).
    def ring(path, depth):
        return [(x, y, depth) if floor else (x, depth, y) for x, y in path]

    if lip:
        inset = bevel(poly, lip)
        d = lip if front < back else -lip
        rings = [ring(inset, front), ring(poly, front + d), ring(poly, back - d), ring(inset, back)]
    else:
        rings = [ring(poly, front), ring(poly, back)]
    sweep(rings, mat)


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def worn(poly, size):
    """Asymmetric chisel cuts at the corners of a single ashlar."""
    pts = list(map(Vector, poly))
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1] - p, pts[(i + 1) % len(pts)] - p
        d = min(a.length * 0.23, b.length * 0.23, size * rng.uniform(0.52, 1.15))
        out.extend([p + a.normalized() * d, p + b.normalized() * d * rng.uniform(0.55, 1.28)])
    return out


def course(x, profile, mat, cut=0.064, depth=1):
    """Stonework turned on an eight-sided plan. Profile is (Z, half width)."""
    rings = []
    for z, r in profile:
        q = r - min(cut, r * 0.52)
        rings.append(
            [
                (x + a, b * depth, z)
                for a, b in [(-q, -r), (q, -r), (r, -q), (r, q), (q, r), (-q, r), (-r, q), (-r, -q)]
            ]
        )
    sweep(rings, mat)


def band(x, z, width, radius, mat, lip=0.007, **kw):
    course(
        x,
        [
            (z, radius - lip),
            (z + lip, radius),
            (z + width - lip, radius),
            (z + width, radius - lip),
        ],
        mat,
        **kw,
    )


def flute(x, y, profile, mat, steps=12):
    sweep(
        [
            [
                (x + r * cos(a * 2 * pi / steps), y + r * sin(a * 2 * pi / steps), z)
                for a in range(steps)
            ]
            for z, r in profile
        ],
        mat,
    )


def stud(x, z, y, r, mat="Bronzo", floor=False):
    rings = []
    for p, h in [(1, -0.22), (1, 0.15), (0.73, 0.42), (0.32, 0.56)]:
        path = [(x + p * r * cos(i * pi / 6), z + p * r * sin(i * pi / 6)) for i in range(12)]
        rings.append([(a, b, y + r * h) if floor else (a, y - r * h, b) for a, b in path])
    sweep(rings, mat)


def spray(x, y, z, size, mat):
    """A palmette cut into five folded leaves, in low relief."""
    for k in range(-2, 3):
        a = k * 0.49
        length = size * (1 - abs(k) * 0.135)
        path = [
            (-0.03, 0.1),
            (-0.109, 0.53),
            (-0.084, 0.78),
            (0, 1),
            (0.084, 0.78),
            (0.109, 0.53),
            (0.03, 0.1),
        ]

        def xyz(u, v, d, length=length, a=a):
            return (
                x + length * (u * cos(a) + v * sin(a)),
                y - d * length,
                z + length * (v * cos(a) - u * sin(a)),
            )

        points = [xyz(u, v, 0.016) for u, v in path]
        start = len(verts)
        sweep([[xyz(u, v, -0.035) for u, v in path], points], mat)
        faces.pop()
        slots.pop()
        verts.append(
            offset
            + Vector(
                (
                    cos(yaw) * x - sin(yaw) * (y - 0.14 * length),
                    sin(yaw) * x + cos(yaw) * (y - 0.14 * length),
                    z + 0.18 * length,
                )
            )
        )
        for i in range(7):
            faces.append((start + 7 + i, start + 7 + (i + 1) % 7, len(verts) - 1))
            slots.append(mat)
    stud(x, z + 0.04 * size, y - 0.018 * size, 0.135 * size)


def foot(x, scale=1):
    band(x, 0, 0.138, 0.4 * scale, "Ardesia", 0.018)
    course(
        x,
        [
            (0.138, 0.36 * scale),
            (0.172, 0.38 * scale),
            (0.212, 0.38 * scale),
            (0.245, 0.343 * scale),
            (0.295, 0.334 * scale),
            (0.322, 0.298 * scale),
        ],
        "Calcare",
    )
    band(x, 0.322, 0.032, 0.311 * scale, "Bronzo")
    band(x, 0.354, 0.085, 0.317 * scale, "Ardesia", 0.013)


def arch():
    # Exit frame, not the movable combat gate. Clear also at X = +/- 1 m.
    for sign in (-1, 1):
        x = sign * 1.52
        group("Piedritto " + str(sign))
        foot(x, 0.92)
        for i in range(5):
            band(
                x,
                0.439 + i * 0.262,
                0.261,
                0.271 + rng.uniform(-0.003, 0.003),
                rng.choice(STONE),
                0.012,
                cut=0.043,
            )
        for face in (0, pi):
            pose(x, angle=face)
            for dx in (-0.127, 0, 0.127):
                r = 0.065 if dx == 0 else 0.051
                flute(
                    dx,
                    -0.264,
                    [
                        (0.439, r * 0.85),
                        (0.47, r),
                        (0.63, r),
                        (1.66, r * 0.81),
                        (1.72, r),
                        (1.749, r * 0.9),
                    ],
                    "Ardesia",
                )
                for h in (0.48, 1.675):
                    flute(
                        dx,
                        -0.264,
                        [(h, r), (h + 0.006, r + 0.006), (h + 0.023, r + 0.006), (h + 0.029, r)],
                        "Bronzo",
                    )
            pose()
        band(x, 1.749, 0.064, 0.305, "Ardesia")
        course(x, [(1.813, 0.31), (1.837, 0.349), (1.955, 0.35), (1.96, 0.367)], "Calcare")
        for face in (0, pi):
            pose(x, angle=face)
            for k in (-1, 0, 1):
                spray(0.168 * k, -0.35, 1.84, 0.114, "Bronzo")
            pose()
        band(x, 1.96, 0.04, 0.368, "Ardesia")
        mesh()
    group("Conci radiali")

    # Elliptical archivolt with sixteen joints and a central key.
    def arc(a, d):
        return ((1.26 + d * 1.66) * sin(a), 2 + (0.71 + d) * cos(a))

    for j in range(-8, 9):
        a, b = (j - 0.5) * pi / 17, (j + 0.5) * pi / 17
        for d0, d1, depth, m, lip in [
            (0, 0.047, 0.318, "Calcare", 0.007),
            (0.047, 0.074, 0.332, "Ardesia", 0.004),
            (0.074, 0.088, 0.336, "Bronzo", 0.002),
            (0.088, 0.249, 0.3 + rng.uniform(-0.013, 0.014), rng.choice(STONE), 0.009),
            (0.249, 0.289, 0.326, "Ardesia", 0.005),
        ]:
            if m in STONE:
                depth_stone = depth
            p = [arc(a, d0), arc(b, d0), arc(b, d1), arc(a, d1)]
            tablet(p, -depth, depth, m, lip)
        for face in (0, pi):
            pose(angle=face)
            if j:
                x, z = arc((a + b) / 2, 0.171)
                if j % 2 == 0:
                    stud(x, z, -depth_stone, 0.023)
            pose()
    # Spandrels follow the same joint positions and close the top.
    for sign in (-1, 1):
        boundary = [arc((i + 0.5) * pi / 17, 0.289) for i in range(9)]
        for i, (l, r) in enumerate(pairwise(boundary)):
            left, right = l[0], r[0]
            tablet(
                [(sign * left, l[1]), (sign * right, r[1]), (sign * right, 3), (sign * left, 3)],
                -0.221,
                0.221,
                rng.choice(STONE),
                0.002,
            )
        tablet(
            [
                (sign * boundary[-1][0], 2),
                (sign * 1.888, 2),
                (sign * 1.888, 3),
                (sign * boundary[-1][0], 3),
            ],
            -0.222,
            0.222,
            "Ardesia",
            0.006,
        )
    tablet(rect(-boundary[0][0], boundary[0][1], boundary[0][0], 3), -0.22, 0.22, "Cenere", 0)
    mesh()
    group("Chiave e imposte")
    for face in (0, pi):
        pose(angle=face)
        tablet(
            [(-0.188, 3), (-0.113, 2.699), (0, 2.613), (0.113, 2.699), (0.188, 3)],
            -0.381,
            -0.26,
            "Ardesia",
            0.013,
        )
        tablet(
            [(-0.15, 2.978), (-0.091, 2.724), (0, 2.66), (0.091, 2.724), (0.15, 2.978)],
            -0.395,
            -0.37,
            "Tufo",
            0.006,
        )
        spray(0, -0.395, 2.737, 0.17, "Bronzo")
        for sign in (-1, 1):
            # Stepped carved brow over each springing point.
            for k in range(3):
                x = sign * (1.683 - 0.181 * k)
                z = [2.77, 2.876, 2.949][k]
                tablet(
                    worn(rect(x - 0.086, z - 0.045, x + 0.086, z + 0.045), 0.018),
                    -0.252,
                    -0.213,
                    "Ardesia",
                    0.005,
                )
        pose()
    mesh()


def clamp(x, z, y, w=0.115, floor=False):
    """Butterfly cramp and pins, bridging a masonry joint."""
    path = [
        (x + u * w, z + v * w)
        for u, v in [(-1, -0.38), (0, -0.17), (1, -0.38), (1, 0.38), (0, 0.17), (-1, 0.38)]
    ]
    # Concave at the waist, hence no automatic inset.
    tablet(path, y, y + (-0.022 if floor else 0.022), "Bronzo", 0, floor)
    if not floor:
        for dx in (-0.7, 0.7):
            stud(x + w * dx, z, y, 0.12 * w, "Ardesia")


def wall():
    group("Lit de mortier")
    tablet(rect(-2, 0, 2, 3), -0.143, 0.143, "Malta", 0.003)
    mesh()
    group("Appareil alterné")
    z = 0.31
    for row, h in enumerate([0.267, 0.312, 0.27, 0.374, 0.296, 0.345, 0.31, 0.215]):
        end = z + h
        div = (
            [-2]
            + [
                p + rng.uniform(-0.082, 0.082)
                for p in ([-1.42, -0.62, 0.31, 1.05] if row % 2 else [-1.12, -0.28, 0.64, 1.52])
            ]
            + [2]
        )
        for j, (a, b) in enumerate(pairwise(div)):
            front = (
                -0.180 if row in (3, 4) and a < 0.55 and b > -0.55 else -rng.uniform(0.158, 0.18)
            )
            p = [
                (a + 0.003, z + 0.004),
                (b - 0.003, z + 0.004),
                (b - 0.003, end - 0.004),
                (a + 0.003, end - 0.004),
            ]
            tablet(
                worn(p, 0.051),
                front,
                rng.uniform(0.16, 0.18),
                rng.choice(STONE),
                rng.uniform(0.009, 0.014),
            )
            if row in (1, 5) and j == 2:
                clamp(a, z + h * 0.5, -0.182)
        z = end
    mesh()
    group("Socle et larmier")
    for i in range(-2, 2):
        for lo, hi, d, mat in [
            (0, 0.18, 0.25, "Ardesia"),
            (0.18, 0.24, 0.231, "Calcare"),
            (0.24, 0.31, 0.204, "Cenere"),
            (z, 2.788, 0.202, "Ardesia"),
            (2.788, 2.824, 0.216, "Tufo"),
            (2.824, 2.951, 0.226, "Cenere"),
            (2.951, 3, 0.25, "Ardesia"),
        ]:
            tablet(rect(i, lo, i + 1, hi), -d, d, mat, min(0.012, (hi - lo) * 0.23))
        for face in (0, pi):
            pose(i + 0.5, angle=face)
            for k in range(-3, 4):
                x = k * 0.142
                tablet(
                    worn(rect(x - 0.05, 2.826, x + 0.05, 2.946), 0.014), -0.245, -0.212, "Ardesia"
                )
            pose()
    mesh()
    for x in (-1.372, 1.372):
        group("Niche aveugle " + str(x))
        for face in (0, pi):
            pose(x, angle=face)

            # Radiating voussoirs around a recessed, capped panel.
            def radial(i, r):
                a = pi * (i / 9 - 0.5)
                return r * sin(a), 1.91 + r * cos(a)

            for i in range(9):
                tablet(
                    [
                        radial(i, 0.362),
                        radial(i + 1, 0.362),
                        radial(i + 1, 0.506),
                        radial(i, 0.506),
                    ],
                    -0.226 - rng.uniform(0, 0.011),
                    -0.13,
                    rng.choice(STONE),
                    0.009,
                )
            tablet(
                [(-0.362, 0.642), (0.362, 0.642)] + [radial(i, 0.362) for i in range(9, -1, -1)],
                -0.189,
                -0.129,
                "Ardesia",
                0.012,
            )
            for sign in (-1, 1):
                for i in range(4):
                    xs = sign * 0.434
                    tablet(
                        worn(
                            rect(xs - 0.07, 0.642 + i * 0.317, xs + 0.07, 0.956 + i * 0.317), 0.018
                        ),
                        -0.223,
                        -0.13,
                        rng.choice(STONE),
                        0.007,
                    )
                tablet(rect(xs - 0.093, 1.853, xs + 0.093, 1.91), -0.243, -0.213, "Ardesia")
            for i in range(-3, 4):
                u = i * 0.09
                top = 2.179 - 0.11 * (i / 3) ** 2
                tablet(
                    [
                        (u - 0.034, 0.757),
                        (u - 0.034, top - 0.12),
                        (u, top),
                        (u + 0.034, top - 0.12),
                        (u + 0.034, 0.757),
                    ],
                    -0.207,
                    -0.185,
                    "Cenere",
                    0.006,
                )
            tablet(
                [
                    (-0.383, 0.523),
                    (-0.535, 0.62),
                    (-0.535, 0.682),
                    (0.535, 0.682),
                    (0.535, 0.62),
                    (0.383, 0.523),
                ],
                -0.244,
                -0.143,
                "Ardesia",
                0.009,
            )
            tablet(rect(-0.453, 0.582, 0.453, 0.6), -0.25, -0.217, "Bronzo", 0.003)
            spray(0, -0.212, 1.882, 0.257, "Bronzo")
            tablet(
                [(-0.116, 1.88), (0, 1.442), (0.116, 1.88), (0, 2.18)],
                -0.212,
                -0.188,
                "Ardesia",
                0.005,
            )
            stud(0, 1.742, -0.212, 0.03)
        pose()
        mesh()


def pier():
    group("Plinto e fusto")
    foot(0)
    for i in range(7):
        band(
            0,
            0.439 + i * 0.279,
            0.278,
            0.241 + rng.uniform(-0.002, 0.002),
            rng.choice(STONE),
            0.012,
            cut=0.056,
        )
    mesh()
    group("Fasci di nervature")
    for side in range(4):
        pose(angle=side * pi / 2)
        for k in (-1, 0, 1):
            x = k * 0.108
            r = 0.057 if k == 0 else 0.039
            flute(
                x,
                -0.238,
                [
                    (0.439, r * 0.8),
                    (0.535, r),
                    (0.78, r),
                    (1.975, r * 0.86),
                    (2.31, r),
                    (2.392, r * 0.72),
                ],
                "Ardesia",
            )
            for z in (0.52, 2.263):
                flute(
                    x,
                    -0.238,
                    [(z, r), (z + 0.01, r + 0.007), (z + 0.033, r + 0.007), (z + 0.043, r)],
                    "Bronzo",
                )
        flute(
            0.217,
            0.217,
            [
                (0.439, 0.067),
                (0.496, 0.084),
                (0.55, 0.074),
                (2.29, 0.061),
                (2.35, 0.078),
                (2.392, 0.071),
            ],
            "Calcare",
            16,
        )
        for z in (0.516, 2.298):
            flute(
                0.217,
                0.217,
                [(z, 0.081), (z + 0.014, 0.088), (z + 0.044, 0.088), (z + 0.057, 0.078)],
                "Ardesia",
                16,
            )
    pose()
    mesh()
    group("Capitello")
    band(0, 2.392, 0.06, 0.312, "Cenere")
    band(0, 2.452, 0.031, 0.306, "Bronzo")
    course(
        0,
        [(2.483, 0.291), (2.545, 0.31), (2.586, 0.348), (2.813, 0.348), (2.854, 0.377)],
        "Ardesia",
        0.084,
    )
    band(0, 2.854, 0.048, 0.369, "Calcare")
    band(0, 2.902, 0.098, 0.4, "Cenere", 0.014)
    for i in range(4):
        pose(angle=i * pi / 2)
        for k in (-1, 1):
            tablet(
                [
                    (k * 0.139, 2.56),
                    (k * 0.259, 2.583),
                    (k * 0.287, 2.83),
                    (k * 0.192, 2.83),
                    (k * 0.189, 2.69),
                ],
                -0.366,
                -0.289,
                "Tufo",
                0.011,
            )
            stud(k * 0.232, 2.758, -0.366, 0.023)
        spray(0, -0.349, 2.602, 0.205, "Bronzo")
    mesh()


def pavement():
    group("Letto e lastre")
    tablet(rect(-1, -1, 1, 1), -0.052, -0.18, "Malta", 0.005, True)

    # Radial paving with a sixteen-sided centre. Pavers are inset below a
    # single continuous walking plane, including the metal cramp heads.
    def radial(i, r, square=False):
        a = i * pi / 8
        u, v = cos(a), sin(a)
        d = r / max(abs(u), abs(v)) if square else r
        return u * d, v * d

    def wedge(i, j, r1, r2, sq1=False, sq2=False):
        return [radial(i, r1, sq1), radial(j, r1, sq1), radial(j, r2, sq2), radial(i, r2, sq2)]

    tablet([radial(i, 0.374) for i in range(16)], -0.004, -0.084, "Cenere", 0.009, True)
    for i in range(16):
        for a, b, lo, hi, mat, lip in [
            (0.38, 0.61, False, False, rng.choice(STONE), 0.006),
            (0.614, 0.674, False, False, "Ardesia", 0.004),
            (0.678, 0.864, False, True, rng.choice(STONE), 0.007),
        ]:
            p = wedge(i, i + 1, a, b, lo, hi)
            tablet(worn(p, 0.022), -rng.uniform(0.002, 0.006), -0.069, mat, lip, True)
        tablet(wedge(i, i + 1, 0.636, 0.651), -0.0005, -0.014, "Bronzo", 0.002, True)
    mesh()
    group("Bordo e tarsie")
    for i in range(4):
        pose(angle=i * pi / 2)
        for j in range(5):
            x = -0.999 + j * 0.373
            tablet(worn(rect(x, -1, x + 0.371, -0.868), 0.019), 0, -0.075, "Ardesia", 0.005, True)
        for h in (-1, 1):
            clamp(h * 0.32, -0.78, -0.001, 0.086, True)
        # Recessed chevron pieces follow the wearing course.
        tablet(
            [(0, -0.329), (0.071, -0.184), (0, -0.068), (-0.071, -0.184)],
            -0.001,
            -0.021,
            "Ardesia",
            0.005,
            True,
        )
        tablet(
            [(0, -0.296), (0.042, -0.182), (0, -0.123), (-0.042, -0.182)],
            0,
            -0.012,
            "Bronzo",
            0.002,
            True,
        )
    mesh()


def proxy(name, i, bounds):
    group(f"UCX_{name}_{i:02}")
    x0, y0, z0, x1, y1, z1 = bounds
    tablet(rect(x0, z0, x1, z1), y0, y1, "", 0)
    return mesh(True)


def export(path, objects, visual):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        use_selection=True,
        export_format="GLB",
        export_tangents=visual,
        export_animations=False,
        export_copyright=RIGHTS,
        export_image_format="AUTO",
    )


def make(key, fn, bounds):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = "METRIC"
    rng.seed({"Arco": 529, "Parete": 530, "Pilastro": 531, "Lastricato": 532}[key])
    materials()
    fn()
    name = "SM_A01_" + key
    parts = list(bpy.context.scene.objects)
    # Author paving from its walking plane, then put the pivot on the
    # underside per kit-manifest. The assembly places it at Z = -18 cm.
    if key == "Lastricato":
        for part in parts:
            for vertex in part.data.vertices:
                vertex.co.z += 0.18
            part.data.update()

    hulls = [proxy(name, i, b) for i, b in enumerate(bounds)]
    export(ROOT / ("UCX_" + name + ".glb"), hulls, False)
    bpy.ops.object.select_all(action="DESELECT")
    for hull in hulls:
        hull.display_type = "WIRE"
        hull.hide_render = True
        hull.hide_set(True)
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 5
                view.region_3d.view_location.z = 0 if key == "Lastricato" else 1.5
                view.shading.color_type = "MATERIAL"
                view.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / (name + ".blend")), relative_remap=False)
    # Merge only the export copy. Preserve the editable components on disk.
    if len(parts) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = obj.data.name = name
    tri = obj.modifiers.new("Triangulation", "TRIANGULATE")
    bpy.ops.object.modifier_apply(modifier=tri.name)
    export(ROOT / (name + ".glb"), [obj], True)


assets = {
    "Parete": (wall, [(-2, -0.25, 0, 2, 0.25, 3)]),
    "Pilastro": (pier, [(-0.4, -0.4, 0, 0.4, 0.4, 3)]),
    "Lastricato": (pavement, [(-1, -1, 0, 1, 1, 0.18)]),
    "Arco": (
        arch,
        [
            (-1.888, -0.35, 0, -1.152, 0.35, 3),
            (1.152, -0.35, 0, 1.888, 0.35, 3),
            (-1.152, -0.32, 2.40, 1.152, 0.32, 3),
            (-1.152, -0.32, 2.23, -1, 0.32, 2.40),
            (1, -0.32, 2.23, 1.152, 0.32, 2.40),
        ],
    ),
}
if __name__ == "__main__":
    keys = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else assets
    for key in keys:
        make(key, *assets[key])
