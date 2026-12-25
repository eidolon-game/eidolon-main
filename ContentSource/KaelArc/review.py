"""Render R02 with the stage published at 0c373f7. Supply the work directory as argv[1]."""

import hashlib
import io
import json
import math
import struct
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORK = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(WORK))

from base import FLOOR as ORIGINAL
from base import (
    FRAG,
    GOLD,
    LIGHT,
    MUTED,
    NAVY,
    SIZE,
    TEAL,
    VERT,
    WHITE,
    H,
    W,
    caption,
    look,
    mat,
)

FLOOR = (
    ORIGINAL.replace(
        "uniform float distanceM;",
        "uniform vec2 actor; uniform vec2 angle; uniform vec3 cop[2];",
    )
    .replace("p.xy-vec2(0,distanceM)", "p.xy+actor")
    .replace(
        "vec2 a=(p.xy-marks[i].xy)/vec2(.119,.188);",
        """
        float c=cos(angle[i]),s=sin(angle[i]);
        vec2 a=mat2(c,-s,s,c)*(p.xy-marks[i].xy)/vec2(.118,.177);""",
    )
    .replace(
        "ring))*.94);",
        """ring))*.94);
        float point=length(p.xy-cop[i].xy);
        col=mix(col,ink,cop[i].z*(1.-smoothstep(.017,.029,point)));""",
    )
)


def camera(close, angle):
    if close:
        eye, focus, tan = ([-2.97, -1.21, 1.13], [0.0, -0.04, 0.87], 0.365)
    else:
        eye, focus, tan = ([-0.45, 3.5, 1.56], [-0.45, 0.0, 0.84], 9 / 16)
    c, s = np.cos(angle), np.sin(angle)
    rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    eye, focus = rotation @ eye, rotation @ focus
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
                (normal, cast, color, tex, 0.32 if pr["material"] == 13 else 0.056)
            )
    conversion = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    samples = json.loads((HERE / "proof/checks.json").read_text())

    def render(mode, f):
        dx, dy, deg, _, _ = poses["track"][f]
        feet = poses[mode + "feet"][f]
        skin = mat(poses[mode][f, order] @ conversion)
        for prog in (shader, shadow):
            prog["m"].write(skin)
            prog["z"].value = 0.0
        shbuf.use()
        shbuf.clear(depth=1.0)
        for _, cast, *_ in meshes:
            cast.render()
        depth.use(1)
        floor["actor"].value = (dx, dy)
        angles = []
        contact = []
        marks, points = [], []
        for side, pts in zip("LR", feet):
            x, y, _ = pts.mean(axis=0)
            points.append((x - dx, y - dy, max(0, pts[:, 2].min())))
            low = pts[:, 2].min()
            patch = pts[pts[:, 2] <= low + 0.00075, :2].mean(axis=0)
            contact.append((patch[0] - dx, patch[1] - dy, float(low < 0.002)))
            first = next(
                (
                    math.ceil(a)
                    for s, a, b, _ in samples[mode]["detected_contacts"]
                    if s == side and a <= f <= b
                ),
                None,
            )
            if first is None:
                marks.append((0, 0, 0))
                angles.append(0.0)
            else:
                x, y, _ = poses[mode + "feet"][first, int(side == "R")].mean(axis=0)
                marks.append((x - dx, y - dy, 1))
                axis = poses[mode][
                    first, list(poses["names"]).index("Foot." + side), :2, 0
                ]
                angles.append(float(np.arctan2(axis[1], axis[0])))
        floor["feet"].value = points
        floor["marks"].value = marks
        floor["angle"].value = tuple(angles)
        floor["cop"].value = contact
        result = []
        for close in (False, True):
            eye, vp = camera(close, math.radians(deg))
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


def frames(work, times):
    poses = dict(np.load(work / "poses.npz"))
    render = setup(work.parent / "Kael.glb", poses)
    for f in times:
        for mode in "AB":
            for k, im in enumerate(render(mode, f)):
                im.save(work / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 20 == 0:
            print(f, flush=True)


def inset(img, poses, mode, f, left):
    """Top view, north fixed. R02 faces -Y and has anatomical left at +X."""
    scale = 2
    tile = Image.new("RGB", (174 * scale, 217 * scale), NAVY)
    d = ImageDraw.Draw(tile)
    center = poses["track"][f, :2]

    def project(world):
        return ((np.asarray(world) - center) * [-148, 148] + [87, 90]) * scale

    # Draw the path of the actor on the same 25 cm grid in both views.
    for ax in range(2):
        for offset in range(-3, 4):
            line = np.array([center, center])
            line[:, ax] = round(center[ax] * 4) * 0.25 + offset * 0.25
            line[:, 1 - ax] += [-1, 1]
            d.line([tuple(p) for p in project(line)], fill="#213942", width=scale)
    curve = poses["track"][max(0, f - 120) : f + 121, :2]
    d.line([tuple(p) for p in project(curve)], fill="#62747b", width=2 * scale)
    checks = contacts()
    for side, j, ink in (("L", 0, TEAL), ("R", 1, GOLD)):

        def outline(at, foot_index=j):
            sole = project(poses[mode + "feet"][at, foot_index, :, :2])
            # Convex envelope of the 97 sampled sole vertices.
            hull = []
            points = sorted(map(tuple, sole))
            for row in (points, points[::-1]):
                seq = []
                for px, py in row:
                    while len(seq) > 1:
                        u, v = seq[-2]
                        x, y = seq[-1]
                        if (x - u) * (py - v) > (y - v) * (px - u):
                            break
                        seq.pop()
                    seq.append((px, py))
                hull.extend(seq[:-1])
            return hull + [hull[0]]

        first = next(
            (
                math.ceil(a)
                for s, a, b, _ in checks[mode]["detected_contacts"]
                if s == side and a <= f <= b
            ),
            None,
        )
        if first is not None:
            d.polygon(outline(first), fill=ink)
        poly = outline(f)
        d.line(
            poly,
            fill=WHITE if first is not None else ink,
            width=2 * scale,
            joint="curve",
        )
    k = list(poses["names"]).index("Pelvis")
    origins = poses[mode][max(0, f - 17) : f + 1, k] @ [0, 0, 0.92, 1]
    assert abs(origins[-1, 2] - poses[mode + "z"][f]) < 1e-5
    dots = project(origins[:, :2] + poses["track"][max(0, f - 17) : f + 1, :2])
    if f:
        d.line([tuple(p) for p in dots], fill=WHITE, width=2 * scale)
    x, y = dots[-1]
    r = 7 * scale
    d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=NAVY, width=2 * scale)
    d.rectangle((0, 178 * scale, 174 * scale, 217 * scale), fill=NAVY)
    d.ellipse((22 * scale, 192 * scale, 32 * scale, 202 * scale), fill=WHITE)
    caption(d, 42 * scale, 197 * scale, "Bacino", 19 * scale, WHITE, "Semibold")
    tile = tile.resize((174, 217), Image.Resampling.LANCZOS)
    img.paste(tile, (left + 25, 179))


@lru_cache(maxsize=1)
def contacts():
    return json.loads((HERE / "proof/checks.json").read_text())


def panel(work, poses, view, f, slow):
    img = Image.new("RGB", (2 * W, 960), NAVY)
    d = ImageDraw.Draw(img)
    for k, mode in enumerate("AB"):
        x = k * W
        with Image.open(work / f"{mode}{view}_{f:03}.png") as im:
            img.paste(im, (x, 84))
        inset(img, poses, mode, f, x)
        ink = (GOLD, TEAL)[k]
        d.rounded_rectangle((x + 25, 106, x + 70, 151), radius=6, fill=ink)
        caption(d, x + 47, 128, mode, 28, NAVY, "Bold", "mm")
        caption(d, x + 84, 128, ("Walk / Idle  ·  R02", "Curva  ·  R02")[k], 23)
        h = poses[mode + "z"][f]
        caption(
            d,
            x + W - 25,
            127,
            f"Bacino   {100 * h:.1f} cm".replace(".", ","),
            21,
            WHITE,
            "Semibold",
            "rm",
        )
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PRIMA DISCESA     •     KAEL", 20, MUTED)
    caption(
        d,
        798,
        41,
        ("Camera a 3,50 m", "Vista ravvicinata")[view],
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
        (0, "Riposo"),
        (180, "Partenza"),
        (300, "Cammino"),
        (540, "Svolta di 90°"),
        (720, "Arresto e riposo"),
    ]
    for k, (first, label) in enumerate(phase):
        end = phase[k + 1][0] if k < 4 else 900
        x = 28 + 312 * k
        d.rectangle((x, 766, x + 294, 770), fill="#354852")
        if f >= first:
            d.rectangle(
                (x, 766, x + 294 * min(1.0, (f - first + 1) / (end - first)), 770),
                fill=TEAL if f < end else "#428579",
            )
        caption(d, x, 794, label, 23, TEAL if first <= f < end else MUTED, "Bold")
    events = [
        (0, "Respiro e doppio appoggio"),
        (180, "Preparazione del primo passo"),
        (196, "Il peso passa a destra"),
        (210, "Stacco del sinistro"),
        (240, "Il tallone sinistro tocca terra"),
        (270, "Passo destro"),
        (300, "Tallone, pianta e punta"),
        (514, "Lo sguardo anticipa la curva"),
        (540, "Ingresso in curva"),
        (600, "Presa interna sul sinistro"),
        (630, "Il destro prende il carico"),
        (660, "Si completa la svolta"),
        (720, "Frenata sul piede sinistro"),
        (750, "Arrivo del piede destro"),
        (756, "Il bacino si assesta"),
        (782, "Ritorno al respiro iniziale"),
    ]
    caption(
        d, 28, 849, next(m for at, m in reversed(events) if f >= at), 26, WHITE, "Bold"
    )
    _, _, deg, speed, length = poses["track"][f]
    caption(
        d,
        28,
        894,
        f"{100 * speed:.1f} cm/s     /     {deg:.1f}°     /     {length:.2f} m".replace(
            ".", ","
        ),
        21,
        MUTED,
    )
    caption(d, 28, 928, "Fuori motore   /   Video 30 fps   /   F a 60 Hz", 18, MUTED)
    caption(d, 595, 846, "Quota del bacino B", 19, MUTED)
    z = poses["Bz"]

    def point(i):
        return (596 + i * 0.415, 937 - (z[i] - 0.857) * 875)

    d.line([point(i) for i in range(901)], fill="#49616b", width=3)
    if f:
        d.line([point(i) for i in range(f + 1)], fill=TEAL, width=3)
    x, y = point(f)
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=WHITE)

    def top(i):
        px, py = poses["track"][i, :2]
        return (1080 - px * 13, 933 + py * 13)

    d.line([top(i) for i in range(901)], fill="#49616b", width=5)
    if f:
        d.line([top(i) for i in range(f + 1)], fill=TEAL, width=4)
    x, y = top(f)
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=WHITE)
    caption(d, 1162, 846, "Impronta al contatto", 19, MUTED)
    for j, (label, ink) in enumerate([("Sinistro", TEAL), ("Destro", GOLD)]):
        x = 1164 + j * 188
        d.ellipse((x, 877, x + 23, 900), outline=ink, width=4)
        caption(d, x + 36, 888, label, 22, WHITE)
    caption(d, 1162, 927, "Punto pieno   /   Zona più bassa", 17, MUTED)
    return img


def compose(work):
    poses = dict(np.load(work / "poses.npz"))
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
            str(path),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            for repeat in (1, 3):
                for f in range(0, 900, 2):
                    frame = panel(work, poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 822), NAVY)
    d = ImageDraw.Draw(sheet)
    caption(d, 28, 40, "KAEL   /   R02", 29, WHITE, "Bold")
    caption(
        d,
        1570,
        40,
        "Proposta B    •    Studio fuori motore",
        24,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, text) in enumerate(
        [
            (210, "Stacco"),
            (240, "Arrivo"),
            (326, "Spinta"),
            (600, "Curva"),
            (630, "Cambio"),
            (726, "Freno"),
        ]
    ):
        x, y = (j % 3) * 534, 80 + (j // 3) * 336
        im = (
            Image.open(work / f"B1_{f:03}.png")
            .crop((0, 5, 800, 661))
            .resize((396, 325), Image.Resampling.LANCZOS)
        )
        sheet.paste(im, (x + 120, y))
        caption(d, x + 14, y + 35, f"F{f:03}", 21, TEAL, "Bold")
        caption(d, x + 14, y + 78, text, 21, WHITE)
        caption(
            d,
            x + 14,
            y + 120,
            f"{poses['Bz'][f] * 100:.1f}".replace(".", ","),
            21,
            WHITE,
        )
        caption(d, x + 14, y + 146, "cm", 18, MUTED)
    caption(
        d,
        25,
        785,
        "Quota del bacino rispetto al piano. Gli anelli segnano il primo contatto e il punto pieno segue la zona più bassa della suola.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=94)


if __name__ == "__main__":
    if "--compose" not in sys.argv:
        frames(WORK, range(0, 900, 2))
    compose(WORK)
