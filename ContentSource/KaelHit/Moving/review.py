"""Both rigs, one clock. Free battle boom and lateral orthogonal detail."""

import sys
import json
from pathlib import Path
import numpy as np
from PIL import ImageDraw

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

p = dict(np.load(W / "pair.npz"))
frames = range(64, 173)
quick = "--probe" in sys.argv
if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    studio.mesh(H.parents[1] / "FirstDescentRig/SK_CrawlerStrike.glb")
    floor = np.repeat(np.eye(4)[None], 9, axis=0)
    for i, mat in enumerate(floor):
        mat[:3, 3] = [2 * (i % 3 - 1), 2 * (i // 3 - 1), -0.18]
        studio.mesh(W / "Floor.glb", 39 + i)
    for f in [73, 90, 97, 103, 116] if quick else frames:
        idx = f - 64
        x, y, _ = p["B"][idx, 0, :3, 3]
        # Fixed view yaw follows the aisle. Body direction differs by 12 degrees.
        cams = [
            (
                [x + 1.6, y - 2.35, 1.56],
                [x + 1.6, y - 1.35, 1.56 - np.tan(np.radians(10))],
                664 / 800,
            ),
            ([1.54, -1.23, 0.56], [0.03, -0.862, 0.343], 0.29),
        ]
        for label in "AB":
            M = p[label][idx]
            for j, image in enumerate(
                studio.render(np.concatenate([M, floor]), cams, [0, -0.8, 0.46])
            ):
                if not j:
                    d = ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                image.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick:
    checks = json.loads((W / "0.json").read_text())

    def detail(f, j):
        phase = next(
            v
            for t, v in [
                (147, "Riposo"),
                (115, "Passo concluso"),
                (101, "Separazione"),
                (98, "Uscita"),
                (97, "Morso"),
                (87, "Affondo"),
                (78, "Passo"),
                (64, "Preavviso"),
            ]
            if f >= t
        )
        test = checks["AB"[j]]
        if f in test["hit_frames"]:
            phase += "    /    Incrocio"
        elif f == 97:
            phase += ("    /    Dente   %.2f mm" % test["at97"][0]).replace(".", ",")
        return phase

    paired.publish(
        H / "proof",
        frames,
        "STRISCIANTE    /    Kael",
        ["Camera #246   ·   simulazione a 90°", "Morso durante il passo   ·   117 cm"],
        ["Limite a 125 cm", "Sei appoggi corretti"],
        detail,
        (90, 97, 100, 115),
    )
