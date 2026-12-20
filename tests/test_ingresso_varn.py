"""Varn, simulazione in pianta in cm. Eseguire con python -B tests/test_ingresso_varn.py -v.

Riferimento 172bd6f, GolaFinale.cpp (FinaleDentro, FinaleInteract), GolaGameMode.cpp
(FocusInteractable) e GolaCharacter.cpp (capsula e camera). La mappa con due vene
e l'ingresso a -690 sono ipotesi del PM. Nessun caricamento del gioco o degli asset.
Si cercano percorsi espliciti, senza inferire l'impossibilità da una ricerca fallita.
"""
from itertools import permutations
from math import cos, dist, hypot, radians, sin, tau
import unittest


CENTRO = (0, 0)
INGRESSO = (0, -690)
PRECEDENTE = (0, -1200)
GIOCATORE = 38
PAVIMENTO = 2000
FOCUS = 340
SONDA = 16
CUORE = ((0, 900), 200)


def radiale(raggio, angolo):
    return raggio * cos(angolo), raggio * sin(angolo)


VENE = tuple((radiale(1300, i * tau / 3 + 0.5), 50) for i in range(3))
# Proiezione conservativa delle costole inclinate di 25 gradi, alte 1200.
COSTOLE = tuple((radiale(1900, i * tau / 16), 120 + 600 * sin(radians(25)))
                for i in range(16))


def distanza_segmento(p, a, b):
    """Minimo sull'intero segmento, inclusi i due estremi e i tratti di lunghezza zero."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    norma2 = dx * dx + dy * dy
    if not norma2:
        return dist(p, a)
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / norma2
    t = min(1, max(0, t))
    return dist(p, (a[0] + t * dx, a[1] + t * dy))


def margine(a, b, ostacoli, raggio=GIOCATORE):
    # Il disco del pavimento è convesso. Il punto più esterno è uno degli estremi.
    bordo = PAVIMENTO - max(hypot(*a), hypot(*b))
    return min(bordo, *(distanza_segmento(c, a, b) - r for c, r in ostacoli)) - raggio


def selezionabile(p, bersaglio, attivi):
    # Fra le vene e il cuore imponiamo un solo candidato. Nessuna dipendenza da
    # direzione o isteresi. Z del giocatore 92-120, obiettivi 120 e 200 (limite 300).
    visibili = [o for o in attivi if dist(p, o[0]) <= FOCUS]
    return (visibili == [bersaglio] and
            (bersaglio == CUORE or dist(p, bersaglio[0]) < 400))


def itinerario(inizio, ordine, extra=()):
    """Cammino continuo con una sosta per bersaglio. A scelta fatta si verifica
    solo la vicinanza al cuore, perché FinPasso impedisce un altro dialogo.
    """
    attivi = (*ordine, CUORE)
    # Le vene aperte vengono nascoste, ma conserviamo le collisioni anche dopo l'uso.
    ostacoli = COSTOLE + attivi + extra
    punto = inizio
    soste = []
    while attivi:
        obiettivo = attivi[0]
        x, y = obiettivo[0]
        scala = 1 - 280 / hypot(x, y)
        arrivo = (x * scala, y * scala)
        if not selezionabile(arrivo, obiettivo, attivi):
            return None
        # Prima il segmento diretto, poi la deviazione per il centro della sala.
        for via in ((punto, arrivo), (punto, CENTRO, arrivo)):
            spazio = min(margine(a, b, ostacoli) for a, b in zip(via, via[1:]))
            if spazio > 0:
                soste.append((arrivo, spazio))
                break
        else:
            return None
        punto = arrivo
        attivi = attivi[1:]
    return soste


def ordini():
    for numero in (3, 2, 0):
        yield from permutations(VENE[:numero])


class IngressoVarn(unittest.TestCase):
    def verifica_ordini(self, ingresso):
        conteggi = {3: 0, 2: 0, 0: 0}
        for ordine in ordini():
            with self.subTest(ingresso=ingresso, vene=[VENE.index(v)+1 for v in ordine]):
                soste = itinerario(ingresso, ordine)
                self.assertIsNotNone(soste)
                self.assertEqual(len(soste), len(ordine) + 1)
                for (p, spazio), (centro, raggio) in zip(soste, (*ordine, CUORE)):
                    self.assertGreater(spazio, 0)
                    self.assertGreater(dist(p, centro), raggio + GIOCATORE)
                    self.assertAlmostEqual(dist(p, centro), 280)
                    self.assertLess(dist(p, centro), FOCUS)
                conteggi[len(ordine)] += 1
        self.assertEqual(conteggi, {3: 6, 2: 2, 0: 1})

    def test_ingresso_proposto(self):
        self.verifica_ordini(INGRESSO)

    def test_ingresso_precedente_percorribile(self):
        self.verifica_ordini(PRECEDENTE)

    def test_terza_vena_all_ingresso(self):
        ostacoli = COSTOLE + VENE + (CUORE,)
        self.assertTrue(selezionabile(PRECEDENTE, VENE[2], (*VENE, CUORE)))
        self.assertTrue(all(dist(INGRESSO, c) > FOCUS for c, _ in (*VENE, CUORE)))
        self.assertGreater(margine(PRECEDENTE, PRECEDENTE, ostacoli), 0)
        self.assertLess(margine(PRECEDENTE, PRECEDENTE, ostacoli), 20)
        self.assertGreater(margine(INGRESSO, INGRESSO, ostacoli), 500)

    def test_camera_in_pianta(self):
        # Controllo +Y, inclinazione nulla e camera interna a regime, senza ritardo
        # o scosse. La proiezione non dimostra l'occlusione del fotogramma in 3D.
        for n in (3, 2, 0):
            ostacoli = COSTOLE + VENE[:n] + (CUORE,)
            vecchia = (-115, PRECEDENTE[1] - 470)
            # Isoliamo l'effetto delle vene. L'inviluppo delle costole da solo
            # intercetta già il braccio precedente, anche a scelta fatta.
            self.assertLess(margine(PRECEDENTE, vecchia, COSTOLE, SONDA), 0)
            self.assertEqual(margine(PRECEDENTE, vecchia, VENE[:n] + (CUORE,), SONDA) < 0,
                             n == 3)
            nuova = (-115, INGRESSO[1] - 470)
            self.assertGreater(margine(INGRESSO, nuova, ostacoli, SONDA), 0)
            # La lunghezza 3D limita dall'alto ogni proiezione del braccio a regime.
            self.assertGreater(margine(INGRESSO, INGRESSO, ostacoli, SONDA),
                               hypot(470, 115, 210))

    def test_sbarramento_continuo(self):
        # Cilindri sovrapposti da bordo a bordo a y=300. Ogni posizione entro
        # 340 dal cuore ha y >= 560. Nessun aggiramento restando sul pavimento.
        muro = tuple(((x, 300), 55) for x in range(-2000, 2001, 100))
        for ordine in ordini():
            self.assertIsNone(itinerario(INGRESSO, ordine, muro))

    def test_ostacolo_aggirabile(self):
        blocco = (((450, -100), 80),)
        soste = itinerario(INGRESSO, VENE, blocco)
        self.assertIsNotNone(soste)
        self.assertLess(margine(INGRESSO, soste[0][0], blocco), 0)
        self.assertGreater(soste[0][1], 0)

    def test_limite_del_focus_e_del_passaggio(self):
        self.assertTrue(selezionabile((0, 560), CUORE, (CUORE,)))
        self.assertFalse(selezionabile((0, 559), CUORE, (CUORE,)))
        self.assertLess(margine((-500, 663), (500, 663), (CUORE,)), 0)
        self.assertGreater(margine((-500, 661), (500, 661), (CUORE,)), 0)


if __name__ == "__main__":
    unittest.main()
