"""Importazione esplicita e rilettura di S2 e S3 in una copia di collaudo UE 5.9.

Fuori da Unreal esegue solo la verifica delle sorgenti:
  python -B scripts/qa_win64/importa_minuto.py --s101 RADICE --con-mesh GLB --s102 RADICE
Indicare uno o entrambi i gruppi. Le radici sono le copie di #101 e #102,
il GLB è la copia completa prodotta con --with-mesh, mai il solo attacco.

Solo da UnrealEditor-Cmd in un processo nuovo, -run=pythonscript -script=<questo file>.
Usare nell'ambiente del processo EIDOLON_MINUTO_PROGETTO (directory assoluta
della copia su D), EIDOLON_MINUTO_AZIONE (importa oppure verifica), e
EIDOLON_MINUTO_S101 con EIDOLON_MINUTO_MESH e/o EIDOLON_MINUTO_S102.
Riaprire con verifica in un secondo processo. Nessun aggiornamento in loco.
Se un salvataggio si interrompe conservare la copia parziale e ripartire su
una copia pulita. Le verifiche non certificano la riproduzione nel gioco.
"""
import argparse
from array import array
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import struct
import sys
import wave

BASE = "adb3f4ba07edd885ff24a4c2e19faa42d2294117"
S101 = "da77948f4fa35bef9ebcc1fe20c9bd2035e03a39"
S102 = "643abaf041ee120336fbdf90a75607d6006f8965"
MOTION_INFO = "d56443be6f0e95787a5e4fec75a64be307440d3d99a5336e7c0e6f1636f2b5e7"
AUDIO_INFO = "adebb7d587930b796895dd2efabe2a1a36131df3b4a029f1bc2c0abf648baa4f"
MASTER = "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
MOTION = "d699d52147162bcb1e61152fdc329b7d498286c209a3dc022fdf08b4b9f8d831"
REVIEW = "f82567b32ac5a265a068937b80256060a82cea55a47f7a661d439267f85cf693"
RIG = "/Game/Eidolon/FirstDescent/Rig"
MODEL = RIG + "/SK_CrawlerStrike"
ATTACK = RIG + "/A_CrawlerStrike"
AUDIO = "/Game/Eidolon/FirstDescent/Audio"
FRAMES = {"CrawlerStart": 32, "CrawlerWalk": 32, "CrawlerStop": 32,
          "CrawlerTurnPos90": 240, "CrawlerTurnNeg90": 240}
HZ = 120
SIGNATURE = bytes.fromhex("c1832a9e")


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def verified(path, expected):
    data = path.read_bytes()
    actual = sha256(data).hexdigest()
    check(actual == expected, f"SHA-256 inatteso per {path.name} ({actual})")
    return data


@dataclass(frozen=True)
class Item:
    package: str
    role: str
    frames: int
    digest: str
    wav: Path = None
    tracks: dict = None

    @property
    def metadata(self):
        tags = {"EidolonSourceSHA": self.digest, "EidolonRole": self.role,
                "EidolonSourceCommit": S102 if self.wav else S101}
        if not self.wav:
            tags.update(EidolonReviewSHA=REVIEW, EidolonMasterSHA=MASTER)
        return tags


def audio_items(root):
    folder = root / "ContentSource/FirstDescentAudio"
    info = json.loads(verified(folder / "manifest.json", AUDIO_INFO))
    check((info["format"], info["channels"], info["sample_rate"], info["loop"]) ==
          ("PCM16", 1, 48000, False), "Formato del lotto S3")
    result = []
    for cue in info["cues"]:
        name = cue["id"]
        check(re.fullmatch(r"sfx_[a-z_]+", name) and cue["file"] == name + ".wav",
              f"Nome WAV non ammesso {name}")
        path = folder / cue["file"]
        raw = verified(path, cue["sha256"])
        with wave.open(BytesIO(raw)) as stream:
            check(stream.getparams()[:5] == (1, 2, 48000, cue["frames"], "NONE"), f"PCM errato {name}")
            samples = array("h", stream.readframes(cue["frames"]))
        if sys.byteorder != "little":
            samples.byteswap()
        check(len(samples) == cue["frames"] == cue["duration_ms"] * 48
              and 0 < max(abs(min(samples)), abs(max(samples))) == cue["peak_sample"] < 32767,
              f"Campioni o picco errati {name}")
        result.append(Item(f"{AUDIO}/{name}", cue["event"], cue["frames"], cue["sha256"], wav=path))
    check(len(result) == len({x.role for x in result}) == len({x.package for x in result}) == 11,
          "Attesi undici eventi e undici pacchetti distinti")
    return result


def glb(raw):
    magic, version, total, n, kind = struct.unpack_from("<4sIII4s", raw)
    check((magic, version, total, kind) == (b"glTF", 2, len(raw), b"JSON"), "Intestazione GLB")
    size, tag = struct.unpack_from("<I4s", raw, 20+n)
    doc = json.loads(raw[20:20+n])
    check(tag == b"BIN\0" and size == len(raw) - 28 - n and doc["buffers"] == [{"byteLength": size}],
          "Il GLB deve avere un solo buffer incorporato")
    return doc, memoryview(raw)[28+n:]


def values(doc, binary, index, kind, count):
    accessor = doc["accessors"][index]
    view = doc["bufferViews"][accessor["bufferView"]]
    fmt = struct.Struct({"SCALAR": "<f", "VEC3": "<3f", "VEC4": "<4f"}[kind])
    offset = view.get("byteOffset", 0)
    size = fmt.size * count
    check((accessor["type"], accessor["count"], accessor["componentType"]) == (kind, count, 5126)
          and not accessor.get("byteOffset", 0) and "sparse" not in accessor
          and view["buffer"] == 0 and view["byteLength"] == size and "byteStride" not in view
          and 0 <= offset <= len(binary) - size, f"Accessor GLB incompatibile {index}")
    return tuple(fmt.iter_unpack(binary[offset:offset+size]))


def axes(xyz, factor=1):
    # Stessa conversione di GLTFCore in UE 5.9. Traslazioni in cm, scala adimensionale.
    x, y, z = xyz
    return (factor*x, factor*z, factor*y)


def rotation(q):
    x, y, z, w = q
    check(abs(math.hypot(*q) - 1) <= 1e-5, "Quaternione non unitario")
    return (-x, -z, -y, w)


def motion_items(root, review):
    folder = root / "ContentSource/FirstDescentMotion"
    info = json.loads(verified(folder / "manifest.json", MOTION_INFO))
    check(info["source_commit"] == BASE and info["source_sha256"] == MASTER
          and info["sha256"] == MOTION and info["sample_rate_hz"] == HZ,
          "Origine o frequenza di S2 incoerente")
    verified(root / info["source"], MASTER)
    small, payload = glb(verified(folder / info["file"], MOTION))
    doc, binary = glb(verified(review, REVIEW))
    # Il confronto include l'attacco originale. Non si invia il GLB a Interchange:
    # si selezionano solo le cinque curve nuove, evitando di creare un secondo rig.
    animations = doc["animations"]
    check([a["name"] for a in animations] == ["Animation", *FRAMES]
          and [a["name"] for a in small["animations"]] == list(FRAMES), "Sequenze GLB inattese")
    nodes = doc["nodes"]
    joints = doc["skins"][0]["joints"]
    check(joints == small["skins"][0]["joints"] and len(joints) == 22, "Gerarchia inattesa")
    rest = {nodes[i]["name"]: (axes(nodes[i].get("translation", (0, 0, 0)), 100),
                               rotation(nodes[i].get("rotation", (0, 0, 0, 1))),
                               axes(nodes[i].get("scale", (1, 1, 1)))) for i in joints}
    check(len(rest) == 22 and {"root", "head", "jaw_1", "jaw_-1"} <= rest.keys(),
          "Nomi dello scheletro inattesi")
    result = []
    for anim, compact in zip(animations[1:], small["animations"]):
        name = anim["name"]
        count = FRAMES[name] + 1
        check(anim["channels"] == compact["channels"] and len(anim["channels"]) == 21,
              f"Canali GLB discordanti {name}")
        tracks = {}
        for channel in anim["channels"]:
            target = channel["target"]
            bone, prop = nodes[target["node"]]["name"], target["path"]
            key = (bone, prop)
            check(bone in rest and key not in tracks and
                  (prop == "rotation" or key == ("root", "translation")), f"Canale inatteso {key}")
            idx = channel["sampler"]
            sampler = anim["samplers"][idx]
            times = values(doc, binary, sampler["input"], "SCALAR", count)
            check(sampler["interpolation"] == "LINEAR"
                  and all(abs(t[0] - i/HZ) < 1e-6 for i, t in enumerate(times)), f"Tempi errati {name}")
            kind = "VEC4" if prop == "rotation" else "VEC3"
            samples = values(doc, binary, sampler["output"], kind, count)
            other = values(small, payload, compact["samplers"][idx]["output"], kind, count)
            check(samples == other, f"GLB di confronto diverso dal compatto {name} {key}")
            tracks[key] = (tuple(map(rotation, samples)) if prop == "rotation"
                           else tuple(axes(v, 100) for v in samples))
        check(set(tracks) == {("root", "translation")} | {
            (bone, "rotation") for bone in rest if bone not in ("jaw_1", "jaw_-1")},
            f"Tracce mancanti {name}")
        result.append(Item(f"{RIG}/A_{name}", name, count-1, MOTION, tracks=tracks))
    return result, rest


def prepare(s101=None, mesh=None, s102=None):
    check(bool(s101) == bool(mesh), "Specificare insieme la radice #101 e il GLB --with-mesh")
    check(s101 or s102, "Specificare almeno una consegna")
    items, rest = motion_items(Path(s101), Path(mesh)) if s101 else ([], {})
    if s102:
        items.extend(audio_items(Path(s102)))
    return items, rest


def object_name(package):
    return package + "." + package.rsplit("/", 1)[1]


def asset_path(project, package):
    check(re.fullmatch(r"/Game/Eidolon/FirstDescent/(?:Rig|Audio)/[a-zA-Z0-9_]+", package),
          f"Pacchetto fuori dalla sala {package}")
    candidate = project / "Content" / (package[6:] + ".uasset")
    check(candidate.resolve().is_relative_to(project.resolve()), f"Destinazione esterna {package}")
    return candidate


def vacant(path):
    check(not os.path.lexists(path) and not any(path.parent.glob(path.stem + ".*")),
          f"Destinazione già occupata o parziale {path.name}")


def exact(obj, package, kind):
    check(isinstance(obj, kind) and obj.get_path_name() == object_name(package),
          f"Oggetto assente, di tipo errato o reindirizzato {package}")
    return obj


def compare_pose(transform, expected, label):
    pos, rot, scale = expected
    p, q, s = transform.translation, transform.rotation, transform.scale3d
    actual = q.x, q.y, q.z, q.w
    # q e -q esprimono la stessa rotazione. Lo scarto lineare è in cm.
    check(math.dist((p.x, p.y, p.z), pos) <= .01 and math.dist((s.x, s.y, s.z), scale) <= .0001
          and min(math.dist(actual, rot), math.dist(actual, tuple(-v for v in rot))) <= .0001,
          f"Trasformazione locale diversa dalla sorgente {label}")


def original_skeleton(ue, rest):
    library = ue.EditorAssetLibrary
    model = exact(library.load_asset(MODEL), MODEL, ue.SkeletalMesh)
    attack = exact(library.load_asset(ATTACK), ATTACK, ue.AnimSequence)
    skeleton = model.get_editor_property("skeleton")
    check(isinstance(skeleton, ue.Skeleton) and attack.get_editor_property("skeleton") == skeleton
          and abs(attack.get_play_length() - 1.8) <= .01, "Scheletro o durata dell'attacco originale errati")
    for obj in model, attack:
        check(library.get_metadata_tag(obj, "EidolonSourceSHA") == MASTER,
              f"Origine dell'attacco non verificabile {obj.get_path_name()}")
    pose = ue.AnimPoseExtensions.get_reference_pose(skeleton)
    names = {str(b) for b in ue.AnimPoseExtensions.get_bone_names(pose)}
    check(rest.keys() <= names, f"Ossa mancanti {sorted(rest.keys() - names)}")
    for bone, trs in rest.items():
        compare_pose(ue.AnimPoseExtensions.get_bone_pose(pose, bone), trs, f"scheletro {bone}")
    ue.log("EIDOLON_MINUTO SCHELETRO " + skeleton.get_path_name())
    return skeleton


def create_motion(ue, item, skeleton, rest):
    factory = ue.AnimSequenceFactory()
    factory.set_editor_property("target_skeleton", skeleton)
    tools = ue.AssetToolsHelpers.get_asset_tools()
    name = item.package.rsplit("/", 1)[1]
    clip = exact(tools.create_asset(name, RIG, ue.AnimSequence, factory), item.package, ue.AnimSequence)
    check(clip.get_editor_property("skeleton") == skeleton, f"Creato sullo scheletro errato {name}")
    controller = clip.get_editor_property("controller")
    check(controller is not None, "Controller delle animazioni non disponibile in UE")
    controller.open_bracket("Prima Discesa " + name, False)
    try:
        controller.set_frame_rate(ue.FrameRate(numerator=HZ, denominator=1), False)
        controller.set_number_of_frames(ue.FrameNumber(value=item.frames), False)
        for bone, (location, _, scale) in rest.items():
            angles = item.tracks.get((bone, "rotation"))
            if not angles:  # Mandibole in posa di riferimento.
                continue
            positions = item.tracks.get((bone, "translation"), [location] * len(angles))
            check(controller.add_bone_curve(bone, False), f"Traccia rifiutata {name} {bone}")
            check(controller.set_bone_track_keys(bone, [ue.Vector(*p) for p in positions],
                                                [ue.Quat(*q) for q in angles],
                                                [ue.Vector(*scale)] * len(angles), False),
                  f"Chiavi rifiutate {name} {bone}")
    finally:
        controller.close_bracket(False)
    return clip


def verify_motion(ue, item, clip, skeleton, rest):
    check(clip.get_editor_property("skeleton") == skeleton
          and not clip.get_editor_property("enable_root_motion")
          and not clip.get_editor_property("force_root_lock"), f"Scheletro o radice alterati {item.role}")
    check(abs(clip.get_play_length() - item.frames/HZ) <= .00001
          and ue.AnimationLibrary.get_num_keys(clip) == item.frames + 1,
          f"Durata o campionamento diverso da 120 Hz {item.role}")
    names = {str(n) for n in ue.AnimationLibrary.get_animation_track_names(clip)}
    check(names == {b for b, kind in item.tracks if kind == "rotation"},
          f"Elenco delle tracce alterato {item.role}")
    options = ue.AnimPoseEvaluationOptions()
    options.set_editor_property("should_retarget", False)
    options.set_editor_property("extract_root_motion", False)
    options.set_editor_property("incorporate_root_motion_into_pose", True)
    for frame in range(item.frames+1):
        pose = ue.AnimPoseExtensions.get_anim_pose_at_frame(clip, frame, options)
        for bone, (position, angle, scale) in rest.items():
            if (bone, "translation") in item.tracks:
                position = item.tracks[bone, "translation"][frame]
            if (bone, "rotation") in item.tracks:
                angle = item.tracks[bone, "rotation"][frame]
            compare_pose(ue.AnimPoseExtensions.get_bone_pose(pose, bone),
                         (position, angle, scale), f"{item.role} {bone} campione {frame}")


def create_audio(ue, item):
    verified(item.wav, item.digest)
    task = ue.AssetImportTask()
    for key, value in (("filename", str(item.wav.absolute())), ("destination_path", AUDIO),
                       ("automated", True), ("replace_existing", False), ("save", False)):
        task.set_editor_property(key, value)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    outputs = task.get_objects()
    check(len(outputs) == 1, f"Numero inatteso di oggetti generati per {item.role}")
    sound = exact(outputs[0], item.package, ue.SoundWave)
    sound.set_editor_property("looping", False)
    sound.set_sound_asset_compression_type(ue.SoundAssetCompressionType.PCM)
    return sound


def verify_audio(ue, item, sound):
    get = sound.get_editor_property
    check((get("num_channels"), get("imported_sample_rate")) == (1, 48000)
          and not get("looping") and get("volume") > 0 and get("pitch") == 1
          and abs(get("duration") * 48000 - item.frames) < .5
          and sound.get_sound_asset_compression_type() == ue.SoundAssetCompressionType.PCM,
          f"Audio alterato {item.role} (canali, frequenza, volume, ripetizione, durata o codec)")


def execute(ue, project, items, rest, action):
    check(action in ("importa", "verifica"), "Scegliere esplicitamente importa oppure verifica")
    writing = action == "importa"
    lib = ue.EditorAssetLibrary
    paths = {i.package: asset_path(project, i.package) for i in items}
    check(items and len(paths) == len(items) and not {MODEL, ATTACK} & paths.keys(),
          "Destinazioni duplicate, vuote o riservate all'attacco")
    for package, path in paths.items():
        if writing:
            vacant(path)
            check(not lib.does_asset_exist(package), f"Nome già in uso {package}")
        else:
            with path.open("rb") as stream:
                check(stream.read(4) == SIGNATURE, f"Pacchetto illeggibile {package}")

    def dirty():
        return {p.get_path_name() for p in ue.EditorLoadingAndSavingUtils.get_dirty_content_packages()}

    before = dirty()
    skeleton = original_skeleton(ue, rest) if rest else None
    prepared = []
    for item in items:
        if writing:
            obj = create_audio(ue, item) if item.wav else create_motion(ue, item, skeleton, rest)
            for key, value in item.metadata.items():
                lib.set_metadata_tag(obj, key, value)
            prepared.append((item, obj))
        else:
            obj = exact(lib.load_asset(item.package), item.package, ue.SoundWave if item.wav else ue.AnimSequence)
        for key, value in item.metadata.items():
            check(lib.get_metadata_tag(obj, key) == value, f"Metadati incompatibili {item.package} {key}")
        if item.wav:
            verify_audio(ue, item, obj)
        else:
            verify_motion(ue, item, obj, skeleton, rest)
        ue.log(f"EIDOLON_MINUTO LETTO {object_name(item.package)} {item.frames} {item.digest}")

    unexpected = dirty() - before - (paths.keys() if writing else set())
    check(not unexpected, f"Modifiche estranee in memoria, nessun salvataggio {sorted(unexpected)}")
    if writing:
        # Nessun save_directory, nessuna cancellazione, neanche dopo un errore.
        for path in paths.values():
            vacant(path)
        saved = []
        try:
            for item, obj in prepared:
                path = paths[item.package]
                vacant(path)
                check(lib.save_loaded_asset(obj, only_if_is_dirty=False), f"Salvataggio fallito {item.package}")
                with path.open("rb") as stream:
                    check(stream.read(4) == SIGNATURE, f"Pacchetto non leggibile {item.package}")
                saved.append(item.package)
                ue.log(f"EIDOLON_MINUTO SALVATO {item.package}")
        except Exception as exc:
            raise RuntimeError(f"Possibile lotto parziale, conservare la copia. Confermati {saved}. {exc}") from exc
    ue.log(f"EIDOLON_MINUTO {action.upper()}_OK totale={len(items)} gioco=NON_ESEGUITO")


def commandlet(ue):
    version = ue.SystemLibrary.get_engine_version()
    check(version.startswith("5.9.") and re.search(r"(?i)(?:^|\s)-run=pythonscript(?:\s|$)",
                                                  ue.SystemLibrary.get_command_line()),
          "Serve un nuovo commandlet Python di UE 5.9")
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    env = {k.removeprefix("EIDOLON_MINUTO_"): v for k, v in os.environ.items()
           if k.startswith("EIDOLON_MINUTO_") and v}
    expected = Path(env.get("PROGETTO", ""))
    check(expected.is_absolute() and project == expected.resolve() and project.drive.upper() == "D:"
          and (project / "LaGola.uproject").is_file(), "EIDOLON_MINUTO_PROGETTO non coincide con la copia su D")
    check(all(Path(env[key]).is_absolute() and Path(env[key]).resolve().drive.upper() == "D:"
              for key in ("S101", "MESH", "S102") if key in env), "Usare percorsi sorgenti assoluti su D")
    for key in ("S101", "S102"):
        if key in env:
            check(not project.is_relative_to(Path(env[key]).resolve()), "Il progetto coincide con le sorgenti")
    items, rest = prepare(env.get("S101"), env.get("MESH"), env.get("S102"))
    ue.log("EIDOLON_MINUTO UE " + version)
    execute(ue, project, items, rest, env.get("AZIONE"))


def offline():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--s101", type=Path)
    parser.add_argument("--con-mesh", type=Path)
    parser.add_argument("--s102", type=Path)
    args = parser.parse_args()
    try:
        items, rest = prepare(args.s101, args.con_mesh, args.s102)
    except (ValueError, KeyError, OSError, struct.error, wave.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(dict(solo_sorgenti=True, ossa=len(rest), pacchetti=[
        dict(evento=i.role, oggetto=object_name(i.package), intervalli=i.frames,
             hz=48000 if i.wav else HZ, **i.metadata) for i in items]), indent=2))


if __name__ == "__main__":
    try:
        import unreal
    except ModuleNotFoundError:
        offline()
    else:
        commandlet(unreal)
