#pragma once
#include "CoreMinimal.h"

class AGolaGameMode;
class AGolaFoe;
struct FInteractable;

namespace GolaPatto
{
    void Piano(AGolaGameMode* GM);
    bool Usa(AGolaGameMode* GM, const FInteractable& Scelto);
    void Parole(AGolaGameMode* GM, AGolaFoe* F);
    void Morrigan(AGolaGameMode* GM);
    void Diario(const AGolaGameMode* GM, TArray<FString>& Voci);
}
