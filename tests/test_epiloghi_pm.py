"""Contratti dei punti di ingresso. Le prove in gioco restano separate."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "Source/LaGola"
zero, fine, mode, hud, foe = [
    (ROOT / p).read_text(encoding="utf-8-sig") for p in
    ("GolaFinaleZero.inl", "GolaFinale.cpp", "GolaGameMode.cpp", "GolaHUD.cpp", "GolaFoe.cpp")
]


class Epiloghi(unittest.TestCase):
    def test_casa_e_condizioni(self):
        for s in ("CurrentFloor != 0", "casa_mia", "FinFase != 0", "fin_iniziato",
                  "ninna_nyx", "ninna_erebo", "fam_fatto", "FamPositive >= 2",
                  "World.Onore < 0.f", "World.Onore >= 0.f", "fam_morta_mamma",
                  "fam_sparito_papa", "fam_morto_papa", "fam_sparita_mamma"):
            self.assertIn(s, zero.split("void Chiudi")[0])

    def test_doppia_conferma(self):
        self.assertIn("if (Idx == 0)", zero)
        for k in ("zero_conferma_casa", "zero_conferma_mira"):
            self.assertIn(k, zero.split("if (Idx != 1) return;")[0])
            self.assertIn(k, zero.split("if (Idx != 1) return;")[1])
        self.assertIn("Conferma e resta", zero)

    def test_dissolvenza(self):
        casa = zero.split("if (Idx != 1) return;")[1].split("else if")[0]
        self.assertIn("FadeNero(", casa)
        self.assertIn("zero_ascolto", casa)
        for s in ("Spawn", "PlayAnim", "Hurt(", "Die(", "GolaSfx"):
            self.assertNotIn(s, casa)
        ascolto = hud.split('TEXT("zero_ascolto")')[1].split("DetectDevice();")[0]
        self.assertIn("DrawRect(FLinearColor::Black", ascolto)
        self.assertIn("Telefono Amico Italia", ascolto)
        self.assertIn("if (GM->FadeNeroT > 0.f) return;", ascolto)

    def test_giudizio_persiste(self):
        self.assertIn('MzMira && MzMira->bDead', fine)
        self.assertIn('SaveGame(TEXT("zero_mira_vinta"))', fine)
        self.assertLess(zero.index("zero_mira_vinta"), zero.index("SpawnActorDeferred"))
        self.assertIn('FinFase != 6 || !Flags.Contains(TEXT("zero_mira")) || !Flags.Contains(TEXT("zero_mira_vinta"))', zero)
        self.assertNotIn("FinDuelloMira->bDead", zero)

    def test_zero_non_certifica_centouno(self):
        self.assertNotIn("GolaTraccia(", zero)
        self.assertNotIn("EnterFinale()", zero)
        self.assertIn('Flags.Add(TEXT("finale_fatto"))', zero)
        self.assertIn('SaveGame(TEXT("finale_zero"))', zero)

    def test_verso_prima_della_scelta(self):
        inter = mode.split("void AGolaGameMode::Interact(")[1]
        self.assertLess(inter.index("GolaIndizioDialogo("), inter.index("ZeroInvito(K)"))
        self.assertIn("!bMzCullaVuota && DeepestFloor >= 1", mode)

    def test_soglia_colpo_fatale(self):
        self.assertIn("MzFin->FinAbel.Get() == this", foe)
        self.assertIn("HP = FMath::Max(HP, MaxHP / 3.f)", foe)
        self.assertIn("MzFin->FinPasso != 2", foe)
        self.assertIn("A->HP <= A->MaxHP / 3.f", fine)

    def test_chiusura_senza_seconda_morte(self):
        canto = fine.split("bool GolaConfermaCanto(")[1].split("namespace GolaEpilogo")[0]
        self.assertIn("Vivo->Destroy()", canto)
        self.assertNotIn("Vivo->Die(", canto)
        self.assertNotIn('Flags.Add(TEXT("coppia_morta"))', canto)
        self.assertLess(canto.index("GolaTraccia(Patto)"), canto.index("SaveGame("))


if __name__ == "__main__":
    unittest.main()
