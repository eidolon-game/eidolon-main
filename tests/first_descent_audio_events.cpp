#include "../Source/Eidolon/Private/Audio/EidolonMinuteAudio.h"
#include "../Source/Eidolon/Combat/EidolonCrawlerReview.h"

#include <cassert>
#include <iostream>
#include <limits>

using namespace EidolonMinuteAudio;

namespace
{
    constexpr Action Kael{1, 17, 1};
    constexpr Action Crawler{1, 68, 1};

    void Silent(Result R)
    {
        assert(R.Count == 0 && !R.FadeWindup);
    }

    void Single(Result R, Sound S, Point P, bool Fade = false)
    {
        assert(R.Count == 1 && R.FadeWindup == Fade);
        assert(R.Plays[0].Clip == S && R.Plays[0].At == P);
        assert(R.Plays[0].Gain == Catalog[unsigned(S)].Gain);
    }

    void Contacts()
    {
        Room R(1, 17);
        Silent(R.Step(Kael, Point::Gate, true, false));
        Single(R.Step(Kael, Point::LeftFoot, true, false), Sound::Step, Point::LeftFoot);
        Single(R.Step(Kael, Point::RightFoot, true, false), Sound::Step, Point::RightFoot);
        Silent(R.Step(Kael, Point::LeftFoot, true, false));
        Silent(R.Step({1,17,2}, Point::RightFoot, false, false));
        Silent(R.Land(Kael));
        Single(R.TakeOff(Kael), Sound::Jump, Point::Kael);
        Silent(R.TakeOff(Kael));
        Silent(R.Step({1,17,2}, Point::LeftFoot, true, false));
        Silent(R.Land({1,17,2}));
        Silent(R.Land(Crawler));
        Single(R.Land(Kael), Sound::Land, Point::Kael);
        Silent(R.Step({1,17,3}, Point::LeftFoot, true, true));
        Silent(R.Step({1,17,3}, Point::LeftFoot, true, false));
        Single(R.Step({1,17,4}, Point::LeftFoot, true, false), Sound::Step, Point::LeftFoot);
        Silent(R.Step(Kael, Point::RightFoot, true, false));
        Silent(R.Dodge(Kael, false));
        Silent(R.Dodge(Kael, true)); // A second notification cannot reverse a refusal.
        Single(R.Dodge({1,17,2}, true), Sound::Dodge, Point::Kael);
        Silent(R.Land({1,17,2})); // Vertical dodge impulse.
        Silent(R.TakeOff(Kael));
    }

    // Replay the same accepted actions at every frame of their one-second
    // windows. Repeated observation, including the gate repass, adds no cues.
    void Replay(int Hz)
    {
        Room R(1, 17);
        unsigned Counts[unsigned(Sound::Exit) + 1]{};
        auto Collect = [&](Result Output)
        {
            for (unsigned I = 0; I < Output.Count; ++I)
                ++Counts[unsigned(Output.Plays[I].Clip)];
        };
        for (int Frame = 0; Frame < 60 * Hz; ++Frame)
        {
            switch (Frame / Hz)
            {
                case 1: Collect(R.Step(Kael, Point::LeftFoot, true, false)); break;
                case 2: Collect(R.TakeOff(Kael)); break;
                case 3: Collect(R.Land(Kael)); break;
                case 4: Collect(R.Dodge(Kael, true)); break;
                case 25: R.Spawn(1, 68); break;
                case 30: Collect(R.PrepareBite(Crawler)); break;
                case 31: Collect(R.Bite(Crawler, 12, 3, true)); break;
                case 35: Collect(R.Sword(Kael, true, 68, 20)); break;
                case 36: Collect(R.GateOpened(1, 68)); break;
                case 55: case 59: Collect(R.Exit(1, 17)); break;
            }
        }
        for (unsigned I = 0; I <= unsigned(Sound::Exit); ++I)
            assert(Counts[I] == (I == unsigned(Sound::Damage) ? 2u : 1u));
    }

    void Encounter(int Hz, int ExpectedTick)
    {
        Room R(1, 17);
        Silent(R.PrepareBite(Crawler));
        assert(!R.Spawn(1, 17) && !R.Spawn(2, 68) && R.Spawn(1, 68) && !R.Spawn(1, 69));
        Silent(R.GateOpened(1, 69));
        Silent(R.Exit(1, 17));
        Silent(R.Sword(Kael, false, 68, 20.f));
        Single(R.Sword({1,17,2}, true, 0, 0.f), Sound::Sword, Point::Kael);
        Single(R.Sword({1,17,3}, true, 69, 20.f), Sound::Sword, Point::Kael);

        // Independent gameplay and sound clocks. Repeat callbacks on every tick.
        float Remaining = EidolonCrawlerReview::Impact;
        int Tick = 0;
        Single(R.PrepareBite(Crawler), Sound::Windup, Point::Jaws);
        while (Remaining > 0.f)
        {
            Silent(R.PrepareBite(Crawler));
            Remaining -= 1.f / Hz;
            ++Tick;
        }
        assert(Tick == ExpectedTick);
        Silent(R.Bite({1,69,1}, 12, 12, false));
        Silent(R.Bite({1,68,2}, 12, 12, false));
        Single(R.Bite(Crawler, 12, 0, false), Sound::Bite, Point::Jaws);
        Silent(R.Bite(Crawler, 12, 12, false));
        Silent(R.PrepareBite(Crawler));

        const Action Cancelled{1,68,2}, Guarded{1,68,3}, Final{1,68,4};
        Single(R.PrepareBite(Cancelled), Sound::Windup, Point::Jaws);
        Silent(R.CancelBite(Crawler));
        const auto Fade = R.CancelBite(Cancelled);
        assert(!Fade.Count && Fade.FadeWindup);
        Silent(R.CancelBite(Cancelled));
        Silent(R.Bite(Cancelled, 12, 12, false));

        Single(R.PrepareBite(Guarded), Sound::Windup, Point::Jaws);
        R.Pause(true);
        Silent(R.Bite(Guarded, 12, 3, true));
        Silent(R.GateOpened(1, 68));
        R.Pause(false);
        Silent(R.PrepareBite(Guarded));
        const auto Guard = R.Bite(Guarded, 12, 3, true);
        assert(Guard.Count == 3 && Guard.Plays[0].Clip == Sound::Bite);
        assert(Guard.Plays[1].Clip == Sound::Parry && Guard.Plays[2].Clip == Sound::Damage);
        assert(Guard.Plays[2].At == Point::Kael && Guard.Plays[2].Gain == .45f * .25f);

        Single(R.PrepareBite(Final), Sound::Windup, Point::Jaws);
        Single(R.GateOpened(1, 68), Sound::GateOpen, Point::Gate, true);
        Silent(R.Bite(Final, 12, 12, false));
        const Action KillingBlow{1,17,4};
        const auto Kill = R.Sword(KillingBlow, true, 68, 0.4f);
        assert(Kill.Count == 2 && Kill.Plays[0].Clip == Sound::Sword);
        assert(Kill.Plays[1].Clip == Sound::Damage && Kill.Plays[1].At == Point::Crawler);
        Silent(R.Sword(KillingBlow, true, 68, 0.4f));
        Silent(R.GateOpened(1, 68));
        Silent(R.PrepareBite({1,68,5}));
        Silent(R.Exit(1, 68));
        Single(R.Exit(1, 17), Sound::Exit, Point::Gate);
        Silent(R.Exit(1, 17));
        Silent(R.Dodge(Kael, true));
        Silent(R.TakeOff(Kael));

        Room Next(2, 17);
        assert(Next.Spawn(2, 68));
        Silent(Next.PrepareBite(Crawler));
        Silent(Next.TakeOff(Kael));
        Silent(Next.GateOpened(1, 68));
        Single(Next.PrepareBite({2,68,1}), Sound::Windup, Point::Jaws);
        Single(Next.Bite({2,68,1}, 12, std::numeric_limits<float>::quiet_NaN(), true),
               Sound::Bite, Point::Jaws);
    }
}

int main()
{
    Contacts();
    for (int Hz : {30, 60, 120}) Replay(Hz);
    Encounter(30, 17);
    Encounter(60, 33);
    Encounter(120, 67);
    std::cout << "Minute audio: contacts, combat and exit at 30/60/120 Hz passed\n";
}
