"""Verifica offline degli originali e dei vincoli della procedura di importazione."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "Content/Python/gola_unione_superfici.py"
source_list = runpy.run_path(str(SCRIPT))["source_list"]


class Superfici(unittest.TestCase):
    def test_bad_index(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            index = path/"index.json"
            index.write_text('{"Content_Raw/Textures/../x.png":"1234"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Indice"):
                source_list(path, index)

    def test_modified_input(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            folder = path/"Textures"
            folder.mkdir()
            entries = {}
            for i in range(54):
                name = f"sample_{i}_D.png"
                (folder/name).write_bytes(b"fixture")
                entries[f"Content_Raw/Textures/{name}"] = hashlib.sha256(b"fixture").hexdigest()
            serialized = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
            index = path/"index.json"
            index.write_bytes(serialized)
            with patch.dict(source_list.__globals__, INDEX=hashlib.sha256(serialized).hexdigest()):
                self.assertEqual(len(source_list(path, index)), 54)
                (folder/"sample_53_D.png").write_bytes(b"modified")
                with self.assertRaisesRegex(ValueError, "Sorgente"):
                    source_list(path, index)

    @unittest.skipUnless(os.environ.get("GOLA_ORIGINALI") and os.environ.get("GOLA_INDICE_ORIGINALI"),
                         "Serve la consegna locale")
    def test_private_sets(self):
        rows = source_list(Path(os.environ["GOLA_ORIGINALI"]), Path(os.environ["GOLA_INDICE_ORIGINALI"]))
        self.assertEqual(len({dest for _, dest, _ in rows}), 54)
        groups = {}
        for path, dest, _ in rows:
            self.assertEqual(dest, "/Game/LaGola/Textures/"+path.stem)
            name, channel = path.stem.rsplit("_", 1)
            groups.setdefault(name, set()).add(channel)
        self.assertEqual(len(groups), 18)
        self.assertTrue(all(v == {"D", "N", "R"} for v in groups.values()))


if __name__ == "__main__":
    unittest.main()
