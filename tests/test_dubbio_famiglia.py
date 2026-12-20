"""LG-TRAMA-FAM. Eseguire con python -B tests/test_dubbio_famiglia.py -v.
Analisi dei sorgenti e simulazione dei bivi. Non avvia il motore e non scrive salvataggi.
"""
from pathlib import Path
import itertools
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "Source/LaGola"
INTEGRATA = (MOD / "GolaGameMode.cpp").is_file()
BASE = ROOT if INTEGRATA else ROOT.parents[1] / "LG_TRAMA_01/repo"


def leggi(rel):
    p = ROOT / rel
    if p.is_file():
        return p.read_text(encoding="utf-8-sig")
    return subprocess.check_output(
        ["git", "--no-optional-locks", "show", "866c243:" + rel], cwd=BASE
    ).decode("utf-8-sig")


cpp, logica, api, gm, av, zero = (
    leggi("Source/LaGola/" + f) for f in (
        "GolaFamily.cpp", "GolaDubbio.inl", "GolaDubbio.h", "GolaGameMode.cpp",
        "GolaOutpost.cpp", "GolaFinaleZero.inl"))
trama = leggi("docs/gola/Docs/Lore/TRAMA.md")
giorno = cpp.split("void AGolaGameMode::FamilyDay()")[1].split("FString AGolaGameMode::FamilyLine")[0]
indagine = logica.split("static void Indagine(")[1].split("static void Offerta(")[0]
mira = logica.split("static void Mira(")[1].split("static void Indagine(")[0]
piano = logica.split("void GolaDubbioPiano(")[1].split("bool GolaDubbioVisita(")[0]
grata = logica.split("bool GolaDubbioGrata(")[1].split("FString GolaDubbioTenutaria(")[0]


class Sorgenti(unittest.TestCase):
    def test_api_e_stato(self):
        for nome in ("Inizio", "Piano", "Visita", "Grata", "Tenutaria"):
            self.assertIn("GolaDubbio" + nome + "(", api)
            self.assertIn("GolaDubbio" + nome + "(", logica)
        for token in ("S->Flags = Flags.Array()", "TSet<FString>(S->Flags)",
                      "S->FamPosDay = FamPosDay", "FamPosDay = S->FamPosDay",
                      "S->FamPositive = FamPositive", "FamPositive = S->FamPositive",
                      "S->FamPath = FamPath", "FamPath = S->FamPath"):
            self.assertIn(token, gm)
        self.assertIn('#include "GolaDubbio.inl"', cpp)
        self.assertIn('Ch.Flag.StartsWith("famd_")', gm)
        self.assertIn('F.StartsWith(TEXT("famd_dub_"))', cpp)
        self.assertIn('Corrente.Choices.ContainsByPredicate', logica)
        self.assertEqual((cpp + logica).count("FMath::RandBool()"), 1)
        self.assertIn('else if (!F.Contains(TEXT("fam_dubbio_mamma")))', logica)
        self.assertIn('if (F.Contains(TEXT("fam_dubbio_papa")))', logica)

    def test_visite_e_soglie(self):
        self.assertIn("a una visita su tre", trama)
        self.assertIn('Flags.Remove(TEXT("fam_visita_due"))', logica)
        self.assertIn('Flags.Remove(TEXT("fam_visita_una"))', logica)
        self.assertLess(logica.index("fam_conf_latte"), logica.index("fam_conf_cane"))
        self.assertLess(logica.index("fam_conf_cane"), logica.index("fam_conf_lune"))
        for frase in ("Te lo ricordi quando è nato Abel?", "Pioveva", "Non me lo ricordo.",
                      "Indaghiamo.", "Lascia stare", "La culla è tiepida"):
            self.assertIn(frase, logica)
        self.assertIn("GM->DeepestFloor < 50", logica)
        self.assertIn("GM->MajorBrainOf(50)", logica)
        self.assertIn("!GM->Brains[Padrone].bAlive", logica)
        self.assertIn('Boss(TEXT("Hafgufa"), TEXT("Hafgufa l\'Arcipelago"), 50, false', gm)
        self.assertIn("!Bosses[i].bMini", gm)
        self.assertIn("GM->DeepestFloor >= 60 && !bPrima", piano)
        self.assertIn('if (Azione == TEXT("famd_dub_agisci")) Indagine(GM);', logica)
        self.assertNotIn("Indagine(", giorno)
        self.assertNotIn("mira_morta", giorno)
        self.assertNotIn("fam_fatto", giorno)
        self.assertNotIn("DeepestFloor >= 30", giorno)

    def test_due_prove_e_ritorno(self):
        notte = logica.split("static void Notte(")[1].split("static void Mira(")[0]
        self.assertLess(notte.index("La sera"), notte.index("La notte"))
        self.assertLess(notte.index("Nel catino un uomo adulto"), notte.index("Non ha l’ombelico"))
        self.assertLess(notte.index("Non ha l’ombelico"), notte.index("Il mattino"))
        self.assertIn('Flags.Add(TEXT("fam_notte_in_attesa"))', indagine)
        self.assertIn('Flags.Remove(TEXT("fam_notte_in_attesa"))', logica)
        self.assertIn('Flags.Contains(TEXT("fam_indagine"))', logica)
        self.assertIn('GM->ExitInterior()', indagine)
        self.assertIn("GM->FamPosDay + 3", piano)
        self.assertIn("GM->FamPositive = 2", piano)
        self.assertIn("FamPositive < 2", cpp)

    def test_bivi_e_indizi(self):
        self.assertIn("Morte(GM, bStrage ? !bPapa : bPapa)", indagine)
        self.assertIn('bPapa ? TEXT("fam_sparito_papa") : TEXT("fam_sparita_mamma")', indagine)
        for flag in ("fam_morto_mamma", "fam_morta_mamma", "fam_morto_papa", "fam_strage_a",
                     "fam_strage_b", "fam_rapito", "fam_fogne_indizio", "fam_fogne_incontro"):
            self.assertIn(flag, logica)
        self.assertIn("fam_morta_mamma", zero + gm)
        self.assertIn("fam_sparita_mamma", zero)
        self.assertIn("DeepestFloor >= 55", mira)
        self.assertIn('Flags.Contains(TEXT("mira_morta"))', indagine)
        self.assertIn("DeepestFloor >= 85", piano)
        self.assertIn("DeepestFloor < 85", grata)
        self.assertIn("È stato il piccolo", grata)
        self.assertNotIn("Monete", grata)
        self.assertIn("sale nero", logica.split("FString GolaDubbioTenutaria")[1])
        self.assertNotRegex(cpp + logica, "Casa del Velluto|fam_servi|mira_rapita")
        self.assertIn('Flags.Add(TEXT("mira_trovata"))', gm)
        self.assertIn('Flags.Add(TEXT("massacro_velluto"))', gm)

    def test_delimitatori(self):
        for testo in (cpp, logica, api):
            pulito = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"', "", testo, flags=re.S)
            pila = []
            for ch in pulito:
                if ch in "([{":
                    pila.append(ch)
                elif ch in ")]}":
                    self.assertTrue(pila)
                    self.assertEqual(pila.pop(), {")": "(", "]": "[", "}": "{"}[ch])
            self.assertEqual(pila, [])


class Simulazione(unittest.TestCase):
    def test_famiglie(self):
        # Riflette i punti di transizione letti nel sorgente, confrontati con le soglie del canone.
        primo = int(re.search(r"DeepestFloor < (\d+)", logica)[1])
        forza = int(re.search(r"DeepestFloor >= (\d+) && !bPrima", piano)[1])
        lutto = int(re.search(r"DeepestFloor >= (\d+) && !GM->Flags", mira)[1])
        ritardo = int(re.search(r"FamPosDay \+ (\d+)", piano)[1])
        rapimento = int(re.search(r"DeepestFloor >= (\d+) && GM->Flags", piano)[1])
        for dubita, karma, richiesta in itertools.product(("papa", "mamma"), (-1, 0, 1), (49, 50, 54, 55, 59, 60, 61, None)):
            altro = "mamma" if dubita == "papa" else "papa"
            atteso = richiesta if richiesta in (50, 54, 55, 59) else 60
            notte, morte, partita, esito = None, None, None, None
            flags = {"fam_dubbio_" + dubita}
            for p in range(1, 102):
                for hafgufa_viva in ((True, False) if p == 50 else (p < 50,)):
                    if p >= lutto and karma < 0 and morte is None:
                        morte = p
                        flags.add("mira_morta")
                    if p >= primo and not hafgufa_viva and notte is None and (p == richiesta or p >= forza):
                        notte = p
                        flags.add("fam_indagine")
                        flags.add("fam_morto_" + (altro if karma < 0 else dubita))
                        if karma < 0:
                            esito = "b" if "mira_morta" in flags else "a"
                            flags.add("fam_strage_" + esito)
                            if esito == "a":
                                flags.add("fam_rapito")
                    if hafgufa_viva:
                        self.assertIsNone(notte)
                    if notte and karma >= 0 and p >= notte + ritardo and partita is None:
                        partita = p
                    if p >= rapimento and esito == "b":
                        flags.add("fam_rapito")
                    if p in (50, 54, 55, 60, 84, 85):
                        flags = set(sorted(flags))  # ricostruzione delle chiavi alla ripresa
                    self.assertEqual("mira_morta" in flags, karma < 0 and p >= 55)
                    self.assertEqual("fam_rapito" in flags, esito == "a" or (esito == "b" and p >= 85))
            self.assertEqual(notte, atteso)
            self.assertEqual(morte, 55 if karma < 0 else None)
            self.assertEqual(partita, None if karma < 0 else atteso + 3)
            self.assertEqual(esito, None if karma >= 0 else "a" if atteso < 55 else "b")
            self.assertEqual(flags & {"fam_morto_papa", "fam_morto_mamma"},
                             {"fam_morto_" + (altro if karma < 0 else dubita)})
            self.assertLessEqual(len(flags & {"fam_strage_a", "fam_strage_b"}), 1)

    def test_rinvio_e_visite(self):
        viste = []
        stato = set()
        for visita in range(1, 16):
            if "fam_visita_due" in stato:
                stato.remove("fam_visita_due")
                viste.append(visita)
            elif "fam_visita_una" in stato:
                stato = {"fam_visita_due"}
            else:
                stato = {"fam_visita_una"}
            stato = set(stato)
        self.assertEqual(viste, [3, 6, 9, 12, 15])


if INTEGRATA:
    class Innesti(unittest.TestCase):
        def test_chiamanti(self):
            for nome in ("Inizio", "Piano", "Visita", "Grata", "Tenutaria"):
                self.assertIn("GolaDubbio" + nome + "(this)", gm)
            self.assertIn("GolaDubbioPiano(this)", av)
            culla = gm.split("const bool bMzCullaVuota =")[1].split(";")[0]
            self.assertIn("fam_indagine", culla)
            self.assertNotIn("mira_morta", culla)


if __name__ == "__main__":
    unittest.main()
