import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
from math import cos, exp, pi, sin

from paper import page
from workshop import deliver, start, surface, tube, turn

start()
hide, brass, ribbon, edge, leaf = [
    surface(ROOT, n) for n in ("Hide", "Clasp", "Ribbon", "Edge", "Folio")
]

verso = surface(ROOT, "Verso")
# Recess the leather boards at the rounded spine. Corner pieces follow the cover.
for side in (-1, 1):

    def cover(x, y, u, v, side=side):
        return (
            x + side * 11.4,
            y,
            0.04 + 0.025 * (1 + sin(y * 0.43)) + 0.1 * (1 - abs(2 * u - 1) ** 4),
        )

    page("Piatto", hide, (22.6, 31.8), cover, 12, 16, 0.47)
    for sign in (-1, 1):
        turn(
            "Cantonale",
            brass,
            [(1.56, 0.26), (1.6, 0.57), (1.46, 0.78), (1.26, 0.8)],
            4,
            origin=(side * 21.35, sign * 14.64, 0),
            phase=pi / 4,
            smooth=False,
        )
        turn(
            "Ribattino",
            brass,
            [(0.36, 0.71), (0.36, 0.86), (0.26, 0.97)],
            10,
            origin=(side * 22.08, sign * 15.32, 0),
        )
    tube(
        "Profilo del piatto",
        hide,
        [(side * 22.55, y, 0.33) for y in (-15.62, -8, 0, 8, 15.62)],
        0.28,
        8,
    )
    for sign in (-1, 1):
        tube(
            "Labbro",
            hide,
            [(side * x, sign * 15.78, 0.29) for x in (0.33, 2, 11, 21, 22.58)],
            0.25,
            8,
            axis=(0, 1, 0),
        )
    # Paired gatherings. Thick inner signatures and thinner loose leaves on top.
    for j in range(7):

        def signature(x, y, u, v, j=j, side=side):
            t = u if side == 1 else 1 - u
            p = abs(y) / 14.66
            curl = (1 - exp(-t * 14)) * (0.91 + 0.26 * j / 6) * (1 - 0.79 * t)
            wear = 0.04 * sin(y * 1.63 + j) + 0.08 * cos(4.7 * t + j)
            lift = (t**7 * p**8) * (0.045 * j + 0.20 * (j == 6))
            z = (
                0.53
                + curl
                + min(j, 4) * 0.43
                + max(j - 4, 0) * 0.106
                + lift
                + 0.043 * sin(y * 0.3 + t * 4)
            )
            return (
                side * (0.135 + t * 21.18 - t * 0.27 * j / 6 + t * wear),
                y + 0.061 * sin(11 * t + j) + 0.045 * j,
                z,
            )

        page(
            "Quaderno" if j < 4 else "Foglio",
            (leaf if side == 1 else verso) if j == 6 else edge,
            (21, 29.3),
            signature,
            23 if j == 6 else 15,
            14 if j == 6 else 9,
            0.416 if j < 4 else 0.076,
        )
    # The right field is empty for localised UI. Tuck two index tabs into the fore-edge.
    if side == 1:
        for i, y0 in enumerate([5.58, 8.29]):

            def marker(x, y, u, v, y0=y0, i=i):
                return (
                    21.41 + x - 0.44 * abs(2 * v - 1) ** 5,
                    y + y0,
                    1.52 + i * 0.475 + 0.23 * cos(2.2 * u),
                )

            page("Indice", ribbon if i else hide, (3.66, 2.52), marker, 5, 6, 0.086)
tube(
    "Dorso",
    hide,
    [(0, y, 1.36) for y in (-15.91, -15.60, -14.65, 0, 14.65, 15.6, 15.91)],
    [1.35, 1.53, 1.52, 1.50, 1.52, 1.53, 1.36],
    18,
    ratio=0.88,
)
for y in (-14.81, -12.1, 12.1, 14.81):
    tube(
        "Nervo",
        brass,
        [(0, y - 0.29, 1.27), (0, y - 0.18, 1.27), (0, y + 0.18, 1.27), (0, y + 0.29, 1.27)],
        [1.48, 1.62, 1.62, 1.48],
        16,
        ratio=0.78,
    )


# A single bookmark with a curved fall past the lower edge.
def silk(x, y, u, v):
    t = v
    yy = -21 + 36.2 * t
    xx = x + 0.39 * sin(4 * t) + 2.36 * max(0, 1 - 5 * t) ** 2
    z = 0.11 + 3.12 / (1 + exp(-79 * (t - 0.103))) + 0.13 * sin(t * 4) + 0.065 * cos(5 * x)
    return xx, yy, z


page("Segnalibro di seta", ribbon, (1.37, 36.2), silk, 7, 44, 0.051)
for j in range(9):
    x = 1.77 + j * 0.15
    tube(
        "Frangia",
        ribbon,
        [(x, -20.71, 0.19), (x + 0.19, -21.36, 0.16), (x + 0.39, -21.97 + 0.16 * sin(j), 0.105)],
        0.073,
        5,
    )


# Woven index slips into the fore-edge at the selected row.
def finder(x, y, u, v):
    return (
        20.21 + x + 0.66 * (1 - abs(2 * v - 1)),
        y + 0.16,
        3.07 - 0.065 * x - 0.18 * max(0, x - 1) ** 2 + 0.046 * cos(y),
    )


page("Richiamo", ribbon, (5.12, 2.14), finder, 10, 8, 0.058)
turn(
    "Occhiello",
    brass,
    [(0.45, 3.06), (0.49, 3.15), (0.42, 3.23), (0.2, 3.23), (0.14, 3.16), (0.14, 3.04)],
    16,
    (20.22, 0.16, 0),
    wrap=True,
)
proxy = page("Lettura", None, (45.3, 31.4), lambda x, y, u, v: (x, y, 0), 1, 1, 3.59, smooth=False)
deliver(ROOT, "SM_Veyr_Nascite", "env_asset_veyr_birth_record", [proxy])
