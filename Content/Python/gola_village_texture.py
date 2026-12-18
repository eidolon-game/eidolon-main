# (22 nov) Le case del Medieval Village costavano 1,3 GB di RAM in piu (texture fotografiche 4K/8K). Per case viste da qualche metro bastano 2K:
# max_texture_size = 2048 su tutte le texture piu grandi dei pacchetti del villaggio (il file sorgente resta intatto).
import unreal
RADICI = ["/Game/Megascans", "/Game/Meshes", "/Game/Materials", "/Game/Textures", "/Game/MSPresets"]
cambiate = 0; viste = 0
for r in RADICI:
    try:
        assets = unreal.EditorAssetLibrary.list_assets(r, recursive=True, include_folder=False)
    except Exception:
        continue
    for p in assets:
        d = unreal.EditorAssetLibrary.find_asset_data(p)
        if str(d.asset_class_path.asset_name) != "Texture2D":
            continue
        t = unreal.EditorAssetLibrary.load_asset(p)
        if not t:
            continue
        viste += 1
        try:
            w = t.blueprint_get_size_x(); h = t.blueprint_get_size_y()
        except Exception:
            w = h = 0
        if max(w, h) > 2048 and t.get_editor_property("max_texture_size") in (0, 4096, 8192):
            t.set_editor_property("max_texture_size", 2048)
            unreal.EditorAssetLibrary.save_loaded_asset(t)
            cambiate += 1
unreal.log_warning("[VILLAGE] texture viste %d, ridotte a 2048: %d" % (viste, cambiate))
