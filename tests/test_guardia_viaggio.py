"""Controlli offline sul formato QA di prova_ripresa.ps1, senza accesso agli slot.

python -B tests/test_guardia_viaggio.py -v
python -B tests/test_guardia_viaggio.py --registri partita_1.log partita_2.log
Aggiungere --richiedi-morte per esigere anche morte, ritorno e nuova discesa.
"""
import argparse
import json
from pathlib import Path
import re
import sys
import unittest


PREFISSO = r"(?:\[[\d.:-]+\]\[\s*\d+\]\s*)?"
COMANDO = re.compile(PREFISSO + r"LogInit: Command Line:\s*(.*)")
RIGA = re.compile(PREFISSO + r"LogTemp: (?:(?:Warning|Display|Log): )?"
                  r"\[(ARCHIVIO_TEST|ARCHIVIO|RIPRESA|MEMORIA|PARTITA)\] (.*)")
STATO = r"monete=([0-9]+) livello=([0-9]+) profondo=([0-9]+) checkpoint=([0-9]+)"
FINE = re.compile(r"FINE: piano raggiunto (\d+), nemici uccisi \d+, morti (\d+), "
                  r"blocchi (\d+), monete (\d+)")


def esigi(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def parametri(testo, lettura):
    # Contratto del lanciatore QA, senza tentare di riprodurre FParse.
    opzioni = [x.lower() for x in testo.split() if x.startswith(("-", "/"))]
    nomi = [x.lstrip("-/").split("=", 1)[0] for x in opzioni]
    for nome in ("partita", "provaarchivio", "provaripresa", "partitainizio"):
        esigi(nomi.count(nome) == 1, f"parametro mancante o ripetuto: {nome}")
    esigi("-partita" in opzioni and "-provaarchivio" in opzioni, "avvio QA ambiguo")
    esigi(nomi.count("rileggipartita") == int(lettura) and
          ("-rileggipartita" in opzioni) == lettura, "fase di ripresa errata")
    esigi(not set(nomi) & {"collaudo", "provadiscesa", "camminata", "foto", "salta"},
          "modalità incompatibili")
    def intero(nome, limite):
        token = opzioni[nomi.index(nome)]
        esigi(re.fullmatch(rf"-{nome}=[0-9]+", token), f"{nome} non valido")
        n = int(token.split("=")[1])
        esigi(1 <= n <= limite, f"{nome} fuori limite")
        return n
    return intero("provaripresa", 2147483647), intero("partitainizio", 100), "partitadio" in nomi


def sessione(righe, lettura=False):
    avvio = memoria = sigillo = fine = uscita = piano = None
    salvataggi, citta, morti, ridiscese = [], [], [], []
    for n, raw in enumerate(righe, 1):
        r = raw.strip()
        esigi(not re.search(r"Fatal error:|Unhandled Exception|Assertion failed:|LowLevelFatalError|"
                            r"Salvataggio annullato|Scrittura del salvataggio non riuscita|"
                            r"Salvataggio personale protetto|Caricamento annullato", r, re.I),
              f"riga {n}: errore nel registro")
        if m := COMANDO.fullmatch(r):
            esigi(avvio is None, "sessioni mescolate")
            avvio = parametri(m[1], lettura)
            ident, iniziale, assistita = avvio
            continue
        if re.fullmatch(PREFISSO + r"LogExit: Exiting\.", r):
            esigi(fine and not uscita, "chiusura anticipata o ripetuta")
            uscita = n
            continue
        m = RIGA.fullmatch(r)
        if not m:
            esigi(not re.search(r"\[(?:ARCHIVIO_TEST|ARCHIVIO|RIPRESA)\]", r),
                  f"riga {n}: marcatore archivio illeggibile")
            continue
        tag, testo = m.groups()
        esigi(avvio and not uscita, f"riga {n}: fuori sessione")
        if tag == "ARCHIVIO":
            esigi(testo == "memoria=PASS" and not memoria and not fine,
                  f"riga {n}: verifica memoria fallita o duplicata")
            memoria = n
        elif tag == "ARCHIVIO_TEST":
            prova = re.fullmatch(rf"salvato=LaGola_QA_{ident} byte=([1-9][0-9]*)", testo)
            esigi(prova and memoria and not fine, f"riga {n}: scrittura bloccata, dubbia o slot errato")
            esigi(bool(sigillo) == lettura, f"riga {n}: scrittura fuori sequenza")
            esigi(32 <= int(prova[1]) <= 64 * 1024 * 1024, f"riga {n}: dimensione impossibile")
            salvataggi.append((n, int(prova[1])))
        elif tag == "RIPRESA":
            prefisso = "letto=1" if lettura else "scrittura"
            suffisso = " verifica=1" if lettura else ""
            prova = re.fullmatch(rf"id={ident} {prefisso} {STATO}{suffisso}", testo)
            esigi(prova and memoria and not sigillo and not fine, f"riga {n}: sigillo incoerente")
            if lettura:
                esigi(not piano, "lettura successiva all'ingresso nel piano")
            else:
                # La conferma iniziale di EnterFloor non prova la scrittura finale.
                esigi(piano and salvataggi and piano < salvataggi[-1][0] == n - 1,
                      "manca conferma immediata della scrittura finale")
            valori = tuple(map(int, prova.groups()))
            esigi(valori[1] > 0 and iniziale <= valori[2] <= 101 and 1 <= valori[3] <= 101,
                  "progressione non valida")
            sigillo = n
        elif tag == "MEMORIA":
            if piano and re.match(r"fase=citta piano=0\b", testo):
                citta.append(n)
        elif tag == "PARTITA":
            t = re.fullmatch(r"\[\s*[0-9.]+s piano (\d+)\] (.*)", testo)
            if not t:
                esigi("FINE:" not in testo, "riepilogo illeggibile")
                continue
            p, nota = int(t[1]), t[2]
            if nota in (f"scendo al piano {iniziale}", "ripresa verificata, rientro nel piano"):
                esigi(not piano and memoria and p == iniziale and
                      nota.startswith("ripresa") == lettura and bool(sigillo) == lettura,
                      "ingresso nel piano incoerente")
                piano = n
            elif nota == "MORTO":
                esigi(piano and not fine and not assistita, "morte incoerente")
                morti.append(n)
            elif nota.startswith("riscendo al piano "):
                esigi(piano and not fine and p == iniziale, "nuova discesa incoerente")
                ridiscese.append(n)
            elif nota.startswith("FINE:"):
                prova = FINE.fullmatch(nota)
                esigi(prova and sigillo and piano and not fine, "partita incompleta o duplicata")
                ultimo, conteggio, blocchi, monete = map(int, prova.groups())
                esigi(ultimo == p and conteggio == len(morti), "riepilogo incoerente")
                esigi(lettura or monete == valori[0], "monete cambiate alla scrittura")
                fine = n
    esigi(uscita, "fine o chiusura assente")
    # EnterCity precede la nota MORTO. Richiedere un ciclo distinto per ogni morte.
    ciclo = bool(morti) and len(morti) == len(ridiscese)
    precedente = piano
    for morte, discesa in zip(morti, ridiscese):
        ciclo &= any(precedente < c < morte < discesa for c in citta)
        precedente = discesa
    return dict(id=ident, iniziale=iniziale, assistita=assistita, stato=valori,
                scritture=salvataggi, riga_sigillo=sigillo, riga_piano=piano,
                morti=len(morti), rientri_citta=len(citta), ciclo_morte=bool(ciclo),
                blocchi=blocchi)


def confronta(prima, dopo, richiedi_morte=False):
    a = sessione(prima)
    b = sessione(dopo, lettura=True)
    for campo in ("id", "iniziale", "assistita", "stato"):
        esigi(a[campo] == b[campo], f"divergenza tra registri: {campo}")
    con_morti = [s for s in (a, b) if s["morti"]]
    ciclo = bool(con_morti) and all(s["ciclo_morte"] for s in con_morti)
    return dict(codice=3 if richiedi_morte and not ciclo else 0,
                ripresa_qa="coerente", ciclo_morte_osservato=ciclo,
                slot_personale="non verificabile dai registri",
                riscritture_dopo_lettura=len(b["scritture"]), prima=a, dopo=b)


def leggi_qa(path):
    esigi(path.suffix.lower() == ".log", "ammessi solo registri .log")
    percorso = path.resolve(strict=True)
    esigi(percorso.suffix.lower() == ".log", "ammessi solo registri .log")
    with percorso.open(encoding="utf-8-sig") as file:
        yield from file


def esempio(lettura=False, morte=False):
    """Registri fittizi distinti dai registri QA acquisiti da Unreal."""
    comando = "LogInit: Command Line: -partita -provaarchivio -provaripresa=7 -partitainizio=1"
    stato = "monete=9 livello=2 profondo=5 checkpoint=1"
    salva = "[ARCHIVIO_TEST] salvato=LaGola_QA_7 byte=321"
    eventi = ["[ARCHIVIO] memoria=PASS"]
    if lettura:
        comando += " -rileggipartita"
        eventi.append("[RIPRESA] id=7 letto=1 " + stato + " verifica=1")
    eventi.extend([salva, "[PARTITA] [ 0.1s piano 1] " +
                   ("ripresa verificata, rientro nel piano" if lettura else "scendo al piano 1")])
    if morte:
        eventi.extend(["[MEMORIA] fase=citta piano=0 attori=1", "[PARTITA] [ 1.1s piano 0] MORTO",
                       salva, "[PARTITA] [ 1.2s piano 1] riscendo al piano 1"])
    if not lettura:
        eventi.extend([salva, "[RIPRESA] id=7 scrittura " + stato])
    eventi.append("[PARTITA] [ 3.2s piano 1] FINE: piano raggiunto 1, nemici uccisi 0, "
                  f"morti {int(morte)}, blocchi 0, monete 9")
    return [comando, *("LogTemp: Display: " + e for e in eventi), "LogExit: Exiting."]


class GuardiaViaggio(unittest.TestCase):
    def test_ripresa_e_riscrittura(self):
        r = confronta(esempio(), esempio(True))
        self.assertEqual((r["codice"], r["riscritture_dopo_lettura"]), (0, 1))
        self.assertFalse(r["ciclo_morte_osservato"])
        self.assertEqual(confronta(esempio(), esempio(True), True)["codice"], 3)

    def test_morte_con_ritorno_e_discesa(self):
        a = esempio(morte=True)
        self.assertTrue(confronta(a, esempio(True), True)["ciclo_morte_osservato"])
        for manca in ("fase=citta", "riscendo"):
            parziale = [r for r in a if manca not in r]
            self.assertEqual(confronta(parziale, esempio(True), True)["codice"], 3)
        self.assertRaises(ValueError, sessione, [r for r in a if "MORTO" not in r])
        a[0] += " -partitadio"
        self.assertRaises(ValueError, sessione, a)

    def test_automatico_non_prova_il_salvataggio_finale(self):
        a = esempio()
        del a[-4]
        self.assertTrue(any("salvato=" in r for r in a))
        self.assertRaisesRegex(ValueError, "conferma", sessione, a)

    def test_ko_e_falsa_richiesta(self):
        for male in ("[ARCHIVIO_TEST] scrittura=bloccata", "[ARCHIVIO_TEST] KO fase=stato",
                     "[ARCHIVIO] memoria=KO", "Fatal error:", "Salvataggio annullato"):
            a = esempio()
            a.insert(3, "LogTemp: Warning: " + male)
            self.assertRaises(ValueError, sessione, a)

    def test_slot_e_id(self):
        for slot in ("LaGola_0", "LaGola_collaudo", "LaGola_QA_70"):
            a = esempio()
            a[2] = a[2].replace("LaGola_QA_7", slot)
            self.assertRaises(ValueError, sessione, a)
        for arg in ("", "0", "7x", "2147483648", "7 -provaripresa=7", "7 -collaudo"):
            a = esempio()
            a[0] = a[0].replace("provaripresa=7", "provaripresa=" + arg)
            self.assertRaises(ValueError, sessione, a)

    def test_dimensione_fuori_limite(self):
        for valore in (0, 31, 67108865):
            a = esempio()
            a[-4] = a[-4].replace("byte=321", f"byte={valore}")
            self.assertRaises(ValueError, sessione, a)

    def test_fasi_non_intercambiabili(self):
        self.assertRaises(ValueError, confronta, esempio(True), esempio())
        self.assertRaises(ValueError, confronta, esempio(), esempio())
        b = [r.replace("=7 ", "=8 ").replace("_QA_7", "_QA_8") for r in esempio(True)]
        self.assertRaisesRegex(ValueError, "divergenza.*id", confronta, esempio(), b)
        b = esempio(True)
        del b[3]
        self.assertEqual(confronta(esempio(), b)["riscritture_dopo_lettura"], 0)

    def test_lettura_prima_di_scrivere(self):
        b = esempio(True)
        b[2], b[3] = b[3], b[2]
        self.assertRaisesRegex(ValueError, "fuori sequenza", confronta, esempio(), b)

    def test_ripresa_divergente(self):
        for campo in ("monete=9", "livello=2", "profondo=5", "checkpoint=1", "verifica=1", "letto=1"):
            b = esempio(True)
            b[2] = b[2].replace(campo, campo[:-1] + "3")
            self.assertRaises(ValueError, confronta, esempio(), b)

    def test_omissioni_e_duplicati(self):
        for lettura in (False, True):
            righe = esempio(lettura)
            for i, r in enumerate(righe):
                if "salvato=" in r:
                    continue  # una futura lettura senza autosalvataggio è accettabile
                with self.subTest(lettura=lettura, i=i):
                    self.assertRaises(ValueError, sessione, righe[:i] + righe[i+1:], lettura)
                    self.assertRaises(ValueError, sessione, righe[:i] + [r] + righe[i:], lettura)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registri", nargs=2, type=Path, required=True)
    parser.add_argument("--richiedi-morte", action="store_true")
    args = parser.parse_args()
    try:
        rapporto = confronta(*(leggi_qa(p) for p in args.registri), richiedi_morte=args.richiedi_morte)
    except (OSError, ValueError) as err:
        print(json.dumps(dict(codice=2, errore=str(err))), file=sys.stderr)
        return 2
    print(json.dumps(rapporto, indent=2))
    return rapporto["codice"]


if __name__ == "__main__":
    if "--registri" in sys.argv:
        sys.exit(main())
    unittest.main(verbosity=2)
