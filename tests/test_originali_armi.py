"""Prove del controllo delle armi senza avviare l'editor."""
import runpy
import re
import struct
import unittest
from pathlib import Path
from unittest.mock import Mock
import zlib

root = Path(__file__).resolve().parents[1]
fbx = runpy.run_path(str(root / "Tools/verifica_fbx_armi.py"))
mod = runpy.run_path(str(root / "Content/Python/gola_armi_verificate.py"))


class Armi(unittest.TestCase):
    def test_catalogo(self):
        identita = fbx["catalogo"](root)
        self.assertEqual(len(identita), 32)
        self.assertIn("SM_W_Filo_dInverno", identita)
        self.assertIn("SM_W_Scudo", identita)

    def test_ripieghi_esistenti(self):
        cpp = (root/"Source/LaGola/GolaCharacter.cpp").read_text(encoding="utf-8-sig")
        mappa = cpp.split("MzFamiglie = {",1)[1].split("};",1)[0]
        coppie = re.findall(r'TEXT\("(\w+)"\), TEXT\("(\w+)"\)', mappa)
        self.assertEqual(len(set(tipo for tipo, _ in coppie)), 9)
        for tipo, identita in coppie:
            self.assertIn("SM_W_"+identita, fbx["catalogo"](root))
        self.assertIn('MzScudo = GolaCercaArma(TEXT("Scudo"), TEXT("Scudo"))', cpp)

    def test_tabella(self):
        raw = struct.pack("<3d", -0.15, 0, 0.8)
        for t, dati in enumerate((raw, zlib.compress(raw))):
            a = b"d"+struct.pack("<III", 3, t, len(dati))+dati
            self.assertEqual(fbx["array_values"](a), (-0.15, 0, 0.8))
            with self.assertRaises(ValueError):
                fbx["array_values"](a[:-1])

    def test_ripresa(self):
        prima = [dict(nome="A", sha256="test", presente=False)]
        dopo = [dict(prima[0], presente=True)]
        mod["verifica_piano"](dopo, prima)
        with self.assertRaises(ValueError):
            mod["verifica_piano"](prima, dopo)
        with self.assertRaises(ValueError):
            mod["verifica_piano"]([dict(prima[0], sha256="altro")], prima)

    def test_presa_e_materiali(self):
        mesh = Mock()
        box = mesh.get_bounding_box.return_value
        box.min.z, box.max.z = -15, 78
        mesh.get_num_triangles.return_value = 2
        mesh.get_editor_property.return_value = [Mock()]
        riga = dict(nome="A", materiali=1, z_cm=[-15, 78])
        mod["controlla_modello"](mesh, riga)
        for z, n in ((-45, 1), (-15, 2), (float("nan"), 1)):
            box.min.z = z
            with self.assertRaises(ValueError):
                mod["controlla_modello"](mesh, dict(riga, materiali=n))


if __name__=="__main__":
    unittest.main()
