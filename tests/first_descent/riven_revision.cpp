// Compare the development signal with the actual checkpoint write.
#include "readiness.inc"

static void CheckCommit(int revision, bool guard)
{
    Save input;
    input.Chapter = 3;
    input.FirstDescentCursor = 7;
    input.RealityRevision = revision;
    input.Flags.Add("family_original");
    input.Flags.Add("chapter_1_resolved");
    input.Flags.Add("chapter_2_resolved");
    input.Flags.Add("noah_present");
    input.Memories.Add("family_before_noah");
    input.Relationships["riven"] = 2;
    input.Gold = 31;
    input.Inventory["torch"] = 2;
    WorldFixture.Level = "AbyssFloor001";
    auto& slot = Store::Slots[CampaignSlot()];
    slot = input;
    Harness run;
    const int writes = Store::Writes, attempts = Store::Attempts;
    const bool loaded = run.Source.LoadCampaign();
    CHECK(Store::Attempts == attempts && Fields(slot) == Fields(input));
    if (!loaded)
    {
        CHECK(revision != 1);
        std::cout << "rev=" << revision << " rejected at load\n";
        return;
    }
    const bool ready = ReadyForRiven(run);
    CHECK(ready == (revision == 1));
    CHECK(Fields(run.Active()) == Fields(input));
    if (ready)
    {
        Store::RejectWrite = true;
        CHECK(!run.Source.CommitRivenConversation());
        Store::RejectWrite = false;
        CHECK(Store::Writes == writes && Store::Attempts == attempts + 1);
        CHECK(Fields(run.Active()) == Fields(input) && Fields(slot) == Fields(input));
    }
    const int prior = Store::Attempts;
    const bool published = run.Source.CommitRivenConversation();
    // Observe the base without pinning its current false positives.
    if (guard || ready) CHECK(published == ready);
    if (!ready && guard) CHECK(Store::Attempts == attempts);
    Save expected = input;
    if (published) expected.Flags.Add("chapter_3_riven_spoken");
    CHECK(Fields(run.Active()) == Fields(expected) && Fields(slot) == Fields(expected));
    CHECK(Store::Attempts == prior + int(published) && Store::Writes == writes + int(published));
    Harness restored;
    CHECK(restored.Source.LoadCampaign());
    CHECK(Fields(restored.Active()) == Fields(expected));
    if (published || guard)
    {
        CHECK(!restored.Source.CommitRivenConversation());
        CHECK(Store::Attempts == prior + int(published));
        CHECK(Fields(restored.Active()) == Fields(expected) && Fields(slot) == Fields(expected));
    }
    std::cout << "rev=" << revision << " ready=" << ready
              << " attempts=" << Store::Attempts - attempts
              << " writes=" << Store::Writes - writes << '\n';
}

int main(int argc, char** argv)
{
    CHECK(argc == 2);
    const std::string mode(argv[1]);
    CHECK(mode == "checkout" || mode == "guard");
    std::cout << mode << '\n';
    for (int revision : {-1, 0, 1, 2, 99}) CheckCommit(revision, mode == "guard");
}
