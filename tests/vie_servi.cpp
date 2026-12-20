// Banco numerico, senza Unreal. Le collisioni e la navigazione si provano nel gioco.
#include "../Source/LaGola/GolaVieServi.inl"
#include <cstdio>

int main()
{
    using namespace GolaVieServi;
    const Punto orlo{0.,10500.}, piazza{0.,-200.};
    if (Fuori(500.,-500.,1.) || Fuori(1800.,1800.,1.) || Fuori(1800.,-1790.,SemiCono(0.,2.))) return 1;
    int serie=0, accettati=0, passi=0, ingressiCasa=0;
    for (double aspetto : {4./3., 16./9., 21./9., 32./9.})
    for (double campo : {72.,90.,110.})
    for (double rotazione : {-25.,0.,25.})
    for (int gradi=0; gradi<360; gradi+=2)
    {
        const double a = gradi*Radiani;
        const double cone = SemiCono(campo,aspetto);
        const Punto camera = Polare(piazza,a,-420.);
        const int seed = (gradi*13+serie)%256;
        Punto scelti[4]{};
        int quanti=0, appoggi=0;
        for (int i=0; i<64 && appoggi<28 && quanti<4; ++i)
        {
            const Punto p = Proposta(piazza,orlo,a,i,seed,false);
            ++passi;
            if (!Fascia(Distanza(p,piazza),false) || Distanza(p,orlo) <= 6225.) return 2;
            bool ampio = true;
            for (int k=0; k<quanti; ++k)
                if (Distanza(p,scelti[k])<205.) ampio=false;
            if (!ampio) continue;
            ++appoggi;
            const double d = std::hypot(Distanza(camera,p),190.);
            auto avanti = [&](double vista)
            {
                return (p.x-camera.x)*std::cos(vista)+(p.y-camera.y)*std::sin(vista);
            };
            const double nuovo = a+rotazione*Radiani;
            if (!Fuori(d,avanti(a),cone) || !Fuori(d,avanti(nuovo),cone)) continue;
            // Orizzontale, 19 raggi delle spalle e delle estremità a raggio 175 cm.
            for (double vista : {a,nuovo})
            for (int j=0; j<19; ++j)
            {
                const Punto spalla = Polare(p,Giro*j/19.,175.);
                const double x=spalla.x-camera.x, y=spalla.y-camera.y;
                const double z=x*std::cos(vista)+y*std::sin(vista);
                const double lato=std::abs(y*std::cos(vista)-x*std::sin(vista));
                if (z>0. && lato <= z*std::tan(.5*campo*Radiani)*aspetto*.75) return 3;
            }
            scelti[quanti++] = p;
            ++accettati;
        }
        if (quanti!=4) { std::printf("solo %d direzione=%d seme=%d campo=%.0f rapporto=%.2f\n",quanti,gradi,seed,campo,aspetto); return 4; }
        ++serie;
    }
    const Punto porta{8100.,-1300.};
    for (int s=0; s<256; ++s)
    for (int n=0; n<64; ++n)
    {
        const Punto p=Proposta(porta,orlo,s*Radiani,n,s,true);
        if (!Fascia(Distanza(p,porta),true)) return 5;
        ++ingressiCasa;
    }
    std::printf("serie=%d ingressi=%d candidati=%d casa=%d\n",serie,accettati,passi,ingressiCasa);
    return 0;
}
