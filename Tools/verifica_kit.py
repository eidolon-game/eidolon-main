"""Confronta direttamente i manifest dei kit di revisione e del pilota con i blob Git."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import re
import subprocess as sp
from collections import Counter

SETS = [
    ('d9d1237f2f1f16bcac4c658a4134f08762f03a9d', 'previews/review_visual/SHA256SUMS', 'previews/review_visual/',
     '6998eef515d0940f34219ef87457055f434fb1d4f694a90d6cae98a89f3f100c'),
    ('4b893e2a3794a4bb720dc89da84a5ed3e80f5676', 'pilot/CHECKPOINT.sha256', '',
     '16bdedbf04ff254e774f724e244a272ef9205ad226dfe8f0cb1dbe0704b6b4ba'),
]


def index(raw, prefix):
    records = {}
    for line in raw.decode('utf-8-sig').splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r'([A-Fa-f0-9]{64}) [ *](.+)', line)
        if not match:
            raise ValueError('Riga del manifesto non valida')
        name = prefix + match[2]
        path = PurePosixPath(name)
        if '\\' in name or ':' in name or path.is_absolute() or '..' in path.parts or path.as_posix() != name or name in records:
            raise ValueError('Percorso doppio o inatteso ' + name)
        records[name] = match[1].lower()
    if not records:
        raise ValueError('Manifesto vuoto')
    return records


def verify(repo, revision, manifest, prefix, checksum):
    git = ['git', '--no-optional-locks', '-C', str(repo)]
    root = manifest.rsplit('/', 1)[0] + '/'
    tree = sp.check_output(git + ['ls-tree', '-r', '-z', revision, '--', root])
    blobs = {}
    for record in tree.strip(b'\0').split(b'\0'):
        head, name = record.split(b'\t', 1)
        mode, kind, oid = head.decode().split()
        if mode not in ('100644', '100755') or kind != 'blob':
            raise ValueError('Riferimento non ordinario')
        blobs[name.decode()] = oid
    raw = sp.check_output(git + ['cat-file', 'blob', blobs[manifest]])
    if hashlib.sha256(raw).hexdigest() != checksum:
        raise ValueError("Impronta inattesa per " + manifest)
    expected = index(raw, prefix)
    if not expected.keys() <= blobs.keys():
        raise ValueError(sorted(expected.keys() - blobs.keys())[:5])
    other = sorted(blobs.keys() - expected.keys() - {manifest})
    print(revision, manifest, hashlib.sha256(raw).hexdigest(), len(expected), 'fuori indice', other[:6], flush=True)
    total = 0
    groups = Counter()
    with sp.Popen(git + ['cat-file', '--batch'], stdin=sp.PIPE, stdout=sp.PIPE) as pipe:
        try:
            for path, digest in expected.items():
                oid = blobs[path]
                pipe.stdin.write((oid + '\n').encode())
                pipe.stdin.flush()
                actual, kind, size = pipe.stdout.readline().decode().split()
                if actual != oid or kind != 'blob':
                    raise ValueError(path)
                remaining = int(size)
                h = hashlib.sha256()
                while remaining:
                    data = pipe.stdout.read(min(remaining, 1024 * 1024))
                    if not data:
                        raise EOFError(path)
                    h.update(data)
                    remaining -= len(data)
                if pipe.stdout.read(1) != b'\n' or h.hexdigest() != digest:
                    raise ValueError('Impronta inattesa ' + path)
                total += int(size)
                groups[path[len(prefix):].split('/')[0]] += 1
        finally:
            pipe.stdin.close()
    if pipe.returncode:
        raise RuntimeError('Lettura Git incompleta')
    print('PASS', len(expected), 'file', total, 'byte', dict(sorted(groups.items())), flush=True)
    return expected, other


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tools', type=Path, help='Copia Git di eidolon-tools con i due checkpoint')
    opts = parser.parse_args()
    for args in SETS:
        verify(opts.tools, *args)
