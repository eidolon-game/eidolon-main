"""Apre il creatore MetaHuman e chiede il login Epic (12 nov). Lancio: UnrealEditor.exe LaGola.uproject -ExecutePythonScript="D:/LaGola/Content/Python/gola_metahuman_login.py"
Log con prefisso [MH]."""
import unreal
def log(s): unreal.log_warning("[MH] " + str(s))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
P = "/Game/LaGola/MetaHuman"; N = "MH_Prova"
mh = None
try:
    if EAL.does_asset_exist(P + "/" + N): mh = unreal.load_asset(P + "/" + N)
    else: mh = AT.create_asset(N, P, unreal.MetaHumanCharacter, unreal.MetaHumanCharacterFactoryNew()); EAL.save_asset(P + "/" + N)
    log("personaggio: %s" % mh)
except Exception as e: log("creazione non riuscita: %s" % e)
try:
    if mh: unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([mh]); log("creatore aperto")
except Exception as e: log("apertura non riuscita: %s" % e)
try:
    ident = unreal.new_object(unreal.MetaHumanIdentity)
    ident.log_in_to_auto_rig_service(); log("richiesta di login inviata")
except Exception as e: log("login non avviato da script: %s" % e)
