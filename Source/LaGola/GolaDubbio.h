#pragma once
#include "CoreMinimal.h"

class AGolaGameMode;

// Creazione prima del primo salvataggio, ripresa dopo Flags e FamPath.
void GolaDubbioInizio(AGolaGameMode* GM);
// Dopo DeepestFloor e Brains, anche nei mezzi piani. Non usare il piano precedente di FamilyDay.
void GolaDubbioPiano(AGolaGameMode* GM);
// Una chiamata per ingresso in casa. Se apre un dialogo, evitare il timer della cucina.
bool GolaDubbioVisita(AGolaGameMode* GM);
// Prima del ramo fogne_grata. Una seconda interazione conserva il ritrovamento ordinario.
bool GolaDubbioGrata(AGolaGameMode* GM);
FString GolaDubbioTenutaria(const AGolaGameMode* GM);
