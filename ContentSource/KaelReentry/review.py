"""Dodge recovery and footfall review using the #208 stage."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[-1]).resolve()
SOURCE = WORK.parent / "Kael.glb"
assert (
    hashlib.sha256((WORK / "stage.py").read_bytes()).hexdigest()
    == "a7dc30e7dc704f1b9ffea5b8557749d34c45dc43c7d1e4c9c341136070710e3e"
)
sys.path.insert(0, str(WORK))
import stage
from stage import GOLD, MUTED, NAVY, TEAL, WHITE, W, caption

stage.HERE = HERE
# Follow one left toe point even during A's premature loss of support.
checks = json.loads((HERE / "proof/checks.json").read_text())
toe_peak = {
    mode: np.maximum.accumulate(
        [
            checks[mode]["exit"][str(i / 8)]["left_toe_dxy_mm"]
            for i in range(120 * 8, 124 * 8 + 1)
        ]
    )[::8]
    for mode in "AB"
}


def status(poses, mode, f):
    h = poses[mode + "feet"][f, :, :, 2].min(axis=1)
    if h.min() >= 0.002:
        return "Volo", WHITE
    if h.max() < 0.002:
        return "Doppio appoggio", WHITE
    return ("Sinistro", TEAL) if h[0] < 0.002 else ("Destro", GOLD)


def detail(img, d, work, poses, mode, f, x):
    # A common crop in both panels, centered on the target plant in B.
    j = int(f >= 126)
    target = poses["Bfeet"][f, j].mean(axis=0)
    target[1] += poses["track"][f, 0]
    target[2] = max(0.055, target[2] + 0.03)
    _, vp = stage.camera(True)
    clip = vp @ np.r_[target, 1]
    u, v = (clip[:2] / clip[3]) * [W / 2, -stage.H / 2] + [W / 2, stage.H / 2]
    u, v = round(u), min(stage.H - 53, round(v))
    with Image.open(work / f"{mode}1_{f:03}.png") as cam:
        tile = cam.crop((u - 87, v - 52, u + 87, v + 52)).resize(
            (200, 120), Image.Resampling.LANCZOS
        )
    x += 18
    y = 473
    ink = (TEAL, GOLD)[j]
    d.rounded_rectangle(
        (x - 1, y - 1, x + 202, y + 189), radius=7, fill=NAVY, outline=ink, width=2
    )
    caption(d, x + 11, y + 17, ("Suola sinistra", "Suola destra")[j], 19, ink, "Bold")
    img.paste(tile, (x + 1, y + 34))
    sole = float(poses[mode + "feet"][f, j, :, 2].min() * 1000)
    if abs(sole) < 0.05:
        sole = 0.0
    label = f"Quota   {sole:.1f} mm".replace(".", ",")
    caption(
        d, x + 11, y + 171, label, 19, "#ff9984" if sole < -1 else WHITE, "Semibold"
    )


def panel(work, poses, view, f, slow):
    img = Image.new("RGB", (2 * W, 960), NAVY)
    d = ImageDraw.Draw(img)
    for k, mode in enumerate("AB"):
        x = k * W
        with Image.open(work / f"{mode}{view}_{f:03}.png") as im:
            img.paste(im, (x, 84))
        ink = (GOLD, TEAL)[k]
        d.rounded_rectangle((x + 25, 106, x + 70, 151), radius=6, fill=ink)
        caption(d, x + 47, 128, mode, 28, NAVY, "Bold", "mm")
        caption(d, x + 84, 128, ("Fusione  ·  0,20 s", "Spinta sulla punta")[k], 23)
        h = poses[mode + "z"][f]
        caption(
            d,
            x + W - 25,
            127,
            f"Bacino   {100 * h:.1f} cm".replace(".", ","),
            21,
            WHITE,
            "Semibold",
            "rm",
        )
        if 120 <= f <= 145:
            end = min(124, f)
            delta = toe_peak[mode][end - 120]
            caption(
                d,
                x + W - 25,
                160,
                f"Punta sx   F120–{end}   /   max XY   {delta:.3f} mm".replace(
                    ".", ","
                ),
                19,
                ink,
                "Semibold",
                "rm",
            )
        if 112 <= f <= 145:
            detail(img, d, work, poses, mode, f, x)
        msg, tint = status(poses, mode, f)
        d.rounded_rectangle((x + 24, 675, x + 245, 722), radius=6, fill=NAVY)
        caption(d, x + 40, 699, msg, 22, tint, "Bold")
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PRIMA DISCESA     •     KAEL", 20, MUTED)
    caption(
        d,
        798,
        41,
        ("Camera a 3,50 m", "Vista ravvicinata")[view],
        24,
        WHITE,
        "Semibold",
        "mm",
    )
    caption(
        d,
        1570,
        41,
        ("1×" if not slow else "1/3×")
        + f"       F {f:03d}      {f / 60:4.2f} s".replace(".", ","),
        24,
        TEAL,
        "Bold",
        "rm",
    )
    phases = [
        (0, "Corsa"),
        (72, "Frenata"),
        (102, "Q  ·  Schivata"),
        (120, "W  ·  Ripartenza"),
        (146, "Corsa"),
    ]
    for i, (start, title) in enumerate(phases):
        end = phases[i + 1][0] if i < 4 else 218
        x = 28 + 312 * i
        d.rectangle((x, 766, x + 294, 770), fill="#354852")
        if f >= start:
            d.rectangle(
                (x, 766, x + 294 * min(1.0, (f - start + 1) / (end - start)), 770),
                fill=TEAL if f < end else "#428579",
            )
        caption(d, x, 794, title, 22, TEAL if start <= f < end else MUTED, "Bold")
    length, _, speed = poses["track"][f]
    caption(
        d,
        28,
        850,
        f"{speed * 100:.0f} cm/s      /     {length:.2f} m".replace(".", ","),
        27,
        WHITE,
        "Bold",
    )
    labels = (
        (0, "Corsa a 400 cm/s"),
        (72, "Freno sul sinistro"),
        (85, "Carico sul destro"),
        (102, "Q   /   Impulso in avanti"),
        (115, "Contatto a sinistra"),
        (120, "W   /   Avanti"),
        (124, "Spinta del sinistro"),
        (125, "Passaggio al destro"),
        (128, "Arrivo sul destro"),
        (132, "Carico sul destro"),
        (139, "Stacco del destro"),
        (146, "Due cicli di corsa"),
    )
    state = next(label for start, label in reversed(labels) if start <= f)
    caption(d, 28, 894, state, 21, TEAL if 120 <= f < 146 else WHITE, "Bold")
    if 120 <= f < 146:
        caption(
            d,
            28,
            930,
            f"W simulata   +{(f - 120) * 1000 / 60:.0f} ms   /   fuori motore",
            18,
            WHITE,
        )
    else:
        caption(
            d, 28, 930, "Comandi simulati   /   fuori motore   /   60 fps", 18, MUTED
        )
    caption(d, 515, 846, "Quota del bacino B", 19, MUTED)
    z = poses["Bz"]

    def point(i):
        return (516 + i * 2.17, 934 - (z[i] - 0.60) * 228)

    d.line([point(i) for i in range(219)], fill="#49616b", width=3)
    marker = point(120)[0]
    d.line((marker, 866, marker, 940), fill=GOLD, width=2)
    caption(d, marker, 846, "W", 18, GOLD, "Bold", "mm")
    if f:
        d.line([point(i) for i in range(f + 1)], fill=TEAL, width=3)
    x, y = point(f)
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=WHITE)
    caption(d, 1062, 846, "Appoggi di B", 19, MUTED)
    for i, (label, ink) in enumerate([("Sinistro", TEAL), ("Destro", GOLD)]):
        y = 883 + i * 38
        caption(d, 1062, y, label, 19, ink)
        z = poses["Bfeet"][:, i, :, 2].min(axis=1)
        d.rectangle((1160, y - 7, 1565, y + 7), fill="#30404a")
        for a, b in np.flatnonzero(np.diff(np.r_[False, z < 0.002, False])).reshape(
            -1, 2
        ):
            d.rectangle(
                (1160 + 1.855 * a, y - 7, 1160 + 1.855 * min(218, b), y + 7), fill=ink
            )
    x = 1160 + 1.855 * f
    d.line((x, 865, x, 940), fill=WHITE, width=3)
    return img


def compose(work):
    poses = dict(np.load(work / "poses.npz"))
    for v, name in enumerate(("game", "close")):
        path = HERE / "proof" / (name + ".mp4")
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1600x960",
            "-r",
            "60",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "16",
            "-movflags",
            "+faststart",
            str(path),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            for repeat in (1, 3):
                for f in range(218):
                    frame = panel(work, poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    contact_sheet(work, poses)


def contact_sheet(work, poses):
    sheet = Image.new("RGB", (1600, 1088), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 28, 40, "KAEL   /   RIPARTENZA DOPO LA SCHIVATA", 28, WHITE, "Bold")
    caption(
        d,
        1572,
        40,
        "Comando avanti a F120    •    Studio fuori motore",
        22,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, title) in enumerate(
        [(120, "Avanti"), (124, "Spinta"), (128, "Contatto"), (132, "Carico")]
    ):
        x = 112 + j * 368
        caption(d, x + 177, 98, f"F{f}   /   {title}", 22, WHITE, "Semibold", "mm")
        for k, mode in enumerate("AB"):
            y = 130 + k * 430
            im = (
                Image.open(work / f"{mode}1_{f:03}.png")
                .crop((118, 24, 718, 644))
                .resize((351, 363), Image.Resampling.LANCZOS)
            )
            sheet.paste(im, (x, y))
            if j == 0:
                caption(d, 55, y + 172, mode, 44, (GOLD, TEAL)[k], "Bold", "mm")
            index = int(j >= 2)
            z = float(poses[mode + "feet"][f, index, :, 2].min() * 1000)
            if abs(z) < 0.05:
                z = 0.0
            label = ("Sinistro" if index == 0 else "Destro") + f"  {z:.1f} mm".replace(
                ".", ","
            )
            caption(
                d,
                x + 176,
                y + 388,
                label,
                21,
                "#ff9984" if z < -1 else WHITE,
                "Bold",
                "mm",
            )
    caption(
        d,
        28,
        1011,
        "Quota minima della suola rispetto al piano. Il segno negativo indica un affondamento.",
        21,
        MUTED,
    )
    caption(d, 28, 1053, "A    Fusione in 0,20 s", 21, GOLD, "Bold")
    caption(
        d,
        422,
        1053,
        "B    Spinta sulla stessa impronta e trasferimento sul destro",
        21,
        TEAL,
        "Bold",
    )
    sheet.save(HERE / "proof/contact.jpg", quality=94)


if __name__ == "__main__":
    if "--compose" not in sys.argv:
        stage.frames(SOURCE, WORK, range(218))
    compose(WORK)
