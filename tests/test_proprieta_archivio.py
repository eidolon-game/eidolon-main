"""Controlli sui campi persistenti. GOLA_UHT può puntare alla directory dei .gen.cpp."""
from pathlib import Path
import os
import re
import unittest

SRC = Path(__file__).resolve().parents[1] / "Source" / "LaGola"
HEADER = (SRC / "GolaSave.h").read_text(encoding="utf-8-sig")
INL = (SRC / "GolaRipresaSicura.inl").read_text(encoding="utf-8-sig")
MANCANTI = """MaxHP Stamina MaxStamina Vuoto Lacer Sete XP StatVita StatStamina StatForza
StatDestrezza StatSpirito FreePoints PerkPoints Potions AcquaBenedetta MountsOwned MountKind
BountyHave BountyFloor BountyPay BountyPts WeaponABS ReStagno DeepestFloor SaleCollected""".split()


def multipli(header):
    return re.findall(r"UPROPERTY\([^)]*\)\s+(?:uint8|int32|float|bool|FString)\s+[^;]*,\s*\w+\s*(?=[=,;])", header)


def omessi(codice, tipo, nomi):
    return [n for n in nomi if not re.search(
        rf"STRUCT_OFFSET\(\s*{tipo}\s*,\s*{n}\s*\)|\(\({tipo}\*\)Obj\)->{n}\s*=\s*1;", codice)]


class Persistenza(unittest.TestCase):
    def test_singoli(self):
        self.assertTrue(multipli("UPROPERTY() int32 X = 0, Y = 1;"))
        self.assertFalse(multipli(HEADER))
        for campo in MANCANTI:
            self.assertRegex(HEADER, rf"UPROPERTY\(\)\s+(float|int32)\s+{campo}\b")

    def test_prova_memoria(self):
        self.assertEqual(len(set(MANCANTI)), 26)
        prima, dopo = INL.split("const UGolaSaveGame* Letto = Decodifica(Dati, &Motivo);")
        for campo in MANCANTI:
            valore = re.search(rf"Campione->{campo} = ([^;]+);", prima)[1]
            originale = re.search(rf"\b{campo} = ([^;]+);", HEADER)[1]
            self.assertNotEqual(float(valore.rstrip("f")), float(originale.rstrip("f")), campo)
            self.assertIn(f"Letto->{campo} !=", dopo)

    def test_tutela(self):
        for funzione, ritorno in [("ELettura Leggi(", "ELettura::Errore"), ("bool Preparato(", "false")]:
            corpo = INL.split(funzione, 1)[1].split("}", 1)[0].split("{", 1)[1].strip()
            self.assertTrue(corpo.startswith(f"if (bProvaFallita) return {ritorno};"))
        self.assertIn('if (Decodifica(Dati, &Motivo)) return Ko(TEXT("conflitto_accettato"))', INL)
        self.assertIn('FCString::Strcmp(Motivo, TEXT("stato"))', INL)

    def test_generato_incompleto(self):
        vecchio = "STRUCT_OFFSET(UGolaSaveGame, Checkpoint)"
        self.assertEqual(omessi(vecchio, "UGolaSaveGame", ["Checkpoint", "DeepestFloor"]), ["DeepestFloor"])

    @unittest.skipUnless(os.getenv("GOLA_UHT"), "UHT facoltativo")
    def test_generato(self):
        uht = (Path(os.environ["GOLA_UHT"]) / "GolaSave.gen.cpp").read_text(encoding="utf-8-sig")
        nomi = re.findall(r"UPROPERTY\(\)\s+[\w<>, ]+?\s+(\w+)\s*[=;]", HEADER)
        self.assertEqual(len(nomi), HEADER.count("UPROPERTY()"))
        self.assertEqual(omessi(uht, "UGolaSaveGame", nomi), [])


if __name__ == "__main__":
    unittest.main()
