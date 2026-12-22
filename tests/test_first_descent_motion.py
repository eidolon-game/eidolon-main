"""Read back the delivered Crawler clips. No Blender, UE, NumPy or writes."""
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Studio/Tools/scripts/creatures"))
import first_descent_motion as motion


def rows(model, index):
    doc, data = model
    a = doc["accessors"][index]
    v = doc["bufferViews"][a["bufferView"]]
    size = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    fmt = "<" + str(size) + {5121: "B", 5126: "f"}[a["componentType"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = v.get("byteStride", struct.calcsize(fmt))
    return [struct.unpack_from(fmt, data, start + k*stride) for k in range(a["count"])]


def tracks(model, clip):
    return {(c["target"]["node"], c["target"]["path"]):
            rows(model, clip["samplers"][c["sampler"]]["output"]) for c in clip["channels"]}


def transform(m, p):
    x, y, z = p
    return tuple(a*x + b*y + c*z + d for a, b, c, d in m)


def matrices(doc, curves, half_sample):
    """Independent affine FK including bind scales, halfway slerp for unit quaternions."""
    frame, halfway = divmod(half_sample, 2)
    result = {}

    def visit(i, parent):
        def read(prop, default):
            values = curves.get((i, prop))
            if values is None:
                return node.get(prop, default)
            if not halfway:
                return values[frame]
            return tuple((a+b)*.5 for a, b in zip(values[frame], values[frame+1]))

        node = doc["nodes"][i]
        q = read("rotation", (0, 0, 0, 1))
        x, y, z, w = (a/math.hypot(*q) for a in q)
        sx, sy, sz = read("scale", (1, 1, 1))
        pos = transform(parent, read("translation", (0, 0, 0)))
        m = [(sx*(a*(1-2*y*y-2*z*z) + b*2*(x*y+z*w) + c*2*(x*z-y*w)),
              sy*(a*2*(x*y-z*w) + b*(1-2*x*x-2*z*z) + c*2*(y*z+x*w)),
              sz*(a*2*(x*z+y*w) + b*2*(y*z-x*w) + c*(1-2*x*x-2*y*y)), t)
             for (a, b, c, _), t in zip(parent, pos)]
        result[node["name"]] = m
        for child in node.get("children", ()):
            visit(child, m)

    visit(doc["scenes"][0]["nodes"][0], [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0)])
    return result


def toe_points(master):
    """Two low vertices per foot, front and rear, in joint-local coordinates."""
    doc, _ = master
    skin = doc["skins"][0]
    bind = rows(master, skin["inverseBindMatrices"])
    points = {}
    for p in doc["meshes"][0]["primitives"]:
        fields = [rows(master, p["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")]
        for pos, joints, weights in zip(*fields):
            if pos[1] > .003:
                continue
            j = joints[weights.index(1.)]
            name = doc["nodes"][skin["joints"][j]]["name"]
            m = [bind[j][i::4] for i in range(3)]
            points.setdefault(name, []).append((pos[2], transform(m, pos)))
    return {name: (min(p)[1], max(p)[1]) for name, p in points.items()}


def actor(clip, t):
    """Apply motion outside the rig, in meters and radians about glTF +Y."""
    if clip == "CrawlerStart":
        return .24*t*t, 0.
    if clip == "CrawlerWalk":
        return .48*t, 0.
    if clip == "CrawlerStop":
        return .24*(2*t - t*t), 0.
    yaw = 3.6*t*t if t < 1/6 else 1 - 3.6*(1-t)**2 if t > 5/6 else 1.2*t - .1
    return 0., math.copysign(math.pi/2, 1 if clip == "CrawlerTurnPos90" else -1) * yaw


def evaluate(model, clip, feet):
    name = clip["name"]
    turn = name.startswith("CrawlerTurn")
    length = 480 if turn else 64  # intervals at 240 Hz
    half = 40 if turn else 32
    curves = tracks(model, clip)
    anchors, heights, lifts = {}, [], {}
    drift, margin = 0., math.inf
    for i in range(length + 1):
        m = matrices(model[0], curves, i)
        forward, yaw = actor(name, i/length)
        heights.append(m["root"][1][3])
        support = []
        for foot, local in feet.items():
            _, side, leg = foot.split("_")
            group = (int(leg) + (side == "-1")) % 2
            phase = (i - group*half) % (half*2)
            planted = not 2 < phase < half - 2
            contact = []
            for p in local:
                x, y, z = transform(m[foot], p)
                contact.append((math.cos(yaw)*x + math.sin(yaw)*z, y,
                                forward + math.cos(yaw)*z - math.sin(yaw)*x))
            low = min(p[1] for p in contact)
            if low < -.0005:
                raise ValueError(f"{name} {foot} penetrates floor at {i}/240 s")
            if planted:
                support.append((m[foot][0][3], m[foot][2][3]))
                if low > .0035:
                    raise ValueError(f"{name} {foot} loses support at {i}/240 s")
                previous = anchors.setdefault(foot, contact)
                drift = max(drift, *(math.dist(a, b) for a, b in zip(previous, contact)))
            else:
                anchors.pop(foot, None)
                key = (foot, i // half)
                lifts[key] = max(lifts.get(key, 0), low)
        if len(support) < 3:
            raise ValueError("Missing support tripod")
        if len(support) == 3:
            # Signed distance from the projected root to each triangle edge.
            x, z = m["root"][0][3], m["root"][2][3]
            edges = []
            for (a, b), (c, d) in zip(support, support[1:] + support[:1]):
                edges.append(((c-a)*(z-b) - (d-b)*(x-a)) / math.hypot(c-a, d-b))
            margin = min(margin, max(min(edges), -max(edges)))
    if len(lifts) != 3 * length // half or min(lifts.values()) < (.05 if turn else .072):
        raise ValueError("Missing foot lift")
    if drift > .0005:
        raise ValueError(f"{name} planted claw drift {drift*1000:.4f} mm")
    return drift*1000, (max(heights) - min(heights))*1000, margin*1000


class CrawlerMotion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = motion.OUTPUT.read_bytes()
        cls.model = motion.decode(cls.raw)
        cls.master = motion.source()
        cls.feet = toe_points(cls.master)

    def test_delivery(self):
        manifest = json.loads(motion.MANIFEST.read_bytes())
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), manifest["sha256"])
        self.assertEqual(len(self.raw), manifest["bytes"])
        self.assertEqual(manifest, motion.manifest(self.raw))
        self.assertEqual(motion.build(), self.raw)
        with patch.object(motion.Path, "read_bytes", return_value=b"wrong"):
            with self.assertRaisesRegex(ValueError, "master"):
                motion.build()
        with self.assertRaises(ValueError):
            motion.decode(self.raw[:-1])

    def test_skeleton_and_assembly(self):
        assembled = motion.decode(motion.build(with_mesh=True))
        base, data = self.master
        doc = self.model[0]
        self.assertEqual(assembled[1][:len(data)], data)
        for key in ("nodes", "meshes", "skins", "materials", "textures", "images"):
            self.assertEqual(assembled[0][key], base[key])
        self.assertEqual(assembled[0]["animations"][0], base["animations"][0])
        for key in ("bufferViews", "accessors"):
            self.assertEqual(assembled[0][key][:len(base[key])], base[key])
        self.assertEqual(len(self.feet), 6)
        self.assertEqual(len(doc["skins"][0]["joints"]), 22)
        self.assertEqual(doc["skins"][0]["joints"], base["skins"][0]["joints"])
        self.assertEqual(doc["nodes"], [{k: v for k, v in n.items() if k not in ("mesh", "skin")}
                                        for n in base["nodes"]])
        self.assertEqual(rows(self.model, doc["skins"][0]["inverseBindMatrices"]),
                         rows(self.master, base["skins"][0]["inverseBindMatrices"]))
        self.assertEqual(len(assembled[0]["animations"]), 6)
        for a, b in zip(doc["animations"], assembled[0]["animations"][1:]):
            self.assertEqual(a["name"], b["name"])
            self.assertEqual(tracks(self.model, a), tracks(assembled, b))

    def test_timing_and_continuity(self):
        doc, _ = self.model
        clips = doc["animations"]
        self.assertEqual([x["name"] for x in clips], ["CrawlerStart", "CrawlerWalk", "CrawlerStop",
                                                     "CrawlerTurnPos90", "CrawlerTurnNeg90"])
        idle = matrices(self.master[0], tracks(self.master, self.master[0]["animations"][0]), 0)
        entry = idle
        for clip in clips:
            n = 241 if "Turn" in clip["name"] else 33
            curves = tracks(self.model, clip)
            self.assertEqual(len(curves), 21)
            for s in clip["samplers"]:
                self.assertEqual(s["interpolation"], "LINEAR")
                times = rows(self.model, s["input"])
                self.assertEqual(len(times), n)
                self.assertLess(max(abs(v[0]-i/120) for i, v in enumerate(times)), 1e-7)
            for (_, prop), values in curves.items():
                self.assertEqual(len(values), n)
                self.assertTrue(all(math.isfinite(x) for v in values for x in v))
                if prop == "rotation":
                    self.assertLess(max(abs(1-math.hypot(*q)) for q in values), 1e-6)
                    self.assertLess(max(math.dist(a, b) for a, b in zip(values, values[1:])), .09)
            first = matrices(doc, curves, 0)
            last = matrices(doc, curves, 2*(n-1))
            for joint in entry:
                for a, b in zip(entry[joint], first[joint]):
                    self.assertLess(math.dist(a, b), 1e-5, joint)
                expected = first if clip["name"] == "CrawlerWalk" else idle
                if clip["name"] != "CrawlerStart":
                    for a, b in zip(expected[joint], last[joint]):
                        self.assertLess(math.dist(a, b), 1e-5, joint)
            entry = last

    def test_load_and_contacts(self):
        for clip in self.model[0]["animations"]:
            with self.subTest(clip=clip["name"]):
                drift, load, margin = evaluate(self.model, clip, self.feet)
                self.assertTrue(14 < load < 23)
                self.assertTrue(math.isfinite(margin) and margin > 60)
                print(f"{clip['name']}: contact drift {drift:.4f} mm, root travel Y {load:.2f} mm, "
                      f"tripod margin {margin:.2f} mm")

    def test_wrong_speed_rejected(self):
        with patch(__name__ + ".actor", side_effect=lambda name, t: (.46*t, 0.)):
            with self.assertRaisesRegex(ValueError, "drift"):
                evaluate(self.model, self.model[0]["animations"][1], self.feet)


def geometry_report():
    """Optional offline projection, using the original skinned surfaces at every key."""
    import numpy as np

    master = motion.source()
    model = motion.decode(motion.OUTPUT.read_bytes())
    doc = master[0]
    skin = doc["skins"][0]
    names = [doc["nodes"][i]["name"] for i in skin["joints"]]
    bind = np.array(rows(master, skin["inverseBindMatrices"])).reshape(-1, 4, 4).transpose(0, 2, 1)
    groups = [[] for _ in names]
    for primitive in doc["meshes"][0]["primitives"]:
        fields = [rows(master, primitive["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")]
        for pos, joints, weights in zip(*fields):
            if sorted(weights) != [0, 0, 0, 1]:
                raise ValueError("Expected the rigid limb weights of the source")
            groups[joints[weights.index(1.)]].append((*pos, 1.))
    local = [matrix @ np.array(group).T for matrix, group in zip(bind, groups)]
    print(sum(map(len, groups)), "vertices")
    for clip in model[0]["animations"]:
        curves = tracks(model, clip)
        count = len(next(iter(curves.values())))
        ranges = []
        for i in range(count):
            pose = matrices(model[0], curves, 2*i)
            points = [np.array(pose[name]) @ verts for name, verts in zip(names, local)]
            x, y, z = np.hstack(points)
            gap = min(points[names.index(f"foot_{side}_{leg}")][2].min()
                      - points[names.index(f"foot_{side}_{leg+1}")][2].max()
                      for side in (-1, 1) for leg in range(2))
            _, yaw = actor(clip["name"], i/(count-1))
            s, c = math.sin(yaw), math.cos(yaw)
            depth = 4 - (c*z - s*x)
            u = 640 + 640*(c*x + s*z - .45) / depth
            v = 360 + 640*(1.56 - y) / depth
            if (y.min() < -.0005 or gap < .015 or depth.min() <= 0
                    or u.min() < 0 or u.max() > 1280 or v.min() < 0 or v.max() > 720):
                raise ValueError(f"{clip['name']} ground, claw or framing failure at sample {i}")
            ranges.append([100*np.ptp(x), 100*np.ptp(y), 100*np.ptp(z), 100*gap, np.ptp(u), np.ptp(v)])
        print(clip["name"], count, "samples, X Y Z gap (cm) width height (px)")
        print("min", np.min(ranges, axis=0).round(2), "max", np.max(ranges, axis=0).round(2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--geometry"]:
        geometry_report()
    else:
        unittest.main()
