#pragma once
#include "GolaGameMode.h"

// Tenda chiusa 300 X, 220 Y, 220 Z in cm. Fronte locale -Y.
// Centro e rotazione in coordinate mondo. In caso di rinuncia non usarli.
inline bool GolaPosaTendaCampo20(const AGolaGameMode& GM, const FIntPoint& Cassa,
    const FIntPoint& Fuoco, int32 Piano, FVector& Centro, FRotator& Rotazione)
{
    const FIntPoint Su = GM.StairsUp;
    const FIntPoint Giu = GM.StairsDown;
    const int32 N = GM.MapN;
    // Lungo una fila confinante restano almeno 260 - 150 = 110 cm fino all'asse.
    if (Piano < 1 || Piano > 100 || GM.Tile < 260.f || N < 3 || GM.Map.Num() != N * N ||
        GM.ZoneMap.Num() != GM.Map.Num()) return false;
    auto Indice = [N](FIntPoint T) { return T.Y * N + T.X; };
    auto Libera = [&](FIntPoint T) {
        return GM.Walk(T) && !GM.IsVoid(T) && !GM.IsNicchia(T) &&
            T != Cassa && (Piano % 5 != 0 || T != Fuoco);
    };
    if (!Libera(Su) || !Libera(Giu) || Su == Giu) return false;
    const bool bNicchia = GM.NicchiaUscita.X >= 0;
    const FIntPoint Accesso = bNicchia ? Giu - GM.NicchiaDir : Giu;
    if (bNicchia)
    {
        if (GM.NicchiaUscita != Giu + GM.NicchiaDir ||
            FMath::Abs(GM.NicchiaDir.X) + FMath::Abs(GM.NicchiaDir.Y) != 1 || !Libera(Accesso)) return false;
        // FocusInteractable dalla casella davanti alle scale, senza entrare nel foro.
        const FVector DeltaUso = GM.TileToWorld(Accesso, 92.f) - GM.TileToWorld(Giu, 30.f);
        if (DeltaUso.Size2D() > 340. || FMath::Abs(DeltaUso.Z) > 300.) return false;
    }

    // Come EnterFloor: otto raggi, prima direzione a parità di lunghezza.
    const FVector Origine = GM.TileToWorld(Su);
    FVector Verso = FVector::ZeroVector;
    int32 Tratto = -1;
    for (int32 D = 0; D < 8; ++D)
    {
        const FVector Asse = FRotator(0, D * 45.f, 0).Vector();
        int32 Passi = 0;
        for (int32 K = 1; K <= 8 && GM.IsWalkableWorld(Origine + Asse * GM.Tile * K); ++K) ++Passi;
        if (Passi > Tratto) { Tratto = Passi; Verso = Asse; }
    }
    const double Avanzo = Tratto >= 2 ? GM.Tile * FMath::Min(2.f, Tratto - 0.5f) : 0.;
    const FVector Posa = Origine + Verso * Avanzo;

    // Una sola visita. Mantieni intatto un percorso minimo, anche quando curva.
    const FIntPoint Direzioni[] = {{1,0},{-1,0},{0,1},{0,-1}};
    TArray<int32> Padre;
    Padre.Init(INDEX_NONE, GM.Map.Num());
    TArray<FIntPoint> Fila;
    Fila.Add(Su);
    Padre[Indice(Su)] = Indice(Su);
    for (int32 I = 0; I < Fila.Num(); ++I)
    {
        const FIntPoint Da = Fila[I];
        if (bNicchia && Da == Giu) continue;
        for (FIntPoint Delta : Direzioni)
        {
            const FIntPoint A = Da + Delta;
            if (!Libera(A) || Padre[Indice(A)] != INDEX_NONE) continue;
            Padre[Indice(A)] = Indice(Da);
            Fila.Add(A);
        }
    }
    if (Padre[Indice(Accesso)] == INDEX_NONE) return false;
    for (int32 I = Indice(Accesso); I != Indice(Su); )
    {
        const int32 Precedente = Padre[I];
        Padre[I] = -2;
        I = Precedente;
    }

    auto Spazio = [&](FIntPoint T) {
        if (!Libera(T) || Padre[Indice(T)] < 0 || GM.ZoneMap[Indice(T)] != 1) return false;
        // Gli otto vicini devono formare un anello libero. Ogni altro ramo che
        // attraversava il centro può aggirarlo senza perdere una connessione.
        for (int32 Y = -1; Y <= 1; ++Y)
            for (int32 X = -1; X <= 1; ++X)
            {
                const FIntPoint Q = T + FIntPoint(X, Y);
                if (!Libera(Q) || Q == Su || Q == Su - GM.IngressoDir || Q == Giu ||
                    Q == Giu - GM.NicchiaDir || Q == GM.CordaSu) return false;
            }
        return true;
    };

    int32 Migliore = MAX_int32;
    for (int32 Y = -6; Y <= 6; ++Y)
        for (int32 X = -6; X <= 6; ++X)
        {
            const int32 D2 = X * X + Y * Y;
            if (D2 < 9 || D2 > 36) continue;
            const int32 Costo = FMath::Abs(D2 - 13); // distanza del vecchio offset (-3,2)
            const FIntPoint T = Su + FIntPoint(X, Y);
            if (Costo >= Migliore || !Spazio(T)) continue;
            const FVector Terra = GM.TileToWorld(T);
            const double Lungo = FMath::Clamp(FVector::DotProduct(Terra - Origine, Verso), 0., Avanzo + GM.Tile);
            // Semidiagonale 186.02 cm più oltre 80 cm per muoversi sulla linea di arrivo.
            if (FVector::DistSquared2D(Terra, Origine + Verso * Lungo) < 270. * 270.) continue;
            const FVector Mira = Posa - Terra;
            const bool bLatoX = FMath::Abs(Mira.X) > FMath::Abs(Mira.Y);
            // Rotazione di (0,-1,0) attorno a Z verso il lato della posa.
            const double Yaw = bLatoX ? (Mira.X > 0. ? 90. : -90.) : (Mira.Y > 0. ? 180. : 0.);
            const double Rx = bLatoX ? 110. : 150.;
            const double Ry = bLatoX ? 150. : 110.;
            // 25 campioni sul rettangolo ruotato. Massimo 6 cm tra gli estremi.
            bool bPiano = true;
            double MinZ = Terra.Z;
            double MaxZ = Terra.Z;
            for (int32 J = -2; J <= 2 && bPiano; ++J)
                for (int32 I = -2; I <= 2; ++I)
                {
                    const float Wx = float(Terra.X + I * Rx * 0.5);
                    const float Wy = float(Terra.Y + J * Ry * 0.5);
                    const double Z = GolaRilievoQuota(Wx, Wy);
                    MinZ = FMath::Min(MinZ, Z);
                    MaxZ = FMath::Max(MaxZ, Z);
                    if (MaxZ - MinZ > 6. || GolaRilievoSoffitto(Wx, Wy) < 240.f) { bPiano = false; break; }
                }
            if (!bPiano) continue;
            Migliore = Costo;
            Centro = Terra + FVector(0., 0., 110.);
            Rotazione = FRotator(0., Yaw, 0.);
        }
    return Migliore != MAX_int32;
}
