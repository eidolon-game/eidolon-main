#pragma once

#include "CoreMinimal.h"

// Solo dal game thread. Un inizio per nuova partita o caricamento riuscito.
// Mai reinizializzare per un cambio piano, una morte, lo specchio o il debug.
void GolaTracciaInizio(bool bRipresa);

// Un evento gia avvenuto per chiamata. Accetta solo il vocabolario di percorso.
void GolaTraccia(const FString& Evento);

// Chiamare prima dell'effetto. Il totale compare dal prossimo evento reale.
void GolaTracciaAiuto();

// Nel registro del motore, senza modificare il formato della traccia di percorso.
void GolaPassoPiano(int32 Da, int32 A, const TCHAR* Via);
void GolaPassoInterrotto();
