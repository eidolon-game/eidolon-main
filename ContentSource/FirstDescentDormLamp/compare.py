"""Measure the same image patches in two simulated aisle views. No image edits."""

import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent / "proof"
# Pixel windows chosen on the small test view before final rendering.
PATCHES = {
    "pillow_left": [177, 623, 284, 661],
    "pillow_right": [1432, 623, 1538, 661],
    "pillow_upper_right": [1430, 410, 1531, 437],
    "lamp": [1232, 466, 1271, 550],
}


def sample(name):
    with Image.open(ROOT / (name + ".png")) as im:
        assert im.size == (1920, 1080)
        rgb = np.asarray(im.convert("RGB"), float) / 255
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    y = linear @ np.array([0.2126, 0.7152, 0.0722])
    return {k: round(float(y[t:b, l:r].mean()), 5) for k, (l, t, r, b) in PATCHES.items()}


result = {
    "roi_xyxy": PATCHES,
    "without": sample("senza"),
    "with": sample("gioco"),
    "measurement": "Mean relative luminance from decoded sRGB after AgX. Studio render only.",
}
print(result)
(ROOT / "confronto.json").write_text(json.dumps(result, indent=2) + "\n")
