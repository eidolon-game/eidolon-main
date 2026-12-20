// Centimetri, origine al centro della prima casella della stanza.
// La maschera delle mense è asimmetrica nella direzione del camino.
// Un eventuale specchio lungo le file è equivalente alla stessa maschera.
#pragma once

namespace GolaRefettorioPiano
{
    constexpr int Passo = 260;
    constexpr int Lato = 20;
    constexpr int Fondo = Passo*(Lato-1);

    struct FPunto { int X, Y; };
    struct FPosto
    {
        FPunto P;
        int Rx, Ry, Yaw;
        bool Camino;

        bool Riserva(double X, double Y, double Raggio) const
        {
            return X >= P.X-Rx-Raggio && X <= P.X+Rx+Raggio &&
                   Y >= P.Y-Ry-Raggio && Y <= P.Y+Ry+Raggio;
        }
    };

    inline FPunto Ruota(int X, int Y, int Giro, int Termine)
    {
        if (Giro == 1) return {Termine-Y,X};
        if (Giro == 2) return {Termine-X,Termine-Y};
        if (Giro == 3) return {Y,Termine-X};
        return {X,Y};
    }

    inline int Orientamento(const bool (&Segni)[Lato*Lato])
    {
        int Totale = 0;
        for (const bool Presente : Segni) if (Presente) ++Totale;
        if (Totale != 48) return -1;
        const int Righe[] = {5,7,11,13};
        for (int Giro=0; Giro<4; ++Giro)
        {
            bool Corretta = true;
            for (int Y : Righe)
            for (int X=4; X<=15; ++X)
            {
                const FPunto Q = Ruota(X,Y,Giro,Lato-1);
                if (!Segni[Q.Y*Lato+Q.X]) Corretta = false;
            }
            if (Corretta) return Giro;
        }
        return -1;
    }

    template<class TLibera, class TMuro, class TProva>
    int Arreda(int Giro, TLibera Libera, TMuro Muro, TProva Aggiungi)
    {
        if (Giro < 0 || Giro > 3) return 0;
        const bool Scambia = (Giro%2)!=0;
        int Numero = 0;

        // Una mensa è fra due file di centri. Blocca solo due attraversamenti,
        // col passaggio conservato ai due capi. Fra asse e panca restano 55 cm.
        const int Fasce[] = {4,6,11,13};
        const int File[] = {5,13};
        for (int Y : Fasce)
        for (int X : File)
        {
            bool Anello = true;
            for (int J=Y; J<=Y+1; ++J)
            for (int I=X-1; I<=X+2; ++I)
            {
                const FPunto Q = Ruota(I,J,Giro,Lato-1);
                if (!Libera(Q.X,Q.Y)) Anello = false;
            }
            if (!Anello) continue;
            const FPunto P = Ruota(X*Passo+130,Y*Passo+130,Giro,Fondo);
            const int Verso = (Giro*90+(X<9 ? 180 : 0))%360;
            const FPosto Tavola{P,Scambia?75:243,Scambia?243:75,Verso,false};
            if (Aggiungi(Tavola)) ++Numero;
        }

        // Il primo muro guarda l'ingresso. Il piano anteriore del camino
        // resta a 55 cm dall'asse del corridoio. Mai chiudere una porta scavata.
        const int Ordine[] = {9,8,10,7,11,6,12};
        for (int X : Ordine)
        {
            bool Parete = true;
            for (int I=X-1; I<=X+2; ++I)
            {
                const FPunto Dietro = Ruota(I,1,Giro,Lato-1);
                const FPunto Davanti = Ruota(I,2,Giro,Lato-1);
                if (!Muro(Dietro.X,Dietro.Y) || !Libera(Davanti.X,Davanti.Y)) Parete = false;
            }
            if (!Parete) continue;
            const FPunto P = Ruota(X*Passo+130,Passo+130+36,Giro,Fondo);
            const FPosto Fuoco{P,Scambia?39:177,Scambia?177:39,(180+Giro*90)%360,true};
            if (Aggiungi(Fuoco)) return Numero+1;
        }
        return Numero;
    }
}
