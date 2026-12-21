"""Materiale della Fiamma Vigile. Chiamare prepare() nel lotto Unreal degli arredi."""
DST = "/Game/LaGola/Materiali"
NAME = "M_GolaFiammella"

# La prima coordinata UV misura la distanza relativa dallo stoppino.
# La seconda distingue il vento sentito da ciascuna fiammella.
MOVIMENTO = r"""
float v = saturate(Dati.x);
float p = Dati.y * 6.28318530718;
float vento = sin(Tempo * 5.2 + p) * 0.53 + sin(Tempo * 11.6 + p * 3.0) * 0.28;
float piega = cos(Tempo * 4.7 + p * 2.0) * 0.31 + sin(Tempo * 13.1 + p) * 0.15;
float fiato = 0.46 * sin(Tempo * 8.3 + p) + 0.25 * sin(Tempo * 12.9 - p);
return float3(vento, piega, fiato) * (v * v);
"""

LUCE = r"""
float v = saturate(Dati.x);
float p = Dati.y * 6.28318530718;
float fiato = 0.46 * sin(Tempo * 8.3 + p) + 0.25 * sin(Tempo * 12.9 - p);
float3 radice = float3(1.46, 0.28, 0.055);
float3 cuore = float3(4.20, 2.11, 0.51);
float3 punta = float3(2.58, 0.49, 0.057);
float3 ambra = lerp(radice, cuore, smoothstep(0.0, 0.36, v));
ambra = lerp(ambra, punta, smoothstep(0.40, 1.0, v));
return ambra * (1.0 + fiato * 0.14);
"""

# I piccoli arredi di Prop vengono rimossi a sessanta metri.
# A quella distanza non deve restare un punto luminoso senza candela.
VISIBILE = "return 1.0 - smoothstep(4900.0, 5500.0, Distanza);"


def prepare():
    return costruisci(NAME, "CERI", LUCE, MOVIMENTO, VISIBILE)


def costruisci(nome, etichetta, luce, movimento, maschera, maschera_mobile=False, ingressi_luce=None):
    import unreal as ue
    lib = ue.EditorAssetLibrary
    mel = ue.MaterialEditingLibrary
    source = DST+"/"+nome
    outputs = ue.MaterialProperty
    pins = (outputs.MP_EMISSIVE_COLOR, outputs.MP_WORLD_POSITION_OFFSET, outputs.MP_OPACITY_MASK)
    if lib.does_asset_exist(source):
        existing = lib.load_asset(source)
        if not isinstance(existing, ue.Material) or not all(
                mel.get_material_property_input_node(existing, pin) for pin in pins):
            raise RuntimeError(f"Materiale incompleto, conservato {source}")
        ue.log_warning(f"[{etichetta}] PASS materiale esistente")
        return existing

    m = ue.AssetToolsHelpers.get_asset_tools().create_asset(nome, DST, ue.Material, ue.MaterialFactoryNew())
    if not m:
        raise RuntimeError("Creazione della fiammella fallita")
    m.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    uv = mel.create_material_expression(m, ue.MaterialExpressionTextureCoordinate, -970, -310)
    clock = mel.create_material_expression(m, ue.MaterialExpressionTime, -970, -130)
    position = mel.create_material_expression(m, ue.MaterialExpressionWorldPosition, -1310, 145)
    eye = mel.create_material_expression(m, ue.MaterialExpressionCameraPositionWS, -1310, 330)
    distance = mel.create_material_expression(m, ue.MaterialExpressionDistance, -880, 235)
    if not (mel.connect_material_expressions(position, "", distance, "A") and
            mel.connect_material_expressions(eye, "", distance, "B")):
        raise RuntimeError("Misura della distanza scollegata")

    def wire(code, pin, y, inputs, kind):
        node = mel.create_material_expression(m, ue.MaterialExpressionCustom, -440, y)
        node.set_editor_property("code", code)
        node.set_editor_property("output_type", kind)
        items = []
        for key, _ in inputs:
            entry = ue.CustomInput()
            entry.set_editor_property("input_name", key)
            items.append(entry)
        node.set_editor_property("inputs", items)
        for key, value in inputs:
            if not mel.connect_material_expressions(value, "", node, key):
                raise RuntimeError(f"Ingresso scollegato {key}")
        if not mel.connect_material_property(node, "", pin):
            raise RuntimeError("Uscita omessa "+str(pin))

    moving = (("Dati", uv), ("Tempo", clock))
    extra = ingressi_luce(ue, mel, m) if ingressi_luce else ()
    wire(luce, pins[0], -380, moving+extra, ue.CustomMaterialOutputType.CMOT_FLOAT3)
    wire(movimento, pins[1], -110, moving, ue.CustomMaterialOutputType.CMOT_FLOAT3)
    visibility = (("Distanza", distance),) + (moving if maschera_mobile else ())
    wire(maschera, pins[2], 200, visibility, ue.CustomMaterialOutputType.CMOT_FLOAT1)
    if not all(mel.get_material_property_input_node(m, pin) for pin in pins):
        raise RuntimeError("Materiale delle candele incompleto")
    mel.recompile_material(m)
    if not lib.save_loaded_asset(m, only_if_is_dirty=False):
        raise RuntimeError("Errore di salvataggio della fiammella")
    ue.log_warning(f"[{etichetta}] PASS materiale creato")
    return m


if __name__ == "__main__":
    prepare()
