#include "services.h"
#include "producer.inc"
#include <iostream>

#define CHECK(test) do { if (!(test)) { std::cerr << __LINE__ << ": " #test "\n"; std::exit(1); } } while (false)
using Store = UGameplayStatics;

struct Harness
{
    CampaignType Campaign;

    explicit Harness(const TArray<FString>& dialogue)
    {
        const auto Chapter = [this](int id, const char* type, int target)
        {
            FEidolonChapter spec;
            spec.Id = id;
            spec.Type = type;
            spec.Target = target;
            Campaign.Chapters.push_back(spec);
        };
#include "chapters.inc"
        Campaign.Chapters.at(2).Dialogue = dialogue;
        CHECK(Campaign.LoadCampaign());
    }

    const Save& Active() const { return *Campaign.State.Get(); }
};

static auto Fields(const Save& s)
{
    return std::tie(
#include "fields.inc"
    );
}

// Proposed M gate. Never infer confirmation from a door, skip or audio cue.
using Items = std::vector<std::string>;
using Lines = std::array<int, 4>;
static bool Answer(CampaignType& campaign, bool met, const Items& items, Lines lines, bool confirm)
{
    static const std::set<std::string> required{"drawing", "clothes", "birth_record"};
    if (!met || items.size() != required.size() ||
        std::set<std::string>(items.begin(), items.end()) != required ||
        (lines != Lines{7, 8, 9, 11} && lines != Lines{7, 8, 10, 11}) || !confirm)
        return false;
    return campaign.CommitFirstDescentEvent({2, "mq_02", Reveal, Steps[Reveal]});
}

// Supply only the geometry, localization and package services needed by
// InteractOnSecondDay. The method itself is compiled from the checkout.
struct Marker
{
    const AActor* Actor = nullptr;
    const AActor* Get() const { return Actor; }
};
namespace EidolonQuest
{
    const AActor* Nearby = nullptr;
    bool CanReachInteractionTarget(const AEidolonCharacter&, const AActor& actor, double)
    {
        return Nearby == &actor;
    }
}
const FString SurfaceMap = "/Game/Eidolon/Maps/ValdrisPrologue";
struct SurfacePackage
{
    static bool DoesPackageExist(const FString& path) { return path == SurfaceMap; }
};
struct AEidolonAbyssFloorGameMode
{
    using FPackageName = SurfacePackage;
    static constexpr double InteractionDistance = 180.0;
    static const char* FloorText(const char* en, const char*) { return en; }
    Marker SurfaceExit, Riven;
    FString RivenDialogue, FloorNotice;
    int RivenLine = 0;
    void InteractOnSecondDay(CampaignType&, const AEidolonCharacter&);
};
#include "second_day.inc"

static void CheckRoute(const Items& items, int choice, const TArray<FString>& dialogue)
{
    WorldFixture.Level = "ValdrisPrologue";
    Store::Travel.clear();
    Save before;
    before.Chapter = 2;
    before.FirstDescentCursor = 6;
    before.Flags.Add("family_original");
    before.Flags.Add("chapter_1_resolved");
    before.Relationships["noah"] = 4;
    before.Gold = 25;
    auto& slot = Store::Slots[CampaignSlot()];
    slot = before;
    const int writes = Store::Writes, attempts = Store::Attempts;
    Harness home(dialogue);
    const Lines lines{7, 8, choice, 11};
    const auto answer = [&]() { return Answer(home.Campaign, true, items, lines, true); };

    CHECK(!Answer(home.Campaign, false, items, lines, true));
    CHECK(!Answer(home.Campaign, true, items, lines, false));
    CHECK(!Answer(home.Campaign, true, items, {7, 8, 9, 10}, true));
    CHECK(!Answer(home.Campaign, true, items, {7, 8, 0, 11}, true));
    CHECK(!Answer(home.Campaign, true, {"drawing", "drawing", "birth_record"}, lines, true));
    CHECK(!Answer(home.Campaign, true, {"drawing", "clothes", "guild_register"}, lines, true));
    for (std::size_t i = 0; i < items.size(); ++i)
    {
        auto partial = items;
        partial.erase(partial.begin() + i);
        CHECK(!Answer(home.Campaign, true, partial, lines, true));
    }
    CHECK(!home.Campaign.CommitRivenConversation());
    CHECK(Store::Attempts == attempts);
    Store::RejectWrite = true;
    CHECK(!answer());
    Store::RejectWrite = false;
    CHECK(Store::Attempts == attempts + 1 && Store::Writes == writes);
    CHECK(Fields(home.Active()) == Fields(before) && Fields(slot) == Fields(before));
    CHECK(!home.Campaign.HasVeyrEvidence());

    Save revealed = before;
    revealed.Chapter = 3;
    revealed.FirstDescentCursor = 7;
    revealed.RealityRevision = 1;
    revealed.Flags.Add("noah_present");
    revealed.Flags.Add("chapter_2_resolved");
    revealed.Memories.Add("family_before_noah");
    CHECK(answer() && !answer());
    CHECK(Fields(home.Active()) == Fields(revealed) && Fields(slot) == Fields(revealed));
    Harness fresh(dialogue);
    CHECK(Fields(fresh.Active()) == Fields(revealed));
    CHECK(IsNoahCheckpoint(fresh.Campaign) && fresh.Campaign.HasVeyrEvidence());
    CHECK(!Answer(fresh.Campaign, true, items, lines, true));
    CHECK(!fresh.Campaign.CommitRivenConversation()); // still in Valdris
    CHECK(Store::Attempts == attempts + 2 && Store::Writes == writes + 1);

    WorldFixture.Level = "AbyssFloor001";
    AActor companion, exit;
    AEidolonAbyssFloorGameMode floor;
    floor.SurfaceExit.Actor = &exit;
    auto touch = [&](const AActor& target)
    {
        EidolonQuest::Nearby = &target;
        floor.InteractOnSecondDay(fresh.Campaign, Store::Player);
        EidolonQuest::Nearby = nullptr;
    };
    touch(companion);
    CHECK(floor.RivenLine == 0 && !floor.FloorNotice.IsEmpty());
    floor.Riven.Actor = &companion;
    touch(exit);
    CHECK(floor.RivenLine == 0 && Store::Travel.empty());
    for (const auto& text : dialogue)
    {
        touch(companion);
        CHECK(floor.RivenDialogue == text && Fields(slot) == Fields(revealed));
    }
    CHECK(Store::Attempts == attempts + 2);
    Store::RejectWrite = true;
    touch(companion);
    Store::RejectWrite = false;
    CHECK(Store::Attempts == attempts + 3 && Store::Writes == writes + 1);
    CHECK(Fields(fresh.Active()) == Fields(revealed) && Fields(slot) == Fields(revealed));
    touch(exit);
    CHECK(Store::Travel.empty());
    touch(companion);
    Save spoken = revealed;
    spoken.Flags.Add("chapter_3_riven_spoken");
    CHECK(Fields(slot) == Fields(spoken) && Fields(fresh.Active()) == Fields(spoken));
    CHECK(floor.FloorNotice.IsEmpty());
    Harness resumed(dialogue);
    CHECK(!IsNoahCheckpoint(resumed.Campaign) && Fields(resumed.Active()) == Fields(spoken));
    AEidolonAbyssFloorGameMode after;
    after.SurfaceExit.Actor = &exit;
    after.Riven.Actor = &companion;
    EidolonQuest::Nearby = &companion;
    after.InteractOnSecondDay(resumed.Campaign, Store::Player);
    CHECK(after.RivenLine == 0 && Store::Travel.empty());
    EidolonQuest::Nearby = &exit;
    after.InteractOnSecondDay(resumed.Campaign, Store::Player);
    EidolonQuest::Nearby = nullptr;
    CHECK(Store::Travel.size() == 1 && Store::Travel.front() == SurfaceMap);
    CHECK(Store::Attempts == attempts + 4 && Store::Writes == writes + 2);
    CHECK(Fields(slot) == Fields(spoken));
}

int main(int argc, char** argv)
{
    CHECK(argc == 4);
    const Items items(argv + 1, argv + argc);
    const std::vector<FString> dialogue[] = {
#include "conversation.inc"
    };
    for (const auto& language : dialogue)
    {
        TArray<FString> lines;
        lines.assign(language.begin(), language.end());
        for (int choice : {9, 10}) CheckRoute(items, choice, lines);
    }
    std::cout << "M -> C7 -> Riven: 2 choices x 2 languages, 29 fields, "
                 "one reveal and one conversation saved per route.\n";
}
