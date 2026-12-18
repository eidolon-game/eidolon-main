"""Ripristina solo input e materiale di base. Non ricrea la mappa."""
import os
import runpy
import unreal

folder = os.path.dirname(__file__)
if not unreal.EditorAssetLibrary.does_asset_exist("/Game/LaGola/Input/IMC_Gola"):
    for script in ("gola_input.py", "gola_input_fix.py", "gola_input_pad.py", "gola_comandi_mgr.py"):
        runpy.run_path(os.path.join(folder, script))

imc = unreal.load_asset("/Game/LaGola/Input/IMC_Gola")
rows = imc.get_editor_property("default_key_mappings").get_editor_property("mappings")
bindings = {}
for row in rows:
    key = str(row.get_editor_property("key").get_editor_property("key_name"))
    action = row.get_editor_property("action").get_name()
    if key in bindings:
        raise RuntimeError("Doppia assegnazione " + key)
    bindings[key] = action, [m.get_class().get_name() for m in row.get_editor_property("modifiers")]
if len(bindings) != 41 or len({a for a, _ in bindings.values()}) != 21:
    raise RuntimeError("Mappature incomplete " + str(bindings))
swz = "InputModifierSwizzleAxis"
neg = "InputModifierNegate"
for key, mods in {"W":[swz], "S":[swz,neg], "A":[neg], "D":[],
                  "Up":[swz], "Down":[swz,neg], "Left":[neg], "Right":[]}.items():
    if bindings[key] != ("IA_Move", mods):
        raise RuntimeError("Direzione errata " + key)
for key, action in {"Mouse2D":"IA_Look", "Gamepad_Left2D":"IA_Move", "Gamepad_Right2D":"IA_Look",
                    "Gamepad_FaceButton_Left":"IA_Attack", "Gamepad_FaceButton_Right":"IA_Interact",
                    "Gamepad_FaceButton_Bottom":"IA_Roll", "Gamepad_FaceButton_Top":"IA_Throw"}.items():
    if bindings[key][0] != action:
        raise RuntimeError("Azione errata " + key)
if not unreal.EditorAssetLibrary.save_loaded_asset(imc, True):
    raise RuntimeError("Salvataggio IMC_Gola fallito")
unreal.log_warning("UNIONE_INPUT_OK 21 azioni, 41 mappature")
path = "/Game/LaGola/M_Gola"
assets = unreal.EditorAssetLibrary
if not assets.does_asset_exist(path):
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_Gola", "/Game/LaGola", unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    mel = unreal.MaterialEditingLibrary
    color = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -400, 0)
    color.set_editor_property("parameter_name", "Color")
    color.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    mel.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 200)
    rough.set_editor_property("r", 0.85)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    # Salva il grafo senza renderer. Unreal compila gli shader al caricamento.
    if not assets.save_asset(path):
        raise RuntimeError("Salvataggio M_Gola fallito")
unreal.log_warning("UNIONE_BASE_OK")
