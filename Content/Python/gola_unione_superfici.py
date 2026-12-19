"""Importazione privata delle 18 superfici e creazione dei master usati da La Gola."""
import hashlib
import json
import os
from pathlib import Path
import runpy

ROOT = "/Game/LaGola/"
INDEX = "e3f3b1c23b00b2a137d3d783e1ab8c9328e096205f0389a9c6735a5871804656"
MASTERS = ("Materials/M_GolaSkin4", "Materials/M_GolaTriplanar2", "Env/M_GolaAcqua", "Env/M_GolaCascata")


def source_list(raw, index):
    items = {k: v for k, v in json.loads(index.read_bytes()).items()
             if k.startswith("Content_Raw/Textures/") and k.endswith(".png")}
    if len(items) != 54 or hashlib.sha256(json.dumps(items, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != INDEX:
        raise ValueError("Indice delle texture inatteso")
    raw = raw.resolve(strict=True)
    rows = []
    for key, digest in sorted(items.items()):
        path = (raw / Path(key).relative_to("Content_Raw")).resolve(strict=True)
        if not path.is_relative_to(raw):
            raise ValueError(f"Percorso non autorizzato {key}")
        h = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(chunk)
        if h.hexdigest() != digest:
            raise ValueError(f"Sorgente differente per {key}")
        rows.append((path, ROOT+"Textures/"+path.stem, digest))
    return rows


def prepare(raw, index, write):
    import unreal
    lib = unreal.EditorAssetLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    settings = unreal.TextureCompressionSettings
    saved = 0
    for i, (path, dest, digest) in enumerate(source_list(raw, index)):
        suffix = path.stem[-1]
        created = write and not lib.does_asset_exist(dest)
        if created:
            task = unreal.AssetImportTask()
            task.filename = str(path)
            task.destination_path = ROOT+"Textures"
            task.automated = True
            task.replace_existing = False
            task.save = False
            tools.import_asset_tasks([task])
            del task
        tex = lib.load_asset(dest)
        if not isinstance(tex, unreal.Texture2D):
            raise RuntimeError(f"Texture non caricata {dest}")
        mode = {"D": settings.TC_DEFAULT, "N": settings.TC_NORMALMAP, "R": settings.TC_MASKS}[suffix]
        if created:
            tex.set_editor_property("compression_settings", mode)
            tex.set_editor_property("srgb", suffix == "D")
            lib.set_metadata_tag(tex, "GolaTextureSHA256", digest)
            if not lib.save_loaded_asset(tex, only_if_is_dirty=False):
                raise RuntimeError(f"Salvataggio fallito {dest}")
            saved += 1
        if (lib.get_metadata_tag(tex, "GolaTextureSHA256") != digest
                or tex.get_editor_property("srgb") != (suffix == "D")
                or tex.get_editor_property("compression_settings") != mode):
            raise RuntimeError(f"Pacchetto differente, conservato senza modifiche {dest}")
        del tex
        if (i+1) % 3 == 0:
            unreal.SystemLibrary.collect_garbage()
            unreal.log(f"[SUPERFICI] {i+1}/54")
    if write:
        scripts = Path(unreal.SystemLibrary.get_project_directory()) / "Content/Python"
        for script in ("gola_skin_mat.py", "gola_mat_flags.py", "gola_acqua.py"):
            runpy.run_path(str(scripts/script), init_globals={"SOLO_MASTER_UNIONE": True})
            unreal.SystemLibrary.collect_garbage()
    for name in MASTERS:
        mat = lib.load_asset(ROOT+name)
        if not isinstance(mat, unreal.Material):
            raise RuntimeError(f"Master mancante {name}")
        if name.endswith("Skin4") and not mat.get_editor_property("used_with_skeletal_mesh"):
            raise RuntimeError("Skin4 non abilitato sui personaggi")
        if name.endswith("Triplanar2") and not mat.get_editor_property("used_with_instanced_static_meshes"):
            raise RuntimeError("Triplanar2 non abilitato sulle istanze")
    unreal.log_warning(f"[SUPERFICI] PASS 54 texture e 4 master, salvate {saved} texture")


if __name__ == "__main__":
    prepare(Path(os.environ["GOLA_ORIGINALI"]), Path(os.environ["GOLA_INDICE_ORIGINALI"]),
            os.environ.get("GOLA_IMPORTA_SUPERFICI") == "1")
