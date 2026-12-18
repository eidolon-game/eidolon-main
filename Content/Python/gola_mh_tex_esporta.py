"""(20 nov) Esporta pelle del corpo e biancheria MetaHuman in PNG (Saved/MHtex) per unirle. Log [MHT]."""
import unreal
def log(s): unreal.log_warning("[MHT] " + str(s))
for nome, p in [("pelle", "/MetaHumanCharacter/Optional/BodyTextures/T_Skin_V1_Body_BC"), ("biancheria", "/MetaHumanCharacter/Textures/Shared/1K/T_Chr0000_Body_Underwear_BC")]:
    t = unreal.load_asset(p)
    task = unreal.AssetExportTask(); task.object = t; task.filename = "D:/LaGola/Saved/MHtex/%s.png" % nome; task.automated = True; task.prompt = False; task.replace_identical = True
    log("%s %s -> %s" % (nome, t, unreal.Exporter.run_asset_export_task(task)))
log("FINE")
