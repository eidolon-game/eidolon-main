"""Esercita il generatore con oggetti Unreal simulati, incluso il salvataggio della mappa."""
from pathlib import Path
import os
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import create_first_descent_floor as floor


class GenerateFloor(unittest.TestCase):
    def generate(self, *, saved=True, reuse=False, present=()):
        layout, cells, gate = floor.read_layout()
        engine, editor, world, box = Mock(), Mock(), object(), Mock()
        engine.EditorAssetLibrary.does_asset_exist.side_effect = lambda name: name in present
        editor.save_map.return_value = saved
        actors = {}

        def spawn(kind, label, position):
            self.assertNotIn(label, actors)
            actor = Mock()
            actors[label] = (kind, position, actor)
            return actor

        scene = None if reuse else (editor, world, spawn, box)
        with patch.dict(os.environ, {'EIDOLON_CRAWLER_RIG': '0'}), \
                patch.object(floor, 'create_graybox', return_value=scene), \
                patch.object(floor.first_descent_art, 'prepare', return_value=Mock()):
            floor.build_map(engine, layout, cells, gate)
        if reuse:
            editor.save_map.assert_not_called()
        else:
            editor.save_map.assert_called_once_with(world, floor.MAP_PACKAGE)
        return actors, engine

    def test_light_height_and_spawn(self):
        actors, engine = self.generate()
        lights = {key: pos for key, (kind, pos, _) in actors.items() if kind is engine.PointLight}
        self.assertEqual(len(lights), 6)
        self.assertEqual({pos[2] for pos in lights.values()}, {260})
        self.assertEqual(lights['light_checkpoint'], (500, 480, 260))
        self.assertEqual(actors['checkpoint_abyss_001'][1], (500, 500, 0))
        self.assertEqual(actors['abyss_001_player_start'][1], (100, 500, 110))

    def test_preserve_existing(self):
        self.assertEqual(self.generate(reuse=True)[0], {})

    def test_save_failure(self):
        with self.assertRaisesRegex(RuntimeError, 'save the Abyss floor'):
            self.generate(saved=False)


if __name__ == '__main__':
    unittest.main()
