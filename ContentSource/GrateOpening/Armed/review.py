"""Reproject the paired source without discarding the sword's node offsets."""

import sys
import struct
import json
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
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

p = dict(np.load(W / "pair.npz"))
frames = range(61 + 33)
short = next(
    t
    for t in json.loads((W / "arms.json").read_text())["trajectories"]
    if (t["side"], t["x"], t["y"]) == ("A", -170, 500)
)


def pose(f, label):
    t = f % 61
    m = np.concatenate([p[label][4 * t], np.eye(4)[None]])
    if f >= 61:
        m[:18, 1, 3] += 1.8
        if t * 4 >= short["hide"]:
            m[18, 2, 3] -= 30
    return m


quick = "--probe" in sys.argv
if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    studio.mesh(Rigid(), 17)
    studio.mesh(W / "Grate.glb", 18)
    studio.mesh(H.parents[1] / "FirstDescent/SM_Descent_Catacombs.glb", 19)
    for f in [68, 72, 76] if quick else frames:
        y = (-3.5 if f < 61 else -1.7) + (f % 61) * 6.5 / 60
        cams = [
            ([0.72, y - 3.5, 1.56], [0.72, y, 1.56], 664 / 800),
            ([0.55, -1.62, 2.1], [-0.2, 0.3, 1.2], 0.54),
        ]
        if f >= 61:
            cams[1] = ([1.13, -1.47, 1.71], [0.12, -0.27, 1.44], 0.65)
        for label in "AB":
            M = pose(f, label)
            for j, image in enumerate(studio.render(M, cams, [0, y, 0.76], 19)):
                if not j:
                    d = ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                image.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick:

    def detail(f, j):
        M = pose(f, "AB"[j])
        tip = M[17, 2, 3] + 0.91 * M[17, 2, 2]
        if f >= 61:
            state = (
                "Battente nascosto"
                if (f - 61) * 4 >= short["hide"]
                else (
                    "Incrocio della lama"
                    if j == 0 and (f - 61) * 4 in short["bar"]
                    else "Avvicinamento"
                )
            )
            return "Partenza a 170 cm    ·    " + state
        return (
            "Punta a %.2f m     ·     Grata %.1f°"
            % (tip, np.degrees(np.arctan2(M[18, 1, 0], M[18, 0, 0])))
        ).replace(".", ",")

    paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Varco armato",
        ["Camera #246   ·   simulazione a 90°", "Passaggio centrale   ·   650 cm/s"],
        ["Sprint #230", "Gomito raccolto"],
        detail,
        (28, 34, 68, 72),
    )
