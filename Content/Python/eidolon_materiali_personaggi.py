"""Abilita i materiali di Kael sullo scheletro. Agisce solo sul lotto di prova R03Fit."""
import os
import unreal

KAEL = "/Game/Eidolon/Characters/Kael/R03Fit"
LIB = unreal.EditorAssetLibrary


def ensure_materials(write=False):
    materials = {}
    for path in LIB.list_assets(KAEL, recursive=True, include_folder=False):
        if str(LIB.find_asset_data(path).asset_class_path.asset_name) != "Material":
            continue
        mat = LIB.load_asset(path)
        if not isinstance(mat, unreal.Material) or not mat.get_path_name().startswith(KAEL + "/"):
            raise ValueError(f"Materiale non locale {path}")
        materials[mat.get_path_name()] = mat
    if len(materials) != 17:
        raise ValueError(f"Materiali riconosciuti {len(materials)}, attesi 17")
    saved = 0
    for path, mat in sorted(materials.items()):
        if not mat.get_editor_property("used_with_skeletal_mesh"):
            if not write:
                raise RuntimeError(f"Abilitare il materiale per il corpo animato {path}")
            mat.set_editor_property("used_with_skeletal_mesh", True)
        if write:
            if not LIB.save_loaded_asset(mat, only_if_is_dirty=False):
                raise RuntimeError("Salvataggio fallito " + path)
            saved += 1
    model = LIB.load_asset(KAEL + "/SK_Kael")
    if not isinstance(model, unreal.SkeletalMesh):
        raise ValueError("Skeletal mesh di Kael mancante")
    slots = [slot.get_editor_property("material_interface") for slot in model.get_editor_property("materials")]
    if len(slots) != 17 or {slot.get_path_name() for slot in slots if slot} != set(materials):
        raise ValueError("Le 17 sezioni devono usare i materiali del lotto")
    unreal.log_warning(f"[MATERIALI] PASS Kael, 17 sezioni, salvati {saved}")


if __name__ == "__main__":
    ensure_materials(os.environ.get("EIDOLON_ABILITA_MATERIALI") == "1")
