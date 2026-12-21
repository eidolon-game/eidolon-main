"""Legge un solo log UE UTF-8 e stampa JSON. Non certifica la stabilità visiva.

python -B Tools/verifica_osservatore.py sessione.log [--sintetico]
Uscita 0 per lettura riuscita (anche con sospetti o percorso parziale),
1 per dati assenti o incompleti, 2 per errore di lettura.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys


TAG = re.compile(
    r"^(?:\[[\d.:-]+\]\[\s*\d+\]\s*)?"
    r"(?:Log\w+:\s*(?:(?:Warning|Display|Log|Verbose):\s*)?)?"
    r"\[(OSSERVA|OSS_VIS|OSS_SCATTO|OSS_FOTO|OSS_GIRO|OSS_BASE|GOLA_MISURA|CAMMINATA)\]\s*(.*)$")
FINE = re.compile(r"FINE: tappe raggiunte (fino alla )?(\d+) su (\d+), blocchi (\d+)"
                  r"(?:, saltate (\d+), pendenti (\d+))?")
FINESTRA = re.compile(
    r"=== 10 s: (\d+) fps medi, 99% sotto (\d+) ms, peggiore (\d+) ms, "
    r"scatti >50 ms: (\d+) \(totale (\d+)\), popping totale (\d+)")
VIS = re.compile(r"(?:(APPARE|RICOMPARE|SPARISCE) davanti a (\d+) m|"
                 r"(SALTA) di (\d+) m davanti): (.+) \((.+)\)")
ESITI = ("sospetto", "atteso", "incerto")
MAX_ESEMPI = 5


def campi(testo):
    valori = {}
    for token in testo.split():
        chiave, _, valore = token.partition("=")
        if not chiave or not valore or chiave in valori:
            raise ValueError("campo vuoto, duplicato o senza valore")
        valori[chiave] = valore
    return valori


def numero(valori, chiave, unita=""):
    valore = valori.get(chiave, "")
    if not re.fullmatch((r"[0-9]+(?:\.[0-9]+)?" if unita else r"[0-9]+") + unita, valore):
        raise ValueError(f"{chiave} assente o non valido")
    if not unita:
        return int(valore)
    n = float(valore.removesuffix(unita))
    if not math.isfinite(n):
        raise ValueError(f"{chiave} fuori scala")
    return n


def misura(testo):
    v = campi(testo)
    dati = dict(frame=numero(v, "frame"), durata_s=numero(v, "durata", "s"),
                oltre50=numero(v, "oltre50"))
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", v.get("fps", "")):
        raise ValueError("fps assenti o non validi")
    dati["fps"] = float(v["fps"])
    for p in ("p50", "p95", "p99"):
        dati[p + "_ms"] = numero(v, p, "ms")
    if (not dati["frame"] or dati["oltre50"] > dati["frame"] or not math.isfinite(dati["fps"])
            or not dati["p50_ms"] <= dati["p95_ms"] <= dati["p99_ms"]):
        raise ValueError("misure incoerenti")
    return dati


def evento(testo):
    v = campi(testo)
    for key in ("tipo", "id", "motivo", "esito"):
        if key not in v:
            raise ValueError(f"manca {key}")
    v["frame"] = numero(v, "frame")
    if v["esito"] not in ESITI:
        raise ValueError("esito non riconosciuto")
    return v


def campione(gruppo, riga, **dati):
    gruppo["conteggio"] += 1
    if len(gruppo["esempi"]) < MAX_ESEMPI:
        gruppo["esempi"].append(dict(riga=riga, **dati))


def gruppo():
    return dict(conteggio=0, esempi=[])


def camminata(c, testo):
    if c["fine"] is not None:
        raise ValueError("evento dopo FINE")
    if m := re.fullmatch(r"(\d+) tappe, parto da \(-?\d+,-?\d+\)", testo):
        c["totale"] = int(m[1])
    elif m := re.fullmatch(r"Porta della Corte, passaggio ([123])/3 a \((-?[0-9]{1,8}),(-?[0-9]{1,8})\)", testo):
        if (c["ultima"] != "castello" or c["raggiunte"] + c["saltate"] != c["totale"] - 1
                or int(m[1]) != len(c["corte"]) + 1):
            raise ValueError("passaggio della Corte fuori ordine")
        c["corte"].append([int(m[2]), int(m[3])])
    elif m := re.fullmatch(r"ARRIVATO a (.+) in \d+ s", testo):
        if c["corte"] and (len(c["corte"]) != 3 or m[1] != "di nuovo in piazza (falò)"):
            raise ValueError("ritorno dalla Corte incompleto")
        c["ultima"] = m[1]
        c["raggiunte"] += 1
    elif re.fullmatch(r"NON ARRIVO a .+: dopo \d+ s .+m", testo):
        c["saltate"] += 1
    elif re.fullmatch(r"BLOCCATO DAVVERO verso .+: \d+ tentativi di aggirare", testo):
        c["blocchi"] += 1
    elif testo.startswith("ostacolo verso "):
        c["ostacoli"] += 1
    elif testo == "Limite di tempo raggiunto, percorso parziale":
        c["limite"] = True
    elif m := FINE.fullmatch(testo):
        vecchio = bool(m[1])
        c["fine"] = "precedente" if vecchio else "attuale"
        raggiunte, totale, blocchi = map(int, m.group(2, 3, 4))
        c["pendenti"] = totale - c["raggiunte"] - c["saltate"]
        if (vecchio != (m[5] is None) or c["totale"] != totale or totale <= 0
                or c["blocchi"] != blocchi or c["pendenti"] < 0
                or c["limite"] != (c["pendenti"] > 0)
                or raggiunte != c["raggiunte"] + (c["saltate"] if vecchio else 0)
                or not vecchio and (int(m[5]), int(m[6])) != (c["saltate"], c["pendenti"])):
            raise ValueError("FINE incoerente con gli eventi")
        c["stato"] = "parziale" if c["pendenti"] or c["saltate"] else "tutte_raggiunte"
    elif not testo.startswith(("verso ", "percorso PARZIALE verso ", "foto: ", "varco via ",
                               "nessun varco ", "ritorno ciclico verso ")):
        raise ValueError("evento camminata incompleto o sconosciuto")


def analizza(righe, sintetico=False):
    """Un solo passaggio. I totali cumulativi non si sommano ai dettagli."""
    scatti = dict(**gruppo(), finestre=0, ultimo_totale=None, peggiore_ms=None)
    vecchi = dict(**gruppo(), per_tipo=Counter(), ultimo_totale=None)
    nuovi = {esito: gruppo() for esito in ESITI}
    simulati = {esito: gruppo() for esito in ESITI}
    cam = dict(stato="incompleta", totale=None, raggiunte=0, blocchi=0, ostacoli=0,
               saltate=0, pendenti=None, limite=False, fine=None, corte=[], ultima=None)
    errori, visti, inizi = gruppo(), Counter(), set()
    dettagli = {k: gruppo() for k in ("OSS_SCATTO", "OSS_FOTO", "OSS_GIRO", "OSS_BASE")}
    globale = None
    limiti = []
    for i, raw in enumerate(righe, 1):
        linea = raw.removeprefix("\ufeff").strip()
        if re.search(r"Fatal error:|Unhandled Exception|Assertion failed:|LowLevelFatalError", linea):
            campione(errori, i, motivo="arresto anomalo")
        m = TAG.fullmatch(linea)
        if not m:
            continue
        tag, testo = m.groups()
        visti[tag] += 1
        if ((tag == "OSSERVA" and testo.startswith("=== OSSERVATORE"))
                or (tag == "CAMMINATA" and re.match(r"\d+ tappe,", testo))
                or tag == "GOLA_MISURA"):
            if tag in inizi:
                campione(errori, i, tag=tag, motivo="sessioni multiple o duplicato, lettura interrotta")
                break
            inizi.add(tag)
        try:
            if tag in dettagli:
                ev = campi(testo)
                ev["frame"] = numero(ev, "frame")
                if tag == "OSS_SCATTO":
                    ev["ms"] = float(ev.get("ms", "nan"))
                    if not math.isfinite(ev["ms"]) or ev["ms"] < 50:
                        raise ValueError("durata dello scatto assente o non valida")
                if tag == "OSS_FOTO" and "richiesta" not in ev:
                    raise ValueError("richiesta foto assente")
                if tag == "OSS_GIRO":
                    ev["tappa"] = numero(ev, "tappa")
                campione(dettagli[tag], i, evento=ev)
            elif tag == "OSS_VIS":
                ev = evento(testo)
                prova = sintetico or ev.get("sintetico") in ("1", "true")
                campione((simulati if prova else nuovi)[ev["esito"]], i, evento=ev)
            elif tag == "GOLA_MISURA":
                globale = dict(riga=i, **misura(testo))
            elif tag == "CAMMINATA":
                camminata(cam, testo)
            elif f := FINESTRA.fullmatch(testo):
                fps, p99, peggio, scatti_10s, totale, pop = map(int, f.groups())
                if (totale < scatti_10s or pop < (vecchi["ultimo_totale"] or 0)
                        or scatti["finestre"] and totale != scatti["ultimo_totale"] + scatti_10s):
                    raise ValueError("finestre mancanti o totali incoerenti")
                scatti["finestre"] += 1
                scatti["ultimo_totale"] = totale
                scatti["peggiore_ms"] = max(scatti["peggiore_ms"] or 0, peggio)
                scatti["ultima_finestra"] = dict(riga=i, fps=fps, p99_ms=p99,
                                                  peggiore_ms=peggio, oltre50=scatti_10s)
                vecchi["ultimo_totale"] = pop
            elif s := re.fullmatch(r"SCATTO (\d+) ms a \((-?\d+),(-?\d+),(-?\d+)\)", testo):
                campione(scatti, i, ms=int(s[1]), posizione=list(map(int, s.group(2, 3, 4))))
            elif v := VIS.fullmatch(testo):
                tipo = v[1] or v[3]
                vecchi["per_tipo"][tipo] += 1
                campione(vecchi, i, tipo=tipo, metri=int(v[2] or v[4]), attore=v[5], modello=v[6])
            elif d := re.fullmatch(r"SPARISCE \(distrutto\) davanti a (\d+) m", testo):
                vecchi["per_tipo"]["SPARISCE_DISTRUTTO"] += 1
                campione(vecchi, i, tipo="SPARISCE_DISTRUTTO", metri=int(d[1]))
            elif not testo.startswith(("=== OSSERVATORE", "ProfileGPU ", "statistiche del thread ")):
                raise ValueError("evento OSSERVA incompleto o sconosciuto")
        except ValueError as exc:
            campione(errori, i, tag=tag, motivo=str(exc))

    if visti["CAMMINATA"] and cam["fine"] is None:
        campione(errori, None, tag="CAMMINATA", motivo="manca FINE")
    if cam["fine"] == "precedente":
        limiti.append("Il vecchio FINE conta anche i salti. Gli arrivi sono ricavati dagli eventi.")
    if visti["OSS_FOTO"]:
        limiti.append("Richieste di foto nella sessione. Non usare per confrontare le prestazioni.")
    if visti["OSS_BASE"]:
        limiti.append("OSS_VIS usa il centro del corpo e la vista corrente. Controllare i fotogrammi.")
        limiti.append("Gli scatti OSS_SCATTO e i campioni OSSERVA possono coincidere. Non sommarli.")
        dettagli["OSS_VIS_sospetti_ultima_finestra"] = vecchi["ultimo_totale"]
        vecchi["ultimo_totale"] = None
    elif visti["OSSERVA"]:
        limiti.extend([
            "OSSERVA registra al massimo 12 scatti per finestra e 60 dettagli di visibilità.",
            "I totali si fermano all'ultima finestra. GOLA_MISURA usa un intervallo diverso.",
            "I cambi del vecchio formato non distinguono difetti, sostituzioni o occlusioni.",
        ])
    if not any(g["conteggio"] for g in nuovi.values()):
        limiti.append("Nessun OSS_VIS valido non sintetico. Stabilità visiva non verificabile.")
    if not globale:
        limiti.append("GOLA_MISURA assente o non valida. Nessuna misura globale utilizzabile.")
    dati = (globale or scatti["finestre"] or scatti["conteggio"] or vecchi["conteggio"]
            or cam["fine"] or visti["OSS_VIS"])
    stato = "incompleto" if errori["conteggio"] else "letto" if dati else "nessun_dato"
    return dict(stato=stato, origine="sintetica" if sintetico else "log_da_verificare",
                tag=visti, dettagli=dettagli, scatti_osserva=scatti, gola_misura=globale,
                visibilita_precedente=vecchi, oss_vis=nuovi, oss_vis_sintetici=simulati,
                camminata=cam if visti["CAMMINATA"] else None,
                incompleti=errori, limitazioni=limiti)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--sintetico", action="store_true", help="contrassegna tutta la prova come sintetica")
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8-sig") as file:
            rapporto = analizza(file, args.sintetico)
    except (OSError, UnicodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(rapporto, indent=2))
    return 0 if rapporto["stato"] == "letto" else 1


if __name__ == "__main__":
    raise SystemExit(main())
