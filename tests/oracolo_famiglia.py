"""Requisiti familiari di TRAMA §§8 e 12. Solo dati sintetici in memoria.

python -B tests/oracolo_famiglia.py -v
Il modello usa traguardi narrativi, non legge slot e non esegue il C++.
"""
import json
import unittest
from dataclasses import asdict, dataclass, replace
from itertools import product


GENITORI = ("papa", "mamma")
ALTRO = {"papa": "mamma", "mamma": "papa"}
MORTE = {"papa": "fam_morto_papa", "mamma": "fam_morta_mamma"}
SPARITO = {"papa": "fam_sparito_papa", "mamma": "fam_sparita_mamma"}


def identita(flags):
    """Un solo titolare esplicito. Non estrarre di nuovo alla ripresa."""
    trovati = [g for g in GENITORI if "fam_dubbio_" + g in flags]
    if len(trovati) != 1:
        raise ValueError("Identità assente o doppia")
    return trovati[0]


def candidato_storico(flags):
    """Sola ipotesi per il vecchio fatto negativo, mai una migrazione."""
    dati = set(flags)
    if "fam_morto_mamma" in dati:
        dati.add(MORTE["mamma"])
    if dati.intersection({"fam_servi", "isaia_sacrificio", "eva_salva", "finale_fatto",
                          "fam_dubbio_papa", "fam_dubbio_mamma"}):
        return None
    tracce = dati.intersection({"fam_fatto", *MORTE.values(), *SPARITO.values()})
    for g in GENITORI:
        if tracce == {"fam_fatto", MORTE[ALTRO[g]], SPARITO[g]}:
            return g
    return None


def verifica_epilogo(stato, finale, *, in_folla, a_casa, mira):
    """Confronta soli fatti familiari osservati, senza ricostruire il combattimento.

    in_folla contiene i soli familiari riconosciuti. a_casa è il genitore
    superstite disponibile nell'epilogo, anche se la scena si svolge al Tempio.
    """
    if stato.piano != 101 or stato.fase != "casa":
        raise ValueError("Occorre lo stato all'ingresso del 101")
    if stato.variante == "positivo":
        if finale not in ("prossima_volta", "ninna"):
            raise ValueError("Epilogo incompatibile")
        resta = ALTRO[stato.dubbio]
        if finale == "prossima_volta" and resta == "papa":
            resta = ""
        atteso = ((), resta, "morta_101")
    else:
        if finale not in ("cenere", "offerta", "bevi", "ninna"):
            raise ValueError("Epilogo incompatibile")
        if stato.sorte_dubbio != "rapito" or stato.mira != "morta_55":
            raise ValueError("Storia incompleta")
        parenti = () if finale == "ninna" else (ALTRO[stato.dubbio],)
        atteso = (parenti, "", "morta_55")
    osservato = (tuple(in_folla), a_casa, mira)
    if osservato != atteso:
        raise ValueError(f"Famiglia attesa {atteso}, osservata {osservato}")


@dataclass(frozen=True)
class Famiglia:
    dubbio: str
    karma: int
    piano: int = 0
    prossima: int = 5
    visite: int = 0
    domande: int = 0
    hafgufa: bool = False
    fase: str = "ascolto"
    notte: int = 0
    variante: str = ""
    primo_morto: str = ""
    sorte_dubbio: str = "casa"
    mira: str = "viva"
    sale_nero: bool = False
    folla: str = ""
    superstite: str = ""
    finale: str = ""

    def __post_init__(self):
        if self.dubbio not in GENITORI:
            raise ValueError("Genitore sconosciuto")

    def indizio_fogne(self):
        if self.variante == "A":
            return "indumento e terza campana"
        if self.sorte_dubbio == "fogne":
            return self.dubbio
        return ""

    def passo(self, evento, piano=None):
        """Applica un evento. Una transizione impossibile non modifica lo stato."""
        def cambia(**campi):
            return replace(self, **campi)

        if self.finale:
            raise ValueError("Epilogo già concluso")
        if evento == "avanza":
            # Campioniamo tutte le visite dovute fino alla chiusura del ciclo 50–60.
            if piano is None or not self.piano < piano <= 101:
                raise ValueError("Avanzamento non valido")
            if self.prossima <= 60 and piano > self.prossima:
                raise ValueError("Visita saltata")
            if self.fase in ("scelta", "catino", "fascia", "mossa"):
                raise ValueError("Scena interrotta")
            if piano > 50 and not self.hafgufa:
                raise ValueError("Manca Hafgufa")
            if piano > 60 and not self.notte:
                raise ValueError("Indagine mancante")
            if self.karma < 0 and piano == 55:
                return cambia(piano=piano, mira="morta_55", sale_nero=self.variante == "A")
            if self.variante == "positivo" and piano >= self.notte + 3:
                return cambia(piano=piano, mira="scomparsa")
            return cambia(piano=piano)
        if evento == "hafgufa" and self.piano == 50 and not self.hafgufa:
            return cambia(hafgufa=True)
        if evento == "visita" and self.fase in ("ascolto", "casa"):
            dovuta = self.piano == self.prossima
            scelta = self.hafgufa and not self.notte
            if not dovuta and not scelta:
                raise ValueError("Nessuna visita narrativa")
            fase = self.fase
            if scelta:
                fase = "catino" if self.piano == 60 else "scelta"
            n = self.visite + 1
            return cambia(visite=n, domande=self.domande + int(not self.notte and n % 3 == 0),
                          prossima=self.prossima + (5 if dovuta else 0), fase=fase)
        if self.fase == "scelta":
            if evento == "rimanda":
                return cambia(fase="ascolto")
            if evento == "indaga":
                return cambia(fase="catino")
        if evento == "riflesso" and self.fase == "catino":
            return cambia(fase="fascia")
        if evento == "ombelico" and self.fase == "fascia":
            return cambia(fase="mossa")
        if evento == "abel" and self.fase == "mossa":
            if self.karma >= 0:
                return cambia(fase="casa", notte=self.piano, variante="positivo",
                              primo_morto=self.dubbio, sorte_dubbio="morto",
                              superstite=ALTRO[self.dubbio])
            tardi = self.mira == "morta_55"
            return cambia(fase="casa", notte=self.piano, variante="B" if tardi else "A",
                          primo_morto=ALTRO[self.dubbio],
                          sorte_dubbio="fogne" if tardi else "rapito")
        if evento == "setta" and self.sorte_dubbio == "fogne" and 60 < self.piano < 101:
            # Il chiamante fornisce la scena verso l'85, senza fissare una soglia nuova.
            return cambia(sorte_dubbio="rapito")
        if evento == "zero" and self.fase == "casa" and self.piano < 101:
            if self.mira in ("scomparsa", "morta_55"):
                return cambia(finale="zero", fase="fine")
        if self.piano == 101 and self.fase == "casa":
            if evento == "ferita" and self.sorte_dubbio == "rapito":
                return cambia(sorte_dubbio="ferito_101", fase="varn")
            if evento == "villaggio" and self.variante == "positivo":
                return cambia(fase="ritorno", superstite="mamma" if self.superstite == "mamma" else "")
            if evento == "ninna" and self.variante == "positivo":
                return cambia(fase="fine", mira="morta_101", finale="ninna")
        if self.fase == "varn" and evento == "folla":
            return cambia(folla=self.primo_morto, fase="dopo_varn")
        if self.fase == "dopo_varn" and evento == "ritorno":
            return cambia(sorte_dubbio="morto", fase="fine", finale="cenere")
        if self.fase == "ritorno" and evento == "ritorno":
            return cambia(mira="morta_101", fase="fine", finale="prossima_volta")
        raise ValueError(f"{evento} impossibile in {self.fase} al {self.piano}")


def ripresa(stato):
    """Round trip JSON del modello, senza emulare il salvataggio Unreal."""
    return Famiglia(**json.loads(json.dumps(asdict(stato))))


def percorri(stato, *eventi, riprendi=False):
    for evento in eventi:
        if riprendi:
            stato = ripresa(stato)
        stato = stato.passo("avanza", evento) if isinstance(evento, int) else stato.passo(evento)
    return stato


FINO_50 = tuple(e for p in range(5, 50, 5) for e in (p, "visita")) + (50,)
PROVE = ("riflesso", "ombelico", "abel")


def percorso(quando):
    eventi = FINO_50 + ("hafgufa", "visita")
    if quando not in (50, 54, 55, 60):
        raise ValueError("Caso fuori matrice")
    if quando > 50:
        eventi += ("rimanda", quando if quando <= 55 else 55, "visita")
    if quando == 60:
        eventi += ("rimanda", 60, "visita")
    return eventi + (() if quando == 60 else ("indaga",)) + PROVE


def fino_101(quando, negativo):
    eventi = percorso(quando)
    if quando < 55:
        eventi += (55, "visita")
    if quando < 60:
        eventi += (60, "visita")
    if negativo and quando >= 55:
        eventi += (85, "setta")
    return eventi + (101,)


class CanoneFamiglia(unittest.TestCase):
    def test_visite_e_blocco(self):
        for g, k in product(GENITORI, (-1, 0, 1)):
            with self.subTest(g=g, k=k):
                s = Famiglia(g, k)
                for n in range(1, 10):
                    s = percorri(ripresa(s), n * 5, "visita")
                    self.assertEqual((s.dubbio, s.visite, s.domande), (g, n, n // 3))
                    self.assertRaises(ValueError, s.passo, "indaga")
                    self.assertRaises(ValueError, s.passo, "visita")
                    self.assertRaises(ValueError, s.passo, "hafgufa")
                s = percorri(s, 50, "visita")
                self.assertRaises(ValueError, s.passo, "indaga")
                self.assertEqual(percorri(s, "hafgufa", "visita").fase, "scelta")

    def test_rinvio_55_e_obbligo_60(self):
        s = percorri(Famiglia("papa", -1), *percorso(60)[:-3], riprendi=True)
        self.assertEqual((s.domande, s.fase, s.mira, s.notte), (4, "catino", "morta_55", 0))
        self.assertRaises(ValueError, s.passo, "rimanda")
        self.assertRaises(ValueError, s.passo, "avanza", 61)
        self.assertEqual(percorri(s, *PROVE).notte, 60)
        s = percorri(Famiglia("mamma", -1), *FINO_50, "hafgufa", "visita", "rimanda")
        self.assertRaises(ValueError, s.passo, "avanza", 60)
        self.assertRaises(ValueError, s.passo, "zero")
        self.assertRaises(ValueError, percorri(s, 55).passo, "zero")

    def test_stessa_notte(self):
        s = percorri(Famiglia("mamma", 0), *percorso(50)[:-3])
        for passo in PROVE:
            for errato in set(PROVE) - {passo}:
                self.assertRaises(ValueError, ripresa(s).passo, errato)
            self.assertRaises(ValueError, s.passo, "avanza", 51)
            self.assertFalse(s.primo_morto)
            s = ripresa(s).passo(passo)
        self.assertEqual((s.primo_morto, s.notte), ("mamma", 50))
        self.assertRaises(ValueError, ripresa(s).passo, "abel")

    def test_positivo_e_zero(self):
        for g, k, p in product(GENITORI, (0, 1), (50, 55, 60)):
            with self.subTest(g=g, k=k, p=p):
                s = percorri(Famiglia(g, k), *percorso(p), p + 2, riprendi=True)
                self.assertEqual((s.primo_morto, s.superstite, s.mira), (g, ALTRO[g], "viva"))
                self.assertRaises(ValueError, s.passo, "zero")
                s = percorri(s, p + 3, "zero", riprendi=True)
                self.assertEqual((s.superstite, s.mira), (ALTRO[g], "scomparsa"))
                self.assertRaises(ValueError, ripresa(s).passo, "zero")

    def test_negativo_a(self):
        for g, p in product(GENITORI, (50, 54)):
            with self.subTest(g=g, p=p):
                s = percorri(Famiglia(g, -1), *percorso(p))
                self.assertEqual((s.variante, s.primo_morto, s.sorte_dubbio), ("A", ALTRO[g], "rapito"))
                self.assertEqual(ripresa(s).indizio_fogne(), "indumento e terza campana")
                self.assertEqual((s.mira, s.sale_nero), ("viva", False))
                self.assertRaises(ValueError, s.passo, "zero")
                s = percorri(s, 55, "visita", riprendi=True)
                self.assertEqual((s.mira, s.sale_nero), ("morta_55", True))
                self.assertFalse(s.passo("zero").superstite)
                self.assertRaises(ValueError, percorri(s, 60, "visita", 85).passo, "setta")

    def test_negativo_b(self):
        for g, p in product(GENITORI, (55, 60)):
            with self.subTest(g=g, p=p):
                s = percorri(Famiglia(g, -1), *percorso(p), riprendi=True)
                self.assertEqual((s.variante, s.primo_morto, s.sorte_dubbio), ("B", ALTRO[g], "fogne"))
                self.assertEqual(ripresa(s).indizio_fogne(), g)
                self.assertEqual((s.mira, s.sale_nero), ("morta_55", False))
                self.assertFalse(s.passo("zero").superstite)
                if p == 55:
                    s = percorri(s, 60, "visita")
                self.assertRaises(ValueError, percorri(s, 101).passo, "ferita")
                s = percorri(s, 85, "setta", riprendi=True)
                self.assertEqual(s.sorte_dubbio, "rapito")
                self.assertFalse(ripresa(s).indizio_fogne())
                self.assertRaises(ValueError, ripresa(s).passo, "setta")

    def test_cenere_101(self):
        for g, p in product(GENITORI, (50, 54, 55, 60)):
            with self.subTest(g=g, p=p):
                s = percorri(Famiglia(g, -1), *fino_101(p, True), riprendi=True)
                for vietato in ("folla", "ritorno", "zero", "villaggio"):
                    self.assertRaises(ValueError, s.passo, vietato)
                ferito = ripresa(s.passo("ferita"))
                self.assertEqual(ferito.sorte_dubbio, "ferito_101")
                self.assertRaises(ValueError, ferito.passo, "ferita")
                folla = ripresa(ferito.passo("folla"))
                self.assertEqual((folla.folla, folla.sorte_dubbio), (ALTRO[g], "ferito_101"))
                self.assertRaises(ValueError, folla.passo, "folla")
                fine = folla.passo("ritorno")
                self.assertEqual((fine.sorte_dubbio, fine.superstite, fine.mira), ("morto", "", "morta_55"))
                self.assertRaises(ValueError, ripresa(fine).passo, "ritorno")

    def test_villaggio_e_ninna(self):
        for g, k in product(GENITORI, (0, 1)):
            with self.subTest(g=g, k=k):
                s = percorri(Famiglia(g, k), *fino_101(50, False))
                self.assertRaises(ValueError, s.passo, "ferita")
                self.assertEqual(s.superstite, ALTRO[g])
                ninna = ripresa(s).passo("ninna")
                self.assertEqual((ninna.superstite, ninna.mira), (ALTRO[g], "morta_101"))
                self.assertRaises(ValueError, ninna.passo, "villaggio")
                fine = percorri(s, "villaggio", "ritorno", riprendi=True)
                self.assertEqual(fine.superstite, "mamma" if g == "papa" else "")
                self.assertEqual(fine.mira, "morta_101")

    def test_riprese_equivalenti(self):
        for g, k, p in product(GENITORI, (-1, 0, 1), (50, 54, 55, 60)):
            with self.subTest(g=g, k=k, p=p):
                inizio = Famiglia(g, k)
                coda = ("ferita", "folla", "ritorno") if k < 0 else ("villaggio", "ritorno")
                eventi = fino_101(p, k < 0) + coda
                self.assertEqual(percorri(inizio, *eventi), percorri(inizio, *eventi, riprendi=True))

    def test_rifiuta_vecchi_epiloghi(self):
        s = percorri(Famiglia("mamma", 0), *fino_101(50, False))
        verifica_epilogo(s, "prossima_volta", in_folla=(), a_casa="", mira="morta_101")
        self.assertRaises(ValueError, verifica_epilogo, s, "prossima_volta",
                          in_folla=(), a_casa="mamma", mira="morta_101")
        for g, p in product(GENITORI, (50, 60)):
            s = percorri(Famiglia(g, -1), *fino_101(p, True))
            for folla in (GENITORI, (g,), ("mira",), (ALTRO[g], ALTRO[g]), ()):
                self.assertRaises(ValueError, verifica_epilogo, s, "cenere",
                                  in_folla=folla, a_casa="", mira="morta_55")

    def test_altri_epiloghi_negativi(self):
        # Si assume già soddisfatta l'idoneità al finale, compreso l'asse Gola.
        for g, p, f in product(GENITORI, (50, 60), ("ninna", "offerta", "bevi", "cenere")):
            with self.subTest(g=g, p=p, finale=f):
                s = percorri(Famiglia(g, -60), *fino_101(p, True))
                folla = () if f == "ninna" else (ALTRO[g],)
                verifica_epilogo(s, f, in_folla=folla, a_casa="", mira="morta_55")
                self.assertRaises(ValueError, verifica_epilogo, s, f,
                                  in_folla=folla, a_casa="", mira="morta_101")
                self.assertRaises(ValueError, verifica_epilogo, s, f,
                                  in_folla=folla, a_casa=g, mira="morta_55")

    def test_identita_e_legacy(self):
        self.assertRaises(ValueError, identita, set())
        self.assertRaises(ValueError, identita, {"fam_dubbio_mamma", "fam_dubbio_papa"})
        for g in GENITORI:
            self.assertEqual(identita({"fam_dubbio_" + g}), g)
            flags = {"fam_fatto", MORTE[ALTRO[g]], SPARITO[g]}
            self.assertEqual(candidato_storico(flags), g)
            self.assertRaises(ValueError, identita, flags)
            for extra in (MORTE[g], SPARITO[ALTRO[g]], "fam_servi", "isaia_sacrificio", "eva_salva"):
                self.assertIsNone(candidato_storico(flags | {extra}))
            for manca in flags:
                self.assertIsNone(candidato_storico(flags - {manca}))
        self.assertEqual(candidato_storico({"fam_fatto", "fam_morto_mamma", "fam_sparito_papa"}), "papa")
        self.assertIsNone(candidato_storico({"fam_fatto", "fam_morto_papa", "fam_sparito_papa"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
