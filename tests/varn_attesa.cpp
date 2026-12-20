// Senza dipendenze dal motore, verifica l'orologio effettivo della regia.
#include "../Source/LaGola/GolaVarnAttesa.inl"
#include <cassert>
#include <initializer_list>
#include <cstdio>
#include <limits>

int main()
{
    using GolaVarn::AttesaIngresso;
    int casi = 0;
    for (int fps : {5, 15, 20, 30, 45, 60, 90, 144, 240})
    {
        for (int attesa = 0; attesa <= 224; ++attesa)
        {
            AttesaIngresso prova;
            const double stabile = attesa*.1;
            const double dt = 1./fps;
            for (int f = 0; f < fps*26 && !prova.Via; ++f)
            {
                if (prova.Avanza(dt)) break;
                if (prova.DaControllare())
                    prova.Registra(prova.Trascorso >= stabile);
                if (prova.Trascorso < stabile + .23) assert(!prova.Via);
            }
            assert(prova.Via && !prova.Scaduta && prova.Conferme >= 3);
            assert(prova.Trascorso >= stabile+.23 && prova.Trascorso < stabile+1.1);
            ++casi;
        }
        AttesaIngresso bloccata;
        while (!bloccata.Avanza(1./fps))
            if (bloccata.DaControllare()) assert(!bloccata.Registra(false));
        assert(bloccata.Scaduta && bloccata.Trascorso >= 24. && bloccata.Trascorso < 24.21);
        ++casi;
    }
    AttesaIngresso s;
    assert(!s.Avanza(std::numeric_limits<double>::quiet_NaN()));
    assert(!s.Avanza(-1.) && s.Trascorso == 0.);
    assert(!s.Registra(true) && !s.Avanza(.15) && !s.Registra(true));
    assert(!s.Avanza(.21) && !s.Registra(false) && s.Conferme == 0);
    for (int i=0; i<3; ++i)
    {
        assert(!s.Avanza(.15));
        assert(s.Registra(true) == (i==2));
    }
    assert(s.Avanza(29.) && !s.Scaduta);
    std::printf("attesa %d casi, ripartenza e ritardo finito verificati\n", casi+1);
    return 0;
}
