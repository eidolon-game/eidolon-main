"""Generate periodic PBR data for the masonry kit. No source images."""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

OUT = Path(__file__).resolve().parent / "textures"


def field(n, seed, metal=False):
    rng = np.random.default_rng(seed)
    y, x = np.indices((n, n), dtype=float) / n

    def noise(s, t=None, u=x, v=y):
        t = t or s
        return map_coordinates(rng.normal(size=(t, s)), (v * t, u * s), order=3, mode="grid-wrap")

    def octave(freq, levels, gain):
        return sum(gain**i * noise(freq * 2**i) for i in range(levels))

    def clamp(v):
        return np.clip(v, 0, 1)

    def smooth(a, b, v):
        q = clamp((v - a) / (b - a))
        return q * q * (3 - 2 * q)

    def blur(v, sigma):
        return gaussian_filter(v, sigma, mode="wrap")

    def rgb(a):
        return np.array(a)[:, None, None]

    grain = rng.normal(size=(n, n))
    fleck = octave(70, 4, 0.75)
    mottling = octave(5, 6, 0.79)
    pits = smooth(1.7, 2.9, fleck + 0.46 * grain + 0.3 * mottling)
    if not metal:
        # Fracture planes run across the sediment. Chalk gathers along
        # discontinuous, branching hairlines in the stone.
        u, v = x + 0.034 * octave(3, 7, 0.55), y + 0.027 * octave(4, 7, 0.57)
        beds = noise(9, 65, u, v) + 0.65 * noise(13, 135, u, v)
        fault = noise(5, 4, u, v) + 0.3 * noise(9, 8, u, v)
        vein = np.exp(-abs(fault) * 26) * smooth(-1.3, 0.7, mottling)
        fracture = smooth(0.08, 0.015, abs(fault - 0.15)) * smooth(-0.9, 1.3, beds - blur(fleck, 4))
        iron = smooth(0.85, 2.1, noise(6) + 0.41 * beds + 0.37 * fleck)
        crumbs = smooth(2.4, 3.9, grain + fleck * 0.55)
        base = (
            rgb([99, 104, 104])
            + rgb([11, 10, 9]) * mottling
            + 5.6 * beds
            + 6 * fleck
            + 6 * grain
            + 32 * vein
            - 30 * fracture
            + rgb([14, 1, -13]) * iron
            - 31 * pits
            + 48 * crumbs
        )
        rough = clamp(
            0.72 + 0.048 * mottling - 0.065 * beds + 0.05 * grain + 0.12 * pits - 0.16 * vein
        )
        relief = (
            0.76 * beds
            + 0.61 * fleck
            + 0.19 * grain
            + 0.85 * mottling
            - 2.8 * pits
            - 2 * fracture
            + 0.64 * vein
            + 1.2 * crumbs
        )
        height = blur(relief, 0.64) * 0.67 + blur(mottling, 5) * 3
        metallic = 0 * x
    else:
        patina = smooth(0.72, 2.55, mottling + 0.33 * fleck + 0.16 * grain)
        scratch = smooth(1.8, 3.6, noise(16, 462) + 0.42 * grain)
        base = (
            (1 - patina)
            * (rgb([186, 128, 62]) + 12 * mottling + 8 * grain + 5 * fleck + 29 * scratch)
            + patina * (rgb([50, 93, 82]) + 8 * grain + 7 * fleck)
            - 25 * pits
        )
        rough = clamp(0.36 + 0.05 * fleck + 0.04 * grain + 0.37 * patina - 0.13 * scratch)
        height = blur(
            0.18 * fleck + 0.21 * grain - 0.35 * scratch + 0.68 * patina - 0.6 * pits, 0.55
        )
        metallic = 1 - patina
    # OpenGL tangent space. +V goes up while PNG rows increase downwards.
    dx = np.roll(height, -1, 1) - np.roll(height, 1, 1)
    dy = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    normal = np.stack([-dx, dy, 3 * np.ones_like(x)])
    normal /= np.linalg.norm(normal, axis=0)
    return {
        "BaseColor": base / 255,
        "Normal": 0.5 + 0.5 * normal,
        "ORM": np.stack([np.ones_like(x), rough, metallic]),
    }


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, size, seed in [("Stone", 1024, 781), ("Metal", 512, 291)]:
        for channel, values in field(size, seed, name == "Metal").items():
            data = np.rint(255 * np.clip(values, 0, 1)).astype("uint8")
            Image.fromarray(data.transpose(1, 2, 0)).save(OUT / f"{name}_{channel}.png")
