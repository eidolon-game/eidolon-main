"""Ondata 2: importa i nuovi FBX da Content_Raw/Meshes, mette gli NPC davanti alle case di Soglia e una seconda fila
showcase, e in Gola_Piano3 piazza La Bocca, la fonte benedetta, sassi/cristalli fluttuanti e piante rovesciate."""
import unreal, os
PROJ = unreal.SystemLibrary.get_project_directory(); ROOT = "/Game/LaGola"
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MESH_RAW = os.path.join(PROJ, "Content_Raw", "Meshes")
tasks = []
for f in sorted(os.listdir(MESH_RAW)):
    if not f.lower().endswith(".fbx") or EAL.does_asset_exist(ROOT + "/Meshes/" + f[:-4]): continue
    t = unreal.AssetImportTask(); t.filename = os.path.join(MESH_RAW, f); t.destination_path = ROOT + "/Meshes"; t.replace_existing = True; t.automated = True; t.save = True
    opt = unreal.FbxImportUI(); opt.import_mesh = True; opt.import_as_skeletal = False; opt.import_materials = False; opt.import_textures = False
    opt.static_mesh_import_data.set_editor_property("combine_meshes", True); opt.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", False); opt.static_mesh_import_data.set_editor_property("auto_generate_collision", True)
    t.options = opt; tasks.append(t)
if tasks: AT.import_asset_tasks(tasks)
unreal.log("ondata2: importate %d mesh" % len(tasks))

PBR = ROOT + "/Materials/M_GolaPBR"; TEX_RAW = os.path.join(PROJ, "Content_Raw", "Textures")
def import_tex(fn):
    dst = ROOT + "/Textures/" + fn[:-4]
    if EAL.does_asset_exist(dst): return unreal.load_asset(dst)
    p = os.path.join(TEX_RAW, fn)
    if not os.path.exists(p): return None
    t = unreal.AssetImportTask(); t.filename = p; t.destination_path = ROOT + "/Textures"; t.automated = True; t.save = True; t.replace_existing = True
    AT.import_asset_tasks([t]); tex = unreal.load_asset(dst)
    if tex and (fn.endswith("_N.png") or fn.endswith("_R.png")): tex.set_editor_property("srgb", False); tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP if fn.endswith("_N.png") else unreal.TextureCompressionSettings.TC_MASKS); EAL.save_asset(dst)
    return tex
for name in ["Carne", "Legno_Marcio", "Cristallo", "Scaglie", "Pelliccia", "Pelle", "Ferro_Battuto"]:
    mip = ROOT + "/Materials/MI_" + name
    if not EAL.does_asset_exist(mip) and EAL.does_asset_exist(PBR):
        mi = AT.create_asset("MI_" + name, ROOT + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); mi.set_editor_property("parent", unreal.load_asset(PBR))
        for suf, pn in [("_D", "Albedo"), ("_N", "Normal"), ("_R", "Rough")]:
            t = import_tex(f"T_{name}{suf}.png")
            if t: unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(mi, pn, t)
        EAL.save_asset(mip)
MI = {n: unreal.load_asset(ROOT + "/Materials/MI_" + n) for n in ["Pietra_Soglia", "Ossario", "Roccia_Bagnata", "Corteccia_Rovesciata", "Sale_Cripte", "Ghiaccio_Caldera", "Carne", "Legno_Marcio", "Cristallo", "Scaglie", "Pelliccia", "Pelle", "Ferro_Battuto"]}
MI = {k: v for k, v in MI.items() if v}
def place(name, loc, rot=(0, 0, 0), scale=1.0, mat=None, label=None):
    m = unreal.load_asset(ROOT + "/Meshes/SM_" + name)
    if not m: unreal.log_warning("manca SM_" + name); return None
    a = eas.spawn_actor_from_object(m, unreal.Vector(*loc), unreal.Rotator(*rot)); a.set_actor_label(label or ("P2_" + name)); a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    if mat and mat in MI: a.get_component_by_class(unreal.StaticMeshComponent).set_material(0, MI[mat])
    return a

# ---------------- SOGLIA ----------------
les.load_level(ROOT + "/Maps/Soglia")
if not [a for a in eas.get_all_level_actors() if a.get_actor_label() == "P2_NPC_Orwen"]:
    for n, loc, yaw in [("NPC_Orwen", (-1200, 520, 0), 90), ("NPC_Brannoc", (1200, 520, 0), 90), ("NPC_Maud", (-1200, -620, 0), -90), ("NPC_Oste", (1200, -620, 0), -90), ("NPC_Sela", (2200, -1250, 0), 90), ("NPC_Ghorza", (2200, -350, 0), 90)]:
        place(n, loc, (0, yaw, 0), 1.0, "Pietra_Soglia")
    for i, (x, y) in enumerate([(-600, -1300), (900, 100), (-1800, -1500)]): place("Errante_Citta", (x, y, 0), (0, i * 70, 0), 1.0, "Ossario", "P2_Errante_%d" % i)
    row = ["Ratto_Sale", "Berretto_Rosso", "Ghoul", "Scheletro_Sale", "Mimic", "Spiritello_Leshy", "Jorogumo", "Strzyga", "Nue", "Leshy_Antico", "Annegata", "Grootslang_Giovane", "Salamandra_Brina", "Fuoco_Freddo", "Jotun_Caldera", "Yuki_Onna", "Discensore_Gelato", "Cuore_Ghiaccio", "Surtr_Capovolto"]
    for i, n in enumerate(row): place(n, (-3600 + i * 400, 3200, 0), (0, -90, 0), 1.0, "Ghiaccio_Caldera" if n in ("Salamandra_Brina", "Fuoco_Freddo", "Jotun_Caldera", "Yuki_Onna", "Discensore_Gelato", "Cuore_Ghiaccio", "Surtr_Capovolto") else "Corteccia_Rovesciata" if n in ("Spiritello_Leshy", "Leshy_Antico") else "Scaglie" if n in ("Nue", "Grootslang_Giovane", "Salamandra_Brina") else "Pelliccia" if n in ("Barghest", "Lupo") else "Pelle" if n in ("Annegata", "Ghoul", "Berretto_Rosso") else "Ossario", "Showcase2_" + n)
    for i, n in enumerate(["Famiglio_Corvo", "Famiglio_Lucciola", "Famiglio_Salamandra", "Famiglio_Spettro", "Arco", "Pistola", "Fonte_Benedetta"]): place(n, (-1200 + i * 300, 3700, 60 if "Famiglio" in n else 0), (0, -90, 0), 1.0, "Pietra_Soglia", "Showcase2_" + n)
    les.save_current_level(); unreal.log("ondata2: Soglia aggiornata")

# ---------------- GOLA_PIANO3: demo Bocca + gravità rotta + fonte ----------------
les.load_level(ROOT + "/Maps/Gola_Piano3")
if not [a for a in eas.get_all_level_actors() if a.get_actor_label() == "P2_La_Bocca"]:
    ps = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]
    base = ps[0].get_actor_location() if ps else unreal.Vector(0, 0, 0)
    place("La_Bocca", (base.x + 1400, base.y, 0), (0, 0, 0), 1.0, "Carne")
    place("Fonte_Benedetta", (base.x - 600, base.y + 500, 0), (0, 0, 0), 1.0, "Roccia_Bagnata")
    import random; random.seed(3)
    for i in range(10):
        n = random.choice(["Sasso_Fluttuante_1", "Sasso_Fluttuante_2", "Sasso_Fluttuante_3", "Cristallo_1", "Cristallo_2"])
        place(n, (base.x + random.uniform(-900, 900), base.y + random.uniform(-900, 900), random.uniform(150, 360)), (random.uniform(0, 360), random.uniform(0, 360), random.uniform(0, 360)), random.uniform(0.4, 1.0), "Cristallo" if "Cristallo" in n else "Sale_Cripte", "P2_Flutt_%d" % i)
    for i in range(4): place("Pianta_Su", (base.x + random.uniform(-800, 800), base.y + random.uniform(-800, 800), 400), (180, random.uniform(0, 360), 0), 1.0, "Corteccia_Rovesciata", "P2_Pianta_%d" % i)
    les.save_current_level(); unreal.log("ondata2: Gola_Piano3 aggiornato")
unreal.log("gola_import2 done")
