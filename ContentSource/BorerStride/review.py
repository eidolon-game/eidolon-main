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

LIGHT = LIGHT * np.array([-1, 1, 1])
FRAG = (
    FRAG.replace("vec3(-.62,-.52,1.)", "vec3(.62,-.52,1.)")
    .replace("vec3(.9,.35,.57)", "vec3(-.9,.35,.57)")
    .replace("diff*2.35", "diff*1.72")
)
VERT = VERT_BASE
FLOOR = (
    FLOOR_BASE.replace("[2]", "[4]")
    .replace("i<2", "i<4")
    .replace("i==0", "i<2")
    .replace(".119,.188", ".35,.29")
    .replace("9.,5.", "4.,5.")
    .replace(".028,.12", ".022,.081")
    .replace(
        "col*=.63",
        """
        float side=1.-smoothstep(0.,.025,abs(abs(q.x)-2.25));
        float crossbar=1.-smoothstep(.015,.04,abs(q.y+7.7));
        col=mix(col,vec3(.92,.69,.34),.68*max(side,crossbar*step(abs(q.x),2.25)));
        col*=.63""",
    )
)
TAGS = ["ForeLeft", "ForeRight", "HindLeft", "HindRight"]


def camera(close, d):
    if close:
        eye, focus, tan = [8.22, -1.32, 1.89], [0, -0.43, 1.48], 0.36
    else:
        eye, focus, tan = [5.72, -11.25 + d, 1.56], [0, -0.46, 1.52], 9 / 16
    proj = np.array(
        [
            [H / W / tan, 0, 0, 0],
            [0, 1 / tan, 0, 0],
            [0, 0, -1.002, -0.1001],
            [0, 0, -1, 0],
        ]
    )
    return np.array(eye), proj @ look(np.array(eye), np.array(focus))


def setup(poses):
    meta = json.loads((HERE.parent / "MineBorer/manifest.json").read_text())
    cursor = 0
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
    sun = np.diag([0.208, 0.208, -0.138, 1.0]) @ look(
        LIGHT * 4.5 + [0, 0, 1.5], np.array([0, 0, 1.5])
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
    for sourcepart in meta["parts"]:
        if sourcepart["name"] == "Head":
            source = WORK / "Head.glb"
            digest = "94bc7141588c3a57affcf744ecd6aac080af8c1dad7fa1e41e8a4eff35cfbc54"
        else:
            source = HERE.parent / "MineBorer" / sourcepart["file"]
            digest = sourcepart["sha256"]
        assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
        glb = source.read_bytes()
        n = struct.unpack_from("<I", glb, 12)[0]
        doc = json.loads(glb[20 : 20 + n])
        buf = memoryview(glb)[28 + n :]

        def view(k, doc=doc, buf=buf):
            v = doc["bufferViews"][k]
            i = v.get("byteOffset", 0)
            return buf[i : i + v["byteLength"]]

        def data(k, doc=doc, view=view):
            a = doc["accessors"][k]
            return np.frombuffer(
                view(a["bufferView"]),
                {5126: "f", 5121: "B", 5123: "H", 5125: "I"}[a["componentType"]],
            ).reshape(a["count"], -1)

        for mesh in doc["meshes"]:
            for pr in mesh["primitives"]:
                attrs = pr["attributes"]
                p = data(attrs["POSITION"])
                count = len(p)
                indices = poses["groups"][cursor : cursor + count]
                weights = poses["weights"][cursor : cursor + count]
                cursor += count
                uv = (
                    data(attrs["TEXCOORD_0"])
                    if "TEXCOORD_0" in attrs
                    else np.zeros((count, 2))
                )
                verts = np.column_stack(
                    [p, data(attrs["NORMAL"]), uv, indices, weights]
                ).astype("f")
                v = ctx.buffer(verts)
                ix = ctx.buffer(data(pr["indices"]).astype("i"))
                normal = ctx.vertex_array(
                    shader,
                    [(v, "3f 3f 2f 4f 4f", "pos", "n", "uv", "j", "w")],
                    ix,
                )
                cast = ctx.vertex_array(
                    shadow, [(v, "3f 20x 4f 4f", "pos", "j", "w")], ix
                )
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
                        0.32 if pr["material"] in (4, 5) else 0.056,
                    )
                )
    assert cursor == len(poses["weights"])
    conversion = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])

    def render(mode, f):
        d = poses["track"][f]

        feet = poses[mode + "feet"]
        skin = mat(poses[mode][f] @ conversion)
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
            first = f
            if mode == "A":
                first = 0
            elif z > 0.0005:
                first = None
            else:
                while first > 0 and feet[first - 1, j, 2] <= 0.0005:
                    first -= 1
            if first is None:
                marks.append((0, 0, 0))
            else:
                x, y, _ = feet[first, j]
                marks.append((x, y + d, 1))
        floor["feet"].value = points
        floor["marks"].value = marks
        result = []
        for close in (False, True):
            if not close and "--close-only" in sys.argv:
                result.append(None)
                continue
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
    render = setup(poses)
    for f in times:
        for mode in "AB":
            for k, im in enumerate(render(mode, f)):
                if im is None:
                    continue
                im.save(WORK / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 20 == 0:
            print(f, flush=True)


def panel(poses, view, f, slow):
    img = Image.new("RGB", (2 * W, 960), NAVY)
    d = ImageDraw.Draw(img)
    for k, mode in enumerate("AB"):
        x = k * W
        label = mode
        im = Image.open(WORK / f"{label}{view}_{f:03}.png").convert("RGB")
        img.paste(im, (x, 84))
        ink = (GOLD, TEAL)[k]
        d.rounded_rectangle((x + 25, 106, x + 70, 151), radius=6, fill=ink)
        caption(d, x + 47, 128, mode, 28, NAVY, "Bold", "mm")
        caption(d, x + 84, 128, ("Corpo rigido", "Carica articolata")[k], 23)
        h = poses[mode + "body"][f, 2]
        caption(
            d,
            x + W - 25,
            127,
            f"Tronco   {100 * h:.1f} cm".replace(".", ","),
            21,
            WHITE,
            "Semibold",
            "rm",
        )
        count = int((poses[mode + "feet"][f, :, 2] < 0.0005).sum())
        label = f"{count} / 4 appoggi" if count else "In volo"
        if mode == "A":
            label = "Impronta iniziale"
        d.rounded_rectangle((x + 22, 684, x + 238, 730), radius=7, fill=NAVY)
        caption(d, x + 38, 706, label, 21, ink)
        text = f"Percorso   {poses['track'][f] * 100:.1f} cm".replace(".", ",")
        d.rounded_rectangle((x + W - 302, 684, x + W - 22, 730), radius=7, fill=NAVY)
        caption(d, x + W - 40, 706, text, 21, ink, "Semibold", "rm")
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PIANO 21     •     PERFORATORE", 20, MUTED)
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
    phase = [
        (0, "Approccio"),
        (30, "Preavviso"),
        (84, "Carica"),
        (141, "Arresto"),
        (156, "Recupero"),
        (270, "Pronto"),
    ]
    for k, (begin, label) in enumerate(phase):
        end = phase[k + 1][0] if k < 5 else 281
        active = begin <= f < end
        x = 28 + 260 * k
        d.rectangle((x, 766, x + 242, 770), fill="#354852")
        if begin <= f:
            d.rectangle(
                (x, 766, x + 242 * min(1, (f - begin + 1) / (end - begin)), 770),
                fill=TEAL if active else "#428579",
            )
        caption(d, x, 794, label, 23, TEAL if active else MUTED, "Bold")
    events = [
        (0, "Avanza la prima diagonale"),
        (15, "Trasferimento sul sinistro"),
        (30, "La testa si abbassa"),
        (42, "Quattro prese sul terreno"),
        (63, "Carico sulle posteriori"),
        (84, "Spinta finale e partenza"),
        (89, "Primo appoggio anteriore"),
        (100, "Ripresa delle posteriori"),
        (112, "Seconda falcata"),
        (135, "Le anteriori frenano"),
        (141, "Limite della corsia a F140,66"),
        (145, "Il tronco assorbe l’arresto"),
        (156, "Apertura delle piastre"),
        (164, "Dorso esposto"),
        (262, "Richiusura delle piastre"),
        (270, "Rientro alla base possibile"),
    ]
    event = next(msg for at, msg in reversed(events) if f >= at)
    caption(d, 28, 849, event, 27, WHITE, "Bold")
    caption(d, 28, 896, "0,90 s di preavviso   /   Carica a 733,3 cm/s", 19, MUTED)
    caption(d, 28, 928, "Simulazione fuori motore   /   60 fps", 18, MUTED)
    caption(d, 664, 846, "Quota del tronco B", 19, MUTED)
    z = poses["Bbody"][:, 2]

    def point(i):
        return (665 + i * 1.68, 944 - (z[i] - 1.29) * 246)

    d.line([point(i) for i in range(len(z))], fill="#49616b", width=3)
    if f:
        d.line([point(i) for i in range(f + 1)], fill=TEAL, width=3)
    x, y = point(f)
    d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WHITE)
    caption(d, 1192, 846, "Appoggi sul terreno", 19, MUTED)
    for j, (label, ink) in enumerate([("Anteriori", TEAL), ("Posteriori", GOLD)]):
        x = 1194 + j * 188
        d.ellipse((x, 884, x + 23, 907), outline=ink, width=4)
        caption(d, x + 36, 895, label, 22, WHITE)
    return img


def compose(poses):
    for v, name in enumerate(("game", "close")):
        if v == 0 and "--close-only" in sys.argv:
            continue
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
                for f in range(281):
                    frame = panel(poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 828), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 25, 42, "PERFORATORE     /     A  e  B", 27, WHITE, "Bold")
    caption(
        d,
        1570,
        42,
        "Fine della corsia    •    Studio fuori motore",
        24,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, text) in enumerate([(84, "Spinta"), (104, "Falcata"), (145, "Arresto")]):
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
        "Gli anelli in A restano alla partenza. In B seguono le prese sul pavimento. La carica termina dopo 770 cm totali.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=95)


if __name__ == "__main__":
    poses = dict(np.load(WORK / "poses.npz"))
    if "--compose" not in sys.argv:
        frames(poses, range(281))
    compose(poses)
