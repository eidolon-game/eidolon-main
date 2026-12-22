"""Use the same off-engine stage as Kael. The work directory holds stage.py from #208."""

import hashlib
import io
import json
import struct
import subprocess
import sys
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(WORK))
from stage import FLOOR as FLOOR_BASE
from stage import (
    FRAG,
    GOLD,
    LIGHT,
    MUTED,
    NAVY,
    SIZE,
    TEAL,
    WHITE,
    H,
    W,
    caption,
    look,
    mat,
)
from stage import VERT as VERT_BASE

VERT = VERT_BASE.replace("m[17]", "m[39]")
FLOOR = FLOOR_BASE


def camera(close, d):
    separation = 2.84 - d
    if close:
        eye, focus, tan = (
            [
                -3.14 - (1.44 - d) * 1.23,
                -0.58 - (1.44 - d) * 0.45,
                1.13 + (1.44 - d) * 0.25,
            ],
            [0, -0.57 - (1.44 - d) * 0.45, 0.83],
            0.343,
        )
    else:
        eye, focus, tan = (
            [0.45, -3.50 - separation, 1.56],
            [0.45, -separation, 0.84],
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


def read_mesh(source, poses, kael, ctx, shader, shadow, white):
    glb = source.read_bytes()
    assert hashlib.sha256(glb).hexdigest() == (
        "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
        if kael
        else "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
    )
    n = struct.unpack_from("<I", glb, 12)[0]
    doc = json.loads(glb[20 : 20 + n])
    buf = memoryview(glb)[28 + n :]

    def view(k):
        v = doc["bufferViews"][k]
        i = v.get("byteOffset", 0)
        return buf[i : i + v["byteLength"]]

    def data(k):
        a = doc["accessors"][k]
        return np.frombuffer(
            view(a["bufferView"]),
            {5126: "f", 5121: "B", 5123: "H", 5125: "I"}[a["componentType"]],
        ).reshape(a["count"], -1)

    order = [
        list(poses["Knames" if kael else "names"]).index(doc["nodes"][i]["name"])
        for i in doc["skins"][0]["joints"]
    ]
    meshes = []
    for mesh in doc["meshes"]:
        for pr in mesh["primitives"]:
            attrs = pr["attributes"]
            verts = np.column_stack(
                [
                    data(attrs[k])
                    for k in (
                        "POSITION",
                        "NORMAL",
                        "TEXCOORD_0",
                        "JOINTS_0",
                        "WEIGHTS_0",
                    )
                ]
            ).astype("f")
            if kael:
                verts[:, 8:12] += 22
            v = ctx.buffer(verts)
            ix = ctx.buffer(data(pr["indices"]).astype("i"))
            normal = ctx.vertex_array(
                shader, [(v, "3f 3f 2f 4f 4f", "pos", "n", "uv", "j", "w")], ix
            )
            cast = ctx.vertex_array(shadow, [(v, "3f 20x 4f 4f", "pos", "j", "w")], ix)
            pbr = doc["materials"][pr["material"]]["pbrMetallicRoughness"]
            color = pbr.get("baseColorFactor", [1, 1, 1])[:3]
            tex = white
            if "baseColorTexture" in pbr:
                image = doc["textures"][pbr["baseColorTexture"]["index"]]["source"]
                pixels = Image.open(
                    io.BytesIO(view(doc["images"][image]["bufferView"]))
                ).convert("RGB")
                tex = ctx.texture(pixels.size, 3, pixels.tobytes())
                tex.build_mipmaps()
            meshes.append(
                (
                    normal,
                    cast,
                    color,
                    tex,
                    0.32 if pr["material"] in ((13,) if kael else (5, 7)) else 0.056,
                )
            )
    return meshes, order


def setup(source, poses):
    ctx = gl.create_standalone_context(backend="egl")
    ctx.enable(gl.DEPTH_TEST)
    shader = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
    shadow = ctx.program(
        vertex_shader=VERT, fragment_shader="#version 330\nvoid main(){}"
    )
    floor = ctx.program(
        vertex_shader="""#version 330
        void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(p*2.-1.,.99999,1);}
    """,
        fragment_shader=FLOOR,
    )
    plane = ctx.vertex_array(floor, [])
    floor["size"].value = SIZE
    sun = np.diag([0.43, 0.43, -0.25, 1.0]) @ look(
        LIGHT * 2.2 + [0, 0, 0.7], np.array([0, 0, 0.7])
    )
    sun[2, 3] -= 0.76
    depth = ctx.depth_texture((1024, 1024))
    depth.repeat_x = depth.repeat_y = False
    shbuf = ctx.framebuffer(depth_attachment=depth)
    target = ctx.simple_framebuffer(SIZE)
    shadow["vp"].write(mat(sun))
    for p in (shader, floor):
        p["sun"].write(mat(sun))
        p["depthmap"].value = 1
    white = ctx.texture((1, 1), 3, b"\xff" * 3)
    meshes, order = read_mesh(source, poses, False, ctx, shader, shadow, white)
    body, korder = read_mesh(
        WORK.parent / "Kael.glb", poses, True, ctx, shader, shadow, white
    )
    meshes += body
    conversion = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])

    def render(mode, f):
        d = poses["track"][f]
        feet = poses[mode + "feet"]
        actor = np.diag([-1.0, -1.0, 1.0, 1.0])
        actor[1, 3] = d - 2.84
        skin = mat(
            np.concatenate([poses["crawler"][f, order], actor @ poses[mode][f, korder]])
            @ conversion
        )
        for prog in (shader, shadow):
            prog["m"].write(skin)
            prog["z"].value = 0.0
        shbuf.use()
        shbuf.clear(depth=1.0)
        for _, cast, *_ in meshes:
            cast.render()
        depth.use(1)
        floor["distanceM"].value = d
        marks, points = [], []
        for j in range(2):
            x, y, z = feet[f, j]
            points.append((-x, d - 2.84 - y, max(0, z)))
            mx, my, active = poses[mode + "markers"][f, j]
            marks.append((-mx, d - 2.84 - my, active))
        floor["feet"].value = points
        floor["marks"].value = marks
        result = []
        for close in (False, True):
            eye, vp = camera(close, d)
            target.use()
            target.clear(depth=1.0)
            shader["vp"].write(mat(vp))
            floor["inv"].write(mat(np.linalg.inv(vp)))
            floor["eye"].value = shader["eye"].value = tuple(eye)
            plane.render(vertices=3)
            for normal, _, color, tex, shine in meshes:
                shader["color"].value = color
                shader["shine"].value = shine
                tex.use(0)
                normal.render()
            result.append(
                Image.frombytes("RGB", SIZE, target.read(components=3))
                .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                .resize((W, H), Image.Resampling.LANCZOS)
            )
        return result

    return render


def differs(f):
    return 97 < f < 165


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
    for k, mode in enumerate("AB"):
        x = k * W
        src = mode if differs(f) else "A"
        with Image.open(WORK / f"{src}{view}_{f:03}.png") as im:
            img.paste(im, (x, 84))
        ink = (GOLD, TEAL)[k]
        d.rounded_rectangle((x + 25, 106, x + 70, 151), radius=6, fill=ink)
        caption(d, x + 47, 128, mode, 28, NAVY, "Bold", "mm")
        caption(d, x + 84, 128, ("Respiro   ·   #234", "Ritiro del piede")[k], 23)
        h = poses[mode + "z"][f]
        caption(d, x + 25, 178, f"Bacino   {100 * h:.1f} cm".replace(".", ","), 21)
        if 92 <= f <= 102:
            gap = poses[mode + "gap"][f - 92]
            label = f"Dente  /  stivale    {gap:.3f} mm".replace(".", ",")
        elif f < 92:
            label = f"Fra i centri   {100 * (2.84 - poses['track'][f]):.1f} cm".replace(
                ".", ","
            )
        else:
            z = poses[mode + "feet"][f, 0, 2]
            label = (
                "Sinistro in appoggio"
                if poses[mode + "markers"][f, 0, 2]
                else f"Suola sinistra   +{100 * z:.1f} cm".replace(".", ",")
            )
        y = 212 if view else 684
        d.rounded_rectangle((x + 22, y, x + 358, y + 46), radius=7, fill=NAVY)
        caption(d, x + 38, y + 22, label, 21, ink)
        cx = poses[mode + "cx"][f]
        side = "destra" if cx < 0 else "sinistra"
        label = (
            "Peso stimato   ·   in centro"
            if abs(cx) < 0.002
            else f"Peso stimato   ·   {100 * abs(cx):.1f} cm a {side}".replace(".", ",")
        )
        u, y = (22, 270) if view else (373, 684)
        d.rounded_rectangle((x + u, y, x + u + 407, y + 46), radius=7, fill=NAVY)
        caption(d, x + u + 16, y + 22, label, 20, WHITE)
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PRIMA DISCESA     •     KAEL   /   MORSO", 20, MUTED)
    caption(
        d,
        848,
        41,
        ("Distanza di gioco", "Vista ravvicinata")[view],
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
        (0, "Avvicinamento"),
        (64, "Preavviso"),
        (97, "Morso e ritiro"),
        (119, "Appoggio arretrato"),
        (134, "Recupero"),
    ]
    for j, (start, title) in enumerate(phase):
        end = phase[j + 1][0] if j < 4 else 173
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
                (0, "Kael respira nella stessa posa"),
                (16, "Due cicli dello Strisciante a 1,80 m/s"),
                (48, "Lo Strisciante frena"),
                (64, "Il torace si abbassa e ruota"),
                (85, "Mancano 200 ms al morso"),
                (97, "Il dente sfiora lo stivale sinistro"),
                (98, "B piega le gambe e carica il destro"),
                (105, "Il sinistro lascia terra"),
                (112, "Il bacino scende di 12,7 cm"),
                (119, "Il tallone atterra 21 cm più indietro"),
                (124, "Il sinistro accoglie il peso"),
                (134, "Il destro sostiene il passo di rientro"),
                (149, "Il sinistro ritrova la prima impronta"),
                (154, "Le ginocchia assorbono il rientro"),
                (165, "B ritrova la fase del respiro di A"),
            ]
        )
        if f >= at
    )
    caption(d, 28, 849, event, 26, WHITE, "Bold")
    caption(
        d, 28, 895, "B   /   Ipotesi di danno non letale a F97, senza parata", 19, MUTED
    )
    caption(
        d, 28, 928, "Fuori motore   /   Nessun blocco dei comandi simulato", 18, MUTED
    )
    caption(d, 631, 846, "Altezza del bacino   /   F97–165", 19, MUTED)
    for m, color in zip("AB", (GOLD, TEAL)):

        def point(i, m=m):
            return 632 + 7 * (i - 97), 936 - 420 * (poses[m + "z"][i] - 0.78)

        d.line([point(i) for i in range(97, 166)], fill=color, width=3)
        if 97 <= f <= 165:
            x, y = point(f)
            d.line((x, 868, x, 940), fill=WHITE, width=1)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=color)
    caption(d, 1160, 846, "Appoggi di B   /   soglia 2 mm", 19, MUTED)
    for j, (name, color) in enumerate([("Sinistro", TEAL), ("Destro", GOLD)]):
        x = 1160 + 208 * j
        active = poses["Bmarkers"][f, j, 2]
        d.ellipse(
            (x, 884, x + 23, 907), outline=color if active else "#4e616a", width=4
        )
        caption(d, x + 36, 895, name, 21, WHITE if active else MUTED)
        caption(
            d,
            x + 36,
            927,
            "a terra" if active else "in aria",
            18,
            color if active else MUTED,
        )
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
                for f in range(173):
                    frame = panel(poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 890), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 24, 37, "KAEL    /    Dopo il morso", 29, WHITE, "Bold")
    caption(
        d,
        1576,
        37,
        "A    Respiro     /     B    Ritiro del piede     ·     Fuori motore",
        21,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, title) in enumerate(
        [(97, "Contatto"), (112, "Ritiro"), (124, "Appoggio"), (149, "Rientro")]
    ):
        x = 12 + 396 * j
        caption(d, x + 10, 89, f"F{f}     {title}", 23, WHITE, "Bold")
        for i, mode in enumerate("AB"):
            y = 118 + i * 346
            src = mode if differs(f) else "A"
            with Image.open(WORK / f"{src}1_{f:03}.png") as im:
                crop = im.crop((294, 270, 779, 638)).resize(
                    (388, 294), Image.Resampling.LANCZOS
                )
                sheet.paste(crop, (x, y))
            label = f"{mode}    Bacino    {100 * poses[mode + 'z'][f]:.1f} cm".replace(
                ".", ","
            )
            caption(d, x + 9, y + 318, label, 21, TEAL if i else GOLD, "Bold")
    caption(
        d,
        24,
        849,
        "Le impronte indicano gli appoggi. In B il destro resta a terra mentre il sinistro si ritira e torna al punto di partenza.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=95)


if __name__ == "__main__":
    poses = dict(np.load(WORK / "poses.npz"))
    if "--compose" not in sys.argv:
        frames(poses, range(173))
    compose(poses)
