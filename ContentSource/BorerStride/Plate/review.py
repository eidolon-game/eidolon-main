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
    updated = []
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
                delta = poses["delta"][cursor - count : cursor] @ studio.convert[:3, :3]
                if np.any(delta):
                    # Normal transport through the depth-dependent shape before linear skinning.
                    z = np.clip((p[:, 1:2] - 1.12) / 0.65, 0, 1)
                    slope = np.divide(
                        delta * (6 * (1 - z) / 0.65),
                        z * (3 - 2 * z),
                        out=np.zeros_like(delta),
                        where=z > 0,
                    )
                    updated.append((v, verts.copy(), delta, slope))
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
    assert cursor == len(poses["weights"]) and updated

    def morph(weight):
        for v, base, delta, slope in updated:
            data = base.copy()
            data[:, :3] += delta * weight
            data[:, 4] -= weight * (slope * base[:, 3:6]).sum(1) / (1 + weight * slope[:, 1])
            data[:, 3:6] /= np.maximum(1e-8, np.linalg.norm(data[:, 3:6], axis=1, keepdims=True))
            v.write(data.tobytes())

    return morph


assert str(p["sha"]) == hashlib.sha256((H / "studio.blend").read_bytes()).hexdigest()
counts = json.loads((W / "film.json").read_text())
assert counts["source"] == str(p["sha"])
frames = range(166)


def moment(f):
    return 45 + 2 * f


def views(M):
    player = M[17, 1, 3]
    focus = (M[1] @ np.array([-0.735, 0.896, 1.765, 1.0]))[:3]
    return [
        ([-0.45, player - 3.5, 1.56], [-0.45, player, 1.2], 9 / 16),
        (focus + [-1.68, -0.46, -0.13], focus, 0.265),
    ]


def render():
    paired.st.FRAG = paired.st.FRAG.replace(
        "radiance*=1.-", "radiance+=(.11*base+vec3(.055,.058,.062))*max(0.,dot(n,v)); radiance*=1.-"
    )
    studio = paired.Studio(p["names"])
    morph = borer(studio, p)
    studio.names[:17] = ["creature"] * 17
    studio.mesh(W.parent / "Kael.glb")
    tiles = []
    for y in [2, -2, -6, -10]:
        for x in [-4, 0, 4]:
            studio.mesh(W / "Floor.glb", 34 + len(tiles))
            tile = np.diag([2.0, 2.0, 1.0, 1.0])
            tile[:3, 3] = [x, y, -0.18]
            tiles.append(tile)
    import shutil

    for f in [17, 36, 45, 51, 101, 142] if "--probe" in sys.argv else frames:
        i = moment(f)
        M = p["Passo"][i]
        value = float(p["mixPasso"][i])
        for side in "AB":
            if side == "B" and value == 0.0:
                for j in (0, 1):
                    shutil.copyfile(W / f"A{j}_{f}.png", W / f"B{j}_{f}.png")
                continue
            morph(value if side == "B" else 0)
            for j, image in enumerate(
                studio.render(np.concatenate([M, tiles]), views(M), [0, M[0, 1, 3] + 0.36, 1.36])
            ):
                if j:
                    count = counts["result"][f][int(side == "B")]
                    d = paired.ImageDraw.Draw(image)
                    st = paired.st
                    d.rounded_rectangle((183, 595, 617, 646), 9, fill=st.NAVY)
                    st.caption(
                        d,
                        400,
                        620,
                        f"Incroci tra triangoli     {count}",
                        22,
                        st.GOLD if count else st.TEAL,
                        "Semibold",
                        "mm",
                    )
                image.save(W / f"{side}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


def caption(f, j):
    i = moment(f)
    phase = next(
        v
        for t, v in [
            (375, "Riposo"),
            (364, "Assestamento"),
            (246, "Rientro"),
            (238, "Chiusura"),
            (140, "Esposizione"),
            (132, "Apertura"),
            (121, "Distacco"),
            (117, "Contatto"),
            (84, "Carica"),
            (40, "Preparazione"),
        ]
        if i >= t
    )
    return (
        f"F {i},659    /    {phase}    /    Correzione {round(100 * p['mixPasso'][i]) if j else 0}%"
    )


if "--compose" not in sys.argv:
    render()
if "--probe" not in sys.argv:
    paired.publish(
        H / "proof",
        frames,
        "PERFORATORE    /    Dorso",
        ["Camera di studio   ·   3,50 m", "Bordo destro e zampa"],
        ["Articolazione precedente", "Rientro del muscolo"],
        caption,
        (36, 45, 51, 101),
        rate=30,
    )
