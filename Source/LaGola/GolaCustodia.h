#pragma once
#include "CoreMinimal.h"

class AGolaGameMode;
class AGolaCharacter;

void GolaCustodiaLuoghi(AGolaGameMode*, const FVector&);
bool GolaCustodiaPassaggio(AGolaGameMode*, AGolaCharacter*, const FString&);
bool GolaCustodiaParla(AGolaGameMode*, const FString&);
bool GolaCustodiaScegli(AGolaGameMode*, int32);
bool GolaCustodiaConferma(AGolaGameMode*, int32);
bool GolaCustodiaRogo(AGolaGameMode*, bool);
void GolaCustodiaGuardie(AGolaGameMode*);
bool GolaCustodiaTregua(const AGolaGameMode*);
void GolaCustodiaAggiorna(AGolaGameMode*);
