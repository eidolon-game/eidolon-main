"""Prove dei cieli senza avviare Unreal. GOLA_CIELI e GOLA_DXC sono facoltativi."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKY = runpy.run_path(str(ROOT / "Content/Python/gola_cieli.py"))
TABLE = json.loads(SKY["CATALOGO"].read_text(encoding="utf-8-sig"))
GAME = (ROOT / "Source/LaGola/GolaCieli.cpp").read_text(encoding="utf-8-sig")

# I due helper di campionamento provengono dal materiale di Unreal in gioco.
# Qui usiamo i metodi HLSL corrispondenti e controlliamo il corpo effettivo del nodo.
PREFIX = """
#define Texture2DSampleGrad(img,smp,coords,gx,gy) img.SampleGrad(smp,coords,gx,gy)
#define Texture2DSampleLevel(img,smp,coords,lvl) img.SampleLevel(smp,coords,lvl)
Texture2D Tex : register(t0);
Texture2D Notte : register(t1);
SamplerState TexSampler : register(s0);
SamplerState NotteSampler : register(s1);
cbuffer Parametri {
  float T, Tipo, Luce, Giro;
  float3 Tinta;
  float3 Accento;
  float3 SoleDir;
};
float3 cielo(float3 CV) {
"""
SUFFIX = """
}
float4 main(float3 look : TEXCOORD0) : SV_Target {
    return float4(cielo(look),1);
}
"""


class Cieli(unittest.TestCase):
    def test_strati(self):
        rows = re.findall(r'\{\s*TEXT\("([a-z0-9_]+)"\),\s*(\d)\.f,', GAME)
        self.assertEqual(rows, [(row["id"], str(i)) for i, row in enumerate(TABLE)])
        self.assertEqual(len(set(key for key, _ in rows)), 10)
        self.assertEqual(rows[3][0], SKY["NOTTE"])
        self.assertEqual(len({entry["md5"] for entry in TABLE}), 10)
        self.assertEqual(re.findall(r'if \(tipo == (\d)\)', SKY["HLSL"]), list("012345678"))

    def test_atmosfera_di_riserva(self):
        # Controllo dell'ordine di attivazione, separato da quello visivo.
        section = GAME.split("void GolaCieloStrato", 1)[1].split("void GolaCieloSegui", 1)[0]
        self.assertNotIn("SetVisibility(!bOn)", section)
        self.assertNotIn("GcCupola->SetActorHiddenInGame(false)", section)
        self.assertIn("SetVisibility(!bCupolaPronta)", section)
        self.assertIn("GcScegliSfondo(false, S.Tex); return;", section)
        self.assertLess(section.index("if (!Sfera || !Mat)"), section.index("GcScegliSfondo(true, nullptr)"))
        self.assertLess(section.index('SetTextureParameterValue(TEXT("Cielo"), T)'), section.index("GcUltimo = B;"))
        self.assertLess(section.index("GcUltimo = B;"), section.index("GcScegliSfondo(true, nullptr)"))

    def test_lotto_mancante_e_intestazione_troncata(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            with self.assertRaises(FileNotFoundError):
                SKY["sorgenti"](path)
            first = path / (TABLE[0]["id"] + ".jpg")
            for data in (b"", b"\xff\xd8\xff\xc0", b"\xff\xd8\xff\xda", b"\xff\xd8\xff\xe0\x00\x01"):
                first.write_bytes(data)
                with self.assertRaises(ValueError):
                    SKY["sorgenti"](path)
            first.write_bytes(b"\xff\xd8\xff\xc0" + struct.pack(">HBHH", 8, 8, 256, 256))
            with self.assertRaisesRegex(ValueError, "equirettangolare"):
                SKY["sorgenti"](path)

    @unittest.skipUnless(os.getenv("GOLA_CIELI"), "Richiede il lotto di immagini locale")
    def test_originali(self):
        files = SKY["sorgenti"](os.environ["GOLA_CIELI"])
        self.assertEqual(len(files), 10)
        for row in TABLE:
            path = files[row["id"]]
            self.assertEqual(SKY["dimensioni_jpeg"](path), (8192, 4096))
            self.assertEqual(path.stat().st_size, row["size"])
            with path.open("rb") as stream:
                self.assertEqual(hashlib.file_digest(stream, "md5").hexdigest(), row["md5"])

    @unittest.skipUnless(os.getenv("GOLA_DXC"), "Richiede il compilatore DirectX del sistema di sviluppo")
    def test_codice_hlsl(self):
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp) / "cielo.hlsl"
            dst = src.with_suffix(".dxil")
            src.write_text(PREFIX + SKY["HLSL"] + SUFFIX, encoding="utf-8")
            check = subprocess.run([os.environ["GOLA_DXC"], "-T", "ps_6_0", "-E", "main",
                                    "-WX", "-Fo", str(dst), str(src)], capture_output=True, timeout=30)
            self.assertEqual(check.returncode, 0, (check.stderr + check.stdout).decode("utf-8", "replace"))
            self.assertGreater(dst.stat().st_size, 256)


if __name__ == "__main__":
    unittest.main()
