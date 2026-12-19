"""Genera i due materiali di Soglia senza riscrivere gli asset preesistenti."""
import hashlib
import os
from pathlib import Path

DEST = "/Game/LaGola/Strade"
MATERIALS = ("M_SuoloCenere", "M_VieCenere")
TAG = "LaGola.SuoloCenere"
LAYOUT = "terra-prato-pietra-1"
# Solo le impronte del lotto privato. PavingStones070 è condiviso con M_Selciato.
FILES = {
    "PHforestground04_C": "24b8aaf4c8547305d80b0e029ec365219ab1b90748d4ca5651bdc9e75bfde5e6",
    "PHforestground04_N": "b37ac799ed410976541e0011c246fca254e74eaa3f096ae7a7d74178db5a6d9b",
    "PHrockyterrain02_C": "9b042fe0618ffbc3650592456d7d8d265ba9a1cb5ce802f5f1d86b7ee79508a1",
    "PHrockyterrain02_N": "556ed903180a9431b253fc1c334c769dc4615c5c0f4ef1cedf20533ae8409ce8",
    "PavingStones070_C": "4dd55b7eaf648810c88f3c3ea96028bb9c99b3c448b3800416f9f2af1a84a57d",
    "PavingStones070_N": "a81360d79b5854e748a27ee6df24643c3215051b82fd4b67dcf9a7945771bb04",
}


def originals(root):
    root = Path(root).resolve(strict=True)
    paths = {}
    for key, digest in FILES.items():
        path = (root / "Tex" / ("T_Gola_" + key + ".jpg")).resolve(strict=True)
        if not path.is_relative_to(root) or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Sorgente non riconosciuto per {key}")
        paths[key] = path
    return paths


def paving_weight(red, earth, multiply, add, saturate):
    # Le irregolarità delle pietre spostano il bordo. A zero rimane sempre terra.
    relief = multiply(saturate(multiply(earth, 6.0)), 0.78)
    return saturate(add(multiply(red, 2.6), add(relief, -0.78)))


def texture(ue, key, path):
    lib = ue.EditorAssetLibrary
    dest = f"{DEST}/{path.stem}"
    normal = key.endswith("_N")
    new = not lib.does_asset_exist(dest)
    if new:
        task = ue.AssetImportTask()
        task.filename = str(path)
        task.destination_path = DEST
        task.destination_name = path.stem
        task.replace_existing = False
        task.automated = True
        task.save = False
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        textures = [obj for obj in task.get_objects() if isinstance(obj, ue.Texture2D)]
        if len(textures) != 1 or textures[0].get_path_name() != dest + "." + path.stem:
            raise RuntimeError(f"Importazione ambigua {key}")
        tex = textures[0]
        if normal:
            tex.set_editor_property("compression_settings", ue.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("srgb", not normal)
        lib.set_metadata_tag(tex, TAG, FILES[key])
    else:
        tex = lib.load_asset(dest)
        if not isinstance(tex, ue.Texture2D):
            raise RuntimeError(f"Tipo inatteso {dest}")
        if lib.get_metadata_tag(tex, TAG) != FILES[key]:
            # Il lotto storico del selciato non aveva metadati. Non modificarlo.
            if not key.startswith("PavingStones070_"):
                raise RuntimeError(f"Asset estraneo già presente {dest}")
            imported = tex.get_editor_property("asset_import_data")
            if not imported or Path(imported.get_first_filename()).name != path.name:
                raise RuntimeError(f"Origine sconosciuta {dest}")
    is_normal = tex.get_editor_property("compression_settings") == ue.TextureCompressionSettings.TC_NORMALMAP
    if tex.get_editor_property("srgb") == normal or is_normal != normal:
        raise RuntimeError(f"Spazio colore o compressione errati {dest}")
    if new and not lib.save_loaded_asset(tex):
        raise RuntimeError(f"Salvataggio fallito {dest}")
    return tex


def surface(ue, name, textures):
    lib, mel, mp = ue.EditorAssetLibrary, ue.MaterialEditingLibrary, ue.MaterialProperty
    dest = f"{DEST}/{name}"
    outputs = (mp.MP_BASE_COLOR, mp.MP_NORMAL, mp.MP_ROUGHNESS, mp.MP_SPECULAR)
    if lib.does_asset_exist(dest):
        mat = lib.load_asset(dest)
        if not isinstance(mat, ue.Material) or lib.get_metadata_tag(mat, TAG) != LAYOUT:
            raise RuntimeError(f"Conflitto sul materiale {dest}")
        if any(mel.get_material_property_input_node(mat, prop) is None for prop in outputs):
            raise RuntimeError(f"Materiale incompleto {dest}")
        return False

    mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, DEST, ue.Material, ue.MaterialFactoryNew())
    if not mat:
        raise RuntimeError(f"Impossibile creare {dest}")

    def node(kind):
        result = mel.create_material_expression(mat, getattr(ue, "MaterialExpression" + kind), 0, 0)
        if not result:
            raise RuntimeError(f"Nodo non creato {kind}")
        return result

    def scalar(value):
        if isinstance(value, tuple):
            return value
        expression = node("Constant")
        expression.set_editor_property("r", value)
        return expression, ""

    def color(r, g, b):
        expression = node("Constant3Vector")
        expression.set_editor_property("constant", ue.LinearColor(r, g, b, 1.0))
        return expression, ""

    def link(src, target, pin):
        obj, port = scalar(src)
        if not mel.connect_material_expressions(obj, port, target, pin):
            raise RuntimeError(f"Collegamento fallito {obj.get_name()}.{port} -> {target.get_name()}.{pin}")

    def op(kind, *inputs):
        expr = node(kind)
        pins = ("",) if len(inputs) == 1 else ("A", "B", "Alpha")
        for value, pin in zip(inputs, pins):
            link(value, expr, pin)
        return expr, ""

    def mul(a, b):
        return op("Multiply", a, b)

    def mix(a, b, weight):
        return op("LinearInterpolate", a, b, weight)

    def sample(key, coords):
        sampler = ue.MaterialSamplerType
        mode = sampler.SAMPLERTYPE_NORMAL if key.endswith("_N") else sampler.SAMPLERTYPE_COLOR
        expr = node("TextureSample")
        expr.set_editor_property("texture", textures[key])
        expr.set_editor_property("sampler_type", mode)
        link(coords, expr, "Coordinates")
        return expr, "RGB"

    vertex = node("VertexColor")
    uv = node("TextureCoordinate"), ""
    turf_uv = mul(uv, 0.547)
    earth = sample("PHforestground04_C", uv)
    turf = sample("PHrockyterrain02_C", turf_uv)
    diffuse = mix(mul(earth, color(0.94, 0.90, 0.86)), mul(turf, color(0.96, 0.82, 0.76)), (vertex, "G"))
    normal = mix(sample("PHforestground04_N", uv), sample("PHrockyterrain02_N", turf_uv), (vertex, "G"))
    if name == "M_VieCenere":
        stone_uv = mul(uv, 400.0 / 220.0)
        stone = mul(sample("PavingStones070_C", stone_uv), color(0.54, 0.49, 0.45))
        weight = paving_weight((vertex, "R"), (earth[0], "R"), mul,
                               lambda a, b: op("Add", a, b), lambda x: op("Saturate", x))
        diffuse = mix(diffuse, stone, weight)
        normal = mix(normal, sample("PavingStones070_N", stone_uv), weight)
    values = (mul(diffuse, (vertex, "B")), op("Normalize", normal), scalar(0.88), scalar(0.22))
    for (expr, pin), prop in zip(values, outputs):
        if not mel.connect_material_property(expr, pin, prop):
            raise RuntimeError(f"Uscita non collegata {name} {prop}")
    mel.layout_material_expressions(mat)
    mel.recompile_material(mat)
    if any(mel.get_material_property_input_node(mat, prop) is None for prop in outputs):
        raise RuntimeError(f"Materiale incompleto {dest}")
    lib.set_metadata_tag(mat, TAG, LAYOUT)
    if not lib.save_loaded_asset(mat):
        raise RuntimeError(f"Salvataggio fallito {dest}")
    return True


def prepare(root):
    import unreal

    sources = originals(root)
    textures = {key: texture(unreal, key, path) for key, path in sources.items()}
    created = sum(surface(unreal, name, textures) for name in MATERIALS)
    unreal.log_warning(f"[SUOLO_CENERE] PASS 6 texture, 2 materiali, {created} creati")


if __name__ == "__main__":
    prepare(os.environ["GOLA_ORIGINALI"])
