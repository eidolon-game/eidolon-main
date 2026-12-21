"""LG-TRAMA-01. Oracolo indipendente dei requisiti, solo simulazioni in memoria.

Esecuzione: python -B tests/oracolo_finali.py -v
Interfaccia: Stato(...), raccogli(stato, numero, fonte, piano), attese(stato).
Le chiavi di attese sono eventi ammessi, i valori sono i relativi stati attesi.
Gli eventi descrivono fatti già verificati dal chiamante, non righe di log.
"""
from dataclasses import dataclass, replace
from itertools import product
import sys
import unittest


SETTE = frozenset(range(1, 8))
COPPIA = frozenset(("Nyx", "Erebo"))
SUPERSTITE = {"uomo": "Nyx", "donna": "Erebo"}
# TRAMA 8.3, colonne karma <= -20, neutro, >= 20.
ESITI = {
    "Nyx": ("gola_in_guerra", "prosperita_modesta", "alba"),
    "Erebo": ("notte_senza_fine", "citta_dura", "giorno_e_notte"),
}
BLOCCHI = {3: ("campana", 21, 30), 4: ("yuki_onna", 31, 40),
           5: ("sirena", 41, 50), 6: ("nicchia", 61, 70), 7: ("ricordo", 91, 100)}


@dataclass(frozen=True)
class Stato:
    karma: float = 0
    asse: float = 0
    sesso: str = "uomo"
    versi: frozenset = frozenset()
    fase: str = "duello_100"
    presenti: frozenset = COPPIA       # Divinità vive osservate.
    sconfitte: frozenset = frozenset()  # Solo sconfitte confermate nel duello.
    alleata: str = ""
    vene: frozenset = frozenset()
    scelta: str = ""
    esito: str = ""
    vivo: bool = True
    abel: str = "vivo"                # Stato dell'incontro attivo, prima dell'evento.


def raccogli(s, numero, fonte, piano=None):
    """INDIZI_PER_PIANO, tabella dei versi. Una fonte alternativa dà lo stesso ID."""
    if numero in BLOCCHI:
        originale, minimo, massimo = BLOCCHI[numero]
        valido = fonte == originale and piano is not None and minimo <= piano <= massimo
    else:
        valido = ((numero == 1 and fonte == "tobia_soglia" and piano is None)
                  or (numero == 2 and fonte == "mira_visita" and piano in (5, 10, 15)))
    if numero == 6:
        valido |= ((fonte == "morrigan_risparmiata" and piano == 69)
                   or (fonte == "ysmera_liberata" and s.karma < 0))
    if numero == 7:
        valido |= (fonte == "gesso_mira" and s.karma >= 0
                   and piano is not None and 91 <= piano <= 100)
    if valido and s.vivo and not s.esito and s.fase == "duello_100" and numero not in s.versi:
        return replace(s, versi=s.versi | {numero})
    return s


def attese(s):
    """Tabella di accettazione. Un evento assente non deve far avanzare il gioco."""
    f = s.fase
    if not s.vivo or s.esito:
        return {}

    def vai(fase, **valori):
        return replace(s, fase=fase, **valori)

    def vinci(esito):
        return vai("vittoria", esito=esito, abel="sconfitto")

    # 8.5. Si entra da casa solo con le premesse narrative già soddisfatte.
    if f == "casa_mira_scomparsa" and s.karma >= 0:
        return {"va_bene": vai("conferma_zero")}
    if f == "conferma_zero" and s.karma >= 0:
        return {"conferma": vai("mira_torna"), "annulla": vai("casa_mira_scomparsa")}
    if f == "mira_torna" and s.karma >= 0:
        return {"duello_mira_superato": vai("scelta_mira")}
    if f == "scelta_mira" and s.karma >= 0:
        return {k: vai("finale_zero", esito="mira_torna", scelta=k, vivo=(k != "risparmia"))
                for k in ("risparmia", "uccidi")}
    if f == "casa_vuota" and s.karma < 0:
        return {"smetto": vai("supporto")}
    if f == "supporto" and s.karma < 0:
        return {"supporto_mostrato": vai("finale_zero", esito="casa_vuota")}

    if f == "duello_100":
        if s.presenti & s.sconfitte or s.presenti | s.sconfitte != COPPIA:
            return {}
        scelte = {"sconfitta_" + d: vai(f, presenti=s.presenti - {d},
                                         sconfitte=s.sconfitte | {d}) for d in s.presenti}
        if s.sconfitte == COPPIA:
            scelte["entra_101"] = vai("abel_101")
        elif s.versi == SETTE and s.presenti == {SUPERSTITE.get(s.sesso)}:
            scelte["canta"] = vai("sonno", alleata=SUPERSTITE[s.sesso])
        return scelte

    # Una divinità scomparsa o già morta non può completare il canto.
    if f in ("sonno", "buio_101", "buio_seconda"):
        if (s.versi != SETTE or s.alleata != SUPERSTITE.get(s.sesso)
                or s.presenti != {s.alleata} or s.sconfitte != COPPIA - s.presenti):
            return {}
        if f == "sonno":
            return {"entra_101": vai("buio_101")}
        if s.abel != "vivo":
            return {}
        if f == "buio_101":
            return {"soglia_terzo": vai("buio_seconda")}
        colonna = 0 if s.karma <= -20 else 2 if s.karma >= 20 else 1
        return {"abel_sconfitto": vinci(ESITI[s.alleata][colonna])}

    if s.alleata or s.presenti or s.sconfitte != COPPIA:
        return {}
    offerta = s.karma <= -60 and s.asse >= 60
    if f == "abel_101" and s.abel == "vivo":
        return {"soglia_terzo": vai("offerta" if offerta else "villaggio")}
    if f == "offerta" and offerta and s.abel == "vivo":
        return {"rifiuta": vai("villaggio"), "accetta": vai("folla_con_abel")}
    if f == "folla_con_abel" and offerta:
        return {"villaggio_alleato_superato": vai("salita_con_abel")}
    if f == "salita_con_abel" and offerta:
        return {"cuore_raggiunto": vai("offerta_al_cuore")}
    if f == "offerta_al_cuore" and offerta and s.abel == "vivo":
        return {"cuore_abel": vai("offerta_varn", abel="sconfitto")}
    if f == "offerta_varn" and offerta and s.abel == "sconfitto":
        return {"bevi": vinci("dio_del_vuoto")}

    if f == "villaggio":
        return {"villaggio_superato": vai("qte")}
    if f == "qte":
        return {"qte_fallito": s, "qte_completato": vai("vene")}
    if f == "vene":
        return {v: vai("cuore" if len(s.vene) == 2 else f, vene=s.vene | {v})
                for v in ("vena_1", "vena_2", "vena_3") if v not in s.vene}
    if s.vene != {"vena_1", "vena_2", "vena_3"}:
        return {}
    if f == "cuore":
        return {k: vai("ultimo_duello", scelta=k)
                for k in (("brucia", "bevi") if s.karma < 0 else ("brucia",))}
    if f == "ultimo_duello" and s.abel == "vivo":
        if s.scelta == "brucia":
            return {"abel_sconfitto": vinci("cenere" if s.karma < 0 else "prossima_volta")}
        if s.scelta == "bevi" and s.karma < 0:
            return {"abel_sconfitto": vai("ultimo_cuore", abel="sconfitto")}
    if f == "ultimo_cuore" and s.karma < 0 and s.scelta == "bevi" and s.abel == "sconfitto":
        return {"cuore_abel": vinci("dio_del_vuoto")}
    return {}


ORDINARIO = ("sconfitta_Nyx", "sconfitta_Erebo", "entra_101", "soglia_terzo")
CUORE = ("villaggio_superato", "qte_completato", "vena_2", "vena_1", "vena_3")
OFFERTA = ("accetta", "villaggio_alleato_superato", "cuore_raggiunto", "cuore_abel", "bevi")
CANTO = ("canta", "entra_101", "soglia_terzo", "abel_sconfitto")


class AccettazioneFinali(unittest.TestCase):
    def applica(self, s, *eventi):
        for evento in eventi:
            opzioni = attese(s)
            self.assertIn(evento, opzioni, (s.fase, evento))
            s = opzioni[evento]
        return s

    def vittoria(self, s, esito):
        self.assertEqual((s.fase, s.esito), ("vittoria", esito))
        self.assertEqual(attese(s), {})

    def test_fonti_e_confini_blocchi(self):
        for n, fonte, a, b in ((3, "campana", 21, 30), (4, "yuki_onna", 31, 40),
                               (5, "sirena", 41, 50), (6, "nicchia", 61, 70),
                               (7, "ricordo", 91, 100)):
            for p in (a - 1, a, b, b + 1):
                with self.subTest(verso=n, piano=p):
                    self.assertEqual(raccogli(Stato(), n, fonte, p).versi, {n} if a <= p <= b else set())
        for k in (-80, 0, 80):
            s = raccogli(Stato(karma=k), 1, "tobia_soglia")
            self.assertEqual(raccogli(s, 2, "mira_visita", 10).versi, {1, 2})
            self.assertEqual(raccogli(s, 2, "mira_visita", 20), s)
            self.assertEqual(raccogli(s, 8, "ricordo", 100), s)
            self.assertEqual(6 in raccogli(s, 6, "ysmera_liberata").versi, k < 0)
            self.assertEqual(7 in raccogli(s, 7, "gesso_mira", 99).versi, k >= 0)
            self.assertEqual(raccogli(s, 6, "morrigan_risparmiata", 68), s)
            sei = raccogli(s, 6, "morrigan_risparmiata", 69)
            self.assertEqual(sei.versi, {1, 6})
            self.assertEqual(raccogli(sei, 6, "nicchia", 70), sei)

    def test_sette_distinti_tutte_le_combinazioni(self):
        for maschera in range(128):
            versi = frozenset(i + 1 for i in range(7) if maschera & (1 << i))
            s = self.applica(Stato(versi=versi), "sconfitta_Erebo")
            self.assertEqual("canta" in attese(s), maschera == 127, maschera)

    def test_ninna_nanna_soglie_incluse_e_neutri(self):
        casi = [(-60, "gola_in_guerra", "notte_senza_fine"),
                (-20, "gola_in_guerra", "notte_senza_fine"),
                (-19, "prosperita_modesta", "citta_dura"),
                (0, "prosperita_modesta", "citta_dura"),
                (19, "prosperita_modesta", "citta_dura"),
                (20, "alba", "giorno_e_notte"), (80, "alba", "giorno_e_notte")]
        for k, nyx, erebo in casi:
            for sesso, caduta, esito in (("uomo", "Erebo", nyx), ("donna", "Nyx", erebo)):
                with self.subTest(karma=k, sesso=sesso):
                    s = Stato(karma=k, asse=80, sesso=sesso, versi=SETTE)
                    s = self.applica(s, "sconfitta_" + caduta, *CANTO[:2])
                    self.assertEqual(set(attese(s)), {"soglia_terzo"})
                    s = self.applica(s, "soglia_terzo")
                    self.assertEqual(set(attese(s)), {"abel_sconfitto"})
                    self.vittoria(self.applica(s, "abel_sconfitto"), esito)

    def test_divinita_mancante_gia_morta_o_errata(self):
        s = Stato(versi=SETTE)
        for presenti in (frozenset(), frozenset({"Nyx"}), frozenset({"Erebo"})):
            self.assertFalse(attese(replace(s, presenti=presenti)))
        self.assertNotIn("canta", attese(self.applica(s, "sconfitta_Nyx")))
        prima = self.applica(s, "sconfitta_Erebo")
        self.assertNotIn("sconfitta_Erebo", attese(prima))
        self.assertNotIn("entra_101", attese(prima))
        for fase in (prima, self.applica(prima, "canta"), self.applica(prima, *CANTO[:3])):
            self.assertFalse(attese(replace(fase, presenti=frozenset())))
        self.assertEqual(set(attese(self.applica(prima, "sconfitta_Nyx"))), {"entra_101"})

    def test_offerta_e_rifiuto(self):
        for k, asse in product((-61, -60, -59), (59, 60, 61)):
            with self.subTest(karma=k, asse=asse):
                s = self.applica(Stato(k, asse), *ORDINARIO)
                if (k, asse) in ((-61, 60), (-61, 61), (-60, 60), (-60, 61)):
                    self.assertEqual(set(attese(s)), {"accetta", "rifiuta"})
                    self.vittoria(self.applica(s, *OFFERTA), "dio_del_vuoto")
                    s = self.applica(s, "rifiuta")
                self.assertEqual(set(attese(s)), {"villaggio_superato"})
                self.vittoria(self.applica(s, *CUORE, "brucia", "abel_sconfitto"), "cenere")

    def test_ordinario_e_bevi_solo_sotto_zero(self):
        for k in (-60, -1, -0.01, 0, 0.01, 20):
            with self.subTest(karma=k):
                s = self.applica(Stato(k, versi=SETTE), *ORDINARIO, *CUORE)
                self.assertEqual(set(attese(s)), {"brucia", "bevi"} if k < 0 else {"brucia"})
                self.vittoria(self.applica(s, "brucia", "abel_sconfitto"),
                              "cenere" if k < 0 else "prossima_volta")
                if k < 0:
                    dopo = self.applica(s, "bevi", "abel_sconfitto")
                    self.assertFalse(dopo.esito)
                    self.vittoria(self.applica(dopo, "cuore_abel"), "dio_del_vuoto")

    def test_fallimenti_e_duplicati(self):
        s = self.applica(Stato(), *ORDINARIO, "villaggio_superato")
        self.assertEqual(self.applica(s, "qte_fallito"), s)
        s = self.applica(s, "qte_completato", "vena_1", "vena_2")
        self.assertEqual(set(attese(s)), {"vena_3"})
        self.assertFalse(attese(replace(s, vivo=False)))
        for fase in (self.applica(Stato(), *ORDINARIO[:-1]),
                     self.applica(s, "vena_3", "brucia"),
                     self.applica(Stato(versi=SETTE), "sconfitta_Erebo", *CANTO[:3])):
            for abel in ("assente", "gia_morto", "sconfitto"):
                self.assertFalse(attese(replace(fase, abel=abel)))

    def test_ripresa_e_salto_fasi(self):
        # Si riparte da una copia del checkpoint, senza usare il salvataggio UE.
        casi = [(Stato(), ORDINARIO + CUORE + ("brucia", "abel_sconfitto")),
                (Stato(-1), ORDINARIO + CUORE + ("bevi", "abel_sconfitto", "cuore_abel")),
                (Stato(-60, 60), ORDINARIO + OFFERTA),
                (Stato(20, versi=SETTE), ("sconfitta_Erebo",) + CANTO)]
        for iniziale, eventi in casi:
            finale = self.applica(iniziale, *eventi)
            for i, evento in enumerate(eventi):
                with self.subTest(fine=finale.esito, passo=i):
                    prima = self.applica(iniziale, *eventi[:i])
                    self.assertFalse(prima.esito)
                    self.assertFalse(attese(replace(prima, vivo=False)))
                    # Le vene e le divinità ammettono più ordini legittimi.
                    if i + 1 < len(eventi) and not evento.startswith(("vena_", "sconfitta_")):
                        self.assertNotIn(eventi[i + 1], attese(prima))
                    dopo = self.applica(prima, evento)
                    self.assertNotIn(evento, attese(dopo))
                    self.assertEqual(self.applica(replace(prima), *eventi[i:]), finale)
            self.assertFalse(attese(replace(finale)))

    def test_ripresa_dopo_sconfitta_non_conserva_progressi_successivi(self):
        # Ripresa logica dall'ultimo punto effettivamente salvato, non da una vittoria.
        salvo = self.applica(Stato(-1), *ORDINARIO, *CUORE[:-1])
        perso = replace(self.applica(salvo, "vena_3", "bevi"), vivo=False)
        self.assertFalse(perso.esito)
        self.assertFalse(attese(perso))
        ripreso = Stato(**vars(salvo))
        self.assertEqual(ripreso.scelta, "")
        self.assertEqual(set(attese(ripreso)), {"vena_3"})
        self.vittoria(self.applica(ripreso, "vena_3", "brucia", "abel_sconfitto"), "cenere")

    def test_scelte_incompatibili_e_ordine_dei_due_cuori(self):
        soglia = self.applica(Stato(-60, 60), *ORDINARIO)
        insieme = self.applica(soglia, *OFFERTA[:3])
        self.assertEqual(set(attese(insieme)), {"cuore_abel"})
        self.assertEqual(set(attese(self.applica(insieme, "cuore_abel"))), {"bevi"})
        solo = self.applica(soglia, "rifiuta", *CUORE)
        self.assertEqual(set(attese(solo)), {"brucia", "bevi"})
        self.assertEqual(set(attese(self.applica(solo, "bevi"))), {"abel_sconfitto"})
        self.vittoria(self.applica(solo, "bevi", "abel_sconfitto", "cuore_abel"), "dio_del_vuoto")
        self.assertNotIn("bevi", attese(self.applica(solo, "brucia")))

    def test_finale_zero_separato(self):
        self.assertNotIn("smetto", attese(Stato(-1)))
        self.assertFalse(attese(Stato(-1, fase="casa_mira_scomparsa")))
        self.assertFalse(attese(Stato(1, fase="casa_vuota")))
        for k in (0, 30):
            casa = Stato(k, fase="casa_mira_scomparsa")
            self.assertEqual(self.applica(casa, "va_bene", "annulla"), casa)
            s = self.applica(casa, "va_bene", "conferma")
            self.assertEqual(set(attese(s)), {"duello_mira_superato"})
            for scelta in ("risparmia", "uccidi"):
                z = self.applica(s, "duello_mira_superato", scelta)
                self.assertEqual((z.fase, z.esito, z.scelta), ("finale_zero", "mira_torna", scelta))
                self.assertEqual(z.vivo, scelta != "risparmia")
                self.assertFalse(attese(z))
        s = self.applica(Stato(-1, fase="casa_vuota"), "smetto")
        self.assertFalse(s.esito)
        z = self.applica(s, "supporto_mostrato")
        self.assertEqual((z.fase, z.esito), ("finale_zero", "casa_vuota"))
        self.assertFalse(attese(z))


if __name__ == "__main__":
    print("SIMULAZIONE dei requisiti. Nessuna esecuzione o vittoria UE.", file=sys.stderr)
    unittest.main()
