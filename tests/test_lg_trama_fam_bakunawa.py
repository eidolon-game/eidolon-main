"""Contratti sorgente e modello discreto del piano 70. Nessun avvio Unreal."""
from pathlib import Path
import itertools
import re
import unittest

SRC = Path(__file__).resolve().parents[1] / "Source" / "LaGola"


def leggi(nome):
    return (SRC / nome).read_text(encoding="utf-8-sig")


cpp = leggi("GolaBakunawa.cpp")
foe = leggi("GolaFoe.cpp")
gm = leggi("GolaGameMode.cpp")
ninna = leggi("GolaNinna.cpp")


def tra(testo, da, a):
    return testo.split(da, 1)[1].split(a, 1)[0]


class ContrattiBakunawa(unittest.TestCase):
    def test_solo_settanta(self):
        fissa = tra(cpp, "bool Fissa(", "static bool PianoVero")
        self.assertIn("if (B.LairFloor != 70) return false;", fissa)
        self.assertIn("B.Floor = B.Dest = 70;", fissa)
        self.assertIn("B.bInTana = true;", fissa)
        self.assertIn("B.bVagante = B.bTraveling = B.bRoaming = B.bCaccia = false;", fissa)
        self.assertNotRegex(fissa, r"\.bAlive|\.bEvolved|\.KillsBlock")
        self.assertIn("if (!B.bInTana && !B.bCaccia", gm)
        self.assertIn("if (B.bInTana || B.bCaccia", leggi("GolaBossVita.cpp"))
        self.assertIn("F->BrainIdx == GM->MajorBrainOf(70)", cpp)
        self.assertIn("GM->CurrentFloor == 70 && !GM->InInterior() && GM->FinFase == 0 && !GolaArenaAttiva()", cpp)

    def test_intro_e_recupero(self):
        self.assertIn("constexpr int32 Numero = 4;", cpp)
        self.assertIn("La lanterna…", cpp)
        self.assertIn("!Debole.IsValid() || !Debole->Tags.Contains(Attesa)", cpp)
        self.assertIn("F->Tags.Remove(Attesa);", cpp)
        self.assertIn("F->bInEvoluzione = false;", cpp)
        self.assertIn("Libera(GM, F);", tra(cpp, "bool Attendi(", "void Onda("))
        self.assertIn("return !GM->bLairOpen;", cpp)
        self.assertIn("GolaBakunawa::Attendi(this)", foe)
        caduta = tra(foe, "void AGolaFoe::FellOutOfWorld", "void AGolaFoe::Eat")
        self.assertLess(caduta.index("GolaBakunawa::Recupera(this)"), caduta.index("RandomWalkable"))
        self.assertIn("CentroTana(GM) + FVector", tra(cpp, "bool Recupera(", "bool Attendi("))
        attacco = tra(foe, "void AGolaFoe::Land(", "void AGolaFoe::Tick(")
        self.assertLess(attacco.index("GfFirmaColpo"), attacco.index("GolaBakunawa::Onda(this, A.Range * 2.f)"))
        self.assertIn("F->Tags.Contains(Ferito)", cpp)
        self.assertNotIn("Resta solo il Vuoto.", tra(leggi("GolaAI.cpp"), '{ TEXT("Bakunawa")', '},'))

    def test_morte_confermata(self):
        morte = tra(cpp, "void Vittoria(", "static void Offri(")
        for cond in ("!Drago(GM, F)", "!F->bDead", "!F->Tags.Contains(Incontro)", "!GM->bLairOpen",
                     "!GolaStanzaBossDentro", 'GM->Flags.Contains(TEXT("bak_vinto"))'):
            self.assertIn(cond, morte)
        self.assertIn("Riprenditela. E prenditi anche lui: pesa troppo.", morte)
        self.assertIn("Da qualche parte, in basso, qualcosa si gira nel sonno.", morte)
        self.assertIn("GM->World.Onore < 0.f", tra(cpp, "void Ingresso(", "bool Recupera("))
        self.assertNotIn("World.Onore", morte)
        self.assertIn("Piano(GM);", morte)
        self.assertIn('TEXT("Bakunawa.Spire")', tra(cpp, "void Piano(", "void Vittoria("))
        self.assertIn('TEXT("Bakunawa.Rientro")', cpp)

    def test_foglio_unico(self):
        self.assertIn("constexpr int32 Strappata = 19;", ninna)
        self.assertIn("Elia Mezzacorda", ninna)
        self.assertIn("GolaNinna::OssaVisibili(GM)", ninna)
        self.assertEqual(cpp.count("GolaIndizioUsa("), 1)
        self.assertNotIn("AddXP(", cpp)
        self.assertNotIn('Flags.Add(TEXT("pagina_19"))', cpp)
        self.assertNotIn("Elia Mezzacorda", cpp)
        self.assertIn("GM->FocusActor.Get()", cpp)
        self.assertIn('if (!GM->Flags.Contains(TEXT("pagina_19"))) return;', cpp)
        self.assertIn("S->Flags = Flags.Array()", gm)
        self.assertIn("P->AcquaBenedetta = S->AcquaBenedetta", gm)

    def test_offerte_e_consumi(self):
        offri = tra(cpp, "static void Offri(", "static void Bottino(")
        self.assertEqual(re.findall(r'Opzione\(N, TEXT\("(\w+)"\)', offri),
                         ["dono", "grazia", "prezzo", "tempio", "abbandono", "attendi"])
        self.assertRegex(offri, r'if \(!Duro\)\s*\{\s*if \(Acqua\) Opzione\(N, TEXT\("dono"\)')
        self.assertIn('else Opzione(N, TEXT("grazia")', offri)
        self.assertIn('if (Acqua) Opzione(N, TEXT("prezzo")', offri)
        decidi = tra(cpp, "static bool Decidi(", "static AActor* Vicino(")
        self.assertIn('Ha(GM,I,TEXT("deciso"))', decidi)
        self.assertIn('Azione == TEXT("grazia") && P->AcquaBenedetta == 0', decidi)
        self.assertIn('Azione == TEXT("dono") || Azione == TEXT("prezzo")', decidi)
        self.assertLess(decidi.index("P->AcquaBenedetta < 1"), decidi.index("GM->Flags.Add("))
        self.assertEqual(cpp.count("--P->AcquaBenedetta"), 1)
        self.assertIn('if (Acqua) --P->AcquaBenedetta;', decidi)
        self.assertIn('GM->SaveGame(TEXT("bak_scelta"))', decidi)
        self.assertIn('if (!A || !Decidi(GM,P,I,Azione)) return true;', cpp)

    def test_conseguenze(self):
        for fatto in ('GM->CurrentFloor >= 70 && GM->CurrentFloor <= 80', 'Quantita <= 0.f',
                      'GM->CurrentFloor >= 81 && GM->CurrentFloor <= 90',
                      'GM->AvampostoN == 4', 'GM->InteriorKind == TEXT("avamposto")',
                      'Ha(GM,I,TEXT("prezzo"))', 'Ha(GM,I,TEXT("dono"))',
                      'Ha(GM, I, TEXT("abbandono"))', 'K == TEXT("return") && Dopo(GM)',
                      '!Ha(GM,I,TEXT("tempio")) || Ha(GM,I,TEXT("lume"))',
                      'Registro della Fiamma', 'Quello che si fa pagare l\'acqua'):
            self.assertIn(fatto, cpp)
        self.assertIn('if (K == "return") { SaveGame', gm)


class ModelloSeparato(unittest.TestCase):
    def test_quattro_persone_e_rientri(self):
        # Oracolo indipendente per collaudo manuale. Non esegue C++.
        casi = 0
        for duro, acqua in itertools.product((False, True), range(6)):
            azioni = ("prezzo", "tempio", "abbandono", "attendi") if duro else ("dono", "grazia", "attendi")
            for scelte in itertools.product(azioni, repeat=4):
                residuo, esiti, pagati = acqua, {}, set()
                for i, azione in enumerate(scelte):
                    if azione == "attendi" or (azione == "grazia" and residuo):
                        continue
                    if azione in ("dono", "prezzo"):
                        if not residuo:
                            continue
                        residuo -= 1
                    esiti[i] = azione
                self.assertEqual(acqua - residuo, sum(v in ("dono", "prezzo") for v in esiti.values()))
                self.assertGreaterEqual(residuo, 0)
                denaro = 0
                for _ in range(2):
                    for i, scelta in esiti.items():
                        if scelta == "tempio" and i not in pagati:
                            denaro += 150
                            pagati.add(i)
                self.assertEqual(denaro, 150 * list(esiti.values()).count("tempio"))
                self.assertLessEqual(len(esiti), 4)
                casi += 1
        self.assertEqual(casi, 2022)


if __name__ == "__main__":
    unittest.main(verbosity=2)
