#include "services.h"
#include "producer.inc"
#include <iostream>

#define CHECK(test) do { if (!(test)) { std::cerr << __LINE__ << ": " #test "\n"; std::exit(1); } } while (false)
using Store = UGameplayStatics;

struct Harness
{
    CampaignType Campaign;

    Harness()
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

// D-G proposal only. The caller supplies a reachable anchor and a confirmed
// line from the indicated scene. No interaction with the game or on-disk slots.
enum class Place { None, Desk, Dorm, House };

struct Visit
{
    CampaignType& Campaign;
    int Scene = 5; // sc_005 -> sc_003 -> sc_006 -> explicit rest
    int NextLine = 1;

    Place Destination() const
    {
        if (WorldFixture.Level != "ValdrisPrologue" || Campaign.CurrentChapter().Id != 2)
            return Place::None;
        switch (Campaign.GetFirstDescentCursor())
        {
            case Dormitory: return Scene == 5 ? Place::Desk : Place::Dorm;
            case Reveal: return Place::House;
            default: return Place::None;
        }
    }

    bool Confirm(Place reachable, int scene, int line)
    {
        if (Scene == 0 || scene != Scene || line != NextLine ||
            reachable != (scene == 5 ? Place::Desk : Place::Dorm) ||
            reachable != Destination()) return false;
        if (++NextLine > (Scene == 3 ? 2 : 5))
        {
            NextLine = 1;
            Scene = Scene == 5 ? 3 : (Scene == 3 ? 6 : 0);
        }
        return true;
    }

    void Interrupt() { NextLine = 1; }

    bool Rest(Place reachable)
    {
        if (Scene != 0 || reachable != Place::Dorm || Destination() != reachable) return false;
        return Campaign.CommitFirstDescentEvent({2, "mq_02", Dormitory, Steps[Dormitory]});
    }
};

int main()
{
    using P = Place;
    Save before;
    before.Chapter = 2;
    before.FirstDescentCursor = 5;
    before.Flags.Add("chapter_1_resolved");
    before.Flags.Add("family_original");
    before.Gold = 19;
    before.Experience = 23;
    before.Inventory["torch"] = 2;
    auto& slot = Store::Slots[CampaignSlot()];
    slot = before;

    // Control: the current producer accepts the night directly at C5.
    // The local gate above is a proposed prerequisite in the scene only.
    Save morning = before;
    morning.FirstDescentCursor = 6;
    {
        Harness base;
        CHECK(base.Campaign.CommitFirstDescentEvent({2, "mq_02", 5, Steps[5]}));
        CHECK(Fields(slot) == Fields(morning));
    }
    const int attempts = Store::Attempts, writes = Store::Writes;
    for (int cursor : {0, 4, 6})
    {
        slot = before;
        slot.FirstDescentCursor = cursor;
        Harness other;
        Visit visit{other.Campaign};
        CHECK(!visit.Confirm(P::Desk, 5, 1) && !visit.Rest(P::Dorm));
    }

    slot = before;
    Harness run;
    Visit visit{run.Campaign};
    const auto unchanged = [&]()
    {
        CHECK(Fields(run.Active()) == Fields(before) && Fields(slot) == Fields(before));
        CHECK(Store::Writes == writes);
    };
    const auto reload = [&]()
    {
        Harness fresh;
        Visit resumed{fresh.Campaign};
        CHECK(Fields(fresh.Active()) == Fields(before) && resumed.Destination() == P::Desk);
        CHECK(!resumed.Rest(P::Dorm) && resumed.Confirm(P::Desk, 5, 1));
    };
    WorldFixture.Level = "AbyssFloor001";
    CHECK(!visit.Confirm(P::Desk, 5, 1));
    WorldFixture.Level = "ValdrisPrologue";
    CHECK(!run.Campaign.CommitFirstDescentEvent({2, "mq_02", 5, Steps[Registration]}));
    CHECK(!run.Campaign.CommitFirstDescentEvent({2, "mq_02", 5, Steps[Reveal]}));
    for (const int scene : {5, 3, 6})
    {
        const auto place = scene == 5 ? P::Desk : P::Dorm;
        const int length = scene == 3 ? 2 : 5;
        for (int line = 1; line <= length; ++line)
        {
            CHECK(visit.Destination() == place);
            CHECK(!visit.Rest(P::Dorm));
            CHECK(!visit.Confirm(P::None, scene, line));
            CHECK(!visit.Confirm(P::House, scene, line));
            CHECK(!visit.Confirm(place, scene, line + 1));
            CHECK(!visit.Confirm(place, scene == 3 ? 6 : 3, line));
            reload();
            if (line == length)
            {
                visit.Interrupt();
                CHECK(!visit.Confirm(place, scene, line));
                for (int i = 1; i < line; ++i) CHECK(visit.Confirm(place, scene, i));
            }
            CHECK(visit.Confirm(place, scene, line));
            CHECK(!visit.Confirm(place, scene, line));
            unchanged();
        }
    }

    visit.Interrupt(); // Keep looking around instead of resting.
    CHECK(visit.Destination() == P::Dorm && !visit.Rest(P::Desk) && !visit.Rest(P::None));
    CHECK(!visit.Confirm(P::Desk, 5, 1));
    reload();
    unchanged();
    CHECK(Store::Attempts == attempts);
    Store::RejectWrite = true;
    CHECK(!visit.Rest(P::Dorm));
    unchanged();
    CHECK(visit.Destination() == P::Dorm && Store::Attempts == attempts + 1);
    reload();
    Store::RejectWrite = false;
    CHECK(visit.Rest(P::Dorm) && !visit.Rest(P::Dorm));
    CHECK(Fields(run.Active()) == Fields(morning) && Fields(slot) == Fields(morning));
    Harness next;
    Visit resumed{next.Campaign};
    CHECK(resumed.Destination() == P::House && !resumed.Rest(P::Dorm));
    CHECK(Fields(next.Active()) == Fields(morning) && !next.Campaign.HasVeyrEvidence());
    CHECK(Store::Attempts == attempts + 2 && Store::Writes == writes + 1);
    std::cout << "C5 control: direct night. Proposal: desk 5, dorm 2+5, "
                 "denied rest, one saved C6, 29 fields checked on reload.\n";
}
