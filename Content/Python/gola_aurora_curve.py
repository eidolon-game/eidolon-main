# -*- coding: utf-8 -*-
# (27 nov) Le clip di Aurora riadattate (A_Gola_Corpo_Aur_*) portano curve che lo scheletro del protagonista non conosce:
# caricandole nel gioco (-game) UAnimSequence::PostLoad -> USkeleton::AccumulateCurveMetaData -> UEditorEngine::BeginTransaction
# va in crash (niente editor). Qui si tolgono le curve dalle clip e si salva lo scheletro. Commandlet:
#   UnrealEditor-Cmd.exe D:\LaGola\LaGola.uproject -run=pythonscript -script="D:/LaGola/Content/Python/gola_aurora_curve.py" -unattended -nosplash -nopause
import unreal
EAL = unreal.EditorAssetLibrary
def log(m): unreal.log_warning("[AURCURVE] " + str(m))
paths = [p.split(".")[0] for p in EAL.list_assets("/Game/LaGola/Creatures/Gola_Corpo", recursive=False) if "/A_Gola_Corpo_Aur_" in p]
log("clip di Aurora: %d" % len(paths))
n = 0
for p in paths:
    a = EAL.load_asset(p)
    if a is None: continue
    try:
        try: unreal.AnimationLibrary.remove_all_curve_data(a)
        except Exception as e: log("remove_all_curve_data %s: %s" % (p, e))
        EAL.save_loaded_asset(a, False); n += 1
    except Exception as e: log("ERRORE %s: %s" % (p, e))
for sk in ["/Game/LaGola/Creatures/Gola_Corpo/SK_Gola_Corpo_Skeleton"]:
    s = EAL.load_asset(sk)
    if s: log("scheletro salvato: %s" % EAL.save_loaded_asset(s, False))
log("FINE: %d clip senza curve" % n)
