"""Da radice progetto, eseguire con python -B tests/test_finale_soglia.py."""
from pathlib import Path
import re
import unittest


def sorgente(nome):
    return (Path("Source/LaGola") / nome).read_text(encoding="utf-8-sig")


class FinaleSoglia(unittest.TestCase):
    def test_identita(self):
        self.assertRegex(sorgente("GolaNPC.cpp"),
                         r'Npc\(TEXT\("brannoc"\),\s*TEXT\("Brannock"\),\s*S::Nano,\s*TEXT\("fabbro"\)')
        self.assertIn('TEXT("Abel, Signore dello Xilabà")', sorgente("GolaFinale.cpp"))

    def test_risveglio_al_centro_di_soglia(self):
        finale = sorgente("GolaFinale.cpp")
        scena = finale.split('ShowArea(TEXT("IL GIGANTE DELLA GOLA")', 1)[1]
        messaggio = re.search(r'Msg\(TEXT\("([^"]+)"\)\)', scena).group(1)
        self.assertNotRegex(messaggio.casefold(), r"porta nord|(?:sopra|oltre|fuori) (?:le |dalle )?mura")
        self.assertIn("Nel cuore di Soglia", messaggio)
        self.assertIn("Sulla sua spalla c'è Abel.", messaggio)


if __name__ == "__main__":
    unittest.main()
