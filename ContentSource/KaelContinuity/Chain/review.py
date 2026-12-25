"""Two consecutive launches. Compare the direct restart and the retained support."""

import sys
import numpy as np
from pathlib import Path
from PIL import ImageDraw

H = Path(__file__).resolve().parent
W = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(H.parent / "UpperBody"), str(W)]
from motion import skin
import paired

p = dict(np.load(W / "pair.npz"))
frames = range(72, 169)
quick = "--probe" in sys.argv
if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb", skin=skin)
    stage = []
    for y in (-2.0, 0.0, 2.0):
        studio.mesh(W / "Floor.glb", 47 + len(stage))
        M = np.eye(4)
        M[:3, 3] = [0, y, -0.18]
        stage.append(M)
    for f in [84, 96, 102, 108, 115, 142] if quick else frames:
        idx = f - 72
        x, y, h = p["path"][idx]
        cameras = [
            ([x - 0.72, y + 3.5, 1.56 + h], [x - 0.72, y, 1.56 + h], 664 / 800),
            ([2.14, y - 0.7, 1.01], [x, y - 0.06, 0.88], 0.447),
        ]
        for label in "AB":
            if label == "A" or f >= 102:
                pair = studio.render(
                    np.concatenate([p[label][idx], np.array(stage)]), cameras, [x, y, 0.94]
                )
            for j, img in enumerate(pair):
                if not j:
                    d = ImageDraw.Draw(img)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                img.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick:

    def detail(f, j):
        state = next(
            v
            for t, v in [
                (162, "Riposo"),
                (125, "Recupero"),
                (115, "Secondo appoggio"),
                (105, "Cambio in aria"),
                (102, "Seconda Q"),
                (97, "Primo appoggio"),
                (84, "Prima Q"),
                (72, "Arresto"),
            ]
            if f >= t
        )
        return (state + "    /    Suola   %+.1f mm" % p["AB"[j] + "foot"][f - 72]).replace(".", ",")

    paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Due schivate",
        ["Camera #246   ·   simulazione a 90°", "Trasferimento del peso"],
        ["Taglio diretto", "Appoggio conservato"],
        detail,
        (101, 102, 107, 115),
    )
