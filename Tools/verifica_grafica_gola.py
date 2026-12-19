"""Confronta gli indici privati di Grafica Gola con una copia di gioco ripristinata."""
import argparse
import csv
from collections import Counter
import hashlib
import json
from pathlib import Path


def leggi(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def impronta(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def verifica(root, project, report):
    folder = root / 'Manifesti'
    registro = leggi(folder / 'esito.json')
    modelli, origini, pacchetti = [], set(), set()
    for name in ('02_esterni_interni.json', '03_ambienti.json'):
        file = folder / name
        if impronta(file) != registro['manifesti'][name]['sha256']:
            raise ValueError(f'Indice discordante {name}')
        modelli.extend(leggi(file)['modelli'])
    with (root / 'Pacchetti.csv').open(encoding='utf-8-sig', newline='') as f:
        indice = {r['Destinazione']: r['SHA256_indice'] for r in csv.DictReader(f, delimiter=';')}
    if len(modelli) != registro['modelli']:
        raise ValueError('Conteggio dei modelli discordante')
    esiti = []
    errori = 0
    base = (project / 'Content/Eidolon').resolve(strict=True)
    for m in modelli:
        if m['sorgente'] in origini:
            raise ValueError('Sorgente ripetuta')
        origini.add(m['sorgente'])
        stato = 'variante senza destinazione nel manifesto'
        for target in m['pacchetti']:
            rel = target['percorso']
            file = (project / rel).resolve()
            if not file.is_relative_to(base) or file.suffix != '.uasset' or file in pacchetti:
                raise ValueError(f'Destinazione non ammessa o ripetuta {rel}')
            pacchetti.add(file)
            if indice.get(rel) != target['sha256'] or not file.is_file() or impronta(file) != target['sha256']:
                stato = 'non verificato'
                errori += 1
            elif stato != 'non verificato':
                stato = 'pacchetti verificati'
        esiti.append((m['gruppo'], m['sorgente'], m['sha256'], stato,
                      ' | '.join(p['percorso'] for p in m['pacchetti'])))
    if len(pacchetti) != registro['pacchetti_unreal']:
        raise ValueError('Conteggio dei pacchetti discordante')
    if report:
        # Non sostituire i rapporti di una verifica precedente.
        with report.open('x', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(('Gruppo', 'Sorgente', 'SHA256_manifesto', 'Esito', 'Pacchetti'))
            writer.writerows(esiti)
    print(f'{len(origini)} modelli censiti, {len(pacchetti)} destinazioni, {errori} non verificate')
    for gruppo in sorted(set(r[0] for r in esiti)):
        print(gruppo, dict(Counter(r[3] for r in esiti if r[0] == gruppo)))
    if errori:
        raise ValueError('Riscontro incompleto')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('indici', type=Path)
    parser.add_argument('--progetto', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--rapporto', type=Path)
    args = parser.parse_args()
    verifica(args.indici, args.progetto, args.rapporto)
