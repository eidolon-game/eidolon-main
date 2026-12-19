#pragma once

#include "CoreMinimal.h"

// Solo dal game thread. Un inizio per nuova partita o caricamento riuscito.
// Mai reinizializzare per un cambio piano, una morte, lo specchio o il debug.
void GolaTracciaInizio(bool bRipresa);

// Un evento gia avvenuto per chiamata. Accetta solo il vocabolario di percorso.
void GolaTraccia(const FString& Evento);

// Chiamare prima dell'effetto. Il totale compare dal prossimo evento reale.
void GolaTracciaAiuto();
