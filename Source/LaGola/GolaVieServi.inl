// Soglia, ingressi dei servi. Calcoli in centimetri condivisi col banco C++17.
#pragma once
#include <cmath>
#include <initializer_list>

namespace GolaVieServi
{
    constexpr double Radiani = .017453292519943295;
    constexpr double Giro = 360. * Radiani;
    struct Punto { double x, y; };
    inline double Lunghezza(Punto a) { return std::sqrt(a.x*a.x + a.y*a.y); }
    inline double Distanza(Punto a, Punto b) { return Lunghezza({a.x-b.x, a.y-b.y}); }
    inline Punto Polare(Punto base, double a, double r)
    {
        return {base.x + std::cos(a)*r, base.y + std::sin(a)*r};
    }

    // Stessi due anelli principali, vicoli e otto spirali di GolaStrade.cpp.
    // Esamina solo i punti del tracciato che conservano la distanza di avviso.
    inline bool Fascia(double distanza, bool casa)
    {
        return casa ? distanza >= 440. && distanza <= 1040. : distanza >= 1300. && distanza <= 2000.;
    }

    inline Punto VersoVia(Punto proposta, Punto orlo, Punto centro, bool casa)
    {
        const double r = Distanza(proposta, orlo);
        if (r < 6200. || r > 28500.) return proposta;
        const double a = std::atan2(proposta.y-orlo.y, proposta.x-orlo.x);
        Punto uscita = proposta;
        double limite = 510.;
        auto Prova = [&](Punto via)
        {
            const double scarto = Distanza(via, proposta);
            if (scarto < limite && Fascia(Distanza(via, centro), casa))
            {
                limite = scarto;
                uscita = via;
            }
        };
        if (r <= 18900.)
        {
            for (double anello : {9850., 14350., 6775., 8225., 9675., 11125., 12575., 14025., 15475., 16925.})
                if (std::abs(r-anello) < limite) Prova(Polare(orlo, a, anello));
        }
        const double curva = 55.*Radiani*std::log(r/6000.);
        const int indice = static_cast<int>(std::round((a-curva)/(Giro/8.)));
        if (indice%2 == 0 || r < 18900.) Prova(Polare(orlo, indice*(Giro/8.)+curva, r));
        return uscita;
    }

    inline Punto Proposta(Punto centro, Punto orlo, double sguardo, int indice, int seme, bool casa)
    {
        // Prima i fianchi alternati, poi l'intero arco. In caso di vicolo
        // occupato la seconda passata può usare anche le piazze e il terriccio.
        const int coppia = indice/2;
        const double lato = ((indice + seme)%2 == 0) ? 1. : -1.;
        const double angolo = sguardo + lato*(101. + (coppia*31 + seme*7)%89)*Radiani;
        const double frazione = ((indice*37 + seme*17)%101)/100.;
        const double r = casa ? 465.+545.*frazione : 1330.+640.*frazione;
        const Punto p = Polare(centro, angolo, r);
        return indice < 32 ? VersoVia(p,orlo,centro,casa) : p;
    }

    // La diagonale del campo visivo comprende anche gli angoli dello schermo.
    // Si tiene conto dell'asse verticale fisso sui monitor larghi, del corpo
    // intero e del movimento fra gli aggiornamenti della visuale.
    inline double SemiCono(double fov, double rapporto)
    {
        if (!(fov > 0. && fov < 179. && rapporto > 0.)) return Giro;
        const double fattore = rapporto > 4./3. ? rapporto*.75 : 1.;
        return std::atan(std::tan(.5*fov*Radiani)*fattore*std::sqrt(1.+1./(rapporto*rapporto))) + 12.*Radiani;
    }
    inline bool Fuori(double distanza, double avanti, double semiCono)
    {
        if (!(distanza > 640. && semiCono > 0. && semiCono < Giro*.5)) return false;
        const double angolo = semiCono + std::asin(175./distanza);
        return angolo < Giro*.5 && avanti+5. < distanza*std::cos(angolo);
    }
}
