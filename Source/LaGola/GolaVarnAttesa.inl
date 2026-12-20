#pragma once
#include <cmath>

namespace GolaVarn
{
    // Ogni comparsa ha il proprio orologio. Mentre il tempo narrativo
    // del gigante è a zero, le altre simulazioni continuano normalmente.
    struct AttesaIngresso
    {
        static constexpr double Limite = 24.;
        static constexpr double Intervallo = .12;
        double Trascorso = 0.;
        double Prossima = 0.;
        double PrimaConferma = -1.;
        int Conferme = 0;
        bool Via = false;
        bool Scaduta = false;

        bool Avanza(double Delta)
        {
            if (Via) return true;
            if (std::isfinite(Delta) && Delta > 0.) Trascorso += Delta;
            if (Trascorso >= Limite) Scaduta = Via = true;
            return Via;
        }

        bool DaControllare() const { return !Via && Trascorso >= Prossima; }

        bool Registra(bool Pronto)
        {
            if (Via) return true;
            Prossima = Trascorso + Intervallo;
            if (!Pronto)
            {
                Conferme = 0;
                PrimaConferma = -1.;
                return false;
            }
            if (!Conferme) PrimaConferma = Trascorso;
            ++Conferme;
            // Una singola conferma può cadere tra due compilazioni diverse
            // durante il cambio di qualità. I tre riscontri devono essere distinti.
            Via = Conferme >= 3 && Trascorso-PrimaConferma >= .23;
            return Via;
        }
    };
}
