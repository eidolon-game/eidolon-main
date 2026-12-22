"""Rivestimento delle sole lastre B01_04_A. prepare(cartella_Content_Raw)."""
import hashlib
import os
from pathlib import Path

DEST = "/Game/LaGola/Materiali"
NAME = "M_LastreDiSale"
SALT = "/Game/LaGola/Textures/T_Sale_Cripte_D"
TAG = "LaGola.LastreSale"
FILES = {
    "C": "644ee79df7ffbf5f6afc330b64dd3f33794bab8820915fe61ffe0c88ecfd7ece",
    "N": "a498cef4ba6191f6959b6d03fb835263c77271948264a289af24497ab7111dec",
}

# Le fughe seguono la giunzione geometrica delle pietre. Gli impulsi sottili
# sfumano al crescere dell'impronta del pixel per evitare luccichii in movimento.
SURFACE = """
float lato = max(1.0, LatoCm);
float2 cella = PianoCm / lato;
float2 bordo = (0.5 - abs(frac(cella)-0.5)) * lato;
float2 gruppo = floor(cella);
float3 h = frac(gruppo.xyx * float3(.1031, .1030, .0973));
h += dot(h, h.yzx + 33.33);
float tono = frac((h.x + h.y)*h.z);
float2 passo = fwidth(PianoCm);
float impronta = max(.08, max(passo.x, passo.y));
float vicino = 1.0-smoothstep(2.0, 12.0, impronta);
float roccia = dot(Pietra.rgb, float3(.25,.62,.13));
float massa = saturate(dot(Grande.rgb,float3(.31,.58,.11))*3.4);
float fessura = 1.0 - smoothstep(.20,.64, Crosta.r);
float umido = smoothstep(.33,.90, 1.0-massa*.85 + .21*fessura);
float contorno = min(bordo.x,bordo.y);
float usura = (roccia-.18)*4.0 + (massa-.45)*.55;
float d = max(0.0,contorno + usura);
float giunto = (1.0-smoothstep(.22, .88+impronta*.48, d))*vicino;
float bordoSale = (1.0-smoothstep(.85,5.8,d))*vicino;
float alone = smoothstep(.26,.86, .78*fessura + .53*bordoSale + .47*massa - .11);
float deposito = saturate(alone*(.12 + .49*bordoSale + .29*fessura)*(1.0-.54*giunto));
float chiaro = clamp(.066 + .49*roccia + .038*massa, .065, .32);
float varia = 1.0 + (.14*tono - .07)*vicino;
float3 pietra = lerp(float3(1.03,.96,.85),float3(.75,.85,.92),.28+.58*umido);
pietra *= chiaro*varia*(1.0-.24*umido)*(1.0-.57*giunto);
float3 sale = float3(.54,.55,.49) * (.79 + .38*roccia);
float3 base = lerp(pietra,sale,deposito);
float ruvido = clamp(.84 - .32*umido + .16*giunto + .13*deposito + .06*roccia,.48,.96);
return float4(base,ruvido);
"""

NORMAL = """
float3 geo = normalize(Parameters.TangentToWorld[2]);
float superficie = saturate((geo.z-.44)*2.1);
float3 grana = float3(Rilievo.xy,0.0)*(.49*superficie);
return normalize(geo + grana);
"""
LAYOUT = hashlib.sha256((SURFACE + NORMAL + "279 1343 673").encode()).hexdigest()


def sorgenti(root):
    root = Path(root).resolve(strict=True)
    percorsi = {}
    for tipo, atteso in FILES.items():
        p = (root / "Tex" / f"T_Gola_PHrockface03_{tipo}.jpg").resolve(strict=True)
        if not p.is_relative_to(root) or hashlib.sha256(p.read_bytes()).hexdigest() != atteso:
            raise ValueError(f"Sorgente non riconosciuto {p.name}")
        percorsi[tipo] = p
    return percorsi


def importa(ue, tipo, file):
    libreria = ue.EditorAssetLibrary
    nome = f"{DEST}/{file.stem}"
    normale = tipo == "N"
    nuovo = not libreria.does_asset_exist(nome)
    if nuovo:
        azione = ue.AssetImportTask()
        azione.automated = True
        azione.save = False
        azione.replace_existing = False
        azione.destination_path = DEST
        azione.destination_name = file.stem
        azione.filename = str(file)
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([azione])
        risultati = [x for x in azione.get_objects() if isinstance(x, ue.Texture2D)]
        if len(risultati) != 1 or risultati[0].get_path_name() != nome + "." + file.stem:
            raise RuntimeError(f"Importazione ambigua {nome}")
        tex = risultati[0]
        if normale:
            tex.set_editor_property("compression_settings", ue.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("srgb", not normale)
        libreria.set_metadata_tag(tex, TAG, FILES[tipo])
    else:
        tex = libreria.load_asset(nome)
        if not isinstance(tex, ue.Texture2D) or libreria.get_metadata_tag(tex, TAG) != FILES[tipo]:
            raise RuntimeError(f"Conservata risorsa estranea {nome}")
    compresso = tex.get_editor_property("compression_settings") == ue.TextureCompressionSettings.TC_NORMALMAP
    if compresso != normale or tex.get_editor_property("srgb") == normale:
        raise RuntimeError(f"Formato errato {nome}")
    if nuovo and not libreria.save_loaded_asset(tex):
        raise RuntimeError(f"Salvataggio fallito {nome}")
    return tex


def materiale(ue, foto, graniglia, sale):
    libreria = ue.EditorAssetLibrary
    mel, mp = ue.MaterialEditingLibrary, ue.MaterialProperty
    esiti = (mp.MP_BASE_COLOR, mp.MP_ROUGHNESS, mp.MP_SPECULAR, mp.MP_NORMAL)
    nome = f"{DEST}/{NAME}"

    def conferma(m):
        if not (m.get_editor_property("used_with_instanced_static_meshes") and
                not m.get_editor_property("tangent_space_normal") and
                all(mel.get_material_property_input_node(m, uscita) for uscita in esiti)):
            raise RuntimeError("Il rivestimento non ha tutti i collegamenti o i flag richiesti")

    if libreria.does_asset_exist(nome):
        m = libreria.load_asset(nome)
        if not isinstance(m, ue.Material) or libreria.get_metadata_tag(m, TAG) != LAYOUT:
            raise RuntimeError(f"Conservato materiale estraneo {nome}")
        conferma(m)
        return False

    m = ue.AssetToolsHelpers.get_asset_tools().create_asset(NAME, DEST, ue.Material, ue.MaterialFactoryNew())
    if not m:
        raise RuntimeError(f"Creazione fallita {nome}")
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("tangent_space_normal", False)

    def nodo(tipo, **valori):
        obj = mel.create_material_expression(m, getattr(ue, "MaterialExpression"+tipo), 0, 0)
        if not obj:
            raise RuntimeError(f"Nodo mancante {tipo}")
        for chiave, valore in valori.items():
            obj.set_editor_property(chiave, valore)
        return obj

    def collega(origine, arrivo, porta="", uscita=""):
        if not mel.connect_material_expressions(origine, uscita, arrivo, porta):
            raise RuntimeError(f"Collegamento incompleto {arrivo.get_name()}.{porta}")

    def canali(origine, canale):
        obj = nodo("ComponentMask", **{c: c in canale for c in "rgba"})
        collega(origine, obj)
        return obj

    piano = canali(nodo("WorldPosition"), "rg")
    passo = nodo("ScalarParameter", parameter_name="LatoLastraCm", default_value=65.0)

    def scala(cm):
        uv = nodo("Multiply")
        collega(piano, uv, "A")
        collega(nodo("Constant", r=1.0/cm), uv, "B")
        return uv

    def campione(tex, uv, normale=False):
        modi = ue.MaterialSamplerType
        modo = modi.SAMPLERTYPE_NORMAL if normale else modi.SAMPLERTYPE_COLOR
        espr = nodo("TextureSample", texture=tex, sampler_type=modo)
        collega(uv, espr, "Coordinates")
        return espr

    def personalizzato(codice, tipo, voci):
        ingressi = []
        for etichetta, _, _ in voci:
            item = ue.CustomInput()
            item.set_editor_property("input_name", etichetta)
            ingressi.append(item)
        risultato = nodo("Custom", code=codice, output_type=tipo, inputs=ingressi)
        for etichetta, x, uscita in voci:
            collega(x, risultato, etichetta, uscita)
        return risultato

    tipi = ue.CustomMaterialOutputType
    uv = scala(279.0)
    colore = personalizzato(SURFACE, tipi.CMOT_FLOAT4, (
        ("PianoCm", piano, ""), ("LatoCm", passo, ""),
        ("Pietra", campione(foto, uv), "RGB"), ("Grande", campione(foto, scala(1343.0)), "RGB"),
        ("Crosta", campione(sale, scala(673.0)), "RGB")))
    rilievo = personalizzato(NORMAL, tipi.CMOT_FLOAT3, (("Rilievo", campione(graniglia, uv, True), "RGB"),))
    valori = (canali(colore, "rgb"), canali(colore, "a"), nodo("Constant", r=.27), rilievo)
    for espressione, uscita in zip(valori, esiti):
        if not mel.connect_material_property(espressione, "", uscita):
            raise RuntimeError(f"Uscita non collegata {uscita}")
    mel.layout_material_expressions(m)
    mel.recompile_material(m)
    conferma(m)
    libreria.set_metadata_tag(m, TAG, LAYOUT)
    if not libreria.save_loaded_asset(m, only_if_is_dirty=False):
        raise RuntimeError(f"Salvataggio fallito {nome}")
    return True


def prepare(root):
    import unreal as ue
    file = sorgenti(root)
    sale = ue.EditorAssetLibrary.load_asset(SALT)
    if not isinstance(sale, ue.Texture2D) or not sale.get_editor_property("srgb"):
        raise RuntimeError("Manca la mappa di colore delle Cripte di Sale")
    foto = importa(ue, "C", file["C"])
    graniglia = importa(ue, "N", file["N"])
    creata = materiale(ue, foto, graniglia, sale)
    ue.log_warning(f"[LASTRE] PASS due sorgenti, sale e materiale verificati creato={int(creata)}")


if __name__ == "__main__":
    prepare(os.environ["GOLA_ORIGINALI"])
