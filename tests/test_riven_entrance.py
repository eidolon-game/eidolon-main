"""C7, point B of #189. Simulated map events, no writes to the checkout or a save."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
from test_chapter_four_handoff import FIXTURE, SRC, body, generate
from first_descent.riven_sequence import Sequence


# One instance per origin. Neither request IDs nor the greeting become UE save fields.
TRIP = """
struct TripState
{
    bool Greeted = false, Complete = false;
    unsigned Serial = 0, Pending = 0;
    const UWorld* Origin = nullptr;
    FString Target;
    bool Begin(const UWorld* world, const FString& target)
    {
        if (!Greeted || Complete || Pending || !world) return false;
        Origin = world;
        Target = target;
        Pending = ++Serial;
        return true;
    }
    bool Failed(const UWorld* world, unsigned id)
    {
        if (!Pending || id != Pending || world != Origin) return false;
        Pending = 0;
        return true;
    }
    bool Arrived(unsigned id, const FString& map)
    {
        if (!Pending || id != Pending || map != Target) return false;
        Pending = 0;
        Complete = true;
        return true;
    }
};
"""


class RivenEntrance(unittest.TestCase):
    def test_return_to_entrance(self):
        with tempfile.TemporaryDirectory(prefix="c7-entrance-") as tmp:
            directory = Path(tmp)
            generate(directory)
            entry = (FIXTURE / "entry.cpp").read_text(encoding="utf-8")
            harness = entry[:entry.index("static auto Fields")] + body(entry, "Fields")
            (directory / "entrance.inc").write_text(harness, encoding="utf-8")
            services = (FIXTURE / "services.h").read_text(encoding="utf-8")
            marker = "struct AEidolonValdrisPrologueGameMode\n{"
            self.assertEqual(services.count(marker), 1)
            services = services.replace(marker, TRIP + marker + "\n    TripState Trip;")
            self.assertEqual(services.count("Maps/AbyssFloor002"), 1)
            (directory / "services.h").write_text(
                services.replace("Maps/AbyssFloor002", "Maps/AbyssFloor001"), encoding="utf-8")

            producer = directory / "producer.inc"
            original = producer.read_text(encoding="utf-8")
            interact = body(original, "Interact", prefix="AEidolonValdrisPrologueGameMode::")
            dispatch = "UGameplayStatics::OpenLevel(this, FName(*Destination));"
            self.assertEqual(interact.count(dispatch), 1)
            guard = "if (bSecondDay && !Trip.Begin(&WorldFixture, Destination)) return;"
            proposal = interact.replace(dispatch, guard + "\n        " + dispatch)
            exe = directory / ("entry.exe" if os.name == "nt" else "entry")
            source = TESTS / "first_descent/riven_entrance.cpp"
            for mode in ("checkout", "proposal"):
                if mode == "proposal":
                    producer.write_text(original.replace(interact, proposal), encoding="utf-8")
                subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-Wall", "-Wextra",
                                "-Werror", "-pedantic", "-I", directory, "-I", SRC, source,
                                "-o", exe], check=True)
                output = subprocess.check_output([exe, mode], text=True, timeout=10)
                if mode == "proposal":
                    self.check_arrival(output.splitlines())

    def check_arrival(self, events):
        self.assertEqual(events, ["travel_failed", "arrived"])
        run = Sequence()
        run.tap("noah", self.fail)
        for _ in range(4):
            run.tap("confirm", lambda _: True)
        greeting = run.mark
        self.assertEqual(greeting.read, 4)
        for event in events:
            self.assertEqual(run.step, "travel")
            run.tap(event, self.fail)
            self.assertEqual(run.mark, greeting)
            self.assertIsNone(run.subtitle)
        self.assertEqual(run.step, "riven")
        self.assertEqual(run.press("riven", self.fail), "ignored")
        run.tap("riven", self.fail)
        self.assertEqual(run.subtitle, (1, 1))


if __name__ == "__main__":
    unittest.main()
