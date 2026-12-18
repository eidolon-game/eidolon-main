"""(20 nov) MetaHuman: texture della pelle in locale, poi costruzione. Log [MHT]."""
import unreal, traceback
def log(s): unreal.log_warning("[MHT] " + str(s))
EAL = unreal.EditorAssetLibrary
P = "/Game/LaGola/MetaHuman/MH_Portatore_M"
try:
    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    mh = unreal.load_asset(P); log("in modifica %s" % sub.try_add_object_to_edit(mh))
    ss = mh.get_editor_property("skin_settings"); log("pelle: %s" % ss)
    try: sub.commit_skin_settings(mh, ss); log("commit pelle fatto")
    except Exception as e: log("commit pelle: %s" % e)
    log("puo costruire (1): %s" % sub.can_build_meta_human(mh, True))
    try:
        rp = unreal.MetaHumanCharacterTextureRequestParams(); log("parametri texture: %s" % rp)
        sub.request_texture_sources(mh, rp); log("richiesta texture inviata")
    except Exception as e: log("richiesta texture: %s" % e)
    for i in range(60):
        unreal.SystemLibrary.delay if False else None
        if sub.can_build_meta_human(mh, False): break
    log("puo costruire (2): %s" % sub.can_build_meta_human(mh, True))
    log("proprieta: %s" % [d for d in dir(mh) if "tex" in d.lower() or "synth" in d.lower() or "source" in d.lower()])
    EAL.save_asset(P)
except Exception:
    log("ERRORE %s" % traceback.format_exc())
