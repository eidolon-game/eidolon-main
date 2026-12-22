#include "services.h"
#include "producer.inc"
#include <iostream>

#define CHECK(test) do { if (!(test)) { std::cerr << __LINE__ << ": " #test "\n"; std::exit(1); } } while (false)
using Store = UGameplayStatics;

#include "Quest/EidolonInteractionRange.h"
#include "harness.inc"
#include "floor_constants.inc"

const FName NAME_None{};
const char* FloorText(const char* en, const char*) { return en; }

struct ATargetPoint
{
    int Index;
};
struct Target
{
    ATargetPoint Actor;
    bool Present = true;
    const ATargetPoint* Get() const { return Present ? &Actor : nullptr; }
    bool IsValid() const { return Present; }
};
struct Reach
{
    bool Visible = true;
    int Nearby = AnomalyStep;
    double Distance = 170.05;
    bool CanReachTarget(const AEidolonCharacter&, const ATargetPoint& target, int index, double range) const
    {
        return Visible && Nearby == index && target.Index == index &&
            EidolonQuest::IsWithinInteractionRange(Distance * Distance, range);
    }
    bool CanInteract(const AEidolonCharacter& player, const ATargetPoint& target, int index,
                     const EidolonFirstDescent::Event& event, double range) const
    {
        return EidolonFirstDescent::Advance(index, event) &&
            CanReachTarget(player, target, index, range);
    }
};

struct AEidolonAbyssFloorGameMode
{
    CampaignType& Campaign;
    explicit AEidolonAbyssFloorGameMode(CampaignType& source) : Campaign(source) {}
    Reach Interactions;
    Target Anomaly{{AnomalyStep}}, SurfaceExit{{SurfaceStep}}, Gate{{-1}};
    bool bFloorBound = true, bAnomalyObserved = false, Held = false;
    int DefeatedCrawlers = 0, CrawlerCount = 2;
    FString FloorNotice;

    CampaignType* GetCampaign() { return &Campaign; }
    bool IsActivePlayer(AEidolonCharacter* p) const { return p == &Store::Player; }
    void UpdateGate(int cursor) { CHECK(EidolonFirstDescent::OpenTutorialGate(2, cursor)); }
    void SpawnNextCrawler() { CHECK(false); }
    void ArriveAtFloor(CampaignType&, AEidolonCharacter&) { CHECK(false); }
    void InteractOnSecondDay(CampaignType&, AEidolonCharacter&) { CHECK(false); }
    bool CommitStep(CampaignType&, int);
    void Interact(AEidolonCharacter*);

    // Model Started on a rising edge. This does not run Enhanced Input.
    void Input(bool down)
    {
        if (down && !Held) Interact(&Store::Player);
        Held = down;
    }
    void Tap()
    {
        Input(false);
        Input(true);
        Input(false);
    }
};

#include "floor_methods.inc"

int main()
{
    Save expected;
    expected.Chapter = 2;
    expected.FirstDescentCursor = 3;
    expected.Flags.Add("chapter_1_resolved");
    expected.Gold = 31;
    auto& slot = Store::Slots[CampaignSlot()];
    slot = expected;
    WorldFixture.Level = "AbyssFloor001";
    Harness run;
    auto& campaign = run.Source;
    CHECK(campaign.LoadCampaign());
    const auto verify = [&](int attempts, int writes, bool pending)
    {
        CHECK(Fields(run.Active()) == Fields(expected) && Fields(slot) == Fields(expected));
        CHECK(Store::Attempts == attempts && Store::Writes == writes);
        CHECK(campaign.HasPendingFirstDescentSurfaceReturn() == pending);
    };

    {
        AEidolonAbyssFloorGameMode floor(campaign);
        floor.Anomaly.Present = false;
        floor.Tap();
        floor.Anomaly.Present = true;
        floor.Interactions.Distance = 180.01;
        floor.Tap();
        floor.Interactions.Distance = 180;
        floor.Interactions.Visible = false;
        floor.Tap();
        floor.Interactions.Visible = true;
        floor.Interact(nullptr);
        CHECK(!floor.bAnomalyObserved);
        for (int tick = 0; tick < 120; ++tick) floor.Input(true);
        CHECK(floor.bAnomalyObserved);
        floor.Interactions.Nearby = SurfaceStep;
        floor.Tap();
        CHECK(Store::Travel.empty());
        verify(0, 0, false);
    }

    // Re-enter after an interrupted observation. No durable C4 yet.
    CHECK(campaign.LoadCampaign());
    AEidolonAbyssFloorGameMode floor(campaign);
    CHECK(!floor.bAnomalyObserved);
    floor.Tap();
    CHECK(floor.bAnomalyObserved);
    floor.Interactions.Visible = false;
    floor.Tap();
    floor.Interactions.Visible = true;
    verify(0, 0, false);
    Store::RejectWrite = true;
    floor.Tap();
    CHECK(floor.bAnomalyObserved && !floor.FloorNotice.IsEmpty());
    verify(1, 0, false);
    Store::RejectWrite = false;
    floor.Tap();
    CHECK(!floor.bAnomalyObserved && floor.FloorNotice.IsEmpty());
    expected.FirstDescentCursor = 4;
    floor.Tap(); // still at the anomaly
    verify(2, 1, false);
    floor.Interactions.Nearby = SurfaceStep;
    FPackageName::Available = false;
    floor.Tap();
    CHECK(Store::Travel.empty() && !floor.FloorNotice.IsEmpty());
    verify(2, 1, false);
    FPackageName::Available = true;
    floor.Tap();
    CHECK(Store::Travel.size() == 1 && Store::Travel.back() == SurfaceMap);
    CHECK(!campaign.CompleteFirstDescentSurfaceReturn()); // still on the floor
    verify(2, 1, true);

    // Reload on the surface before arrival was acknowledged. No request survives.
    WorldFixture.Level = "ValdrisPrologue";
    CHECK(campaign.LoadCampaign() && !campaign.CompleteFirstDescentSurfaceReturn());
    verify(2, 1, false);
    run.Touch(Descent);
    CHECK(Store::Travel.size() == 2 && Store::Travel.back() == AbyssMap);
    WorldFixture.Level = "AbyssFloor001";
    AEidolonAbyssFloorGameMode resumed(campaign);
    resumed.Interactions.Nearby = SurfaceStep;
    resumed.Tap();
    CHECK(Store::Travel.size() == 3 && Store::Travel.back() == SurfaceMap);
    verify(2, 1, true);

    // Simulate the arrival callback, then let Valdris Interact handle retries.
    WorldFixture.Level = "ValdrisPrologue";
    Store::RejectWrite = true;
    CHECK(!campaign.CompleteFirstDescentSurfaceReturn());
    run.Touch(Registration);
    verify(3, 1, true);
    run.Touch(Descent);
    CHECK(!run.Guild.PromptOverride.IsEmpty());
    verify(4, 1, true);
    Store::RejectWrite = false;
    run.Touch(Descent);
    expected.FirstDescentCursor = 5;
    CHECK(run.Guild.PromptOverride.IsEmpty() && !campaign.CompleteFirstDescentSurfaceReturn());
    verify(5, 2, false); // LoadCampaign also clears the request. Check the commit first.
    CHECK(campaign.LoadCampaign());
    verify(5, 2, false);
    CHECK(Store::Travel.size() == 3);
    std::cout << "C3 -> C4 -> C5: two saves, three rejected writes, "
                 "interrupted travel recovered, 29 fields checked.\n";
}
