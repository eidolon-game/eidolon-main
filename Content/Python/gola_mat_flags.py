"""La Gola — abilita i materiali base ai modelli animati (skeletal mesh): senza il flag, in gioco i vestiti e la pelle
colorati dal codice apparivano a scacchi (materiale di riserva)."""
import unreal
EAL = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
solo_master = globals().get("SOLO_MASTER_UNIONE", False)
if not solo_master:
    for p in ("/Game/LaGola/M_Gola", "/Game/LaGola/Materials/M_GolaTriplanar", "/Game/LaGola/Materials/M_GolaSkin4", "/Game/LaGola/Materials/M_GolaTriplanar2", "/Game/LaGola/Tex/M_Gola_Tex"):
        m = unreal.load_asset(p)
        if not m: unreal.log_warning(" ".join(str(x) for x in ("MATFLAG manca", p,))); continue
        for prop in ("used_with_skeletal_mesh", "used_with_morph_targets", "used_with_instanced_static_meshes"):   # istanziate: il pavimento del Velluto è un HISM
            try: m.set_editor_property(prop, True)
            except Exception as e: unreal.log_warning(" ".join(str(x) for x in ("MATFLAG", p, prop, e,)))
        mel.recompile_material(m); EAL.save_asset(p); unreal.log_warning(" ".join(str(x) for x in ("MATFLAG ok", p,)))

# ------------------------------------------------------------ M_GolaTriplanar2: la texture Normal di default era una texture "colore"
# e con DirectX 11 M_GolaTriplanar non compilava (muri e pavimenti col materiale di riserva). Si crea un master nuovo con una vera
# normal map di default e le istanze di Materials/Triplanar vengono riagganciate a lui. Nessun asset viene cancellato.
import sys
sys.path.insert(0, unreal.SystemLibrary.get_project_directory() + "Content/Python")
AT = unreal.AssetToolsHelpers.get_asset_tools(); ROOT = "/Game/LaGola"
P2 = ROOT + "/Materials/M_GolaTriplanar2"
def tri2():
    if EAL.does_asset_exist(P2): unreal.log_warning(" ".join(str(x) for x in ("MATFLAG tri2 esiste",))); return unreal.load_asset(P2)
    mat = AT.create_asset("M_GolaTriplanar2", ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    fn = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture")
    fnn = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedNormal")
    tiling = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -1400, 0); tiling.set_editor_property("parameter_name", "Tiling"); tiling.set_editor_property("default_value", 1.0)
    size = mel.create_material_expression(mat, unreal.MaterialExpressionDivide, -1200, 0)
    hundred = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -1400, 120); hundred.set_editor_property("r", 100.0)
    mel.connect_material_expressions(hundred, "", size, "A"); mel.connect_material_expressions(tiling, "", size, "B")
    tint = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, -350); tint.set_editor_property("parameter_name", "Tint"); tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    defs = {"Albedo": "/Engine/EngineResources/DefaultTexture", "Normal": "/Engine/EngineMaterials/DefaultNormal", "Rough": "/Engine/EngineResources/WhiteSquareTexture"}
    outs = []
    for pn, y, fun, samp in (("Albedo", -200, fn, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR), ("Normal", 150, fnn, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), ("Rough", 500, fn, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)):
        tex = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObjectParameter, -1000, y); tex.set_editor_property("parameter_name", pn)
        d = unreal.load_asset(defs[pn])
        if d: tex.set_editor_property("texture", d)
        tex.set_editor_property("sampler_type", samp)
        call = mel.create_material_expression(mat, unreal.MaterialExpressionMaterialFunctionCall, -700, y); call.set_editor_property("material_function", fun)
        mel.connect_material_expressions(tex, "", call, "TextureObject"); mel.connect_material_expressions(size, "", call, "TextureSize")
        outs.append(call)
    m2 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -350, -250); mel.connect_material_expressions(outs[0], "XYZ Texture", m2, "A"); mel.connect_material_expressions(tint, "", m2, "B")
    mel.connect_material_property(m2, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(outs[1], "XYZ Texture", unreal.MaterialProperty.MP_NORMAL)
    rr = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, -350, 500)
    for k, v in (("r", True), ("g", False), ("b", False), ("a", False)): rr.set_editor_property(k, v)
    mel.connect_material_expressions(outs[2], "XYZ Texture", rr, ""); mel.connect_material_property(rr, "", unreal.MaterialProperty.MP_ROUGHNESS)
    for prop in ("used_with_skeletal_mesh", "used_with_morph_targets", "used_with_instanced_static_meshes"):
        try: mat.set_editor_property(prop, True)
        except Exception as e: unreal.log_warning(" ".join(str(x) for x in ("MATFLAG tri2", prop, e,)))
    mel.recompile_material(mat); EAL.save_asset(P2); unreal.log_warning(" ".join(str(x) for x in ("MATFLAG tri2 creato",))); return mat
if solo_master:
    tri2()
else:
    try:
        t2 = tri2(); n = 0
        for p in EAL.list_assets(ROOT + "/Materials/Triplanar", recursive=True):
            mi = unreal.load_asset(p.split(".")[0])
            if isinstance(mi, unreal.MaterialInstanceConstant) and mi.get_editor_property("parent") != t2:
                mel.set_material_instance_parent(mi, t2); EAL.save_asset(p.split(".")[0]); n += 1
        unreal.log_warning(" ".join(str(x) for x in ("MATFLAG tri2 istanze riagganciate", n,)))
    except Exception as e: unreal.log_warning(" ".join(str(x) for x in ("MATFLAG tri2 errore", e,)))

    # ------------------------------------------------------------ 8 nov: i materiali del kit (case del borgo, alberi, erba, fiori, rocce)
    # sono usati da mesh ISTANZIATE ma il loro materiale padre non aveva il flag: in gioco Unreal li disegnava col materiale di riserva
    # (log: "MI_Kit_... missing usage flag InstancedStaticMeshes! Default Material will be used in game"). Il flag va sul padre.
    try:
        fatti = set()
        for cartella in (ROOT + "/Tex", ROOT + "/Env", ROOT + "/Materials", ROOT + "/Meshes", ROOT + "/Creatures"):
            if not EAL.does_directory_exist(cartella): unreal.log_warning("MATFLAG cartella assente " + cartella); continue
            elenco = EAL.list_assets(cartella, recursive=True); unreal.log_warning("MATFLAG cartella %s: %d asset" % (cartella, len(elenco)))
            for p in elenco:
                pp = p.split(".")[0]
                if "/Creatures/" in pp and "/Creatures/Gola_" not in pp: continue   # dei 125 mostri non serve: solo i corpi del Portatore hanno le morph
                try:
                    cls = str(EAL.find_asset_data(pp).asset_class_path.asset_name)
                    if cls not in ("Material", "MaterialInstanceConstant"): continue   # niente modelli e texture: solo materiali (16 GB di RAM)
                    a = unreal.load_asset(pp)
                except Exception: continue
                base = None
                if isinstance(a, unreal.MaterialInstance): base = a.get_base_material()
                elif isinstance(a, unreal.Material): base = a
                if not base: continue
                bp = base.get_path_name().split(".")[0]
                chiave = bp + ("|corpo" if "/Creatures/" in pp else "")   # lo stesso padre va ricontrollato per i corpi (servono anche skeletal e morph)
                if chiave in fatti or not bp.startswith("/Game/"): continue
                fatti.add(chiave)
                props = ["used_with_instanced_static_meshes"] + (["used_with_skeletal_mesh", "used_with_morph_targets"] if "/Creatures/" in pp else [])   # i corpi riggati (denti del Portatore: "missing usage flag MorphTargets")
                manca = [pr for pr in props if not base.get_editor_property(pr)]
                if not manca: continue
                for pr in manca: base.set_editor_property(pr, True)
                mel.recompile_material(base); EAL.save_asset(bp); unreal.log_warning(" ".join(str(x) for x in ("MATFLAG istanziate ok", bp)))
        unreal.log_warning(" ".join(str(x) for x in ("MATFLAG istanziate controllati", len(fatti))))
    except Exception as e: unreal.log_warning(" ".join(str(x) for x in ("MATFLAG istanziate errore", e,)))
