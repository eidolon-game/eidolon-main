#pragma once

namespace GolaTam::Regole
{
    constexpr bool Salvato(bool Stalla, bool Accompagnato, bool Vivo, bool Perso)
    {
        return !Perso && (Stalla || (Accompagnato && Vivo));
    }

    // Oltre il 70 si recupera la notte saltata anche nei vecchi salvataggi.
    constexpr bool Parte(bool Salvo, bool Via, int Piano, float Ora, bool NottePassata)
    {
        return Salvo && !Via && Piano >= 50 && (Piano > 70 || NottePassata || Ora >= 22 || Ora < 6);
    }

    constexpr bool Letto(bool Sceso, bool Avvisato, bool Concluso)
    {
        return Sceso && !Avvisato && !Concluso;
    }

    constexpr bool Incontro(int Piano, int PianoNemico, bool Mini, bool Morto, bool Arena, bool NomeGiusto)
    {
        return Piano == 75 && PianoNemico == 75 && Mini && Morto && !Arena && NomeGiusto;
    }

    constexpr bool Bersaglio(bool Ostile, bool Morto, bool Resa, bool Evoluzione, int Piano, int Qui, double Dist2)
    {
        return Ostile && !Morto && !Resa && !Evoluzione && Piano == Qui && Dist2 <= 800 * 800;
    }

    constexpr bool Attivabile(int Piano, bool Arena, bool Posseduta, bool Usata)
    {
        return Piano >= 1 && Piano <= 101 && !Arena && Posseduta && !Usata;
    }

    static_assert(Salvato(true, false, true, false) && !Salvato(false, true, false, true));
    static_assert(Parte(true, false, 50, 22, false) && !Parte(true, false, 70, 6, false));
    static_assert(!Incontro(75, 75, true, true, true, true));
    static_assert(!Attivabile(75, false, true, true));
}
