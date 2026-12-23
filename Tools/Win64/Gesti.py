"""Misure locali della prova assistita. Solo lettura, nessuna dipendenza da Unreal.

Uso: Gesti.py Primo.log PROFILO ESECUZIONE PID Minuto|Movimento
Il driver campiona prima di inviare gli input. Non dedurre il contatto della
suola dalla quota dello snodo o un impatto dal raggio verticale. La richiesta
di una foto non certifica l'immagine salvata, controllata da Sessione.ps1.
"""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(items):
    result = dict(items)
    require(len(result) == len(items), "Chiave JSON ripetuta")
    return result


def numeric(n):
    return type(n) in (float, int) and math.isfinite(n) and abs(n) <= 1e8


def events(lines):
    for line in lines:
        _, sep, payload = line.partition("LogTemp: Display: ")
        if sep:
            yield payload.rstrip()


def one(lines, regex):
    matches = [m for line in lines if (m := re.fullmatch(regex, line))]
    require(len(matches) == 1, f"Atteso un solo evento {regex}")
    return matches[0]


def check_pose(row):
    require(isinstance(row, dict), "Campione errato")
    for field in ("frame", "id"):
        require(type(row.get(field)) is int and row[field] > 0, f"{field} errato")
    for field in ("ground", "dodge", "support", "above"):
        require(type(row.get(field)) is int and row[field] in (0, 1), f"{field} errato")
    require(row["ground"] or not row["support"], "Appoggio in aria")
    for field in ("p", "v", "eye", "left", "right", "hips", "hand"):
        v = row.get(field)
        require(isinstance(v, list) and len(v) == 3 and all(map(numeric, v)),
                f"Vettore o snodo assente {field} al frame {row['frame']}")
    for field in ("t", "wall", "half", "fov", "yaw", "pitch", "floor_z", "roof_z", "pos"):
        require(numeric(row.get(field)), f"Numero errato {field}")
    require(row["t"] >= 0 and row["wall"] >= 0 and row["pos"] >= 0 and 0 < row["fov"] < 180
            and 0 < row["half"] < 200 and 0 < math.dist(row["eye"], row["p"]) < 500,
            f"Campione fuori limiti al frame {row['frame']}")
    require(isinstance(row.get("clip"), str) and re.fullmatch(r"A_Kael_\w+", row["clip"]), "Clip assente")


def moment(row):
    return dict(frame=row["frame"], t=row["t"], clip=row["clip"], posizione_s=row["pos"])


def span(rows):
    return [rows[0]["frame"], rows[-1]["frame"]]


def extremes(rows, value):
    def point(r):
        return dict(frame=r["frame"], cm=round(value(r), 3))
    return dict(minimo=point(min(rows, key=value)), massimo=point(max(rows, key=value)))


def phase(rows):
    require(len(rows) >= 2 and all(r["support"] for r in rows), "Pavimento non misurato nel cammino")
    def joint(name):
        z = extremes(rows, lambda r: r[name][2] - r["floor_z"])
        xy = extremes(rows, lambda r: math.dist(r[name][:2], rows[0][name][:2]))
        return dict(quota_sul_piano=z, scarto_xy_da_inizio_fase=xy["massimo"])
    return dict(frame=span(rows), campioni=len(rows), piede_sx=joint("left"), piede_dx=joint("right"),
                bacino=joint("hips"), mano_dx=joint("hand"))


def motion(lines, poses):
    series = [json.loads(v.removeprefix("EIDOLON_MOV15 "), object_pairs_hook=unique)
              for v in lines if v.startswith("EIDOLON_MOV15 ")]
    require(len(series) >= 61, "Confronto MOV15 assente o troppo breve")
    rows = []
    previous = None
    for sample in series:
        require(isinstance(sample, dict) and type(sample.get("frame")) is int
                and sample["frame"] in poses, "Fotogramma MOV15 senza posa")
        r = poses[sample["frame"]]
        t = sample.get("t")
        require(numeric(t) and t >= 0 and (previous is None or 0 < t - previous <= .25),
                "Tempo MOV15 discontinuo")
        if not rows:
            require(t == 0, "Inizio MOV15 mancante")
            start = r["t"]
        else:
            require(r["frame"] == rows[-1]["frame"] + 1, "Fotogramma mancante nel cammino")
        require(abs(r["t"] - start - t) < .00001 and r["clip"] == sample.get("clip"),
                "Campioni non simultanei")
        values = (*r["p"], *r["eye"], r["pos"], r["fov"])
        keys = ("x", "y", "z", "cx", "cy", "cz", "pos", "fov")
        require(all(numeric(sample.get(k)) and abs(sample[k] - v) < .002 for k, v in zip(keys, values)),
                "Posizione, camera o clip diversa tra i due canali")
        rows.append(r)
        previous = t
    require(15 <= previous <= 15.25, "Ripresa di movimento incompleta")
    phases = {}
    for key, lo, hi in (("riposo", 0, 3), ("avvio", 3, 5), ("marcia", 5, 9),
                        ("svolta", 9, 12), ("frenata", 12, 13), ("fermo", 13, 15.26)):
        phases[key] = phase([r for r, s in zip(rows, series) if lo <= s["t"] < hi])
    return rows, phases


def measure(log, profile, run, pid, route):
    require(route in ("Movimento", "Minuto") and pid > 0 and all(
        re.fullmatch("[0-9A-F]{32}", value) and int(value, 16) for value in (profile, run)),
        "Identità di prova non valida")
    entries = list(events(log.splitlines()))
    bounds = [i for i, v in enumerate(entries) if v.startswith(("EIDOLON_QA event=start", "EIDOLON_QA event=stop"))]
    require(len(bounds) == 2, "Occorre un solo processo")
    for i, kind in zip(bounds, ("start", "stop")):
        require(re.fullmatch(rf"EIDOLON_QA event={kind} profile={profile} run={run} pid={pid} ticks=\d+",
                             entries[i]), "Identità diversa da quella attesa")
    prefix = ("PD_POSE", "EIDOLON_MOV15", "EIDOLON_WIN", "PD_MAP")
    require(not any(v.startswith(prefix) for v in entries[:bounds[0]] + entries[bounds[1]:]),
            "Campioni esterni al processo")
    lines = entries[bounds[0]+1:bounds[1]]
    require(len([v for v in lines if v.startswith("PD_MAP ")]) == 1, "Cambio mappa")
    level = one(lines, r"PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=.+")
    step = one(lines, r"PD_STEP chapter=1 cursor=0 t=([\d.]+)")
    require(sum(v.startswith("PD_STEP ") for v in lines) == 1, "Progressione inattesa nella sala")
    end = one(lines, rf"EIDOLON_WIN route={route} result=PASS reason=input_path elapsed=([\d.]+) .*")
    require(sum(v.startswith("EIDOLON_WIN ") for v in lines) == 1, "Fine duplicata")
    require(not any(v.startswith(prefix) for v in lines[lines.index(end[0])+1:]), "Dati dopo la fine")
    rows = [json.loads(v.removeprefix("PD_POSE "), object_pairs_hook=unique) for v in lines if v.startswith("PD_POSE ")]
    require(rows, "Nessun rilievo")
    for r in rows:
        check_pose(r)
    first = next(i for i, line in enumerate(lines) if line.startswith("PD_POSE "))
    require(lines.index(level[0]) < first < lines.index(step[0])
            and abs(rows[0]["t"] - float(step[1])) < .0001, "Primo rilievo mancante o fuori sequenza")
    require(len({r["id"] for r in rows}) == 1, "Identità di Kael cambiata")
    require(abs(rows[-1]["t"] - float(end[1])) < .001, "Ultimo rilievo mancante")
    gaps = []
    for a, b in zip(rows, rows[1:]):
        dt, real = b["t"] - a["t"], b["wall"] - a["wall"]
        require(dt > 0 and real > 0 and b["frame"] == a["frame"] + 1, "Salto di fotogramma o orologio")
        if dt > .25 or real > .4:
            gaps.append(dict(frame=b["frame"], gioco_s=round(dt, 5), reale_s=round(real, 5)))
    def at(t):
        result = min(rows, key=lambda r: abs(r["t"] - t))
        require(abs(result["t"] - t) < .0001, f"Manca la posa al tempo {t}")
        return result
    jump, land, dodge = (at(float(one(lines, rf"PD_{e} t=([\d.]+) .*")[1]))
                         for e in ("JUMP", "LAND", "DODGE"))
    walk, phases = motion(lines, {r["frame"]: r for r in rows})
    require(jump["t"] < land["t"] < dodge["t"] < walk[0]["t"] and jump["v"][2] > 0
            and not jump["ground"] and land["ground"] and dodge["dodge"]
            and math.hypot(*dodge["v"][:2]) > 425, "Salto, atterraggio o schivata incoerenti")
    before = [r for r in rows if r["t"] < jump["t"] and r["support"]]
    require(before, "Partenza a terra non rilevata")
    flight = [r for r in rows if jump["t"] <= r["t"] < land["t"]]
    require(all(not r["ground"] for r in flight), "Stacco interrotto")
    overhead = [r for r in flight if r["above"]]
    attacks = [at(float(m[1])) for line in lines if
               (m := re.fullmatch(r"PD_INPUT key=(?:LeftMouseButton|Gamepad_RightShoulder) t=([\d.]+)", line))]
    require(bool(attacks) == (route == "Minuto"), "Attacchi fuori percorso")
    if route == "Minuto":
        player = one(lines, r"EIDOLON_MINUTE event=entry .+ id=(\d+)")
        require(int(player[1]) == jump["id"] and walk[-1]["t"] < attacks[0]["t"],
                "Incontro non riferibile al movimento")
    clearance = (extremes(overhead, lambda r: r["roof_z"] - r["p"][2] - r["half"]) if overhead else None)
    return dict(profilo=profile, esecuzione=run, pid=pid, percorso=route, frame=span(rows), campioni=len(rows),
                interruzioni=gaps, camera_cm=extremes(rows, lambda r: math.dist(r["eye"], r["p"])),
                stacco=moment(jump), volo=span(flight), altezza_cm=round(max(r["p"][2] for r in flight)
                - before[-1]["p"][2], 3), spazio_sopra_capsula_cm=clearance, raggi_con_riscontro=len(overhead),
                atterraggio=moment(land), schivata=moment(dodge), comandi_attacco=[moment(r) for r in attacks],
                cammino=phases, snodi="Posizioni mondo in cm prima degli input. Lo scarto XY include il passo.",
                limiti="Contatto della suola, urto col soffitto, impatto dei colpi e resa visiva NON VERIFICATI")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("profile")
    parser.add_argument("run")
    parser.add_argument("pid", type=int)
    parser.add_argument("route", choices=("Movimento", "Minuto"))
    args = parser.parse_args()
    try:
        data = args.log.read_bytes()
        result = measure(data.decode("utf-8-sig"), args.profile, args.run, args.pid, args.route)
        result["registro_sha256"] = sha256(data).hexdigest()
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
        print(f"Rilievi non validi — {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
