"""Preserve gameplay timing, with a second view centred on the front knee."""

import sys, shutil, json, hashlib
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W / "k"))
from Heavy import review as lens

p = dict(np.load(W / "pair.npz"))
assert str(p["sha"]) == hashlib.sha256((H / "studio.blend").read_bytes()).hexdigest()
labels = {
    "Stretto": ("125 cm   ·   frontale", (-0.1995, -0.7887, 0.3366), (-0.1384, -0.6323, 0.3548)),
    "Sinistra": ("130 cm   ·   −12°", (-0.0208, -0.8578, 0.340), (-0.0111, -0.6435, 0.3665)),
    "Destra": ("130 cm   ·   +12°", (-0.3679, -0.7752, 0.340), (-0.2719, -0.5834, 0.3665)),
    "Rifiuto": ("130 cm   ·   stamina 11,99", (-0.1987, -0.8342, 0.34), (-0.1465, -0.6202, 0.3631)),
}
clips = [
    (key, i)
    for key in labels
    for i in (range(65, 172, 2) if key == "Stretto" else range(77, 110, 2))
]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][4 * (i - 64)]


def views(f, m):
    key, i = clips[f]
    battle = ([-1.60, 2.35, 1.56], [-1.60, 1.35, 1.56 - np.tan(np.radians(10))], 664 / 800)

    def ease(t):
        u = np.clip(t, 0.0, 1.0)
        return u * u * (3 - 2 * u)

    _, a, b = labels[key]
    u = ease((i - 85) / 8)
    target = np.array(a) * (1 - u) + np.array(b) * u
    if i < 81 or i > 95:
        t = ease((81 - i) / 8) if i < 81 else ease((i - 95) / 8)
        out = np.array([0, -1.12, 0.52]) if i < 81 else np.array([0, -0.52, 0.40])
        at = target * (1 - t) + out * t
    else:
        t = 0.0
        at = target
    offset = (1 - t) * np.array([-0.57, 0.26, 0.68]) + t * np.array([-1.59, -0.34, 0.83])
    zoom = 0.156 * (1 - t) + 0.416 * t
    return [battle, (at + offset, at, zoom)]


def caption(f, j):
    k, i = clips[f]
    phase = (
        "Rifiutato"
        if k == "Rifiuto" and i < 97
        else "Preavviso"
        if i < 97
        else "Morso"
        if i < 108
        else "Recupero"
    )
    return f"{labels[k][0]}    /    F {i}    /    {phase}"


out = W / "full"
out.mkdir(exist_ok=True)
lens.paired.W = out


def annotate(image, f, side):
    key, i = clips[f]
    if not 81 <= i <= 95:
        return
    q = json.loads((W / ("limb" + side + key + ".json")).read_text())
    assert q["source"] == str(p["sha"])
    n = sum(v[2] for v in q["tests"]["head"] if v[0] == i)
    draw = lens.ImageDraw.Draw(image)
    st = lens.paired.st
    tone = st.GOLD if n else st.TEAL
    draw.rounded_rectangle((189, 590, 611, 644), 9, fill=st.NAVY)
    st.caption(
        draw, 400, 617, f"Coppie di triangoli in incrocio    {n}", 21, tone, "Semibold", "mm"
    )
    if i in (85, 93):
        for start in range(22, 360, 90):
            draw.arc((340, 272, 460, 392), start, start + 46, fill=tone, width=3)


def render():
    studio = lens.large.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb", skin=lens.skin)
    studio.mesh(W / "Crawler.glb")
    studio.mesh(lens.Rigid(), 69)
    floor = np.repeat(np.eye(4)[None], 9, axis=0)
    for i, m in enumerate(floor):
        m[:3, 3] = [2 * (i % 3 - 1), 0.7 - 2 * (i // 3), -0.18]
        studio.mesh(W / "Floor.glb", 70 + i)
    for f in [10, 14, 17, 58, 79] if "--probe" in sys.argv else frames:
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
            for j, image in enumerate(
                studio.render(np.concatenate([M, floor]), views(f, M), [0, -0.72, 0.74])
            ):
                if not j:
                    d = lens.ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=lens.paired.st.NAVY)
                if j:
                    annotate(image, f, label)
                image.save(out / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


if "--compose" not in sys.argv:
    render()
if not {"--probe", "--odd", "--even"}.intersection(sys.argv):
    lens.paired.publish(
        H / "proof",
        frames,
        "STRISCIANTE    /    Zampa",
        ["Camera #246   ·   simulazione a 90°", "Testa e zampa anteriore"],
        ["Preavviso armato", "Ginocchio corretto"],
        caption,
        (10, 14, 58, 79),
        rate=30,
    )
