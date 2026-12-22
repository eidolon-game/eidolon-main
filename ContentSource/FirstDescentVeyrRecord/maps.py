import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
from importlib.util import module_from_spec, spec_from_file_location

import numpy as np
from surfaces import Field

spec = spec_from_file_location("drawing_paper", ROOT.parent / "FirstDescentVeyrDrawing/maps.py")
drawing_paper = module_from_spec(spec)
spec.loader.exec_module(drawing_paper)
rag = drawing_paper.rag


def binding():
    for k, (name, color, metal, rough) in enumerate(
        [
            ("Hide", [71, 41, 31], 0, 0.55),
            ("Clasp", [180, 119, 53], 0.91, 0.37),
            ("Ribbon", [144, 34, 19], 0, 0.74),
        ]
    ):
        f = Field(512, 734 + k)
        u, v = f.u, f.v
        pores = f.noise(283)
        fine = f.noise(480)
        marks = f.noise(42)
        age = np.clip(0.45 * f.noise(6) + 0.21 * marks + 0.12 * pores, 0, 0.9)
        grain = pores * 0.23 + fine * 0.059 + marks * 0.17
        tone = marks * 7 + pores * 8 + fine * 4 + age * (30 if k == 0 else -35)
        if k == 2:
            grain += 0.36 * np.sin(270 * np.pi * u) * np.cos(240 * np.pi * v)
            tone += 51 * (np.abs(np.abs(u - 0.5) - 0.393) < 0.027)
        f.write(
            ROOT,
            name,
            np.array(color) + tone[..., None],
            rough + 0.065 * pores + 0.13 * age,
            metal * (1 - 0.64 * age),
            grain,
            0.29,
        )


def folio():
    f = Field(1024, 802)
    rgb, rough, h = rag(f)
    u, v = f.u, f.v

    # Sizing, rubrication and rules only. No pseudo-writing or fictitious names.
    def ink(mask, color, opacity):
        alpha = np.clip(opacity * (1 + 0.08 * f.noise(477)), 0, 1) * mask
        rgb[:] += (np.array(color) - rgb) * alpha[..., None]
        h[:] -= 0.31 * alpha

    ox = (121, 45, 19)
    brown = (73, 53, 32)

    def frame(x, y, w):
        return np.abs(np.maximum(abs(u - 0.5) / x, abs(v - 0.5) / y) - 1) < w

    ink(frame(0.414, 0.438, 0.005) | frame(0.401, 0.426, 0.0027), ox, 0.83)
    ink(frame(0.429, 0.45, 0.0029), brown, 0.65)
    for x in (0.094, 0.906):
        for y in (0.069, 0.931):
            diamond = abs(u - x) + abs(v - y) * 1.32
            ink((abs(diamond - 0.037) < 0.003) | (diamond < 0.018), ox, 0.93)
    # A growing branch separates columns from the unprinted localisation field.
    t = (u - 0.5) / 0.318
    stripe = 0.846 + 0.011 * np.sin(t * 5 * np.pi)
    branch = (abs(t) < 1) & (abs(v - stripe) < 0.0026)
    for i in range(-8, 9):
        x = 0.50 + i * 0.035
        y = 0.846 + 0.011 * np.sin((x - 0.5) / 0.318 * 5 * np.pi)
        sign = 1 if i % 2 else -1
        dx, dy = (u - x) * sign, (v - y) * sign
        branch |= ((dx - 0.58 * dy) / 0.009) ** 2 + ((dy - 0.016) / 0.018) ** 2 < 1
    ink(branch, ox, 0.86)
    for a, b in [(0.14, 0.343), (0.641, 0.80)]:
        row = (u > 0.142) & (u < 0.859) & (v > a) & (v < b)
        ink(row & (np.abs(np.sin((v - a) * np.pi / 0.041)) < 0.108), brown, 0.51)
        ink(row & (np.abs(u - 0.303) < 0.0025), ox, 0.63)
    # On the verso, add ruling across the field. The recto alone accepts UI text.
    ink(frame(0.361, 0.112, 0.018), ox, 0.87)
    ink(frame(0.35, 0.102, 0.008), brown, 0.51)
    for y in (0.388, 0.612):
        ink((abs(u - 0.5) + 1.4 * abs(v - y) < 0.018), ox, 0.98)
    rgb -= np.maximum(0.075 - u, 0)[..., None] * 370
    f.write(ROOT, "Folio", rgb, rough, 0, h, 0.28)
    ink(
        (u > 0.148)
        & (u < 0.852)
        & (v > 0.405)
        & (v < 0.595)
        & (np.abs(np.sin((v - 0.402) * np.pi / 0.039)) < 0.122),
        brown,
        0.65,
    )
    ink((v > 0.405) & (v < 0.595) & (np.abs(u - 0.303) < 0.0025), ox, 0.66)
    f.write(ROOT, "Verso", rgb, rough, 0, h, 0.28)
    g = Field(512, 73)
    paper, r, c = rag(g)
    g.write(ROOT, "Edge", paper - [18, 24, 21], r, 0, c, 0.24)


if __name__ == "__main__":
    binding()
    folio()
