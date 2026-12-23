// Portable pinhole and plane check for the entrance only. Not UE collision or a render.
#include "FirstDescentScene/SceneRules.h"
#include <cassert>
#include <iostream>

using FirstDescentScene::EntryView;
using FirstDescentScene::FrameEntry;

namespace
{
    constexpr double Rad = 3.141592653589793 / 180.;
    constexpr double Height = 178.82;  // #94, standing model only
    constexpr double Aspect = 16. / 9.;
    constexpr double Probe = 12.;
    constexpr double Padding = 12.5 + Probe; // half a wall + camera radius

    struct Point { double X, Y, Z; };
    struct Image { double U, V; };

    // The first three pairs of cells form a rectangle. All tested camera
    // segments stay west of the change in corridor width at X=600.
    double Travel(Point Pawn, Point Delta)
    {
        double T = 1.;
        if (Delta.X < 0.) T = std::min(T, (Padding - Pawn.X) / Delta.X);
        if (Delta.Y < 0.) T = std::min(T, (400. + Padding - Pawn.Y) / Delta.Y);
        if (Delta.Y > 0.) T = std::min(T, (800. - Padding - Pawn.Y) / Delta.Y);
        if (Delta.Z < 0.) T = std::min(T, (Probe - Pawn.Z) / Delta.Z);
        if (Delta.Z > 0.) T = std::min(T, (300. - Probe - Pawn.Z) / Delta.Z);
        assert(T >= 0. && T <= 1.);
        return T;
    }

    EntryView Camera(char Mode, Point P, double Yaw, double Pitch)
    {
        const double C = std::cos(Yaw * Rad), S = std::sin(Yaw * Rad);
        const double Cp = std::cos(Pitch * Rad), Sp = std::sin(Pitch * Rad);
        const double Along = -350. * Cp - 60. * Sp;
        const Point Arm{Along*C - 45.*S, Along*S + 45.*C, 60.*Cp - 350.*Sp};
        const double Scale = Travel(P, Arm);
        EntryView Eye{P.X + Arm.X*Scale, P.Y + Arm.Y*Scale, P.Z + Arm.Z*Scale, 0., 0.};
        if (Mode != 'A')
        {
            const double Side = FirstDescentScene::Framing(0.).Side - 45.*Scale;
            Eye.X -= Side*S;
            Eye.Y += Side*C;
            if (Mode == 'C') Eye = FrameEntry(Eye, P.X, P.Y, P.Z, Yaw, Pitch, 0.);
            const Point Ray{Eye.X - P.X, Eye.Y - P.Y, Eye.Z - P.Z};
            const double T = Travel(P, Ray);
            Eye = {P.X + T*Ray.X, P.Y + T*Ray.Y, P.Z + T*Ray.Z, T*Eye.Yaw, T*Eye.Pitch};
        }
        Eye.Yaw += Yaw;
        Eye.Pitch += Pitch;
        assert(Eye.X >= Padding - 1e-6 && Eye.X < 600. - Padding);
        assert(Eye.Y >= 400. + Padding - 1e-6 && Eye.Y <= 800. - Padding + 1e-6);
        assert(Eye.Z >= Probe - 1e-6 && Eye.Z <= 300. - Probe + 1e-6);
        return Eye;
    }

    Image Project(EntryView Eye, Point Target)
    {
        // Horizontal FOV 90 degrees. Normalized frame edges are -1 and +1.
        const double X = Target.X - Eye.X, Y = Target.Y - Eye.Y, Z = Target.Z - Eye.Z;
        const double C = std::cos(Eye.Yaw*Rad), S = std::sin(Eye.Yaw*Rad);
        const double Cp = std::cos(Eye.Pitch*Rad), Sp = std::sin(Eye.Pitch*Rad);
        const double F = X*C + Y*S;
        const double Depth = F*Cp + Z*Sp;
        assert(Depth > 0.);
        return {(-X*S + Y*C) / Depth, Aspect * (Z*Cp - F*Sp) / Depth};
    }

    double Edge(EntryView Eye, Point Target)
    {
        const auto Screen = Project(Eye, Target);
        return std::max(std::abs(Screen.U), std::abs(Screen.V));
    }

    void Reference()
    {
        const Point P{100.,500.,96.};
        const auto A = Camera('A', P, 0., 0.);
        const auto B = Camera('B', P, 0., 0.);
        const auto C = Camera('C', P, 0., 0.);
        const double Distance = std::hypot(A.X - P.X, A.Y - P.Y, A.Z - P.Z);
        assert(std::abs(Distance - 77.21) < .01);
        for (auto Eye : {A, B})
        {
            assert(Project(Eye, {100.,500.,Height}).V > 1.);
            assert(Project(Eye, {100.,500.,0.}).V < -1.);
        }
        for (auto Eye : {A, B, C})
        {
            const auto Head = Project(Eye, {100.,500.,Height});
            const auto Foot = Project(Eye, {100.,500.,0.});
            const auto Next = Project(Eye, {500.,500.,0.});
            std::cout << "Eye " << Eye.X << ',' << Eye.Y << ',' << Eye.Z
                      << " head " << Head.U << ',' << Head.V << " feet " << Foot.U << ',' << Foot.V
                      << " checkpoint " << Next.U << ',' << Next.V << '\n';
        }
        assert(Edge(C, {100.,500.,Height}) < .8 && Edge(C, {100.,500.,0.}) < .8);
        assert(Edge(C, {500.,500.,0.}) < .5);
    }

    void Coverage()
    {
        double Worst = 0., Road = 0.;
        int Samples = 0;
        for (int X = 100; X <= 460; ++X)
        for (double Y : {470.,500.,530.})
        for (double Yaw : {-5.,0.,5.})
        for (double Pitch : {-5.,0.,5.})
        {
            const Point P{double(X), Y, 96.};
            const auto Eye = Camera('C', P, Yaw, Pitch);
            ++Samples;
            // Deliberately simple standing proxy, not the animated body or blade.
            for (double Dx : {-14.,14.})
            for (double Dy : {-22.,22.})
            for (double Z : {0.,Height})
                Worst = std::max(Worst, Edge(Eye, {P.X+Dx, Y+Dy, Z}));
            Road = std::max(Road, Edge(Eye, {500.,500.,0.}));
        }
        std::cout << Samples << " views, peak proxy " << Worst << ", checkpoint " << Road << '\n';
        assert(Worst < 1. && Road < 1.);
    }

    void ReturnToB()
    {
        const EntryView Base{13.,47.,88.,0.,0.};
        for (auto Eye : {FrameEntry(Base,460.,500.,96.,0.,0.,0.), FrameEntry(Base,1100.,500.,96.,0.,0.,0.),
                         FrameEntry(Base,100.,500.,96.,180.,0.,0.), FrameEntry(Base,100.,500.,96.,0.,60.,0.),
                         FrameEntry(Base,100.,650.,96.,0.,0.,0.), FrameEntry(Base,100.,500.,96.,0.,0.,1.)})
            assert(Eye.X == Base.X && Eye.Y == Base.Y && Eye.Z == Base.Z && Eye.Yaw == 0. && Eye.Pitch == 0.);
        for (int Hz : {30,60,120,240})
        for (double V : {400.,650.,850.})
        {
            auto Last = Camera('C', {100.,500.,96.}, 0., 0.);
            double Peak = 0.;
            for (double X = 100. + V/Hz; X <= 460. + V/Hz; X += V/Hz)
            {
                const auto Eye = Camera('C', {X,500.,96.}, 0., 0.);
                assert(Eye.Yaw >= Last.Yaw && Eye.Yaw <= 0.);
                Peak = std::max(Peak, Eye.Yaw - Last.Yaw);
                Last = Eye;
            }
            assert(Last.Yaw == 0. && Last.Pitch == 0.);
            if (Hz == 30) std::cout << V << " cm/s, 30 Hz, peak yaw step " << Peak << " deg\n";
        }
    }
}

int main()
{
    Reference();
    Coverage();
    ReturnToB();
}
