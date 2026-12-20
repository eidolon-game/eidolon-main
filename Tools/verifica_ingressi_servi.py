"""Confronta proposte, corpi dei servi e prime osservazioni di un solo registro."""
import argparse
import math
import re
from pathlib import Path


def controlla(righe):
    proposte, corpi, visti = {}, {}, {}
    ultimo = -1
    for riga in righe:
        if re.search(r"Fatal error:|Assertion failed:|Unhandled Exception|LowLevelFatalError", riga, re.I):
            raise ValueError("Arresto durante la prova")
        m = re.search(r"\[(VARCHI|SERVO|OSS_VIS)\] (.*)", riga)
        if not m:
            continue
        tag, testo = m.groups()
        campi = dict(re.findall(r"(\w+)=([^\s]+)", testo))
        if tag == "VARCHI" and "richiesti" in campi:
            continue
        frame = int(campi["frame"])
        if frame < ultimo:
            raise ValueError("Ordine dei frame incoerente")
        ultimo = frame
        if tag == "OSS_VIS":
            attore = campi["id"]
            if attore not in corpi:
                continue
            if attore not in visti:
                if (campi["tipo"] != "appare" or campi["gruppo"] != "nemico" or
                        campi["vista1"] != "0" or campi["motivo"] != "fuori_quadro" or
                        campi["esito"] != "atteso" or campi["piano"] != "0" or
                        frame-corpi[attore][0] not in (0, 1, 2)):
                    raise ValueError(f"{attore} al frame {frame}, comparsa in vista o non dimostrata")
                visti[attore] = frame
            elif campi["esito"] == "sospetto" or campi["tipo"] == "appare":
                raise ValueError(f"{attore} al frame {frame}, {campi['tipo']}")
            continue

        casa = int(campi["casa"])
        posizione = tuple(float(campi[asse]) for asse in "xyz")
        if casa not in (0, 1) or not all(map(math.isfinite, posizione)):
            raise ValueError("Origine o posizione non valida")
        chiave = (frame, casa, posizione)
        if tag == "VARCHI":
            distanza = float(campi["distanza_cm"])
            margine = float(campi["margine_cm"])
            if (chiave in proposte or campi["via"] not in ("0", "1") or not math.isfinite(margine) or margine <= 0. or
                    not math.isfinite(distanza) or not (distanza >= 1000 if casa else 1300 <= distanza <= 2000)):
                raise ValueError(f"Varco non valido al frame {frame}")
            proposte[chiave] = int(campi["via"])
        elif tag == "SERVO":
            attore = campi["id"]
            if chiave not in proposte or attore in corpi:
                raise ValueError(f"Identità o origine incoerente di {attore} al frame {frame}")
            if not (0 <= float(campi["scarto_cm"]) <= .1 and -1 <= float(campi["aria_cm"]) <= 5):
                raise ValueError(f"{attore} al frame {frame}, appoggio non verificato")
            corpi[attore] = (frame, casa, proposte.pop(chiave))
    if not corpi:
        raise ValueError("Nessuna creazione verificabile")
    mancanti = sorted(corpi.keys() - visti.keys())
    if mancanti:
        raise ValueError("Manca OSS_VIS per " + ", ".join(mancanti[:10]))
    return dict(ingressi=len(visti), casa=sum(v[1] for v in corpi.values()),
                navigazione=sum(v[2] for v in corpi.values()), proposte_scartate=len(proposte))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registro", type=Path, help="Singolo log di una partita con -osserva")
    args = parser.parse_args()
    try:
        with args.registro.open(encoding="utf-8-sig", errors="replace") as f:
            risultato = controlla(f)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Verifica insufficiente. {exc}\n")
    print("Servi creati e osservati fuori quadro, appoggio della capsula verificato.")
    print(" ".join(f"{k}={v}" for k, v in risultato.items()))
