"""C7 revision at commit time, never a new load policy or a game slot."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
from test_chapter_four_handoff import FIXTURE, SRC, body, generate


class RivenRevision(unittest.TestCase):
    def test_write_guard(self):
        with tempfile.TemporaryDirectory(prefix="c7-revision-") as tmp:
            directory = Path(tmp)
            generate(directory)
            entry = (FIXTURE / "entry.cpp").read_text(encoding="utf-8")
            fixture = entry[:entry.index("static auto Fields")] + body(entry, "Fields")
            (directory / "harness.inc").write_text(fixture, encoding="utf-8")
            probes = TESTS / "first_descent"
            signal = (probes / "veyr_checkpoint.cpp").read_text(encoding="utf-8")
            (directory / "readiness.inc").write_text(
                '#include "harness.inc"\n' + body(signal, "ReadyForRiven"), encoding="utf-8")

            producer = directory / "producer.inc"
            original = producer.read_text(encoding="utf-8")
            method = body(original, "CommitRivenConversation", prefix="UEidolonCampaignSubsystem::")
            anchor = "State->Chapter != 3"
            self.assertEqual(method.count(anchor), 1)
            proposed = method.replace(anchor, anchor + " || State->RealityRevision != 1")
            exe = directory / ("probe.exe" if os.name == "nt" else "probe")
            for mode in ("checkout", "guard"):
                if mode == "guard":
                    producer.write_text(original.replace(method, proposed), encoding="utf-8")
                subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-Wall", "-Wextra",
                                "-Werror", "-pedantic", "-I", directory, "-I", FIXTURE, "-I", SRC,
                                probes / "riven_revision.cpp", "-o", exe], check=True)
                subprocess.run([exe, mode], check=True, timeout=10)


if __name__ == "__main__":
    unittest.main()
