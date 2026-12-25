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
    "Avvio": ("140 cm   ·   frontale", 64),
    "Stretto": ("125 cm   ·   vicino", 68),
    "Destra": ("130 cm   ·   +12°", 70),
    "Sinistra": ("130 cm   ·   −12°", 66),
    "Letale": ("135 cm   ·   letale", 78),
    "Rifiuto": ("130 cm   ·   stamina sotto 12", 68),
}
clips = [(key, i) for key in labels for i in range(64, 173)]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][4 * (i - 64)]


def views(f, m):
    key, i = clips[f]
    battle = ([-1.60, 2.35, 1.56], [-1.60, 1.35, 1.56 - np.tan(np.radians(10))], 664 / 800)
    if key == "Letale":
        close = ([-2.28, -1.62, 1.28], [0, -0.7, 0.96], 0.52)
    else:
        z = np.interp(i, [64, 85, 96, 101, 125, 172], [0.57, 0.58, 0.21, 0.23, 0.69, 0.76])
        y = np.interp(i, [64, 84, 96, 100, 123, 172], [-1.12, -1.21, -0.37, -0.37, -0.91, -0.91])
        distance = np.interp(i, [64, 82, 96, 100, 125, 172], [1.62, 1.75, 1.22, 1.22, 2.31, 2.35])
        close = ([-distance, y - 0.38, 0.84], [0, y, z], 0.41)
    return [battle, close]


def caption(f, j):
    k, i = clips[f]
    view, fire = labels[k]
    outcome = "Attesa"
    if k == "Letale" and i >= fire:
        outcome = "Rimosso" if j or i >= fire + 14 else "Attesa del taglio"
    elif k == "Rifiuto" and i < 97:
        outcome = "Nessun attacco"
    elif i >= 119:
        outcome = "Recupero"
    elif i >= 97:
        outcome = "Morso e risposta"
    elif i >= fire:
        outcome = "Preavviso attivo"
    return f"{view}    /    F {i}    /    {outcome}"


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
    for f in [2, 7, 17, 64, 126, 231] if "--probe" in sys.argv else frames:
        if "--odd" in sys.argv and clips[f][1] % 2 == 0:
            continue
        if "--even" in sys.argv and clips[f][1] % 2:
            continue
        for label in "AB":
            M = data(f, label)
            if label == "B" and np.array_equal(data(f, "A"), M):
                for j in (0, 1):
                    shutil.copyfile(out / f"A{j}_{f}.png", out / f"B{j}_{f}.png")
                continue
            if M[47, 0, 0] == 0:
                M = M.copy()
                M[47:69] = np.eye(4)
                M[47:69, 2, 3] = -20.0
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
if not {"--probe", "--odd", "--even"}.intersection(sys.argv):
    lens.paired.publish(
        H / "proof",
        frames,
        "STRISCIANTE    /    Preavviso",
        ["Camera #246   ·   simulazione a 90°", "Capo, lama e mandibole"],
        ["Senza reazione", "Esito al comando"],
        caption,
        (4, 127, 251, 459),
        rate=60,
    )
