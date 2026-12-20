"""LG-CUSTODIA-60-storia. Eseguire con python -B tests/test_custodia_storia_60.py -v.
Analisi statica e simulazione dei bivi. Non avvia Unreal e non scrive salvataggi.
Se il checkout è parziale legge i dati mancanti con git show.
"""
from pathlib import Path
from itertools import product
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOD = "Source/LaGola/"
INTEGRATA = True


def fonte(rel):
    if (ROOT / rel).is_file():
        return (ROOT / rel).read_text(encoding="utf-8-sig")
    return subprocess.check_output(
        ["git", "--no-optional-locks", "show", "HEAD:" + rel], cwd=ROOT
    ).decode("utf-8-sig")


cpp = (ROOT / MOD / "GolaCustodiaStoria.cpp").read_text(encoding="utf-8-sig")
gm, citta, campo, bassi = (fonte(MOD + f) for f in (
    "GolaGameMode.cpp", "GolaCity.cpp", "GolaOutpost.cpp", "GolaBassifondi.cpp"))
storie = fonte("Content_Raw/Dati/storie.txt")
trama = fonte("docs/gola/Docs/Lore/TRAMA.md")
prima, dopo = cpp.split("bool GolaCustodiaScegli(")
scelta, rogo = dopo.split("bool GolaCustodiaRogo(")
porte = prima.split("static bool Disponibile")[1].split("static void Chiudi")[0]
accesso, registro, morto, patto = "cust_accesso", "cust_registro", "cust_dorn_morto", "cust_dorn_patto"
attesa, piazza, fine = "cust_aldo_rogo", "cust_aldo_in_piazza", "cust_aldo_morto"


class Sorgenti(unittest.TestCase):
    def test_api_e_contesto(self):
        for firma in ("bool GolaCustodiaParla(AGolaGameMode* GM, const FString& Id)",
                      "bool GolaCustodiaScegli(AGolaGameMode* GM, int32 Indice)",
                      "bool GolaCustodiaRogo(AGolaGameMode* GM, bool bFuoco)"):
            self.assertIn(firma, cpp)
        for chiave in ("aldo", "padre_aldo", "dorn", "temple", "guild"):
            self.assertIn('TEXT("' + chiave + '")', prima)
        self.assertIn("GM->CurrentFloor != 0", porte)
        self.assertIn("GM->FinFase != 0", porte)
        self.assertIn('GM->StartDialogue(TEXT("concilio"))', prima)
        self.assertIn("GM->TalkToNpc(", prima)
        self.assertIn('GM->CurDlg.Id == TEXT("cust_ordinario")', prima)
        self.assertIn("Choices.IsValidIndex(Indice)", scelta)
        self.assertIn('GM->CurDlg.Id != TEXT("cust_dorn")', scelta)
        self.assertIn("GolaCustodiaStoria::Disponibile(GM, bAldo)", scelta)

    def test_sblocco(self):
        self.assertIn('Boss(TEXT("Madre di Pietra"), TEXT("Madre dai Mille Figli"), 60, false', gm)
        self.assertIn("!Bosses[i].bMini", gm)
        self.assertIn("GM->MajorBrainOf(60)", prima)
        self.assertIn("GM->Brains.IsValidIndex(Padrone) && !GM->Brains[Padrone].bAlive", prima)
        self.assertIn("GM->DeepestFloor < 60", prima)
        self.assertIn('GM->DeepestFloor >= 61 || GM->Flags.Contains(TEXT("avamposto_3"))', prima)
        self.assertIn("PianoDopo == 61 ? 3", campo)
        self.assertIn('TEXT("avamposto_%d")', campo)
        self.assertIn("N * 20 + 1", campo)
        self.assertIn("IL MERCATO DEI MUTI", campo)

    def test_indizi_facoltativi(self):
        for f, testo in (("quaderno_aldo", storie), ("dorn_bianca", storie),
                         ("lenzo_medico", bassi), ("lenzo_morto", bassi), ("lenzo_dato", bassi)):
            self.assertIn(f, testo)
            self.assertIn(f, prima)
            self.assertNotIn(f, porte)
        for dato in ("Bianca", "primo inverno", "ogni settimana", "va da solo al Tempio",
                     "sacrestia", "Sala della Custodia", "Registro della Fiamma"):
            self.assertIn(dato, cpp)
        for dato in ("sul rogo successivo", "dopo il 60", "Lo ricatti", "primo inverno"):
            self.assertIn(dato, trama)
        self.assertNotRegex(porte, r"Affinita|Onore|Fiducia|mira_morta|Rep\.|World\.Wanted")
        self.assertNotRegex(cpp, r"Monete|World\.(Wanted|Taglia)|AddCrime|AddOnore|bDorn|\.SetTimer\(")

    def test_effetti_e_ripresa(self):
        self.assertNotIn("Flags.Add(", prima)
        self.assertNotIn('Flags.Add(TEXT("cust_registro"))', cpp)
        for f in (accesso, morto, patto):
            self.assertIn(f'!GM->Flags.Contains(TEXT("{f}"))', porte)
            self.assertEqual(scelta.count(f'Flags.Add(TEXT("{f}"))'), 1)
        self.assertIn('return GM->Flags.Contains(TEXT("cust_registro")) &&', porte)
        self.assertIn("if (Indice == (bAldo ? 1 : 2)) return true;", scelta)
        self.assertIn("if (Indice == (bAldo ? 2 : 3))", scelta)
        self.assertLess(scelta.index('Flags.Add(TEXT("cust_dorn_patto"))'), scelta.index("GM->SaveGame("))
        for segno in ("S->Flags = Flags.Array()", "TSet<FString>(S->Flags)", "S->Npcs = Npcs",
                      "Npcs = S->Npcs", "S->BossAlive.Add(B.bAlive)", "Brains[i].bAlive = S->BossAlive[i]"):
            self.assertIn(segno, gm)

    def test_prossimo_rogo(self):
        self.assertIn('if (GM->World.Onore < 0.f) GM->Flags.Add(TEXT("cust_aldo_rogo"))', scelta)
        self.assertNotIn("Aldo->bAlive = false", scelta)
        self.assertIn("Dorn->bAlive = false", scelta)
        self.assertIn("EsecPasso == 4 && EsecFase >= 16.f", citta)
        self.assertIn("EsecPasso = 0; EsecT = -1.f", citta)
        self.assertIn("GM->EsecPasso != 0", rogo)
        self.assertIn("GM->EsecFase < 16.f", rogo)
        self.assertIn('!GM->Flags.Contains(TEXT("cust_aldo_in_piazza"))', rogo)
        self.assertIn("Aldo->bAlive = false", rogo)
        self.assertIn("GM->NpcRigs.FindRef", rogo)
        self.assertIn("GM->NpcActors.FindRef", rogo)
        for f in (attesa, piazza):
            self.assertIn(f'Flags.Remove(TEXT("{f}"))', rogo)
        self.assertLess(rogo.index('Flags.Add(TEXT("cust_aldo_morto"))'), rogo.index("GM->SaveGame("))
        self.assertNotIn('Flags.Remove(TEXT("cust_accesso"))', cpp)


class Simulazione(unittest.TestCase):
    def test_soglia_avamposto(self):
        for prof, vivo, scoperto in product((59, 60, 61, 80), (False, True), (False, True)):
            ammesso = prof >= 61 or scoperto or (prof >= 60 and not vivo)
            atteso = scoperto or prof in (61, 80) or (prof == 60 and not vivo)
            self.assertEqual(ammesso, atteso)

    def test_dorn_scelte_e_rientri(self):
        # Effetti estratti dai due rami del C++, riprodotti su un insieme di chiavi.
        rami = dict(re.findall(r'else if \(!bAldo && Indice == (\d)\)\s*\{\s*GM->Flags.Add\(TEXT\("(\w+)"\)\)', scelta))
        self.assertEqual(rami, {"0": morto, "1": patto})

        def scegli(stato, indice):
            if registro not in stato or stato & {morto, patto} or str(indice) not in rami:
                return stato
            return stato | {rami[str(indice)]}

        for lettura, primo, secondo in product((False, True), range(-1, 5), range(-1, 5)):
            flags = {registro} if lettura else {accesso}
            dopo_primo = set(scegli(flags, primo))
            ripresa = set(sorted(dopo_primo))
            dopo_secondo = scegli(ripresa, secondo)
            self.assertLessEqual(len(dopo_secondo & {morto, patto}), 1)
            if not lettura:
                self.assertEqual(dopo_secondo, flags)
            elif primo in (0, 1):
                self.assertEqual(dopo_secondo, {registro, (morto, patto)[primo]})
            else:
                self.assertEqual(dopo_primo, flags)

    def test_aldo_senza_invertire_la_vittima(self):
        def evento(stato, fase, secondi):
            stato = stato.copy()
            if attesa not in stato or fine in stato:
                return stato
            if fase == 0:
                stato.add(piazza)
            if fase in (4, 5) and secondi >= 16 and piazza in stato:
                stato -= {piazza, attesa}
                stato.add(fine)
            return stato

        for onore, accetta in product((-1, 0, 1), (False, True)):
            flags = {accesso} if accetta else set()
            if accetta and onore < 0:
                flags.add(attesa)
            self.assertEqual(evento(flags, 4, 16), flags)  # rogo già in corso
            annunciato = evento(flags, 0, 0)
            self.assertNotIn(fine, evento(annunciato, 4, 15.9))
            dopo = evento(set(annunciato), 4, 16)
            self.assertEqual(fine in dopo, accetta and onore < 0)
            self.assertEqual(accesso in dopo, accetta)
            self.assertEqual(evento(evento(dopo, 0, 0), 4, 16), dopo)


if INTEGRATA:
    class Innesti(unittest.TestCase):
        def test_chiamanti(self):
            self.assertIn("GolaCustodiaParla(this,", gm)
            self.assertIn("GolaCustodiaScegli(this,", gm)
            self.assertRegex(citta, r"GolaCustodiaRogo\(this,\s*false\)")
            self.assertRegex(citta, r"GolaCustodiaRogo\(this,\s*true\)")


if __name__ == "__main__":
    unittest.main()
