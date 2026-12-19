"""Prove sintetiche sui controlli prima e durante l'importazione."""
from pathlib import Path
import runpy
import unittest
from unittest.mock import Mock

mod = runpy.run_path(str(Path(__file__).resolve().parents[1] / "Content/Python/gola_cripte_rig.py"))


class Originali(unittest.TestCase):
    def fbx(self, ruoli):
        f = Mock()
        f.name = "SK_Creatura.fbx"
        f.read_bytes.return_value = b"Kaydara FBX Binary  \0\x1a\0LimbNode Cluster Skin " + b" ".join(
            b"Armature|" + r.encode() + b"\0\x01AnimStack" for r in ruoli)
        return f

    def test_sorgente(self):
        self.assertEqual(len(set(mod["NOMI"])), 12)
        self.assertEqual(mod["leggi_fbx"](self.fbx(mod["RUOLI"]))["clip"], sorted(mod["RUOLI"]))

    def test_clip_incomplete(self):
        for ruoli in (mod["RUOLI"] - {"Idle"}, list(mod["RUOLI"]) + ["Attack"]):
            with self.assertRaises(ValueError):
                mod["leggi_fbx"](self.fbx(ruoli))

    def test_ruoli(self):
        for base in ("SK_X_Armature_Shoot_Bow", "Armature|Shoot_Bow", "A_X_Shoot_Bow"):
            self.assertEqual(mod["ruolo"](base, "X", ["Bow", "Shoot_Bow"]), "Shoot_Bow")
        with self.assertRaises(ValueError):
            mod["ruolo"]("Armature_Salta", "X", ["Walk"])

    def test_scheletro_e_durata(self):
        clip = Mock()
        clip.get_editor_property.return_value = "X"
        clip.get_play_length.return_value = 1.0
        mod["verifica_clip"](clip, "X")
        with self.assertRaises(ValueError):
            mod["verifica_clip"](clip, "Y")
        clip.get_play_length.return_value = 0.0
        with self.assertRaises(ValueError):
            mod["verifica_clip"](clip, "X")


if __name__ == "__main__":
    unittest.main()
