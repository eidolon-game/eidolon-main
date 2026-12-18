"""La Gola (23 nov) - creature Fab arrivate in formato UNREAL (dal launcher, in /Game/<Pacchetto>): copia modello e animazioni in
/Game/LaGola/Nemici/<Nome> con i nomi che il gioco cerca (SK_<Nome>, A_<Nome>_<Clip>). Il vecchio modello va in /Game/LaGola/Nemici_Vecchi.
I materiali restano quelli originali del pacchetto (il codice non ridipinge i materiali fuori da /Game/LaGola). Log [FABUE].
Una creatura gia' fatta (SK_<Nome> che viene dallo stesso pacchetto) si salta; per rifarla cancella la sua cartella."""
import unreal
EAL = unreal.EditorAssetLibrary
def log(s): unreal.log_warning("[FABUE] " + str(s))
LAVORI = {
    "Ghoul": ("/Game/Whisper/Base_Mesh/SK_Whisper", "/Game/Whisper/Animations/Anim_Whisper_", {
        "Idle": "Idle1", "Walk": "Walk1", "Run": "Run", "Attack": "Attack1", "Attack1": "Attack1", "Attack2": "Attack2", "Attack3": "Attack3",
        "Hurt": "Taking_Damage1", "Hit": "Taking_Damage2", "Death": "Death", "Special": "Idle3", "Roar": "Idle4"}),
    "Ghoul_Anziano": ("/Game/Whisper/Base_Mesh/SK_Whisper", "/Game/Whisper/Animations/Anim_Whisper_", {   # il capo dei ghoul: stesso corpo, altre pose
        "Idle": "Idle2", "Walk": "Walk2", "Run": "Run", "Attack": "Attack2", "Attack1": "Attack2", "Attack2": "Attack3", "Attack3": "Attack1",
        "Hurt": "Taking_Damage2", "Hit": "Taking_Damage1", "Death": "Death", "Special": "Idle4", "Roar": "Idle3"}),
    "Kraken_Giovane": ("/Game/Kraken/Meshes/KRAKEN", "/Game/Kraken/Animations/KRAKEN_", {
        "Idle": "idle", "Walk": "walk", "Run": "walk", "Attack": "smashAttack", "Attack1": "smashAttack", "Attack2": "sweepAttack", "Attack3": "smashAttackForward",
        "Hurt": "getHit", "Hit": "getHit", "Death": "death", "Special": "sweepAttack2HitCombo", "Roar": "turn45Left"}),
    "Kraken_Cento_Braccia": ("/Game/Kraken/Meshes/KRAKEN", "/Game/Kraken/Animations/KRAKEN_", {
        "Idle": "idle", "Walk": "walk", "Run": "walk", "Attack": "sweepSmashAttack3HitCombo", "Attack1": "sweepSmashAttack3HitCombo", "Attack2": "sweepAttack2HitCombo", "Attack3": "smashAttackForward",
        "Hurt": "getHit", "Hit": "getHit", "Death": "death", "Special": "turn45RightSmashAttack", "Roar": "turn45LeftSmashAttack"}),
    # Quadruped Fantasy Creatures (Protofactor): il Barghest ha criniera e coda come mesh a parte (qui solo il corpo)
    "Barghest": ("/Game/QuadrapedCreatures/Barghest/Meshes/SK_BARGHEST", "/Game/QuadrapedCreatures/Barghest/Animations/BARGHEST_", {
        "Idle": "idleBreathe", "Walk": "walk", "Run": "run", "Attack": "biteNormal", "Attack1": "biteNormal", "Attack2": "jumpBiteNormal", "Attack3": "runBite",
        "Hurt": "getHitNormal", "Hit": "getHitNormal", "Death": "deathNormal", "Special": "jumpBiteAggressive", "Roar": "idleLookAround"}),
    "Lupo_Basalto": ("/Game/QuadrapedCreatures/Barghest/Meshes/SK_BARGHEST", "/Game/QuadrapedCreatures/Barghest/Animations/BARGHEST_", {
        "Idle": "idleAggressive", "Walk": "walk", "Run": "run", "Attack": "biteAggressive", "Attack1": "biteAggressive", "Attack2": "jumpBiteAggressive", "Attack3": "runBite",
        "Hurt": "getHitAggressive", "Hit": "getHitAggressive", "Death": "deathAggressive", "Special": "jumpBiteAggressive", "Roar": "idleAggressive"}),
    "Peluda": ("/Game/QuadrapedCreatures/MountainDragon/Meshes/SK_MOUNTAIN_DRAGON", "/Game/QuadrapedCreatures/MountainDragon/Animations/ANIM_MOUNTAIN_DRAGON_", {
        "Idle": "idleBreathe", "Walk": "walk", "Run": "run", "Attack": "bite", "Attack1": "bite", "Attack2": "LeftClawsAttackForward", "Attack3": "ClawsAttack2HitComboForward",
        "Hurt": "getHitFront", "Hit": "getHitLeft", "Death": "death", "Special": "spreadFire", "Roar": "spitFireBall"}),
    "Salamandra_Brina": ("/Game/QuadrapedCreatures/MountainDragon/Meshes/SK_MOUNTAIN_DRAGON", "/Game/QuadrapedCreatures/MountainDragon/Animations/ANIM_MOUNTAIN_DRAGON_", {   # (24 nov) prima gatti lilla provvisori
        "Idle": "idleLookAround", "Walk": "walk", "Run": "run", "Attack": "rightClawsAttackForward", "Attack1": "rightClawsAttackForward", "Attack2": "bite", "Attack3": "biteGrabThrow",
        "Hurt": "getHitRight", "Hit": "getHitFront", "Death": "deathHitTheGround", "Special": "spitFireBall", "Roar": "idleBreathe"}),
    "Chimera": ("/Game/QuadrapedCreatures/Griffon/Meshes/SK_Griffon", "/Game/QuadrapedCreatures/Griffon/Animations/ANIM_Griffon_", {
        "Idle": "Idle", "Walk": "Walk", "Run": "Gallop", "Attack": "BiteAttack", "Attack1": "BiteAttack", "Attack2": "LeftClawsAttack", "Attack3": "2HitComboAttack",
        "Hurt": "GetHit1", "Hit": "GetHit2", "Death": "Death", "Special": "3HitComboAttack", "Roar": "RightClawsAttack"}),
    # (24 nov) Minotauro -> Jotun della Caldera; Deep Hunter (sa solo nuotare) -> Medusa Pendula, che galleggia
    "Jotun_Caldera": ("/Game/minotaur1/Mesh/sk_minotaur1", "/Game/minotaur1/Animation/anim_minotaur1_", {
        "Idle": "idle", "Walk": "walk_forward", "Run": "run", "Attack": "attack1", "Attack1": "attack1", "Attack2": "attack2", "Attack3": "attack3",
        "Hurt": "hit_1", "Hit": "hit_2", "Death": "death", "Special": "attack4_kick", "Roar": "idle"}),
    "Medusa_Pendula": ("/Game/Deep_Hunter/Character/SKM_Deep_hunter", "/Game/Deep_Hunter/Anims/Anim_Deep_hunter_", {
        "Idle": "swim", "Walk": "swim", "Run": "swim_Fast", "Attack": "Attack", "Attack1": "Attack", "Attack2": "Attack", "Attack3": "Attack",
        "Hurt": "swim_Left", "Hit": "swim_Right", "Death": "Death", "Special": "swim_Up", "Roar": "swim_Down"}),
    "Yuki_Onna": ("/Game/ParagonAurora/Characters/Heroes/Aurora/Skins/GlacialEmpress/Meshes/Aurora_GlacialEmpress", "/Game/ParagonAurora/Characters/Heroes/Aurora/Animations/", {   # (24 nov) scelta di Brendon
        "Idle": "Idle", "Walk": "Jog_Fwd", "Run": "Jog_Fwd_Combat", "Attack": "Primary_Attack_A", "Attack1": "Primary_Attack_A", "Attack2": "Primary_Attack_B", "Attack3": "Primary_Attack_C",
        "Hurt": "HitReact_Front", "Hit": "HitReact_Left", "Death": "Death", "Special": "Cast", "Roar": "Emote_Laugh_T1"}),
    "Strzyga": ("/Game/Vampyr/Base_Mesh/SK_Vampyr", "/Game/Vampyr/Animations/Anim_Vampyr_", {
        "Idle": "Iddle_1", "Walk": "Walking", "Run": "Run", "Attack": "Attack_1", "Attack1": "Attack_1", "Attack2": "Attack_2", "Attack3": "Attack_3",
        "Hurt": "Gethit_1", "Hit": "Gethit_2", "Death": "Dead_1", "Special": "Attack_4", "Roar": "Iddle_2"}),
}
def copia(src, dst):
    if EAL.does_asset_exist(dst): EAL.delete_asset(dst)
    return EAL.duplicate_asset(src, dst)
for nome, (sk, pref, clips) in LAVORI.items():
    dest = f"/Game/LaGola/Nemici/{nome}"; pacchetto = sk.split("/")[2]
    if EAL.does_asset_exist(f"{dest}/SK_{nome}") and EAL.does_asset_exist(f"{dest}/A_{nome}_Idle"):
        s = EAL.load_asset(f"{dest}/SK_{nome}").get_editor_property("skeleton")
        if s and s.get_path_name().split("/")[2] == pacchetto: log(f"{nome}: gia fatto"); continue
    if EAL.does_directory_exist(dest) and not EAL.does_directory_exist(f"/Game/LaGola/Nemici_Vecchi/{nome}"):
        EAL.rename_directory(dest, f"/Game/LaGola/Nemici_Vecchi/{nome}")
    elif EAL.does_directory_exist(dest):   # (cancellare la cartella intera e poi ricopiare fallisce: gli asset restano in memoria)
        for p in EAL.list_assets(dest, recursive=True): EAL.delete_asset(p.split(".")[0])
    if not copia(sk, f"{dest}/SK_{nome}") and not EAL.load_asset(f"{dest}/SK_{nome}"): log(f"{nome}: copia del modello fallita ({sk})"); continue
    n = 0
    for clip, src in clips.items():
        if copia(pref + src, f"{dest}/A_{nome}_{clip}"): n += 1
        else: log(f"  {clip}: manca {pref + src}")
    EAL.save_directory(dest, only_if_is_dirty=False); log(f"{nome}: modello e {n} animazioni")
log("FINE")
# (24 nov) PARTI separate (criniera, coda...): il gioco le attacca al corpo come SK_<Nome>_Parte1..4 (GolaFoe::Build, leader pose)
PARTI = {"Barghest": ["/Game/QuadrapedCreatures/Barghest/Meshes/SK_BARGHEST_MANE", "/Game/QuadrapedCreatures/Barghest/Meshes/SK_BARGHEST_TAIL"],
         "Lupo_Basalto": ["/Game/QuadrapedCreatures/Barghest/Meshes/SK_BARGHEST_MANE", "/Game/QuadrapedCreatures/Barghest/Meshes/SK_BARGHEST_TAIL"]}
for nome, parti in PARTI.items():
    for i, src in enumerate(parti):
        dst = f"/Game/LaGola/Nemici/{nome}/SK_{nome}_Parte{i + 1}"
        if EAL.does_asset_exist(dst): continue
        log(f"{nome}: parte {i + 1} {'ok' if copia(src, dst) else 'FALLITA'}")
    EAL.save_directory(f"/Game/LaGola/Nemici/{nome}", only_if_is_dirty=False)
log("FINE PARTI")
