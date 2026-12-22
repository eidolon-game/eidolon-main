"""#111 proposal only. Compile the checkout's producer with in-memory UE substitutes."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_chapter_four_handoff import FIXTURE, SRC, generate


class GuildReport(unittest.TestCase):
    def test_proposal(self):
        with tempfile.TemporaryDirectory(prefix="eidolon-guild_report-") as tmp:
            directory = Path(tmp)
            generate(directory)
            exe = directory / ("probe.exe" if os.name == "nt" else "probe")
            source = Path(__file__).parent / "first_descent" / "guild_report.cpp"
            flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            if os.environ.get("ENTRY_SANITIZE") == "1":
                flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                          "-fno-omit-frame-pointer", "-no-pie"]
            subprocess.run([os.environ.get("CXX", "c++"), *flags, "-I", directory,
                            "-I", FIXTURE, "-I", SRC, source, "-o", exe], check=True)
            subprocess.run([exe], check=True)


if __name__ == "__main__":
    unittest.main()
