"""Solo le forme delle prime Cripte prive del pacchetto nella copia di riferimento.

Il piano offline si legge anche senza Unreal. In un commandlet autorizzato usare
importa(cartella, piano_json, nomi) con i soli identificativi da verificare.
"""
import hashlib
import json
from pathlib import Path
import re

NOMI = ("Annis_Faccia_Blu", "Annis_dalle_Mille_Dita", "Gashadokuro",
        "Re_delle_Ossa_Cave", "Ghoul", "Ghoul_Anziano", "Soldato_Aurenne",
        "Hobgoblin", "Re_dei_Goblin", "Capitano_Ossa", "Capobranco", "Ratto_Madre")
RUOLI = {"Idle", "Walk", "Run", "Attack", "Attack2", "Death"}
RADICE = "/Game/LaGola/Creatures"


def leggi_fbx(path):
    dati = path.read_bytes()
    if not dati.startswith(b"Kaydara FBX Binary  \0\x1a\0"):
        raise ValueError(f"{path.name}: FBX binario richiesto")
    clip = sorted(x.decode() for x in re.findall(rb"Armature\|([A-Za-z0-9_]+)\0\x01AnimStack", dati))
    if not RUOLI.issubset(clip) or len(clip) != len(set(clip)):
        raise ValueError(f"{path.name}: ruoli mancanti o duplicati {sorted(RUOLI-set(clip))}")
    if b"LimbNode" not in dati or b"Cluster" not in dati or b"Skin" not in dati:
        raise ValueError(f"{path.name}: mancano indicatori di ossa e pesi")
    return dict(file=path.name, byte=len(dati), sha256=hashlib.sha256(dati).hexdigest(), clip=clip)


def piano(cartella):
    risultato = {nome: leggi_fbx(cartella/f"SK_{nome}.fbx") for nome in NOMI}
    if len({v["sha256"] for v in risultato.values()}) != len(NOMI):
        raise ValueError("File FBX duplicati")
    return risultato


def ruolo(base, nome, previsti):
    alias = {f"A_{nome}_{clip}": clip for clip in previsti}
    if base in alias:
        return alias[base]
    candidati = [clip for clip in previsti if base == clip or base.endswith(("|"+clip, "_"+clip))]
    if not candidati:
        raise ValueError(f"Clip sconosciuta {base}")
    return max(candidati, key=len)


def verifica_clip(clip, scheletro):
    if not scheletro or clip.get_editor_property("skeleton") != scheletro or not clip.get_play_length() > 0:
        raise ValueError(f"Durata o scheletro inatteso per {clip.get_name()}")


def importa(cartella, piano_json, nomi):
    import unreal as ue
    lib = ue.EditorAssetLibrary
    root = Path(ue.SystemLibrary.get_project_directory()).resolve()
    cartella = Path(cartella).resolve()
    if cartella.drive.upper() != "D:" or root.drive.upper() != "D:":
        raise ValueError("Usare la copia e gli originali sul disco D")
    previsti = json.loads(Path(piano_json).read_text(encoding="utf-8-sig"))
    nomi = tuple(nomi)
    if not nomi or len(nomi) != len(set(nomi)) or not set(nomi).issubset(NOMI):
        raise ValueError("Selezione assente, duplicata o non prevista")
    for nome in nomi:
        if leggi_fbx(cartella/f"SK_{nome}.fbx") != previsti.get(nome):
            raise ValueError(f"Sorgente cambiato per {nome}")
    for nome in nomi:
        dest = f"{RADICE}/{nome}"
        corpo = f"{dest}/SK_{nome}"
        elenco = previsti[nome]["clip"]
        if lib.does_asset_exist(corpo):
            mesh = lib.load_asset(corpo)
            scheletro = mesh.get_editor_property("skeleton")
            for azione in elenco:
                clip = lib.load_asset(f"{dest}/A_{nome}_{azione}")
                if not isinstance(clip, ue.AnimSequence):
                    raise ValueError(f"Pacchetto già presente incompleto {nome} {azione}")
                verifica_clip(clip, scheletro)
            ue.log_warning(f"[CRIPTE_RIG] conserva {nome} clip={len(elenco)}")
            continue
        if lib.does_directory_exist(dest) and lib.list_assets(dest):
            raise ValueError(f"Cartella non vuota {dest}, nessuna sovrascrittura")
        task = ue.AssetImportTask()
        task.filename = str(cartella/f"SK_{nome}.fbx")
        task.destination_path = dest
        task.automated = True
        task.replace_existing = False
        task.save = False
        opts = ue.FbxImportUI()
        opts.import_mesh = opts.import_as_skeletal = opts.import_animations = True
        opts.import_materials = True
        opts.import_textures = False
        opts.set_editor_property("mesh_type_to_import", ue.FBXImportType.FBXIT_SKELETAL_MESH)
        opts.skeletal_mesh_import_data.set_editor_property("import_morph_targets", True)
        opts.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose", False)
        opts.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
        opts.anim_sequence_import_data.set_editor_property("animation_length", ue.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
        opts.set_editor_property("create_physics_asset", True)
        task.options = opts
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        mesh = lib.load_asset(corpo)
        if not isinstance(mesh, ue.SkeletalMesh) or not mesh.get_editor_property("materials"):
            raise ValueError(f"Corpo o materiali mancanti per {nome}")
        scheletro = mesh.get_editor_property("skeleton")
        clip_per_ruolo = {}
        for percorso in lib.list_assets(dest, recursive=True, include_folder=False):
            oggetto = lib.load_asset(percorso)
            if isinstance(oggetto, ue.AnimSequence):
                verifica_clip(oggetto, scheletro)
                azione = ruolo(oggetto.get_name(), nome, elenco)
                if azione in clip_per_ruolo:
                    raise ValueError(f"Ruolo duplicato {nome} {azione}")
                clip_per_ruolo[azione] = percorso.split(".")[0]
        if set(clip_per_ruolo) != set(elenco):
            raise ValueError(f"{nome}: mancano {sorted(set(elenco)-set(clip_per_ruolo))}")
        for azione, vecchio in clip_per_ruolo.items():
            nuovo = f"{dest}/A_{nome}_{azione}"
            if vecchio != nuovo and (lib.does_asset_exist(nuovo) or not lib.rename_asset(vecchio, nuovo)):
                raise ValueError(f"Impossibile denominare {nuovo}")
        if not lib.save_directory(dest):
            raise ValueError(f"Salvataggio fallito per {nome}")
        for azione in elenco:
            verifica_clip(lib.load_asset(f"{dest}/A_{nome}_{azione}"), scheletro)
        ue.log_warning(f"[CRIPTE_RIG] importato {nome} clip={len(elenco)}")
    ue.log_warning(f"[CRIPTE_RIG] PASS verificati={len(nomi)}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cartella", type=Path, help="Content_Raw/Creatures")
    print(json.dumps(piano(parser.parse_args().cartella), indent=2))
