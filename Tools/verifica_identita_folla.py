"""Verifica offline dei modelli della folla di Soglia per scena OSS_BASE.

python -B Tools/verifica_identita_folla.py registro.log --min-rientri 10
Esito 0 stabile, 1 cambio di modello, 2 dati incoerenti, 3 copertura insufficiente.
Non richiede una camminata conclusa. Non certifica la visibilità sullo schermo.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from verifica_occlusioni import continuita, leggi_evento, verifica
from verifica_osservatore import TAG, campi, evento, numero


def scene(righe, conteggi):
    """OSS_BASE azzera anche un interno sullo stesso piano. Mai unire due basi."""
    corrente = None
    eventi = []
    for riga, raw in enumerate(righe, 1):
        m = TAG.fullmatch(raw.removeprefix("\ufeff").strip())
        if not m:
            verifica("[OSS_VIS]" not in raw and "[OSS_BASE]" not in raw,
                     f"riga {riga}: marcatore illeggibile")
            continue
        tag, testo = m.groups()
        try:
            if tag == "OSS_BASE":
                if corrente is not None:
                    yield corrente, eventi
                dati = campi(testo)
                verifica(dati.get("sintetico", "0") == "0", "base sintetica")
                corrente = (riga, numero(dati, "frame"), int(dati["piano"]))
                eventi = []
                conteggi["scene"] += 1
            elif tag == "OSS_VIS":
                conteggi["eventi"] += 1
                v = evento(testo)
                verifica(v.get("sintetico", "0") == "0", "evento sintetico")
                if corrente is None:
                    conteggi["senza_base"] += 1
                    continue
                _, inizio, piano = corrente
                verifica(int(v["piano"]) == piano, "piano cambiato senza OSS_BASE")
                verifica(v["frame"] >= inizio, "frame precedente alla base")
                if piano != 0:
                    conteggi["fuori_soglia"] += 1
                    continue
                if v["gruppo"] != "personaggio":
                    conteggi["altri_gruppi"] += 1
                    continue
                e = leggi_evento(testo, riga)
                verifica(not eventi or (eventi[-1]["frame"] <= e["frame"] and
                                        eventi[-1]["t"] <= e["t"]), "tempo retrocesso")
                verifica(min(e["agente0"], e["agente1"]) >= -1, "indice non valido")
                verifica("modello0" in e and "modello1" in e, "modello mancante")
                eventi.append(e)
        except (ValueError, KeyError) as err:
            raise ValueError(f"riga {riga}: {err}") from err
    if corrente is not None:
        yield corrente, eventi


def noto(modello):
    return modello.casefold() not in {"none", "null", "-", "name_none"}


def analisi(righe, min_rientri=1):
    """Il limite riguarda solo coppie uscita/rientro con due modelli noti."""
    verifica(min_rientri >= 1, "min_rientri deve essere positivo")
    c = Counter(dict.fromkeys(("scene", "eventi", "senza_base", "fuori_soglia",
                              "altri_gruppi", "senza_indice", "ricambi",
                              "ricambi_con_modello_diverso", "senza_modello"), 0))
    confronti, diretti, anomalie = [], [], []
    for (base, _, _), eventi in scene(righe, c):
        if not eventi:
            continue
        # L'indice -1 sul lato nascosto è normale. Conta solo i lati attivi.
        for e in eventi:
            a, b = e["agente0"], e["agente1"]
            if e["tipo"] in ("appare", "ricompare"):
                a = -1
                senza = b < 0
            elif e["tipo"] in ("sparisce", "distrutto"):
                b = -1
                senza = a < 0
            else:
                senza = a < 0 or b < 0
            e["agente0"], e["agente1"] = a, b
            c["senza_indice"] += int(senza)
            if a >= 0 and b >= 0 and a != b:
                c["ricambi"] += 1
                if noto(e["modello0"]) and noto(e["modello1"]) and e["modello0"] != e["modello1"]:
                    c["ricambi_con_modello_diverso"] += 1

        # Il lettore esistente abbina per agente anche quando cambia il corpo.
        catena = continuita(eventi)
        if catena["anomalie"]:
            anomalie.extend(catena["anomalie"])
            continue  # nessun risultato affidabile per questa scena
        for e in eventi:
            a, b = e["agente0"], e["agente1"]
            if a == b and a >= 0 and e["modello0"] != e["modello1"]:
                if noto(e["modello0"]) and noto(e["modello1"]):
                    diretti.append(dict(base=base, riga=e["riga"], agente=b, corpo=e["id"],
                                        modello0=e["modello0"], modello1=e["modello1"]))
            u = e.get("rientro")
            if not u:
                continue
            if not (noto(u["modello0"]) and noto(e["modello1"])):
                c["senza_modello"] += 1
                continue
            confronti.append(dict(base=base, agente=b, da_riga=u["da_riga"], riga=e["riga"],
                                   corpo0=u["corpo0"], corpo1=e["id"], modello0=u["modello0"],
                                   modello1=e["modello1"], altro_modello=u["altro_modello"],
                                   motivo=e["motivo"], esito=e["esito"]))

    def conta(dati):
        return dict(totale=len(dati), altro_modello=sum(x["altro_modello"] for x in dati))

    rientri = conta(confronti)
    occlusi = conta([x for x in confronti if x["motivo"] == "occlusione"])
    sufficiente = len(confronti) >= min_rientri
    if anomalie:
        codice, stato = 2, "catena_incoerente"
    elif rientri["altro_modello"] or diretti:
        codice, stato = 1, "cambio_modello"
    elif not sufficiente:
        codice, stato = 3, "copertura_insufficiente"
    else:
        codice, stato = 0, "stabile"
    return dict(codice=codice, stato=stato, min_rientri=min_rientri,
                copertura_sufficiente=sufficiente, conteggi=dict(c), rientri=rientri,
                rientri_occlusi=occlusi, cambi_diretti=diretti, anomalie=anomalie,
                confronti=confronti)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--min-rientri", type=int, default=1, help="minimo verificabile, almeno 1")
    parser.add_argument("--dettagli", action="store_true", help="elenca tutte le coppie di righe")
    args = parser.parse_args(argv)
    try:
        with args.log.open(encoding="utf-8-sig") as file:
            risultato = analisi(file, args.min_rientri)
    except (OSError, ValueError, KeyError) as err:
        print(json.dumps(dict(codice=2, stato="errore", errore=str(err))), file=sys.stderr)
        return 2
    if not args.dettagli:
        coppie = risultato.pop("confronti")
        risultato["esempi_cambi"] = [c for c in coppie if c["altro_modello"]][:5]
    print(json.dumps(risultato, indent=2, allow_nan=False))
    return risultato["codice"]


if __name__ == "__main__":
    sys.exit(main())
