"""Importa il selciato e la terra da Content_Raw della Gola, senza sostituire pacchetti."""
import os
from pathlib import Path
import unreal

RAW = Path(os.environ["GOLA_ORIGINALI"]).resolve(strict=True)
FOLDER = "/Game/LaGola/Strade"
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty


def load_texture(filename, normal):
    source = (RAW / filename).resolve(strict=True)
    if not source.is_relative_to(RAW):
        raise RuntimeError("Percorso esterno alla consegna")
    name = source.stem
    path = FOLDER + "/" + name
    if not EAL.does_asset_exist(path):
        task = unreal.AssetImportTask()
        task.filename = str(source)
        task.destination_path = FOLDER
        task.destination_name = name
        task.replace_existing = False
        task.automated = True
        task.save = False
        TOOLS.import_asset_tasks([task])
        textures = [obj for obj in task.get_objects() if isinstance(obj, unreal.Texture2D)]
        if len(textures) != 1 or textures[0].get_name() != name:
            raise RuntimeError("Controllare l'importazione di " + name)
        texture = textures[0]
        if normal:
            texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            texture.set_editor_property("srgb", False)
        if not EAL.save_loaded_asset(texture):
            raise RuntimeError("Salvataggio fallito per " + name)
    tex = EAL.load_asset(path)
    if not isinstance(tex, unreal.Texture2D):
        raise RuntimeError("Texture non disponibile " + path)
    return tex


def street(name, diffuse, normal):
    path = FOLDER + "/" + name
    if EAL.does_asset_exist(path):
        if not isinstance(EAL.load_asset(path), unreal.Material):
            raise RuntimeError("Conflitto di tipo per " + path)
        unreal.log_warning("[STRADE] conservato " + path)
        return
    color_tex = load_texture(diffuse, False)
    normal_tex = load_texture(normal, True)
    mat = TOOLS.create_asset(name, FOLDER, unreal.Material, unreal.MaterialFactoryNew())
    for y, tex, sampler, output in (
        (-280, color_tex, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, MP.MP_BASE_COLOR),
        (120, normal_tex, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, MP.MP_NORMAL),
    ):
        node = MEL.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -540, y)
        node.set_editor_property("texture", tex)
        node.set_editor_property("sampler_type", sampler)
        if not MEL.connect_material_property(node, "RGB", output):
            raise RuntimeError("Connessione del materiale fallita " + name)
    roughness = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant, -260, 30)
    roughness.set_editor_property("r", 0.84)
    if not MEL.connect_material_property(roughness, "", MP.MP_ROUGHNESS):
        raise RuntimeError("Rugosità non connessa")
    MEL.recompile_material(mat)
    if not EAL.save_loaded_asset(mat):
        raise RuntimeError("Salvataggio materiale fallito " + name)
    unreal.log_warning("[STRADE] creato " + path)


street("M_Selciato", "Tex/T_Gola_PavingStones070_C.jpg", "Tex/T_Gola_PavingStones070_N.jpg")
street("M_Terra", "Textures/T_Terra_Piazza_D.png", "Textures/T_Terra_Piazza_N.png")
unreal.log_warning("[STRADE] materiali pronti")
