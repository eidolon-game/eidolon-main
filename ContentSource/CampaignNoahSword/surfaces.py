"""Original tileable surfaces in sRGB, linear ORM and OpenGL tangent space."""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parent


class Field:
    def __init__(self, n, seed):
        self.rng = np.random.default_rng(seed)
        y, x = np.mgrid[:n, :n] / n
        self.u, self.v = x, 1 - y

    def noise(self, w, h=None):
        h = h or w
        return map_coordinates(
            self.rng.normal(size=(h, w)), [(1 - self.v) * h, self.u * w], order=3, mode="grid-wrap"
        )

    def write(self, path, name, albedo, rough, metal, height, depth):
        path = path / "textures"
        path.mkdir(exist_ok=True)

        def output(ch, a):
            pixels = np.rint(np.clip(a, 0, 1) * 255).astype(np.uint8)
            Image.fromarray(pixels).save(path / (name + "_" + ch + ".png"))

        output("BaseColor", albedo / 255)
        output("ORM", np.stack(np.broadcast_arrays(1, rough, metal), -1))
        gx, gy = [(np.roll(height, 1, k) - np.roll(height, -1, k)) * depth for k in (1, 0)]
        a = np.stack([gx, -gy, np.ones_like(gx)], -1)
        output("Normal", 0.5 + 0.5 * a / np.linalg.norm(a, axis=-1, keepdims=True))


def timber():
    f = Field(1024, 172)
    u, v = f.u, f.v
    twopi = 2 * np.pi
    pore = f.noise(314, 71)
    speck = f.noise(582, 512)
    whorl = u + 0.006 * f.noise(9, 4) + 0.0035 * f.noise(16, 6)
    eye = np.zeros_like(u)
    for x, y, r in [
        (0.11, 0.38, 0.034),
        (0.63, 0.75, 0.029),
        (0.78, 0.28, 0.058),
        (0.22, 0.85, 0.047),
        (0.39, 0.55, 0.033),
    ]:
        dx, dy = u - x, v - y
        d = np.hypot(dx, dy * 1.72) / r
        whorl -= dx * 0.79 * np.exp(-d * d * 0.57)
        eye += np.exp(-d * d * 7) + 0.35 * np.cos(26 * d) * np.exp(-d * d * 2)
    season = whorl * 18 + 0.06 * f.noise(26, 3)
    rings = (0.5 + 0.5 * np.cos(twopi * season)) ** 4
    grain = np.cos(2 * np.pi * (whorl * 172 + 0.05 * f.noise(120, 7)))
    checks = np.maximum(f.noise(330, 10) - 1.25, 0)
    uneven = f.noise(24, 5)
    pigment = (
        12 * uneven
        + 4 * pore
        + 2.6 * speck
        + 3.4 * grain
        - 29 * rings
        - 62 * eye
        - 51 * checks
        + 7 * f.noise(8, 3)
    )
    height = (
        0.035 * pore + 0.017 * grain - 0.048 * rings - 0.19 * eye - 0.154 * checks + 0.011 * speck
    )
    f.write(
        ROOT,
        "SplitAsh",
        [186, 128, 65] + pigment[..., None] * [1, 0.93, 0.72],
        0.56 - 0.03 * uneven + 0.041 * rings + 0.034 * speck,
        0,
        height,
        1.64,
    )
    f = Field(512, 834)
    fleck = f.noise(368, 480)
    twist = 0.5 + 0.5 * np.cos(2 * np.pi * (24 * f.u - 7 * f.v + 0.12 * f.noise(16)))
    bristle = f.noise(214, 17)
    strand = 32 * twist - 9 + 11 * bristle + 7 * fleck + 7 * f.noise(6)
    f.write(
        ROOT,
        "Hemp",
        [122, 85, 43] + strand[..., None],
        0.82 + 0.05 * fleck,
        0,
        0.095 * twist + 0.12 * bristle + 0.07 * fleck,
        1.23,
    )


if __name__ == "__main__":
    timber()
