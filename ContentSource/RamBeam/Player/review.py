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


quick = "--probe" in sys.argv
frames = range(47, 251)
if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    ram(studio)
    studio.names[:15] = ["creature"] * 15
    studio.mesh(W.parent / "Kael.glb")
    holding = None
    tiles = []
    for y in [1, -1, -3, -5, -7]:
        for x in [-2, 0, 2]:
            studio.mesh(W / "Floor.glb", 32 + len(tiles))
            M = np.eye(4)
            M[:3, 3] = [x, y, -0.18]
            tiles.append(M)
    for f in [52, 73, 84, 85, 87, 104, 161, 205, 248] if quick else frames:
        for label in "AB":
            if label == "B" and f <= 66:
                pass
            elif label == "A" and f > 218 and not quick:
                assert holding is not None
                pair = holding
            else:
                center = p[label][f, 0, 1, 3]
                player = p[label][f, 15, 1, 3]
                # The close view follows the actual hoof line as the ram returns.
                blend = np.clip((f - 115) / 24, 0, 1)
                blend = blend**2 * (3 - 2 * blend)
                focus = center - 1.3 * (1 - blend)
                t = 0.39 + 0.115 * blend
                cameras = [
                    ([-0.45, player - 3.5, 1.56], [-0.45, player, 1.19], 9 / 16),
                    ([2.85, focus - 0.39, 0.99], [0, focus, 0.76], t),
                ]
                pair = studio.render(
                    np.concatenate([p[label][f], np.array(tiles)]),
                    cameras,
                    [0, center - 0.43, 0.56],
                )
                if f == 218 and label == "A":
                    holding = pair
            for j, img in enumerate(pair):
                img.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick:

    def detail(f, j):
        if not j and f >= 85:
            return "Coda della traversa" if f >= 100 else "Falcata dopo lo stop"
        return next(
            v
            for t, v in [
                (248, "Riposo"),
                (241, "Assestamento"),
                (154, "Ritorno"),
                (98, "Ripresa"),
                (88, "Distacco"),
                (84, "Stop a F84,4"),
                (69, "Carica"),
                (47, "Seconda raschiata"),
            ]
            if f >= t
        )

    paired.publish(
        H / "proof",
        frames,
        "ARIETE    /    Kael",
        ["Camera di studio   ·   3,50 m  ·  F + 0,4", "Muso, gambe e appoggi  ·  F + 0,4"],
        ["Coda della traversa", "Arresto e ritorno"],
        detail,
        (84, 87, 101, 176),
    )
