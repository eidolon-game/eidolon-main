"""Controlli sui sorgenti e sulla geometria. Non avvia Unreal."""
from pathlib import Path
import unittest

SRC = Path(__file__).resolve().parents[1] / "Source" / "LaGola"


def leggi(nome):
    return (SRC / nome).read_text(encoding="utf-8-sig")


casa = leggi("GolaGameMode.cpp")
scena = leggi("GolaGenitoreScena.cpp")
nemici = leggi("GolaFoe.cpp")
finale = leggi("GolaFinale.cpp")
famiglia = leggi("GolaFamigliaFinale.inl")
aspetto = famiglia.split("static void AspettoRialzato(")[1].split("static void Fondo(")[0]
onda = finale.split("auto MzOndata =")[1].split("return Creati;")[0]


class AspettoGenitori(unittest.TestCase):
    def test_stesso_corpo_casa_fondo_e_servo(self):
        self.assertIn('bIsaia ? TEXT("Cittadino_1") : TEXT("Cittadino_2")', scena)
        for id_casa, nome, titolo, numero in (
            ("papa", "Isaia", "servo", 1), ("mamma", "Eva", "serva", 2)
        ):
            with self.subTest(nome=nome):
                corpo = f"Cittadino_{numero}"
                ruolo = f"{nome}, {titolo} di Abel"
                self.assertRegex(casa, rf'fam_{id_casa}"\), TEXT\("[^"]*\({nome}\)"\), TEXT\("{corpo}"\)')
                self.assertIn(f'EGenitore::{nome}) G.Name = TEXT("{ruolo}")', onda)
                self.assertIn(f'TEXT("{ruolo}"),TEXT("{corpo}")', nemici)
                self.assertIn(f'/Game/LaGola/Creatures/{corpo}/SK_{corpo}.SK_{corpo}', aspetto)
        self.assertIn('TEXT("Servo di Abel"),TEXT("Cittadino_3")', nemici)
        self.assertIn('Chi == EGenitore::Isaia', aspetto)
        self.assertIn('Corpo->GetPathName() != Atteso', aspetto)

    def test_una_sola_vittima_dopo_la_ferita(self):
        selezione = famiglia.split("static EGenitore Rialzato(")[1].split("static void AspettoRialzato(")[0]
        for chiave in ("fin_alleanza", "fam_servi", "fin_genitore_ferito"):
            self.assertIn(f'Contains(TEXT("{chiave}"))', selezione)
        self.assertIn("!Strage(GM)", selezione)
        self.assertIn('EGenitore::Isaia && GM->Flags.Contains(TEXT("fam_morta_mamma"))) return EGenitore::Eva', selezione)
        self.assertIn('EGenitore::Eva && GM->Flags.Contains(TEXT("fam_morto_papa"))) return EGenitore::Isaia', selezione)
        self.assertIn("Padre == Madre", famiglia)
        self.assertIn("bRiusa && (Precedente->ActorHasTag(Caduto)", scena)
        self.assertIn("Attori.AddUnique(Figura)", scena)
        self.assertIn("Precedente->Destroy()", scena)
        self.assertIn('GM->Flags.Contains(TEXT("fin_villaggio"))', famiglia)
        self.assertIn('if (!bSonno) GolaGenitoreScena(', famiglia)

    def test_solo_servo_riconosciuto_dopo_costruzione(self):
        ordine = ("for (const FTransform& Uscita", "Rialzato(this)", "F->FinishSpawning(Uscita)",
                  "if (!IsValid(F)", "if (MzRialzato != GolaFamigliaFinale::EGenitore::Assente)",
                  "AspettoRialzato(F, MzRialzato)", 'Flags.Add(TEXT("fam_servi"))', "FinServi.Add(F)")
        pos = [onda.index(k) for k in ordine]
        self.assertEqual(pos, sorted(pos))
        self.assertEqual(finale.count("AspettoRialzato("), 1)
        self.assertIn("TexturizeCreature(GetMesh()", nemici)
        self.assertIn("Figura->EmptyOverrideMaterials()", aspetto)
        for testo in ("SpawnActor", "SetActor", "SetCapsule", "SetSkeletalMesh", "PlayAnimation",
                      "Flags.", "Flags->", "Destroy(", "SetCollision", "LoadObject", "Def.", "Rand"):
            self.assertNotIn(testo, aspetto)

    def test_scala_e_suolo_senza_accumulo(self):
        self.assertIn("GetImportedBounds()", aspetto)
        self.assertIn("Altezza >= 1. && Altezza <= 2.5 ? 100. : 1.", aspetto)
        self.assertIn("SetRelativeScale3D(FVector(Scala))", aspetto)
        self.assertIn("-Capsula->GetUnscaledCapsuleHalfHeight() - (Limiti.Origin.Z - Limiti.BoxExtent.Z) * Scala", aspetto)
        for origine, meta in ((.88477, .91325), (.80806, .839), (88.477, 91.325), (80.806, 83.9)):
            scala = 100 if 1 <= 2 * meta <= 2.5 else 1
            self.assertTrue(165 < 2 * meta * scala < 185)
            for capsula in (80, 90, 110):
                z = -capsula - (origine - meta) * scala
                self.assertAlmostEqual(z + (origine - meta) * scala, -capsula)


if __name__ == "__main__":
    unittest.main()
