"""Conserva i sorgenti Content_Raw di La Gola fuori da Git e verifica i byte riletti."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import stat


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def reserved(part):
    if hasattr(os.path, 'isreserved'):
        return os.path.isreserved(part)
    return os.name == 'nt' and Path(part).is_reserved()


def verify_path(root, key):
    parts = key.split('/')
    if len(parts) < 2 or parts[0] != 'Content_Raw' or '\\' in key or ':' in key:
        raise ValueError(f'Percorso non autorizzato {key}')
    target = root
    for part in parts:
        if part in ('', '.', '..') or part.endswith((' ', '.')) or reserved(part):
            raise ValueError(f'Nome non valido {key}')
        target /= part
        try:
            attributes = target.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(attributes.st_mode) or getattr(attributes, 'st_file_attributes', 0) & 0x400:
            raise ValueError(f'Collegamento nel percorso {key}')
    if not target.resolve().is_relative_to(root):
        raise ValueError(f'Percorso esterno {key}')
    return target


def check_index(index):
    if not isinstance(index, dict) or not index:
        raise ValueError('Indice mancante o vuoto')
    seen = set()
    for key, sha in index.items():
        if not isinstance(sha, str) or not re.fullmatch('[0-9a-f]{64}', sha):
            raise ValueError(f'Impronta non valida {key}')
        if key.casefold() in seen:
            raise ValueError(f'Percorso duplicato {key}')
        seen.add(key.casefold())


def conserve(source, destination, index, verify_only=False):
    check_index(index)
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if source.is_relative_to(destination) or destination.is_relative_to(source):
        raise ValueError('Radici sovrapposte')
    if any((folder / '.git').exists() for folder in (destination, *destination.parents)):
        raise ValueError('La consegna dei sorgenti deve restare fuori da Git')
    planned = []
    for key, sha in sorted(index.items()):
        src = verify_path(source, key)
        dst = verify_path(destination, key)
        if not src.is_file():
            raise FileNotFoundError(key)
        if dst.exists():
            if digest(src) != sha:
                raise RuntimeError(f'Originale cambiato {key}')
            if not dst.is_file() or digest(dst) != sha:
                raise RuntimeError(f'Conflitto nella destinazione {key}')
        elif verify_only:
            raise FileNotFoundError(key)
        else:
            planned.append((key, src, dst, sha))
    for pos, (key, src, dst, sha) in enumerate(planned, 1):
        if digest(src) != sha:
            raise RuntimeError(f'Originale cambiato {key}')
        dst.parent.mkdir(parents=True, exist_ok=True)
        verify_path(destination, key)
        with src.open('rb') as reader, dst.open('xb') as writer:
            shutil.copyfileobj(reader, writer, 1024 * 1024)
        if digest(dst) != sha:
            raise RuntimeError(f'Impronta diversa dopo la copia {key}')
        if pos % 200 == 0:
            print(f'Copiati e riletti {pos}/{len(planned)}', flush=True)
    return len(index), len(planned)


def distinct_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f'Chiave ripetuta {key}')
        out[key] = value
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('index', type=Path)
    parser.add_argument('--verifica', action='store_true')
    args = parser.parse_args()
    result = conserve(args.source, args.destination, json.loads(args.index.read_text(encoding='utf-8'), object_pairs_hook=distinct_pairs), args.verifica)
    print(f'Verificati {result[0]} originali, aggiunti {result[1]}')


if __name__ == '__main__':
    main()
