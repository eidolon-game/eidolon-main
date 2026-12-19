"""Ricompone in un solo progetto i quattro lotti locali autorizzati."""
import argparse
import json
from pathlib import Path

import ripristina_consegna as delivery


# Non sostituire Kael con la prima esportazione senza i materiali corretti.
LOTS = (
    ("Ripristino-c9c0f411686c", "pacchetti.json", 2710,
     "d04d174b4a76896503d924bacf5540c8c1be1de9f9c13a1ad1048e4eaf083915", {}),
    ("Ripristino-c9c0f411686c", "dati-gola.json", 3,
     "09f430044e11c3591069f7b700d2497dae75e717a9c772abd77fc1ca0bfa069f", {"dati_gola": True}),
    ("Personaggi-b4cdafc", "Comparse.json", 111,
     "5cc36d0e610187ef9733ed80770e60777f20f453b0e442659f0a404530988482", {"personaggi": True}),
    ("Kael-materiali-b58ff28", "Kael.json", 49,
     "8a1320813e6c874d6a79fb1384fe274b176d18a2bdb0978fa060ff1be2ad32b1", {"personaggi": True}),
)


def prepare(directory, verify_only=False):
    base = directory.resolve(strict=True)
    root = delivery.ROOT.resolve()
    if base.is_relative_to(root) or root.is_relative_to(base):
        raise ValueError("Tenere la consegna fuori dal progetto e viceversa")
    plan = []
    destinations = set()
    for folder, name, count, checksum, options in LOTS:
        index = (base / folder / name).resolve(strict=True)
        source = (base / folder / "Risorse").resolve(strict=True)
        if not index.is_relative_to(base) or not source.is_relative_to(base):
            raise ValueError("Percorso esterno alla consegna")
        if delivery.digest(index) != checksum:
            raise ValueError("Indice non riconosciuto " + name)
        records = json.loads(index.read_bytes())
        if len(records) != count:
            raise ValueError("Lotto incompleto " + name)
        for rel, expected in records.items():
            src = (source / rel).resolve(strict=True)
            out = (root / rel).resolve()
            if not src.is_relative_to(source) or not out.is_relative_to(root) or out in destinations:
                raise ValueError("Destinazione non valida o ripetuta " + rel)
            destinations.add(out)
            if delivery.digest(src) != expected:
                raise ValueError("Impronta sorgente diversa " + rel)
            if out.exists() or verify_only:
                if not out.is_file() or delivery.digest(out) != expected:
                    raise RuntimeError("Destinazione mancante o diversa " + rel)
        print(name, len(records), "sorgenti verificate", flush=True)
        plan.append((source, index, options))
    # Nessuna copia prima di aver verificato tutti i lotti e gli eventuali conflitti.
    if not verify_only:
        for source, index, options in plan:
            delivery.restore(source, index, **options)
    print("Risorse del progetto verificate", len(destinations))
    return len(destinations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("consegna", type=Path)
    parser.add_argument("--verifica", action="store_true", help="Confronta anche le destinazioni senza scrivere")
    args = parser.parse_args()
    prepare(args.consegna, args.verifica)
