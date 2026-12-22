"""A/B for the moving recovery with the reference draw stage from #238."""

import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[1]).resolve()
for source, digest in [
    (
        "camera_turn.py",
        "425787972f1f551ad0959d7373366f2969eb03cc522b2879e96af54909970d23",
    ),
    ("stage.py", "a7dc30e7dc704f1b9ffea5b8557749d34c45dc43c7d1e4c9c341136070710e3e"),
]:
    assert hashlib.sha256((WORK / source).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(WORK))
import camera_turn as stage
from camera_turn import draw_support, setup
from stage import GOLD, MUTED, NAVY, TEAL, WHITE, H, W, caption, look


def camera(close, d):
    if close:
        eye, focus, tan = ([0.38, -1.13, 3.42], [0.665, -0.38, 0.21], 0.37)
    else:
        right = np.array([0.8660254, -0.5, 0])
        forward = np.array([0.5, 0.8660254, 0])
        base = np.array([0.52 * d, -1.4, 0]) + 0.45 * right
        eye, focus, tan = (
            base - 3.50 * forward + [0, 0, 1.56],
            base + [0, 0, 0.84],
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


stage.camera = camera


def differs(f):
    return 33 < f < 96


def frames(poses, times):
    render = setup(HERE.parent / "FirstDescentRig/SK_CrawlerStrike.glb", poses)
    for f in times:
        for mode in "AB" if differs(f) else "A":
            for k, im in enumerate(render(mode, f)):
                im.save(WORK / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 20 == 0:
            print(f, flush=True)


def panel(poses, view, f, slow):
    img = Image.new("RGB", (2 * W, 960), NAVY)
    d = ImageDraw.Draw(img)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PRIMA DISCESA     •     STRISCIANTE", 20, MUTED)
    caption(
        d,
        831,
        41,
        ("Distanza di gioco", "Appoggi dall’alto")[view],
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
    for i, mode in enumerate("AB"):
        x = i * W
        src = mode if differs(f) else "A"
        with Image.open(WORK / f"{src}{view}_{f:03}.png") as im:
            img.paste(im, (x, 84))
        ink = (GOLD, TEAL)[i]
        d.rounded_rectangle((x + 21, 103, x + 282, 149), radius=6, fill=NAVY)
        d.rounded_rectangle((x + 21, 103, x + 67, 149), radius=6, fill=ink)
        caption(d, x + 44, 126, mode, 27, NAVY, "Bold", "mm")
        caption(d, x + 80, 126, ("Recupero   ·   #238", "Rincorsa")[i], 20)
        count = int(poses[mode + "count"][f])
        d.rounded_rectangle((x + 584, 103, x + 778, 149), radius=6, fill=NAVY)
        caption(d, x + 681, 126, f"{count} zampe a terra", 20, ink, "Bold", "mm")
        peak = poses[mode + "peak"][f]
        d.rounded_rectangle((x + 21, 687, x + 364, 732), radius=6, fill=NAVY)
        txt = f"Deriva massima    {peak:.2f} mm".replace(".", ",")
        caption(d, x + 37, 709, txt, 20, ink, "Bold")
        current = poses[mode + "drift"][f]
        d.rounded_rectangle((x + 437, 687, x + 778, 732), radius=6, fill=NAVY)
        caption(
            d,
            x + 454,
            709,
            f"Deriva ora    {current:.2f} mm".replace(".", ","),
            20,
            ink,
            "Bold",
        )
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    phase = [
        (0, "Preavviso"),
        (18, "Schivata di Kael"),
        (33, "Morso a vuoto"),
        (34, "Inseguimento"),
        (81, "Ritorno a portata"),
    ]
    for j, (start, title) in enumerate(phase):
        end = phase[j + 1][0] if j < 4 else 109
        active = start <= f < end
        x = 28 + 312 * j
        d.rectangle((x, 766, x + 296, 770), fill="#354852")
        if f >= start:
            d.rectangle(
                (x, 766, x + 296 * min(1, (f - start + 1) / (end - start)), 770),
                fill=TEAL if active else "#428579",
            )
        caption(d, x, 794, title, 22, TEAL if active else MUTED, "Bold")
    event = next(
        msg
        for at, msg in reversed(
            [
                (0, "Lo Strisciante carica a 1,40 m"),
                (9, "Le zampe avanzano a terne"),
                (18, "Q   /   Kael parte verso destra"),
                (25, "La terna esterna segue la rotazione"),
                (33, "Il morso va a vuoto a 2,49 m"),
                (34, "Riparte il moto a 180 cm/s"),
                (37, "In B si alza la prima terna"),
                (44, "Cambio di carico sul primo passo"),
                (54, "L’altra terna ritrova il terreno"),
                (62, "Il torace avanza sopra gli appoggi"),
                (70, "Inizia la frenata del corpo"),
                (78, "Tre appoggi per fermare la corsa"),
                (81, "A 1,40 m si ferma la traslazione"),
                (86, "Sei zampe a terra"),
                (96, "A e B tornano alla stessa posa"),
                (108, "Termina il recupero del morso"),
            ]
        )
        if f >= at
    )
    caption(d, 28, 849, event, 26, WHITE, "Bold")
    caption(
        d,
        28,
        895,
        "Gli anelli restano sul terreno. Il rosso indica lo scorrimento.",
        18,
        MUTED,
    )
    caption(
        d,
        28,
        928,
        "Fuori motore   /   Traiettoria libera, stessa mira in A e B",
        18,
        MUTED,
    )
    draw_support(d, poses, f)
    distance = np.linalg.norm(poses["track"][f, :2] - poses["actor"][f, :2])
    travel = np.linalg.norm(np.diff(poses["actor"][: f + 1, :2], axis=0), axis=1).sum()
    h = poses["Bbody"][f, 2]
    for j, (name, value) in enumerate(
        [
            ("Distanza tra i centri", f"{distance:.2f} m"),
            ("Inseguimento", f"{travel * 100:.1f} cm"),
            ("Quota del torace", f"{h * 100:.1f} cm"),
        ]
    ):
        caption(d, 1170, 848 + j * 39, name, 20, MUTED)
        caption(d, 1572, 848 + j * 39, value.replace(".", ","), 21, WHITE, "Bold", "rm")
    return img


def compose(poses):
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
                for f in range(109):
                    frame = panel(poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 885), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 24, 37, "STRISCIANTE    /    Dopo il morso a vuoto", 28, WHITE, "Bold")
    caption(
        d,
        1576,
        37,
        "A    Recupero #238     /     B    Rincorsa     ·     Fuori motore",
        20,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, title) in enumerate(
        [
            (33, "Morso a vuoto"),
            (46, "Trasferimento"),
            (60, "Inseguimento"),
            (81, "A portata"),
        ]
    ):
        x = 12 + 396 * j
        caption(d, x + 10, 89, f"F{f}     {title}", 23, WHITE, "Bold")
        for i, mode in enumerate("AB"):
            y = 118 + i * 342
            src = mode if differs(f) else "A"
            with Image.open(WORK / f"{src}1_{f:03}.png") as im:
                crop = im.crop((0, 23, 800, 641)).resize(
                    (388, 300), Image.Resampling.LANCZOS
                )
                sheet.paste(crop, (x, y))
            label = f"{mode}    Picco    {poses[mode + 'peak'][f]:.2f} mm".replace(
                ".", ","
            )
            caption(d, x + 9, y + 318, label, 20, TEAL if i else GOLD, "Bold")
    caption(
        d,
        24,
        844,
        "Anelli fissi sulle impronte. La linea rossa mostra lo scorrimento. Il picco misura la deriva massima dall’inizio della prova.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=95)


if __name__ == "__main__":
    poses = dict(np.load(WORK / "poses.npz"))
    if "--compose" not in sys.argv:
        frames(poses, range(109))
    compose(poses)
