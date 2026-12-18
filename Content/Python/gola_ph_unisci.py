"""La Gola (13 nov) - reimporta UNITI i modelli Poly Haven fatti di piu' pezzi (forziere, casse, secchi, bottiglie...).
L'import normale li spezza in tante mesh senza la posizione relativa; qui si usa un pipeline Interchange con CombineStaticMeshesBehavior = All
e la mesh unita finisce in /Game/LaGola/PH/<id>/<id>_2k/StaticMeshes/<id>_2k_Unito (la cerca GolaAssetReali.cpp).
Lancio: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script="D:/LaGola/Content/Python/gola_ph_unisci.py" -unattended -nosplash -nopause
Log con prefisso [UNISCI]."""
import unreal, os, glob
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
PH = "D:/Fab_Download/PolyHaven/models"; DPH = "/Game/LaGola/PH"; TMP = "/Game/LaGola/PH_unisci"
def log(s): unreal.log_warning("[UNISCI] " + str(s))

def mesh_in(path):
    out = []
    for a in EAL.list_assets(path, recursive=True, include_folder=False):
        d = EAL.find_asset_data(a)
        if str(d.asset_class_path.asset_name) == "StaticMesh": out.append(str(d.package_name))
    return out

def pipeline_unito():
    p = unreal.InterchangeGenericAssetsPipeline()
    try:
        p.mesh_pipeline.set_editor_property("combine_static_meshes_behavior", unreal.InterchangeCombineStaticMeshesBehavior.ALL)
    except Exception as e:
        log("impostazione unione non riuscita: %s" % e)
    return p

fatti = 0
for d in sorted(glob.glob(PH + "/*")):
    i = os.path.basename(d); g = glob.glob(d + "/*.gltf")
    if not g: continue
    mb = sum(os.path.getsize(f) for f in glob.glob(d + "/**/*", recursive=True) if os.path.isfile(f)) / 1e6
    if mb > 60: continue
    finale = "%s/%s/%s_2k/StaticMeshes/%s_2k_Unito" % (DPH, i, i, i)
    if EAL.does_asset_exist(finale): continue
    pezzi = mesh_in("%s/%s" % (DPH, i))
    if len(pezzi) <= 1: continue   # gia' in un pezzo solo (o non importato)
    try:
        t = unreal.AssetImportTask(); t.filename = g[0]; t.destination_path = TMP + "/" + i; t.automated = True; t.save = True; t.replace_existing = True
        ov = unreal.InterchangePipelineStackOverride(); ov.add_pipeline(pipeline_unito()); t.set_editor_property("options", ov)
        AT.import_asset_tasks([t])
        nuove = mesh_in(TMP + "/" + i)
        if len(nuove) == 1:
            EAL.rename_asset(nuove[0], finale); fatti += 1; log("unito %s (%d pezzi)" % (i, len(pezzi)))
        else:
            log("%s: dopo l'import ci sono %d mesh, non 1 (unione non applicata)" % (i, len(nuove)))
    except Exception as e:
        log("errore su %s: %s" % (i, e))
unreal.SystemLibrary.collect_garbage()
log("FINE: %d modelli uniti" % fatti)
