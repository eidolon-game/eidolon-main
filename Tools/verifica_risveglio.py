"""Confronta due registri QA e due copie isolate dello slot del risveglio.

python -B Tools/verifica_risveglio.py primo.log secondo.log prima.sav dopo.sav
0 riscontro positivo, 1 incoerenza, 2 errore di accesso o argomenti.
Non avvia il gioco, non deserializza gli archivi e non scrive file.
"""
import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import sys


MAX_BYTE = 64 * 1024 * 1024
MAX_ID = 2147483647
PREF = r"(?:\[[\d.:-]+\]\[\s*\d+\]\s*)?"
COMANDO = re.compile(PREF + r"(?:LogInit:\s*)?Command Line:\s*(.*)", re.I)
TAG = r"\[(RITO_QA|RISVEGLIO|ARCHIVIO_TEST|ARCHIVIO_FINALE|ARCHIVIO|RIPRESA)\]"
EVENTO = re.compile(PREF + r"(?:LogTemp:\s*(?:(?:Log|Display|Warning):\s*)?)?" + TAG + r"\s+(.+)")
ERRORE = re.compile(
    r"\bKO\b|\bKO_\w+|Fatal error:|Unhandled Exception|Assertion failed:|LowLevelFatalError|"
    r"Salvataggio annullato|Scrittura del salvataggio non riuscita|Caricamento annullato|"
    r"Salvataggio personale protetto|scrittura=bloccata|\[PARTITA\].*invulnerabile", re.I)
RITO = re.compile(
    r"id=([0-9]+) fase=(prima|salvato|letto) piano=([0-9]+) vita=([0-9]+\.[0-9]{4}) "
    r"massimo=([0-9]+\.[0-9]{4}) intero=([0-9]+\.[0-9]{4}) monete=([0-9]+) "
    r"lacerazione=([0-9]+\.[0-9]{4})")
RISVEGLIO = re.compile(
    r"(?:id=([0-9]+) )?vita=([0-9]+\.[0-9]+) massimo=([0-9]+\.[0-9]+) "
    r"monete=([0-9]+) lacerazione=([0-9]+\.[0-9]+)")
SCRITTURA = re.compile(r"salvato=LaGola_QA_([1-9][0-9]*) byte=([1-9][0-9]*)")


def esigi(condizione, motivo):
    if not condizione:
        raise ValueError(motivo)


def avvio(testo, lettura):
    # Non contare come opzioni i valori quotati di ExecCmds o dei percorsi.
    parole = re.findall(r'(?:[^\s"]|"[^"]*")+', testo.lower())
    esigi(testo.count('"') % 2 == 0, "virgolette incomplete")
    opzioni = [p.strip('"') for p in parole if p.strip('"').startswith(("-", "/"))]
    nomi = [p.lstrip("-/").partition("=")[0] for p in opzioni]
    for nome in ("partita", "provarisveglio", "unattended", "novideo", "rileggipartita"):
        atteso = int(nome != "rileggipartita" or lettura)
        esigi(nomi.count(nome) == atteso and opzioni.count("-" + nome) == atteso,
              f"opzione assente, doppia o fuori fase: {nome}")
    esigi(not set(nomi) & {"partitadio", "god", "godmode", "invulnerabile", "collaudo",
                           "camminata", "provadiscesa", "arena", "foto"},
          "invulnerabilità o modalità incompatibile")
    esigi(not re.search(r"\b(?:god|godmode|invulnerabile|partitadio)\b", testo, re.I),
          "comando di invulnerabilità")
    esigi(nomi.count("provaripresa") == 1, "id assente o ripetuto")
    valore = opzioni[nomi.index("provaripresa")]
    esigi(re.fullmatch(r"-provaripresa=[0-9]+", valore), "id malformato")
    ident = int(valore.split("=")[1])
    esigi(0 < ident <= MAX_ID, "id fuori limite")
    return ident


@dataclass(frozen=True)
class Stato:
    piano: int
    vita: float
    massimo: float
    intero: float
    monete: int
    lacerazione: float


def stato(testo, ident, fase):
    m = RITO.fullmatch(testo)
    esigi(m and int(m[1]) == ident and m[2] == fase, f"fase o id errato, atteso {fase}")
    s = Stato(int(m[3]), float(m[4]), float(m[5]), float(m[6]), int(m[7]), float(m[8]))
    esigi(0 < s.vita <= s.massimo <= 3.403e38 and 0 <= s.intero <= 3.403e38 and
          0 <= s.lacerazione <= 100 and s.monete <= MAX_ID, "stato fuori limite")
    return s


def sessione(righe, lettura):
    sequenza = ["letto"] if lettura else ["prima", "risveglio", "scrittura", "salvato"]
    ident = automatico = dimensione = memoria = None
    dati, posizioni = {}, {}
    for n, raw in enumerate(righe, 1):
        linea = raw.removeprefix("\ufeff").strip()
        if m := COMANDO.fullmatch(linea):
            esigi(ident is None, f"riga {n}: avvio duplicato")
            ident = avvio(m[1], lettura)
            continue
        esigi(not ERRORE.search(linea), f"riga {n}: KO o errore di esecuzione")
        m = EVENTO.fullmatch(linea)
        if not m:
            esigi(not re.search(TAG, linea), f"riga {n}: marcatore illeggibile")
            continue
        esigi(ident is not None, f"riga {n}: evento senza avvio")
        tag, testo = m.groups()
        if tag == "ARCHIVIO":
            esigi(memoria is None and testo == "memoria=PASS", f"riga {n}: memoria ambigua")
            memoria = n
            continue
        fase = sequenza[0] if sequenza else None
        if tag == "ARCHIVIO_TEST":
            w = SCRITTURA.fullmatch(testo)
            esigi(not lettura and w and int(w[1]) == ident, f"riga {n}: scrittura vietata o slot errato")
            byte = int(w[2])
            esigi(32 <= byte <= MAX_BYTE, f"riga {n}: dimensione non valida")
            # EnterFloor può aver già salvato automaticamente al piano 1.
            if fase == "prima" and automatico is None:
                automatico = n
                continue
            esigi(fase == "scrittura", f"riga {n}: scrittura fuori sequenza")
            dimensione = byte
        elif tag == "RITO_QA":
            esigi(fase in ("prima", "salvato", "letto"), f"riga {n}: fase imprevista")
            dati[fase] = stato(testo, ident, fase)
        elif tag == "RISVEGLIO":
            r = RISVEGLIO.fullmatch(testo)
            esigi(fase == "risveglio" and r and (r[1] is None or int(r[1]) == ident),
                  f"riga {n}: risveglio inatteso o illeggibile")
            dati[fase] = (r[2], r[3], int(r[4]), r[5])
        else:
            raise ValueError(f"riga {n}: altra prova di ripresa o scrittura finale")
        posizioni[fase] = n
        sequenza.pop(0)
    esigi(not sequenza, f"traccia incompleta, mancano {sequenza}")
    return ident, dati, dimensione, posizioni, automatico


def analizza(primo, secondo):
    ident, dati, byte, righe, automatico = sessione(primo, False)
    id2, altri, _, righe2, _ = sessione(secondo, True)
    esigi(ident == id2, "id diversi tra gli avvii")
    prima, dopo = dati["prima"], dati["salvato"]
    esigi(prima.piano == 1 and dopo.piano == 0, "piano di partenza o arrivo incoerente")
    esigi(prima.intero > 0 and abs(prima.massimo * 2 - prima.intero) <= .00016,
          "il rito non dimezza il massimo")
    esigi(dopo.massimo == prima.intero and dopo.intero == 0, "massimo non ripristinato")
    esigi(math.isclose(dopo.vita, prima.intero * .6, abs_tol=.00011, rel_tol=1e-7),
          "vita diversa dal 60% del massimo intero")
    esigi(dopo.monete == prima.monete - prima.monete // 2, "perdita di monete errata")
    esigi(abs(dopo.lacerazione - min(100, prima.lacerazione + 5)) <= .00011,
          "incremento della lacerazione errato")
    vita, massimo, monete, lacer = dati["risveglio"]
    esigi(monete == dopo.monete, "monete del risveglio incoerenti")
    # GolaCharacter scrive un decimale, RITO_QA quattro.
    for valore, atteso in ((vita, dopo.vita), (massimo, dopo.massimo), (lacer, dopo.lacerazione)):
        tolleranza = .5 * 10 ** -len(valore.partition(".")[2]) + .000051
        esigi(abs(float(valore) - atteso) <= tolleranza, "valori del risveglio incoerenti")
    esigi(altri["letto"] == dopo, "stato ricaricato diverso da quello salvato")
    return dict(id=ident, byte=byte, prima=asdict(prima), salvato=asdict(dopo),
                letto=asdict(altri["letto"]), automatico=automatico, righe={**righe, **righe2})


def confronta(a, b, dimensione):
    impronta = hashlib.sha256()
    residui = dimensione
    while residui:
        n = min(65536, residui)
        x, y = a.read(n), b.read(n)
        esigi(len(x) == len(y) == n, "copia troncata")
        esigi(x == y, "copie diverse")
        impronta.update(x)
        residui -= n
    esigi(not a.read(1) and not b.read(1), "dimensione diversa dalla conferma QA")
    return impronta.hexdigest()


def verifica(log1, log2, copia1, copia2):
    percorsi = [Path(p).resolve(strict=True) for p in (log1, log2, copia1, copia2)]
    for p, estensione in zip(percorsi, (".log", ".log", ".sav", ".sav")):
        esigi(p.suffix.lower() == estensione and p.is_file(), f"atteso file {estensione}")
        esigi("savegames" not in {v.lower() for v in p.parts} and p.stem.lower() != "lagola_0",
              "usare solo copie QA isolate")
    l1, l2, a, b = percorsi
    esigi(not l1.samefile(l2) and not a.samefile(b), "servono file distinti")
    with l1.open(encoding="utf-8-sig") as primo, l2.open(encoding="utf-8-sig") as secondo:
        esito = analizza(primo, secondo)
    esigi(a.stat().st_size == b.stat().st_size == esito["byte"], "dimensione delle copie diversa dal log")
    with a.open("rb") as x, b.open("rb") as y:
        esito["sha256"] = confronta(x, y, esito["byte"])
    return dict(esito="PASS", copie_identiche=True, **esito)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for nome in ("log1", "log2", "copia1", "copia2"):
        parser.add_argument(nome, type=Path)
    args = parser.parse_args(argv)
    try:
        risultato = verifica(**vars(args))
    except (OSError, ValueError) as err:
        print(json.dumps(dict(esito="KO", motivo=str(err))), file=sys.stderr)
        return 2 if isinstance(err, OSError) else 1
    print(json.dumps(risultato, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
