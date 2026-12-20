"""Analisi offline OSS_VIS di una camminata conclusa a Soglia, una sola base.
python -B Tools/verifica_occlusioni.py attuale.log [--precedente prima.log]
Conserva gli esiti UE. Le posizioni sono centri arrotondati al centimetro.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

from verifica_osservatore import TAG, analizza, campi


def verifica(ok, msg):
    if not ok:
        raise ValueError(msg)


def distanza(a, b):
    return round(math.dist(a, b) / 100, 3)


def leggi_evento(testo, riga):
    e = campi(testo)
    verifica(e.get("sintetico", "0") == "0", "evento sintetico")
    for k in ("frame", "agente0", "agente1", "vista0", "vista1", "piano"):
        e[k] = int(e[k])
    for k in ("t", "yaw", "pitch", "giro"):
        e[k] = float(e[k])
        verifica(math.isfinite(e[k]), k)
    for k in ("da", "a", "cam"):
        e[k] = list(map(int, e[k].split(",")))
        verifica(len(e[k]) == 3, k)
    verifica(e["piano"] == 0 and e["frame"] > 0 and e["t"] >= 0 and 0 <= e["giro"] <= 180,
             "tempo, camera o piano non valido")
    v = e["vista0"], e["vista1"]
    verifica(set(v) <= {-2, -1, 0, 1}, "codice vista non valido")
    if e["motivo"] == "occlusione":
        verifica(-1 in v and set(v) <= {-1, 0} and e["esito"] == "incerto", "occlusione incoerente")
    elif e["motivo"] == "fuori_quadro":
        verifica(v == (0, 0) and e["esito"] == "atteso", "fuori quadro incoerente")
    if e["esito"] == "sospetto":
        verifica(1 in v, "sospetto senza centro libero")
    if e["tipo"] == "ricambio":
        verifica(e["agente0"] != e["agente1"], "ricambio senza cambio agente")
    if e["tipo"] in ("ricompare", "appare"):
        verifica(v[0] == 0, "origine non nascosta")
    if e["tipo"] in ("sparisce", "distrutto"):
        verifica(v[1] == 0, "destinazione non nascosta")
    e["riga"] = riga
    return e


def continuita(eventi):
    corpi, assegnati, uscite = {}, {}, {}
    varianti = defaultdict(set)
    errori = []
    for e in eventi:
        corpo, riga = e["id"], e["riga"]
        a, b = e["agente0"], e["agente1"]
        prima = corpi.get(corpo)
        e["precedente_corpo"] = prima["riga"] if prima else None
        if prima:
            if (prima["agente1"], prima["modello1"]) != (a, e["modello0"]):
                errori.append([riga, "catena agente o modello interrotta"])
            if prima["frame"] >= e["frame"]:
                errori.append([riga, "corpo duplicato nel frame"])
        if a >= 0:
            varianti[a].add(e["modello0"])
            if assegnati.pop(a, corpo) != corpo:
                errori.append([riga, "uscita da corpo diverso"])
            if a != b:
                uscite[a] = e
        if b >= 0:
            varianti[b].add(e["modello1"])
            if b in assegnati:
                errori.append([riga, "agente gia assegnato"])
            assegnati[b] = corpo
            if a != b and b in uscite:
                u = uscite.pop(b)
                e["rientro"] = dict(da_riga=u["riga"], corpo0=u["id"], modello0=u["modello0"],
                                     altro_modello=u["modello0"] != e["modello1"],
                                     intervallo_s=round(e["t"] - u["t"], 3),
                                     spostamento_m=distanza(u["da"], e["a"]))
        corpi[corpo] = e
    return dict(anomalie=errori, agenti=len(varianti), piu_modelli=sum(len(v)>1 for v in varianti.values()))


def analisi(righe):
    base = analizza(righe)
    verifica(base["stato"] == "letto", str(base["incompleti"]))
    verifica(base["tag"]["OSS_BASE"] == 1 and base["tag"]["OSS_VIS"] > 0
             and base["camminata"] and base["camminata"]["fine"] and base["gola_misura"],
             "servono una sola base, OSS_VIS, FINE e misura")
    eventi, scatti, camere = [], {}, {}
    iniziata = False
    for i, raw in enumerate(righe, 1):
        m = TAG.fullmatch(raw.strip())
        if not m:
            verifica("[OSS_VIS]" not in raw, f"OSS_VIS illeggibile alla riga {i}")
            continue
        tag, testo = m.groups()
        if tag == "OSS_BASE":
            iniziata = True
        if tag == "OSS_SCATTO":
            record = campi(testo)
            scatti[int(record["frame"])] = float(record["ms"])
        if tag != "OSS_VIS":
            continue
        try:
            e = leggi_evento(testo, i)
            f = e["frame"]
            verifica(iniziata and (not eventi or (eventi[-1]["frame"] <= f and eventi[-1]["t"] <= e["t"])),
                     "sequenza temporale non valida")
            cam = (e["cam"], e["yaw"], e["pitch"], e["giro"], e["t"])
            verifica(camere.setdefault(f, cam) == cam, "camera incoerente nello stesso frame")
            eventi.append(e)
        except (KeyError, ValueError) as err:
            raise ValueError(f"riga {i}: {err}") from err
    catene = continuita(eventi)
    occ = [e for e in eventi if e["motivo"] == "occlusione"]
    lati = defaultdict(list)
    for e in occ:
        e["punti_occlusi"] = {}
        for j, nome in enumerate(("da", "a")):
            if e[f"vista{j}"] != -1:
                continue
            p, c = e[nome], e["cam"]
            d = distanza(p[:2], c[:2])
            direzione = math.degrees(math.atan2(p[1]-c[1], p[0]-c[0]))
            angolo = abs((direzione-e["yaw"]+180)%360-180)
            # Riscontro sul centro registrato. CrowdTick usa posizioni e istanti diversi.
            e["punti_occlusi"][nome] = dict(piano_m=d, spazio_m=distanza(p, c),
                scarto_yaw_gradi=round(angolo, 2),
                nel_cono_2d=d<2.5 or math.cos(math.radians(angolo))>.2,
                nella_fascia_2d=(25<d<=45 if j else d>=50))
            lati[nome].append(d)
        e["scatto_stesso_frame"] = e["frame"] in scatti
        e["scatto_ms"] = scatti.get(e["frame"])
    punti = [(e["riga"], p) for e in occ for p in e["punti_occlusi"].values()]
    def rientri(gruppo):
        dati = [e["rientro"] for e in gruppo if "rientro" in e]
        return dict(totale=len(dati), altro_modello=sum(x["altro_modello"] for x in dati))
    rapporto = dict(camminata=base["camminata"], misura=base["gola_misura"],
        righe=len(righe), eventi=len(eventi), esiti={k:base["oss_vis"][k]["conteggio"] for k in base["oss_vis"]},
        continuita=catene, rientri=rientri(eventi),
        sospetti=[e for e in eventi if e["esito"]=="sospetto"],
        altri_incerti=[e for e in eventi if e["esito"]=="incerto" and e["motivo"]!="occlusione"],
        occlusioni=dict(totale=len(occ), per_tipo=Counter(e["tipo"] for e in occ),
            corpi=len({e["id"] for e in occ}), frame=len({e["frame"] for e in occ}),
            senza_precedente=sum(e["precedente_corpo"] is None for e in occ),
            giro_massimo_gradi=max((e["giro"] for e in occ), default=None),
            giro_zero_arrotondato=sum(e["giro"]==0 for e in occ),
            frame_con_scatto=len({e["frame"] for e in occ if e["scatto_stesso_frame"]}),
            righe_fuori_cono=[i for i,p in punti if not p["nel_cono_2d"]],
            righe_fuori_fascia=[i for i,p in punti if not p["nella_fascia_2d"]],
            distanze_orizzontali={k:dict(n=len(v), min_m=min(v), max_m=max(v),
                                        sotto_30_m=sum(x<30 for x in v)) for k,v in lati.items()},
            rientri=rientri(occ)),
        limiti=["Gli eventi non sono una registrazione di tutti i fotogrammi.",
                "Il centro viene verificato dalla camera attuale anche per la posizione precedente.",
                "Nessuna prova dei pixel, dei margini del corpo o dell'identita dell'ostacolo.",
                "Cono e fascia confrontano il centro registrato con le soglie della folla. Non provano quali raggi siano stati eseguiti.",
                "La coincidenza con OSS_SCATTO non stabilisce un nesso causale.",
                "Un agente puo cambiare modello tra due assegnazioni senza un salto visibile.",
                "Il suffisso attore non identifica la persona tra sessioni diverse."],
        dettaglio_occlusioni=occ)
    return rapporto, eventi


def riscontri(prima, adesso):
    # Stesso lato della transizione. Nessuna equivalenza di percorso o fotogramma.
    risultati = []
    for p in prima["sospetti"]:
        for lato in (0,1):
            if p[f"vista{lato}"] != 1:
                continue
            chiave = f"agente{lato}"
            agente = p[chiave]
            candidati = []
            if agente >= 0:
                for e in adesso:
                    if e[chiave] != agente:
                        continue
                    candidati.append(dict(riga=e["riga"], frame=e["frame"], tipo=e["tipo"],
                        vista=e[f"vista{lato}"], esito=e["esito"], modello=e[f"modello{lato}"],
                        distanza_camere_m=distanza(e["cam"], p["cam"]),
                        delta_yaw=round(abs((e["yaw"]-p["yaw"]+180)%360-180),1),
                        delta_pitch=round(abs(e["pitch"]-p["pitch"]),1)))
            risultati.append(dict(precedente=p, lato=lato, agente=agente,
                confrontabile=False, stesso_indice=sorted(candidati,key=lambda x:x["distanza_camere_m"])))
    return risultati


def carica(path):
    raw = path.read_bytes()
    rapporto, eventi = analisi(raw.decode("utf-8-sig").splitlines())
    rapporto.update(file=path.name, sha256=hashlib.sha256(raw).hexdigest())
    return rapporto, eventi


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log",type=Path)
    parser.add_argument("--precedente",type=Path)
    parser.add_argument("--json",type=Path)
    args = parser.parse_args()
    try:
        rapporto, eventi = carica(args.log)
        if args.precedente:
            vecchio, _ = carica(args.precedente)
            rapporto["precedente"] = {k:vecchio[k] for k in ("file","sha256","camminata","esiti","continuita")}
            rapporto["riscontri"] = riscontri(vecchio, eventi)
        testo = json.dumps(rapporto,indent=2,ensure_ascii=False,allow_nan=False)
        if args.json:
            with args.json.open("x", encoding="utf-8") as out:
                out.write(testo+"\n")
        else:
            print(testo)
        return int(bool(rapporto["continuita"]["anomalie"] or
                        (args.precedente and vecchio["continuita"]["anomalie"])))
    except (OSError,ValueError,KeyError) as err:
        print(err,file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
