#include "../Source/Eidolon/Quest/EidolonMinuteRules.h"

#include <cassert>
#include <iostream>
#include <limits>

namespace
{
    using namespace EidolonMinute;
    constexpr double NaN = std::numeric_limits<double>::quiet_NaN();
    constexpr double Inf = std::numeric_limits<double>::infinity();
    constexpr unsigned int Crawler = 19;

    struct Room
    {
        int Hz;
        double Dt;
        Run Trial;
        Sample Pawn{100., 500., 0., true};

        explicit Room(int Rate) : Hz(Rate), Dt(1. / Rate) {}

        void Move(double X, double Y, int Frames, bool Grounded = true)
        {
            const auto From = Pawn;
            const double Speed = std::hypot(X - From.X, Y - From.Y) / (Frames * Dt);
            assert(Speed <= 850.);
            for (int I = 1; I <= Frames; ++I)
            {
                Pawn = {From.X + (X - From.X) * I / Frames, From.Y + (Y - From.Y) * I / Frames, Speed, Grounded};
                Trial.Observe(Pawn, Dt);
            }
        }

        void Approach()
        {
            Trial.Observe(Pawn, Dt);
            assert(Trial.GetPhase() == Phase::Approach && Trial.Elapsed() == 0.);
            Move(450., 500., Hz);
            assert(Trial.GetPhase() == Phase::Approach);
            Move(620., 500., Hz / 5, false); // 850 cm/s dodge over the checkpoint
            assert(Trial.GetPhase() == Phase::Camera);
            Move(1100., 500., 3 * Hz);
            assert(Trial.GetPhase() == Phase::Camera && Trial.MovementSeconds() == 0.);
            Move(1100., 500., 1);
            assert(Trial.GetPhase() == Phase::Movement && Trial.MovementSeconds() == 0.);
            assert(std::abs(Trial.Elapsed() - (4.2 + Dt)) < 1.e-10);
        }

        // Midpoint samples of the 15 s walk agreed in #91. The path overlaps the
        // future spawn, then turns 90 degrees, decelerates and stops off the line.
        void Walk()
        {
            bool Occupied = false;
            for (int I = 0; I < 15 * Hz; ++I)
            {
                assert(Trial.GetPhase() == Phase::Movement && !Trial.CanSpawn(Pawn));
                const double T = (I + .5) * Dt;
                const double Speed = T < 3. ? 0. : T < 5. ? (T - 3.) * 43.6 :
                    T < 12. ? 87.2 : T < 13. ? (13. - T) * 87.2 : 0.;
                const double Turn = T < 9. ? 0. : T < 12. ? (T - 9.) / 3. : 1.;
                const double Yaw = std::acos(-1.) * .5 * Turn;
                Pawn.X += Speed * std::cos(Yaw) * Dt;
                Pawn.Y += Speed * std::sin(Yaw) * Dt;
                Pawn.Speed = Speed;
                if (std::hypot(Pawn.X - 1500., Pawn.Y - 500.) < 1.5) Occupied = true;
                Trial.Observe(Pawn, Dt);
                assert(!Trial.Spawned(Crawler) && !Trial.GateOpen());
            }
            assert(Occupied && Trial.GetPhase() == Phase::Ready);
            assert(std::abs(Trial.MovementSeconds() - 15.) < 1.e-10);
        }
    };

    void CheckRoute(int Hz)
    {
        Room R(Hz);
        auto& Trial = R.Trial;
        R.Approach();
        R.Walk();
        assert(!Trial.Defeated(Crawler) && !Trial.Spawned(Crawler));
        for (auto Invalid : {Sample{1500., 500., 0., true}, Sample{1408., 500., 0., true},
                             Sample{1100., 500., 0., false}, Sample{1100., 500., 3.01, true},
                             Sample{2055., 500., 0., true}, Sample{NaN, 500., 0., true},
                             Sample{1000., Inf, 0., true}, Sample{1000., 500., -1., true},
                             Sample{1000., std::numeric_limits<double>::max(), 0., true}})
            assert(!Trial.CanSpawn(Invalid) && !Trial.Spawned(Crawler));
        assert(Trial.CanSpawn(R.Pawn));
        Trial.Observe(R.Pawn, R.Dt); // World collision, no actor created
        assert(!Trial.Spawned(Crawler));
        assert(Trial.CanSpawn(R.Pawn) && !Trial.Spawned(0));
        assert(Trial.CanSpawn(R.Pawn) && Trial.Spawned(Crawler));
        assert(Trial.GetPhase() == Phase::Encounter);
        assert(!Trial.CanSpawn(R.Pawn) && !Trial.Spawned(Crawler + 1));
        assert(!Trial.Defeated(Crawler + 1) && !Trial.GateOpen());

        Room Early = R;
        Early.Move(2056., 500., 2 * Hz);
        assert(Early.Trial.GetPhase() == Phase::Encounter);
        assert(Early.Trial.Defeated(Crawler));
        Early.Move(2060., 500., Hz);
        assert(Early.Trial.GetPhase() == Phase::Gate);

        assert(Trial.Defeated(Crawler) && Trial.GateOpen() && !Trial.Defeated(Crawler));
        R.Move(1810., 500., 2 * Hz);
        Room Warp = R;
        Warp.Trial.Observe({2056., 500., 850., true}, R.Dt);
        Warp.Trial.Observe({2054., 500., 130., true}, R.Dt);
        Warp.Trial.Observe({2056., 500., 130., true}, R.Dt);
        assert(Warp.Trial.GetPhase() == Phase::Gate);

        for (double Y : {466.999, std::nextafter(467., 0.), 500., std::nextafter(533., Inf), 533.001})
        {
            Room Pass = R;
            Pass.Move(1925., Y, Hz);
            const bool Inside = Y != 466.999 && Y != 533.001;
            Pass.Pawn.Speed = 130.;
            for (int I = 0; I <= Hz; ++I)
            {
                Pass.Pawn.X += Pass.Pawn.Speed * Pass.Dt;
                Pass.Trial.Observe(Pass.Pawn, Pass.Dt);
                assert((Pass.Trial.GetPhase() == Phase::Complete) == (Inside && Pass.Pawn.X >= 2055.));
            }
            if (!Inside) continue;
            const double Finished = Pass.Trial.Elapsed();
            assert(Finished < 60.); // Duration is assessed separately from gate access.
            Pass.Move(1900., 500., Hz);
            Pass.Move(2100., 500., Hz);
            assert(Pass.Trial.GetPhase() == Phase::Complete && Pass.Trial.GateOpen());
            assert(Pass.Trial.Elapsed() == Finished && !Pass.Trial.CanSpawn(Pass.Pawn));
        }

        R.Move(2050., 500., 2 * Hz);
        R.Trial.Observe({2052., NaN, 90., true}, R.Dt);
        R.Move(2056., 500., 3);
        assert(Trial.GetPhase() == Phase::Gate);
        R.Move(1950., 500., Hz);
        R.Move(2100., 500., Hz);
        assert(Trial.GetPhase() == Phase::Complete);
    }

    void CheckInvalidInput()
    {
        Room R(60);
        auto& Trial = R.Trial;
        for (auto Invalid : {Sample{500., 500., 0., true}, Sample{100., 541., 0., true},
                             Sample{100., 500., 0., false}, Sample{Inf, 500., 0., true},
                             Sample{100., NaN, 0., true}, Sample{100., 500., NaN, true}})
            Trial.Observe(Invalid, R.Dt);
        assert(Trial.GetPhase() == Phase::Entry && Trial.Elapsed() == 0.);
        R.Approach();
        const double Start = Trial.Elapsed();
        Trial.Observe(R.Pawn, 0.);
        assert(Trial.Elapsed() == Start && Trial.MovementSeconds() == 0.);
        for (double Dt : {-1., NaN, Inf, 15.})
        {
            Run Broken = Trial;
            Broken.Observe(R.Pawn, Dt);
            assert(Broken.Elapsed() == Start && Broken.GetPhase() == Phase::Camera);
        }
        R.Move(1100., 500., 15 * R.Hz);
        assert(Trial.GetPhase() == Phase::Movement && !Trial.CanSpawn(R.Pawn));
        R.Move(1200., 500., R.Hz);
        assert(Trial.GetPhase() == Phase::Movement);
        R.Move(1200., 500., 1, false);
        assert(Trial.GetPhase() == Phase::Movement);
        R.Move(1200., 500., 1);
        assert(Trial.GetPhase() == Phase::Ready);
    }

    void CheckDiscontinuity()
    {
        Room R(60);
        R.Approach();
        R.Move(1200., 500., R.Hz);
        R.Move(1200., 500., 14 * R.Hz - 1);
        R.Pawn.X = 1750.; // Warp on the last tick, after forward movement.
        R.Trial.Observe(R.Pawn, R.Dt);
        R.Move(1750., 500., R.Hz);
        assert(R.Trial.GetPhase() == Phase::Camera && R.Trial.MovementSeconds() == 0.);
        assert(!R.Trial.CanSpawn(R.Pawn));
        R.Move(1100., 500., 2 * R.Hz);
        R.Move(1100., 500., 1);
        R.Move(1100., 500., 15 * R.Hz);
        assert(R.Trial.GetPhase() == Phase::Movement); // Lost previous advance
        R.Move(1200., 500., R.Hz);
        R.Move(1200., 500., 1);
        assert(R.Trial.GetPhase() == Phase::Ready);
    }

    void CheckSlowFrame()
    {
        Room R(60);
        R.Trial.Observe(R.Pawn, R.Dt);
        R.Move(450., 500., R.Hz);
        R.Pawn = {620., 500., 850., false};
        R.Trial.Observe(R.Pawn, .2);
        assert(R.Trial.GetPhase() == Phase::Camera);
        R.Move(1100., 500., R.Hz);
        R.Move(1100., 500., 1);
        R.Pawn.Speed = 87.2;
        R.Trial.Observe(R.Pawn, .2);
        R.Pawn.X += .2 * R.Pawn.Speed;
        R.Trial.Observe(R.Pawn, R.Dt); // Pawn displacement from the preceding long frame
        R.Move(1200., 500., R.Hz);
        R.Move(1200., 500., 14 * R.Hz);
        assert(R.Trial.GetPhase() == Phase::Ready);
    }
}

int main()
{
    CheckInvalidInput();
    CheckDiscontinuity();
    CheckSlowFrame();
    for (int Hz : {30, 60, 120}) CheckRoute(Hz);
    std::cout << "First Descent minute: deferred encounter and single gate crossing at 30/60/120 Hz passed\n";
}
