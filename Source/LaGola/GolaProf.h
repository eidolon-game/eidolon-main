// Cronometro leggero per capire quale parte della logica pesa (12 nov). I totali li scrive la sentinella ogni 5 s nella riga [PERF].
#pragma once
#include "CoreMinimal.h"
#include "HAL/PlatformTime.h"

void GolaProfAdd(const TCHAR* Nome, double Ms);
FString GolaProfReport(int32 Fotogrammi);   // i 6 più pesanti, in ms medi per fotogramma; azzera i totali

struct FGolaProfScope
{
	const TCHAR* Nome; double T0;
	explicit FGolaProfScope(const TCHAR* InNome) : Nome(InNome), T0(FPlatformTime::Seconds()) {}
	~FGolaProfScope() { GolaProfAdd(Nome, (FPlatformTime::Seconds() - T0) * 1000.0); }
};
#define GOLA_PROF(Nome) FGolaProfScope PREPROCESSOR_JOIN(GolaProf_, __LINE__)(TEXT(Nome))
