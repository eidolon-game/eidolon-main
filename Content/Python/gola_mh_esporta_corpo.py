"""(20 nov) Esporta il corpo modello MetaHuman (SKM_Body, con scheletro) in FBX per adattargli gli abiti in Blender. Log [MHE]."""
import unreal
def log(s): unreal.log_warning("[MHE] " + str(s))
import sys
import os
QUALE = "Face" if os.environ.get("GOLA_MH_VOLTO") else "Body"   # GOLA_MH_VOLTO=1: il volto (per adattare i capelli)
m = unreal.load_asset("/MetaHumanCharacter/Face/SKM_Face") if QUALE == "Face" else unreal.load_asset("/MetaHumanCharacter/Body/IdentityTemplate/SKM_Body")
t = unreal.AssetExportTask(); t.object = m; t.filename = "D:/LaGola/Content_Raw/MetaHuman/SKM_%s_MH.glb" % QUALE; t.automated = True; t.prompt = False; t.replace_identical = True
try:
    pass
except Exception as e: log("opzioni %s" % e)
log("esportato %s" % unreal.Exporter.run_asset_export_task(t)); log("FINE")
