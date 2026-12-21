"""Ceri, allineamento al GLB, appoggio, costo e nodi HLSL."""
import json
import math
import os
from pathlib import Path
import re
import runpy
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/"Source"/"LaGola"
SCENE = (SRC/"GolaStanze.cpp").read_text(encoding="utf-8")
CPP = (SRC/"GolaCeriCenere.cpp").read_text(encoding="utf-8")
MAT = runpy.run_path(str(ROOT/"Content"/"Python"/"gola_ceri_cenere.py"))


def tips(name):
    data = (Path(os.environ["GOLA_CAPPELLA"])/"OggettiDungeon"/"Cenere"/(name+".glb")).read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20+size])
    groups = {}
    for p in doc["meshes"][0]["primitives"]:
        if doc["materials"][p["material"]]["name"] != "Stoppino":
            continue
        acc = doc["accessors"][p["attributes"]["POSITION"]]
        view = doc["bufferViews"][acc["bufferView"]]
        start = 28+size+view["byteOffset"]+acc.get("byteOffset", 0)
        for i in range(acc["count"]):
            x, z, y = struct.unpack_from("<3f", data, start+i*view.get("byteStride", 12))
            groups.setdefault(round(x*10), []).append((x*100, y*100, z*100))
    result = []
    for points in groups.values():
        top = max(p[2] for p in points)
        rim = [p for p in points if abs(p[2]-top)<.001]
        result.append(tuple((min(row)+max(row))*.5 for row in zip(*rim)))
    return sorted(result)


def rotate(p, a):
    x, y, z = p
    return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a), z)


class Ceri(unittest.TestCase):
    @unittest.skipUnless(os.getenv("GOLA_CAPPELLA"), "originali privati della cappella")
    def test_punte_verificate_sui_modelli(self):
        triple = SCENE.split("PunteLume[] = ")[1].split(";")[0]
        target = [tuple(map(float, s.split(","))) for s in re.findall(r"\{([^{}]+)\}", triple)]
        wicks = tips("LumeCenere")
        self.assertEqual(len(wicks), 3)
        self.assertEqual(len(target), 3)
        for angle in range(360):
            theta = math.radians(angle)
            for a, b in zip(wicks, target):
                self.assertLess(math.dist(rotate(a, theta), rotate(b, theta)), .04)
        self.assertEqual(len(tips("CeroCenere")), 1)
        self.assertLess(math.dist(tips("CeroCenere")[0], (0.,0.,23.5)), .04)
        self.assertIn("BaseCero + FVector(0, 0, 23.5)", SCENE)

    def test_nessuna_luce_o_collisione_aggiuntiva(self):
        for token in ("PointLight", "SetIntensity", "FRand", "Tick(", "PhysicsBody"):
            self.assertNotIn(token, CPP)
        for check in ("SetCanEverAffectNavigation(false)", "ECollisionEnabled::NoCollision",
                      "GM->FloorActors.Add(Host)", "SetCastShadow(false)"):
            self.assertIn(check, CPP)
        self.assertEqual(CPP.count("CreateMeshSection_LinearColor("), 1)
        self.assertEqual(CPP.count("SpawnActor<"), 1)
        self.assertEqual(SCENE.count("GolaCeriCenere(GM, Stoppini)"), 1)
        self.assertIn("&& LumeCenere)", SCENE)

    def test_radice_ferma_e_cera_libera(self):
        self.assertIn("v * v", MAT["MOVIMENTO"])
        self.assertIn("Stoppini[N] - FVector(0.,0.,.6)", CPP)
        self.assertIn("4900.0, 5500.0, Distanza", MAT["VISIBILE"])
        self.assertIn("MaterialExpressionCameraPositionWS", (ROOT/"Content/Python/gola_ceri_cenere.py").read_text(encoding="utf-8"))
        for j in range(19):
            phase = math.tau*j/19
            for frame in range(241):
                t = frame/60.
                breath = .46*math.sin(t*8.3+phase)+.25*math.sin(t*12.9-phase)
                self.assertGreater(1.+.14*breath, .89)
                for v in (0., .18, .42, .69, .86, 1.):
                    shift = v*v*breath
                    self.assertGreaterEqual(5.2*v+shift, 0.)
                    self.assertLess(6.34*v+shift, 7.1)
                    if not v:
                        self.assertEqual(shift, 0.)

    def test_corpo_chiuso(self):
        sides = int(re.search(r"Lati = (\d+)", CPP)[1])
        rings = len(re.search(r"Quote\[\] = \{(.*?)\}", CPP)[1].split(","))
        base, tip = sides*rings, sides*rings+1
        tris = []
        for j in range(sides):
            a, b = j, (j+1)%sides
            tris.append((base,a,b))
            for _ in range(1, rings):
                tris.extend(((a,a+sides,b),(b,a+sides,b+sides)))
                a, b = a+sides, b+sides
            tris.append((tip,b,a))
        pairs = [(a,b) for tri in tris for a,b in zip(tri, tri[1:]+tri[:1])]
        self.assertEqual(len(set(pairs)), len(pairs))
        self.assertEqual(set(pairs), {(b,a) for a,b in pairs})
        self.assertEqual(len(tris), 70)

    @unittest.skipUnless(os.getenv("GOLA_DXC"), "compilatore shader DirectX locale")
    def test_shader_di_movimento_luce_e_distanza(self):
        vertex = ("float3 move(float2 Dati, float Tempo) {"+ MAT["MOVIMENTO"] +
                  "}\nfloat4 main(float3 Q : POSITION, float2 uv : TEXCOORD0) : SV_Position "
                  "{return float4(Q + move(uv,Q.x),1.0);}")
        pixel = ("float3 col(float2 Dati, float Tempo) {"+MAT["LUCE"] +
                 "}\nfloat vis(float Distanza) {"+MAT["VISIBILE"] +
                 "}\nfloat4 main(float4 Q : SV_Position, float2 uv : TEXCOORD0) : SV_Target "
                 "{return float4(col(uv,Q.x),vis(Q.y));}")
        with tempfile.TemporaryDirectory() as temp:
            for profile, source in (("vs_6_0", vertex), ("ps_6_0", pixel)):
                f = Path(temp)/(profile+".hlsl")
                output = f.with_suffix(".dxil")
                f.write_text(source, encoding="utf-8")
                cmd = [os.environ["GOLA_DXC"], "-WX", "-E", "main", "-T", profile, "-Fo", str(output), str(f)]
                status = subprocess.run(cmd, capture_output=True, timeout=30)
                self.assertEqual(status.returncode, 0, (status.stderr+status.stdout).decode("utf-8", "replace"))
                self.assertGreater(output.stat().st_size, 256)


if __name__ == "__main__":
    unittest.main()
