"""Passo laterale con difesa armata."""

import sys, shutil
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W / "k"))
from Heavy import review as lens

p = dict(np.load(W / "pair.npz"))
labels = {
    "Passo": ("F66–127", 117, 12),
    "Tarda": ("F95–127", 110, 7),
    "Lascia": ("F66–80", 123, -16),
    "Fuori": ("F66–127", 153.89, 0),
}
clips = [(key, i) for key in labels for i in range(65, 172, 2)]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][4 * (i - 64)]


def views(f, m):
    key, i = clips[f]
    x = m[0, 0, 3]
    battle = ([x - 1.6, 2.35, 1.56], [x - 1.6, 1.35, 1.56 - np.tan(np.radians(10))], 664 / 800)
    if key == "Tarda":
        close = ([-0.98, -0.23, 0.69], [0, -0.36, 0.22], 0.472)
    elif key == "Passo":
        close = ([-1.28, -1.23, 0.63], [0, -0.58, 0.33], 0.45)
    elif key == "Lascia":
        close = ([2.33, -0.91, 1.52], [0, -0.28, 1.10], 0.505)
    else:
        close = ([1.54, -1.12, 0.96], [0, -0.68, 0.37], 0.498)
    return [battle, close]


def caption(f, j):
    k, i = clips[f]
    name, d, yaw = labels[k]
    event = (
        "Passo"
        if i < 97
        else ("Mancato" if k == "Fuori" else "Ferita" if k == "Lascia" else "Parata")
        if i < 109
        else "Rientro"
    )
    return (
        f"{str(d).replace('.', ',')} cm    {yaw:+d}°    /    {name}    /    F {i}    ·    {event}"
    )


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
        m[:3, 3] = [2 * (i % 3 - 1), 0.9 - 2 * (i // 3), -0.18]
        studio.mesh(W / "Floor.glb", 70 + i)
    seen = {}
    for f in [65, 68, 70, 72] if "--probe" in sys.argv else frames:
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
        "KAEL    /    Guardia in movimento",
        ["Camera #246   ·   simulazione a 90°", "Zampe, guardia e impugnatura"],
        ["Cambio diretto", "Guardia sul passo"],
        caption,
        (14, 70, 127, 182),
        rate=30,
    )
