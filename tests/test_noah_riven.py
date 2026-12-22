"""#111 proposal only. Compile the checkout's producer with in-memory UE substitutes."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_chapter_four_handoff import FIXTURE, ROOT, SRC, body, generate


def chapter_three(folder):
    source = (SRC / "EidolonAbyssFloorGameMode.cpp").read_text(encoding="utf-8")
    method = body(source, "InteractOnSecondDay", prefix="AEidolonAbyssFloorGameMode::")
    (folder / "second_day.inc").write_text(method, encoding="utf-8")
    data = json.loads((ROOT / "Content/Eidolon/Data/campaign.json").read_bytes())
    chapter, = (c for c in data["chapters"] if c["id"] == 3)
    lines = chapter["dialogue"]
    if [line["speaker"] for line in lines] != ["Kael", "Riven"]:
        raise ValueError("review opening conversation with Riven")
    groups = []
    for suffix in ("", "_en"):
        texts = [line["text" + suffix] for line in lines]
        if not all(text.strip() for text in texts):
            raise ValueError("missing dialogue")
        groups.append("{" + ", ".join(map(json.dumps, texts)) + "}")
    (folder / "conversation.inc").write_text(",\n".join(groups), encoding="utf-8")


def evidence():
    # Optional test-only bridge from #165. Never consume a game save.
    path = os.environ.get("VEYR_TRACE")
    if not path:
        return ["drawing", "clothes", "birth_record"]
    rows = [json.loads(row) for row in Path(path).read_bytes().splitlines()]
    last = rows[-1]
    if (last["result"] != "loaded" or last["target"] is not None or last["phase"] != "answer" or
            last["before"] != last["after"] or last["remaining"] or
            sorted(last["after"]) != ["birth_record", "clothes", "drawing"] or
            (last["chapter"], last["cursor"], last["revision"]) != (2, 6, 0) or
            any(r["session"] == last["session"] for r in rows[:-1])):
        raise ValueError("expected first read at C6, after all three confirmations")
    print("C6 from trace:", last["after"], flush=True)
    return last["after"]


class NoahRiven(unittest.TestCase):
    def test_proposal(self):
        with tempfile.TemporaryDirectory(prefix="eidolon-noah_riven-") as tmp:
            directory = Path(tmp)
            generate(directory)
            chapter_three(directory)
            exe = directory / ("probe.exe" if os.name == "nt" else "probe")
            source = Path(__file__).parent / "first_descent" / "noah_riven.cpp"
            flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            if os.environ.get("ENTRY_SANITIZE") == "1":
                flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                          "-fno-omit-frame-pointer", "-no-pie"]
            subprocess.run([os.environ.get("CXX", "c++"), *flags, "-I", directory,
                            "-I", FIXTURE, "-I", SRC, source, "-o", exe], check=True)
            subprocess.run([exe, *evidence()], check=True)


if __name__ == "__main__":
    unittest.main()
