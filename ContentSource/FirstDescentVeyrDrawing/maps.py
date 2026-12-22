import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
import itertools

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from surfaces import Field


def rag(f):
    v, u = f.v, f.u
    edge = np.clip(1 - 10 * np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)), 0, 1)
    fibre = f.noise(224, 51) * 0.48 + f.noise(126, 364) * 0.48 + f.noise(492) * 0.41
    bleeds = f.noise(6) * 0.65 + f.noise(23) * 0.3 + f.noise(73) * 0.21
    stain = np.clip(bleeds - 0.56, 0, 1)
    tone = 6 * fibre + 5 * bleeds - 18 * stain - 22 * edge
    rgb = np.array([223, 197, 143]) + tone[..., None]
    return rgb, 0.77 + 0.045 * fibre, fibre * 0.12 + bleeds * 0.21 + edge * 0.35


def drawing():
    f = Field(1024, 215)
    rgb, rough, height = rag(f)
    grain = f.noise(886)
    rng = f.rng

    def pencil(color, paths, width, opacity=1):
        img = Image.new("L", (1024, 1024))
        d = ImageDraw.Draw(img)
        for path in paths:
            for offset in range(3):
                pts = []
                for a, b in itertools.pairwise(path):
                    n = max(1, int(np.linalg.norm(np.subtract(a, b)) / 1.4))
                    for t in np.arange(n) / n:
                        pts.append(
                            tuple(
                                10.24 * ((1 - t) * np.array(a) + t * np.array(b))
                                + rng.normal(0, 1.3 + offset, 2)
                            )
                        )
                pts.append(tuple(10.24 * np.array(path[-1])))
                d.line(
                    pts,
                    fill=[118, 182, 242][offset],
                    width=int(width * [13, 10, 7][offset]),
                    joint="curve",
                )
        alpha = gaussian_filter(np.asarray(img, dtype=float), 0.72) / 255
        alpha = np.clip(alpha * (1 + 0.19 * grain), 0, 1) * opacity
        rgb[:] += (np.array(color) - rgb) * alpha[..., None]
        height[:] -= alpha * 0.48

    def circle(x, y, r):
        return [(x + np.cos(t) * r, y + np.sin(t) * r * 0.94) for t in np.linspace(0, 6.42, 32)]

    charcoal = (39, 30, 31)
    red = (153, 41, 20)
    blue = (37, 65, 84)
    yellow = (198, 100, 16)
    pencil(
        yellow,
        [circle(19, 17, 8)]
        + [
            [(19 + 11 * np.cos(a), 17 + 11 * np.sin(a)), (19 + 15 * np.cos(a), 17 + 15 * np.sin(a))]
            for a in np.arange(0, 6.2, 0.65)
        ],
        1.55,
    )
    pencil(yellow, [[(13, 16), (22, 12), (13, 19), (25, 15), (16, 22), (25, 19)]], 2, 0.75)
    pencil(
        red,
        [[(7, 91), (22, 88), (55, 91), (80, 88), (94, 90)], [(9, 93), (43, 91), (68, 95)]],
        1.2,
        0.64,
    )
    # The robe is scribbled in short strokes, leaving paper between the lines.
    pencil(
        blue,
        [
            [
                (48, 42),
                (57, 40),
                (47, 47),
                (59, 43),
                (47, 51),
                (60, 48),
                (46, 56),
                (62, 52),
                (44, 61),
                (63, 56),
                (42, 64),
                (64, 61),
                (46, 66),
                (64, 64),
            ]
        ],
        2.65,
    )
    pencil(
        charcoal,
        [
            circle(52, 26, 10),
            [
                (42, 27),
                (39, 16),
                (46, 19),
                (44, 11),
                (51, 16),
                (55, 10),
                (56, 17),
                (64, 15),
                (61, 25),
            ],
            [(48, 24), (48, 26)],
            [(55, 24), (55, 26)],
            [(48, 30), (52, 32), (57, 29)],
            [(51, 36), (51, 40)],
            [(49, 40), (39, 67), (68, 66), (57, 39), (49, 40)],
            [(47, 43), (35, 52), (28, 61)],
            [(58, 42), (68, 49), (78, 41)],
            [(47, 68), (44, 85), (37, 85)],
            [(60, 68), (64, 85), (71, 84)],
        ],
        1.8,
    )
    pencil(
        red,
        [
            [(45, 38), (59, 37), (51, 41), (43, 39), (33, 33), (28, 36), (40, 43)],
            [(29, 37), (23, 33)],
        ],
        2.2,
    )
    pencil(blue, [[(78, 34), (89, 11), (83, 32)]], 2.7, 0.78)
    pencil(
        charcoal,
        [
            [(76, 33), (90, 6), (90, 18), (82, 36), (76, 33)],
            [(70, 31), (88, 39)],
            [(80, 35), (74, 46)],
        ],
        2.23,
    )
    pencil(yellow, [circle(74, 46, 2)], 1.6)
    pencil(red, [[(19, 65), (25, 62), (18, 70), (27, 66), (17, 75), (27, 72), (20, 77)]], 2.2)
    pencil(
        charcoal,
        [
            circle(22, 54, 6.3),
            [(17, 50), (20, 46), (22, 49), (26, 45), (27, 51)],
            [(20, 53), (20, 54)],
            [(24, 53), (24, 54)],
            [(20, 57), (23, 58), (25, 56)],
            [(22, 61), (15, 77), (30, 77), (24, 61)],
            [(18, 66), (9, 60)],
            [(25, 65), (29, 60)],
            [(19, 77), (17, 85), (14, 85)],
            [(25, 78), (27, 85), (31, 85)],
        ],
        1.4,
    )
    f.write(ROOT, "Drawing", rgb, rough, 0, height, 0.23)
    g = Field(512, 457)
    a, b, c = rag(g)
    g.write(ROOT, "Paper", a - [17, 18, 16], b, 0, c, 0.26)


if __name__ == "__main__":
    drawing()
