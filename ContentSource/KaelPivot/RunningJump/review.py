"""Both alternatives on the same actor trajectory, with the original pilot triangles."""

from pathlib import Path
import numpy as np
from PIL import ImageDraw
import sys

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

p = dict(np.load(W / "pair.npz"))
cases = ["Traccia", "Corsa", "Sprint", "Breve"]
frames = range(len(cases) * 115)
quick = "--probe" in sys.argv


def read(f):
    return cases[f // 115], f % 115


if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    floor = np.repeat(np.eye(4)[None], 24, axis=0)
    for i, mat in enumerate(floor):
        mat[:3, 3] = [2 * (i % 3 - 1), 2 * (i // 3 - 5), -0.18]
        studio.mesh(W / "Floor.glb", 17 + i)
    for f in [29, 49, 76, 230 + 71] if quick else frames:
        case, t = read(f)
        _, y, z = p["B" + case + "Path"][t]
        tile = floor.copy()
        cams = [
            ([-0.72, y + 3.5, 1.56 + z], [-0.72, y, 1.56 + z], 664 / 800),
            ([2.35, y - 0.64, 0.84 + z], [0, y, 0.88 + z], 0.444),
        ]
        for label in "AB":
            M = p[label + case][t]
            for j, image in enumerate(
                studio.render(np.concatenate([M, tile]), cams, [0, y, 0.76 + z])
            ):
                if j == 0:
                    d = ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                image.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick:

    def detail(f, j):
        case, t = read(f)
        tag = {
            "Traccia": "155 cm/s   ·   rilascio",
            "Corsa": "400 cm/s",
            "Sprint": "650 cm/s",
            "Breve": "400 cm/s   ·   volo breve",
        }[case]
        feet = p["AB"[j] + case + "Foot"][t]
        codes = ["sinistro", "destro"]
        mark = " + ".join(n for n, v in zip(codes, feet) if v < 0.002) or "senza appoggio"
        return tag + "    /    F " + str(t) + "    /    " + mark

    paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Salto in movimento",
        ["Camera #246   ·   simulazione a 90°", "Appoggi e bacino   ·   profilo"],
        ["Taglio sulla posa", "Raccordo in volo"],
        detail,
        (29, 76, 115 + 75, 230 + 72),
    )
