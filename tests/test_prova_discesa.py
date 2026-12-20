"""Solo registri sintetici e controlli sul sorgente. Nessun avvio di Unreal."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
import leggi_prova_discesa as prova

ID = "9A1F" * 8
INIZIO = f"id={ID} seq=1 ms=0 aiuti=0 evento=inizio prova\n"
TRACCIA = INIZIO + f"id={ID} seq=2 ms=93000 aiuti=1 evento=ingresso 1\n"


def sintetico(molo=True):
    # evento, x, y, cm cumulati, tasti, distanza di uso, piano
    dati = [
        ("soglia_assistita", 0, -200, 0, 0, 0, 0),
        ("porta_gilda", -1200, -300, 1270, 0, 230, 0),
        ("gilda", 200000, -650, 1270, 0, 0, 0),
        ("orwen", 200000, 400, 2320, 0, 230, 0),
        ("iscritto", 200000, 400, 2320, 2, 0, 0),
        ("esci_gilda", 200000, -590, 3310, 2, 206, 0),
        ("piazza", -1200, -230, 3310, 2, 0, 0),
        ("porta_casa", -6800, -120, 9100, 2, 250, 0),
        ("casa", 200000, -400, 9100, 2, 0, 0),
        ("taglio", 200000, -400, 9100, 2, 0, 0),
        ("mescola", 200000, -400, 9100, 7, 0, 0),
        ("fuoco", 200000, -400, 9100, 17, 0, 0),
        ("promessa", 200000, -400, 9100, 30, 0, 0),
        ("esci_casa", 200000, -400, 9100, 30, 146, 0),
        ("ritorno", -6800, -220, 9100, 30, 0, 0)]
    if molo:
        dati += [("pontile", 0, 4750, 18600, 30, 0, 0),
                 ("verricello", 158, 6960, 20900, 30, 0, 0),
                 ("gabbia", 45, 7090, 21080, 30, 274, 0)]
    else:
        dati.append(("argano", 0, 3850, 18000, 30, 250, 0))
    dati += [(e, 20900, 12000, dati[-1][3], 30, 0, 1) for e in ("piano1", "stabile")]
    usi = 0
    registro = []
    tempo = 0
    for i, (evento, x, y, cm, tasti, d, piano) in enumerate(dati, 1):
        usi += int(bool(d))
        tempo += {"soglia_assistita": 0, "porta_casa": 16000, "pontile": 24000,
                  "argano": 23000, "verricello": 5500, "stabile": 1100}.get(evento, 2500)
        registro.append(f"[2026.12.22-01.02.03:010][  4]LogTemp: Display: [DISCESA] id={ID} "
                        f"n={i} ms={tempo} evento={evento} p={piano} x={x} y={y} z=110 "
                        f"mosse={cm//10} cm={cm} tasti={tasti} usi={usi} d={d}\r\n")
    return registro


class BancoDiscesa(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.log = Path(tmp.name) / "prova.log"
        self.traccia = Path(tmp.name) / "Saved" / "Tracce" / (ID + ".txt")
        self.traccia.parent.mkdir(parents=True)
        self.righe = sintetico()

    def leggi(self, righe=None, traccia=TRACCIA, ok=False):
        self.traccia.write_bytes(traccia.encode("ascii"))
        dati = "".join(self.righe if righe is None else righe)
        self.log.write_bytes(b"LogTemp: altro\n" + dati.encode("ascii"))
        esito = prova.leggi(self.log, self.traccia)
        self.assertIs(esito["assistita_coerente"], ok, esito)
        self.assertFalse(esito["partita_manuale_verificata"])
        self.assertFalse(esito["provenienza_verificata"])
        return esito

    def test_due_accessi(self):
        for molo in (True, False):
            esito = self.leggi(sintetico(molo), ok=True)
            self.assertEqual(esito["accesso"], "gabbia" if molo else "argano")
            self.assertEqual((esito["usi"], esito["ultima"]), (6, "stabile"))

    def test_ogni_taglio_e_omissione(self):
        for i in range(len(self.righe)):
            with self.subTest(indice=i):
                self.leggi(self.righe[:i])
                self.leggi(self.righe[:i]+self.righe[i+1:])
        self.leggi([self.righe[-1]])

    def test_cucina_omessa_anche_rinumerando(self):
        dati = [s for s in self.righe if "evento=taglio" not in s]
        dati = [re.sub(r" n=\d+ ", f" n={i} ", s) for i, s in enumerate(dati, 1)]
        self.assertIn("taglio", self.leggi(dati)["motivo"])

    def test_manualita_guidata_ripresa(self):
        for avvio in ("nuova_partita", "guidata", "ripresa"):
            esito = self.leggi(traccia=TRACCIA.replace("prova", avvio).replace("aiuti=1", "aiuti=0"))
            self.assertNotEqual(esito["avvio"], "prova")

    def test_traccia_assente_incompleta_o_alterata(self):
        for t in ("", INIZIO, TRACCIA[:-1], TRACCIA.replace("ingresso 1", "ingresso 2"),
                  TRACCIA.replace("aiuti=1", "aiuti=0"), TRACCIA.replace("aiuti=1", "aiuti=2"),
                  TRACCIA.replace("aiuti=0", "aiuti=1"), TRACCIA.replace(ID, "A"*32),
                  TRACCIA+f"id={ID} seq=3 ms=95000 aiuti=1 evento=chiave 1\n"):
            self.leggi(traccia=t)

    def test_registri_mescolati(self):
        self.leggi(self.righe+self.righe)
        self.leggi(self.righe+["[DISCESA] incompleto\n"])
        self.leggi([s.replace(ID, "A"*32) for s in self.righe])
        self.leggi(self.righe[:-1]+[self.righe[-1].rstrip()])

    def test_riscontri_incoerenti(self):
        for origine, nuovo in [("d=274", "d=401"), ("x=158", "x=-150"), ("y=4750", "y=3500"),
                               ("x=45", "x=2100"), ("cm=18600", "cm=9200"),
                               ("mosse=1860", "mosse=910"), ("usi=6", "usi=5"),
                               ("tasti=7", "tasti=3"), ("p=1", "p=2"), ("ms=0", "ms=100")]:
            with self.subTest(campo=origine):
                dati = [s.replace(origine, nuovo) for s in self.righe]
                self.assertNotEqual(dati, self.righe)
                self.leggi(dati)

    def test_appoggio_incompleto(self):
        fine = self.righe[-1]
        ms = int(fine.split(" ms=")[1].split()[0])
        self.leggi(self.righe[:-1] + [fine.replace(f"ms={ms}", f"ms={ms-500}")])

    def test_blocco_prima_della_discesa(self):
        dati = self.righe[:9] + [self.righe[9].replace("evento=taglio", "evento=ko_avvio_cucina")]
        esito = self.leggi(dati, INIZIO)
        self.assertIn("ko_avvio_cucina", esito["motivo"])
        self.assertEqual(esito["ultima"], "casa")

    def test_cli(self):
        self.leggi(ok=True)
        for percorso, codice in ((self.log, 0), (self.traccia, 1), (self.log.with_suffix(".assente"), 2)):
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(prova.main([str(percorso), str(self.traccia)]), codice)
            self.assertFalse(json.loads(out.getvalue())["partita_manuale_verificata"])

    def test_contratto_cpp_statico(self):
        cpp = (ROOT / "Source/LaGola/GolaProvaDiscesa.cpp").read_text(encoding="utf-8")
        for parola in ("SetActorLocation", "SetControlRotation", "Teleport", "AddMovementInput",
                       "MoveToLocation", "->EnterFloor(", "->Interact(", "->Choose(", "->OpenMenu(",
                       "->EnterInterior(", "->ExitInterior(", "Flags.Add(", "Flags.Remove(",
                       "ConsoleCommand", "SendInput", "SaveGame(", "LoadGame("):
            self.assertNotIn(parola, cpp)
        for parola in ("LaGola_collaudo", "provadiscesa", "salta", "GolaTracciaAiuto();",
                       "S.Persona.Get() != P", "Aiuti != 1", "GM->IsWalkableWorld(Pos)",
                       "InjectInputForAction(P->IA_Move", "InjectInputForAction(P->IA_Interact",
                       "Input->InputKey(", "GM->FocusActor.Get() == Bersaglio"):
            self.assertIn(parola, cpp)
        for evento in set(prova.MOLO+prova.ARGANO):
            self.assertIn(f'TEXT("{evento}")', cpp)
        self.assertEqual(cpp.count("GolaTracciaAiuto();"), 1)
        self.assertLess(cpp.index("AGolaGameMode::SaveSlot()"), cpp.index("GolaTracciaAiuto();"))

    def test_chiusura_solo_su_richiesta(self):
        cpp = (ROOT / "Source/LaGola/GolaProvaDiscesa.cpp").read_text(encoding="utf-8")
        self.assertEqual(cpp.count("RequestExit"), 1)
        fine = cpp.split("auto Stop = ")[1].split("};")[0]
        self.assertIn('if (FParse::Param(Riga, TEXT("salta")) && FParse::Param(Riga, TEXT("unattended")) && FParse::Param(Riga, TEXT("chiudidiscesa"))', fine)
        self.assertIn('&& FString(AGolaGameMode::SaveSlot()) == TEXT("LaGola_collaudo"))', fine)
        self.assertLess(fine.index("S.Nota("), fine.index("RequestExit(false)"))
        fonte = ROOT / "Source/LaGola"
        personaggio = (fonte / "GolaCharacter.cpp").read_text(encoding="utf-8")
        self.assertLess(personaggio.index("Super::Tick(Dt)"), personaggio.index("GolaTracciaDiscesa(this, Dt)"))
        self.assertIn('TEXT("provadiscesa")', (fonte / "GolaRipresaSicura.inl").read_text(encoding="utf-8"))
        self.assertIn("Sessione.Id, Sessione.Aiuti", (fonte / "GolaTraccia.cpp").read_text(encoding="utf-8"))

    def test_passaggio_in_pianta(self):
        # Modello ideale, senza inerzia o ostacoli dinamici. GolaMolo.cpp,
        # fianco del verricello a 95+7 e saetta a 230-11. Capsula di raggio 38.
        cpp = (ROOT / "Source/LaGola/GolaProvaDiscesa.cpp").read_text(encoding="utf-8")
        tappe = [(int(x), int(y)) for x, y in re.findall(
            r"FVector\((\d+),\s*(\d+),\s*Centro.Z\)", cpp)]
        self.assertEqual(tappe[-3:], [(158, 6600), (158, 6960), (45, 7090)])
        for x, y in tappe[-3:-1]:
            self.assertGreater(x-14-38, 95+7)
            self.assertLess(x+14+38, 230-11)
        self.assertGreater(tappe[-2][1]-14-38, 6820+80)
        self.assertLess(prova.hypot(tappe[-1][0], 7360-tappe[-1][1]), 327)
        self.assertLess(tappe[-1][1]+38, 7150)


if __name__ == "__main__":
    unittest.main()
