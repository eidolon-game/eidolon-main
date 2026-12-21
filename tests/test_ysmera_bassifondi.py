"""LG-COMPLETA-03-storia. Eseguire con python -B tests/test_ysmera_bassifondi.py -v.
Controlli sui sorgenti e simulazione delle transizioni, senza avviare Unreal.
Dopo l'integrazione nel progetto, controlla anche gli agganci del PM.
"""
from pathlib import Path
from itertools import product
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOD = Path("Source/LaGola")
INTEGRATO = (ROOT / MOD / "GolaGameMode.cpp").is_file()
BASE = ROOT if INTEGRATO else ROOT.parents[1] / "LG_INTEGRAZIONE/repo"


def leggi(p):
    return p.read_text(encoding="utf-8-sig")


cpp = leggi(ROOT / MOD / "GolaYsmera.cpp")
gm = leggi(BASE / MOD / "GolaGameMode.cpp")
city = leggi(BASE / MOD / "GolaCity.cpp")
ninna = leggi(BASE / MOD / "GolaNinna.cpp")
crea, usa = cpp.split("bool GolaYsmeraUsa(")
parla, libera = usa.split('GM->Flags.Add(TEXT("ysmera_liberata"));')
event = 'GolaIndizioDialogo(GM, TEXT("ysmera_liberata"), P);'
capt, free, dead, verse = "regina_prigioniera", "ysmera_liberata", "morto_Regina Ysmera", "verso_6"


class Sorgenti(unittest.TestCase):
    def test_api_e_rivolta(self):
        self.assertIn("void GolaYsmeraCrea(AGolaGameMode* GM)", crea)
        self.assertTrue(usa.startswith("AGolaGameMode* GM, const FString& K, AGolaCharacter* P)"))
        caos = city.split("void AGolaGameMode::ChaosStep()", 1)[1].splitlines()[0]
        self.assertIn("CityChaos = 2", caos)
        self.assertIn('Flags.Add(TEXT("regina_prigioniera"))', caos)
        self.assertNotIn(free, caos)
        self.assertNotIn("rivolta_vista", cpp)
        self.assertEqual(cpp.count("GolaYsmera::Prigioniera(GM)"), 2)
        for cond in ("GM->CurrentFloor == 0", "!GM->InInterior()", "GM->FinFase == 0",
                     "GM->CityChaos >= 2", '&& GM->Flags.Contains(TEXT("regina_prigioniera"))',
                     '!GM->Flags.Contains(TEXT("ysmera_liberata"))',
                     '!GM->Flags.Contains(TEXT("morto_Regina Ysmera"))'):
            self.assertIn(cond, crea)

    def test_cella_e_modello(self):
        for token in ('CityDoors.Find(TEXT("covo"))', "GolaCasaLibera(", "GolaTerrenoAltezza(",
                      "OverlapBlockingTestByChannel(", "GolaGroundRig(Regina, Centro.Z)",
                      "GM->FloorActors.Add(Regina)", 'It.Kind.StartsWith(TEXT("ysmera:"))',
                      "SK_Umano_02_DonnaAdulta", "A_Umano_CivIdle", "FRotator(0, 180, 0)"):
            self.assertIn(token, crea)
        self.assertLess(crea.index("WaitOnExistingCompression(true)"), crea.index("IsCompressedDataValid()"))
        self.assertLess(crea.index("IsCompressedDataValid()"), crea.index("GolaAnimGioca("))
        self.assertIn('ActorHasTag(TEXT("YsmeraGrata"))', libera)
        self.assertIn("SetActorEnableCollision(false)", libera)
        self.assertIn("SetActorHiddenInGame(true)", libera)
        self.assertIn("Interactables.RemoveAll", libera)

    def test_due_gesti(self):
        self.assertIn('Regina, TEXT("ysmera:parla")', crea)
        self.assertIn('K != TEXT("ysmera:parla") && K != TEXT("ysmera:libera")) return false;', parla)
        self.assertIn('GM->FocusInteractable(P)', parla)
        self.assertIn("Incontro->Kind != K", parla)
        self.assertIn("GM->InDialogue()", parla)
        self.assertIn("Distanza.Y > -65.f", parla)
        self.assertRegex(parla, r'(?s)if \(K == TEXT\("ysmera:parla"\)\).*?Kind = TEXT\("ysmera:libera"\);.*?return true;\s*}\s*$')
        self.assertNotRegex(crea + parla, r"Flags\.(Add|Remove)\(|SaveGame\(|GolaIndizioDialogo\(")
        self.assertNotIn("Chiudi.Flag", cpp)

    def test_un_solo_evento_e_salvataggio(self):
        self.assertEqual(cpp.count("GolaIndizioDialogo("), 1)
        self.assertEqual(cpp.count("GM->SaveGame("), 1)
        self.assertLess(libera.index('Flags.Remove(TEXT("regina_prigioniera"))'), libera.index(event))
        self.assertLess(libera.index(event), libera.index("GM->SaveGame("))
        self.assertEqual(re.findall(r'Flags\.Add\(TEXT\("([^"]+)"\)\)', cpp), [free])
        for token in ("S->Flags = Flags.Array()", "Flags = TSet<FString>(S->Flags)",
                      "S->CityChaos = CityChaos", "CityChaos = S->CityChaos"):
            self.assertIn(token, gm)

    def test_canone(self):
        self.assertNotIn("World.Onore", cpp)
        self.assertIn('K == TEXT("ysmera_liberata") && GM->World.Onore < 0.f', ninna)
        self.assertIn("if (GM->Flags.Contains(GolaNinna::FlagVerso(6))) return;", ninna)
        self.assertIn("GM->Flags.Add(GolaNinna::FlagVerso(6))", ninna)
        self.assertIn('!bConosceva && GM->Flags.Contains(TEXT("verso_6"))', libera)
        self.assertIn("GolaVerso(6)", libera)
        testo = "«Chi ti culla ha le mani buie, ma non ti lascerà.»"
        self.assertIn(testo, ninna)
        self.assertIn(testo, leggi(BASE / "docs/gola/Docs/Lore/INDIZI_PER_PIANO.md"))
        self.assertIn("regina Ysmera dopo la rivolta", leggi(BASE / "docs/gola/Docs/Lore/TRAMA.md"))


if INTEGRATO:
    class Agganci(unittest.TestCase):
        def test_chiamate_pm(self):
            citta = gm.split("void AGolaGameMode::EnterCity(", 1)[1].split("\n}", 1)[0]
            self.assertLess(citta.index("BassifondiCostruisci()"), citta.index("GolaYsmeraCrea(this)"))
            inter = gm.split("void AGolaGameMode::Interact(", 1)[1].split("\n}", 1)[0]
            self.assertRegex(inter, r'if\s*\(\s*GolaYsmeraUsa\(this,\s*K,\s*P\)\s*\)\s*return;')


class Simulazione(unittest.TestCase):
    def test_percorsi(self):
        # Modello indipendente. La chiave della grata appartiene alla scena, mai al salvataggio.
        for caos, prigioniera, libera_prima, morta, noto, onore in product(
                (0, 1, 2, 3), (False, True), (False, True), (False, True), (False, True), (-1, 0, 1)):
            flags = {s for s, si in ((capt, prigioniera), (free, libera_prima), (dead, morta), (verse, noto)) if si}
            prima = flags.copy()
            eventi = []
            salvataggi = []

            def entra():
                if caos >= 2 and capt in flags and free not in flags and dead not in flags:
                    return "parla"
                return None

            def interagisci(azione, focus):
                if azione != focus or entra() is None:
                    return focus
                if azione == "parla":
                    return "libera"
                flags.add(free)
                flags.discard(capt)
                eventi.append(free)
                if onore < 0:
                    flags.add(verse)
                salvataggi.append(flags.copy())
                return None

            scena = entra()
            scena = interagisci("libera", scena)  # apertura forzata prima di ascoltare
            scena = interagisci("parla", scena)
            self.assertEqual((flags, eventi, salvataggi), (prima, [], []))
            scena = entra()  # andato via, poi tornato
            scena = interagisci("parla", scena)
            scena = interagisci("libera", scena)
            possibile = caos in (2, 3) and prigioniera and not (libera_prima or morta)
            self.assertEqual(len(eventi), int(possibile))
            self.assertEqual(len(salvataggi), int(possibile))
            if possibile:
                flags = salvataggi[0].copy()
                self.assertIn(free, flags)
                self.assertNotIn(capt, flags)
                self.assertIsNone(entra())
            else:
                self.assertEqual(flags, prima)
            self.assertEqual(verse in flags, noto or (possibile and onore < 0))
            dopo = flags.copy()
            onore = -1
            interagisci("libera", "libera")  # vecchio comando, anche dopo cambio di onore
            self.assertEqual((flags, len(eventi), len(salvataggi)), (dopo, int(possibile), int(possibile)))


if __name__ == "__main__":
    unittest.main()
