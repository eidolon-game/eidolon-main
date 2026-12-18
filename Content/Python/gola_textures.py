"""OPZIONALE / SPERIMENTALE — texture PBR sugli ambienti importati da Blender.
I kit di Blender arrivano con colori piatti (e molti senza UV). Questo script:
 1) crea un materiale master TRIPLANARE (M_GolaTriplanar: texture allineata al mondo, non servono UV)
    con parametri Albedo/Normal/Rough, Tint (colore) e Tiling;
 2) per ogni static mesh in /Game/LaGola/Env guarda il NOME di ogni slot materiale (M_Sale_Pietra, M_Soglia_Legno, M_Ventre_Carne...)
    e gli assegna un'istanza con la texture giusta (Content_Raw/Textures), TENENDO il colore originale di Blender come tinta.
Se non ti piace: basta rilanciare gola_import3.py dopo aver cancellato le mesh (o toccato gli FBX) e i materiali tornano piatti.
Esegui dalla console Python dell'editor:  exec(open(r'D:/LaGola/Content/Python/gola_textures.py').read())"""
import unreal
ROOT="/Game/LaGola"; EAL=unreal.EditorAssetLibrary; mel=unreal.MaterialEditingLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools()

# parola nel nome dello slot -> set di texture (T_<nome>_D/_N/_R) e tiling (quante ripetizioni ogni metro circa)
RULES=[("Tegole","Legno_Case",2.0,(0.6,0.3,0.22)),("Legno_Scuro","Legno_Marcio",1.5,(0.3,0.2,0.12)),("Legno","Legno_Case",1.5,(0.55,0.38,0.22)),("Intonaco","Pietra_Soglia",1.0,(0.85,0.82,0.75)),
       ("Ferro","Ferro_Battuto",2.0,(0.5,0.5,0.52)),("Ottone","Ferro_Battuto",2.0,(0.8,0.65,0.3)),("Osso","Ossario",1.5,(0.85,0.8,0.7)),("Orbita","Ossario",1.5,(0.3,0.28,0.25)),
       ("Carne","Carne",1.0,(0.6,0.25,0.25)),("Vene","Carne",2.0,(0.5,0.1,0.15)),("Dente","Ossario",2.0,(0.9,0.88,0.8)),("Cristallo","Cristallo",1.5,(0.7,0.5,0.9)),("Ghiaccio","Ghiaccio_Caldera",1.0,(0.8,0.9,1.0)),
       ("Corallo","Roccia_Bagnata",1.5,(0.9,0.5,0.45)),("Lago","Roccia_Bagnata",1.0,(0.3,0.4,0.45)),("Radici","Corteccia_Rovesciata",1.0,(0.3,0.2,0.12)),("Corteccia","Corteccia_Rovesciata",1.0,(0.35,0.25,0.15)),
       ("Sale","Sale_Cripte",1.0,(0.9,0.88,0.82)),("Basalto","Roccia_Bagnata",1.0,(0.35,0.35,0.33)),("Ossidiana","Roccia_Bagnata",1.5,(0.12,0.1,0.14)),("Cenere","Sale_Cripte",1.0,(0.5,0.47,0.44)),
       ("Lava","Roccia_Bagnata",1.0,(0.2,0.15,0.12)),("Roccia","Roccia_Bagnata",1.0,(0.45,0.45,0.42)),("Pietra","Pietra_Soglia",1.0,(0.6,0.58,0.55)),("Terra","Terra_Piazza",1.0,(0.45,0.35,0.25)),
       ("Scaglie","Scaglie",2.0,(0.5,0.55,0.4)),("Pelliccia","Pelliccia",2.0,(0.4,0.3,0.2)),("Pelle","Pelle",2.0,(0.7,0.55,0.45))]
SKIP=("Fiamma","Acqua","Oro","Luce","Glow","Brace","Emissiv","Vuoto","Lanterna","Vetro")   # restano come sono (emissivi, trasparenti)

def master():
    p=ROOT+"/Materials/M_GolaTriplanar"
    if EAL.does_asset_exist(p): return unreal.load_asset(p)
    mat=AT.create_asset("M_GolaTriplanar",ROOT+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
    fn=unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture")
    fnn=unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedNormal")
    tiling=mel.create_material_expression(mat,unreal.MaterialExpressionScalarParameter,-1400,0); tiling.set_editor_property("parameter_name","Tiling"); tiling.set_editor_property("default_value",1.0)
    size=mel.create_material_expression(mat,unreal.MaterialExpressionDivide,-1200,0)
    hundred=mel.create_material_expression(mat,unreal.MaterialExpressionConstant,-1400,120); hundred.set_editor_property("r",100.0)
    mel.connect_material_expressions(hundred,"",size,"A"); mel.connect_material_expressions(tiling,"",size,"B")   # 100 cm / tiling = dimensione della texture nel mondo
    tint=mel.create_material_expression(mat,unreal.MaterialExpressionVectorParameter,-600,-350); tint.set_editor_property("parameter_name","Tint"); tint.set_editor_property("default_value",unreal.LinearColor(1,1,1,1))
    outs=[]
    for pn,y,fun,samp in (("Albedo",-200,fn,unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),("Normal",150,fnn,unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),("Rough",500,fn,unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)):
        tex=mel.create_material_expression(mat,unreal.MaterialExpressionTextureObjectParameter,-1000,y); tex.set_editor_property("parameter_name",pn); tex.set_editor_property("sampler_type",samp)
        call=mel.create_material_expression(mat,unreal.MaterialExpressionMaterialFunctionCall,-700,y); call.set_editor_property("material_function",fun)
        mel.connect_material_expressions(tex,"",call,"TextureObject"); mel.connect_material_expressions(size,"",call,"TextureSize")
        outs.append(call)
    m2=mel.create_material_expression(mat,unreal.MaterialExpressionMultiply,-350,-250); mel.connect_material_expressions(outs[0],"XYZ Texture",m2,"A"); mel.connect_material_expressions(tint,"",m2,"B")
    mel.connect_material_property(m2,"",unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(outs[1],"XYZ Texture",unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(outs[2],"XYZ Texture",unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(mat); EAL.save_asset(p); unreal.log("M_GolaTriplanar creato"); return mat

def instance(texname,tiling,tint,key):
    """un'istanza per regola — riusata da tutti gli slot con la stessa parola"""
    r,g,b=tint; nm=f"MI_T_{key}"
    p=f"{ROOT}/Materials/Triplanar/{nm}"
    if EAL.does_asset_exist(p): return unreal.load_asset(p)
    mi=AT.create_asset(nm,ROOT+"/Materials/Triplanar",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent",master())
    for suf,pn in (("_D","Albedo"),("_N","Normal"),("_R","Rough")):
        t=unreal.load_asset(f"{ROOT}/Textures/T_{texname}{suf}")
        if t: mel.set_material_instance_texture_parameter_value(mi,pn,t)
    mel.set_material_instance_scalar_parameter_value(mi,"Tiling",tiling)
    # tinta: il colore piatto di Blender, schiarito (la texture porta già il suo buio)
    mel.set_material_instance_vector_parameter_value(mi,"Tint",unreal.LinearColor(min(1.6,r*1.7+0.2),min(1.6,g*1.7+0.2),min(1.6,b*1.7+0.2),1))
    mel.update_material_instance(mi); EAL.save_asset(p); return mi

n=0; skipped=0
for ap in EAL.list_assets(ROOT+"/Env",recursive=False):
    sm=EAL.load_asset(ap)
    if not isinstance(sm,unreal.StaticMesh): continue
    changed=False
    mats=sm.get_editor_property("static_materials")
    for i,slot in enumerate(mats):
        m=slot.get_editor_property("material_interface")
        if not m: continue
        name=m.get_name()
        if any(k in name for k in SKIP) or name.startswith("MI_T_"): continue
        for key,tex,tl,tint in RULES:
            if key in name:
                try:
                    mi=instance(tex,tl,tint,key)
                    slot.set_editor_property("material_interface",mi); mats[i]=slot; changed=True; n+=1
                except Exception as e: unreal.log_warning(f"{ap} slot {i} ({name}): {e}")
                break
        else: skipped+=1
    if changed: sm.set_editor_property("static_materials",mats); EAL.save_loaded_asset(sm)
unreal.log(f"gola_textures: {n} slot con texture triplanare, {skipped} lasciati piatti (nessuna regola)")
