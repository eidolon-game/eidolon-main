"""Scene C. Follow the common route with a free shoulder camera and an ankle view."""

from pathlib import Path
import numpy as np
from PIL import ImageDraw
import sys

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

p = dict(np.load(W / "pair.npz"))
frames = range(181)
quick = "--probe" in sys.argv
if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    studio.mesh(W / "Arch.glb", 17)
    studio.mesh(W / "Wall.glb", 18)
    floor = np.repeat(np.eye(4)[None], 18, axis=0)
    for i, mat in enumerate(floor):
        mat[:3, 3] = [2 * (i // 3 - 4), 2 * (i % 3), -0.18]
        studio.mesh(W / "Floor.glb", 19 + i)
    for f in [17, 27, 64, 108, 124, 165] if quick else frames:
        x, y, _ = p["BCentroPath"][f, :3, 3]
        cams = [
            ([x + 3.50, y + 0.45, 1.56], [x, y + 0.45, 1.56], 664 / 800),
            ([x + 1.36, y + 0.68, 0.64], [x, y, 0.34], 0.32),
        ]
        for label in "AB":
            M = p[label + "Centro"][f]
            for j, image in enumerate(
                studio.render(
                    np.concatenate([M, p["Arco"][None], p["Parete"][None], floor]),
                    cams,
                    [x, y, 0.78],
                )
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
        phase = next(
            v
            for t, v in [
                (159, "Arresto"),
                (118, "Oltre il varco"),
                (107, "Passaggio"),
                (39, "In marcia"),
                (5, "Rotazione"),
                (0, "C4"),
            ]
            if f >= t
        )
        feet = p["AB"[j] + "CentroFoot"][f]
        mark = (
            " + ".join(n for n, v in zip(["sinistro", "destro"], feet) if v < 0.002)
            or "senza appoggio"
        )
        return phase + "    /    " + mark

    paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Arco di uscita",
        ["Camera a spalla   ·   simulazione a 90°", "Appoggi e rotazione"],
        ["Passo rettilineo", "Impronte in curva"],
        detail,
        (16, 27, 87, 113),
        rate=30,
    )
