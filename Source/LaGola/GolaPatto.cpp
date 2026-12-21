#include "GolaPatto.h"
#include "GolaGameMode.h"
#include "GolaFoe.h"
#include "GolaNinna.h"
#include "GolaUltimeParole.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

extern bool GolaArenaAttiva();
extern AActor* GolaIncisionePatto(AGolaGameMode*, const FVector&, float);
extern AActor* GolaCoronaPatto(AGolaGameMode*, const FVector&);

namespace GolaPatto
{
    // L'ordine del diario segue la storia. Nessuna voce vuota, nessun prerequisito fra gli indizi.
    struct FAppunto
    {
        const TCHAR* Chiave;
        const TCHAR* Titolo;
        const TCHAR* Testo;
        const TCHAR* Nome;
    };

    static const FAppunto Appunti[] = {
        { TEXT("patto_statua"), TEXT("Piazza Reale"),
          TEXT("Sul piedistallo c’è posto per due. Sulla spalla di Ardovan I è rimasta una mano di pietra, spezzata al polso."), nullptr },
        { TEXT("patto_incisione"), TEXT("Incisione nanica"),
          TEXT("Il re scende col fagotto stretto al petto. Sul gradino più alto, al ritorno, mostra i palmi vuoti."), nullptr },
        { TEXT("patto_annis"), TEXT("La levatrice"), nullptr, TEXT("Annis Faccia Blu") },
        { TEXT("patto_nuckelavee"), TEXT("Il cavallo di sale"), nullptr, TEXT("Nuckelavee") },
        { TEXT("patto_contratto"), TEXT("Il contratto di Brannock"),
          TEXT("Fra i segni nanici del contratto compaiono una campana e un fagotto."), nullptr },
        { TEXT("patto_morrigan"), TEXT("La regina del Velluto"), nullptr, TEXT("Morrigan, la Regina del Velluto") },
        { TEXT("patto_ouroboros"), TEXT("Il giorno che ritorna"), nullptr, TEXT("Ouroboros di Cenere") },
        { TEXT("patto_prima"), TEXT("La Prima Gola"), nullptr, TEXT("La Prima Gola") },
        { TEXT("patto_corona"), TEXT("La corona di Ardovan"),
          TEXT("La stessa corona della statua. La Prima Gola era Ardovan I."), nullptr }
    };

    static FString Riga(const FAppunto& A)
    {
        return A.Nome ? GolaUltimeParole(A.Nome) : FString(A.Testo);
    }

    void Diario(const AGolaGameMode* GM, TArray<FString>& Voci)
    {
        for (const FAppunto& A : Appunti)
        {
            if (!GM->Flags.Contains(A.Chiave)) continue;
            const FString Testo = Riga(A);
            if (!Testo.IsEmpty()) Voci.Add(FString(A.Titolo) + TEXT("\n") + Testo);
        }
    }

    static bool Registra(AGolaGameMode* GM, const TCHAR* Chiave)
    {
        if (GM->Flags.Contains(Chiave)) return false;
        GM->Flags.Add(Chiave);
        UE_LOG(LogTemp, Display, TEXT("[PATTO] piano=%d indizio=%s"), GM->CurrentFloor, Chiave);
        return true;
    }

    bool Usa(AGolaGameMode* GM, const FInteractable& Scelto)
    {
        const bool bPiazza = Scelto.Kind == TEXT("luogo:statua") && GM->CurrentFloor == 0 && !GM->InInterior();
        const bool bPietra = Scelto.Kind == TEXT("patto_incisione") && GM->CurrentFloor == 1;
        const bool bCorona = Scelto.Kind == TEXT("patto_corona") && GM->CurrentFloor == 95 && GM->Flags.Contains(TEXT("patto_prima"));
        if (!bPiazza && !bPietra && !bCorona) return false;
        if (GM->InDialogue() || GM->FinFase != 0 || !IsValid(Scelto.Actor) || Scelto.Actor->IsHidden()) return true;
        const FString Id = bPiazza ? TEXT("patto_statua") : Scelto.Kind;
        for (const FAppunto& A : Appunti)
        {
            if (Id != A.Chiave) continue;
            GolaNinna::Lettura(GM, TEXT("patto_appunto"), A.Titolo, Riga(A));
            if (Registra(GM, A.Chiave)) GM->SaveGame(TEXT("Indizio del Patto"));
            break;
        }
        return true;
    }

    static void Corona(AGolaGameMode* GM, const FVector& Caduta)
    {
        if (GM->CurrentFloor != 95 || !GM->Flags.Contains(TEXT("patto_prima")) ||
            GM->Flags.Contains(TEXT("patto_corona"))) return;
        for (const FInteractable& I : GM->Interactables)
            if (I.Kind == TEXT("patto_corona") && IsValid(I.Actor)) return;
        FVector Suolo = GM->IsWalkableWorld(Caduta) ? Caduta : GM->TileToWorld(GM->StairsUp);
        Suolo.Z = GolaRilievoQuota(Suolo.X, Suolo.Y) + 2.;
        AActor* A = GolaCoronaPatto(GM, Suolo);
        if (IsValid(A)) GM->Interactables.Add({A, TEXT("patto_corona"), TEXT("Corona di pietra — Esamina")});
        UE_LOG(LogTemp, Display, TEXT("[PATTO] corona=%d posizione=%s"), IsValid(A), *Suolo.ToString());
    }

    static bool Parete(AGolaGameMode* GM, FIntPoint T, FIntPoint Verso, bool& MancaArte)
    {
        if (GM->Walk(T + Verso) || GM->IsVoid(T + Verso)) return false;
        const FVector Da = GM->TileToWorld(T, 145.f);
        const FVector Dir(Verso.X, Verso.Y, 0.);
        // Verifica il piano del muro alla quota della lastra e ai due bordi.
        FHitResult Centro;
        for (const double X : {0., -62., 62.})
        {
            const FVector Partenza = Da + FVector(-Dir.Y, Dir.X, 0.) * X;
            FHitResult Hit;
            if (!GM->GetWorld()->LineTraceSingleByChannel(Hit, Partenza, Partenza + Dir * (GM->Tile * .8), ECC_Visibility) ||
                Hit.Distance < GM->Tile * .30 || FVector::DotProduct(Hit.ImpactNormal, Dir) > -.92) return false;
            if (X == 0.) Centro = Hit;
            else if (FMath::Abs(Hit.Distance - Centro.Distance) > 5.f) return false;
        }
        const FVector Punto = Centro.ImpactPoint - Dir * 6.;
        for (const FInteractable& I : GM->Interactables)
            if (IsValid(I.Actor) && FVector::Dist2D(Punto, I.Actor->GetActorLocation()) < 340.) return false;
        AActor* A = GolaIncisionePatto(GM, Punto, float((-Dir).Rotation().Yaw));
        if (!IsValid(A)) { MancaArte = true; return false; }
        GM->Interactables.Add({A, TEXT("patto_incisione"), TEXT("Incisione nanica — Leggi")});
        UE_LOG(LogTemp, Display, TEXT("[PATTO] incisione=1 casella=%d,%d posizione=%s"), T.X, T.Y, *Punto.ToString());
        return true;
    }

    void Piano(AGolaGameMode* GM)
    {
        if (GolaArenaAttiva() || GM->InInterior()) return;
        if (GM->CurrentFloor == 95) { Corona(GM, GM->TileToWorld(GM->StairsUp)); return; }
        if (GM->CurrentFloor != 1 || !GM->Walk(GM->StairsUp)) return;
        const FIntPoint Passi[] = {{1,0}, {0,1}, {-1,0}, {0,-1}};
        bool MancaArte = false;
        TArray<FIntPoint> Coda;
        Coda.Add(GM->StairsUp);
        for (int32 I = 0; !MancaArte && I < Coda.Num(); ++I)
        {
            const FIntPoint T = Coda[I];
            const FIntPoint Delta = T - GM->StairsUp;
            const int32 R = FMath::Abs(Delta.X) + FMath::Abs(Delta.Y);
            for (const FIntPoint D : Passi)
            {
                if (R >= 2 && T != GM->StairsDown && Parete(GM, T, D, MancaArte)) return;
                if (MancaArte) break;
                if (R < 7 && GM->Walk(T+D) && !GM->IsVoid(T+D)) Coda.AddUnique(T+D);
            }
        }
        UE_LOG(LogTemp, Warning, TEXT("[PATTO] incisione=0 manca_arte=%d ingresso=%d,%d"), int32(MancaArte), GM->StairsUp.X, GM->StairsUp.Y);
    }

    void Morrigan(AGolaGameMode* GM)
    {
        if (GM->CurrentFloor != 69 || GolaArenaAttiva() || !GM->Flags.Contains(TEXT("morrigan_risparmiata")) ||
            GM->Flags.Contains(TEXT("velluto_corone"))) return;
        const FString Frase = GolaUltimeParole(TEXT("morrigan_risparmiata"));
        if (!Frase.IsEmpty() && Registra(GM, TEXT("patto_morrigan"))) GM->ShowArea(TEXT("Morrigan"), Frase);
    }

    void Parole(AGolaGameMode* GM, AGolaFoe* F)
    {
        if (!F->bDead || GolaArenaAttiva() || GM->CurrentFloor < 1 || GM->CurrentFloor > 100) return;
        const FString& Nome = F->BossName;
        const FString Frase = GolaUltimeParole(Nome);
        if (Frase.IsEmpty()) return;
        const FString Id = GolaIdentitaPadroni(Nome);
        if (Id == TEXT("morrigan_risparmiata")) return;
        if (Id == TEXT("Annis Faccia Blu")) Registra(GM, TEXT("patto_annis"));
        else if (Id == TEXT("Nuckelavee")) Registra(GM, TEXT("patto_nuckelavee"));
        else if (Id == TEXT("Ouroboros di Cenere")) Registra(GM, TEXT("patto_ouroboros"));
        else if (Id == TEXT("La Prima Gola") && GM->CurrentFloor == 95)
        {
            Registra(GM, TEXT("patto_prima"));
            Corona(GM, F->GetActorLocation());
        }
        GM->ShowArea(Nome, Frase);
        UE_LOG(LogTemp, Display, TEXT("[ULTIME] piano=%d nome=%s testo=%s"), GM->CurrentFloor, *Nome, *Frase);
        UGameplayStatics::SetGlobalTimeDilation(GM, .25f);
        FTimerHandle Fine;
        GM->GetWorldTimerManager().SetTimer(Fine, FTimerDelegate::CreateWeakLambda(GM, [GM]()
        {
            UGameplayStatics::SetGlobalTimeDilation(GM, 1.f);
        }), .7f, false);
    }
}
