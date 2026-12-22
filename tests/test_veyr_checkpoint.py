"""#111 proposal only. Compile the checkout's producer with in-memory UE substitutes."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_chapter_four_handoff import FIXTURE, SRC, body, generate


class VeyrCheckpoint(unittest.TestCase):
    def test_proposal(self):
        with tempfile.TemporaryDirectory(prefix="eidolon-veyr_checkpoint-") as tmp:
            directory = Path(tmp)
            generate(directory)
            entry = (FIXTURE / "entry.cpp").read_text(encoding="utf-8")
            # Reuse the read-only view over every field generated from the real save.
            end = entry.index("static auto Fields")
            (directory / "harness.inc").write_text(entry[:end] + body(entry, "Fields"), encoding="utf-8")
            exe = directory / ("probe.exe" if os.name == "nt" else "probe")
            source = Path(__file__).parent / "first_descent" / "veyr_checkpoint.cpp"
            flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            if os.environ.get("ENTRY_SANITIZE") == "1":
                flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                          "-fno-omit-frame-pointer", "-no-pie"]
            subprocess.run([os.environ.get("CXX", "c++"), *flags, "-I", directory,
                            "-I", FIXTURE, "-I", SRC, source, "-o", exe], check=True)
            subprocess.run([exe], check=True)


if __name__ == "__main__":
    unittest.main()
