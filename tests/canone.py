"""Verifica i nomi pubblici dei due percorsi senza rinominare gli ID tecnici."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


class StoryNames(unittest.TestCase):
    def test_manifest(self):
        manifest = read("Content/Eidolon/Data/campaign.json")
        chapters = json.loads(manifest)["chapters"]
        self.assertEqual(chapters[0]["region"], "Valdris")
        self.assertEqual(chapters[0]["region_en"], "Valdris")
        for field in ("objective", "objective_it"):
            self.assertIn("Valdris", chapters[0][field])
            self.assertTrue(any("Noah" in c.get(field, "") for c in chapters))
        self.assertNotRegex(manifest, r"\b(?:Abel|Soglia)\b")

    def test_campaign_strings(self):
        texts = []
        root = ROOT / "Source/Eidolon"
        for path in root.rglob("*"):
            if path.suffix not in {".h", ".cpp", ".inl"}:
                continue
            for string in re.findall(r'"([^"\n]*)"', read(path)):
                # Titoli dei piani 11 e 21. Qui soglia significa ingresso.
                if string.startswith(("Soglia della Foresta Sepolta", "Soglia di cava")):
                    continue
                self.assertNotRegex(string, r"\b(?:Abel|Soglia)\b", str(path))
                texts.append(string)
        for word in ("Noah", "Valdris", "route_target_noah"):
            self.assertTrue(any(word in t for t in texts), word)

    def test_gola_retains_story(self):
        self.assertIn('ShowArea(TEXT("SOGLIA")', read("Source/LaGola/GolaGameMode.cpp"))
        family = read("Source/LaGola/GolaFamily.cpp")
        self.assertRegex(family, r'TEXT\("[^"\n]*\bAbel\b')
        self.assertIn('TEXT("abel_visto")', family)


if __name__ == "__main__":
    unittest.main()
