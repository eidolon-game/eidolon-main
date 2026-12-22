"""#111 proposal only. Compile the checkout's producer with in-memory UE substitutes."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_chapter_four_handoff import SRC, generate
from test_anomaly_return import floor_adapter


class SurfaceDispatch(unittest.TestCase):
    def test_proposal(self):
        with tempfile.TemporaryDirectory(prefix="eidolon-surface_dispatch-") as tmp:
            directory = Path(tmp)
            generate(directory)
            floor_adapter(directory)
            # Only the existing stand-in has friend access to the pending bit.
            # Expose an error callback there, never in the checked-out game.
            harness = directory / "harness.inc"
            text = harness.read_text(encoding="utf-8")
            self.assertEqual(text.count("    CampaignType Source;"), 1)
            harness.write_text(text.replace("    CampaignType Source;", """
    CampaignType Source;
    bool TravelFailed(const UWorld* origin, std::size_t issued);"""), encoding="utf-8")
            folder = Path(__file__).parent / "first_descent"
            probe = (folder / "anomaly_return.cpp").read_text(encoding="utf-8")
            self.assertEqual(probe.count("int main()"), 1)
            (directory / "floor.inc").write_text(probe.split("int main()")[0], encoding="utf-8")
            exe = directory / ("probe.exe" if os.name == "nt" else "probe")
            source = Path(__file__).parent / "first_descent" / "surface_dispatch.cpp"
            flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            if os.environ.get("ENTRY_SANITIZE") == "1":
                flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                          "-fno-omit-frame-pointer", "-no-pie"]
            cmd = [os.environ.get("CXX", "c++"), *flags, "-I", directory, "-I", SRC, source, "-o", exe]
            subprocess.run(cmd, check=True)
            subprocess.run([exe, "observe"], check=True)

            methods = directory / "floor_methods.inc"
            original = methods.read_text(encoding="utf-8")
            marker = "case SurfaceStep:"
            self.assertEqual(original.count(marker), 1)
            guard = "if (Campaign->HasPendingFirstDescentSurfaceReturn()) return;"
            methods.write_text(original.replace(marker, marker + "\n            " + guard), encoding="utf-8")
            subprocess.run(cmd, check=True)
            subprocess.run([exe, "propose"], check=True)


if __name__ == "__main__":
    unittest.main()
