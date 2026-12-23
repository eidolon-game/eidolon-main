"""Reproject B and the initial dwell on R02. Marks follow the beginning of each stance."""

from pathlib import Path
import numpy as np
from PIL import ImageDraw
import sys

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

p = dict(np.load(W / "pair.npz"))
frames = range(121)
quick = "--probe" in sys.argv


def load(marker, f):
    tick = f * 16
    period = 500 if marker == "A" else 480
    idx = tick % period
    side = int(idx >= period - 240)
    first = tick - idx + side * (period - 240)
    # The right support continues through a dwell at the beginning of the next cycle.
    if marker == "A" and tick >= 500 and idx < 20:
        side, first = 1, tick - idx - 240
    v = p[marker + "feet"]
    peak = max(
        np.linalg.norm(v[first : tick + 1, side, :, :2] - v[first, side, :, :2], axis=2).max()
        * 1000,
        0.0,
    )
    return side, first, peak


if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    floor = np.repeat(np.eye(4)[None], 18, axis=0)
    for i, mat in enumerate(floor):
        mat[:3, 3] = [2 * (i % 3 - 1), 2 * (i // 3 - 4), -0.18]
        studio.mesh(W / "Floor.glb", 17 + i)
    for f in [8, 31, 32, 33, 64, 90] if quick else frames:
        y = -0.872 * f / 30
        cams = [
            ([-0.45, y + 3.5, 1.56], [-0.45, y, 1.56], 664 / 800),
            ([1.23, y + 0.23, 0.31], [0, y - 0.06, 0.24], 0.32),
        ]
        for label in "C" if "--retake" in sys.argv else "AC":
            M = p[label][f]
            for j, image in enumerate(
                studio.render(np.concatenate([M, floor]), cams, [0, y, 0.76])
            ):
                d = ImageDraw.Draw(image)
                if j == 0:
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                else:
                    side, first, peak = load(label, f)
                    eye, target, t = cams[j]
                    mat = paired.st.look(np.array(eye), np.array(target))

                    def screen(v):
                        x, y0, z, _ = mat @ np.r_[v, 1]
                        return (400 - 332 * x / (t * z), 332 + 332 * y0 / (t * z))

                    v = p[label + "feet"][first, side]
                    for point in (v[v[:, 1].argmin()], v[v[:, 1].argmax()]):
                        xy = screen(point)
                        d.line([xy, screen(point + [0, 0, 0.066])], fill=paired.st.TEAL, width=3)
                image.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick and "--retake" not in sys.argv:
    import shutil

    for f in frames:
        for j in (0, 1):
            shutil.copyfile(W / f"C{j}_{f}.png", W / f"B{j}_{f}.png")

    def detail(f, j):
        side, first, peak = load("AC"[j], f)
        return (
            "%s    /    Deriva %.2f mm    /    %.2f s"
            % (["Sinistro", "Destro"][side], peak, 5 + f / 30)
        ).replace(".", ",")

    paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Cammino",
        ["Spalla   ·   3,50 m   ·   87,2 cm/s", "Tallone e punta   ·   posizione iniziale"],
        ["Attesa di 1/24 s", "Ciclo e appoggi"],
        detail,
        (1, 31, 32, 33),
        rate=30,
    )
