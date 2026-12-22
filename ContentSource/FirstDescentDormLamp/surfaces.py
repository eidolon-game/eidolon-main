"""Original tileable surfaces in sRGB, linear ORM and OpenGL tangent space."""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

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


def forge():
    for i, (name, c, p, rough, metal) in enumerate(
        [
            ("Brass", [171, 108, 52], [43, 81, 73], 0.37, 0.91),
            ("Iron", [67, 63, 61], [90, 53, 32], 0.48, 0.84),
            ("Mica", [248, 183, 94], [199, 102, 38], 0.38, 0.03),
        ]
    ):
        f = Field(512, 441 + i)
        large = f.noise(6)
        tarnish = large * 0.52 + f.noise(22) * 0.42 + f.noise(57) * 0.22
        marks = f.noise(148)
        pits = np.clip((marks - 1.6) * 2, 0, 1)
        fine = f.noise(405)
        lines = f.noise(7, 290)
        if i == 2:
            age = np.clip(
                0.15 + large * 0.14 + marks * 0.02 + lines * 0.03 + 0.55 * np.abs(2 * f.v - 1) ** 3,
                0,
                1,
            )
            light = 3 * marks + 2 * fine
        else:
            age = np.clip((tarnish - 0.41) * 1.24, 0, 0.92)
            light = 14 * large + 6 * marks + 4 * lines + 5 * fine - 32 * pits
        albedo = np.array(c) + (np.array(p) - c) * age[..., None] + light[..., None]
        height = (
            0.26 * f.noise(48)
            + 0.09 * marks
            + 0.06 * lines
            + 0.045 * fine
            - 0.6 * gaussian_filter(pits, 0.63, mode="wrap")
        )
        f.write(
            ROOT,
            name,
            albedo,
            rough + 0.36 * age + 0.04 * marks + 0.035 * fine,
            metal * (1 - 0.96 * age),
            height,
            0.38 if i != 2 else 0.09,
        )


if __name__ == "__main__":
    forge()
