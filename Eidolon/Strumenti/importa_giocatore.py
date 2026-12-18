"""Recupero locale del personaggio vestito della Gola dagli FBX originali su D:."""
import os
from pathlib import Path
import unreal as ue

ROOT = Path(os.environ["GOLA_ORIGINALI"])
EAL = ue.EditorAssetLibrary
AT = ue.AssetToolsHelpers.get_asset_tools()
DEST = "/Game/LaGola"
BODY = "Gola_Corpo"
HORSE = "Cavalcatura_Cavallo"
GEAR = ["Gola_Set_" + c for c in ("Spadaccino", "Scudiero", "Arciere", "Pistolero")]


def log(s):
    ue.log_warning("[GOLA_RIG] " + str(s))


def task(src, folder, kind, skeleton=None, clips=False):
    if not src.is_file():
        raise FileNotFoundError(src)
    t = ue.AssetImportTask()
    t.filename = src.as_posix()
    t.destination_path = folder
    t.replace_existing = False
    t.automated = True
    t.save = True
    opts = ue.FbxImportUI()
    opts.set_editor_property("automated_import_should_detect_type", False)
    opts.import_mesh = kind != "anim"
    opts.import_as_skeletal = kind != "static"
    opts.import_materials = kind == "rig"
    opts.import_textures = False
    opts.import_animations = clips
    opts.set_editor_property("mesh_type_to_import", {
        "static": ue.FBXImportType.FBXIT_STATIC_MESH,
        "rig": ue.FBXImportType.FBXIT_SKELETAL_MESH,
        "anim": ue.FBXImportType.FBXIT_ANIMATION
    }[kind])
    if skeleton:
        opts.skeleton = skeleton
    if kind == "static":
        opts.static_mesh_import_data.set_editor_property("convert_scene_unit", True)
        opts.static_mesh_import_data.set_editor_property("remove_degenerates", False)
        opts.static_mesh_import_data.set_editor_property("combine_meshes", True)
        opts.static_mesh_import_data.set_editor_property("auto_generate_collision", False)
    elif kind == "rig":
        opts.skeletal_mesh_import_data.set_editor_property("import_morph_targets", True)
        opts.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose", False)
        opts.set_editor_property("create_physics_asset", False)
    if clips:
        opts.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
        opts.anim_sequence_import_data.set_editor_property("animation_length", ue.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    t.options = opts
    AT.import_asset_tasks([t])
    return t.get_editor_property("imported_object_paths")


def folder(name):
    return DEST + "/Creatures/" + name


def rename_anims(name, source, skeleton):
    count = 0
    for p in EAL.list_assets(source, recursive=True):
        if str(EAL.find_asset_data(p).asset_class_path.asset_name) != "AnimSequence":
            continue
        a = EAL.load_asset(p)
        if a.get_editor_property("skeleton") != skeleton or a.get_play_length() <= 0:
            raise RuntimeError("Clip incompatibile " + p)
        label = a.get_name()
        if label.startswith("A_" + name + "_"):
            continue
        role = label.split("|")[-1].split("Armature_")[-1]
        for prefix in ("SK_" + name + "_Mixamo_Anim_", "SK_" + name + "_Anim_", "SK_" + name + "_", "Anim_"):
            role = role.removeprefix(prefix)
        dest = folder(name) + "/A_" + name + "_" + role
        if EAL.does_asset_exist(dest):
            continue
        if not EAL.rename_asset(p, dest) or not EAL.save_asset(dest, only_if_is_dirty=False):
            raise RuntimeError("Non salvata " + dest)
        count += 1
    log(f"{name} nuove clip {count}")


def rig(name, skeleton=None):
    dst = folder(name)
    path = dst + "/SK_" + name
    clips = name not in GEAR
    if not EAL.does_asset_exist(path):
        task(ROOT / "Creatures" / ("SK_" + name + ".fbx"), dst, "rig", skeleton, clips)
    mesh = EAL.load_asset(path)
    if not isinstance(mesh, ue.SkeletalMesh):
        raise RuntimeError("Scheletro mancante " + path)
    sk = mesh.get_editor_property("skeleton")
    if not sk or (skeleton and sk != skeleton):
        raise RuntimeError("Scheletro diverso " + name)
    if clips:
        rename_anims(name, dst, sk)
        for act in (("Idle", "Walk", "Run") if name in (BODY, HORSE) else ("Idle",)):
            if not EAL.does_asset_exist(dst + "/A_" + name + "_" + act):
                raise RuntimeError("Azione mancante " + name + " " + act)
    EAL.save_directory(dst, only_if_is_dirty=True, recursive=True)
    log("Pronto " + path)
    return sk


def prop(src):
    dst = DEST + "/" + src.parent.name
    path = dst + "/" + src.stem
    if not EAL.does_asset_exist(path):
        task(src, dst, "static")
    if not EAL.does_asset_exist(path):
        raise RuntimeError("Modello mancante " + path)


# Stesso importatore FBX degli originali, per preservare assi, morph e nomi dei take.
ue.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
def importa_soglia():
    # Secondo ingresso del ripristino. Nessuna modifica al corpo e ai completi esistenti.
    names = ["Cittadino_" + str(i) for i in range(1, 7)] + ["Esploratore_Smarrito"]
    names.extend(p.stem[3:] for p in sorted((ROOT / "Creatures").glob("SK_NPC_*.fbx")))
    static = {
        "Meshes": ["Argano_Marcio", "Esploratore_Smarrito", "Fauna_Pipistrello",
                   "Fauna_Scarabeo", "NPC_Brannoc", "NPC_Ghorza", "NPC_Maud", "NPC_Orwen",
                   "NPC_Oste", "NPC_Sela", "Scudo", "Soldato_Aurenne", "Spada_Corta"],
        "Weapons": ["W_Spada_Corta"],
        "Env": ["Pozzo_Gola", "Scale_Uscita", "Soglia_Carro"]
    }
    sources = [ROOT / group / ("SM_" + n + ".fbx") for group, items in static.items() for n in items]
    for src in sources + [ROOT / "Creatures" / ("SK_" + n + ".fbx") for n in names]:
        if not src.is_file():
            raise FileNotFoundError(src)
    errors = []
    for src in sources:
        try:
            prop(src)
            log("Pronto " + src.stem)
        except Exception as exc:
            errors.append(str(exc))
    for name in names:
        try:
            if not EAL.does_asset_exist(folder(name) + "/SK_" + name):
                rig(name)
            else:
                log("Gia presente " + name)
            if not EAL.does_asset_exist(folder(name) + "/A_" + name + "_Idle"):
                raise RuntimeError("Idle mancante " + name)
        except Exception as exc:
            log("Errore " + name + " " + str(exc))
            errors.append(str(exc))
        ue.SystemLibrary.collect_garbage()
    if errors:
        raise RuntimeError(str(errors))
    log(f"FINE Soglia {len(names)} personaggi e {len(sources)} modelli statici")


if os.environ.get("GOLA_IMPORTA_SOGLIA") == "1":
    importa_soglia()
else:
    base = EAL.load_asset("/Game/LaGola/M_Gola")
    if isinstance(base, ue.Material) and not all(base.get_editor_property(flag) for flag in ("used_with_skeletal_mesh", "used_with_morph_targets")):
        base.set_editor_property("used_with_morph_targets", True)
        base.set_editor_property("used_with_skeletal_mesh", True)
        if not EAL.save_loaded_asset(base, only_if_is_dirty=False):
            raise RuntimeError("Salvataggio materiale del protagonista")
    prop(ROOT / "Meshes" / ("SM_" + HORSE + ".fbx"))
    sk_body = rig(BODY)
    for item in GEAR:
        rig(item, sk_body)
        ue.SystemLibrary.collect_garbage()
    mix = folder(BODY) + "/Mixamo"
    if not EAL.does_asset_exist(folder(BODY) + "/A_Gola_Corpo_Leggero1"):
        task(ROOT / "Creatures/SK_Gola_Corpo_Mixamo.fbx", mix, "anim", sk_body, True)
        rename_anims(BODY, mix, sk_body)
    for act in ("Leggero1", "Leggero2", "Leggero3"):
        if not EAL.does_asset_exist(folder(BODY) + "/A_Gola_Corpo_" + act):
            raise RuntimeError("Attacco mancante " + act)
    rig(HORSE)
    def abilita_materiali():
        # Interchange può produrre direttamente UMaterial anche con un nome MI_.
        count = 0
        for gruppo, flag in [("Kit", "used_with_instanced_static_meshes"),
                             ("Natura", "used_with_instanced_static_meshes"),
                             ("Modelli", "used_with_instanced_static_meshes"),
                             ("Vivi/Mimic", "used_with_skeletal_mesh")]:
            # Cerca anche nelle sottocartelle, senza caricare le mesh.
            content = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_content_dir()))
            for pkg in (content / "Eidolon" / gruppo).rglob("*.uasset"):
                path = "/Game/" + pkg.relative_to(content).with_suffix("").as_posix()
                if pkg.name.startswith(("T_", "SM_", "SK_", "A_")):
                    continue
                mat = EAL.load_asset(path)
                if not isinstance(mat, ue.Material):
                    continue
                if mat.get_editor_property(flag):
                    continue
                mat.set_editor_property(flag, True)
                if not EAL.save_loaded_asset(mat, only_if_is_dirty=False):
                    raise RuntimeError("Salvataggio materiale " + path)
                count += 1
        log(f"Materiali aggiornati {count}")


    abilita_materiali()

    for mob in ("Ratto_Sale", "Goblin", "Scheletro_Sale", "Berretto_Rosso", "Barghest"):
        if (ROOT / "Creatures" / ("SK_" + mob + ".fbx")).is_file():
            rig(mob)
            ue.SystemLibrary.collect_garbage()

    pieces = sorted((ROOT / "Capelli").glob("SM_Capelli_*.fbx")) + sorted((ROOT / "Corna").glob("SM_Corna_*.fbx"))
    missing = []
    for part in pieces:
        try:
            prop(part)
            bounds = EAL.load_asset(DEST + "/" + part.parent.name + "/" + part.stem).get_bounding_box()
            size = bounds.max - bounds.min
            if not 2.0 < max(size.x, size.y, size.z) < 100.0:
                raise RuntimeError(f"Scala non plausibile {part.stem} {size}")
        except Exception as e:
            missing.append(str(e))
    if missing:
        raise RuntimeError(str(missing))
    log(f"FINE corpo, quattro completi, cavallo e {len(pieces)} accessori")
