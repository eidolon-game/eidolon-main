"""Child's wooden sword. Two separate hand-cut blanks and their lashings, cm."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from inspect_asset import inspect
from workshop import deliver, start, surface, sweep

NAME = "SM_NoahWoodenSword"
ID = "prop_noah_wooden_sword"
PIVOT = "Centre of palm, 5.2 cm above butt, blade +Z, front -Y in Blender"
Z = 5.8


def bevel(width, thickness, b, c):
    x, y = width, thickness
    return [
        (-x + b, -y),
        (0, -y),
        (x - b, -y),
        (x - 0.19 * b, -y + 0.62 * c),
        (x, -y + c),
        (x, y - c),
        (x - 0.25 * b, y - 0.5 * c),
        (x - b, y),
        (0, y),
        (-x + b, y),
        (-x + 0.22 * b, y - 0.55 * c),
        (-x, y - c),
        (-x, -y + c),
        (-x + 0.27 * b, -y + 0.47 * c),
    ]


def cut(name, m, sections, guard=False):
    rings = []
    for j, (z, x, y, w, c, drift) in enumerate(sections):
        ring = []
        for i, (a, b) in enumerate(bevel(x, y, w, c)):
            if guard:
                ring.append((z, b - 1.29, Z - a + drift))
            else:
                ring.append((a + drift, b, z))
        rings.append(ring)
    ob = sweep(name, m, rings)
    # Distribute U along the actual perimeter rather than counting corners.
    mesh = ob.data
    uv = mesh.uv_layers.active.data
    n = len(rings[0])
    mid = rings[len(rings) // 2]
    arc = [0.0]
    for j, a in enumerate(mid):
        arc.append(arc[-1] + (Vector(a) - Vector(mid[(j + 1) % n])).length)
    for p in mesh.polygons:
        if len(p.vertices) != 4:
            continue
        for li in p.loop_indices:
            u, v = uv[li].uv
            uv[li].uv = (
                arc[round(u * n)] / arc[-1] + (0.37 if guard else 0.05),
                v * (0.73 if guard else 1.37) + (0.32 if guard else 0.09),
            )
    return ob


def blocks(m, first):
    if first:
        cut("First stave", m, [(z, 1.72, 0.67, 0.14, 0.12, 0) for z in (-5.2, 33.8)])
        cut("First crosspiece", m, [(z, 1.29, 0.62, 0.14, 0.12, 0) for z in (-7.45, 7.85)], True)
        return
    cut(
        "Split stave / rounded tip and worn heel",
        m,
        [
            (-5.20, 0.87, 0.40, 0.34, 0.18, -0.086),
            (-5.09, 1.12, 0.62, 0.43, 0.32, -0.062),
            (-4.86, 1.24, 0.69, 0.49, 0.35, -0.061),
            (-4.42, 1.21, 0.69, 0.48, 0.36, -0.055),
            (-3.82, 1.03, 0.66, 0.45, 0.32, -0.027),
            (-3.3, 1.0, 0.64, 0.41, 0.31, -0.02),
            (-1.84, 0.964, 0.631, 0.42, 0.3, -0.03),
            (1.2, 0.98, 0.64, 0.46, 0.34, 0.02),
            (2.43, 1.017, 0.65, 0.38, 0.31, 0.06),
            (3.36, 1.19, 0.67, 0.38, 0.29, 0.035),
            (3.98, 1.58, 0.67, 0.39, 0.27, 0.01),
            (4.3, 1.72, 0.67, 0.41, 0.26, 0),
            (7.4, 1.72, 0.67, 0.41, 0.26, 0),
            (8.12, 1.766, 0.673, 0.47, 0.29, -0.026),
            (9.89, 1.75, 0.65, 0.56, 0.31, -0.033),
            (11.72, 1.68, 0.64, 0.6, 0.34, -0.025),
            (11.89, 1.63, 0.65, 0.69, 0.31, 0.034),
            (12.51, 1.67, 0.65, 0.54, 0.31, -0.021),
            (15.8, 1.628, 0.636, 0.55, 0.31, -0.067),
            (20, 1.59, 0.61, 0.65, 0.318, -0.06),
            (22.81, 1.53, 0.61, 0.53, 0.27, -0.054),
            (23.16, 1.48, 0.605, 0.56, 0.29, -0.1),
            (23.28, 1.53, 0.6, 0.52, 0.33, -0.054),
            (28.2, 1.46, 0.57, 0.53, 0.26, 0.011),
            (30.92, 1.44, 0.55, 0.52, 0.26, 0.075),
            (32.2, 1.18, 0.5, 0.5, 0.23, 0.148),
            (33.09, 0.84, 0.421, 0.38, 0.19, 0.1),
            (33.55, 0.61, 0.39, 0.24, 0.14, 0.001),
            (33.8, 0.33, 0.232, 0.17, 0.1, -0.068),
        ],
    )
    cut(
        "Crosspiece / smaller split",
        m,
        [
            (-7.45, 0.95, 0.42, 0.3, 0.2, -0.18),
            (-7.31, 1.18, 0.54, 0.3, 0.24, -0.15),
            (-7.09, 1.32, 0.56, 0.31, 0.2, -0.12),
            (-6.31, 1.36, 0.6, 0.32, 0.24, -0.105),
            (-5.71, 1.29, 0.58, 0.27, 0.22, -0.137),
            (-5.43, 1.308, 0.585, 0.33, 0.19, -0.095),
            (-3.82, 1.27, 0.618, 0.31, 0.24, -0.04),
            (-2.51, 1.29, 0.62, 0.27, 0.21, 0),
            (2.53, 1.29, 0.62, 0.27, 0.21, 0),
            (4.24, 1.33, 0.608, 0.305, 0.24, 0.037),
            (6.34, 1.387, 0.623, 0.29, 0.18, 0.18),
            (7.22, 1.32, 0.61, 0.32, 0.25, 0.19),
            (7.53, 1.28, 0.573, 0.32, 0.21, 0.23),
            (7.75, 1.13, 0.53, 0.36, 0.25, 0.192),
            (7.85, 0.94, 0.33, 0.23, 0.17, 0.23),
        ],
        True,
    )


def thread(label, m, pts, r=0.139, loop=False):
    """Parallel transport, three plies described in each section."""
    pts = [Vector(p) for p in pts]
    lengths = [0]
    for a, b in zip(pts, pts[1:] + pts[: int(loop)]):
        lengths.append(lengths[-1] + (a - b).length)
    twist = round(lengths[-1] / (0.45 * r / 0.139))
    axis = Vector((0, 0, 1))
    rings = []
    for i, p in enumerate(pts):
        tangent = (
            pts[(i + 1) % len(pts) if loop else min(i + 1, len(pts) - 1)]
            - pts[i - 1 if loop or i else 0]
        ).normalized()
        if abs(axis.dot(tangent)) > 0.97:
            axis = Vector((0, 1, 0))
        v = tangent.cross(axis).normalized()
        axis = v.cross(tangent)
        ring = []
        for j in range(12):
            t = math.tau * j / 12.0
            a = t - math.tau * lengths[i] * twist / lengths[-1] / 3
            width = r * (1 + 0.175 * math.cos(3 * a))
            ring.append(p + width * (axis * math.cos(t) + v * math.sin(t)))
        rings.append(ring)
    sweep(label, m, rings, uv=[s / 3 for s in lengths], wrap=loop)


def binds(m):
    # Diagonals sit on opposite sides of both blanks. Upper course rises over the first.
    for sign in (-1, 1):
        for j in (-1, 0, 1):
            x = 0.206 * j
            z = -0.216 * j
            corners = [
                (-1, -1.91 - 0.125),
                (1, -1.91 - 0.125),
                (1, 0.67 + 0.125),
                (-1, 0.67 + 0.125),
            ]
            path = []

            def offset(h, y, sign=sign, x=x, z=z):
                step = math.exp(-((h / 0.495) ** 4))
                y += (-0.304 if y < 0 else 0.304) * step if sign == 1 else 0
                return (h * 2.035 + x, y, Z + (h * 1.658 + z) * sign)

            for k, (h, y) in enumerate(corners):
                last = corners[k - 1]
                nex = corners[(k + 1) % 4]

                def near(p, h=h, y=y):
                    return (h + (p[0] - h) * 0.063, y + (p[1] - y) * 0.079)

                a, b = near(last), near(nex)
                for q in range(6):
                    f = q / 6.0
                    path.append(
                        offset(
                            *[
                                a[d] * (1 - f) ** 2 + 2 * (h, y)[d] * f * (1 - f) + b[d] * f * f
                                for d in (0, 1)
                            ]
                        )
                    )
                end = (nex[0] + (h - nex[0]) * 0.063, nex[1] + (y - nex[1]) * 0.079)
                steps = 43 if b[0] != end[0] else 20
                for q in range(steps):
                    path.append(offset(*(b[d] + (end[d] - b[d]) * q / steps for d in (0, 1))))
            thread(f"Lashing {sign:+d} / {j + 2}", m, path, loop=True)
    # Locking turns and two clipped ends, set to one side of the crossing.
    for j in range(2):
        pts = []
        for k in range(66):
            a = math.tau * k / 66
            d = (j - 0.5) * 0.255
            pts.append(
                (
                    1.22 + 0.41 * math.cos(a) + 0.77 * d,
                    -2.015 + 0.31 * math.sin(a),
                    Z + 0.994 - 0.465 * math.cos(a) + 0.64 * d,
                )
            )
        thread("Half hitch / " + str(j + 1), m, pts, 0.122, True)
    for sign in (-1, 1):

        def tip(t, sign=sign):
            return Vector(
                (
                    1.57 + t * (0.81 + 0.29 * sign) + 0.16 * math.sin(t * 5),
                    -2.265 + 0.07 * math.sin(t * 3.5) - 0.07 * t,
                    Z + 0.68 - (2.56 + 0.53 * sign) * t + 0.19 * math.sin(t * 4.25) + 0.19 * sign,
                )
            )

        thread("Short end " + str(sign), m, [tip(i / 39) for i in range(40)], 0.11)
        for j in range(3):
            thread(
                f"Fray {sign} / {j}",
                m,
                [
                    tip(1 + t * 0.116)
                    + Vector(
                        (0.112 * (j - 1) * t, 0.065 * math.sin(j * 2.1) * t, -0.08 * (j % 2) * t)
                    )
                    for t in (0, 0.18, 0.43, 0.69, 1)
                ],
                0.036,
            )


def proxy(name, bounds):
    x1, x2, y1, y2, z1, z2 = bounds
    return sweep(
        name,
        None,
        [[(x1, y1, h), (x2, y1, h), (x2, y2, h), (x1, y2, h)] for h in (z1, z2)],
        smooth=False,
    )


if __name__ == "__main__":
    if "--check" not in sys.argv:
        start()
        m = surface(ROOT, "SplitAsh")
        blocks(m, True)
        bpy.ops.export_scene.gltf(
            filepath=str(ROOT / "proof/fit.glb"),
            export_format="GLB",
            export_tangents=True,
            export_animations=False,
            export_copyright="EIDOLON project rights holders, 2026. All rights reserved.",
        )
        start()
        blocks(surface(ROOT, "SplitAsh"), False)
        binds(surface(ROOT, "Hemp"))
        deliver(
            ROOT,
            NAME,
            ID,
            [
                proxy("Spine", (-1.81, 1.81, -0.7, 0.7, -5.2, 33.8)),
                proxy("Grip", (-7.45, 7.85, -2.46, -0.69, 4.14, 7.42)),
            ],
        )
    inspect(ROOT, NAME, ID, ["SplitAsh", "Hemp"], 2, (15.30, 3.75, 39), PIVOT)
