#pragma once

#include "CoreMinimal.h"

class AGolaCharacter;
class AGolaFoe;
class AGolaGameMode;

namespace GolaTam
{
    void Aggiorna(AGolaGameMode* GM, bool bNotteTrascorsa = false);
    bool Parla(AGolaGameMode* GM, const FString& Id);

    // In OnFoeDied, prima dei premi e poi al posto delle sole ultime parole.
    bool GiaCaduto(const AGolaGameMode* GM, const AGolaFoe* F);
    bool Caduta(AGolaGameMode* GM, const AGolaFoe* F);

    inline constexpr TCHAR Clessidra[] = TEXT("Clessidra di Tam");
    inline constexpr TCHAR Ciondolo[] = TEXT("Ciondolo di Sela");
    inline bool Oggetto(const FString& Nome) { return Nome == Clessidra || Nome == Ciondolo; }
    FString Descrizione(const FString& Nome);
    int32 Quantita(const AGolaCharacter* P, const FString& Nome);
    bool Usa(AGolaCharacter* P, const FString& Nome);
}
