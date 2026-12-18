# -*- coding: utf-8 -*-
# (28 nov) Controllo delle clip di Aurora riadattate: scala/posizione di root, pelvis e mano destra a meta clip, confronto con una clip vecchia.
import unreal, math
EAL = unreal.EditorAssetLibrary
def log(m): unreal.log_warning("[AURCHK] " + str(m))
base = "/Game/LaGola/Creatures/Gola_Corpo/"
nomi = ["A_Gola_Corpo_Leggero1", "A_Gola_Corpo_Aur_Primary_Attack_A", "A_Gola_Corpo_Aur_Primary_Attack_Slow_B", "A_Gola_Corpo_Aur_Ability_RMB_Fwd", "A_Gola_Corpo_Aur_HitReact_Front"]
for n in nomi:
    a = EAL.load_asset(base + n)
    if a is None: log("%s MANCANTE" % n); continue
    L = a.get_editor_property("sequence_length") if hasattr(a, "get_editor_property") else 0
    try: L = unreal.AnimationLibrary.get_sequence_length(a)
    except Exception: pass
    sk = a.get_editor_property("skeleton")
    log("%s durata %.2f scheletro %s" % (n, L, sk.get_path_name() if sk else None))
    for b in ["root", "pelvis", "spine_01", "hand_r", "Hips", "Root"]:
        for t in [0.0, L * 0.5]:
            try:
                tr = unreal.AnimationLibrary.get_bone_pose_for_time(a, b, t, False)
                log("  %s t=%.2f pos %s scala %s" % (b, t, tr.translation, tr.scale3d))
            except Exception as e:
                pass
