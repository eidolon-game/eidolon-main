"""Verifica il rivestimento, senza avviare Unreal o modificare le texture."""
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Content/Python"))
import gola_lastre_sale as g


class Pavimento(unittest.TestCase):
    def test_aggancio_solo_alla_creazione(self):
        cpp = (ROOT / "Source/LaGola/GolaGameMode.cpp").read_text(encoding="utf-8-sig")
        inst = cpp.split("auto Inst = [&]")[1].split("C->AddInstance(bKitFab")[0]
        self.assertEqual(cpp.count("GolaRivestiLastre(C, F, Tile);"), 1)
        self.assertIn("if (bMzModuli && bPavK && F >= 1 && F <= 10)", inst)
        self.assertLess(inst.index("C->SetStaticMesh(M)"), inst.index("GolaRivestiLastre("))
        self.assertLess(inst.rindex("C->SetMaterial("), inst.index("GolaRivestiLastre("))
        self.assertTrue(inst.strip().split("GolaRivestiLastre(C, F, Tile);")[1].split("if (bKitGS")[0].split() == ["}", "}"])

    def test_solo_modulo_delle_cripte(self):
        cpp = (ROOT / "Source/LaGola/GolaLastreSale.cpp").read_text(encoding="utf-8-sig")
        for testo in ("Piano < 1", "Piano > 10", "FMath::IsFinite", "SM_B01_04_A.SM_B01_04_A",
                      "LatoCasella*.25f", "SetMaterial(I,Rivestimento)", f"{g.DEST}/{g.NAME}.{g.NAME}"):
            self.assertIn(testo, cpp)
        self.assertNotRegex(cpp, r"AddToRoot|SetStaticMesh|SetCollision|SetActor|AddInstance|SpawnActor")
        self.assertEqual(cpp.count("UMaterialInstanceDynamic::Create("), 1)

    def test_senza_texture_o_asset_estraneo(self):
        with tempfile.TemporaryDirectory() as cartella:
            with self.assertRaises(FileNotFoundError):
                g.sorgenti(cartella)
            tex = Path(cartella)/"Tex"
            tex.mkdir()
            estranea = tex/"T_Gola_PHrockface03_C.jpg"
            estranea.write_bytes(b"estranea")
            with self.assertRaises(ValueError):
                g.sorgenti(cartella)
            self.assertEqual(estranea.read_bytes(), b"estranea")

    def test_pietre_contrastate_alla_stessa_scala(self):
        # A parità di mappa il tintometro ammette ±7%, non più due
        # famiglie di mattoni scuri e chiari. Lontano i giunti sfumano.
        self.assertIn(".14*tono - .07", g.SURFACE)
        self.assertIn("fwidth(PianoCm)", g.SURFACE)
        self.assertIn("Parameters.TangentToWorld[2]", g.NORMAL)
        self.assertIn("Rilievo.xy", g.NORMAL)
        self.assertNotIn("Time", g.SURFACE)
        self.assertLess(1.07/.93, 1.16)
        self.assertEqual(len(g.FILES), 2)
        self.assertTrue(all(len(x) == 64 for x in g.FILES.values()))

    def test_quattro_rotazioni_e_coordinate_negative(self):
        # Tutte le fughe nelle coordinate mondo devono cadere a distanze intere
        # anche nei moduli a sinistra e a sud del centro del piano.
        for tile in (260., 320., 400., 520.):
            for ix, iy in ((-78,-78),(-30,60),(0,0),(78,78)):
                for passo in range(4):
                    for i in range(-2,3):
                        for j in range(-2,3):
                            x, y = i, j
                            for _ in range(passo):
                                x, y = -y, x
                            for valore in ((ix+x/4)*tile, (iy+y/4)*tile):
                                self.assertLess(abs(math.remainder(valore, tile/4)), .0001)

    @unittest.skipUnless(os.getenv("GOLA_ORIGINALI"), "servono gli originali locali")
    def test_originali(self):
        file = g.sorgenti(os.environ["GOLA_ORIGINALI"])
        self.assertEqual(set(file), {"C", "N"})
        self.assertNotEqual(hashlib.sha256(file["C"].read_bytes()).digest(),
                            hashlib.sha256(file["N"].read_bytes()).digest())

    @unittest.skipUnless(os.getenv("GOLA_MODULI"), "serve il modulo originale")
    def test_quattro_per_quattro_su_geometria_reale(self):
        file = Path(os.environ["GOLA_MODULI"]) / "B01_04_A.gltf"
        gltf = json.loads(file.read_text(encoding="utf-8-sig"))
        raw = base64.b64decode(gltf["buffers"][0]["uri"].split(",", 1)[1], validate=True)

        def leggi(indice, tipo):
            a = gltf["accessors"][indice]
            v = gltf["bufferViews"][a["bufferView"]]
            start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
            return list(struct.iter_unpack("<"+tipo,raw[start:start+a["count"]*struct.calcsize("<"+tipo)]))

        primitive = gltf["meshes"][0]["primitives"]
        self.assertEqual(len(primitive), 6)
        caselle = set()
        for p in primitive:
            if p["material"] not in (1, 2):
                continue
            vertici = leggi(p["attributes"]["POSITION"], "fff")
            indici = [i for i, in leggi(p["indices"], "H")]
            for k in range(0, len(indici), 3):
                faccia = [vertici[i] for i in indici[k:k+3]]
                if any(abs(q[1]) > .0001 for q in faccia):
                    continue
                x, z = (sum(q[asse] for q in faccia)/3. for asse in (0, 2))
                caselle.add((math.floor(x), math.floor(z)))
                for q in faccia:
                    for lato in (q[0], q[2]):
                        self.assertLess(abs(lato-round(lato)), .025)
        self.assertEqual(caselle, {(i,j) for i in range(-2,2) for j in range(-2,2)})

    @unittest.skipUnless(os.getenv("GOLA_DXC"), "serve il compilatore DirectX")
    def test_shader_pixel(self):
        sorgente = (
            "struct Parametri {float3x3 TangentToWorld;};\n"
            "float4 Pietre(float2 PianoCm,float LatoCm,float3 Pietra,float3 Grande,float3 Crosta){\n" +
            g.SURFACE + "\n}\nfloat3 Normali(Parametri Parameters,float3 Rilievo){\n" + g.NORMAL +
            "\n}\nfloat4 main(float4 pos:SV_Position,float4 sampleCol:TEXCOORD0,float3 n:TEXCOORD1):SV_Target{\n"
            "Parametri p; p.TangentToWorld=float3x3(1,0,0,0,1,0,0,0,1);\n"
            "float4 b=Pietre(pos.xy,65.0,sampleCol.rgb,sampleCol.brg,sampleCol.aaa);\n"
            "return b*float4(Normali(p,n),1.0);}")
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)/"lastra.hlsl"
            obj = Path(tmp)/"lastra.dxil"
            src.write_text(sorgente, encoding="utf-8")
            cmd = [os.environ["GOLA_DXC"], "-WX", "-E", "main", "-T", "ps_6_0", "-Fo", str(obj), str(src)]
            r = subprocess.run(cmd, capture_output=True, timeout=15)
            self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace"))
            self.assertGreater(obj.stat().st_size, 256)


if __name__ == "__main__":
    unittest.main()
