"""Verifica offline l'inventario nel commit Git indicato. Nessuna modifica al progetto."""
import argparse
from collections import Counter
import csv
import io
from pathlib import Path
import subprocess


def check(repo, revision):
    def git(*args):
        return subprocess.check_output(['git', '--no-optional-locks', '-C', str(repo), *args])

    commit = git('rev-parse', '--verify', '--end-of-options', revision + '^{commit}').decode().strip()

    def table(name):
        raw = git('show', commit + ':docs/migration/' + name + '.tsv').decode('utf-8-sig')
        return list(csv.DictReader(io.StringIO(raw), delimiter='\t'))

    files = {}
    for entry in git('ls-tree', '-r', '-z', commit).split(b'\0'):
        if not entry:
            continue
        description, path = entry.split(b'\t', 1)
        files[path.decode()] = description.decode().split()[2]

    def require(condition, label):
        if not condition:
            raise ValueError(label)

    refs = table('ref')
    index = {(r['repo'], r['ref'], r['SHA']) for r in refs}
    revisions = {(r['repo'], r['SHA']) for r in refs}
    checkpoints = table('checkpoint')
    require(len(checkpoints) == len({(r['repo'], r['ramo']) for r in checkpoints}) == 10, 'Checkpoint')
    for row in checkpoints:
        require((row['repo'], 'refs/heads/' + row['ramo'], row['SHA']) in index, row['ramo'])

    prs = table('pr')
    files_pr = Counter((r['repo'], r['PR']) for r in table('file-pr'))
    commits_pr = Counter((r['repo'], r['PR']) for r in table('commit-pr'))
    keys = {(r['repo'], r['PR']) for r in prs}
    heads = {(r['repo'], r['ref'].split('/')[2]) for r in refs
             if r['ref'].startswith('refs/pull/') and r['ref'].endswith('/head')}
    require(len(keys) == len(prs) and keys == heads, 'PR o ref non censita')
    require(not (set(files_pr) | set(commits_pr)) - keys, 'Riga PR senza origine')
    for row in prs:
        key = row['repo'], row['PR']
        require((key[0], 'refs/pull/' + key[1] + '/head', row['SHA']) in index, key)
        require(files_pr[key] == int(row['file']), ('file PR', key))
        require(commits_pr[key] == int(row['commit']), ('commit PR', key))

    integrated = set()
    states = Counter()
    duplicates = 0
    for row in table('file'):
        revs = row['SHA_sorgenti'].split(',')
        for sha in revs:
            require((row['repo'], sha) in revisions, ('sorgente', sha))
        require(len(revs) == len(set(revs)), ('origine ripetuta', row['blob']))
        duplicates += len(revs) - 1
        states[row['stato']] += 1
        require(row['prova'] and row['dipendenza_o_motivo'], row['blob'])
        if row['stato'] == 'integrato':
            path = row['destinazione']
            require(files.get(path) == row['blob_destinazione'], ('destinazione modificata', path))
            expected = 'identico' if row['blob'] == files[path] else 'adattato'
            require(row['riscontro'] == expected, ('riscontro', path))
            if row['prova'].startswith('blob '):
                suffix = ' identico' if expected == 'identico' else ' con adattamenti'
                require(row['prova'] == 'blob ' + files[path] + suffix, ('prova non aggiornata', path))
            integrated.add(path)
        else:
            require(row['blob_destinazione'] == '-', row['blob'])

    print('Commit', commit)
    print('Righe ref', len(refs), 'PR', len(keys), 'checkpoint', len(checkpoints))
    print('Stati', dict(states), 'destinazioni', len(integrated))
    print('Ulteriori occorrenze dello stesso blob al medesimo percorso', duplicates)
    return files.keys() - integrated


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--commit', default='HEAD')
    options = parser.parse_args()
    for path in sorted(check(options.repo, options.commit)):
        print('File della destinazione fuori dalla tabella di importazione', path)
