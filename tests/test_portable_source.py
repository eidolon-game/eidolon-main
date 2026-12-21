"""Negative controls for the offline gameplay check in the shared project."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_source as checks


class PortableSource(unittest.TestCase):
    def setUp(self):
        self.project = json.loads((ROOT / "LaGola.uproject").read_text(encoding="utf-8"))

    def test_project_and_map_bindings(self):
        checks.validate_project(self.project)

    def test_editor_only_module(self):
        for module in self.project["Modules"]:
            if module["Name"] == "Eidolon":
                module["Type"] = "Editor"
        with self.assertRaisesRegex(AssertionError, "Eidolon"):
            checks.validate_project(self.project)

    def test_missing_module(self):
        self.project["Modules"] = [m for m in self.project["Modules"] if m["Name"] != "Eidolon"]
        with self.assertRaisesRegex(AssertionError, "Eidolon"):
            checks.validate_project(self.project)

    def test_disabled_input(self):
        for plugin in self.project["Plugins"]:
            if plugin["Name"] == "EnhancedInput":
                plugin["Enabled"] = False
        with self.assertRaisesRegex(AssertionError, "EnhancedInput"):
            checks.validate_project(self.project)

    def test_wrong_game_mode_or_package(self):
        for recipe in (checks.floor, checks.surface):
            for field in ("MODE_CLASS", "MAP_PACKAGE"):
                with self.subTest(recipe=recipe.__name__, field=field), patch.object(recipe, field, "/Other"):
                    with self.assertRaises(AssertionError):
                        checks.validate_project(self.project)


if __name__ == "__main__":
    unittest.main()
