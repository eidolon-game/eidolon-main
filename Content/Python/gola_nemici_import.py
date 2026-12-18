"""La Gola - importa i NEMICI PROVVISORI (modelli CC0 Quaternius riggati e animati, preparati da Tools/Blender/nemici_provvisori.py).
  Content_Raw/Nemici/<Nome>/SK_<Nome>.fbx -> /Game/LaGola/Nemici/<Nome>/  (SK_<Nome>, SK_<Nome>_Skeleton, A_<Nome>_<Clip>)
Clip: Idle, Walk, Run, Attack1, Attack2, Hit, Death (+ Attack3, Special, Roar se ci sono).
Con ALIAS_CODICE=True crea anche le copie coi nomi che il codice usa oggi (AGolaFoe::UpdateAnim): Attack1 -> Attack, Hit -> Hurt;
cosi' basta far puntare CreatureFor/LoadSK a /Game/LaGola/Nemici invece che a /Game/LaGola/Creatures.
Le forme evolute dei padroni (EVOLUTE) ricevono una copia dello stesso modello nella loro cartella.
NON tocca /Game/LaGola/Creatures. Log con prefisso [NEMICI].
Lancio (commandlet, editor chiuso):
  "D:/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "D:/LaGola/LaGola.uproject" -run=pythonscript
     -script="D:/LaGola/Content/Python/gola_nemici_import.py" -nullrhi -unattended -nosplash -nopause -stdout > D:/LaGola/Saved/nemici_import.log
Per importarne solo alcuni: scrivi i nomi (uno per riga) in Content_Raw/Nemici/_da_importare.txt; il file viene svuotato alla fine."""
import unreal, os, json
PROJ = unreal.SystemLibrary.get_project_directory(); RAW = os.path.join(PROJ, "Content_Raw", "Nemici"); ROOT = "/Game/LaGola/Nemici"
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
ALIAS_CODICE = True
CLIPS = ["Attack1", "Attack2", "Attack3", "Special", "Death", "Idle", "Walk", "Run", "Hit", "Roar"]
ALIAS = {"Attack1": "Attack", "Hit": "Hurt"}
SCALA = {}   # (23 nov) creature Fab: modelli Unreal passati da Blender, cento volte piu piccoli
EVOLUTE = {   # forma evoluta (nome asset del codice) -> FBX di base
    "Annis_dalle_Mille_Dita": "Annis_Faccia_Blu", "Re_delle_Ossa_Cave": "Gashadokuro", "Leshy_dalle_Radici_Nere": "Leshy_Antico",
    "Chimera_dai_Tre_Cuori": "Chimera", "Bukavac_delle_Sei_Corna": "Bukavac_Urlante", "Nuckelavee_Scorticato": "Nuckelavee",
    "Cuore_di_Ghiaccio_Rovente": "Cuore_di_Ghiaccio", "Surtr_dalla_Fiamma_Nera": "Surtr_Capovolto", "Kraken_Cento_Braccia": "Kraken_Giovane",
    "Hafgufa_lArcipelago": "Hafgufa", "Il_Pastore_che_Cammina": "Il_Pastore_Pietrificato", "Madre_dai_Mille_Figli": "Madre_di_Pietra",
    "Camazotz_di_Xibalba": "Camazotz", "Bakunawa_Mangialune": "Bakunawa", "Cronomante_che_Vede": "Cronomante_Cieco",
    "Ouroboros_Spezzato": "Ouroboros_di_Cenere", "La_Lingua_che_Assaggia": "La_Lingua", "Falag_che_Inghiotte": "Falag",
    "La_Prima_Gola_Sazia": "La_Prima_Gola", "Erebo_senza_Notte": "Erebo",
}
def log(s): unreal.log_warning("[NEMICI] " + s)

def clip_of(asset_name):
    """'SK_Goblin_Anim_Armature_Attack1' / 'Armature|Attack1' -> 'Attack1' (il suffisso piu' lungo che combacia)"""
    n = asset_name.split("|")[-1]
    best = None
    for c in CLIPS:
        if n == c or n.endswith("_" + c):
            if not best or len(c) > len(best): best = c
    return best

def import_one(dest_name, fbx):
    dest = f"{ROOT}/{dest_name}"
    t = unreal.AssetImportTask(); t.filename = fbx; t.destination_path = dest; t.replace_existing = True; t.automated = True; t.save = True
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.import_animations = True; o.import_materials = True; o.import_textures = False
    o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    o.set_editor_property("create_physics_asset", True)
    o.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose", False)
    if dest_name in SCALA: o.skeletal_mesh_import_data.set_editor_property("import_uniform_scale", SCALA[dest_name])   # (23 nov) creature Fab passate da Blender: centimetri diventati metri
    o.skeletal_mesh_import_data.set_editor_property("import_morph_targets", False)
    o.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
    o.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    t.options = o
    AT.import_asset_tasks([t])
    # lo skeletal mesh si chiama come l'FBX (SK_<base>): se e' una forma evoluta va rinominato
    base = os.path.splitext(os.path.basename(fbx))[0]
    if base != "SK_" + dest_name:
        for suf in ("", "_Skeleton", "_PhysicsAsset"):
            src = f"{dest}/{base}{suf}"; dst = f"{dest}/SK_{dest_name}{suf}"
            if EAL.does_asset_exist(src):
                if EAL.does_asset_exist(dst): EAL.delete_asset(dst)
                EAL.rename_asset(src, dst)
    got = []
    for p in EAL.list_assets(dest, recursive=False):
        a = EAL.load_asset(p)
        if not isinstance(a, unreal.AnimSequence): continue
        nm = p.split("/")[-1].split(".")[0]; c = clip_of(nm)
        if not c: log("%s: animazione senza nome noto %s" % (dest_name, nm)); continue
        newp = f"{dest}/A_{dest_name}_{c}"
        if p.split(".")[0] != newp:
            if EAL.does_asset_exist(newp): EAL.delete_asset(newp)
            EAL.rename_asset(p, newp)
        got.append(c)
    if ALIAS_CODICE:
        for c, al in ALIAS.items():
            src = f"{dest}/A_{dest_name}_{c}"; dst = f"{dest}/A_{dest_name}_{al}"
            if EAL.does_asset_exist(src):
                if EAL.does_asset_exist(dst): EAL.delete_asset(dst)
                EAL.duplicate_asset(src, dst)
    EAL.save_directory(dest)
    manc = [c for c in ("Idle", "Walk", "Run", "Attack1", "Attack2", "Hit", "Death") if c not in got]
    log("%s: %s%s" % (dest_name, sorted(got), ("  MANCANO " + str(manc)) if manc else ""))
    return dest_name, got

lst = os.path.join(RAW, "_da_importare.txt")
solo = [l.strip() for l in open(lst, encoding="utf-8").read().splitlines() if l.strip()] if os.path.exists(lst) else []
names = sorted(d for d in os.listdir(RAW) if os.path.isfile(os.path.join(RAW, d, "SK_%s.fbx" % d))) if os.path.isdir(RAW) else []
if solo: names = [n for n in names if n in solo] + [n for n in EVOLUTE if n in solo]
log("da importare: %d" % len(names))
ok = 0
for n in names:
    if n in EVOLUTE and not os.path.isfile(os.path.join(RAW, n, "SK_%s.fbx" % n)):
        b = EVOLUTE[n]; fbx = os.path.join(RAW, b, "SK_%s.fbx" % b)
    else: fbx = os.path.join(RAW, n, "SK_%s.fbx" % n)
    try: import_one(n, fbx); ok += 1
    except Exception as e: log("%s: ERRORE %s" % (n, e))
if not solo:
    for ev, b in EVOLUTE.items():
        fbx = os.path.join(RAW, b, "SK_%s.fbx" % b)
        if not os.path.isfile(fbx): continue
        try: import_one(ev, fbx); ok += 1
        except Exception as e: log("%s: ERRORE %s" % (ev, e))
if os.path.exists(lst): open(lst, "w").close()
log("fatto: %d modelli importati in %s" % (ok, ROOT))
