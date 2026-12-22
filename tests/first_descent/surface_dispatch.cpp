#include "floor.inc"

// Proposal only. The simulator uses the travel request number as an attempt
// token. A real failure callback would need to identify the originating world
// and attempt. Never consume a pending arrival on the destination map.
bool Harness::TravelFailed(const UWorld* origin, std::size_t issued)
{
    if (!origin || origin != Source.GetGameInstance()->GetWorld() ||
        origin->Level != "AbyssFloor001" || issued == 0 || issued != Store::Travel.size() ||
        Source.CurrentChapter().Id != 2 || Source.GetFirstDescentCursor() != SurfaceStep ||
        !Source.HasPendingFirstDescentSurfaceReturn()) return false;
    Source.bFirstDescentReturnRequested = false;
    return true;
}

int main(int argc, char** argv)
{
    CHECK(argc == 2);
    Save input;
    input.Chapter = 2;
    input.FirstDescentCursor = 4;
    input.Flags.Add("chapter_1_resolved");
    input.Inventory["torch"] = 2;
    auto& slot = Store::Slots[CampaignSlot()];
    slot = input;
    WorldFixture.Level = "AbyssFloor001";
    Harness run;
    auto& campaign = run.Source;
    CHECK(campaign.LoadCampaign());
    AEidolonAbyssFloorGameMode floor(campaign);
    floor.Interactions.Nearby = SurfaceStep;
    floor.Tap();
    floor.Tap();
    CHECK(!Store::Travel.empty() && Store::Travel.front() == SurfaceMap);
    CHECK(Fields(run.Active()) == Fields(input) && Fields(slot) == Fields(input));
    CHECK(Store::Attempts == 0 && campaign.HasPendingFirstDescentSurfaceReturn());
    std::cout << argv[1] << " C4: two distinct taps, requests=" << Store::Travel.size() << '\n';
    if (std::string_view(argv[1]) == "observe") return 0;
    CHECK(std::string_view(argv[1]) == "propose" && Store::Travel.size() == 1);

    // A failure in a different world must leave the guard set.
    UWorld other;
    other.Level = WorldFixture.Level;
    CHECK(!run.TravelFailed(&other, 1));
    floor.Tap();
    CHECK(Store::Travel.size() == 1);
    CHECK(run.TravelFailed(&WorldFixture, 1));
    CHECK(!run.TravelFailed(&WorldFixture, 1));
    CHECK(!campaign.HasPendingFirstDescentSurfaceReturn() && Store::Attempts == 0);
    CHECK(Fields(run.Active()) == Fields(input) && Fields(slot) == Fields(input));

    // The failed attempt can be retried. A stale error must not cancel it.
    floor.Tap();
    CHECK(Store::Travel.size() == 2 && Store::Travel.back() == SurfaceMap);
    CHECK(!run.TravelFailed(&WorldFixture, 1));
    floor.Tap();
    CHECK(Store::Travel.size() == 2 && campaign.HasPendingFirstDescentSurfaceReturn());
    WorldFixture.Level = "ValdrisPrologue";
    Store::RejectWrite = true;
    CHECK(!campaign.CompleteFirstDescentSurfaceReturn());
    CHECK(!run.TravelFailed(&WorldFixture, 2));
    CHECK(Store::Attempts == 1 && Store::Writes == 0 && campaign.HasPendingFirstDescentSurfaceReturn());
    CHECK(Fields(run.Active()) == Fields(input) && Fields(slot) == Fields(input));
    Store::RejectWrite = false;
    run.Touch(Descent);
    Save arrived = input;
    arrived.FirstDescentCursor = 5;
    CHECK(!campaign.HasPendingFirstDescentSurfaceReturn());
    CHECK(!campaign.CompleteFirstDescentSurfaceReturn());
    CHECK(Fields(run.Active()) == Fields(arrived) && Fields(slot) == Fields(arrived));
    CHECK(Store::Attempts == 2 && Store::Writes == 1 && Store::Travel.size() == 2);
    std::cout << "Retry after travel failure, retry after write failure, one C5.\n";
}
