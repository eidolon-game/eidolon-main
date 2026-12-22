"""One independent PBR override. Preserve geometry, clip, all existing buffer views."""

import json
import struct
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "FirstDescentRig/SK_CrawlerStrike.glb"
NAME = "SK_CrawlerThroatStudy"
RIGHTS = "EIDOLON project rights holders, 2026. All rights reserved."


def field():
    size = 1024
    y, x = np.mgrid[:size, :size] / size
    rng = np.random.default_rng(864)

    def noise(h, w):
        return map_coordinates(rng.normal(size=(h, w)), [y * h, x * w], mode="grid-wrap")

    # Two ellipsoids share their UVs. Keep both edges of the longitudinal seam periodic.
    u = x + 0.017 * np.sin(4 * np.pi * y) + 0.005 * noise(4, 8)
    tension = np.sin(np.pi * y) ** 0.75
    grain = noise(316, 438)
    split = noise(17, 77)
    fold = (0.5 + 0.5 * np.cos(2 * np.pi * (14 * u + 0.081 * noise(7, 15)))) ** 2
    fine = np.cos(2 * np.pi * (77 * u + 0.19 * noise(8, 21)))
    band = np.exp(-(((y - 0.46 - 0.033 * noise(4, 8)) / 0.245) ** 2))
    soft = noise(7, 13)
    grooves = (
        0.5 + 0.5 * np.cos(2 * np.pi * (6.0 * u + 0.048 * soft + 0.043 * np.cos(y * 18)))
    ) ** 6
    root = np.clip(
        0.106
        + 0.30 * band
        + 0.193 * fold
        + 0.046 * soft
        + 0.033 * split
        + 0.049 * fine
        + 0.033 * grain
        - 0.164 * grooves,
        0.02,
        0.94,
    )
    # Dark maroon at the insertions, pale fibres on the stretched belly.
    colour = (
        np.array([81, 16, 19])
        + root[:, :, None] * [170, 80, 54]
        + (band * fold**2)[:, :, None] * [13, 42, 37]
    )
    rough = np.clip(0.46 - 0.14 * band - 0.092 * fold + 0.048 * split + 0.028 * grain, 0.18, 0.65)
    height = tension * (
        fold * 0.83
        + 0.127 * fine
        - 0.78 * grooves
        + 0.20 * split
        + 0.021 * grain
        + 0.07 * noise(173, 35)
    )
    a, b = [(np.roll(height, 1, k) - np.roll(height, -1, k)) * 1.55 for k in (1, 0)]
    normal = np.stack([a, -b, np.ones_like(a)], -1)
    normal = 0.5 * (1 + normal / np.linalg.norm(normal, axis=-1, keepdims=True))
    for ch, data in [
        ("BaseColor", colour / 255),
        ("ORM", np.stack([np.ones_like(a), rough, np.zeros_like(a)], -1)),
        ("Normal", normal),
    ]:
        Image.fromarray(np.rint(255 * np.clip(data, 0, 1)).astype("uint8")).save(
            ROOT / "textures" / ("Throat_" + ch + ".png")
        )


def read(path):
    data = path.read_bytes()
    sig, version, n, l, t = struct.unpack_from("<4sIII4s", data)
    assert (sig, version, n, t) == (b"glTF", 2, len(data), b"JSON")
    return json.loads(data[20 : 20 + l]), data[28 + l :]


def main():
    assert (
        sha256(BASE.read_bytes()).hexdigest()
        == "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
    )
    field()
    d, b = read(BASE)

    def append(ch):
        nonlocal b
        key = "Throat_" + ch
        data = (ROOT / "textures" / (key + ".png")).read_bytes()
        d["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": len(data)})
        b += data + bytes(-len(data) % 4)
        d["images"].append(
            {"name": key, "mimeType": "image/png", "bufferView": len(d["bufferViews"]) - 1}
        )
        d["textures"].append({"sampler": 0, "source": len(d["images"]) - 1})
        return {"index": len(d["textures"]) - 1}

    (m,) = [i for i in d["materials"] if i["name"] == "Exposed throat"]
    m["normalTexture"] = append("Normal")
    m["pbrMetallicRoughness"] = {
        "baseColorTexture": append("BaseColor"),
        "metallicRoughnessTexture": append("ORM"),
    }
    d["buffers"][0]["byteLength"] = len(b)
    d["asset"]["copyright"] = RIGHTS
    d["asset"]["generator"] = "Eidolon / CampaignThroat surface.py on Blender glTF 4.3"
    j = json.dumps(d, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    (ROOT / (NAME + ".glb")).write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, len(j) + len(b) + 28, len(j), b"JSON")
        + j
        + struct.pack("<I4s", len(b), b"BIN\x00")
        + b
    )


if __name__ == "__main__":
    main()
