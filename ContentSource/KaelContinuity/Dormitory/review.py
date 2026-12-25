"""Reproject the paired, checked transforms in a field camera and a detail view."""

from pathlib import Path
import numpy as np
from PIL import ImageDraw
import sys, shutil, hashlib

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

p = dict(np.load(W / "pair.npz"))
frames = range(len(p["BCentro"]))
quick = "--probe" in sys.argv

PROPS = ["Right", "Left", "Lamp"]
VIEWS = ["Camera a spalla   ·   90°", "Lume e cuscino inferiore"]
TITLE = "KAEL    /    La cuccetta"
BEATS = [
    (0, "Corsia"),
    (45, "Sorvegliante"),
    (68, "Lume"),
    (84, "Cuscino"),
    (112, "Recluta"),
    (143, "Stivali"),
    (155, "Lyra"),
    (180, "Annulla"),
]
MOMENTS = (60, 76, 98, 122)


def cameras(x, y, f):
    return [
        ([x + 0.45, y - 3.5, 1.56], [x + 0.45, y + 0.99, 1.06], 664 / 800),
        (
            [x + 0.32, y - 1.64, 1.57],
            [x + 0.75, y + 0.44, 1.14],
            0.485,
        ),
    ]


# Only the studio lighting is adapted. Add a constant warm source by the real diffuser.
paired.st.FRAG = paired.st.FRAG.replace(
    "radiance*=1.-.27*exp(-P.z*9.);",
    """
    radiance*=vec3(.23,.32,.49);
    if(P.z<.001 || P.y>=3.02 || abs(P.x)>3.10) {
        float grain=sin(98.*P.x+3.*sin(4.5*P.z)+sin(18.*P.y));
        radiance*=.87+.09*grain+.03*sin(5.*grain+32.*P.z);
    }
    vec3 wick=vec3(1.87,2.83,1.23)-P;
    float intensity=max(.0,dot(n,normalize(wick)))/(.14+dot(wick,wick));
    radiance+=base*vec3(2.6,1.14,.36)*intensity;
    if(abs(P.x-1.87)<.066 && P.z>1.167 && P.z<1.292 && P.y>2.86 && P.y<3.0)
       radiance+=vec3(1.91,.73,.11);
    radiance*=1.-.27*exp(-P.z*9.);
    """,
)


def blocks(studio, slot, groups):
    """Review-only scenery. Unskinned triangles with Blender to glTF conversion."""
    I = np.eye(3)
    for color, parts in groups:
        vertices = []
        for origin, dim in parts:
            for i in range(3):
                u, v = (i + 1) % 3, (i + 2) % 3
                for sign in (-1, 1):
                    norm = sign * I[i]
                    for s, t in [(1, 1), (-1, 1), (-1, -1), (-1, -1), (1, -1), (1, 1)]:
                        p = np.asarray(origin) + 0.5 * np.asarray(dim) * (
                            norm + sign * s * I[u] + t * I[v]
                        )
                        vertices.append(
                            [
                                *(p @ studio.convert[:3, :3]),
                                *(norm @ studio.convert[:3, :3]),
                                0,
                                0,
                                slot,
                                0,
                                0,
                                0,
                                1,
                                0,
                                0,
                                0,
                            ]
                        )
        verts = studio.ctx.buffer(np.asarray(vertices, "f").tobytes())
        lit = studio.ctx.vertex_array(
            studio.lit, [(verts, "3f 3f 2f 4f 4f", "pos", "n", "uv", "j", "w")]
        )
        shadow = studio.ctx.vertex_array(studio.cast, [(verts, "3f 20x 4f 4f", "pos", "j", "w")])
        studio.triangles.append((lit, shadow, color, studio.white, slot))


def room(studio, slot):
    # Axes of the back wall and the lamp carrier from the temporary set of #152.
    beams = [
        ((x, 3.19, 1.64), (0.207, 0.18, 3.28)) for x in (-3.13, -1.87, -0.78, 0.78, 1.87, 3.13)
    ]
    beams.extend([((0, 3.095, z), (6.6, 0.142, 0.125)) for z in (0.09, 0.814, 2.59)])
    boards = [((i * 0.18, 3.206, 0.42), (0.178, 0.1, 0.79)) for i in range(-18, 19)]
    lime = [((0, 3.34, 1.64), (7, 0.16, 3.28))]
    lime.append(((0, 0, 3.3), (7, 10, 0.12)))
    beams.extend([((0, y, 3.04), (6.69, 0.2, 0.29)) for y in (-1.6, 0.57, 2.79)])
    for x in (-3.38, 3.38):
        lime.append(((x, 0, 1.64), (0.16, 12, 3.28)))
        beams.extend([((x * 0.958, 0, z), (0.14, 10, 0.12)) for z in (0.1, 0.84, 2.52)])
        beams.extend([((x * 0.96, y, 1.64), (0.23, 0.18, 3.28)) for y in (-1.9, 0.45, 3.05)])
    groups = [
        ((0.26, 0.224, 0.19), lime),
        ((0.086, 0.041, 0.025), beams),
        ((0.125, 0.066, 0.035), boards),
    ]
    for k in range(4):
        groups.append(
            (
                (0.115 + 0.008 * k, 0.063 + 0.005 * k, 0.036 + 0.003 * k),
                [((0, 3.28 - i * 0.235, -0.05), (7, 0.233, 0.1)) for i in range(k, 32, 4)],
            )
        )
    blocks(studio, slot, groups)


def render():
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    for i, name in enumerate(PROPS):
        studio.mesh(W / (name + ".glb"), 17 + i)
    floor = np.eye(4)[None]
    room(studio, 17 + len(PROPS))
    cache = {}
    for f in (0, 76, 98, 217) if quick else frames:
        x, y, _ = p["BCentroPath"][f, :3, 3]
        cams = cameras(x, y, f)
        for label in "AB":
            M = p[label + "Centro"][f]
            # Constant pose, same camera. Ignore sub-micrometre evaluation jitter.
            fixed = p["ACentro"][45]
            if abs(M - fixed).max() < 1e-6 and np.array_equal(
                p["BCentroPath"][45], p["BCentroPath"][f]
            ):
                M = fixed
            if (
                label == "B"
                and abs(p["ACentro"][f] - M).max() < 1e-6
                and abs(M - fixed).max() >= 1e-6
            ):
                M = p["ACentro"][f]
            transforms = np.concatenate([M, np.stack([p[n] for n in PROPS]), floor])
            key = hashlib.sha256(transforms.astype("f").tobytes() + repr(cams).encode()).digest()
            if key in cache:
                other, index = cache[key]
                for j in (0, 1):
                    shutil.copyfile(W / f"{other}{j}_{index}.png", W / f"{label}{j}_{f}.png")
                continue
            cache[key] = label, f
            for j, image in enumerate(
                studio.render(transforms, cams, [1.32, 1.58, 0.78], omit_shadow=20)
            ):
                if j == 0:
                    d = ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                image.save(W / f"{label}{j}_{f}.png", compress_level=1)
        if f % 15 == 0:
            print(f, flush=True)


def detail(f, j):
    phase = next(v for t, v in reversed(BEATS) if f >= t)
    err = p["AB"[j] + "CentroErr"][f]
    return (
        phase + ("   /   scarto dal centro occhi %.1f°" % err).replace(".", ",")
        if 45 <= f < 180
        else phase
    )


if "--compose" not in sys.argv:
    render()
if not quick:
    paired.publish(
        H / "proof",
        frames,
        TITLE,
        VIEWS,
        ["Attesa fissa", "Lume e cuccetta"],
        detail,
        MOMENTS,
        rate=30,
    )
