"""Camera, distacco e rincorsa dopo il morso."""

import sys, hashlib
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W / "k"))
from Heavy import review as lens

p = dict(np.load(W / "pair.npz"))
assert str(p["sha"]) == hashlib.sha256((H / "studio.blend").read_bytes()).hexdigest()
labels = {
    "Destra": ("−90°", 148, 213),
    "Sinistra": ("+90°", 155, 216),
    "Diagonale": ("−45°", 150, 246),
    "Pietra": ("−90°  ·  pietra", 148, 187),
}
clips = [(key, i) for key, (_, fire, last) in labels.items() for i in range(145, last + 13, 2)]
frames = range(len(clips))
out = W / "full"
out.mkdir(exist_ok=True)
lens.paired.W = out


def data(f, side):
    key, t = clips[f]
    return p[side + key][4 * (t - 144)]


def views(f, m):
    key, t = clips[f]
    hero = m[0, :3, 3].copy()
    enemy = m[47, :3, 3].copy()
    hero[2] = enemy[2] = 0
    # Follow the line of sight with a small lag to keep both bodies on screen.
    prior = data(max(0, f - min(2, (t - 145) // 2)), "B")
    direction = prior[47, :3, 3] - prior[0, :3, 3]
    direction[2] = 0
    direction /= np.linalg.norm(direction)
    right = np.cross(direction, [0, 0, 1])
    direction = 0.8 * direction - 0.6 * right
    right = np.cross(direction, [0, 0, 1])
    eye = hero - 3.50 * direction + 0.72 * right + [0, 0, 1.56]
    battle = (eye, eye + direction - [0, 0, np.tan(np.radians(10))], 664 / 800)
    view = 1 if key == "Sinistra" else -1
    focus = enemy + [0, 0, 0.26]
    at = focus + direction * (-0.15 if key == "Pietra" else 0)
    detail = (focus + view * right * 1.98 + direction * 0.60 + [0, 0, 1.15], at, 0.405)
    return [battle, detail]


def caption(f, j):
    key, t = clips[f]
    label, fire, last = labels[key]
    phase = (
        "Rincorsa"
        if t < fire
        else "Seconda Q"
        if t <= fire + 12
        else "Curva"
        if t < fire + 26
        else "Rincorsa"
        if t < last
        else "Blocco"
        if key == "Pietra"
        else "Portata"
    )
    return f"{label}     /     F {t}     /     {phase}"


def scene(f, side):
    key, t = clips[f]
    mat = data(f, side)
    floor = np.repeat(np.eye(4)[None], 10, axis=0)
    for i, m in enumerate(floor[:9]):
        m[:3, 3] = [
            2.2 * (i % 3 - 1) + (-1 if key == "Sinistra" else 1),
            2.2 * (i // 3 - 1) + (2.1 if key == "Diagonale" else 1.65),
            -0.18,
        ]
        m[0, 0] = m[1, 1] = 1.10
    floor[9, 2, 3] = -5
    if key == "Pietra":
        e = p["BPietra"][-1, 47]
        axis = -e[:3, 1]
        floor[9, :3, 0] = e[:3, 0] * 0.34
        floor[9, :3, 1] = [0, 0, 0.38]
        floor[9, :3, 2] = axis * (0.18 / 0.178)
        floor[9, :3, 3] = e[:3, 3] + axis * 0.5894 + [0, 0, 0.38]
    return np.concatenate([mat, floor])


def render():
    studio = lens.large.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb", skin=lens.skin)
    studio.mesh(W / "Crawler.glb")
    studio.mesh(lens.Rigid(), 69)
    for i in range(10):
        studio.mesh(W / "Floor.glb", 70 + i)
    for f in [5, 13, 51, len(clips) - 7] if "--probe" in sys.argv else frames:
        for label in "AB":
            M = scene(f, label)
            for j, image in enumerate(studio.render(M, views(f, M), M[47, :3, 3] + [0, 0, 0.38])):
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
        "STRISCIANTE    /    Rincorsa in curva",
        ["Camera #246   ·   orientamento di studio", "Cambio di lato e appoggi"],
        ["Falcata ruotata", "Impronte in curva"],
        caption,
        (6, 51, 101, len(clips) - 7),
        rate=30,
    )
