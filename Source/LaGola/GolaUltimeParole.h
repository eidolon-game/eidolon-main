#pragma once

#include "CoreMinimal.h"

// Solo il testo. Il chiamante verifica l'evento e gestisce scena, tempo e salvataggio.
// Per il Velluto usare "morrigan_risparmiata" soltanto alla resa positiva.
// Stringa vuota per gli eventi già narrati altrove e per i nomi senza battuta.
FString GolaUltimeParole(const FString& Nome);
FString GolaIdentitaPadroni(const FString& Nome);
