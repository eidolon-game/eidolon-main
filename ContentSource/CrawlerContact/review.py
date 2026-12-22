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

VERT = VERT_BASE.replace("m[17]", "m[39]")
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
    separation = 2.84 - d
    if close:
        eye, focus, tan = (
            [
                -2.68 - (1.44 - d) * 1.32,
                -0.84 - (1.44 - d) * 0.45,
                0.84 + (1.44 - d) * 0.25,
            ],
            [0, -0.57 - (1.44 - d) * 0.45, 0.38],
            0.382,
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
    samples = json.loads((HERE / "proof/checks.json").read_text())

    def render(mode, f):
        d = poses["track"][f]
        feet = poses[mode + "feet"]
        actor = np.diag([-1.0, -1.0, 1.0, 1.0])
        actor[1, 3] = d - 2.84
        skin = mat(
            np.concatenate([poses[mode][f, order], actor @ poses["K"][f, korder]])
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


def panel(poses, view, f, slow):
    img = Image.new("RGB", (2 * W, 960), NAVY)
    d = ImageDraw.Draw(img)
    for k, mode in enumerate("AB"):
        x = k * W
        label = "A" if f <= 64 else mode
        im = Image.open(WORK / f"{label}{view}_{f:03}.png").convert("RGB")
        img.paste(im, (x, 84))
        ink = (GOLD, TEAL)[k]
        d.rounded_rectangle((x + 25, 106, x + 70, 151), radius=6, fill=ink)
        caption(d, x + 47, 128, mode, 28, NAVY, "Bold", "mm")
        caption(d, x + 84, 128, ("Affondo   ·   #210", "Contatto   ·   R02")[k], 23)
        if view == 0:
            center = int(258 + 268 * poses["track"][f] / 1.44)
            with Image.open(WORK / f"{label}1_{f:03}.png") as side:
                detail = side.crop((center - 198, 260, center + 198, 548)).resize(
                    (286, 208), Image.Resampling.LANCZOS
                )
            d.rounded_rectangle((x + 482, 390, x + 776, 644), radius=7, fill=NAVY)
            caption(d, x + 500, 413, "Dettaglio laterale", 18, WHITE)
            img.paste(detail, (x + 486, 432))
        d.rounded_rectangle((x + 364, 105, x + 574, 151), radius=6, fill=NAVY)
        h = poses[mode + "body"][f, 2]
        caption(
            d,
            x + W - 237,
            127,
            f"Torace   {100 * h:.1f} cm".replace(".", ","),
            21,
            WHITE,
            "Semibold",
            "rm",
        )
        if 92 <= f <= 102:
            gap = poses[mode + "gap"][f - 92]
            label = f"Dente  /  stivale     {gap:.2f} mm".replace(".", ",")
        else:
            label = (
                f"Fra i centri     {100 * (2.84 - poses['track'][f]):.1f} cm".replace(
                    ".", ","
                )
            )
        d.rounded_rectangle((x + 22, 684, x + 350, 730), radius=7, fill=NAVY)
        caption(d, x + 38, 706, label, 21, ink)
        cap = 1000 * poses[mode + "capsule"][f]
        text = f"Mandibola  /  capsula    {cap:+.1f} mm".replace(".", ",")
        d.rounded_rectangle((x + 369, 684, x + 780, 730), radius=7, fill=NAVY)
        caption(d, x + 387, 706, text, 20, GOLD if cap < 0 else WHITE)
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
                (64, "Il torace arretra e si abbassa"),
                (73, "Tre passi per terna"),
                (93, "B entra nella capsula a F92,5"),
                (97, "Il dente sfiora lo stivale a +0,55 s"),
                (104, "B rientra in tre passi per terna"),
                (142, "Assestamento del torace"),
            ]
        )
        if f >= at
    )
    caption(d, 28, 849, event, 27, WHITE, "Bold")
    caption(
        d, 28, 896, "Kael R02 in Idle   /   Centri a 1,40 m dopo la frenata", 19, MUTED
    )
    caption(d, 28, 928, "Simulazione fuori motore   /   60 fps", 18, MUTED)
    caption(d, 664, 846, "Avanzamento locale del torace B", 19, MUTED)
    z = 0.03 - poses["Bbody"][:, 1]

    def point(i):
        return (665 + i * 2.7, 929 - z[i] * 85)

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
        "Kael R02 a 1,40 m    •    Studio fuori motore",
        24,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, text) in enumerate([(73, "Carico"), (97, "Impatto"), (113, "Rientro")]):
        for i, mode in enumerate("AB"):
            x, y = j * 534, 82 + i * 351
            im = Image.open(WORK / f"{mode}1_{f:03}.png").convert("RGB")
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
        "A F97 il vuoto fra lo smalto e lo stivale passa da 265,52 mm in A a 0,02 mm in B. Il segnale di gioco resta da verificare.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=95)


if __name__ == "__main__":
    poses = dict(np.load(WORK / "poses.npz"))
    if "--compose" not in sys.argv:
        frames(poses, range(173))
    compose(poses)
