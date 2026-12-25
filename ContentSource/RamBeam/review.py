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

LIGHT = LIGHT * np.array([-1, 1, 1])
FRAG = (
    FRAG.replace("vec3(-.62,-.52,1.)", "vec3(.62,-.52,1.)")
    .replace("vec3(.9,.35,.57)", "vec3(-.9,.35,.57)")
    .replace("diff*2.35", "diff*1.72")
)
VERT = VERT_BASE.replace("m[17]", "m[15]")
FLOOR = (
    FLOOR_BASE.replace("[2]", "[4]")
    .replace("i<2", "i<4")
    .replace("i==0", "i<2")
    .replace(".119,.188", ".18,.21")
    .replace("9.,5.", "7.,6.")
    .replace(".028,.12", ".031,.095")
    .replace("uniform mat4 inv;", "uniform mat4 inv,vp;")
    .replace(
        "vec3 p=eye+r*(-eye.z/min(r.z,-.00001));",
        """
    vec3 boundsA=(vec3(-1.2,distanceM-8.35,0.)-eye)/r;
    vec3 boundsB=(vec3( 1.2,distanceM-7.65,1.9)-eye)/r;
    vec3 near=min(boundsA,boundsB),farther=max(boundsA,boundsB);
    float t=max(max(near.x,near.y),near.z);
    bool hit=t>0.&&t<=min(min(farther.x,farther.y),farther.z);
    vec3 p=eye+r*(hit?t:-eye.z/min(r.z,-.00001));
    vec4 projected=vp*vec4(p,1.);
    gl_FragDepth=min(.99999,.5+.5*projected.z/projected.w);
    """,
    )
    .replace(
        "col*=.63",
        """
    if(hit){
        float edge=abs(p.y-distanceM+7.65);
        float corner=1.-smoothstep(.0,.015,min(abs(abs(p.x)-1.2)+edge,abs(p.z-1.9)));
        float rail=1.-smoothstep(.029,.033,abs(abs(p.z-.95)-.736));
        float seams=1.-smoothstep(.0,.01,abs(fract(p.z/.38+.5)-.5));
        col=vec3(.236,.312,.35)+.054*p.z;
        if(t==near.x)col*=.78;
        col=mix(col,vec3(.6,.5,.34),rail);
        col+=corner*.215-seams*.067;
    }else{
        float sh=length(vec2(max(0.,abs(p.x)-1.2),max(0.,abs(q.y+8.)-.35)));
        col*=1.-.4*exp(-sh*6.);
    }
    col*=.63""",
    )
    .replace("i<4;i++){", "i<4;i++){if(hit)continue;")
)
TAGS = ["Fore_L", "Fore_R", "Hind_L", "Hind_R"]


def camera(close, d):
    if close:
        eye, focus, tan = [4.8, -1.23, 1.48], [0, -0.196, 0.774], 0.329
    else:
        eye, focus, tan = (
            [3.8, -5.7 + d, 1.56],
            [0, -0.35, 0.8],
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
        == "01a1ca6f3953324bbb46b734e3536bde89835055e2ad3a608a4d8c104ec88a99"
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
            p = data(attrs["POSITION"])
            count = len(p)
            indices = np.zeros((count, 4))
            indices[:, 0] = poses["groups"][cursor : cursor + count]
            cursor += count
            weights = np.zeros_like(indices)
            weights[:, 0] = 1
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
                (normal, cast, color, tex, 0.32 if pr["material"] in (4, 5) else 0.056)
            )
    conversion = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    samples = json.loads((HERE / "proof/checks.json").read_text())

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
            floor["vp"].write(mat(vp))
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
    render = setup(WORK / "Ram.glb", poses)
    for f in times:
        for mode in "AB" if f > 67 else "A":
            for k, im in enumerate(render(mode, f)):
                im.save(WORK / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 20 == 0:
            print(f, flush=True)


def panel(poses, view, f, slow):
    img = Image.new("RGB", (2 * W, 960), NAVY)
    d = ImageDraw.Draw(img)
    for k, mode in enumerate("AB"):
        x = k * W
        label = "A" if f <= 67 else mode
        im = Image.open(WORK / f"{label}{view}_{f:03}.png").convert("RGB")
        img.paste(im, (x, 84))
        ink = (GOLD, TEAL)[k]
        d.rounded_rectangle((x + 25, 106, x + 70, 151), radius=6, fill=ink)
        caption(d, x + 47, 128, mode, 28, NAVY, "Bold", "mm")
        caption(d, x + 84, 128, ("Posa trattenuta", "Urto sulla traversa")[k], 23)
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
        d.rounded_rectangle((x + 22, 684, x + 238, 730), radius=7, fill=NAVY)
        caption(d, x + 38, 706, label, 21, ink)
        if f >= 95:
            gap = poses[mode + "gap"][f, 0]
            text = (
                "Contatto"
                if abs(gap) < 0.0005
                else f"Distanza   {100 * gap:.1f} cm".replace(".", ",")
            )
            d.rounded_rectangle(
                (x + W - 293, 684, x + W - 22, 730), radius=7, fill=NAVY
            )
            caption(d, x + W - 40, 706, text, 21, ink, "Semibold", "rm")
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PIANO 5     •     ARIETE MIDOLLARE", 20, MUTED)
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
    phase = [(0, "Preavviso"), (69, "Carica"), (100, "Urto"), (109, "Recupero")]
    for k, (begin, label) in enumerate(phase):
        active = begin <= f and (k == 3 or f < phase[k + 1][0])
        x = 28 + 390 * k
        d.rectangle((x, 766, x + 373, 770), fill="#354852")
        if begin <= f:
            duration = (phase[k + 1][0] if k < 3 else 222) - begin
            d.rectangle(
                (x, 766, x + 373 * min(1, (f - begin + 1) / duration), 770),
                fill=TEAL if active else "#428579",
            )
        caption(d, x, 794, label, 23, TEAL if active else MUTED, "Bold")
    event = next(
        msg
        for at, msg in reversed(
            [
                (0, "Prima raschiata con il sinistro"),
                (36, "Seconda raschiata con il destro"),
                (68, "Il peso passa sulle posteriori"),
                (69, "Partenza della carica"),
                (75, "Gli anteriori prendono il carico"),
                (82, "Nuova spinta delle posteriori"),
                (91, "Seconda falcata"),
                (98, "Il muso punta alla traversa"),
                (100, "Contatto del muso a F99,8"),
                (102, "Frenata sui quattro zoccoli"),
                (105, "Contraccolpo sul collo"),
                (115, "Recupero dopo l’urto"),
                (169, "Scossa della testa e risalita"),
                (220, "Può iniziare il ritorno alla base"),
            ]
        )
        if f >= at
    )
    caption(d, 28, 849, event, 27, WHITE, "Bold")
    caption(d, 28, 896, "1,15 s di preavviso   /   Carica a 1.200 cm/s", 19, MUTED)
    caption(d, 28, 928, "Simulazione fuori motore   /   60 fps", 18, MUTED)
    caption(d, 664, 846, "Quota del tronco B", 19, MUTED)
    z = poses["Bbody"][:, 2]

    def point(i):
        return (665 + i * 2.1, 948 - (z[i] - 0.65) * 335)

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
                for f in range(223):
                    frame = panel(poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 828), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 25, 42, "ARIETE MIDOLLARE     /     A  e  B", 27, WHITE, "Bold")
    caption(
        d,
        1570,
        42,
        "Urto sulla traversa    •    Studio fuori motore",
        24,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, text) in enumerate([(73, "Volo"), (100, "Urto"), (108, "Rinculo")]):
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
        "Il muso di B tocca a F99,8. Gli anteriori frenano, poi il tronco arretra. La collisione di gioco va ancora misurata.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=95)


if __name__ == "__main__":
    poses = dict(np.load(WORK / "poses.npz"))
    if "--compose" not in sys.argv:
        frames(poses, range(223))
    compose(poses)
