"""J, K, L in editorial order. One pair of films, 180 frames per interaction."""

import hashlib, sys, shutil, ast, json
from pathlib import Path
import numpy as np
from PIL import ImageDraw

W = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parent
sys.path.insert(0, str(W))
import paired

p = dict(np.load(W / "pair.npz"))
frames = range(792)
quick = "--probe" in sys.argv


# The boxes are shared between the ray-cast mesh and the review scenery.
# Read just those two pure functions without loading Blender into the renderer.
def load_function(path, name):
    tree = ast.parse(path.read_text())
    (fn,) = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    scope = {"np": np}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(path), "exec"), scope)
    return scope[name]


boxes = load_function(H.parent / "Dormitory/review.py", "blocks")
supports = load_function(H / "build.py", "furniture")
PROPS = ["Drawing", "Clothes", "Record"]
TITLE = "KAEL    /    Casa Veyr"
VIEWS = ["Camera a spalla e ispezione 50 mm", "Postura e bersaglio"]
SHOTS = [
    ("Centro", "J   Disegno", (-0.384, 0.002, 0.804), (-0.84, -1.04, 1.56), 148),
    ("K", "K   Polsino", (0.069, -0.888, 0.550), (1.2, -0.76, 1.56), -94),
    ("L", "L   Registro", (0.504, -0.062, 0.833), (0.91, -1.03, 1.56), -149),
    ("J_Esci", "J   Interruzione", (-0.384, 0.002, 0.804), (-0.84, -1.04, 1.56), 150),
    ("K_Esci", "K   Interruzione", (0.069, -0.888, 0.550), (1.2, -0.76, 1.56), -107),
    ("L_Esci", "L   Interruzione", (0.504, -0.062, 0.833), (0.91, -1.03, 1.56), -151),
]
MOMENTS = (79, 259, 453, 730)


def index(i):
    if i < 540:
        return divmod(i, 180)
    k, t = divmod(i - 540, 84)
    return 3 + k, t + 57


def cameras(x, y, t, k, mode):
    _, _, point, art, a = SHOTS[k]
    front = np.array([np.sin(np.radians(a)), -np.cos(np.radians(a)), 0])
    right = np.cross(front, [0, 0, 1.0])
    center = np.array([x, y, 1.56]) + 0.45 * right
    if 57 <= t <= 104:
        u = 0.15 if mode == "B" else 0
        shoulder = ((1 - u) * np.array(art) + u * np.array(point), point, 0.36 * 664 / 800)
    else:
        shoulder = (center - 3.5 * front, center - [0, 0, 0.70], 664 / 800)
    # Profile on the clear side of the table. Preserve the line between Kael and the object.
    sign = [1, 1, -1][k % 3]
    actor = np.array([x, y, 0.0])
    detail = (
        actor + 0.59 * front + 1.53 * right * sign + [0, 0, 1.85],
        actor + 0.56 * front + [0, 0, 1.17 if k % 3 != 1 else 1.07],
        0.52 if k % 3 != 1 else 0.605,
    )
    return [shoulder, detail]


def scenery(studio):
    parts = supports()
    floor = [((0, 3.8 - i * 0.246, -0.05), (14, 0.245, 0.1)) for i in range(46)]
    for i in range(3):
        parts.append(((0.17 + 0.017 * i, 0.083 + 0.008 * i, 0.04 + 0.006 * i), floor[i::3]))
    walls = [((0, 3.8, 1.75), (14, 0.15, 3.5))]
    pillars = [((x, 3.68, 1.75), (0.2, 0.2, 3.5)) for x in range(-6, 7, 2)]
    walls.extend([((0, -7.2, 1.75), (14, 0.15, 3.5)), ((0, -1.7, 3.55), (14, 11, 0.10))])
    pillars.extend([((x, -7.09, 1.75), (0.2, 0.2, 3.5)) for x in range(-6, 7, 2)])
    for sign in (-1, 1):
        walls.append(((sign * 6.89, -1.5, 1.75), (0.15, 12, 3.5)))
        pillars.extend([((sign * 6.78, y, 1.75), (0.2, 0.2, 3.5)) for y in range(-6, 7, 2)])
    parts.extend([((0.31, 0.244, 0.184), walls), ((0.086, 0.041, 0.025), pillars)])
    boxes(studio, 20, parts)


paired.st.FRAG = paired.st.FRAG.replace(
    "radiance*=1.-.27*exp(-P.z*9.);",
    """
    radiance*=vec3(.76,.71,.64);
    if(P.z<.001 || (P.z<=.8001 && P.z>.7999) || abs(P.x)>6.60 || P.y>3.44 || P.y<-6.9) {
        float grain=sin(49.*P.y+sin(7.*P.x)+1.2*sin(9.*P.z+3.*P.x));
        radiance*=.68+.06*grain+.03*sin(5.*grain+24.*P.z);
    }
    radiance*=.67+.36*exp(-.094*dot(P.xy,P.xy));
    radiance*=1.-.27*exp(-P.z*9.);
    """,
)


def render():
    studio = paired.Studio(p["names"])
    studio.mesh(W.parent / "Kael.glb")
    for i, name in enumerate(PROPS):
        studio.mesh(W / (name + ".glb"), 17 + i)
    scenery(studio)
    cache = {}
    picks = frames[540:] if "--exits" in sys.argv else frames
    for idx in [559, 646, 730] if quick else picks:
        k, t = index(idx)
        case = SHOTS[k][0]
        x, y, _ = p["B" + case + "Path"][t, :3, 3]
        for mode in "AB":
            cams = cameras(x, y, t, k, mode)
            M = p[mode + case][t]
            if abs(M - p["A" + case][t]).max() < 1e-6:
                M = p["A" + case][t]
            if abs(M - p["A" + case][45]).max() < 1e-6:
                M = p["A" + case][45]
            transforms = np.concatenate([M, np.stack([p[n] for n in PROPS] + [np.eye(4)])])
            key = hashlib.sha256(transforms.astype("f").tobytes() + repr(cams).encode()).digest()
            if key in cache:
                other, cached = cache[key]
                for j in (0, 1):
                    shutil.copyfile(W / f"{other}{j}_{cached}.png", W / f"{mode}{j}_{idx}.png")
                continue
            cache[key] = mode, idx
            for j, image in enumerate(
                studio.render(transforms, cams, [0, -0.55, 0.76], omit_shadow=20)
            ):
                if j == 0:
                    d = ImageDraw.Draw(image)
                    for y0, y1 in [(0, 106), (557, 663)]:
                        d.rectangle((0, y0, 799, y1), fill=paired.st.NAVY)
                image.save(W / f"{mode}{j}_{idx}.png", compress_level=1)
        if idx % 15 == 0:
            print(idx, flush=True)


proof = (
    json.loads((H / "proof/checks.json").read_text())["reading"]
    if "--compose" in sys.argv or not quick and "--exits" not in sys.argv
    else {}
)


def detail(i, j):
    k, t = index(i)
    case, title = SHOTS[k][:2]
    phase = next(
        v for f, v in [(137, "Uscita"), (105, "Risposta"), (57, "Esame"), (0, "Ingresso")] if t >= f
    )
    if k >= 3:
        if t <= 104:
            marked = proof["AB"[j] + case][("0.0", "0.15")[j]]
            blocked = sum(1 for m in marked["miss"] if m[0] == t)
            return title + "    /    " + ("Volto sull’asse" if blocked else "Mire libere")
        return title + "    /    " + ("Esame" if t < 94 else "Rilascio" if t < 106 else "Uscita")
    err = p["AB"[j] + case + "Err"][t]
    return (
        title
        + "    /    "
        + phase
        + (("    ·    %.1f°" % err).replace(".", ",") if 57 <= t < 137 else "")
    )


if "--compose" not in sys.argv:
    render()
if not quick and "--exits" not in sys.argv:
    paired.publish(
        H / "proof",
        frames,
        TITLE,
        VIEWS,
        ["Attesa fissa", "Lettura e ritorno"],
        detail,
        MOMENTS,
        rate=30,
    )
