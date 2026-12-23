"""Prove sintetiche in memoria. Nessuna apertura di pacchetti locali o avvio di Unreal."""
import ast
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/qa_win64"))
import risorse as qa


class Ricetta(unittest.TestCase):
    def test_sorgenti_pubblici(self):
        result = qa.sources()
        self.assertEqual((result["celle"], result["ossa"], result["audio_s"]), (52, 22, 12))
        self.assertEqual(result["picco_pcm"], 8024)

    def test_contratto_kael_senza_eseguire_importatore(self):
        path = ROOT / "Content/Python/eidolon_kael_import.py"
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        literals = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
                    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                    and n.targets[0].id in ("base", "expected")}
        self.assertEqual(literals, dict(base=qa.KAEL, expected=qa.CLIPS))
        source = (ROOT / "Source/Eidolon/EidolonCharacter.cpp").read_text(encoding="utf-8")
        roles = source.split("Roles[] = {", 1)[1].split("};", 1)[0]
        self.assertEqual([s.split('"')[1] for s in roles.split(",")], list(qa.CLIPS))
        self.assertIn(f'"{qa.KAEL}/"', source)
        self.assertIn("CameraBoom->TargetArmLength = 350.f", source)
        self.assertIn("CameraBoom->SocketOffset = FVector(0.f, 45.f, 60.f)", source)

    def test_riferimenti_sala(self):
        source = (ROOT / "Source/Eidolon/EidolonAbyssFloorGameMode.cpp").read_text(encoding="utf-8")
        for path in (qa.STRIKE, qa.ATTACK, qa.AUDIO):
            self.assertIn(f'"{path}.{path.split("/")[-1]}"', source)
        self.assertIn("SpawnSound2D(this, Sound, 0.4f)", source)
        self.assertIn("CrawlerTemplate.Get()", source)
        self.assertEqual(len(set(qa.ASSETS)), 15)

    def test_editor_interattivo_respinto_prima_del_caricamento(self):
        system = SimpleNamespace(get_engine_version=lambda: "5.9.0", get_command_line=lambda: "-game")
        with self.assertRaisesRegex(ValueError, "commandlet"):
            qa.inspect_ue(SimpleNamespace(SystemLibrary=system), ROOT)


class Pacchetti(unittest.TestCase):
    def setUp(self):
        self.payload = qa.MAGIC + b"X" * 60  # solo sentinella di disco
        self.data = dict(startup_map=qa.MAPS[0], crawler_rig=True, maps=list(qa.MAPS),
                         map_files=[dict(package=p, bytes=64, sha256=sha256(self.payload).hexdigest())
                                    for p in qa.MAPS])
        self.files = {}

    def inspect(self):
        def read(path, mode):
            self.assertEqual(mode, "rb")
            if path.name == "EidolonAuthoredMaps.json":
                return BytesIO(json.dumps(self.data).encode())
            return BytesIO(self.files.get(path.name, self.payload))
        with patch.object(Path, "open", read):
            return qa.packages(Path("fixture"))

    def test_indice_224_e_campione_15(self):
        report = self.inspect()
        self.assertEqual(report["mappe_verificate"], 224)
        self.assertEqual(len(report["impronte_locali"]), 15)
        self.assertIn("NON VERIFICATI", report["riferimenti_UE"])

    def test_dipendenza_mancante_e_troncata(self):
        self.files["A_Kael_Brake.uasset"] = b""
        self.files["SM_Descent_Crawler.uasset"] = qa.MAGIC + b"\x00"
        with self.assertRaisesRegex(ValueError, "A_Kael_Brake.*SM_Descent_Crawler"):
            self.inspect()

    def test_indice_non_autorevole(self):
        for key, bad in (("crawler_rig", 1), ("map_files", []), ("startup_map", qa.MAPS[1]),
                         ("maps", qa.MAPS[:-1] + ["/Game/../Altro"])):
            with self.subTest(key=key), patch.dict(self.data, {key: bad}), self.assertRaises(ValueError):
                self.inspect()

    def test_dimensione_e_impronta(self):
        for key, bad in (("bytes", 64.0), ("bytes", 63), ("sha256", "0" * 64), ("package", qa.MAPS[0])):
            with self.subTest(key=key), patch.dict(self.data["map_files"][1], {key: bad}):
                with self.assertRaisesRegex(ValueError, "AbyssFloor001"):
                    self.inspect()

    def test_audio_e_rig_con_intestazione_errata(self):
        self.files["sfx_amb_abyss_floor_01.uasset"] = b"Not a package"
        self.files["SK_CrawlerStrike.uasset"] = b"version https://git-lfs.github.com/spec/v1"
        with self.assertRaisesRegex(ValueError, "SK_CrawlerStrike.*sfx_amb_abyss_floor_01"):
            self.inspect()


class Object:
    def __init__(self, path="", **properties):
        self.path = path
        self.data = properties

    def get_path_name(self):
        return self.path + "." + self.get_name()

    def get_name(self):
        return self.path.split("/")[-1]

    def get_editor_property(self, key):
        return self.data[key]

    def get_play_length(self):
        return self.data["seconds"]

    def get_bounds(self):
        return SimpleNamespace(box_extent=SimpleNamespace(x=40, y=50, z=89))


class Material(Object):
    pass


class Riferimenti(unittest.TestCase):
    def setUp(self):
        self.material = Material("/Game/Test/Mat", used_with_skeletal_mesh=True)
        self.mesh = Object(qa.STRIKE, skeleton=Object("Scheletro"),
                           materials=[Object(material_interface=self.material)])
        self.anim = Object(qa.ATTACK, seconds=1.8, skeleton=self.mesh.data["skeleton"])
        library = SimpleNamespace(load_asset={qa.STRIKE: self.mesh, qa.ATTACK: self.anim}.get,
                                  get_metadata_tag=lambda obj, key: "origine")
        self.ue = SimpleNamespace(EditorAssetLibrary=library, Material=Material,
                                  SkeletalMesh=Object, AnimSequence=Object)

    def read(self):
        return qa.check_rig(self.ue, qa.STRIKE, {qa.ATTACK: 1.8}, "origine")

    def test_scheletro_comune_e_durata(self):
        self.assertEqual(self.read()["clip_s"], {"A_CrawlerStrike": 1.8})
        for key, value in (("skeleton", Object("Altro")), ("seconds", 1.75), ("seconds", math.nan)):
            with self.subTest(key=key), patch.dict(self.anim.data, {key: value}), self.assertRaises(ValueError):
                self.read()

    def test_rinvio_e_provenienza(self):
        with patch.object(self.anim, "path", "/Game/Altro"), self.assertRaisesRegex(ValueError, "reindirizzato"):
            self.read()
        with self.assertRaisesRegex(ValueError, "Origine"):
            qa.asset(self.ue, qa.STRIKE, Object, "altra")

    def test_materiale_mancante_di_riserva_o_senza_flag(self):
        for m in (None, Material("/Engine/EngineMaterials/WorldGridMaterial"),
                  Object(parent=Material("/Game/Test/Padre", used_with_skeletal_mesh=False))):
            self.mesh.data["materials"][0].data["material_interface"] = m
            with self.subTest(m=m), self.assertRaises(ValueError):
                self.read()

    def test_audio_durata_ripetizione_e_volume(self):
        sound = Object(qa.AUDIO, duration=12, looping=True, volume=1)
        info = {"sounds": {"Abyss": {"sha256": "origine"}}}
        self.ue.SoundWave = Object
        self.ue.EditorAssetLibrary.load_asset = lambda package: sound
        self.assertEqual(qa.inspect_audio(self.ue, info)["ascolto"], "NON ESEGUITO")
        for key, value in (("duration", 11.5), ("looping", False), ("volume", 0)):
            with self.subTest(key=key), patch.dict(sound.data, {key: value}), self.assertRaises(ValueError):
                qa.inspect_audio(self.ue, info)

    def test_ossa_e_scala_dal_modello_statico(self):
        self.mesh.get_bounds = lambda: SimpleNamespace(box_extent=SimpleNamespace(x=58, y=46, z=33))
        pose = SimpleNamespace(get_reference_pose=lambda skeleton: skeleton,
                               get_bone_names=lambda skeleton: ["jaw_1", "head", "jaw_-1"])
        self.ue.AnimPoseExtensions = pose
        crawler = dict(end_seconds=1.8, sha256="origine", joints=["head", "jaw_1", "jaw_-1"])
        room = {"Crawler": {"scala": (-1, 1, 1)}}
        self.assertEqual(qa.inspect_strike(self.ue, crawler, room)["ingombro_cm"], [116, 92, 66])
        with self.assertRaisesRegex(ValueError, "Ingombro"):
            qa.inspect_strike(self.ue, crawler, {"Crawler": {"scala": (1, 1, 2)}})
        crawler["joints"].append("root")
        with self.assertRaisesRegex(ValueError, "root"):
            qa.inspect_strike(self.ue, crawler, room)

    def test_errore_isolato_e_nessun_successo_finale(self):
        log = []
        self.ue.log = self.ue.log_error = log.append
        self.ue.SystemLibrary = SimpleNamespace(get_engine_version=lambda: "5.9.0",
                                               get_command_line=lambda: "-run=pythonscript")
        with (patch.object(qa.art, "verify", return_value={}),
              patch.object(qa.rig, "verify_rig", return_value={}),
              patch.object(qa, "check_rig", side_effect=ValueError("kael assente")),
              patch.object(qa, "inspect_audio", return_value={}),
              patch.object(qa, "inspect_room", return_value={}),
              patch.object(qa, "inspect_strike", return_value={})):
            with self.assertRaisesRegex(ValueError, "KAEL"):
                qa.inspect_ue(self.ue, ROOT)
        self.assertEqual([line.split()[1] for line in log], ["UE", "KAEL", "AUDIO", "SALA", "STRISCIANTE"])

    def test_sala_da_generatore_senza_aprire_mappe(self):
        # Esegue lo stesso build_map con attori in memoria, comprese le collisioni
        # nascoste. Un tag duplicato su una classe diversa deve invalidare la sala.
        def vec(x, y, z):
            return SimpleNamespace(x=x, y=y, z=z)

        class Actor(Object):
            def __init__(self, label, point):
                super().__init__(label, tags=[label], is_editor_only_actor=False, hidden=False)
                self.get_actor_location = lambda: vec(*point)
                self.get_actor_scale3d = lambda: vec(1, 1, 1)

            def set_actor_hidden_in_game(self, hidden):
                self.data["hidden"] = hidden

            def get_component_by_class(self, kind):
                return SimpleNamespace(set_mobility=lambda value: None, set_editor_property=lambda k, v: None)

        ue = self.ue
        ue.Actor = ue.PointLight = ue.PointLightComponent = ue.WorldSettings = Actor
        ue.TargetPoint = type("TargetPoint", (Actor,), {})
        ue.StaticMeshActor = type("StaticMeshActor", (Actor,), {})
        ue.PlayerStart = type("PlayerStart", (Actor,), {})
        ue.StaticMesh = Object
        ue.ComponentMobility = SimpleNamespace(MOVABLE=1)
        ue.log = lambda message: None
        actors, models = [], {}
        world = Object(qa.floor.MAP_PACKAGE)
        editor = SimpleNamespace(save_map=lambda w, p: True, load_map=lambda p: world)
        ue.EditorLoadingAndSavingUtils = editor
        mode = SimpleNamespace(get_path_name=lambda: qa.floor.MODE_CLASS)
        pawn = SimpleNamespace(get_path_name=lambda: "/Script/Eidolon.EidolonCharacter")
        ue.get_default_object = lambda m: Object(default_pawn_class=pawn)
        ue.GameplayStatics = SimpleNamespace(get_actor_of_class=lambda w, cls: Object(default_game_mode=mode),
                                            get_all_actors_of_class=lambda w, cls: actors)
        ue.EditorAssetLibrary.load_asset = models.get

        def spawn(cls, label, point):
            obj = cls(label, point)
            actors.append(obj)
            return obj

        def box(label, point, size, movable=False):
            return spawn(ue.StaticMeshActor, label, point)

        def place(factory, key, tag, location, heading=0, hidden=False):
            obj = factory(ue.StaticMeshActor, tag, location)
            obj.set_actor_hidden_in_game(hidden)
            path = qa.MESHES[key]
            models[path] = Object(path, static_materials=[Object(material_interface=self.material)])
            component = Object(static_mesh=models[path])
            component.get_num_materials = lambda: 1
            component.get_material = lambda i: self.material
            obj.static_mesh_component = component

        with (patch.dict(qa.floor.os.environ, EIDOLON_CRAWLER_RIG="0"),
              patch.object(qa.floor, "create_graybox", return_value=(editor, world, spawn, box)),
              patch.object(qa.art, "prepare", return_value=place)):
            qa.floor.build_map(ue, *qa.floor.read_layout())
        manifest = {"meshes": {name: {"sha256": "origine"} for name in qa.ROOM}}
        self.assertIn("Catacombs", qa.inspect_room(ue, ROOT, manifest))
        spawn(Actor, "ABYSS_001_CRAWLER_MODEL", (0, 0, 0))
        with self.assertRaisesRegex(ValueError, "ambiguo"):
            qa.inspect_room(ue, ROOT, manifest)
        actors.pop()
        template = next(a for a in actors if a.path == "abyss_001_crawler_model")
        template.static_mesh_component.data["static_mesh"] = models[qa.MESHES["Grate"]]
        with self.assertRaisesRegex(ValueError, "Riferimento errato"):
            qa.inspect_room(ue, ROOT, manifest)


def sequence(side=1, hz=10):
    # Campioni indipendenti dal calcolo del lettore, integrazione trapezoidale.
    x, y = 1100., 500.
    old_vx, old_vy = 0., 0.
    position, previous = 0., None
    for i in range(15 * hz + 1):
        t = i / hz
        yaw = side * min(90, max(0, (t - 9) * 30))
        angle = math.radians(yaw)
        c, s = math.cos(angle), math.sin(angle)
        v = 87.2 * max(0, min((t - 3) / 2, 1, 13 - t))
        x += (old_vx + v * c) / (2 * hz)
        y += (old_vy + v * s) / (2 * hz)
        old_vx, old_vy = v * c, v * s
        role = "Walk" if v >= 5 else "Idle"
        rate = max(.35, v / 87.2) if role == "Walk" else 1.
        position = (position + rate / hz) % (qa.CLIPS[role] + 1/24) if previous == role else 0
        previous = role
        yield dict(t=t, wall=t, frame=i + 42, x=x, y=y, z=98, yaw=yaw % 360, speed=v,
                   cx=x - 350*c - 45*s, cy=y - 350*s + 45*c, cz=158, cyaw=yaw, pitch=0,
                   fov=90, w=1280, h=720, clip="A_Kael_" + role, pos=position,
                   kael=1, cube=0, aggro=0)


class Movimento(unittest.TestCase):
    def setUp(self):
        self.rows = list(sequence())

    def read(self):
        return qa.movement(map(json.dumps, self.rows))

    def test_due_lati_e_frequenze(self):
        for side, hz in ((1, 10), (-1, 30)):
            rows = sequence(side, hz)
            result = qa.movement("LogTemp: Display: EIDOLON_MOV15 " + json.dumps(r) for r in rows)
            self.assertEqual(result["svolta_gradi"], side * 90)
            self.assertGreaterEqual(result["cicli_walk"], 2)
            self.assertLess(result["scarto_max_cm"], .2)
            self.assertAlmostEqual(result["arrivo_xy"][0], 1702.54, delta=.2)
            self.assertAlmostEqual(result["arrivo_xy"][1], 500 + side * 210.14, delta=.2)

    def test_senza_risoluzione_o_orologio_reale(self):
        for row in self.rows:
            for k in ("w", "h", "wall"):
                del row[k]
        self.assertIsNone(self.read()["tempo_reale_s"])

    def test_assenza_discontinuita_duplicati(self):
        for rows in ([], self.rows[:140], self.rows[5:], self.rows + self.rows,
                     self.rows[:58] + self.rows[65:]):
            with self.subTest(campioni=len(rows)), self.assertRaises(ValueError):
                qa.movement(map(json.dumps, rows))
        with self.assertRaisesRegex(ValueError, "JSON"):
            qa.movement(['{"t":0,"t":1}'])

    def test_rifiuta_una_sola_anomalia(self):
        for index, key, bad in ((0, "x", 1120), (1, "yaw", 45), (8, "speed", 9),
                                (1, "z", math.nan), (60, "t", 5.9), (50, "frame", 42),
                                (45, "kael", 0), (55, "cube", 1), (80, "aggro", 1),
                                (75, "speed", 0), (75, "clip", "A_Kael_Guild15"), (90, "x", 1480),
                                (91, "pos", 3.2), (60, "cx", -900), (40, "cyaw", 180),
                                (50, "fov", 50), (63, "wall", 9), (90, "w", 8192)):
            with self.subTest(key=key), patch.dict(self.rows[index], {key: bad}), self.assertRaises(ValueError):
                self.read()

    def pre_actor(self, route="Minuto"):
        # Il frame 60 impiega 160 ms, il successivo 40. Il passo lungo
        # è osservabile solo al campione 61. La velocità resta 87,2 cm/s.
        self.rows[60]["t"] += .06
        self.rows[60]["wall"] += .06
        self.rows[61]["x"] += .06 * 87.2
        self.rows[61]["cx"] += .06 * 87.2
        self.rows[61]["pos"] += .06
        return f"[2026.12.23-10.49.50:539][  0]LogTemp: Display: PD_DRIVER mode=assisted route={route} pad_buttons=0"

    def read_engine(self, driver, rows=None):
        data = self.rows if rows is None else rows
        return qa.movement([driver, *("LogTemp: Display: EIDOLON_MOV15 " + json.dumps(r) for r in data)])

    def test_pre_actor_passi_alternati(self):
        for route in ("Movimento", "Minuto"):
            with self.subTest(route=route):
                self.rows = list(sequence())
                driver = self.pre_actor(route)
                result = self.read_engine(driver)
                self.assertAlmostEqual(result["intervallo_max_s"], .16)
                self.assertEqual(result["campioni"], len(self.rows))
                self.assertGreaterEqual(result["cicli_walk"], 2)

    def test_pre_actor_non_esteso_a_jsonl_o_altri_registri(self):
        driver = self.pre_actor()
        with self.assertRaisesRegex(ValueError, "Salto di posizione"):
            self.read()
        for other in ("", driver.replace("Minuto", "Altro"), "nota " + driver):
            with self.subTest(other=other), self.assertRaisesRegex(ValueError, "Salto di posizione"):
                self.read_engine(other)

    def test_pre_actor_respinge_teletrasporto_dopo_un_passo_lungo(self):
        driver = self.pre_actor()
        self.rows[62]["x"] += 5   # 8,488 cm in 40 ms, il limite è 7,4 cm.
        with self.assertRaisesRegex(ValueError, "Salto di posizione .*frame=104"):
            self.read_engine(driver)

    def test_pre_actor_avanzamento_clip_reale(self):
        driver = self.pre_actor()
        self.rows[62]["pos"] += .13
        with self.assertRaisesRegex(ValueError, "Salto nella clip .*frame=104"):
            self.read_engine(driver)

    def test_pre_actor_ordine_e_fotogrammi_contigui(self):
        driver = self.pre_actor()
        with self.assertRaisesRegex(ValueError, "Interruzione MOV15"):
            self.read_engine(driver, self.rows[:61] + self.rows[62:])
        with patch.dict(self.rows[61], t=self.rows[61]["t"] + .24):
            with self.assertRaisesRegex(ValueError, "Interruzione MOV15"):
                self.read_engine(driver)
        with self.assertRaisesRegex(ValueError, "PD_DRIVER"):
            qa.movement([driver, driver, "EIDOLON_MOV15 " + json.dumps(self.rows[0])])
        with self.assertRaisesRegex(ValueError, "PD_DRIVER"):
            qa.movement(["EIDOLON_MOV15 " + json.dumps(self.rows[0]), driver])

    def test_pre_actor_pad_e_lettura_dei_soli_campioni(self):
        driver = self.pre_actor().replace("pad_buttons=0", "pad_buttons=1")
        self.assertEqual(self.read_engine(driver)["campioni"], len(self.rows))
        lines = [driver, *("EIDOLON_MOV15 " + json.dumps(r) for r in self.rows)]
        self.assertEqual(list(qa.samples(lines)), self.rows)

    def test_pre_actor_orologio_reale_resta_indipendente(self):
        driver = self.pre_actor()
        self.rows[61]["wall"] += .37
        with self.assertRaisesRegex(ValueError, "Salto del tempo reale"):
            self.read_engine(driver)

    def test_clip_ferma(self):
        for r in self.rows:
            if r["clip"] == "A_Kael_Walk":
                r["pos"] = 0
        with self.assertRaisesRegex(ValueError, "Avanzamento"):
            self.read()

    def test_deriva_della_capsula_e_durata_reale(self):
        for r in self.rows:
            if r["t"] < 3:
                r["x"] += r["t"] * 3
        with self.assertRaisesRegex(ValueError, "Deriva"):
            self.read()
        self.rows = list(sequence())
        for r in self.rows:
            r["wall"] *= 1.2
        with self.assertRaisesRegex(ValueError, "Durata reale"):
            self.read()


class Registro(unittest.TestCase):
    def setUp(self):
        self.log = ["LogInit: Command Line: -game -nosound -EidolonMeasure",
                    f"[KAEL] Corpo attivo {qa.BODY}.SK_Kael, 8 clip",
                    "EIDOLON Crawler rig bound reach=140 size=X=120 Y=95 Z=68",
                    "EIDOLON_VIEW t=12.3 rig=1 reach=140 shoulder=45 clip=0.55 w=1280 h=720"]

    def test_registro_muto_non_prova_ripresa(self):
        result = qa.runtime(self.log)
        self.assertIn("MUTO", result["audio"])
        self.assertEqual(result["viste"], 1)
        self.assertIn("MOV15", result["movimento_15s"])
        with self.assertRaisesRegex(ValueError, "MOV15"):
            qa.movement(self.log)

    def test_ripiego_traccia_incompleta_o_prova_pose(self):
        for lines in (self.log[:2], self.log[2:], self.log * 2, self.log + [self.log[-1].replace("rig=1", "rig=0")],
                      self.log + ["EIDOLON Crawler clip is not ready, keeping static mesh"],
                      self.log + [f"LogMaterial: Warning: Material {qa.KAEL}/Test missing usage flag"],
                      ["LogInit: Command Line: -EidolonProvaKael"] + self.log[1:]):
            with self.subTest(line=lines[-1]), self.assertRaises(ValueError):
                qa.runtime(lines)


if __name__ == "__main__":
    unittest.main()
