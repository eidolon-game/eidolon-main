"""Prova strutturale e verifica facoltativa degli archivi generati da Unreal."""
import importlib.util
import os
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("proprieta", Path(__file__).with_name("test_proprieta_archivio.py"))
pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pr)
CAMPI = [
    ("Appearance", "FGolaAppearance", "Look",
     "Corporatura Muscoli Grasso Torace Seno Vita Fianchi Glutei Mani Gambe Cosce Polpacci Piedi Collo Testa "
     "Zigomi Mento Naso NasoLargo Occhi OcchiDist Bocca Labbra Orecchie Fronte Tatuaggi Trucco Piercing CornaCurva"),
    ("Gear", "FGolaArmaValori", "Armi[0].V", "Resistenza Velocita Magia"),
    ("Gear", "FGolaArma", "Armi[0]", "WHPMax"),
    ("Mounts", "FGolaCavalcatura", "Stalla[0]", "Resistenza Coraggio Carico Fame Salute"),
    ("NPC", "FNpcRoutineStep", "Npcs[0].Routine[0]", "H1"),
    ("NPC", "FGolaNpcState", "Npcs[0]",
     "Coscienza Estroversione Gradevolezza Nevroticismo ValPieta ValAvidita ValConcilio ValGola "
     "Fiducia Paura Rispetto Romance bMet bOffended bLeftTown"),
    ("Weapons", "FGolaWeaponStats", "WStats", "Fuoco Gelo Tuono Sacro Vuoto Bestia Spirito NonMorto"),
]


class ArchivioInterno(unittest.TestCase):
    def test_singole(self):
        for file, tipo, _, nomi in CAMPI:
            testo = (pr.SRC / f"Gola{file}.h").read_text(encoding="utf-8-sig")
            corpo = testo.split(f"struct {tipo} {{", 1)[1].split("\n};", 1)[0]
            self.assertFalse(pr.multipli(corpo))
            for nome in nomi.split():
                self.assertRegex(corpo, rf"UPROPERTY\([^)]*\)\s+(float|int32|bool)\s+{nome}\s*=")

    def test_memoria(self):
        self.assertEqual(sum(len(x.split()) for *_, x in CAMPI), 62)
        prima, dopo = pr.INL.split("const UGolaSaveGame* Letto = Decodifica(Dati, &Motivo);")
        for _, _, via, nomi in CAMPI:
            for nome in nomi.split():
                self.assertIn(f"Campione->{via}.{nome} = ", prima)
                self.assertIn(f"Letto->{via}.{nome} != Campione->{via}.{nome}", dopo)
        self.assertLess(dopo.index("Letto->Npcs.Num() != 1"), dopo.index("Letto->Npcs[0].Routine.Num() != 1"))

    @unittest.skipUnless(os.getenv("GOLA_UHT"), "UHT facoltativo")
    def test_generato(self):
        for file, tipo, _, nomi in CAMPI:
            gen = (Path(os.environ["GOLA_UHT"]) / f"Gola{file}.gen.cpp").read_text(encoding="utf-8-sig")
            with self.subTest(tipo=tipo):
                self.assertEqual(pr.omessi(gen, tipo, nomi.split()), [])


if __name__ == "__main__":
    unittest.main()
