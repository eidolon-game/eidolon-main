#pragma once
#include "GolaGameMode.h"

// Chiamare dopo Vicino, prima della tenda, sui piani con bivacco.
// true = posizione utilizzabile (anche se invariata). false = Fuoco rimane quello
// originale, da segnalare. Il chiamante crea comunque il fuoco e l'interazione.
inline bool GolaSpostaFuocoCampo(const AGolaGameMode& GM, const FIntPoint& Cassa, FIntPoint& Fuoco)
{
    const FIntPoint Su = GM.StairsUp;
    const FIntPoint Giu = GM.StairsDown;
    const bool bNicchia = GM.NicchiaUscita.X >= 0;
    const FIntPoint Accesso = bNicchia ? Giu - GM.NicchiaDir : Giu;
    const int32 N = GM.MapN;
    if (GM.CurrentFloor < 1 || GM.CurrentFloor > 100 || GM.CurrentFloor % 5 != 0 ||
        GM.Tile < 260.f || GM.Tile > 340.f || N < 3 || GM.Map.Num() != N * N ||
        GM.ZoneMap.Num() != GM.Map.Num()) return false;
    auto Indice = [N](FIntPoint T) { return T.Y * N + T.X; };
    auto Libera = [&](FIntPoint T) {
        return GM.Walk(T) && !GM.IsVoid(T) && !GM.IsNicchia(T) && T != Cassa;
    };
    if (!Libera(Su) || !Libera(Giu) || !Libera(Accesso) || Su == Giu) return false;
    if (bNicchia && (GM.NicchiaUscita != Giu + GM.NicchiaDir ||
        FMath::Abs(GM.NicchiaDir.X) + FMath::Abs(GM.NicchiaDir.Y) != 1 ||
        FMath::Abs(GM.TileToWorld(Accesso, 92.f).Z - GM.TileToWorld(Giu, 30.f).Z) > 300.)) return false;

    // Stessi otto raggi e stessa precedenza di EnterFloor. Protegge anche un
    // passo oltre la posa e la traiettoria diagonale tra i centri delle celle.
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
    auto Vicina = [](FIntPoint A, FIntPoint B) {
        return FMath::Abs(A.X - B.X) <= 1 && FMath::Abs(A.Y - B.Y) <= 1;
    };
    auto Sicura = [&](FIntPoint T) {
        if (!Libera(T) || Vicina(T, Su) || Vicina(T, Cassa) || Vicina(T, Giu) ||
            Vicina(T, Accesso) || T == Su - GM.IngressoDir || T == GM.CordaSu ||
            (bNicchia && Vicina(T, GM.NicchiaUscita))) return false;
        const FVector Delta = GM.TileToWorld(T) - Origine;
        const double Lungo = FMath::Clamp(FVector::DotProduct(Delta, Verso), 0., Avanzo + GM.Tile);
        const FVector Scarto = Delta - Verso * Lungo;
        // Giaciglio decentrato fino a 155 cm, capsula 38 cm, margine 17 cm.
        return FMath::Max(FMath::Abs(Scarto.X), FMath::Abs(Scarto.Y)) >= 210.;
    };

    const FIntPoint Dir[] = {{1,0},{-1,0},{0,1},{0,-1}};
    TArray<int32> PassiDaSu;
    TArray<FIntPoint> Fila;
    auto Visita = [&](bool bEvitaFuoco) {
        PassiDaSu.Init(INDEX_NONE, GM.Map.Num());
        Fila.Reset();
        Fila.Add(Su);
        PassiDaSu[Indice(Su)] = 0;
        for (int32 I = 0; I < Fila.Num(); ++I)
        {
            const FIntPoint Da = Fila[I];
            if (bNicchia && Da == Giu) continue;
            for (FIntPoint D : Dir)
            {
                const FIntPoint A = Da + D;
                if (!Libera(A) || (bEvitaFuoco && A == Fuoco) || PassiDaSu[Indice(A)] >= 0) continue;
                PassiDaSu[Indice(A)] = PassiDaSu[Indice(Da)] + 1;
                Fila.Add(A);
            }
        }
        return PassiDaSu[Indice(Accesso)] >= 0;
    };
    auto Servito = [&](FIntPoint T) {
        bool bUso = false;
        for (FIntPoint D : Dir)
        {
            const FIntPoint Q = T + D;
            if (!Libera(Q)) continue;
            const int32 Passi = PassiDaSu[Indice(Q)];
            if (Passi < 0) return false; // ramo tagliato
            // Il limite di avvicinamento vale solo per una nuova posizione.
            if ((T == Fuoco || (Passi <= 6 && Passi < PassiDaSu[Indice(T)])) &&
                FMath::Abs(GM.TileToWorld(Q, 92.f).Z - GM.TileToWorld(T).Z) <= 290.)
                bUso = true;
        }
        return bUso;
    };

    if (Sicura(Fuoco) && Visita(true) && Servito(Fuoco)) return true;
    if (!Visita(false)) return false;

    // Nuove posizioni solo nell'accampamento, a non più di quattro caselle.
    // L'anello calpestabile garantisce un aggiramento per tutti i rami.
    FIntPoint Scelta = Fuoco;
    double Migliore = TNumericLimits<double>::Max();
    for (int32 Y = -4; Y <= 4; ++Y)
        for (int32 X = -4; X <= 4; ++X)
        {
            if (X * X + Y * Y > 16) continue;
            const FIntPoint T = Su + FIntPoint(X, Y);
            if (T == Fuoco || !Sicura(T) || GM.ZoneMap[Indice(T)] != 1 ||
                PassiDaSu[Indice(T)] < 0 || !Servito(T)) continue;
            const double Dx = double(T.X) - Fuoco.X;
            const double Dy = double(T.Y) - Fuoco.Y;
            const double Costo = Dx * Dx + Dy * Dy;
            if (Costo >= Migliore) continue;
            bool bAnello = true;
            for (int32 J = -1; J <= 1 && bAnello; ++J)
                for (int32 I = -1; I <= 1; ++I)
                    if (!Libera(T + FIntPoint(I, J))) { bAnello = false; break; }
            if (!bAnello) continue;
            Scelta = T;
            Migliore = Costo;
        }
    if (Scelta == Fuoco) return false;
    Fuoco = Scelta;
    return true;
}
