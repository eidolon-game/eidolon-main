"""Dati costruiti localmente, nessuna esecuzione del motore o del gioco."""
from array import array
from hashlib import sha1, sha256
import math
import os
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "Tools/Win64"
audio = runpy.run_path(str(TOOLS / "Suono.py"))
PROFILE = "A" * 32
RUN = "B" * 32
BASE = os.environ.get("EIDOLON_TEST_ROOT")


def log(digest="0" * 40):
    return f"""LogInit: Command Line: -EidolonQA=Minuto -MuteAudio -DeterministicAudio -EidolonMixQA -EidolonSmokeProfile={PROFILE} -RenderOffscreen -unattended
LogAudioMixer: Display: Audio output will be muted. If this not intentional, check for au.MuteAudio cvar or -muteaudio command line.
LogTemp: Display: EIDOLON_QA event=start profile={PROFILE} run={RUN} pid=100 ticks=10
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=0.0340
LogTemp: Display: PD_MIX start t=0.034000 offline=1 mute=1 run={RUN}
LogTemp: Display: PD_MIX stop t=60.034000 channels=2 hz=48000 frames=2880000 sha1={digest} run={RUN}
LogTemp: Display: EIDOLON_WIN route=Minuto result=PASS reason=input_path elapsed=60.034 enemies=1
LogTemp: Display: EIDOLON_QA event=stop profile={PROFILE} run={RUN} pid=100 ticks=15
"""


class Mix(unittest.TestCase):
    def reject(self, changes):
        for old, new in changes:
            with self.subTest(old=old, new=new):
                self.assertIn(old, log())
                with self.assertRaises(ValueError):
                    audio["parse"](log().replace(old, new, 1), PROFILE, RUN, 100)

    def test_device(self):
        self.reject([(" -MuteAudio ", " "), (" -EidolonMixQA ", " -nosound -EidolonMixQA "),
                     ("offline=1", "offline=0"), ("mute=1", "mute=0"),
                     ("-DeterministicAudio", "-NonRealtimeAudio"), ("will be muted", "active")])

    def test_incomplete(self):
        self.reject([("PD_MIX start", "other"), ("PD_MIX stop", "other"), ("48000", "32000"),
                     ("channels=2", "channels=1"), ("2880000", "576000"),
                     ("elapsed=60.034", "elapsed=62.534"), ("route=Minuto", "route=Noah"),
                     ("result=PASS", "result=FAIL"), ("AbyssFloor001", "ValdrisPrologue")])

    def test_session(self):
        self.reject([(PROFILE, "C" * 32), (RUN, "D" * 32), ("pid=100", "pid=200")])
        with self.assertRaises(ValueError):
            audio["parse"](log() * 2, PROFILE, RUN, 100)

    def test_shifted_source(self):
        reference = audio["reference"]()[::2]
        data = array("f", (x / 98000 for x in reference))
        shifted = data[2127:] + data + data[:2127]
        proof = audio["levels_of"](shifted, 48000, reference)
        self.assertEqual(len(proof["confronti"]), 2)
        for row in proof["confronti"]:
            self.assertLessEqual(abs(row["fase_ms"] - 44), 6)
            self.assertGreater(row["correlazione"], .70)

    def test_phase_break(self):
        ref = audio["energy"](audio["reference"]()[::2], 48000)
        with self.assertRaises(ValueError):
            audio["compare"](ref, ref + ref[307:] + ref[:307])

    def test_same_energy_and_wrong_wave(self):
        ref = audio["reference"]()[::2]
        wrong = array("f", (abs(v) / 98000 for v in ref))
        with self.assertRaisesRegex(ValueError, "Forma d'onda"):
            audio["levels_of"](wrong, 48000, ref)

    def test_resampled(self):
        ref = audio["reference"]()[1::2]
        shifted = array("f", (round(ref[round(n * 48000 / 44100)] / 40) / 2048 for n in range(44100 * 12)))
        proof = audio["levels_of"](shifted, 44100, ref)
        self.assertGreater(proof["confronti"][0]["forma"], .98)

    def test_foreign_signal(self):
        ref = audio["energy"](audio["reference"]()[::2], 48000)
        with self.assertRaises(ValueError):
            audio["compare"](ref, ref[::-1] * 5)

    def test_corrupt_or_silent(self):
        for bad in (0., math.nan, math.inf, -1.02, 1.):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                audio["levels_of"]([bad] * 9600, 48000, [1])

    def test_hole(self):
        clip = [0.01] * 48000 + [0.] * 10000 + [0.03] * 48000
        with self.assertRaisesRegex(ValueError, "Interruzione"):
            audio["levels_of"](clip, 48000, [1])

    def test_flags(self):
        code = (ROOT / "Source/Eidolon/Private/WindowsQA/PrimaDiscesaQA.cpp").read_text(encoding="utf-8")
        for token in ("!Device->IsNonRealtime()", "Audio::EDeviceRenderMode::Deterministic",
                      "FILEWRITE_NoReplaceExisting", "!FApp::IsAudioMuted()", "FPaths::IsSamePath",
                      'Route != TEXT("Minuto") || bNoSound', "else if (!bNoSound) return;"):
            self.assertIn(token, code)
        tool = (TOOLS / "Sessione.ps1").read_text(encoding="utf-8")
        self.assertIn("@('-DeterministicAudio','-MuteAudio','-EidolonMixQA')", tool)
        self.assertIn("else { $options += '-nosound' }", tool)
        for path in ("PrimaDiscesa.ps1", "VerificaPreview.ps1"):
            body = (TOOLS / path).read_text(encoding="utf-8")
            self.assertIn("$MixLocale -and $Percorso -cne 'Minuto'", body)
            self.assertIn("-MixLocale:$MixLocale", body)

    @unittest.skipUnless(BASE and Path(BASE).drive.upper() == "D:", "Occorre EIDOLON_TEST_ROOT su D")
    def test_full_local(self):
        with tempfile.TemporaryDirectory(dir=BASE, prefix="Eidolon_Suono_") as folder:
            root = Path(folder) / ("QA_Editor_" + PROFILE)
            track = root / "Utente" / "Saved" / "MixQA.f32"
            track.parent.mkdir(parents=True)
            data = array("f", (x / 81920 for x in audio["reference"]())) * 5
            track.write_bytes(data)
            path = root / "Primo.log"
            path.write_text(log(sha1(data, usedforsecurity=False).hexdigest()), encoding="utf-8")
            digest = sha256(data).hexdigest()
            result = audio["measure"](path, PROFILE, RUN, 100, digest)
            self.assertEqual(result["secondi"], 60)
            for channel in result["canali"]:
                self.assertEqual(len(channel["confronti"]), 5)
                self.assertEqual(channel["pausa_massima_ms"], 0)
            with self.assertRaisesRegex(ValueError, "registro"):
                audio["measure"](path, PROFILE, RUN, 100, "0" * 64)
            data[-1] += .003
            track.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "registro"):
                audio["measure"](path, PROFILE, RUN, 100, sha256(data).hexdigest())
            track.write_bytes(b"f32")
            with self.assertRaisesRegex(ValueError, "troncata"):
                audio["measure"](path, PROFILE, RUN, 100, digest)


if __name__ == "__main__":
    unittest.main()
