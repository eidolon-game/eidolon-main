"""LG-COMPLETA-03. Controlli statici e simulazioni, senza UE e senza file di gioco salvati.

Prima dell'integrazione: python -B tests/test_ripresa_sicura.py --base <repo> -v
Dopo l'integrazione: python -B tests/test_ripresa_sicura.py -v
"""
import argparse
import operator
from pathlib import Path
import re
import shlex
import struct
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
BASE = None


def applica_in_memoria(originale, patch):
    righe = originale.splitlines(keepends=True)
    risultato, n = [], 0
    for riga in patch.splitlines(keepends=True):
        if riga.startswith("@@"):
            inizio = int(riga.split()[1].split(",")[0][1:]) - 1
            risultato.extend(righe[n:inizio])
            n = inizio
        elif riga.startswith(("--- ", "+++ ", "diff --git ")):
            continue
        else:
            if riga[0] in " -":
                if riga[1:] != righe[n]:
                    raise ValueError(f"Base differente alla riga {n + 1}")
                n += 1
            if riga[0] in " +":
                risultato.append(riga[1:])
    return "".join(risultato + righe[n:])


def ordine(testo, *parti):
    i = 0
    for parte in parti:
        i = testo.index(parte, i) + len(parte)


class RipresaSicura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src = (BASE or ROOT) / "Source/LaGola"
        gm = (src / "GolaGameMode.cpp").read_text(encoding="utf-8-sig")
        if BASE:
            gm = applica_in_memoria(gm, (ROOT / "ripresa_sicura.patch").read_text(encoding="utf-8"))
        cls.inl = (ROOT / "Source/LaGola/GolaRipresaSicura.inl").read_text(encoding="utf-8")
        cls.salva = gm.split("void AGolaGameMode::SaveGame(")[1].split("const TCHAR* AGolaGameMode::SaveSlot(")[0]
        cls.carica = gm.split("bool AGolaGameMode::LoadGame()")[1].split("\n}")[0]
        cls.slot = gm.split("const TCHAR* AGolaGameMode::SaveSlot()")[1].split("\n}")[0]
        cls.scelta = cls.inl.split("static FString ScegliSlot")[1].split("static bool Valido")[0]
        elenco = cls.scelta.split("Prove[] = {")[1].split("};")[0]
        cls.parametri = {nome.lower() for nome in re.findall(r'TEXT\("(\w+)"\)', elenco)}
        cls.prefissi = re.findall(r'Opzione.StartsWith\(TEXT\("(\w+)"\)\)', cls.scelta)
        cls.traccia = (src / "GolaTraccia.cpp").read_text(encoding="utf-8-sig")

    def simula_slot(self, riga):
        # Token sintetici. Elenco e prefissi sono quelli del sorgente consegnato.
        opzioni = [x.lower().lstrip("-/") for x in shlex.split(riga) if x.startswith(("-", "/"))]
        ids = [x.partition("=")[2] for x in opzioni if x.partition("=")[0] == "provaripresa"]
        if ("partita" in opzioni and "collaudo" not in opzioni and len(ids) == 1
                and re.fullmatch(r"[0-9]+", ids[0]) and 0 < int(ids[0]) <= 2147483647):
            return f"LaGola_QA_{int(ids[0])}"
        if any(x.partition("=")[0] in self.parametri or x.startswith(tuple(self.prefissi)) for x in opzioni):
            return "LaGola_collaudo"
        return "LaGola_0"

    def test_ingressi_normali(self):
        for riga in ("", "-game -fullscreen -unattended -dx12 -NoLiveCoding",
                     "/Game/LaGola/Maps/Gola -game -GolaLeggera -GolaMisuraRAM -DisablePython"):
            self.assertEqual(self.simula_slot(riga), "LaGola_0")

    def test_prove_anche_parziali(self):
        elenco = self.traccia.split("Prove[] = {")[1].split("};")[0]
        opzioni = re.findall(r'TEXT\("(\w+)"\)', elenco)
        self.assertIn("salta", opzioni)
        for nome in opzioni + ["partita", "rileggipartita", "guidata", "provaripresa", "partitapiani",
                              "partitainizio", "partitasec", "partitadio", "verificapiano", "storia",
                              "storiaprova", "fotosolo", "camminatasec", "girostrati", "GolaProvaAudio",
                              "clipcombatpiano", "collaudodal", "senzafoto", "ossfoto", "RenderOffscreen"]:
            for arg in ("-" + nome, "/" + nome.upper() + "=2", "-" + nome + "="):
                with self.subTest(opzione=arg):
                    self.assertEqual(self.simula_slot(arg), "LaGola_collaudo")
        self.assertEqual(self.simula_slot('"" "-atelier"'), "LaGola_collaudo")

    def test_ripresa_id(self):
        riga = "-partita -novideo -provaripresa=0018"
        self.assertEqual(self.simula_slot(riga), "LaGola_QA_18")
        self.assertEqual(self.simula_slot(riga + " -rileggipartita"), "LaGola_QA_18")
        for valore in ("", "0", "1a", "+8", "-1", "2147483648", "7 -provaripresa=8", "1 -collaudo"):
            self.assertEqual(self.simula_slot("-partita -provaripresa=" + valore), "LaGola_collaudo")
        ordine(self.scelta, "bIdVisto || !bValore", "(MAX_int32 - Cifra) / 10", "Id = Id * 10 + Cifra",
               'FParse::Param(Riga, TEXT("partita"))', 'TEXT("LaGola_QA_%d")', "bProva ? Collaudo : Personale")
        self.assertNotIn("UE_BUILD_SHIPPING", self.scelta)

    def test_unico_instradamento(self):
        self.assertIn("GolaRipresa::ScegliSlot(FCommandLine::Get())", self.slot)
        self.assertIn("FParse::Param(Riga, Nome)", self.scelta)
        self.assertIn('Comandi.Contains(FString(Nome) + TEXT("="))', self.scelta)
        self.assertIn("GolaRipresa::Leggi(SaveSlot()", self.carica)
        self.assertIn("MzSlot(SaveSlot())", self.salva)
        self.assertNotIn("LaGola_0", self.carica + self.salva + self.slot)

    def test_archivio_troncato_o_di_altra_classe(self):
        ordine(self.inl, "Dati.IsEmpty()", "Lettore.ArMaxSerializeSize", "Firma != 0x53415647",
               "Formato != 3", "GPackageFileUEVersion.IsCompatible", "Numero < 0",
               "Versioni.Serialize", "Classe != UGolaSaveGame::StaticClass()->GetPathName()",
               "NewObject<UGolaSaveGame>", "D->Serialize(Archivio)", "Archivio.IsError()",
               "Lettore.IsError()", "Lettore.Tell() != Lettore.TotalSize()", "Valido(*D)")
        self.assertNotIn("UGameplayStatics::LoadGameFromSlot(", self.carica)
        self.assertNotIn("LoadObject<", self.inl)

    def test_prefisso_sintetico_e_blocco_in_scrittura(self):
        # Solo prefisso e decisioni simulate. Nessuna deserializzazione di UObject.
        firma = int(re.search(r"Firma != (0x\w+)", self.inl)[1], 16)
        formato = int(re.search(r"\bFormato != (\d+)", self.inl)[1])
        prefisso = struct.pack("<4sI", b"GVAS", 3)

        def simula(dati, *, classe=True, errore=False, fine=True, valori=True,
                   copia=True, gia_protetto=False, gia_copiato=False):
            if gia_protetto:
                return "bloccato"
            if dati is None:
                return "nuovo"
            if (len(dati) < 8 or struct.unpack_from("<II", dati) != (firma, formato)
                    or not classe or errore or not fine or not valori):
                return "bloccato"
            return "sostituisci" if gia_copiato or copia else "bloccato"

        self.assertEqual(simula(None), "nuovo")
        self.assertEqual(simula(prefisso), "sostituisci")
        for dati in [prefisso[:i] for i in range(8)] + [b"XXXXXXXX", b"GVAS\x04\0\0\0"]:
            self.assertEqual(simula(dati, gia_copiato=True), "bloccato")
        for causa in (dict(classe=False), dict(errore=True), dict(fine=False),
                      dict(valori=False), dict(copia=False), dict(gia_protetto=True)):
            self.assertEqual(simula(prefisso, **causa), "bloccato")
        self.assertEqual(simula(None, gia_protetto=True), "bloccato")

    def test_limiti_scalari_estratti(self):
        # La condizione successiva sui finali vincola solo i dati con fin_iniziato.
        semplici = self.inl.split("static bool Valido(")[1].split("const auto Ha =")[0]
        limiti = re.findall(r"D\.(\w+) (<=|>=|!=|<|>) (-?\d+)(?:\.f)?\b", semplici)
        op = {"<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge, "!=": operator.ne}
        def rifiutato(nome, x):
            return any(op[segno](x, int(limite)) for campo, segno, limite in limiti if campo == nome)
        for campo, validi, errati in (
            ("Version", [1], [0, 2]), ("Checkpoint", [1, 101], [-1, 0, 102]),
            ("DeepestFloor", [0, 100, 101], [-1, 102]), ("Level", [1], [0]),
            ("HP", [0.5, 100], [-1, 0]), ("MaxHP", [1], [0]), ("MaxStamina", [100], [0])):
            for valore in validi:
                self.assertFalse(rifiutato(campo, valore), (campo, valore))
            for valore in errati:
                self.assertTrue(rifiutato(campo, valore), (campo, valore))
        for tipo in ("EGolaClass::Pistolero", "EGuildRank::S", "EFamiliarKind::Spettro"):
            self.assertIn(tipo, self.inl)
        campi = self.inl.split("for (const float V : {")[1].split("})")[0]
        for campo in ("D.HP", "D.World.Onore", "D.World.AsseGola", "D.Stamina"):
            self.assertIn(campo, campi)
        self.assertIn("if (!FMath::IsFinite(V)) return false;", self.inl)

    def test_incoerenze_finali(self):
        ordine(self.inl, "(bNyx && bErebo)", "(bBevi && bBrucia)", "((bBevi || bBrucia) && !bDentro)",
               "(bAvvio && D.DeepestFloor != 101)", 'Ha(TEXT("fin_ombra")) && !(bNyx || bErebo)',
               'Ha(TEXT("fin_abel_caduto"))', "if (bNyx || bErebo)", "I <= 7", 'TEXT("verso_%d")')

    def test_blocco_prima_di_modificare_il_giocatore(self):
        ordine(self.carica, "GolaRipresa::Leggi(", "ELettura::Assente", "ELettura::Valida",
               "return false;", "if (!IsValid(P))", "SpawnActor<AGolaFamiliar>",
               "if (!IsValid(MzFamiglio))", "P->Familiar->Destroy()", "P->Armi.Reset()",
               "P->Look =", "P->SetClass(", "World = S->World", "GolaTracciaInizio(true)")
        self.assertNotIn("return false", self.carica.split("P->Familiar->Destroy()")[1])
        self.assertNotIn("P->SetFamiliar(", self.carica)

    def test_scrittura_e_copia(self):
        ordine(self.salva, "Valido(*S)", "SaveGameToMemory", "Decodifica(MzNuovi)", "Preparato(MzSlot)",
               "SaveDataToSlot(MzNuovi, MzSlot, 0)", "bPersonaleProtetto = true")
        ordine(self.inl, "LoadDataFromSlot", "Decodifica(Dati)", "bPersonaleProtetto = true",
               "if (Slot != Personale) return true", "if (bPersonaleProtetto) return false",
               "Leggi(Slot, Vecchi", "ELettura::Errore) return false", "|| bCopiaEseguita",
               "SaveArrayToFile(Vecchi", "FILEWRITE_NoReplaceExisting", "bCopiaEseguita = true")
        self.assertNotIn(".Delete(", self.inl + self.salva)

    def test_vecchi_salvataggi(self):
        for token in ("P->StatSpirito = 3", "S->Attivi.IsValidIndex(a)", "S->Stati.IsValidIndex(i)",
                      "P->Pg.Init()", "S->BossStato.Num() == 0", "S->BossKills.Num()", "P->ArmaSel = -1"):
            self.assertIn(token, self.carica)
        self.assertNotIn("BossStato.Num()", self.inl)
        self.assertNotIn("D.Armi.Num()", self.inl)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--base", type=Path)
    args, altri = parser.parse_known_args()
    BASE = args.base
    print("Solo codice e input sintetici, nessun accesso agli slot.", file=sys.stderr)
    unittest.main(argv=[sys.argv[0], *altri])
