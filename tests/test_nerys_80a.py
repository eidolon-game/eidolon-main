"""LG-NERYS-80A. Python -B tests/test_nerys_80a.py -v. Nessun avvio del gioco.
Il test verifica anche gli agganci. Le transizioni sono simulate in Python.
"""
from collections import deque
from itertools import product
from pathlib import Path
import math
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOD = "Source/LaGola/"
INTEGRATA = True


def fonte(path):
    if (ROOT / path).is_file():
        return (ROOT / path).read_text(encoding="utf-8-sig")
    # Una copia sparsa può escludere i dati della storia.
    return subprocess.check_output(
        ["git", "--no-optional-locks", "show", "HEAD:" + path], cwd=ROOT
    ).decode("utf-8-sig")


cpp = (ROOT / MOD / "GolaNerys.cpp").read_text(encoding="utf-8-sig")
campo, gm, finale, npc = (fonte(MOD + f) for f in (
    "GolaOutpost.cpp", "GolaGameMode.cpp", "GolaFinale.cpp", "GolaNPC.cpp"))
trama = fonte("docs/gola/Docs/Lore/TRAMA.md")
storie = fonte("Content_Raw/Dati/storie.txt")
esiti = ("nerys_libera", "nerys_denunciata", "nerys_uccisa")
taglia = int(re.search(r"constexpr int32 Taglia = (\d+);", cpp)[1])
crea, dopo = cpp.split("bool GolaNerysUsa(")
usa, scelta = dopo.split("bool GolaNerysScelta(")
rami = dict(re.findall(r"case (\d):(.+?)break;", scelta, re.S))


class Lanterna(unittest.TestCase):
    def test_canone_e_indizio(self):
        for testo in ("L'Ultima Lanterna (80,5)", "ha guidato la squadra di Orwen",
                      "taglia pagata, ma la bruciano", "mappa dell'interno di Varn"):
            self.assertIn(testo, trama)
        self.assertIn("flag indizio_nerys", storie)
        self.assertIn('if (GM->Flags.Contains(TEXT("indizio_nerys")))', usa)
        for fonte_testo in (storie, usa):
            self.assertIn("Lo sapevi dal piano otto.", fonte_testo)
        self.assertNotRegex(cpp, r"GuildPoints|World\.Onore|->Rank|FinSquarci|nerys_mappa|GolaQuests")

    def test_solo_ultimo_campo(self):
        for testo in ('GM->InteriorKind == TEXT("avamposto")', "GM->AvampostoN == 4",
                      "GM->CurrentFloor == 80", "GM->FinFase == 0"):
            self.assertIn(testo, crea)
        self.assertIn("CurrentFloor = N * 20", campo)
        self.assertIn('InteriorKind = TEXT("avamposto"); InteriorReturn = GOA;', campo)
        self.assertIn("PianoDopo == 81 ? 4", campo)
        self.assertIn("GM->InteriorActors.Add(Nerys)", crea)
        self.assertIn("GM->FloorActors.Add(Nerys)", crea)
        self.assertIn("InteriorActors.Contains(Interactables[i].Actor)", gm)
        self.assertIn('if (K != TEXT("nerys:lanterna")) return false;', usa)
        self.assertIn("GM->FocusInteractable(P)", crea)
        self.assertIn("GM->InteriorActors.Contains(Bersaglio->Actor)", crea)
        self.assertLess(crea.index("WaitOnExistingCompression(true)"), crea.index("IsCompressedDataValid()"))
        self.assertLess(crea.index("IsCompressedDataValid()"), crea.index("GolaAnimGioca("))

    def test_mappa_reale(self):
        # Stesse dimensioni, posizione e ricerca del lago di EnterAvamposto.
        righe = re.findall(r'TEXT\("([#][^"]+[#])"\)', campo.split("Mappe[4][16]")[1].split("};")[0])
        self.assertEqual(len(righe), 64)
        righe = righe[48:]
        self.assertEqual({len(r) for r in righe}, {26})
        self.assertIn("const float AT = 200.f", campo)
        self.assertIn("(x - WN / 2) * AT, (y - HN / 2) * AT", campo)
        xcm, ycm = map(int, re.search(r"InteriorReturn \+ FVector\((-?\d+), (-?\d+), 0\)", crea).groups())
        self.assertEqual((xcm % 200, ycm % 200), (0, 0))
        nx, ny = 13 + xcm // 200, 8 + ycm // 200
        punti = {(x, y): v for y, riga in enumerate(righe) for x, v in enumerate(riga)}
        arrivo = next(p for p, v in punti.items() if v == "P")
        self.assertEqual(punti[nx, ny], ".")
        self.assertEqual((nx - arrivo[0], ny - arrivo[1]), (-2, -1))
        lago = next((x, y) for y in range(13, 0, -1) for x in range(1, 23)
                    if all(punti[x+i, y+j] == "." for i, j in product(range(-1, 2), repeat=2)))
        self.assertGreater(math.dist(lago, (nx, ny)) * 200, 360)
        self.assertIn("l", (punti[nx-1, ny], punti[nx+1, ny]))
        for dy in (0, 1):
            self.assertGreater(math.dist(lago, (nx+1, ny+dy)) * 200, 320)
            self.assertGreater(abs(lago[0] - nx - 1) * 200, 110)
        altri = [(x, y) for (x, y), v in punti.items() if v in "FMBTCG1234SR"]
        altri.append((lago[0], lago[1] - 380 / 200))
        # Ricerca su griglia. Una casella adiacente deve permettere il dialogo senza concorrenza.
        coda, visti = deque([arrivo]), {arrivo}
        while coda:
            x, y = coda.popleft()
            for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if q not in visti and punti.get(q) in (".", "l"):
                    coda.append(q)
                    visti.add(q)
        self.assertIn((nx+1, ny), visti)
        self.assertTrue(all(math.dist((nx+1, ny), q) * 200 > 340 for q in altri))
        self.assertIn("Dist > 340.f", gm)

    def test_assenza_cittadina(self):
        self.assertIn('Npc(TEXT("nerys"), TEXT("Nerys")', npc)
        self.assertIn("UpdateRoutine(N, W)", npc)
        self.assertIn('N.Place == "assente"', gm)
        for testo in ("Fata.bLeftTown = true", 'Fata.Place = TEXT("assente")',
                      "Fata.Routine.Reset()", "Via.H0 = 0.f", "Via.H1 = 24.f",
                      "Via.Place = Fata.Place", "NpcActors.FindRef", "NpcRigs.FindRef",
                      "Vecchia->SetActorEnableCollision(false)", "Vecchia->SetActorHiddenInGame(true)"):
            self.assertIn(testo, crea)
        self.assertIn("GolaNerys::FuoriSoglia(GM, *Fata)", scelta)
        self.assertIn("GM->Interactables.RemoveAll", scelta)
        self.assertIn("Figura->SetActorHiddenInGame(true)", scelta)

    def test_un_bivio_un_salvataggio(self):
        self.assertGreater(taglia, 0)
        self.assertEqual(set(rami), {"0", "1", "2"})
        self.assertEqual(cpp.count("GM->SaveGame("), 1)
        self.assertEqual(cpp.count("P->Monete +="), 1)
        self.assertEqual(cpp.count("GM->Flags.Add("), 3)
        self.assertNotIn("Flags.Remove", cpp)
        self.assertLess(scelta.index("GolaNerys::Decisa(GM)"), scelta.index("switch (Idx)"))
        self.assertLess(scelta.index("GM->DlgNode = -1"), scelta.index("switch (Idx)"))
        self.assertLess(scelta.index("P->Monete +="), scelta.index("GM->SaveGame("))
        self.assertIn("MAX_int32 - GolaNerys::Taglia", rami["1"])
        self.assertIn("Idx == 3", scelta)
        self.assertIn("Choices.IsValidIndex(Idx)", scelta)
        self.assertIn("GolaNerys::Vicina(GM, P)", scelta)
        self.assertEqual(usa.count("Nodo.Choices.AddDefaulted_GetRef()"), 4)
        self.assertNotRegex(crea + usa, r"Flags\.Add|Monete \+=|SaveGame\(")
        for s in ("S->Npcs = Npcs", "Npcs = S->Npcs", "S->Flags = Flags.Array()",
                  "Flags = TSet<FString>(S->Flags)", "S->Monete = P->Monete", "P->Monete = S->Monete"):
            self.assertIn(s, gm)

    def test_simulazione_rientri(self):
        # Estrae dal C++ flag, morte e pagamento. Simula rientro e nuova pressione con ogni indice.
        blocchi = set(re.findall(r'Flags.Contains\(TEXT\("(nerys_\w+)"\)\)',
                                 crea.split("static bool Decisa")[1].split("static void")[0]))
        self.assertEqual(blocchi, set(esiti))

        def applica(stato, indice):
            flags, viva, saldo = stato
            if flags & blocchi or not viva or str(indice) not in rami:
                return stato
            ramo = rami[str(indice)]
            aggiunte = set(re.findall(r'Flags.Add\(TEXT\("(\w+)"\)\)', ramo))
            paga = taglia if "P->Monete += GolaNerys::Taglia" in ramo else 0
            return flags | aggiunte, "Fata->bAlive = false" not in ramo, saldo + paga

        start = ({"avamposto_4"}, True, 17)
        for primo, secondo in product(range(3), range(-1, 5)):
            fine = applica(start, primo)
            self.assertEqual(fine, (start[0] | {esiti[primo]}, primo == 0, 17 + (taglia if primo == 1 else 0)))
            ripresa = (fine[0].copy(), fine[1], fine[2])
            self.assertEqual(applica(ripresa, secondo), fine)
        for annulla in (-1, 3, 4):
            self.assertEqual(applica(start, annulla), start)
        for esito, indice in product(esiti, range(3)):
            # Anche un vecchio stato con un flag e il PNG ancora vivo non deve pagare due volte.
            vecchio = ({esito}, True, 42)
            self.assertEqual(applica(vecchio, indice), vecchio)

    def test_camera_di_varn(self):
        self.assertIn("case 4:", finale)
        dentro = finale.split("void AGolaGameMode::FinaleDentro(")[1].split("bool AGolaGameMode::FinaleInteract")[0]
        self.assertIn('InteriorKind = TEXT("finale_gigante")', dentro)
        self.assertIn("FinFase = 4", dentro)
        self.assertIn("FinSquarci = 3", dentro)
        self.assertIn('TEXT("fin_squarcia")', dentro)
        self.assertIn('TEXT("fin_fuoco")', dentro)
        self.assertIn("FinSquarci != 3", finale)
        self.assertIn("FinSquarci < 3", finale)
        self.assertIn("FinaleDentro(P)", finale)
        if not INTEGRATA:
            self.assertNotIn("nerys", dentro.lower())


    def test_geometria_interna_varn(self):
        # Stima planare sui solidi della base. Verifica distanze, non collisioni UE o telecamera.
        dentro = finale.split("void AGolaGameMode::FinaleDentro(")[1].split("bool AGolaGameMode::FinaleInteract")[0]
        self.assertIn("GetCapsuleComponent()->InitCapsuleSize(38.f, 92.f)", fonte(MOD + "GolaCharacter.cpp"))
        self.assertIn("FVector(1.f, 1.f, 3.f), Vena", dentro)
        self.assertIn("FVector(4.f, 4.f, 4.f)", dentro)
        self.assertIn("FMath::Cos(A) * 1900.f", dentro)
        self.assertIn("FVector(0, -690, 120)", dentro)
        self.assertIn("FVector(0, 900, 200)", dentro)
        self.assertIn("v / 3.f * 2.f * PI + 0.5f", dentro)
        self.assertIn("FMath::Cos(A) * 1300.f", dentro)
        self.assertIn("Dist > 340.f", gm)
        angoli = [v / 3 * math.tau + 0.5 for v in range(3)]
        bersagli = [((math.cos(a)*1300, math.sin(a)*1300), 50) for a in angoli]
        bersagli.append(((0, 900), 200))
        partenza = (0, -690)
        # Passando dal centro, un punto a 260 cm da ciascun bersaglio è a portata.
        # Controllo continuo della distanza fra i segmenti radiali e gli altri solidi.
        tappe = [partenza]
        for (x, y), r in bersagli:
            d = math.hypot(x, y)
            punto = (x*(1-260/d), y*(1-260/d))
            self.assertLess(math.dist(punto, (x, y)), 340)
            tappe.append(punto)
        for x, y in tappe:
            self.assertLessEqual(math.hypot(x, y), 1200)
            for (bx, by), r in bersagli:
                t = max(0, min(1, (bx*x + by*y) / (x*x+y*y)))
                self.assertGreater(math.dist((bx, by), (x*t, y*t)), r+38)
        # All'arrivo il giocatore non deve agganciare la vena alle sue spalle.
        self.assertEqual(sum(math.dist(partenza, b) < 340 for b, r in bersagli), 0)
        self.assertEqual(sum(math.dist((0,-1200), b) < 340 for b, r in bersagli), 1)
        self.assertGreater(min(math.dist(partenza, b) - r - 38 for b,r in bersagli),500.)


if INTEGRATA:
    class Chiamanti(unittest.TestCase):
        def test_innesti(self):
            entra = campo.split("void AGolaGameMode::EnterAvamposto(")[1].split("\n}", 1)[0]
            self.assertLess(entra.index("GolaNerysCampo(this)"), entra.index('SaveGame(TEXT("avamposto"))'))
            inter = gm.split("void AGolaGameMode::Interact(")[1].split("\n}", 1)[0]
            self.assertRegex(inter, r'if\s*\(\s*GolaNerysUsa\(this,\s*K,\s*P\)\s*\)\s*return;')
            scegli = gm.split("void AGolaGameMode::Choose(")[1].split("\n}", 1)[0]
            self.assertRegex(scegli, r'if\s*\(\s*GolaNerysScelta\(this,\s*Idx\)\s*\)\s*return;')


if __name__ == "__main__":
    unittest.main()
