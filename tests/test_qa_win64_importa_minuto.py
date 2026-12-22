"""Prove in memoria dell'importatore. Nessun comando Unreal e nessun file creato."""
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import struct
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/qa_win64"))
import importa_minuto as m


def vector(x, y, z):
    return NS(x=x, y=y, z=z)


def quat(x, y, z, w):
    return NS(x=x, y=y, z=z, w=w)


def transform(p, q, s):
    return NS(translation=vector(*p), rotation=quat(*q), scale3d=vector(*s))


class Obj:
    def __init__(self, path="", **properties):
        self.path = path
        self.props = properties
        self.tags = {}

    def get_path_name(self):
        return m.object_name(self.path)

    def set_editor_property(self, key, value):
        self.props[key] = value

    def get_editor_property(self, key):
        return self.props[key]

    def get_play_length(self):
        return self.props["duration"]

    def get_sound_asset_compression_type(self):
        return self.props["codec"]

    def set_sound_asset_compression_type(self, value):
        self.props["codec"] = value


class Lettura(unittest.TestCase):
    def test_argomenti(self):
        for args in ((), ("S101",), (None, "prova.glb", "S102")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                m.prepare(*args)

    def test_digest_rifiuta_anche_un_byte(self):
        payload = b"abc"
        with patch.object(Path, "read_bytes", return_value=payload):
            self.assertEqual(m.verified(Path("x"), sha256(payload).hexdigest()), payload)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                m.verified(Path("x"), sha256(b"abd").hexdigest())

    def test_sorgenti_reali_se_disponibili(self):
        s1, mesh, s2 = (os.getenv("EIDOLON_MINUTO_" + key) for key in ("S101", "MESH", "S102"))
        if not s1 and not s2:
            self.skipTest("Copia di confronto e consegne esterne facoltative")
        items, rest = m.prepare(s1, mesh, s2)
        self.assertEqual(len(items), 5 * bool(s1) + 11 * bool(s2))
        if s1:
            self.assertEqual(len(rest), 22)
            self.assertEqual([x.frames+1 for x in items if x.tracks], [33, 33, 33, 241, 241])
            self.assertNotIn(m.ATTACK, [x.package for x in items])
            walk = next(i for i in items if i.role == "CrawlerWalk")
            self.assertGreater(len(set(walk.tracks["root", "translation"])), 5)
        if s2:
            self.assertEqual(next(i.frames for i in items if i.role == "windup"), 26400)

    def test_conversioni(self):
        self.assertEqual(m.axes((1, 2, 3), 100), (100, 300, 200))
        self.assertEqual(m.rotation((0, 1, 0, 0)), (0, 0, -1, 0))
        with self.assertRaisesRegex(ValueError, "unitario"):
            m.rotation((0, 0, 0, 0))
        t = transform((0, 0, 0), (0, 0, 0, 1), (1, 1, 1))
        m.compare_pose(t, ((0, 0, 0), (0, 0, 0, -1), (1, 1, 1)), "segno")
        t.translation.z = 1
        with self.assertRaisesRegex(ValueError, "locale"):
            m.compare_pose(t, ((0, 0, 0), (0, 0, 0, 1), (1, 1, 1)), "altezza")

    def test_limiti_accessor(self):
        doc = {"accessors": [dict(type="VEC3", count=1, componentType=5126, bufferView=0)],
               "bufferViews": [dict(buffer=0, byteLength=12)]}
        binary = struct.pack("<3f", 0, 1, 2)
        self.assertEqual(m.values(doc, binary, 0, "VEC3", 1), ((0, 1, 2),))
        with self.assertRaisesRegex(ValueError, "Accessor"):
            m.values(doc, binary[:-1], 0, "VEC3", 1)
        with self.assertRaisesRegex(ValueError, "Accessor"):
            m.values(doc, binary, 0, "VEC4", 1)

    def test_audio_pcm_e_duplicati(self):
        buffer = BytesIO()
        with wave.open(buffer, "wb") as stream:
            stream.setparams((1, 2, 48000, 48, "NONE", "NONE"))
            stream.writeframes(struct.pack("<h", 122) * 48)
        info = dict(format="PCM16", channels=1, sample_rate=48000, loop=False,
                    cues=[dict(id="sfx_" + letter, file=f"sfx_{letter}.wav", event=letter,
                               peak_sample=122, frames=48, duration_ms=1, sha256="fake")
                          for letter in "abcdefghijk"])

        def read(path, digest):
            return json.dumps(info).encode() if path.suffix == ".json" else buffer.getvalue()

        with patch.object(m, "verified", read):
            self.assertEqual(len(m.audio_items(Path("S102"))), 11)
            for key, bad in (("peak_sample", 0), ("event", "b"), ("file", "../x.wav"), ("frames", 10)):
                with self.subTest(key=key), patch.dict(info["cues"][0], {key: bad}), self.assertRaises(ValueError):
                    m.audio_items(Path("S102"))


class Controller:
    def __init__(self, anim):
        self.anim = anim
        self.tracks = {}
        self.open = False

    def open_bracket(self, title, undo):
        self.open = True

    def close_bracket(self, undo):
        self.open = False

    def set_frame_rate(self, rate, undo):
        self.rate = rate.numerator / rate.denominator

    def set_number_of_frames(self, frames, undo):
        self.frames = frames.value
        self.anim.props["duration"] = self.frames / self.rate

    def add_bone_curve(self, name, undo):
        return self.open and name not in self.tracks

    def set_bone_track_keys(self, name, xyz, angles, scale, undo):
        self.tracks[name] = [NS(translation=p, rotation=q, scale3d=s)
                             for p, q, s in zip(xyz, angles, scale)]
        return self.open and len(self.tracks[name]) == self.frames + 1


class Collegamenti(unittest.TestCase):
    def setUp(self):
        self.skeleton = Obj(m.RIG + "/ScheletroOriginale")
        self.rest = {"root": ((0, 0, 0), (0, 0, 0, 1), (1, 1, 1)),
                     "jaw_1": ((1, 1, 1), (0, 0, 0, 1), (1, 1, 1))}
        self.motion = m.Item(m.RIG + "/A_CrawlerWalk", "CrawlerWalk", 32, m.MOTION,
                             tracks={("root", "rotation"): [(0, 0, 0, 1)] * 33,
                                     ("root", "translation"): [(0, 0, i/100) for i in range(33)]})
        self.audio = m.Item(m.AUDIO + "/sfx_kael_jump", "jump", 20160, "origine", wav=Path("jump.wav"))
        self.model = Obj(m.MODEL, skeleton=self.skeleton)
        self.attack = Obj(m.ATTACK, skeleton=self.skeleton, duration=1.8)
        self.attack.tags["EidolonSourceSHA"] = self.model.tags["EidolonSourceSHA"] = m.MASTER
        self.contents = {m.MODEL: self.model, m.ATTACK: self.attack}
        self.rest_pose = {n: transform(*trs) for n, trs in self.rest.items()}

        def create(name, folder, kind, factory):
            anim = Obj(folder + "/" + name, skeleton=factory.props["target_skeleton"],
                       enable_root_motion=False, force_root_lock=False)
            anim.props["controller"] = Controller(anim)
            self.contents[anim.path] = anim
            return anim

        def evaluate(anim, frame, opts):
            pose = self.rest_pose.copy()
            pose.update({k: rows[frame] for k, rows in anim.props["controller"].tracks.items()})
            return pose

        def import_tasks(tasks):
            task, = tasks
            self.assertFalse(task.props["save"] or task.props["replace_existing"])
            obj = Obj(self.audio.package, duration=.42, volume=1, pitch=1, num_channels=1,
                      imported_sample_rate=48000)
            self.contents[obj.path] = obj
            task.get_objects = lambda: [obj]

        self.tools = NS(create_asset=create, import_asset_tasks=import_tasks)
        self.library = NS(load_asset=self.contents.get, does_asset_exist=self.contents.__contains__,
                          save_loaded_asset=Mock(return_value=True),
                          set_metadata_tag=lambda obj, k, v: obj.tags.update({k: v}),
                          get_metadata_tag=lambda obj, k: obj.tags.get(k))
        self.ue = NS(log=Mock(), EditorAssetLibrary=self.library, SoundWave=Obj,
                     SoundAssetCompressionType=NS(PCM="PCM"), AssetImportTask=Obj, Skeleton=Obj,
                     AnimSequenceFactory=Obj, AnimSequence=Obj, SkeletalMesh=Obj, AnimPoseEvaluationOptions=Obj,
                     FrameRate=NS, FrameNumber=NS, Vector=vector, Quat=quat,
                     AssetToolsHelpers=NS(get_asset_tools=lambda: self.tools),
                     EditorLoadingAndSavingUtils=NS(get_dirty_content_packages=lambda: []),
                     AnimationLibrary=NS(get_num_keys=lambda a: a.props["controller"].frames + 1,
                                         get_animation_track_names=lambda a: list(a.props["controller"].tracks)),
                     AnimPoseExtensions=NS(get_reference_pose=lambda skeleton: self.rest_pose,
                                           get_bone_names=lambda p: p.keys(),
                                           get_anim_pose_at_frame=evaluate,
                                           get_bone_pose=lambda p, n: p[n]))

    def run_action(self, action="importa"):
        with (patch.object(m, "verified", return_value=b""),
              patch.object(Path, "open", lambda p, mode: BytesIO(m.SIGNATURE + bytes(60)))):
            m.execute(self.ue, Path("fixture"), [self.motion, self.audio], self.rest, action)

    def test_creazione_e_rilettura_senza_scritture_ulteriori(self):
        self.run_action()
        self.assertEqual([c.args[0].path for c in self.library.save_loaded_asset.call_args_list],
                         [self.motion.package, self.audio.package])
        self.assertIs(self.contents[self.motion.package].props["skeleton"], self.skeleton)
        self.assertEqual(self.attack.tags, {"EidolonSourceSHA": m.MASTER})
        self.run_action("verifica")
        self.assertEqual(self.library.save_loaded_asset.call_count, 2)
        with self.assertRaisesRegex(ValueError, "già in uso"):
            self.run_action()

    def test_bersagli_occupati_anche_nell_ultimo_gruppo(self):
        self.contents[self.audio.package] = Obj()
        with self.assertRaisesRegex(ValueError, "già in uso"):
            self.run_action()
        self.assertNotIn(self.motion.package, self.contents)
        self.library.save_loaded_asset.assert_not_called()

    def test_file_parziale_e_percorsi_estranei(self):
        with patch.object(Path, "glob", return_value=[Path("A_CrawlerWalk.ubulk")]):
            with self.assertRaisesRegex(ValueError, "parziale"):
                self.run_action()
        with self.assertRaisesRegex(ValueError, "fuori"):
            m.asset_path(Path("fixture"), m.RIG + "/../altro")
        with self.assertRaisesRegex(ValueError, "riservate"):
            m.execute(self.ue, Path("fixture"), [m.Item(m.ATTACK, "x", 1, "")], {}, "importa")
        self.library.save_loaded_asset.assert_not_called()

    def test_errore_su_una_sola_chiave_e_conteggio(self):
        self.run_action()
        clip = self.contents[self.motion.package]
        ctrl = clip.props["controller"]
        ctrl.tracks["root"][12].translation.z += 1
        with self.assertRaisesRegex(ValueError, "campione 12"):
            self.run_action("verifica")
        ctrl.frames = 8
        with self.assertRaisesRegex(ValueError, "120 Hz"):
            self.run_action("verifica")

    def test_attacco_non_compatibile_o_rimpiazzato(self):
        for field, value in (("skeleton", Obj("Duplicato")), ("duration", 2)):
            with patch.dict(self.attack.props, {field: value}), self.assertRaisesRegex(ValueError, "attacco"):
                self.run_action()
        self.attack.path = m.RIG + "/Altro"
        with self.assertRaisesRegex(ValueError, "reindirizzato"):
            self.run_action()
        self.library.save_loaded_asset.assert_not_called()

    def test_errore_in_importazione_non_salva(self):
        with patch.object(Controller, "set_bone_track_keys", return_value=False):
            with self.assertRaisesRegex(ValueError, "Chiavi rifiutate"):
                self.run_action()
        self.assertFalse(self.contents[self.motion.package].props["controller"].open)
        self.library.save_loaded_asset.assert_not_called()

    def test_audio_mutato_dopo_import(self):
        self.run_action()
        audio = self.contents[self.audio.package]
        for field, value in (("codec", "ADPCM"), ("volume", 0), ("duration", .4),
                             ("looping", True), ("imported_sample_rate", 24000), ("num_channels", 2)):
            with patch.dict(audio.props, {field: value}), self.assertRaisesRegex(ValueError, "Audio alterato"):
                self.run_action("verifica")
        audio.tags.clear()
        with self.assertRaisesRegex(ValueError, "Metadati"):
            self.run_action("verifica")

    def test_pacchetto_estraneo_sporcato_in_memoria(self):
        self.ue.EditorLoadingAndSavingUtils.get_dirty_content_packages = Mock(side_effect=[[], [self.attack]])
        with self.assertRaisesRegex(ValueError, "Modifiche estranee"):
            self.run_action()
        self.library.save_loaded_asset.assert_not_called()

    def test_salvataggio_interrotto_conserva_le_prove(self):
        self.library.save_loaded_asset.side_effect = [True, False]
        with self.assertRaisesRegex(RuntimeError, "parziale.*A_CrawlerWalk.*sfx_kael_jump"):
            self.run_action()

    def test_azione_implicita_e_editor_interattivo_vietati(self):
        with self.assertRaisesRegex(ValueError, "esplicitamente"):
            self.run_action(None)
        self.ue.SystemLibrary = NS(get_engine_version=lambda: "5.9.0", get_command_line=lambda: "-game")
        with self.assertRaisesRegex(ValueError, "commandlet"):
            m.commandlet(self.ue)
        self.library.save_loaded_asset.assert_not_called()


if __name__ == "__main__":
    unittest.main()
