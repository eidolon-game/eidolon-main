"""Verifica l'ordine degli include richiesto da UnrealBuildTool prima della compilazione."""
from pathlib import Path
import re
import unittest


def primo(testo):
    sorgente = re.sub(r"/\*.*?\*/|//[^\n]*", "", testo, flags=re.S)
    prima = re.search(r'^\s*#\s*include\s*[<"]([^">]+)[">]', sorgente, flags=re.M)
    return prima[1].split("/")[-1] if prima else None


class IncludeUnreal(unittest.TestCase):
    def test_sorgenti(self):
        modulo = Path(__file__).resolve().parents[1] / "Source/LaGola"
        controllati = set()
        for cpp in sorted(modulo.rglob("*.cpp")):
            header = cpp.with_suffix(".h")
            if header.exists():
                with self.subTest(file=cpp.name):
                    self.assertEqual(primo(cpp.read_text(encoding="utf-8-sig")), header.name)
                    controllati.add(cpp.stem)
        self.assertTrue({"GolaCharacter","GolaChest","GolaGameMode","GolaHUD"} <= controllati)
        print(len(controllati), "coppie controllate")

    def test_rileva_traccia_anticipata(self):
        fuori_ordine = '// #include "GolaHUD.h"\n/* #include "GolaHUD.h" */\n#include "GolaTraccia.h"\n#include "GolaHUD.h"'
        self.assertNotEqual(primo(fuori_ordine),"GolaHUD.h")


if __name__ == "__main__":
    unittest.main()
