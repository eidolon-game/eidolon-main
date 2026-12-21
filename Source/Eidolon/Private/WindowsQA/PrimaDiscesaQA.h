#pragma once

// Solo cinematica del percorso di prova. Nessuna dipendenza dallo stato della partita.
namespace PrimaDiscesaQA
{
    struct FCommand
    {
        double Speed;
        double Yaw;
    };

    // Accelerazione lineare, arco di 90 gradi a velocità costante, frenata e riposo.
    constexpr FCommand Walk(double Seconds)
    {
        if (Seconds <= 3.) return {0., 0.};
        if (Seconds < 5.) return {(Seconds - 3.) * 43.6, 0.};
        if (Seconds < 9.) return {87.2, 0.};
        if (Seconds < 12.) return {87.2, (Seconds - 9.) * 30.};
        if (Seconds < 13.) return {(13. - Seconds) * 87.2, 90.};
        return {0., 90.};
    }

    static_assert(Walk(0.).Speed == 0. && Walk(15.).Speed == 0.);
    static_assert(Walk(10.5).Yaw == 45. && Walk(12.).Yaw == 90.);
}
