"""Opt-in joint rehearsal. Supply trusted checkout roots for the five draft PRs.

python3 -B tests/first_descent/rehearse_sequence.py --sources DIR170 DIR163 DIR165 DIR168 DIR173
No merges, engine, slot IO or game telemetry. Eight in-memory producer writes
and five test-fixture writes remain separate until a runtime contract exists.
"""
import argparse
from itertools import permutations
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ITEMS = {"J": "drawing", "K": "clothes", "L": "birth_record"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_first_read(row, session, language, phase, confirmed):
    """Only accept the requested visit's state before any new action."""
    numbers = {"session": session, "chapter": 2, "cursor": 6, "revision": 0}
    require(isinstance(row, dict) and
            all(type(row.get(k)) is int and row[k] == v for k, v in numbers.items()),
            "unexpected C6 checkpoint or session at first read")
    require(row.get("case") == "joint" and row.get("language") == language and
            row.get("result") == "loaded" and "target" in row and row["target"] is None,
            "expected the initial C6 load before input")
    require(row.get("phase") == phase and row.get("remaining") == [] and
            row.get("before") == row.get("after") == confirmed,
            "C6 scene does not match the previous checkpoint")


def adapter(path, start, end):
    text = path.read_text(encoding="utf-8")
    require(text.count(end) == 1 and (not start or text.count(start) == 1),
            f"review extraction of {path.name}")
    return text[text.index(start):text.index(end)]


def compile_producer(tmp, locate):
    sys.path[:0] = [str(ROOT / "tests"), str(locate("test_anomaly_return.py").parent)]
    from test_chapter_four_handoff import FIXTURE, SRC, generate
    from test_anomaly_return import floor_adapter

    generate(tmp)
    floor_adapter(tmp)
    blocks = [
        adapter(locate("first_descent/anomaly_return.cpp"), "", "int main()"),
        adapter(locate("first_descent/guild_report.cpp"), "enum class Place", "int main()"),
        adapter(locate("first_descent/noah_riven.cpp"), "using Items =", "struct Marker"),
    ]
    (tmp / "adapters.inc").write_text("\n".join(blocks), encoding="utf-8")
    exe = tmp / ("sequence.exe" if os.name == "nt" else "sequence")
    flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic"]
    if os.environ.get("ENTRY_SANITIZE") == "1":
        flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                  "-fno-omit-frame-pointer", "-no-pie"]
    subprocess.run([os.environ.get("CXX", "c++"), *flags, "-I", tmp, "-I", SRC, "-I", FIXTURE,
                    HERE / "sequence.cpp", "-o", exe], check=True)
    return exe


def home(folder, worker, language, ids, order):
    def visit(session, actions):
        request = dict(case="joint", session=session, language=language, actions=actions)
        child = subprocess.run([sys.executable, "-I", "-B", worker], input=json.dumps(request),
                               cwd=folder, capture_output=True, text=True, timeout=10)
        require(child.returncode == 0, child.stderr)
        return [json.loads(row) for row in child.stdout.splitlines()]

    actions = [dict(target="door"), dict(target="meeting", line=ids[8][1])]
    for i, item in enumerate(order):
        actions.append(dict(target=ITEMS[item], line=ids[10 + 2 * i][1]))
    rows = visit(1, actions)
    require(rows, "missing C6 first read")
    check_first_read(rows[0], 1, language, "door", [])
    require([r["result"] for r in rows] == ["loaded"] + ["written"] * 5, "expected H/I plus three writes")
    seen = set()
    for row, event in zip(rows[1:], actions):
        require(row["before"] == sorted(seen) and event["target"] == row["target"], "wrong receipt")
        if row["target"] in ITEMS.values():
            seen.add(row["target"])
        require(row["after"] == sorted(seen), "wrong evidence delta")
        require((row["chapter"], row["cursor"], row["revision"]) == (2, 6, 0), "premature reveal")
    loaded, = visit(2, [])
    check_first_read(loaded, 2, language, "answer", sorted(ITEMS.values()))
    return loaded["after"]


def route(folder, exe, reader, worker, language, order, choice):
    run = subprocess.run([sys.executable, "-B", reader, "--lang", language, "--order", order,
                          "--reply", choice, "--ids"], capture_output=True, text=True, check=True, timeout=10)
    ids = [(int(s), int(n)) for s, n in re.findall(r"^ch_02_sc_(\d+)_dl_(\d+) ", run.stdout, re.M)]
    require(len(ids) == 31 and ids[12:21] == [(4, i) for i in range(1, 10)], "check meeting dialogue")
    expected = [(7, 2 * "JKL".index(k) + i) for k in order for i in (1, 2)]
    require(ids[21:27] == expected, "wrong object order")
    require(ids[27:] == [(7, n) for n in (7, 8, int(choice), 11)], "wrong acknowledgement")
    guild = [str(100 * scene + line) for scene, line in ids[:12]]
    with subprocess.Popen([exe, *guild], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as producer:
        try:
            checkpoint = producer.stdout.readline().split()
            require(checkpoint == ["2", "6", "0"], "producer did not reach C6")
            fixture = dict(zip(("chapter", "cursor", "revision"), map(int, checkpoint)), revealed=False)
            (folder / "veyr-test-snapshot.json").write_text(json.dumps(fixture), encoding="utf-8")
            evidence = home(folder, worker, language, ids[12:27], order)
            response = evidence + [str(line) for _, line in ids[27:]]
            result, _ = producer.communicate(" ".join(response) + "\n", timeout=10)
            require(producer.returncode == 0 and result.strip() == "8 meet_riven", "C7 mismatch")
        finally:
            if producer.poll() is None:
                producer.kill()
                producer.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", nargs="+", type=Path, default=[ROOT])
    roots = [p.resolve() / "tests" for p in parser.parse_args().sources]

    def locate(name):
        matches = {p / name for p in roots if (p / name).is_file()}
        require(len(matches) == 1, f"provide exactly one source for {name}")
        return matches.pop()

    with tempfile.TemporaryDirectory(prefix="eidolon-joint-") as directory:
        tmp = Path(directory)
        exe = compile_producer(tmp, locate)
        reader = locate("first_descent/readthrough.py")
        worker = locate("first_descent/veyr_resume.py")
        count = 0
        for lang in ("it", "en"):
            for order in permutations("JKL"):
                for choice in ("009", "010"):
                    with tempfile.TemporaryDirectory(dir=tmp) as folder:
                        route(Path(folder), exe, reader, worker, lang, "".join(order), choice)
                    count += 1
        print(f"{count} routes to meet_riven. Per route: 8 simulated campaign writes + 5 fixture writes.")


if __name__ == "__main__":
    main()
