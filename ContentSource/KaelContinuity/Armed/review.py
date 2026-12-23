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


from scipy.spatial.transform import Rotation
from PIL import ImageDraw


def bind(pos, angles):
    mat = np.eye(4)
    mat[:3, 3] = np.array(pos) / 1000.0
    mat[:3, :3] = Rotation.from_euler("ZXZ", angles, degrees=True).as_matrix()
    return mat


alt = bind([-332.4755, -93.5197, 795.7459], [15.038, 97.4433, 87.426])
base = bind([-330.442, -83.063, 798.733], [7.709, 89.861, 87.255])
quick = "--probe" in sys.argv
p = dict(np.load(W / "pair.npz"))
clips = [("Dodge", i) for i in range(61)] + [("Hit", i) for i in range(69)]
clips += [(name, i) for name in ("Light", "Miss") for i in range(28)]
clips += [
    ("Jump", min(96, 15 + i * 61 / (0.773 * 60) if i < 0.773 * 60 else 76 + i - 0.773 * 60))
    for i in range(68)
]
clips += [("Grip", 0)] * 46
frames = range(len(clips))


def data(f, label):
    name, t = clips[f]
    key = ("Light" if name in ("Miss", "Grip") else name) + label
    arr = p[key]
    a = int(t * 2)
    M = (1.0 - (t * 2 - a)) * arr[a] + (t * 2 - a) * arr[min(len(arr) - 1, a + 1)]
    if name == "Miss":
        M[17:39, 1, 3] -= 0.9
    if name == "Grip" and label == "B":
        M[39] = M[39] @ np.linalg.inv(base) @ alt
    return M


def views(f, m):
    name, t = clips[f]
    y = m[0, 1, 3]
    z = m[0, 2, 3]
    common = ([-0.72, y + 3.50, 1.56 + z], [-0.72, y, 1.56 + z], 664 / 800)
    combat = ([-1.60, 2.35, 1.56], [-1.60, 1.35, 1.56 - np.tan(np.radians(10))], 664 / 800)
    if name == "Jump":
        return [common, ([-3.80, 0.05, 1.90 + z * 0.20], [-0.4, -0.54, 1.24 + z * 0.72], 0.48)]
    if name == "Dodge":
        return [common, ([-2.25, y - 1.64, 1.38], [-0.14, y - 0.21, 1.06], 0.465)]
    if name == "Hit":
        return [combat, ([-2.55, -1.42, 1.04], [0, -0.61, 0.92], 0.455)]
    if name == "Grip":
        a = (f - 254) / 45 * np.pi * 0.5
        c = m[39, :3, 3]
        return [common, (c + [0.54 * np.sin(a) - 0.48 * np.cos(a), -0.48, 0.08], c, 0.31)]
    return [combat, ([-2.18, -1.99, 1.07], [-0.06, -0.91, 0.92], 0.466)]


def ceiling(im, cam):
    eye, target, t = cam
    proj = np.array(
        [
            [paired.st.H / paired.st.W / t, 0, 0, 0],
            [0, 1 / t, 0, 0],
            [0, 0, -1.002, -0.1001],
            [0, 0, -1, 0],
        ]
    )
    vp = proj @ paired.st.look(np.array(eye), np.array(target))
    a = vp @ np.array([[-0.45, -0.45], [-2.8, 1.8], [3.0, 3.0], [1, 1]])
    x, y = a[:2] / a[3]
    d = ImageDraw.Draw(im)
    d.line(list(zip(400 * (1 + x), 332 * (1 - y))), fill="#ffbc74", width=3)


# Preserve the 90° horizontal projection. Mask the surplus height to a 16:9 viewport.
def game(image):
    d = ImageDraw.Draw(image)
    for y0, y1 in [(0, 106), (557, 663)]:
        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
    return image


game_only = "--game" in sys.argv
if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    studio.mesh(W / "Crawler.glb")
    studio.mesh(Rigid(), 39)
    floor = np.repeat(np.eye(4)[None], 9, axis=0)
    for i, mat in enumerate(floor):
        mat[:3, 3] = [2 * (i % 3 - 1), 1.0 - 2 * (i // 3), -0.18]
        studio.mesh(W / "Floor.glb", 40 + i)
    for f in [8, 66, 144, 172, 205, 272] if quick else frames:
        cams = views(f, data(f, "B"))
        if game_only:
            cams = cams[:1]
        for label in "AB" if not quick or f in (205, 272) else "B":
            M = data(f, label)
            if game_only and (f >= 255 or (label == "A" and (130 < f < 158 or 158 < f < 186))):
                first = 254 if f >= 255 else (130 if f < 158 else 158)
                (W / f"{label}0_{f}.png").write_bytes((W / f"{label}0_{first}.png").read_bytes())
                continue
            for j, image in enumerate(
                studio.render(
                    np.concatenate([M, floor]), cams, [0, M[0, 1, 3] - 0.4, 0.74 + M[0, 2, 3]]
                )
            ):
                if clips[f][0] == "Jump" and j:
                    ceiling(image, cams[j])
                if not j:
                    game(image)
                image.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick and not game_only:

    def detail(f, j):
        name, t = clips[f]
        desc = dict(
            Dodge=["Q  ·  arco originale", "Q  ·  arco corretto"],
            Hit=["Morso senza risposta", "Morso e recupero"],
            Light=["Attesa a 140 cm", "Fendente a 140 cm"],
            Miss=["Attesa a 230 cm", "Fendente a vuoto"],
            Jump=["Salto #151  ·  soffitto a 3 m", "Salto di studio  ·  soffitto a 3 m"],
            Grip=["Presa #247  ·  pollice nel cuoio", "Alternativa di studio  ·  dita fisse"],
        )
        return desc[name][j] + ("" if name == "Grip" else "    /    F %.1f" % t).replace(".", ",")

    paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Valdris 02",
        ["Camera #246   ·   simulazione a 90°", "Arma e superficie di contatto"],
        ["Riferimento", "Revisione"],
        detail,
        (8, 66, 144, 205),
    )
