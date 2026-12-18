"""La Gola - materiali PBR veri (colore + normale + ARM) dalle texture Poly Haven (CC0) e import dei modelli glTF.
1) importa D:/Fab_Download/PolyHaven/textures/<id>/ come /Game/LaGola/Tex/PH2/T_PH2_<id>_C, _N, _ARM
2) crea M_Gola_PBR: proiezione nel mondo (cubi e cilindri del codice), parametri Tex, Nor, Arm, Scala, Color
3) importa i modelli D:/Fab_Download/PolyHaven/models/<id>/*.gltf in /Game/LaGola/PH/<id>
Lancio: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script="D:/LaGola/Content/Python/gola_pbr.py" -unattended -nosplash -nopause
Log con prefisso [PBR]."""
import unreal, os, glob
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
PH = "D:/Fab_Download/PolyHaven"; DT = "/Game/LaGola/Tex/PH2"; DM = "/Game/LaGola/PH"
def log(s): unreal.log_warning("[PBR] " + str(s))

def importa(f, dest, nome):
    if EAL.does_asset_exist(dest + "/" + nome): return False
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.destination_name = nome
    t.replace_existing = True; t.automated = True; t.save = True; AT.import_asset_tasks([t]); return True

def texture():
    n = 0
    for d in sorted(glob.glob(PH + "/textures/*")):
        i = os.path.basename(d); key = i.replace("-", "_")
        for f in glob.glob(d + "/*"):
            b = os.path.basename(f).lower()
            suf = "_C" if "diff" in b else "_N" if "nor_gl" in b else "_ARM" if "_arm" in b else None
            if not suf: continue
            nome = "T_PH2_" + key + suf
            if importa(f, DT, nome): n += 1
            tx = unreal.load_asset(DT + "/" + nome)
            if tx and suf != "_C":
                tx.set_editor_property("srgb", False)
                tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP if suf == "_N" else unreal.TextureCompressionSettings.TC_MASKS)
                EAL.save_loaded_asset(tx)
    log("texture importate: %d" % n)

def oggetto_tex(m, nome, x, y, default, tipo):
    o = MEL.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, x, y)
    o.set_editor_property("parameter_name", nome); o.set_editor_property("sampler_type", tipo)
    if default: o.set_editor_property("texture", default)
    return o

def materiale():
    P = "/Game/LaGola/Tex/M_Gola_PBR"
    if EAL.does_asset_exist(P): return   # gia' fatto: non ricrearlo a ogni giro
    c0 = unreal.load_asset(DT + "/T_PH2_medieval_wall_01_C"); n0 = unreal.load_asset(DT + "/T_PH2_medieval_wall_01_N"); a0 = unreal.load_asset(DT + "/T_PH2_medieval_wall_01_ARM")
    if not (c0 and n0 and a0): log("mancano le texture di base: niente materiale"); return
    m = AT.create_asset("M_Gola_PBR", "/Game/LaGola/Tex", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("tangent_space_normal", False)   # la normale proiettata nel mondo esce gia' in coordinate mondo
    for flag in ("used_with_instanced_static_meshes", "used_with_skeletal_mesh"):
        try: m.set_editor_property(flag, True)
        except Exception: pass
    tc = oggetto_tex(m, "Tex", -1100, -300, c0, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    tn = oggetto_tex(m, "Nor", -1100, 0, n0, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    ta = oggetto_tex(m, "Arm", -1100, 300, a0, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    sc = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1100, 550); sc.set_editor_property("parameter_name", "Scala"); sc.set_editor_property("default_value", 300.0)
    v3 = MEL.create_material_expression(m, unreal.MaterialExpressionAppendVector, -900, 550)
    sc2 = MEL.create_material_expression(m, unreal.MaterialExpressionAppendVector, -800, 550)
    MEL.connect_material_expressions(sc, "", v3, "A"); MEL.connect_material_expressions(sc, "", v3, "B")
    MEL.connect_material_expressions(v3, "", sc2, "A"); MEL.connect_material_expressions(sc, "", sc2, "B")
    WAT = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture")
    WAN = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedNormal")
    def proietta(fn, obj, y):
        f = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -600, y); f.set_editor_property("material_function", fn)
        MEL.connect_material_expressions(obj, "", f, "TextureObject"); MEL.connect_material_expressions(sc2, "", f, "TextureSize"); return f
    fc = proietta(WAT, tc, -300); fn = proietta(WAN, tn, 0); fa = proietta(WAT, ta, 300)
    col = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, -550); col.set_editor_property("parameter_name", "Color"); col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -600, -650); k.set_editor_property("r", 2.0)
    m1 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, -600); MEL.connect_material_expressions(col, "", m1, "A"); MEL.connect_material_expressions(k, "", m1, "B")
    m2 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, -350); MEL.connect_material_expressions(fc, "XYZ Texture", m2, "A"); MEL.connect_material_expressions(m1, "", m2, "B")
    MEL.connect_material_property(m2, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(fn, "XYZ Texture", unreal.MaterialProperty.MP_NORMAL)
    mk = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -300, 300)
    mk.set_editor_property("r", True); mk.set_editor_property("g", False); mk.set_editor_property("b", False)
    MEL.connect_material_expressions(fa, "XYZ Texture", mk, "")
    mg = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -300, 420)
    mg.set_editor_property("r", False); mg.set_editor_property("g", True); mg.set_editor_property("b", False)
    MEL.connect_material_expressions(fa, "XYZ Texture", mg, "")
    MEL.connect_material_property(mk, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(mg, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_asset(P); log("creato M_Gola_PBR")

def modelli():
    n = 0
    for d in sorted(glob.glob(PH + "/models/*")):
        i = os.path.basename(d); g = glob.glob(d + "/*.gltf")
        if not g: continue
        mb = sum(os.path.getsize(f) for f in glob.glob(d + "/**/*", recursive=True) if os.path.isfile(f)) / 1e6
        if mb > 60: log("salto %s (%.0f MB: troppo pesante per la 1660 Ti, e da solo chiede GB di RAM per compilarsi)" % (i, mb)); continue
        dest = DM + "/" + i
        if EAL.does_directory_exist(dest) and EAL.list_assets(dest): continue
        t = unreal.AssetImportTask(); t.filename = g[0]; t.destination_path = dest; t.replace_existing = True; t.automated = True; t.save = True
        AT.import_asset_tasks([t]); n += 1
    log("modelli importati: %d" % n)
    # elenco delle mesh statiche importate (per il codice)
    out = []
    for a in EAL.list_assets(DM, recursive=True, include_folder=False):
        d = unreal.EditorAssetLibrary.find_asset_data(a)
        if d.asset_class_path.asset_name == "StaticMesh": out.append(str(d.package_name))
    open("D:/LaGola/Content_Raw/Dati/ph_modelli.txt", "w").write("\n".join(sorted(out)))
    log("mesh statiche Poly Haven: %d" % len(out))

texture(); materiale(); modelli()
log("FINE")
