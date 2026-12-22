"""F. Hand-forged oil sconce. Wall is Y=0, lower fastener at origin."""

import sys
from math import cos, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from workshop import deliver, start, surface, tube, turn

ID = "env_asset_dorm_oil_lamp"
NAME = "SM_Dorm_Lume"
Y = -16.6
start()
brass, iron, mica = surface(ROOT, "Brass"), surface(ROOT, "Iron"), surface(ROOT, "Mica", 3.1)


# Shield of folded iron with hammered brass return and recessed central boss.
def shield(x, y, z, a, j):
    k = 1 + 0.088 * cos(4 * a) - 0.044 * cos(6 * a)
    return x * k * 6.6, y * k * 22, z


for m, label, profile in [
    (iron, "Piastra battuta", [(0.954, 0), (0.994, 0.11), (1, 0.48), (0.978, 0.69), (0.938, 0.76)]),
    (
        brass,
        "Filetto dello scudo",
        [(0.88, 0.72), (0.922, 0.72), (0.92, 0.887), (0.897, 0.98), (0.884, 0.92)],
    ),
    (
        brass,
        "Specchio del lume",
        [(0.70, 0.73), (0.77, 0.86), (0.757, 1.08), (0.677, 1.24), (0.641, 1.17), (0.56, 0.92)],
    ),
]:
    turn(label, m, profile, 48, (0, 0, 15.3), True, shield, wrap=label.startswith("Filetto"))


def stud(x, y, z, s):
    turn(
        "Rosetta", brass, [(s * 0.74, 0), (s, 0.13), (s, 0.27), (s * 0.9, 0.4)], 12, (x, y, z), True
    )
    turn(
        "Chiodo a testa quadra",
        iron,
        [(s * 0.53, 0.22), (s * 0.53, 0.68), (s * 0.34, 0.86)],
        4,
        (x, y, z),
        True,
        phase=pi / 4,
        smooth=False,
    )


for x, z, s in [(0, 0, 1.6), (0, 30.6, 1.6), (-5.45, 15.3, 0.77), (5.45, 15.3, 0.77)]:
    stud(x, -0.71, z, s)

# Shelf, rolled support and peened lower heel.
tube(
    "Mensola",
    iron,
    [(0, -0.8, 4.2), (0, -2.5, 4.2), (0, -15, 4.2), (0, Y, 4.2)],
    [1.35, 1.3, 1.02, 1.02],
    8,
    ratio=0.57,
)
tube(
    "Riccio",
    iron,
    [
        (0, -0.6, 2.1),
        (0, -2, -0.12),
        (0, -3.6, -1.45),
        (0, -5.7, -1.97),
        (0, -7.55, -1.7),
        (0, -9.6, -0.6),
        (0, -11.4, 1.21),
        (0, -13, 3.8),
    ],
    [0.97, 0.94, 0.87, 0.8, 0.76, 0.75, 0.86, 1.04],
    8,
    ratio=0.66,
)
tube(
    "Voluta",
    brass,
    [
        (0, -5, -1.38),
        (0, -5.8, -0.52),
        (0, -6.1, 0.43),
        (0, -5.8, 1.25),
        (0, -5.03, 1.58),
        (0, -4.29, 1.32),
        (0, -4, 0.71),
        (0, -4.3, 0.30),
    ],
    [0.49, 0.44, 0.38, 0.35, 0.32, 0.28, 0.25, 0.19],
    7,
)


def vessel(name, m, profile, n=32, **kw):
    return turn(name, m, profile, n, (0, Y, 0), **kw)


vessel(
    "Coppa di appoggio",
    iron,
    [
        (1.17, 2.98),
        (1.6, 3.26),
        (1.7, 4.35),
        (3.3, 4.93),
        (5.1, 5.25),
        (5.4, 5.57),
        (5.4, 5.75),
        (5.16, 5.91),
    ],
)
vessel(
    "Bordo ribattuto",
    brass,
    [(5.22, 5.31), (5.5, 5.4), (5.53, 5.66), (5.39, 5.78), (5.19, 5.68)],
    wrap=True,
)
vessel(
    "Serbatoio a baccelli",
    brass,
    [
        (3.7, 5.8),
        (4.1, 6.17),
        (4.8, 6.61),
        (6.13, 7.36),
        (6.85, 8.35),
        (7.13, 9.23),
        (7, 9.79),
        (6.7, 10.05),
        (5.6, 10.42),
    ],
    64,
    deform=lambda x, y, z, a, j: (
        x * (1 + 0.029 * cos(16 * a) * sin(j * pi / 8)),
        y * (1 + 0.029 * cos(16 * a) * sin(j * pi / 8)),
        z,
    ),
    repeat=2,
)
vessel(
    "Spalla brunita",
    iron,
    [
        (6.85, 9.74),
        (7.3, 9.88),
        (7.36, 10.15),
        (7, 10.46),
        (5.89, 10.76),
        (5.4, 11.36),
        (5.25, 12.41),
    ],
)
vessel(
    "Raccordo inferiore",
    brass,
    [(5.33, 10.85), (5.72, 10.99), (5.72, 11.29), (5.45, 11.4), (5.11, 11.4)],
    wrap=True,
)
vessel(
    "Piede della gabbia",
    iron,
    [(5.31, 11.59), (6.48, 12.16), (6.57, 12.7), (6.35, 13.07)],
    8,
    phase=pi / 8,
    smooth=False,
)
vessel(
    "Fascia del piede",
    brass,
    [(6.12, 12.21), (6.72, 12.27), (6.72, 12.62), (6.25, 12.68)],
    8,
    phase=pi / 8,
    smooth=False,
    wrap=True,
)
vessel(
    "Schermo ambra",
    mica,
    [(5.94, 12.84), (6.19, 13.43), (6.97, 24.49), (6.96, 24.94)],
    8,
    phase=pi / 8,
    smooth=False,
)
# Brass diamond tracery frames the bright central band, with iron ribs at the joints.
for i in range(8):
    a = pi / 8 + i * pi / 4

    def pos(r, z, t=a):
        return r * cos(t), Y + r * sin(t), z

    ax = (-sin(a), cos(a), 0)
    tube(
        "Costola",
        iron,
        [pos(6.23, 12.72), pos(6.35, 13.5), pos(7.10, 24.53), pos(7.17, 25.24)],
        [0.53, 0.39, 0.39, 0.53],
        7,
        ax,
    )
    for r, z in [(6.33, 13.33), (7.12, 24.1)]:
        tube(
            "Ghiera",
            brass,
            [
                pos(r - 0.03, z - 0.37),
                pos(r, z - 0.18),
                pos(r + 0.02, z + 0.17),
                pos(r + 0.03, z + 0.35),
            ],
            [0.46, 0.57, 0.57, 0.43],
            8,
            ax,
        )
    mid = a + pi / 8
    for z, peak, r in [(14.2, 17.63, 6.47), (23.8, 20.55, 7.15)]:
        tube(
            "Archetto",
            brass,
            [pos(r, z), pos(6.34 if peak < 18 else 6.56, peak, mid), pos(r, z, a + pi / 4)],
            0.172,
            6,
            (cos(mid), sin(mid), 0),
        )
    tube(
        "Losanga",
        brass,
        [pos(6.34, 17.55, mid), pos(6.47, 19.1, mid), pos(6.56, 20.6, mid)],
        [0.16, 0.85, 0.16],
        4,
        (cos(mid), sin(mid), 0),
        ratio=0.91,
        smooth=False,
    )
    tube(
        "Apertura del tiraggio",
        brass,
        [pos(4.2, 26.1), pos(4.23, 27.28), pos(4.6, 28.27)],
        [0.52, 0.46, 0.58],
        6,
        ax,
    )
vessel(
    "Architrave",
    iron,
    [(7.17, 24.34), (7.48, 24.54), (7.56, 25.39), (7.26, 25.7), (4.7, 26.42), (4.37, 26.55)],
    8,
    phase=pi / 8,
    smooth=False,
)
vessel(
    "Cordone superiore",
    brass,
    [(7.25, 24.81), (7.67, 24.93), (7.67, 25.24), (7.28, 25.36)],
    8,
    phase=pi / 8,
    smooth=False,
    wrap=True,
)
vessel("Gola del camino", iron, [(3.4, 26.3), (3.14, 26.61), (3.11, 28.2), (3.32, 28.71)], 16)
vessel(
    "Cappa a falde",
    iron,
    [
        (7.6, 27.94),
        (8.56, 28.11),
        (8.59, 28.46),
        (7.13, 29.03),
        (5.48, 29.91),
        (3.6, 31.42),
        (2.14, 32.68),
        (1.36, 33.02),
    ],
    16,
    deform=lambda x, y, z, a, j: (x, y, z + (0.25 * cos(8 * a) if 2 < j < 7 else 0)),
    smooth=False,
)
vessel(
    "Orlo della cappa",
    brass,
    [(8.18, 28.06), (8.64, 28.11), (8.71, 28.28), (8.64, 28.43), (8.29, 28.46)],
    16,
    wrap=True,
)
vessel(
    "Bocciolo",
    brass,
    [
        (1.33, 32.71),
        (1.62, 33.1),
        (1.48, 33.45),
        (0.82, 33.67),
        (0.95, 34.34),
        (1.22, 35.18),
        (0.99, 35.81),
        (0.24, 36.98),
    ],
    16,
)
# Eight chased reeds follow the peaks of the faceted roof.
for i in range(8):
    a = i * pi / 4
    tube(
        "Nervatura della cappa",
        brass,
        [
            (r * cos(a), Y + r * sin(a), h)
            for r, h in [
                (8.47, 28.46),
                (7.13, 29.28),
                (5.48, 30.16),
                (3.6, 31.67),
                (2.14, 32.93),
                (1.38, 33.23),
            ]
        ],
        [0.10, 0.15, 0.15, 0.14, 0.12, 0.08],
        6,
        (-sin(a), cos(a), 0),
        ratio=0.72,
    )
# Off-centre refill port. The plug overhangs its collar.
for m, label, profile in [
    (iron, "Bocchettone", [(0.92, 0), (0.93, 0.65), (0.76, 0.83), (0.74, 1.42)]),
    (brass, "Tappo", [(0.85, 1.29), (1.07, 1.49), (1.06, 1.84), (0.87, 2.0)]),
    (iron, "Presa", [(0.55, 1.99), (0.58, 2.34), (0.41, 2.48)]),
]:
    turn(label, m, profile, 8, (-3.85, Y - 4.64, 10.05), phase=pi / 8, smooth=False)
# Proxies only for queries. Keep the pawn and camera free.
h = [
    vessel(
        "Coppa", None, [(5.52, 4.4), (7.76, 8.18), (8.85, 28.8), (2.21, 36.96)], 12, smooth=False
    ),
    turn(
        "Retro",
        None,
        [(1, 0), (1, 5.6)],
        8,
        (0, 0, 15.3),
        True,
        lambda x, y, z, a, j: (x * 7.5, y * 25.6, z),
        smooth=False,
    ),
    tube("Staffa", None, [(0, 0, 2), (0, -16.6, 2)], 2.14, 6, ratio=2.28, smooth=False),
]
deliver(ROOT, NAME, ID, h)
