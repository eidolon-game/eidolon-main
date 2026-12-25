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

VERT = (
    VERT_BASE.replace("m[17]", "m[12]")
    .replace("in vec3 pos,n;", "in vec3 pos,n,tint; out vec3 vc;")
    .replace("P=(b", "vc=tint;P=(b")
)
FRAG = FRAG.replace("in vec3 P,N;", "in vec3 P,N,vc;").replace("*color;", "*color*vc;")
FLOOR = (
    FLOOR_BASE.replace("[2]", "[8]")
    .replace("i<2", "i<8")
    .replace("i==0", "true")
    .replace(".119,.188", ".068,.068")
    .replace("9.,5.", "12.,12.")
    .replace(".028,.12", ".04,.185")
    .replace("uniform mat4 inv;", "uniform mat4 inv; uniform float attack;")
    .replace(
        "col*=.63",
        """
        float lane=1.-smoothstep(.299,.305,abs(p.x));
        lane*=step(-4.8,p.y)*step(p.y,-.32);
        float mark=1.-smoothstep(.006,.015,abs(p.y+1.556));
        col=mix(col,vec3(.8,.65,.34),lane*(.10+mark*.55));
        col=mix(col,vec3(1.,.51,.23),attack*lane*.24);
        col*=.63""",
    )
)


def camera(close):
    if close:
        eye, focus, tan = [-3.88, -1.35, 1.51], [0, -0.55, 1.18], 0.392
    else:
        eye, focus, tan = (
            [-0.72, -2.881, 1.56],
            [0, -0.23, 1.16],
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
        == "cc47fef8d02684e68af86ec51f9a49b3202abcfaaf5311b4df63adfa745d2122"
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
    sun = np.diag([0.37, 0.37, -0.25, 1.0]) @ look(
        LIGHT * 2.2 + [0, 0, 1.1], np.array([0, 0, 1.1])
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
            p = data(attrs["POSITION"])
            count = len(p)
            indices = data(attrs["JOINTS_0"])
            weights = data(attrs["WEIGHTS_0"])
            color = np.ones_like(p)
            if "COLOR_0" in attrs:
                values = data(attrs["COLOR_0"])[:, :3]
                color = values.astype(float)
                if values.dtype.kind == "u":
                    color /= np.iinfo(values.dtype).max
            uv = (
                data(attrs["TEXCOORD_0"])
                if "TEXCOORD_0" in attrs
                else np.zeros((count, 2))
            )
            verts = np.column_stack(
                [p, data(attrs["NORMAL"]), uv, indices, weights, color]
            ).astype("f")
            v = ctx.buffer(verts)
            ix = ctx.buffer(data(pr["indices"]).astype("i"))
            normal = ctx.vertex_array(
                shader,
                [(v, "3f 3f 2f 4f 4f 3f", "pos", "n", "uv", "j", "w", "tint")],
                ix,
            )
            cast = ctx.vertex_array(
                shadow, [(v, "3f 20x 4f 4f 12x", "pos", "j", "w")], ix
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
                    0.32 if pr["material"] in (0, 2, 4) else 0.056,
                )
            )
    conversion = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])

    def render(mode, f):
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
        floor["distanceM"].value = 0.0
        floor["attack"].value = float(51 <= f % 133.8 < 61.8)
        floor["feet"].value = [tuple(row) for row in feet[f]]
        floor["marks"].value = [(x, y, 1.0) for x, y, z in feet[0]]
        result = []
        for close in (False, True):
            eye, vp = camera(close)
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
    render = setup(WORK / "Leech.glb", poses)
    for f in times:
        for mode in "AB":
            for k, im in enumerate(render(mode, f)):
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
        caption(d, x + 84, 128, ("Tempo uniforme", "Stoccata diretta")[k], 23)
        h = -poses[mode + "tip"][f, 1]
        caption(
            d,
            x + W - 25,
            127,
            f"Punta   {100 * h:.1f} cm".replace(".", ","),
            21,
            WHITE,
            "Semibold",
            "rm",
        )
        label = "Ciclo 1 / 2" if f < 133.8 else "Ciclo 2 / 2"
        d.rounded_rectangle((x + 22, 684, x + 181, 730), radius=7, fill=NAVY)
        caption(d, x + 38, 706, label, 21, ink)
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PIANO 7     •     SANGUISUGA", 20, MUTED)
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
    phase = [(0, "Apertura"), (25, "Carico"), (51, "Stoccata"), (61.8, "Recupero")]
    t = f % 133.8
    for k, (begin, label) in enumerate(phase):
        active = begin <= t and (k == 3 or t < phase[k + 1][0])
        x = 28 + 390 * k
        d.rectangle((x, 766, x + 373, 770), fill="#354852")
        if begin <= t:
            duration = (phase[k + 1][0] if k < 3 else 133.8) - begin
            d.rectangle(
                (x, 766, x + 373 * min(1, (t - begin + 1) / duration), 770),
                fill=TEAL if active else "#428579",
            )
        caption(d, x, 794, label, 23, TEAL if active else MUTED, "Bold")
    events = [
        (0, "Apertura sfalsata degli uncini"),
        (25, "La colonna si ritrae"),
        (36, "La flessione sale verso la punta"),
        (45, "La punta accelera in avanti"),
        (51, "Massima estensione di B"),
        (53, "La punta resta protesa"),
        (61.8, "Rientro del filamento"),
        (75, "Oscillazione di ritorno"),
        (100, "Rilascio della tensione"),
    ]
    event = next(msg for at, msg in reversed(events) if t >= at)
    caption(d, 28, 849, event, 27, WHITE, "Bold")
    caption(d, 28, 896, "Segnale a 850 ms   /   Colpo di 180 ms", 19, MUTED)
    caption(d, 28, 928, "Simulazione fuori motore   /   60 fps", 18, MUTED)
    caption(d, 654, 846, "Punta lungo la corsia", 19, MUTED)
    for mode, ink in zip("AB", [GOLD, TEAL]):
        y = poses[mode + "tip"][:, 1]

        def point(i, ys=y):
            return 656 + i * 1.72, 926 + ys[i] * 37

        d.line([point(i) for i in range(len(y))], fill="#465862", width=2)
        if f:
            d.line([point(i) for i in range(f + 1)], fill=ink, width=3)
        x, z = point(f)
        d.ellipse((x - 5, z - 5, x + 5, z + 5), fill=ink)
    caption(d, 1192, 846, "Portata lungo l’asse", 19, MUTED)
    caption(d, 1192, 886, "Modello B    155,6 cm", 22, TEAL, "Semibold")
    caption(d, 1192, 924, "Regola          480 cm", 22, WHITE, "Semibold")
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
                for f in range(268):
                    frame = panel(poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 828), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 25, 42, "SANGUISUGA DELLA MALTA     /     A  e  B", 27, WHITE, "Bold")
    caption(
        d,
        1570,
        42,
        "Due cicli    •    Studio fuori motore",
        24,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, text) in enumerate([(35, "Carico"), (51, "Stoccata"), (67, "Rientro")]):
        for i, mode in enumerate("AB"):
            x, y = j * 534, 82 + i * 351
            im = Image.open(WORK / f"{mode}1_{f:03}.png").convert("RGB")
            sheet.paste(
                im.resize((392, 325), Image.Resampling.LANCZOS),
                (x + 67, y),
            )
            caption(
                d,
                x + 78,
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
        "Il filamento di B raggiunge 155,6 cm a F51. La linea a terra indica questa distanza. Il danno richiede verifica in partita.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=95)


if __name__ == "__main__":
    poses = dict(np.load(WORK / "poses.npz"))
    if "--compose" not in sys.argv:
        frames(poses, range(268))
    compose(poses)
