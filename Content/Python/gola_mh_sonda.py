"""(20 nov) Sonda MetaHuman: carica MH_Prova, elenca vincoli del corpo e impostazioni, prova a costruirlo.
Lancio: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_mh_sonda.py
Log con prefisso [MHS]."""
import unreal, traceback
def log(s): unreal.log_warning("[MHS] " + str(s))
EAL = unreal.EditorAssetLibrary
P = "/Game/LaGola/MetaHuman/MH_Prova"
try:
    mh = unreal.load_asset(P); log("personaggio %s" % mh)
    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); log("sottosistema %s" % sub)
    log("aggiunto: %s" % sub.try_add_object_to_edit(mh))
    try:
        cs = sub.get_body_constraints(mh)
        for c in cs: log("vincolo: %s" % c)
    except Exception as e: log("vincoli: %s" % e)
    for prop in ["skin_settings", "eyes_settings", "makeup_settings", "head_model_settings", "body_type", "internal_collection", "has_face_dna", "has_body_dna"]:
        try: log("%s = %s" % (prop, mh.get_editor_property(prop)))
        except Exception as e: log("%s: %s" % (prop, e))
    log("dir personaggio: %s" % [d for d in dir(mh) if not d.startswith("_")][:120])
    log("dir sottosistema: %s" % [d for d in dir(sub) if not d.startswith("_")])
    try: log("puo costruire: %s" % sub.can_build_meta_human(mh, True))
    except Exception as e: log("can_build: %s" % e)
    try:
        bp = unreal.MetaHumanCharacterEditorBuildParameters(); log("parametri build: %s" % bp)
        log("dir build: %s" % [d for d in dir(bp) if not d.startswith("_")])
    except Exception as e: log("build params: %s" % e)
except Exception as e:
    log("ERRORE %s" % traceback.format_exc())
