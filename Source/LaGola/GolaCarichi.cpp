// Diagnostica facoltativa Win64 sul thread di gioco. Nessuna risoluzione di simboli in partita.
#include "CoreMinimal.h"
#include "HAL/PlatformStackWalk.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Parse.h"

#if PLATFORM_WINDOWS && WITH_EDITOR && !UE_BUILD_SHIPPING
#include "Windows/WindowsHWrapper.h"

namespace GolaCarichi
{
    constexpr int32 Capacita = 2048;
    constexpr uint32 Profondita = 40;

    struct FRichiesta
    {
        FString Pacchetto;
        uint64 Fotogramma = 0;
        uint64 Stack[Profondita];
        uint32 Numero = 0;
        double CostoUs = 0.;
        bool bSync = false;
    };

    static TArray<FRichiesta> Tracce;
    static FDelegateHandle HSync, HFlush, HUscita;
    static uint64 Da = 1, A = MAX_uint64;
    static uint64 Scartati = 0;
    static bool bDentro = false;

    static void Registra(const FString* Nome)
    {
        if (!IsInGameThread() || GFrameCounter < Da || GFrameCounter > A) return;
        if (bDentro || Tracce.Num() >= Capacita) { ++Scartati; return; }
        TGuardValue<bool> Guardia(bDentro, true);
        const double Inizio = FPlatformTime::Seconds();
        FRichiesta& R = Tracce.AddDefaulted_GetRef();
        R.Fotogramma = GFrameCounter;
        R.bSync = Nome != nullptr;
        if (Nome) R.Pacchetto = *Nome;
        R.Numero = FPlatformStackWalk::CaptureStackBackTrace(R.Stack, Profondita);
        R.CostoUs = (FPlatformTime::Seconds() - Inizio) * 1.e6;
    }

    static void Sincrono(const FString& Nome) { Registra(&Nome); }
    static void Esplicito() { Registra(nullptr); }

    // L'indirizzo di ritorno meno uno ricade nell'istruzione chiamante.
    // Esclude le prime voci della sonda prima di riattraversare CoreUObject.
    static FString Offset(const FRichiesta& R, const void* Base)
    {
        FString Elenco;
        bool bDentroSonda = false, bUsciti = false;
        int32 Quanti = 0;
        for (uint32 I = 0; I < R.Numero && I < Profondita && Quanti < 10; ++I)
        {
            if (!Base || !R.Stack[I]) continue;
            const uint64 Pc = R.Stack[I] - 1;
            MEMORY_BASIC_INFORMATION Info{};
            if (!::VirtualQuery(reinterpret_cast<const void*>(Pc), &Info, sizeof(Info))) continue;
            if (Info.AllocationBase != Base)
            {
                if (bDentroSonda) bUsciti = true;
                continue;
            }
            if (!bUsciti) { bDentroSonda = true; continue; }
            if (Quanti++) Elenco += TEXT(",");
            Elenco += FString::Printf(TEXT("%llx"), Pc - reinterpret_cast<uint64>(Base));
        }
        return Elenco.IsEmpty() ? FString(TEXT("-")) : Elenco;
    }

    void Ferma()
    {
        if (!HSync.IsValid()) return;
        FCoreDelegates::OnSyncLoadPackage.Remove(HSync);
        FCoreDelegates::OnAsyncLoadingFlush.Remove(HFlush);
        FCoreDelegates::OnEnginePreExit.Remove(HUscita);
        HSync.Reset();
        HFlush.Reset();
        HUscita.Reset();
        MEMORY_BASIC_INFORMATION Modulo{};
        ::VirtualQuery(&Tracce, &Modulo, sizeof(Modulo));
        for (const FRichiesta& R : Tracce)
        {
            const FString Rva = Offset(R, Modulo.AllocationBase);
            UE_LOG(LogTemp, Display, TEXT("[LG_CARICO] frame=%llu tipo=%s costo_us=%.2f rva=%s nome=%s"),
                R.Fotogramma, R.bSync ? TEXT("sync") : TEXT("flush"), R.CostoUs,
                *Rva, R.bSync ? *R.Pacchetto : TEXT("-"));
        }
        UE_LOG(LogTemp, Display, TEXT("[LG_CARICHI] registrati=%d scartati=%llu"), Tracce.Num(), Scartati);
        Tracce.Empty();
    }

    void Avvia()
    {
        if (!FParse::Param(FCommandLine::Get(), TEXT("GolaCarichi")) || HSync.IsValid()) return;
        Da = 1;
        A = MAX_uint64;
        FParse::Value(FCommandLine::Get(), TEXT("GolaCarichiDa="), Da);
        FParse::Value(FCommandLine::Get(), TEXT("GolaCarichiA="), A);
        if (A < Da) { UE_LOG(LogTemp, Warning, TEXT("[LG_CARICHI] intervallo non valido")); return; }
        Tracce.Reserve(Capacita);
        Scartati = 0;
        HSync = FCoreDelegates::OnSyncLoadPackage.AddStatic(&Sincrono);
        HFlush = FCoreDelegates::OnAsyncLoadingFlush.AddStatic(&Esplicito);
        HUscita = FCoreDelegates::OnEnginePreExit.AddStatic(&Ferma);
        UE_LOG(LogTemp, Display, TEXT("[LG_CARICHI] da=%llu a=%llu limite=%d"), Da, A, Capacita);
    }
}
#endif
