"""La Gola (23 nov) - creature Fab importate DIRETTAMENTE dai file FBX originali (esportati da Unreal), senza passare da Blender,
con il vecchio importatore FBX (Interchange scarta le ossa senza pesi, es. thigh_twist, e poi le animazioni non trovano le tracce).
Modello -> /Game/LaGola/Nemici/<Nome>/SK_<Nome>; animazioni -> A_<Nome>_<Clip>. Poi gola_fab_import.py mette i materiali. Log [FABD]."""
import unreal, os
EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
def log(s): unreal.log_warning("[FABD] " + str(s))
unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
R = "D:/Fab_Download/Fab_FBX/ROG_Creatures_Stickman/rog_stickman_fbx_x/rog_stickman_fbx"
GB = "D:/Fab_Download/Fab_FBX/Goblin_Dark/x/BentoPack_Goblin_Free/05_Goblin/Character/Goblin"   # goblin dark fantasy (Bento Pack), 23 nov sera
KN = "D:/Fab_Download/Fab_FBX/Knight_Dark/x/BentoPack_Knight_Free/01_Knight"   # cavaliere dark fantasy (Bento Pack), 24 nov
import glob as _glob
def kn(n): r = _glob.glob(KN + "/**/A_Knight_" + n + ".fbx", recursive=True); return r[0].replace("\\", "/") if r else ""
def gb(n): r = _glob.glob(GB + "/FBX/Animations/**/A_Goblin_" + n + ".fbx", recursive=True); return r[0].replace("\\", "/") if r else ""
LAVORI = {"Pellegrino_Senza_Volto": (R + "/meshes/sk_stickman.fbx", {
    "Idle": R + "/animations/a_stickman_idle.fbx", "Walk": R + "/animations/a_stickman_walk.fbx", "Run": R + "/animations/a_stickman_walk.fbx",
    "Attack": R + "/animations/a_stickman_attack_01.fbx", "Attack1": R + "/animations/a_stickman_attack_01.fbx", "Attack2": R + "/animations/a_stickman_attack_02.fbx",
    "Hurt": R + "/animations/a_stickman_hit_body_left.fbx", "Hit": R + "/animations/a_stickman_hit_body_right.fbx", "Death": R + "/animations/a_stickman_death.fbx",
    "Special": R + "/animations/a_stickman_taunt.fbx", "Roar": R + "/animations/a_stickman_look.fbx"}),
    "Goblin": (GB + "/FBX/SK_Goblin.fbx", {
        "Idle": GB + "/FBX/Animations/Idle/A_Goblin_idle_inplace.fbx", "Walk": GB + "/FBX/Animations/Locomotion/A_Goblin_km_walk_forward_inplace.fbx", "Run": GB + "/FBX/Animations/Locomotion/A_Goblin_km_run_forward_inplace.fbx",
        "Attack": GB + "/FBX/Animations/Combat_Attack/A_Goblin_km_attack_slash.fbx", "Attack1": GB + "/FBX/Animations/Combat_Attack/A_Goblin_km_attack_slash.fbx", "Attack2": GB + "/FBX/Animations/Combat_Attack/A_Goblin_km_attack_thrust.fbx",
        "Hurt": GB + "/FBX/Animations/HitReactions/A_Goblin_km_hit_front_inplace.fbx", "Hit": GB + "/FBX/Animations/HitReactions/A_Goblin_hit_to_body_01.fbx", "Death": GB + "/FBX/Animations/Death/A_Goblin_km_death_forward_inplace.fbx",
        "Special": GB + "/FBX/Animations/Combat_Attack/A_Goblin_km_attack_overhead.fbx", "Roar": GB + "/FBX/Animations/Emotes/A_Goblin_roar.fbx"}),
    # (24 nov) Hobgoblin e Re dei Goblin: lo stesso corpo del goblin dark fantasy, con pose e attacchi diversi (e la pelle di un altro verde, in gola_fab_import)
    "Hobgoblin": (GB + "/FBX/SK_Goblin.fbx", {k: gb(v) for k, v in {"Idle": "km_warrior_idle_level_v2_inplace", "Walk": "swagger_inplace", "Run": "km_sprint_inplace", "Attack": "chop", "Attack1": "chop", "Attack2": "km_attack_combo",
        "Hurt": "km_hit_back_inplace", "Hit": "hit_to_head", "Death": "km_death_backward_inplace", "Special": "km_leap_attack_inplace", "Roar": "km_battle_cry"}.items()}),
    "Re_dei_Goblin": (GB + "/FBX/SK_Goblin.fbx", {k: gb(v) for k, v in {"Idle": "km_idle_relaxed", "Walk": "swagger_inplace", "Run": "run_inplace", "Attack": "km_attack_overhead", "Attack1": "km_attack_overhead", "Attack2": "km_stab_frenzy",
        "Hurt": "hit_to_stomach", "Hit": "hit_to_side", "Death": "fall_inplace", "Special": "km_battle_cry", "Roar": "roar"}.items()}),
    "Berretto_Rosso": (GB + "/FBX/SK_Goblin.fbx", {k: gb(v) for k, v in {"Idle": "km_idle_combat", "Walk": "km_sneak_inplace", "Run": "km_scurry_inplace", "Attack": "km_stab_frenzy", "Attack1": "km_stab_frenzy", "Attack2": "km_attack_thrust",
        "Hurt": "hit_to_body_02", "Hit": "hit_to_head", "Death": "km_trip_fall_inplace", "Special": "km_cackle_hop", "Roar": "laugh_01"}.items()}),
    # (24 nov) cavaliere in armatura scura con lo spadone (parte separata legata a weapon_r)
    "Capitano_Ossa": (KN + "/Character/Knight/FBX/SK_Knight.fbx", {k: kn(v) for k, v in {"Idle": "km_warrior_idle_b_sword", "Walk": "km_walk_forward_inplace", "Run": "km_run_forward_inplace", "Attack": "km_attack_slash_sword", "Attack1": "km_attack_slash_sword", "Attack2": "km_spin_slash",
        "Hurt": "km_hit_front", "Hit": "hit_to_head", "Death": "km_death_backward_inplace", "Special": "km_parry_riposte_sword", "Roar": "km_battle_cry"}.items()}),
    "Soldato_Aurenne": (KN + "/Character/Knight/FBX/SK_Knight.fbx", {k: kn(v) for k, v in {"Idle": "idle_sword", "Walk": "km_march_forward_inplace", "Run": "km_sprint_inplace", "Attack": "km_rising_cut", "Attack1": "km_rising_cut", "Attack2": "km_lunge_thrust_2h",
        "Hurt": "hit_to_body_01", "Hit": "hit_to_side", "Death": "km_death_forward_inplace", "Special": "km_shoulder_charge_inplace", "Roar": "km_taunt"}.items()}),
    "Bakunawa": ("D:/Fab_Download/Fab_FBX/Sakura_Dragon/dragon_sakura_fbx_x/Dragon_Sakura_FBX/SK_Dragon_Sakura.fbx", "D:/Fab_Download/Fab_FBX/Sakura_Dragon/dragon_sakura_fbx_x/Dragon_Sakura_FBX/SK_Dragon_Sakura_Anims.fbx"),
}
# scartato il 23 nov: "Hobgoblin" = Muscle Orc (low poly da cartone, stona con lo stile realistico)
# un solo file con tutte le clip: si riconoscono dal nome (la prima parola chiave che compare)
PAROLE = [("Death", ["death", "die", "dead"]), ("Hit", ["hit", "hurt", "damage", "react"]), ("Attack2", ["attack_02", "attack2", "bite", "claw"]), ("Attack1", ["attack_01", "attack1", "attack", "breath", "fire"]),
          ("Run", ["run", "fly_fast", "sprint"]), ("Walk", ["walk", "fly"]), ("Roar", ["roar", "scream", "taunt"]), ("Idle", ["idle", "rest", "breathe"])]
ALIAS = {"Attack1": ["Attack"], "Hit": ["Hurt"], "Roar": ["Special"]}
# solo alcuni: un nome per riga in Saved/fab_solo.txt (vuoto = tutti)
_s = os.path.join(unreal.SystemLibrary.get_project_directory(), "Saved", "fab_solo.txt")
SOLO = [l.strip() for l in open(_s).read().splitlines() if l.strip()] if os.path.exists(_s) else []

CONVERTI_UNITA = False
def importa(fbx, dest, skel=None):
    t = unreal.AssetImportTask(); t.filename = fbx; t.destination_path = dest; t.replace_existing = True; t.automated = True; t.save = True
    o = unreal.FbxImportUI(); anim = skel is not None
    o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION if anim else unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    o.import_as_skeletal = True; o.import_mesh = not anim; o.import_animations = anim; o.import_materials = not anim; o.import_textures = False; o.create_physics_asset = not anim
    if skel: o.skeleton = skel
    o.skeletal_mesh_import_data.set_editor_property("import_morph_targets", False)
    if CONVERTI_UNITA: o.skeletal_mesh_import_data.set_editor_property("convert_scene_unit", True); o.anim_sequence_import_data.set_editor_property("convert_scene_unit", True); o.anim_sequence_import_data.set_editor_property("import_uniform_scale", 100.0)   # FBX in metri: la conversione vale per il modello ma non per le clip, che restano in metri (bacino a 0,64 cm) -> x100; (Bento Pack): senza, il modello esce 100 volte piu piccolo
    o.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
    o.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    t.options = o
    try: AT.import_asset_tasks([t])
    except Exception as e: log(f"  errore {os.path.basename(fbx)}: {e}")
    return list(t.imported_object_paths or [])

for nome, (mesh, clips) in LAVORI.items():
    if SOLO and nome not in SOLO: continue
    CONVERTI_UNITA = False   # (23 nov notte) il goblin resta in metri: modello e clip coerenti; lo porta alla misura il gioco (GolaFoe, creature Fab a 1,9 m)
    dest = f"/Game/LaGola/Nemici/{nome}"; tmp = f"/Game/LaGola/_FabD/{nome}"
    if EAL.does_directory_exist(dest):   # il modello vecchio non si cancella: va in Nemici_Vecchi (se non c e gia)
        if not EAL.does_directory_exist(f"/Game/LaGola/Nemici_Vecchi/{nome}"): EAL.rename_directory(dest, f"/Game/LaGola/Nemici_Vecchi/{nome}")
        else: EAL.delete_directory(dest)
    got = importa(mesh, tmp)
    sk = next((p.split(".")[0] for p in got if isinstance(EAL.load_asset(p), unreal.SkeletalMesh)), None)
    if not sk: log(f"{nome}: modello NON importato {got}"); continue
    for suf in ("", "_Skeleton", "_PhysicsAsset"):
        if EAL.does_asset_exist(sk + suf): EAL.rename_asset(sk + suf, f"{dest}/SK_{nome}{suf}")
    for p in EAL.list_assets(tmp, recursive=True):   # materiali creati dall'import
        a = EAL.load_asset(p)
        if isinstance(a, (unreal.MaterialInterface, unreal.Texture)): EAL.rename_asset(p.split(".")[0], dest + "/" + p.split("/")[-1].split(".")[0])
    skel = EAL.load_asset(f"{dest}/SK_{nome}_Skeleton"); log(f"{nome}: modello ok, ossa scheletro {len(skel.get_editor_property('bone_tree')) if skel else '?'}")
    if isinstance(clips, str):   # file unico con tutte le clip
        importa(clips, tmp + "/A", skel); nomi = [p.split(".")[0] for p in EAL.list_assets(tmp + "/A", recursive=True) if isinstance(EAL.load_asset(p), unreal.AnimSequence)]
        log(f"  clip nel file: {[n.split('/')[-1] for n in nomi]}"); prese = {}
        for clip, parole in PAROLE:   # per ogni clip le parole in ordine di priorita; i movimenti non prendono mai un attacco
            for w in parole:
                cand = [n for n in nomi if w in n.split("/")[-1].lower() and n not in prese.values() and (clip.startswith("Attack") or clip == "Roar" or "attack" not in n.lower())]
                if cand: prese[clip] = sorted(cand, key=len)[0]; break
        if "Run" not in prese and "Walk" in prese: prese["Run"] = prese["Walk"]
        if "Walk" not in prese and "Run" in prese: prese["Walk"] = prese["Run"]
        if "Attack2" not in prese and "Attack1" in prese: prese["Attack2"] = prese["Attack1"]
        for clip, n in prese.items():
            for c in [clip] + ALIAS.get(clip, []):
                EAL.duplicate_asset(n, f"{dest}/A_{nome}_{c}"); log(f"  {c} <- {n.split('/')[-1]}")
        clips = {}
    fatte = {}
    for clip, f in clips.items():
        if f in fatte: EAL.duplicate_asset(fatte[f], f"{dest}/A_{nome}_{clip}"); continue
        out = importa(f, tmp + "/A", skel)
        an = next((p.split(".")[0] for p in out if isinstance(EAL.load_asset(p), unreal.AnimSequence)), None)
        if not an: log(f"  {clip}: nessuna animazione"); continue
        dst = f"{dest}/A_{nome}_{clip}"; EAL.rename_asset(an, dst); fatte[f] = dst; log(f"  {clip} ok")
    EAL.save_directory(dest, only_if_is_dirty=False)
    if EAL.does_directory_exist("/Game/LaGola/_FabD"): EAL.delete_directory("/Game/LaGola/_FabD")
log("FINE")
# (24 nov) PARTI in FBX (armi legate a un osso, es. weapon_r): importate sullo scheletro della creatura come SK_<Nome>_ParteN (il gioco le attacca con leader pose)
PARTI_FBX = {"Capitano_Ossa": [KN + "/Weapons/Longsword/Knight/FBX/Props/SK_Knight_Longsword.fbx"], "Soldato_Aurenne": [KN + "/Weapons/Longsword/Knight/FBX/Props/SK_Knight_Longsword.fbx"]}
for nome, parti in PARTI_FBX.items():
    if SOLO and nome not in SOLO: continue
    dest = f"/Game/LaGola/Nemici/{nome}"; skel = EAL.load_asset(f"{dest}/SK_{nome}_Skeleton")
    if not skel: log(f"{nome}: manca lo scheletro per le parti"); continue
    for i, f in enumerate(parti):
        t = unreal.AssetImportTask(); t.filename = f; t.destination_path = f"/Game/LaGola/_FabP/{nome}"; t.replace_existing = True; t.automated = True; t.save = True
        o = unreal.FbxImportUI(); o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH); o.import_as_skeletal = True; o.import_mesh = True
        o.import_animations = False; o.import_materials = True; o.import_textures = False; o.create_physics_asset = False; o.skeleton = skel; t.options = o
        AT.import_asset_tasks([t])
        sk = next((p.split(".")[0] for p in (t.imported_object_paths or []) if isinstance(EAL.load_asset(p), unreal.SkeletalMesh)), None)
        dst = f"{dest}/SK_{nome}_Parte{i + 1}"
        if sk and EAL.does_asset_exist(dst): EAL.delete_asset(dst)
        log(f"{nome}: parte {i + 1} " + ("ok" if sk and EAL.rename_asset(sk, dst) else f"NON importata {t.imported_object_paths}"))
    EAL.save_directory(dest, only_if_is_dirty=False)
if EAL.does_directory_exist("/Game/LaGola/_FabP"): EAL.delete_directory("/Game/LaGola/_FabP")
