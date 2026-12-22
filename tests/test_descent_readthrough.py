"""Coverage, branch order and cancellation for the #111 text rehearsal."""
from itertools import permutations
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "first_descent"))
import readthrough as script


def distinct(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


class Readthrough(unittest.TestCase):
    def test_source_alignment(self):
        contract = json.loads(script.CONTRACT.read_bytes())
        draft = json.loads(script.DRAFT.read_bytes(), object_pairs_hook=distinct)
        self.assertEqual(draft["status"], "draft_review_required")
        scenes = ("005", "003", "006", "004", "007")
        ids = ["ch_02_sc_" + scene for scene in scenes]
        order, = (c["scenes"] for c in contract["chapter_order"] if c["chapter"] == 2)
        self.assertEqual(order[-5:], ids)
        shots = script.ROOT / "docs/studio/art/animation/first_descent_shots.json"
        cues = [cue for s in json.loads(shots.read_bytes())["scenes"]
                if s["id"] in ids for cue in s["dialogue_ids"]]
        self.assertEqual(cues, list(draft["lines"]))
        self.assertEqual(len(cues), 32)
        rows = [r for r in contract["dialogue"] if r["id"] in cues]
        self.assertCountEqual([r["id"] for r in rows], cues)
        book = (script.SCREENPLAY / "act-01/chapter-02.md").read_text(encoding="utf-8")
        for row in rows:
            ref = row["id"]
            self.assertIn(f'- {ref} — {row["speaker"]}: «{row["it"]}»', book)
            self.assertIsNone(row["en"], f"review draft override at {ref}")
            self.assertTrue(draft["lines"][ref].strip())
        self.assertIn("three years ago", draft["lines"][script.key(7, 5)])

    def test_twenty_four_routes(self):
        campaign = json.loads(script.CAMPAIGN.read_bytes())
        third, = (c for c in campaign["chapters"] if c["id"] == 3)
        for lang in ("it", "en"):
            for order in permutations("JKL"):
                for reply in ("A", "B"):
                    with self.subTest(lang=lang, order=order, reply=reply):
                        actions = iter(order)
                        rows = []

                        def choose(kind, prompt, options):
                            if kind == "item":
                                return next(actions)
                            return reply if kind == "reply" else ""

                        script.perform(lang, choose, lambda ref, text: rows.append((ref, text)))
                        refs = [ref for ref, text in rows if ref]
                        expected = [script.key(s, i) for s, n in [(5, 5), (3, 2), (6, 5), (4, 9)]
                                    for i in range(1, n + 1)]
                        for item in order:
                            i = 1 + "JKL".index(item) * 2
                            expected.extend((script.key(7, i), script.key(7, i + 1)))
                        expected.extend(script.key(7, i) for i in (7, 8, 9 if reply == "A" else 10, 11))
                        self.assertEqual(refs, expected + ["campaign.3.1", "campaign.3.2"])
                        for ref, text in rows[:13]:
                            self.assertNotIn("Noah", text)
                        suffix = "_en" if lang == "en" else ""
                        for (_, text), line in zip(rows[-2:], third["dialogue"]):
                            self.assertIn(line["text" + suffix], text)
                        self.assertIn("Big brother!" if lang == "en" else "Fratellone!", rows[13][1])

    def test_interactive_retry_and_reread(self):
        # Postpone rest, open the door, read L, cancel K, reread L, finish J then K.
        commands = ["", "", "", "r", "", "", "", "x", "l", "", "k", "r", "l",
                    "j", "", "k", "", "b", "r", "", ""]
        process = subprocess.run([sys.executable, "-B", script.__file__, "--ids"],
                                 input="\n".join(commands) + "\n", text=True, capture_output=True,
                                 timeout=5, check=True)
        ids = re.findall(r"ch_02_sc_007_dl_(\d{3})", process.stdout)
        self.assertEqual(list(map(int, ids)), [5, 6, 3, 4, 5, 6, 1, 2, 3, 4, 7, 8, 10, 11])
        self.assertIn("Da confermare  K >", process.stdout)
        self.assertEqual(process.stdout.count("campaign.3.1"), 1)
        self.assertIn("Rimani nel dormitorio", process.stdout)
        self.assertIn("Rimani con la famiglia", process.stdout)


if __name__ == "__main__":
    unittest.main()
