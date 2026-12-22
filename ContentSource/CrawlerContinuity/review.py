"""Use the same off-engine stage as Kael. The work directory holds stage.py from #208."""

import hashlib
import io
import json
import math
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

VERT = VERT_BASE.replace("m[17]", "m[22]")
FLOOR = (
    FLOOR_BASE.replace("[2]", "[6]")
    .replace("i<2", "i<6")
    .replace("i==0", "i%2==1")
    .replace(".119,.188", ".047,.095")
    .replace("9.,5.", "18.,11.")
    .replace(".028,.12", ".038,.17")
)
TAGS = [f"_{s}_{i}" for s in (-1, 1) for i in range(3)]


def camera(close, d):
    if close:
        eye, focus, tan = [-2.27, -1.28, 1.04], [0, -0.205, 0.348], 0.317
    else:
        eye, focus, tan = (
            [-0.45, -4.9 - (1.44 - d), 1.56],
            [-0.45, -(1.44 - d), 0.33],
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


def setup(source, poses):
    glb = source.read_bytes()
    assert (
        hashlib.sha256(glb).hexdigest()
        == "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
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
        list(poses["names"]).index(doc["nodes"][i]["name"])
        for i in doc["skins"][0]["joints"]
    ]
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
    meshes = []
    white = ctx.texture((1, 1), 3, b"\xff" * 3)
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
                (normal, cast, color, tex, 0.32 if pr["material"] in (5, 7) else 0.056)
            )
    conversion = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    samples = json.loads((HERE / "proof/checks.json").read_text())

    def render(mode, f):
        d = poses["track"][f]
        feet = poses[mode + "feet"]
        skin = mat(poses[mode][f, order] @ conversion)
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
        for j, tag in enumerate(TAGS):
            x, y, z = feet[f, j]
            points.append((x, y + d, max(0, z)))
            spans = samples[mode]["support_frames_and_xy_drift_mm"][tag]
            first = next((math.ceil(a) for a, b, _ in spans if a <= f <= b), None)
            if first is None:
                marks.append((0, 0, 0))
            else:
                x, y, _ = feet[first, j]
                marks.append((x, y + d, 1))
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


def frames(poses, times):
    render = setup(HERE.parent / "FirstDescentRig/SK_CrawlerStrike.glb", poses)
    for f in times:
        for mode in "AB" if f > 64 else "A":
            for k, im in enumerate(render(mode, f)):
                im.save(WORK / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 20 == 0:
            print(f, flush=True)


def overlay(image, d):
    """Meridian at x=-70 mm, passing through the measured jaw contact."""
    vp = camera(True, d)[1]

    def xy(y, z):
        x1, y1, _, w = vp @ [-0.070, -1.4 - (1.44 - d) + y, z, 1]
        return (int((x1 / w + 1) * W / 2), int((1 - y1 / w) * H / 2))

    draw = ImageDraw.Draw(image, "RGBA")
    radius = math.sqrt(0.42**2 - 0.070**2)
    arc = [
        xy(radius * math.cos(t), 0.42 + radius * math.sin(t))
        for t in np.linspace(-math.pi / 2, 0, 70)
    ]
    arc.append(xy(radius, 1.15))
    draw.line(arc, fill=(245, 244, 218, 180), width=2)
    for pt in arc[::10]:
        x, y = pt
        draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 238, 211, 235))


def panel(poses, view, f, slow):
    img = Image.new("RGB", (2 * W, 960), NAVY)
    d = ImageDraw.Draw(img)
    for k, mode in enumerate("AB"):
        x = k * W
        label = "A" if f <= 64 else mode
        im = Image.open(WORK / f"{label}{view}_{f:03}.png").convert("RGB")
        if view:
            overlay(im, poses["track"][f])
        img.paste(im, (x, 84))
        ink = (GOLD, TEAL)[k]
        d.rounded_rectangle((x + 25, 106, x + 70, 151), radius=6, fill=ink)
        caption(d, x + 47, 128, mode, 28, NAVY, "Bold", "mm")
        caption(d, x + 84, 128, ("Morso originale", "Affondo con appoggi")[k], 23)
        h = poses[mode + "body"][f, 2]
        caption(
            d,
            x + W - 25,
            127,
            f"Torace   {100 * h:.1f} cm".replace(".", ","),
            21,
            WHITE,
            "Semibold",
            "rm",
        )
        gap = poses[mode + "gap"][f] * 100
        label = (
            f"Mandibola a {gap:.1f} cm".replace(".", ",")
            if gap > 0.01
            else "Contatto sulla sagoma"
        )
        d.rounded_rectangle((x + 22, 684, x + 350, 730), radius=7, fill=NAVY)
        caption(d, x + 38, 706, label, 21, ink)
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PRIMA DISCESA     •     STRISCIANTE", 20, MUTED)
    caption(
        d,
        823,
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
    phase = [(0, "Avvicinamento"), (64, "Preavviso"), (97, "Morso"), (104, "Recupero")]
    for k, (begin, label) in enumerate(phase):
        active = begin <= f and (k == 3 or f < phase[k + 1][0])
        x = 28 + 390 * k
        d.rectangle((x, 766, x + 373, 770), fill="#354852")
        if begin <= f:
            duration = (phase[k + 1][0] if k < 3 else 172) - begin
            d.rectangle(
                (x, 766, x + 373 * min(1, (f - begin + 1) / duration), 770),
                fill=TEAL if active else "#428579",
            )
        caption(d, x, 794, label, 23, TEAL if active else MUTED, "Bold")
    event = next(
        msg
        for at, msg in reversed(
            [
                (0, "Partenza S2"),
                (16, "Due cicli a 1,80 m/s"),
                (48, "Frenata S2"),
                (64, "Carico sulle zampe posteriori"),
                (77, "Spinta alternata"),
                (97, "Impatto previsto a +0,55 s"),
                (104, "Rientro in due passi per terna"),
                (134, "Assestamento del torace"),
            ]
        )
        if f >= at
    )
    caption(d, 28, 849, event, 27, WHITE, "Bold")
    caption(d, 28, 896, "Sagoma di prova a 1,40 m tra i centri all’arresto", 19, MUTED)
    caption(d, 28, 928, "Simulazione fuori motore   /   60 fps", 18, MUTED)
    caption(d, 664, 846, "Avanzamento locale del torace B", 19, MUTED)
    z = 0.03 - poses["Bbody"][:, 1]

    def point(i):
        return (665 + i * 2.7, 914 - z[i] * 115)

    d.line([point(i) for i in range(len(z))], fill="#49616b", width=3)
    if f:
        d.line([point(i) for i in range(f + 1)], fill=TEAL, width=3)
    x, y = point(f)
    d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WHITE)
    caption(d, 1192, 846, "Appoggi sul terreno", 19, MUTED)
    for j, (label, ink) in enumerate([("Terna 1", TEAL), ("Terna 2", GOLD)]):
        x = 1194 + j * 188
        d.ellipse((x, 884, x + 23, 907), outline=ink, width=4)
        caption(d, x + 36, 895, label, 22, WHITE)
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
    sheet = Image.new("RGB", (1600, 828), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 25, 42, "STRISCIANTE    /    A  e  B", 27, WHITE, "Bold")
    caption(
        d,
        1570,
        42,
        "Profilo della sagoma a 1,40 m    •    Studio fuori motore",
        24,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, text) in enumerate([(80, "Carico"), (97, "Impatto"), (113, "Rientro")]):
        for i, mode in enumerate("AB"):
            x, y = j * 534, 82 + i * 351
            im = Image.open(WORK / f"{mode}1_{f:03}.png").convert("RGB")
            overlay(im, poses["track"][f])
            sheet.paste(
                im.crop((0, 112, 800, 606)).resize(
                    (526, 325), Image.Resampling.LANCZOS
                ),
                (x, y),
            )
            caption(
                d,
                x + 16,
                y + 25,
                f"{mode}    /    F{f:03d}     {text}",
                21,
                TEAL if i else GOLD,
                "Bold",
            )
    caption(
        d,
        25,
        797,
        "Il bordo della mandibola di B incontra il riferimento a +0,55 s. Lo smalto rimane 2,1 cm più indietro.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=95)


if __name__ == "__main__":
    poses = dict(np.load(WORK / "poses.npz"))
    if "--compose" not in sys.argv:
        frames(poses, range(173))
    compose(poses)
