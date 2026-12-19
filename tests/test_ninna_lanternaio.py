"""Solo verifiche statiche e combinatorie. Nessun motore, scrittura o pacchetto esterno.
python -B tests/test_ninna_lanternaio.py -v
"""
import itertools
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "Source/LaGola"
BASE = ROOT if (MODULE / "GolaGameMode.cpp").exists() else ROOT.parents[1] / "LG_INTEGRAZIONE/repo"


def leggi(file):
    return file.read_text(encoding="utf-8-sig")


def letterali(s):
    return re.findall(r'TEXT\("((?:\\.|[^"\\])*)"\)', s)


def corpo(s, nome):
    inizio = s.index("{", s.index(nome))
    n = 0
    for m in re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/|[{}]', re.S).finditer(s, inizio):
        if m[0] == "{":
            n += 1
        if m[0] == "}":
            n -= 1
            if not n:
                return s[inizio + 1:m.start()]
    raise ValueError(nome)


def compatto(s):
    return re.sub(r"\s+", "", s)


CPP = leggi(MODULE / "GolaNinna.cpp")
HEADER = leggi(MODULE / "GolaNinna.h")
GM = leggi(BASE / "Source/LaGola/GolaGameMode.cpp")
DOC = leggi(BASE / "docs/gola/Docs/Lore/INDIZI_PER_PIANO.md")
USO = corpo(CPP, "bool GolaIndizioUsa(")
DIALOGO = corpo(CPP, "void GolaIndizioDialogo(")
PIANO = corpo(CPP, "void GolaIndiziPiano(")


class NinnaLanternaio(unittest.TestCase):
    def test_api(self):
        for firma in (
            "int32 GolaPagineTotali()", "FString GolaPagina(int32 I)", "FString GolaVerso(int32 I)",
            "bool GolaSetteVersi(const AGolaGameMode* GM)", "void GolaIndiziPiano(AGolaGameMode* GM)",
            "bool GolaIndizioUsa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P)",
            "void GolaIndizioDialogo(AGolaGameMode* GM, const FString& K, AGolaCharacter* P)",
        ):
            self.assertIn(firma + ";", HEADER)
            self.assertEqual(CPP.count(firma + "\n{"), 1)
        self.assertIn("I < 0 || I >= GolaPagineTotali()", CPP)
        self.assertIn("I < 1 || I > GolaNinna::UltimoVerso", CPP)

    def test_fonti(self):
        versi = re.findall(r"^\| [1-7] \| («.+?») \|", DOC, re.M)
        self.assertEqual(len(versi), 7)
        self.assertEqual(letterali(corpo(CPP, "const Versi[]")), versi)
        voci = letterali(corpo(CPP, "const Pagine[]"))
        self.assertEqual(len(voci[:19]), 19)
        self.assertTrue(voci[18].endswith("» E.M."))
        if "GLore[]" in GM:
            vecchie = letterali(corpo(GM, "GLore[]"))
            self.assertEqual(len(vecchie), 19)
            self.assertEqual(voci[:18], vecchie[:18])
            self.assertEqual(voci[18], vecchie[18] + " E.M.")
        for testo in ("Elia Mezzacorda", "il quarto modo", "primo figlio che nascerà", "terza campana",
                      "Perdonate la casa. Io non posso."):
            self.assertIn(testo, "".join(voci[19:]))
        self.assertNotRegex(CPP, r"(?i)(pagina|verso|pagine|versi) %d|%d/%d|%d di %d")
        self.assertIn('FlagPagina(int32 I) { return FString::Printf(TEXT("pagina_%d"), I);', CPP)
        self.assertIn('FlagVerso(int32 I) { return FString::Printf(TEXT("verso_%d"), I);', CPP)

    def test_blocchi_e_tutti_i_sorteggi(self):
        # Esaurisce le possibili scelte di indici dello scambio, senza emulare il generatore UE.
        scelta = corpo(CPP, "FScelta Scelta(")
        tabella = [int(x) for x in re.findall(r"\d+", corpo(scelta, "Canti[]"))]
        self.assertEqual(tabella, [0, 0, 3, 4, 5, 0, 6, 0, 0, 7])
        self.assertEqual([int(x) for x in re.findall(r"\d+", corpo(scelta, "Posti[]"))], list(range(10)))
        for regola in ("Piano < 1 || Piano > 100", "(Piano - 1) / 10", "(Piano - 1) % 10",
                       "Blocco < 6 ? 3 : (Blocco == 6 ? 1 : 0)", "I <= Quante", "Caso.RandRange(I, 9)",
                       "Swap(Posti[I], Posti[J])", "if (Posti[J] < Posti[I])", "Esito.Pagina = Blocco * 3 + I",
                       "Offset == Posti[Quante]", "Esito.Verso = Canti[Blocco]"):
            self.assertIn(regola, scelta)
        for blocco, q in enumerate((3, 3, 3, 3, 3, 3, 1, 0, 0, 0)):
            piani = set(range(blocco * 10 + 1, blocco * 10 + 11))
            possibili = [set() for _ in range(q)]
            cantati = set()
            for scambi in itertools.product(*(range(i, 10) for i in range(q + 1))):
                posti = sorted(piani)
                for i, j in enumerate(scambi):
                    posti[i], posti[j] = posti[j], posti[i]
                pagine = sorted(posti[:q])
                self.assertEqual(len(set(pagine)), q)
                for k, piano in enumerate(pagine):
                    possibili[k].add(piano)
                if tabella[blocco]:
                    self.assertNotIn(posti[q], pagine)
                    cantati.add(posti[q])
            if tabella[blocco]:
                self.assertEqual(cantati, piani)
            for opzioni in possibili:
                self.assertGreater(len(opzioni), 1)
                self.assertLessEqual(opzioni, piani)

    def test_ripresa_e_ritorni(self):
        seme = corpo(CPP, "int32 Seme(")
        self.assertLess(seme.index("return FCString::Atoi"), seme.index("FGuid::NewGuid()"))
        self.assertIn("GM->Flags.Add(Prefisso + FString::FromInt(Nuovo))", seme)
        scelta = corpo(CPP, "FScelta Scelta(")
        self.assertIn("FRandomStream Caso(SemePartita ^ ((Blocco + 1) * 104729))", scelta)
        self.assertNotRegex(scelta, r"GM->|FMath::Rand|NewGuid|World|Flags|DeepestFloor")
        self.assertIn("S->Flags = Flags.Array()", GM)
        self.assertIn("Flags = TSet<FString>(S->Flags)", GM)
        self.assertNotIn("Flags.Remove", CPP)
        self.assertIn("if (GM->Flags.Contains(Flag)) return;", corpo(CPP, "void Posa("))
        self.assertIn("if (Presente(GM, K)) return;", corpo(CPP, "void Posa("))
        self.assertIn("Voce.Actor == GM->FocusActor.Get()", USO)
        self.assertIn("Numero != FString::FromInt(I)", USO)
        self.assertIn("I != (bPagina ? Attesi.Pagina : Attesi.Verso)", USO)
        self.assertLess(USO.index("GM->Flags.Contains(Flag)"), USO.index("GM->Flags.Add(Flag)"))
        self.assertLess(USO.index("GM->Flags.Add(Flag)"), USO.index("P->AddXP(40)"))
        self.assertEqual(CPP.count("AddXP("), 1)

    def test_sette_senza_scorciatoie(self):
        sette = compatto(corpo(CPP, "bool GolaSetteVersi("))
        self.assertIn("constexpr int32 UltimoVerso = 7;", CPP)
        self.assertEqual(sette, "if(!GM)returnfalse;for(int32I=1;I<=GolaNinna::UltimoVerso;++I)"
                         "if(!GM->Flags.Contains(GolaNinna::FlagVerso(I)))returnfalse;returntrue;")
        self.assertNotIn("Canta", USO)
        self.assertNotIn("finale_fatto", CPP)

    def test_soglia(self):
        borgo = leggi(BASE / "Source/LaGola/GolaBorgo.cpp")
        for testo in ("luogo:servizio", "Cappella dei Sette Ceri"):
            self.assertIn(testo, borgo)
            self.assertIn(testo, PIANO)
        self.assertIn("Sette ceri, sette versi. Chi li canta tutti fa dormire il pozzo.", PIANO)
        self.assertIn('TEXT("Un vecchio minatore")', GM)
        self.assertIn('TEXT("avventore:Un vecchio minatore")', PIANO)
        self.assertIn('Ospite.Kind = TEXT("ninna:tobia")', PIANO)
        self.assertIn("Sono sette. Io ne so uno. Mia nonna ne sapeva tre.", USO)
        self.assertIn("FlagVerso(1)", USO)
        self.assertIn('K == TEXT("inn")', DIALOGO)
        self.assertNotIn("folla:", CPP)
        self.assertNotRegex(DIALOGO, r"CurDlg|DlgNode|Interactables\.|OpenMenu|Lettura\(")

    def test_recupero_mira(self):
        mira = DIALOGO.split("const bool bVisita", 1)[1].split("FlagVerso(6)", 1)[0]
        self.assertIn('K == TEXT("door:casa_mia")', mira)
        self.assertIn("GM->DeepestFloor >= 10", mira)
        self.assertIn("GM->DeepestFloor >= 5", mira)
        self.assertNotRegex(mira, r"Onore|DeepestFloor\s*<|DeepestFloor\s*==")
        for k in ("fam_neonato", "fam_sorella", "mira_morta", "mira_strada", "FamPath == 2",
                  "Ti torna in mente", "FlagVerso(2)"):
            self.assertIn(k, mira)

    def test_regine_e_tana(self):
        velluto = leggi(BASE / "Source/LaGola/GolaVelluto.cpp")
        self.assertIn('Flags.Add(TEXT("velluto_vinto"))', velluto)
        self.assertIn('GM->CurrentFloor == 69 && GM->Flags.Contains(TEXT("velluto_vinto"))', DIALOGO)
        self.assertIn('K == TEXT("stairs_down")', DIALOGO)
        self.assertIn('K == TEXT("ysmera_liberata") && GM->World.Onore < 0.f', DIALOGO)
        self.assertNotIn("rivolta_vista", DIALOGO)
        self.assertIn("FlagVerso(6)", DIALOGO)
        ossa = corpo(CPP, "bool OssaVisibili(")
        self.assertIn("GM->CurrentFloor != 70", ossa)
        self.assertIn("GM->MajorBrainOf(70)", ossa)
        self.assertIn("!GM->Brains[Drago].bAlive", ossa)
        self.assertIn("GolaNinna::OssaVisibili(GM)", PIANO)
        self.assertIn("GolaNinna::OssaVisibili(GM)", USO)
        self.assertIn("bOssa ? GM->Lair : GM->StairsUp", CPP)


if __name__ == "__main__":
    unittest.main()
