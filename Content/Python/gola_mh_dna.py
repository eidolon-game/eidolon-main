"""(20 nov) MetaHuman senza servizio online: volto dal DNA archetipo del motore (già riggato), corpo da un DNA a compatibilità fissa,
poi costruzione. Lancio: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_mh_dna.py
Log [MHD]."""
import unreal, traceback, os
def log(s): unreal.log_warning("[MHD] " + str(s))
EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
MH = "D:/Epic Games/UE_5.8/Engine/Plugins/MetaHuman"
P = "/Game/LaGola/MetaHuman"; N = "MH_Portatore_M"
try:
    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    if EAL.does_asset_exist(P + "/" + N): mh = unreal.load_asset(P + "/" + N)
    else: mh = AT.create_asset(N, P, unreal.MetaHumanCharacter, unreal.MetaHumanCharacterFactoryNew())
    log("personaggio %s, in modifica %s" % (mh, sub.try_add_object_to_edit(mh)))
    # parametri di import dal DNA
    for cls in ["ImportFromDNAParams", "ImportFromTemplateParams"]:
        try: o = getattr(unreal, cls)(); log("%s: %s" % (cls, o))
        except Exception as e: log("%s: %s" % (cls, e))
    dna_head = MH + "/MetaHumanCoreTechLib/Content/ArchetypeDNA/body_head_combined.dna"
    for f in os.listdir(MH + "/MetaHumanCoreTechLib/Content/ArchetypeDNA"): log("archetipo: %s" % f)
    prm = unreal.ImportFromDNAParams()
    try:
        for k in ["import_whole_rig", "import_options", "align_to_head"]:
            try: log("param %s = %s" % (k, prm.get_editor_property(k)))
            except Exception: pass
    except Exception: pass
    cand = [MH + "/MetaHumanCoreTechLib/Content/ArchetypeDNA/" + f for f in os.listdir(MH + "/MetaHumanCoreTechLib/Content/ArchetypeDNA") if f.endswith(".dna")]
    for d in cand:
        try:
            r = sub.import_from_face_dna(mh, d, prm); log("import_from_face_dna %s -> %s" % (os.path.basename(d), r))
        except Exception as e: log("import %s: %s" % (d, e))
        try:
            ok = sub.can_build_meta_human(mh, True); log("puo costruire dopo %s: %s" % (os.path.basename(d), ok))
            if ok: break
        except Exception as e: log("can_build: %s" % e)
    try:
        r = sub.import_body_whole_rig(mh, MH + "/MetaHumanCharacter/Content/Optional/Body/FixedCompatibility/m_med_nrw.dna", cand[0] if cand else ""); log("import_body_whole_rig -> %s" % r)
        log("puo costruire dopo corpo: %s" % sub.can_build_meta_human(mh, True))
    except Exception as e: log("corpo: %s" % e)
    EAL.save_asset(P + "/" + N)
    if sub.can_build_meta_human(mh, True):
        bp = unreal.MetaHumanCharacterEditorBuildParameters()
        try: bp.set_editor_property("pipeline_type", unreal.MetaHumanDefaultPipelineType.OPTIMIZED)
        except Exception as e: log("tipo pipeline: %s (resta il default)" % e)
        try: bp.set_editor_property("absolute_build_path", "/Game/LaGola/MetaHuman/Costruiti")
        except Exception as e: log("percorso: %s" % e)
        sub.build_meta_human(mh, bp); log("COSTRUITO")
        for a in EAL.list_assets("/Game/LaGola/MetaHuman/Costruiti", True, False)[:60]: log("  %s" % a)
except Exception:
    log("ERRORE %s" % traceback.format_exc())
