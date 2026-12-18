"""Progetto tecnico separato dal salvataggio, dalle mappe e dalle classi del gioco."""
import hashlib
import json
import os
from pathlib import Path
import unreal as ue

ROOT = Path(os.environ["GOLA_LAB"])
MODELS = Path(os.environ["GOLA_PORTATORE"])
EAL = ue.EditorAssetLibrary
AT = ue.AssetToolsHelpers.get_asset_tools()
report = {"errori": [], "parti": [], "accessori": []}


def log(message):
    ue.log_warning("[GOLA_LAB] " + str(message))
    (ROOT / "esito.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


def load(src, folder, opts):
    t = ue.AssetImportTask()
    t.filename = src.as_posix()
    t.destination_path = folder
    t.automated = True
    t.save = True
    t.replace_existing = False
    t.options = opts
    AT.import_asset_tasks([t])


def pipeline(rig):
    pl = ue.InterchangeGenericAssetsPipeline()
    pl.get_editor_property("material_pipeline").get_editor_property("texture_pipeline").set_editor_property("allow_non_power_of_two", True)
    pl.mesh_pipeline.set_editor_property("build_nanite", False)
    if rig:
        pl.mesh_pipeline.set_editor_property("combine_skeletal_meshes_behavior", ue.InterchangeCombineSkeletalMeshesBehavior.BY_SKELETON)
    else:
        pl.mesh_pipeline.set_editor_property("combine_static_meshes_behavior", ue.InterchangeCombineStaticMeshesBehavior.ALL)
    ov = ue.InterchangePipelineStackOverride()
    ov.add_pipeline(pl)
    return ov


def objects(folder, cls):
    pkgs = ROOT / "Content" / folder.removeprefix("/Game/")
    return [EAL.load_asset(folder + "/" + p.stem) for p in pkgs.glob("*.uasset")
            if str(EAL.find_asset_data(folder + "/" + p.stem).asset_class_path.asset_name) == cls]


def kael():
    src = ROOT / "Kael.glb"
    if hashlib.sha256(src.read_bytes()).hexdigest() != "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f":
        raise RuntimeError("Copia Kael diversa dal checkpoint")
    folder = "/Game/Kael"
    if not objects(folder, "SkeletalMesh"):
        load(src, folder, pipeline(True))
    meshes = objects(folder, "SkeletalMesh")
    clips = objects(folder, "AnimSequence")
    report["kael"] = {"mesh": [m.get_name() for m in meshes], "azioni": {a.get_name(): a.get_play_length() for a in clips}}
    log(report["kael"])
    if len(meshes) != 1 or len(clips) != 2:
        raise RuntimeError("Controllare la separazione delle azioni")
    rig = meshes[0].get_editor_property("skeleton")
    if not rig or not all(a.get_editor_property("skeleton") == rig for a in clips):
        raise RuntimeError("Scheletri diversi")
    report["kael"]["scheletro"] = rig.get_name()
    for a in clips:
        if not any(role in a.get_name().lower() and abs(a.get_play_length()-dur) < 0.06 for role,dur in (("idle",3),("walk",1))):
            raise RuntimeError("Durata o ruolo inatteso " + a.get_name())
    try:
        component = ue.SkeletalMeshComponent()
        component.set_skeletal_mesh(meshes[0])
        report["kael"]["ossa"] = component.get_num_bones()
        box = meshes[0].get_bounds().box_extent
        report["kael"]["dimensioni_cm"] = [round(2*x,2) for x in (box.x,box.y,box.z)]
    except Exception as exc:
        log("Misura non esposta " + str(exc))
    log(report["kael"])


def parte(src, sk):
    folder = "/Game/Portatore"
    path = folder + "/" + src.stem
    if not EAL.does_asset_exist(path):
        opt = ue.FbxImportUI()
        opt.set_editor_property("automated_import_should_detect_type", False)
        opt.import_mesh = True
        opt.import_as_skeletal = True
        opt.import_animations = False
        opt.import_materials = False
        opt.import_textures = False
        opt.set_editor_property("mesh_type_to_import", ue.FBXImportType.FBXIT_SKELETAL_MESH)
        opt.skeletal_mesh_import_data.set_editor_property("import_morph_targets", True)
        opt.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose", False)
        opt.set_editor_property("create_physics_asset", False)
        if sk:
            opt.skeleton = sk
        load(src, folder, opt)
    asset = EAL.load_asset(path)
    if not asset or not asset.get_editor_property("skeleton") or (sk and sk != asset.get_editor_property("skeleton")):
        raise RuntimeError("Scheletro non compatibile " + src.name)
    report["parti"].append(src.stem)
    return asset.get_editor_property("skeleton")


try:
    kael()
except Exception as exc:
    report["errori"].append(str(exc))
    log(exc)
ue.SystemLibrary.collect_garbage()
ue.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
sk_body = parte(MODELS / "FBX/SK_PG_Corpo.fbx", None)
for src in sorted((MODELS / "FBX").glob("SK_*.fbx")):
    if src.stem != "SK_PG_Corpo":
        parte(src, sk_body)
        if len(report["parti"]) % 5 == 0:
            log(f"Parti {len(report['parti'])}")
            ue.SystemLibrary.collect_garbage()
for sub in ("Corna", "Gioielli"):
    for src in sorted((MODELS / sub).glob("*.glb")):
        folder = "/Game/" + sub + "/" + src.stem
        if not objects(folder, "StaticMesh"):
            load(src, folder, pipeline(False))
        if len(objects(folder, "StaticMesh")) == 1:
            report["accessori"].append(src.stem)
        else:
            report["errori"].append(src.name)
log(f"FINE {len(report['parti'])} parti {len(report['accessori'])} accessori {len(report['errori'])} errori")
if report["errori"]:
    raise RuntimeError(str(report["errori"]))
