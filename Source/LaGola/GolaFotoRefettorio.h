#pragma once
#include "CoreMinimal.h"

#if !UE_BUILD_SHIPPING
class AGolaCharacter;
class AGolaGameMode;
class APlayerController;

// Nessuna sostituzione in una partita, in una prova di discesa o nel giro foto usuale.
int32 GolaFotoRefettorioPiano();

template<class TSezione>
bool GolaFotoRefettorioScegli(int32 Piano, const TArray<TSezione>& Piante,
                              const TArray<int32>& Campi, int32& Scheda, int32& Giro, bool& Specchio)
{
    if (Piano < 1 || Piano > 10 || GolaFotoRefettorioPiano() != Piano) return false;
    for (int32 I : Campi)
    {
        if (!Piante.IsValidIndex(I) || Piante[I].Ruolo != TEXT("accampamento") ||
            !Piante[I].Nome.Equals(TEXT("il refettorio dei monaci"), ESearchCase::IgnoreCase)) continue;
        Scheda = I;
        Giro = 0;
        Specchio = false;
        UE_LOG(LogTemp, Display, TEXT("[FOTO_MENSA] piano=%d scheda=%d giro=0 specchio=0"), Piano, I);
        return true;
    }
    UE_LOG(LogTemp, Warning, TEXT("[FOTO_MENSA] manca la pianta di partenza"));
    return false;
}

bool GolaFotoRefettorio(AGolaCharacter* P, AGolaGameMode* GM, APlayerController* PC,
                        TFunctionRef<void(const TCHAR*)> Scatta);
#endif
