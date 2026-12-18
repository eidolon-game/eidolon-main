"""Verifica il registro privato dei bundle senza estrarre file o modificare i repository."""
import argparse
import csv
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess as sp


def digest(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
        return h.hexdigest()


def required_heads(ledger):
    expected = defaultdict(dict)
    for name in ('ref.tsv', 'destinazione.tsv'):
        with (ledger / name).open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f, delimiter='\t'):
                ref = 'refs/snapshot/' + row['UTC'] + '/' + row['ref'][5:]
                repo = row['repo']
                if not row['ref'].startswith('refs/') or ref in expected[repo]:
                    raise ValueError('Riferimento duplicato o inatteso')
                expected[repo][ref] = row['SHA']
    return expected


def check(directory, ledger):
    # Usare la tabella del commit che descrive la fotografia, anche dopo altri merge.
    expected = required_heads(ledger)
    with (ledger / 'bundle.tsv').open(encoding='utf-8', newline='') as f:
        records = list(csv.DictReader(f, delimiter='\t'))
    if len(records) != len(expected) or {r['repo'] for r in records} != set(expected):
        raise ValueError('Censimento dei bundle incompleto')
    for row in records:
        name = row['repo']
        if not name.replace('-', '').isalnum():
            raise ValueError('Nome di repository inatteso')
        path = (directory / (name + '.bundle')).resolve()
        if path.parent != directory.resolve() or path.stat().st_size != int(row['byte']):
            raise ValueError('Percorso o dimensione inattesi per ' + name)
        if digest(path) != row['SHA256']:
            raise ValueError('Impronta inattesa per ' + name)
        output = sp.check_output(['git', 'bundle', 'list-heads', str(path)]).decode()
        heads = {}
        for line in output.splitlines():
            sha, ref = line.split(' ', 1)
            if ref in heads:
                raise ValueError('Riferimento ripetuto ' + ref)
            heads[ref] = sha
        if heads != expected[name] or len(heads) != int(row['ref']):
            raise ValueError('Riferimenti diversi per ' + name)
        print('PASS', name, len(heads), 'riferimenti e SHA-256')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    folder = Path(__file__).resolve().parents[1] / 'docs' / 'migration'
    parser.add_argument('--registro', type=Path, default=folder)
    args = parser.parse_args()
    check(args.directory, args.registro)
