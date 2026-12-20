// Verifica il medesimo risolutore del gioco, senza caricare Unreal.
#include "../Source/LaGola/GolaAssaliCenere.inl"
#include <cstdio>

namespace ProvaCarro
{
    using namespace GCarroPosa;
    struct Fondo
    {
        double X, Y, Z, Taglio;
        int Tipo;
        double operator()(double U, double Vv) const
        {
            const double Piano=X*U+Y*Vv+Z;
            if (Tipo==1)
                return Piano+.083*std::abs(.5*U+.4*Vv-Taglio)-.071*std::abs(.35*U-.47*Vv);
            if (Tipo==2)
            {
                const double Limite=7.-std::abs(U+.17*Vv-Taglio)*.075;
                return Piano+(Limite>0.?Limite:0.);
            }
            if (Tipo==3)
                return Piano+(U+.31*Vv>Taglio ? 5. : 0.);
            return Piano;
        }
    };
    static bool Ortogonale(const Posa& P)
    {
        const double E=1.e-7;
        return std::abs(Dot(P.X,P.X)-1.)<E && std::abs(Dot(P.Y,P.Y)-1.)<E &&
            std::abs(Dot(P.Z,P.Z)-1.)<E && std::abs(Dot(P.X,P.Y))<E &&
            std::abs(Dot(P.Y,P.Z))<E && std::abs(Dot(P.Z,P.X))<E &&
            Dot(Cross(P.X,P.Y),P.Z)>.9999999;
    }
    static bool Verifica(const Fondo& Terra, const Carro& C, double& Errore)
    {
        if (!C.Pronto || !Ortogonale(C.Cassa)) return false;
        int I=0;
        for (const Posa& A : C.Assali)
        {
            if (!Ortogonale(A)) return false;
            const V Scarto=A.Centro-C.Cassa.Punto(0.,I ? 80. : -80.,60.);
            if (Dot(Scarto,Scarto)>2.25) return false;
            for (int D=-1; D<=1; D+=2)
            {
                // Il controllo si estende al cerchio intero, con i quaranta
                // spigoli presenti nella geometria e il battistrada largo.
                double Tocco=1.e6;
                for (int J=0; J<40; ++J)
                {
                    const double T=J*.15707963267948966;
                    for (int K=-1; K<=1; ++K)
                    {
                        const V Q=A.Punto(D*82.+K*5.8,60.*std::sin(T),60.*std::cos(T));
                        const double Luce=Q.z-Terra(Q.x,Q.y);
                        if (Luce<Tocco) Tocco=Luce;
                    }
                }
                if (!std::isfinite(Tocco) || std::abs(Tocco)>1.5001) return false;
                if (std::abs(Tocco)>Errore) Errore=std::abs(Tocco);
            }
            ++I;
        }
        return true;
    }
}

int main()
{
    using namespace ProvaCarro;
    double Picco=0.;
    int Prove=0, Ripieghi=0, Errori=0;
    for (int M=0; M<4; ++M)
        for (int A=0; A<36; ++A)
            for (int K=0; K<6; ++K)
            {
                const double T=A*.17453292519943296;
                const Fondo P{.077*K*std::cos(T),.077*K*std::sin(T),725.-38.*K,A*7.1-124.,M};
                const Carro C=PosaSulPiano(P);
                ++Prove;
                if (M==3 && !C.Pronto) { ++Ripieghi; continue; }
                if (!Verifica(P,C,Picco))
                {
                    if (Errori<6) std::printf("KO profilo=%d direzione=%d pendenza=%d scarto=%.4f\n",M,A,K,C.Scarto);
                    ++Errori;
                }
            }
    if (PosaSulPiano(Fondo{2.,0.,0.,0.,0}).Pronto) { ++Errori; std::puts("KO parete"); }
    const Carro Piatto=PosaSulPiano(Fondo{0.,0.,724.,0.,0});
    if (std::abs(Piatto.Cassa.Centro.z-724.)>.001) { ++Errori; std::puts("KO piano"); }
    std::printf("Carro: %d combinazioni, %d ripieghi sui gradini, %d errori, scarto massimo %.5f cm\n",
                Prove,Ripieghi,Errori,Picco);
    return Errori==0 && Ripieghi==0 ? 0 : 1;
}
