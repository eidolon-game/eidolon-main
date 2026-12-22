"""Read nine already fetched, pinned commits in eidolon-main. Never fetch or write assets."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import struct
from subprocess import check_output
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = 'adb3f4ba07edd885ff24a4c2e19faa42d2294117'
HEADS = {
    112: 'b8f17657defaa3d8dd79486719dd4ef9c1c064a3',
    115: 'c29429362a13ff53b868429ceea04cbe0a30da2d',
    117: '4252d8415e04f7dfefa44b4ae3a0c30124d8bd4b',
    119: '004509def49461259b2aa494f93538ef0803b2e6',
    121: '0071deac630494475ec3cf1aae143e95efc2c0b1',
    123: 'fb97d0805950ce320ae9d89e30029aa21f6d7930',
    125: '12bc76ff008d7780d00986b2465d9ef3c4ba90db',
    129: '12829d0ff18d2b71a8f66a9fad9079ea2296cc58',
    127: '255a51649372993940a3aa42aed6482cdc95cb89',
}
CONTEXT = {112: [], 115: ['Kael'], 117: ['Veyr'], 119: ['Catacombs'],
           121: ['Grate'], 123: ['Court', 'Descent'], 125: ['MineBorer body and legs'],
           127: [], 129: ['Hall','Veyr','Descent']}


def git(*args):
    return check_output(['git', '--no-lazy-fetch', '--no-replace-objects', *args], cwd=ROOT)


def textures(blob):
    size = struct.unpack_from('<I', blob, 12)[0]
    doc = json.loads(blob[20:20+size])
    data = blob[28+size:]
    for image in doc.get('images', []):
        if 'name' in image:
            view = doc['bufferViews'][image['bufferView']]
            start = view.get('byteOffset', 0)
            yield image['name'], sha256(data[start:start+view['byteLength']]).hexdigest()


def audit():
    items, files, names = [], {}, defaultdict(dict)
    for pr, sha in sorted(HEADS.items()):
        paths = git('diff', '--name-only', BASE, sha).decode().splitlines()
        files[pr] = set(paths)
        path, = [p for p in paths if p.endswith('.glb')]
        manifest = str(Path(path).with_name('manifest.json'))
        m = json.loads(git('cat-file', 'blob', sha+':'+manifest))
        source = m['source']
        blob = git('cat-file', 'blob', sha+':'+path)
        digest = sha256(blob).hexdigest()
        assert digest in json.dumps(m), pr
        items.append(dict(pr=pr, commit=sha, files=len(paths), candidate=path,
                          sha256=digest, bytes=len(blob), source=source['path'],
                          source_sha256=source['sha256'], context=CONTEXT[pr]))
        for name, img_hash in textures(blob):
            names[name][str(pr)] = img_hash
    for name, img_hash in textures(git('cat-file','blob',BASE+':ContentSource/FirstDescent/SM_Descent_Descent.glb')):
        names[name]['Descent master'] = img_hash
    pairs = list(combinations(files, 2))
    assert all(not files[a].intersection(files[b]) for a,b in pairs)
    for key in ('source','source_sha256','candidate','sha256'):
        assert len(set(item[key] for item in items)) == 9
    common = {k:dict(identical=len(set(v.values())) == 1, hashes=v)
              for k,v in names.items() if len(v) > 1}
    candidate = dict(textures((Path(__file__).parent/'Descent.glb').read_bytes()))
    assert len(candidate)==9 and not set(candidate).intersection(names)
    source = 'ContentSource/FirstDescent/SM_Descent_Descent.glb'
    path = str(Path(__file__).parent.relative_to(ROOT)/'Descent.glb')
    assert all(x['source']!=source for x in items)
    assert all(not any(Path(p).parent==Path(path).parent or p==source for p in paths)
               for paths in files.values())
    return dict(study_10_images=candidate, new_image_names_in_common=[], study_10_source=source,
                study_10_path=path, study_10_directory_conflicts=[], base=BASE, drafts=items,
                pairs=len(pairs), overlapping_paths=[],
                repeated_image_names=common, proposed_sequence='checkpoint.md')


if __name__ == '__main__':
    Path(sys.argv[1]).write_text(json.dumps(audit(), indent=2)+'\n')
