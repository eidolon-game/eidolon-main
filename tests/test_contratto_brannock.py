"""LG-PATTO-19-storia. python -B tests/test_contratto_brannock.py -v
Controlli sui sorgenti e simulazione dei percorsi. Nessun avvio di Unreal.
"""
from pathlib import Path
from itertools import product
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOD = "Source/LaGola/"
INTEGRATA = (ROOT / MOD / "GolaGameMode.cpp").is_file()
BASE = ROOT if INTEGRATA else ROOT.parents[1] / "LG_INTEGRAZIONE/viaggio"


def leggi(rel):
    if (ROOT / rel).is_file():
        return (ROOT / rel).read_text(encoding="utf-8-sig")
    return subprocess.check_output(
        ["git", "--no-optional-locks", "show", "HEAD:" + rel], cwd=BASE
    ).decode("utf-8-sig")


cpp, h, dlg, gm, campo, npc, storie = [leggi(MOD + f) for f in (
    "GolaContratto.cpp", "GolaContratto.h", "GolaDialogue.cpp", "GolaGameMode.cpp",
    "GolaOutpost.cpp", "GolaNPC.cpp", "GolaStorie.cpp")]
dati = leggi("Content_Raw/Dati/storie.txt")
indizi = leggi("docs/gola/Docs/Lore/INDIZI_PER_PIANO.md")
trama = leggi("docs/gola/Docs/Lore/TRAMA.md")
prima, scelta = cpp.split("bool GolaContrattoScelta(")
pagina = dlg.split('Id == TEXT("brannoc_contratto")')[1].split('Id == "gilda"')[0]
primo = int(re.search(r"Piano >= (\d+)", h)[1])
visita = re.search(r'Flags.Contains\(TEXT\("(avamposto_\d+)"\)\)', h)[1]
letto = "patto_contratto"


class Sorgenti(unittest.TestCase):
    def test_fonti_e_rivelazione(self):
        self.assertIn("Rifugio dei Fonditori (40,5)", indizi)
        self.assertIn("la campana e un fagotto (T4)", indizi)
        self.assertIn("Custodisce il contratto in nanico", trama)
        self.assertIn("Campana d'Ossidiana", trama)
        self.assertIn("Il bisnonno di Brannock", prima)
        for t in ("contratto in nanico", "campana d’ossidiana senza batacchio", "Un fagotto."):
            self.assertIn(t, pagina)
        self.assertNotRegex((pagina + cpp).lower(), r"fratell|scudier|prima gola|abel|xilab|piano 95")
        self.assertIn("flag contratto_campana", dati)
        self.assertIn("contratto_campana", pagina)
        self.assertIn("patto_statua", pagina)
        self.assertIn("patto_incisione", pagina)
        self.assertNotRegex(h, r"patto_statua|patto_incisione|contratto_campana|Affinita")

    def test_percorso_rifugio(self):
        self.assertIn("PianoDopo == 41 ? 2", campo)
        self.assertIn("CurrentFloor = N * 20", campo)
        self.assertIn("N * 20 + 1", campo)
        self.assertIn('TEXT("avamposto_%d")', campo)
        self.assertEqual((primo, visita), (41, "avamposto_2"))
        self.assertIn("GM->AvampostoN == 2", prima)
        self.assertIn("GM->CurrentFloor == 40", prima)
        self.assertIn("GM->AvampostoVoce(0)", prima)
        self.assertIn("GM->CurrentFloor != 0", prima)
        self.assertIn('K == TEXT("avamposto_ritorno")', gm)
        self.assertEqual(dlg.count("GolaContrattoRitorno(F, Floor)"), 2)
        self.assertIn("GolaContrattoRitorno(GM->Flags, GM->DeepestFloor)", cpp)

    def test_brannock_presente(self):
        self.assertIn('Npc(TEXT("brannoc"), TEXT("Brannock")', npc)
        for t in ('GM->NpcById(TEXT("brannoc"))', "!Fabbro", "!Fabbro->bAlive", "Fabbro->bLeftTown",
                  'Fabbro->Place == TEXT("assente")', 'Fabbro->Doing == TEXT("dorme")',
                  'Fabbro->Place != TEXT("fucina")', "GM->World.Day >= Giorno"):
            self.assertIn(t, prima)
        self.assertIn("dopo 7 brannoc_parte", dati)
        self.assertIn("stodopo:%s=%d", storie)
        self.assertIn("stodopo:brannoc_parte=", prima)
        self.assertIn("GolaContratto::Presente(GM)", scelta)
        self.assertIn('GM->DlgNpc != TEXT("brannoc")', scelta)
        self.assertIn("!Nodo.Choices.IsValidIndex(Indice)", scelta)

    def test_accesso_fucina_e_citta(self):
        for azione in ("act_repair", "act_evolve"):
            self.assertIn(f'GM->Flags.Contains(TEXT("{azione}"))', prima)
            self.assertIn(f'TEXT("{azione}")', dlg)
        self.assertIn('bPrima ? TEXT("brannoc") : TEXT("brannoc_banco")', prima)
        self.assertIn('GM->CurDlg.Id == TEXT("npc_brannoc")', prima)
        self.assertIn("Voci.ContainsByPredicate", prima)
        self.assertIn("GM->OpenMenu(4)", scelta)
        self.assertIn("Rileggiamo il contratto", prima)
        self.assertNotRegex(cpp, r"Materials|Monete|Inventario|AddOnore|\\.RepDelta|SetFamiliar|AddXP")

    def test_conferma_unica(self):
        self.assertNotIn('Flags.Add(TEXT("patto_contratto"))', prima)
        self.assertEqual(cpp.count('Flags.Add(TEXT("patto_contratto"))'), 1)
        self.assertEqual(cpp.count("GM->SaveGame("), 1)
        self.assertIn('C(TEXT("Non ora."), -1)', pagina)
        self.assertLess(pagina.index("t4_leggi"), pagina.index("Un fagotto."))
        self.assertLess(pagina.index("Un fagotto."), pagina.index("t4_letto"))
        ordine = ["GM->DlgNode = 1", 'Azione != TEXT("t4_letto") || GM->DlgNode != 1',
                  'if (!GM->Flags.Contains(TEXT("patto_contratto")))',
                  'GM->Flags.Add(TEXT("patto_contratto"))', "GM->SaveGame("]
        pos = [scelta.index(t) for t in ordine]
        self.assertEqual(pos, sorted(pos))
        self.assertIn("S->Flags = Flags.Array()", gm)
        self.assertIn("TSet<FString>(S->Flags)", gm)
        self.assertEqual(set(re.findall(r'Flags.Add\(TEXT\("([^"]+)"\)\)', cpp)), {"brannoc_seen", letto})


class PercorsiSimulati(unittest.TestCase):
    def test_sblocco(self):
        for piano, rifugio, presente, luogo, giorno in product(
                (0, 40, 41, 90), (False, True), (False, True), ("citta", "smith", "avamposto"), (6, 7)):
            flags = {visita} if rifugio else set()
            possibile = (piano >= primo and visita in flags and presente
                         and luogo in ("citta", "smith") and giorno < 7)
            atteso = piano in (41, 90) and rifugio and presente and luogo != "avamposto" and giorno == 6
            self.assertEqual(possibile, atteso)

    def test_rinvio_interruzione_e_rilettura(self):
        # La presenza è controllata nuovamente sia per leggere sia per confermare.
        for statua, incisione, vecchia, gia in product((False, True), repeat=4):
            flags = {visita}
            for presente, chiave in ((statua, "patto_statua"), (incisione, "patto_incisione"),
                                     (vecchia, "contratto_campana"), (gia, letto)):
                if presente:
                    flags.add(chiave)
            origine = flags.copy()
            salvataggi = []

            def percorso(azioni):
                nodo = -1
                for azione in azioni:
                    if azione == "t4_apri":
                        nodo = 0
                    elif azione == "t4_leggi" and nodo == 0:
                        nodo = 1
                    elif azione == "t4_letto" and nodo == 1 and letto not in flags:
                        flags.add(letto)
                        salvataggi.append(flags.copy())
                        nodo = -1
                    else:
                        nodo = -1

            percorso(("t4_apri", "non_ora"))
            percorso(("t4_apri", "t4_letto"))
            percorso(("t4_apri", "t4_leggi", "assente", "t4_letto"))
            self.assertEqual((flags, salvataggi), (origine, []))
            for _ in range(2):
                percorso(("t4_apri", "t4_leggi", "t4_letto"))
                flags = set(sorted(flags))
            self.assertEqual(flags, origine | {letto})
            self.assertEqual(len(salvataggi), int(not gia))


if INTEGRATA:
    class Innesti(unittest.TestCase):
        def test_ordine(self):
            usa = gm.split("void AGolaGameMode::Interact(")[1].split("\n}", 1)[0]
            self.assertLess(usa.index("GolaContrattoUsa("), usa.index('TEXT("avv:")'))
            self.assertLess(usa.index("GolaContrattoUsa("), usa.index('K == "smith"'))
            parla = gm.split("void AGolaGameMode::TalkToNpc(")[1].split("\n}", 1)[0]
            self.assertLess(parla.index("FGolaNpcBrain::BuildMenu"), parla.index("GolaContrattoVoce(this)"))
            scegli = gm.split("void AGolaGameMode::Choose(")[1].split("\n}", 1)[0]
            self.assertLess(scegli.index("GolaContrattoScelta("), scegli.index("Flags.Add(Ch.Flag)"))


if __name__ == "__main__":
    unittest.main()
