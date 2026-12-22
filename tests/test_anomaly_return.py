"""Compile both map interactions for C3-C5 using in-memory UE substitutes."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_chapter_four_handoff import FIXTURE, SRC, body, generate


def floor_adapter(folder):
    source = (SRC / "EidolonAbyssFloorGameMode.cpp").read_text(encoding="utf-8")
    character = (SRC / "EidolonCharacter.cpp").read_text(encoding="utf-8")
    bindings = [line.strip() for line in character.splitlines() if "BindAction(InteractAction," in line]
    if bindings != ["Input->BindAction(InteractAction, ETriggerEvent::Started, this, &AEidolonCharacter::Interact);"]:
        raise ValueError("review the interaction edge before simulating input")
    start = source.index("    const FString SurfaceMap(")
    end = source.index("    const TCHAR* FloorText(", start)
    constants = source[start:end] + body(source, "MakeEvent", "    ")
    (folder / "floor_constants.inc").write_text(constants, encoding="utf-8")
    campaign = (SRC / "EidolonCampaignSubsystem.cpp").read_text(encoding="utf-8")
    methods = body(campaign, "GetEnding", prefix="UEidolonCampaignSubsystem::")
    for name in ("CommitStep", "Interact"):
        methods += body(source, name, prefix="AEidolonAbyssFloorGameMode::")
    (folder / "floor_methods.inc").write_text(methods, encoding="utf-8")

    # The chapter-four stand-in only knows floor two. Extend the package
    # catalogue in the temporary substitute, leaving game methods untouched.
    services = (FIXTURE / "services.h").read_text(encoding="utf-8")
    old = 'path == "/Game/Eidolon/Maps/AbyssFloor002"'
    if services.count(old) != 1:
        raise ValueError("review package substitute")
    paths = '(path == "/Game/Eidolon/Maps/AbyssFloor001" || path == "/Game/Eidolon/Maps/ValdrisPrologue")'
    (folder / "services.h").write_text(services.replace(old, paths), encoding="utf-8")
    entry = (FIXTURE / "entry.cpp").read_text(encoding="utf-8")
    harness = entry[entry.index("struct Harness"):entry.index("static auto Fields")]
    (folder / "harness.inc").write_text(harness + body(entry, "Fields"), encoding="utf-8")


class AnomalyReturn(unittest.TestCase):
    def test_proposal(self):
        with tempfile.TemporaryDirectory(prefix="eidolon-anomaly_return-") as tmp:
            directory = Path(tmp)
            generate(directory)
            floor_adapter(directory)
            exe = directory / ("probe.exe" if os.name == "nt" else "probe")
            source = Path(__file__).parent / "first_descent" / "anomaly_return.cpp"
            flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            if os.environ.get("ENTRY_SANITIZE") == "1":
                flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                          "-fno-omit-frame-pointer", "-no-pie"]
            subprocess.run([os.environ.get("CXX", "c++"), *flags, "-I", directory,
                            "-I", FIXTURE, "-I", SRC, source, "-o", exe], check=True)
            subprocess.run([exe], check=True)


if __name__ == "__main__":
    unittest.main()
