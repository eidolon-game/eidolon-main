"""Paired dark cast bronze, high points, enamel and pale chased relief."""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "CampaignNoahSword"))
from surfaces import Field


def strike():
    for index, (name, rgb, metal, rough, age) in enumerate(
        [
            ("CastBronze", [141, 81, 39], 0.91, 0.37, 1),
            ("RaisedBrass", [224, 156, 62], 0.94, 0.27, 0.25),
            ("ColdEnamel", [13, 54, 60], 0.13, 0.24, 0),
            ("Electrum", [239, 202, 135], 0.87, 0.32, 0.06),
        ]
    ):
        f = Field(512, 413 + index)
        tiny = f.noise(450, 403)
        patches = 0.55 * f.noise(5) + 0.22 * f.noise(13) + 0.18 * f.noise(37) + 0.19 * f.noise(78)
        cast = f.noise(38)
        pits = np.maximum(0.55 * cast + 0.65 * f.noise(120) + 0.25 * tiny - 1.42, 0)
        oxide = np.clip(1.3 * (patches + 0.41 * pits + 0.12 * tiny - 0.32), 0, 1) * age
        tool = np.maximum(f.noise(236, 8) - 1.75, 0)
        polish = np.maximum(f.noise(12, 414) - 1.07, 0)
        if name == "ColdEnamel":
            cloudy = 0.49 * patches + 0.21 * cast
            f.write(
                ROOT,
                name,
                np.array(rgb) + cloudy[..., None] * [13, 37, 42],
                rough + 0.029 * patches,
                metal,
                0.29 * patches + 0.032 * tiny,
                0.35,
            )
            continue
        colour = (
            np.array(rgb) + (9 * patches + 6 * tiny - 14 * tool - 24 * pits + 7 * polish)[..., None]
        )
        colour += oxide[..., None] * (np.array([36, 98, 86]) - colour)
        depth = (
            0.046 * cast + 0.01 * tiny - 0.156 * pits - 0.033 * polish - 0.04 * tool + 0.065 * oxide
        )
        f.write(
            ROOT,
            name,
            colour,
            rough + 0.033 * tiny + 0.026 * patches + 0.38 * oxide + 0.055 * pits,
            metal * (1 - oxide),
            depth,
            1.3 if age == 1 else 0.74,
        )


if __name__ == "__main__":
    strike()
