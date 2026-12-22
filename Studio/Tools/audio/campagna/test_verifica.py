"""Prove positive e alterazioni in memoria. Nessuna registrazione o connessione."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from verifica import HERE, audio, load, validate


class TestCampagna(unittest.TestCase):
    def setUp(self):
        self.index = load("indice.json")
        self.manifest = load("manifest.json")
        self.blocks = self.manifest["blocchi"]

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            validate(self.index, self.manifest)

    def test_delivery(self):
        result = validate(self.index, self.manifest)
        self.assertEqual(
            (result["wav_controllati"], result["loop"], result["attacchi"]), (239, 79, 104)
        )

    def test_script_links(self):
        base = self.index["base"]
        script = "docs/studio/narrative/screenplay/"
        prefix = f"https://github.com/eidolon-game/eidolon-main/blob/{base}/" + script
        table = (HERE / "mappa.md").read_text(encoding="utf-8")
        for s in self.index["scene"]:
            self.assertTrue(s["fonte"].startswith(prefix))
            self.assertIn(s["fonte"], table)
            name, number = s["fonte"].removeprefix(prefix).split("#L")
            path = HERE.parents[3] / script / name
            line = path.read_text(encoding="utf-8").splitlines()[int(number) - 1]
            self.assertIn(s["id"], line)

    def test_false_ue_result(self):
        self.manifest["verificato_in_gioco"] = True
        self.reject("Stato UE")

    def test_extra_noah_attack(self):
        cues = self.blocks["20"]["mix"]["ordine"]
        entry = next(x.copy() for x in cues if x[0] == "06_Incontro")
        entry[1:3] = [38, 56]
        cues.append(entry)
        self.reject("Ingresso di Noah")

    def test_signal_in_mono(self):
        self.blocks["01"]["mix"]["misure"][0]["finestre"][1]["margine_dB"] = 4.99
        self.reject("Mascheramento")

    def test_no_import_of_guide(self):
        self.blocks["21"]["file"][-1]["importabile"] = True
        self.reject("Import")

    def test_exclusive_end(self):
        self.blocks["01"]["file"][1]["loop"]["fine_esclusa_frame"] += 1
        self.reject("Loop")

    def test_do_not_mix_endings(self):
        x = self.blocks["15"]["file"][1]
        x["scene"].append("ending_02_sc_001")
        next(s for s in self.index["scene"] if s["id"] == "ending_02_sc_001")["tracce"].append(
            x["id"]
        )
        self.reject("Ramo")

    def test_corrupt_wav(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "alterato.wav"
            p.write_bytes(b"RIFF")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                audio(p, self.blocks["01"]["file"][0])

    def test_peak(self):
        self.blocks["03"]["file"][1]["dBTP"] = -0.9
        self.reject("Picco")

    def test_missing_scene(self):
        self.index["scene"].pop()
        self.reject("Numero scene")

    def test_incomplete_rights(self):
        self.manifest["diritti"] = ""
        self.reject("Diritti")


if __name__ == "__main__":
    unittest.main()
