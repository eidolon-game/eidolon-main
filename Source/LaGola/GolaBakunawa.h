#pragma once

#include "CoreMinimal.h"

class AGolaGameMode;
class AGolaCharacter;
class AGolaFoe;
struct FBossBrain;

namespace GolaBakunawa
{
    bool Fissa(FBossBrain& B);
    void Piano(AGolaGameMode* GM);
    void Ingresso(AGolaGameMode* GM, AGolaCharacter* P, const FVector& Centro);
    bool Attendi(AGolaFoe* F);
    bool Recupera(AGolaFoe* F);
    void Onda(AGolaFoe* F, float Raggio);
    void Vittoria(AGolaGameMode* GM, AGolaFoe* F);
    bool Usa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P);
    bool Scelta(AGolaGameMode* GM, int32 Indice);
    void Campo(AGolaGameMode* GM);
    float Vuoto(const AGolaCharacter* P, float Quantita);
}
