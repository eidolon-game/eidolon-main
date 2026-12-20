// Fotogrammi del passo 83. Il collaudo guida il personaggio, qui si osserva soltanto.
#include "GolaGameMode.h"

#if !UE_BUILD_SHIPPING
#include "GolaFoe.h"
#include "GolaCharacter.h"
#include "GolaHUD.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "HAL/PlatformTime.h"
#include "Camera/CameraActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace GolaFotogrammiVarn
{
    static const TCHAR* const Nomi[] = {
        TEXT("Abel"), TEXT("Soglia"), TEXT("Risveglio"), TEXT("Varn"),
        TEXT("Mano"), TEXT("Bocca"), TEXT("AbelSpalla"), TEXT("Presa"),
        TEXT("Costola"), TEXT("Salita"), TEXT("Occhio"), TEXT("Caduta"),
        TEXT("Nerys"), TEXT("Camera"), TEXT("Cuore"), TEXT("Ritorno"), TEXT("Epilogo")
    };

    // Limite inferiore del tempo utile di DrawHUD. Il tick corrente precede
    // il disegno, il precedente PostRender lo segue. I caricamenti lunghi
    // valgono al massimo 100 ms. Il primo disegno dopo un cambio vale zero.
    struct FAttesaHUD
    {
        TWeakObjectPtr<AHUD> Ultimo;
        int32 Piano = -1;
        bool Interno = false;
        double Dopo = 0.;
        double Utile = 0.;

        bool Osserva(AHUD* Hud, AGolaGameMode* GM, double Prima)
        {
            if (Ultimo.Get() != Hud || Piano != GM->CurrentFloor || Interno != GM->InInterior())
            {
                Ultimo = Hud;
                Piano = GM->CurrentFloor;
                Interno = GM->InInterior();
                Utile = 0.;
            }
            else Utile += FMath::Clamp(Prima - Dopo, 0., .1);
            Dopo = FPlatformTime::Seconds();
            // FadeIn parte anche da 0 e guadagna 0,7 al secondo.
            return Utile >= 1.45 && GM->FadeNeroT <= 0.f;
        }
    };

    // Proiezione sulla vista che ha appena disegnato il gioco. I limiti
    // geometrici non certificano occlusioni, illuminazione o qualità del PNG.
    static bool InQuadro(APlayerController* PC, const FVector& Centro, const FVector& Raggio,
                         const FVector2D& Schermo, FBox2D& Zona)
    {
        for (int32 I = 0; I < 8; ++I)
        {
            const FVector Angolo(I & 1 ? Raggio.X : -Raggio.X, I & 2 ? Raggio.Y : -Raggio.Y,
                                 I & 4 ? Raggio.Z : -Raggio.Z);
            FVector2D Pixel;
            if (!PC->ProjectWorldLocationToScreen(Centro + Angolo, Pixel) || Pixel.ContainsNaN() ||
                Pixel.X < .05 * Schermo.X || Pixel.X > .95 * Schermo.X ||
                Pixel.Y < .08 * Schermo.Y || Pixel.Y > .88 * Schermo.Y) return false;
            Zona += Pixel;
        }
        return true;
    }

    static bool Incontro(AGolaGameMode* GM, APlayerController* PC, const FString& Id)
    {
        AGolaFoe* Abel = GM->FinAbel.Get();
        if (!Abel || Abel->bDead || Abel->IsHidden() || Abel->HP <= Abel->MaxHP / 3.f ||
            GM->CurrentFloor != 101 || GM->InteriorKind != TEXT("finale_fondo")) return false;
        int32 L = 0, H = 0;
        PC->GetViewportSize(L, H);
        if (L <= 0 || H <= 0) return false;
        const FVector2D Schermo(L, H);
        FBox2D Corpo(ForceInit);
        const double R = Abel->GetSimpleCollisionRadius();
        const double Z = Abel->GetSimpleCollisionHalfHeight();
        if (R <= 0. || Z <= 0. || !InQuadro(PC, Abel->GetActorLocation(), FVector(R,R,Z), Schermo, Corpo))
            return false;

        // Lo stesso ancoraggio di EnterFinale. Il cubo nascosto del modello
        // dettagliato non vale. Se resta il solo blocco lo dichiariamo nel log.
        const FVector Atteso = GM->InteriorReturn + FVector(0., 600., 25.);
        for (AActor* Parte : GM->InteriorActors)
        {
            if (!IsValid(Parte) || Parte->IsHidden()) continue;
            const UStaticMeshComponent* Forma = Parte->FindComponentByClass<UStaticMeshComponent>();
            if (!Forma || !Forma->IsRegistered() || !Forma->IsVisible() || !Forma->GetStaticMesh()) continue;
            const bool Blocco = Forma->GetStaticMesh() == GM->CubeMesh;
            if (!Blocco && Forma->GetStaticMesh()->GetFName() != FName(TEXT("SM_CullaCenere"))) continue;
            const FBox Limiti = Forma->GetStaticMesh()->GetBoundingBox().TransformBy(Forma->GetComponentTransform());
            if (!Limiti.GetCenter().Equals(Atteso, 2.) || !FMath::IsNearlyEqual(Limiti.GetSize().Z, 50., 2.)) continue;
            FBox2D Culla(ForceInit);
            if (!InQuadro(PC, Limiti.GetCenter(), Limiti.GetExtent(), Schermo, Culla) ||
                Corpo.Intersect(Culla) || Corpo.GetSize().Y < .08 * H || Culla.GetSize().Y < .016 * H) return false;
            UE_LOG(LogTemp, Display, TEXT("[QUADRO83] id=%s culla=%s schermo=%dx%d Abel=%s..%s Culla=%s..%s"),
                *Id, Blocco ? TEXT("blocco") : TEXT("modello"), L, H,
                *Corpo.Min.ToString(), *Corpo.Max.ToString(), *Culla.Min.ToString(), *Culla.Max.ToString());
            return true;
        }
        return false;
    }

    struct FSerie
    {
        TWeakObjectPtr<AGolaGameMode> Regole;
        FString Id;
        FAttesaHUD Attesa;
        uint32 Richieste = 0;
        uint32 Segnalate = 0;
        int32 UltimaFase = 0;
        int32 UltimoPasso = -1;
        double InizioPasso = 0.;
    };

    static int32 Scegli(AGolaGameMode* GM, double Trascorso)
    {
        switch (GM->FinFase)
        {
        case 1:
            if (GM->FinPasso == 0 && GM->FinAbel.IsValid()) return 0;
            break;
        case 2:
            if (GM->FinT >= .65f && GM->FinServi.ContainsByPredicate([](const TWeakObjectPtr<AGolaFoe>& Servo)
                { return Servo.IsValid() && !Servo->bDead && !Servo->IsHidden(); })) return 1;
            break;
        case 3:
            if (GM->FinPasso == 8)
                return Trascorso >= .36 && GM->InDialogue() && GM->CurDlg.Id == TEXT("fin_nerys_mappa") ? 12 : -1;
            if (GM->QteOk == 7 && GM->QteN == 7)
                return GM->FinT - GM->FinCadeT >= 1.72f ? 11 : -1;
            if (GM->QteKind >= 0 && GM->QteOk >= 0 && GM->QteOk < 7)
                return GM->QteT > 0.f && GM->QteMax - GM->QteT >= .40f ? 4 + GM->QteOk : -1;
            if (GM->QteOk == 0 && GM->FinT >= 3.f && GM->FinT < 8.5f)
                return GM->FinT < 7.6f ? 2 : 3;
            break;
        case 4:
            if (GM->FinPasso == 0 && GM->FinT >= .78f && GM->FinSquarci <= 1) return 13;
            if (GM->FinPasso == 1 && GM->FinT >= .62f) return 14;
            if (GM->FinPasso == 2 && Trascorso >= .36 && GM->FinAbel.IsValid() && !GM->FinAbel->bDead) return 15;
            break;
        case 5:
            if (GM->InDialogue() && GM->CurDlg.Id == TEXT("fin_epilogo")) return 16;
            break;
        default: break;
        }
        return -1;
    }
    static FSerie Serie;
    static FDelegateHandle Ascolto;

    static void Scollega()
    {
        if (Ascolto.IsValid()) AHUD::OnHUDPostRender.Remove(Ascolto);
        Ascolto.Reset();
    }

    static void DopoHUD(AHUD* Hud, UCanvas*, double Prima, uint64 Fotogramma)
    {
        AGolaGameMode* GM = Serie.Regole.Get();
        if (!GM || !GM->GetWorld() || Fotogramma != GFrameCounter) { Scollega(); return; }
        APlayerController* PC = UGameplayStatics::GetPlayerController(GM, 0);
        if (!IsValid(PC) || PC->GetHUD() != Hud) return;
        Scollega();
        const AGolaCharacter* P = Cast<AGolaCharacter>(PC->GetPawn());
        if (!IsValid(P) || P->TestStep != 83 || P->UIState != 3 || !Hud->IsA<AGolaHUD>() ||
            !Hud->bShowHUD || Hud->bShowDebugInfo || GM->FinFase <= 0 ||
            (GM->InDialogue() && GM->CurDlg.Id == TEXT("zero_ascolto")))
        {
            Serie.Attesa = FAttesaHUD{};
            return;
        }
        const double Ora = GM->GetWorld()->GetRealTimeSeconds();
        if (Serie.UltimaFase != GM->FinFase || Serie.UltimoPasso != GM->FinPasso)
        {
            Serie.InizioPasso = Ora;
            Serie.UltimaFase = GM->FinFase;
            Serie.UltimoPasso = GM->FinPasso;
        }
        const bool bChiaro = Serie.Attesa.Osserva(Hud, GM, Prima);
        const int32 Indice = Scegli(GM, Ora - Serie.InizioPasso);
        if (Indice < 0 || (Serie.Richieste & (1u << Indice)) || FScreenshotRequest::IsScreenshotRequested()) return;
        APlayerCameraManager* Camera = PC->PlayerCameraManager;
        if (!bChiaro || !IsValid(Camera) || Camera->PendingViewTarget.Target ||
            (Camera->bEnableFading && Camera->FadeAmount > 0.f)) return;
        AActor* Vista = PC->GetViewTarget();
        const bool bRegia = IsValid(Vista) && Vista->IsA<ACameraActor>();
        int32 Pezzi = 0;
        for (const TWeakObjectPtr<AActor>& Parte : GM->FinGigante)
            if (Parte.IsValid()) ++Pezzi;
        if ((Indice == 0 && !Incontro(GM, PC, Serie.Id)) ||
            (Indice >= 2 && Indice <= 11 && (!bRegia || Vista->GetOwner() != GM || Pezzi != 14)))
        {
            if (!(Serie.Segnalate & (1u << Indice)))
                UE_LOG(LogTemp, Display, TEXT("[QUADRO83] id=%s attesa=%s regia=%d pezzi=%d"),
                    *Serie.Id, Nomi[Indice], bRegia ? 1 : 0, Pezzi);
            Serie.Segnalate |= 1u << Indice;
            return;
        }
        // La foto resta disponibile anche quando il controllo geometrico fallisce.
        if (Indice == 0 || Indice == 15)
        {
            if (AGolaFoe* Risorto = GM->FinAbel.Get())
            {
                const FVector Punto = Risorto->GetActorLocation();
                FVector2D Pixel(-1., -1.);
                int32 L = 0, H = 0;
                PC->GetViewportSize(L, H);
                const bool bDentro = L > 0 && H > 0 && PC->ProjectWorldLocationToScreen(Punto, Pixel) &&
                    Pixel.X > L * .05 && Pixel.X < L * .95 && Pixel.Y > H * .08 && Pixel.Y < H * .88;
                FCollisionQueryParams Filtro;
                Filtro.AddIgnoredActor(Risorto);
                Filtro.AddIgnoredActor(P);
                const bool bLibera = !GM->GetWorld()->LineTraceTestByChannel(
                    Camera->GetCameraLocation(), Punto, ECC_Visibility, Filtro);
                const USkeletalMeshComponent* Corpo = Risorto->GetMesh();
                const bool bRigVisibile = Risorto->bRigged && !Risorto->IsHidden() && Corpo &&
                    Corpo->IsRegistered() && Corpo->IsVisible() && Corpo->GetSkeletalMeshAsset() != nullptr;
                UE_LOG(LogTemp, Display, TEXT("[ABEL_FOTO] id=%s indice=%d rig=%d dentro=%d libero=%d x=%.1f y=%.1f"),
                    *Serie.Id, Indice, bRigVisibile, bDentro, bLibera, Pixel.X, Pixel.Y);
            }
        }
        const FString Cartella = FPaths::ProjectSavedDir() / TEXT("Foto");
        const FString File = FString::Printf(TEXT("varn_%s_%02d_%s.png"), *Serie.Id, Indice, Nomi[Indice]);
        IFileManager& Archivio = IFileManager::Get();
        if ((!Archivio.DirectoryExists(*Cartella) && !Archivio.MakeDirectory(*Cartella, true)) ||
            Archivio.FileExists(*(Cartella / File)))
        {
            UE_LOG(LogTemp, Error, TEXT("[FOTOVARN] destinazione non disponibile %s"), *File);
            return;
        }
        FScreenshotRequest::RequestScreenshot(Cartella / File, true, false);
        Serie.Richieste |= 1u << Indice;
        UE_LOG(LogTemp, Display, TEXT("[QUADRO83] id=%s indice=%d hud_min=%.3f nero=%.3f"),
            *Serie.Id, Indice, Serie.Attesa.Utile, GM->FadeNeroT);
        UE_LOG(LogTemp, Display, TEXT("[FOTOVARN] richiesta=%s fase=%d passo=%d t=%.3f qte=%d regia=%d pezzi=%d vene=%d mappa=%d"),
            *File, GM->FinFase, GM->FinPasso, GM->FinT, GM->QteOk, bRegia ? 1 : 0, Pezzi, GM->FinSquarci,
            GM->Flags.Contains(TEXT("nerys_mappa")) ? 1 : 0);
    }
}
#endif

// Consultabile dal collaudo al tick successivo. Non attesta il salvataggio del PNG.
bool GolaFotoVarnRichiesta(AGolaGameMode* GM, int32 Indice)
{
#if !UE_BUILD_SHIPPING
    return IsValid(GM) && GolaFotogrammiVarn::Serie.Regole.Get() == GM &&
        Indice >= 0 && Indice < int32(UE_ARRAY_COUNT(GolaFotogrammiVarn::Nomi)) &&
        (GolaFotogrammiVarn::Serie.Richieste & (1u << Indice)) != 0;
#else
    return false;
#endif
}

void GolaFotoVarn(AGolaGameMode* GM)
{
#if !UE_BUILD_SHIPPING
    using namespace GolaFotogrammiVarn;
    static const bool bAbilitata =
        FParse::Param(FCommandLine::Get(), TEXT("collaudo")) &&
        FParse::Param(FCommandLine::Get(), TEXT("fotovarn"));
    if (!bAbilitata) return;
    Scollega();
    if (!IsValid(GM) || !GM->GetWorld() || GM->FinFase <= 0)
    {
        Serie = FSerie{};
        return;
    }
    if (Serie.Regole.Get() != GM || (GM->FinFase == 1 && Serie.UltimaFase > 1))
    {
        if (GM->FinFase != 1) return;
        Serie = FSerie{};
        Serie.Regole = GM;
        Serie.Id = FGuid::NewGuid().ToString(EGuidFormats::Digits);
        UE_LOG(LogTemp, Display, TEXT("[FOTOVARN] inizio=%s passo=83 assistito=1"), *Serie.Id);
    }
    Ascolto = AHUD::OnHUDPostRender.AddStatic(&DopoHUD, FPlatformTime::Seconds(), uint64(GFrameCounter));
#endif
}
