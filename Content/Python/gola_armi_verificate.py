"""Importazione mirata dei soli FBX delle armi in una copia Unreal di verifica.

Richiamare importa(cartella, piano_json) in un commandlet già autorizzato.
Il piano è prodotto da Tools/verifica_fbx_armi.py. Nessun avvio all'import del modulo.
"""
from pathlib import Path
import json
import math
import runpy

DEST = "/Game/LaGola/Weapons"


def controlla_modello(mesh, riga):
    box = mesh.get_bounding_box()
    valori = (box.min.z, box.max.z)
    if not all(math.isfinite(z) and abs(z-atteso) <= 2.0 for z, atteso in zip(valori, riga["z_cm"])):
        raise ValueError(f"{riga['nome']}: Z {valori} cm, previsto {riga['z_cm']} cm")
    if mesh.get_num_triangles(0) < 1:
        raise ValueError(f"{riga['nome']}: nessun triangolo")
    slot = mesh.get_editor_property("static_materials")
    materiali = [s.get_editor_property("material_interface") for s in slot]
    if len(slot) != riga["materiali"] or not all(materiali):
        raise ValueError(f"{riga['nome']}: materiali incompleti o diversi dall'originale")
    return materiali


def verifica_piano(attuale, atteso):
    if not isinstance(atteso, list) or not atteso or len(attuale) != len(atteso):
        raise ValueError("Piano mancante o incompleto")
    for prima, ora in zip(atteso, attuale):
        # Si può riprendere dopo un'interruzione. I pacchetti presenti si controllano soltanto.
        if dict(prima, presente=ora["presente"]) != ora or (prima["presente"] and not ora["presente"]):
            raise ValueError(f"{ora['nome']}: cambiamenti dalla verifica, rifare l'inventario")


def importa(cartella, piano_json):
    import unreal as ue
    root = Path(ue.SystemLibrary.get_project_directory()).resolve()
    cartella = Path(cartella).resolve()
    if cartella.drive.upper() != "D:" or root.drive.upper() != "D:":
        raise ValueError("Usare la copia e gli originali sul disco D")
    inventario = runpy.run_path(str(root / "Tools/verifica_fbx_armi.py"))
    righe = inventario["piano"](root, cartella, root / "Content")
    verifica_piano(righe, json.loads(Path(piano_json).read_text(encoding="utf-8-sig")))
    lib = ue.EditorAssetLibrary
    tools = ue.AssetToolsHelpers.get_asset_tools()
    presenti = set(lib.list_assets(DEST, recursive=True, include_folder=False))
    nuovi = 0

    def valida(mesh, riga):
        atteso = DEST + "/" + riga["nome"] + "." + riga["nome"]
        if not isinstance(mesh, ue.StaticMesh) or mesh.get_path_name() != atteso:
            raise ValueError(f"Percorso o tipo inatteso per {atteso}")
        return controlla_modello(mesh, riga)

    for riga in righe:
        nome = riga["nome"]
        dest = DEST + "/" + nome
        esiste = lib.does_asset_exist(dest)
        if esiste != riga["presente"]:
            raise ValueError(f"Registro e file discordanti per {nome}")
        if esiste:
            valida(lib.load_asset(dest), riga)
            ue.log_warning(f"[ARMI_GOLA] conserva {nome}")
            continue
        task = ue.AssetImportTask()
        task.filename = str(cartella / (nome+".fbx"))
        task.destination_path = DEST
        task.destination_name = nome
        task.automated = True
        task.replace_existing = False
        task.save = False
        opts = ue.FbxImportUI()
        opts.import_mesh = True
        opts.import_as_skeletal = False
        opts.import_materials = True
        opts.import_textures = False
        opts.import_animations = False
        for key, value in (("combine_meshes", True), ("auto_generate_collision", False),
                           ("generate_lightmap_u_vs", False), ("build_nanite", False),
                           ("bake_pivot_in_vertex", False), ("transform_vertex_to_absolute", True)):
            opts.static_mesh_import_data.set_editor_property(key, value)
        task.options = opts
        tools.import_asset_tasks([task])
        mesh = lib.load_asset(dest)
        materiali = valida(mesh, riga)
        for mat in materiali:
            percorso = mat.get_path_name()
            if percorso in presenti:
                continue
            if not percorso.startswith(DEST+"/") or not lib.save_loaded_asset(mat, False):
                raise ValueError(f"{nome}: impossibile salvare il nuovo materiale {percorso}")
            presenti.add(percorso)
        if not lib.save_loaded_asset(mesh, False):
            raise ValueError(f"{nome}: salvataggio fallito")
        nuovi += 1
        ue.log_warning(f"[ARMI_GOLA] importato {nome} z={riga['z_cm']} slot={len(materiali)}")
    ue.log_warning(f"[ARMI_GOLA] PASS verificati={len(righe)} nuovi={nuovi} conservati={len(righe)-nuovi}")
    return nuovi
