"""La Gola — spegne Nanite su tutte le static mesh importate.
Il progetto ha Nanite disattivato e la scheda video (Radeon Vega 10 integrata) non è adatta a Nanite:
le mesh importate con Nanite acceso non si vedrebbero bene. Senza Nanite usano la mesh normale.
Esegui (meglio senza GPU): UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_nanite_off.py -nullrhi"""
import unreal
EAL = unreal.EditorAssetLibrary
n = 0; tot = 0
for folder in ("/Game/LaGola/Env", "/Game/LaGola/Meshes", "/Game/LaGola/Weapons", "/Game/LaGola/Capelli", "/Game/LaGola/Corna", "/Game/LaGola/VFX", "/Game/LaGola/NPC_Props"):
    if not EAL.does_directory_exist(folder): continue
    for ap in EAL.list_assets(folder, recursive=True):
        sm = EAL.load_asset(ap)
        if not isinstance(sm, unreal.StaticMesh): continue
        tot += 1
        try:
            ns = sm.get_editor_property("nanite_settings")
            if ns.get_editor_property("enabled"):
                ns.set_editor_property("enabled", False); sm.set_editor_property("nanite_settings", ns)
                EAL.save_loaded_asset(sm); n += 1
        except Exception as e:
            unreal.log_warning("nanite %s: %s" % (ap, e))
unreal.log_warning("gola_nanite_off: Nanite spento su %d mesh (su %d)" % (n, tot))
