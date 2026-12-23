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
import json, hashlib

assert str(p["sha"]) == hashlib.sha256((H / "studio.blend").read_bytes()).hexdigest()
clips = [
    (key, i)
    for key, (fire, d, end) in labels.items()
    for i in range({"Mancato": 84, "Carico": 98, "Sollevato": 142, "Ritorno": 142}[key], end + 1, 2)
]
frames = range(len(clips))


def data(f, side):
    key, i = clips[f]
    return p[side + key][4 * (i - 80)]


def views(f, m):
    key, i = clips[f]
    y = m[0, 1, 3]
    b = m[47, 1, 3]
    battle = ([-1.6, 2.35 + y, 1.56], [-1.60, 1.35 + y, 1.56 - np.tan(np.radians(10))], 664 / 800)
    # The right-hand group is visible from positive X after the half turn.
    x = 1 if key in ["Mancato", "Sollevato"] else -1
    close = ([x * 1.41, b - 0.38, 0.48], [x * 0.418, b, 0.09], 0.367)
    return [battle, close]


def caption(f, j):
    key, i = clips[f]
    fire, d, end = labels[key]
    return f"{key}    /    {d} cm    /    Q a F{fire}    /    F {i}"


def annotate(img, f, label):
    key, i = clips[f]
    q = json.loads((W / ("step" + label + key + ".json")).read_text())
    assert q["source"] == str(p["sha"])
    counts = dict(q["tests"]["crossings"])
    pairs = counts.get(i, [])
    n = sum(row[-1] for row in pairs)
    st = lens.paired.st
    d = lens.ImageDraw.Draw(img)
    d.rounded_rectangle((160, 590, 640, 645), 10, fill=st.NAVY)
    st.caption(
        d,
        400,
        618,
        f"Incroci tra triangoli sulle sei zampe     {n}",
        19,
        st.GOLD if n else st.TEAL,
        "Semibold",
        "mm",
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
        m[:3, 3] = [2 * (i % 3 - 1), 2.33 - 2 * (i // 3), -0.18]
        studio.mesh(W / "Floor.glb", 70 + i)
    seen = {}
    for f in [9, 41, 108] if "--probe" in sys.argv else frames:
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
                if j and "--probe" not in sys.argv:
                    annotate(image, f, label)
                image.save(out / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


if "--compose" not in sys.argv:
    render()
if "--probe" not in sys.argv:
    lens.paired.publish(
        H / "proof",
        frames,
        "STRISCIANTE    /    Appoggi",
        ["Camera #246   ·   simulazione a 90°", "Tre appoggi per lato"],
        ["Rincorsa precedente", "Nuova falcata"],
        caption,
        (9, 41, 50, 115),
        rate=30,
    )
