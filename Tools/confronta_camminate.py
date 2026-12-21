"""Confronta due log UE integrali di -camminata. Non avvia il gioco."""
import argparse
from dataclasses import dataclass, field
import json
from math import dist
from pathlib import Path
import re

GILDA = "porta della Gilda"
ORLO = "orlo della Gola (dalla Gilda)"
FALO = "di nuovo in piazza (falò)"
TAPPE = (ORLO, "piacere", "emporio", "porta_0", "castello", FALO)
METE = {ORLO: (0, 4150), FALO: (0, -750)}
RAGGIO_CM = 280  # stessa scala del controllo di arrivo di PartitaTick
PREFIX = re.compile(r"^\[[0-9.:-]+\]\[ *[0-9]+\]")
EVENTO = re.compile(r"(?:LogTemp: (?:Warning: |Display: )?)?\[(CAMMINATA|GOLA_MOLO|GOLA_MISURA)\]\s*(.*)")
INIZIO = re.compile(r"([0-9]{1,2}) tappe, parto da \((-?[0-9]{1,8}),(-?[0-9]{1,8})\)")
PUNTO = re.compile(r"verso (.+?): sono a \((-?[0-9]{1,8}),(-?[0-9]{1,8})\), mancano ([0-9]{1,6}) m")
ARRIVO = re.compile(r"ARRIVATO a (.+) in ([0-9]{1,3}) s")
FINE = re.compile(r"FINE: tappe raggiunte ([0-9]{1,2}) su ([0-9]{1,2}), blocchi ([0-9]{1,5}), "
                  r"saltate ([0-9]{1,2}), pendenti ([0-9]{1,2})")
MISURA = re.compile(r"frame=([0-9]{1,9}) durata=([0-9]{1,6}\.[0-9])s fps=([0-9]{1,5}\.[0-9]{2}) "
                    r"p50=([0-9]{1,7}\.[0-9]{2})ms p95=([0-9]{1,7}\.[0-9]{2})ms "
                    r"p99=([0-9]{1,7}\.[0-9]{2})ms oltre50=([0-9]{1,9})")
FOTO = re.compile(r"\[OSS_FOTO\]|Tracing Screenshot|Screenshot saved|HighResShot|\[FOTO\]|\[CLIP\]|"
                  r"\[CAMMINATA\]\s*foto:|camminata_[0-9]+_\w+\.png", re.I)
GUASTO = re.compile(r"Fatal error:|Unhandled Exception|Assertion failed:|LogWindows: Error:|"
                    r"\[ANOMALIA\]|\[PARTITA\]|\[COLLAUDO\]", re.I)


@dataclass
class Prova:
    sessione: str = ""
    motore: str = ""
    hardware: list = field(default_factory=list)
    opzioni: tuple = ()
    limite: int = 0
    partenza: tuple = ()
    tappe: tuple = ()
    arrivi: list = field(default_factory=list)
    saltate: list = field(default_factory=list)
    punti: list = field(default_factory=list)
    corte: list = field(default_factory=list)
    misura: dict = field(default_factory=dict)
    foto: int = 0
    scaduta: bool = False
    fine: bool = False
    molo: bool = False
    errori: dict = field(default_factory=dict)
    avvisi: dict = field(default_factory=dict)

    def sintesi(self):
        return dict(sessione=self.sessione, motore=self.motore, hardware=self.hardware,
                    limite_s=self.limite, partenza_cm=self.partenza, tappe=self.tappe,
                    arrivi_s=self.arrivi, saltate=self.saltate, corte=self.corte,
                    scaduta=self.scaduta, campioni=len(self.punti), prima_foto=self.foto,
                    misura=self.misura, errori=self.errori, avvisi=self.avvisi)


def parametri(p, comando, prestazioni, n):
    # Si ignora solo il percorso del log. Anche gli ExecCmds devono coincidere.
    tokens = re.findall(r'(?:[^\s"]+|"[^"]*")+', comando)
    p.opzioni = tuple(t for t in tokens if not t.lower().startswith(("-log=", "-abslog=")))
    flags = [t.lower() for t in p.opzioni]
    if (comando.count('"') % 2 or "/game/lagola/maps/gola" not in flags
            or flags.count("-camminata") != 1 or "-game" not in flags):
        p.errori["avvio camminata o mappa non confermati"] = n
    if any(t.startswith(("-foto", "-clip", "-partita", "-collaudo", "-arena",
                         "-annotastrati", "-registra", "-nullrhi")) for t in flags):
        p.errori["altra modalità attiva"] = n
    valori = [t for t in flags if t.startswith("-camminatasec")]
    if not valori and not prestazioni:
        p.limite = 1000
    elif len(valori) == 1 and re.fullmatch(r"-camminatasec=[0-9]{1,4}", valori[0]):
        p.limite = int(valori[0].split("=")[1])
    if not 30 <= p.limite <= 1000:
        p.errori["limite assente, ambiguo o fuori intervallo"] = n
    if prestazioni and not {"-senzafoto", "-novideo"}.issubset(flags):
        p.errori["servono -senzafoto e -novideo"] = n
    for chiave in ("resx", "resy"):
        valori = [t for t in flags if t.startswith("-" + chiave + "=")]
        if len(valori) != 1 or not re.fullmatch(r"-res[xy]=[1-9][0-9]{0,4}", valori[0]):
            p.errori["risoluzione ambigua"] = n
    if sum(t in ("-dx12", "-d3d12", "-dx11", "-d3d11") for t in flags) != 1:
        p.errori["API grafica ambigua"] = n
    if sum(t.startswith("-execcmds=") for t in flags) != 1:
        p.errori["profilo grafico assente o ambiguo"] = n


def evento(p, tipo, s, n):
    indice = len(p.arrivi) + len(p.saltate)
    if p.fine:
        p.errori.setdefault("eventi dopo FINE", n)
    elif tipo == "GOLA_MOLO":
        if p.molo or p.partenza or s != "lati=2 centro=1":
            p.errori["controllo molo incoerente"] = n
        p.molo = True
    elif tipo == "GOLA_MISURA":
        m = MISURA.fullmatch(s)
        if p.misura or not p.partenza or p.scaduta or not m:
            p.errori["misura duplicata, fuori ordine o illeggibile"] = n
            return
        frame, lenti = int(m[1]), int(m[7])
        durata, fps, p50, p95, p99 = map(float, m.groups()[1:6])
        # Durata arrotondata al decimo, fps al centesimo. Il tempo reale
        # della misura non coincide con il timer di gioco della camminata.
        if (not 0 <= lenti <= frame or min(frame, durata, fps) <= 0
                or not 0 < p50 <= p95 <= p99
                or abs(frame - durata * fps) > .05 * fps + .005 * durata + .001):
            p.errori["misura impossibile"] = n
            return
        # A 50.00 ms l'arrotondamento non distingue i due lati della soglia.
        for percentile, ms in ((50, p50), (95, p95), (99, p99)):
            indice_ms = (frame - 1) * percentile // 100
            if (ms > 50 and indice_ms < frame-lenti) or (ms < 50 and indice_ms >= frame-lenti):
                p.errori["percentili incompatibili con oltre50"] = n
        p.misura = dict(frame=frame, durata_s=durata, fps=fps, p50_ms=p50,
                        p95_ms=p95, p99_ms=p99, oltre50=lenti, oltre50_pct=100*lenti/frame)
    elif m := INIZIO.fullmatch(s):
        if p.partenza or int(m[1]) not in (6, 7):
            p.errori["partenza ripetuta o itinerario incompleto"] = n
            return
        p.partenza = (int(m[2]), int(m[3]))
        p.tappe = TAPPE if m[1] == "6" else (GILDA,) + TAPPE
    elif not p.partenza:
        p.errori.setdefault("manca la partenza", n)
    elif s.startswith("FINE:"):
        p.fine = True
        tot, fatti = len(p.tappe), len(p.arrivi)
        m = FINE.fullmatch(s)
        if not m or tuple(map(int, m.groups())) != (fatti, tot, 0, len(p.saltate), tot-indice):
            p.errori["riepilogo incoerente, blocchi o tappe saltate"] = n
        if p.scaduta != (indice < tot):
            p.errori["limite e tappe non concordano"] = n
        if p.limite and max(sum(p.arrivi) - fatti*.5, (len(p.punti)-1)*10) > p.limite:
            p.errori["tragitto oltre il limite dichiarato"] = n
    elif s == "Limite di tempo raggiunto, percorso parziale":
        if p.scaduta:
            p.errori["limite ripetuto"] = n
        p.scaduta = True
    elif p.misura or p.scaduta or indice == len(p.tappe):
        p.errori.setdefault("movimento dopo la fine del tragitto", n)
    else:
        meta = p.tappe[indice]
        if m := PUNTO.fullmatch(s):
            xy = int(m[2]), int(m[3])
            metri = int(m[4])
            if m[1] != meta:
                p.errori.setdefault("campione verso tappa inattesa", n)
            if meta in METE and abs(dist(xy, METE[meta]) - 100*metri) > 51:
                p.errori.setdefault("coordinate e distanza incompatibili", n)
            if not p.punti and dist(xy, p.partenza) > RAGGIO_CM:
                p.errori["primo campione lontano dalla partenza"] = n
            p.punti.append((indice, xy, metri, n))
        elif m := re.fullmatch(r"Porta della Corte, passaggio ([123])/3 a \((-?[0-9]{1,8}),(-?[0-9]{1,8})\)", s):
            if meta != FALO or int(m[1]) != len(p.corte) + 1:
                p.errori.setdefault("passaggio della Corte fuori ordine", n)
            else:
                p.corte.append((int(m[2]), int(m[3])))
        elif m := ARRIVO.fullmatch(s):
            if p.corte and len(p.corte) != 3:
                p.errori.setdefault("ritorno dalla Corte incompleto", n)
            if m[1] != meta or int(m[2]) > 150:
                p.errori.setdefault("arrivo fuori ordine o oltre limite", n)
            if not p.punti or p.punti[-1][0] != indice:
                p.errori.setdefault("tappa senza coordinate", n)
            p.arrivi.append(int(m[2]))
        elif s.startswith("NON ARRIVO"):
            p.errori.setdefault("tappa saltata", n)
            p.saltate.append(meta)
        elif s.startswith(("BLOCCATO DAVVERO", "ritorno ciclico")):
            p.errori.setdefault("blocco o ritorno ciclico", n)
        elif s.startswith(("ostacolo verso ", "percorso PARZIALE verso ")):
            if not s.startswith(("ostacolo verso " + meta + " a (",
                                 "percorso PARZIALE verso " + meta + " (")):
                p.errori.setdefault("deviazione su tappa diversa", n)
            p.avvisi.setdefault("ostacolo o navigazione parziale", n)
        elif not s.startswith(("foto:", "varco via ", "nessun varco verificato")):
            p.errori.setdefault("evento camminata sconosciuto", n)


def leggi(righe, prestazioni=True):
    p = Prova()
    aperto = chiuso = False
    for n, raw in enumerate(righe, 1):
        s = PREFIX.sub("", raw.strip().removeprefix("\ufeff"))
        if GUASTO.search(s):
            p.errori.setdefault("anomalia, errore o sessione mista", n)
        if not p.foto and FOTO.search(s):
            p.foto = n
        if s.startswith("Log file open,"):
            if aperto:
                p.errori["più avvii"] = n
            aperto = True
        elif s.startswith("Log file closed,"):
            if not p.fine or chiuso:
                p.errori["chiusura fuori ordine"] = n
            chiuso = True
        elif m := re.fullmatch(r"Session CrashGUID >\s+(UECC-\S+-[0-9A-Fa-f]{32})", s):
            if p.sessione:
                p.errori["sessione duplicata"] = n
            p.sessione = m[1].lower()
        elif s.startswith("LogInit: Build: "):
            if p.motore:
                p.errori["motore duplicato"] = n
            p.motore = s.removeprefix("LogInit: Build: ")
        elif re.match(r"LogInit: OS: |LogRHI:\s+(?:Name|Driver Version): ", s):
            p.hardware.append(s)
        elif s.startswith("LogInit: Command Line:"):
            if p.opzioni or p.partenza:
                p.errori["avvio duplicato o tardivo"] = n
            parametri(p, s.split("Command Line:", 1)[1], prestazioni, n)
        elif m := EVENTO.fullmatch(s):
            if not aperto or chiuso:
                p.errori.setdefault("evento fuori sessione", n)
            evento(p, m[1], m[2], n)
    if not all((aperto, chiuso, p.sessione, p.motore, p.opzioni, p.partenza, p.fine, p.molo)):
        p.errori["registro UE incompleto"] = None
    if prestazioni and (not p.misura or p.foto):
        p.errori["misura assente o foto rilevata"] = p.foto or None
    if prestazioni and not any(re.match(r"LogRHI:\s+Name: ", s) for s in p.hardware):
        p.errori["scheda grafica non identificata"] = None
    indice = len(p.arrivi) + len(p.saltate)
    if not p.arrivi or (p.scaduta and (not p.punti or p.punti[-1][0] != indice)):
        p.errori["tragitto insufficiente o meta pendente senza coordinate"] = None
    return p


def confronta(prima, dopo, prestazioni=True, tratto=False):
    a, b = leggi(prima, prestazioni), leggi(dopo, prestazioni)
    motivi = []
    for nome, p in (("prima", a), ("dopo", b)):
        if p.errori:
            motivi.append(f"{nome}: " + ", ".join(p.errori))
    if a.sessione == b.sessione:
        motivi.append("sessioni non distinte")
    if a.motore != b.motore or a.opzioni != b.opzioni:
        motivi.append("motore o parametri diversi")
    if a.hardware != b.hardware:
        motivi.append("sistema, scheda o driver diversi")
    if a.limite != b.limite:
        motivi.append("limiti diversi")
    if a.scaduta != b.scaduta or a.scaduta != tratto:
        motivi.append("richiesti due tratti a tempo" if tratto else "richiesti due giri completi")
    if a.tappe != b.tappe or len(a.arrivi) != len(b.arrivi):
        motivi.append("tappe diverse")
    if a.partenza and b.partenza and dist(a.partenza, b.partenza) > RAGGIO_CM:
        motivi.append("partenze diverse")
    massimo = 0.
    if len(a.corte) != len(b.corte) or any(dist(x, y) > RAGGIO_CM for x, y in zip(a.corte, b.corte)):
        motivi.append("passaggi della Corte diversi")
    if len(a.punti) != len(b.punti):
        motivi.append("numero di campioni diverso")
    for (ia, xa, ma, na), (ib, xb, mb, nb) in zip(a.punti, b.punti):
        scarto = dist(xa, xb)
        massimo = max(massimo, scarto)
        if ia != ib or scarto > RAGGIO_CM or abs(ma-mb)*100 > RAGGIO_CM + 100:
            motivi.append(f"prima riga {na}, {a.tappe[ia]} {xa}, residuo {ma} m. "
                          f"Dopo riga {nb}, {b.tappe[ib]} {xb}, residuo {mb} m")
            break
    esito = dict(valido=not motivi, motivi=motivi, prima=a.sintesi(), dopo=b.sintesi(),
                 profilo="prestazioni" if prestazioni else "percorso",
                 ambito="tratto a tempo" if tratto else "giro completo")
    if not motivi:
        esito["scarto_massimo_cm"] = round(massimo, 1)
        if prestazioni:
            esito["delta_dopo_meno_prima"] = {
                k: round(b.misura[k]-a.misura[k], 3)
                for k in ("fps", "p50_ms", "p95_ms", "p99_ms", "oltre50_pct")
            }
    return esito


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prima", type=Path)
    parser.add_argument("dopo", type=Path)
    parser.add_argument("--profilo", choices=("prestazioni", "percorso"), default="prestazioni")
    parser.add_argument("--tratto", action="store_true", help="solo due percorsi parziali a tempo")
    args = parser.parse_args()
    try:
        with (args.prima.open(encoding="utf-8-sig") as a,
              args.dopo.open(encoding="utf-8-sig") as b):
            esito = confronta(a, b, args.profilo == "prestazioni", args.tratto)
    except (OSError, UnicodeError) as exc:
        print(json.dumps(dict(valido=False, errore=str(exc))))
        return 2
    esito["file"] = [str(args.prima), str(args.dopo)]
    print(json.dumps(esito, indent=2))
    return 0 if esito["valido"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
