"""La Gola (23 nov) - creature scaricate da Fab: materiali veri (texture del pacchetto) sugli skeletal mesh importati da gola_nemici_import.py.
Passi: 1) Tools/Blender/fab_creatura.py unisce modello+animazioni in Content_Raw/Nemici/<Nome>/SK_<Nome>.fbx;
       2) gola_nemici_import.py lo importa in /Game/LaGola/Nemici/<Nome>;
       3) questo script crea (se manca) il master /Game/LaGola/Materials/M_Gola_Creatura (BaseColor, Normal, ORM, Emissive, Tint; per skeletal mesh),
          importa le texture del pacchetto in /Game/LaGola/Nemici/<Nome>/Tex e mette un MI_Fab_<Nome>_<n> su ogni slot.
Il codice (TexturizeCreature) NON ridipinge i materiali che si chiamano MI_Fab_*. Log [FAB]."""
import unreal, os, glob
EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MEL = unreal.MaterialEditingLibrary
def log(s): unreal.log_warning("[FAB] " + str(s))
MASTER = "/Game/LaGola/Materials/M_Gola_Creatura"
# nome nel gioco -> cartella delle texture e prefisso dei file (basecolor, normal, orm, emissive)
# (cartella, prefisso, gruppi): con i gruppi ogni slot prende le texture del gruppo che compare nel nome dello slot (Body, Head, Wings...);
# il prefisso puo' contenere {G} al posto del gruppo. Le chiavi dei file si cercano in CHIAVI (basecolor/normal/orm/emissive con i loro sinonimi).
LAVORI = {
    "Pellegrino_Senza_Volto": ("D:/Fab_Download/Fab_FBX/ROG_Creatures_Stickman/rog_stickman_fbx_x/rog_stickman_fbx/textures", "stickman_01_", None),
    "Bakunawa": ("D:/Fab_Download/Fab_FBX/Sakura_Dragon/dragon_sakura_fbx_x/Dragon_Sakura_FBX/Textures/Unreal_Packed_DirectX", "T_Sakura_M_{G}_", ["Body", "Head", "Wings", "Details"]),
    "Goblin": ("D:/Fab_Download/Fab_FBX/Goblin_Dark/x/tex_all", "T_Goblin_{G}_", ["Body", "Gauntlet", "Helmet", "LipRim", "MouthV3", "Neck"]),
    "Hobgoblin": ("D:/Fab_Download/Fab_FBX/Goblin_Dark/x/tex_all", "T_Goblin_{G}_", ["Body", "Gauntlet", "Helmet", "LipRim", "MouthV3", "Neck"]),
    "Capitano_Ossa": ("D:/Fab_Download/Fab_FBX/Knight_Dark/x/tex_all", "T_Knight_{G}_", ["Body", "Gauntlet", "Helmet"]),
    "Soldato_Aurenne": ("D:/Fab_Download/Fab_FBX/Knight_Dark/x/tex_all", "T_Knight_{G}_", ["Body", "Gauntlet", "Helmet"]),
    "Berretto_Rosso": ("D:/Fab_Download/Fab_FBX/Goblin_Dark/x/tex_all", "T_Goblin_{G}_", ["Body", "Gauntlet", "Helmet", "LipRim", "MouthV3", "Neck"]),
    "Re_dei_Goblin": ("D:/Fab_Download/Fab_FBX/Goblin_Dark/x/tex_all", "T_Goblin_{G}_", ["Body", "Gauntlet", "Helmet", "LipRim", "MouthV3", "Neck"]),
    # "Hobgoblin": scartato il 23 nov (Muscle Orc: low poly da cartone)  ("D:/Fab_Download/Fab_FBX/Muscle_Orc/source_x", "T_Orc_", None),
}
CHIAVI = {"BaseColor": ["basecolor", "BaseColor", "albedo", "diffuse", "Main"], "Normal": ["normal", "Normal"], "ORM": ["orm", "OcclusionRoughnessMetallic", "ORM"], "Emissive": ["emissive", "Emissive"]}

def master():
    if EAL.does_asset_exist(MASTER): return EAL.load_asset(MASTER)
    m = AT.create_asset("M_Gola_Creatura", "/Game/LaGola/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("used_with_skeletal_mesh", True)
    def tex(name, x, y, srgb=True, normal=False):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y); e.set_editor_property("parameter_name", name)
        if normal: e.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        elif not srgb: e.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        return e
    bc = tex("BaseColor", -700, -200); nm = tex("Normal", -700, 100, normal=True); orm = tex("ORM", -700, 400, srgb=False); em = tex("Emissive", -700, 700)
    for e, t in ((bc, "/Engine/EngineResources/WhiteSquareTexture"), (nm, "/Engine/EngineMaterials/DefaultNormal"), (orm, "/Engine/EngineResources/WhiteSquareTexture"), (em, "/Engine/EngineResources/Black")):
        tx = unreal.load_asset(t)
        if tx: e.set_editor_property("texture", tx)
    tint = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, -450); tint.set_editor_property("parameter_name", "Tint"); tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, -250)
    MEL.connect_material_expressions(bc, "RGB", mul, "A"); MEL.connect_material_expressions(tint, "RGB", mul, "B")
    MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    MEL.connect_material_property(orm, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(orm, "G", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(orm, "B", unreal.MaterialProperty.MP_METALLIC)
    ef = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 950); ef.set_editor_property("parameter_name", "EmissivoForza"); ef.set_editor_property("default_value", 1.0)
    me = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 750)
    MEL.connect_material_expressions(em, "RGB", me, "A"); MEL.connect_material_expressions(ef, "", me, "B")
    MEL.connect_material_property(me, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m); EAL.save_asset(MASTER); log("master creato"); return m

def importa_tex(f, dest, normal=False, lineare=False):
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.replace_existing = True; t.automated = True; t.save = True
    AT.import_asset_tasks([t]); p = os.path.splitext(os.path.basename(f))[0]; a = EAL.load_asset(f"{dest}/{p}")
    if a:
        if normal: a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("flip_green_channel", False)
        if lineare: a.set_editor_property("srgb", False); a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        a.set_editor_property("max_texture_size", 2048); EAL.save_loaded_asset(a)
    return a

def crea_mi(nome_mi, dest, tex):
    p = f"{dest}/{nome_mi}"
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(nome_mi, dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())   # (se esiste, create_asset restituisce None)
    MEL.set_material_instance_parent(mi, M)
    for ruolo, a in tex.items():
        if a: MEL.set_material_instance_texture_parameter_value(mi, ruolo, a)
    MEL.set_material_instance_scalar_parameter_value(mi, "MetalloForza", 1.0 if "ORM" in tex else 0.0)   # senza ORM la riserva bianca farebbe tutto di metallo
    MEL.set_material_instance_scalar_parameter_value(mi, "EmissivoForza", 1.0 if "Emissive" in tex else 0.0)
    EAL.save_loaded_asset(mi); return mi

def trova_tex(cart, pref, dest):
    tex = {}
    for ruolo, chiavi in CHIAVI.items():
        for ch in chiavi:
            fs = glob.glob(os.path.join(cart, pref + ch + ".*"))
            if fs: tex[ruolo] = importa_tex(fs[0], dest + "/Tex", normal=ruolo == "Normal", lineare=ruolo == "ORM"); break
    return tex

# tinte per gruppo (23 nov sera, Brendon: goblin verde spento, coerente con le Cripte; mai fosforescente)
TINTE = {("Berretto_Rosso", "Body"): (0.24, 0.11, 0.08), ("Berretto_Rosso", "Neck"): (0.24, 0.11, 0.08), ("Berretto_Rosso", "LipRim"): (0.24, 0.11, 0.08), ("Berretto_Rosso", "Helmet"): (0.3, 0.06, 0.04), ("Berretto_Rosso", "Gauntlet"): (0.3, 0.2, 0.16),
         ("Hobgoblin", "Body"): (0.13, 0.15, 0.08), ("Hobgoblin", "Neck"): (0.13, 0.15, 0.08), ("Hobgoblin", "LipRim"): (0.13, 0.15, 0.08), ("Hobgoblin", "Helmet"): (0.13, 0.15, 0.08), ("Hobgoblin", "Gauntlet"): (0.25, 0.25, 0.2),
         ("Re_dei_Goblin", "Body"): (0.24, 0.24, 0.17), ("Re_dei_Goblin", "Neck"): (0.24, 0.24, 0.17), ("Re_dei_Goblin", "LipRim"): (0.24, 0.24, 0.17), ("Re_dei_Goblin", "Helmet"): (0.24, 0.24, 0.17), ("Re_dei_Goblin", "Gauntlet"): (0.35, 0.3, 0.22),
         ("Goblin", "Body"): (0.17, 0.25, 0.11), ("Goblin", "Neck"): (0.17, 0.25, 0.11), ("Goblin", "LipRim"): (0.17, 0.25, 0.11), ("Goblin", "Helmet"): (0.17, 0.25, 0.11), ("Goblin", "Gauntlet"): (0.3, 0.36, 0.24)}
_s = os.path.join(unreal.SystemLibrary.get_project_directory(), "Saved", "fab_solo.txt")
SOLO = [l.strip() for l in open(_s).read().splitlines() if l.strip()] if os.path.exists(_s) else []
M = master()
for nome, (cart, pref, gruppi) in LAVORI.items():
    if SOLO and nome not in SOLO: continue
    dest = f"/Game/LaGola/Nemici/{nome}"; sk = EAL.load_asset(f"{dest}/SK_{nome}")
    if not sk: log(f"{nome}: manca SK_{nome}"); continue
    mis = {}
    if gruppi:
        for g in gruppi: mis[g.lower()] = crea_mi(f"MI_Fab_{nome}_{g}", dest, trova_tex(cart, pref.replace("{G}", g), dest))
        for g in gruppi:
            if (nome, g) in TINTE: t = TINTE[(nome, g)]; MEL.set_material_instance_vector_parameter_value(mis[g.lower()], "Tint", unreal.LinearColor(t[0], t[1], t[2], 1)); MEL.set_material_instance_scalar_parameter_value(mis[g.lower()], "MetalloForza", 0.0); EAL.save_loaded_asset(mis[g.lower()])   # pelle: niente metallo (schiariva tutto)
    mi0 = list(mis.values())[0] if mis else crea_mi(f"MI_Fab_{nome}_0", dest, trova_tex(cart, pref, dest))
    tex = list(CHIAVI)
    # ogni slot: il gruppo che compare nel nome dello slot o del materiale importato, altrimenti il primo
    # (il vecchio importatore FBX crea materiali semplici; riscrivere gli elementi della lista "materials" uno per uno funziona)
    arr = sk.get_editor_property("materials")
    for i in range(len(arr)):
        s = arr[i]; m = s.get_editor_property("material_interface")
        chiave = (str(s.get_editor_property("material_slot_name")) + " " + (m.get_name() if m else "")).lower()
        scelto = next((v for g, v in mis.items() if g in chiave), m if (gruppi and m and "Goblin" in nome) else mi0)   # goblin: denti, lingua e bocca restano i loro (tinte unite, senza texture)
        s.set_editor_property("material_interface", scelto); arr[i] = s
    sk.set_editor_property("materials", arr); sk.modify(); EAL.save_loaded_asset(sk, only_if_is_dirty=False)
    EAL.save_directory(dest, only_if_is_dirty=False)
    sk2 = EAL.load_asset(f"{dest}/SK_{nome}")
    log(f"{nome}: texture {list(tex)}; slot: " + str([(m.get_editor_property('material_interface').get_name() if m.get_editor_property('material_interface') else None) for m in sk2.get_editor_property("materials")]))
log("FINE")
# (24 nov) materiali delle PARTI (armi): SK_<Nome>_ParteN prende le texture del gruppo indicato
PARTI_MAT = {("Capitano_Ossa", 1): ("D:/Fab_Download/Fab_FBX/Knight_Dark/x/tex_all", "T_Knight_Longsword_"), ("Soldato_Aurenne", 1): ("D:/Fab_Download/Fab_FBX/Knight_Dark/x/tex_all", "T_Knight_Longsword_")}
for (nome, n), (cart, pref) in PARTI_MAT.items():
    if SOLO and nome not in SOLO: continue
    dest = f"/Game/LaGola/Nemici/{nome}"; sk = EAL.load_asset(f"{dest}/SK_{nome}_Parte{n}")
    if not sk: log(f"{nome}: manca la parte {n}"); continue
    mi = crea_mi(f"MI_Fab_{nome}_Parte{n}", dest, trova_tex(cart, pref, dest))
    arr = sk.get_editor_property("materials")
    for i in range(len(arr)): s = arr[i]; s.set_editor_property("material_interface", mi); arr[i] = s
    sk.set_editor_property("materials", arr); EAL.save_loaded_asset(sk, only_if_is_dirty=False); log(f"{nome}: materiale della parte {n}")
