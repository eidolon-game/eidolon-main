"""Portable proposal for #111, H-L only. One Python process per visit.

Read a synthetic fixture from the test's temporary working directory. The JSON
is test data, never a UE save layout. No production slot or event identifiers
are assigned here. A command represents a confirmed response by default.
"""
import json
from pathlib import Path
import sys


FIXTURE = Path("veyr-test-snapshot.json")
REPLIES = {"door": 0, "meeting": 9, "drawing": 2, "clothes": 4, "birth_record": 6}
EVIDENCE = frozenset(("drawing", "clothes", "birth_record"))
NIGHT = {"chapter": 2, "cursor": 6, "revision": 0, "revealed": False}
FINISHED = {"chapter": 3, "cursor": 7, "revision": 1, "revealed": True}
COMMAND_TYPES = {"target": str, "line": int, "reachable": bool, "confirmed": bool, "deny": bool}


def validate_commands(actions):
    """Keep shorthand commands, but never coerce supplied fields or ignore a typo."""
    if type(actions) is not list:
        raise ValueError("expected a list of commands")
    for action in actions:
        if type(action) is not dict or "target" not in action:
            raise ValueError("expected a command with a target")
        for key, value in action.items():
            if type(value) is not COMMAND_TYPES.get(key):
                raise ValueError(f"unknown command field or invalid type: {key}")


def read_scene(snapshot):
    """No scene data on old C6 means before H. Old C7 remains terminal."""
    if type(snapshot) is not dict:
        raise ValueError("invalid test snapshot")
    checkpoint = {k: v for k, v in snapshot.items() if k != "scene"}
    if (checkpoint not in (NIGHT, FINISHED) or
            any(type(v) is not type(NIGHT[k]) for k, v in checkpoint.items())):
        raise ValueError("inconsistent checkpoint")
    if checkpoint == FINISHED:
        if "scene" in snapshot:
            raise ValueError("unexpected pending scene")
        return "meet_riven", []
    if "scene" not in snapshot:
        return "door", []
    scene = snapshot["scene"]
    if type(scene) is not dict or set(scene) != {"phase", "confirmed"}:
        raise ValueError("invalid scene")
    items = scene["confirmed"]
    if (type(items) is not list or any(type(i) is not str or i not in EVIDENCE for i in items)
            or len(items) != len(set(items))):
        raise ValueError("invalid evidence")
    if scene["phase"] == "house_ready" and not items:
        return "meeting", []
    if scene["phase"] != "met":
        raise ValueError("evidence before meeting")
    return ("answer" if set(items) == EVIDENCE else "inspect"), sorted(items)


def propose(snapshot, action):
    phase, items = read_scene(snapshot)
    target = action["target"]
    if (not action.get("reachable", True) or not action.get("confirmed", True)
            or target not in REPLIES or action.get("line", REPLIES[target]) != REPLIES[target]):
        return None
    if phase == "door" and target == "door":
        stage = "house_ready"
    elif phase == "meeting" and target == "meeting":
        stage = "met"
    elif phase == "inspect" and target in EVIDENCE and target not in items:
        stage = "met"
        items = sorted([*items, target])
    else:
        return None
    candidate = dict(snapshot, scene={"phase": stage, "confirmed": items})
    read_scene(candidate)
    return candidate


def persist(candidate):
    path = FIXTURE.with_suffix(".pending")
    pending = path.open("xb")
    try:
        with pending:
            pending.write(json.dumps(candidate).encode())
        path.replace(FIXTURE)
    except OSError:
        path.unlink(missing_ok=True)
        raise


def visit(case, session, language, actions):
    validate_commands(actions)
    state = json.loads(FIXTURE.read_bytes())

    def record(target, result, before):
        phase, after = read_scene(state)
        remaining = sorted(EVIDENCE.difference(after)) if phase == "inspect" else []
        print(json.dumps(dict(case=case, session=session, language=language, target=target,
                              result=result, before=before, after=after, phase=phase,
                              remaining=remaining, chapter=state["chapter"],
                              cursor=state["cursor"], revision=state["revision"])), flush=True)

    record(None, "loaded", read_scene(state)[1])
    for action in actions:
        before = read_scene(state)[1]
        candidate = propose(state, action)
        if candidate is None:
            result = "ignored"
        elif action.get("deny", False):
            result = "write_failed"
        else:
            try:
                persist(candidate)
            except OSError:
                result = "write_failed"
            else:
                state = candidate
                result = "written"
        record(action["target"], result, before)


if __name__ == "__main__":
    try:
        visit(**json.load(sys.stdin))
    except (ValueError, KeyError, TypeError) as error:
        sys.exit(f"invalid fixture: {error}")
