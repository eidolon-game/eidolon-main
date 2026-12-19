#pragma once

#if UE_BUILD_DEVELOPMENT
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#if WITH_EDITOR
#include "StaticMeshCompiler.h"
#endif
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/HUD.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"
#include "UnrealClient.h"
#include "EidolonCharacter.h"
#include "World/EidolonCampaignProbe.h"

// Isolated visual and collision check. Never save a world or touch the player's profile.
namespace EidolonBrazierProbe
{
    inline bool Requested()
    {
        const TCHAR* Args = FCommandLine::Get();
        return FParse::Param(Args, TEXT("EidolonProvaBraci"))
            && FParse::Param(Args, TEXT("unattended")) && FParse::Param(Args, TEXT("RenderOffscreen"))
            && !EidolonCampaignProbe::Get().Slot.IsEmpty();
    }

    inline void Run(UWorld* World, const FVector& Marker)
    {
        const bool bR12 = FParse::Param(FCommandLine::Get(), TEXT("EidolonBraciR12"));
        const FString Variant = bR12 ? TEXT("R12") : TEXT("base");
        const FString Path = FString::Printf(TEXT("/Game/Eidolon/QA/Braci/%s/Scena/SM_Abyss001_CheckpointBrazier.SM_Abyss001_CheckpointBrazier"), *Variant);
        auto* Mesh = LoadObject<UStaticMesh>(nullptr, *Path);
        auto* Player = Cast<AEidolonCharacter>(UGameplayStatics::GetPlayerCharacter(World, 0));
        auto* PC = UGameplayStatics::GetPlayerController(World, 0);
        const auto Fail = [](const TCHAR* Why)
        {
            UE_LOG(LogTemp, Error, TEXT("[BRACI] FAIL %s"), Why);
            FPlatformMisc::RequestExit(false);
        };
        if (!Player || !PC || !Mesh || !Marker.Equals(FVector(500,500,0), 0.1))
        {
            Fail(TEXT("giocatore, modello o marker"));
            return;
        }

#if WITH_EDITOR
        // Finish only this mesh before attaching its collision to the test actor.
        FStaticMeshCompilingManager::Get().FinishCompilation(MakeArrayView(&Mesh, 1));
#endif
        const FVector Origin = Marker + FVector(-20,135,0);
        auto* Actor = World->SpawnActor<AStaticMeshActor>(Origin, FRotator::ZeroRotator);
        auto* Camera = World->SpawnActor<ACameraActor>();
        if (!Actor || !Camera) { Fail(TEXT("attore o camera")); return; }
        auto* Part = Actor->GetStaticMeshComponent();
        Part->SetMobility(EComponentMobility::Movable);
        if (!Part->SetStaticMesh(Mesh)) { Fail(TEXT("modello")); return; }
        Part->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        // BeginPlay runs inside LoadMap. Check the live physics scene after the first ticks.
        FTimerHandle Start;
        FTimerDelegate Check = FTimerDelegate::CreateWeakLambda(Camera,
            [World, Marker, Origin, Variant, Camera, Fail, WeakPart = TWeakObjectPtr<UStaticMeshComponent>(Part)]()
        {
            auto* ProbePart = WeakPart.Get();
            auto* ProbePlayer = Cast<AEidolonCharacter>(UGameplayStatics::GetPlayerCharacter(World, 0));
            auto* ProbePC = UGameplayStatics::GetPlayerController(World, 0);
            if (!ProbePart || !ProbePlayer || !ProbePC) { Fail(TEXT("scena non disponibile")); return; }
            UE_LOG(LogTemp, Display, TEXT("[BRACI] origine=%s posizione=%s fisica=%d collisione=%d"),
                *Origin.ToString(), *ProbePart->GetComponentLocation().ToString(),
                int32(ProbePart->IsPhysicsStateCreated()), int32(ProbePart->GetCollisionEnabled()));
            if (!ProbePart->IsPhysicsStateCreated() || ProbePart->GetCollisionResponseToChannel(ECC_Pawn) != ECR_Block)
            {
                Fail(TEXT("corpo fisico o risposta al giocatore"));
                return;
            }
            const FVector Respawn = Marker + FVector(0,0,110);
            const auto* Capsule = ProbePlayer->GetCapsuleComponent();
            const auto Shape = FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(), Capsule->GetScaledCapsuleHalfHeight());
            FCollisionQueryParams Params(SCENE_QUERY_STAT(BraciProbe), false, ProbePlayer);
            FHitResult Hit;
            if (!ProbePart->LineTraceComponent(Hit, Origin + FVector(0,0,160), Origin - FVector(0,0,10), Params))
            {
                Fail(TEXT("collisione semplice non rilevata sul braciere"));
                return;
            }
            for (int32 Y : {480, 500, 520})
            {
                if (World->SweepSingleByChannel(Hit, FVector(100,Y,110), FVector(1500,Y,110),
                    FQuat::Identity, ECC_Pawn, Shape, Params))
                {
                    UE_LOG(LogTemp, Error, TEXT("[BRACI] Y=%d, ostacolo %s"), Y, *GetNameSafe(Hit.GetActor()));
                    Fail(TEXT("corridoio"));
                    return;
                }
            }
            if (!ProbePlayer->TeleportTo(Respawn, FRotator::ZeroRotator) || !ProbePlayer->GetActorLocation().Equals(Respawn, 0.5))
            {
                Fail(TEXT("rientro deviato o impedito"));
                return;
            }
            UE_LOG(LogTemp, Display, TEXT("[BRACI] PASS collisione, tre passaggi e rientro %s"), *Variant);
            ProbePlayer->SetActorHiddenInGame(true);
            if (AHUD* Overlay = ProbePC->GetHUD()) Overlay->bShowHUD = false;
            Camera->GetCameraComponent()->bConstrainAspectRatio = false;
            Camera->GetCameraComponent()->PostProcessSettings.bOverride_AutoExposureBias = true;
            Camera->GetCameraComponent()->PostProcessSettings.AutoExposureBias = -1.0f;
            ProbePC->SetViewTarget(Camera);
            const auto View = [Camera](FVector From, FVector To, double Lens)
            {
                Camera->SetActorLocationAndRotation(From, (To - From).Rotation());
                Camera->GetCameraComponent()->SetFieldOfView(float(FMath::RadiansToDegrees(2.0 * FMath::Atan(18.0 / Lens))));
            };
            View(Origin + FVector(-275,70,148), Origin + FVector(0,0,52), 35);
            FTimerHandle Timer;
            FTimerDelegate Next = FTimerDelegate::CreateWeakLambda(Camera, [View, Origin, Marker, Variant, Step = 0]() mutable
            {
                switch (++Step)
                {
                case 1: FScreenshotRequest::RequestScreenshot(TEXT("Braci_") + Variant + TEXT("_Contesto"), false, true); break;
                case 2: View(Origin + FVector(-91,37,159), Origin + FVector(0,0,94.3), 50); break;
                case 3: FScreenshotRequest::RequestScreenshot(TEXT("Braci_") + Variant + TEXT("_Dettaglio"), false, true); break;
                case 4: View(Marker + FVector(-312,-15,158), Marker + FVector(0,70,90), 32); break;
                case 5: FScreenshotRequest::RequestScreenshot(TEXT("Braci_") + Variant + TEXT("_Percorso"), false, true); break;
                case 6: FPlatformMisc::RequestExit(false); break;
                }
            });
            World->GetTimerManager().SetTimer(Timer, Next, 2.0f, true, 6.0f);
        });
        World->GetTimerManager().SetTimer(Start, Check, 1.0f, false);
    }
}
#endif
