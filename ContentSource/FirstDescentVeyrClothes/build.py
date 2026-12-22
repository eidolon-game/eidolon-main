import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
from math import cos, exp, pi, sin, tau

from paper import page, rotate
from workshop import deliver, start, surface, sweep, tube, turn

start()
flax, rust, green = [surface(ROOT, n) for n in ("Linen", "Madder", "Braid")]


def sp(t, e):
    return abs(t) ** e * (1 if t >= 0 else -1)


def body(label, m, w, l, b, h, yaw, dx, dy):
    # Lines of easing at both ends turn the fabric back under the stack.
    rings = []

    def point(a, y, scale):
        u, t = sp(cos(a), 0.57), sp(sin(a), 0.53)
        x = u * w * 0.5 * (1 + 0.012 * cos(7 * y) + 0.015 * sin(13 * y + 1)) * (0.9 + 0.1 * scale)
        wrinkle = (
            0.32 * cos(3 * u + 2 * y) + 0.109 * cos(11 * u - 2.1 * y) + 0.042 * sin(22 * u + 4 * y)
        )
        darts = -0.41 * exp(-(((u - 0.59 - 0.15 * y) / 0.082) ** 2)) - 0.33 * exp(
            -(((u + 0.58 + 0.09 * y) / 0.105) ** 2)
        )
        z = (
            b
            + h / 2 * (1 + t * scale)
            + (wrinkle + darts) * ((t + 1) / 2) * scale
            + 0.1 * abs(u) ** 3
        )
        X, Y = rotate(x, l * y * 0.5 + 0.116 * cos(u * 5 + y), yaw)
        return X + dx, Y + dy, z

    for v in [-1, -0.988, -0.96] + [-0.91 + j * 1.82 / 25 for j in range(26)] + [0.96, 0.988, 1]:
        scale = 1 if abs(v) < 0.95 else (0.88 if abs(v) < 0.98 else 0.62 if abs(v) < 1 else 0.27)
        rings.append([point(-i * tau / 44, v, scale) for i in range(44)])
    sweep(label, m, rings, repeat=2)
    for side in (-1, 1):
        for j in range(2):
            path = [
                point((0 if side == 1 else pi) + (0.17 if j else 0.42), -0.96 + i * 1.92 / 24, 0.95)
                for i in range(25)
            ]
            tube("Ribattitura", m, path, 0.081 if j else 0.107, 5, (0, 0, 1))
    # A piped, compressed fold seen in profile.
    for sign in (-1, 1):
        path = [point(pi - i * pi / 22, sign * 0.994, 0.52) for i in range(23)]
        tube("Piega", m, path, 0.115, 6, (0, 1, 0))


body("Panno di lana tinto", rust, 29, 25.6, 0.0, 3.8, -0.091, -0.32, -0.7)
body("Ripiego inferiore", flax, 27.7, 24.5, 3.56, 1.93, 0.085, 0.5, 0.5)
body("Camiciola", flax, 26.4, 24, 5.15, 3.32, 0, -0.4, 0.05)


# Stitched band collar, slightly higher at the back, with an open centre.
def neck(x, y, z, a, j):
    return x * 1.10 - 0.22, y * 0.70 + 6.46, z + 0.95 * sin(a) + 0.11 * sin(4 * a)


turn(
    "Colletto",
    flax,
    [
        (4.38, 7.83),
        (4.59, 8.35),
        (4.09, 10.05),
        (3.86, 10.39),
        (3.33, 10.41),
        (3.10, 10.18),
        (3.55, 8.12),
    ],
    40,
    deform=neck,
    wrap=True,
)
turn(
    "Sbieco",
    green,
    [(4.11, 9.79), (4.17, 9.94), (4.01, 10.22), (3.79, 10.35), (3.64, 10.21)],
    40,
    deform=neck,
    wrap=True,
)
turn(
    "Interno del collo",
    green,
    [(3.7, 8.17), (3.56, 9.16), (2.14, 9.12)],
    32,
    origin=(-0.17, 6.42, 0),
    deform=lambda x, y, z, a, j: (x, y * 0.68, z + 0.07 * sin(a)),
)
tube(
    "Fettuccia",
    flax,
    [
        (-0.29, 3.86, 8.68),
        (-0.19, 2.1, 8.94),
        (-0.37, 0.54, 8.96),
        (-0.31, -2.16, 8.81),
        (-0.36, -4.58, 8.6),
    ],
    [1.04, 1.21, 1.17, 1.13, 0.97],
    10,
    ratio=0.21,
)
for y in (2.47, 0.56, -1.23):
    tube(
        "Asola",
        rust,
        [(-1, y, 9.02), (-0.36, y - 0.12, 9.21), (0.39, y, 9.06)],
        0.102,
        6,
        (0, 1, 0),
    )
    turn(
        "Bottone in filo",
        green,
        [(0.24, 9), (0.45, 9.27), (0.38, 9.5), (0.16, 9.58)],
        12,
        origin=(-0.14, y, 0),
    )


# Two short sleeves fold at the shoulders. The near one lies across the front.
def sleeve(label, path, width):
    def ring(i, u, t, extra=0):
        x, y, z = path[i]
        j = min(i + 1, len(path) - 1)
        k = max(i - 1, 0)
        vx, vy = path[j][0] - path[k][0], path[j][1] - path[k][1]
        l = (vx * vx + vy * vy) ** 0.5
        a = u * (width[i] + extra)
        return (
            x - vy / l * a,
            y + vx / l * a,
            z + t * (1.12 + extra + 0.14 * cos(i * 2.35 + u * 2)) + 0.13 * cos(5 * u + i * 0.71),
        )

    def row(i, extra=0):
        return [
            ring(i, sp(cos(a * tau / 24), 0.73), sp(sin(a * tau / 24), 0.68), extra)
            for a in range(24)
        ]

    sweep(label, flax, [row(i) for i in range(len(path))])
    sweep(
        "Polsino",
        green,
        [row(i, 0.062) for i in (len(path) - 4, len(path) - 3, len(path) - 2, len(path) - 1)],
    )
    for i in (len(path) - 4, len(path) - 2):
        pts = [
            ring(i, sp(cos(a * tau / 20), 0.73), sp(sin(a * tau / 20), 0.68), 0.11)
            for a in range(20)
        ]
        tube("Orlo del polso", rust, pts, 0.085, 6, (1, 0.15, 0))
    # Short running stitches across the cuff.
    i = len(path) - 3
    for a in range(9):
        u = -0.84 + a * 0.193
        pts = [ring(i, q, 1, 0.128) for q in (u, u + 0.102)]
        tube("Punto", flax, pts, 0.068, 5, (0, 0, 1))


sleeve(
    "Manica destra",
    [
        (10, 7, 7.15),
        (11.3, 5.1, 8.34),
        (11.42, 2.61, 8.87),
        (10.86, 0.13, 9.03),
        (9.5, -1.9, 9.07),
        (7.81, -3.3, 9.09),
        (6.74, -3.97, 9.12),
        (5.87, -4.46, 9.08),
        (5.48, -4.65, 9.03),
    ],
    [3.3, 3.63, 3.44, 3.26, 3.29, 3.3, 3.21, 3.17, 3.05],
)
sleeve(
    "Manica sinistra",
    [
        (-10.2, 6.4, 7.58),
        (-12.2, 3.1, 8.42),
        (-12.29, -1.61, 8.87),
        (-11.25, -5.7, 9.15),
        (-8.56, -8.12, 9.16),
        (-5.4, -8.78, 9.25),
        (-1.9, -8.91, 9.08),
        (0.52, -8.74, 9.02),
        (1.6, -8.63, 9.07),
        (2.57, -8.53, 9.11),
        (2.96, -8.51, 9.11),
    ],
    [3.56, 3.74, 3.61, 3.43, 3.39, 3.37, 3.2, 3.12, 3.09, 3.08, 3.01],
)
proxy = page("Presa", None, (30, 27), lambda x, y, u, v: (x, y, 0), 1, 1, 10.5, smooth=False)
deliver(ROOT, "SM_Veyr_Abiti", "env_asset_veyr_folded_clothes", [proxy])
