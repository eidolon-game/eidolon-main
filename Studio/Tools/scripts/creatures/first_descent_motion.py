"""Build the First Descent Crawler's in-place animation tracks. Python 3, no DCC."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


ROOT = Path(__file__).resolve().parents[4]
MASTER = ROOT / "ContentSource/FirstDescentRig/SK_CrawlerStrike.glb"
SOURCE_SHA = "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
OUTPUT = ROOT / "ContentSource/FirstDescentMotion/SK_CrawlerMotion.glb"
MANIFEST = OUTPUT.with_name("manifest.json")
# Authoring ticks at 60 Hz. Bake half-ticks to preserve contacts at higher frame rates.
TICKS = 60
SAMPLES = 2
SPEED = 1.8
STRIDE = 16
PIVOT = 120
CLIPS = {"Start": STRIDE, "Walk": STRIDE, "Stop": STRIDE, "TurnPos90": PIVOT, "TurnNeg90": PIVOT}
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x * k for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w - z*v, z*u - x*w, x*v - y*u


def unit(a):
    return mul(a, 1 / math.sqrt(dot(a, a)))


def angle(axis, radians):
    return (*mul(axis, math.sin(radians / 2)), math.cos(radians / 2))


def inv(q):
    return (*mul(q[:3], -1), q[3])


def compose(a, b):
    v = add(cross(a[:3], b[:3]), add(mul(a[:3], b[3]), mul(b[:3], a[3])))
    return (*v, a[3]*b[3] - dot(a[:3], b[:3]))


def rotate(q, v):
    return add(v, mul(cross(q[:3], add(cross(q[:3], v), mul(v, q[3]))), 2))


def align(a, b):
    """Shortest arc between two non-opposite directions."""
    a, b = unit(a), unit(b)
    return unit((*cross(a, b), 1 + dot(a, b)))


def bind_pose(doc):
    pose = {}

    def visit(i, origin, parent):
        node = doc["nodes"][i]
        p = add(origin, rotate(parent, node.get("translation", (0, 0, 0))))
        q = compose(parent, unit(node.get("rotation", (0, 0, 0, 1))))
        pose[node["name"]] = (p, q)
        for child in node.get("children", ()):
            visit(child, p, q)

    visit(doc["scenes"][0]["nodes"][0], (0, 0, 0), (0, 0, 0, 1))
    return pose


def solve_leg(rest, tag, body, origin, target, sole):
    """Two rigid links. Transport the bind knee pole with the hip-to-ankle axis."""
    upper, shin, foot = (part + tag for part in ("upper", "shin", "foot"))
    hip0, u0 = rest[upper]
    knee0, s0 = rest[shin]
    ankle0, f0 = rest[foot]
    a, b = sub(knee0, hip0), sub(ankle0, knee0)
    hip = add(origin, rotate(body, hip0))
    chord, old = sub(target, hip), sub(ankle0, hip0)
    axis, initial = unit(chord), unit(old)
    bend = unit(sub(a, mul(initial, dot(a, initial))))
    pole = rotate(align(old, chord), bend)
    x = (dot(a, a) - dot(b, b) + dot(chord, chord)) / (2 * math.sqrt(dot(chord, chord)))
    if dot(a, a) <= x*x:
        raise ValueError(f"{tag}: ankle out of reach")
    knee = add(hip, add(mul(axis, x), mul(pole, math.sqrt(dot(a, a) - x*x))))
    u = compose(align(a, sub(knee, hip)), u0)
    s = compose(align(b, sub(target, knee)), s0)
    return {
        upper: compose(inv(compose(body, rest["root"][1])), u),
        shin: compose(inv(u), s),
        foot: compose(inv(s), compose(sole, f0)),
    }


def smooth(t):
    t = min(1., max(0., t))
    return t*t*(3 - 2*t)


def heading(clip, t):
    """Ease the first and last 20 ticks, hold 54 degrees/s between them."""
    t = min(PIVOT, max(0., t))
    if t < 20:
        distance = t*t/40
    elif t > PIVOT - 20:
        distance = PIVOT - 20 - (PIVOT - t)**2 / 40
    else:
        distance = t - 10
    sign = 1 if clip == "TurnPos90" else -1
    return sign * math.pi/2 * distance / (PIVOT - 20)


def contact(clip, t, ankle, leg, group):
    # The anchors stay fixed in world space while the actor advances. The
    # half-tick overlap at each end ensures at least three feet bear weight.
    turning = clip.startswith("Turn")
    half = 10 if turning else STRIDE // 2
    step = math.floor((t - group*half) / (2*half)) * 2 + group
    start = step * half
    u = (t - start - .5) / (half - 1)
    w = smooth(u)
    lift = math.sin(math.pi*u)**2 if 0 < u < 1 else 0
    if turning:
        # A stance straddling a clip boundary must meet the neutral attack
        # pose. Interior contacts face the middle of the planted interval.
        def anchor(midpoint):
            if midpoint < half:
                return 0.
            if midpoint > PIVOT - half:
                return heading(clip, PIVOT)
            return heading(clip, midpoint)

        before = anchor(start - half/2)
        after = anchor(start + 1.5*half)
        delta = before + (after - before)*w - heading(clip, t)
        sole = angle(Y, delta)
        return add(rotate(sole, ankle), (0, .051*lift, 0)), sole

    # Stagger the front and rear feet so adjacent claws can pass each other.
    stride = SPEED * STRIDE / TICKS
    offset = .105 * (1 - leg)
    a = offset + stride*(group/2 - .25)
    b = a + stride
    progress = t / STRIDE
    if clip == "Start":
        a, b = 0., b - stride/2
        progress = progress**2 / 2
    elif clip == "Stop":
        b = stride/2
        progress -= progress**2 / 2
    blend = smooth((t - group*half - .5) / (half - 1))
    forward = a + (b - a)*blend - stride*progress
    # A little toe drag in early swing, then clearance before touchdown.
    sole = angle(X, .18 * lift * (1 - 2*w))
    return add(ankle, (0, .074*lift, forward)), sole


def sample(rest, clip, t):
    turning = clip.startswith("Turn")
    half = 10 if turning else STRIDE // 2
    fade_in = smooth(t / half) if turning or clip == "Start" else 1.
    fade_out = smooth((CLIPS[clip] - t) / half) if turning or clip == "Stop" else 1.
    load = fade_in * fade_out
    phase = math.pi*t/half
    # The body settles just after contact. Roll around the thorax rather
    # than the floor, then let the head counter-rotate with a short lag.
    sway = math.sin(phase - .3)
    pulse = math.sin(2*phase - .55)
    roll = .039 * sway * load
    pitch = .018 * pulse * load
    body = compose(angle(Z, roll), angle(X, pitch))
    pivot = (0, .38, 0)
    shift = (-.013 * sway * load, (-.014 - .008*pulse)*load, 0)
    origin = add(shift, sub(pivot, rotate(body, pivot)))
    look = (1 if clip == "TurnPos90" else -1) * .14 if turning else .025 * sway
    head = compose(angle(Y, look * load), angle(Z, -.65 * roll))
    head = compose(head, angle(X, -.021 * math.sin(2*phase - 1.2) * load))
    rotations = {
        "root": compose(body, rest["root"][1]),
        "head": compose(inv(rest["root"][1]), compose(head, rest["head"][1])),
    }
    for side in (-1, 1):
        for leg in range(3):
            tag = f"_{side}_{leg}"
            group = (leg + (side < 0)) % 2
            target, sole = contact(clip, t, rest["foot" + tag][0], leg, group)
            rotations.update(solve_leg(rest, tag, body, origin, target, sole))
    return origin, rotations


def decode(raw):
    magic, version, total, n, kind = struct.unpack_from("<4sIII4s", raw)
    if (magic, version, total, kind) != (b"glTF", 2, len(raw), b"JSON"):
        raise ValueError("Invalid GLB header")
    size, kind = struct.unpack_from("<I4s", raw, 20+n)
    if kind != b"BIN\0" or size != len(raw) - 28 - n:
        raise ValueError("Invalid GLB buffer")
    return json.loads(raw[20:20+n]), bytearray(raw[28+n:])


def encode(doc, data):
    doc["buffers"] = [{"byteLength": len(data)}]
    meta = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    meta += b" " * (-len(meta) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28+len(meta)+len(data), len(meta), b"JSON")
    return header + meta + struct.pack("<I4s", len(data), b"BIN\0") + data


def source():
    raw = MASTER.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError("Unexpected Crawler master")
    return decode(raw)


def build(with_mesh=False):
    doc, data = source()
    if not with_mesh:
        # Keep the original joint indices and inverse bind matrices. Only
        # remove the mesh attachment, never reorient or reparent joints.
        skin = doc["skins"][0]
        acc = doc["accessors"][skin["inverseBindMatrices"]]
        view = doc["bufferViews"][acc["bufferView"]]
        start = view["byteOffset"]
        data = data[start:start+view["byteLength"]]
        skin["inverseBindMatrices"] = acc["bufferView"] = view["byteOffset"] = 0
        doc = {k: doc[k] for k in ("nodes", "scenes", "scene", "skins", "asset")}
        for node in doc["nodes"]:
            node.pop("skin", None)
            node.pop("mesh", None)
        doc.update(accessors=[acc], bufferViews=[view], animations=[])
    doc["asset"].update(generator="EIDOLON first_descent_motion.py", copyright="EIDOLON. All rights reserved.")
    rest = bind_pose(doc)
    node_ids = {node["name"]: i for i, node in enumerate(doc["nodes"])}

    def append(values, kind):
        offset = len(data)
        for value in values:
            # Discard near-zero sine residues at closed poses before float32 conversion.
            if kind != "SCALAR":
                value = tuple(0. if abs(x) < 1e-10 else round(x, 10) for x in value)
            data.extend(struct.pack("<" + "f"*len(value), *value))
        doc["bufferViews"].append({"buffer": 0, "byteOffset": offset, "byteLength": len(data) - offset})
        acc = {"bufferView": len(doc["bufferViews"]) - 1, "componentType": 5126,
               "type": kind, "count": len(values)}
        if kind == "SCALAR":
            acc.update(min=[0], max=[struct.unpack_from("<f", data, len(data) - 4)[0]])
        doc["accessors"].append(acc)
        return len(doc["accessors"]) - 1

    for clip, ticks in CLIPS.items():
        frames = [sample(rest, clip, k/SAMPLES) for k in range(ticks*SAMPLES + 1)]
        times = append([(k/(TICKS*SAMPLES),) for k in range(len(frames))], "SCALAR")
        tracks = {("root", "translation"): [p for p, _ in frames]}
        for name in frames[0][1]:
            values = []
            for _, rotations in frames:
                q = unit(rotations[name])
                if values and dot(values[-1], q) < 0:
                    q = mul(q, -1)
                values.append(q)
            tracks[name, "rotation"] = values
        samplers, channels = [], []
        for (name, path), values in tracks.items():
            output = append(values, "VEC4" if path == "rotation" else "VEC3")
            channels.append({"sampler": len(samplers), "target": {"node": node_ids[name], "path": path}})
            samplers.append({"input": times, "output": output, "interpolation": "LINEAR"})
        doc["animations"].append({"name": "Crawler" + clip, "samplers": samplers, "channels": channels})
    return encode(doc, data)


def manifest(glb):
    return {
        "source": MASTER.relative_to(ROOT).as_posix(),
        "source_commit": "adb3f4ba07edd885ff24a4c2e19faa42d2294117",
        "source_sha256": SOURCE_SHA,
        "rights": "EIDOLON original internal master and derivative. All rights reserved.",
        "file": OUTPUT.name,
        "sha256": hashlib.sha256(glb).hexdigest(),
        "bytes": len(glb),
        "joints": 22,
        "sample_rate_hz": TICKS*SAMPLES,
        "in_place": True,
        "forward": "+Z",
        "up": "+Y",
        "walk_cm_per_s": SPEED*100,
        "walk_cm_per_cycle": round(SPEED*100*STRIDE/TICKS, 6),
        "clips_seconds": {"Crawler" + name: ticks/TICKS for name, ticks in CLIPS.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="regenerate the two public outputs")
    mode.add_argument("--with-mesh", action="store_true", help="stream assembled skinned GLB to binary stdout")
    args = parser.parse_args()
    glb = build()
    metadata = (json.dumps(manifest(glb), indent=2) + "\n").encode()
    if args.write:
        OUTPUT.parent.mkdir(exist_ok=True)
        OUTPUT.write_bytes(glb)
        MANIFEST.write_bytes(metadata)
    elif OUTPUT.read_bytes() != glb or MANIFEST.read_bytes() != metadata:
        raise SystemExit("Crawler motion differs from the generated source")
    if args.with_mesh:
        if sys.stdout.isatty():
            raise SystemExit("Use a binary pipe for --with-mesh")
        sys.stdout.buffer.write(build(with_mesh=True))
    else:
        print(OUTPUT.name, len(glb), hashlib.sha256(glb).hexdigest())


if __name__ == "__main__":
    main()
