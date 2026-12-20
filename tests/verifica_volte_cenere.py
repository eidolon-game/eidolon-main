"""Interseca la geometria dei moduli locali con il rettangolo di passaggio, in cm."""
import argparse
import base64
import json
from pathlib import Path
import struct
import unittest


def triangles(path):
    model = json.loads(path.read_bytes())
    node, = model["nodes"]
    if set(node).difference({"name", "mesh"}):
        raise ValueError("Trasformazione locale inattesa")
    source, = model["buffers"]
    data = base64.b64decode(source["uri"].split(",", 1)[1], validate=True)
    if len(data) != source["byteLength"]:
        raise ValueError("Buffer incompleto")

    def values(index):
        acc = model["accessors"][index]
        view = model["bufferViews"][acc["bufferView"]]
        kind = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[acc["componentType"]]
        item = struct.Struct("<" + kind * {"VEC3": 3, "SCALAR": 1}[acc["type"]])
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        step = view.get("byteStride", item.size)
        return [item.unpack_from(data, start + k * step) for k in range(acc["count"])]

    for part in model["meshes"][node["mesh"]]["primitives"]:
        if part.get("mode", 4) != 4:
            raise ValueError("Topologia inattesa")
        vertices = [(x, z, y) for x, y, z in values(part["attributes"]["POSITION"])]
        indices = [index for index, in values(part["indices"])]
        if len(indices) % 3:
            raise ValueError("Triangolo incompleto")
        for i in range(0, len(indices), 3):
            yield tuple(vertices[j] for j in indices[i:i+3])


def fit(mesh, width, depth, base, top):
    bounds = [(min(axis), max(axis)) for axis in zip(*(p for tri in mesh for p in tri))]
    target = ((-width / 2, width / 2), (-depth / 2, depth / 2), (base, top))

    def project(p):
        return tuple(lo + (x-a) * (hi-lo) / (b-a) for x, (a, b), (lo, hi) in zip(p, bounds, target))

    return [tuple(map(project, tri)) for tri in mesh]


def clip(points, edge, sign):
    result = []
    for a, b in zip(points, points[1:] + points[:1]):
        d1, d2 = (a[0]-edge) * sign, (b[0]-edge) * sign
        if d1 >= 0:
            result.append(a)
        if (d1 >= 0) != (d2 >= 0):
            t = d1 / (d1-d2)
            result.append(tuple(x + t * (y-x) for x, y in zip(a, b)))
    return result


def height(mesh, half_width):
    heights = []
    for tri in mesh:
        section = clip(clip(tri, -half_width, 1), half_width, -1)
        if section and max(pt[2] for pt in section) > 0.0:
            heights.append(min(pt[2] for pt in section))
    if not heights:
        raise ValueError("Nessuna copertura misurabile")
    return min(heights)


class Clearance(unittest.TestCase):
    def test_intersezione_senza_vertici_interni(self):
        triangle = ((-300, -20, 120), (300, 0, 120), (-300, 20, 230))
        self.assertAlmostEqual(height([triangle], 260), 120)

    def test_sotto_il_suolo(self):
        floor = ((-300, -20, -2), (300, 0, -2), (0, 20, 0))
        with self.assertRaises(ValueError):
            height([floor], 260)

    def test_passaggio_reale(self):
        if not self.kit:
            self.skipTest("Fornire la directory dei moduli privati con --kit")
        models = {n: list(triangles(self.kit / f"B01_{n:02d}_A.gltf")) for n in (5, 7)}
        for part, width, depth, base, top in (
                (5, 2.035 * 260, 260, 281, 419),
                (5, 2.035 * 260, 260, 281, 385),
                (7, 3.40 * 260, 95, -17, 414)):
            with self.subTest(elemento=part, cima=top):
                dims = [max(xs) - min(xs) for xs in zip(*(pt for tri in models[part] for pt in tri))]
                self.assertAlmostEqual(dims[0] / dims[1], 3.37 if part == 7 else 0.989, delta=0.025)
                self.assertAlmostEqual(dims[2] / dims[0], 1.0375 if part == 7 else 0.341, delta=0.025)
                mesh = fit(models[part], width, depth, base, top)
                lane = height(mesh, 260)
                center = height(mesh, 190)
                self.assertGreaterEqual(lane, 260)
                self.assertGreaterEqual(center, 300)
                self.assertLessEqual(max(abs(p[1]) for tri in mesh for p in tri), 130.01)
                print(f"B01_{part:02d}_A, cima {top} cm, {len(mesh)} triangoli, "
                      f"luce su 520 cm {lane:.1f} cm, su 380 cm {center:.1f} cm")

    kit = None


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit", type=Path)
    Clearance.kit = parser.parse_args().kit
    unittest.main(argv=["verifica_volte_cenere"])
