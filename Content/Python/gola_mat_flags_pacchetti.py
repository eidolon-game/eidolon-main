"""La Gola (14 nov) - abilita 'used_with_instanced_static_meshes' sui materiali BASE dei pacchetti Fab/Megascans.
Senza il flag, nel gioco (editor -game) i pezzi messi in HISM/ISM appaiono col materiale di riserva bianco-grigio
(visto sulle pareti Lava Tube della nuova Gola). Tocca solo i Material (non le istanze), salva solo quelli cambiati."""
import unreal
EAL = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
AR = unreal.AssetRegistryHelpers.get_asset_registry()
def log(*a): unreal.log_warning(" ".join(str(x) for x in ("MATPACK",) + a))
CARTELLE = ["/Game/BillemotdonggulLavaTubePack", "/Game/MedievalDungeon", "/Game/SoulCave", "/Game/Scene_OldMine", "/Game/UndergroundTunnel",
            "/Game/RockSample", "/Game/ApexNature", "/Game/LavaMat", "/Game/Magma_Material", "/Game/Megaplant_Library", "/Game/TA_Sample_Statue",
            "/Game/Burlap_Sacks", "/Game/Hanseatic_Barrel", "/Game/Monster", "/Game/TorchFire", "/Game/LaGola/PH", "/Game/Human_Skeleton", "/Game/LaGola/VFX", "/Game/LaGola/PH_unisci", "/Game/LaGola/Natura", "/Game/Megascans", "/Game/Meshes"]
filtro = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Material")], package_paths=CARTELLE, recursive_paths=True)
cambiati = 0; tot = 0
for ad in AR.get_assets(filtro):
    p = str(ad.package_name); tot += 1
    try:
        m = unreal.load_asset(p)
        if not m or m.get_editor_property("used_with_instanced_static_meshes"): continue
        m.set_editor_property("used_with_instanced_static_meshes", True)
        mel.recompile_material(m); EAL.save_asset(p); cambiati += 1
        if cambiati % 10 == 0: log("cambiati", cambiati, p)
    except Exception as e:
        log("errore", p, e)
log("FINE materiali", tot, "cambiati", cambiati)
