// Second-day trip only. A request is not evidence that the map opened.
#include "entrance.inc"

static void CheckEntrance(bool proposal)
{
    WorldFixture.Level = "ValdrisPrologue";
    Save initial;
    initial.Chapter = 3;
    initial.FirstDescentCursor = 7;
    initial.RealityRevision = 1;
    initial.Flags.Add("family_original");
    initial.Flags.Add("chapter_1_resolved");
    initial.Flags.Add("chapter_2_resolved");
    initial.Flags.Add("noah_present");
    initial.Memories.Add("family_before_noah");
    initial.Gold = 31;
    initial.Relationships["noah"] = 4;
    auto& slot = Store::Slots[CampaignSlot()];
    slot = initial;
    Harness run;
    CHECK(run.Source.LoadCampaign() && IsNoahCheckpoint(run.Source));
    auto& gate = run.Guild.Trip;
    auto unchanged = [&]()
    {
        CHECK(Store::Attempts == 0 && Store::Writes == 0);
        CHECK(Fields(run.Active()) == Fields(initial) && Fields(slot) == Fields(initial));
    };
    if (proposal)
    {
        run.Touch(Descent); // greeting still open in the separate scene model
        CHECK(Store::Travel.empty() && gate.Pending == 0);
        gate.Greeted = true;
    }
    run.Touch(Descent + 1);
    CHECK(Store::Travel.empty());
    FPackageName::Available = false;
    run.Touch(Descent);
    CHECK(Store::Travel.empty() && !run.Guild.PromptOverride.IsEmpty());
    CHECK(gate.Pending == 0);
    FPackageName::Available = true;
    run.Touch(Descent);
    run.Touch(Descent);
    CHECK(run.Guild.PromptOverride.IsEmpty());
    for (const auto& target : Store::Travel) CHECK(target == AbyssMap);
    std::cerr << (proposal ? "proposal" : "checkout") << " two inputs -> "
              << Store::Travel.size() << " requests\n";
    unchanged();
    if (!proposal)
    {
        CHECK(!Store::Travel.empty());
        return;
    }
    CHECK(Store::Travel.size() == 1 && gate.Pending);
    const auto first = gate.Pending;
    UWorld unrelated;
    CHECK(!gate.Failed(&unrelated, first));
    CHECK(!gate.Arrived(first, "/Game/Eidolon/Maps/AbyssFloor002"));
    run.Touch(Descent);
    CHECK(Store::Travel.size() == 1);
    CHECK(gate.Failed(&WorldFixture, first));
    CHECK(gate.Greeted && !gate.Pending);
    std::cout << "travel_failed\n";
    run.Touch(Descent);
    const auto second = gate.Pending;
    CHECK(second && second != first && Store::Travel.size() == 2);
    CHECK(!gate.Failed(&WorldFixture, first) && !gate.Arrived(first, AbyssMap));
    run.Touch(Descent);
    CHECK(Store::Travel.size() == 2 && Store::Travel.back() == AbyssMap);
    CHECK(gate.Arrived(second, AbyssMap));
    CHECK(!gate.Arrived(second, AbyssMap) && !gate.Failed(&WorldFixture, second));
    run.Touch(Descent);
    CHECK(Store::Travel.size() == 2);
    unchanged();
    std::cout << "arrived\n";
}

int main(int argc, char** argv)
{
    CHECK(argc == 2);
    const std::string mode(argv[1]);
    CHECK(mode == "checkout" || mode == "proposal");
    CheckEntrance(mode == "proposal");
}
