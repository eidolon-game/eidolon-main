"""(20 nov) MetaHuman dai preset del motore: trova i preset nel registro, duplica, controlla se si costruisce, costruisce.
Lancio: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_mh_preset.py   Log [MHP]."""
import unreal, traceback
def log(s): unreal.log_warning("[MHP] " + str(s))
EAL = unreal.EditorAssetLibrary
DST = "/Game/LaGola/MetaHuman/"
try:
    AR = unreal.AssetRegistryHelpers.get_asset_registry()
    AR.search_all_assets(True)
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/MetaHumanCharacter", "MetaHumanCharacter")], recursive_classes=True)
    trovati = AR.get_assets(flt)
    for a in trovati[:60]: log("trovato: %s" % a.package_name)
    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    voluti = ["Bruce", "Ada"]
    for a in trovati:
        nome = str(a.asset_name)
        if nome not in voluti: continue
        dst = DST + "MH_" + nome
        if not EAL.does_asset_exist(dst):
            r = EAL.duplicate_asset(str(a.package_name), dst); log("duplicato %s -> %s" % (a.package_name, r))
        mh = unreal.load_asset(dst); log("%s caricato: %s" % (nome, mh))
        if not mh: continue
        log("in modifica: %s" % sub.try_add_object_to_edit(mh))
        for p in ["has_face_dna", "has_body_dna", "has_high_resolution_textures"]:
            try: log("  %s = %s" % (p, mh.get_editor_property(p)))
            except Exception as e: log("  %s: %s" % (p, e))
        ok = sub.can_build_meta_human(mh, True); log("puo costruire %s: %s" % (nome, ok))
        if ok:
            bp = unreal.MetaHumanCharacterEditorBuildParameters()
            for k, v in [("pipeline_type", "OPTIMIZED"), ("pipeline_quality", "MEDIUM")]:
                try:
                    en = getattr(unreal, type(bp.get_editor_property(k)).__name__)
                    bp.set_editor_property(k, getattr(en, v)); log("  %s = %s" % (k, v))
                except Exception as e: log("  %s: %s (resta default)" % (k, e))
            sub.build_meta_human(mh, bp); log("COSTRUITO %s" % nome)
        EAL.save_asset(dst)
    for a in EAL.list_assets("/Game/MetaHumans", True, False)[:80]: log("  creato: %s" % a)
except Exception:
    log("ERRORE %s" % traceback.format_exc())
