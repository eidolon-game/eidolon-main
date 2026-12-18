"""Importazione in una copia isolata. Il progetto di gioco riceve solo pacchetti verificati.

Impostare GOLA_ORIGINALI e GOLA_ANIMAZIONI_COMPARSE. Destinazione vuota,
oppure GOLA_VERIFICA_COMPARSE=1 per il solo controllo in un processo nuovo.
"""
import os
from pathlib import Path
import unreal

BASE = '/Game/LaGola/NPC/Umani'
CLIPS = BASE + '/Anim2'
BODIES = ['01_UomoAdulto', '02_DonnaAdulta', '03_UomoAnziano',
          '04_DonnaAnziana', '05_Ragazzo', '06_Ragazza']
ROLES = ['CivIdle', 'CivIdle2', 'CivIdle3', 'CivIdle4', 'CivRun', 'CivWalk',
         'Attack', 'Attack2', 'Hurt', 'Death', 'Talk', 'Work', 'Sit', 'Eat', 'Drink']
assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def note(message):
    unreal.log_warning('[COMPARSE] ' + str(message))


def require_asset(path, kind):
    obj = assets.load_asset(path)
    if not isinstance(obj, kind):
        raise RuntimeError('Controllare il pacchetto ' + path)
    return obj


def import_fbx(file, dest, skeleton=None, clips=False):
    task = unreal.AssetImportTask()
    task.filename = str(file)
    task.destination_path = dest
    task.replace_existing = False
    task.automated = True
    task.save = True
    opts = unreal.FbxImportUI()
    opts.set_editor_property('automated_import_should_detect_type', False)
    opts.import_mesh = not clips
    opts.import_as_skeletal = True
    opts.import_textures = not clips
    opts.import_materials = not clips
    opts.import_animations = clips
    opts.set_editor_property('create_physics_asset', False)
    if skeleton:
        opts.skeleton = skeleton
    if clips:
        opts.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION)
        opts.anim_sequence_import_data.set_editor_property('import_bone_tracks', True)
        opts.anim_sequence_import_data.set_editor_property('animation_length', unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    else:
        opts.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
        opts.skeletal_mesh_import_data.set_editor_property('import_morph_targets', True)
        opts.skeletal_mesh_import_data.set_editor_property('use_t0_as_ref_pose', False)
    task.options = opts
    tools.import_asset_tasks([task])
    note(f'{file.name} importati {len(task.imported_object_paths)} oggetti')


def build():
    if assets.list_assets(BASE, recursive=True, include_folder=False):
        raise RuntimeError('Usare un checkout isolato con Umani vuota')
    source = Path(os.environ['GOLA_ORIGINALI']) / 'NPC'
    motion = Path(os.environ['GOLA_ANIMAZIONI_COMPARSE'])
    files = [source / f'SK_Umano_{body}.fbx' for body in BODIES]
    if not all(p.is_file() for p in [motion, *files]):
        raise FileNotFoundError('Controllare i sei FBX e le animazioni')
    skeleton = None
    for f in files:
        import_fbx(f, BASE, skeleton)
        mesh = require_asset(BASE + '/' + f.stem, unreal.SkeletalMesh)
        actual = mesh.get_editor_property('skeleton')
        if not skeleton:
            skeleton = actual
            if not isinstance(skeleton, unreal.Skeleton):
                raise ValueError('Scheletro non generato')
        if actual != skeleton:
            raise ValueError('Scheletro non condiviso ' + f.name)
        note(mesh.get_name() + ' pronto')
    import_fbx(motion, CLIPS, skeleton, True)
    found = {}
    for path in assets.list_assets(CLIPS, recursive=True, include_folder=False):
        obj = assets.load_asset(path)
        if not isinstance(obj, unreal.AnimSequence):
            continue
        name = obj.get_name()
        role = name.replace('|', '_').split('_')[-1]
        if role not in ROLES or role in found:
            raise ValueError('Nome ambiguo ' + name)
        found[role] = path
    if set(found) != set(ROLES):
        raise ValueError('Clip da verificare ' + str(sorted(set(ROLES) - set(found))))
    for role, src in found.items():
        dest = CLIPS + '/A_Umano_' + role
        if src.split('.')[0] != dest and not assets.rename_asset(src, dest):
            raise RuntimeError('Rinomina non riuscita ' + role)
    if not assets.save_directory(BASE, only_if_is_dirty=False, recursive=True):
        raise RuntimeError('Verificare il salvataggio')


def inspect():
    unique = set()
    for body in BODIES:
        mesh = require_asset(BASE + '/SK_Umano_' + body, unreal.SkeletalMesh)
        height = mesh.get_bounds().box_extent.z * 2
        morphs = len(mesh.get_editor_property('morph_targets') or [])
        note(f'{body} altezza {height:.2f} cm, morph {morphs}')
        if not (90 <= height <= 240) or not morphs:
            raise ValueError('Scala o morph da verificare ' + body)
        unique.add(mesh.get_editor_property('skeleton').get_path_name())
    for name in ROLES:
        anim = require_asset(CLIPS + '/A_Umano_' + name, unreal.AnimSequence)
        unique.add(anim.get_editor_property('skeleton').get_path_name())
        duration = anim.get_play_length()
        if not 0.1 <= duration <= 12.0:
            raise ValueError('Durata non valida ' + name)
        note(f'{name} durata {duration:.3f}')
    if len(unique) != 1:
        raise ValueError('Gli scheletri non coincidono')
    note(f'PASS {len(BODIES)} corpi e {len(ROLES)} animazioni sullo stesso scheletro')


if os.getenv('GOLA_VERIFICA_COMPARSE') != '1':
    build()
inspect()
