// Condivide lo stesso risolutore del gioco. Non carica Unreal e non avvia la partita.
#include "../Source/LaGola/GolaVarnPosa.inl"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iomanip>

using namespace GolaVarn;

static unsigned Frames = 0;
static double Worst = 0.;
static double Step = 0.;
static double Alignment = 1.;
static int PeakJoint = -1;
static double PeakTime = 0.;

static void Require(bool good, const char* cause, double t)
{
    if (!good)
    {
        std::fprintf(stderr, "Varn %.6f s: %s\n", t, cause);
        std::exit(1);
    }
}

static double Elevation(double t, const Beats& beats)
{
    const double u = Limit(1.-t/8.,0.,1.);
    return -150.*(u*u+Limit(beats.Age(7,t)/5.,0.,1.));
}

static void Check(const Pose& r, double t)
{
    ++Frames;
    for (const Frame& f : r.part)
    {
        Require(std::isfinite(Length(f.p)), "perno non finito", t);
        Require(std::abs(Length(f.i)-1.)<1.e-7 && std::abs(Length(f.j)-1.)<1.e-7 &&
                std::abs(Length(f.k)-1.)<1.e-7 && Length(Cross(f.i,f.j)-f.k)<1.e-7, "assi", t);
    }
    Require(Length(r.part[Jaw].p-r.part[Head].Point(Hinge))<1.e-6, "mandibola", t);
    Require(Length(r.part[Knuckles].p-r.part[HandR].Point(FingersPivot))<1.e-6, "dita", t);
    Require(Length(r.part[Thumb].p-r.part[HandR].Point(ThumbPivot))<1.e-6, "pollice", t);
    Require(Length(r.part[Abel].p-r.part[Chest].Point(Stand))<1.e-6, "spalla", t);
    for (int hand = 0; hand < 2; ++hand)
    {
        const int base = hand == 1 ? UpperR : UpperL;
        const V elbow = r.part[base].Point({0.,-Humerus,0.});
        const V wrist = r.part[base+1].Point({0.,-Forearm,0.});
        Require(Length(elbow-r.part[base+1].p)<1.e-6, "gomito", t);
        Require(Length(wrist-r.part[base+2].p)<1.e-6, "polso", t);
        const double err = Length(wrist-r.wristGoal[hand]);
        if (err>Worst) Worst = err;
    }
    Require(r.shot.fov>20. && r.shot.fov<90., "ottica", t);
    Require(r.shot.from.z>12. && Length(r.shot.to-r.shot.from)>3., "camera", t);
}

static unsigned Grips = 0;
static void Grip(const Pose& r, double t)
{
    const V ahead = Dir(r.shot.to-r.shot.from);
    const V side = Dir(Cross({0.,0.,1.},ahead));
    const V up = Cross(ahead,side);
    const double factor = .5/std::tan(r.shot.fov*3.141592653589793/360.);
    const V marks[] = {r.part[HandR].Point({0.,-7.,0.}),
        r.part[Knuckles].Point({-6.,-9.,-.5}),r.part[Knuckles].Point({6.,-9.,-.5}),
        r.part[Knuckles].Point({0.,-15.,-2.}),r.part[Thumb].Point({-6.,-7.,-1.})};
    for (V point : marks)
    {
        const V v = point-r.shot.from;
        const double depth = Dot(ahead,v);
        Require(depth>0., "dito dietro la camera",t);
        const double x = .5+factor*Dot(side,v)/depth, y = .5-factor*Dot(up,v)/depth*16./9.;
        Require(x>.25 && x<.75 && y>.08 && y<.71, "presa coperta dal comando",t);
        Require(point.z>29.16, "mano sotto il tetto della Locanda",t);
    }
    ++Grips;
}

static void Run(Terrain ground, double interval, int hz)
{
    Beats beats;
    Pose prev;
    bool seenBlade = true, seenRib = true;
    const int count = 7;
    const double fall = 8.5+interval*count;
    for (int i=0; i<=(fall+5.55)*hz; ++i)
    {
        const double t = i/double(hz);
        const int q = int(Limit((t-8.5)/interval,0.,double(count)));
        beats.Observe(t,q,count,fall);
        const Pose r = Evaluate(t,Elevation(t,beats),ground,beats);
        Check(r,t);
        if (ground.roofs>0. && beats.last==3) Grip(r,t);
        Require(seenRib || !r.showRib, "costola ricomparsa", t);
        Require(seenBlade || !r.showBlades, "lame ricomparse", t);
        if (i>0)
        {
            for (int j=0; j<Parts; ++j)
            {
                if ((j==Blades && !r.showBlades) || (j==Rib && !r.showRib)) continue;
                const double change = Length(r.part[j].p-prev.part[j].p);
                if (change*hz>Step) { Step = change*hz; PeakJoint=j; PeakTime=t; }
                for (double d : {Dot(r.part[j].i,prev.part[j].i),Dot(r.part[j].k,prev.part[j].k)})
                    if (d<Alignment) Alignment=d;
            }
        }
        seenRib=r.showRib;
        seenBlade=r.showBlades;
        prev=r;
    }
    Require(!seenBlade && !seenRib, "resti sospesi", fall);
    Require(prev.part[Head].p.z < -35., "rientro sotto la Gola", fall);
}

static void WriteV(std::ofstream& file, V a)
{
    file << ' ' << a.x << ' ' << a.y << ' ' << a.z;
}

static void Snapshot(std::ofstream& file, const char* label, double time)
{
    Beats beats;
    for (int q=0; q<=7 && 8.5+q*1.35<=time; ++q)
        beats.Observe(8.5+q*1.35,q,7,17.95);
    const Pose p = Evaluate(time, Elevation(time,beats), {4.3,15.47,30.91}, beats);
    file << label << ' ' << p.showRib << ' ' << p.showBlades << ' ' << p.shot.fov;
    WriteV(file,p.shot.from);
    WriteV(file,p.shot.to);
    file << '\n';
    for (const Frame& f : p.part)
    {
        WriteV(file,f.p); WriteV(file,f.i); WriteV(file,f.j); WriteV(file,f.k);
        file << '\n';
    }
}

int main(int argc, char** argv)
{
    for (const Terrain floor : {Terrain{0.,7.2},Terrain{3.,15.47},Terrain{5.,16.},Terrain{8.,10.},Terrain{4.3,15.47,30.91}})
        for (const double seconds : {.30,.61,1.35,1.9,4.2})
            for (const int hz : {20,30,60,120})
                Run(floor,seconds,hz);
    std::printf("Varn: %u fotogrammi, limite polso %.6f m, velocita massima %.3f m/s\n",Frames,Worst,Step);
    std::printf("Varn: picco osso=%d a %.6f s, minimo coseno=%.6f\n",PeakJoint,PeakTime,Alignment);
    if (argc==2)
    {
        std::ifstream existing(argv[1]);
        Require(!existing.good(),"file delle pose gia presente",0.);
        std::ofstream out(argv[1]);
        out << std::setprecision(12);
        Snapshot(out,"Risveglio",5.);
        Snapshot(out,"Varn",8.35);
        Snapshot(out,"Mano",8.89);
        Snapshot(out,"Bocca",10.41);
        Snapshot(out,"Abel",11.33);
        Snapshot(out,"Presa",13.07);
        Snapshot(out,"Costola",14.58);
        Snapshot(out,"Salita",16.26);
        Snapshot(out,"Occhio",17.1);
        Snapshot(out,"Caduta",19.24);
        out.flush();
        Require(out.good(),"salvataggio pose",0.);
    }
    std::printf("Varn: %u prese con cinque punti visibili sopra le case\n",Grips);
    Require(Grips>1000, "prese insufficienti",0.);
    Require(Worst<1.e-5, "la mano non raggiunge il bersaglio",0.);
    Require(Step<170., "scatto di posizione",PeakTime);
    Require(Alignment>.80, "inversione di un osso",PeakTime);
    return 0;
}
