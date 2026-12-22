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
FLOOR = (
    FLOOR_BASE.replace("[2]", "[6]")
    .replace("i<2", "i<6")
    .replace("i==0", "i%2==1")
    .replace(".119,.188", ".047,.095")
    .replace("9.,5.", "18.,11.")
    .replace(".028,.12", ".038,.17")
)
TAGS = [f"_{s}_{i}" for s in (-1, 1) for i in range(3)]


FLOOR = FLOOR.replace("vec2(.047,.095)", "vec2(.075,.075)").replace(
    "float ring=abs(length(a)-1.);",
    """float ring=abs(length(a)-1.);
       vec2 v=feet[i].xy-marks[i].xy;
       vec2 offset=p.xy-marks[i].xy;
       float gap=length(offset-v*clamp(dot(offset,v)/max(dot(v,v),.00001),0.,1.));
       col=mix(col,vec3(1.,.32,.16),marks[i].z*smoothstep(.007,.02,length(v))*(1.-smoothstep(.003,.009,gap)));""",
)


def camera(close, d):
    if close:
        eye, focus, tan = ([0.96, -0.48, 2.72], [0.25, -0.19, 0.21], 0.409)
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
        d = poses["track"][f, 0]
        feet = poses[mode + "feet"]
        skin = mat(
            np.concatenate([poses[mode][f, order], poses["K"][f, korder]]) @ conversion
        )
        for prog in (shader, shadow):
            prog["m"].write(skin)
            prog["z"].value = 0.0
        shbuf.use()
        shbuf.clear(depth=1.0)
        for _, cast, *_ in meshes:
            cast.render()
        depth.use(1)
        floor["distanceM"].value = 0.0
        floor["feet"].value = feet[f].tolist()
        floor["marks"].value = poses[mode + "marks"][f].tolist()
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
    return 18 < f < 78


def frames(poses, times):
    render = setup(HERE.parent / "FirstDescentRig/SK_CrawlerStrike.glb", poses)
    for f in times:
        for mode in "AB" if differs(f) else "A":
            for k, im in enumerate(render(mode, f)):
                im.save(WORK / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 20 == 0:
            print(f, flush=True)


def draw_support(d, poses, f):
    """Fixed axes, origin following the thorax. The mask matches the 480 Hz test."""
    caption(d, 644, 848, "B   /   Appoggi dall’alto", 21, TEAL, "Bold")
    margin = poses["Bmargin"][f]
    caption(d, 644, 889, f"Margine   {margin:.1f} mm".replace(".", ","), 20, WHITE)
    d.ellipse((644, 923, 654, 933), fill=WHITE)
    caption(d, 666, 928, "Proiezione del torace", 18, MUTED)
    active = poses["Bmarks"][f, :, 2] > 0
    feet = poses["Bfeet"][f, :, :2] - poses["Bbody"][f, :2]
    xy = (feet * [93, -93] + [1010, 889]).round().astype(int)

    def boundary(points):
        chain = []
        for pt in points:
            while len(chain) >= 2:
                x, y = chain[-2]
                u, v = chain[-1]
                if (u - x) * (pt[1] - y) > (v - y) * (pt[0] - x):
                    break
                chain.pop()
            chain.append(pt)
        return chain[:-1]

    points = sorted(map(tuple, xy[active].tolist()))
    edge = boundary(points) + boundary(reversed(points))
    d.polygon(edge, fill="#19453f", outline=TEAL, width=2)
    for i, (x, y) in enumerate(xy.tolist()):
        ink = TEAL if i % 2 else GOLD
        d.ellipse(
            (x - 6, y - 6, x + 6, y + 6),
            fill=ink if active[i] else NAVY,
            outline=ink if active[i] else MUTED,
            width=2,
        )
    d.ellipse((1004, 883, 1016, 895), fill=WHITE, outline=NAVY, width=1)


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
        caption(d, x + 80, 126, ("Rotazione   ·   #234", "Passo in rotazione")[i], 20)
        count = int(poses[mode + "count"][f])
        d.rounded_rectangle((x + 584, 103, x + 778, 149), radius=6, fill=NAVY)
        caption(d, x + 681, 126, f"{count} zampe a terra", 20, ink, "Bold", "mm")
        peak = poses[mode + "peak"][f]
        d.rounded_rectangle((x + 21, 687, x + 364, 732), radius=6, fill=NAVY)
        txt = f"Deriva massima    {peak:.2f} mm".replace(".", ",")
        caption(d, x + 37, 709, txt, 20, ink, "Bold")
        velocity = poses[mode + "max_speed"][f]
        d.rounded_rectangle((x + 437, 687, x + 778, 732), radius=6, fill=NAVY)
        caption(
            d,
            x + 454,
            709,
            f"Picco zampa    {velocity:.2f} m/s".replace(".", ","),
            20,
            ink,
            "Bold",
        )
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    phase = [
        (0, "Preavviso"),
        (18, "Schivata di Kael"),
        (33, "Morso a vuoto"),
        (42, "Rientro"),
        (78, "Assestamento"),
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
                (21, "A scivola sulle impronte"),
                (25, "A   /   L’anteriore scorre di 25,7 cm"),
                (29, "B aggiunge un passo per seguire Kael"),
                (33, "Il morso va a vuoto a 2,49 m"),
                (36, "B torna su sei appoggi"),
                (42, "Le zampe arretrano a terne"),
                (54, "Le terne completano il rientro"),
                (78, "Le due pose tornano a coincidere"),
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
    distance = np.linalg.norm(poses["track"][f, :2])
    h = poses["Bbody"][f, 2]
    for j, (name, value) in enumerate(
        [
            ("Distanza tra i centri", f"{distance:.2f} m"),
            ("Rotazione", f"{poses['yaw'][f]:.1f}°"),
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
    caption(
        d, 24, 37, "STRISCIANTE    /    La rotazione sul bersaglio", 28, WHITE, "Bold"
    )
    caption(
        d,
        1576,
        37,
        "A    Originale #234     /     B    Passo in rotazione     ·     Fuori motore",
        20,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, title) in enumerate(
        [(18, "Q"), (25, "Scorrimento"), (33, "Morso a vuoto"), (42, "Rientro")]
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
