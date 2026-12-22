"""Ricostruzione offline delle tracce di campagna, senza scritture nel progetto."""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import wavfile

import dopo_il_varco
import partiture
import sintesi
from sintesi import SR, N, db, quantize, ramp, writewave

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
M2 = HERE.parent / "m2"
MANIFEST = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
BLOCKS = MANIFEST["blocchi"]


def verified(data, expected, label):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{label} · SHA-256 diverso dal riferimento")
    return data


def wav_bytes(samples):
    buf = io.BytesIO()
    wavfile.write(buf, SR, samples)
    return buf.getvalue()


def material(name, root):
    """Usa soltanto sorgenti del progetto con impronte di riferimento."""
    meta = MANIFEST["materiali"][name]
    dv = root / BLOCKS["DV"]["cartella"]
    if name in ("fucina", "impulso"):
        # Non eseguire il generatore dell'intero lotto M2.
        sys.path.insert(0, str(M2))
        try:
            verified(
                (M2 / "render_m2.py").read_bytes(),
                "8cba8febf7e84176bea6554f61e9f0105cc54f418aa062123bd091b0d44a1203",
                "M2",
            )
            import render_m2

            key = "sfx_amb_forge" if name == "fucina" else "sfx_discrepancy_pulse"
            raw = wav_bytes(np.asarray(render_m2.render(key, render_m2.CUES[key][0]), dtype="<i2"))
        finally:
            sys.path.pop(0)
    elif name == "radici":
        tool = HERE.parents[1] / "scripts/audio/render_buried_forest_ambience.py"
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run(
                [sys.executable, "-B", str(tool), temp], check=True, stdout=subprocess.DEVNULL
            )
            raw = (Path(temp) / "sfx_amb_buried_forest.wav").read_bytes()
    else:
        cont = REPO / "ContentSource"
        paths = {
            "catacombe": cont / "FirstDescent/sfx_amb_abyss_floor_01.wav",
            "windup": cont / "MineBorer/Audio/S_Borer_Windup.wav",
            "charge": cont / "MineBorer/Audio/S_Borer_Charge.wav",
            "impact": cont / "MineBorer/Audio/S_Borer_Impact.wav",
            "piazza": dv / "01_Valdris_Gilda.wav",
            "sala": dv / "01_Valdris_Gilda.wav",
            "domestico": dv / "03_Noah.wav",
            "visibile": dv / "03_Noah.wav",
            "pioggia": dv / "02_Dormitorio_Pioggia.wav",
            "porta": root / BLOCKS["15"]["cartella"] / "07_Porta.wav",
        }
        raw = paths[name].read_bytes()
    verified(raw, meta["orig"], name)
    if meta["orig"] != meta["sha256_estratto"]:
        with wave.open(io.BytesIO(raw), "rb") as w:
            if w.getframerate() != SR or w.getsampwidth() != 2:
                raise ValueError(name)
            a, b = map(N, meta["intervallo_s"])
            w.setpos(a)
            x = np.frombuffer(w.readframes(b - a), "<i2")
            if w.getnchannels() == 2:
                x = x.reshape(-1, 2)
            raw = wav_bytes(x)
    return verified(raw, meta["sha256_estratto"], name)


def ripresa(root):
    """C6 dopo I, 0/3. Camera libera fino all'ispezione del primo reperto."""

    def pcm(name):
        with wave.open(str(root / name), "rb") as w:
            if w.getparams()[:3] != (2, 2, SR):
                raise ValueError(name)
            return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)

    spec = json.loads((root / "mix.json").read_text(encoding="utf-8"))
    m = pcm("00_Ascolto.wav")
    y = pcm("04_Mattino.wav")
    t0 = 18
    start = 12
    joint = 37
    n = N(joint - t0)
    times = np.arange(n) / SR
    ids = (np.arange(n) + N(t0 - start)) % len(y)
    room = y[ids] / 32768.0 * db(spec["guadagno_master_dB"])
    room *= ramp(times, 0, 0.32)[:, None]
    x = quantize(room, 5027)
    out = np.concatenate((x, m[N(joint) :]))
    if np.abs(out[n - 1].astype(float) - m[N(joint) - 1]).max() > 2:
        raise ValueError("Ripresa · giunta diversa dalla stanza di riferimento")
    cues = [(0, "C6 - camera libera 0/3")] + [
        (a - t0, b) for a, b in spec["marcatori"] if a >= joint
    ]
    writewave(root / "00B_Ripresa.wav", out, cues, None)


def render(code, root):
    d = BLOCKS[code]
    out = root / d["cartella"]
    if code == "DV":
        dopo_il_varco.render(M2, out)
    else:
        sintesi.materiali = {n: material(n, root) for n in d["ingressi"]}
        try:
            partiture.BLOCCHI[code](out)
            if code == "20":
                ripresa(out)
        finally:
            sintesi.materiali.clear()
    for item in d["file"]:
        path = out / item["file"]
        verified(path.read_bytes(), item["sha256"], path.name)
    print(f"{code} · {len(d['file'])} WAV conformi", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destinazione", type=Path, help="Nuova cartella esterna al checkout")
    parser.add_argument(
        "--blocco",
        action="append",
        choices=sorted(BLOCKS),
        help="Ripetibile. Incluse le dipendenze.",
    )
    parser.add_argument("--processi", type=int, choices=(1, 2, 3), default=1)
    args = parser.parse_args()
    root = args.destinazione.resolve()
    if root.is_relative_to(REPO) or root.exists():
        parser.error("Indicare una destinazione nuova fuori dal repository.")
    selected = set(args.blocco or BLOCKS)
    if "20" in selected:
        selected.add("15")
    if selected & {"01", "02", "09", "17", "19", "20"}:
        selected.add("DV")
    root.mkdir(parents=True, exist_ok=False)
    for code in ("DV", "15"):
        if code in selected:
            render(code, root)
            selected.remove(code)
    with ProcessPoolExecutor(max_workers=args.processi) as pool:
        jobs = [pool.submit(render, k, root) for k in sorted(selected, reverse=True)]
        for job in jobs:
            job.result()


if __name__ == "__main__":
    main()
