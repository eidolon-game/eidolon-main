"""Regressione statica. Eseguire con python -B da una radice con Source/LaGola."""
from pathlib import Path
import re
import unittest


def funzione(file, nome):
    testo = (Path("Source/LaGola") / file).read_text(encoding="utf-8")
    corpo = testo.split("void " + nome + "(", 1)[1].split("\n}", 1)[0]
    return " ".join(re.sub(r"//[^\n]*|/\*.*?\*/", "", corpo, flags=re.S).split())


class PortatoreChiave(unittest.TestCase):
    def test_caduta(self):
        codice = funzione("GolaFoe.cpp", "AGolaFoe::FellOutOfWorld")
        guardia = re.search(r"if \(!bDead && \(([^()]+)\)\) if \(AGolaGameMode\* GM = .*?"
                            r"if \(GM->CurrentFloor > 0\) \{", codice)
        self.assertIsNotNone(guardia, "Verificare le condizioni di rientro dei vivi nel piano")
        # Dopo il rilascio anticipato bPortaChiave resta vero, bCarriesKey viene azzerato.
        ruoli = {termine.strip() for termine in guardia[1].split("||")}
        self.assertEqual(ruoli, {"bBoss", "bMini", "NemesisIdx >= 0", "bCarriesKey"})
        self.assertRegex(codice[guardia.end():],
                         r"RandomWalkable\(\).*SetActorLocation\(.*StopMovementImmediately\(\);"
                         r".*return; \} Super::FellOutOfWorld\(DmgType\);")
        self.assertNotRegex(codice, r"bCarriesKey\s*=|DropKey\(|OnFoeDied\(|OnKill\(|Destroy\(")

    def test_morte_e_raccolta(self):
        for metodo in ("Hurt", "HurtBy"):
            with self.subTest(metodo=metodo):
                corpo = funzione("GolaFoe.cpp", "AGolaFoe::" + metodo)
                self.assertRegex(corpo, r"if \(HP <= 0\) \{ bDead = true; .*?GM->OnFoeDied\(this\);")
        morte = funzione("GolaGameMode.cpp", "AGolaGameMode::OnFoeDied")
        self.assertIn("if (F && F->bCarriesKey) { F->bCarriesKey = false; DropKey(F->GetActorLocation());", morte)
        premio = funzione("GolaGameMode.cpp", "AGolaGameMode::OnKill")
        self.assertIn("else if (bKeyOnMob && !KeyDrop.IsValid())", premio)
        raccolta = funzione("GolaGameMode.cpp", "AGolaGameMode::CoinsTick")
        self.assertRegex(raccolta, r"KeyDrop.Get\(\).*?Dist2D\(.*?bHasFloorKey = true; GolaTraccia\(FString::Printf\(TEXT\(\"chiave %d\"\), CurrentFloor\)\); \} K->Destroy\(\); KeyDrop = nullptr;")


if __name__ == "__main__":
    unittest.main(verbosity=2)
