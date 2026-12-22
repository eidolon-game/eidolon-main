"""Verifica offline con Python 3.10+. --browser richiede Playwright e Chromium."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def unique(pairs):
    result = {}
    for key, value in pairs:
        assert key not in result, ('chiave duplicata', key)
        result[key] = value
    return result


def read(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'), object_pairs_hook=unique)


def check_script(manifest, rows):
    """Confronto con i file al commit base. Terminare se il checkout non coincide."""
    found = set()
    for name, digest in manifest['copione_sha256'].items():
        path = ROOT / name
        assert path.is_file(), f'Copione assente. Eseguire dal checkout completo di {manifest["main"]} con questa bozza.'
        raw = path.read_bytes().replace(b'\r\n', b'\n')
        assert hashlib.sha256(raw).hexdigest() == digest, (name, 'revisione diversa')
        for line in raw.decode('utf-8').splitlines():
            if not line.startswith('- '):
                continue
            match = re.fullmatch(r'- (\w+) — (.+?): «(.+)»', line)
            assert match, (name, line)
            key, speaker, text = match.groups()
            assert key not in found, key
            row = rows[key]
            assert row['scene'] == key.split('_dl_')[0] and row['speaker'] == speaker, key
            assert row['it'] == text and row['type'] == 'dialogue', key
            found.add(key)
    assert len(found) == 318 and found == {k for k, r in rows.items() if r['type'] == 'dialogue'}
    return found


def check_review(rows, manifest, decisions):
    assert manifest['approvazioni_esplicite_nuove'] == []
    assert Counter(row['origin'] for row in rows.values()) == manifest['distribuzione']
    for number, item in enumerate(decisions, 1):
        assert item['numero'] == number
        assert all(rows[key]['segment'] == item['segment'] for key in item['ids'])
    for key, row in rows.items():
        assert [x['numero'] for x in decisions if key in x['ids']] == row['decision'], key
        if row['origin'] in ('proposal', 'script_it_draft_en', 'existing_it_draft_en'):
            assert row['editorial']['en'] == 'proposta' and row['status'] == 'proposta'
        if row['segment'] in ('C01', '02-A-D'):
            assert not re.search('Noah|Discrepanz|Discrepanc', row['it'] + row['en'])
    assert rows['ch_02_sc_004_dl_001']['display_speaker'] == {'it': 'Bambino', 'en': 'Child'}
    for lang in ('it', 'en'):
        assert 'Noah' not in rows['ch_02_sc_004_dl_002'][lang]
        assert 'Noah' in rows['ch_02_sc_004_dl_003'][lang]
    assert rows['ch_04_sc_001_dl_003']['speaker'] == 'Mostro'
    assert rows['noah_disappeared']['type'] == 'review_only'
    assert 'noah_disappeared' not in str(manifest['segmenti']['C22']['reading_order'])


def check():
    catalog = read('catalogo.json')
    manifest = read('manifest.json')
    chapters = read('mappa.json')
    rows = unique((r['id'], r) for r in catalog['rows'])
    assert manifest['main'] == catalog['main'] and len(rows) == 633
    assert len(chapters) == 30
    scenes = unique((s['scene'], s) for c in chapters for s in c['scenes'])
    assert len(scenes) == 84
    expected = check_script(manifest, rows)
    scripted = [i for s in scenes.values() for i in s['ids']]
    assert set(scripted) == expected and len(scripted) == len(expected)
    check_review(rows, manifest, read('regia.json'))
    assert len(manifest['segmenti']) == 32
    owners = unique((i, g) for g, p in manifest['segmenti'].items() for i in p['ids'])
    assert set(rows) == set(owners)
    for group, pack in manifest['segmenti'].items():
        for key in pack.get('shared', []):
            assert key in rows and owners[key] != group
    assert len(manifest['segmenti']['02-E-M']['ids']) == 76

    html = (HERE / 'anteprima.html').read_text(encoding='utf-8')
    match = re.search(r'<script type="application/json" id="catalog">(.*?)</script>', html, re.S)
    assert match
    data = json.loads(match[1], object_pairs_hook=unique)
    assert data['segmenti'] == manifest['segmenti'] and data['bindings'] == catalog['bindings']
    embedded = unique((r['id'], r) for r in data['rows'])
    assert set(embedded) == set(rows)
    required = {'id', 'it', 'en', 'scene', 'speaker', 'speaker_en', 'source', 'type'}
    for key, row in rows.items():
        assert row['segment'] == owners[key] and row['scene'] in scenes
        assert required <= embedded[key].keys()
        assert all(row[field] == value for field, value in embedded[key].items()), key
        assert row['source'] and row['source'][0].startswith('https://github.com/eidolon-game/eidolon-main/')
        assert all(row[f].strip() and '�' not in row[f] for f in required - {'source'}), key
        assert sorted(re.findall(r'{\w+}', row['it'])) == sorted(re.findall(r'{\w+}', row['en'])), key
        if 'action' in row:
            assert row['action'] in catalog['bindings'], key
    assert not re.search(r'\b(?:fetch|XMLHttpRequest|localStorage|sessionStorage)\b', html)
    print('PASS · 633 ID IT/EN · 318 battute · 84 scene · 32 segmenti · anteprima allineata')
    return html, manifest


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Eseguire senza -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', action='store_true')
    parser.add_argument('--segmento', help='Limita la prova browser a un segmento')
    args = parser.parse_args()
    html, manifest = check()
    if args.browser:
        from prove_lettura import run
        groups = list(manifest['segmenti'])
        if args.segmento:
            if args.segmento not in groups:
                parser.error('Segmento sconosciuto')
            groups = [args.segmento]
        report = run(html, groups)
        stats = report['segmenti'].values()
        print('Chromium', report['chromium'], '·', sum(r['sequenze']['percorsi'] for r in stats),
              'percorsi ·', sum(s['viste'] for r in stats for s in r['layout'].values()), 'viste')
