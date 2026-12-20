"""Importazione esplicita di un solo gruppo. Nessuna azione al caricamento."""
import json
from pathlib import Path
import re

import gola_cripte_rig as cr

RUOLI = cr.RUOLI | {"Hurt"}
PATTO = {
    "ouroboros": ("Ouroboros_di_Cenere", "Ouroboros_Spezzato"),
    "morrigan": ("Morrigan",),
    "prima_gola": ("La_Prima_Gola", "La_Prima_Gola_Sazia"),
}
PADRONI_PATTO = frozenset(n for gruppo in PATTO.values() for n in gruppo)


def ruoli(nome):
    # GolaFoe usa Command sia nel combattimento sia nella trasformazione.
    return RUOLI | {"Command"} if nome in PADRONI_PATTO else RUOLI


PRIMI = {
    "bakunawa": ("Bakunawa", "Bakunawa_Mangialune"),
    "camazotz": ("Camazotz", "Camazotz_di_Xibalba"),
    "rahu": ("Surtr_dalla_Fiamma_Nera", "Surtr_Capovolto"),
    "duello": ("Yuki_Onna", "Il_Patto"),
    "tam": ("Cronomante_Cieco", "Cronomante_che_Vede"),
}


def selezione(gruppo, nomi):
    nomi = tuple(nomi)
    if not 1 <= len(nomi) <= 2 or len(set(nomi)) != len(nomi):
        raise ValueError("Occorrono uno o due modelli distinti")
    if any(not re.fullmatch(r"[A-Za-z0-9_]+", n) for n in nomi):
        raise ValueError("Identificativo non valido")
    if gruppo in PATTO:
        if nomi != PATTO[gruppo]:
            raise ValueError("Gruppo del Patto incompleto o in ordine errato")
    elif gruppo in PRIMI:
        if nomi != tuple(n for n in PRIMI[gruppo] if n in nomi):
            raise ValueError("Modelli estranei al gruppo")
    elif gruppo != "singolo_" + nomi[0] or len(nomi) != 1 or any(nomi[0] in g for g in PRIMI.values()):
        raise ValueError("Gruppo non riconosciuto")
    return nomi


def sorgenti(cartella, nomi):
    root = Path(cartella).resolve(strict=True)
    dati = {}
    for nome in nomi:
        f = root / f"SK_{nome}.fbx"
        if f.resolve(strict=True).parent != root:
            raise ValueError(f"Sorgente esterna per {nome}")
        voce = cr.leggi_fbx(f)
        mancanti = ruoli(nome).difference(voce["clip"])
        if mancanti:
            raise ValueError(f"Ruoli assenti per {nome}: {sorted(mancanti)}")
        dati[nome] = voce
    if len({v["sha256"] for v in dati.values()}) != len(dati):
        raise ValueError("Due forme con lo stesso FBX")
    return dati


def piano(cartella, gruppo, nomi):
    nomi = selezione(gruppo, nomi)
    return dict(schema=1, gruppo=gruppo, radice=cr.RADICE, nomi=list(nomi),
                sorgenti=sorgenti(cartella, nomi))


def corpo(ue, nome, dest):
    mesh = ue.EditorAssetLibrary.load_asset(f"{dest}/SK_{nome}")
    if not isinstance(mesh, ue.SkeletalMesh) or not mesh.get_editor_property("materials"):
        raise ValueError(f"Corpo o materiali non validi per {nome}")
    scheletro = mesh.get_editor_property("skeleton")
    if not isinstance(scheletro, ue.Skeleton):
        raise ValueError(f"Scheletro assente per {nome}")
    return scheletro


def verifica(ue, nome, dest, azioni):
    scheletro = corpo(ue, nome, dest)
    for azione in azioni:
        clip = ue.EditorAssetLibrary.load_asset(f"{dest}/A_{nome}_{azione}")
        if not isinstance(clip, ue.AnimSequence):
            raise ValueError(f"Clip assente per {nome} {azione}")
        cr.verifica_clip(clip, scheletro)


def su_disco(cartella, nome, azioni):
    # Un'importazione interrotta può lasciare oggetti in memoria senza file.
    for base in [f"SK_{nome}", *(f"A_{nome}_{a}" for a in azioni)]:
        f = cartella / (base + ".uasset")
        if not f.is_file() or f.stat().st_size == 0:
            raise ValueError(f"Pacchetto non persistito {base}")


def preflight(ue, content, nome, azioni):
    """Controllare sia il disco sia il registro, prima di creare qualunque pacchetto."""
    lib = ue.EditorAssetLibrary
    dest = f"{cr.RADICE}/{nome}"
    cartella = content / "LaGola" / "Creatures" / nome
    prima = content / "LaGola" / "Nemici" / nome / f"SK_{nome}.uasset"
    if cartella.resolve() != cartella or prima.exists() or lib.does_asset_exist(f"/Game/LaGola/Nemici/{nome}/SK_{nome}"):
        raise ValueError(f"Destinazione deviata o coperta da Nemici per {nome}")
    if lib.does_asset_exist(f"{dest}/SK_{nome}"):
        verifica(ue, nome, dest, azioni)
        su_disco(cartella, nome, azioni)
        return False
    if ((cartella.exists() and (not cartella.is_dir() or any(cartella.iterdir()))) or
            (lib.does_directory_exist(dest) and lib.list_assets(dest, recursive=True, include_folder=False))):
        raise ValueError(f"Cartella occupata o parziale, conservata {dest}")
    return True


def crea(ue, sorgente, nome, azioni):
    dest = f"{cr.RADICE}/{nome}"
    lib = ue.EditorAssetLibrary
    task = ue.AssetImportTask()
    task.filename = str(sorgente)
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
    scheletro = corpo(ue, nome, dest)
    trovate = {}
    for path in lib.list_assets(dest, recursive=True, include_folder=False):
        if not path.startswith(dest + "/"):
            raise ValueError("Pacchetto fuori destinazione")
        clip = lib.load_asset(path)
        if isinstance(clip, ue.AnimSequence):
            cr.verifica_clip(clip, scheletro)
            key = cr.ruolo(clip.get_name(), nome, azioni)
            if key in trovate:
                raise ValueError(f"Ruolo duplicato {nome} {key}")
            trovate[key] = path.split(".")[0]
    if set(trovate) != set(azioni):
        raise ValueError(f"Ruoli mancanti {nome}: {sorted(set(azioni)-set(trovate))}")
    for key, vecchio in trovate.items():
        nuovo = f"{dest}/A_{nome}_{key}"
        if vecchio != nuovo and (lib.does_asset_exist(nuovo) or not lib.rename_asset(vecchio, nuovo)):
            raise ValueError(f"Rinomina non sicura {nuovo}")
    verifica(ue, nome, dest, azioni)
    if not lib.save_directory(dest, only_if_is_dirty=True, recursive=True):
        raise ValueError(f"Salvataggio fallito per {nome}")
    verifica(ue, nome, dest, azioni)


def verifica_disco(*percorsi):
    if any(p.drive.upper() != "D:" for p in percorsi):
        raise ValueError("Usare solo il disco D")


def esegui(ue, cartella, manifest, progetto, gruppo):
    root = Path(ue.SystemLibrary.get_project_directory()).resolve(strict=True)
    cartella = Path(cartella).resolve(strict=True)
    manifest = Path(manifest).resolve(strict=True)
    content = (root / "Content").resolve(strict=True)
    if root != Path(progetto).resolve(strict=True) or content != root / "Content":
        raise ValueError("Il progetto aperto non corrisponde alla destinazione esplicita")
    verifica_disco(root, cartella, manifest)
    previsti = json.loads(manifest.read_text(encoding="utf-8-sig"))
    nomi = selezione(gruppo, previsti["nomi"])
    if piano(cartella, gruppo, nomi) != previsti:
        raise ValueError("Manifest o sorgenti cambiati")
    azioni = {n: previsti["sorgenti"][n]["clip"] for n in nomi}
    nuovi = [n for n in nomi if preflight(ue, content, n, azioni[n])]
    for nome in nuovi:
        if preflight(ue, content, nome, azioni[nome]):
            crea(ue, cartella / f"SK_{nome}.fbx", nome, azioni[nome])
            su_disco(content / "LaGola" / "Creatures" / nome, nome, azioni[nome])
    for nome in nomi:
        verifica(ue, nome, f"{cr.RADICE}/{nome}", azioni[nome])
        su_disco(content / "LaGola" / "Creatures" / nome, nome, azioni[nome])
    ue.log_warning(f"[DISCESA_RIG] gruppo={gruppo} verificati={len(nomi)} nuovi={len(nuovi)}")


def importa(cartella, manifest, progetto, gruppo):
    import unreal
    esegui(unreal, cartella, manifest, progetto, gruppo)
