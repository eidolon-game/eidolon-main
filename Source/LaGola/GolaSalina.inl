// Un tronco sorge fra quattro mattonelle, fuori dalla mezzeria che le collega.
// Centimetri, coordinate intere delle caselle. Prova separabile da Unreal.
#pragma once

namespace GolaSalina
{
    constexpr double RaggioTronco = 46.;
    constexpr double SpazioChioma = 685.;
    constexpr double DistanzaDaScala = 1620.;

    struct FRadice
    {
        int X = 0;
        int Y = 0;
        bool bValida = false;
    };

    // Si verificano le quattro caselle centrali e le otto adiacenti per lato.
    // I quattro spigoli diagonali distano 367,7 cm, oltre la chioma di 323 cm.
    template <class TLibera, class TCentro>
    FRadice Trova(double X, double Y, TLibera Libera, TCentro Centro)
    {
        FRadice Risposta;
        double Migliore = 6.26;
        const int U = static_cast<int>(X), V = static_cast<int>(Y);
        for (int J=V-3; J<=V+2; ++J)
        for (int I=U-3; I<=U+2; ++I)
        {
            const double Dx=I+.5-X, Dy=J+.5-Y;
            const double D=Dx*Dx+Dy*Dy;
            if (D >= Migliore) continue;
            bool bAperto = true;
            for (int K=-1; K<=2 && bAperto; ++K)
            for (int L=-1; L<=2; ++L)
            {
                const bool bU = L == 0 || L == 1;
                const bool bV = K == 0 || K == 1;
                if ((bU || bV) && !Libera(I+L,J+K,bU && bV)) { bAperto = false; break; }
            }
            if (!bAperto || !Centro(I,J)) continue;
            Migliore = D;
            Risposta = {I,J,true};
        }
        return Risposta;
    }
}
