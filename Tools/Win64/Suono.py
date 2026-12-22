"""Confronta il solo submix di Minuto con l'ambiente stereo da 12 s.

Uso locale dopo il controllo della partita in Sessione.ps1
  Suono.py Primo.log PROFILO ESECUZIONE PID SHA256_TRACCIA
Il confronto delle variazioni di livello tollera la compressione del gioco.
Non identifica i singoli effetti e non certifica un ascolto.
"""
import argparse
from array import array
from hashlib import sha1, sha256
import io
import json
import math
from pathlib import Path
import re
import sys
import wave

SOURCE = Path(__file__).resolve().parents[2] / "ContentSource/FirstDescent/sfx_amb_abyss_floor_01.wav"
ORIGINAL = "51d8eb838c2d599ff79ff9d2f6b74bd317f44e06fb7f4af76e7fccaf87112f4b"
PERIOD = 1200  # Centisecondi


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def parse(text, profile, run, pid):
    require(all(re.fullmatch("[A-F0-9]{32}", v) and int(v, 16) for v in (profile, run))
            and pid > 0, "Identità di prova assente")
    commands = re.findall(r"LogInit: Command Line: ([^\r\n]+)", text)
    require(len(commands) == 1, "Riga di comando assente o ripetuta")
    args = commands[0].lower().split()
    for flag in ("-deterministicaudio", "-muteaudio", "-eidolonmixqa", "-eidolonqa=minuto",
                 "-eidolonsmokeprofile=" + profile.lower(), "-renderoffscreen", "-unattended"):
        require(args.count(flag) == 1, "Manca opzione univoca " + flag)
    require(not {"-nosound", "-noaudio", "-enablesound"}.intersection(args)
            and "LogAudioMixer: Display: Audio output will be muted." in text,
            "Uscita silenziata non verificata")
    names = ("EIDOLON_QA event=start ", "PD_MAP ", "PD_MIX ", "EIDOLON_WIN ", "EIDOLON_QA event=stop ")
    rows = [value.strip() for line in text.splitlines()
            for _, sep, value in (line.partition("LogTemp: Display: "),) if sep and value.startswith(names)]
    require(len(rows) == 6, "Tracce multiple o incomplete")
    identity = f"profile={profile} run={run} pid={pid} ticks="
    require(rows[0].startswith("EIDOLON_QA event=start " + identity)
            and rows[5].startswith("EIDOLON_QA event=stop " + identity), "Sessione diversa")
    room = re.fullmatch(r"PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=(\d+\.\d+)", rows[1])
    start = re.fullmatch(r"PD_MIX start t=(\d+\.\d+) offline=1 mute=1 run=" + run, rows[2])
    stop = re.fullmatch(r"PD_MIX stop t=(\d+\.\d+) channels=2 hz=(44100|48000) "
                        r"frames=(\d+) sha1=([a-fA-F0-9]{40}) run=" + run, rows[3])
    finish = re.match(r"EIDOLON_WIN route=Minuto result=PASS reason=input_path elapsed=(\d+\.\d+) ", rows[4])
    require(room and start and stop and finish, "Sequenza del mix o percorso errato")
    a, b = float(start[1]), float(stop[1])
    hz, frames = int(stop[2]), int(stop[3])
    require(abs(float(room[1]) - a) <= .001 and abs(float(finish[1]) - b) <= .001
            and 60 <= b <= 210 and a < 1 and abs(frames / hz - (b - a)) <= .5,
            "Durata del mix incoerente con gli eventi di gioco")
    return hz, frames, stop[4].lower()


def normalize(seq):
    mean = sum(seq) / len(seq)
    delta = [v - mean for v in seq]
    norm = math.sqrt(sum(x * x for x in delta))
    require(norm > 1e-10, "Profilo del segnale costante")
    return [x / norm for x in delta]


def compare(ref, levels):
    # Finestre mediate su 40 ms, campionate a 50 ms. Cerco la fase del ciclo
    # a intervalli di 10 ms. In sala l'audio parte al caricamento della mappa.
    extended = ref + ref + ref[:4]
    expected = [sum(extended[i:i + 4]) for i in range(2 * PERIOD)]
    phase = None
    tests = []
    for start in range(0, len(levels) - 149, PERIOD):
        chunk = levels[start:start + PERIOD]
        step = 25 if not start else 0  # tollera solo l'attacco iniziale
        obs = normalize([sum(chunk[i:i + 4]) for i in range(step, len(chunk) - 3, 5)])
        offsets = range(-100, 101) if phase is None else range(phase - 8, phase + 9)
        def score(offset):
            at = offset % PERIOD + step
            wanted = normalize(expected[at:at + len(obs) * 5:5])
            return sum(a * b for a, b in zip(obs, wanted, strict=True))
        quality, phase = max((score(i), i) for i in offsets)
        require(quality >= .90, f"Ambiente non riconosciuto a {start / 100:g} s ({quality:.3f})")
        tests.append(dict(inizio_s=start / 100, correlazione=round(quality, 4), fase_ms=(phase % PERIOD) * 10))
    return tests


def check_wave(samples, hz, ref, evidence):
    # La sola energia può confondere passaggi musicali simili. Controllo anche
    # campioni con segno e una fase più precisa sui 12 s di ciascun passaggio.
    loop = ref[::48] * 2
    for row in evidence:
        start = int(row["inizio_s"]) * 1000
        begin = 0 if start else 250
        end = min(12000, len(samples) * 1000 // hz - start)
        at = range(begin, end, 17)
        obs = normalize([samples[round((start + n) * hz / 1000)] for n in at])
        def score(offset):
            pos = offset % 12000
            want = normalize(loop[pos + begin:pos + end:17])
            return sum(a * b for a, b in zip(obs, want, strict=True))
        phase = row["fase_ms"]
        quality, precise = max((score(i), i) for i in range(phase - 10, phase + 11))
        require(quality >= .92, f"Forma d'onda diversa a {start / 1000:g} s ({quality:.3f})")
        row.update(forma=round(quality, 4), fase_ms=precise % 12000)


def energy(data, hz):
    n = hz // 100
    return [math.sqrt(sum(x * x for x in data[k:k + n]) / n) for k in range(0, len(data) - n + 1, n)]


def reference():
    wav = SOURCE.read_bytes()
    require(sha256(wav).hexdigest() == ORIGINAL, "Riferimento dell'abisso diverso")
    with wave.open(io.BytesIO(wav), "rb") as sound:
        require(sound.getparams()[:5] == (2, 2, 48000, 576000, "NONE"), "Formato originale errato")
        return array("h", sound.readframes(sound.getnframes()))


def levels_of(samples, hz, ref):
    require(all(map(math.isfinite, samples)), "Campione non finito")
    peak = max(map(abs, samples))
    require(.0001 < peak < 1, "Canale silenzioso o con picchi a fondo scala")
    levels = energy(samples, hz)
    gap = longest = 0
    for level in levels[25:]:
        gap = gap + 1 if level < 1e-5 else 0
        longest = max(gap, longest)
    require(longest < 20, "Interruzione di almeno 200 ms")
    evidence = compare(energy(ref, 48000), levels)
    check_wave(samples, hz, ref, evidence)
    rms = math.sqrt(sum(v * v for v in levels) / len(levels))
    return dict(picco=round(peak, 6), rms=round(rms, 6), pausa_massima_ms=longest * 10, confronti=evidence)


def measure(log, profile, run, pid, expected):
    require(sys.byteorder == "little" and array("f").itemsize == 4, "Richiesti float32 little endian")
    require(log.name == "Primo.log" and log.parent.name in ("QA_Editor_" + profile, "QA_Win64_" + profile),
            "Profilo di prova errato")
    raw = log.read_bytes()
    hz, frames, signature = parse(raw.decode("utf-8-sig"), profile, run, pid)
    path = log.parent / "Utente" / "Saved" / "MixQA.f32"
    require(path.resolve() == log.parent.resolve() / "Utente" / "Saved" / "MixQA.f32"
            and path.stat().st_size == frames * 8, "Traccia fuori cartella o troncata")
    pcm = array("f")
    with path.open("rb") as f:
        pcm.fromfile(f, frames * 2)
        require(not f.read(1), "Dati oltre la fine della traccia")
    require(sha1(pcm, usedforsecurity=False).hexdigest() == signature
            and sha256(pcm).hexdigest() == expected, "La traccia non corrisponde al registro")
    source = reference()
    channels = [levels_of(pcm[c::2], hz, source[c::2]) for c in (0, 1)]
    for left, right in zip(channels[0]["confronti"], channels[1]["confronti"], strict=True):
        diff = abs(left["fase_ms"] - right["fase_ms"])
        require(min(diff, 12000 - diff) <= 2, "Sfasamento dei due canali")
    return dict(profilo=profile, esecuzione=run, pid=pid, hz=hz, secondi=round(frames / hz, 4),
                registro_sha256=sha256(raw).hexdigest(), originale_sha256=ORIGINAL, mix_sha256=expected,
                canali=channels,
                limiti="Confronto con l'ambiente. Ascolto ed effetti NON VERIFICATI")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("profile")
    parser.add_argument("run")
    parser.add_argument("pid", type=int)
    parser.add_argument("digest")
    args = parser.parse_args()
    try:
        result = measure(args.log, args.profile, args.run, args.pid, args.digest)
    except (OSError, EOFError, ValueError, OverflowError, wave.Error) as exc:
        print(f"Mix non valido — {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
