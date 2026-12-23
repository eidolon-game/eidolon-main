#include "FirstDescentScene/SceneRules.h"
#include "Private/Audio/EidolonMinuteAudio.h"
#include "Combat/EidolonCrawlerReview.h"
#include <cassert>
#include <iostream>

using namespace FirstDescentScene;
namespace Audio = EidolonMinuteAudio;

static void TestSwing(int Hz)
{
    for (int Contact : {-1, 0, 1})
    {
        Motion M;
        M.Begin(Pose::Light, 0.);
        int Hits = 0, Misses = 0;
        for (int I = 0; I <= Hz; ++I)
        {
            const double T = double(I) / Hz;
            const auto Decision = M.Resolve(T, Contact == 1 || (Contact == 0 && T < .20));
            if (Decision == Motion::Decision::Strike)
            {
                ++Hits;
                assert(T >= .20 && T <= .32);
            }
            if (Decision == Motion::Decision::Miss) ++Misses;
        }
        assert(Hits == (Contact == 1) && Misses == (Contact != 1) && !M.Pending);
    }
    Motion M;
    M.Begin(Pose::Light, 0.);
    assert(M.Resolve(.19, true) == Motion::Decision::Wait);
    M.Begin(Pose::Dodge, .19);
    assert(M.Resolve(.23, true) == Motion::Decision::Wait && !M.Pending);
    M.Begin(Pose::Light, 1.);
    assert(M.Resolve(1.40, true) == Motion::Decision::Miss);
}

static void TestPoses(int Hz)
{
    Motion M;
    M.Begin(Pose::Jump, 0.);
    assert(M.Sample(0., false, false, false) == JumpOff);
    for (int I = 0; I < Hz * 2; ++I)
        assert(M.Sample(double(I) / Hz, false, false, false) < JumpDown);
    assert(std::abs(M.Sample(2., true, false, false) - JumpDown) < .00001);
    assert(M.Sample(2.01, false, true, false) > JumpDown);
    assert(M.Sample(2.09, false, true, false) < 0.);
    M.Begin(Pose::Jump, 0.);
    assert(std::abs(M.Sample(.35, true, false, false) - JumpDown) < .00001);
    assert(M.Sample(.7, false, false, false) < 0.);
    M.Begin(Pose::Dodge, 0.);
    assert(M.Sample(.15, false, true, false) >= 0.);
    assert(M.Sample(.22, true, false, false) > .20);
    assert(M.Sample(.23, false, true, false) < 0.);
    M.Begin(Pose::Hit, 0.);
    assert(M.Sample(.03, false, false, false) > 0.);
    assert(M.Sample(.05, false, true, false) < 0.);
    assert(M.Sample(.06, false, false, true) < 0.);
}

static bool Clearance(double Time, double X, double Y)
{
    const double R = Gate(Time).AngleDeg * std::acos(-1.) / 180.;
    // Inverse turn about the fixed world hinge. Closed axes X forward, Y right.
    X -= 1.5;
    Y += 72.;
    return !Overlaps(X * std::cos(R) - Y * std::sin(R) + 1.5,
                     X * std::sin(R) + Y * std::cos(R) - 72., 46.);
}

static void TestGate(int Hz)
{
    assert(Gate(0.).LiftCm == 0. && Gate(0.).AngleDeg == 0.);
    assert(std::abs(Gate(3./60.).LiftCm - .35) < .00001);
    assert(Gate(40./60.).AngleDeg == 90.);
    assert(Gate(68./60.).AngleDeg == 90.);
    assert(!Clearance(0., 0., 0.));
    assert(!Clearance(2., 1.5, -72.));
    bool Interrupted = false;
    for (int I = 0; I <= 2 * Hz; ++I)
    {
        const double T = double(I) / Hz;
        assert(Clearance(T, -500. + 400. * T, 0.));
        assert(Clearance(T, -350. + 650. * T, 0.));
        if (!Clearance(T, -100. + 650. * T, 0.)) Interrupted = true;
    }
    assert(Interrupted);
}

static void TestAudio()
{
    Audio::Room Room(1, 1);
    assert(Room.Spawn(1, 22));
    assert(Room.Sword({1,1,1},true,0,0).Count == 1);
    assert(Room.Sword({1,1,1},true,22,20).Count == 0);
    assert(Room.PrepareBite({1,22,1}).Count == 1);
    assert(Room.Bite({1,22,1},12,0,false).Count == 1);
    assert(Room.PrepareBite({1,22,2}).Count == 1);
    assert(Room.Bite({1,22,2},12,3,true).Count == 3);
    assert(Room.PrepareBite({1,22,3}).Count == 1);
    assert(Room.GateOpened(1,22).FadeWindup);
    assert(Room.Bite({1,22,3},12,12,false).Count == 0);
    assert(Room.Sword({1,1,2},true,22,.4f).Count == 2);
    assert(Room.GateOpened(1,22).Count == 0);
    assert(Room.Exit(1,1).Count == 1 && Room.Exit(1,1).Count == 0);
}

int main()
{
    for (int Hz : {30,60,120,240})
    {
        TestSwing(Hz);
        TestPoses(Hz);
        TestGate(Hz);
        std::cout << "Motion, swing and stock gate envelope at " << Hz << " Hz OK\n";
    }
    const auto Arm = Framing(1.);
    // Straight ahead, stock reach minus 35 cm, unobstructed. A proxy, not a render.
    const double X = EidolonCrawlerReview::StockReach - 35.;
    const double B = Arm.Side * X / std::hypot(350. - Arm.Forward + X, Arm.Side);
    const double A = 45. * X / std::hypot(350. + X, 45.);
    assert(A < 42. && B > 42.);
    std::cout << "Minimum XY distance to camera ray (cm), A " << A << " B " << B << "\n";
    TestAudio();
    std::cout << "Single resolution, windup cancellation and exit audio OK\n";
}
