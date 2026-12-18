# Crea /Game/LaGola/Maps/Gola vuota (la Gola costruisce tutto da codice) se manca. Commandlet.
import unreal
P = "/Game/LaGola/Maps/Gola"
if unreal.EditorAssetLibrary.does_asset_exist(P):
    unreal.log_warning("[EIDOLON] mappa gia presente")
else:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ok = les.new_level(P)
    les.save_current_level()
    unreal.log_warning("[EIDOLON] mappa creata: %s" % ok)
