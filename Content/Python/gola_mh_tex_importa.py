"""(20 nov) Importa la texture del corpo MetaHuman (pelle + biancheria di lino, Content_Raw/MetaHuman) in /Game/LaGola/MetaHuman. Log [MHT]."""
import unreal
def log(s): unreal.log_warning("[MHT] " + str(s))
t = unreal.AssetImportTask(); t.filename = "D:/LaGola/Content_Raw/MetaHuman/T_MH_Corpo_BC.png"; t.destination_path = "/Game/LaGola/MetaHuman"
t.destination_name = "T_MH_Corpo_BC"; t.replace_existing = True; t.automated = True; t.save = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); log("importata: %s" % list(t.imported_object_paths)); log("FINE")
