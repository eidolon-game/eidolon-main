"""Paired R02 speed and footfall review using the #208 stage."""

import hashlib
import json
import subprocess
import sys
from functools import lru_cache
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


@lru_cache(maxsize=1)
def phase_peaks():
    info = json.loads((HERE / "proof/checks.json").read_text())
    return {
        key: [
            max(x["mm"] for x in info[key]["max_per_phase"][name].values())
            for name in ("run", "acceleration", "sprint", "deceleration", "return")
        ]
        for key in "AB"
    }


def status(poses, mode, f):
    h = poses[mode + "feet"][f, :, :, 2].min(axis=1)
    if h.min() >= 0.002:
        return "Volo", WHITE
    if h.max() < 0.002:
        return "Doppio appoggio", WHITE
    return ("Sinistro", TEAL) if h[0] < 0.002 else ("Destro", GOLD)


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
        caption(d, x + 84, 128, ("Walk 2×  ·  R02", "Sprint  ·  R02")[k], 23)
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
        segment = sum(f >= i for i in (72, 105, 165, 198))
        peak = phase_peaks()[mode][segment]
        caption(
            d,
            x + 25,
            179,
            f"Deriva max   {peak:.3f} mm".replace(".", ","),
            19,
            ink,
            "Bold",
            "lm",
        )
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
        (72, "Shift premuto"),
        (105, "Sprint"),
        (165, "Shift rilasciato"),
        (198, "Corsa"),
    ]
    for i, (start, title) in enumerate(phases):
        end = phases[i + 1][0] if i < 4 else 270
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
    caption(
        d,
        28,
        894,
        "Shift attivo" if 72 <= f < 165 else "Shift libero",
        21,
        TEAL if 72 <= f < 165 else WHITE,
        "Bold",
    )
    caption(d, 218, 894, "Rampa simulata   /   0,55 s", 19, MUTED)
    caption(d, 28, 930, "Fuori motore   /   60 fps", 18, MUTED)
    caption(d, 564, 846, "Quota del bacino B", 19, MUTED)
    z = poses["Bz"]

    def point(i):
        return (565 + i * 1.59, 934 - (z[i] - 0.776) * 530)

    d.line([point(i) for i in range(271)], fill="#49616b", width=3)
    if f:
        d.line([point(i) for i in range(f + 1)], fill=TEAL, width=3)
    x, y = point(f)
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=WHITE)
    caption(d, 1062, 846, "Sostegno di B   /   due passi per ciclo", 19, MUTED)
    for i, (label, ink) in enumerate([("Sinistro", TEAL), ("Destro", GOLD)]):
        y = 883 + i * 38
        caption(d, 1062, y, label, 19, ink)
        z = poses["Bfeet"][:, i, :, 2].min(axis=1)
        d.rectangle((1160, y - 7, 1565, y + 7), fill="#30404a")
        for a, b in np.flatnonzero(np.diff(np.r_[False, z < 0.002, False])).reshape(
            -1, 2
        ):
            d.rectangle(
                (1160 + 1.5 * a, y - 7, 1160 + 1.5 * min(270, b), y + 7), fill=ink
            )
    x = 1160 + 1.5 * f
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
                for f in range(270):
                    frame = panel(work, poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 812), NAVY)
    draw = ImageDraw.Draw(sheet)
    caption(draw, 25, 40, "KAEL   /   R02", 29, WHITE, "Bold")
    caption(
        draw,
        1570,
        40,
        "Proposta B    •    Studio fuori motore",
        24,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, text) in enumerate(
        [
            (4, "Carico"),
            (72, "Shift"),
            (90, "Spinta"),
            (108, "Sprint"),
            (116, "Volo"),
            (165, "Rilascio"),
        ]
    ):
        x, y = (j % 3) * 534, 80 + (j // 3) * 336
        im = (
            Image.open(work / f"B1_{f:03}.png")
            .crop((0, 35, 800, 643))
            .resize((414, 314), Image.Resampling.LANCZOS)
        )
        sheet.paste(im, (x + 100, y))
        caption(draw, x + 14, y + 35, f"F{f:03}", 21, TEAL, "Bold")
        caption(
            draw,
            x + 14,
            y + 76,
            f"{poses['Bz'][f] * 100:.1f}".replace(".", ","),
            24,
            WHITE,
        )
        caption(draw, x + 14, y + 104, "cm", 18, MUTED)
        caption(draw, x + 110, y + 25, text, 20, WHITE, "Bold")
    caption(
        draw,
        24,
        773,
        "Quota del bacino in cm. Dalla corsa allo sprint e ritorno, velocità in avanti da 400 a 650 cm/s e di nuovo a 400.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=94)


if __name__ == "__main__":
    if "--compose" not in sys.argv:
        stage.frames(SOURCE, WORK, range(270))
    compose(WORK)
