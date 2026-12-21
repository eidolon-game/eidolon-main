"""Casi sintetici per il lettore della ripresa. Nessuna sessione di gioco."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/qa_win64"))
try:
    import ripresa
finally:
    sys.path.pop(0)


PROFILE = "C" * 32
SLOT = f"EidolonQA_{PROFILE}.sav"
CHECKPOINT = b"slot sintetico per il lettore"
MOVE = "EIDOLON_QA event=move map=ValdrisPrologue cm=105"
BUILD = "LogInit: Build Configuration: Development"
EXIT = "LogExit: Exiting."


def logs(guild=False, editor=False):
    """Traccia minima indipendente dal codice di controllo."""
    def session(pid, actions):
        restart = pid == 202
        run = ("B" if restart else "A") * 32
        identity = f"profile={PROFILE} run={run} pid={pid}"
        events = [f"EIDOLON_QA event=start {identity} ticks={pid}",
                  f"EIDOLON_QA event=slot occupied={int(restart)}", *actions]
        if editor:
            events.append(f"[VALDRIS] pass={'Resume' if restart else 'Register'} result=PASS")
        events.append(f"EIDOLON_QA event=stop {identity} ticks={pid+10}")
        lines = [BUILD, "LogInit: Command Line: LaGola.uproject /Game/Eidolon/Maps/ValdrisPrologue"
                 f" -EidolonAuthoredCampaign -EidolonSmokeLog -EidolonSmokeProfile={PROFILE.lower()} -GolaLeggera",
                 *(f"[00]LogTemp: Display: {event}" for event in events), EXIT]
        return ("\r\n".join(lines) + "\r\n").encode("utf-8-sig")

    play = ["EIDOLON_QA event=map name=ValdrisPrologue chapter=1 cursor=0 objective=veyr_farewell",
            "EIDOLON_CHECKPOINT operation=written chapter=2 cursor=0 revision=0",
            MOVE, "EIDOLON_CHECKPOINT operation=written chapter=2 cursor=1 revision=0",
            "EIDOLON_QA event=completed objective=guild_register chapter=2 cursor=1"]
    if not guild:
        play += ["EIDOLON_QA event=map name=AbyssFloor001 chapter=2 cursor=1 objective=abyss_floor_1",
                 *(f"EIDOLON_CHECKPOINT operation=written chapter=2 cursor={i} revision=0" for i in range(2, 6)),
                 "EIDOLON_QA event=map name=ValdrisPrologue chapter=2 cursor=5 objective=dormitory_night",
                 "EIDOLON_CHECKPOINT operation=written chapter=2 cursor=6 revision=0",
                 "EIDOLON_CHECKPOINT operation=written chapter=3 cursor=7 revision=1",
                 "EIDOLON_QA event=completed objective=noah_reveal chapter=3 cursor=7"]
    state = "chapter=2 cursor=1" if guild else "chapter=3 cursor=7"
    goal = "abyss_floor_1" if guild else "meet_riven"
    resume = [f"EIDOLON_CHECKPOINT operation=loaded {state} revision={int(not guild)}",
              f"EIDOLON_QA event=map name=ValdrisPrologue {state} objective={goal}"]
    return session(101, play), session(202, resume)


class Ripresa(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=tempfile.gettempdir(), prefix="B3-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.before, self.after = [self.root / folder / SLOT for folder in ("prima", "dopo")]
        for copy in (self.before, self.after):
            copy.parent.mkdir()
            copy.write_bytes(CHECKPOINT)
        self.copies = ["--save-before", str(self.before), "--save-after", str(self.after)]

    def cli(self, pair, *flags, status=0):
        paths = [self.root / name for name in ("Register.log", "Resume.log")]
        for path, data in zip(paths, pair):
            path.write_bytes(data)
        output = io.StringIO()
        with redirect_stdout(output):
            code = ripresa.main([*(str(p) for p in paths), *flags])
        self.assertEqual(code, status, output.getvalue())
        self.assertNotIn(PROFILE, output.getvalue())
        self.assertNotIn(self.root.name, output.getvalue())
        result = json.loads(output.getvalue())
        self.assertEqual(result["esito"], "OK" if status == 0 else "KO")
        return result

    def test_noah_and_pre_riven_restart(self):
        pair = logs()
        result = self.cli(pair, *self.copies)
        self.assertEqual(result["checkpoint_sha256"], sha256(CHECKPOINT).hexdigest())
        self.assertEqual(result["log_sha256"], [sha256(log).hexdigest() for log in pair])
        self.assertEqual(result["writes"], 8)
        self.assertEqual(result["net_movement_cm"], 105)
        self.assertEqual(result["gilda"], "guild_register")
        self.assertEqual(result["noah"], "noah_reveal")
        self.assertEqual(result["restored_state"], dict(chapter="3", cursor="7", revision="1"))
        self.assertEqual(result["restored"]["objective"], "meet_riven")
        self.assertEqual(result["playtest"], "pending human review")

    def test_short_route_never_certifies_noah(self):
        pair = logs(guild=True)
        result = self.cli(pair, "--registro", *self.copies)
        self.assertEqual(result["writes"], 2)
        self.assertEqual(result["noah"], "NON ESEGUITO")
        self.assertEqual(result["restored"]["objective"], "abyss_floor_1")
        self.cli(pair, *self.copies, status=1)
        self.cli(logs(), "--registro", *self.copies, status=1)

    def test_editor_receipt_is_bound_to_both_logs(self):
        pair = logs(guild=True, editor=True)
        receipt = self.root / "esito.json"
        data = dict(ripresa.campaign.check(*pair), runtime="UnrealEditor -game",
                    checkpoint_sha256=sha256(CHECKPOINT).hexdigest().upper())
        args = ["--registro", str(receipt)]
        receipt.write_text(json.dumps(data), encoding="utf-8-sig")
        result = self.cli(pair, *args)
        self.assertEqual(result["prova_slot"], "ricevuta Editor")
        self.assertEqual(result["noah"], "NON ESEGUITO")
        self.cli(logs(guild=True), *args, status=1)
        self.cli((pair[0], logs(guild=True)[1]), "--registro", *self.copies, status=1)
        self.cli((pair[0], pair[1] + b"\n"), *args, status=1)
        receipt.write_text('{"runtime":"Win64",' + json.dumps(data)[1:], encoding="utf-8")
        self.cli(pair, *args, status=1)
        for patch in (dict(runtime="Win64"), dict(checkpoint_sha256="0"*64),
                      dict(checkpoint_sha256=sha256(b"").hexdigest()), dict(restored={}),
                      dict(shutdown_and_restart=1)):
            receipt.write_text(json.dumps(dict(data, **patch)), encoding="utf-8")
            self.cli(pair, *args, status=1)

    def test_each_event_required_exactly_once(self):
        for i, log in enumerate(logs()):
            for row in log.splitlines(keepends=True):
                if b"EIDOLON_" not in row:
                    continue
                for replacement in (b"", row * 2):
                    pair = list(logs())
                    pair[i] = log.replace(row, replacement)
                    with self.subTest(i=i, event=row, duplicate=bool(replacement)), self.assertRaises(ValueError):
                        ripresa.verify(*pair, before=self.before, after=self.after)

    def test_distinct_sessions_and_exact_load(self):
        first, second = logs()
        for old, new in ((PROFILE, "D"*32), (PROFILE.lower(), "d"*32), ("B"*32, "A"*32),
                         ("B"*32, "a"*32), ("pid=202", "pid=101"), ("pid=202", "pid=0101"),
                         ("ticks=202", "ticks=111"), ("occupied=1", "occupied=0"),
                         ("operation=loaded", "operation=written"), ("revision=1", "revision=0"),
                         ("cursor=7", "cursor=6"), ("meet_riven", "abyss_floor_1")):
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                ripresa.verify(first, second.replace(old.encode(), new.encode()),
                               before=self.before, after=self.after)
        rewritten = second.replace(b"EIDOLON_QA event=stop",
                                   b"EIDOLON_CHECKPOINT operation=written chapter=3 cursor=7 revision=1\r\n"
                                   b"[00]LogTemp: Display: EIDOLON_QA event=stop")
        self.cli((first, rewritten), *self.copies, status=1)

    def test_incomplete_or_wrong_campaign(self):
        first, second = logs()
        for old, new in ((BUILD, "LogInit: Build Configuration: Shipping"), (EXIT, ""),
                         ("veyr_farewell", "other"), ("cm=105", "cm=99"), ("cm=105", "cm=9999"),
                         ("guild_register", "other"), ("AbyssFloor001", "Gola"),
                         ("written", "write_failed"), ("noah_reveal", "other"),
                         ("dormitory_night", "other"), ("LogTemp: Display:", "LogTemp: Warning:")):
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                ripresa.verify(first.replace(old.encode(), new.encode()), second,
                               before=self.before, after=self.after)
        launch = f"{BUILD}\nLogLoad: LoadMap: /Game/Eidolon/Maps/ValdrisPrologue\n{EXIT}\n".encode()
        self.cli((launch, second), *self.copies, status=1)
        self.cli((first, launch), *self.copies, status=1)
        for marker in ("[RIPRESA] id=12345 letto=1", "[PARTITA] FINE: piano raggiunto",
                       "LogLoad: LoadMap: /Game/LaGola/Maps/Gola", "LogLoad: Game class is 'GolaGameMode'",
                       "EidolonAuthoredCampaign01.sav", "LaGola_0.sav", "EidolonQA_" + "E"*32 + ".sav",
                       "LoadGameFromSlot EidolonCampaign01", "LogInit: Command Line: -partita -partitadio",
                       "LogTemp: Error: inatteso", "Fatal error!", "Checkpoint write blocked because",
                       "[VALDRIS] pass=Register result=PASS"):
            with self.subTest(marker=marker), self.assertRaises(ValueError):
                ripresa.verify(first + marker.encode(), second, before=self.before, after=self.after)

    def test_return_movement_and_shared_project_names(self):
        first, second = logs()
        written = b"[00]LogTemp: Display: EIDOLON_CHECKPOINT operation=written chapter=2 cursor=6"
        move = f"[00]LogTemp: Display: {MOVE}\r\n".encode()
        first = first.replace(written, move + written)
        common = f"LogInit: LaGola.exe LaGola.uproject -GolaLeggera {SLOT}\n".encode()
        self.cli((first + common, second + common), *self.copies)
        self.cli((first.replace(written, move + written), second), *self.copies, status=1)

    def test_movement_after_registration_cannot_prove_walk_to_guild(self):
        first, second = logs()
        move = f"[00]LogTemp: Display: {MOVE}\r\n".encode()
        target = b"[00]LogTemp: Display: EIDOLON_QA event=map name=AbyssFloor001"
        late = first.replace(move, b"").replace(target, move + target)
        self.cli((late, second), *self.copies, status=1)

    def test_only_two_dedicated_independent_copies(self):
        for guild in (False, True):
            cases = [self.before, self.root / "SaveGames" / SLOT,
                     self.root / "LaGola_0.sav", self.root / "EidolonAuthoredCampaign01.sav",
                     self.root / ("EidolonQA_" + "D"*32 + ".sav")]
            for other in cases:
                other.parent.mkdir(exist_ok=True)
                other.write_bytes(CHECKPOINT)
                with self.subTest(guild=guild, other=other.name), self.assertRaises(ValueError):
                    ripresa.verify(*logs(guild), registration=guild, before=self.before, after=other)
            for changed in (b"", CHECKPOINT + b"0"):
                self.after.write_bytes(changed)
                with self.assertRaises(ValueError):
                    ripresa.verify(*logs(guild), registration=guild, before=self.before, after=self.after)

    def test_cli_rejects_mixed_or_missing_evidence(self):
        for flags in ([], self.copies[:2], ["--registro"], ["--registro", "esito.json", *self.copies]):
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exit_code:
                ripresa.main(["Register.log", "Resume.log", *flags])
            self.assertEqual(exit_code.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
