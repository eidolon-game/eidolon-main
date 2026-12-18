# Importa in /Game/Eidolon/Modelli i modelli buoni del GPT di Simone (D:/EidolonBuild/modelli_gpt/buoni).
# I materiali restano dove li crea l'import (spostarli rompeva i riferimenti). GLB preferito all'FBX (texture incluse). GLB: uniti in UNA mesh (Interchange, CombineStaticMeshesBehavior=All) -> /Game/Eidolon/Modelli/<nome>/SM_<nome>.
# Commandlet: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=Eidolon/Strumenti/importa_modelli_gpt.py
import os, unreal
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
SRC = os.environ.get("EIDOLON_MODELLI", "D:/EidolonBuild/modelli_gpt/buoni")
DEST = "/Game/Eidolon/Modelli"
def log(s): unreal.log_warning("[EIDOLON] " + str(s))
def mesh_in(path):
    return [str(EAL.find_asset_data(a).package_name) for a in EAL.list_assets(path, recursive=True, include_folder=False)
            if str(EAL.find_asset_data(a).asset_class_path.asset_name) == "StaticMesh"]
nomi = {}
for f in sorted(os.listdir(SRC)):
    b, ext = os.path.splitext(f)
    if ext.lower() not in (".glb", ".fbx"): continue
    if b in nomi and ext.lower() == ".fbx": continue   # GLB preferito: ha le texture dentro (gli FBX arrivavano bianchi)
    nomi[b] = os.path.join(SRC, f)
fatti = 0
for b, p in nomi.items():
    finale = "%s/%s/%s" % (DEST, b, b if b.startswith("SM_") else "SM_" + b)
    if EAL.does_asset_exist(finale): fatti += 1; continue
    t = unreal.AssetImportTask(); t.filename = p; t.automated = True; t.replace_existing = True; t.save = True
    if p.lower().endswith(".glb"):
        t.destination_path = DEST + "/" + b
        pl = unreal.InterchangeGenericAssetsPipeline()
        pl.mesh_pipeline.set_editor_property("combine_static_meshes_behavior", unreal.InterchangeCombineStaticMeshesBehavior.ALL)
        ov = unreal.InterchangePipelineStackOverride(); ov.add_pipeline(pl); t.set_editor_property("options", ov)
    else:
        t.destination_path = DEST + "/" + b
    AT.import_asset_tasks([t])
    if p.lower().endswith(".glb"):
        m = mesh_in(DEST + "/" + b)
        if len(m) == 1:
            # si sposta SOLO la mesh (nessuno la riferisce); i materiali restano dove li ha messi l'import
            EAL.rename_asset(m[0], finale); EAL.save_asset(finale, only_if_is_dirty=False)
            fatti += 1; log("%s unito" % b)
        else:
            log("%s: %d mesh dopo l'import, non 1" % (b, len(m)))
    else:
        fatti += 1 if EAL.does_asset_exist(finale) else 0
        log("%s %s" % (b, "ok" if EAL.does_asset_exist(finale) else "MANCANTE"))
log("modelli pronti %d/%d" % (fatti, len(nomi)))
