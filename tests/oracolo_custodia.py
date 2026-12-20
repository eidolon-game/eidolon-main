"""Oracolo indipendente di TRAMA T3. Solo stati sintetici, nessuno slot UE.

python -B tests/oracolo_custodia.py -v
git show d662e9d:Content_Raw/Dati/storie.txt | python -B tests/oracolo_custodia.py --storie
"""
import json
import sys
import unittest
from dataclasses import asdict, dataclass, replace
from itertools import product


ACCESSO = "cust_accesso"
REGISTRO = "cust_registro"
MORTO = "cust_dorn_morto"
PATTO = "cust_dorn_patto"
SPENTA = "cust_spenta"
FURTO = "cust_furto"
VENDITA = "cust_vendita"
CUSTODIA = {ACCESSO, REGISTRO, MORTO, PATTO, SPENTA, FURTO, VENDITA}
INTERNI = {"sacrestia", "sala"}
TAPPE = ("fila", "braciere", "macine", "candele", "registro")
NOMI = ("nonna", "Bianca")


@dataclass(frozen=True)
class Importi:
    # Valori sentinella sostituibili, non prezzi di gioco.
    settimana: int = 13
    vendita: int = 97
    karma: int = 1


@dataclass(frozen=True)
class Stato:
    superato_60: bool = True
    luogo: str = "tempio"
    giorno: int = 12
    karma: int = 0
    monete: int = 31
    flags: frozenset = frozenset()
    aldo: str = "presente"
    ultimo_pagamento: int | None = None
    visite: int = 0
    grigi: int = 3
    materiali_estranei: tuple = (("Lettera per Dorn", 1), ("sale", 6))

    def __post_init__(self):
        f = self.flags
        if f & CUSTODIA and (ACCESSO not in f or not self.superato_60):
            raise ValueError("Accesso mancante o prematuro")
        if self.luogo in INTERNI and ACCESSO not in f:
            raise ValueError("Interno senza accesso")
        if f & {MORTO, PATTO} and (REGISTRO not in f or {MORTO, PATTO} <= f):
            raise ValueError("Esito Dorn incoerente")
        if VENDITA in f and FURTO not in f:
            raise ValueError("Vendita senza furto")
        if (PATTO in f) != (self.ultimo_pagamento is not None):
            raise ValueError("Calendario del patto ambiguo")
        if self.ultimo_pagamento is not None and not 0 <= self.ultimo_pagamento <= self.giorno:
            raise ValueError("Data del patto errata")
        if self.aldo in ("attende_rogo", "morto") and ACCESSO not in f:
            raise ValueError("Manca l'aiuto di Aldo")

    @property
    def sacchi(self):
        return int(FURTO in self.flags and VENDITA not in self.flags)

    @property
    def guardie(self):
        if MORTO in self.flags:
            return "nessuna ricerca permanente"
        return "tolleranza" if PATTO in self.flags else "ordinarie"

    def azione(self, evento, *, valori=Importi(), giorno=None):
        f = self.flags
        dove = self.luogo

        def segna(flag, **campi):
            if flag in f:
                raise ValueError("Effetto già applicato")
            return replace(self, flags=f | {flag}, **campi)

        if evento == "visita" and dove == "soglia":
            # Il chiamante emette una sola notifica per nuova visita alla città.
            return replace(self, visite=self.visite + 1, grigi=max(0, self.grigi - 1))
        if evento == "esci" and dove in INTERNI | {"tempio", "bisca", "dorn"}:
            return replace(self, luogo="soglia")
        if dove == "soglia" and evento in ("tempio", "bisca", "dorn"):
            if evento == "dorn" and MORTO in f:
                raise ValueError("Dorn è morto")
            return replace(self, luogo=evento)
        if dove == "tempio" and self.superato_60:
            if evento == "rinvia" and ACCESSO not in f:
                return self
            if evento == "segui_aldo" and self.aldo == "presente":
                return segna(ACCESSO, luogo="sacrestia",
                             aldo="attende_rogo" if self.karma < 0 else "presente")
            if evento == "rientra" and ACCESSO in f:
                return replace(self, luogo="sacrestia")
        if dove == "sacrestia" and evento == "scendi":
            return replace(self, luogo="sala")
        if dove == "sala":
            if evento in TAPPE[:-1]:
                return self  # esame ripetibile, senza premi
            if evento == "registro":
                return replace(self, flags=f | {REGISTRO})
            if evento == "spegni":
                return segna(SPENTA, karma=self.karma + valori.karma)
            if evento == "ruba":
                return segna(FURTO)
        if evento == "rogo" and dove == "soglia" and self.aldo == "attende_rogo":
            return replace(self, aldo="morto")
        if dove == "dorn" and REGISTRO in f and not f & {MORTO, PATTO}:
            if evento == "mostra":
                return segna(MORTO, luogo="soglia")
            if evento == "ricatta":
                return segna(PATTO, ultimo_pagamento=self.giorno)
        if dove == "bisca" and evento == "vendi" and self.sacchi:
            return segna(VENDITA, monete=self.monete + valori.vendita)
        if evento == "tempo" and giorno is not None and giorno >= self.giorno:
            if PATTO not in f:
                return replace(self, giorno=giorno)
            settimane = (giorno - self.ultimo_pagamento) // 7
            return replace(self, giorno=giorno, monete=self.monete + settimane * valori.settimana,
                           ultimo_pagamento=self.ultimo_pagamento + 7 * settimane)
        raise ValueError(f"{evento} non disponibile in {dove}")


def ripresa(s, *, ritorno=False):
    """Copia JSON. Se l'interno non si ricrea, simula il ripiego su Soglia."""
    dati = json.loads(json.dumps(asdict(s), default=sorted))
    dati["flags"] = frozenset(dati["flags"])
    dati["materiali_estranei"] = tuple(map(tuple, dati["materiali_estranei"]))
    if ritorno and dati["luogo"] in INTERNI:
        dati["luogo"] = "soglia"
    return Stato(**dati)


def percorso(s, *eventi, ricarica=False):
    for e in eventi:
        if ricarica:
            s = ripresa(s)
        s = s.azione("tempo", giorno=e) if isinstance(e, int) else s.azione(e)
    return s


def verifica_scoperta(visibili, nomi, *, uscita, combattimento):
    """Confronta etichette delle osservazioni, indipendenti dall'ordine e dal testo UI."""
    if not set(TAPPE) <= set(visibili) or not set(NOMI) <= set(nomi):
        raise ValueError("Scoperta incompleta")
    if not uscita or combattimento:
        raise ValueError("Ritorno impedito o combattimento imprevisto")


def verifica_ritorno(*, a_soglia, calpestabile, comandi, residui, rientro):
    """Esiti osservabili dopo l'uscita o il ripiego su Soglia."""
    if not (a_soglia and calpestabile and comandi and rientro) or residui:
        raise ValueError("Uscita non sicura o interazioni residue")


def verifica_guardie(stato, *, inseguimento, ricavo_periodico):
    """Confronto dopo un nuovo crimine testimoniato, non solo al dialogo."""
    if MORTO in stato.flags and (inseguimento or ricavo_periodico):
        raise ValueError("La morte di Dorn deve fermare la ricerca senza pagamenti")
    if PATTO in stato.flags and (inseguimento or not ricavo_periodico):
        raise ValueError("Verificare tolleranza e quota del patto")


def storie_condivise(righe):
    """Indice dei dialoghi nella copia di storie.txt fornita su stdin."""
    indice = {n: [] for n in ("padre_aldo", "dorn", "oste")}
    storia = None
    for numero, riga in enumerate(righe, 1):
        parole = riga.split()
        if len(parole) < 2:
            continue
        if parole[0] == "@storia":
            storia = parole[1]
        if parole[0] == "dialogo" and parole[1] in indice and storia:
            indice[parole[1]].append((storia, numero))
    return indice


ENTRA = ("segui_aldo", "scendi")
LEGGI = ENTRA + TAPPE
DA_DORN = LEGGI + ("esci", "dorn")


class Custodia(unittest.TestCase):
    def vieta(self, s, *eventi):
        prima = ripresa(s)
        for e in eventi:
            with self.subTest(evento=e, luogo=s.luogo):
                self.assertRaises(ValueError, s.azione, e)
                self.assertEqual(s, prima)

    def test_accesso_e_indizi_precedenti(self):
        for indizio in ("quaderno_aldo", "aldo_dubbio", "dorn_bianca", "posta_dorn",
                        "disertore_torna", "mira_morta", "dorn", "tempio"):
            s = Stato(superato_60=False, flags=frozenset({indizio}))
            self.vieta(s, "segui_aldo", "rientra", "registro", "scendi")
            self.vieta(percorso(s, "esci", "dorn"), "mostra", "ricatta")
            self.assertFalse(s.flags & CUSTODIA)
        self.vieta(Stato(aldo="assente"), "segui_aldo")
        self.assertEqual(percorso(Stato(), "rinvia", "segui_aldo").flags, {ACCESSO})

    def test_aldo_prossimo_rogo(self):
        for k in (-1, 0, 1):
            s = Stato(karma=k)
            self.vieta(percorso(s, "rinvia", "esci"), "rogo")
            s = percorso(s, *ENTRA, "esci", ricarica=True)
            if k < 0:
                self.assertEqual(s.aldo, "attende_rogo")
                s = ripresa(s).azione("rogo")
                self.assertEqual(s.aldo, "morto")
            else:
                self.assertEqual(s.aldo, "presente")
            self.vieta(s, "rogo")
            self.vieta(s.azione("tempio"), "segui_aldo")
            s = percorso(s, "tempio", "rientra", "scendi", "registro", ricarica=True)
            self.assertIn(REGISTRO, s.flags)

    def test_scoperta_e_interazioni(self):
        s = percorso(Stato(), *LEGGI, ricarica=True)
        self.assertEqual(s.flags, {ACCESSO, REGISTRO})
        self.assertEqual(percorso(s, *TAPPE), s)
        self.vieta(s, "vendi", "ricatta", "mostra", "scendi", "combatti")
        verifica_scoperta(TAPPE, NOMI, uscita=True, combattimento=False)
        for manca in TAPPE + NOMI:
            self.assertRaises(ValueError, verifica_scoperta, set(TAPPE) - {manca},
                              set(NOMI) - {manca}, uscita=True, combattimento=False)
        for esci, lotta in ((False, False), (True, True)):
            self.assertRaises(ValueError, verifica_scoperta, TAPPE, NOMI,
                              uscita=esci, combattimento=lotta)

    def test_uscita_e_ripiego(self):
        for n in range(1, len(LEGGI) + 1):
            s = percorso(Stato(), *LEGGI[:n])
            fuori = ripresa(s, ritorno=True)
            self.assertEqual(fuori, ripresa(s).azione("esci"))
            self.assertEqual(fuori.luogo, "soglia")
            self.vieta(fuori, "registro", "ruba", "spegni", "esci")
            di_nuovo = percorso(fuori, "tempio", "rientra", "scendi", "registro", "esci")
            self.assertEqual(di_nuovo.flags, {ACCESSO, REGISTRO})
        esito = dict(a_soglia=True, calpestabile=True, comandi=True, residui=False, rientro=True)
        verifica_ritorno(**esito)
        for campo, valore in esito.items():
            self.assertRaises(ValueError, verifica_ritorno, **(esito | {campo: not valore}))

    def test_azioni_fuori_contesto(self):
        s = percorso(Stato(), *LEGGI, "ruba", "esci")
        for luogo in ("altare_concilio", "bancone_locanda", "prigione", "avventore_dorn"):
            self.vieta(replace(s, luogo=luogo), "vendi", "mostra", "ricatta", "rientra")
        self.assertEqual(s.monete, Stato().monete)
        self.assertEqual(s.sacchi, 1)

    def test_guardie_dopo_nuovo_crimine(self):
        for evento in ("mostra", "ricatta"):
            s = percorso(Stato(), *DA_DORN, evento, 19, ricarica=True)
            quota = evento == "ricatta"
            verifica_guardie(s, inseguimento=False, ricavo_periodico=quota)
            self.assertRaises(ValueError, verifica_guardie, s, inseguimento=True, ricavo_periodico=quota)
            self.assertRaises(ValueError, verifica_guardie, s, inseguimento=False, ricavo_periodico=not quota)

    def test_grigi(self):
        s = Stato(luogo="soglia", superato_60=False)
        for rimasti in (2, 1, 0, 0):
            s = ripresa(s.azione("visita"))
            self.assertEqual(s.grigi, rimasti)
            self.assertEqual(percorso(s, "tempio", "esci"), s)
            self.assertFalse(s.flags)

    def test_dorn_senza_registro(self):
        s = percorso(Stato(), *ENTRA, "esci", "dorn")
        self.vieta(s, "mostra", "ricatta", "registro")
        self.assertEqual(s.guardie, "ordinarie")

    def test_morte_definitiva(self):
        s = percorso(Stato(), *DA_DORN, "mostra", ricarica=True)
        self.assertEqual(s.flags, {ACCESSO, REGISTRO, MORTO})
        dopo = percorso(ripresa(s), 19, 40, "visita")
        self.assertEqual(dopo.guardie, "nessuna ricerca permanente")
        self.assertEqual(dopo.monete, Stato().monete)
        self.vieta(dopo, "mostra", "ricatta", "dorn")

    def test_ricatto_e_settimane(self):
        s = percorso(Stato(karma=-1), *DA_DORN, "ricatta")
        self.assertEqual(s.flags, {ACCESSO, REGISTRO, PATTO})
        self.assertEqual(s.guardie, "tolleranza")
        self.vieta(ripresa(s), "ricatta", "mostra")
        for giorno, quote in ((12, 0), (18, 0), (19, 1), (19, 1), (25, 1), (27, 2), (40, 4)):
            s = ripresa(s).azione("tempo", giorno=giorno, valori=Importi(settimana=17))
            self.assertEqual(s.monete, 31 + 17 * quote)
            self.assertEqual(s.ultimo_pagamento, 12 + 7 * quote)
        self.assertRaises(ValueError, s.azione, "tempo", giorno=39)
        self.vieta(percorso(s, "esci", "dorn"), "mostra", "ricatta")

    def test_spegnimento(self):
        s = percorso(Stato(), *ENTRA)
        dopo = s.azione("spegni")
        self.assertEqual(dopo.flags, {ACCESSO, SPENTA})
        self.assertGreater(dopo.karma, s.karma)
        self.assertEqual((dopo.monete, dopo.sacchi, dopo.materiali_estranei),
                         (s.monete, 0, s.materiali_estranei))
        self.vieta(ripresa(dopo), "spegni")

    def test_furto_e_vendita(self):
        s = percorso(Stato(karma=-1), *ENTRA)
        self.vieta(percorso(s, "esci", "bisca"), "vendi")
        preso = s.azione("ruba")
        self.assertEqual((preso.sacchi, preso.monete), (1, s.monete))
        self.vieta(ripresa(preso), "ruba", "vendi")
        fuori = percorso(preso, "esci", ricarica=True)
        self.vieta(fuori, "vendi")
        venduto = ripresa(fuori).azione("bisca").azione("vendi", valori=Importi(vendita=83))
        self.assertEqual((venduto.sacchi, venduto.monete), (0, s.monete + 83))
        self.assertEqual(venduto.flags, {ACCESSO, FURTO, VENDITA})
        self.vieta(ripresa(venduto), "vendi")
        self.vieta(percorso(venduto, "esci", "tempio", "rientra", "scendi"), "ruba")

    def test_riprese_e_storie_estranee(self):
        vecchi = frozenset({"quaderno_aldo", "aldo_dubbio", "dorn_bianca", "posta_dorn",
                             "stoesito:posta=posta_consegnata", "arena_venduto",
                             "lena_sorella", "fam_dubbio_mamma", "tam_muri", "visita_casa_dovuta"})
        for k, azione, dorn in product((-1, 0, 1), ((), ("spegni",), ("ruba",)), ("mostra", "ricatta")):
            with self.subTest(karma=k, azione=azione, dorn=dorn):
                s = Stato(karma=k, flags=vecchi)
                eventi = LEGGI + azione + ("esci", "dorn", dorn)
                if dorn == "ricatta":
                    eventi += ("esci",)
                if azione == ("ruba",):
                    eventi += ("bisca", "vendi", "esci")
                eventi += (18, 19, 26, 26)
                fine = percorso(s, *eventi, ricarica=True)
                self.assertEqual(fine, percorso(s, *eventi))
                self.assertEqual(fine.flags - CUSTODIA, vecchi)
                self.assertEqual(fine.materiali_estranei, s.materiali_estranei)
                atteso = s.monete + 2 * 13 * (dorn == "ricatta") + 97 * (azione == ("ruba",))
                self.assertEqual(fine.monete, atteso)

    def test_riprese_incoerenti(self):
        for f, data in (({REGISTRO}, None), ({ACCESSO, VENDITA}, None), ({ACCESSO, MORTO}, None),
                        ({ACCESSO, PATTO}, 12), ({ACCESSO, REGISTRO, MORTO, PATTO}, 12),
                        ({ACCESSO, REGISTRO, PATTO}, None), ({ACCESSO, REGISTRO, PATTO}, 13),
                        ({ACCESSO, REGISTRO, MORTO}, 12)):
            with self.subTest(flags=f, data=data):
                self.assertRaises(ValueError, Stato, flags=frozenset(f), ultimo_pagamento=data)
        self.assertRaises(ValueError, Stato, luogo="sala")
        self.assertRaises(ValueError, Stato, flags=frozenset({ACCESSO}), superato_60=False)


if __name__ == "__main__":
    if sys.argv[1:] == ["--storie"]:
        for npc, righe in storie_condivise(sys.stdin).items():
            print(npc, len(righe), *[f"{nome}@{n}" for nome, n in righe])
    else:
        unittest.main(verbosity=2)
