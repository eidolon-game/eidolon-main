"""Importazione locale separata di voci, suoni e musica dal lotto privato verificato."""
from pathlib import Path
import hashlib
import json
import os
import wave

GROUPS = {
    "Audio": (1082, "3d62f43e2c8fb514557db607eb465378df619b1427ac6b6b12daa4c633d5aa28"),
    "Musica": (52, "dd857de8d5022b49ec876ec254e3d1e7b28b121aae5fffe888d6413c865d186e"),
}


def digest_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_list(raw, index, group):
    count, signature = GROUPS[group]
    entries = {k: v for k, v in json.loads(index.read_bytes()).items()
               if k.startswith(f"Content_Raw/{group}/")}
    packed = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    if len(entries) != count or hashlib.sha256(packed).hexdigest() != signature:
        raise ValueError(f"Indice non riconosciuto per {group}")
    raw = raw.resolve(strict=True)
    result = []
    for key, expected in sorted(entries.items()):
        rel = Path(key).relative_to("Content_Raw")
        path = (raw / rel).resolve(strict=True)
        if not path.is_relative_to(raw) or digest_file(path) != expected:
            raise ValueError(f"Sorgente diverso per {rel}")
        with wave.open(str(path), "rb") as wav:
            seconds = wav.getnframes() / wav.getframerate()
            if seconds <= 0 or wav.getsampwidth() != 2 or wav.getnchannels() not in (1, 2):
                raise ValueError(f"Formato audio inatteso per {rel}")
        dest = "/Game/LaGola/" + rel.with_suffix("").as_posix()
        result.append((path, dest, expected, seconds, rel.stem.startswith(("S_Amb_", "M_"))))
    return result


def import_group(raw, index, group, write=False):
    import unreal
    rows = source_list(raw, index, group)
    lib = unreal.EditorAssetLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    saved = 0
    if write:
        # Dopo uno stop iniziare dai pacchetti mancanti. Il controllo finale comprende
        # sempre anche le risorse gia' importate, senza sovrascriverle.
        rows.sort(key=lambda row: lib.does_asset_exist(row[1]))
    size = 1 if group == "Musica" else 24
    for start in range(0, len(rows), size):
        for path, dest, expected, seconds, loop in rows[start:start+size]:
            created = not lib.does_asset_exist(dest)
            if created:
                if not write:
                    raise RuntimeError(f"Pacchetto mancante {dest}")
                task = unreal.AssetImportTask()
                task.filename = str(path)
                task.destination_path = dest.rsplit("/", 1)[0]
                task.automated = True
                task.replace_existing = False
                task.save = False
                tools.import_asset_tasks([task])
                if len(task.imported_object_paths) != 1 or task.imported_object_paths[0].split(".")[0] != dest:
                    raise RuntimeError(f"Percorso di importazione inatteso {dest}")
            sound = lib.load_asset(dest)
            if not isinstance(sound, unreal.SoundWave):
                raise RuntimeError(f"SoundWave non caricata {dest}")
            if abs(sound.get_editor_property("duration") - seconds) > 0.05:
                raise RuntimeError(f"Durata incoerente {dest}")
            if created:
                sound.set_editor_property("looping", loop)
                lib.set_metadata_tag(sound, "GolaAudioSHA256", expected)
                if not lib.save_loaded_asset(sound, only_if_is_dirty=False):
                    raise RuntimeError(f"Salvataggio fallito {dest}")
                saved += 1
                del task
            if (lib.get_metadata_tag(sound, "GolaAudioSHA256") != expected
                    or sound.get_editor_property("looping") != loop):
                raise RuntimeError(f"Controllare il pacchetto senza sovrascriverlo {dest}")
            del sound
        unreal.SystemLibrary.collect_garbage()
        unreal.log(f"[AUDIO_GOLA] {group} {min(start+size, len(rows))}/{len(rows)}")
    unreal.log_warning(f"[AUDIO_GOLA] PASS {group} verificati {len(rows)}, salvati {saved}")


if __name__ == "__main__":
    selected = os.environ.get("GOLA_LOTTO_AUDIO", "Tutto")
    for group in GROUPS if selected == "Tutto" else (selected,):
        import_group(Path(os.environ["GOLA_ORIGINALI"]), Path(os.environ["GOLA_INDICE_ORIGINALI"]),
                     group, os.environ.get("GOLA_IMPORTA_AUDIO") == "1")
