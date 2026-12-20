"""Confronta il log di un'esecuzione -salta -provadiscesa con la relativa traccia.

python -B Tools/leggi_prova_discesa.py Saved/Logs/prova.log Saved/Tracce/<id>.txt
0 = prima discesa assistita coerente, 1 = riscontro insufficiente, 2 = errore di lettura.
Per una partita manuale si usa collauda_percorso.py. Qui non si certificano partite.
"""
import argparse
import json
from math import hypot
from pathlib import Path
import re

if __package__:
    from . import collauda_percorso
else:
    import collauda_percorso

MARCA = b"[DISCESA]"
RECORD = re.compile(
    rb"(?:\[[0-9.:-]+\]\[ *[0-9]+\])?(?:LogTemp: (?:Display: )?)?"
    rb"\[DISCESA\] id=([A-Fa-f0-9]{32}) n=([0-9]+) ms=([0-9]+) evento=([a-z0-9_]+) "
    rb"p=(-?[0-9]+) x=(-?[0-9]+) y=(-?[0-9]+) z=(-?[0-9]+) "
    rb"mosse=([0-9]+) cm=([0-9]+) tasti=([0-9]+) usi=([0-9]+) d=([0-9]+)")
COMUNI = ("soglia_assistita", "porta_gilda", "gilda", "orwen", "iscritto",
          "esci_gilda", "piazza", "porta_casa", "casa", "taglio", "mescola",
          "fuoco", "promessa", "esci_casa", "ritorno")
MOLO = COMUNI + ("pontile", "verricello", "gabbia", "piano1", "stabile")
ARGANO = COMUNI + ("argano", "piano1", "stabile")
USI = {"porta_gilda", "orwen", "esci_gilda", "porta_casa", "esci_casa", "gabbia", "argano"}
TAPPE_A_PIEDI = {"porta_gilda", "orwen", "esci_gilda", "porta_casa", "pontile",
                 "verricello", "gabbia", "argano"}


def leggi(log, traccia):
    t = collauda_percorso.collauda(traccia)
    esito = dict(id=t["id_file"], avvio=t["avvio"], aiuti=t["aiuti"],
                 modalita=t["modalita"], ripresa=t["ripresa"], ultima=None,
                 assistita_coerente=False, partita_manuale_verificata=False,
                 provenienza_verificata=False)

    def ko(motivo):
        return dict(esito, motivo=motivo)

    if t["prima_anomalia"]:
        return ko(t["prima_anomalia"]["motivo"])
    if t["avvio"] != "prova":
        return ko("Non è una prova automatizzata. Verificare la sessione con collauda_percorso.")
    ultima = t["ultima_tappa"]
    log = Path(log)
    prima = log.stat()
    percorsi = [MOLO, ARGANO]
    n = usi = ms = mosse = cm = tasti = 0
    with log.open("rb") as f:
        for numero, raw in enumerate(f, 1):
            if MARCA not in raw:
                continue
            esito["riga"] = numero
            m = RECORD.fullmatch(raw.removeprefix(b"\xef\xbb\xbf").removesuffix(b"\n").removesuffix(b"\r"))
            if not m or not raw.endswith(b"\n") or len(raw) > 512:
                return ko("Riga di prova estranea o troncata.")
            if m[1].decode().lower() != t["id_file"].lower() or int(m[2]) != n+1:
                return ko("ID o sequenza incoerente. Separare i tentativi.")
            evento = m[4].decode()
            tempo = int(m[3])
            piano, x, y, z, passi, metri_cm, tocchi, azioni, distanza = map(int, m.groups()[4:])
            if evento.startswith("ko_"):
                return ko(f"{evento} a ({x},{y},{z})")
            attesi = {p[n] for p in percorsi if n < len(p)}
            if evento not in attesi:
                return ko("Atteso " + " oppure ".join(sorted(attesi)) if attesi else "Dati dopo la chiusura.")
            percorsi = [p for p in percorsi if n < len(p) and p[n] == evento]
            if n == 0:
                if any((tempo, passi, metri_cm, tocchi)) or hypot(x, y+200) > 151:
                    return ko("Partenza fuori dalla piazza o contatori iniziali non azzerati.")
            elif (tempo <= ms or tempo > 240000 or passi < mosse or metri_cm < cm or tocchi < tasti
                  or metri_cm > 0.8*tempo + 100):
                return ko("Tempo o movimento incoerente.")
            if piano != int(evento in ("piano1", "stabile")):
                return ko("Piano inatteso.")
            usi += int(evento in USI)
            distanza_valida = 0 < distanza <= 327 if evento in USI else distanza == 0
            if azioni != usi or not distanza_valida:
                return ko("Interazione assente, remota o aggiunta.")
            if evento in TAPPE_A_PIEDI:
                px, py, _ = esito["posizione"]
                if passi <= mosse or metri_cm <= cm or metri_cm - cm + 140 < 0.75 * hypot(x-px, y-py):
                    return ko("Mancano comandi di movimento con avanzamento.")
            if evento in ("iscritto", "mescola", "fuoco", "promessa") and tocchi <= tasti:
                return ko("Mancano i comandi del dialogo o della cucina.")
            if evento == "mescola" and tocchi - tasti < 5:
                return ko("Tagli insufficienti.")
            if evento == "pontile" and hypot(x, y-4750) > 86:
                return ko("Passaggio sul pontile assente.")
            if evento == "verricello" and hypot(x-158, y-6960) > 15:
                return ko("Aggiramento del verricello assente.")
            if evento in ("gabbia", "argano"):
                if abs(hypot(x, y-(7360 if evento == "gabbia" else 4100))-distanza) > 32:
                    return ko("Posizione di discesa incoerente.")
                esito["accesso"] = evento
            if evento == "stabile":
                px, py, _ = esito["posizione"]
                if (tempo - ms < 999 or passi != mosse or metri_cm != cm or tocchi != tasti
                        or hypot(x-px, y-py) > 402):
                    return ko("Manca un secondo di appoggio senza nuovi comandi.")
            n += 1
            ms, mosse, cm, tasti = tempo, passi, metri_cm, tocchi
            esito.update(ultima=evento, posizione=[x, y, z], ms=ms, cm=cm, mosse=mosse, tasti=tasti, usi=usi)
    dopo = log.stat()
    if (prima.st_ino, prima.st_mtime_ns, prima.st_size) != (dopo.st_ino, dopo.st_mtime_ns, dopo.st_size):
        return ko("Log cambiato durante la lettura.")
    if esito["ultima"] != "stabile":
        return ko("Manca " + " oppure ".join(sorted({p[n] for p in percorsi})))
    if not ultima or (ultima["riga"], ultima["evento"]) != (2, "ingresso 1"):
        return ko("Serve la traccia del solo primo ingresso.")
    if t["aiuti"] != 1 or t["prima_assistenza"] != 2:
        return ko("Occorre un solo aiuto registrato all'ingresso.")
    return dict(esito, assistita_coerente=True, motivo="Prima discesa assistita coerente con la traccia.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("traccia", type=Path)
    args = parser.parse_args(argv)
    try:
        risultato = leggi(args.log, args.traccia)
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps(dict(assistita_coerente=False, partita_manuale_verificata=False, motivo=str(exc))))
        return 2
    print(json.dumps(risultato, indent=2))
    return 0 if risultato["assistita_coerente"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
