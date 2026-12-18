# -*- coding: utf-8 -*-
# (29 nov) Comprime in anticipo le animazioni (protagonista, Aurora, nemici, NPC): nel gioco avviato dall'editor la prima volta che
# una clip veniva usata il motore la comprimeva al momento (scatti di 1,8 s: AnimSequenceCompilingManager_FinishCompilation).
# Il risultato finisce nella cache (Zen/DDC) e le volte dopo si legge e basta. Commandlet, righe "[COMPRIMI]".
import unreal
def log(m): unreal.log_warning("[COMPRIMI] " + str(m))
EAL = unreal.EditorAssetLibrary
cartelle = ["/Game/LaGola/Creatures/Gola_Corpo", "/Game/LaGola/Nemici", "/Game/LaGola/NPC", "/Game/LaGola/Protagonista"]
tutte = []
for c in cartelle:
    try:
        for p in EAL.list_assets(c, recursive=True):
            d = EAL.find_asset_data(p)
            if d and str(d.asset_class_path.asset_name) == "AnimSequence": tutte.append(p.split(".")[0])
    except Exception as e: log("ERRORE elenco %s: %s" % (c, e))
log("animazioni: %d" % len(tutte))
n = 0; err = 0
for i, p in enumerate(tutte):
    try:
        a = EAL.load_asset(p)
        if a is None: continue
        try:
            unreal.AnimationLibrary.request_anim_compression(a, False, False, False, False)   # sincrona
        except Exception:
            pass
        n += 1
        if i % 100 == 0: log("%d/%d" % (i, len(tutte)))
    except Exception as e:
        err += 1
        if err < 10: log("ERRORE %s: %s" % (p, e))
try:
    unreal.AssetCompilingManager.get().finish_all_compilation()
except Exception as e:
    log("finish_all_compilation: %s" % e)
log("FINE: %d animazioni caricate e compresse, %d errori" % (n, err))
