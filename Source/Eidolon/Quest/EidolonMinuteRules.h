#pragma once

#include <cmath>

// Volatile state for the Development-only room. No campaign events or save data.
namespace EidolonMinute
{
    enum class Phase { Entry, Approach, Camera, Movement, Ready, Encounter, Gate, Complete };

    struct Sample
    {
        double X, Y, Speed; // World centimetres and horizontal cm/s
        bool Grounded;
    };

    class Run
    {
    public:
        Phase GetPhase() const { return Current; }
        double Elapsed() const { return PlayTime; }
        double MovementSeconds() const { return MotionTime; }
        bool GateOpen() const { return Current == Phase::Gate || Current == Phase::Complete; }

        // Call once per unpaused game tick with the active pawn.
        void Observe(Sample Player, double DeltaSeconds)
        {
            SpawnRequested = false;
            if (Current == Phase::Complete || DeltaSeconds == 0.) return;
            if (!Valid(Player) || !std::isfinite(DeltaSeconds) || DeltaSeconds < 0. || DeltaSeconds > 0.5)
            {
                if (Current == Phase::Movement) RestartMovement();
                HavePrevious = false;
                InPassage = false;
                return;
            }

            if (Current == Phase::Entry)
            {
                if (!Player.Grounded || !Near(Player, 100.)) return;
                Current = Phase::Approach;
            }
            else
            {
                PlayTime += DeltaSeconds;
                const bool Continuous = HavePrevious && CanTravel(Player, DeltaSeconds);
                if (Current == Phase::Approach && Continuous && PassedCheckpoint(Player))
                {
                    // The dodge can carry Kael over this mark in the air.
                    Current = Phase::Camera;
                }
                else if (Current == Phase::Camera && Continuous && Stopped(Player) && Near(Player, 1100.))
                {
                    StartX = Player.X;
                    Current = Phase::Movement; // This tick ended at the mark. Start timing next tick.
                }
                else if (Current == Phase::Movement)
                {
                    if (!Continuous) RestartMovement();
                    else
                    {
                        MotionTime += DeltaSeconds;
                        if (Player.X - StartX >= CapsuleRadius) Advanced = true;
                        // The detailed gait and turn are measured separately by the Windows driver.
                        if (Advanced && MotionTime + 1.e-10 >= 15. && Stopped(Player))
                            Current = Phase::Ready;
                    }
                }
                else if (Current == Phase::Gate)
                {
                    ObservePassage(Player, Continuous);
                }
            }
            Previous = Player;
            PreviousDt = DeltaSeconds;
            HavePrevious = true;
        }

        // Only the explicit interaction arms a spawn. UE still has to test the world
        // with DontSpawnIfColliding. A failed attempt can be retried on a new input.
        bool CanSpawn(Sample Player)
        {
            constexpr double SphereRadius = 50.;
            SpawnRequested = Current == Phase::Ready && Valid(Player) && Stopped(Player)
                && Player.X < GateX && std::hypot(Player.X - 1500., Player.Y - CentreY) > CapsuleRadius + SphereRadius;
            return SpawnRequested;
        }

        bool Spawned(unsigned int ActorId)
        {
            if (!SpawnRequested) return false;
            SpawnRequested = false;
            if (ActorId == 0) return false;
            ActiveId = ActorId;
            Current = Phase::Encounter;
            return true;
        }

        bool Defeated(unsigned int ActorId)
        {
            if (Current != Phase::Encounter || ActiveId != ActorId) return false;
            Current = Phase::Gate;
            return true;
        }

    private:
        static constexpr double CentreY = 500.;
        static constexpr double GateX = 2000.;
        static constexpr double ExitX = 2055.;
        static constexpr double CapsuleRadius = 42.;
        static constexpr double PassageMargin = 75. - CapsuleRadius + 1.e-6; // Allow rounding at a tangent.

        static bool Valid(Sample Player)
        {
            // Bounds of the authored floor in plan, not a substitute for collision checks.
            return Player.X > 0. && Player.X < 3200. && Player.Y > 0. && Player.Y < 1400.
                && std::isfinite(Player.Speed) && Player.Speed >= 0.;
        }

        static bool Near(Sample Player, double X)
        {
            return std::hypot(Player.X - X, Player.Y - CentreY) <= 40.;
        }

        static bool Stopped(Sample Player) { return Player.Grounded && Player.Speed <= 3.; }

        bool PassedCheckpoint(Sample Player) const
        {
            if (Near(Player, 500.)) return true;
            // A long frame during the dodge may straddle the entire mark.
            if (Previous.X >= 500. || Player.X < 500.) return false;
            const double Fraction = (500. - Previous.X) / (Player.X - Previous.X);
            return std::abs(Previous.Y + Fraction * (Player.Y - Previous.Y) - CentreY) <= 40.;
        }

        void RestartMovement()
        {
            Current = Phase::Camera;
            MotionTime = 0.;
            Advanced = false;
        }

        bool CanTravel(Sample Player, double Dt) const
        {
            // Pawn movement can be observed just before or after its tick. Account
            // for a slow adjacent frame, but cap the speed at the dodge impulse.
            const double Speed = std::fmin(850., std::fmax(Previous.Speed, Player.Speed));
            return std::hypot(Player.X - Previous.X, Player.Y - Previous.Y) <= Speed * std::fmax(Dt, PreviousDt) + 1.;
        }

        void ObservePassage(Sample Player, bool Continuous)
        {
            // The centre must traverse the open gate and clear its far face in the
            // same uninterrupted pass. The 150 cm opening leaves 33 cm per side.
            if (!Continuous || Player.X < GateX || std::abs(Player.Y - CentreY) > PassageMargin)
            {
                InPassage = false;
                return;
            }
            if (Previous.X < GateX && std::abs(Previous.Y - CentreY) <= PassageMargin)
                InPassage = true;
            if (InPassage && Previous.X < ExitX && Player.X >= ExitX) Current = Phase::Complete;
        }

        Phase Current = Phase::Entry;
        Sample Previous{};
        bool HavePrevious = false;
        bool Advanced = false;
        bool SpawnRequested = false;
        bool InPassage = false;
        unsigned int ActiveId = 0;
        double PreviousDt = 0.;
        double StartX = 0.;
        double PlayTime = 0.;
        double MotionTime = 0.;
    };
}
