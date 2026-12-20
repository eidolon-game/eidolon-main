#include "GolaTam.h"
#include "GolaTamRegole.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaGameMode.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

extern bool GolaArenaAttiva();

namespace GolaTam
{
    FString Descrizione(const FString& Nome)
    {
        if (Nome == Clessidra)
            return TEXT("Una volta per piano dimezza per 5 secondi la velocità dei nemici entro 8 metri.");
        if (Nome == Ciondolo)
            return TEXT("Era al collo del Cronomante. Riportalo a Sela, a Soglia.");
        return FString();
    }

    int32 Quantita(const AGolaCharacter* P, const FString& Nome)
    {
        if (!IsValid(P)) return 0;
        const AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P));
        if (!IsValid(GM)) return 0;
        if (Nome == Clessidra) return GM->Flags.Contains(TEXT("tam_clessidra")) ? 1 : 0;
        if (Nome == Ciondolo && GM->Flags.Contains(TEXT("tam_ciondolo")) &&
            !GM->Flags.Contains(TEXT("tam_ciondolo_reso"))) return 1;
        return 0;
    }

    static constexpr float ScalaTam = 0.5f;
    static constexpr float DurataTam = 5.f;

    bool Usa(AGolaCharacter* P, const FString& Nome)
    {
        if (!IsValid(P) || !Oggetto(Nome)) return false;
        AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P));
        if (!IsValid(GM) || !GM->GetWorld() || P->HP <= 0.f || P->UIState != 3) return false;
        if (Nome == Ciondolo)
        {
            if (Quantita(P, Nome)) GM->Msg(TEXT("Porta il ciondolo a Sela, a Soglia."));
            return false;
        }
        const int32 Piano = GM->CurrentFloor;
        const FString Chiave = FString::Printf(TEXT("tam_clessidra_usata_%d"), Piano);
        const bool Usata = GM->Flags.Contains(Chiave);
        if (GM->InDialogue() || GM->InInterior() || GM->bPaused ||
            !Regole::Attivabile(Piano, GolaArenaAttiva(), Quantita(P, Nome) == 1, Usata))
        {
            GM->Msg(Usata ? TEXT("Su questo piano la sabbia è già scesa.") : TEXT("Qui la Clessidra non scorre."));
            return false;
        }

        TArray<TWeakObjectPtr<AGolaFoe>> Presi;
        for (TActorIterator<AGolaFoe> It(GM->GetWorld()); It; ++It)
        {
            AGolaFoe* F = *It;
            if (!IsValid(F) || F->CustomTimeDilation != 1.f) continue;
            if (Regole::Bersaglio(F->bHostile, F->bDead, F->bArresa, F->bInEvoluzione, F->Floor, Piano,
                                  FVector::DistSquared(P->GetActorLocation(), F->GetActorLocation())))
                Presi.Emplace(F);
        }
        if (Presi.IsEmpty())
        {
            GM->Msg(TEXT("Nessun nemico vicino. La sabbia resta ferma."));
            return false;
        }

        const TSharedRef<FTimerHandle> Timer = MakeShared<FTimerHandle>();
        const TWeakObjectPtr<AGolaCharacter> Portatore = P;
        const TWeakObjectPtr<AGolaGameMode> Partita = GM;
        const TWeakObjectPtr<UWorld> Mondo = GM->GetWorld();
        const double Fine = Mondo->GetTimeSeconds() + DurataTam;
        for (const auto& Nemico : Presi) Nemico->CustomTimeDilation = ScalaTam;
        GM->Flags.Add(Chiave);
        GM->Msg(TEXT("Giri la Clessidra di Tam. Il tempo rallenta intorno a te."));

        // I colpi portano brevemente la scala a 0,05, poi la rimettono a 1.
        // Riprende solo dopo il fermo. Nessuna modifica al tempo del mondo.
        FTimerManager& Gestore = GM->GetWorldTimerManager();
        Gestore.SetTimer(*Timer, [&Gestore, Timer, Portatore, Partita, Mondo, Piano, Fine,
                                  Presi = MoveTemp(Presi)]() mutable
        {
            const bool Scaduta = !Mondo.IsValid() || Mondo->GetTimeSeconds() >= Fine || !Partita.IsValid() ||
                Partita->CurrentFloor != Piano || !Portatore.IsValid() || Portatore->HP <= 0.f || GolaArenaAttiva();
            Presi.RemoveAll([Scaduta, Piano](const TWeakObjectPtr<AGolaFoe>& Debole)
            {
                AGolaFoe* F = Debole.Get();
                if (!F) return true;
                if (Scaduta || F->bDead || !F->bHostile || F->bArresa || F->bInEvoluzione || F->Floor != Piano)
                {
                    if (F->CustomTimeDilation == ScalaTam) F->CustomTimeDilation = 1.f;
                    return true;
                }
                if (F->CustomTimeDilation == 1.f) F->CustomTimeDilation = ScalaTam;
                return false;
            });
            if (Presi.IsEmpty()) Gestore.ClearTimer(*Timer);
        }, 0.1f, true);
        return true;
    }
}
