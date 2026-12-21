"""Portable checks of the minute's source WAVs. No UE playback or asset import."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import runpy
import struct
import unittest
import wave


ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "ContentSource/FirstDescentAudio"
RECIPE = ROOT / "Studio/Tools/scripts/audio/render_first_descent_minute.py"
EXPECTED = {
    "step": ("sfx_footstep_stone", 320),
    "jump": ("sfx_kael_jump", 420),
    "land": ("sfx_kael_land", 560),
    "dodge": ("sfx_kael_dodge", 490),
    "windup": ("sfx_combat_telegraph", 550),
    "bite": ("sfx_crawler_bite", 310),
    "sword": ("sfx_weapon_sword", 450),
    "damage": ("sfx_combat_hit", 350),
    "parry": ("sfx_combat_parry", 480),
    "gate_open": ("sfx_gate_open", 1320),
    "exit": ("sfx_room_exit", 900),
}


def samples(event):
    path = AUDIO / (EXPECTED[event][0] + ".wav")
    with wave.open(str(path), "rb") as wav:
        count = wav.getnframes()
        return struct.unpack(f"<{count}h", wav.readframes(count))


class FirstDescentAudio(unittest.TestCase):
    def test_repeatable_render(self):
        build = runpy.run_path(str(RECIPE))["build"]
        a, b = build(), build()
        self.assertEqual(set(a), {name + ".wav" for name, _ in EXPECTED.values()} | {"manifest.json"})
        self.assertEqual(set(a), set(b))
        for name, data in a.items():
            with self.subTest(file=name):
                self.assertTrue(data == b[name], "second render differs")
                self.assertTrue(data == (AUDIO / name).read_bytes(), "committed bytes differ")

    def test_event_map_and_origin(self):
        manifest = json.loads((AUDIO / "manifest.json").read_bytes())
        self.assertEqual(manifest["generator"], RECIPE.relative_to(ROOT).as_posix())
        self.assertEqual(manifest["m2"], "Studio/Tools/audio/m2/render_m2.py")
        self.assertEqual(manifest["m2_sha256"], hashlib.sha256((ROOT / manifest["m2"]).read_bytes()).hexdigest())
        self.assertEqual(len(manifest["cues"]), len(EXPECTED))
        self.assertEqual(len({row["sha256"] for row in manifest["cues"]}), len(EXPECTED))
        self.assertEqual({row["event"]: (row["id"], row["duration_ms"]) for row in manifest["cues"]}, EXPECTED)
        self.assertEqual({p.stem for p in AUDIO.glob("*.wav")}, {cue for cue, _ in EXPECTED.values()})
        self.assertIs(manifest["loop"], False)
        for row in manifest["cues"]:
            event = row["event"]
            with self.subTest(event=event):
                m2 = event in ("step", "windup", "sword", "damage", "parry")
                self.assertEqual(row["source"], "minute + M2/" + row["id"] if m2 else "minute")
                self.assertEqual(row["file"], row["id"] + ".wav")
                path = AUDIO / row["file"]
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), row["sha256"])
                with wave.open(str(path), "rb") as wav:
                    self.assertEqual(wav.getparams()[:5], (1, 2, 48000, row["frames"], "NONE"))
                self.assertEqual(row["frames"], row["duration_ms"] * 48)
                self.assertEqual(max(map(abs, samples(event))), row["peak_sample"])

    def test_levels_and_edges(self):
        for event in EXPECTED:
            with self.subTest(event=event):
                pcm = samples(event)
                peak = max(map(abs, pcm))
                rms = math.sqrt(sum(x * x for x in pcm) / len(pcm))
                self.assertTrue(-15 <= 20 * math.log10(peak / 32768) <= -6)
                self.assertTrue(-33 <= 20 * math.log10(rms / 32768) <= -18)
                self.assertLess(abs(sum(pcm) / len(pcm)), 4)
                self.assertEqual((pcm[0], pcm[-1]), (0, 0))
                self.assertLess(max(abs(pcm[1]), abs(pcm[-2])), 16)
                self.assertGreater(max(map(abs, pcm[:6 * 48])), peak * .05)

    def test_attack_window_and_simultaneous_peaks(self):
        self.assertEqual(len(samples("windup")), 26400)
        for events in [("bite", "damage"), ("bite", "parry", "damage"), ("sword", "damage", "gate_open")]:
            with self.subTest(events=events):
                aligned = itertools.zip_longest(*(samples(key) for key in events), fillvalue=0)
                self.assertLess(max(abs(sum(frame)) for frame in aligned), 32767)


if __name__ == "__main__":
    unittest.main()
