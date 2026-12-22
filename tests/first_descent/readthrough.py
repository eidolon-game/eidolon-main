"""Offline script review for #111. No game state, audio, timing or save files.

Interactive: python3 -B tests/first_descent/readthrough.py --lang en
Transcript:  python3 -B tests/first_descent/readthrough.py --order LJK --reply 010 --ids
"""
import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCREENPLAY = ROOT / "docs/studio/narrative/screenplay"
CONTRACT = SCREENPLAY / "first-descent-contract.json"
DRAFT = Path(__file__).with_name("en_review.json")
CAMPAIGN = ROOT / "Content/Eidolon/Data/campaign.json"
PAIRS = {"J": (1, 2), "K": (3, 4), "L": (5, 6)}


def key(scene, line):
    return f"ch_02_sc_{scene:03}_dl_{line:03}"


def perform(language, choose, show):
    """Emit the actual line ID and its text, or an empty ID for a stage cue."""
    en = language == "en"
    lines = {row["id"]: row for row in json.loads(CONTRACT.read_bytes())["dialogue"]}
    draft = json.loads(DRAFT.read_bytes())
    chapter, = (c for c in json.loads(CAMPAIGN.read_bytes())["chapters"] if c["id"] == 3)

    def tr(it, english):
        return english if en else it

    def say(scene, numbers):
        for number in numbers:
            ref = key(scene, number)
            row = lines[ref]
            name = row["speaker"]
            words = row["it"]
            if en:
                name = draft["speakers"].get(name, name)
                words = draft["lines"][ref]
            show(ref, f"{name}  «{words}»")

    def confirm(prompt):
        return choose("confirm", prompt + tr("  [Invio] conferma · [R] ripensa",
                                             "  [Enter] confirm · [R] reconsider"), ("", "R")) == ""

    show("", tr("Lettura di prova · nessun salvataggio", "English draft for review · no game saves"))
    for scene, length, label in (
        (5, 5, tr("Gilda · torna a rapporto", "Guild · report back")),
        (3, 2, tr("Dormitorio · entra", "Dormitory · go inside")),
        (6, 5, tr("Esamina il letto", "Inspect your bunk")),
    ):
        choose("next", label + tr("  [Invio]", "  [Enter]"), ("",))
        say(scene, range(1, length + 1))
    while not confirm(tr("Riposare?", "Rest now?")):
        show("", tr("Rimani nel dormitorio.", "You stay in the dormitory."))

    choose("next", tr("Mattina · apri la porta dei Veyr  [Invio]",
                      "Morning · open the Veyr front door  [Enter]"), ("",))
    say(4, range(1, 10))
    while not confirm(tr("Esaminare la stanza?", "Look around the room?")):
        show("", tr("Rimani accanto a Elara.", "You stay by Elara."))

    confirmed = set()
    labels = tr("[J] disegno · [K] abiti · [L] registro", "[J] drawing · [K] clothes · [L] birth record")
    while len(confirmed) < len(PAIRS):
        missing = " ".join(k for k in PAIRS if k not in confirmed)
        target = choose("item", labels + tr("  Da confermare  ", "  Still to confirm  ") + missing, tuple(PAIRS))
        say(7, PAIRS[target])
        if target in confirmed:
            show("", tr("Già esaminato.", "Already inspected."))
        elif confirm(tr("Confermare il reperto?", "Confirm this finding?")):
            confirmed.add(target)

    say(7, (7, 8))
    reply = choose("reply", tr("[A] Scusati · [B] Chiedi un momento",
                               "[A] Apologize · [B] Ask for a moment"), ("A", "B"))
    say(7, (9 if reply == "A" else 10, 11))
    while not confirm(tr("Concludere il dialogo?", "End the conversation?")):
        show("", tr("Rimani con la famiglia.", "You stay with your family."))

    # Stop at the existing two-line exchange. No new chapter-three event.
    choose("next", tr("Primo piano · parla con Riven  [Invio]",
                      "First floor · speak to Riven  [Enter]"), ("",))
    suffix = "_en" if en else ""
    for index, row in enumerate(chapter["dialogue"], 1):
        show(f"campaign.3.{index}", f'{row["speaker" + suffix]}  «{row["text" + suffix]}»')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("it", "en"), default="it")
    parser.add_argument("--order", type=str.upper, help="JKL permutation for non-interactive review")
    parser.add_argument("--reply", choices=("009", "010"))
    parser.add_argument("--ids", action="store_true")
    args = parser.parse_args()
    if args.reply and not args.order:
        parser.error("--reply requires --order")
    if args.order is not None and sorted(args.order) != sorted(PAIRS):
        parser.error("--order requires a permutation of JKL")
    order = iter(args.order or "")

    def choose(kind, prompt, options):
        if args.order:
            if kind == "item":
                return next(order)
            if kind == "reply":
                return "B" if args.reply == "010" else "A"
            return ""
        while True:
            value = input("\n" + prompt + " > ").strip().upper()
            if value in options:
                return value

    def show(ref, text):
        print(f"{ref}  {text}" if args.ids and ref else text)

    try:
        perform(args.lang, choose, show)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
