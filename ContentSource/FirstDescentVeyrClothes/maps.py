import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
import numpy as np
from surfaces import Field


def weave():
    for k, (name, dye) in enumerate(
        [("Linen", [211, 184, 139]), ("Madder", [143, 58, 37]), ("Braid", [50, 82, 74])]
    ):
        f = Field(512, 513 + k)
        u, v = f.u, f.v
        slub = f.noise(42, 8) * 0.45 + f.noise(16, 123) * 0.31 + f.noise(212) * 0.36
        a = np.sin(2 * np.pi * 64 * u + 0.32 * f.noise(36, 5))
        b = np.sin(2 * np.pi * 64 * v + 0.37 * f.noise(7, 31))
        twill = 0.25 * (a**2 + b**2) + a * b * 0.41
        dye_lot = f.noise(4) * 4 + f.noise(18) * 3
        fading = slub * 6 + twill * 14 + dye_lot
        rgb = np.array(dye) + fading[..., None]
        f.write(ROOT, name, rgb, 0.77 + 0.042 * slub, 0, twill + 0.18 * slub, 0.29)


if __name__ == "__main__":
    weave()
