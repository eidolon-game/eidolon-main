"""Controlli del suolo senza avviare Unreal. GOLA_ORIGINALI abilita il lotto privato."""
import hashlib
import operator
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = runpy.run_path(str(ROOT / "Content/Python/gola_suolo_cenere.py"))
FILES = SCRIPT["FILES"]


def weight(x, dirt):
    return SCRIPT["paving_weight"](x, dirt, operator.mul, operator.add, lambda v: min(1.0, max(0.0, v)))


class SuoloCenere(unittest.TestCase):
    def test_intervallo_e_raccordo(self):
        for texel in range(256):
            row = [weight(x / 255, texel / 255) for x in range(256)]
            self.assertEqual(row[0], 0.0)
            self.assertEqual(row[-1], 1.0)
            self.assertEqual(row, sorted(row))
            # Strade larghe da 290 a 520 cm. La prima campata è larga un terzo.
            soft = sum(0 < alpha < 1 for alpha in row) / 255
            self.assertGreater(soft * 290 / 3, 35)
            self.assertLess(soft * 520 / 3, 70)
            self.assertEqual(row[180], 1.0)

    def test_traccia_irregolare(self):
        self.assertLess(weight(0.35, 0.01), 0.25)
        self.assertGreater(weight(0.35, 0.17), 0.8)

    def test_sei_sorgenti_distinti(self):
        self.assertEqual(len(set(FILES.values())), 6)
        for family in ("PHforestground04", "PHrockyterrain02", "PavingStones070"):
            for channel in ("C", "N"):
                self.assertRegex(FILES[f"{family}_{channel}"], r"^[0-9a-f]{64}$")

    def test_file_alterato_o_mancante(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp)
            (raw / "Tex").mkdir()
            synthetic = {}
            for name in FILES:
                payload = name.encode()
                (raw / "Tex" / f"T_Gola_{name}.jpg").write_bytes(payload)
                synthetic[name] = hashlib.sha256(payload).hexdigest()
            with patch.dict(FILES, synthetic):
                files = SCRIPT["originals"](raw)
                self.assertEqual(set(files), set(FILES))
                files["PHforestground04_C"].write_bytes(b"modificato")
                with self.assertRaisesRegex(ValueError, "PHforestground04_C"):
                    SCRIPT["originals"](raw)
            with self.assertRaises(FileNotFoundError):
                SCRIPT["originals"](raw / "Tex")

    @unittest.skipUnless(os.getenv("GOLA_ORIGINALI"), "Richiede gli originali locali")
    def test_lotto_reale(self):
        files = SCRIPT["originals"](os.environ["GOLA_ORIGINALI"])
        self.assertEqual(len(files), 6)


if __name__ == "__main__":
    unittest.main()
