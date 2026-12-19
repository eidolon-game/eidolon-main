// Only pre-commit failure cases absent from Game tests/campaign_route.cpp.
#include "World/EidolonCampaignEntry.h"
#include <iostream>

namespace Entry = EidolonCampaignEntry;

int main()
{
    const Entry::Checkpoint before{3, 7, 0, true, false, false, {0, false}};
    if (!Entry::CanFinishSecondDay(before)) return 1;
    const auto reject = [](const char* label, const Entry::Checkpoint& save)
    {
        if (Entry::CanFinishSecondDay(save) || Entry::Plan(save).Result != Entry::Status::Invalid)
        {
            std::cerr << "Unexpected eligible chapter 3 state: " << label << '\n';
            return false;
        }
        std::cout << "REJECT before chapter 4 | " << label << '\n';
        return true;
    };
    auto candidate = before;
    candidate.SecondDayResolved = true;
    if (!reject("duplicate second-day receipt", candidate)) return 1;
    candidate = before;
    candidate.ObjectiveCount = 1;
    if (!reject("unexpected objective credit", candidate)) return 1;
    candidate = before;
    candidate.Abyss.CompletedFloor = 1;
    if (!reject("premature authored floor", candidate)) return 1;
    candidate = before;
    candidate.Abyss.RicordaHeard = true;
    if (!reject("premature Ricorda", candidate)) return 1;
    return 0;
}
