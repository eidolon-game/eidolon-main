"""(20 nov) Solo il passo 1 di gola_pbr.py: importa le texture Poly Haven nuove (gia presenti saltate). Log [PBR]."""
import unreal, os, glob
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
PH = "D:/Fab_Download/PolyHaven"; DT = "/Game/LaGola/Tex/PH2"
def log(s): unreal.log_warning("[PBR] " + str(s))
n = 0
for d in sorted(glob.glob(PH + "/textures/*")):
    key = os.path.basename(d).replace("-", "_")
    for f in glob.glob(d + "/*"):
        b = os.path.basename(f).lower()
        suf = "_C" if "diff" in b else "_N" if "nor_gl" in b else "_ARM" if "_arm" in b else None
        if not suf: continue
        nome = "T_PH2_" + key + suf
        if EAL.does_asset_exist(DT + "/" + nome): continue
        t = unreal.AssetImportTask(); t.filename = f; t.destination_path = DT; t.destination_name = nome; t.replace_existing = True; t.automated = True; t.save = True
        AT.import_asset_tasks([t]); n += 1
        tx = unreal.load_asset(DT + "/" + nome)
        if tx and suf != "_C":
            tx.set_editor_property("srgb", False)
            tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP if suf == "_N" else unreal.TextureCompressionSettings.TC_MASKS)
            EAL.save_loaded_asset(tx)
log("texture importate: %d" % n); log("FINE")
