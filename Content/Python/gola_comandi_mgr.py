# -*- coding: utf-8 -*-
# (29 nov) Pad come Metal Gear Rising: Revengeance (richiesta di Brendon, DS4). Riscrive i tasti del pad in IMC_Gola:
#   Quadrato = colpo leggero (IA_Attack)      Triangolo = colpo forte (IA_Throw, gia cosi)
#   X = schivata (IA_Roll)                    Cerchio = interagisci (IA_Interact)
#   L2 = magia/scudo (IA_Block, gia cosi)     R2 = aggancio del bersaglio (nel codice)
#   R1 = corsa (nel codice)                   L1 = mossa speciale (nel codice); L1+Quadrato / L1+Triangolo = doni
#   frecce: oggetti (HUD), giu = bevi, su = pozione; L1+Cerchio = strappo/rampino (IA_Grab, nel codice)
# La tastiera non si tocca. Commandlet, righe "[COMANDI]".
import unreal
def log(m): unreal.log_warning("[COMANDI] " + str(m))
EAL = unreal.EditorAssetLibrary
imc = EAL.load_asset("/Game/LaGola/Input/IMC_Gola")
def ia(n): return EAL.load_asset("/Game/LaGola/Input/" + n)
def key(n): k = unreal.Key(); k.set_editor_property("key_name", n); return k
def togli(a, k):
    try: imc.unmap_key(ia(a), key(k)); log("tolto %s <- %s" % (a, k))
    except Exception as e: log("ERRORE togli %s %s: %s" % (a, k, e))
def metti(a, k):
    try: imc.map_key(ia(a), key(k)); log("messo %s <- %s" % (a, k))
    except Exception as e: log("ERRORE metti %s %s: %s" % (a, k, e))
if imc is None:
    log("IMC_Gola non trovato")
else:
    togli("IA_Attack", "Gamepad_RightTrigger");      metti("IA_Attack", "Gamepad_FaceButton_Left")
    togli("IA_Grab", "Gamepad_FaceButton_Left")      # strappo/rampino: L1+Cerchio (nel codice)
    togli("IA_Interact", "Gamepad_FaceButton_Bottom"); metti("IA_Interact", "Gamepad_FaceButton_Right")
    togli("IA_Roll", "Gamepad_FaceButton_Right");    metti("IA_Roll", "Gamepad_FaceButton_Bottom")
    togli("IA_Dono1", "Gamepad_LeftShoulder")        # L1 diventa la mossa speciale (nel codice); i doni con L1+Quadrato/Triangolo
    togli("IA_Dono2", "Gamepad_RightShoulder")       # R1 diventa la corsa
    togli("IA_Compass", "Gamepad_DPad_Left")         # la freccia sinistra resta per l'oggetto 1 (si sovrapponeva)
    ok = EAL.save_loaded_asset(imc, False); log("salvato: %s" % ok)
    m = imc.get_editor_property("default_key_mappings").get_editor_property("mappings")
    for x in m:
        k = x.get_editor_property("key").get_editor_property("key_name")
        if str(k).startswith("Gamepad"): log("ora %s -> %s" % (x.get_editor_property("action").get_name(), k))
log("FINE")
