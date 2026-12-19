#pragma once
#include "CoreMinimal.h"

class AGolaCharacter;

namespace GolaOrnamenti
{
	void Aggiorna(AGolaCharacter* Personaggio, bool bCoperto, const FString& Torso);
	void Visibilita(AGolaCharacter* Personaggio);
}
