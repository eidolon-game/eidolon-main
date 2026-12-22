"""AbyssFloor001, geometria e luci. Python -B scripts/qa_win64/sala.py.

Con EIDOLON_QA_SALA=1 solo in un nuovo commandlet -run=pythonscript.
Lo script può risiedere in una copia separata. Dopo il confronto delle
sorgenti carica la mappa del progetto aperto senza salvarla né avviare il gioco.
"""
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import sys
from types import SimpleNamespace
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
with patch.object(sys, "path", [str(ROOT / "scripts"), str(ROOT / "tests"), *sys.path]):
    import create_first_descent_floor as floor
    from test_first_descent_walk import walk

GATE = "abyss_001_combat_gate"
START = (1100, 500)
RADIUS, HALF_HEIGHT, JUMP = 42, 96, 500
ART = floor.first_descent_art
INPUTS = (
    "scripts/create_first_descent_floor.py", "scripts/first_descent_art.py",
    "scripts/first_descent_rig.py", "scripts/import_mine_borer.py",
    "Content/Eidolon/Data/Dungeons/abyss_001_authored.json",
    "ContentSource/FirstDescent/manifest.json",
    "ContentSource/FirstDescentRig/rig.json", "ContentSource/FirstDescentRig/SK_CrawlerStrike.glb",
    *(f"ContentSource/FirstDescent/SM_Descent_{name}.glb" for name in sorted(ART.MESHES)),
    *(f"ContentSource/FirstDescent/{cue}.wav" for cue, _ in sorted(ART.SOUNDS.values())),
)
POINTS = {
    "abyss_001_entry": (100, 500, 100), "abyss_001_player_start": (100, 500, 110),
    "checkpoint_abyss_001": (500, 500, 0), "abyss_001_crawler_01": (1500, 500, 0),
    "abyss_001_crawler_02": (1700, 700, 0), "first_anomaly": (2500, 500, 100),
    "surface_exit": (3100, 500, 100),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def reference():
    """Intercetta le chiamate del generatore in memoria, senza passargli Unreal."""
    scene = {}
    meshes = json.loads((ROOT / "ContentSource/FirstDescent/manifest.json").read_bytes())["meshes"]

    def spawn(kind, label, position):
        require(label not in scene, f"Etichetta duplicata {label}")
        row = scene[label] = dict(kind=kind, position=position)
        actor = Mock()
        if kind == "PointLight":
            light = actor.get_component_by_class.return_value
            light.set_editor_property.side_effect = row.__setitem__
            light.set_mobility.side_effect = lambda value: row.update(mobility=value)
        return actor

    def box(label, position, dimensions, movable=False):
        actor = spawn("StaticMeshActor", label, position)
        scene[label].update(size=dimensions, mobility="MOVABLE" if movable else "STATIC",
                            profile="BlockAllDynamic" if movable else "BlockAll")
        return actor

    def place(spawn_actor, name, tag, location, heading=0, hidden=False):
        spawn_actor("StaticMeshActor", tag, location)
        entry = meshes[name]
        scene[tag].update(profile="NoCollision", sha256=entry["sha256"],
                          package=f"{ART.DEST}/{name}/{Path(entry['file']).stem}")

    fake = SimpleNamespace(TargetPoint="TargetPoint", PlayerStart="PlayerStart",
                           PointLight="PointLight", PointLightComponent=None,
                           ComponentMobility=SimpleNamespace(MOVABLE="MOVABLE"),
                           EditorAssetLibrary=SimpleNamespace(does_asset_exist=lambda _: False),
                           log=lambda _: None)
    with patch.object(floor, "create_graybox", return_value=(Mock(), None, spawn, box)), \
            patch.object(floor.first_descent_art, "prepare", return_value=place), \
            patch.object(floor.first_descent_rig, "import_rig"):
        floor.build_map(fake, *floor.read_layout())
    return scene


def check(scene):
    layout, cells, _ = floor.read_layout()
    required = set(POINTS) | {GATE, "gate_header", "gate_jamb_-1", "gate_jamb_1"}
    required.update("light_" + name for name in floor.ANCHORS)
    required.update(f"{side}_{x:02}_{y:02}" for side in ("floor", "ceiling") for x, y in cells)
    require(required <= scene.keys(), f"Elementi mancanti {sorted(required - scene.keys())}")
    for label, point in POINTS.items():
        require(scene[label]["position"] == point, f"Posizione inattesa {label}")
    require(scene[GATE]["position"] == (2000, 500, 120) and
            scene[GATE]["size"] == (25, 150, 240) and scene[GATE]["mobility"] == "MOVABLE" and
            scene[GATE]["profile"] == "BlockAllDynamic",
            "Cancello fuori posizione, ridimensionato o fisso")
    for sign in (-1, 1):
        jamb = scene[f"gate_jamb_{sign}"]
        require(jamb["position"] == (2000, 500 + sign*87.5, 150) and
                jamb["size"] == (25, 25, 300), "Larghezza del varco alterata")
    for x, y in cells:
        for kind in ("floor", "ceiling"):
            tag = f"{kind}_{x:02}_{y:02}"
            row = scene[tag]
            sx, sy, sz = row["size"]
            face = -sz/2 if kind == "floor" else 300 + sz/2
            require((sx, sy) == (200, 200) and sz > 0 and
                    row["position"] == (*floor.center((x, y), 200), face),
                    f"Discontinuità {tag}")
    header = scene["gate_header"]
    require(header["position"] == (2000, 500, 270) and header["size"] == (25, 150, 60),
            "Architrave fuori quota")
    lights = {}
    for anchor in floor.ANCHORS:
        tag = "light_" + anchor
        row = lights[anchor] = scene[tag]
        target = (*floor.center(layout[anchor], layout["cell_cm"]), HALF_HEIGHT)
        require(row["kind"] == "PointLight" and row["mobility"] == "MOVABLE"
                and row["use_temperature"] is True and 0 < row["intensity"] < math.inf
                and 0 < row["position"][2] < 300
                and math.dist(row["position"], target) < row["attenuation_radius"] < math.inf
                and 0 < row["temperature"] < math.inf, f"Luce inattiva o fuori portata {tag}")
    # Il raggio è un limite geometrico. Non tiene conto di ombre ed esposizione.
    samples = {"qa": START, "primo": (1500, 500), "oltre": (2100, 500)}
    coverage = {label: [name for name, light in lights.items()
                        if math.dist(light["position"], (*xy, HALF_HEIGHT)) < light["attenuation_radius"]]
                for label, xy in samples.items()}
    require(lights["encounter"]["temperature"] < lights["anomaly"]["temperature"] and
            "encounter" in coverage["qa"] and "anomaly" in coverage["oltre"],
            "Luce dell'incontro fuori portata o contrasto caldo/freddo perso")

    boxes = {k: (v["position"], v["size"]) for k, v in scene.items() if "size" in v}
    door = boxes.pop(GATE)
    for closed in (True, False):
        volumes = [*boxes.values(), door] if closed else boxes.values()
        reached = walk(POINTS["abyss_001_entry"][:2], (-100, 3300, -100, 1500),
                       volumes, radius=RADIUS, height=2*HALF_HEIGHT)
        require((1700, 700) in reached and all((x, 500) in reached for x in range(100, 1901, 10)),
                "Avvicinamento bloccato")
        require(all(((x, 500) in reached) == (not closed) for x in (2000, 2100, 2500, 3100)),
                "Cancello aggirabile" if closed else "Uscita bloccata")
        require(all((x//200, y//200) in cells for x, y in reached), "Passaggio verso celle senza suolo")
    return dict(celle=len(cells), volumi=len(boxes)+1, luci=len(lights), luci_nel_raggio_z96=coverage,
                inizio_qa_cm=START, direzione="+X", spawn_normali_in_sequenza=2,
                passaggio_statico="fino allo scontro a cancello chiuso, fino all'uscita a cancello aperto",
                margine_laterale_cm=150/2-RADIUS, spazio_salto_cm=[300-2*HALF_HEIGHT, 240-2*HALF_HEIGHT],
                salita_ideale_se_g_980_cm=round(JUMP**2/(2*980), 2),
                da_misurare="gravità, contatti, luce resa, percorso QA 15 s, scontro e apertura in gioco")


def xyz(vector):
    return vector.x, vector.y, vector.z


def inspect_world(ue, world, scene):
    """Controlla il mondo caricato e tutte le classi, incluse duplicazioni dei tag."""
    require(world and world.get_path_name().split(".", 1)[0].casefold() == floor.MAP_PACKAGE.casefold(),
            "Mappa errata")
    settings = ue.GameplayStatics.get_actor_of_class(world, ue.WorldSettings)
    mode = settings and settings.get_editor_property("default_game_mode")
    require(mode and mode.get_path_name().casefold() == floor.MODE_CLASS.casefold(), "GameMode errato")
    seen = set()
    for actor in ue.GameplayStatics.get_all_actors_of_class(world, ue.Actor):
        tags = [str(tag).casefold() for tag in actor.get_editor_property("tags")]
        keys = [tag for tag in tags if tag in scene]
        if not keys:
            require(not isinstance(actor, (ue.StaticMeshActor, ue.PointLight, ue.PlayerStart)),
                    f"Attore inatteso {actor.get_name()}")
            continue
        tag = keys[0]
        require(len(keys) == 1 and tag not in seen, f"Tag duplicato {tag}")
        seen.add(tag)
        row = scene[tag]
        require(isinstance(actor, getattr(ue, row["kind"])) and
                not actor.get_editor_property("is_editor_only_actor"), f"Tipo o ambito errato {tag}")
        require(math.dist(xyz(actor.get_actor_location()), row["position"]) <= .05, f"Posizione {tag}")
        if row["kind"] == "PointLight":
            component = actor.get_component_by_class(ue.PointLightComponent)
            require(component and component.get_editor_property("visible") and
                    not actor.get_editor_property("hidden"), f"Luce nascosta {tag}")
            for key in ("use_temperature", "intensity", "temperature", "attenuation_radius"):
                require(component.get_editor_property(key) == row[key], f"{tag} {key}")
        elif "profile" in row:
            component = actor.static_mesh_component
            mesh = component.get_editor_property("static_mesh")
            require(mesh and str(component.get_collision_profile_name()).casefold() == row["profile"].casefold(),
                    f"Mesh o collisione {tag}")
            if "size" in row:
                require(actor.get_actor_enable_collision() and
                        mesh.get_path_name().casefold() == "/engine/basicshapes/cube.cube", f"Blocco inattivo {tag}")
                origin, extent = actor.get_actor_bounds(False)
                require(math.dist(xyz(origin), row["position"]) <= .05 and
                        math.dist(tuple(2*v for v in xyz(extent)), row["size"]) <= .05,
                        f"Ingombro {tag}")
            else:
                require(mesh.get_path_name().split(".", 1)[0].casefold() == row["package"].casefold(),
                        f"Pacchetto inatteso {tag}")
                origin = ue.EditorAssetLibrary.get_metadata_tag(mesh, "EidolonSourceSHA")
                require(str(origin).casefold() == row["sha256"], f"Provenienza mesh {tag}")
        if "mobility" in row:
            require(component.get_editor_property("mobility") == getattr(ue.ComponentMobility, row["mobility"]),
                    f"Mobilità {tag}")
    require(seen == scene.keys(), f"Attori mancanti {sorted(scene.keys() - seen)}")
    return len(seen)


def check_native(root):
    source = root / "Source/Eidolon"
    player = (source / "EidolonCharacter.cpp").read_text(encoding="utf-8")
    mode = (source / "EidolonAbyssFloorGameMode.h").read_text(encoding="utf-8")
    require(re.search(r"InitCapsuleSize\(\s*42\.f,\s*96\.f\)", player) and
            re.search(r"JumpZVelocity\s*=\s*500\.f;", player) and
            re.search(r"CrawlerCount\s*=\s*2;", mode), "Ricontrollare capsula, salto e incontro normale")


def digest(path):
    require(path.is_file() and path.stat().st_size, f"File assente o vuoto {path.name}")
    result = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(256 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def inspect_project(ue, scene):
    require(re.search(r"(?:^|\s)-run=pythonscript(?:\s|$)", ue.SystemLibrary.get_command_line(), re.I),
            "Serve un commandlet Python dedicato")
    directory = ue.Paths.project_dir()
    require(directory, "Progetto UE sconosciuto")
    project = Path(ue.Paths.convert_relative_path_to_full(directory))
    require(project.is_absolute(), "Percorso del progetto UE non risolto")
    project = project.resolve()
    inputs = sha256()
    for relative in INPUTS:
        expected = digest(ROOT / relative)
        if project != ROOT:
            require(digest(project / relative) == expected, f"Riferimento divergente {relative}")
        inputs.update(f"{expected}  {relative}\n".encode())
    check_native(project)
    path = project / "Content/Eidolon/Maps/AbyssFloor001.umap"
    map_sha = digest(path)
    world = ue.EditorLoadingAndSavingUtils.load_map(path.as_posix())
    return dict(metodo="mappa", attori=inspect_world(ue, world, scene), mappa_sha256=map_sha,
                riferimenti=len(INPUTS), riferimenti_sha256=inputs.hexdigest())


def main():
    check_native(ROOT)
    scene = reference()
    report = check(scene)
    report.update(mappa=floor.MAP_PACKAGE, metodo="offline")
    inspect_map = os.environ.get("EIDOLON_QA_SALA", "0")
    require(inspect_map in ("0", "1"), "EIDOLON_QA_SALA richiede 0 oppure 1")
    if inspect_map == "1":
        import unreal
        report.update(inspect_project(unreal, scene))
        unreal.log("EIDOLON_SALA " + json.dumps(report, sort_keys=True))
    else:
        print("EIDOLON_SALA " + json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
