"""Custodia, controlli statici e modello delle transizioni. Nessuna partita Unreal.

Dalla radice del progetto eseguire python -B tests/test_custodia_azioni.py -v
"""
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
import math
import re
import unittest


CPP = (Path(__file__).resolve().parents[1] / "Source/LaGola/GolaCustodiaAzioni.cpp").read_text(
    encoding="utf-8-sig")
USA, CONFERMA = CPP.split("bool GolaCustodiaConferma(")
APRI = USA.split("bool GolaCustodiaUsa(")[1]
VICINO = CPP.split("static bool Vicino(")[1].split("static void Mostra(")[0]
DISP = CPP.split("static bool Disponibile(")[1].split("bool GolaCustodiaUsa(")[0]
PREZZO = int(re.search(r"PrezzoSacchi = (\d+);", CPP)[1])
PIETA = int(re.search(r"OnorePieta = (\d+)\.f;", CPP)[1])
LIMITE = 2**31 - 1
SCELTE = ("cust_registro", "cust_fornace", "cust_sacchi", "cust_garin")
ESITI = ("cust_registro", "cust_spenta", "cust_furto", "cust_vendita")


class ContrattoCpp(unittest.TestCase):
    def test_interfaccia_e_delega(self):
        self.assertIn("bool GolaCustodiaUsa(AGolaGameMode* GM, AGolaCharacter* P, const FString& K)", CPP)
        self.assertIn("bool GolaCustodiaConferma(AGolaGameMode* GM, int32 Indice)", CPP)
        self.assertNotIn("StartsWith", CPP)
        self.assertNotRegex(CPP, r"EnterInterior\(|ExitInterior\(|SetActor|SpawnActor|EnterFloor\(")
        for k in SCELTE + ("cust_fila", "cust_ceri", "cust_macine"):
            self.assertIn(f'TEXT("{k}")', USA)
        for testo in ("Bianca", "nonna", "occhi verdi", "nove giorni", "primo inverno",
                      "paga ancora", "numero al collo", "pezzo d’osso", "Notte dei Ceri"):
            self.assertIn(testo, USA)

    def test_luogo_e_focus_riverificati(self):
        for testo in ("CurrentFloor != 0", "FinFase != 0", "P->HP <= 0.f", "bInPrison",
                      "GetPlayerPawn(GM, 0) != P", "GM->FocusActor.Get()", "Punto->IsHidden()",
                      "GM->InteriorActors.Contains(Punto)", "Delta.ContainsNaN()",
                      "Delta.Size2D() > 340.f", "FMath::Abs(Delta.Z) > 300.f",
                      "GM->FocusInteractable(P)", "Scelto->Actor == Punto", "Scelto->Kind == K",
                      'TEXT("cust_accesso")', 'TEXT("custodia")', 'TEXT("bisca")',
                      'NpcById(TEXT("oste"))', "!Oste->bAlive", "Oste->bLeftTown"):
            self.assertIn(testo, VICINO)
        self.assertIn("GM->InDialogue() || !Vicino(GM, P, K)", APRI)
        self.assertIn("!Vicino(GM, P, K) || !Disponibile(GM, K)", CONFERMA)

    def test_nessun_effetto_prima_della_scelta(self):
        self.assertNotRegex(USA, r"Flags\.(Add|Remove)\(|->SaveGame\(|->AddOnore\(|->Monete\s*[\+\-]?=")
        vincoli = ("Choices.IsValidIndex(Indice)", "GM->DlgNode = -1", "Indice == 1",
                   "Vicino(GM, P, K)", "Disponibile(GM, K)", "GM->Flags.Add", "GM->SaveGame(K)")
        indici = [CONFERMA.index(x) for x in vincoli]
        self.assertEqual(indici, sorted(indici))
        self.assertEqual(CONFERMA.count("GM->SaveGame("), 1)
        self.assertIn("GM->CurDlg = FGolaDialogue();", CONFERMA)

    def test_effetti_unici(self):
        self.assertEqual(re.findall(r'Flags\.Add\(TEXT\("(\w+)"\)\)', CONFERMA), list(ESITI))
        self.assertEqual(CONFERMA.count("->AddOnore("), 1)
        self.assertEqual(CONFERMA.count("->Monete +="), 1)
        self.assertGreater(PIETA, 0)
        self.assertGreater(PREZZO, 500)
        prima, vendita = CONFERMA.split('else if (K == TEXT("cust_garin"))')
        self.assertNotIn("Monete", prima)
        self.assertIn("GM->AddOnore(OnorePieta", prima)
        self.assertNotIn("AddOnore", vendita)
        self.assertLess(vendita.index("MAX_int32 - PrezzoSacchi"), vendita.index("cust_vendita"))
        self.assertLess(vendita.index("cust_vendita"), vendita.index("P->Monete += PrezzoSacchi"))
        self.assertIn("bFurto && !bVenduta && !bSpenta", DISP)
        self.assertIn("bSpenta || bFurto || bVenduta", DISP)
        self.assertIn("World.Onore >= 0.f", DISP)
        self.assertIn("World.Onore < 0.f", DISP)


@dataclass
class Modello:
    onore: int = 0
    monete: int = 0
    flag: set = field(default_factory=lambda: {"cust_accesso"})
    luogo: str = "custodia"
    distanza: float = 200
    quota: float = 0
    focus: bool = True
    attesa: str = ""

    def disponibile(self, k):
        if not (self.focus and self.distanza <= 340 and abs(self.quota) <= 300):
            return False
        if k == "cust_garin":
            return (self.luogo == "bisca" and "cust_furto" in self.flag
                    and not self.flag.intersection({"cust_spenta", "cust_vendita"}))
        if self.luogo != "custodia" or "cust_accesso" not in self.flag:
            return False
        if k == "cust_registro":
            return k not in self.flag
        if self.flag.intersection(ESITI[1:]):
            return False
        return k == ("cust_fornace" if self.onore >= 0 else "cust_sacchi")

    def apri(self, k):
        if not self.attesa and self.disponibile(k):
            self.attesa = k

    def rispondi(self, indice):
        if not self.attesa or indice not in (0, 1):
            return
        k, self.attesa = self.attesa, ""
        if indice or not self.disponibile(k):
            return
        if k == "cust_garin":
            if self.monete > LIMITE - PREZZO:
                return
            self.monete += PREZZO
        if k == "cust_fornace":
            self.onore = min(100, self.onore + PIETA)
        self.flag.add(ESITI[SCELTE.index(k)])


class TransizioniSimulate(unittest.TestCase):
    def test_rifiuto_e_riprova(self):
        for k, esito in zip(SCELTE, ESITI):
            m = Modello(onore=-1 if k in SCELTE[2:] else 0)
            if k == "cust_garin":
                m.luogo = "bisca"
                m.flag.add("cust_furto")
            prima = (m.monete, m.onore, m.flag.copy())
            m.apri(k)
            m.rispondi(2)
            self.assertEqual(m.attesa, k)
            m.rispondi(1)
            m.rispondi(0)
            self.assertEqual((m.monete, m.onore, m.flag), prima)
            m.apri(k)
            m.rispondi(0)
            self.assertIn(esito, m.flag)
            dopo = (m.monete, m.onore, m.flag.copy())
            m.rispondi(0)
            m.apri(k)
            m.rispondi(0)
            self.assertEqual((m.monete, m.onore, m.flag), dopo)

    def test_distanza_e_cambio_di_stanza(self):
        for chiave, valore in (("distanza", 340.1), ("quota", -301), ("distanza", math.nan),
                               ("luogo", "temple"), ("focus", False), ("onore", -1), ("flag", set())):
            m = Modello(distanza=340, quota=-300)
            m.apri("cust_fornace")
            self.assertTrue(m.attesa)
            setattr(m, chiave, valore)
            m.rispondi(0)
            self.assertNotIn("cust_spenta", m.flag)
            self.assertEqual(m.monete, 0)

    def test_pieta_e_registro_indipendenti(self):
        for onore in (0, 99, 100):
            m = Modello(onore, 25)
            for k in ("cust_sacchi", "cust_fornace", "cust_registro"):
                m.apri(k)
                m.rispondi(0)
            self.assertEqual(m.flag, {"cust_accesso", "cust_spenta", "cust_registro"})
            self.assertEqual((m.monete, m.onore), (25, min(100, onore+PIETA)))
            m.onore = -10
            self.assertFalse(m.disponibile("cust_sacchi"))

    def test_furto_ripresa_e_vendita(self):
        m = Modello(-10, 25)
        for k in ("cust_fornace", "cust_sacchi", "cust_garin", "cust_registro"):
            m.apri(k)
            m.rispondi(0)
        self.assertEqual(m.flag, {"cust_accesso", "cust_furto", "cust_registro"})
        self.assertEqual(m.monete, 25)
        ripresa = Modello(5, m.monete, m.flag.copy(), "bisca")
        for _ in range(3):
            ripresa.apri("cust_garin")
            ripresa.rispondi(0)
        self.assertEqual(ripresa.monete, 25 + PREZZO)
        self.assertIn("cust_vendita", ripresa.flag)

    def test_bisca_esaurimento_e_limite_intero(self):
        for furto, vendita, spenta, eccesso in product((False, True), repeat=4):
            m = Modello(-1, LIMITE - PREZZO + int(eccesso), luogo="bisca")
            for flag, si in zip(ESITI[1:], (spenta, furto, vendita)):
                if si:
                    m.flag.add(flag)
            prima = m.monete
            m.apri("cust_garin")
            m.rispondi(0)
            ok = furto and not (vendita or spenta or eccesso)
            self.assertEqual(m.monete, LIMITE if ok else prima)
            self.assertEqual("cust_vendita" in m.flag, vendita or ok)


if __name__ == "__main__":
    unittest.main()
