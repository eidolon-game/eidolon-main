"""Compare #168's second-day exit with a temporary retry notice. No game files written."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_chapter_four_handoff import FIXTURE, SRC, body, generate
from test_noah_riven import chapter_three

PROBES = Path(__file__).resolve().parent / "first_descent"


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"review fixture or method change at {old!r}")
    return source.replace(old, new)


def prepare(folder):
    generate(folder)
    chapter_three(folder)
    # Reuse the C7 fixture, adding controllable package availability and locale.
    probe = (PROBES / "noah_riven.cpp").read_text(encoding="utf-8")
    prefix, marker, _ = probe.partition("static void CheckRoute(")
    if not marker:
        raise ValueError("review #168 fixture")
    prefix = replace_once(prefix, "return path == SurfaceMap;",
                          "return MapAvailable && path == SurfaceMap;")
    prefix = replace_once(prefix, "const char*) { return en; }",
                          "const char* it) { return Italian ? it : en; }")
    (folder / "riven.inc").write_text(prefix, encoding="utf-8")
    # Use the actual notice and chapter 3 branches, without stubbing other floors.
    floor = (SRC / "EidolonAbyssFloorGameMode.cpp").read_text(encoding="utf-8")
    prompt = body(floor, "GetPrompt", prefix="AEidolonAbyssFloorGameMode::")
    start = prompt.index("    if (!FloorNotice.IsEmpty())")
    end = prompt.index("    if (!Campaign || Campaign->CurrentChapter().Id != 2)")
    (folder / "prompt.inc").write_text(prompt[start:end], encoding="utf-8")


def with_retry_notice(method):
    return replace_once(method, """InteractionDistance) &&
            FPackageName::DoesPackageExist(SurfaceMap))
        {
            UGameplayStatics::OpenLevel""", """InteractionDistance))
        {
            if (!FPackageName::DoesPackageExist(SurfaceMap))
            {
                FloorNotice = FloorText(TEXT("Valdris is unavailable. Interact to retry."),
                                        TEXT("Valdris non è disponibile. Interagisci per riprovare."));
                return;
            }
            FloorNotice.Reset();
            UGameplayStatics::OpenLevel""")


def compare(probe, proposal):
    with tempfile.TemporaryDirectory(prefix="eidolon-riven-") as tmp:
        folder = Path(tmp)
        prepare(folder)
        method = folder / "second_day.inc"
        original = method.read_text(encoding="utf-8")
        exe = folder / ("probe.exe" if os.name == "nt" else "probe")
        flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic"]
        if os.environ.get("ENTRY_SANITIZE") == "1":
            flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                      "-fno-omit-frame-pointer", "-no-pie"]
        cmd = [os.environ.get("CXX", "c++"), *flags, "-I", folder, "-I", FIXTURE,
               "-I", SRC, PROBES / probe, "-o", exe]
        for mode in ("checkout", "proposal"):
            if mode == "proposal":
                method.write_text(proposal(original), encoding="utf-8")
            subprocess.run(cmd, check=True)
            subprocess.run([exe, mode], check=True)


class RivenReturn(unittest.TestCase):
    def test_map_unavailable(self):
        compare("riven_return.cpp", with_retry_notice)


if __name__ == "__main__":
    unittest.main()
