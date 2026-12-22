// Called only for the final reply. A new process reconstructs a synthetic C7.
// Check the actual producer and all fields, not just the caller's success flag.
#include "c7_fixture.inc"

int main(int argc, char** argv)
{
    CHECK(argc == 2);
    const std::string mode(argv[1]);
    CHECK(mode == "commit" || mode == "deny" || mode == "reopen");
    Save before;
    before.Chapter = 3;
    before.FirstDescentCursor = 7;
    before.RealityRevision = 1;
    before.Flags.Add("family_original");
    before.Flags.Add("chapter_1_resolved");
    before.Flags.Add("chapter_2_resolved");
    before.Flags.Add("noah_present");
    before.Memories.Add("family_before_noah");
    before.Gold = 25;
    before.Relationships["noah"] = 4;
    before.Relationships["riven"] = 2;
    Save spoken = before;
    spoken.Flags.Add("chapter_3_riven_spoken");
    const bool reopen = mode == "reopen";
    const bool accepted = mode == "commit";
    WorldFixture.Level = "AbyssFloor001";
    auto& slot = Store::Slots[CampaignSlot()];
    slot = reopen ? spoken : before;
    Harness run({});
    CHECK(Fields(run.Active()) == Fields(slot));
    CHECK(IsNoahCheckpoint(run.Campaign) == !reopen);
    CHECK(Store::Attempts == 0);
    Store::RejectWrite = mode == "deny";
    CHECK(run.Campaign.CommitRivenConversation() == accepted);
    Store::RejectWrite = false;
    const auto& expected = accepted || reopen ? spoken : before;
    CHECK(Fields(run.Active()) == Fields(expected) && Fields(slot) == Fields(expected));
    if (accepted || reopen)
        CHECK(!run.Campaign.CommitRivenConversation());
    Harness restored({});
    CHECK(Fields(restored.Active()) == Fields(expected));
    CHECK(Fields(slot) == Fields(expected));
    CHECK(Store::Attempts == (reopen ? 0 : 1));
    CHECK(Store::Writes == (accepted ? 1 : 0));
    std::cout << (accepted ? "written" : reopen ? "already_spoken" : "denied") << '\n';
}
