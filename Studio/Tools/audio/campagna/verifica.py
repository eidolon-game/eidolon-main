"""Verifica indice e manifest. Con una cartella di ascolto controlla anche i WAV."""

import argparse
import hashlib
import json
import math
import re
import struct
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = 48000
CODES = {f"{i:02d}" for i in range(1, 22)}
TEST_ONLY = {"Montaggio", "Prova", "Confronto"}


def check(ok, label):
    if not ok:
        raise ValueError(label)


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(index, manifest):
    blocks = manifest["blocchi"]
    check(set(blocks) == CODES | {"DV"}, "Elenco blocchi")
    check(
        manifest["verificato_in_gioco"] is False and manifest["stato_artistico"] == "PROTOTIPO",
        "Stato UE",
    )
    check("EIDOLON" in manifest["diritti"], "Diritti")
    files = {}
    scenes = {s["id"]: s for s in index["scene"]}
    check(len(scenes) == len(index["scene"]) == 84, "Numero scene")
    check({s["atto"] for s in scenes.values()} == set(range(1, 11)), "Atti")
    for s in scenes.values():
        check(s["ascolti"] and s["tracce"], s["id"])
    cards = {row["blocco"]: row for row in index["blocchi"]}
    check(
        len(cards) == len(index["blocchi"]) == len(CODES) and set(cards) == CODES,
        "Indice dei blocchi",
    )
    measures = []
    speech = []
    wav = []
    for code, block in blocks.items():
        check(
            Path(block["cartella"]).name == block["cartella"]
            and block["cartella"].startswith(code + "_"),
            code,
        )
        names = set()
        for key in block["ingressi"]:
            material = manifest["materiali"][key]
            check(
                all(re.fullmatch("[a-f0-9]{64}", material[t]) for t in ["orig", "sha256_estratto"]),
                key,
            )
        for f in block["file"]:
            name = f["file"]
            uid = f["id"]
            check(name not in names and re.fullmatch(r"[A-Za-z0-9_]+\.wav", name), name)
            names.add(name)
            check(uid not in files and f["scene"] and f["origine"] and f["trigger"], uid)
            files[uid] = f
            check(re.fullmatch("[a-f0-9]{64}", f["sha256"]), uid)
            check(f["hz"] == SR and f["bit"] == 16 and f["canali"] in (1, 2), name)
            check(f["frame"] == round(f["durata_s"] * SR) > 0, name)
            check(
                f["clipping"] == 0
                and math.isfinite(f["LUFS_I"])
                and math.isfinite(f["dBTP"])
                and f["dBTP"] <= -1,
                "Picco " + uid,
            )
            allowed = code != "DV" and f["classe"] not in TEST_ONLY
            check(
                f["importabile"] is allowed
                and f["stato"] == ("PRONTO PER IMPORT" if allowed else "PROTOTIPO"),
                "Import " + uid,
            )
            loop = f["loop"]
            if loop:
                a, b = loop["inizio_frame"], loop["fine_esclusa_frame"]
                check(0 <= a < b <= f["frame"] and round(loop["inizio_s"] * SR) == a, "Loop " + uid)
                check(
                    round(loop.get("fine_s", loop.get("fine_esclusa_s")) * SR) == b,
                    "Fine ciclo " + uid,
                )
                if code != "DV":
                    check(
                        len(loop["giunta_pcm"]) == len(loop["p99_pcm"]) == f["canali"]
                        and all(
                            0 <= x <= y + 1 for x, y in zip(loop["giunta_pcm"], loop["p99_pcm"])
                        ),
                        "Giunta " + uid,
                    )
            group = "ascolti" if f["classe"] in ("Montaggio", "Confronto") else "tracce"
            for scene in f["scene"]:
                check(scene in scenes and uid in scenes[scene][group], "Scena " + uid)
                if scene.startswith("ending_") or code in ("15", "16", "17", "18"):
                    check(
                        code in ("15", "16", "17", "18")
                        and scene.startswith(f"ending_{int(code) - 14:02d}_"),
                        "Ramo " + uid,
                    )
            if code != "DV":
                wav.append(f)
        if code == "DV":
            continue
        card = cards[code]
        items = block["file"]
        check(
            card["cartella"] == block["cartella"]
            and card["tracce"] == sum(f["classe"] not in {"Montaggio", "Confronto"} for f in items)
            and card["tecnicamente_pronte"] == sum(f["importabile"] for f in items)
            and card["loop"] == sum(bool(f["loop"]) for f in items)
            and card["montaggio_s"] == items[0]["durata_s"]
            and card["LUFS_I"] == items[0]["LUFS_I"]
            and card["dBTP"] == items[0]["dBTP"],
            "Scheda " + code,
        )
        mix = block["mix"]
        voices = {Path(x["file"]).stem: x for x in block["file"][1:]}
        dur = block["file"][0]["durata_s"]
        probes = []
        for stem, start, end, _, _, _, _, probe in mix["ordine"]:
            check(stem in voices and 0 <= start < end <= dur, "Mix " + code)
            check(
                voices[stem]["loop"] or end - start <= voices[stem]["durata_s"] + 1 / SR,
                "Traccia " + stem,
            )
            if probe:
                probes.append((stem, start))
        check(probes == [(x["segnale"], x["attacco_s"]) for x in mix["misure"]], "Segnali " + code)
        for signal in mix["misure"]:
            pair = signal["finestre"]
            check([x["ascolto"] for x in pair] == ["stereo", "mono"], "Canali " + code)
            for x in pair:
                check(
                    math.isfinite(x["margine_dB"]) and x["margine_dB"] >= 5, "Mascheramento " + code
                )
                measures.append(x["margine_dB"])
        for window in block["dialogo"]:
            gap = window["margine_rispetto_a_meno18_LU"]
            check(gap >= 6 and gap == round(-18 - window["fondo_LUFS"], 1), "Fondo " + code)
            speech.append(gap)
    for k, s in scenes.items():
        for uid in s["ascolti"] + s["tracce"]:
            check(uid in files and k in files[uid]["scene"], "Rimando " + uid)
    check(
        [x[1] for x in blocks["20"]["mix"]["ordine"] if x[0] == "06_Incontro"] == [18],
        "Ingresso di Noah",
    )
    check(files["studio_20_incontro"]["loop"] is None, "Ciclo di Noah")
    check(
        files["ascolto_20_ripresa"]["classe"] == "Confronto"
        and files["ascolto_20_ripresa"]["durata_s"] == 46,
        "Ripresa di Noah",
    )
    counts = index["totali_nuovi_blocchi"]
    result = dict(
        wav_controllati=len(wav),
        pronte=sum(x["importabile"] for x in wav),
        loop=sum(bool(x["loop"]) for x in wav),
        attacchi=len(measures) // 2,
        min_segnale_dB=min(measures),
        picco_massimo_dBTP=max(x["dBTP"] for x in wav),
        finestre_parlato=len(speech),
        min_fondo_rif_LU=min(speech),
        in_gioco=0,
        scene_coperte=len(scenes),
        blocchi=len(cards),
        tracce=sum(c["tracce"] for c in cards.values()),
        totale_montaggi_s=sum(c["montaggio_s"] for c in cards.values()),
    )
    check(all(counts[k] == v for k, v in result.items()), "Riepilogo")
    return result


def audio(path, f):
    data = path.read_bytes()
    check(digest(data) == f["sha256"], "SHA-256 " + path.name)
    with wave.open(str(path), "rb") as w:
        check(w.getparams()[:4] == (f["canali"], 2, SR, f["frame"]), path.name)
        pcm = w.readframes(f["frame"])
        check(len(pcm) == f["frame"] * f["canali"] * 2, path.name)
    # La fine RIFF smpl è inclusa, il manifest usa la fine esclusa.
    cursor = 12
    markers = []
    while cursor + 8 <= len(data):
        tag, size = struct.unpack_from("<4sI", data, cursor)
        if tag == b"smpl":
            values = struct.unpack_from("<15I", data, cursor + 8)
            check(values[7] == 1, "Numero cicli " + path.name)
            markers.append((values[11], values[12] + 1))
        cursor += 8 + size + size % 2
    loop = f["loop"]
    expected = [(loop["inizio_frame"], loop["fine_esclusa_frame"])] if loop else []
    check(cursor == len(data) and markers == expected, "smpl " + path.name)
    return pcm


def verify_directory(root, manifest):
    blocks = manifest["blocchi"]
    processed = 0
    for code, d in blocks.items():
        folder = root / d["cartella"]
        if not folder.is_dir():
            continue
        matches = {}
        check(
            {p.name for p in folder.glob("*.wav")} == {f["file"] for f in d["file"]},
            "Elenco WAV " + code,
        )
        for f in d["file"]:
            pcm = audio(folder / f["file"], f)
            if code in ("20", "DV", "16"):
                matches[f["file"]] = pcm
        if code != "DV":
            spec = json.loads((folder / "mix.json").read_text(encoding="utf-8"))
            check(spec == d["mix"], "Misure del mix " + code)
        if code == "20":
            a, b = matches["00_Ascolto.wav"], matches["00B_Ripresa.wav"]
            check(a[37 * 4 * SR :] == b[19 * 4 * SR :], "Coda dopo I")
        if code == "DV":
            check(
                matches["00_Dopo_il_varco.wav"][54 * 4 * SR :] == matches["03_Noah.wav"],
                "Noah in DV",
            )
        if code == "16":
            check(not any(matches["00_Ascolto.wav"][-4 * 4 * SR :]), "Titoli II")
        processed += len(d["file"])
        print(code, "·", len(d["file"]), "WAV verificati")
    check(processed > 0, "Nessun blocco nella cartella")
    return processed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cartella", type=Path, nargs="?")
    parser.add_argument("--tutti", action="store_true", help="Richiede tutti i blocchi e DV")
    args = parser.parse_args()
    manifest = load("manifest.json")
    print(validate(load("indice.json"), manifest))
    if args.cartella:
        n = verify_directory(args.cartella, manifest)
        print(n, "WAV presenti")
        if args.tutti:
            check(n == 243, "Consegna incompleta")
    elif args.tutti:
        parser.error("Specificare la cartella da verificare")


if __name__ == "__main__":
    main()
