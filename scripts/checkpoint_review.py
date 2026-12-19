"""Confronto privato tra i due bracieri. Nessuna scrittura nella mappa o negli asset originali."""
from hashlib import sha256
from pathlib import Path
import math
import os

NAME = "SM_Abyss001_CheckpointBrazier"
DEST = "/Game/Eidolon/QA/Braci"
HASHES = {
    "base": {
        "glb": "372059b69f2c516243a5ba00fe9767c3d408346ae792a2150e2eaaa15dd9e0c4",
        "fbx": "e3638caa29ae0c7a81fae80a9f1a1ea28a896c2ca2cacd2af0da6a1d9b5395ee",
    },
    "R12": {
        "glb": "fa6fd8a4e0508c4ce1ec05c008920914531348020b573453049229fc0e226bbe",
        "fbx": "f25e68265d80dafd0cf38a2d36cfa110ad5b729c2ff2907a6994026f21d0e23d",
    },
}


def sources(root):
    paths = {}
    for version, types in HASHES.items():
        paths[version] = {}
        for kind, digest in types.items():
            src = root / version / "models" / (NAME + "." + kind)
            if sha256(src.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Sorgente non riconosciuto {src.name} di {version}")
            paths[version][kind] = src
    return paths


def bring(ue, path, folder):
    task = ue.AssetImportTask()
    task.filename = path.as_posix()
    task.automated = True
    task.replace_existing = False
    task.save = True
    task.destination_path = folder
    pipeline = ue.InterchangeGenericAssetsPipeline()
    mesh = pipeline.mesh_pipeline
    mesh.set_editor_property("build_nanite", False)
    mesh.set_editor_property("collision", path.suffix == ".fbx")
    if path.suffix == ".fbx":
        mesh.set_editor_property("import_collision_according_to_mesh_name", True)
        pipeline.get_editor_property("material_pipeline").set_editor_property("import_materials", False)
    options = ue.InterchangePipelineStackOverride()
    options.add_pipeline(pipeline)
    task.set_editor_property("options", options)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    assets = ue.EditorAssetLibrary
    items = [assets.load_asset(x) for x in assets.list_assets(folder, recursive=True, include_folder=False)]
    meshes = [a for a in items if isinstance(a, ue.StaticMesh)]
    if len(meshes) != 1:
        raise RuntimeError(f"Mesh inattese in {folder}: {len(meshes)}")
    if path.suffix == ".glb":
        textures = [t for t in items if isinstance(t, ue.Texture2D)]
        if len(textures) != 7:
            raise RuntimeError(f"Verificare le sette texture importate in {folder}")
        for tex in textures:
            label = tex.get_name()
            expected = label.endswith(("_E", "_BC"))
            if expected != bool(tex.get_editor_property("srgb")):
                raise RuntimeError("Spazio colore da verificare per " + label)
    return meshes[0]


def check_bounds(box):
    low, high = box.min, box.max
    size = sorted([high.x - low.x, high.y - low.y])
    dims = (*size, high.z - low.z)
    if not (abs(low.z) < 1 and all(abs(x-y) < 1 for x, y in zip(dims, (74.09, 76.96, 108.48)))):
        raise ValueError(f"Controllare il pivot {low.z} e le dimensioni {dims}")
    radius = math.hypot(max(abs(low.x), abs(high.x)), max(abs(low.y), abs(high.y)))
    clearance = math.hypot(20, 135) - 42 - radius
    if not clearance > 0 or 115 - 42 - radius <= 0:
        raise ValueError("Ingombro sul percorso o sul rientro")
    return dims, clearance


def associate(ue, version, files):
    folder = f"{DEST}/{version}"
    visual = bring(ue, files["glb"], folder + "/Materiali")
    body = bring(ue, files["fbx"], folder + "/Scena")
    # The editor subsystem is unavailable in commandlet mode. Read the same
    # convex geometry as GetConvexCollisionCount after synchronous import.
    setup = body.get_editor_property("body_setup")
    if setup is None:
        raise RuntimeError(f"Corpo fisico mancante per {version}")
    hulls = len(setup.get_editor_property("agg_geom").get_editor_property("convex_elems"))
    if hulls != 1:
        raise RuntimeError(f"Verificare UCX di {version}, trovati {hulls} convessi")
    dims, gap = check_bounds(body.get_bounding_box())
    mats = {m.get_editor_property("material_interface").get_name(): m.get_editor_property("material_interface")
            for m in visual.get_editor_property("static_materials")}
    slots = body.get_editor_property("static_materials")
    keys = [str(m.get_editor_property("material_slot_name")) for m in slots]
    if set(mats) != {"M_IronForged","M_Coals"} or set(keys) != set(mats) or len(keys) != 2:
        raise RuntimeError(f"Abbinamento materiali incerto {list(mats)} e {keys}")
    for i, key in enumerate(keys):
        body.set_material(i, mats[key])
    library = ue.EditorAssetLibrary
    package = body.get_path_name().split(".")[0]
    target = folder + "/Scena/" + NAME
    if package != target and not library.rename_asset(package, target):
        raise RuntimeError("Rinomina non riuscita")
    for kind, digest in HASHES[version].items():
        library.set_metadata_tag(body, "EidolonSHA256_" + kind, digest)
    if not library.save_loaded_asset(body, only_if_is_dirty=False):
        raise RuntimeError("Salvataggio non riuscito")
    ue.log(f"[BRACI] {version} dimensioni {dims}, convessi {hulls}, margine prudenziale {gap:.2f} cm")


def main():
    import unreal as ue
    root = Path(os.environ["EIDOLON_BRACI"]).resolve(strict=True)
    inputs = sources(root)
    dest = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_content_dir())) / "Eidolon/QA/Braci"
    if dest.exists() or ue.EditorAssetLibrary.does_directory_exist(DEST):
        raise RuntimeError("Conservare il confronto precedente e usare una copia pulita")
    for version, files in inputs.items():
        associate(ue, version, files)
    ue.log("[BRACI] Import completato per entrambe le versioni")


if __name__ == "__main__":
    main()
