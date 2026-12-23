#pragma once

#include <algorithm>
#include <cmath>

namespace FirstDescentScene
{
    // All times are seconds. Inputs never wait on animation.
    enum class Pose { Locomotion, Jump, Dodge, Light, Hit };
    constexpr double JumpOff = 15. / 60.;
    constexpr double JumpDown = 76. / 60.;
    constexpr double JumpEnd = 96. / 60.;
    constexpr double ContactStart = .20;
    constexpr double ContactEnd = .32;
    constexpr double SwingEnd = .45;
    constexpr double DodgeDown = (114.244898 - 102.) / 60.;
    constexpr double DodgeEnd = (162. - 102.) / 60.;
    constexpr double HitEnd = (165. - 97.) / 60.;

    // Ease toward the combat framing rather than snapping at spawn / defeat.
    struct Boom { double Forward, Side, Pitch; };
    inline Boom Framing(double Weight)
    {
        const double Mix = std::clamp(Weight, 0., 1.);
        return {115. * Mix, 72. + 88. * Mix, -10. * Mix};
    }

    struct Motion
    {
        Pose Current = Pose::Locomotion;
        double Start = 0., Ground = -1.;
        bool Pending = false;
        unsigned Serial = 0;

        void Begin(Pose Next, double Time)
        {
            Current = Next;
            Start = Time;
            Ground = -1.;
            Pending = Next == Pose::Light;
            ++Serial;
        }

        // A confirmed landing retimes the contact pose even after a ceiling hit.
        double Sample(double Now, bool Landed, bool Move, bool Dead)
        {
            const double T = std::max(0., Now - Start);
            if (Dead) return -1.;
            if (Current == Pose::Jump || Current == Pose::Dodge)
            {
                const bool Jump = Current == Pose::Jump;
                const double Down = Jump ? JumpDown : DodgeDown;
                const double End = Jump ? JumpEnd : DodgeEnd;
                if (Landed && Ground < 0.) Ground = Now;
                if (Ground < 0.)
                    return Jump ? JumpOff + (Down - JumpOff) * std::min(T / .773, .999)
                                : std::min(T, Down - .001);
                const double Clip = Down + Now - Ground;
                // Keep the landing through the absorption key (F81), even when
                // already moving. This never delays the pawn or the next action.
                const bool Release = Move && (!Jump || Now - Ground >= 5. / 60.);
                return Release || Clip >= End ? -1. : Clip;
            }
            if (Current == Pose::Light && T < SwingEnd) return T;
            if (Current == Pose::Hit && !Move && T < HitEnd) return T;
            return -1.;
        }

        enum class Decision { Wait, Miss, Strike };
        Decision Resolve(double Now, bool ValidContact)
        {
            if (!Pending || Now - Start < ContactStart) return Decision::Wait;
            if (Now - Start > ContactEnd)
            {
                Pending = false;
                return Decision::Miss;
            }
            if (!ValidContact) return Decision::Wait;
            Pending = false;
            return Decision::Strike;
        }
    };

    inline double Ease(double X)
    {
        X = std::clamp(X, 0., 1.);
        return X * X * (3. - 2. * X);
    }

    // #241. The entry has a second row of open cells to the right (+Y).
    // Stay inside the rear wall (X=12.5) plus the camera probe (12) and a small margin.
    // Positions are world cm. Yaw and pitch are additive view angles, never controller input.
    struct EntryView { double X, Y, Z, Yaw, Pitch; };

    inline EntryView FrameEntry(EntryView Base, double X, double Y, double Z,
                                double LookYaw, double LookPitch, double Battle)
    {
        // Fade out by the near edge of the checkpoint. Avoid steering the view
        // when the player turns away from the aisle or leaves the starting lane.
        const double W = Ease((460. - X) / 360.) * Ease((120. - std::abs(Y - 500.)) / 85.)
            * Ease((115. - std::abs(LookYaw)) / 100.) * Ease((50. - std::abs(LookPitch)) / 45.)
            * (1. - Ease(Battle));
        if (W <= 0.) return Base;
        const double Pan = 51. * (1. - .0016 * (X - 100.));
        return {Base.X + W * (std::max(28., X - 350.) - Base.X),
                Base.Y + W * (Y + 240. - Base.Y),
                Base.Z + W * (Z + 45. - Base.Z),
                Base.Yaw - W * Pan, Base.Pitch - W * 12.};
    }

    // #214 Crossing, B_Grate_40. Relative to the signal, not to animation frame 0.
    struct GatePose { double LiftCm, AngleDeg; };
    inline GatePose Gate(double Time)
    {
        const double F = std::max(0., Time * 60.);
        const double T = std::clamp((F - 3.) / 37., 0., 1.);
        const double U = std::max(0., (F - 40.) / 60.);
        double Angle = 90. * (Ease(T) - .44 * T * T * (1. - T));
        if (U > 0.) Angle = 90. - 2.9 * std::exp(-10. * U) * std::abs(std::sin(15. * U))
            * (1. - Ease((F - 60.) / 8.));
        return {.35 * Ease(F / 3.), Angle};
    }

    // Test the swept visual independently of the already released gameplay gate.
    // Local bounds in the closed frame of the stock bars (heading 180 degrees).
    inline bool Overlaps(double X, double Y, double Radius)
    {
        const double Dx = X - std::clamp(X, -14., 3.9);
        const double Dy = Y - std::clamp(Y, -74.5, 74.5);
        return Dx * Dx + Dy * Dy <= Radius * Radius;
    }
}
