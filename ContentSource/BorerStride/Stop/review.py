"""The previously reviewed four GLBs, now in a paired camera."""

from pathlib import Path
import struct, io, json, sys, hashlib
import numpy as np
from PIL import Image

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

p = dict(np.load(W / "pair.npz"))


def borer(studio, poses):
    meta = json.loads((H.parent.parent / "MineBorer/manifest.json").read_text())
    ctx, white, meshes, shader, shadow = (
        studio.ctx,
        studio.white,
        studio.triangles,
        studio.lit,
        studio.cast,
    )
    cursor = 0
    for sourcepart in meta["parts"]:
        if sourcepart["name"] == "Head":
            source = W / "Head.glb"
            digest = "94bc7141588c3a57affcf744ecd6aac080af8c1dad7fa1e41e8a4eff35cfbc54"
        else:
            source = H.parent.parent / "MineBorer" / sourcepart["file"]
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

        f, r, u = sourcepart["pivot_cm"]
        pivot = np.array([-r, -f, u + 148.0]) / 100 @ studio.convert[:3, :3]
        for mesh in doc["meshes"]:
            for pr in mesh["primitives"]:
                attrs = pr["attributes"]
                p = data(attrs["POSITION"]) + pivot
                count = len(p)
                indices = poses["groups"][cursor : cursor + count]
                weights = poses["weights"][cursor : cursor + count]
                cursor += count
                uv = data(attrs["TEXCOORD_0"]) if "TEXCOORD_0" in attrs else np.zeros((count, 2))
                verts = np.column_stack([p, data(attrs["NORMAL"]), uv, indices, weights]).astype(
                    "f"
                )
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
                    (
                        normal,
                        cast,
                        color,
                        tex,
                        None,
                    )
                )
    assert cursor == len(poses["weights"])


quick = "--probe" in sys.argv
frames = range(78, 377)
if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    borer(studio, p)
    studio.names[:17] = ["creature"] * 17
    studio.mesh(W.parent / "Kael.glb")
    tiles = []
    holding = None
    for y in [2, -2, -6, -10]:
        for x in [-4, 0, 4]:
            studio.mesh(W / "Floor.glb", 34 + len(tiles))
            a = np.diag([2.0, 2.0, 1.0, 1.0])
            a[:3, 3] = [x, y, -0.18]
            tiles.append(a)
    for f in [117, 132, 165, 248, 303, 375, 84] if quick else frames:
        for label in "AB":
            if label == "A" and f > 280 and not quick:
                pair = holding
            else:
                center = p[label][f, 0, 1, 3]
                player = p[label][f, 17, 1, 3]
                t = np.clip((f - 126) / 48, 0, 1)
                t = t * t * (3 - 2 * t)
                focus = center - 2.45 * (1 - t)
                cameras = [
                    ([-0.45, player - 3.5, 1.56], [-0.45, player, 1.2], 9 / 16),
                    (
                        [3.65 + 3.75 * t, focus - 0.34 - 0.79 * t, 1.09 + 1.01 * t],
                        [0, focus, 0.90 + 0.49 * t],
                        0.34 + 0.055 * t,
                    ),
                ]
                pair = studio.render(
                    np.concatenate([p[label][f], np.array(tiles)]),
                    cameras,
                    [0, center - 1.6 * (1 - t), 0.79],
                )
                if label == "A" and f == 280:
                    holding = pair
            for j, img in enumerate(pair):
                img.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick:

    def detail(f, j):
        if not j and f == 117:
            return "Centro fermo a F117,659"
        if not j and f >= 118:
            return "Coda della carica" if f < 141 else "Ciclo da 770 cm fermo sul posto"
        return next(
            v
            for t, v in [
                (375, "Riposo"),
                (364, "Assestamento"),
                (246, "Rientro"),
                (238, "Chiusura"),
                (140, "Esposizione"),
                (132, "Apertura"),
                (123, "Distacco"),
                (117, "Contatto a F117,659"),
                (84, "Carica"),
                (78, "Preparazione"),
            ]
            if f >= t
        )

    paired.publish(
        H / "proof",
        frames,
        "PERFORATORE    /    Kael",
        ["Camera di studio   ·   3,50 m  ·  F + 0,659", "Profilo e appoggi  ·  F + 0,659"],
        ["Ciclo completo", "Stop e rientro"],
        detail,
        (117, 120, 150, 305),
    )
