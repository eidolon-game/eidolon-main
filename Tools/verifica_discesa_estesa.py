"""Confronta un unico log UE chiuso con la sua traccia di prova, dalla città al piano 2.

python -B Tools/verifica_discesa_estesa.py Saved/Logs/prova.log Saved/Tracce/<id>.txt
0 = riscontro assistito coerente, 1 = dati insufficienti o contraddittori, 2 = errore di lettura.
Non autentica gli originali e non attesta una partita manuale.
"""
import argparse
import json
from pathlib import Path
import re
import tempfile

if __package__:
    from . import leggi_prova_discesa as prima
    from . import verifica_passaggi_piano as passi
else:
    import leggi_prova_discesa as prima
    import verifica_passaggi_piano as passi

RICHIESTI = "salta provadiscesa discesaestesa unattended chiudidiscesa novideo".split()
VIETATI = set("collaudo camminata arena guidata nomostri atelier rileggipartita "
              "girodecine annotastrati registra god godmode invulnerabile teleport "
              "ripresa loadgame exec run".split())
# La prova leggera reale usa ExecCmds per risoluzione, texture e limite dei fotogrammi.
GRAFICA = re.compile(r"(?:scalability|gola\.(?:risoluzione|fpsmax)|t\.maxfps|"
                     r"r\.(?:streaming\.(?:poolsize|mipbias)|skeletalmeshlodbias)|"
                     r"sg\.[a-z]+quality)\s+-?\d+(?:\.\d+)?", re.I)
TEMPO = re.compile(r"^(?:\[[0-9.:-]+\]\[ *[0-9]+\])?")
ESTESA = re.compile(r"\[DISCESA_ESTESA\] id=([0-9a-fA-F]{32}) evento=(avvio|arrivo) piano=([12]) aiuti=1")
SCARTO = re.compile(r"\b(?:ko(?:_\w+)?|morto|morte|invulnerabil\w*|godmode|timeout|"
                    r"teletrasport\w*|(?:ri)?scendo al piano|salto al piano|giro dei biomi|ripresa verificata)\b"
                    r"|\bmorti[ =]+[1-9]|\bvita 0/", re.I)
TAPPE = ("inizio prova", "ingresso 1", "chiave 1", "uscita_giocata 1", "ingresso 2")


class Incoerente(ValueError):
    """Prova leggibile ma insufficiente."""


def controlla_comandi(riga):
    # Non contare come opzioni le parole dentro il nome di un file fra virgolette.
    if riga.count('"') % 2:
        raise Incoerente("Riga di comando troncata.")
    trovati = set()
    for arg in re.findall(r'(?:[^"\s]+|"[^"]*")+', riga.lower()):
        arg = arg.replace('"', '')
        if not arg.startswith(("-", "/")):
            continue
        nome, uguale, valore = arg[1:].partition("=")
        if nome in RICHIESTI:
            if uguale or nome in trovati:
                raise Incoerente(f"Parametro ambiguo -{nome}.")
            trovati.add(nome)
        elif nome in VIETATI or nome.startswith(("partita", "prova", "foto")):
            raise Incoerente(f"Modalità incompatibile -{nome}.")
        elif nome == "execcmds" and not all(GRAFICA.fullmatch(c.strip()) for c in valore.split(",")):
            raise Incoerente("ExecCmds estraneo al profilo grafico di prova.")
    mancanti = ["-" + k for k in RICHIESTI if k not in trovati]
    if mancanti:
        raise Incoerente("Comando incompleto, manca " + " ".join(mancanti))


def controlla_log(log, ident, righe):
    # L'azione in città precede la conferma di GolaPassoPiano. Il controllo
    # dell'appoggio avviene solo dopo il ritorno di EnterFloor.
    ordine = ("apertura", "comando", "soglia_assistita", "interazione", "ingresso",
              "piano1", "stabile", "avvio", "chiave", "uscita", "arrivo", "uscita_ue", "chiusura")
    accesso = None
    generati = set()
    durata = fine = False
    secondi = -1

    def segna(tappa):
        attesa = ordine[len(righe)] if len(righe) < len(ordine) else "fine file"
        if tappa != attesa:
            raise Incoerente(f"Riga {n}, atteso {attesa}, trovato {tappa}.")
        righe[tappa] = n

    with log.open(encoding="utf-8-sig", errors="replace", newline="") as stream:
        for n, raw in enumerate(stream, 1):
            if "chiusura" in righe:
                raise Incoerente(f"Riga {n}, dati dopo la chiusura del log.")
            if not raw.endswith("\n") or "\x00" in raw or "\ufeff" in raw:
                raise Incoerente(f"Riga {n}, log troncato o concatenato.")
            r = TEMPO.sub("", raw.removesuffix("\n").removesuffix("\r"))
            s = re.sub(r"^LogTemp: (?:Display: |Warning: )?", "", r)
            if re.fullmatch(r"Log file open, \S+ \S+", r):
                segna("apertura")
            elif r.startswith("LogInit: Command Line: "):
                segna("comando")
                controlla_comandi(r.removeprefix("LogInit: Command Line: "))
            elif r == "LogExit: Exiting.":
                segna("uscita_ue")
            elif re.fullmatch(r"Log file closed, \S+ \S+", r):
                segna("chiusura")
            elif r.startswith(("Log file open", "Log file closed", "LogInit: Command Line:")):
                raise Incoerente(f"Riga {n}, intestazione o chiusura incompleta.")
            elif any(x in r for x in ("Fatal error:", "LowLevelFatalError", "Assertion failed:",
                                      "[RIPRESA]", "[TRACCIA_GOLA]", "[TEST]")):
                raise Incoerente(f"Riga {n}, errore, anomalia o altra prova.")
            elif s.startswith("[ANOMALIA]"):
                # La sentinella sposta il giocatore solo se ha posizioni sicure.
                # Per una spinta a vuoto lo fa a 10 s (tempo stampato arrotondato).
                copie = re.search(r" ultima sicura \([^)]+\) su (\d+)$", s)
                fermo = re.search(r" fermo (\d+\.\d)s ", s)
                breve = ("bloccato (spinge ma non si muove)" in s and fermo and float(fermo[1]) < 10)
                if not copie or (int(copie[1]) and not breve):
                    raise Incoerente(f"Riga {n}, possibile riposizionamento della sentinella.")
            elif "[DISCESA]" in s:
                # leggi() convalida anche ID, coordinate, input, tempi e tappe intermedie.
                m = prima.RECORD.fullmatch(s.encode())
                if not m or m[4].startswith(b"ko_"):
                    raise Incoerente(f"Riga {n}, discesa KO o illeggibile.")
                evento = m[4].decode()
                if evento in ("gabbia", "argano"):
                    segna("interazione")
                    accesso = evento
                elif evento in ("soglia_assistita", "piano1", "stabile"):
                    segna(evento)
            elif "[PASSO_PIANO]" in s:
                m = passi.PASSO.fullmatch(s)
                if not m or m[1].lower() != ident or m[3] != "1":
                    raise Incoerente(f"Riga {n}, PASSO_PIANO con formato, ID o aiuti errati.")
                chiave = (m[2], m[4], m[5], m[6])
                tappa = {("1", "0", "1", accesso): "ingresso",
                         ("2", "1", "1", "chiave"): "chiave",
                         ("3", "1", "2", "uscita"): "uscita"}.get(chiave)
                if not tappa:
                    raise Incoerente(f"Riga {n}, ordine, piano o via incompatibile.")
                segna(tappa)
            elif "[DISCESA_ESTESA]" in s:
                m = ESTESA.fullmatch(s)
                if not m or m[1].lower() != ident or m[3] != ("1" if m[2] == "avvio" else "2"):
                    raise Incoerente(f"Riga {n}, DISCESA_ESTESA KO o incoerente.")
                segna(m[2])
            elif "[PARTITA]" in s:
                if "avvio" not in righe or "uscita_ue" in righe or fine or SCARTO.search(s):
                    raise Incoerente(f"Riga {n}, partita interrotta, assistenza extra o altra partenza.")
                corpo = s.removeprefix("[PARTITA] ")
                if parametri := passi.PARAMETRI.fullmatch(corpo):
                    if durata or secondi >= 0 or parametri[2] != "1":
                        raise Incoerente(f"Riga {n}, avvio automatico duplicato o fuori piano.")
                    durata = True
                elif nota := passi.NOTA.fullmatch(corpo):
                    if float(nota[1]) < secondi or nota[2] != ("2" if "uscita" in righe else "1"):
                        raise Incoerente(f"Riga {n}, tempo o piano incompatibile.")
                    secondi = float(nota[1])
                    if nota[2] == "1" and (vita := passi.VITA.fullmatch(nota[3])):
                        if int(vita[1]) != int("chiave" in righe):
                            raise Incoerente(f"Riga {n}, possesso della chiave incoerente.")
                    if nota[3].startswith("FINE"):
                        esito = passi.FINE.fullmatch(nota[3])
                        if not esito or esito[1] != "2" or esito[2] != "0":
                            raise Incoerente(f"Riga {n}, fine partita incompatibile.")
                        fine = True
                else:
                    raise Incoerente(f"Riga {n}, nota di partita illeggibile.")
            elif m := re.match(r"\[Gola\] piano (\d+): ", s):
                piano = m[1]
                finestra = (("interazione" in righe and "ingresso" not in righe) if piano == "1"
                            else ("chiave" in righe and "uscita" not in righe and piano == "2"))
                if not finestra or piano in generati:
                    raise Incoerente(f"Riga {n}, generazione del piano {piano} inattesa.")
                generati.add(piano)
            elif s.startswith("[PERF] ") and (m := passi.PERF.search(s)):
                # Durante EnterFloor il campione può anticipare PASSO_PIANO.
                consentiti = ({2} if "uscita" in righe else {1, 2} if "chiave" in righe
                              else {1} if "ingresso" in righe else {0, 1} if accesso else {0})
                if int(m[2] or 0) not in consentiti:
                    raise Incoerente(f"Riga {n}, posizione incompatibile con la discesa.")
    if len(righe) != len(ordine):
        raise Incoerente("Manca " + ordine[len(righe)] + ".")
    return accesso


def firma(p):
    stat = p.stat()
    return stat.st_ino, stat.st_mtime_ns, stat.st_size


def verifica(log, traccia):
    righe = {}
    esito = dict(assistita_coerente=False, partita_manuale_verificata=False,
                 provenienza_verificata=False, righe_log=righe)
    log = Path(log)
    traccia = prima.collauda_percorso.scegli(traccia)
    ident = traccia.stem.lower()
    esito["id"] = ident
    prima_lettura = firma(log), firma(traccia)
    try:
        accesso = controlla_log(log, ident, righe)
        t = prima.collauda_percorso.collauda(traccia)
        if errore := t["prima_anomalia"]:
            raise Incoerente(f"Traccia, riga {errore['riga']}, {errore['motivo']}")
        if (t["avvio"] != "prova" or t["prima_assistenza"] != 2 or t["aiuti"] != 1
                or not t["ultima_tappa"] or t["ultima_tappa"]["riga"] != len(TAPPE)):
            raise Incoerente("Attesi cinque eventi da inizio prova a ingresso 2 con un solo aiuto.")
        dati = traccia.read_bytes().splitlines(keepends=True)
        for i, (raw, evento) in enumerate(zip(dati, TAPPE, strict=True), 1):
            if not raw.endswith(f" aiuti={int(i > 1)} evento={evento}\n".encode()):
                raise Incoerente(f"Traccia, riga {i}, atteso {evento}.")
        # Il lettore esistente esige esattamente due record. Dopo la verifica
        # integrale gli passiamo solo i primi due byte per byte, senza riscrivere gli originali.
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as tmp:
            prefisso = Path(tmp) / "Saved" / "Tracce" / traccia.name
            prefisso.parent.mkdir(parents=True)
            prefisso.write_bytes(b"".join(dati[:2]))
            iniziale = prima.leggi(log, prefisso)
        if not iniziale["assistita_coerente"]:
            raise Incoerente("Prima discesa, " + iniziale["motivo"])
        if prima_lettura != (firma(log), firma(traccia)):
            raise Incoerente("File cambiati durante la lettura.")
    except Incoerente as exc:
        return dict(esito, motivo=str(exc))
    return dict(esito, assistita_coerente=True, accesso=accesso, aiuti=1, piano=2,
                motivo="Prima discesa, chiave e scala coerenti nella stessa prova assistita.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("traccia", type=Path)
    args = parser.parse_args(argv)
    try:
        risultato = verifica(args.log, args.traccia)
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps(dict(assistita_coerente=False, partita_manuale_verificata=False,
                              provenienza_verificata=False, motivo=str(exc))))
        return 2
    print(json.dumps(risultato, indent=2))
    return 0 if risultato["assistita_coerente"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
