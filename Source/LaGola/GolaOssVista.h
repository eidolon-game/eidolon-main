#pragma once

#include "CoreMinimal.h"
#include "Camera/PlayerCameraManager.h"
#include "CollisionQueryParams.h"
#include "Engine/GameViewportClient.h"
#include "Engine/HitResult.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "SceneView.h"
#include "Slate/SceneViewport.h"

// Solo su evento, sul thread di gioco. Passare un punto del busto (es. Bounds.Origin).
// 1 in quadro e libero su Visibility, 0 fuori quadro, -1 bloccato, -2 incerto.
// Un punto non descrive tutto il corpo. Erba e alberi senza collisione non fermano il raggio.
static int32 GolaOssVista(UWorld* W, APlayerController* PC, AActor* Bersaglio, const FVector& Punto)
{
    if (!IsInGameThread() || !IsValid(W) || W->bIsTearingDown || !IsValid(PC) ||
        PC->GetWorld() != W || PC->IsActorBeingDestroyed() || !IsValid(PC->PlayerCameraManager.Get()) ||
        (Bersaglio && (!IsValid(Bersaglio) || Bersaglio->IsActorBeingDestroyed() ||
        Bersaglio->GetWorld() != W)) || Punto.ContainsNaN())
        return -2;

    APawn* const MzGiocatore = PC->GetPawnOrSpectator();
    ULocalPlayer* const MzLocale = PC->GetLocalPlayer();
    if (!IsValid(MzGiocatore) || MzGiocatore->IsActorBeingDestroyed() ||
        MzGiocatore == Bersaglio || MzGiocatore->GetWorld() != W ||
        !IsValid(MzLocale) || MzLocale->PlayerController.Get() != PC)
        return -2;

    UGameViewportClient* const MzClient = MzLocale->ViewportClient.Get();
    if (!IsValid(MzClient) || MzLocale->GetViewportClient() != MzClient || !MzClient->Viewport)
        return -2;

    FSceneViewProjectionData MzVista;
    if (!MzLocale->GetProjectionData(MzClient->Viewport, MzVista) ||
        !MzVista.IsValidViewRectangle() || !MzVista.IsPerspectiveProjection() ||
        MzVista.ViewOrigin.ContainsNaN() || MzVista.ViewRotationMatrix.ContainsNaN() ||
        MzVista.ProjectionMatrix.ContainsNaN())
        return -2;

    const FVector& MzCamera = MzVista.ViewOrigin;
    const FMatrix MzVP = MzVista.ComputeViewProjectionMatrix();
    const double MzDet = MzVP.Determinant();
    if (!FMath::IsFinite(MzDet) || MzDet == 0.0 || Punto.Equals(MzCamera, UE_KINDA_SMALL_NUMBER))
        return -2;

    // Profondita UE in [0,W]. Dietro la camera e prima del piano vicino si e' fuori quadro.
    const FVector4 MzClip = MzVP.TransformPosition(Punto);
    if (MzClip.ContainsNaN())
        return -2;
    if (MzClip.W <= 0.0 || MzClip.Z < 0.0 || MzClip.Z > MzClip.W)
        return 0;

    // Rettangolo del singolo giocatore, escluse le bande nere. Coordinate assolute in pixel.
    const FIntRect& MzR = MzVista.GetConstrainedViewRect();
    FVector2D MzPixel(MzR.Min.X + (1.0 + MzClip.X / MzClip.W) * 0.5 * MzR.Width(),
                      MzR.Min.Y + (1.0 - MzClip.Y / MzClip.W) * 0.5 * MzR.Height());
    if (MzPixel.ContainsNaN() || !PC->PostProcessWorldToScreen(Punto, MzPixel, false) ||
        MzPixel.ContainsNaN())
        return -2;
    if (MzPixel.X < MzR.Min.X || MzPixel.X >= MzR.Max.X ||
        MzPixel.Y < MzR.Min.Y || MzPixel.Y >= MzR.Max.Y)
        return 0;

    if (!W->GetPhysicsScene())
        return -2;
    FCollisionQueryParams MzFiltro;
    MzFiltro.AddIgnoredActor(PC);
    MzFiltro.AddIgnoredActor(MzGiocatore);
    // Per un attore già distrutto si controlla l’ultima posizione nota.
    if (Bersaglio) MzFiltro.AddIgnoredActor(Bersaglio);
    FHitResult MzHit;
    const bool bMzBlocco = W->LineTraceSingleByChannel(MzHit, MzCamera, Punto, ECC_Visibility, MzFiltro);
    // Anche senza impatto UE 5.9 registra gli estremi del raggio in ResetOutHits.
    if (MzHit.bStartPenetrating || bMzBlocco != bool(MzHit.bBlockingHit) ||
        !MzHit.TraceStart.Equals(MzCamera) || !MzHit.TraceEnd.Equals(Punto))
        return -2;
    return bMzBlocco ? -1 : 1;
}
