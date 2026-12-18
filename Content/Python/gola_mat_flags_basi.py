"""(21 nov) Flag 'used_with_instanced_static_meshes' sui materiali BASE delle istanze dei modelli importati (Poly Haven, Natura, NPC):
le istanze glTF/FBX di Interchange hanno per padre M_Default e simili del plugin, senza flag; nel gioco i pezzi messi in ISM/HISM
(cespugli, rocce, ceppi) uscivano grigi col materiale di riserva. Log [MATB]."""
import unreal
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
def log(s): unreal.log_warning("[MATB] " + str(s))
basi = {}
for cart in ["/Game/LaGola/PH", "/Game/LaGola/Natura", "/Game/LaGola/NPC", "/Game/LaGola/MetaHuman"]:
    for p in EAL.list_assets(cart, recursive=True):
        d = EAL.find_asset_data(p)
        if str(d.asset_class_path.asset_name) not in ("MaterialInstanceConstant", "Material"): continue
        a = EAL.load_asset(p)
        b = a.get_base_material() if isinstance(a, unreal.MaterialInstance) else a
        if b and not b.get_editor_property("used_with_instanced_static_meshes"): basi[b.get_path_name()] = b
log("basi senza flag: %d %s" % (len(basi), list(basi.keys())[:12]))
for path, b in basi.items():
    try:
        b.set_editor_property("used_with_instanced_static_meshes", True); MEL.recompile_material(b)
        log("salvato %s -> %s" % (path, EAL.save_loaded_asset(b)))
    except Exception as e: log("errore %s %s" % (path, e))
log("FINE")
