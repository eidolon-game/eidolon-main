// Separate the request to travel from the actual level load, which needs UE.
static bool Italian = false;
static bool MapAvailable = false;
#include "riven.inc"

struct RivenExit : AEidolonAbyssFloorGameMode
{
    CampaignType& State;
    AActor Companion, Exit;

    explicit RivenExit(CampaignType& state) : State(state)
    {
        Riven.Actor = &Companion;
        SurfaceExit.Actor = &Exit;
    }
    void Touch(const AActor& actor)
    {
        EidolonQuest::Nearby = &actor;
        InteractOnSecondDay(State, Store::Player);
        EidolonQuest::Nearby = nullptr;
    }
    const CampaignType* GetCampaign() const { return &State; }
    FString Prompt() const
    {
#include "prompt.inc"
        CHECK(false); // unexpected chapter
    }
};

static void CheckExit(const TArray<FString>& dialogue, bool propose)
{
    MapAvailable = false;
    Store::Travel.clear();
    WorldFixture.Level = "ValdrisPrologue";
    Save home;
    home.Chapter = 2;
    home.FirstDescentCursor = 6;
    home.Flags.Add("family_original");
    home.Flags.Add("chapter_1_resolved");
    home.Gold = 25;
    home.Relationships["noah"] = 4;
    auto& slot = Store::Slots[CampaignSlot()];
    slot = home;
    Harness run(dialogue);
    CHECK(Answer(run.Campaign, true, {"drawing", "clothes", "birth_record"}, {7, 8, 9, 11}, true));
    const int writes = Store::Writes, attempts = Store::Attempts;
    Save spoken = slot;
    spoken.Flags.Add("chapter_3_riven_spoken");
    WorldFixture.Level = "AbyssFloor001";
    RivenExit scene(run.Campaign);
    scene.Touch(scene.Exit);
    CHECK(scene.FloorNotice.IsEmpty() && Store::Travel.empty());
    for (const auto& line : dialogue)
    {
        scene.Touch(scene.Companion);
        CHECK(scene.RivenDialogue == line);
    }
    CHECK(Store::Attempts == attempts);
    scene.Touch(scene.Companion);
    CHECK(Fields(slot) == Fields(spoken) && Fields(run.Active()) == Fields(spoken));
    const FString normal = Italian ? "Torna in superficie." : "Return to the surface.";
    const FString warning = Italian ? "Valdris non è disponibile. Interagisci per riprovare."
                                    : "Valdris is unavailable. Interact to retry.";
    CHECK(scene.Prompt() == normal);
    scene.Touch(scene.Companion); // out of reach of exit
    CHECK(scene.Prompt() == normal && Store::Travel.empty());
    for (int i = 0; i < 2; ++i)
    {
        scene.Touch(scene.Exit);
        CHECK(scene.Prompt() == (propose ? warning : normal));
        CHECK(Store::Travel.empty());
        CHECK(Fields(slot) == Fields(spoken) && Fields(run.Active()) == Fields(spoken));
    }
    MapAvailable = true;
    scene.Touch(scene.Exit);
    CHECK(scene.FloorNotice.IsEmpty() && scene.Prompt() == normal);
    CHECK(Store::Travel.size() == 1 && Store::Travel.front() == SurfaceMap);
    Harness reread(dialogue);
    CHECK(Fields(slot) == Fields(spoken) && Fields(run.Active()) == Fields(spoken));
    CHECK(Fields(reread.Active()) == Fields(spoken));
    CHECK(Store::Attempts == attempts + 1 && Store::Writes == writes + 1);
    std::cout << (Italian ? "IT" : "EN") << " missing map x2: "
              << (propose ? "retry notice" : "unchanged prompt")
              << ", restored: 1 request, 1 conversation saved, 29 fields preserved\n";
}

int main(int argc, char** argv)
{
    CHECK(argc == 2);
    const std::string mode(argv[1]);
    CHECK(mode == "checkout" || mode == "proposal");
    const std::vector<FString> dialogue[] = {
#include "conversation.inc"
    };
    for (int i = 0; i < 2; ++i)
    {
        Italian = i == 0;
        TArray<FString> lines;
        lines.assign(dialogue[i].begin(), dialogue[i].end());
        CheckExit(lines, mode == "proposal");
    }
}
