#pragma once
#include "HAL/PlatformMemory.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

// Il parametro esplicito ha precedenza sul riconoscimento del PC.
inline bool GolaMemoriaRidotta()
{
    static const bool Attiva = !FParse::Param(FCommandLine::Get(), TEXT("GolaCompleta")) &&
        (FParse::Param(FCommandLine::Get(), TEXT("GolaLeggera")) ||
         (FPlatformMemory::GetConstants().TotalPhysical > 0 &&
          FPlatformMemory::GetConstants().TotalPhysical <= 16ull * 1024 * 1024 * 1024));
    return Attiva;
}

inline bool GolaSenzaAudio()
{
    static const bool Muto = FParse::Param(FCommandLine::Get(), TEXT("nosound"));
    return Muto;
}

inline void GolaMisuraMemoria(const TCHAR* Fase, int32 Piano, int32 Attori)
{
    static const bool Misura = FParse::Param(FCommandLine::Get(), TEXT("GolaMisuraRAM"));
    if (!Misura) return;
    const auto Stat = FPlatformMemory::GetStats();
    UE_LOG(LogTemp, Display, TEXT("[MEMORIA] fase=%s piano=%d attori=%d leggera=%d processoMiB=%llu piccoMiB=%llu liberiMiB=%llu"),
        Fase, Piano, Attori, int32(GolaMemoriaRidotta()), uint64(Stat.UsedPhysical >> 20),
        uint64(Stat.PeakUsedPhysical >> 20), uint64(Stat.AvailablePhysical >> 20));
}
