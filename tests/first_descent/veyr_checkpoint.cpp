#include "harness.inc"

// Proposal for the pre-Riven development signal only. Never change which
// saves the game can load, never repair a revision, never touch a game slot.
static bool ReadyForRiven(const Harness& run)
{
    return IsNoahCheckpoint(run.Source) && run.Active().RealityRevision == 1;
}

static void Probe(const char* label, const Save& input, bool expected, bool mustLoad)
{
    auto& slot = Store::Slots[CampaignSlot()];
    slot = input;
    Harness run;
    const bool loaded = run.Source.LoadCampaign();
    CHECK(loaded || !mustLoad);
    const bool current = loaded && IsNoahCheckpoint(run.Source);
    const bool proposed = loaded && ReadyForRiven(run);
    std::cout << label << " load=" << loaded << " current=" << current
              << " proposal=" << proposed << '\n';
    CHECK(proposed == expected);
    if (loaded) CHECK(Fields(run.Active()) == Fields(input));
    CHECK(Store::Attempts == 0 && Store::Writes == 0 && Fields(slot) == Fields(input));
}

int main()
{
    Save night;
    night.Chapter = 2;
    night.FirstDescentCursor = 6;
    night.Flags.Add("family_original");
    night.Flags.Add("chapter_1_resolved");
    night.Inventory["torch"] = 2;
    night.Gold = 31;
    Probe("old_C6", night, false, true);

    Save closed = night;
    closed.Chapter = 3;
    closed.FirstDescentCursor = 7;
    closed.RealityRevision = 1;
    closed.Flags.Add("chapter_2_resolved");
    closed.Flags.Add("noah_present");
    closed.Memories.Add("family_before_noah");
    Probe("old_C7", closed, true, true);

    // Vary only the revision. A future fix at load time or at the existing
    // predicate is also valid. Do not encode today's false positives as required.
    for (int revision : {-1, 0, 2, 99})
    {
        Save inconsistent = closed;
        inconsistent.RealityRevision = revision;
        const auto label = "C7_rev_" + std::to_string(revision);
        Probe(label.c_str(), inconsistent, false, false);
    }

    auto missing = closed;
    missing.Flags.erase("noah_present");
    Probe("no_presence", missing, false, false);
    missing = closed;
    missing.Memories.erase("family_before_noah");
    Probe("no_memory", missing, false, false);
    missing = closed;
    missing.Flags.erase("chapter_2_resolved");
    Probe("no_receipt", missing, false, false);
    auto spoken = closed;
    spoken.Flags.Add("chapter_3_riven_spoken");
    Probe("after_Riven", spoken, false, true);
    std::cout << "29 fields checked, no write attempts\n";
}
