"""Check the shared project and the map-specific Eidolon campaign without Unreal."""
import json
from pathlib import Path

import create_first_descent_floor as floor
import create_valdris_prologue as surface

ROOT = Path(__file__).resolve().parents[1]


def validate_project(project):
    assert any(m["Name"] == "Eidolon" and m["Type"] == "Runtime" for m in project["Modules"]), "Eidolon"
    assert any(p["Name"] == "EnhancedInput" and p["Enabled"] is True for p in project["Plugins"]), "EnhancedInput"
    source = ROOT / "Source"
    for target in ("LaGola.Target.cs", "LaGolaEditor.Target.cs"):
        assert '"Eidolon"' in (source / target).read_text(encoding="utf-8"), target
    assert "EnhancedInput" in (source / "Eidolon/Eidolon.Build.cs").read_text(encoding="utf-8")

    # The shared project's global GameMode belongs to a different route.
    for recipe, package, mode in (
        (surface, "ValdrisPrologue", "EidolonValdrisPrologueGameMode"),
        (floor, "AbyssFloor001", "EidolonAbyssFloorGameMode"),
    ):
        assert recipe.MAP_PACKAGE == "/Game/Eidolon/Maps/" + package, package
        assert recipe.MODE_CLASS == "/Script/Eidolon." + mode, mode
    for name in ("EidolonCharacter", "EidolonGameMode", "EidolonArenaEnemy", "EidolonArenaHUD",
                 "EidolonCampaignSubsystem", "World/EidolonValdrisPrologueGameMode", "EidolonAbyssFloorGameMode"):
        header = source / "Eidolon" / (name + ".h")
        assert header.is_file() and header.with_suffix(".cpp").is_file(), name
        assert header.stem + ".generated.h" in header.read_text(encoding="utf-8"), name


def validate_campaign(campaign):
    chapters = campaign["chapters"]
    assert [c["id"] for c in chapters] == list(range(1, 27))
    assert sorted(set(c["act"] for c in chapters)) == list(range(1, 11))
    assert all(c["target"] >= 0 and c["objective"] for c in chapters)
    assert {e["id"] for e in campaign["endings"]} == {"custodian", "origin", "guild", "freedom"}
    assert chapters[6]["target"] == 100
    print("Campaign manifest validated. Runtime requires a separate test.")

    assert all(len(c["dialogue"]) >= 2 and all(d["speaker"] and d["text"] for d in c["dialogue"]) for c in chapters)
    assert all(e["epilogue"] for e in campaign["endings"])
    assert len(campaign["endings"]) == 4
    print("All 26 chapter dialogue records and four epilogues present.")

    for chapter in chapters:
        for key in ("title_en", "region_en", "objective_it"):
            assert chapter[key].strip(), (chapter["id"], key)
        for dialogue in chapter["dialogue"]:
            assert dialogue["speaker_en"].strip() and dialogue["text_en"].strip(), chapter["id"]
    for ending in campaign["endings"]:
        assert ending["title_en"].strip() and ending["epilogue_en"].strip(), ending["id"]
    print("Italian and English campaign text validated for all chapters and endings.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Disable PYTHONOPTIMIZE and -O. Source validation uses assertions.")
    validate_project(json.loads((ROOT / "LaGola.uproject").read_text(encoding="utf-8")))
    print("Validated the Eidolon module and Valdris and AbyssFloor001 map recipes.")
    validate_campaign(json.loads((ROOT / "Content/Eidolon/Data/campaign.json").read_text(encoding="utf-8")))
