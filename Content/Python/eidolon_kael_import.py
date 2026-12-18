"""Importazione di prova del GLB di Kael in una copia isolata del progetto."""
import os
from pathlib import Path
import hashlib
import unreal

base = '/Game/Eidolon/Characters/Kael/R03Fit'
expected = {'Idle': 3., 'Walk': 1., 'Guild15': 15., 'Start': 1., 'Stride': 1.25,
            'TurnLeft90': 3.75, 'Approach': 3.125, 'Brake': 1.875}
digest = '2225dd9454c879133f364a24a4d8cc270a4782c055d372a63872a720b4f876c7'
assets = unreal.EditorAssetLibrary


def note(text):
    unreal.log_warning('[KAEL] ' + str(text))


def ingest():
    src = Path(os.environ['EIDOLON_KAEL']) / 'Kael_Guild15_Fit.glb'
    if hashlib.sha256(src.read_bytes()).hexdigest() != digest:
        raise ValueError('Modello non riconosciuto')
    if assets.list_assets(base, recursive=True, include_folder=False):
        raise ValueError('Destinazione occupata')
    task = unreal.AssetImportTask()
    task.filename = str(src)
    task.destination_path = base
    task.replace_existing = False
    task.automated = True
    task.save = True
    # Stessa combinazione del test a due clip, per tenere insieme tutte le parti del corpo.
    pipeline = unreal.InterchangeGenericAssetsPipeline()
    textures = pipeline.get_editor_property('material_pipeline').get_editor_property('texture_pipeline')
    textures.set_editor_property('allow_non_power_of_two', True)
    pipeline.mesh_pipeline.set_editor_property('build_nanite', False)
    pipeline.mesh_pipeline.set_editor_property('combine_skeletal_meshes_behavior',
                                              unreal.InterchangeCombineSkeletalMeshesBehavior.BY_SKELETON)
    stack = unreal.InterchangePipelineStackOverride()
    stack.add_pipeline(pipeline)
    task.options = stack
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    note(f'Oggetti generati {len(task.imported_object_paths)}')
    if not assets.save_directory(base, only_if_is_dirty=False, recursive=True):
        raise RuntimeError('Salvataggio fallito')


def inspect():
    seen = set()
    bound = set()
    meshes = []
    targets = {}
    issues = []
    for path in sorted(assets.list_assets(base, recursive=True, include_folder=False)):
        kind = str(assets.find_asset_data(path).asset_class_path.asset_name)
        if kind not in ('SkeletalMesh', 'AnimSequence'):
            continue
        obj = assets.load_asset(path)
        if not obj:
            issues.append(path)
            continue
        if obj.get_path_name().split('.')[0] != path.split('.')[0]:
            continue  # Redirector lasciato dalla rinomina.
        if not isinstance(obj, (unreal.SkeletalMesh, unreal.AnimSequence)):
            continue
        skeleton = obj.get_editor_property('skeleton')
        if not skeleton:
            issues.append('Scheletro mancante ' + path)
            continue
        bound.add(skeleton.get_path_name())
        if isinstance(obj, unreal.SkeletalMesh):
            bounds = obj.get_bounds()
            height = bounds.box_extent.z * 2
            note(f'Mesh {path} altezza {height:.2f} centro {bounds.origin} materiali {len(obj.get_editor_property("materials"))}')
            meshes.append(path)
            targets[path] = base + '/SK_Kael'
            if not (170 < height < 195):
                issues.append('Scala ' + path)
        else:
            t = obj.get_play_length()
            note(f'Clip {path} durata {t:.4f}')
            role = obj.get_name().removeprefix('Kael_Guild15_Fit').lstrip('_').removeprefix('A_Kael_')
            if role in seen or role not in expected or abs(t - expected[role]) > 0.045:
                issues.append('Clip da verificare ' + role)
            seen.add(role)
            targets[path] = base + '/A_Kael_' + role
    note(f'Scheletri {bound}')
    if len(bound) != 1 or len(meshes) != 1 or seen != set(expected) or issues:
        raise ValueError(f'Verificare mesh {len(meshes)}, clip mancanti {set(expected) - seen}, anomalie {issues}')
    if os.getenv('EIDOLON_KAEL_VERIFY') != '1':
        for path, target in targets.items():
            if path.split('.')[0] == target:
                continue
            if assets.does_asset_exist(target) or not assets.rename_asset(path, target):
                raise ValueError('Rinomina non riuscita ' + path)
        if not assets.save_directory(base, only_if_is_dirty=False, recursive=True):
            raise RuntimeError('Salvataggio finale fallito')
    for target in targets.values():
        obj = assets.load_asset(target)
        if not obj or obj.get_path_name().split('.')[0] != target:
            raise ValueError('Verificare il percorso ' + target)
    # Le sezioni glTF senza il flag per le mesh animate appaiono grigie in -game.
    import runpy
    check = runpy.run_path(str(Path(__file__).with_name('eidolon_materiali_personaggi.py')))
    check['ensure_materials'](write=os.getenv('EIDOLON_KAEL_VERIFY', '0') == '0')
    note('PASS modello e 8 animazioni')


if os.getenv('EIDOLON_KAEL_VERIFY', '0') == '0':
    ingest()
inspect()
