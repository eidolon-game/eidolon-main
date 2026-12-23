"""Camera, distacco e rincorsa dopo il morso."""

import sys, shutil
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W / "k"))
from Heavy import review as lens

p = dict(np.load(W / "pair.npz"))
labels = {
    "Mancato": (86, 130, 176),
    "Carico": (100, 140, 182),
    "Sollevato": (112, 130, 191),
    "Ritorno": (123, 125, 201),
}
clips = [(key, i) for key, (fire, d, end) in labels.items() for i in range(81, end + 1, 2)]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][4 * (i - 80)]


def views(f, m):
    key, i = clips[f]
    fire = labels[key][0]
    y = m[0, 1, 3]
    b = m[47, 1, 3]
    battle = ([-1.60, 2.35 + y, 1.56], [-1.60, 1.35 + y, 1.56 - np.tan(np.radians(10))], 664 / 800)
    if i < min(fire, 98):
        close = ([1.62, -1.34, 0.83], [0, -0.64, 0.36], 0.455)
    elif i < fire + 30:
        close = ([-2.29, y - 0.6, 1.05], [0, y, 0.82], 0.502)
    else:
        close = ([2.62, b + 0.99, 1.02], [0, b + 0.52, 0.35], 0.397)
    return [battle, close]


def caption(f, j):
    k, i = clips[f]
    fire, d, end = labels[k]
    phase = (
        "Preavviso"
        if i < min(97, fire)
        else "Morso a vuoto"
        if i == 97 and fire < 97
        else "Ferita"
        if i < fire
        else "Schivata"
        if i < fire + 14
        else "Rincorsa"
        if i < end - 1
        else "In portata"
    )
    return f"{d} cm    /    Q a F{fire}    /    F {i}    ·    {phase}"


out = W / "full"
out.mkdir(exist_ok=True)
lens.paired.W = out


def render():
    studio = lens.large.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb", skin=lens.skin)
    studio.mesh(W / "Crawler.glb")
    studio.mesh(lens.Rigid(), 69)
    floor = np.repeat(np.eye(4)[None], 9, axis=0)
    for i, m in enumerate(floor):
        m[:3, 3] = [2 * (i % 3 - 1), 2.33 - 2 * (i // 3), -0.18]
        studio.mesh(W / "Floor.glb", 70 + i)
    seen = {}
    for f in [2, 6, 8, 15, 31, 60, 110, 162, 201] if "--probe" in sys.argv else frames:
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
                studio.render(np.concatenate([M, floor]), views(f, M), [0, -0.72, 0.74])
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
        "KAEL    /    Schivata e rincorsa",
        ["Camera #246   ·   simulazione a 90°", "Stivale, uscita e appoggi"],
        ["Taglio e traslazione", "Raccordo e appoggi"],
        caption,
        (8, 60, 110, 201),
        rate=30,
    )
