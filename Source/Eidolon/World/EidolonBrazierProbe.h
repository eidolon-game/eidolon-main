#pragma once

#if UE_BUILD_DEVELOPMENT
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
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

        const FVector Origin = Marker + FVector(-20,135,0);
        auto* Actor = World->SpawnActor<AStaticMeshActor>(Origin, FRotator::ZeroRotator);
        auto* Camera = World->SpawnActor<ACameraActor>();
        if (!Actor || !Camera) { Fail(TEXT("attore o camera")); return; }
        auto* Part = Actor->GetStaticMeshComponent();
        Part->SetMobility(EComponentMobility::Movable);
        if (!Part->SetStaticMesh(Mesh)) { Fail(TEXT("modello")); return; }
        Part->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        const FVector Respawn = Marker + FVector(0,0,110);
        const auto* Capsule = Player->GetCapsuleComponent();
        const auto Shape = FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(), Capsule->GetScaledCapsuleHalfHeight());
        FCollisionQueryParams Params(SCENE_QUERY_STAT(BraciProbe), false, Player);
        FHitResult Hit;
        if (!Part->LineTraceComponent(Hit, Origin + FVector(0,0,160), Origin - FVector(0,0,10), Params))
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
        if (!Player->TeleportTo(Respawn, FRotator::ZeroRotator) || !Player->GetActorLocation().Equals(Respawn, 0.5))
        {
            Fail(TEXT("rientro deviato o impedito"));
            return;
        }
        UE_LOG(LogTemp, Display, TEXT("[BRACI] PASS collisione, tre passaggi e rientro %s"), *Variant);
        Player->SetActorHiddenInGame(true);
        PC->SetViewTarget(Camera);
        const auto View = [Camera](FVector From, FVector To, double Lens)
        {
            Camera->SetActorLocationAndRotation(From, (To - From).Rotation());
            Camera->GetCameraComponent()->SetFieldOfView(float(FMath::RadiansToDegrees(2.0 * FMath::Atan(18.0 / Lens))));
        };
        View(Origin + FVector(-228,63,151), Origin + FVector(0,0,57), 40);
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
    }
}
#endif
