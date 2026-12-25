"""Reproject the paired source without discarding the sword's node offsets."""

import sys
import struct
import json
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path[:0] = [str(W), str(H.parent / "UpperBody")]
import paired


class Rigid:
    def read_bytes(self):
        src = bytearray((W / "ValdrisRecruitSword.glb").read_bytes())
        n = struct.unpack_from("<I", src, 12)[0]
        doc = json.loads(src[20 : 20 + n])
        seen = set()
        for node in doc["nodes"]:
            assert not {"scale", "matrix", "rotation"} & set(node)
            for pr in doc["meshes"][node["mesh"]]["primitives"]:
                idx = pr["attributes"]["POSITION"]
                if idx in seen:
                    continue
                seen.add(idx)
                a = doc["accessors"][idx]
                buf = doc["bufferViews"][a["bufferView"]]
                view = np.frombuffer(
                    src, "f", count=3 * a["count"], offset=28 + n + buf.get("byteOffset", 0)
                ).reshape(-1, 3)
                view += node.get("translation", [0, 0, 0])
        return src


from PIL import ImageDraw
from motion import skin

# 47 + 22 + 1 and nine floor tiles. Expand the two 50-element arrays consistently.
import types
import hashlib

assert (
    hashlib.sha256((W / "paired.py").read_bytes()).hexdigest()
    == "4871c640bbdbf3aa8ca200de65bbc0dc71ccc44369524836c9c715c7af847e7a"
)
src = (W / "paired.py").read_text()
assert src.count("m[50]") == 1 and src.count("[None],50,axis") == 1
large = types.ModuleType("large")
large.__file__ = paired.__file__
exec(
    compile(
        src.replace("m[50]", "m[80]").replace("[None],50,axis", "[None],80,axis"),
        large.__file__,
        "exec",
    ),
    large.__dict__,
)

labels = {
    "Centro": "Frontale 140 cm",
    "Stretto": "126 cm   /   −6°",
    "Lato": "137 cm   /   +7°",
    "Incontro": "228 cm   /   rincorsa",
    "Diagonale": "234 cm   /   rincorsa −5°",
    "Vuoto": "270 cm   /   fuori portata",
    "Presa": "Mano destra   /   Valdris",
}
clips = [(key, i) for key in labels for i in range(0, 58, 2)]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + ("Centro" if key == "Presa" else key)][4 * i]


def views(f, m):
    key, i = clips[f]
    battle = ([-1.60, 2.35, 1.56], [-1.60, 1.35, 1.56 - np.tan(np.radians(10))], 664 / 800)
    if key == "Presa":
        grip = m[69, :3, 3]
        close = (grip + [0.44, -0.36, 0.2], grip, 0.275)
    elif key == "Centro":
        close = ([-2.63, -1.71, 1.34], [0, -0.55, 1.11], 0.548)
    elif key == "Vuoto":
        close = ([-3.32, -1.42, 1.30], [0, -1.3, 1.13], 0.57)
    else:
        u = np.interp(i, [0, 16, 24, 31, 43, 57], [0.40, 0, 1, 1, 0.48, 0.40])
        u = u * u * (3 - 2 * u)
        close = (
            [-2.55 + 1.17 * u, -1.53, 1.33],
            [0, -0.56 - 0.73 * u, 1.13 - 0.45 * u],
            0.555 - 0.135 * u,
        )
    return [battle, close]


def render():
    studio = large.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb", skin=skin)
    studio.mesh(W / "Crawler.glb")
    studio.mesh(Rigid(), 69)
    floor = np.repeat(np.eye(4)[None], 9, axis=0)
    for i, m in enumerate(floor):
        m[:3, 3] = [2 * (i % 3 - 1), 0.7 - 2 * (i // 3), -0.18]
        studio.mesh(W / "Floor.glb", 70 + i)
    for f in [8, 13, 42, 100, 129, 158, 188] if "--probe" in sys.argv else frames:
        for label in "AB":
            M = data(f, label)
            for j, image in enumerate(
                studio.render(np.concatenate([M, floor]), views(f, M), [0, -0.72, 0.74])
            ):
                if not j:
                    d = ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                image.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


def caption(f, j):
    k, i = clips[f]
    return (
        labels[k]
        + f"    /    F {i}"
        + ("    ·    danno al comando" if i < 9 and k not in ("Vuoto", "Presa") else "")
    )


if __name__ == "__main__" and "--compose" not in sys.argv:
    p = dict(np.load(W / "pair.npz"))
    render()
if __name__ == "__main__" and "--probe" not in sys.argv:
    paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Pesante",
        ["Camera #246   ·   simulazione a 90°", "Appoggi, taglio e impugnatura"],
        ["Leggero dilatato", "Carico e presa"],
        caption,
        (8, 42, 100, 187),
        rate=30,
    )
