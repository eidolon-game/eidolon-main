"""Blender renders each distinct state. Standalone Python builds the synchronized views."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render(work):
    import bpy

    bpy.ops.wm.open_mainfile(filepath=str(HERE / "Grate.blend"))
    sc = bpy.context.scene
    bars = bpy.data.objects["SM_Descent_Grate"]
    for camera in ["Near", "Encounter"]:
        sc.camera = bpy.data.objects[camera]
        for f in [-1, 0, *range(26, 113, 2)]:
            sc.frame_set(max(0, f))
            bars.hide_render = f == -1
            sc.render.filepath = str(work / f"{camera}{f}.png")
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and "--" in sys.argv:
    render(Path(sys.argv[-1]).resolve())


def compose(work, preview=False):
    import json
    import math
    import subprocess
    from functools import lru_cache

    import numpy as np
    import oidn
    from PIL import Image, ImageDraw, ImageFont

    d = oidn.NewDevice()
    oidn.CommitDevice(d)

    @lru_cache(maxsize=94)
    def denoise(cam, f):
        with Image.open(work / f"{cam}{f}.png") as file:
            img = np.array(file.convert("RGB"), np.float32) / 255
        h, w, _ = img.shape
        out = np.empty_like(img)
        filt = oidn.NewFilter(d, "RT")
        oidn.SetSharedFilterImage(filt, "color", img, oidn.FORMAT_FLOAT3, w, h)
        oidn.SetSharedFilterImage(filt, "output", out, oidn.FORMAT_FLOAT3, w, h)
        oidn.CommitFilter(filt)
        oidn.ExecuteFilter(filt)
        assert oidn.GetDeviceError(d) == 0
        oidn.ReleaseFilter(filt)
        return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype("uint8"))

    report = json.loads((HERE / "proof/checks.json").read_text())
    motion = report["motion_60hz"]
    sprint = next(
        entry[5] for entry in report["envelope"] if entry[:3] == [0, 650, 350]
    )
    assert sprint == 55
    navy, white, muted, teal, gold, alert = (
        "#0c191f",
        "#eef4f3",
        "#a8bec4",
        "#71ddc7",
        "#f2ba74",
        "#ff927d",
    )

    @lru_cache(maxsize=20)
    def font(n, bold):
        name = "Bold" if bold else "Regular"
        return ImageFont.truetype(
            f"/usr/share/fonts/truetype/open-sans/OpenSans-{name}.ttf", n
        )

    def label(draw, x, y, msg, n, ink=white, bold=False, anchor="lm"):
        draw.text((x, y), msg, font=font(n, bold), fill=ink, anchor=anchor)

    def panel(cam, f, slow):
        img = Image.new("RGB", (1440, 864), navy)
        g = ImageDraw.Draw(img)
        label(g, 23, 38, "EIDOLON", 29, white, True)
        label(g, 181, 38, "/   PRIMA DISCESA    •    GRATA", 19, muted)
        label(
            g,
            720,
            38,
            "Vista ravvicinata" if cam == "Near" else "Distanza dell’incontro",
            23,
            white,
            True,
            "mm",
        )
        label(
            g,
            1412,
            38,
            ("1/3×" if slow else "1×")
            + f"      F {f:03}      {f / 60:4.2f} s".replace(".", ","),
            22,
            teal,
            True,
            "rm",
        )
        a = -1 if f >= 24 else 0
        b = 0 if f <= 24 else min(112, f)
        for k, frame in enumerate([a, b]):
            x = 720 * k
            img.paste(denoise(cam, frame), (x, 76))
            ink = (gold, teal)[k]
            g.rounded_rectangle((x + 18, 94, x + 288, 134), radius=6, fill=navy)
            g.rounded_rectangle((x + 18, 94, x + 57, 134), radius=6, fill=ink)
            label(g, x + 37, 113, "AB"[k], 22, navy, True, "mm")
            label(
                g,
                x + 70,
                113,
                ("Visibilità istantanea", "Apertura a battente")[k],
                19,
                white,
                True,
            )
        g.line((719, 76, 719, 676), fill=navy, width=3)
        ang = motion[f][1]
        event = next(
            msg
            for at, msg in reversed(
                [
                    (0, "Varco chiuso"),
                    (24, "Segnale di apertura"),
                    (28, "Rotazione sul perno"),
                    (84, "Battuta a 90°"),
                    (86, "Ritorno smorzato"),
                    (112, "Battente fermo"),
                ]
            )
            if at <= f
        )
        label(g, 24, 709, event, 25, white, True)
        label(g, 24, 752, f"B    {ang:.1f}°".replace(".", ","), 25, teal, True)
        label(g, 170, 752, "/   Angolo di apertura", 18, muted)
        label(g, 24, 795, "Stessa grata e stessa sala in A e B", 18, muted)
        label(
            g, 24, 830, "Prova Blender    /    30 fps    /    Tempi a 60 Hz", 16, muted
        )
        label(g, 457, 711, "Rotazione di B", 18, muted)

        def curve(i):
            return 458 + 2.32 * i, 828 - motion[i][1] * 0.94

        g.line([curve(i) for i in range(133)], fill="#42565f", width=3)
        if f:
            g.line([curve(i) for i in range(f + 1)], fill=teal, width=3)
        px, py = curve(f)
        g.ellipse((px - 5, py - 5, px + 5, py + 5), fill=white)
        label(g, 812, 711, "Passaggio centrale   /   Partenza a 3,50 m", 18, muted)
        # Orthographic plan, same absolute time and disc radius for the two trials.
        for n, speed in enumerate((4, 6.5)):
            x = 868 + 302 * n
            y = 778
            scale = 37
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

            def point(u, v, x=x, y=y, scale=scale):
                return x + scale * u, y - scale * v

            def leaf(u, v, point=point, ca=ca, sa=sa):
                return point(
                    -0.72 + (u + 0.72) * ca - (v - 0.015) * sa,
                    0.015 + (u + 0.72) * sa + (v - 0.015) * ca,
                )

            for sign in (-1, 1):
                g.line(
                    [point(0.75 * sign, 0), point(1.30 * sign, 0)],
                    fill="#81969c",
                    width=8,
                )
            g.polygon(
                [
                    leaf(u, v)
                    for u, v in [
                        (-0.745, -0.14),
                        (0.745, -0.14),
                        (0.745, 0.039),
                        (-0.745, 0.039),
                    ]
                ],
                fill=teal,
            )
            cx, cy = point(-0.72, 0.015)
            g.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=white)
            pos = -3.5 + max(0, f - 24) / 60 * speed
            hit = n == 1 and f >= sprint
            col = alert if hit else (gold if n else teal)
            if -1.35 < pos < 0.80:
                cx, cy = point(0, pos)
                r = scale * 0.42
                g.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=3)
            label(
                g,
                x + 62,
                758,
                ("Corsa · 400", "Sprint · 650")[n] + " cm/s",
                17,
                white,
                True,
            )
            status = (
                "Incrocio a F55"
                if hit
                else (
                    "Varco libero"
                    if f >= 78
                    else "In avvicinamento"
                    if f >= 24
                    else "In attesa"
                )
            )
            label(g, x + 62, 793, status, 18, col, True)
        label(
            g,
            1413,
            835,
            "Sagoma di Kael sul piano    /    Nessuna modifica alle collisioni",
            15,
            muted,
            False,
            "rm",
        )
        return img

    if preview:
        panel("Near", 36, True).save(work / "panel.png")
    else:
        for cam, file in (
            []
            if "--sheet-only" in sys.argv
            else [("Near", "close"), ("Encounter", "game")]
        ):
            args = [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "1440x864",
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
                str(HERE / "proof" / (file + ".mp4")),
            ]
            with subprocess.Popen(args, stdin=subprocess.PIPE) as pipe:
                for repeat in (1, 3):
                    for f in range(0, 133, 2):
                        rgb = panel(cam, f, repeat == 3).tobytes()
                        for _ in range(repeat):
                            pipe.stdin.write(rgb)
            if pipe.returncode:
                raise RuntimeError(args)
        img = Image.new("RGB", (1440, 550), navy)
        g = ImageDraw.Draw(img)
        label(
            g,
            24,
            38,
            "PRIMA DISCESA     /     Grata del primo incontro",
            26,
            white,
            True,
        )
        label(g, 1414, 38, "Apertura proposta    •    Blender", 21, muted, False, "rm")
        for k, (f, title) in enumerate(
            [(24, "Segnale"), (56, "Rotazione"), (84, "Battuta")]
        ):
            img.paste(
                denoise("Near", 0 if f == 24 else f).resize(
                    (476, 397), Image.Resampling.LANCZOS
                ),
                (k * 480 + 2, 74),
            )
            label(g, k * 480 + 25, 508, f"F{f:03}     {title}", 21, white, True)
            label(
                g,
                k * 480 + 450,
                508,
                f"{motion[f][1]:.1f}°".replace(".", ","),
                22,
                teal,
                True,
                "rm",
            )
        img.save(HERE / "proof/contact.jpg", quality=95)
    oidn.ReleaseDevice(d)


if __name__ == "__main__" and "--" not in sys.argv:
    compose(Path(sys.argv[1]).resolve(), "--preview" in sys.argv)
