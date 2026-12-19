"""Import locale di Soglia_3D. Materiali condivisi per gruppo, nessun asset di terzi nel repository."""
import gc
import json
import os
from pathlib import Path
import runpy
import struct
import unreal as ue

ROOT = Path(os.environ["GOLA_ARTE"])
SAVE = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_saved_dir())) / "Arte"
SAVE.mkdir(parents=True, exist_ok=True)
AT = ue.AssetToolsHelpers.get_asset_tools()
EAL = ue.EditorAssetLibrary
groups = set(os.environ["GOLA_GRUPPI"].split(","))
report = {}
helpers = runpy.run_path(str(Path(__file__).with_name("prepara_gltf.py")))
nome, prepara = helpers["nome"], helpers["prepara"]

def log(msg):
    ue.log_warning("[GOLA_ARTE] " + str(msg))

def chest_parts(src):
    # I due nodi sono fratelli con la stessa origine. Manteniamo il riferimento locale della cerniera.
    data = src.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20+size])
    root = doc["nodes"][doc["scenes"][0]["nodes"][0]]
    kids = root["children"]
    assert len(kids) == 2 and "Mandibola" in doc["nodes"][kids[1]]["name"]
    for k, label in zip(kids, ("Base", "Coperchio")):
        root["children"] = [k]
        raw = json.dumps(doc, separators=(",", ":")).encode()
        raw += b" " * (-len(raw) % 4)
        body = struct.pack("<I4s", len(raw), b"JSON") + raw + data[20+size:]
        path = SAVE / (src.stem + "_" + label + ".glb")
        path.write_bytes(data[:8] + struct.pack("<I", 12+len(body)) + body)
        yield path

def jobs():
    if "Oggetti" in groups:
        for p in sorted((ROOT / "OggettiDungeon/Cenere").glob("*.glb")):
            if p.stem == "Mimic":
                continue
            for part in (chest_parts(p) if p.stem in ("Scrigno", "Cassone", "Tesoro") else (p,)):
                yield "Oggetti", part
    for group in ("Esterni", "Interni"):
        if group in groups:
            files = (ROOT / "Singoli/1_Cenere" / group).glob("*.gltf")
            for p in sorted(files):
                yield group, p
    if "Kit" in groups:
        for p in sorted((ROOT / "KitBiomi/Modelli").glob("B*_A.gltf")):
            yield "Kit", p
    if "Natura" in groups:
        for p in sorted((ROOT / "NaturaLuci/Modelli").glob("N*_A.gltf")):
            yield "Natura", p
    if "Monumenti" in groups:
        for p in sorted((ROOT / "Monumenti/Modelli").glob("*_A.gltf")):
            yield "Monumenti", p
    if "Diario" in groups:
        for p in sorted((ROOT / "Diario").glob("P*_A.glb")):
            yield "Diario", p
    if "Vivi" in groups:
        yield "Vivi", ROOT / "OggettiDungeon/Cenere/Mimic.glb"

def assets(path, cls):
    result = []
    for item in EAL.list_assets(path, recursive=True, include_folder=False):
        d = EAL.find_asset_data(item)
        if str(d.asset_class_path.asset_name) == cls:
            result.append(str(d.package_name))
    return result

def pipeline():
    pl = ue.InterchangeGenericAssetsPipeline()
    # I fogli e il legno originali hanno dimensioni non potenze di due.
    tex = pl.get_editor_property("material_pipeline").get_editor_property("texture_pipeline")
    tex.set_editor_property("allow_non_power_of_two", True)
    pl.mesh_pipeline.set_editor_property("build_nanite", False)
    pl.mesh_pipeline.set_editor_property("distance_field_resolution_scale", 0.35)
    return pl


def one(group, src, name):
    skeletal = group == "Vivi"
    folder = "/Game/Eidolon/" + group + "/" + name
    outputs = {"SkeletalMesh":"SK_Mimic", "AnimSequence":"A_Mimic_Morso"} if skeletal else {"StaticMesh":"SM_"+name}
    if not src.is_file():
        raise FileNotFoundError(str(src))
    if not all(EAL.does_asset_exist(folder+"/"+v) for v in outputs.values()):
        task = ue.AssetImportTask()
        task.filename = str(src).replace("\\", "/")
        task.destination_path = folder
        task.automated = True
        task.replace_existing = False
        task.save = True
        pl = pipeline()
        if skeletal:
            try:
                pl.mesh_pipeline.set_editor_property("combine_skeletal_meshes_behavior", ue.InterchangeCombineSkeletalMeshesBehavior.BY_SKELETON)
            except Exception as e:
                log("Usate impostazioni scheletro del progetto " + str(e))
        else:
            pl.mesh_pipeline.set_editor_property("combine_static_meshes_behavior", ue.InterchangeCombineStaticMeshesBehavior.ALL)
        ov = ue.InterchangePipelineStackOverride()
        ov.add_pipeline(pl)
        task.set_editor_property("options", ov)
        AT.import_asset_tasks([task])
        for cls, label in outputs.items():
            dest = folder + "/" + label
            if EAL.does_asset_exist(dest):
                continue
            found = assets(folder, cls)
            if len(found) != 1:
                raise RuntimeError(f"{cls} trovati {found}")
            if not EAL.rename_asset(found[0], dest) or not EAL.save_asset(dest, only_if_is_dirty=False):
                raise RuntimeError("salvataggio " + dest)
        EAL.save_directory(folder, only_if_is_dirty=True, recursive=True)
    # Un materiale assegnato può avere perso la propria texture durante la conversione.
    raw = src.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20+size])
    source_images = {im["name"] for im in doc.get("images", []) if im.get("name", "").startswith("T_Gola_")}
    if len(assets(folder, "Texture2D")) < len(source_images):
        raise RuntimeError(f"Texture mancanti in {name}")
    obj = EAL.load_asset(folder + "/" + next(iter(outputs.values())))
    if skeletal:
        for path in assets(folder, "Material"):
            mat = EAL.load_asset(path)
            if not mat.get_editor_property("used_with_skeletal_mesh"):
                mat.set_editor_property("used_with_skeletal_mesh", True)
                if not EAL.save_loaded_asset(mat, only_if_is_dirty=False):
                    raise RuntimeError("Salvataggio " + path)
        clip = EAL.load_asset(folder + "/A_Mimic_Morso")
        if not obj.get_editor_property("skeleton") or obj.get_editor_property("skeleton") != clip.get_editor_property("skeleton") or clip.get_play_length() <= 0:
            raise RuntimeError("scheletro non compatibile")
        return {"animazione":clip.get_name(), "durata":clip.get_play_length()}
    # Le tre stele nelle Cripte di Sale sono disegnate insieme in un HISM.
    if group == "Oggetti" and name == "Sale_nero":
        instanced_materials(folder)
        slots = obj.get_editor_property("static_materials")
        for slot in slots:
            mat = slot.get_editor_property("material_interface")
            base = mat.get_base_material() if isinstance(mat, ue.MaterialInstance) else mat
            if not base or not base.get_editor_property("used_with_instanced_static_meshes"):
                raise RuntimeError("Materiale delle stele non pronto per le istanze")
        log(f"{name} ISM verificato per {len(slots)} slot")
    return geometry(obj)


def geometry(obj):
    slots = obj.get_editor_property("static_materials")
    box = obj.get_bounding_box()
    ext = box.max - box.min
    if max(ext.x,ext.y,ext.z) <= 0 or not slots or any(not s.get_editor_property("material_interface") for s in slots):
        raise RuntimeError("materiali o geometria mancanti")
    return {"cm":[round(v,1) for v in (ext.x,ext.y,ext.z)],"slot":len(slots)}

def instanced_materials(folder):
    # Il nome MI_ non garantisce che l'importatore abbia creato un'istanza.
    for path in assets(folder, "Material"):
        mat = EAL.load_asset(path)
        if not mat.get_editor_property("used_with_instanced_static_meshes"):
            mat.set_editor_property("used_with_instanced_static_meshes", True)
            if not EAL.save_loaded_asset(mat, only_if_is_dirty=False):
                raise RuntimeError("Salvataggio " + path)
    # Le istanze delle torce e dei moduli richiedono gli shader ISM.
    # Mantieni intatti i materiali base del plugin e le loro varianti.
    for path in assets(folder, "MaterialInstanceConstant"):
        inst = EAL.load_asset(path)
        base = inst.get_base_material()
        if not base or base.get_editor_property("used_with_instanced_static_meshes"):
            continue
        parent = inst.get_editor_property("parent")
        if parent != base:
            raise RuntimeError("Genitore intermedio " + parent.get_path_name())
        dest = "/Game/Eidolon/Materiali/" + base.get_name()
        dup = EAL.load_asset(dest) if EAL.does_asset_exist(dest) else EAL.duplicate_asset(base.get_path_name(), dest)
        if not dup:
            raise RuntimeError("Copia materiale " + dest)
        if not dup.get_editor_property("used_with_instanced_static_meshes"):
            dup.set_editor_property("used_with_instanced_static_meshes", True)
            EAL.save_loaded_asset(dup, only_if_is_dirty=False)
        ue.MaterialEditingLibrary.set_material_instance_parent(inst, dup)
        EAL.save_loaded_asset(inst, only_if_is_dirty=False)


def batch(group, files):
    folder = "/Game/Eidolon/" + group
    names = {nome(p): folder + "/SM_" + nome(p) for p in files}
    if not all(EAL.does_asset_exist(v) for v in names.values()):
        found = assets(folder, "StaticMesh") if EAL.does_directory_exist(folder) else []
        if not found:
            path, count, mats = prepara(group, files, ROOT, SAVE)
            log(f"{group} {len(files)} modelli, {count} immagini, {mats} materiali")
            task = ue.AssetImportTask()
            task.filename = path.as_posix()
            task.destination_path = folder
            task.automated = True
            task.replace_existing = False
            task.save = True
            pl = pipeline()
            pl.mesh_pipeline.set_editor_property("combine_static_meshes_behavior", ue.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE)
            ov = ue.InterchangePipelineStackOverride()
            ov.add_pipeline(pl)
            task.set_editor_property("options", ov)
            AT.import_asset_tasks([task])
            found = assets(folder, "StaticMesh")
        log(f"{group} importati {len(found)}, ad esempio {found[:2]}")
        for key,dest in names.items():
            if EAL.does_asset_exist(dest):
                continue
            matches = [f for f in found if f.endswith("_SM_" + key) or f.endswith("/SM_" + key)]
            if len(matches) != 1 or not EAL.rename_asset(matches[0], dest):
                raise RuntimeError("Modello mancante " + dest)
        EAL.save_directory(folder, only_if_is_dirty=True, recursive=True)
    staged = SAVE / group / (group + ".gltf")
    if not staged.exists():
        staged, _, _ = prepara(group, files, ROOT, SAVE)
    staged_doc = json.loads(staged.read_text(encoding="utf-8"))
    textures = assets(folder, "Texture2D")
    if len(textures) < len(staged_doc.get("images", [])):
        raise RuntimeError(f"Solo {len(textures)} texture per {group}")
    if group in ("Kit", "Natura"):
        instanced_materials(folder)
    for key, path in names.items():
        report[group + "/" + key] = geometry(EAL.load_asset(path))


todo = list(jobs())
for group in ("Oggetti", "Vivi", "Esterni", "Kit", "Natura", "Diario", "Interni", "Monumenti"):
    if group not in groups:
        continue
    files = sorted(src for g,src in todo if g == group)
    try:
        if not files:
            raise RuntimeError("Nessuna sorgente " + group)
        if group in ("Oggetti", "Vivi"):
            for src in files:
                key = group + "/" + nome(src)
                report[key] = one(group,src,nome(src))
                log(f"{key} {report[key]}")
        else:
            batch(group, files)
        log(f"{group} verificati {len(files)} modelli")
    except Exception as exc:
        report[group] = {"errore":str(exc)}
        log(f"{group} ERRORE {exc}")
    (SAVE / ("esito_" + "_".join(sorted(groups)) + ".json")).write_text(json.dumps(report,indent=2),encoding="utf-8")
    gc.collect()
    ue.SystemLibrary.collect_garbage()
errors = sum("errore" in row for row in report.values())
log(f"FINE {len(report)} modelli, {errors} errori")
if errors or len(report) != len(todo) or not report:
    raise RuntimeError("Import incompleto")
