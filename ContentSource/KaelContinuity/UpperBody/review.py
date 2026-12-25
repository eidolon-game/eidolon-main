"""Same R02 lighting and third-person camera as the original. Include the finger weights."""

import hashlib
import importlib.util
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import HERE, skin

spec = importlib.util.spec_from_file_location("r2", HERE.parent / "review.py")
r2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r2)
W, H, SIZE, LIGHT, FRAG, FLOOR, look, mat, caption = (
    r2.W,
    r2.H,
    r2.SIZE,
    r2.LIGHT,
    r2.FRAG,
    r2.FLOOR,
    r2.look,
    r2.mat,
    r2.caption,
)
VERT = r2.VERT.replace("m[17]", "m[47]")
NAVY, WHITE, MUTED, TEAL, GOLD = r2.NAVY, r2.WHITE, r2.MUTED, r2.TEAL, r2.GOLD


def camera(close, p, f):
    if not close:
        return r2.camera(False)
    z = p["Axyz"][f, list(p["names"]).index("Pelvis"), 2] + p["track"][f, 1]
    focus = np.array([0.0, -0.13, z + 0.29])
    eye = focus + np.array([-2.28, -1.62, 0.24])
    tan = 0.236
    proj = np.array(
        [
            [H / W / tan, 0, 0, 0],
            [0, 1 / tan, 0, 0],
            [0, 0, -1.002, -0.1001],
            [0, 0, -1, 0],
        ]
    )
    return eye, proj @ look(eye, focus)


def setup(source, poses):
    glb = source.read_bytes()
    assert (
        hashlib.sha256(glb).hexdigest()
        == "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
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
    order.extend(i for i in range(len(poses["names"])) if i not in order)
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
    detail = []
    macro_size = (800, 460)
    macro = ctx.simple_framebuffer(macro_size)
    # Right-arm frame. The camera follows the forearm, leaving the wrist free.
    j = list(poses["names"]).index("Forearm.R")
    h = list(poses["names"]).index("Hand.R")
    inv0 = np.linalg.inv(poses["A"][0, j])
    elbow = (inv0 @ np.r_[poses["Axyz"][0, j], 1])[:3]
    wrist = (inv0 @ np.r_[poses["Axyz"][0, h], 1])[:3]
    x = r2.unit(wrist - elbow)
    y = r2.unit(np.cross(x, [-0.86, 0.51, 0]))
    y = -y
    z = np.cross(x, y)
    local = np.eye(4)
    local[:3, :3] = np.array([x, -z, y])
    local[:3, 3] = [-0.072, 0, 1.034] - local[:3, :3] @ wrist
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
            if doc["materials"][pr["material"]]["name"] == "Oliva":
                xyz = verts[:, [0, 2, 1]].astype(float) * [1, -1, 1]
                for ids, _, names, weight in skin(xyz):
                    ix = np.argsort(-weight, axis=1)[:, :4]
                    lut = np.array(
                        [order.index(list(poses["names"]).index(n)) for n in names]
                    )
                    verts[ids, 8:12] = lut[ix]
                    verts[ids, 12:16] = np.take_along_axis(weight, ix, axis=1)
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
            if doc["materials"][pr["material"]]["name"] in (
                "Oliva",
                "Cuoio",
                "Costa tinta",
                "Lino",
                "Filo di lino",
                "Ottone",
            ):
                tris = data(pr["indices"]).reshape(-1, 3)
                centre = verts[tris, :3].mean(1)
                sub = tris[(centre[:, 0] < -0.245) & (centre[:, 1] < 1.11)]
                if len(sub):
                    sub_index = ctx.buffer(sub.astype("i"))
                    detail.append(
                        (
                            ctx.vertex_array(
                                shader,
                                [(v, "3f 3f 2f 4f 4f", "pos", "n", "uv", "j", "w")],
                                sub_index,
                            ),
                            ctx.vertex_array(
                                shadow,
                                [(v, "3f 20x 4f 4f", "pos", "j", "w")],
                                sub_index,
                            ),
                            color,
                            tex,
                            0.056,
                        )
                    )
            meshes.append(
                (normal, cast, color, tex, 0.32 if pr["material"] == 13 else 0.056)
            )
    conversion = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    samples = json.loads((HERE.parent / "proof/checks.json").read_text())

    def render(mode, f):
        d, z, _ = poses["track"][f]
        feet = poses[mode + "feet"][f]
        transforms = mat(poses[mode][f, order] @ conversion)
        for prog in (shader, shadow):
            prog["m"].write(transforms)
            prog["z"].value = z
        shbuf.use()
        shbuf.clear(depth=1.0)
        for _, cast, *_ in meshes:
            cast.render()
        depth.use(1)
        floor["distanceM"].value = d
        marks, points = [], []
        for side, pts in zip("LR", feet):
            x, y, _ = pts.mean(axis=0)
            points.append((x, y + d, max(0, pts[:, 2].min())))
            first = next(
                (
                    math.ceil(a)
                    for s, a, b, _ in samples["B"]["detected_contacts"]
                    if s == side and a <= f <= b
                ),
                None,
            )
            if first is None:
                marks.append((0, 0, 0))
            else:
                x, y, _ = poses[mode + "feet"][first, int(side == "R")].mean(axis=0)
                marks.append((x, y + d, 1))
        floor["feet"].value = points
        floor["marks"].value = marks
        result = []
        for close in (False, True):
            eye, vp = camera(close, poses, f)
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
        # Stabilised macro view of the very same pose, isolated against a plain backdrop.
        aligned = (
            local
            @ np.linalg.inv(poses[mode][f, j])
            @ poses[mode][f, order]
            @ conversion
        )
        for prog in (shader, shadow):
            prog["m"].write(mat(aligned))
            prog["z"].value = 0.0
        shbuf.use()
        shbuf.clear(depth=1)
        for _, cast, *_ in detail:
            cast.render()
        macro.use()
        macro.clear(0.145, 0.213, 0.247, 1.0, depth=1)
        eye = np.array([0.15, -1.2, 1.16])
        target_xyz = np.array([0.0, 0.0, 1.0])
        vp = np.diag([2 / 0.394, 2 / 0.22655, -0.4, 1.0]) @ look(eye, target_xyz)
        vp[2, 3] -= 0.48
        shader["vp"].write(mat(vp))
        shader["eye"].value = tuple(eye)
        for normal, _, color, tex, shine in detail:
            shader["color"].value = color
            shader["shine"].value = shine
            tex.use(0)
            normal.render()
        result.append(
            Image.frombytes("RGB", macro_size, macro.read(components=3))
            .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            .resize((400, 230), Image.Resampling.LANCZOS)
        )
        return result

    return render


def frames(source, work, selection):
    render = setup(source, dict(np.load(work / "poses.npz")))
    for f in selection:
        for mode in "BA":
            for k, im in enumerate(render(mode, f)):
                im.save(work / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 10 == 0:
            print(f, flush=True)


PHASES = [
    (0, "Corsa", "Due passi a ritmo costante"),
    (36, "Corsa", "Secondo ciclo"),
    (72, "Frenata", "Appoggio sinistro"),
    (84, "Arresto", "Il peso passa a destra"),
    (96, "Carico", "Preparazione alla spinta"),
    (102, "Schivata", "Impulso su Q"),
    (115, "Atterraggio", "Ricezione sul sinistro"),
    (120, "Recupero", "Nuova Q se consentita"),
    (142, "Rientro", "Rilascio delle spalle"),
    (162, "Riposo", "Posa stabile"),
]


def measures(p, mode, f):
    from motion import LANDMARKS

    names = list(p["names"])

    def tip(digit):
        end = np.array(LANDMARKS[digit][-1]) * [-0.001, 0.001, 0.001]
        return (p[mode][f, names.index(digit + "3.R")] @ np.r_[end, 1])[:3]

    arm, fore, wrist = [
        p[mode + "xyz"][f, names.index(part + ".R")]
        for part in ("Arm", "Forearm", "Hand")
    ]
    angle = math.degrees(
        math.acos(
            np.clip(np.dot(r2.unit(fore - arm), r2.unit(wrist - fore)), -1.0, 1.0)
        )
    )
    gap = np.linalg.norm(tip("Index") - tip("Thumb")) * 100
    return f"{angle:.0f}°", f"{gap:.1f} cm".replace(".", ",")


def panel(work, p, view, f, slow):
    close = bool(view)
    height = 1080 if close else 960
    img = Image.new("RGB", (1600, height), NAVY)
    draw = ImageDraw.Draw(img)

    def cap(x, y, text, size=22, ink=WHITE, weight="Semibold", anchor="lm"):
        caption(draw, x, y, text, size, ink, weight, anchor)

    _, title, desc = next(row for row in reversed(PHASES) if f >= row[0])
    cap(26, 39, "KAEL", 30, WHITE, "Bold")
    cap(122, 40, "/   Prima Discesa", 22, MUTED)
    cap(
        800,
        39,
        "Spalle, braccia e mani" if close else "Distanza di gioco",
        27,
        WHITE,
        "Bold",
        "mm",
    )
    cap(1420, 40, "Fuori motore", 21, MUTED, "Semibold", "rm")
    cap(1570, 39, "1/3×" if slow else "1×", 30, TEAL, "Bold", "rm")
    for i, mode in enumerate("AB"):
        x = i * W
        with Image.open(work / f"{mode}{view}_{f:03}.png") as im:
            img.paste(im, (x, 78))
        c = (GOLD, TEAL)[i]
        draw.rounded_rectangle((x + 22, 97, x + 65, 140), radius=6, fill=c)
        cap(x + 43, 118, mode, 28, NAVY, "Bold", "mm")
        cap(x + 79, 118, ("Precedente", "Rivista")[i], 22, WHITE, "Bold")
        if close:
            with Image.open(work / f"{mode}2_{f:03}.png") as detail:
                img.paste(detail, (x, 744))
            draw.rectangle((x + 400, 744, x + 799, 973), fill="#192a33")
            cap(x + 430, 788, "BRACCIO DESTRO", 18, c, "Bold")
            angle, gap = measures(p, mode, f)
            cap(x + 430, 841, "Flessione del gomito", 21, MUTED)
            cap(x + 770, 841, angle, 25, WHITE, "Bold", "rm")
            cap(x + 430, 889, "Pollice – indice", 21, MUTED)
            cap(x + 770, 889, gap, 25, WHITE, "Bold", "rm")
            cap(x + 430, 937, "Distanza tra le estremità delle ossa", 17, MUTED)
        else:
            draw.rectangle((x, 744, x + 799, 853), fill="#192a33")
            z = (
                p[mode + "xyz"][f, list(p["names"]).index("Pelvis"), 2]
                + p["track"][f, 1]
            )
            cap(x + 26, 797, "Bacino", 21, MUTED)
            cap(x + 115, 797, f"{z * 100:.1f} cm".replace(".", ","), 24, WHITE, "Bold")
            for j, s in enumerate(("Sinistro", "Destro")):
                contact = p[mode + "feet"][f, j, :, 2].min() < 0.002
                left = x + 448 + 174 * j
                draw.ellipse(
                    (left, 787, left + 19, 806),
                    fill=(TEAL, GOLD)[j] if contact else None,
                    outline=(TEAL, GOLD)[j],
                    width=2,
                )
                cap(left + 30, 796, s, 21, WHITE if contact else MUTED)
    draw.line((799, 78, 799, height - 106), fill=NAVY, width=3)
    cap(30, height - 63, title, 26, WHITE, "Bold")
    cap(800, height - 63, desc, 22, WHITE, "Semibold", "mm")
    cap(1568, height - 63, f"F {f:03}   /   168", 22, MUTED, "Semibold", "rm")
    line_y = height - 25
    draw.line((30, line_y, 1570, line_y), width=4, fill="#435863")
    xpos = lambda n: round(30 + n / 168 * 1540)
    draw.line((30, line_y, xpos(f), line_y), width=4, fill=TEAL)
    for n in [0, 36, 72, 84, 102, 115, 120, 142, 162, 168]:
        draw.line((xpos(n), line_y - 6, xpos(n), line_y + 6), fill=WHITE, width=2)
    draw.ellipse((xpos(f) - 7, line_y - 7, xpos(f) + 7, line_y + 7), fill=TEAL)
    return img


def compose(work):
    p = dict(np.load(work / "poses.npz"))
    for v, name in [(1, "close"), (0, "game")]:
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
            "1600x1080" if v else "1600x960",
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
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "15",
            "-movflags",
            "+faststart",
            str(path),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            for repeat in (1, 3):
                for f in range(169):
                    data = panel(work, p, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(data)
        if pipe.returncode:
            raise RuntimeError(cmd)
        print(name, flush=True)
    contact_sheet(work)


def contact_sheet(work):
    sheet = Image.new("RGB", (1600, 1250), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 26, 39, "KAEL    /    La mano destra", 29, WHITE, "Bold")
    caption(
        d,
        1572,
        39,
        "Dettaglio dalla stessa angolazione    •    Fuori motore",
        21,
        MUTED,
        "Semibold",
        "rm",
    )
    for i, (f, name) in enumerate(
        [
            (0, "Corsa"),
            (86, "Arresto"),
            (106, "Schivata"),
            (118, "Ricezione"),
            (162, "Riposo"),
        ]
    ):
        x = 24 + i * 314
        caption(d, x, 109, name, 22, WHITE, "Bold")
        caption(d, x + 294, 109, f"F{f:03}", 18, MUTED, "Semibold", "rm")
        for j, mode in enumerate("AB"):
            y = 141 + j * 192
            with Image.open(work / f"{mode}2_{f:03}.png") as im:
                sheet.paste(im.resize((300, 173), Image.Resampling.LANCZOS), (x, y))
            caption(d, x + 278, y + 24, mode, 22, (GOLD, TEAL)[j], "Bold", "mm")
    caption(
        d, 26, 553, "F118    /    Il peso torna sul piede sinistro", 24, WHITE, "Bold"
    )
    for i, mode in enumerate("AB"):
        with Image.open(work / f"{mode}1_118.png") as im:
            sheet.paste(im, (i * 800, 586))
        caption(
            d,
            24 + i * 800,
            624,
            ["A   Precedente", "B   Rivista"][i],
            23,
            (GOLD, TEAL)[i],
            "Bold",
        )
    sheet.save(HERE / "proof/contact.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    source, work = map(Path, sys.argv[1:3])
    if "--compose" not in sys.argv:
        frames(source, work, range(169))
    compose(work)
