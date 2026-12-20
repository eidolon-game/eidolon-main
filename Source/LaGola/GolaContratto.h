#pragma once

#include "CoreMinimal.h"

class AGolaGameMode;

// EnterAvamposto(2) registra il Rifugio dei Fonditori e porta DeepestFloor a 41.
inline bool GolaContrattoRitorno(const TSet<FString>& Flags, int32 Piano)
{
    return Piano >= 41 && Flags.Contains(TEXT("avamposto_2"));
}

// Interact prima di avv: e smith, TalkToNpc dopo BuildMenu, Choose prima dei flag generici.
bool GolaContrattoUsa(AGolaGameMode* GM, const FString& K);
void GolaContrattoVoce(AGolaGameMode* GM);
bool GolaContrattoScelta(AGolaGameMode* GM, int32 Indice);
