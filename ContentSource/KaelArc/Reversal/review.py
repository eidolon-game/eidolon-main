"""Cambi di asse. Camera e appoggi."""

import sys, shutil
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
from PIL import ImageDraw
import paired

p = dict(np.load(W / "pair.npz"))
labels = dict(
    Sinistra=90,
    Destra=-90,
    Obliquo=135,
    ObliquoR=-135,
    Inverso=180,
    InversoR=-180,
    Lascia=180,
    LasciaR=-180,
)
clips = [
    (key, i)
    for key in labels
    for i in range(36 if key == "Inverso" else 64, 160 if key == "Inverso" else 137, 2)
]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][4 * (i - 36)]


def views(f, m):
    key, i = clips[f]
    x, y, z = m[0, :3, 3]
    side = 1 if labels[key] > 0 else -1
    battle = (
        [x - 1.6, y + 2.35, 1.56],
        [x - 1.6, y + 1.35, 1.56 - np.tan(np.radians(10))],
        664 / 800,
    )
    if key.startswith("Lascia"):
        close = ([x + side * 2.7, y - 0.21, 1.57], [x, y, 0.87], 0.416)
    elif side < 0:
        close = ([x - 1.25, y - 1.46, 1.44], [x, y, 0.44], 0.436)
    else:
        close = ([x + 1.75, y + 0.41, 1.43], [x, y, 0.41], 0.447)
    return [battle, close]


def caption(f, j):
    k, i = clips[f]
    event = (
        "Corsa"
        if i < 72
        else "Freno"
        if i < 84
        else "Rilascio"
        if i >= 89 and k.startswith("Lascia")
        else "Volta"
        if i < 105
        else "Spinta"
        if i < 123
        else "Corsa"
    )
    return f"{labels[k]:+d}°    /    input a F72    /    F {i}    ·    {event}"


out = W / "full"
out.mkdir(exist_ok=True)
paired.W = out


def render():
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    floor = np.repeat(np.eye(4)[None], 16, axis=0)
    for i, m in enumerate(floor):
        m[:3, 3] = [2 * (i % 4 - 1.5), 4.45 - 2 * (i // 4), -0.18]
        studio.mesh(W / "Floor.glb", 17 + i)
    seen = {}
    for f in [9, 15, 49, 88, 170, 175, 183, 199, 282] if "--probe" in sys.argv else frames:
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
                studio.render(
                    np.concatenate([M, floor]), views(f, M), [M[0, 0, 3], M[0, 1, 3], 0.74]
                )
            ):
                if not j:
                    d = ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                image.save(out / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


if "--compose" not in sys.argv:
    render()
if "--probe" not in sys.argv:
    paired.publish(
        H / "proof",
        frames,
        "KAEL    /    Cambio di direzione",
        ["Camera #246   ·   simulazione a 90°", "Passi e trasferimento del peso"],
        ["Ciclo diretto", "Appoggi ricalcolati"],
        caption,
        (9, 49, 174, 278),
        rate=30,
    )
