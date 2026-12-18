"""La Gola — one-shot editor setup. Run from the UE editor: Tools > Execute Python Script, or via
   UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=Content/Python/gola_setup.py
Creates: /Game/LaGola/M_Gola (Color param material), input actions + mapping context, the Soglia map, project settings."""
import unreal

ROOT = "/Game/LaGola"
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary

def ensure_dir(p):
    if not EAL.does_directory_exist(p): EAL.make_directory(p)

ensure_dir(ROOT); ensure_dir(ROOT + "/Input"); ensure_dir(ROOT + "/Maps")

# ---------- Material with Color parameter (used by all placeholder props) ----------
if not EAL.does_asset_exist(ROOT + "/M_Gola"):
    mat = AT.create_asset("M_Gola", ROOT, unreal.Material, unreal.MaterialFactoryNew())
    mel = unreal.MaterialEditingLibrary
    col = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -400, 0)
    col.set_editor_property("parameter_name", "Color"); col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 200); rough.set_editor_property("r", 0.85)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(mat); EAL.save_asset(ROOT + "/M_Gola")
    unreal.log("M_Gola created")

# ---------- Enhanced Input (best effort: factories may be missing from Python in some engine versions) ----------
try:
    def make_ia(name, vtype):
        path = f"{ROOT}/Input/{name}"
        if EAL.does_asset_exist(path): return unreal.load_asset(path)
        ia = AT.create_asset(name, ROOT + "/Input", unreal.InputAction, unreal.InputActionFactory())
        ia.set_editor_property("value_type", vtype); EAL.save_asset(path); return ia

    IA = {}
    for n, t in [("IA_Move", unreal.InputActionValueType.AXIS2D), ("IA_Look", unreal.InputActionValueType.AXIS2D)]:
        IA[n] = make_ia(n, t)
    for n in ["IA_Attack", "IA_Block", "IA_Roll", "IA_Interact", "IA_View", "IA_Grab", "IA_Throw", "IA_Class1", "IA_Class2", "IA_Class3", "IA_Class4", "IA_Dono1", "IA_Dono2", "IA_Dono3", "IA_Pause", "IA_Potion", "IA_Compass", "IA_Drink", "IA_Skills"]:
        IA[n] = make_ia(n, unreal.InputActionValueType.BOOLEAN)

    imc_path = ROOT + "/Input/IMC_Gola"
    if EAL.does_asset_exist(imc_path): imc = unreal.load_asset(imc_path)
    else: imc = AT.create_asset("IMC_Gola", ROOT + "/Input", unreal.InputMappingContext, unreal.InputMappingContextFactory())

    def key(name): return unreal.Key(key_name=name)
    def map_key(ia, k, mods=None):
        m = imc.map_key(ia, key(k))
        if mods:
            for mod_cls in mods: m.modifiers.append(unreal.new_object(mod_cls, outer=imc))
        return m

    if len(imc.get_editor_property("mappings")) == 0:
        neg = unreal.InputModifierNegate; swz = unreal.InputModifierSwizzleAxis
        map_key(IA["IA_Move"], "W"); map_key(IA["IA_Move"], "S", [neg])
        map_key(IA["IA_Move"], "D", [swz]); map_key(IA["IA_Move"], "A", [swz, neg])
        # swizzle: D/A -> X axis. W/S -> Y (we read Y as forward in C++)
        m = imc.map_key(IA["IA_Look"], key("Mouse2D"))
        for ia, k in [("IA_Attack", "LeftMouseButton"), ("IA_Block", "RightMouseButton"), ("IA_Roll", "SpaceBar"), ("IA_Interact", "E"), ("IA_View", "V"), ("IA_Grab", "Q"), ("IA_Throw", "R"), ("IA_Class1", "One"), ("IA_Class2", "Two"), ("IA_Class3", "Three"), ("IA_Class4", "Four"), ("IA_Dono1", "LeftShift"), ("IA_Dono2", "F"), ("IA_Dono3", "G"), ("IA_Pause", "Escape"), ("IA_Potion", "H"), ("IA_Compass", "B"), ("IA_Drink", "J"), ("IA_Skills", "K")]:
            map_key(IA[ia], k)
        EAL.save_asset(imc_path); unreal.log("IMC_Gola mapped")

except Exception as e:
    unreal.log_warning(f"Input assets skipped ({e}); they will be created in C++ pass later")

# ---------- Map ----------
map_path = ROOT + "/Maps/Soglia"
if not EAL.does_asset_exist(map_path):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.new_level(map_path)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(-35, 30, 0))
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_intensity(2.5)
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_light_color(unreal.LinearColor(0.75, 0.8, 1.0, 1))
    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 800)); sky.get_component_by_class(unreal.SkyLightComponent).set_intensity(0.6)
    eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0)); ppv.set_editor_property("unbound", True)
    pps = ppv.get_editor_property("settings"); pps.set_editor_property("override_color_saturation", True); pps.set_editor_property("color_saturation", unreal.Vector4(0.75, 0.75, 0.8, 1.0)); ppv.set_editor_property("settings", pps)
    eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, -200, 120))
    les.save_current_level()
    unreal.log("Soglia map created")

# ---------- Project settings ----------
unreal.SystemLibrary.execute_console_command(None, "r.DynamicGlobalIlluminationMethod 0")  # Lumen off on weak GPU
gm = unreal.load_class(None, "/Script/LaGola.GolaGameMode")
if gm:
    unreal.EditorLevelLibrary  # noqa
    settings = unreal.get_default_object(unreal.GameMapsSettings)
    settings.set_editor_property("global_default_game_mode", unreal.SoftClassPath("/Script/LaGola.GolaGameMode"))
    settings.set_editor_property("editor_startup_map", unreal.SoftObjectPath(map_path))
    settings.set_editor_property("game_default_map", unreal.SoftObjectPath(map_path))
    unreal.log("GameMode set")
else:
    unreal.log_warning("GolaGameMode class not found (C++ not compiled yet)")

# wire the IMC/IA into the character defaults via config (DefaultGolaInput.ini is read by C++ at BeginPlay in a later pass)
unreal.log("gola_setup done")

# =====================================================================
# PART 2: import textures, make PBR materials, build Soglia + one dungeon floor as level actors
# =====================================================================
import os, random
PROJ = unreal.Paths.project_dir()
RAW = os.path.join(PROJ, "Content_Raw", "Textures")
ensure_dir(ROOT + "/Textures"); ensure_dir(ROOT + "/Materials")

def import_tex(fname):
    dst = ROOT + "/Textures/" + fname[:-4]
    if EAL.does_asset_exist(dst): return unreal.load_asset(dst)
    task = unreal.AssetImportTask(); task.filename = os.path.join(RAW, fname); task.destination_path = ROOT + "/Textures"
    task.replace_existing = True; task.automated = True; task.save = True
    AT.import_asset_tasks([task])
    t = unreal.load_asset(dst)
    if t and fname.endswith("_N.png"): t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property("srgb", False); EAL.save_asset(dst)
    if t and fname.endswith("_R.png"): t.set_editor_property("srgb", False); EAL.save_asset(dst)
    return t

# master PBR material
PBR = ROOT + "/Materials/M_GolaPBR"
if not EAL.does_asset_exist(PBR):
    mat = AT.create_asset("M_GolaPBR", ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew()); mel = unreal.MaterialEditingLibrary
    tc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    tile = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, 150); tile.set_editor_property("parameter_name", "Tiling"); tile.set_editor_property("default_value", 1.0)
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -700, 50); mel.connect_material_expressions(tc, "", mul, "A"); mel.connect_material_expressions(tile, "", mul, "B")
    for i, (pn, prop, srgb) in enumerate([("Albedo", unreal.MaterialProperty.MP_BASE_COLOR, True), ("Normal", unreal.MaterialProperty.MP_NORMAL, False), ("Rough", unreal.MaterialProperty.MP_ROUGHNESS, False)]):
        ts = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -450, i * 250); ts.set_editor_property("parameter_name", pn)
        if pn == "Normal": ts.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        elif pn == "Rough": ts.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        mel.connect_material_expressions(mul, "", ts, "UVs"); mel.connect_material_property(ts, "RGB" if pn != "Rough" else "R", prop)
    tintp = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -450, -250); tintp.set_editor_property("parameter_name", "Tint"); tintp.set_editor_property("default_value", unreal.LinearColor(1,1,1,1))
    mel.recompile_material(mat); EAL.save_asset(PBR)

MI = {}
for name in ["Pietra_Soglia", "Sale_Cripte", "Ossario", "Corteccia_Rovesciata", "Roccia_Bagnata", "Terra_Piazza", "Legno_Case", "Ghiaccio_Caldera", "Carne", "Legno_Marcio", "Cristallo", "Scaglie", "Pelliccia", "Pelle", "Ferro_Battuto"]:
    mip = ROOT + "/Materials/MI_" + name
    if not EAL.does_asset_exist(mip):
        mi = AT.create_asset("MI_" + name, ROOT + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", unreal.load_asset(PBR))
        for suf, pn in [("_D", "Albedo"), ("_N", "Normal"), ("_R", "Rough")]:
            t = import_tex(f"T_{name}{suf}.png")
            if t: unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(mi, pn, t)
        EAL.save_asset(mip)
    MI[name] = unreal.load_asset(mip)
unreal.log("materials ready: " + ", ".join(MI.keys()))

# ---------- level building helpers ----------
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube"); CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder"); SPH = unreal.load_asset("/Engine/BasicShapes/Sphere")
def prop(mesh, loc, scale, mi=None, tiling=None, label="", physics=False, rot=(0,0,0)):
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(*rot))
    a.set_actor_scale3d(unreal.Vector(*scale))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    if mi: c.set_material(0, mi)
    if tiling and mi:
        mid = c.create_dynamic_material_instance(0, mi); mid.set_scalar_parameter_value("Tiling", tiling)
    if physics: c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_simulate_physics(True)
    if label: a.set_actor_label(label)
    return a
def light(loc, intensity, color, radius=1400):
    l = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*loc)); lc = l.get_component_by_class(unreal.PointLightComponent)
    lc.set_intensity(intensity); lc.set_light_color(unreal.LinearColor(*color)); lc.set_editor_property("attenuation_radius", radius); return l

# ---------- Soglia (in the Soglia map) ----------
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level(map_path)
if not [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Soglia_Ground"]:
    prop(CUBE, (0,0,-50), (60,60,1), MI["Terra_Piazza"], 12, "Soglia_Ground")
    prop(CYL, (0,1800,-300), (14,14,5), MI["Roccia_Bagnata"], 4, "Gola_Voragine")
    prop(CYL, (0,1800,-45), (15.5,15.5,0.2), MI["Pietra_Soglia"], 6, "Gola_Anello")
    prop(CUBE, (0,1000,60), (2.2,2.2,2.2), MI["Legno_Case"], 2, "Argano")
    prop(CYL, (0,1000,330), (0.3,0.3,3.5), MI["Legno_Case"], 1, "Argano_Palo")
    def house(p, s, label, wall):
        prop(CUBE, (p[0], p[1], s[2]*50), s, wall, max(1, s[0]/2), label)
        prop(CUBE, (p[0], p[1], s[2]*100+40), (s[0]*1.1, s[1]*1.1, 0.8), MI["Legno_Case"], 3, label + "_Tetto")
        prop(CUBE, (p[0], p[1]-s[1]*50-10, 90), (0.9,0.2,1.8), MI["Legno_Case"], 1, label + "_Porta")
    house((-1200,200,0), (7,5,3.2), "Gilda_dei_Discensori", MI["Pietra_Soglia"])
    house((1200,200,0), (6,5,2.8), "Fucina_Brannoc", MI["Pietra_Soglia"])
    house((-1200,-900,0), (5,4,2.6), "Erborista", MI["Legno_Case"])
    house((1200,-900,0), (5,4,2.6), "Locanda_del_Gradino", MI["Legno_Case"])
    house((0,-1900,0), (8,5,4.0), "Tempio_del_Concilio", MI["Pietra_Soglia"])
    house((-2200,-200,0), (4,4,2.2), "Stalla", MI["Legno_Case"])
    house((2200,-1500,0), (4,3,2.0), "Esuli_Sela", MI["Pietra_Soglia"])
    house((2200,-600,0), (4,3,2.0), "Esuli_Ghorza", MI["Pietra_Soglia"])
    prop(CYL, (0,-400,10), (1.2,1.2,0.25), MI["Ossario"], 1, "Fuoco"); light((0,-400,160), 6000, (1,0.6,0.25,1))
    for i in (-1,1):
        prop(CUBE, (i*2950,0,150), (1,60,3), MI["Pietra_Soglia"], 10, "Mura"); prop(CUBE, (0,i*2950,150), (60,1,3), MI["Pietra_Soglia"], 10, "Mura")
    for x in (-1,1):
        for y in (-1,1): prop(CYL, (x*2950,y*2950,300), (2.4,2.4,6), MI["Pietra_Soglia"], 3, "Torre")
    random.seed(3)
    for i in range(14): prop(CUBE if i%2 else CYL, (random.uniform(-1800,1800), random.uniform(-1700,600), 60), (0.6,0.6,0.6), MI["Legno_Case"], 1, "Cassa_fisica", physics=True)
    import math
    for i in range(8):
        p = (math.cos(i*math.pi/4)*800, -400+math.sin(i*math.pi/4)*800)
        prop(CYL, (p[0],p[1],150), (0.15,0.15,3), MI["Pietra_Soglia"], 1, "Lampione"); light((p[0],p[1],320), 1800, (1,0.75,0.4,1), 900)
    les.save_current_level(); unreal.log("Soglia built")

# ---------- One dungeon floor preview map: Cripte del Sale, piano 3 ----------
dmap = ROOT + "/Maps/Gola_Piano3"
if not EAL.does_asset_exist(dmap):
    les.new_level(dmap)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    random.seed(11); N = 64; T = 260.0; grid = [[0]*N for _ in range(N)]; rooms = []
    for i in range(14):
        w, h = random.randint(5,12), random.randint(5,12); x, y = random.randint(1, N-w-2), random.randint(1, N-h-2)
        rooms.append((x,y,w,h))
        for yy in range(y, y+h):
            for xx in range(x, x+w): grid[yy][xx] = 1
        if i:
            ax, ay = rooms[i-1][0]+rooms[i-1][2]//2, rooms[i-1][1]+rooms[i-1][3]//2; bx, by = x+w//2, y+h//2
            for xx in range(min(ax,bx), max(ax,bx)+1): grid[ay][xx] = 1
            for yy in range(min(ay,by), max(ay,by)+1): grid[yy][bx] = 1
    def W(tx, ty): return (tx-N/2)*T, (ty-N/2)*T
    prop(CUBE, (0,0,-50), (N*T/100, N*T/100, 1), MI["Sale_Cripte"], 16, "Pavimento")
    prop(CUBE, (0,0,420), (N*T/100, N*T/100, 1), MI["Roccia_Bagnata"], 16, "Soffitto")
    def nearwalk(x,y): return any(0<=x+dx<N and 0<=y+dy<N and grid[y+dy][x+dx] for dx in (-1,0,1) for dy in (-1,0,1))
    for y in range(N):
        run = -1
        for x in range(N+1):
            w = x < N and grid[y][x] == 0 and nearwalk(x,y)
            if w and run < 0: run = x
            if not w and run >= 0:
                cx = (run + x - 1) / 2; wx, wy = W(cx, y); prop(CUBE, (wx, wy, 180), ((x-run)*T/100, T/100, 4.6), MI["Sale_Cripte"], max(1,(x-run)/2), "Muro"); run = -1
    sx, sy = rooms[0][0]+rooms[0][2]//2, rooms[0][1]+rooms[0][3]//2; ex, ey = rooms[-1][0]+rooms[-1][2]//2, rooms[-1][1]+rooms[-1][3]//2
    prop(CUBE, (*W(sx,sy), 30), (1.6,1.6,0.6), MI["Pietra_Soglia"], 1, "Scale_Su"); prop(CUBE, (*W(ex,ey), 30), (1.6,1.6,0.6), MI["Ossario"], 1, "Scale_Giu")
    eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(*W(sx,sy), 140))
    walk = [(x,y) for y in range(N) for x in range(N) if grid[y][x]]
    for i in range(12): x,y = random.choice(walk); light((*W(x,y), 260), 2500, (1,0.7,0.4,1))
    for i in range(5): x,y = random.choice(walk); prop(CUBE, (*W(x,y), 30), (0.6,0.42,0.36), MI["Legno_Case"], 1, "Forziere_piccolo")
    for i in range(3): x,y = random.choice(walk); prop(CUBE, (*W(x,y), 40), (1.1,0.77,0.66), MI["Legno_Case"], 1, "Cassa_grande")
    for i in range(12): x,y = random.choice(walk); prop(SPH if i%3 else CUBE, (*W(x,y), 60), (0.5,0.5,0.5), MI["Ossario"], 1, "Detrito", physics=True)
    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0,0,300)); sky.get_component_by_class(unreal.SkyLightComponent).set_intensity(0.08)
    fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0,0,0)); fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent); fc.set_editor_property("fog_density", 0.08); fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.02,0.02,0.03,1))
    les.save_current_level(); unreal.log("Gola_Piano3 built")
les.load_level(map_path)
unreal.log("gola_setup part 2 done")

# =====================================================================
# PART 3: import placeholder FBX meshes from Content_Raw/Meshes into /Game/LaGola/Meshes
# =====================================================================
MESH_RAW = os.path.join(PROJ, "Content_Raw", "Meshes"); ensure_dir(ROOT + "/Meshes")
if os.path.isdir(MESH_RAW):
    tasks = []
    for f in sorted(os.listdir(MESH_RAW)):
        if not f.lower().endswith(".fbx"): continue
        dst = ROOT + "/Meshes/" + f[:-4]
        if EAL.does_asset_exist(dst): continue
        t = unreal.AssetImportTask(); t.filename = os.path.join(MESH_RAW, f); t.destination_path = ROOT + "/Meshes"; t.replace_existing = True; t.automated = True; t.save = True
        opt = unreal.FbxImportUI(); opt.import_mesh = True; opt.import_as_skeletal = False; opt.import_materials = False; opt.import_textures = False
        opt.static_mesh_import_data.set_editor_property("combine_meshes", True); opt.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", False)
        opt.static_mesh_import_data.set_editor_property("auto_generate_collision", True)
        t.options = opt; tasks.append(t)
    if tasks:
        try: AT.import_asset_tasks(tasks); unreal.log(f"imported {len(tasks)} placeholder meshes")
        except Exception as e: unreal.log_warning(f"mesh import failed: {e}")
    # showcase row in Soglia: all creatures lined up behind the temple for the demo video
    les.load_level(map_path)
    if not [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Showcase_Chimera"]:
        names = ["Chimera", "Gashadokuro", "Nuckelavee", "Annis_Faccia_Blu", "Coro_Annegati", "Pellegrino_Senza_Volto", "Barghest", "Kelpie", "Esploratore_Smarrito", "Soldato_Aurenne", "Cavalcatura_Cavallo", "Cavalcatura_Cervo", "Cinghiale_Guerra"]
        for i, n in enumerate(names):
            m = unreal.load_asset(ROOT + "/Meshes/SM_" + n)
            if not m: continue
            a = eas.spawn_actor_from_object(m, unreal.Vector(-2400 + i * 400, 2600, 0), unreal.Rotator(0, -90, 0)); a.set_actor_label("Showcase_" + n)
            a.set_actor_scale3d(unreal.Vector(100, 100, 100))  # Blender metres -> UE cm
            c = a.get_component_by_class(unreal.StaticMeshComponent); c.set_material(0, MI["Ossario"] if "Gashadokuro" in n else MI["Roccia_Bagnata"] if n in ("Kelpie", "Coro_Annegati") else MI["Corteccia_Rovesciata"] if n == "Chimera" else MI["Pietra_Soglia"])
        les.save_current_level(); unreal.log("showcase row placed")
unreal.log("gola_setup part 3 done")
