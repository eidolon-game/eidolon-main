"""Controlli statici e contratto del lettore 4a070a7. Nessuna esecuzione C++."""
from pathlib import Path
import re
import runpy
import unittest

DIR = Path(__file__).resolve().parents[1]
MODULO = DIR / "Source" / "LaGola"
CPP = (MODULO / "GolaTraccia.cpp").read_text(encoding="utf-8")
HEADER = (MODULO / "GolaTraccia.h").read_text(encoding="utf-8")
BASE = DIR
VER = runpy.run_path(str(BASE / "Tools" / "verifica_percorso.py"))
FORMATO = re.search(r'TEXT\("(id=[^"]+)\\n"\)', CPP)[1].replace("%lld", "%d")


def esempi(eventi, aiuti=0):
    # Solo stringhe in memoria per provare il lettore, mai una traccia su disco.
    return [FORMATO % ("a" * 32, i, 100 * (i - 1), aiuti, e)
            for i, e in enumerate(eventi, 1)]


class TracciaDungeon(unittest.TestCase):
    def test_api_univoca(self):
        for firma in ("void GolaTracciaInizio(bool bRipresa)",
                      "void GolaTracciaAiuto()", "void GolaTraccia(const FString& Evento)"):
            self.assertEqual(HEADER.count(firma + ";"), 1)
            self.assertEqual(CPP.count(firma + "\n{"), 1)

    def test_prefisso_letto_dal_verificatore(self):
        for evento in ("inizio nuova_partita", "inizio guidata", "inizio prova", "inizio ripresa"):
            self.assertIn('TEXT("' + evento + '")', CPP)
            riga = esempi([evento])[0]
            m = VER["RECORD"].fullmatch(riga)
            self.assertIsNotNone(m)
            self.assertEqual(m.groups(), ("a" * 32, "1", "0", "0", evento))

    def test_codici_dei_piani(self):
        codici = set(re.findall(r'Tipo == TEXT\("([a-z_]+)"\)', CPP))
        attesi = {e.split()[0] for e in VER["percorso_atteso"]()
                  if re.fullmatch(r"[a-z_]+ [0-9]+", e) and e != "finale_fondo 101"}
        self.assertEqual(codici, attesi)
        for limite in ("Piano < 1 || Piano > 100", "Piano % 10 == 0",
                       "Piano % 20 == 0 && Piano < 100", "Numero[0] == '0'"):
            self.assertIn(limite, CPP)

    def test_precedenza_avvio_e_aiuto_iniziale(self):
        blocco = CPP.split("static const TCHAR* Avvio", 1)[1].split("static bool Ammesso", 1)[0]
        pos = [blocco.index('TEXT("inizio ' + v + '")') for v in
               ("ripresa", "prova", "guidata", "nuova_partita")]
        self.assertEqual(pos, sorted(pos))
        for flag in ("collaudo", "foto", "camminata", "arena=", "provaripresa=",
                     "rileggipartita", "annotastrati", "partita", "guidata"):
            self.assertIn('TEXT("' + flag + '")', blocco)
        self.assertLess(CPP.index('TEXT("partitadio")'), CPP.index("Scrivi(Avvio(bRipresa))"))

    def test_aggiunte_senza_cambiare_sessione(self):
        aiuto = CPP.split("void GolaTracciaAiuto()", 1)[1].split("void GolaTraccia(", 1)[0]
        self.assertIn("++Stato.Aiuti", aiuto)
        self.assertNotRegex(aiuto, r"Scrivi\(|GolaTracciaInizio\(|Stato\.Sequenza\s*=")
        self.assertIn('if (Testo == TEXT("fine finale_fatto")) Stato.bAttiva = false;', CPP)

    def test_lessico_finali_pm(self):
        tradizionali = list(VER["percorso_atteso"]())
        finali = set(tradizionali[tradizionali.index("finale_fondo 101"):])
        finali.discard("cuore_acceso")
        finali.update(("brucia", "bevi", "offerta_accettata", "abel_seconda_fase",
                       "ninna_nyx", "ninna_erebo"))
        tabella = CPP.split("Fissi[] = {", 1)[1].split("};", 1)[0]
        self.assertEqual(set(re.findall(r'TEXT\("([^"]+)"\)', tabella)), finali)
        for voce in finali:
            self.assertIsNotNone(VER["RECORD"].fullmatch(esempi([voce])[0]))

    def test_nessun_dato_libero_o_ricostruzione(self):
        pubblica = CPP.split("void GolaTraccia(const FString& Evento)", 1)[1]
        self.assertLess(pubblica.index("!Ammesso(Evento)"), pubblica.index("Scrivi(Evento)"))
        self.assertIn("Interrompi();", pubblica)
        self.assertNotRegex(CPP, r"UE_LOG\([^\n]*(Evento|Testo|Riga|File|Record)")
        for nome in ("EnterFloor(", "CurrentFloor", "GetActorLocation", "GetPlayerName",
                     "SaveSlot(", "DeepestFloor", "FDateTime", "GetLoginId"):
            self.assertNotIn(nome, CPP)
        self.assertEqual(CPP.count("Scrivi("), 3)  # definizione, avvio, evento esplicito

    def test_durata_progressivi_e_aiuti(self):
        for v in ("FGuid::NewGuid()", "bPrima ? 0 : FMath::Max(Stato.UltimoMs",
                  "Stato.Sequenza + 1", "++Stato.Sequenza", "++Stato.Aiuti",
                  "FILEWRITE_NoReplaceExisting", "FILEWRITE_Append", "ForceUTF8WithoutBOM",
                  "Gestore.FileSize(*Stato.File) != Attesi", "Stato.bAttiva = false"):
            self.assertIn(v, CPP)
        parziale = VER["verifica_traccia"](esempi(["inizio nuova_partita"], 1))
        self.assertEqual(parziale["stato"], "parziale")
        self.assertEqual(parziale["modalita"], "assistita")
        self.assertFalse(parziale["percorso_verificabile"])

    def test_teletrasporto_non_completa_il_percorso(self):
        for e in ("ingresso 100", "finale_fondo 101", "abel_sconfitto", "fine finale_fatto"):
            r = VER["verifica_traccia"](esempi(["inizio nuova_partita", e]))
            self.assertFalse(r["percorso_verificabile"])

    def test_lettore_integrato(self):
        # Il lettore integrato riconosce le due scelte e rifiuta una scelta estranea.
        seq = list(VER["percorso_atteso"]())
        i = seq.index("cuore_acceso")
        self.assertEqual(VER["verifica_traccia"](esempi(seq[:i]))["stato"], "parziale")
        for scelta in ("brucia", "bevi"):
            self.assertEqual(VER["verifica_traccia"](esempi(seq[:i] + [scelta]))["stato"], "parziale")
        self.assertEqual(VER["verifica_traccia"](esempi(seq[:i] + ["scelta_inesistente"]))["stato"], "non_valida")


if __name__ == "__main__":
    unittest.main()
