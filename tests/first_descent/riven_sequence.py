"""C7 rehearsal for #189. Intermediate marks belong to the test, never a UE slot."""
from dataclasses import dataclass, replace
from pathlib import Path
import re


SCRIPT = (Path(__file__).resolve().parents[2] /
          "docs/studio/narrative/screenplay/act-01/chapter-03.md")


def dialogue():
    text = SCRIPT.read_text(encoding="utf-8")
    rows = re.findall(r"^- ch_03_sc_(005|001|006)_dl_(\d{3}) — (.+)$", text, re.M)
    lines = {(int(scene), int(number)): line for scene, number, line in rows}
    expected = {(scene, i + 1) for scene, count in ((5, 4), (1, 6), (6, 4))
                for i in range(count)}
    if len(rows) != len(expected) or lines.keys() != expected:
        raise ValueError("review the C7 script and branches")
    return lines


@dataclass(frozen=True)
class Mark:
    """Only confirmed progress. Legacy C7 starts with no lines read."""
    read: int = 0
    won: bool = False
    choice: str = ""

    def __post_init__(self):
        if (type(self.read) is not int or not 0 <= self.read <= 12 or
                type(self.won) is not bool or self.choice not in ("", "a", "b") or
                (self.read < 6 and self.won) or (self.read > 6 and not self.won) or
                (self.read < 10 and self.choice) or (self.read > 10 and not self.choice)):
            raise ValueError("inconsistent C7 rehearsal mark")

    def line(self):
        if self.read < 4:
            return 5, self.read + 1
        if self.read == 6 and not self.won:
            return None
        if self.read < 10:
            return 1, self.read - 3
        if self.choice and self.read < 12:
            return 6, self.read - 9 + (2 if self.choice == "b" else 0)
        return None


class Sequence:
    """Commands model separate presses. A held key never confirms the next line."""

    def __init__(self, mark=Mark()):
        self.mark = mark
        self.reload()

    def reload(self):
        self.floor = self.talking = self.held = False
        self.enemy = self.pending_victory = False

    @property
    def step(self):
        m = self.mark
        if m.read == 12:
            return "return"
        if m.read >= 4 and not self.floor:
            return "travel"
        if self.pending_victory:
            return "retry_victory"
        if self.enemy:
            return "fight"
        if m.read == 6 and not m.won:
            return "spawn"
        if not self.talking:
            return "noah" if m.read < 4 else "riven"
        return "line" if m.line() else "choose"

    @property
    def subtitle(self):
        return self.mark.line() if self.step == "line" else None

    def press(self, action, save, *, reachable=True, safe=True, alive=True):
        if not alive:
            self.reload()
            return "reload"
        if not reachable or not safe or action == "cancel":
            # Keep tracking the button while the conversation is suspended.
            # Re-entering range must not turn a held input into a new press.
            self.held = action != "release"
            self.talking = False
            return "paused"
        if action == "release":
            self.held = False
            return "released"
        if self.held or self.step == "return":
            return "ignored"
        self.held = True
        step, m = self.step, self.mark
        if step == "travel" and action == "arrived":
            self.floor = True
            return "arrived"
        if step in ("noah", "riven") and action == step:
            self.talking = True
            return "talk"
        if step == "spawn" and action == "spawned":
            self.enemy = True
            return "spawned"
        # This is an external combat result, never a dialogue confirmation.
        if step == "fight" and action == "kael_defeated_active":
            self.enemy = False
            self.pending_victory = True
            step = "retry_victory"
        elif step == "retry_victory" and action != "retry":
            return "ignored"
        if step == "retry_victory":
            candidate = replace(m, won=True)
        elif step == "choose" and action in ("a", "b"):
            candidate = replace(m, choice=action)
        elif step == "line" and action == "confirm":
            candidate = replace(m, read=m.read + 1)
        else:
            return "ignored"

        if save(candidate) is not True:
            return "write_failed"
        self.mark = candidate
        self.pending_victory = False
        if candidate.read in (4, 6, 12):
            self.talking = False
        # Proposed Quest signal. The checkout writes a flag, not this event.
        return "riven_conversation" if candidate.read == 12 else "saved"

    def tap(self, action, save, **context):
        self.press("release", save)
        return self.press(action, save, **context)


def rehearse():
    """Walk the Italian working script. No filesystem writes or game connections."""
    lines = dialogue()
    run = Sequence()
    commands = {
        "noah": ("Alla soglia. Rivolgiti a Noah.", "noah"),
        "travel": ("Raggiungi l’imbocco e simula l’arrivo al piano.", "arrived"),
        "riven": ("Avvicinati a Riven e parlagli.", "riven"),
        "spawn": ("Un solo Strisciante compare nella sala.", "spawned"),
        "fight": ("Simula la vittoria di Kael sullo Strisciante attivo.", "kael_defeated_active"),
        "retry_victory": ("Riprova a registrare la vittoria.", "retry"),
    }
    print("C7 · Prova di lettura IT con combattimento e salvataggi simulati.")
    print("Invio per proseguire, x per interrompere, r per riaprire, "
          "f per simulare un errore di scrittura, q per uscire.")
    fail = False
    while run.step != "return":
        if run.subtitle:
            prompt, action = lines[run.subtitle], "confirm"
        elif run.step == "choose":
            prompt, action = f"A  {lines[6, 1]}\nB  {lines[6, 3]}", None
        else:
            prompt, action = commands[run.step]
        print(prompt)
        try:
            key = input("A o B > " if action is None else "> ").strip().lower()
        except EOFError:
            return
        if key == "q":
            return
        if key == "r":
            run = Sequence(run.mark)
            continue
        if key == "f":
            fail = True
            print("La prossima scrittura fallirà.")
            continue
        if key == "x":
            run.tap("cancel", lambda _: True)
            continue
        if (action is None and key not in ("a", "b")) or (action and key):
            continue
        result = run.tap(action or key, lambda _: not fail)
        if result == "write_failed":
            fail = False
            print("Conferma non salvata. Riprova.")
    print("Colloquio concluso. Torna in superficie.")


if __name__ == "__main__":
    rehearse()
