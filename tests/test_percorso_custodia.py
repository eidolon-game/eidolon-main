"""Verifica il contratto con il Tempio e gli ingombri dichiarati dalla sala."""
from pathlib import Path
import math
import re
import unittest
from collections import deque

ROOT = Path(__file__).resolve().parents[1] / "Source/LaGola"
def leggi(nome):
    return (ROOT / ("Gola" + nome + ".cpp")).read_text(encoding="utf-8-sig")

passaggio = leggi("PassaggioTempio")
sala = leggi("CustodiaArredo")
gm = leggi("GameMode")
qa = leggi("ProvaCustodia")
storia = leggi("CustodiaStoria")
posta = leggi("Storie").split("bool GolaDepositaPosta(")[1]
punti = {}
for riga in sala.splitlines():
    m = re.search(r'TEXT\("(cust_\w+)"\), TEXT\("[^"]+"\), ([-\d, .]+)}', riga)
    if m:
        punti[m[1]] = tuple(map(float, m[2].split(',')))


def libero(px, py, r):
    if abs(px) + r >= 1300 or abs(py) + r >= 900:
        return False
    for x, y, gradi, w, h, _, offset in punti.values():
        u, v = px - x, py - y
        c, s = math.cos(math.radians(gradi)), math.sin(math.radians(gradi))
        dx = max(0, abs(u*c + v*s) - w/2)
        dy = max(0, abs(v*c - u*s - offset) - h/2)
        if dx*dx + dy*dy < r*r:
            return False
    return True


def visita(r):
    start = (0, -645)
    assert libero(*start, r)
    visti = {start}
    coda = deque([start])
    while coda:
        x, y = coda.popleft()
        for u, v in ((50,0),(-50,0),(0,50),(0,-50)):
            dest = (x+u,y+v)
            if dest not in visti and libero(*dest,r) and libero(x+u/2,y+v/2,r):
                coda.append(dest)
                visti.add(dest)
    return visti


class Percorso(unittest.TestCase):
    def test_punti_interattivi(self):
        self.assertEqual(set(punti), {"cust_fila", "cust_ceri", "cust_macine", "cust_fornace", "cust_registro", "cust_sacchi"})
        self.assertIn("GM->Interactables.Add({A, P.Tipo", sala)
        for k in punti:
            self.assertIn(k, qa)

    def test_passaggio_e_ritorno(self):
        self.assertIn("FVector(2600,1800,24)", passaggio)
        self.assertIn("FVector(0,-645,105)", passaggio)
        self.assertIn("FVector(535,1000,105)", passaggio)
        self.assertNotIn("->InteriorReturn =", passaggio)
        self.assertNotIn("->EnterInterior(", passaggio)
        self.assertIn("GM->InteriorReturn.Equals(Rientro)", qa)
        self.assertIn("P->GetActorLocation().Equals(Rientro", qa)

    def test_rete_e_fuoco(self):
        for r in (42, 52):
            visti = visita(r)
            for k, (x, y, *_) in {**punti, "cust_risali": (0,-845)}.items():
                with self.subTest(raggio=r, punto=k):
                    distanza, px, py = min((math.hypot(a-x, b-y),a,b) for a,b in visti)
                    self.assertLess(distanza, 240)
                    self.assertTrue(all(distanza < math.hypot(px-i,py-j)
                                        for altro,(i,j,*_) in punti.items() if altro!=k))

    def test_scelta_in_presenza(self):
        self.assertIn("GolaCustodiaAggiorna(this)", gm.split("if (GolaCustodiaConferma(this, Idx))")[1].split("return;")[0])
        self.assertIn("SetActorHiddenInGame(bFurto)", sala)
        self.assertIn("SetActorEnableCollision(!bFurto)", sala)
        self.assertIn("SetActorEnableCollision(false)", storia)
        self.assertLess(storia.index("GolaCustodiaGuardie(GM)"),storia.index("GM->SaveGame("))
        self.assertIn('if (!Flags.Contains(TEXT("cust_dorn_morto"))) Persona',gm)

    def test_plico(self):
        for tok in ("cust_dorn_morto","posta_4_fine",'GsFase(GM, TEXT("posta_4")) != 1',
                    "Lettera per Dorn", "FocusInteractable", "posta_4_deposito"):
            self.assertIn(tok, posta)
        self.assertNotIn("Materials.Empty", posta)
        self.assertNotIn("disertore_torna", posta)
        self.assertIn("GolaDepositaPosta(this, true)", gm)

    def test_isolamento(self):
        salva = gm.split("void AGolaGameMode::SaveGame(")[1].split("CreateSaveGameObject")[0]
        self.assertIn('TEXT("provacustodia")',salva)
        for tok in ("SweepTestByChannel", "SetActorLocation(Via[I],true)", "GM->Interact(P)", "GM->Choose(1)",
                    "GM->Flags = Memoria", "GM->World = Stato", "GM->DeepestFloor = Prima"):
            self.assertIn(tok,qa)
        self.assertNotIn("TeleportTo",qa)

if __name__ == "__main__":
    unittest.main()
