"""Vetro di miele, riscontro contro i modelli delle case senza avviare l'editor."""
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
MODELS = runpy.run_path(str(ROOT/"Tools"/"Blender"/"vetromiele_cenere.py"))
MATERIAL = runpy.run_path(str(ROOT/"Content"/"Python"/"gola_vetromiele.py"))
GAME = (SRC/"GolaFinestre.cpp").read_text(encoding="utf-8")
TABLE = (SRC/"GolaEsterniCenere.h").read_text(encoding="utf-8")
PLAN = re.findall(r'TEXT\("(Casa_\w+_lotto_\w+)"\), ([-0-9.]+)f, (-?\d+), (-?\d+), (\d+), (\d+)',TABLE)


def openings(w, d, floors):
    for level in range(floors):
        z = level*295.
        for s in (-1, 1):
            for side in (-1, 1):
                yield (side*w*.292, s*(d*.5+21.), z+167.), (0, s), 71., 112.
                yield (s*(w*.5+21.4), side*d*.36, z+160.), (s, 0), 65., 110.
            yield (s*(w*.5+10.4), 0., z+167.), (s, 0), 115., 135.


def measured(source, plan):
    name, angle, cx, cy, _, _ = plan
    a = math.radians(float(angle))
    path, = (f for f in source.glob("*.gltf") if f.stem[3:].replace("-", "_") == name)
    doc = json.loads(path.read_bytes())
    buf = path.with_suffix(".bin").read_bytes()
    primitives = doc["meshes"][0]["primitives"]
    z0 = min(doc["accessors"][p["attributes"]["POSITION"]]["min"][1] for p in primitives)*100.+405.

    def point(p, j):
        acc = doc["accessors"][p["attributes"]["POSITION"]]
        view = doc["bufferViews"][acc["bufferView"]]
        offset = view.get("byteOffset",0)+acc.get("byteOffset",0)+j*view.get("byteStride",12)
        x,z,y = struct.unpack_from("<3f",buf,offset)
        x,y = x*100.-int(cx),y*100.-int(cy)
        return x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a), z*100.-z0

    for prim in primitives:
        if doc["materials"][prim["material"]]["name"] not in ("Travi 3","Vetro di miele"):
            continue
        count = doc["accessors"][prim["attributes"]["POSITION"]]["count"]
        for i in range(0,count-23,24):
            axes = list(zip(*(point(prim,j) for j in range(i,i+24))))
            half = [(max(axis)-min(axis))*.5 for axis in axes]
            if round(half[2]*2.) in (110,112,135):
                yield tuple((max(axis)+min(axis))*.5 for axis in axes), half


class Vetromiele(unittest.TestCase):
    def test_piano_e_materiale_unico(self):
        for key, height in (("window",140.8),("shutter",122.)):
            piece = MODELS[key]()
            raw = piece.glb()
            mark, version, length, size = struct.unpack_from("<4sIII",raw)
            self.assertEqual((mark,version,length),(b"glTF",2,len(raw)))
            doc = json.loads(raw[20:20+size])
            self.assertEqual(len(doc["materials"]),1)
            self.assertEqual(len(doc["meshes"][0]["primitives"]),1)
            bounds = doc["accessors"][0]
            self.assertAlmostEqual(100.*(bounds["max"][1]-bounds["min"][1]),height)
            self.assertLessEqual(len(piece.indices)//3,64)
            self.assertLess(max(piece.indices),len(piece.vertices))
            for j in range(0,len(piece.indices),3):
                ia,ib,ic = piece.indices[j:j+3]
                normal = MODELS["unit_normal"](*(piece.vertices[k] for k in (ia,ib,ic)))
                self.assertGreater(sum(x*y for x,y in zip(normal,piece.normals[ia])),.999)
                bands = {int(piece.uv[k][0]) for k in (ia,ib,ic)}
                self.assertEqual(len(bands),1)
            for u,v in piece.uv:
                self.assertTrue(.0199<=u-int(u)<=.9801 and .0199<=v<=.9801)

    @unittest.skipUnless(os.getenv("GOLA_FINESTRE_ARTE"), "due modelli privati")
    def test_oggetti_consegnati(self):
        base = Path(os.environ["GOLA_FINESTRE_ARTE"])/"OggettiDungeon"/"Cenere"
        for key in ("window","shutter"):
            item = MODELS[key]()
            self.assertEqual((base/(item.name+".glb")).read_bytes(), item.glb())

    @unittest.skipUnless(os.getenv("GOLA_CASE_CENERE"), "originali delle dodici case")
    def test_tutte_le_aperture_sui_glTF(self):
        base = Path(os.environ["GOLA_CASE_CENERE"])
        covered = 0
        self.assertEqual(len(PLAN),12)
        for plan in PLAN:
            name, _, _, _, width, depth = plan
            floors = 1+(int(name[5:7])-1)//4
            panes = list(measured(base,plan))
            self.assertEqual(len(panes),floors*10,name)
            for origin, face, w, h in openings(float(width),float(depth),floors):
                candidate = min(panes, key=lambda a: math.dist(a[0],origin))
                panes.remove(candidate)
                center, half = candidate
                front = 0 if face[0] else 1
                side = 1-front
                gap = (origin[front]-center[front])*face[front]-half[front]
                self.assertGreater(gap,.65,name)
                self.assertLess(gap,3.0,name)
                self.assertLess(abs(origin[side]-center[side]),.8,name)
                self.assertAlmostEqual(origin[2],center[2],delta=.02)
                self.assertAlmostEqual(w,half[side]*2.,delta=.1)
                self.assertAlmostEqual(h,half[2]*2.,delta=.1)
                covered += 1
            self.assertFalse(panes)
        self.assertEqual(covered,240)

    def test_vano_di_ingresso_e_gronda(self):
        for plan in PLAN:
            w,d = map(float,plan[-2:])
            for deg in range(3,18):
                alpha = math.radians(deg)
                # Imposta larga 24,3 cm incluse le bandelle e 4,9 cm davanti al perno.
                half = 12.15*math.cos(alpha)+4.9*math.sin(alpha)
                radius = 53.+11.75*math.cos(alpha)+half
                self.assertGreater(w*.292-radius,78.5)
                self.assertLess(w*.292+radius,w*.5)
                self.assertLess(d*.36+radius-5.,d*.5)
                self.assertLess(21.4+.55+23.9*math.sin(alpha)+4.9,65.)

    def test_ore_e_case_intatte(self):
        for minute in range(1440):
            hour = minute/60.

            def ease(a,b):
                u = max(0.,min(1.,(hour-a)/(b-a)))
                return u*u*(3.-2.*u)
            evening = 1.-ease(5.,8.)+ease(17.,20.5)
            self.assertTrue(0.<=evening<=1.)
            if 8.<=hour<=17.:
                self.assertEqual(evening,0.)
            if hour<=5. or hour>=20.5:
                self.assertEqual(evening,1.)
        self.assertIn("AddInstances(Pose, false, true, false)",GAME)
        self.assertIn("SetCanEverAffectNavigation(false)",GAME)
        self.assertIn("SetCollisionEnabled(ECollisionEnabled::NoCollision)",GAME)
        self.assertIn("SetCullDistances(0, 30000)",GAME)
        self.assertNotIn("SpawnActor",GAME)
        self.assertNotIn("FMath::Rand",GAME)
        self.assertEqual(GAME.count("GolaFinestre::Gruppo("),2)

    @unittest.skipUnless(os.getenv("GOLA_DXC"), "compilatore shader DirectX locale")
    def test_shader_di_giorno_e_di_sera(self):
        src = ("float3 glass(float2 Dati, float Scelta, float Sera, float3 Verso) {"+MATERIAL["ALBEDO"]+
               "}\nfloat3 glow(float2 Dati, float Scelta, float Sera) {"+MATERIAL["LIGHT"]+
               "}\nfloat4 main(float4 Q : SV_Position, float2 uv : TEXCOORD0) : SV_Target "
               "{return float4(glass(uv,Q.x,Q.y,Q.xyz)+glow(uv,Q.x,Q.y),1.);}")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"finestre.hlsl"
            dxil = path.with_suffix(".dxil")
            path.write_text(src,encoding="utf-8")
            cmd = [os.environ["GOLA_DXC"],"-WX","-T","ps_6_0","-E","main","-Fo",str(dxil),str(path)]
            check = subprocess.run(cmd,capture_output=True,timeout=30)
            self.assertEqual(check.returncode,0,(check.stderr+check.stdout).decode("utf-8","replace"))
            self.assertGreater(dxil.stat().st_size,256)


if __name__=="__main__":
    unittest.main()
