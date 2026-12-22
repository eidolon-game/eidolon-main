// Includes the three test adapters, never their standalone main functions.
#include "adapters.inc"

int main(int argc, char** argv)
{
    CHECK(argc == 13);
    auto& slot = Store::Slots[CampaignSlot()];
    slot.Flags.Add("family_original");
    slot.Inventory["torch"] = 2;
    slot.Gold = 31;
    const Save initial = slot;
    Harness run;
    auto& campaign = run.Source;
    CHECK(campaign.LoadCampaign() && campaign.BeginValdrisFirstDescent());
    const auto commit = [&](int step)
    {
        CHECK(campaign.CommitFirstDescentEvent(MakeEvent(step)));
        CHECK(Store::Writes == step + 2 && slot.FirstDescentCursor == step + 1);
    };
    commit(0);
    WorldFixture.Level = "AbyssFloor001";
    commit(ArrivalStep);
    commit(EncounterStep); // Synthetic receipt. No combat or Windows driver.
    AEidolonAbyssFloorGameMode floor(campaign);
    floor.Tap();
    CHECK(floor.bAnomalyObserved && Store::Writes == 4);
    floor.Tap();
    CHECK(Store::Writes == 5 && slot.FirstDescentCursor == 4);
    floor.Interactions.Nearby = SurfaceStep;
    floor.Tap();
    CHECK(Store::Travel.size() == 1 && Store::Travel.back() == SurfaceMap);
    WorldFixture.Level = "ValdrisPrologue";
    CHECK(campaign.CompleteFirstDescentSurfaceReturn());
    CHECK(Store::Writes == 6 && slot.FirstDescentCursor == 5);

    Visit guild{campaign};
    for (int i = 1; i < argc; ++i)
    {
        const int id = std::stoi(argv[i]); // scene * 100 + line
        CHECK(guild.Confirm(i <= 5 ? Place::Desk : Place::Dorm, id / 100, id % 100));
    }
    CHECK(Store::Attempts == 6 && guild.Rest(Place::Dorm));
    Save night = initial;
    night.Chapter = 2;
    night.FirstDescentCursor = 6;
    night.Flags.Add("chapter_1_resolved");
    CHECK(Store::Writes == 7 && Fields(slot) == Fields(night) && Fields(run.Active()) == Fields(night));
    // Keep this instance alive while Python runs the separate H-L fixture.
    std::cout << slot.Chapter << ' ' << slot.FirstDescentCursor << ' ' << slot.RealityRevision << std::endl;
    Items items(3);
    Lines reply{};
    for (auto& item : items) CHECK(std::cin >> item);
    for (auto& line : reply) CHECK(std::cin >> line);
    CHECK(Fields(run.Active()) == Fields(night) && Fields(slot) == Fields(night));
    CHECK(Answer(campaign, true, items, reply, true));

    Save closed = night;
    closed.Chapter = 3;
    closed.FirstDescentCursor = 7;
    closed.RealityRevision = 1;
    closed.Flags.Add("chapter_2_resolved");
    closed.Flags.Add("noah_present");
    closed.Memories.Add("family_before_noah");
    CHECK(Store::Writes == 8 && Store::Attempts == 8 && Fields(slot) == Fields(closed));
    CHECK(Fields(run.Active()) == Fields(closed));
    Harness resumed;
    CHECK(resumed.Source.LoadCampaign() && IsNoahCheckpoint(resumed.Source));
    CHECK(Fields(resumed.Active()) == Fields(closed) && Store::Attempts == 8);
    std::cout << "8 meet_riven\n";
}
