"""Camera, profilo e dettaglio della risposta."""

import sys, shutil
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W / "k"))
from Heavy import review as lens

p = dict(np.load(W / "pair.npz"))
labels = {
    "Presto": ("Leggero", 100, 140),
    "Volo": ("Leggero", 112, 130),
    "Piede": ("Leggero", 123, 125),
    "F100": ("Guardia", 100, 140),
    "F112": ("Guardia", 112, 130),
    "F123": ("Guardia", 123, 125),
}
clips = [(k, i) for k in labels for i in range(81, 172, 2)]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][4 * (i - 64)]


def views(f, m):
    key, i = clips[f]
    battle = ([-1.60, 2.35, 1.56], [-1.60, 1.35, 1.56 - np.tan(np.radians(10))], 664 / 800)
    if i < 98:
        close = ([1.62, -1.34, 0.83], [0, -0.64, 0.36], 0.455)
    elif key.startswith("F"):
        close = ([-2.36, -1.77, 1.43], [0, -0.41, 1.09], 0.494)
    else:
        close = ([-2.44, -1.40, 1.09], [0, -0.62, 0.93], 0.49)
    return [battle, close]


def caption(f, j):
    k, i = clips[f]
    name, fire, d = labels[k]
    phase = (
        "Preavviso"
        if i < 97
        else "Morso"
        if i == 97
        else "Ferita"
        if i < fire
        else name
        if i < fire + 26
        else "Rientro"
    )
    return f"{d} cm    /    {name} a F{fire}    /    F {i}    ·    {phase}"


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
        m[:3, 3] = [2 * (i % 3 - 1), 0.7 - 2 * (i // 3), -0.18]
        studio.mesh(W / "Floor.glb", 70 + i)
    seen = {}
    for f in [2, 8, 15, 66, 162, 211] if "--probe" in sys.argv else frames:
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
        "KAEL    /    Dopo il morso",
        ["Camera #246   ·   simulazione a 90°", "Zampa, presa e appoggi"],
        ["Taglio diretto", "Raccordo"],
        caption,
        (94, 68, 162, 210),
        rate=30,
    )
