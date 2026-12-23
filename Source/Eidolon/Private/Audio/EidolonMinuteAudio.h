#pragma once

// One instance per visit. The game supplies confirmed transitions synchronously,
// on its own clock. Neither input presses nor the end of a sound cause events.
#include <cmath>
#include <cstdint>

namespace EidolonMinuteAudio
{
    enum class Sound { Step, Jump, Land, Dodge, Windup, Bite, Sword, Damage, Parry, GateOpen, Exit };
    enum class Point { LeftFoot, RightFoot, Kael, Jaws, Crawler, Gate };
    struct Asset { const char* Event; const char* Id; float Gain; };
    inline constexpr Asset Catalog[] = {
        {"step",      "sfx_footstep_stone",   .80f},
        {"jump",      "sfx_kael_jump",        .80f},
        {"land",      "sfx_kael_land",        .45f},
        {"dodge",     "sfx_kael_dodge",       .45f},
        {"windup",    "sfx_combat_telegraph", .80f},
        {"bite",      "sfx_crawler_bite",     .45f},
        {"sword",     "sfx_weapon_sword",     .45f},
        {"damage",    "sfx_combat_hit",        .45f},
        {"parry",     "sfx_combat_parry",      .45f},
        {"gate_open", "sfx_gate_open",         .45f},
        {"exit",      "sfx_room_exit",         .80f}
    };
    static_assert(sizeof(Catalog) / sizeof(Asset) == unsigned(Sound::Exit) + 1);

    struct Cue
    {
        Sound Clip{};
        Point At{};
        float Gain = 0.f;
        constexpr Cue() = default;
        constexpr Cue(Sound S, Point P, float Scale = 1.f)
            : Clip(S), At(P), Gain(Catalog[unsigned(S)].Gain * Scale) {}
    };

    // The largest single resolution is a bite, guard and reduced damage.
    struct Result
    {
        Cue Plays[3]{};
        unsigned Count = 0;
        bool FadeWindup = false;
    };

    struct Action
    {
        std::uint64_t Visit;
        unsigned Actor;
        unsigned Serial; // Positive, increasing per action type (per foot for contacts).
    };

    class Room
    {
    public:
        Room(std::uint64_t VisitId, unsigned PlayerId) : Visit(VisitId), Player(PlayerId) {}
        void Pause(bool Value) { Paused = Value; }

        bool Spawn(std::uint64_t VisitId, unsigned Id)
        {
            if (!Live(VisitId) || !Id || Id == Player || Enemy) return false;
            Enemy = Id;
            return true;
        }

        Result Step(Action A, Point Foot, bool MovingOnStone, bool LandingContact)
        {
            if (Foot != Point::LeftFoot && Foot != Point::RightFoot) return {};
            unsigned& Last = Foot == Point::LeftFoot ? Left : Right;
            if (!Accept(A, Player, Last) || InFlight || !MovingOnStone || LandingContact) return {};
            return {{{Sound::Step, Foot}}, 1};
        }

        Result TakeOff(Action A)
        {
            if (InFlight || !Accept(A, Player, Jump)) return {};
            InFlight = true;
            return {{{Sound::Jump, Point::Kael}}, 1};
        }

        Result Land(Action A)
        {
            if (!InFlight || !Matches(A, Player) || A.Serial != Jump) return {};
            InFlight = false;
            return {{{Sound::Land, Point::Kael}}, 1};
        }

        Result Dodge(Action A, bool Accepted)
        {
            if (!Accept(A, Player, Roll) || !Accepted) return {};
            return {{{Sound::Dodge, Point::Kael}}, 1};
        }

        // Damage is returned by ApplyDamage. A lethal hit can synchronously
        // open the gate before this call, so retain the defeated target ID.
        Result Sword(Action A, bool Accepted, unsigned Target, float Applied)
        {
            if (!Accept(A, Player, Swing) || !Accepted) return {};
            const Cue Blade{Sound::Sword, Point::Kael};
            if (Enemy && Target == Enemy && Applied > 0.f && std::isfinite(Applied))
                return {{Blade, {Sound::Damage, Point::Crawler}}, 2};
            return {{Blade}, 1};
        }

        Result PrepareBite(Action A)
        {
            if (Open || Preparing || !Accept(A, Enemy, Attack)) return {};
            Preparing = true;
            return {{{Sound::Windup, Point::Jaws}}, 1};
        }

        Result CancelBite(Action A)
        {
            if (!FinishBite(A)) return {};
            return {{}, 0, true};
        }

        // GuardSpent means the block actually consumed stamina. Passing zero
        // applied damage represents dodges, obstructions and out-of-range bites.
        Result Bite(Action A, float Requested, float Applied, bool GuardSpent)
        {
            if (!FinishBite(A)) return {};
            const Cue Snap{Sound::Bite, Point::Jaws};
            if (!std::isfinite(Applied) || Applied <= 0.f) return {{Snap}, 1};
            if (GuardSpent && std::isfinite(Requested) && Requested > Applied)
                return {{Snap, {Sound::Parry, Point::Kael},
                         {Sound::Damage, Point::Kael, Applied / Requested}}, 3};
            return {{Snap, {Sound::Damage, Point::Kael}}, 2};
        }

        Result GateOpened(std::uint64_t VisitId, unsigned DefeatedId)
        {
            if (!Live(VisitId) || !Enemy || DefeatedId != Enemy || Open) return {};
            Open = true;
            const bool Fade = Preparing;
            Preparing = false;
            return {{{Sound::GateOpen, Point::Gate}}, 1, Fade};
        }

        Result Exit(std::uint64_t VisitId, unsigned PlayerId)
        {
            if (!Live(VisitId) || PlayerId != Player || !Open) return {};
            Closed = true;
            return {{{Sound::Exit, Point::Gate}}, 1};
        }

    private:
        bool Live(std::uint64_t Id) const { return Visit && Visit == Id && Player && !Paused && !Closed; }
        bool Matches(Action A, unsigned Id) const
        {
            return Live(A.Visit) && Id && Id == A.Actor && A.Serial;
        }
        bool Accept(Action A, unsigned Id, unsigned& Last) const
        {
            if (!Matches(A, Id) || A.Serial <= Last) return false;
            Last = A.Serial;
            return true;
        }
        bool FinishBite(Action A)
        {
            if (!Preparing || !Matches(A, Enemy) || A.Serial != Attack) return false;
            Preparing = false;
            return true;
        }

        std::uint64_t Visit;
        unsigned Player, Enemy = 0;
        unsigned Left = 0, Right = 0, Jump = 0, Roll = 0, Swing = 0, Attack = 0;
        bool InFlight = false, Preparing = false, Open = false, Closed = false, Paused = false;
    };
}
