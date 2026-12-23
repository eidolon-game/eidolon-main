"""Render both meshes from the reopened study. No game asset is emitted."""

from pathlib import Path
import struct
import io
import json
import sys
import numpy as np
from PIL import Image

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

# A continuous 10 m wide floor supports the entire lateral walk as well as the retreat.
for method in (paired.Studio.__init__, paired.Studio.render):
    code = method.__code__
    method.__code__ = code.replace(
        co_consts=tuple("m[62]" if k == "m[50]" else 62 if k == 50 else k for k in code.co_consts)
    )

p = dict(np.load(W / "pair.npz"))


def ram(studio):
    # The reviewed creature has rigid triangles. Use the 15-bone vertex map from verify.py.
    data = (W / "Ram.glb").read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + n])
    buf = memoryview(data)[28 + n :]

    def view(k):
        spec = doc["bufferViews"][k]
        i = spec.get("byteOffset", 0)
        return buf[i : i + spec["byteLength"]]

    def array(k):
        a = doc["accessors"][k]
        return np.frombuffer(
            view(a["bufferView"]), {5126: "f", 5121: "B", 5123: "H", 5125: "I"}[a["componentType"]]
        ).reshape(a["count"], -1)

    ctx = studio.ctx
    cursor = 0
    for part in doc["meshes"][0]["primitives"]:
        attrs = part["attributes"]
        pos, norm = [array(attrs[key]) for key in ("POSITION", "NORMAL")]
        uv = array(attrs["TEXCOORD_0"]) if "TEXCOORD_0" in attrs else np.zeros((len(pos), 2))
        joints = np.zeros((len(pos), 4), "f")
        weights = np.zeros_like(joints)
        joints[:, 0] = p["groups"][cursor : cursor + len(pos)]
        weights[:, 0] = 1
        cursor += len(pos)
        vertices = ctx.buffer(np.column_stack([pos, norm, uv, joints, weights]).astype("f"))
        ix = ctx.buffer(array(part["indices"]).astype("i"))
        lit = ctx.vertex_array(
            studio.lit, [(vertices, "3f 3f 2f 4f 4f", "pos", "n", "uv", "j", "w")], ix
        )
        cast = ctx.vertex_array(studio.cast, [(vertices, "3f 20x 4f 4f", "pos", "j", "w")], ix)
        mat = doc["materials"][part["material"]]["pbrMetallicRoughness"]
        color = np.array(mat.get("baseColorFactor", [1, 1, 1])[:3], float)
        if "COLOR_0" in attrs:
            color *= array(attrs["COLOR_0"])[:, :3].mean(0) / 255
        tex = studio.white
        if "baseColorTexture" in mat and "TEXCOORD_0" in attrs:
            k = doc["textures"][mat["baseColorTexture"]["index"]]["source"]
            im = Image.open(io.BytesIO(view(doc["images"][k]["bufferView"]))).convert("RGB")
            tex = ctx.texture(im.size, 3, im.tobytes())
            tex.build_mipmaps()
        studio.triangles.append((lit, cast, color.tolist(), tex, None))
    assert cursor == len(p["groups"])


import hashlib
from PIL import ImageDraw

assert str(p["source"]) == hashlib.sha256((H / "studio.blend").read_bytes()).hexdigest()
labels = {
    "Diagonale": (239.5, 0),
    "Sinistra": (212.4, -5),
    "Destra": (276.6, 6),
    "Libera": (239.5, 0),
}
cuts = []
for key, (h, yaw) in labels.items():
    if key == "Diagonale":
        cuts.extend((key, f) for f in np.arange(145, 494, 2))
    else:
        cuts.extend((key, f) for f in np.arange(h - 15, h + (103 if key == "Sinistra" else 81), 2))
frames = range(len(cuts))


def samples(f, side):
    key, t = cuts[f]
    return p[side + key][round(10 * (t - 145))]


def views(f, a):
    key, t = cuts[f]
    h, yaw = labels[key]
    x, y, z = a[15, :3, 3]
    center = a[0, 1, 3]
    forward = np.array([-x, center - y, 0])
    forward /= np.linalg.norm(forward)
    side = np.array([forward[1], -forward[0], 0])
    eye = np.array([x, y, 1.56]) - 2.35 * forward + 1.6 * side
    game = (eye, eye + forward + [0, 0, -np.tan(np.radians(10))], 664 / 800)

    def ease(t):
        u = np.clip(t, 0.0, 1.0)
        return u * u * (3 - 2 * u)

    focus = ease((t - h + 33) / 22) * ease((h + 46 - t) / 22)
    if key == "Libera":
        focus = 0.0
    if key == "Destra":
        camera = ([-2.28, center + 0.65, 1.03], [0, center + 0.69, 0.74], 0.433)
    elif key == "Sinistra":
        camera = ([1.98, center - 1.91, 1.63], [0, center - 0.53, 0.92], 0.42)
    else:
        camera = (
            [3.10 - focus * 1.35, center + 0.61 + focus * 0.68, 1.22],
            [0, center + 0.06 + focus * 1.13, 0.77 + focus * 0.08],
            0.51 - 0.22 * focus,
        )
    return [game, camera]


def detail(f, j):
    key, t = cuts[f]
    h, yaw = labels[key]
    stage = (
        "Recupero"
        if t < 165
        else "Base"
        if t >= 485
        else "Libero"
        if key == "Libera"
        else "Rientro"
        if t < h
        else "Ripresa"
        if t >= h + (86 if key == "Sinistra" else 64)
        else "Attesa"
        if t > h + 6
        else "Blocco"
    )
    return f"{(h - 165) * 3.5:.1f} cm    {yaw:+d}°   /   F {t:.1f}    ·    {stage}".replace(
        ".", ","
    )


def render():
    studio = paired.Studio(p["names"])
    ram(studio)
    studio.names[:15] = ["creature"] * 15
    studio.mesh(W.parent / "Kael.glb")
    tiles = []
    for y in [0, -2, -4, -6, -8, -10]:
        for x in [-4, -2, 0, 2, 4]:
            studio.mesh(W / "Floor.glb", 32 + len(tiles))
            M = np.eye(4)
            M[:3, 3] = [x, y, -0.18]
            tiles.append(M)
    chosen = [159, 174, 314, 50, 45, 53, 70, 84, 108, 186, 244, 280]
    for f in chosen if "--probe" in sys.argv else chosen + [j for j in frames if j not in chosen]:
        for side in "AB":
            a = samples(f, side)
            pair = studio.render(
                np.concatenate([a, np.array(tiles)]), views(f, a), [0, a[0, 1, 3], 0.65]
            )
            for j, img in enumerate(pair):
                if not j:
                    d = ImageDraw.Draw(img)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                img.save(W / f"{side}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


if "--compose" not in sys.argv:
    render()
if "--probe" not in sys.argv:
    paired.publish(
        H / "proof",
        frames,
        "ARIETE    /    Rientro",
        ["Camera #246   ·   simulazione a 90°", "Groppa, spalle e zoccoli"],
        ["Ciclo libero", "Arresto e ripresa"],
        detail,
        (50, 79, 186, 244),
        rate=30,
    )
