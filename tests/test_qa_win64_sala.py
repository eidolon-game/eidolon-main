"""Prove in memoria del controllo sala, incluso un adattatore UE simulato."""
from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "scripts"), *sys.path]):
    from qa_win64 import sala


def fake_editor(scene):
    """Solo i metodi di lettura. Non simula il comportamento della fisica."""
    ue = SimpleNamespace(Actor=object, WorldSettings=object, PointLightComponent=object,
                         ComponentMobility=SimpleNamespace(MOVABLE="MOVABLE", STATIC="STATIC"))
    for kind in ("TargetPoint", "PlayerStart", "PointLight", "StaticMeshActor"):
        setattr(ue, kind, type(kind, (), {}))
    world = SimpleNamespace(get_path_name=lambda: "/Game/Eidolon/Maps/AbyssFloor001.AbyssFloor001")
    mode = SimpleNamespace(get_path_name=lambda: "/Script/Eidolon.EidolonAbyssFloorGameMode")
    settings = SimpleNamespace(get_editor_property=lambda key: mode)
    ue.EditorAssetLibrary = SimpleNamespace(get_metadata_tag=lambda mesh, name: mesh.metadata[name])
    actors = {}
    for tag, row in scene.items():
        actor = actors[tag] = getattr(ue, row["kind"])()
        actor.props = dict(tags=[tag.upper()], hidden=False, is_editor_only_actor=False)
        actor.get_name = lambda: "NomAutomatique_42"
        actor.get_editor_property = actor.props.__getitem__
        actor.get_actor_location = lambda r=row: vector(*r["position"])
        actor.get_actor_enable_collision = lambda: True
        actor.get_actor_bounds = lambda _, r=row: (vector(*r["position"]), vector(*(v/2 for v in r["size"])))
        package = row.get("package", "/Engine/BasicShapes/Cube")
        mesh = SimpleNamespace(get_path_name=lambda p=package: p + "." + p.split("/")[-1],
                               metadata={"EidolonSourceSHA": row.get("sha256")})
        component = SimpleNamespace(get_editor_property=dict(row, visible=True, static_mesh=mesh).__getitem__,
                                    get_collision_profile_name=lambda r=row: r["profile"].lower())
        actor.static_mesh_component = component
        actor.get_component_by_class = lambda _, c=component: c
    ue.GameplayStatics = SimpleNamespace(get_actor_of_class=lambda *_: settings,
                                         get_all_actors_of_class=lambda *_: actors.values())
    return ue, world, actors


def vector(x, y, z):
    return SimpleNamespace(x=x, y=y, z=z)


class Sala(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected = sala.reference()

    def setUp(self):
        self.scene = deepcopy(self.expected)

    def test_sala_normale(self):
        report = sala.check(self.scene)
        self.assertEqual((report["celle"], report["volumi"], report["luci"]), (52, 166, 6))
        self.assertEqual(report["margine_laterale_cm"], 33)
        self.assertEqual(report["spazio_salto_cm"], [108, 48])
        self.assertEqual(report["salita_ideale_se_g_980_cm"], 127.55)
        self.assertEqual(report["inizio_qa_cm"], (1100, 500))
        self.assertEqual(report["spawn_normali_in_sequenza"], 2)
        self.assertEqual(report["luci_nel_raggio_z96"],
                         {"qa": ["encounter"], "primo": ["encounter"], "oltre": ["anomaly"]})

    def test_stanza_difettosa(self):
        for label, field, value, reason in (
            ("abyss_001_crawler_02", "position", (1500, 500, 0), "Posizione"),
            ("floor_05_02", "position", (1100, 500, -30), "Discontinuità"),
            ("ceiling_07_02", "position", (1500, 500, 305), "Discontinuità"),
            ("gate_jamb_1", "position", (2000, 550, 150), "Larghezza"),
            ("gate_header", "size", (25, 150, 210), "Architrave"),
            (sala.GATE, "profile", "NoCollision", "Cancello"),
            ("light_checkpoint", "intensity", 0, "Luce"),
            ("light_entry", "attenuation_radius", float("nan"), "Luce"),
            ("light_encounter", "attenuation_radius", 350, "portata"),
            ("light_anomaly", "temperature", 3700, "contrasto"),
        ):
            with self.subTest(tag=label, field=field), patch.dict(self.scene[label], {field: value}):
                with self.assertRaisesRegex(ValueError, reason):
                    sala.check(self.scene)

    def test_cancello_aggirabile(self):
        del self.scene["wall_09_01_1_0"], self.scene["wall_10_02_0_-1"]
        with self.assertRaisesRegex(ValueError, "aggirabile"):
            sala.check(self.scene)

    def test_ostacoli(self):
        for x, reason in ((1100, "Avvicinamento"), (2250, "Uscita")):
            with self.subTest(x=x):
                self.scene["ostacolo"] = dict(position=(x, 500, 130), size=(100, 1400, 260))
                with self.assertRaisesRegex(ValueError, reason):
                    sala.check(self.scene)

    def test_mappa_simulata(self):
        ue, world, actors = fake_editor(self.scene)
        self.assertEqual(sala.inspect_world(ue, world, self.expected), 184)
        with patch.dict(actors, altra_luce=actors["light_encounter"]):
            with self.assertRaisesRegex(ValueError, "duplicato"):
                sala.inspect_world(ue, world, self.expected)
        with patch.dict(actors["light_encounter"].props, hidden=True):
            with self.assertRaisesRegex(ValueError, "nascosta"):
                sala.inspect_world(ue, world, self.expected)
        with patch.object(actors[sala.GATE], "get_actor_enable_collision", return_value=False):
            with self.assertRaisesRegex(ValueError, "Blocco inattivo"):
                sala.inspect_world(ue, world, self.expected)
        with patch.dict(self.scene["gate_header"], size=(25, 150, 150)):
            with self.assertRaisesRegex(ValueError, "Ingombro"):
                sala.inspect_world(ue, world, self.expected)
        shell = actors["abyss_001_shell"].static_mesh_component.get_editor_property("static_mesh")
        with patch.object(shell, "get_path_name", return_value="/Game/Altro.Altro"):
            with self.assertRaisesRegex(ValueError, "Pacchetto inatteso"):
                sala.inspect_world(ue, world, self.expected)
        with patch.dict(shell.metadata, EidolonSourceSHA="0"*64):
            with self.assertRaisesRegex(ValueError, "Provenienza"):
                sala.inspect_world(ue, world, self.expected)
        del actors["abyss_001_crawler_02"]
        with self.assertRaisesRegex(ValueError, "mancanti"):
            sala.inspect_world(ue, world, self.expected)

    def test_rifiuta_livello_e_modalita_errati(self):
        ue, world, _ = fake_editor(self.scene)
        with patch.object(world, "get_path_name", return_value="/Game/Altro.Altro"):
            with self.assertRaisesRegex(ValueError, "Mappa"):
                sala.inspect_world(ue, world, self.expected)
        with patch.object(ue.GameplayStatics, "get_actor_of_class", return_value=None):
            with self.assertRaisesRegex(ValueError, "GameMode"):
                sala.inspect_world(ue, world, self.expected)

    def test_non_sostituisce_il_mondo_nell_editor_interattivo(self):
        ue = SimpleNamespace(SystemLibrary=SimpleNamespace(get_command_line=lambda: "-run=pythonscriptXYZ"))
        with patch.dict(sys.modules, unreal=ue), patch.dict(sala.os.environ, EIDOLON_QA_SALA="1"):
            with self.assertRaisesRegex(ValueError, "commandlet"):
                sala.main()

    def test_progetto_distinto_e_rifiuto_prima_del_caricamento(self):
        ue, world, _ = fake_editor(self.scene)
        project = sala.ROOT / "ProgettoSimulato"
        path = project / "Content/Eidolon/Maps/AbyssFloor001.umap"
        ue.SystemLibrary = SimpleNamespace(get_command_line=lambda: "-run=PythonScript -nullrhi")
        ue.Paths = SimpleNamespace(project_dir=lambda: "$(Progetto)",
                                   convert_relative_path_to_full=lambda key: {"$(Progetto)": str(project)}[key])
        load = Mock(return_value=world)
        ue.EditorLoadingAndSavingUtils = SimpleNamespace(load_map=load)
        with patch.object(sala, "digest", return_value="a"*64) as digest, \
                patch.object(sala, "check_native") as check_native:
            result = sala.inspect_project(ue, self.expected)
            self.assertEqual((result["attori"], result["riferimenti"]), (184, 18))
            self.assertEqual(result["mappa_sha256"], "a"*64)
            check_native.assert_called_once_with(project)
            load.assert_called_once_with(path.as_posix())
            load.reset_mock()
            for relative in sala.INPUTS:
                digest.side_effect = lambda file, bad=project/relative: ("b" if file == bad else "a")*64
                with self.subTest(file=relative), self.assertRaisesRegex(ValueError, "divergente"):
                    sala.inspect_project(ue, self.expected)
                load.assert_not_called()

    def test_impronta_del_disegno(self):
        self.assertEqual(sala.digest(sala.floor.LAYOUT_PATH),
                         "6ed1c19422a6e31b783b2e80725a310bb3737a2a77f71430ed56d671c4fd5eaf")


if __name__ == "__main__":
    unittest.main()
