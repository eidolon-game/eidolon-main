"""Prima Discesa, letture indipendenti. Nessuna generazione, modifica o avvio.

Python: --sorgenti, --progetto RADICE, --movimento LOG_O_JSONL, --registro LOG.
UE 5.9: solo in un processo nuovo, -run=pythonscript -script=<questo file>.
Il comando UE carica la mappa del primo piano e sostituisce il mondo corrente.

MOV15: una riga JSON per campione, anche dopo "EIDOLON_MOV15 " nel log.
t (secondi relativi), frame, x/y/z (centro capsula in cm), yaw, speed (cm/s),
cx/cy/cz, cyaw, pitch, fov (vista effettiva in gradi), clip (A_Kael_Idle o
A_Kael_Walk), pos (secondi nella clip), kael/cube/aggro (visibilità dei due
corpi e aggressione, 0/1). Facoltativi wall (secondi reali relativi), w e h.
Almeno 10 Hz consigliati. Un solo tratto per file, senza tagli. Il registro
e i campioni non dimostrano l'aspetto dei fotogrammi o l'ascolto.
Nel registro di PrimaDiscesaQA il tempo avanza prima del movimento degli
attori. Il JSONL indipendente conserva il tempo del campione osservato.
"""
import argparse
from array import array
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys
import wave

ROOT = Path(__file__).resolve().parents[2]
# I generatori hanno import assoluti tra moduli vicini. Non eseguire il loro main.
_original_path = sys.path[:]
_old_cache = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True  # anche nel comando Python dell'Editor
    sys.path.insert(0, str(ROOT / "scripts"))
    import create_authored_campaign_maps as campaign
    import create_first_descent_floor as floor
    import create_route_abyss as abyss
    import create_route_chapters as chapters
    import create_valdris_prologue as prologue
    import first_descent_art as art
    import first_descent_rig as rig
    from route_authoring import unique_keys
finally:
    sys.path[:] = _original_path
    sys.dont_write_bytecode = _old_cache

KAEL = "/Game/Eidolon/Characters/Kael/R03Fit"
BODY = KAEL + "/SK_Kael"
# eidolon_kael_import.py ha effetti all'import. Il test confronta le durate via AST.
CLIPS = {"Idle": 3, "Walk": 1, "Start": 1, "Stride": 1.25, "TurnLeft90": 3.75,
         "Approach": 3.125, "Brake": 1.875, "Guild15": 15}
STRIKE = rig.FOLDER + "/SK_CrawlerStrike"
ATTACK = rig.FOLDER + "/A_CrawlerStrike"
ROOM = {"Catacombs": "abyss_001_shell", "Grate": "abyss_001_grate",
        "Crawler": "abyss_001_crawler_model"}
MESHES = {key: f"{art.DEST}/{key}/SM_Descent_{key}" for key in ROOM}
AUDIO = art.DEST + "/Audio/" + art.SOUNDS["Abyss"][0]
ASSETS = [BODY, *(f"{KAEL}/A_Kael_{role}" for role in CLIPS),
          STRIKE, ATTACK, *MESHES.values(), AUDIO]
MAPS = [prologue.MAP_PACKAGE] + [
    f"{floor.MAP_FOLDER}/AbyssFloor{i:03d}" for i in range(1, len(campaign.GENERATORS))
] + [floor.MAP_FOLDER + "/" + name for name in (*abyss.PACKAGES, *chapters.PACKAGES)]
MAGIC = bytes.fromhex("c1832a9e")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sources():
    """Solo sorgenti pubblici usati dalla ricetta. Nessun GLB di Kael."""
    info = art.verify()
    crawler = rig.verify_rig()
    plan, cells, gate = floor.read_layout()
    require(floor.center(plan["encounter"], plan["cell_cm"]) == (1500, 500)
            and (5, 2) in cells and gate == (10, 2), "Pianta della prova cambiata")
    sound = info["sounds"]["Abyss"]
    with wave.open(str(art.SOURCE / sound["file"])) as audio:
        pcm = array("h", audio.readframes(audio.getnframes()))
    if sys.byteorder != "little":
        pcm.byteswap()
    peak = max(abs(min(pcm)), abs(max(pcm)))
    require(peak > 0 and peak == sound["peak_sample"], "PCM dell'Abisso muto o picco discordante")
    return dict(celle=len(cells), ossa=len(crawler["joints"]), impatto_s=crawler["impact_seconds"],
                durata_s=crawler["end_seconds"], picco_pcm=peak, audio_s=sound["frames"] / 48000,
                materiali_con_normali={key: info["meshes"][key]["mapped"] for key in ROOM})


def disk_path(project, package, suffix):
    # Le destinazioni provengono solo dalle costanti della ricetta, mai dal manifesto.
    return project / "Content" / (package.removeprefix("/Game/") + suffix)


def fingerprint(path):
    digest = sha256()
    with path.open("rb") as stream:
        require(stream.read(4) == MAGIC, f"Intestazione Unreal assente in {path.name}")
        digest.update(MAGIC)
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        size = stream.tell()
    require(size >= 32, f"Intestazione troncata in {path.name}")
    return size, digest.hexdigest()


def packages(project):
    raw = (project / "Saved/EidolonAuthoredMaps.json").read_bytes()
    data = json.loads(raw, object_pairs_hook=unique_keys)
    require(isinstance(data, dict) and data.get("startup_map") == MAPS[0]
            and data.get("maps") == MAPS and len(MAPS) == 224, "Elenco mappe o avvio errato")
    rows = data.get("map_files")
    require(isinstance(rows, list) and len(rows) == len(MAPS), "Impronte delle mappe mancanti")
    require(data.get("crawler_rig") is True, "Nessuna richiesta di rig dello Strisciante")
    for package, row in zip(MAPS, rows):
        require(isinstance(row, dict) and row.get("package") == package
                and type(row.get("bytes")) is int, f"Voce incoerente {package}")
        result = fingerprint(disk_path(project, package, ".umap"))
        require(result == (row["bytes"], row.get("sha256")), f"Dimensione o SHA-256 errato {package}")
    # L'indice mappe non certifica questi digest. Sono misure locali per il confronto.
    measured = {}
    errors = []
    for package in ASSETS:
        try:
            size, digest = fingerprint(disk_path(project, package, ".uasset"))
            measured[package] = dict(bytes=size, sha256=digest)
        except (ValueError, OSError) as exc:
            errors.append(f"{package} ({exc})")
    require(not errors, "Pacchetti mancanti o illeggibili " + ", ".join(errors))
    return dict(indice_sha256=sha256(raw).hexdigest(), mappe_verificate=len(rows),
                impronte_locali=measured, riferimenti_UE="NON VERIFICATI SU DISCO")


def asset(ue, package, kind, source_sha=None):
    value = ue.EditorAssetLibrary.load_asset(package)
    require(isinstance(value, kind) and value.get_path_name() == package + "." + package.split("/")[-1],
            f"Oggetto assente, di tipo errato o reindirizzato {package}")
    if source_sha:
        require(ue.EditorAssetLibrary.get_metadata_tag(value, "EidolonSourceSHA") == source_sha,
                f"Origine incoerente {package}")
    return value


def materials(ue, mesh, animated):
    slots = mesh.get_editor_property("materials" if animated else "static_materials")
    require(len(slots), f"Nessun materiale su {mesh.get_name()}")
    names = []
    for index, slot in enumerate(slots):
        mat = slot.get_editor_property("material_interface")
        label = f"{mesh.get_name()} sezione {index}"
        require(mat is not None, f"Materiale assente {label}")
        names.append(mat.get_path_name())
        seen = set()
        while mat:
            path = mat.get_path_name()
            require(path not in seen and mat.get_name() not in ("DefaultMaterial", "WorldGridMaterial")
                    and not path.startswith("/Engine/EngineMaterials/Default"), f"Ripiego materiale {label} {path}")
            if isinstance(mat, ue.Material):
                break
            seen.add(path)
            mat = mat.get_editor_property("parent")
        require(mat is not None, f"Padre materiale mancante {label}")
        if animated:
            require(mat.get_editor_property("used_with_skeletal_mesh"),
                    f"Materiale privo del flag scheletrico {label} {mat.get_path_name()}")
    return names


def check_rig(ue, model, clips, source_sha=None):
    mesh = asset(ue, model, ue.SkeletalMesh, source_sha)
    skeleton = mesh.get_editor_property("skeleton")
    require(skeleton is not None, f"Scheletro assente {model}")
    durations = {}
    for package, expected in clips.items():
        clip = asset(ue, package, ue.AnimSequence, source_sha)
        length = clip.get_play_length()
        require(clip.get_editor_property("skeleton") == skeleton, f"Scheletro diverso {package}")
        tolerance = .01 if package == ATTACK else .045
        require(abs(length - expected) <= tolerance, f"Durata anomala {package} {length}")
        durations[clip.get_name()] = round(length, 5)
    names = materials(ue, mesh, True)
    extent = mesh.get_bounds().box_extent
    if model == BODY:
        require(170 < 2 * extent.z < 195, f"Altezza Kael {2 * extent.z}")
        require(len(names) == len(set(names)) == 17 and all(p.startswith(KAEL + "/") for p in names),
                "Kael richiede 17 materiali propri distinti")
    return dict(scheletro=skeleton.get_path_name(), clip_s=durations, materiali=names,
                dimensioni_cm=[2 * extent.x, 2 * extent.y, 2 * extent.z])


def vector(v):
    return v.x, v.y, v.z


def inspect_room(ue, project, manifest):
    package = floor.MAP_PACKAGE
    world = ue.EditorLoadingAndSavingUtils.load_map(disk_path(project, package, ".umap").as_posix())
    require(world and world.get_path_name().split(".")[0] == package, "Piano non caricato")
    settings = ue.GameplayStatics.get_actor_of_class(world, ue.WorldSettings)
    mode = settings.get_editor_property("default_game_mode") if settings else None
    require(mode and mode.get_path_name() == floor.MODE_CLASS, "GameMode della sala errato")
    pawn = ue.get_default_object(mode).get_editor_property("default_pawn_class")
    require(pawn and pawn.get_path_name() == "/Script/Eidolon.EidolonCharacter", "Pawn predefinito errato")
    tags = {}
    for actor in ue.GameplayStatics.get_all_actors_of_class(world, ue.Actor):
        for tag in actor.get_editor_property("tags"):
            tags.setdefault(str(tag).casefold(), []).append(actor)

    def tagged(tag, kind, point):
        found = tags.get(tag, [])
        require(len(found) == 1 and isinstance(found[0], kind), f"Attore assente o ambiguo {tag}")
        obj = found[0]
        require(not obj.get_editor_property("is_editor_only_actor")
                and math.dist(vector(obj.get_actor_location()), point) < 1, f"Posa o disponibilità {tag}")
        return obj

    anchors = {"abyss_001_entry": (100, 500, 100), "checkpoint_abyss_001": (500, 500, 0),
               "abyss_001_crawler_01": (1500, 500, 0), "abyss_001_crawler_02": (1700, 700, 0),
               "abyss_001_riven": (700, 500, 110), "first_anomaly": (2500, 500, 100),
               "surface_exit": (3100, 500, 100)}
    for tag, point in anchors.items():
        tagged(tag, ue.TargetPoint, point)
    tagged("abyss_001_player_start", ue.PlayerStart, (100, 500, 110))
    tagged("abyss_001_combat_gate", ue.StaticMeshActor, (2000, 500, 120))
    result = dict(mappa=package, modalita=mode.get_path_name(), pawn=pawn.get_path_name())
    for name, tag in ROOM.items():
        hidden = name == "Crawler"
        obj = tagged(tag, ue.StaticMeshActor, (0, 0, -500) if hidden else (2000, 500, 0))
        component = obj.static_mesh_component
        model = asset(ue, MESHES[name], ue.StaticMesh, manifest["meshes"][name]["sha256"])
        require(component.get_editor_property("static_mesh") == model, f"Riferimento errato {tag}")
        require(bool(obj.get_editor_property("hidden")) == hidden, f"Visibilità errata {tag}")
        slots = materials(ue, model, False)
        actual = [component.get_material(i) for i in range(component.get_num_materials())]
        require([m.get_path_name() if m else None for m in actual] == slots,
                f"Materiale sovrascritto o assente nella sala {tag}")
        result[name] = dict(materiali=slots, scala=vector(obj.get_actor_scale3d()))
    return result


def inspect_audio(ue, info):
    sound = asset(ue, AUDIO, ue.SoundWave, info["sounds"]["Abyss"]["sha256"])
    duration = sound.get_editor_property("duration")
    require(abs(duration - 12) <= .05 and sound.get_editor_property("looping"),
            "Ambiente dell'Abisso con durata o ripetizione errata")
    require(sound.get_editor_property("volume") > 0, "Volume nullo nel pacchetto della sala")
    return dict(durata_s=duration, loop=True, volume=sound.get_editor_property("volume"), ascolto="NON ESEGUITO")


def inspect_strike(ue, crawler, room):
    strike = check_rig(ue, STRIKE, {ATTACK: crawler["end_seconds"]}, crawler["sha256"])
    if room:
        size = [x * abs(scale) for x, scale in zip(strike["dimensioni_cm"], room["Crawler"]["scala"])]
        require(60 <= size[2] <= 78 and 105 <= max(size) <= 135, f"Ingombro Strisciante {size}")
        strike["ingombro_cm"] = size
    skeleton = ue.EditorAssetLibrary.load_asset(STRIKE).get_editor_property("skeleton")
    pose = ue.AnimPoseExtensions.get_reference_pose(skeleton)
    bones = {str(b) for b in ue.AnimPoseExtensions.get_bone_names(pose)}
    require(set(crawler["joints"]) <= bones, f"Ossa assenti {sorted(set(crawler['joints']) - bones)}")
    return dict(strike, ossa=len(bones))


def inspect_ue(ue, project):
    """Solo commandlet separato. Legge proprietà serializzate, mai PlayAnimation."""
    version = ue.SystemLibrary.get_engine_version()
    require(version.startswith("5.9."), f"Versione inattesa {version}")
    require(re.search(r"(?i)(?:^|\s)-run=pythonscript(?:\s|$)", ue.SystemLibrary.get_command_line()),
            "Usare un commandlet Python dedicato, mai l'editor interattivo")
    ue.log("EIDOLON_RISORSE UE " + version)
    info = art.verify()
    crawler = rig.verify_rig()
    failures = []

    def stage(name, read, *args):
        # L'assenza del corpo, ad esempio, non deve impedire la diagnosi della sala.
        try:
            result = read(ue, *args)
            ue.log("EIDOLON_RISORSE " + name + " " + json.dumps(result, allow_nan=False))
            return result
        except Exception as exc:
            failures.append(name)
            ue.log_error(f"EIDOLON_RISORSE {name} {type(exc).__name__} {exc}")

    stage("KAEL", check_rig, BODY, {f"{KAEL}/A_Kael_{r}": d for r, d in CLIPS.items()})
    stage("AUDIO", inspect_audio, info)
    room = stage("SALA", inspect_room, project, info)
    stage("STRISCIANTE", inspect_strike, crawler, room)
    require(not failures, "Riferimenti non convalidati " + ", ".join(failures))
    ue.log("EIDOLON_RISORSE RIFERIMENTI_OK riproduzione=NON_ESEGUITA resa=NON_VERIFICATA")


def reference(t, side):
    """Centro XY, orientamento e velocità della traiettoria MOV15, in cm e gradi."""
    v = 87.2
    if t < 5:
        u = max(0, t - 3)
        return 1100 + v * u**2 / 4, 500, 0, v * u / 2
    if t < 9:
        return 1100 + v * (t - 4), 500, 0, v
    angle = min(90, 30 * (t - 9))
    radius = v * 6 / math.pi
    brake = min(1, max(0, t - 12))
    x = 1100 + v * 5 + radius * math.sin(math.radians(angle))
    dy = radius * (1 - math.cos(math.radians(angle))) + v * (brake - brake**2 / 2)
    return x, 500 + side * dy, side * angle, v * (1 - brake)


def _timed_samples(lines):
    """Accetta un JSONL puro o i soli campioni marcati di un registro UE."""
    mode = None
    before_actor_tick = False
    started = False
    for index, line in enumerate(lines, 1):
        if not line.strip():
            continue
        _, marker, payload = line.partition("EIDOLON_MOV15 ")
        if mode is None:
            mode = "jsonl" if line.lstrip().startswith("{") else "ue"
        if mode == "ue" and not marker:
            if re.fullmatch(r"(?:\[[\d.:-]+\]\[\s*\d+\])?LogTemp: Display: "
                            r"PD_DRIVER mode=assisted route=(?:Movimento|Minuto) pad_buttons=[01]",
                            line.strip()):
                require(not started and not before_actor_tick, "PD_DRIVER duplicato o tardivo")
                before_actor_tick = True
            continue
        try:
            row = json.loads(payload if marker else line, object_pairs_hook=unique_keys)
        except ValueError as exc:
            raise ValueError(f"MOV15 JSON alla riga {index} ({exc})") from exc
        require(isinstance(row, dict), f"MOV15 riga {index} non è un oggetto")
        started = True
        yield row, before_actor_tick


def samples(lines):
    for row, _ in _timed_samples(lines):
        yield row


def movement(lines):
    timed = list(_timed_samples(lines))
    rows = [row for row, _ in timed]
    require(rows, "Nessun campione MOV15")
    before_actor_tick = timed[0][1]
    numeric = "t x y z yaw speed cx cy cz cyaw pitch fov pos".split()
    if "wall" in rows[0]:
        numeric.append("wall")
    resolution = rows[0].get("w"), rows[0].get("h")
    if resolution != (None, None):
        require(all(type(n) is int and n > 0 for n in resolution), "Risoluzione non valida")
    for r in rows:
        for key in numeric:
            require(type(r.get(key)) in (int, float) and math.isfinite(r[key]), f"Numero MOV15 errato {key}")
        require(type(r.get("frame")) is int and r["frame"] >= 0, "Fotogramma mancante o errato")
        for key, expected in (("kael", 1), ("cube", 0), ("aggro", 0)):
            require(type(r.get(key)) in (bool, int) and r[key] == expected, f"{key} al frame {r['frame']}")
        require(("wall" in r) == ("wall" in numeric) and (r.get("w"), r.get("h")) == resolution,
                "Dati facoltativi incoerenti")
    first, last = rows[0], rows[-1]
    require(0 <= first["t"] <= .15 and 14.9 <= last["t"] <= 15.25, "Ripresa incompleta o più finestre")
    require(math.hypot(first["x"] - 1100, first["y"] - 500) <= 10, "Partenza diversa da (1100,500)")
    side = 1 if last["y"] > 500 else -1
    distances, errors, gaps, rates = [], [], [], []
    longest_idle_drift = 0.
    previous = None
    # Verifica l'avanzamento del lettore anche da fermo. Nessuna deduzione sulle ossa.
    advances = [0., 0., 0.]
    loops = 0
    for r in rows:
        t = r["t"]
        here = f"t={t:.3f} frame={r['frame']}"
        x, y, yaw, speed = reference(t, side)
        error = math.hypot(r["x"] - x, r["y"] - y)
        errors.append(error)
        require(error <= 35 and 88 <= r["z"] <= 110, f"Fuori traiettoria {here} scarto={error:.2f} cm")
        require(abs((r["yaw"] - yaw + 180) % 360 - 180) <= 18, f"Direzione errata {here}")
        require(0 <= r["speed"] <= 110 and abs(r["speed"] - speed) <= 18, f"Velocità errata {here}")
        if t < 2.9 or t > 13.2:
            require(r["speed"] <= 5, f"Riposo non stabile {here}")
            anchor = first if t < 2.9 else last
            drift = math.hypot(anchor["x"] - r["x"], anchor["y"] - r["y"])
            longest_idle_drift = max(longest_idle_drift, drift)
            require(drift <= 5, f"Deriva della capsula a riposo {here}")
        if 5.2 <= t < 8.9:
            rates.append(r["speed"])
        clip = r.get("clip")
        require(clip in ("A_Kael_Idle", "A_Kael_Walk"), f"Clip inattesa {here}")
        role = clip.removeprefix("A_Kael_")
        require(0 <= r["pos"] <= CLIPS[role] + .05, f"Tempo clip errato {here}")
        if t < 3 or t > 13.2:
            require(clip == "A_Kael_Idle", f"Idle assente {here}")
        if 3.4 <= t <= 12.75:
            require(clip == "A_Kael_Walk", f"Walk assente {here}")
        distance = math.dist((r["cx"], r["cy"], r["cz"]), (r["x"], r["y"], r["z"]))
        require(1 < distance <= 390 and 0 < r["fov"] < 180 and abs(r["fov"] - first["fov"]) <= 2,
                f"Camera o FOV anomalo {here}")
        azimuth = math.degrees(math.atan2(r["y"] - r["cy"], r["x"] - r["cx"]))
        require(abs((azimuth - r["cyaw"] + 180) % 360 - 180) <= r["fov"] / 2
                and abs((r["pitch"] + 180) % 360 - 180) < 90, f"Vista fuori direzione {here}")
        distances.append(distance)
        if previous is not None:
            dt = t - previous["t"]
            require(0 < dt <= .25 and r["frame"] > previous["frame"], f"Interruzione MOV15 {here}")
            # PrimaDiscesaQA incrementa Time con il nuovo Dt in OnWorldPreActorTick.
            # Posizione e clip sono il risultato del tick già concluso. Al primo
            # passo, ancora in riposo, non abbiamo un intervallo precedente.
            if before_actor_tick:
                require(r["frame"] == previous["frame"] + 1, f"Interruzione MOV15 {here}")
            applied_dt = gaps[-1] if before_actor_tick and gaps else dt
            gaps.append(dt)
            if "wall" in r:
                require(0 < r["wall"] - previous["wall"] <= .4, f"Salto del tempo reale {here}")
            step = math.hypot(r["x"] - previous["x"], r["y"] - previous["y"])
            require(step <= 110 * applied_dt + 3, f"Salto di posizione {here}")
            if clip == previous["clip"]:
                change = r["pos"] - previous["pos"]
                phase = 0 if t < 3 else 1 if 5.1 <= t < 9 else 2 if t > 13.2 else None
                if phase is not None:
                    if change < -.5:
                        if phase == 1:
                            loops += 1
                        # Sulla copia Fit di riferimento la durata comprende un campione a 24 Hz.
                        change += CLIPS[role] + 1 / 24
                    require(-.06 <= change <= 2 * applied_dt + .08, f"Salto nella clip {here}")
                    advances[phase] += change
        previous = r
    require(all(v >= limit for v, limit in zip(advances, (2., 2.75, 1.))),
            f"Avanzamento insufficiente Idle/Walk/Idle {advances}")
    require(loops >= 2, "Meno di due cicli di cammino rilevati")
    require(abs(sum(rates) / len(rates) - 87.2) <= 6, "Velocità media in cammino fuori tolleranza")
    require(math.hypot(last["cx"] - first["cx"], last["cy"] - first["cy"]) > 80, "Vista fissa")
    if "wall" in last:
        require(abs(last["wall"] - first["wall"] - 15) <= 1, "Durata reale diversa da 15 s")
    return dict(campioni=len(rows), secondi=last["t"] - first["t"], intervallo_max_s=max(gaps),
                tempo_reale_s=last["wall"] - first["wall"] if "wall" in last else None,
                scarto_max_cm=max(errors), deriva_riposo_cm=longest_idle_drift,
                svolta_gradi=(last["yaw"] - first["yaw"] + 180) % 360 - 180,
                arrivo_xy=[last["x"], last["y"]],
                camera_cm=[min(distances), max(distances)], fov=first["fov"], risoluzione=resolution,
                velocita_cm_s=sum(rates) / len(rates), cicli_walk=loops,
                fotogrammi_e_appoggi="NON VERIFICATI")


def runtime(lines):
    """Legge soltanto segnali disponibili nel gioco, senza attribuirli alle pose di prova."""
    bodies = bindings = views = commands = 0
    muted = False
    times = []
    for line in lines:
        if "Command Line:" in line:
            commands += 1
            require(commands == 1, "Più sessioni nello stesso registro")
            muted |= bool(re.search(r"(?i)\s-(?:nosound|noaudio)(?:\s|$)", line))
            require(not re.search(r"(?i)\s-Eidolon(?:PrototypeBody|ProvaKael|FotoKael)(?:\s|$)", line),
                    "Prova di pose o prototipo, separare dalla partita")
        require(not any(term in line for term in ("discard rig test", "keeping static mesh",
                    "[KAEL] Clip non disponibile", "[KAEL] Posa immobile", "[KAEL] Riproduzione interrotta",
                    "AbyssFloor001 is missing a unique native encounter binding", "Fatal error:")),
                "Errore di caricamento, rig o ripiego rilevato")
        if KAEL in line or art.DEST in line:
            require(not re.search(r"missing usage flag|failed to compile|default material will be used|"
                                  r"failed to load|couldn't find file|failed to find object", line, re.I),
                    "Dipendenza mancante o materiale di riserva")
        if "[KAEL] Corpo attivo " in line:
            require(line.rstrip().endswith(f"{BODY}.SK_Kael, 8 clip"), "Corpo o numero di clip errato")
            bodies += 1
        if "EIDOLON Crawler rig bound " in line:
            require(bodies > 0, "Strisciante senza conferma del corpo")
            bindings += 1
        if "EIDOLON_VIEW " in line:
            fields = dict(re.findall(r"(\w+)=([^\s]+)", line.partition("EIDOLON_VIEW ")[2]))
            require(bindings > 0 and fields.get("rig") == "1", "Strisciante senza rig attivo")
            require(int(fields["w"]) > 0 and int(fields["h"]) > 0, "Vista senza risoluzione")
            elapsed, pos = float(fields["t"]), float(fields["clip"])
            require(0 <= elapsed < math.inf and 0 <= pos <= 1.801, "Tempo o posizione colpo errata")
            times.append(pos)
            views += 1
    require(bodies and bindings, "Manca la conferma in gioco di Kael o del rig dello Strisciante")
    return dict(corpi_attivati=bodies, rig_collegati=bindings, viste=views,
                tempo_calcolato_colpo_s=[min(times), max(times)] if times else None,
                audio="MUTO DA RIGA DI COMANDO" if muted else "ASCOLTO NON VERIFICATO",
                posa_e_resa="NON VERIFICATE", movimento_15s="RICHIEDE MOV15")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sorgenti", action="store_true")
    parser.add_argument("--progetto", type=Path)
    parser.add_argument("--movimento", type=Path)
    parser.add_argument("--registro", type=Path)
    args = parser.parse_args()
    if not any(vars(args).values()):
        parser.error("Selezionare almeno una verifica")
    failed = False
    for name, run in (("sorgenti", sources), ("progetto", packages), ("movimento", movement), ("registro", runtime)):
        arg = getattr(args, name)
        if not arg:
            continue
        try:
            if name == "sorgenti":
                result = run()
            elif name == "progetto":
                result = run(arg)
            else:
                with arg.open(encoding="utf-8-sig") as file:
                    result = run(file)
            print(json.dumps({name: result}, allow_nan=False))
        except (OSError, KeyError, TypeError, ValueError, RuntimeError, OverflowError, wave.Error) as exc:
            failed = True
            print(json.dumps({name: {"errore": str(exc)}}), file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    try:
        import unreal
    except ModuleNotFoundError:
        raise SystemExit(main())
    else:
        directory = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
        inspect_ue(unreal, Path(directory))
