// Scheletro rigido di Varn. La scena usa metri, assi di Unreal e un'origine
// sull'orlo della Gola. Questo file è condiviso col collaudo senza motore.
#pragma once
#include <cmath>

namespace GolaVarn
{
    enum EPart
    {
        Chest, Head, Jaw, Rib, UpperL, LowerL, HandL, UpperR, LowerR, HandR,
        Knuckles, Thumb, Abel, Blades, Parts
    };

    struct V
    {
        double x = 0., y = 0., z = 0.;
        V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
        V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
        V operator*(double f) const { return {x*f, y*f, z*f}; }
    };
    inline double Dot(V a, V b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
    inline V Cross(V a, V b) { return {a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x}; }
    inline double Length(V a) { return std::sqrt(Dot(a, a)); }
    inline V Dir(V a) { return a * (1. / Length(a)); }
    inline V Mix(V a, V b, double f) { return a + (b-a)*f; }
    inline double Limit(double f, double a, double b) { return f < a ? a : (f > b ? b : f); }
    inline double Ease(double a, double b, double t)
    {
        const double f = Limit((t-a)/(b-a), 0., 1.);
        return f*f*(3.-2.*f);
    }

    struct Frame
    {
        V p{};
        V i{1.,0.,0.}, j{0.,1.,0.}, k{0.,0.,1.};
        V Turn(V q) const { return i*q.x + j*q.y + k*q.z; }
        V Point(V q) const { return p + Turn(q); }
        Frame Child(Frame b) const { return { Point(b.p), Turn(b.i), Turn(b.j), Turn(b.k) }; }
    };

    inline Frame Tilt(double angle)
    {
        const double c = std::cos(angle), s = std::sin(angle);
        return {{}, {1.,0.,0.}, {0.,c,s}, {0.,-s,c}};
    }
    inline Frame Spin(double angle)
    {
        const double c = std::cos(angle), s = std::sin(angle);
        return {{}, {c,s,0.}, {-s,c,0.}, {0.,0.,1.}};
    }
    inline Frame Roll(double angle)
    {
        const double c = std::cos(angle), s = std::sin(angle);
        return {{}, {c,0.,-s}, {0.,1.,0.}, {s,0.,c}};
    }
    inline Frame At(V p, Frame f = {}) { f.p = p; return f; }

    struct Beats
    {
        // Un errore sul tasto non fa ricrescere la costola o riapparire i pugnali.
        double start[8]{};
        int last = -1;
        void Observe(double t, int q, int count, double fall)
        {
            if (t < 8.5) return;
            const int next = count > 0 && q >= count ? 7 : (q > 6 ? 6 : q);
            while (last < next)
            {
                ++last;
                start[last] = last == 7 ? fall : (last == 0 ? 8.5 : t);
            }
        }
        double Age(int q, double t) const { return q > last ? 0. : Limit(t-start[q], 0., 300.); }
    };

    struct Terrain { double left = 0., plaza = 0., roofs = 0.; };
    struct Shot { V from{}, to{}; double fov = 68.; };
    struct Pose
    {
        Frame part[Parts]{};
        Shot shot{};
        bool showRib = true, showBlades = true;
        V wristGoal[2]{};
    };

    constexpr double Humerus = 52., Forearm = 61.;
    constexpr V Hinge{0.,-2.8,11.}, RibMount{12.,-22.,53.};
    constexpr V Stand{28.,-7.5,81.7};
    constexpr V FingersPivot{0.,-14.,0.}, ThumbPivot{-6.3,-4.5,-.8};

    inline Frame Segment(V shoulder, V end, V normal)
    {
        // Omero e avambraccio sono modellati lungo -Y.
        const V axis = Dir(shoulder - end);
        const V side = Dir(Cross(axis, normal));
        return {shoulder, side, axis, Cross(side, axis)};
    }

    inline void Arm(Pose& r, bool right, V wrist, Frame palm, double unfold)
    {
        const double s = right ? 1. : -1.;
        const int base = right ? UpperR : UpperL;
        const V shoulder = r.part[Chest].Point({30.*s,-2.,72.});
        const V d = Dir(wrist-shoulder);
        const double length = Limit(Length(wrist-shoulder), Forearm-Humerus+.25, Humerus+Forearm-.25);
        const V reach = shoulder + d*length;
        r.wristGoal[right ? 1 : 0] = wrist;
        // Due ossa di lunghezza fissa. Il gomito si piega verso l'esterno.
        const V guide = Mix({s*.42,1.,.04}, {s, .46, .06}, unfold);
        const V pole = Dir(guide - d*Dot(d, guide));
        const double along = (Humerus*Humerus-Forearm*Forearm+length*length)/(2.*length);
        const double out = std::sqrt(Humerus*Humerus-along*along);
        const V elbow = shoulder + d*along + pole*out;
        const V dorsal = Dir(Cross(d, pole))*s;
        r.part[base] = Segment(shoulder, elbow, dorsal);
        r.part[base+1] = Segment(elbow, reach, dorsal);
        r.part[base+2] = At(reach, palm);
    }

    inline Shot Camera(const Pose& r, double t, const Beats& beats)
    {
        const double intro = Ease(.1, 7.85, t);
        const Frame& head = r.part[Head];
        const V face = head.Point({0.,-12.,17.});
        const V plaza = r.part[HandR].Point({0., -17., 0.});
        const V mount = r.part[Abel].Point({.17,-.12,1.35});
        const double since = beats.last < 0 ? 0. : beats.Age(beats.last, t);
        const double drift = Ease(0., 1.4, since);
        switch (beats.last)
        {
        case 0:
            // La torre della Fiamma si trova a sud del polso. Restiamo sul
            // lato orientale della piazza anche nel successivo primo piano.
            return {{97.-4.*drift,-173.,48.}, Mix(plaza,face,.37), 73.};
        case 1:
            return {head.Point({-40.+8.*drift,-81.,-4.}), head.Point({0.,-11.,11.}), 65.};
        case 2:
            return {mount+V{4.6-.81*drift,-8.8,-.4}, mount+V{-.62,0.,-.12}, 46.};
        case 3:
        {
            // Le dita si chiudono verso il basso. Seguiamo la presa con
            // l'asse ottico e teniamo stabile il carrello sopra le case.
            const double curl = Ease(.02,.48,since);
            const V focus = plaza+V{0.,-1.2,-6.7-3.25*curl};
            return {{58.-4.*drift,-150.+2.*drift,63.-2.*drift}, focus, 69.};
        }
        case 4:
            return {{-5.+5.*drift,-91.,34.}, Mix(V{11., -21., 53.}, r.part[Rib].p, .46*(1.-Ease(1.,2.1,since))), 59.};
        case 5:
        {
            const V rail = Mix({72.,-128.,60.},{45.,-93.,95.},drift);
            return {rail, Mix(V{34.,-38.,65.},Mix(r.part[UpperR].p,face,.61),drift), 72.};
        }
        case 6:
            return {head.Point({14.-2.*drift,-39.+4.*drift,17.4}), head.Point({7.9,-17.,20.}), 48.};
        case 7:
        {
            const double back = Ease(0., 4.7, since);
            return {{-57.,-163.-24.*back,51.+15.*back}, {0.,0.,Limit(face.z*.7,6.,78.)}, 69.};
        }
        default:
            return {Mix({76.,-175.,58.}, {34.,-201.,34.},intro),
                    {0.,-2.,Limit(face.z*.58+4.,6.,66.)}, 72.};
        }
    }

    inline Frame Spine(double t, double lift, double fall)
    {
        const double pitch = .087*Ease(2.6,6.6,t) + .037*std::sin(t*1.26) - .92*Ease(.0,3.8,fall);
        const double breath = .48*std::sin(t*1.49);
        return At({0.,0.,lift+48.+breath},Spin(.043*std::sin(t*.72)).Child(Tilt(pitch))).Child(At({0.,0.,-48.}));
    }

    inline Pose Evaluate(double t, double lift, Terrain ground, const Beats& beats)
    {
        Pose r;
        const double fall = beats.Age(7,t);
        const double open = Ease(2.6,6.6,t);
        const double retreat = Ease(.02,2.82,fall);
        const double unfold = open * (1.-retreat);
        const double gasp = Ease(0.,.39,beats.Age(1,t))*(1.-Ease(0.,.72,beats.Age(2,t)));
        const double anger = Ease(0.,.48,beats.Age(6,t));
        r.part[Chest] = Spine(t, lift, fall);
        const Frame& chest = r.part[Chest];
        const double nod = .14+.16*std::sin(t*1.27)-.18*gasp+.22*anger-.25*retreat;
        r.part[Head] = chest.Child(At({0.,-3.,88.}, Spin(.11*std::sin(.74*t)).Child(Tilt(nod))));
        const double jaw = .095+.043*std::sin(t*2.7)+.62*gasp+.52*Ease(0.,.42,fall);
        r.part[Jaw] = r.part[Head].Child(At(Hinge,Tilt(jaw)));
        r.part[Abel] = chest.Child(At(Stand));
        const double flight = Limit(beats.Age(2,t)-.21, 0., 2.45);
        // Il lancio e la caduta congelano la posa al distacco. I pezzi liberi
        // non seguono più né il respiro né la successiva caduta del busto.
        const Frame launch = flight > 0. ? Spine(t-flight,0.,0.) : chest;
        const V release = launch.Point(Stand+V{.31,-.85,1.575});
        r.part[Blades] = At(release+V{-4.2*flight,-67.*flight,-36.*flight-4.905*flight*flight},
                            Tilt(.51+.077*flight).Child(Roll(.2*flight)));
        r.showBlades = flight == 0. || (flight < 2.45 && r.part[Blades].p.z > -5.);
        const double loose = Limit(beats.Age(4,t)-.12, 0., 4.1);
        const Frame detach = loose > 0. ? Spine(t-loose,0.,0.) : chest;
        const V old = detach.Point(RibMount);
        const V drop{5.7*loose,-7.45*loose,-7.2*loose-4.905*loose*loose};
        r.part[Rib] = At(old+drop,detach.Child(Tilt(-.81*loose)).Child(Roll(1.11*loose)));
        r.showRib = loose == 0. || r.part[Rib].p.z > -32.;

        const double liftHand = std::sin(3.141592653589793*unfold);
        // Il primo tratto della ricaduta piega le braccia. Attutiamo il
        // rientro del polso, che altrimenti accelera due volte con il busto.
        const double relax = Ease(0.,2.8,fall);
        const double sweep = Ease(.0,.32,beats.Age(0,t))*(1.-Ease(.32,.89,beats.Age(0,t)));
        const double fist = Ease(.02,.48,beats.Age(3,t))*(1.-Ease(.0,.69,beats.Age(4,t)));
        const double climb = Ease(.0,.92,beats.Age(5,t));
        const V restR = chest.Point({23.,-17.,14.});
        const V restL = chest.Point({-23.,-17.,14.});
        // La mano aperta sfiora i tetti. Le punte restano dalla parte
        // della piazza, senza passare attraverso i campanili del Tempio.
        const double bed = ground.roofs > ground.plaza ? ground.roofs : ground.plaza;
        const V goalR{14.+4.*fist, -85.8+5.*fist+9.*climb, bed+8.83+18.*sweep+14.5*fist+15.*climb};
        const V goalL{-43.,-27.,ground.left+10.79};
        const V wristR = Mix(restR, goalR, unfold) + V{0.,0.,(22.-12.*relax)*liftHand};
        const V wristL = Mix(restL, goalL, unfold) + V{0.,0.,(18.-10.*relax)*liftHand};
        Arm(r, false, wristL, Spin(-.16).Child(Tilt(.075)), unfold);
        Arm(r, true, wristR, Spin(-.064+.19*fist).Child(Tilt(.092+.19*sweep+.13*fist)), unfold);
        r.part[Knuckles] = r.part[HandR].Child(At(FingersPivot,Tilt(.78*fist)));
        r.part[Thumb] = r.part[HandR].Child(At(ThumbPivot,Spin(.68*fist).Child(Tilt(.43*fist))));
        r.shot = Camera(r,t,beats);
        return r;
    }
}
