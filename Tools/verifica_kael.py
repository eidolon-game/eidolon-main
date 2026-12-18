"""Verifica due GLB privati contro le impronte di Eidolon Tools, checkpoint 4b893e2."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

FILES = {
    'Kael_Guild15.glb': 'a1864c9eab12b86b7e7527bb5c2640a2c3d2b55a87d7dd822955a8c965b231d2',
    'Kael_Guild15_Fit.glb': '2225dd9454c879133f364a24a4d8cc270a4782c055d372a63872a720b4f876c7',
}
CLIPS = {
    'Idle': '3115761d18bf9be08b9a15b20ebabc00f15408a95e60abbd78726b23f3e786a9',
    'Walk': '43ff750a75636284ae6d2a8a3c27fca056e157605ce4f836205eda1df75a1239',
    'Guild15': '6af8b869a232c9c03fdad95f5a0884d0c548f3c8ebd180220aaf0c9dda3af68e',
    'Start': '1fd45b024aea60607525dd91ce8effa08c7cf3f649ebec1913394503e1b9019b',
    'Stride': '6413dcd7938cfa375c10d2f2317b207b34dea66874eb24cac769a7a4c58f7705',
    'TurnLeft90': 'a6e4dd876877504d754d0ab2b68e1e03e6f2323adeea388d00d4b6f28b69dab0',
    'Approach': '10af4b8ac351e7f4437beb11420d9d8afe3f1da0ccfd5fbaaacad8325f2de607',
    'Brake': '89f040461830eb70a9321bb95502d3129253f64bdbc215409bb8f0ea3700acdf',
}


def fingerprints(buf):
    if len(buf) < 28:
        raise ValueError('File GLB incompleto')
    magic, version, size, header, kind = struct.unpack_from('<4sIII4s', buf)
    if (magic, version, size, kind) != (b'glTF', 2, len(buf), b'JSON'):
        raise ValueError('Intestazione GLB')
    if header + 28 > size or header % 4:
        raise ValueError('Dimensione JSON')
    doc = json.loads(buf[20:20 + header])
    binary_size, binary_kind = struct.unpack_from('<I4s', buf, 20 + header)
    data = memoryview(buf)[28 + header:]
    if binary_kind != b'BIN\0' or len(data) != binary_size:
        raise ValueError('Segmento binario')
    if len(doc['skins']) != 1 or len(doc['skins'][0]['joints']) != 17:
        raise ValueError('Scheletro')
    results = {}
    for anim in doc['animations']:
        name = anim['name']
        if name in results:
            raise ValueError('Nome duplicato')
        # Stesso ordine di campi della prova indipendente in pilot/r03/proof/independent.
        h = hashlib.sha256()
        for channel in anim['channels']:
            sampler = anim['samplers'][channel['sampler']]
            h.update(json.dumps([channel['target'], sampler['interpolation']], sort_keys=True).encode())
            for key in ('input', 'output'):
                a = doc['accessors'][sampler[key]]
                view = doc['bufferViews'][a['bufferView']]
                start = view.get('byteOffset', 0)
                end = start + view['byteLength']
                if view['buffer'] != 0 or not 0 <= start < end <= len(data):
                    raise ValueError('Riferimento ai dati')
                h.update(json.dumps([a['count'], a['type'], a['componentType'], a.get('byteOffset', 0)]).encode())
                h.update(data[start:end])
        results[name] = h.hexdigest()
    return results


def check(directory):
    ok = True
    for name, expected in FILES.items():
        p = directory / name
        if not p.is_file():
            print(name, 'non verificato')
            ok = False
            continue
        buf = p.read_bytes()
        digest = hashlib.sha256(buf).hexdigest()
        print(name, digest, len(buf), flush=True)
        try:
            clips = fingerprints(buf)
        except (ValueError, KeyError, TypeError, IndexError, struct.error) as error:
            print(name, 'GLB non valido', error)
            ok = False
            del buf
            continue
        different = sorted(k for k in set(CLIPS) | set(clips) if clips.get(k) != CLIPS.get(k))
        if digest != expected or different:
            ok = False
            print('non verificato, clip diverse', different)
        else:
            print('PASS', name, '17 articolazioni, otto clip', ', '.join(clips))
        del buf
    return ok


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    raise SystemExit(0 if check(parser.parse_args().directory) else 1)
