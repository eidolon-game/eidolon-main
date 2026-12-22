"""Read fourteen already fetched, pinned commits in eidolon-main. Never fetch or write assets."""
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
    127: '255a51649372993940a3aa42aed6482cdc95cb89',
    129: '12829d0ff18d2b71a8f66a9fad9079ea2296cc58',
    131: 'd43194c101095c17cf4bc419fcb140b884d169c1',
    133: '7611a0b304c8b943a9ad95e1ad7611c6657ecea0',
    135: '49b7c01831a0f96f08ac4ef673f4a7d1e442a55c',
    137: '36ff34aa7a9d71231da6467c493475c724c127dc',
    139: 'c86348d4f3979f2aada21353f7a402f353cf881e',
}
CONTEXT = {112: [], 115: ['Kael'], 117: ['Veyr'], 119: ['Catacombs'],
           121: ['Grate'], 123: ['Court', 'Descent'], 125: ['MineBorer body and legs'],
           127: [], 129: ['Hall','Veyr','Descent'], 131: ['Hall','Veyr','Court'],
           133: ['art.js torch() L121-L140'],
           135: ['art.js L230-L239', '#113 wall geometry and pivot'],
           137: ['build_recruit_bed L852-L920', 'bunk variant undecided'],
           139: ['build_registration_desk L704-L789', 'read-only support for study 15']}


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
    inventory = {}
    for p in git('ls-tree','-r','--name-only',BASE,'--','ContentSource/FirstDescent',
                 'ContentSource/FirstDescentRig').decode().splitlines():
        if not p.endswith('.glb'):
            continue
        blob=git('cat-file','blob',BASE+':'+p)
        n=struct.unpack_from('<I',blob,12)[0]
        gltf=json.loads(blob[20:20+n])
        inventory[p]=dict(sha256=sha256(blob).hexdigest(),clips=len(gltf.get('animations',[])))
    assert len(inventory)==9 and sum(v['clips'] for v in inventory.values())==1
    assert inventory['ContentSource/FirstDescentRig/SK_CrawlerStrike.glb']['clips']==1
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
    pairs = list(combinations(files, 2))
    assert all(not files[a].intersection(files[b]) for a,b in pairs)
    for key in ('source','source_sha256','candidate','sha256'):
        assert len(set(item[key] for item in items)) == (12 if key.startswith("source") else 14)
    common = {k:dict(identical=len(set(v.values())) == 1, hashes=v)
              for k,v in names.items() if len(v) > 1}
    candidate = dict(textures((Path(__file__).parent/'GuildLedger.glb').read_bytes()))
    assert len(candidate)==3 and not set(candidate).intersection(names)
    source = 'Studio/Tools/recovery/guild-ledger/make.py'
    context = 'Studio/Tools/environment/build_first_descent_props.py'
    path = str(Path(__file__).parent.relative_to(ROOT)/'GuildLedger.glb')
    assert [x['pr'] for x in items if x['source']==context]==[137,139]
    assert not any(x['source']==source for x in items)
    assert items[-1]['sha256']=='43ef6736b2fa5e946c194ff4b76a9c13c72effefa65f875709fac8b99f0c8c46'
    assert sorted(x['pr'] for x in items if x['source'].endswith('/art.js'))==[133,135]
    assert all(not any(Path(p).parent==Path(path).parent or p==source for p in paths)
               for paths in files.values())
    kit={}
    for obj in ('Arco','Parete','Pilastro','Lastricato'):
        ref='86ce85a4c02ac785e16d1876e33fc754188a8fd6'
        name='ContentSource/FirstDescentStone/SM_A01_'+obj+'.glb'
        kit[name]=sha256(git('cat-file','blob',ref+':'+name)).hexdigest()
    route={item['pr']:item['candidate'] for item in items if item['pr'] not in (112,125)}
    recipe=git('cat-file','blob',BASE+':'+context).decode()
    assert 'def build_registration_desk()' in recipe.splitlines()[703]
    assert 'def build_recruit_bed()' in recipe.splitlines()[851]
    assert 'SM_Guild_RegistrationDesk' in recipe
    assert 'SM_Guild_Ledger' in recipe and '["SM_Guild_Ledger"]' in recipe
    assert '(-0.33, -0.06, 1.05), "rotation_z_deg": 7.0' in recipe.splitlines()[31]
    pending=['SM_Abyss001_CheckpointBrazier','SM_Abyss001_SurfaceExitMarker']
    assert all(q in recipe for q in pending)
    reserved=['Kael','Crawler',*kit]
    assert len(route)==12 and len(reserved)==6 and len(pairs)==91
    scope=dict(window='First minute + #111 A to start of K, through 05:00 including dependencies',
               unit='visual family, no alternate versions, instances, audio or shots',
               external_studies_before=route,other_scopes=reserved,selected='SM_Guild_Ledger',
               previous_total=18,selected_basis='Confirmed relative to desk in source, unverified in game',
               identified=len(route)+len(reserved)+1,external_studies_now=len(route)+1,
               conditional_recipes_outside_count=pending,other_floors_or_unplaced=[112,125],
               game_clearances_awarded_here=0)
    return dict(route_scope=scope, animation_inventory=inventory, study_15_images=candidate, new_image_names_in_common=[], study_15_source=source,
                study_15_path=path, study_15_directory_conflicts=[], base=BASE, drafts=items,
                same_file_read_only={'art.js':{'133':[121,140],'135':[230,239]},
                    context:{'137':[852,920],'139':[704,789],'study_15_pose':[32,1454,1471,1472,1474]}},
                read_only_kit=dict(pr=113,commit=ref,sha256=kit),
                pairs=len(pairs), overlapping_paths=[],
                repeated_image_names=common, proposed_sequence='checkpoint.md')


if __name__ == '__main__':
    Path(sys.argv[1]).write_text(json.dumps(audit(), indent=2)+'\n')
