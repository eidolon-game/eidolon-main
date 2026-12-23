"""Audit one local, untrimmed scene log. This cannot attest human input, pixels or sound."""
import argparse
from collections import Counter
import math
from pathlib import Path
import re


def audit(lines):
    findings, events = [], []
    def check(test, why):
        if not test:
            findings.append(why)

    def number(record, key):
        value = float(record[key])
        if not math.isfinite(value):
            raise ValueError("nonfinite " + key)
        return value

    for line in lines:
        if "EIDOLON_SCENE " not in line:
            continue
        r = dict(re.findall(r"(\w+)=([^\s]+)", line.split("EIDOLON_SCENE ", 1)[1]))
        if r["event"] not in {"camera", "sample"}:
            events.append(r)
    counts = Counter(r["event"] for r in events)
    for name in ("begin", "equipped", "spawn", "gate_released", "gate_open_pose", "exit"):
        check(counts[name] == 1, name + " count")
    for name in ("clip_missing_or_incompatible", "equipment_missing_or_incompatible", "clip_unavailable",
                 "clip_lost", "gate_fallback", "sound_failed", "sound_unavailable"):
        check(not counts[name], name)
    check(events and events[0]["event"] == "begin", "incomplete start")
    last = -1.
    actions, active, requested, advanced = {}, set(), {}, set()
    seen, windup, bitten, accepted, sounds = set(), {}, set(), set(), set()
    hits = misses = 0
    health = 60.4
    hit_reaction = False
    last_hurt = None
    for r in events:
        event = r["event"]
        desc = r.get("detail", "")
        t = number(r, "t")
        check(t >= last, "time reversed")
        last = t
        if event == "input":
            active.add(desc)
        elif event == "accepted":
            check(desc in active, "accept without input " + desc)
            active.discard(desc)
            accepted.add(desc)
            if desc == "Light":
                i = r["swing"]
                check(i not in actions, "duplicate attack")
                actions[i] = [t, r["action"], False, False]
        elif event == "clip_requested":
            requested[r["action"]] = desc
        elif event == "clip_advanced":
            check(requested.get(r["action"]) == desc, "unrequested clip " + desc)
            advanced.add((r["action"], desc))
            if desc == "Hit" and last_hurt is not None and 0 <= t - last_hurt <= .25:
                hit_reaction = True
        elif event == "land":
            check("Jump" in accepted, "landing before jump")
        elif event == "windup":
            check("spawn" in seen and "gate_released" not in seen, "late or early windup")
            check(r["bite"] not in windup, "duplicate windup")
            windup[r["bite"]] = t
        elif event == "bite":
            i = r["bite"]
            check(i in windup and t - windup[i] >= .549 and i not in bitten, "bite order")
            bitten.add(i)
            amount = number(r, "applied")
            check(0 <= amount <= 12, "invalid bite")
            if amount:
                check(r["range"] == r["clear"] == "1", "invalid bite damage")
                if r["guard"] == "0":
                    last_hurt = t
        elif event in ("blade_contact", "sword_result", "cancel"):
            i = r["swing"]
            if i not in actions:
                findings.append("unknown attack")
                continue
            start, serial, contact, resolved = actions[i]
            check(not resolved, "repeated resolution")
            if event == "blade_contact":
                check(.199 <= t - start <= .321 and (serial, "Light") in advanced, "contact clock")
                if desc == "eligible":
                    actions[i][2] = True
            elif event == "cancel":
                actions[i][3] = True
            else:
                actions[i][3] = True
                amount = number(r, "applied")
                check((serial, "Light") in advanced, "unseen swing")
                check(0 <= amount <= 20, "invalid sword damage")
                if amount:
                    hits += 1
                    check(abs(amount - min(20., health)) < .01, "unexpected enemy health delta")
                    health -= amount
                    check(("gate_released" in seen) == (health < .01), "gate not on lethal hit")
                    check(contact and r["contact"] == "1" and "spawn" in seen and .199 <= t - start <= .321,
                          "damage without eligible blade")
                elif r["contact"] == "0":
                    misses += 1
        elif event == "sound_spawned":
            sounds.add(desc)
        elif event == "gate_released":
            check("spawn" in seen and any(a[2] and not a[3] for a in actions.values()), "unearned gate")
        elif event == "gate_open_pose":
            check("gate_released" in seen, "gate before release")
        elif event == "exit":
            check("gate_released" in seen and hits > 0, "exit order")
        seen.add(event)
    check({"Jump", "Dodge", "Light"} <= accepted and "land" in seen, "incomplete movement")
    check({"Jump", "Dodge", "Light", "Hit"} <= {name for _, name in advanced}, "incomplete clips")
    check(all(a[3] for a in actions.values()), "unfinished swing")
    check(hit_reaction, "no unguarded reaction after bite")
    check(hits == 4 and abs(health) < .01 and misses, "need complete duel and miss")
    check({"jump", "land", "dodge", "sword", "damage", "windup", "bite", "gate_open", "exit"} <= sounds,
          "incomplete audio requests")
    return hits, misses, findings


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    with args.log.open(encoding="utf-8-sig", errors="replace") as stream:
        success, empty, issues = audit(stream)
    print("Damage events", success, "Misses", empty)
    print("Only event ordering. Check real video, audio, inputs, frame times and profile separately.")
    for issue in issues:
        print("Review", issue)
    raise SystemExit(bool(issues))
