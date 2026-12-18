# (24 nov) rigenera l'indice degli asset (Intermediate/CachedAssetRegistry): nel gioco (-game) e nei commandlet Unreal NON lo scrive mai,
# quindi dopo ogni pacchetto nuovo l'avvio rileggeva tutto. Va lanciato nell'editor vero: Tools/indice_asset.ps1
import unreal, time
ar = unreal.AssetRegistryHelpers.get_asset_registry()
T = {"fine": 0, "t0": time.time()}
def passo(dt):
    if ar.is_loading_assets() and time.time() - T["t0"] < 400: return
    if not T["fine"]: T["fine"] = time.time(); unreal.log_warning("[INDICE] letto tutto")
    if time.time() - T["fine"] > 40: unreal.unregister_slate_post_tick_callback(H); unreal.SystemLibrary.quit_editor()
H = unreal.register_slate_post_tick_callback(passo)
