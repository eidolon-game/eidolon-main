"""Verifica in memoria delle geometrie, dei perni e della consegna. Niente editor."""
import collections
import hashlib
import json
import math
import os
from pathlib import Path
import re
import struct
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "Tools" / "Blender"
SRC = ROOT / "Source" / "LaGola"
sys.path.insert(0, str(TOOLS))
import varn_cenere as workshop
from varn_pietra import cross, dot, sub, grain
sys.path.pop(0)


def parse(blob):
    magic, version, size, n, name = struct.unpack_from("<4sIII4s", blob)
    if (magic, version, size, name) != (b"glTF", 2, len(blob), b"JSON"):
        raise ValueError("Intestazione GLB")
    desc = json.loads(blob[20:20+n])
    size2, name2 = struct.unpack_from("<I4s", blob, 20+n)
    if size2 != len(blob)-n-28 or size2 != desc["buffers"][0]["byteLength"] or name2 != b"BIN\0":
        raise ValueError("Corpo GLB")
    return desc, memoryview(blob)[28+n:]


def array(doc, data, ref):
    a = doc["accessors"][ref]
    v = doc["bufferViews"][a["bufferView"]]
    width = {"SCALAR": 1, "VEC3": 3, "VEC2": 2}[a["type"]]
    item = struct.Struct(f"<{width}"+{5123: "H", 5125: "I", 5126: "f"}[a["componentType"]])
    start = v["byteOffset"]
    if start%4 or v["byteLength"] != a["count"]*item.size:
        raise ValueError("Accessore disallineato")
    return list(item.iter_unpack(data[start:start+v["byteLength"]]))


class VarnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex = grain()
        cls.parts = {stone.name: stone.export(tex) for stone in workshop.parts()}
        cls.cpp = (SRC/"GolaVarn.cpp").read_text(encoding="utf-8")
        cls.solver = (SRC/"GolaVarnPosa.inl").read_text(encoding="utf-8")
        cls.modules = re.findall(r'\{TEXT\("(Varn\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}', cls.cpp)

    def test_origins_match_engine_and_renderer(self):
        names = [name for name, _, _ in self.modules]
        self.assertEqual(len(names), 14)
        self.assertEqual(names, list(self.parts))
        preview = (TOOLS/"varn_prova.py").read_text(encoding="utf-8")
        self.assertEqual(names, ["Varn"+n for n in re.findall(r'"(\w+)"', preview.split("NAMES = (")[1].split(")")[0])])
        for name, lower, upper in self.modules:
            doc, data = parse(self.parts[name])
            self.assertEqual(doc["nodes"], [{"name": name, "mesh": 0}])
            self.assertEqual(len(doc["meshes"]), 1)
            points = []
            for p in doc["meshes"][0]["primitives"]:
                points += array(doc, data, p["attributes"]["POSITION"])
            for expected, reducer in ((lower, min), (upper, max)):
                real = [reducer(q[i] for q in points) for i in (0, 2, 1)]
                for coords, extreme in zip(real, map(float, expected.split(","))):
                    self.assertAlmostEqual(coords, extreme, delta=.01, msg=name)

    def test_closed_surfaces_outward_normals_and_budget(self):
        total = 0
        for name, blob in self.parts.items():
            doc, data = parse(blob)
            for primitive in doc["meshes"][0]["primitives"]:
                attrs = primitive["attributes"]
                points = array(doc, data, attrs["POSITION"])
                normals = array(doc, data, attrs["NORMAL"])
                uv = array(doc, data, attrs["TEXCOORD_0"])
                self.assertEqual(len(points), len(normals))
                self.assertEqual(len(points), len(uv))
                self.assertTrue(all(abs(dot(v, v)-1.)<2e-6 for v in normals))
                self.assertTrue(all(math.isfinite(x) for v in points + uv for x in v))
                idx = [v for v, in array(doc, data, primitive["indices"])]
                self.assertEqual(len(idx)%3, 0)
                count = len(idx)//3
                total += count
                edges = collections.Counter()
                signed, aligned, area = 0., 0., 0.
                for ia, ib, ic in zip(idx[::3], idx[1::3], idx[2::3]):
                    a, b, c = points[ia], points[ib], points[ic]
                    normal = cross(sub(b, a), sub(c, a))
                    double = math.sqrt(dot(normal, normal))
                    self.assertGreater(double, 1.e-10, name)
                    signed += dot(normal, a)/6.
                    area += double
                    aligned += sum(dot(normal, normals[t]) for t in (ia, ib, ic))/3.
                    edges.update(((a, b), (b, c), (c, a)))
                self.assertTrue(all(edges[(b, a)] == qty for (a, b), qty in edges.items()), name)
                self.assertGreater(signed, 0., name)
                self.assertGreater(aligned/area, .76, name)
        self.assertLessEqual(total, 60000)
        self.assertLessEqual(sum(map(len, self.parts.values())), 6000000)

    def test_pbr_self_contained(self):
        for name, blob in self.parts.items():
            doc, body = parse(blob)
            self.assertTrue(all("uri" not in p for p in doc["buffers"]+doc["images"]))
            self.assertLessEqual(len(doc["materials"]), 12)
            self.assertEqual(len(doc["images"]), 2)
            for image in doc["images"]:
                self.assertTrue(image["name"].startswith(f"T_Gola_{name}_"))
                raw = doc["bufferViews"][image["bufferView"]]
                start = raw["byteOffset"]
                self.assertEqual(body[start:start+8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(struct.unpack_from(">II", body, start+16), (256, 256))
            for m in doc["materials"]:
                pbr = m["pbrMetallicRoughness"]
                self.assertEqual(pbr["baseColorFactor"][-1], 1.)
                if "normalTexture" in m:
                    self.assertEqual(m["normalTexture"]["index"], 1)
                    self.assertEqual(pbr["baseColorTexture"]["index"], 0)

    def test_no_gameplay_or_partial_rig(self):
        self.assertLess(self.cpp.index("!GVarn::Ready"), self.cpp.index("SpawnActor<AStaticMeshActor>"))
        self.assertLess(self.cpp.index("OwnPiece->Destroy()"), self.cpp.index("GM->FinGigante.Add"))
        self.assertIn("SetCanEverAffectNavigation(false)", self.cpp)
        self.assertIn("ECollisionEnabled::NoCollision", self.cpp)
        self.assertIn("PC->GetViewTarget() == Lens", self.cpp)
        self.assertIn("PC->SetViewTarget(ReturnTarget)", self.cpp)
        for token in ("QtePremi(", "TakeDamage(", "GM->Flags", "LoadGame", "SetInputMode"):
            self.assertNotIn(token, self.cpp)
        self.assertNotRegex(self.cpp, r"GM->(Qte\w+|FinT|FinFase)\s*=(?!=)")

    def test_hinges(self):
        def joint(key):
            text = re.search(key+r"\{([^}]+)\}", self.solver)[1]
            return tuple(map(float, text.split(",")))
        self.assertEqual(joint("RibMount"), workshop.RIB_PIVOT)
        self.assertEqual(joint("FingersPivot"), (0., -14., 0.))
        self.assertEqual(joint("ThumbPivot"), (-6.3, -4.5, -.8))

    @unittest.skipUnless(os.environ.get("GOLA_VARN_ARTE"), "cartella privata facoltativa")
    def test_delivery_matches_generator(self):
        base = Path(os.environ["GOLA_VARN_ARTE"])/"OggettiDungeon"/"Cenere"
        self.assertEqual({q.stem for q in base.glob("Varn*.glb")}, set(self.parts))
        for name, data in self.parts.items():
            self.assertEqual(hashlib.sha256(data).digest(), hashlib.sha256((base/(name+".glb")).read_bytes()).digest(), name)


if __name__ == "__main__":
    unittest.main()
