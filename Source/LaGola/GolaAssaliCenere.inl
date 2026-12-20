// Sospensioni del carro di Soglia. Sistema locale in centimetri, asse Y
// lungo il timone. Il campionatore restituisce la quota visibile più alta.
// Lo stesso calcolo è eseguibile senza Unreal nel controllo dei pendii.
#pragma once
#include <cmath>

namespace GCarroPosa
{
    struct V
    {
        double x, y, z;
        V operator+(V B) const { return {x+B.x,y+B.y,z+B.z}; }
        V operator-(V B) const { return {x-B.x,y-B.y,z-B.z}; }
        V operator*(double K) const { return {x*K,y*K,z*K}; }
    };
    inline double Dot(V A,V B) { return A.x*B.x + A.y*B.y + A.z*B.z; }
    inline V Cross(V A,V B) { return {A.y*B.z-A.z*B.y,A.z*B.x-A.x*B.z,A.x*B.y-A.y*B.x}; }
    inline V Dir(V A) { const double D=std::sqrt(Dot(A,A)); return D>1.e-6 ? A*(1./D) : V{}; }
    struct Posa
    {
        V Centro, X, Y, Z;
        V Punto(double L, double Av, double H) const { return Centro+X*L+Y*Av+Z*H; }
    };
    struct Carro
    {
        Posa Cassa, Assali[2];
        double Scarto = 0.;
        bool Pronto = false;
    };

    // Il battistrada reale ha 40 lati, largo 11,6 cm. Si misurano entrambi
    // i bordi e la mezzeria, compreso il caso di una ruota sul ciglio.
    template<class Piano>
    double Appoggio(const Posa& Asse, double Lato, const Piano& Suolo)
    {
        double D = -1.e9;
        for (int I=-5; I<=5; ++I)
        {
            const double A = I*.15707963267948966;
            const V P = Asse.Punto(82.*Lato,60.*std::sin(A),-60.*std::cos(A));
            for (int J=-1; J<=1; ++J)
            {
                const V Q = P + Asse.X*(5.8*J);
                const double Delta = Suolo(Q.x,Q.y)-Q.z;
                if (Delta>D) D=Delta;
            }
        }
        return D;
    }

    template<class Piano>
    Carro ProvaAssali(const Piano& Suolo)
    {
        Carro R{};
        const double H = Suolo(0.,0.);
        const V Sopra{0.,0.,1.};
        V Lato=Dir({164.,0.,Suolo(82.,0.)-Suolo(-82.,0.)});
        V Lungo=Dir({0.,160.,Suolo(0.,80.)-Suolo(0.,-80.)});
        V Alto=Dir(Cross(Lato,Lungo));
        if (Alto.z<.7) return R;
        // Gli assali possono oscillare separatamente. La cassa non cambia
        // forma e la distanza nominale fra i due assali resta di 160 cm.
        for (int Iter=0; Iter<4; ++Iter)
        {
            for (int I=0; I<2; ++I)
            {
                Posa& A=R.Assali[I];
                if (!Iter) A.X=Lato;
                A.Centro=V{0.,0.,H}+Alto*60.+Lungo*(I ? 80. : -80.);
                A.Y=Lungo;
                A.Z=Dir(Cross(A.X,A.Y));
                A.X=Dir(Cross(A.Y,A.Z));
                for (int J=0; J<4; ++J)
                {
                    const double S=Appoggio(A,-1.,Suolo), D=Appoggio(A,1.,Suolo);
                    A.Centro.z+=(S+D)*.5;
                    if (std::abs(S-D)<.025) break;
                    A.Z=Dir(Cross(A.X+Sopra*((D-S)/164.),A.Y));
                    A.X=Dir(Cross(A.Y,A.Z));
                }
            }
            const V Direzione=Dir(R.Assali[1].Centro-R.Assali[0].Centro);
            Lato=Dir(R.Assali[0].X+R.Assali[1].X);
            Alto=Dir(Cross(Lato,Direzione));
            Lato=Dir(Cross(Direzione,Alto));
            if (Alto.z<.7) return R;
            if (Dot(Lungo,Direzione)>.99999999) { Lungo=Direzione; break; }
            Lungo=Direzione;
        }
        R.Cassa={(R.Assali[0].Centro+R.Assali[1].Centro)*.5-Alto*60.,Lato,Lungo,Alto};
        for (int I=0; I<2; ++I)
        {
            const Posa& Asse=R.Assali[I];
            if (Asse.Z.z<.7 || Dot(Alto,Asse.Z)<.965) return R;
            for (int J=-1; J<=1; J+=2)
            {
                const double Errore=std::abs(Appoggio(Asse,J,Suolo));
                if (Errore>R.Scarto) R.Scarto=Errore;
            }
        }
        const V Gancio=R.Cassa.Punto(0.,-299.,57.);
        if (Gancio.z<Suolo(Gancio.x,Gancio.y)+2.) return R;
        R.Pronto=R.Scarto<=1.5;
        return R;
    }

    template<class Piano>
    Carro PosaSulPiano(const Piano& Suolo)
    {
        const Carro Prima=ProvaAssali(Suolo);
        if (Prima.Pronto || Prima.Scarto<=1.5) return Prima;
        // Se un bordo del cerchio cade esattamente sullo scalino, la
        // soluzione oscilla fra le due quote. Assesta la sola parte visibile
        // un centimetro a lato, senza spostare né attore né collisione.
        for (int I=1; I>=-1; I-=2)
        {
            const auto Spostato=[&Suolo,I](double X, double Y){ return Suolo(X+I,Y); };
            Carro R=ProvaAssali(Spostato);
            if (!R.Pronto) continue;
            R.Cassa.Centro.x+=I;
            for (Posa& A : R.Assali) A.Centro.x+=I;
            return R;
        }
        return Prima;
    }
}
