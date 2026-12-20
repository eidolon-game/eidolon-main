"""Materiale unico degli infissi di Soglia, attivato dal lotto di importazione."""
DST = "/Game/LaGola/Materiali"
NAME = "M_GolaVetromiele"

# La geometria ha un margine UV di 0,02 per lato. Le fasce non si sovrappongono
# neppure con le coordinate a 16 bit usate dalle mesh statiche del gioco.
PREFIX = r"""
float banda = floor(Dati.x);
float2 q = saturate((float2(frac(Dati.x), Dati.y) - 0.02) / 0.96);
float seme = frac(Scelta * 31.391 + 0.147);
float accesa = smoothstep(0.13,0.27,seme * 0.48 + Sera * 0.31 - 0.277);
float2 v = float2(q.x*2.35, q.y*3.86);
float2 reticolo = float2(v.x+v.y,v.x-v.y);
float2 taglio = abs(frac(reticolo+0.5)-0.5);
float2 pixel = fwidth(reticolo);
float sfuma = 1.0-smoothstep(0.18,0.78,max(pixel.x,pixel.y));
float2 piombo = 1.0-smoothstep(0.012,0.031+pixel*0.49,taglio);
float rete = max(piombo.x,piombo.y) * sfuma;
float2 bordo = min(q,1.0-q);
float cornice = 1.0-smoothstep(0.02,0.054,min(bordo.x,bordo.y));
float taglioCentrale = (1.0-smoothstep(0.012,0.026,abs(q.x-.5))) * sfuma;
float mezzana = (1.0-smoothstep(0.018,0.031,abs(q.y-.51))) * sfuma;
float vetro = 1.0-max(max(rete,cornice),max(taglioCentrale,mezzana));
float2 rombo = floor(reticolo+.5);
float polvere = frac(dot(rombo, float2(.4317,.7817))+seme);
float tessera = lerp(1.,.79+.41*polvere,sfuma);
float luce = vetro * tessera * (0.36+0.64*smoothstep(.03,.46,q.y));
"""

ALBEDO = PREFIX + r"""
if (banda < .5) {
    float riflesso = saturate(.19 + q.y*.91 + Verso.z*.43);
    float3 cielo = lerp(float3(.034,.026,.023),float3(.136,.205,.237),riflesso);
    cielo *= 1.0 - Sera * .66;
    float3 miele = lerp(float3(.132,.043,.012),float3(.242,.097,.022),q.y);
    return lerp(float3(.024,.018,.012),lerp(cielo,miele,accesa)*tessera,vetro);
}
if (banda < 1.5) {
    float venatura = q.x*27. + sin(q.y*4.8+seme*12.+q.x*6.)*.29;
    float fibra = lerp(.75,1.1,smoothstep(.07,.77,frac(venatura)));
    float umido = smoothstep(.02,.23,q.y);
    float3 noce = lerp(float3(.085,.044,.024),float3(.245,.126,.055),seme);
    float3 pino = float3(.064,.102,.079);
    return lerp(noce,pino,smoothstep(.74,.82,seme)) * fibra * (.63+.37*umido);
}
if (banda < 2.5) {
    float graffio = smoothstep(.91,.99,frac(q.x*53.7+seme));
    return float3(.026,.023,.021) + float3(.079,.039,.017)*graffio;
}
if (banda < 3.5) {
    float traccia = sin(27.*q.x+5.*sin(q.y*6.+seme*5.))*.035;
    return float3(.251,.227,.177)+traccia+seme*.061;
}
return float3(.321,.163,.043);
"""

LIGHT = PREFIX + r"""
if (banda >= .5) return float3(0.,0.,0.);
float3 caldo = lerp(float3(.81,.184,.023),float3(1.,.459,.114),seme);
float3 sera = caldo * (1.07 + 1.62 * Sera) * accesa;
float3 mattino = float3(.091,.126,.149) * (1.-Sera) * (.27+.73*q.y);
return (sera + mattino) * luce;
"""


def prepare():
    import unreal as ue
    eal, mel = ue.EditorAssetLibrary, ue.MaterialEditingLibrary
    path = DST+"/"+NAME
    outputs = ue.MaterialProperty
    pins = (outputs.MP_BASE_COLOR, outputs.MP_EMISSIVE_COLOR, outputs.MP_ROUGHNESS)
    if eal.does_asset_exist(path):
        present = eal.load_asset(path)
        if not (isinstance(present, ue.Material) and present.get_editor_property("used_with_instanced_static_meshes")
                and all(mel.get_material_property_input_node(present, prop) for prop in pins)):
            raise RuntimeError("Materiale di Soglia incompleto, conservato")
        ue.log_warning("[INFISSI] PASS materiale esistente")
        return present
    m = ue.AssetToolsHelpers.get_asset_tools().create_asset(NAME, DST, ue.Material, ue.MaterialFactoryNew())
    if not m:
        raise RuntimeError("Creazione materiale di Soglia")
    m.set_editor_property("used_with_instanced_static_meshes", True)

    def expr(kind, x, y):
        return mel.create_material_expression(m, kind, x, y)

    uv = expr(ue.MaterialExpressionTextureCoordinate, -1080, -320)
    rand = expr(ue.MaterialExpressionPerInstanceRandom, -1080, -150)
    dusk = expr(ue.MaterialExpressionScalarParameter, -1080, 40)
    dusk.set_editor_property("parameter_name", "Vespro")
    dusk.set_editor_property("default_value", 0.)
    view = expr(ue.MaterialExpressionCameraVectorWS, -1080, 230)
    rough = expr(ue.MaterialExpressionConstant, -380, 420)
    rough.set_editor_property("r", .62)
    if not mel.connect_material_property(rough, "", pins[2]):
        raise RuntimeError("Rugosità di Soglia")
    values = (("Dati", uv), ("Scelta", rand), ("Sera", dusk))
    for src, inputs, pin, y in ((ALBEDO, values+(("Verso", view),), pins[0], -300),
                                 (LIGHT, values, pins[1], 70)):
        node = expr(ue.MaterialExpressionCustom, -520, y)
        node.set_editor_property("code", src)
        node.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT3)
        data = []
        for key, _ in inputs:
            entry = ue.CustomInput()
            entry.set_editor_property("input_name", key)
            data.append(entry)
        node.set_editor_property("inputs", data)
        for key, provider in inputs:
            if not mel.connect_material_expressions(provider, "", node, key):
                raise RuntimeError(f"Ingresso mancante {key}")
        if not mel.connect_material_property(node, "", pin):
            raise RuntimeError(f"Uscita non valida {pin}")
    mel.recompile_material(m)
    if not eal.save_loaded_asset(m, only_if_is_dirty=False):
        raise RuntimeError("Salvataggio del materiale degli infissi")
    ue.log_warning("[INFISSI] PASS materiale creato")
    return m


if __name__ == "__main__":
    prepare()
