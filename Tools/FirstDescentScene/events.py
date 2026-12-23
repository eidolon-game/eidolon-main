"""Check one untrimmed #246 log offline. Human play, visibility and sound require the recording."""
import argparse
from collections import Counter
from dataclasses import dataclass
import math
from pathlib import Path
import re

CLIPS = {"Jump", "Dodge", "Light", "Hit"}
TAG = re.compile(r"\bEIDOLON_(SCENE|MINUTE)\s+")
PAIR = re.compile(r"(\w+)=([^\s]+)")


def number(record, key):
    value = float(record[key])
    if not math.isfinite(value):
        raise ValueError("nonfinite " + key)
    return value


def records(lines):
    last = {"SCENE": 0., "MINUTE": 0.}
    for line_no, line in enumerate(lines, 1):
        tag = TAG.search(line)
        if not tag:
            continue
        stream = tag[1]
        pairs = PAIR.findall(line[tag.end():])
        row = dict(pairs)
        if row.get("event") in {"camera", "sample"} and stream == "SCENE":
            continue
        try:
            if len(row) != len(pairs) or not row["event"]:
                raise ValueError
            t = number(row, "t")
            if t < last[stream]:
                raise ValueError
            last[stream] = t
        except (KeyError, ValueError):
            raise ValueError(f"{stream} malformed or time reversed at line {line_no}") from None
        row.update(line=line_no, time=t)
        yield stream, row


def route(rows, check):
    # The minute clock only advances on valid game ticks. Do not compare it to world time.
    visits = {}
    movement = None
    for r in rows:
        event = r["event"]
        if event == "movement_reset":
            check(movement is not None and "ready" not in visits, "unexpected movement reset")
            movement = None
            continue
        if event == "movement":
            check(movement is None and "ready" not in visits, "movement restart without reset")
            movement = r
            continue
        check(event not in visits, "duplicate minute " + event)
        visits[event] = r
    if movement:
        visits["movement"] = movement
    expected = {"entry", "jump", "land", "dodge", "checkpoint", "movement", "ready", "spawn", "defeat", "exit"}
    check(visits.keys() == expected, "minute markers " + ", ".join(sorted(expected ^ visits.keys())))
    if not expected <= visits.keys():
        return visits
    for chain in ("entry jump land dodge movement", "entry checkpoint movement ready spawn defeat exit"):
        order = [visits[name]["line"] for name in chain.split()]
        check(order == sorted(order), "minute order " + chain)
    for name, row in visits.items():
        owner = "spawn" if name in {"spawn", "defeat"} else "entry"
        check(row["id"] == visits[owner]["id"] and int(row["id"]) > 0, "actor changed at " + name)
    check(visits["entry"]["id"] != visits["spawn"]["id"], "same player and crawler")
    check(visits["exit"]["time"] - visits["entry"]["time"] >= 60., "less than 60 s in room")
    check(visits["ready"]["time"] - movement["time"] >= 14.9999, "movement under 15 s")
    for event, centre, radius in (("entry", 100, 40), ("movement", 1100, 40), ("spawn", 1500, 0)):
        r = visits[event]
        check(math.hypot(number(r, "x") - centre, number(r, "y") - 500) <= radius + .01, event + " position")
    end = visits["exit"]
    check(2055 <= number(end, "x") < 3200 and abs(number(end, "y") - 500) <= 33, "exit position")
    return visits


@dataclass
class Swing:
    identifier: str
    start: float
    action: str
    ready: bool
    contact: float | None = None
    contact_line: int = 0
    blocked: bool = False


def audit(lines):
    findings, events, minute = [], [], []

    def check(test, why):
        if not test:
            findings.append(why)

    for stream, row in records(lines):
        (minute if stream == "MINUTE" else events).append(row)
    path = route(minute, check)
    counts = Counter(r["event"] for r in events)
    for name in ("begin", "equipped", "spawn", "gate_released", "gate_open_pose", "exit"):
        check(counts[name] == 1, name + " count")
    for name in ("clip_missing_or_incompatible", "equipment_missing_or_incompatible", "clip_unavailable",
                 "clip_lost", "gate_fallback", "sound_failed", "sound_unavailable"):
        check(not counts[name], name)
    check(events and events[0]["event"] == "begin", "incomplete start")
    check(Counter(r["detail"] for r in events if r["event"] == "clip_bound") == Counter(CLIPS),
          "need four distinct bindings")
    expected, sounds = Counter(), Counter()
    accepted, requested, advanced, inputs = {}, {}, set(), {}
    seen, windup, bitten = {}, {}, set()
    hits = misses = 0
    health = 60.4
    pending = None
    swing_count = 0
    hurt = reaction = None
    jump = None
    landed = recovered = hit_reaction = False
    for r in events:
        event, t, line = r["event"], r["time"], r["line"]
        desc = r.get("detail", "")
        serial = r.get("action")
        if event == "sound_spawned":
            sounds[t, desc] += 1
        # The gate can settle after a fast crossing. Audio closes on first exit.
        if event == "gate_open_pose":
            check("gate_released" in seen and t - seen["gate_released"] >= 68 / 60 - .001, "gate pose clock")
        if "exit" in seen:
            continue
        if event == "equipped":
            check(desc == "Valdris02", "unexpected weapon")
        elif event == "input":
            inputs[desc] = t
        elif event == "accepted":
            check(desc in inputs and desc in CLIPS - {"Hit"}, "accept without input " + desc)
            if desc != "Jump":
                check(inputs.get(desc) == t, "stale input " + desc)
            inputs.pop(desc, None)
            check(serial and serial not in accepted and serial not in requested, "duplicate action")
            accepted[serial] = desc
            if desc == "Jump":
                check(jump is None, "second jump before landing")
                jump = serial
                expected[t, "jump"] += 1
            if desc == "Dodge":
                expected[t, "dodge"] += 1
            if desc == "Light":
                check("equipped" in seen and not pending, "overlapping or unequipped swing")
                swing_count += 1
                check(r["swing"] == str(swing_count), "missing or repeated attack")
                ready = "ready" in path and path["ready"]["line"] < line
                pending = Swing(r["swing"], t, serial, ready)
        elif event == "clip_requested":
            # Motion.Begin increments once per action, including an involuntary Hit.
            check(serial == str(len(requested) + 1) and desc in CLIPS, "missing or repeated clip action")
            if desc == "Hit":
                # TakeDamage calls Hurt before the enemy reports the bite in the same tick.
                reaction = (serial, r["bite"], t)
            else:
                check(accepted.get(serial) == desc, "clip without matching acceptance " + desc)
            requested[serial] = desc
        elif event == "clip_advanced":
            check(serial == str(len(requested)) and requested.get(serial) == desc and serial not in advanced,
                  "unrequested, stale or repeated clip " + desc)
            advanced.add(serial)
            if desc == "Hit" and hurt and serial == hurt[0] and 0 <= t - hurt[1] <= .25:
                hit_reaction = True
        elif event == "land":
            check(jump is not None and jump in advanced and serial == jump, "landing before jump clip")
            landed = True
            jump = None
            expected[t, "land"] += 1
        elif event == "release" and desc == "Dodge":
            check(accepted.get(serial) == desc and serial in advanced, "dodge recovery without clip")
            recovered = True
        elif event == "spawn":
            check(path.get("spawn", {}).get("line", line) < line, "missing minute spawn")
        elif event == "windup":
            check("spawn" in seen and "gate_released" not in seen, "late or early windup")
            check(r["bite"] == str(len(windup) + 1) and len(windup) == len(bitten), "missing or repeated windup")
            windup[r["bite"]] = t
            expected[t, "windup"] += 1
        elif event == "bite":
            i = r["bite"]
            check(i in windup and t - windup[i] >= .549 and i not in bitten and "gate_released" not in seen,
                  "bite order")
            bitten.add(i)
            amount = number(r, "applied")
            expected[t, "bite"] += 1
            check(r["guard"] in {"0", "1"} and not (r["guard"] == "1" and not amount), "invalid guard")
            if amount:
                check(r["range"] == r["clear"] == "1", "invalid bite damage")
                check(amount == (3. if r["guard"] == "1" else 12.), "unexpected bite amount")
                expected[t, "damage"] += 1
                if r["guard"] == "1":
                    expected[t, "parry"] += 1
                elif reaction and reaction[1:] == (i, t):
                    hurt = (reaction[0], t)
        elif event in ("blade_contact", "sword_result", "cancel"):
            if not pending or pending.identifier != r["swing"]:
                findings.append("unknown or resolved attack")
                continue
            age = t - pending.start
            visible = pending.action in advanced
            if event == "blade_contact":
                check(serial == pending.action and visible and .199 <= age <= .321, "contact clock or clip")
                check("spawn" in seen and desc in {"eligible", "blocked"}, "invalid blade contact")
                if desc == "eligible":
                    check(pending.contact is None, "duplicate contact")
                    pending.contact = t
                    pending.contact_line = line
                else:
                    pending.blocked = True
                continue
            expected[t, "sword"] += 1
            if event == "cancel":
                check(pending.contact is None, "cancel after contact")
            else:
                amount = number(r, "applied")
                check(visible, "unseen swing")
                if amount:
                    hits += 1
                    check(health > 0 and abs(amount - min(20., health)) < .01, "unexpected enemy health delta")
                    health -= amount
                    check(("gate_released" in seen) == (health < .01), "gate not on lethal hit")
                    check(pending.contact == t and r["contact"] == "1", "damage without eligible blade")
                    expected[t, "damage"] += 1
                else:
                    check(age >= .3199 and pending.contact is None and r["contact"] == "0", "invalid miss")
                    if not pending.blocked and pending.ready and "spawn" not in seen:
                        misses += 1
            pending = None
        elif event == "gate_released":
            defeat = path.get("defeat", {}).get("line", line)
            check(pending and pending.contact == t and pending.contact_line < defeat < line, "unearned gate")
            expected[t, "gate_open"] += 1
        elif event == "exit":
            check("gate_released" in seen and hits == 4 and line < path.get("exit", {}).get("line", line),
                  "exit order")
            expected[t, "exit"] += 1
        seen[event] = t
    check(landed and recovered and jump is None, "incomplete movement")
    check(all(requested.get(i) == name for i, name in accepted.items()), "accepted action without clip")
    check(not pending, "unfinished swing")
    check(hit_reaction, "no unguarded reaction after bite")
    check(hits == 4 and abs(health) < .01 and misses, "need complete duel and pre-spawn miss")
    check(any(name == "step" for _, name in sounds), "no footsteps")
    for key in sorted(set(sounds) | set(expected)):
        if key[1] != "step":
            check(sounds[key] == expected[key], f"{key[0]:.4f} {key[1]} audio count")
    return hits, misses, findings


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8-sig", errors="replace") as stream:
            success, empty, issues = audit(stream)
    except (ValueError, KeyError, OSError):
        parser.exit(2, "Unreadable or malformed visit. Use one complete local #246 log.\n")
    print("Damage events", success, "Pre-spawn misses", empty)
    print("Only event ordering. Check real video, audio, inputs, frame times and profile separately.")
    for issue in issues:
        print("Review", issue)
    raise SystemExit(bool(issues))
