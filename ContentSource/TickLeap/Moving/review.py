"""Zecca S06. Movimento, contatto, risposta e secondo appoggio."""

from pathlib import Path
import sys, shutil
import numpy as np
from PIL import ImageDraw

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

# Expand only the shared projection's joint array to include the twelve floor tiles.
for method in (paired.Studio.__init__, paired.Studio.render):
    code = method.__code__
    method.__code__ = code.replace(
        co_consts=tuple("m[58]" if k == "m[50]" else 58 if k == 50 else k for k in code.co_consts)
    )
p = dict(np.load(W / "pair.npz"))
labels = dict(Centrale=(55.8, 0), Obliquo=(54.6, -7), Uscita=(57, 7), Passaggio=(58.2, 90))
clips = [
    (key, i)
    for key in labels
    for i in range(
        0 if key in ["Centrale", "Passaggio"] else 32,
        145 if key in ["Centrale", "Passaggio"] else 104,
        2,
    )
]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][10 * i]


def views(f, m):
    key, i = clips[f]
    x, y, z = m[29, :3, 3]
    if key == "Passaggio":
        battle = ([1.6, y - 2.35, 1.56], [1.6, y - 1.35, 1.56 - np.tan(np.radians(10))], 664 / 800)
    elif key == "Centrale":
        battle = (
            [x + 1.60, y - 2.35, 1.56],
            [x + 1.60, y - 1.35, 1.56 - np.tan(np.radians(10))],
            664 / 800,
        )
    else:
        a = np.radians(labels[key][1])
        cx = x + 1.60 * np.cos(a) + 2.35 * np.sin(a)
        cy = y + 1.60 * np.sin(a) - 2.35 * np.cos(a)
        battle = (
            [cx, cy, 1.56],
            [cx - np.sin(a), cy + np.cos(a), 1.56 - np.tan(np.radians(10))],
            664 / 800,
        )
    t = min(1.0, max(0.0, (i - 39) / (labels[key][0] - 39)))
    focus = y + 0.24 + (1 - t) * (-y - 0.2)
    if key == "Passaggio":
        detail = ([0.53, focus + 2.01, 1.24], [0.53, focus, 0.36], 0.64)
    elif key == "Obliquo":
        detail = ([-0.86, focus - 0.51, 0.53], [0, focus, 0.21], 0.30)
    elif key == "Uscita":
        detail = ([1.05, focus + 0.16, 0.42], [0.02, focus, 0.23], 0.345)
    else:
        detail = ([-0.99, focus + 0.23, 0.44], [0, focus, 0.215], 0.365)
    return [battle, detail]


def caption(f, j):
    k, i = clips[f]
    h, angle = labels[k]
    event = (
        "Mira"
        if i < 39
        else "Balzo"
        if i < h
        else "Mancato"
        if k == "Passaggio" and i < 74
        else "Impatto"
        if i < h + 4
        else "Recupero"
        if i < h + (81 if k == "Passaggio" else 39)
        else "Disponibile"
    )
    tag = "Cammino" if k == "Passaggio" else f"{angle:+d}°"
    return f"{(h - 39) * 980 / 60:.1f} cm    {tag}    /    F {i}    ·    {event}".replace(".", ",")


out = W / "full"
out.mkdir(exist_ok=True)
paired.W = out


def render():
    studio = paired.Studio(p["names"])
    studio.mesh(W / "Tick.glb")
    studio.names[:29] = ["creature"] * 29
    studio.mesh(W.parent / "Kael.glb")
    tiles = []
    for y in [0, -2, -4, -6]:
        for x in [-2, 0, 2]:
            studio.mesh(W / "Floor.glb", 46 + len(tiles))
            M = np.eye(4)
            M[:3, 3] = [x, y, -0.18]
            tiles.append(M)
    seen = {}
    for f in [18, 29, 39, 85, 86, 123, 169, 200] if "--probe" in sys.argv else frames:
        for label in "AB":
            M = data(f, label)
            token = (M.tobytes(), repr(views(f, M)))
            if token in seen:
                other, idx = seen[token]
                for j in (0, 1):
                    shutil.copyfile(out / f"{other}{j}_{idx}.png", out / f"{label}{j}_{f}.png")
                continue
            seen[token] = label, f
            pair = studio.render(
                np.concatenate([M, np.array(tiles)]), views(f, M), [0.04, M[0, 1, 3], 0.44]
            )
            for j, img in enumerate(pair):
                if not j:
                    d = ImageDraw.Draw(img)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                img.save(out / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


if "--compose" not in sys.argv:
    render()
if "--probe" not in sys.argv:
    paired.publish(
        H / "proof",
        frames,
        "ZECCA    /    Passo in volo",
        ["Camera #246   ·   simulazione a 90°", "Mandibola, stivale e separazione"],
        ["Arresto precedente", "Freno sul passo"],
        caption,
        (29, 86, 123, 174),
        rate=30,
    )
