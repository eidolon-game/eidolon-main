"""Reproject the paired, checked transforms in a field camera and a detail view."""

from pathlib import Path
import numpy as np
from PIL import ImageDraw
import sys, shutil, hashlib

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

p = dict(np.load(W / "pair.npz"))
frames = range(len(p["BCentro"]))
quick = "--probe" in sys.argv
PROPS = ["Desk", "Ledger"]
VIEWS = ["Camera a spalla   ·   90°", "Testa, spalle e registro"]
TITLE = "KAEL    /    Ritorno alla Gilda"
BEATS = [
    (0, "Arrivo"),
    (45, "Registro"),
    (66, "Funzionario"),
    (82, "Mal di testa"),
    (122, "Corridoio"),
    (152, "Casa"),
    (182, "Congedo"),
    (198, "Uscita"),
]
MOMENTS = (59, 101, 142, 174)


def cameras(x, y, f):
    return [
        ([x - 0.45, y - 3.5, 1.56], [x - 0.45, y, 0.94], 664 / 800),
        ([x - 1.56, y + 0.93, 1.96], [x, y + 0.49, 1.35], 0.385),
    ]


def render():
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    for i, name in enumerate(PROPS):
        studio.mesh(W / (name + ".glb"), 17 + i)
    floor = np.repeat(np.eye(4)[None], 20, axis=0)
    for i, mat in enumerate(floor):
        mat[:3, 3] = [2 * (i // 5 - 1.5), 2 * (i % 5 - 2), -0.18]
        studio.mesh(W / "Floor.glb", 17 + len(PROPS) + i)
    cache = {}
    for f in MOMENTS if quick else frames:
        x, y, _ = p["BCentroPath"][f, :3, 3]
        cams = cameras(x, y, f)
        for label in "AB":
            M = p[label + "Centro"][f]
            transforms = np.concatenate([M, np.stack([p[n] for n in PROPS]), floor])
            key = hashlib.sha256(transforms.astype("f").tobytes() + repr(cams).encode()).digest()
            if key in cache:
                other, index = cache[key]
                for j in (0, 1):
                    shutil.copyfile(W / f"{other}{j}_{index}.png", W / f"{label}{j}_{f}.png")
                continue
            cache[key] = label, f
            for j, image in enumerate(studio.render(transforms, cams, [x, y, 0.78])):
                if j == 0:
                    d = ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                image.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


def detail(f, j):
    phase = next(v for t, v in reversed(BEATS) if f >= t)
    err = p["AB"[j] + "CentroErr"][f]
    return (
        phase + ("   /   scarto dal centro occhi %.1f°" % err).replace(".", ",")
        if 45 <= f < 198
        else phase
    )


if "--compose" not in sys.argv:
    render()
if not quick:
    paired.publish(
        H / "proof",
        frames,
        TITLE,
        VIEWS,
        ["Attesa fissa", "Risposta al dialogo"],
        detail,
        MOMENTS,
        rate=30,
    )
