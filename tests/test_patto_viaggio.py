"""Vincoli di integrazione del Patto. La prova in gioco richiede Unreal."""
from pathlib import Path
import re
import unittest

root = Path(__file__).resolve().parents[1]
def codice(nome):
    return (root/"Source"/"LaGola"/("Gola"+nome+".cpp")).read_text(encoding="utf-8")

gm = codice("GameMode")
patto = codice("Patto")
traccia = codice("Traccia")
pg = codice("Character")


class Viaggio(unittest.TestCase):
    def ordine(self, testo, *passi):
        pos = 0
        for passo in passi:
            pos = testo.index(passo, pos) + len(passo)

    def test_ingresso_reale(self):
        ingresso = gm.split("void AGolaGameMode::EnterFloor(", 1)[1].split('TracciaDa = 0;', 1)[0]
        self.ordine(ingresso, "BuildFloorGeometry(F)", "GolaPatto::Piano(this)", "P->SetActorLocation",
                    "bArrivoVerificato = bMzCollocato && bMzAppoggio", "if (bArrivoVerificato",
                    "bMzDiscesa &&", 'SaveGame(TEXT("automatico"))')
        self.assertNotIn("SaveGame(", ingresso.split("bArrivoVerificato = bMzCollocato")[0])
        self.ordine(gm, 'if (K == "return")', "EnterCity();", "bArrivoVerificato && CurrentFloor == 0",
                    'GolaPassoPiano(1, 0, TEXT("pietra"))')

    def test_passi_separati(self):
        self.ordine(traccia, "Stato.bPrimaChiusa = bRipresa", "Scrivi(Avvio(", 'Evento == TEXT("chiave 1")',
                    "if (!S.bAttiva || S.bPrimaChiusa)", "A == 2 && S.PassiPiano == 2", "++S.PassiPiano",
                    "[PASSO_PIANO] id=%s seq=%d aiuti=%d da=%d a=%d via=%s", "S.bPrimaChiusa = bFine")
        self.ordine(codice("HUD"), "GM->EnterFloor(F)", "F == 1 && GM->CurrentFloor == 1 && GM->bArrivoVerificato",
                    'GolaPassoPiano(0, 1, TEXT("argano"))')
        for s in (gm, codice("Chest")):
            self.ordine(s, 'P->bHasFloorKey = true; GolaTraccia(FString::Printf(TEXT("chiave %d")')
        self.ordine(gm, '::OnPlayerDied(', 'GolaPassoInterrotto();', 'EnterCity();')

    def test_prezzo_dura_un_piano(self):
        self.assertIn("S->MaxHP = RitoVitaSalvata > 0.f ? RitoVitaSalvata : P->MaxHP;", gm)
        self.ordine(gm, "RitoVitaSalvata = 0.f; RitoPianoPenale = -1;", "P->MaxHP = S->MaxHP")
        self.assertEqual(set(re.findall(r"GolaAvanzaVitaRito\(this, (\d+)\.f\)", pg)), {"2","5","6"})

    def test_morte_solo_dopo_il_risveglio(self):
        morte = pg.split("void AGolaCharacter::Die()",1)[1].split("\n}",1)[0]
        self.ordine(morte, "if (bGodMode)", "return;", 'HasPerk("seconda_vita")', "return;",
                    "!GolaArenaAttiva()", "OnPlayerDied(this)", "HP = MaxHP * 0.6f", "Sete = 100.f",
                    "HP > 0.f", "CurrentFloor == 0", "bArrivoVerificato", 'SaveGame(TEXT("Risveglio a Soglia"))')
        self.assertEqual(morte.count("SaveGame("), 1)

    def test_nessuna_scrittura_in_lettura(self):
        salva = gm.split('void AGolaGameMode::SaveGame(',1)[1].split("const TCHAR* AGolaGameMode::SaveSlot()",1)[0]
        self.ordine(salva, 'TEXT("rileggipartita"))) return;', "CreateSaveGameObject", "!UGameplayStatics::SaveDataToSlot",
                    "return;", 'Why == TEXT("verifica ripresa")', "[ARCHIVIO_FINALE]", "[ARCHIVIO_TEST] salvato=")
        self.assertIn('TEXT("chiudidiscesa")', (root/'Source/LaGola/GolaRipresaSicura.inl').read_text(encoding="utf-8"))

    def test_tana_e_risalita(self):
        self.ordine(gm.split("::CurrentObjective(",1)[1], "bMzTana && bLairOpen", "Brains[MzIndice].bAlive",
                    "Sconfiggi il padrone", "bMzTana && P->bHasFloorKey", "Apri la tana", "else if (!P->bHasFloorKey)")
        self.ordine(gm.split("::CordaSuCala()",1)[1], "MzLibera", "!Walk(MzC) || IsVoid(MzC)",
                    "B = MzProposta", "AActor* Seg", 'Interactables.Add({Seg, TEXT("stairs_up")')

    def test_indizi_facoltativi(self):
        elenco = patto.split("Appunti[] = {",1)[1].split("};",1)[0]
        chiavi = re.findall(r'\{ TEXT\("(patto_\w+)"\)', elenco)
        self.assertEqual(len(set(chiavi)), 9)
        self.assertIn("GolaPatto::Diario(GM, MzVoci)", codice("HUD"))
        self.ordine(gm, "S->Flags = Flags.Array()", "Flags = TSet<FString>(S->Flags)")
        self.ordine(patto, "if (!GM->Flags.Contains(A.Chiave)) continue", "Voci.Add", "GM->Flags.Add(Chiave)")
        for k in chiavi:
            self.assertIn('"'+k+'"', patto.split("static FString Riga",1)[1] + codice("Contratto"))

    def test_corona_e_incisione(self):
        self.ordine(patto, "GM->CurrentFloor != 95", '!GM->Flags.Contains(TEXT("patto_prima"))',
                    'GM->Flags.Contains(TEXT("patto_corona"))', "GolaCoronaPatto(GM, Suolo)", "if (IsValid(A))")
        self.ordine(patto, "if (!F->bDead || GolaArenaAttiva()", "GolaIdentitaPadroni(Nome)",
                    'Id == TEXT("La Prima Gola") && GM->CurrentFloor == 95', 'Registra(GM, TEXT("patto_prima"))', 'Corona(GM, F->GetActorLocation())')
        self.ordine(patto, "GM->Walk(T + Verso)", "LineTraceSingleByChannel", "Hit.ImpactNormal", "GolaIncisionePatto", "if (!IsValid(A))")
        self.assertIn("GolaStatuaArdovan(this, PiediRe)", codice("Borgo"))

    def test_morrigan_solo_alla_resa(self):
        self.ordine(codice("Velluto"), "if (bMzPrimaResa && CurrentFloor == 69", "World.Onore >= 0.f",
                    'Flags.Add(TEXT("morrigan_risparmiata"))', "GolaPatto::Morrigan(this)", 'GolaIndizioDialogo(this, TEXT("morrigan_risparmiata")')
        self.assertIn('if (Id == TEXT("morrigan_risparmiata")) return;', patto)
        self.assertNotIn('StartsWith(', patto)


if __name__ == "__main__":
    unittest.main()
