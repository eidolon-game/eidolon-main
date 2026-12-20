"""Prove geometriche 2D e controllo dei sorgenti. Nessuna esecuzione del motore."""
import collections
import itertools
from pathlib import Path
import re
import subprocess
import unittest
OUT = Path(__file__).resolve().parents[1]

def originale(nome):
    p = OUT/nome
    if p.is_file():
        return p.read_text(encoding="utf-8-sig")
    # Anche quando la cartella dei dati non fa parte del checkout ridotto.
    return subprocess.check_output(["git","show","HEAD:"+nome],cwd=OUT).decode("utf-8-sig")


PAV = "Source/LaGola/GolaPavimento.cpp"
ROC = "Source/LaGola/GolaRocceAiCubi.cpp"
CPP = (OUT / PAV).read_text(encoding="utf-8")
DIAG = (OUT / ROC).read_text(encoding="utf-8")
GM = originale("Source/LaGola/GolaGameMode.cpp")
RIGHE = originale("Content_Raw/Dati/sezioni_cripte.txt").splitlines()
I = next(i for i, t in enumerate(RIGHE) if t.startswith("@sezione il refettorio dei monaci"))
SALA = RIGHE[I+1:I+21]
VERTICI = dict(a=(0, 0), b=(1, 0), c=(0, 1), d=(1, 1))
CARDINALI = {(1, 0), (-1, 0), (0, 1), (0, -1)}


def somma(p, q):
    return p[0]+q[0], p[1]+q[1]


def fascia(celle):
    return {somma(p, delta) for p in celle for delta in itertools.product(range(-1, 2), repeat=2)}


def lati_cpp():
    risultati = []
    for x, y, a, b in re.findall(r'MzFianco\(x( [+-] 1)?, y( [+-] 1)?, ([abcd]), ([abcd])\);', CPP):
        risultati.append(((int(x.replace(" ", "") or 0), int(y.replace(" ", "") or 0)),
                          VERTICI[a], VERTICI[b]))
    return risultati


def bordi(libere, affacci):
    prima = fascia(libere | affacci)
    seconda = fascia(prima) - prima
    for p in seconda:
        for delta, a, b in lati_cpp():
            vicino = somma(p, delta)
            if vicino in prima:
                yield p, vicino, somma(p, a), somma(p, b)


def varianti():
    assert all(len(s) == 20 for s in SALA)
    for specchio in (False, True):
        for r in range(4):
            celle = set()
            for y, riga in enumerate(SALA):
                for x, c in enumerate(riga):
                    if c == "#":
                        continue
                    a, b = 19-x if specchio else x, y
                    for _ in range(r):
                        a, b = 19-b, a
                    celle.add((68+a, 24+b))
            yield celle


class Cripte09(unittest.TestCase):
    def test_diagnosi_anche_senza_massi(self):
        self.assertLess(DIAG.index("GolaDiagnosiArrediCripte09(W, FloorActors);"),
                        DIAG.index("if (!Crosta && !Massi.Num()) return;"))

    def test_nessuna_collisione_o_modifica_rete(self):
        r = CPP.split("void GolaRocciaPiena(", 1)[1]
        self.assertIn("const TArray<uint8>& Map, const TArray<uint8>& Vuoto", r)
        for segno in ["ECollisionEnabled::NoCollision", "SetCanEverAffectNavigation(false)",
                      "CreateMeshSection_LinearColor(0, V, T, Nr, Uv, Cc, Tg, false)",
                      "MzPiano->CurrentFloor >= 1 && MzPiano->CurrentFloor <= 10",
                      "if (!bMzCripte || Dist[y * MapN + x] != 2)", "Dist[MzY * MapN + MzX] != 1",
                      "Map[i] || (Vuoto.IsValidIndex(i) && Vuoto[i])", "MzVertice.Z = -6000."]:
            self.assertIn(segno, r)
        self.assertEqual(r.count("SpawnActor<"), 1)
        self.assertEqual(r.count("NewObject<UProceduralMeshComponent>"), 1)
        self.assertIn("GolaCieloAperto(F) && bAnello", GM)
        self.assertIn("NicchiaUscita = Dn2 + Dd", GM)

    def test_orientamento_triangulari(self):
        self.assertEqual(len(lati_cpp()), 4)
        self.assertEqual({d for d, _, _ in lati_cpp()}, CARDINALI)
        self.assertIn("MzNormale(-MzU.Y, MzU.X, 0.)", CPP)
        self.assertIn("T.Append({ MzBase, MzBase + 2, MzBase + 1, MzBase + 1, MzBase + 2, MzBase + 3 });", CPP)
        for d, a, b in lati_cpp():
            ux, uy = b[0]-a[0], b[1]-a[1]
            self.assertEqual((-uy, ux), d)
            self.assertEqual((a[0]+b[0]-1, a[1]+b[1]-1), d)
            # Come nel dorso a,c,b del modulo, normale frontale opposta al prodotto vettoriale.
            v = [(*a, 415), (*b, 500), (*a, -6000), (*b, -6000)]
            for i, j, k in ((0, 2, 1), (1, 2, 3)):
                x, y, z = (v[j][n]-v[i][n] for n in range(3))
                u, w, h = (v[k][n]-v[i][n] for n in range(3))
                self.assertGreater((z*w-y*h)*d[0] + (x*h-z*u)*d[1], 0)

    def test_refettorio_otto_varianti(self):
        for n, libere in enumerate(varianti()):
            with self.subTest(variante=n):
                # Verifica di una sala isolata con entrambe le sue porte allungate.
                # La pianta completa della partita casuale non è registrata nel log.
                porte = [p for p in libere if p[0] in (68, 87) or p[1] in (24, 43)]
                self.assertEqual(len(porte), 4)
                for x, y in porte:
                    dx, dy = int(x == 87)-int(x == 68), int(y == 43)-int(y == 24)
                    libere.update((x+dx*k, y+dy*k) for k in range(1, 8))
                self.verifica_anello(libere, set())

    def verifica_anello(self, libere, affacci):
        zona = fascia(libere | affacci)
        facce = list(bordi(libere, affacci))
        attesi = {(somma(p, d), p) for p in zona for d in CARDINALI if somma(p, d) not in zona}
        self.assertEqual(len(facce), len(attesi))
        self.assertEqual({(p, q) for p, q, _, _ in facce}, attesi)
        self.assertGreater(len(facce), 0)
        # Anche a cavallo dei blocchi da 26 celle, nessun bordo aperto o duplicato.
        self.assertEqual(collections.Counter(a for _, _, a, _ in facce),
                         collections.Counter(b for _, _, _, b in facce))
        for p, q, a, b in facce:
            self.assertNotIn(p, zona)
            self.assertNotIn(q, libere | affacci)
            self.assertNotIn(p, libere | affacci)
            self.assertEqual(abs(a[0]-b[0])+abs(a[1]-b[1]), 1)

    def test_affaccio_e_corridoio_stretto(self):
        via = {(x, 26) for x in range(16, 43)} | {(26, y) for y in range(6, 40)}
        pozzo = set(itertools.product(range(27, 35), range(19, 26)))
        self.verifica_anello(via, pozzo)

    def test_diagnosi_solo_su_richiesta(self):
        self.assertIn('if (Piano == 1 && FParse::Param(FCommandLine::Get(), TEXT("diagcripte09")))', DIAG)
        self.assertIn("GetInstanceTransform(MzI, MzPosa, true)", DIAG)
        self.assertIn("MzTotale <= 60", DIAG)
        corpo = DIAG.split("static void GolaDiagnosiArrediCripte09", 1)[1].split("void GolaRocceAiCubi(", 1)[0]
        self.assertNotRegex(corpo, r"->Set|->Destroy|SpawnActor|RandRange")


if __name__ == "__main__":
    unittest.main()
