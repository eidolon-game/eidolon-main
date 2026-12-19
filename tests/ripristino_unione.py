"""Lotti sintetici, nessun accesso alle consegne private."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
import ripristina_unione as union


class Unione(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.root = base / "progetto"
        self.src = base / "deposito"
        self.map = "Content/LaGola/Maps/Gola.umap"
        self.npc = "Content/LaGola/NPC/Umani/SK_Test.uasset"
        lots = []
        for folder, rel, options in [("mappa", self.map, {}), ("npc", self.npc, {"personaggi": True})]:
            path = self.src / folder / "Risorse" / rel
            path.parent.mkdir(parents=True)
            path.write_bytes(b"test")
            index = self.src / folder / "indice.json"
            index.write_text(json.dumps({rel: union.delivery.digest(path)}), encoding="utf-8")
            lots.append((folder, index.name, 1, union.delivery.digest(index), options))
        for change in (patch.object(union.delivery, "ROOT", self.root),
                       patch.object(union, "LOTS", lots),
                       patch.dict(union.delivery.PERSONAGGI, {lots[-1][3]: ("Content/LaGola/NPC/Umani/", 1)})):
            change.start()
            self.addCleanup(change.stop)

    def test_verifica_e_ripetizione(self):
        with self.assertRaises(RuntimeError):
            union.prepare(self.src, True)
        self.assertFalse(self.root.exists())
        for check in [False, True, False]:
            self.assertEqual(union.prepare(self.src, check), 2)

    def test_ultimo_lotto_alterato(self):
        (self.src / "npc/Risorse" / self.npc).write_bytes(b"diverso")
        with self.assertRaises(ValueError):
            union.prepare(self.src)
        self.assertFalse(self.root.exists())

    def test_indice_estraneo(self):
        (self.src / "npc/indice.json").write_text("{}", encoding="utf-8")
        with self.assertRaises(ValueError):
            union.prepare(self.src)
        self.assertFalse(self.root.exists())

    def test_conflitto_finale(self):
        dst = self.root / self.npc
        dst.parent.mkdir(parents=True)
        dst.write_bytes(b"locale")
        with self.assertRaises(RuntimeError):
            union.prepare(self.src)
        self.assertFalse((self.root / self.map).exists())
        self.assertEqual(dst.read_bytes(), b"locale")


if __name__ == "__main__":
    unittest.main()
