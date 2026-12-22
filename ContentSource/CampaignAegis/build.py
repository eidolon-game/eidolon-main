"""Aegis civic pass, centimetres. XZ face towards -Y. No lettering or socket."""

import json
import math
import sys
from hashlib import sha256
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "CampaignNoahSword"))
from inspect_asset import inspect
from workshop import RIGHTS, deliver, start, surface, sweep, turn

NAME = "SM_AegisSeal"
ID = "equipment_prop_sigil_aegis"
PIVOT = "Centre of the octagonal blank, display face -Y in Blender"
OLD = "364bb6f61ae06432a77048e37cbff928497fd51543e26f6729f5dce3fce81663"
FAMILIES = ["CastBronze", "RaisedBrass", "ColdEnamel", "Electrum"]


def reference(path):
    assert sha256(path.read_bytes()).hexdigest() == OLD
    lines = [x.split() for x in path.read_text().splitlines() if x.strip()]
    verts = [tuple(map(float, x[1:])) for x in lines if x[0] == "v"]
    faces = [tuple(int(i) - 1 for i in x[1:]) for x in lines if x[0] == "f"]
    assert len(verts) == 16 and len(faces) == 10
    start()
    mesh = bpy.data.meshes.new("Aegis archive")
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new("Aegis archive", mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.export_scene.gltf(
        filepath=str(ROOT / "proof/blockout.glb"),
        export_format="GLB",
        export_animations=False,
        export_copyright=RIGHTS,
    )


def softened(pts, trim=0.05):
    pts = [Vector(p) for p in pts]
    result = []
    for i, p in enumerate(pts):
        a, b = (
            (q - p).normalized() * min(trim, (q - p).length * 0.25)
            for q in (pts[i - 1], pts[(i + 1) % len(pts)])
        )
        result.extend([p + a, p + 0.23 * (a + b), p + b])
    return result


def plate(label, m, path, profile, wrap=False, centre=(0, 0), shift=(0, 0), smooth=True):
    rings = []
    for s, h in profile:
        rings.append(
            [
                (
                    centre[0] + s * (x - centre[0]) + shift[0],
                    -h,
                    centre[1] + s * (z - centre[1]) + shift[1],
                )
                for x, z in path
            ]
        )
    return sweep(label, m, rings, wrap=wrap, smooth=smooth)


def octagon():
    a = [(math.cos(i * math.tau / 8), math.sin(i * math.tau / 8)) for i in range(8)]
    pts = softened(a, 0.019)
    reach = max(x for x, z in pts)
    return [(x / reach, z / reach) for x, z in pts]


def inset(label, m, path, lower, upper, bevel, **kw):
    return plate(
        label,
        m,
        path,
        [
            (1 - bevel, lower),
            (1, lower + 0.18 * (upper - lower)),
            (1, upper - 0.39 * (upper - lower)),
            (1 - bevel * 0.42, upper - 0.1 * (upper - lower)),
            (1 - bevel, upper),
        ],
        **kw,
    )


def fillet(label, m, path, r, w, h, d):
    plate(
        label,
        m,
        path,
        [
            (r + w * 0.75, h - d * 0.42),
            (r + w, h),
            (r + w * 0.8, h + d * 0.54),
            (r + w * 0.42, h + d * 0.9),
            (r, h + d),
            (r - w * 0.75, h + d * 0.72),
            (r - w, h),
            (r - w * 0.76, h - d * 0.48),
        ],
        True,
    )


def pin(name, m, r, x, z, h, depth):
    turn(
        name,
        m,
        [
            (r * 0.88, h - 0.027),
            (r, h + 0.012),
            (r * 0.87, h + depth * 0.57),
            (r * 0.56, h + depth * 0.92),
            (r * 0.24, h + depth),
        ],
        n=12,
        origin=(x, 0, z),
        wall=True,
    )


def chase(bronze, brass, enamel, silver):
    outer = octagon()
    plate(
        "Hammered octagonal body",
        bronze,
        outer,
        [
            (3.67, -1.035),
            (3.862, -1.009),
            (3.955, -0.94),
            (4, -0.823),
            (4, -0.67),
            (3.96, -0.63),
            (3.913, -0.59),
            (3.913, 0.52),
            (3.977, 0.57),
            (4, 0.643),
            (4, 0.716),
            (3.98, 0.792),
            (3.895, 0.856),
            (3.72, 0.922),
            (3.60, 0.923),
            (3.57, 0.905),
            (3.515, 0.838),
            (3.41, 0.812),
            (3.26, 0.81),
        ],
    )
    for i in (-1, 1):
        fillet("Gripping rail " + str(i), brass, outer, 3.913, 0.051, i * 0.313, 0.067)
    fillet("Front arris", brass, outer, 3.748, 0.058, 0.92, 0.048)
    fillet("Inner arris", brass, outer, 3.372, 0.062, 0.815, 0.064)
    # Diamond punch marks sit on each flat, avoiding the two bevels.
    for i in range(8):
        a = i * math.tau / 8
        x, z = math.cos(a), math.sin(a)
        pin("Corner stud " + str(i), silver, 0.103, 3.604 * x, 3.604 * z, 0.909, 0.087)
        b = a + math.pi / 8
        c, s = math.cos(b), math.sin(b)
        for j in range(-4, 5):
            long = 0.156 if j == 0 else 0.084
            shape = [
                (3.289 + u, j * 0.253 + v)
                for u, v in [(0, long), (0.061, 0), (0, -long), (-0.061, 0)]
            ]
            outline = [(c * u - s * v, s * u + c * v) for u, v in shape]
            plate(
                f"Stamped edge {i}.{j}",
                brass if j % 2 == 0 else bronze,
                outline,
                [(1, 0.842), (1, 0.917), (0.22, 0.969)],
                centre=(3.289 * c - j * 0.253 * s, 3.289 * s + j * 0.253 * c),
                smooth=False,
            )
    inset("Dark vitreous field", enamel, outer, 0.78, 0.853, 0.026)
    # Scale the central field inside the two chased rails.
    field = bpy.data.objects["Dark vitreous field"]
    for v in field.data.vertices:
        v.co.x *= 3.288
        v.co.z *= 3.288
    fillet("Enamel perimeter", brass, outer, 3.074, 0.03, 0.852, 0.026)
    shield = softened(
        [
            (0, 2.77),
            (1.05, 2.35),
            (2.34, 1.94),
            (2.25, 0.4),
            (2.06, -0.70),
            (1.72, -1.42),
            (0.96, -2.14),
            (0, -2.81),
            (-0.96, -2.14),
            (-1.72, -1.42),
            (-2.06, -0.70),
            (-2.25, 0.4),
            (-2.34, 1.94),
            (-1.05, 2.35),
        ],
        0.12,
    )
    inset("Shield web", bronze, shield, 0.84, 0.937, 0.039)
    plate(
        "Burnished shield rim",
        brass,
        shield,
        [
            (1, 0.885),
            (1, 0.944),
            (0.988, 1.006),
            (0.965, 1.036),
            (0.91, 1.037),
            (0.889, 0.992),
            (0.886, 0.91),
        ],
        True,
    )
    plate("Inner enamel", enamel, shield, [(0.88, 0.925), (0.871, 0.964), (0.853, 0.974)])
    fillet("Fine key line", silver, shield, 0.804, 0.009, 0.973, 0.024)
    for sign in (-1, 1):
        pin("Shield pin " + str(sign), silver, 0.102, 2.08 * sign, 1.749, 1.016, 0.109)
        # Three leaves on each side, raised at the fold and at the fore-edge.
        for j in range(3):
            leaf = [
                (0.103, -1.017),
                (0.473, -0.83),
                (0.97, -0.711),
                (1.456, -0.66),
                (1.49, 0.806),
                (1.15, 0.85),
                (0.858, 0.831),
                (0.51, 0.759),
                (0.1, 0.57),
            ]
            h = 0.993 + j * 0.06
            pts = softened([(sign * (x - 0.058 * j), y + 0.123 * j) for x, y in leaf], 0.055)
            inset(
                f"Register leaf {sign} / {j}",
                [brass, bronze, silver][j],
                pts,
                h - 0.034,
                h + 0.045,
                0.045,
                centre=(sign * (0.79 - 0.058 * j), 0.123 * j),
            )
        for j in range(3):
            # Curved ruled grooves, no written text.
            x0, x1 = 0.27, 1.18 - 0.112 * j
            z = 0.51 - 0.248 * j
            line = [
                (x0, z),
                (0.64, z + 0.11),
                (x1, z + 0.143),
                (x1, z + 0.189),
                (0.64, z + 0.157),
                (x0, z + 0.041),
            ]
            plate(
                f"Rule {sign}.{j}",
                bronze,
                [(sign * x, y) for x, y in line],
                [(1, 1.139), (1, 1.17)],
                centre=(sign * 0.58, z + 0.113),
                smooth=False,
            )
    spine = softened(
        [(0, 1.375), (0.107, 1.137), (0.095, -1.11), (0, -1.446), (-0.095, -1.11), (-0.107, 1.137)],
        0.055,
    )
    inset("Register spine", brass, spine, 0.951, 1.25, 0.19)
    # Reverse is blind, with a matching grip and a rolled outer edge.
    plate(
        "Reverse step",
        bronze,
        outer,
        [
            (3.63, -1.022),
            (3.628, -1.139),
            (3.585, -1.22),
            (3.49, -1.25),
            (3.312, -1.25),
            (3.25, -1.218),
            (3.211, -1.061),
            (3.203, -1.019),
        ],
        True,
    )
    fillet("Back bead", brass, outer, 2.88, 0.058, -1.029, -0.055)
    plate(
        "Impressed shield",
        bronze,
        shield,
        [(0.95, -1.026), (0.943, -1.097), (0.91, -1.118), (0.865, -1.09), (0.859, -1.023)],
        True,
    )
    for j in range(8):
        a = j * math.tau / 8
        pin(
            "Back pin " + str(j),
            bronze,
            0.09,
            3.052 * math.cos(a),
            3.052 * math.sin(a),
            -1.044,
            -0.082,
        )


if __name__ == "__main__":
    if "--check" not in sys.argv:
        reference(Path(sys.argv[-1]))
        start()
        chase(*[surface(ROOT, n) for n in FAMILIES])
        proxy = turn("Octagonal grip", None, [(4, -1.25), (4, 1.25)], n=8, wall=True, smooth=False)
        deliver(ROOT, NAME, ID, [proxy])
    inspect(ROOT, NAME, ID, FAMILIES, 1, (8, 2.5, 8), PIVOT)
    manifest = ROOT / "manifest.json"
    data = json.loads(manifest.read_text())
    data["reference"] = {
        "license": RIGHTS,
        "author": "EIDOLON",
        "origin": "https://github.com/eidolon-game/eidolon-game/blob/453294297bfd646a831ae6365e98e3a8ca62c1d4/Content/Eidolon/Equipment/Prototypes/equipment_prop_sigil_aegis.obj",
        "blob": "a33263f4196dc0468bd3b91577e19b6bd275f310",
        "obj_sha256": OLD,
        "glb_sha256": sha256((ROOT / "proof/blockout.glb").read_bytes()).hexdigest(),
    }
    manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
