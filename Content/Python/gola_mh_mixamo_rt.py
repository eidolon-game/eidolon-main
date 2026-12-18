# -*- coding: utf-8 -*-
"""
gola_npc_retarget.py — riporta le animazioni dei cittadini (Cittadino_1) sullo scheletro
dei nuovi NPC umani (MakeHuman / MPFB2 "game_engine").

Da lanciare come commandlet (NON dall'editor aperto con altro lavoro in corso):
  UnrealEditor-Cmd.exe D:\\LaGola\\LaGola.uproject -run=pythonscript
      -script="D:/LaGola/Content/Python/gola_npc_retarget.py" -unattended -nosplash -nopause

Passi:
  1. IK Rig sorgente (IK_Cittadino) e destinazione (IK_Umano): prova l'auto-generazione,
     se non trova catene le crea a mano coi nomi delle ossa trovati nello scheletro.
  2. IK Retargeter RTG_Cittadino_Umano: rig sorgente/destinazione, operazioni di default,
     mappatura catene, allineamento automatico della posa (T-pose / A-pose).
  3. Retarget in blocco: A_Cittadino_1_<Azione> -> /Game/LaGola/NPC/Umani/Anim/A_Umano_<Azione>.
  4. Salva tutto. Ogni passo scrive "[RETARGET] ..." nel log (unreal.log_warning, perche'
     print non si vede nei commandlet).

Ossa del Cittadino (da Tools/Blender/mh_body.py + humanoid.py): rig MakeHuman "default"
con rinomine: root (a terra, aggiunto), pelvis_root (= root MH, bacino), spine05..spine01
(spine05 e' la piu' bassa), neck01..neck03, head, clavicle.L, shoulder01.L, upperarm01.L,
upperarm02.L, lowerarm01.L, lowerarm02.L, hand_l (era wrist.L), pelvis.L, upperleg01.L,
upperleg02.L, lowerleg01.L, lowerleg02.L, foot.L, toe1-1.L ...
L'importatore FBX potrebbe aver cambiato i punti in trattini bassi: i nomi vengono
cercati con piu' varianti.
"""
import unreal

# ------------------------------------------------------------------ percorsi
SRC_DIR = "/Game/LaGola/Mixamo/XBot"
SRC_MESH = SRC_DIR + "/SK_XBot"
AZIONI = "Idle Walk Run Attack Attack2 Attack3 Leggero1 Leggero2 Leggero3 Pesante Squarcio Spezzaguardia AffondoPesante Rintocco Mietitura Spallata Picchiata Block Hurt Death Cast CastAOE Command".split()
TGT_DIR = "/MetaHumanCharacter/Body/IdentityTemplate"
TGT_MESH_PREFERITA = TGT_DIR + "/SKM_Body"
RT_DIR = "/Game/LaGola/MetaHuman/Retarget"
OUT_DIR = "/Game/LaGola/MetaHuman/Anim"
IK_SRC_NOME = "IK_XBot"
IK_TGT_NOME = "IK_MetaHuman"
RTG_NOME = "RTG_XBot_MH"
ALLINEA_POSA = True   # allinea la posa di retarget della destinazione a quella sorgente

# Catene: nome -> (candidati osso iniziale, candidati osso finale). Stessi nomi per i due rig,
# cosi' la mappatura "Exact"/"Fuzzy" le accoppia da sola.
CATENE_SRC = [
    ("Spine",         ["mixamorig:Spine", "mixamorig_Spine"],        ["mixamorig:Spine2", "mixamorig_Spine2"]),
    ("Neck",          ["mixamorig:Neck", "mixamorig_Neck"],          ["mixamorig:Neck", "mixamorig_Neck"]),
    ("Head",          ["mixamorig:Head", "mixamorig_Head"],          ["mixamorig:Head", "mixamorig_Head"]),
    ("LeftClavicle",  ["mixamorig:LeftShoulder", "mixamorig_LeftShoulder"],   ["mixamorig:LeftShoulder", "mixamorig_LeftShoulder"]),
    ("RightClavicle", ["mixamorig:RightShoulder", "mixamorig_RightShoulder"], ["mixamorig:RightShoulder", "mixamorig_RightShoulder"]),
    ("LeftArm",       ["mixamorig:LeftArm", "mixamorig_LeftArm"],    ["mixamorig:LeftHand", "mixamorig_LeftHand"]),
    ("RightArm",      ["mixamorig:RightArm", "mixamorig_RightArm"],  ["mixamorig:RightHand", "mixamorig_RightHand"]),
    ("LeftLeg",       ["mixamorig:LeftUpLeg", "mixamorig_LeftUpLeg"],  ["mixamorig:LeftFoot", "mixamorig_LeftFoot"]),
    ("RightLeg",      ["mixamorig:RightUpLeg", "mixamorig_RightUpLeg"], ["mixamorig:RightFoot", "mixamorig_RightFoot"]),
]
RADICE_SRC = ["mixamorig:Hips", "mixamorig_Hips"]
MOTO_SRC = ["mixamorig:Hips", "mixamorig_Hips"]

# Scheletro MPFB2 "game_engine" (nomi tipo UE4)
CATENE_TGT = [
    ("Spine",         ["spine_01"],                   ["spine_05", "spine_04", "spine_03", "spine_02"]),
    ("Neck",          ["neck_01"],                    ["neck_02", "neck_01"]),
    ("Head",          ["head"],                       ["head"]),
    ("LeftClavicle",  ["clavicle_l"],                 ["clavicle_l"]),
    ("RightClavicle", ["clavicle_r"],                 ["clavicle_r"]),
    ("LeftArm",       ["upperarm_l"],                 ["hand_l"]),
    ("RightArm",      ["upperarm_r"],                 ["hand_r"]),
    ("LeftLeg",       ["thigh_l"],                    ["foot_l", "calf_l"]),
    ("RightLeg",      ["thigh_r"],                    ["foot_r", "calf_r"]),
]
RADICE_TGT = ["pelvis", "spine_01"]
MOTO_TGT = ["root"]
CATENE_ESSENZIALI = {"spine", "leftarm", "rightarm", "leftleg", "rightleg"}


def log(msg):
    unreal.log_warning("[RETARGET] " + str(msg))


def errore(passo, e):
    log("ERRORE in %s: %s: %s" % (passo, type(e).__name__, e))


# ------------------------------------------------------------------ utilita'
def enum_val(nome_enum, *valori):
    """unreal.<Enum>.<VALORE> provando piu' grafie (cambiano tra versioni)."""
    en = getattr(unreal, nome_enum, None)
    if en is None:
        return None
    for v in valori:
        if hasattr(en, v):
            return getattr(en, v)
    return None


SRC_E = enum_val("RetargetSourceOrTarget", "SOURCE", "Source")
TGT_E = enum_val("RetargetSourceOrTarget", "TARGET", "Target")


def aspetta_registro():
    try:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        if hasattr(ar, "search_all_assets"):
            ar.search_all_assets(True)
        if hasattr(ar, "wait_for_completion"):
            ar.wait_for_completion()
        log("registro asset pronto")
    except Exception as e:
        errore("registro asset", e)


def carica(percorso):
    try:
        if unreal.EditorAssetLibrary.does_asset_exist(percorso):
            return unreal.EditorAssetLibrary.load_asset(percorso)
    except Exception as e:
        errore("carica " + percorso, e)
    return None


def asset_della_classe(cartella, classe):
    out = []
    try:
        for p in unreal.EditorAssetLibrary.list_assets(cartella, recursive=False, include_folder=False):
            p = str(p).split(".")[0]
            a = carica(p)
            if a is not None and isinstance(a, classe):
                out.append(a)
    except Exception as e:
        errore("elenco " + cartella, e)
    return out


def scheletro_di(mesh):
    for nome in ("skeleton",):
        try:
            s = mesh.get_editor_property(nome)
            if s:
                return s
        except Exception:
            pass
    try:
        return mesh.skeleton
    except Exception:
        return None


def nomi_ossa(skel):
    """Nomi delle ossa dalla posa di riferimento (AnimPoseExtensions, editor)."""
    try:
        ape = unreal.AnimPoseExtensions
        posa = ape.get_reference_pose(skel)
        return [str(n) for n in ape.get_bone_names(posa)]
    except Exception as e:
        errore("nomi ossa di " + skel.get_name(), e)
    return []


def varianti(nome):
    """'clavicle.L' -> ['clavicle.L','clavicle_L','clavicle_l','clavicle.l', ...]"""
    vs = [nome, nome.replace(".", "_"), nome.replace("_", ".")]
    for b in list(vs):
        if len(b) > 2 and b[-2] in "._" and b[-1] in "LRlr":
            vs.append(b[:-1] + b[-1].swapcase())
    return vs


def trova_osso(ossa, candidati):
    """Primo candidato presente (confronto anche senza maiuscole e con varianti . / _)."""
    if not ossa:
        return candidati[0]  # niente elenco: si prova alla cieca
    basso = {o.lower(): o for o in ossa}
    for c in candidati:
        for v in varianti(c):
            if v in ossa:
                return v
            if v.lower() in basso:
                return basso[v.lower()]
    return None


# ------------------------------------------------------------------ 1. IK Rig
def crea_o_carica_ik_rig(nome):
    percorso = RT_DIR + "/" + nome
    rig = carica(percorso)
    if rig is not None:
        log("IK Rig riusato: " + percorso)
        return rig
    try:
        fac = getattr(unreal, "IKRigDefinitionFactory", None)
        if fac is not None and hasattr(fac, "create_new_ik_rig_asset"):
            rig = fac.create_new_ik_rig_asset(RT_DIR, nome)
    except Exception as e:
        errore("create_new_ik_rig_asset " + nome, e)
    if rig is None:
        try:
            tools = unreal.AssetToolsHelpers.get_asset_tools()
            rig = tools.create_asset(nome, RT_DIR, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
        except Exception as e:
            errore("create_asset IK Rig " + nome, e)
    log("IK Rig creato: %s -> %s" % (percorso, "ok" if rig else "FALLITO"))
    return rig


def catene_di(ctrl):
    try:
        return [str(c.get_editor_property("chain_name")) for c in ctrl.get_retarget_chains()]
    except Exception:
        try:
            return [str(c.chain_name) for c in ctrl.get_retarget_chains()]
        except Exception as e:
            errore("lettura catene", e)
    return []


def imposta_radice(ctrl, osso):
    for fn in ("set_retarget_root", "set_pelvis_bone"):
        if hasattr(ctrl, fn):
            try:
                getattr(ctrl, fn)(osso)
                return True
            except Exception as e:
                errore(fn, e)
    return False


def prepara_ik_rig(rig, mesh, catene, radice, moto, etichetta):
    ctrl = unreal.IKRigController.get_controller(rig)
    try:
        ok = ctrl.set_skeletal_mesh(mesh)
        log("%s: set_skeletal_mesh -> %s" % (etichetta, ok))
    except Exception as e:
        errore(etichetta + " set_skeletal_mesh", e)
        return ctrl

    # rig riusato: si ripulisce per ricostruire sempre uguale
    for c in catene_di(ctrl):
        try:
            ctrl.remove_retarget_chain(c)
        except Exception as e:
            errore(etichetta + " rimozione catena " + c, e)

    ossa = nomi_ossa(scheletro_di(mesh))
    log("%s: %d ossa, prime: %s" % (etichetta, len(ossa), ", ".join(ossa[:30])))

    # tentativo automatico (funziona sugli scheletri tipo UE/Mixamo riconosciuti)
    auto = False
    if hasattr(ctrl, "apply_auto_generated_retarget_definition"):
        try:
            auto = bool(ctrl.apply_auto_generated_retarget_definition())
        except Exception as e:
            errore(etichetta + " auto-definizione", e)
    nomi_auto = catene_di(ctrl)
    log("%s: auto-definizione=%s, catene=%d %s" % (etichetta, auto, len(nomi_auto), nomi_auto))
    if auto and hasattr(ctrl, "apply_auto_fbik"):
        try:
            log("%s: auto FBIK -> %s" % (etichetta, ctrl.apply_auto_fbik()))
        except Exception as e:
            errore(etichetta + " auto FBIK", e)

    essenziali_ok = CATENE_ESSENZIALI.issubset({n.lower() for n in nomi_auto})
    if not essenziali_ok:
        # niente auto (o incompleta): catene a mano coi nomi trovati
        if nomi_auto:
            for c in nomi_auto:
                try:
                    ctrl.remove_retarget_chain(c)
                except Exception:
                    pass
        fatte = 0
        for nome, ini, fin in catene:
            a = trova_osso(ossa, ini)
            b = trova_osso(ossa, fin)
            if not a or not b:
                log("%s: catena %s SALTATA (ossa non trovate: %s / %s)" % (etichetta, nome, ini, fin))
                continue
            try:
                r = ctrl.add_retarget_chain(nome, a, b, "")
                log("%s: catena %s %s -> %s => %s" % (etichetta, nome, a, b, r))
                fatte += 1
            except Exception as e:
                errore("%s catena %s" % (etichetta, nome), e)
        log("%s: catene manuali create %d/%d" % (etichetta, fatte, len(catene)))

    # radice del retarget (bacino) e osso del moto
    rad = trova_osso(ossa, radice)
    if rad:
        log("%s: radice retarget %s -> %s" % (etichetta, rad, imposta_radice(ctrl, rad)))
    mo = trova_osso(ossa, moto)
    if mo and hasattr(ctrl, "set_root_motion_bone"):
        try:
            log("%s: osso moto %s -> %s" % (etichetta, mo, ctrl.set_root_motion_bone(mo)))
        except Exception as e:
            errore(etichetta + " osso moto", e)
    try:
        log("%s: radice finale=%s, catene finali=%s" % (etichetta, ctrl.get_retarget_root(), catene_di(ctrl)))
    except Exception:
        pass
    return ctrl


# ------------------------------------------------------------------ 2. Retargeter
def crea_o_carica_retargeter():
    percorso = RT_DIR + "/" + RTG_NOME
    rtg = carica(percorso)
    if rtg is not None:
        log("Retargeter riusato: " + percorso)
        return rtg
    try:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        rtg = tools.create_asset(RTG_NOME, RT_DIR, unreal.IKRetargeter, unreal.IKRetargetFactory())
    except Exception as e:
        errore("create_asset retargeter", e)
    log("Retargeter creato: %s -> %s" % (percorso, "ok" if rtg else "FALLITO"))
    return rtg


def prepara_retargeter(rtg, rig_src, rig_tgt, mesh_src, mesh_tgt, catene_src):
    ctrl = unreal.IKRetargeterController.get_controller(rtg)

    # rig sorgente / destinazione (API cambiata tra versioni)
    def metti_rig(lato_e, rig, vecchio):
        if hasattr(ctrl, "set_ik_rig") and lato_e is not None:
            ctrl.set_ik_rig(lato_e, rig)
        elif hasattr(ctrl, vecchio):
            getattr(ctrl, vecchio)(rig)
        else:
            raise RuntimeError("nessun metodo per impostare l'IK Rig")
    for lato, lato_e, rig, vecchio in (("sorgente", SRC_E, rig_src, "set_source_ik_rig"),
                                       ("destinazione", TGT_E, rig_tgt, "set_target_ik_rig")):
        try:
            metti_rig(lato_e, rig, vecchio)
            log("rig %s impostato" % lato)
        except Exception as e:
            errore("rig " + lato, e)

    # mesh di anteprima (servono anche al batch)
    for lato, lato_e, mesh, vecchio in (("sorgente", SRC_E, mesh_src, "set_source_preview_mesh"),
                                        ("destinazione", TGT_E, mesh_tgt, "set_target_preview_mesh")):
        try:
            if hasattr(ctrl, "set_preview_mesh") and lato_e is not None:
                ctrl.set_preview_mesh(lato_e, mesh)
            elif hasattr(ctrl, vecchio):
                getattr(ctrl, vecchio)(mesh)
            log("mesh anteprima %s impostata" % lato)
        except Exception as e:
            errore("mesh anteprima " + lato, e)

    # 5.6+: lo stack di operazioni (Pelvis, FK Chains, IK Chains, IK, Root Motion)
    if hasattr(ctrl, "add_default_ops"):
        try:
            ctrl.add_default_ops()
            n = ctrl.get_num_retarget_ops() if hasattr(ctrl, "get_num_retarget_ops") else "?"
            log("operazioni di default aggiunte, totale %s" % n)
        except Exception as e:
            errore("add_default_ops", e)
        if hasattr(ctrl, "assign_ik_rig_to_all_ops"):
            for lato_e, rig in ((SRC_E, rig_src), (TGT_E, rig_tgt)):
                try:
                    ctrl.assign_ik_rig_to_all_ops(lato_e, rig)
                except Exception as e:
                    errore("assign_ik_rig_to_all_ops", e)

    # mappatura catene: prima esatta, poi "fuzzy" per quelle rimaste, poi a mano per nome
    for tipo in (("EXACT", "Exact"),):   # (13 nov) niente FUZZY: abbinava il piede al braccio
        t = enum_val("AutoMapChainType", *tipo)
        if t is None or not hasattr(ctrl, "auto_map_chains"):
            continue
        try:
            ctrl.auto_map_chains(t, False)
            log("auto_map_chains %s fatto" % tipo[0])
        except TypeError:
            try:
                ctrl.auto_map_chains(t, False, "")
                log("auto_map_chains %s fatto (3 argomenti)" % tipo[0])
            except Exception as e:
                errore("auto_map_chains " + tipo[0], e)
        except Exception as e:
            errore("auto_map_chains " + tipo[0], e)

    try:
        tgt_ctrl = unreal.IKRigController.get_controller(rig_tgt)
        src_nomi = {n.lower(): n for n in catene_di(unreal.IKRigController.get_controller(rig_src))}
        mappate = 0
        for tc in catene_di(tgt_ctrl):
            sc = None
            if hasattr(ctrl, "get_source_chain"):
                try:
                    sc = str(ctrl.get_source_chain(tc))
                except Exception:
                    sc = None
            if sc and sc != "None" and sc.lower() != tc.lower():   # (13 nov) abbinamento sbagliato (es. LeftFoot <- LeftArm): togli
                try:
                    ctrl.set_source_chain(unreal.Name("None") if hasattr(unreal, "Name") else "None", tc); sc = None
                except Exception as e:
                    errore("togli abbinamento " + tc, e)
            if (not sc or sc == "None") and tc.lower() in src_nomi and hasattr(ctrl, "set_source_chain"):
                try:
                    ctrl.set_source_chain(src_nomi[tc.lower()], tc)
                    sc = src_nomi[tc.lower()]
                except Exception as e:
                    errore("set_source_chain " + tc, e)
            if sc and sc != "None":
                mappate += 1
            log("mappa: %s <- %s" % (tc, sc))
        log("catene destinazione mappate: %d" % mappate)
    except Exception as e:
        errore("verifica mappatura", e)

    # posa di retarget: una e' in T e l'altra in A -> allinea la destinazione alla sorgente
    if ALLINEA_POSA and hasattr(ctrl, "auto_align_all_bones"):
        metodo = enum_val("RetargetAutoAlignMethod", "CHAIN_TO_CHAIN", "ChainToChain")
        try:
            if metodo is not None:
                ctrl.auto_align_all_bones(TGT_E, metodo)
            else:
                ctrl.auto_align_all_bones(TGT_E)
            log("posa destinazione allineata (auto_align_all_bones)")
        except Exception as e:
            errore("auto_align_all_bones", e)
    else:
        log("auto_align_all_bones non disponibile o disattivato")
    return ctrl


# ------------------------------------------------------------------ 3. batch
def imposta(struttura, valore, *nomi):
    for n in nomi:
        try:
            struttura.set_editor_property(n, valore)
            return True
        except Exception:
            try:
                setattr(struttura, n, valore)
                return True
            except Exception:
                pass
    log("campo non impostato: %s" % (nomi,))
    return False


def retarget_in_blocco(mesh_src, mesh_tgt, rtg):
    dati = []
    for az in AZIONI:
        p = "%s/A_XB_%s" % (SRC_DIR, az)
        try:
            if unreal.EditorAssetLibrary.does_asset_exist(p):
                ad = unreal.EditorAssetLibrary.find_asset_data(p)
                dati.append(ad)
            else:
                log("animazione mancante: " + p)
        except Exception as e:
            errore("asset data " + p, e)
    log("animazioni sorgente trovate: %d/%d" % (len(dati), len(AZIONI)))
    if not dati:
        return []
    try:
        if not unreal.EditorAssetLibrary.does_directory_exist(OUT_DIR):
            unreal.EditorAssetLibrary.make_directory(OUT_DIR)
    except Exception as e:
        errore("cartella " + OUT_DIR, e)

    bo = getattr(unreal, "IKRetargetBatchOperation", None)
    if bo is None:
        log("IKRetargetBatchOperation NON disponibile in Python: batch impossibile")
        return []

    risultato = None
    # 5.8: run_batch_retarget con la struttura d'ingresso
    if hasattr(bo, "run_batch_retarget") and hasattr(unreal, "IKRetargetBatchOperationInputs"):
        try:
            inp = unreal.IKRetargetBatchOperationInputs()
            imposta(inp, dati, "assets_to_retarget")
            imposta(inp, mesh_src, "source_mesh")
            imposta(inp, mesh_tgt, "target_mesh")
            imposta(inp, rtg, "ik_retarget_asset")
            imposta(inp, "A_XB_", "search")
            imposta(inp, "A_MH_", "replace")
            imposta(inp, "", "prefix")
            imposta(inp, "", "suffix")
            imposta(inp, OUT_DIR, "target_path")
            imposta(inp, False, "use_source_path", "b_use_source_path")
            imposta(inp, False, "include_referenced_assets", "b_include_referenced_assets")
            imposta(inp, True, "overwrite_existing_files", "b_overwrite_existing_files")
            risultato = bo.run_batch_retarget(inp)
            log("run_batch_retarget eseguito")
        except Exception as e:
            errore("run_batch_retarget", e)
            risultato = None
    # versioni precedenti (deprecata in 5.8 ma ancora presente)
    if risultato is None and hasattr(bo, "duplicate_and_retarget"):
        try:
            risultato = bo.duplicate_and_retarget(dati, mesh_src, mesh_tgt, rtg,
                                                  "A_XB_", "A_MH_", "", "",
                                                  OUT_DIR, False, False, True)
            log("duplicate_and_retarget eseguito (firma completa)")
        except Exception as e:
            errore("duplicate_and_retarget (firma completa)", e)
            try:
                # firma vecchia (5.0-5.2): senza percorso, finisce accanto all'originale
                risultato = bo.duplicate_and_retarget(dati, mesh_src, mesh_tgt, rtg,
                                                      "A_XB_", "A_MH_", "", "", False)
                log("duplicate_and_retarget eseguito (firma vecchia: controlla la cartella sorgente)")
            except Exception as e2:
                errore("duplicate_and_retarget (firma vecchia)", e2)
    if risultato is None:
        log("nessuna API di batch funzionante")
        return []
    nomi = []
    for ad in risultato:
        try:
            nomi.append(str(ad.package_name))
        except Exception:
            nomi.append(str(ad))
    log("animazioni create: %d -> %s" % (len(nomi), nomi))
    return nomi


# ------------------------------------------------------------------ 4. principale
def principale():
    log("INIZIO")
    aspetta_registro()
    try:
        if not unreal.EditorAssetLibrary.does_directory_exist(RT_DIR):
            unreal.EditorAssetLibrary.make_directory(RT_DIR)
    except Exception as e:
        errore("cartella " + RT_DIR, e)

    mesh_src = carica(SRC_MESH)
    log("mesh sorgente %s -> %s" % (SRC_MESH, "ok" if mesh_src else "MANCANTE"))

    # destinazione: lo scheletro condiviso e la mesh preferita (o la prima trovata)
    skel_tgt = asset_della_classe(TGT_DIR, unreal.Skeleton)
    log("scheletri in %s: %s" % (TGT_DIR, [s.get_path_name() for s in skel_tgt]))
    mesh_tgt = carica(TGT_MESH_PREFERITA)
    if mesh_tgt is None:
        cand = sorted(asset_della_classe(TGT_DIR, unreal.SkeletalMesh), key=lambda m: m.get_name())
        mesh_tgt = cand[0] if cand else None
    log("mesh destinazione -> %s" % (mesh_tgt.get_path_name() if mesh_tgt else "MANCANTE"))
    if mesh_tgt is not None and skel_tgt:
        sk = scheletro_di(mesh_tgt)
        log("scheletro della mesh destinazione: %s" % (sk.get_path_name() if sk else "?"))
    if mesh_src is None or mesh_tgt is None:
        log("mesh mancanti: mi fermo")
        log("FINE")
        return

    salvare = []
    rig_src = rig_tgt = rtg = None
    try:
        rig_src = crea_o_carica_ik_rig(IK_SRC_NOME)
        if rig_src:
            prepara_ik_rig(rig_src, mesh_src, CATENE_SRC, RADICE_SRC, MOTO_SRC, "IK_Cittadino")
            salvare.append(rig_src)
    except Exception as e:
        errore("IK Rig sorgente", e)
    try:
        rig_tgt = crea_o_carica_ik_rig(IK_TGT_NOME)
        if rig_tgt:
            prepara_ik_rig(rig_tgt, mesh_tgt, CATENE_TGT, RADICE_TGT, MOTO_TGT, "IK_Umano")
            salvare.append(rig_tgt)
    except Exception as e:
        errore("IK Rig destinazione", e)

    if rig_src and rig_tgt:
        try:
            rtg = crea_o_carica_retargeter()
            if rtg:
                prepara_retargeter(rtg, rig_src, rig_tgt, mesh_src, mesh_tgt, CATENE_SRC)
                salvare.append(rtg)
        except Exception as e:
            errore("retargeter", e)

    # salva prima del batch: se il batch si pianta, rig e retargeter restano
    for a in salvare:
        try:
            ok = unreal.EditorAssetLibrary.save_loaded_asset(a, False)
            log("salvato %s -> %s" % (a.get_path_name(), ok))
        except Exception as e:
            errore("salvataggio " + a.get_name(), e)

    creati = []
    if rtg:
        try:
            creati = retarget_in_blocco(mesh_src, mesh_tgt, rtg)
        except Exception as e:
            errore("batch", e)
    for p in creati:
        try:
            ok = unreal.EditorAssetLibrary.save_asset(p, False)
            log("salvata animazione %s -> %s" % (p, ok))
        except Exception as e:
            errore("salvataggio " + p, e)
    try:
        if unreal.EditorAssetLibrary.does_directory_exist(OUT_DIR):
            unreal.EditorAssetLibrary.save_directory(OUT_DIR, only_if_is_dirty=True, recursive=True)
    except Exception as e:
        errore("save_directory", e)
    log("riepilogo: rig sorgente=%s rig dest=%s retargeter=%s animazioni=%d"
        % (bool(rig_src), bool(rig_tgt), bool(rtg), len(creati)))
    log("FINE")


try:
    principale()
except Exception as _e:
    errore("principale", _e)
    unreal.log_warning("[RETARGET] FINE")
