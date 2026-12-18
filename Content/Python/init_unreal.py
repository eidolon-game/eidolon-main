# Avvio dell'editor (12 nov): se esiste Saved\apri_metahuman.txt apre il creatore MetaHuman e chiede il login, poi cancella il file.
# Non fa nulla nei commandlet e negli avvii normali.
import os, unreal
_flag = os.path.join(unreal.SystemLibrary.get_project_saved_directory(), "apri_metahuman.txt")
if os.path.exists(_flag) and not unreal.SystemLibrary.is_running_commandlet() if hasattr(unreal.SystemLibrary, "is_running_commandlet") else os.path.exists(_flag):
    try: os.remove(_flag)
    except Exception: pass
    _h = [None]
    def _apri(dt):
        unreal.unregister_slate_post_tick_callback(_h[0])
        try:
            import importlib, gola_metahuman_login
            importlib.reload(gola_metahuman_login)
        except Exception as e: unreal.log_warning("[MH] errore: %s" % e)
    _h[0] = unreal.register_slate_post_tick_callback(_apri)
