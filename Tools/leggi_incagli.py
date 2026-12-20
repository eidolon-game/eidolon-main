"""python -B Tools/leggi_incagli.py partita.log

Un file per partita. Un urto individua un candidato, non dimostra da solo
la causa del blocco. Le tre celle sono posizione, prossimo passo e meta.
Ogni terna indica X,Y,Walk. Distanze in centimetri, tempi in secondi.
"""
import argparse
import json
from pathlib import Path
import re

PREFISSO = re.compile(r"^(?:\[[0-9.:-]+\]\[ *\d+\])?LogTemp: (?:Display: |Warning: )?")
BLOCCO = re.compile(r"\[PARTITA\] \[ *(\d+\.\d)s piano (\d+)\] BLOCCATO a "
                     r"\((-?\d+,-?\d+,-?\d+)\) verso \((-?\d+,-?\d+)\) . (\S+) \[(.*)\]")
CELLA = r"(?:nd|-?\d+,-?\d+,[01])"
DIAG = re.compile(
    r"\[INCAGLIO\] id=(\d+) t=(\d+\.\d) piano=(\d+) "
    r"esito=(senza_direzione|nessuno|sovrapposizione|bloccante) canale=(\d+) "
    r"sonda_cm=(\d+\.\d+) urto_cm=(-?\d+\.\d+) guida=(wp|deviazione|meta) "
    r"passo=\((-?\d+\.\d+,-?\d+\.\d+)\) passo_cm=(\d+\.\d+) meta_cm=(\d+\.\d+) "
    rf"celle=({CELLA}/{CELLA}/{CELLA}) nav=\[(.*)\] aggiorna_s=(-?\d+\.\d+) "
    r"attore=(\S+) uid=(\d+) componente=(\S+) item=(-?\d+) mesh=(\S+) modello=(\S+) normale_z=(-?\d+\.\d+)")


def analizza(righe):
    blocchi = []
    durata = fine = False
    for i, raw in enumerate(righe, 1):
        s = PREFISSO.sub("", raw.rstrip("\r\n").removeprefix("\ufeff"), count=1)
        if s.startswith("[PARTITA] durata "):
            if durata or blocchi or fine:
                raise ValueError(f"Più partite alla riga {i}")
            durata = True
        if s.startswith("[PARTITA] [") and "] FINE:" in s:
            conteggio = re.search(r", blocchi (\d+),", s)
            if fine or not conteggio or int(conteggio[1]) != len(blocchi):
                raise ValueError(f"Conteggio dei blocchi incoerente alla riga {i}")
            fine = True
        if s.startswith("[PARTITA] [") and "] BLOCCATO a " in s:
            m = BLOCCO.fullmatch(s)
            if not m or fine:
                raise ValueError(f"Blocco fuori ordine o illeggibile alla riga {i}")
            blocchi.append(dict(id=len(blocchi)+1, riga=i, t=float(m[1]), piano=int(m[2]),
                                posizione=m[3], meta=m[4], verso=m[5], nav=m[6],
                                esito="diagnosi_assente", causa="incerta"))
        if not s.startswith("[INCAGLIO]"):
            continue
        d = DIAG.fullmatch(s)
        if not d or not blocchi or fine:
            raise ValueError(f"Diagnosi orfana o incompleta alla riga {i}")
        b = blocchi[-1]
        if ("riga_sonda" in b or (int(d[1]), float(d[2]), int(d[3]), d[13]) !=
                (b["id"], b["t"], b["piano"], b["nav"])):
            raise ValueError(f"Diagnosi duplicata o non abbinabile alla riga {i}")
        sonda, urto = float(d[6]), float(d[7])
        contatto = d[4] in ("bloccante", "sovrapposizione")
        if (abs(sonda - min(120, float(d[10]))) > 0.01 or
                (contatto and not 0 <= urto <= sonda) or (not contatto and urto != -1) or
                (d[4] == "senza_direzione" and sonda != 0) or
                (not contatto and (d[15] != "None" or d[16] != "0" or d[17] != "None"))):
            raise ValueError(f"Contatto incoerente alla riga {i}")
        b.update(riga_sonda=i, esito=d[4], canale=int(d[5]), sonda_cm=sonda, urto_cm=urto,
                 guida=d[8], passo=d[9], passo_cm=float(d[10]), meta_cm=float(d[11]),
                 celle=d[12].split("/"), aggiorna_s=float(d[14]), normale_z=float(d[21]))
        if contatto:
            b.update(attore=d[15], uid=int(d[16]), componente=d[17], item=int(d[18]),
                     mesh=d[19], modello=d[20])
            if d[4] == "bloccante" and d[15] != "None" and d[17] != "None":
                b["causa"] = "ostacolo_candidato"
    return dict(fine_osservata=fine, blocchi=blocchi)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    p = parser.parse_args().log
    try:
        with p.open(encoding="utf-8-sig", errors="replace") as f:
            report = analizza(f)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
