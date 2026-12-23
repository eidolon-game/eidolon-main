"""Lo sprint e il passaggio a F."""

import sys, shutil
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W / "k"))
from Heavy import review as lens

p = dict(np.load(W / "pair.npz"))
labels = {
    "Destro": (120, 120, 155, 54, 208),
    "Breve": (135, 135, 143, 121, 173),
    "Rilascio": (155, 172, 198, 141, 225),
    "Sinistro": (165, 165, 199, 147, 225),
}
clips = [
    (key, i)
    for key, (up, begin, stop, first, last) in labels.items()
    for i in range(first, last + 1, 2)
]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][4 * (i - 54)]


def views(f, m):
    key, i = clips[f]
    y = m[0, 1, 3]
    battle = ([-1.60, y + 2.35, 1.56], [-1.60, y + 1.35, 1.56 - np.tan(np.radians(10))], 664 / 800)
    if key == "Rilascio":
        close = ([-2, y - 0.23, 0.56], [0, y, 0.49], 0.391)
    elif key == "Breve":
        close = ([-2.20, y - 1.23, 1.25], [0, y - 0.32, 1.28], 0.419)
    else:
        close = ([-2.85, y - 0.51, 1.01], [0, y - 0.22, 1.04], 0.438)
    return [battle, close]


def caption(f, j):
    k, i = clips[f]
    up, begin, stop, first, last = labels[k]
    phase = (
        "Corsa"
        if i < 72
        else "Sprint"
        if i < up
        else "Rilascio Shift"
        if i < begin
        else "Guardia"
        if i < stop
        else "Uscita"
        if i < stop + 18
        else "Corsa"
    )
    return f"{k}    /    F {begin}–{stop}    /    fot. {i}    ·    {phase}"


out = W / "full"
out.mkdir(exist_ok=True)
lens.paired.W = out


def render():
    studio = lens.large.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb", skin=lens.skin)
    studio.mesh(lens.Rigid(), 47)
    floor = np.repeat(np.eye(4)[None], 30, axis=0)
    for i, m in enumerate(floor):
        m[:3, 3] = [2 * (i % 3 - 1), 2 - 2 * (i // 3), -0.18]
        studio.mesh(W / "Floor.glb", 48 + i)
    seen = {}
    for f in [15, 33, 43, 76, 86, 116, 161, 173] if "--probe" in sys.argv else frames:
        for label in "AB":
            M = data(f, label)
            token = (M.tobytes(), repr(views(f, M)))
            if token in seen:
                other, idx = seen[token]
                for j in (0, 1):
                    shutil.copyfile(out / f"{other}{j}_{idx}.png", out / f"{label}{j}_{f}.png")
                continue
            seen[token] = label, f
            for j, image in enumerate(
                studio.render(np.concatenate([M, floor]), views(f, M), [0, M[0, 1, 3], 0.74])
            ):
                if not j:
                    d = lens.ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=lens.paired.st.NAVY)
                image.save(out / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


if "--compose" not in sys.argv:
    render()
if "--probe" not in sys.argv:
    lens.paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Dallo sprint alla guardia",
        ["Camera #246   ·   simulazione a 90°", "Braccia, presa e appoggi"],
        ["Cambio diretto", "Guardia in corsa"],
        caption,
        (35, 86, 116, 173),
        rate=30,
    )
