"""La Gola - precompila i modelli animati (13 nov).
Dopo i LOD automatici ogni partita ricostruiva ~72 SkeletalMesh mentre il gioco girava (la prova 74 esauriva la RAM).
Qui si caricano uno alla volta e si aspetta la compilazione: il risultato finisce nella cache (DDC) e il gioco non li rifa."""
import unreal
AR = unreal.AssetRegistryHelpers.get_asset_registry()
def log(*a): unreal.log_warning(" ".join(str(x) for x in ("PRESK",) + a))
filtro = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")], package_paths=["/Game"], recursive_paths=True)
lista = AR.get_assets(filtro)
log("modelli:", len(lista))
n = 0
for ad in lista:
    p = str(ad.package_name)
    try:
        a = unreal.EditorAssetLibrary.load_asset(p)
        n += 1
        if n % 8 == 0:
            unreal.SystemLibrary.collect_garbage()
            log("fatti", n, "/", len(lista), p)
    except Exception as e:
        log("errore", p, e)
unreal.SystemLibrary.collect_garbage()
log("FINE", n)
