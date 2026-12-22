"""Prove ripetibili in sola lettura per il riuso dei dati di Prima Discesa."""
import argparse
from collections import Counter
import hashlib
import io
import json
import math
from pathlib import Path
import random
import re
import struct
import zipfile


SOURCES = Path(__file__).resolve().parents[2] / "ContentSource" / "FirstDescent"
MODULES = ("pietra", "intonaco", "finestra", "doppia", "arco", "ingresso")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sources(directory=SOURCES):
    manifest = json.loads((directory / "manifest.json").read_bytes())["meshes"]
    require(isinstance(manifest, dict) and len(manifest) == 8,
            "Attesi gli otto modelli di riferimento")
    files = {}
    for entry in manifest.values():
        name = entry["file"]
        require(re.fullmatch(r"SM_Descent_[A-Za-z0-9_]+\.glb", name)
                and name not in files, "Nome non valido o duplicato")
        path = directory / name
        require(path.resolve().parent == directory.resolve(), "Percorso esterno")
        data = path.read_bytes()
        require(digest(data) == entry["sha256"], "Impronta del modello diversa")
        files[name] = data
    return files


def segments(data):
    """Solo GLB 2 con JSON, unico BIN e immagini incorporate non sovrapposte."""
    require(len(data) >= 28, "GLB incompleto")
    magic, version, total, size, kind = struct.unpack_from("<4s4I", data)
    base = 28 + size
    require(magic == b"glTF" and version == 2 and total == len(data)
            and kind == 0x4E4F534A and size % 4 == 0 and base <= total,
            "Intestazione GLB inattesa")
    doc = json.loads(data[20:base - 8])
    length, kind = struct.unpack_from("<II", data, base - 8)
    require(kind == 0x004E4942 and length % 4 == 0 and base + length == total
            and len(doc["buffers"]) == 1 and "uri" not in doc["buffers"][0],
            "Atteso un solo blocco binario incorporato")
    valid = doc["buffers"][0]["byteLength"]
    require(type(valid) is int and valid > 0 and 0 <= length - valid <= 3,
            "Lunghezza del buffer incoerente")
    spans = []
    for image in doc["images"]:
        index = image["bufferView"]
        require("uri" not in image and type(index) is int
                and 0 <= index < len(doc["bufferViews"]), "Immagine esterna o mancante")
        view = doc["bufferViews"][index]
        offset, count = view.get("byteOffset", 0), view["byteLength"]
        require(view["buffer"] == 0 and type(offset) is int and type(count) is int
                and offset >= 0 and count > 0 and offset + count <= valid,
                "Immagine fuori dal buffer")
        start = base + offset
        spans.append((start, start + count, digest(data[start:start + count])))
    spans.sort()
    require(all(a[1] <= b[0] for a, b in zip(spans, spans[1:])),
            "Immagini sovrapposte")
    return spans


def pack(files):
    """Archivio di misura in RAM, senza compressione ed estrazione sul disco."""
    stream, index, seen = io.BytesIO(), {}, set()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_STORED) as archive:
        def add(key, content):
            archive.writestr(zipfile.ZipInfo(key, (2026, 1, 1, 0, 0, 0)), content)

        for name, data in sorted(files.items()):
            spans = segments(data)
            rest, last = bytearray(), 0
            for start, end, key in spans:
                rest.extend(data[last:start])
                if key not in seen:
                    add("i/" + key, data[start:end])
                    seen.add(key)
                last = end
            rest.extend(data[last:])
            add("m/" + name, rest)
            index[name] = {"chunks": spans, "sha": digest(data)}
        add("index.json", json.dumps(index, sort_keys=True, separators=(",", ":")))
    return stream.getvalue(), index


def verify(packed, originals):
    with zipfile.ZipFile(io.BytesIO(packed)) as archive:
        index = json.loads(archive.read("index.json"))
        require(set(index) == set(originals), "Elenco dei modelli cambiato")
        expected = {"index.json"}
        for name, item in index.items():
            expected.add("m/" + name)
            core = archive.read("m/" + name)
            pos, result = 0, bytearray()
            for start, end, key in item["chunks"]:
                count = start - len(result)
                require(count >= 0 and pos + count <= len(core), "Indice errato")
                result.extend(core[pos:pos + count])
                pos += count
                expected.add("i/" + key)
                image = archive.read("i/" + key)
                require(digest(image) == key and len(image) == end - start,
                        "Immagine alterata")
                result.extend(image)
            result.extend(core[pos:])
            require(digest(result) == item["sha"] and result == originals[name],
                    "Modello ricostruito diverso dall'originale")
        require(set(archive.namelist()) == expected and len(archive.namelist()) == len(expected),
                "Archivio con voci estranee o duplicate")
    return len(index)


def image_report(files):
    packed, index = pack(files)
    flat = [part for model in index.values() for part in model["chunks"]]
    unique = {key: end - start for start, end, key in flat}
    size = sum(map(len, files.values()))
    return {
        "glb_identici": verify(packed, files),
        "immagini": len(flat), "distinte": len(unique),
        "byte_immagini": sum(end - start for start, end, _ in flat),
        "byte_immagini_distinte": sum(unique.values()),
        "byte_originali": size, "byte_con_indice": len(packed),
        "risparmio_percentuale": round(100 * (1 - len(packed) / size), 3),
        "sha256_archivio_in_ram": digest(packed),
    }


def facade(number):
    rng = random.Random(310409 + 7919 * number)
    grid = [rng.choice([0, 1, 2, 4]) for _ in range(4)]
    grid += [rng.choice([0, 1, 2, 3]) for _ in range(4)]
    door = 1 + number % 2
    grid[door] = 5
    grid[(door + 2) % 4] = 2
    grid[door + 4] = 3 if number % 3 == 0 else 2
    return tuple(grid)


def checked(grid):
    require(len(grid) == 8 and all(type(m) is int and 0 <= m < len(MODULES)
                                  for m in grid), "Modulo assente o non valido")
    require(grid[:4].count(5) == 1 and 5 not in grid[4:] and 2 in grid,
            "Serve un unico ingresso al piano terra e una finestra")
    require(grid[4 + grid.index(5)] in (2, 3), "Finestra attesa sopra la porta")
    return grid


def placements(city):
    positions = {}
    for number, grid in city:
        require(type(number) is int and 0 <= number < 30, "Posizione fuori isolato")
        row, slot = divmod(number, 15)
        for index, module in enumerate(checked(grid)):
            level, column = divmod(index, 4)
            x = slot * 1200 + (3 - column if row else column) * 300
            point = (x, row * 2000, level * 320)
            require(point not in positions, "Due pezzi nella stessa cella")
            positions[point] = (number, index, module)
    return positions


def change_window(grid):
    column = 4 + grid.index(5)
    return checked(grid[:column] + (5 - grid[column],) + grid[column + 1:])


def facade_report():
    city = [facade(i) for i in range(30)]
    before = placements(enumerate(city))
    refs = {model: {point for point, entry in before.items() if entry[2] == model}
            for model in range(len(MODULES))}
    edited = city.copy()
    edited[13] = change_window(city[13])
    after = placements(enumerate(edited))
    new_points = {point for point in before if before[point] != after[point]}
    require(len(new_points) == 1, "La sostituzione deve restare locale")
    require({before[p][0] for p in new_points} == {13}, "Facciata inattesa")
    # Simula la revisione del modello di finestra su un ramo separato.
    cached = {point: (item[2], 0) for point, item in before.items()}
    for point in refs[2]:
        cached[point] = (2, 1)
    full = {point: (item[2], int(item[2] == 2)) for point, item in before.items()}
    require(cached == full, "Indice dei riferimenti incompleto")
    return {
        "facciate": len(city), "diverse": len(set(city)), "posizioni": len(before),
        "riferimenti": {MODULES[m]: len(points) for m, points in refs.items()},
        "sostituzione_locale": len(new_points),
        "facciate_invariate": sum(a == b for a, b in zip(city, edited)),
        "revisione_finestra": len(refs[2]),
        "facciate_con_finestra": len({before[p][0] for p in refs[2]}),
    }


def plan(path):
    actions = json.loads(path.read_bytes())["Actions"]
    require(isinstance(actions, list) and actions, "Piano vuoto")
    by_product, ids, products = {}, set(), set()
    for item in actions:
        number = item["Id"]
        require(type(number) is int and number >= 0 and number not in ids,
                "ID di operazione ambiguo")
        ids.add(number)
        outputs = item["ProducedItems"]
        require(isinstance(outputs, list) and outputs
                and all(isinstance(s, str) and s.strip() for s in outputs),
                "Prodotti assenti")
        key = tuple(sorted(s.replace("/", "\\").casefold() for s in outputs))
        require(len(key) == len(set(key)) and products.isdisjoint(key),
                "Prodotto ripetuto nel piano")
        products.update(key)
        for field in ("CommandPath", "CommandVersion", "CommandArguments",
                      "StatusDescription", "Type", "WorkingDirectory"):
            require(isinstance(item[field], str), "Operazione incompleta")
        by_product[key] = item
    return by_product


def compare(first, second):
    """Descrive i due piani. Non determina la validità dei prodotti per UBT."""
    old, new = plan(first), plan(second)
    require(old.keys() >= new.keys() and old.keys() & new.keys(),
            "Confrontare due tentativi sullo stesso insieme di prodotti")
    for key, current in new.items():
        previous = old[key]
        fields = ("Type", "StatusDescription", "CommandPath", "CommandVersion",
                  "WorkingDirectory", "ResponseFileContents")
        if current["Type"] != "WriteMetadata":
            fields += ("CommandArguments",)
        require(all(previous.get(f) == current.get(f) for f in fields),
                "Azioni comuni incompatibili")
    times, counts, pch = [], Counter(), []
    for key in old.keys() - new.keys():
        item = old[key]
        phase = "Passo" + str(item["Id"])
        receipt = first.parent / (phase + ".process.json")
        if not receipt.is_file():
            counts["senza_ricevuta"] += 1
            continue
        result = json.loads(receipt.read_bytes())
        seconds = result["secondi"]
        require(result["fase"] == phase and type(result["codice"]) is int
                and type(seconds) in (float, int) and math.isfinite(seconds)
                and seconds >= 0 and isinstance(result["arresto"], str),
                "Ricevuta incoerente")
        if result["codice"] or result["arresto"]:
            counts["non_riuscite"] += 1
            continue
        times.append(seconds)
        if item["StatusDescription"].startswith("SharedPCH."):
            pch.append(seconds)
    return {
        "prima": len(old), "dopo": len(new), "assenti_nel_secondo": len(old) - len(new),
        "riuscite_nel_primo": len(times), "senza_ricevuta": counts["senza_ricevuta"],
        "non_riuscite": counts["non_riuscite"],
        "secondi_precedenti": round(math.fsum(times), 3),
        "di_cui_pch": round(math.fsum(pch), 3),
    }


def header_counts(folder):
    """Conta gli oggetti MSVC che hanno visto ogni intestazione di Eidolon."""
    tally = Counter()
    seen = set()
    for path in sorted(folder.glob("*.dep.json")):
        data = json.loads(path.read_bytes())["Data"]
        source = data["Source"].replace("\\", "/").casefold()
        require(source and source not in seen, "Unità mancante o ripetuta")
        seen.add(source)
        require(isinstance(data["Includes"], list), "Lista di inclusioni mancante")
        touched = set()
        for include in data["Includes"]:
            _, match, relative = include.replace("\\", "/").casefold().rpartition(
                "/source/eidolon/")
            if match and relative.endswith((".h", ".hpp")):
                require(".." not in relative.split("/") and ":" not in relative,
                        "Includere soltanto riferimenti interni")
                touched.add(relative)
        tally.update(touched)
    require(seen and tally, "Mancano le dipendenze locali del modulo Eidolon")
    return {"unita": len(seen), "intestazioni_piu_usate": dict(
        sorted(tally.items(), key=lambda entry: (-entry[1], entry[0]))[:10])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prima", type=Path, help="Primo azioni.json accanto alle ricevute")
    parser.add_argument("--dopo", type=Path, help="Secondo azioni.json per lo stesso target")
    parser.add_argument("--dipendenze", type=Path, help="Cartella MSVC del modulo Eidolon")
    options = parser.parse_args()
    if bool(options.prima) != bool(options.dopo):
        parser.error("Specificare insieme --prima e --dopo")
    try:
        report = {"glb": image_report(sources()), "esempio": facade_report()}
        if options.dipendenze:
            report["dipendenze"] = header_counts(options.dipendenze)
        if options.prima:
            report["piani"] = compare(options.prima, options.dopo)
    except (OSError, KeyError, TypeError, ValueError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
