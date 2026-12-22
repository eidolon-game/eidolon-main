"""Camera-matched comparison of the two actions in ContactStudy.blend."""

import json
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

from review import (
    GOLD,
    HERE,
    MUTED,
    NAVY,
    TEAL,
    WHITE,
    WORK,
    H,
    W,
    camera,
    caption,
    draw_support,
    look,
    setup,
    stage,
)

DATA = WORK / "study"
TIMES = range(109)


def assets():
    p = dict(np.load(DATA / "lag.npz"))
    info = json.loads((HERE / "proof/lag.json").read_text())["interpolation_960_hz"]
    for mode in "AB":
        p[mode + "peak"] = np.array(info[mode]["peak_by_frame_mm"])
        p[mode + "drift"] = np.array(info[mode]["active_by_frame_mm"])
    return p


def close_camera(center):
    focus = np.array([*center, 0.22])
    eye = focus + [-0.36, -0.65, 2.80]
    tan = 0.345
    projection = np.array(
        [
            [H / W / tan, 0, 0, 0],
            [0, 1 / tan, 0, 0],
            [0, 0, -1.002, -0.1001],
            [0, 0, -1, 0],
        ]
    )
    return eye, projection @ look(eye, focus)


def frames(p, times=TIMES):
    render = setup(HERE.parent / "FirstDescentRig/SK_CrawlerStrike.glb", p)
    weights = np.hanning(17)
    centers = np.pad(p["Bbody"][:, :2], ((8, 8), (0, 0)), mode="edge")
    for f in times:
        center = np.average(centers[f : f + 17], axis=0, weights=weights) + [
            0.04,
            -0.035,
        ]

        def shot(close, d, center=center):
            return close_camera(center) if close else camera(False, d)

        stage.camera = shot
        for mode in "AB":
            for view, im in enumerate(render(mode, f)):
                im.save(DATA / f"{mode}{view}_{f:03}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


def detail(img, d, raw, p, mode, f, x, ink):
    # Match the projected world-space imprint, even when the foot moves off it.
    if 17 <= f <= 21:
        foot = 0
    elif 29 <= f <= 43:
        foot = 1
    else:
        return
    weights = np.hanning(17)
    center = np.average(
        np.pad(p["Bbody"][:, :2], ((8, 8), (0, 0)), mode="edge")[f : f + 17],
        axis=0,
        weights=weights,
    ) + [0.04, -0.035]
    _, vp = close_camera(center)
    mark = p[mode + "marks"][f, foot]
    assert mark[2] == 1
    u, v, _, w = vp @ [*mark[:2], 0, 1]
    cx, cy = round((u / w + 1) * W / 2), round((1 - v / w) * H / 2)
    zoom = raw.crop((cx - 45, cy - 45, cx + 45, cy + 45)).resize(
        (180, 180), Image.Resampling.LANCZOS
    )
    dx, dy = x + 595, 163
    img.paste(zoom, (dx, dy))
    d.rectangle((dx - 1, dy - 1, dx + 180, dy + 180), outline=ink, width=2)
    d.rounded_rectangle((dx, dy + 146, dx + 179, dy + 179), radius=3, fill=NAVY)
    caption(
        d,
        dx + 90,
        dy + 162,
        ("Anteriore" if foot == 0 else "Centrale") + "   ·   2×",
        18,
        ink,
        "Bold",
        "mm",
    )


def panel(p, view, f, slow):
    img = Image.new("RGB", (W * 2, 960), NAVY)
    d = ImageDraw.Draw(img)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PRIMA DISCESA     •     STRISCIANTE", 20, MUTED)
    caption(
        d,
        820,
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
        ("1/3×" if slow else "1×")
        + f"       F {f:03d}      {f / 60:4.2f} s".replace(".", ","),
        24,
        TEAL,
        "Bold",
        "rm",
    )
    for i, mode in enumerate("AB"):
        x = i * W
        ink = (GOLD, TEAL)[i]
        with Image.open(DATA / f"{mode}{view}_{f:03}.png") as im:
            img.paste(im, (x, 84))
            if view:
                detail(img, d, im, p, mode, f, x, ink)
        for start, end in [(21, 293), (584, 778)]:
            d.rounded_rectangle((x + start, 103, x + end, 149), radius=6, fill=NAVY)
        d.rounded_rectangle((x + 21, 103, x + 67, 149), radius=6, fill=ink)
        caption(d, x + 44, 126, mode, 27, NAVY, "Bold", "mm")
        caption(d, x + 80, 126, ("Rincorsa di #240", "Presa sul terreno")[i], 20)
        caption(
            d,
            x + 681,
            126,
            f"{int(p[mode + 'count'][f])} zampe a terra",
            20,
            ink,
            "Bold",
            "mm",
        )
        for label, key, start in [
            ("Deriva massima", "peak", 21),
            ("Deriva ora", "drift", 433),
        ]:
            v = p[mode + key][f]
            val = "< 0,01" if 0 < v < 0.01 else f"{v:.2f}".replace(".", ",")
            d.rounded_rectangle(
                (x + start, 687, x + start + 346, 732), radius=6, fill=NAVY
            )
            caption(d, x + start + 16, 709, f"{label}    {val} mm", 20, ink, "Bold")
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    stages = [
        (0, "Preavviso"),
        (18, "Schivata di Kael"),
        (33, "Morso a vuoto"),
        (34, "Inseguimento"),
        (81, "Ritorno a portata"),
    ]
    for i, (a, name) in enumerate(stages):
        x = 28 + 312 * i
        b = stages[i + 1][0] if i < 4 else 109
        d.rectangle((x, 766, x + 296, 770), fill="#354852")
        if f >= a:
            d.rectangle(
                (x, 766, x + 296 * min(1, (f - a + 1) / (b - a)), 770),
                fill=TEAL if f < b else "#428579",
            )
        caption(d, x, 794, name, 22, TEAL if a <= f < b else MUTED, "Bold")
    events = [
        (0, "B fissa la zampa appena tocca terra"),
        (17, "L’anteriore prende il carico"),
        (18, "Kael parte di lato"),
        (19, "La zampa di A esce dall’impronta"),
        (22, "Le zampe si alternano in rotazione"),
        (29, "B flette il ginocchio al distacco"),
        (33, "La mandibola manca il bersaglio"),
        (34, "In B il piede centrale tiene il segno"),
        (44, "L’altra terna riceve il peso"),
        (70, "Il corpo frena sugli appoggi"),
        (81, "L’attore si ferma a 1,40 m"),
        (86, "Sei appoggi sul pavimento"),
    ]
    caption(
        d, 28, 849, next(t for n, t in reversed(events) if f >= n), 26, WHITE, "Bold"
    )
    caption(
        d,
        28,
        895,
        "La mira usa la posizione precedente di Kael in entrambe le prove.",
        18,
        MUTED,
    )
    caption(
        d,
        28,
        928,
        "Fuori motore   /   Deriva delle impronte misurata a 960 Hz",
        18,
        MUTED,
    )
    draw_support(d, p, f)
    for i, (name, value) in enumerate(
        [
            ("Aggiornamento", "60 Hz"),
            ("Ritardo della mira", "16,67 ms"),
            ("Quota del torace", f"{100 * p['Bbody'][f, 2]:.1f} cm".replace(".", ",")),
        ]
    ):
        caption(d, 1160, 848 + i * 39, name, 20, MUTED)
        caption(d, 1572, 848 + i * 39, value, 21, WHITE, "Bold", "rm")
    return img


def compose(p):
    for v, name in enumerate(["game", "close"]):
        path = HERE / "proof" / f"lag_{name}.mp4"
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
            for count in (1, 3):
                for f in TIMES:
                    raw = panel(p, v, f, count == 3).tobytes()
                    for _ in range(count):
                        pipe.stdin.write(raw)
        if pipe.returncode:
            raise RuntimeError(cmd)


if __name__ == "__main__":
    p = assets()
    if "--compose" not in sys.argv:
        frames(p)
    compose(p)
