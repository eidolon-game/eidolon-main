"""Render R02 with the stage published at 0c373f7. Supply the work directory as argv[1]."""

import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(WORK))
import stage
from stage import GOLD, MUTED, NAVY, TEAL, WHITE, H, W, caption, look


def camera(close, z):
    if close:
        eye, focus, tan = (
            [-2.26, -2.36, 1.14 + 0.86 * z],
            [0.0, 0.0, 0.86 + 0.86 * z],
            0.38,
        )
    else:
        eye, focus, tan = (
            [-0.45, 3.5, 1.56 + 0.61 * z],
            [-0.45, 0.0, 0.84 + 0.61 * z],
            9 / 16,
        )
    proj = np.array(
        [
            [H / W / tan, 0, 0, 0],
            [0, 1 / tan, 0, 0],
            [0, 0, -1.002, -0.1001],
            [0, 0, -1, 0],
        ]
    )
    return np.array(eye), proj @ look(np.array(eye), np.array(focus))


def frames(work, times):
    poses = dict(np.load(work / "poses.npz"))
    stage.HERE = HERE
    render = stage.setup(work.parent / "Kael.glb", poses)
    for f in times:
        stage.camera = lambda close, z=poses["track"][f, 1]: camera(close, z)
        for mode in "AB":
            for k, im in enumerate(render(mode, f)):
                im.save(work / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 20 == 0:
            print(f, flush=True)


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
        caption(d, x + 84, 128, ("Walk / Idle  ·  R02", "Raccordo  ·  R02")[k], 23)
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
    phase = [
        (0, "Cammino"),
        (120, "Arresto"),
        (150, "Svolta a sinistra"),
        (210, "Salto e atterraggio"),
    ]
    for k, (begin, label) in enumerate(phase):
        active = begin <= f and (k == 3 or f < phase[k + 1][0])
        x = 28 + 390 * k
        d.rectangle((x, 766, x + 373, 770), fill="#354852")
        if begin <= f:
            duration = (phase[k + 1][0] if k < 3 else 306) - begin
            d.rectangle(
                (x, 766, x + 373 * min(1, (f - begin + 1) / duration), 770),
                fill=TEAL if active else "#428579",
            )
        caption(d, x, 794, label, 23, TEAL if active else MUTED, "Bold")
    event = next(
        msg
        for at, msg in reversed(
            [
                (0, "Due cicli di Walk"),
                (120, "Frena sul sinistro"),
                (155, "Il destro resta piantato"),
                (177, "Il sinistro riceve il peso"),
                (200, "Cambio di fronte completato"),
                (210, "Salto al comando"),
                (220, "Volo   /   Azione di #151"),
                (272, "Contatto e assorbimento"),
                (296, "Rientro in Idle"),
            ]
        )
        if f >= at
    )
    caption(d, 28, 849, event, 28, WHITE, "Bold")
    caption(d, 28, 896, "Stacco a F210   /   Primo appoggio a F271,25", 19, MUTED)
    caption(
        d,
        28,
        928,
        "Simulazione fuori motore   /   30 fps   /   Tempi a 60 Hz",
        18,
        MUTED,
    )
    caption(d, 664, 846, "Quota del bacino B", 19, MUTED)
    z = poses["Bz"]

    def point(i):
        return (665 + i * 1.48, 924 - (z[i] - 0.6) * 46)

    d.line([point(i) for i in range(len(z))], fill="#49616b", width=3)
    if f:
        d.line([point(i) for i in range(f + 1)], fill=TEAL, width=3)
    x, y = point(f)
    d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WHITE)
    caption(d, 1192, 846, "Impronte fisse al contatto", 19, MUTED)
    for j, (label, ink) in enumerate([("Sinistro", TEAL), ("Destro", GOLD)]):
        x = 1194 + j * 188
        d.ellipse((x, 884, x + 23, 907), outline=ink, width=4)
        caption(d, x + 36, 895, label, 22, WHITE)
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
            "30",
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
                for f in range(0, 307, 2):
                    frame = panel(work, poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 822), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 28, 40, "KAEL   /   R02", 29, WHITE, "Bold")
    caption(
        d,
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
            (136, "Arresto"),
            (166, "Svolta"),
            (190, "Cambio"),
            (218, "Salto"),
            (240, "Volo"),
            (276, "Contatto"),
        ]
    ):
        x, y = (j % 3) * 534, 80 + (j // 3) * 336
        im = (
            Image.open(work / f"B1_{f:03}.png")
            .crop((0, 5, 800, 661))
            .resize((396, 325), Image.Resampling.LANCZOS)
        )
        sheet.paste(im, (x + 120, y))
        caption(d, x + 14, y + 35, f"F{f:03}", 21, TEAL, "Bold")
        caption(d, x + 14, y + 78, text, 21, WHITE)
        caption(
            d,
            x + 14,
            y + 120,
            f"{poses['Bz'][f] * 100:.1f}".replace(".", ","),
            21,
            WHITE,
        )
        caption(d, x + 14, y + 146, "cm", 18, MUTED)
    caption(
        d,
        25,
        785,
        "Quota del bacino rispetto al piano. La camera segue parte del movimento verticale.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=94)


if __name__ == "__main__":
    if "--compose" not in sys.argv:
        frames(WORK, range(0, 307, 2))
    compose(WORK)
