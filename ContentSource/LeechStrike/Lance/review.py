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
import moderngl as gl

# The preview's Lance is a non-colliding indicator. The proposed edge
# treatment leaves the contact readable when the player crosses the guide.
paired.st.FRAG = paired.st.FRAG.replace(
    "    outColor=vec4(pow",
    """
    if(color.x>2.9){
        float band=color.y>.35?.015:.06;
        float edge=smoothstep(.63,.98,abs(P.z-.45)/band);
        vec3 hue=color.y>.35 ? vec3(1.,.73,.27) : vec3(1.,.29,.10);
        outColor=vec4(hue+vec3(.11)*edge,.13+.47*edge);
        return;
    }
    outColor=vec4(pow""",
)
p = dict(np.load(W / "pair.npz"))


def leech(studio):
    data = (W / "Leech.glb").read_bytes()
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
        joints = array(attrs["JOINTS_0"])
        weights = array(attrs["WEIGHTS_0"])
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
            tint = array(attrs["COLOR_0"])[:, :3]
            color *= tint.mean(0) / (np.iinfo(tint.dtype).max if tint.dtype.kind == "u" else 1)
        tex = studio.white
        if "baseColorTexture" in mat and "TEXCOORD_0" in attrs:
            k = doc["textures"][mat["baseColorTexture"]["index"]]["source"]
            im = Image.open(io.BytesIO(view(doc["images"][k]["bufferView"]))).convert("RGB")
            tex = ctx.texture(im.size, 3, im.tobytes())
            tex.build_mipmaps()
        studio.triangles.append((lit, cast, color.tolist(), tex, None))
    assert cursor == 71501


def component(studio, j):
    ctx = studio.ctx
    pos = p["v" + str(j)] @ studio.convert[:3, :3]
    tri = pos[p["t" + str(j)]]
    norm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    norm /= np.linalg.norm(norm, axis=1)[:, None]
    xyz = tri.reshape(-1, 3)
    weights = np.zeros((len(xyz), 4), "f")
    joints = weights.copy()
    weights[:, 0] = 1
    joints[:, 0] = 29 + j
    vertices = ctx.buffer(
        np.column_stack(
            [xyz, np.repeat(norm, 3, axis=0), np.zeros((len(xyz), 2)), joints, weights]
        ).astype("f")
    )
    lit = ctx.vertex_array(studio.lit, [(vertices, "3f 3f 2f 4f 4f", "pos", "n", "uv", "j", "w")])
    cast = ctx.vertex_array(studio.cast, [(vertices, "3f 20x 4f 4f", "pos", "j", "w")])
    return lit, cast, p["c" + str(j)].tolist(), studio.white, "signal"


quick = "--probe" in sys.argv
frames = range(16, 135)
if "--compose" not in sys.argv:
    studio = paired.Studio(p["names"])
    studio.ctx.enable(gl.BLEND)
    studio.ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    leech(studio)
    studio.names[:12] = ["creature"] * 12
    studio.mesh(W.parent / "Kael.glb")
    tiles = []
    for y in (1, -1, -3, -5, -7):
        for x in (-2, 0, 2):
            studio.mesh(W / "Floor.glb", 34 + len(tiles))
            M = np.eye(4)
            M[:3, 3] = [x, y, -0.18]
            tiles.append(M)
    signals = [component(studio, j) for j in range(4)]
    base = studio.triangles.copy()
    for f in [32, 49, 51, 55, 64, 98] if quick else frames:
        v = p["world"][f]
        player = v[12, 1, 3]
        cameras = [
            ([-0.45, player - 3.5, 1.56], [-0.45, player, 1.19], 9 / 16),
            ([3.65, -2.14, 1.88], [0, -1.69, 0.99], 0.457),
        ]
        for label in "AB":
            if label == "A" or f < 62:
                studio.triangles = base.copy()
                for j in [0] if label == "A" else [3, 1, 2]:
                    if np.linalg.norm(v[29 + j, :3, 1]) < 1.0e-6:
                        continue
                    a, c, color, t, typ = signals[j]
                    if f >= 51:
                        color = [1.6, 0.16, 0.05] if j == 3 else [1.0, 0.22, 0.10]
                    if j in (1, 2):
                        color = [3.0, color[1], color[2]]
                    studio.triangles.append((a, c, color, t, typ))
                pair = studio.render(
                    np.concatenate([v, np.array(tiles)]),
                    cameras,
                    [0, -1.6, 1.0],
                    omit_shadow="signal",
                )
            for j, img in enumerate(pair):
                img.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)
if not quick:

    def detail(f, j):
        return next(
            v
            for t, v in [
                (134, "Nuovo controllo"),
                (80, "Assestamento"),
                (62, "Recupero"),
                (53, "Uscita"),
                (51, "Colpo"),
                (46, "Estensione"),
                (16, "Preavviso"),
            ]
            if f >= t
        )

    paired.publish(
        H / "proof",
        frames,
        "SANGUISUGA    /    Kael",
        ["Camera di studio   ·   3,50 m", "Punta, segnale e appoggio"],
        ["Ingombro Lance", "Raccordo proposto"],
        detail,
        (47, 51, 54, 67),
    )
