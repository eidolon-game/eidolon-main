"""Paired image measurement. Target comes from the triangle coverage, not colour."""

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_erosion

ROOT = Path(__file__).resolve().parent / "proof"
mask = np.zeros((540, 960), bool)
for x, y in json.loads((ROOT / "mask.json").read_text()):
    mask[y, x] = True
mask = mask.repeat(2, axis=0).repeat(2, axis=1)
assert mask.sum() > 40
core = binary_erosion(mask, iterations=1)
edge = binary_dilation(mask, iterations=6) & ~binary_dilation(mask, iterations=2)


def contrast(key):
    img = np.asarray(Image.open(ROOT / f"game_{key}.png").convert("RGB"), dtype=float) / 255
    assert img.shape == (1080, 1920, 3)

    def stats(x):
        return np.median(x[core]), np.median(x[edge])

    red = img[:, :, 0] - 0.5 * (img[:, :, 1] + img[:, :, 2])
    s, t = stats(red)
    inside, outside = (np.median(img[a], axis=0) for a in (core, edge))
    return {
        "red_minus_gb": float(s),
        "ring_red_minus_gb": float(t),
        "separation": float(s - t),
        "rgb_distance": float(np.linalg.norm(inside - outside)),
    }


report = {
    "sampled_interior": int(core.sum()),
    "ring": int(edge.sum()),
    "comparison": {k: contrast(k) for k in ("soft_A", "soft_B", "rim_A", "rim_B")},
}
print(report)
(ROOT / "contrast.json").write_text(json.dumps(report, indent=2) + "\n")
