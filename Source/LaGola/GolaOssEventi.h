#pragma once

#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GolaOssVista.h"
#include "GolaFoe.h"
#include "GolaGameMode.h"
#include "Animation/SkeletalMeshActor.h"
#include "EngineUtils.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/PlayerCameraManager.h"

// Un campione per corpo, non per ogni accessorio. L'agente può cambiare
// anche se l'attore, il modello e la posizione rimangono gli stessi.
struct FGolaOssCampione
{
    FVector Punto = FVector::ZeroVector;
    FName Attore;
    FName Modello;
    int32 Agente = INDEX_NONE;
    bool bVisibile = false;
    bool bMorto = false;
    bool bNemico = false;
    uint64 Frame = 0;
};

static int32 GolaOssEventi(UWorld* Mondo, APlayerController* Giocatore, float Secondi)
{
    using FCampione = FGolaOssCampione;
    static TWeakObjectPtr<UWorld> UltimoMondo;
    static TMap<TWeakObjectPtr<AActor>, FCampione> Storico;
    static uint64 UltimoFrame = 0;
    static FVector UltimaCamera = FVector::ZeroVector;
    static FRotator UltimoAngolo = FRotator::ZeroRotator;
    static int32 UltimoPiano = INDEX_NONE;
    static FString UltimoInterno;
    AGolaGameMode* Modo = Mondo->GetAuthGameMode<AGolaGameMode>();
    if (!Modo) return 0;
    if (UltimoMondo.Get() != Mondo || UltimoFrame + 1 < GFrameCounter ||
        UltimoPiano != Modo->CurrentFloor || UltimoInterno != Modo->InteriorKind)
    {
        Storico.Reset();
        UltimoMondo = Mondo;
        UltimoPiano = Modo->CurrentFloor;
        UltimoInterno = Modo->InteriorKind;
        UltimoFrame = 0;
        UE_LOG(LogTemp, Display, TEXT("[OSS_BASE] frame=%llu piano=%d"), GFrameCounter, UltimoPiano);
    }
    if (UltimoFrame == GFrameCounter) return 0;
    const FVector Camera = Giocatore->PlayerCameraManager->GetCameraLocation();
    const FRotator Angolo = Giocatore->PlayerCameraManager->GetCameraRotation();
    const double Rotazione = FMath::Abs(FRotator::NormalizeAxis(Angolo.Yaw - UltimoAngolo.Yaw));
    const bool bStacco = FVector::DistSquared(Camera, UltimaCamera) > 300. * 300. ||
        Rotazione > 35. || FMath::Abs(Angolo.Pitch - UltimoAngolo.Pitch) > 35.;
    int32 Sospetti = 0;
    auto Campo = [](FName NomeCampo)
    {
        FString Valore = NomeCampo.ToString();
        Valore.ReplaceInline(TEXT(" "), TEXT("_"));
        return Valore;
    };
    auto Segnala = [&](AActor* Corpo, const FCampione& Prima, const FCampione& Dopo, const TCHAR* Tipo)
    {
        if (!UltimoFrame) return;
        // Ricontrollo delle due posizioni nella vista corrente, solo sugli eventi.
        // Il primo punto non è una lettura dei pixel del fotogramma precedente.
        const int32 Da = Prima.bVisibile ? GolaOssVista(Mondo, Giocatore, Corpo, Prima.Punto) : 0;
        const int32 A = !Dopo.bVisibile ? 0 : (Prima.bVisibile && Prima.Punto.Equals(Dopo.Punto, 0.1))
            ? Da : GolaOssVista(Mondo, Giocatore, Corpo, Dopo.Punto);
        const bool bInVista = Da == 1 || A == 1;
        const bool bRiuso = Dopo.bVisibile && Prima.Agente != Dopo.Agente && Dopo.Agente != INDEX_NONE;
        const bool bDecesso = !bRiuso && (Prima.bMorto || Dopo.bMorto ||
            (Modo->Crowd.IsValidIndex(Prima.Agente) && Modo->Crowd[Prima.Agente].bDead));
        const TCHAR* Motivo = Tipo;
        const TCHAR* Esito = TEXT("sospetto");
        if (bDecesso && !Dopo.bVisibile) { Motivo = TEXT("morte"); Esito = TEXT("atteso"); }
        else if (!bInVista && (Da == -2 || A == -2)) { Motivo = TEXT("vista_indeterminata"); Esito = TEXT("incerto"); }
        else if (!bInVista && (Da == -1 || A == -1)) { Motivo = TEXT("occlusione"); Esito = TEXT("incerto"); }
        else if (!bInVista) { Motivo = TEXT("fuori_quadro"); Esito = TEXT("atteso"); }
        else if (bStacco) { Motivo = TEXT("stacco_camera"); Esito = TEXT("incerto"); }
        else ++Sospetti;
        UE_LOG(LogTemp, Display, TEXT("[OSS_VIS] frame=%llu tipo=%s id=%s motivo=%s esito=%s gruppo=%s agente0=%d agente1=%d modello0=%s modello1=%s vista0=%d vista1=%d da=%.0f,%.0f,%.0f a=%.0f,%.0f,%.0f cam=%.0f,%.0f,%.0f yaw=%.1f pitch=%.1f giro=%.1f t=%.3f piano=%d"),
            GFrameCounter, Tipo, *Campo(Prima.Attore), Motivo, Esito,
            Prima.bNemico ? TEXT("nemico") : TEXT("personaggio"), Prima.Agente, Dopo.Agente,
            *Campo(Prima.Modello), *Campo(Dopo.Modello), Da, A,
            Prima.Punto.X, Prima.Punto.Y, Prima.Punto.Z, Dopo.Punto.X, Dopo.Punto.Y, Dopo.Punto.Z,
            Camera.X, Camera.Y, Camera.Z, Angolo.Yaw, Angolo.Pitch, Rotazione, Secondi, UltimoPiano);
    };
    auto Rileva = [&](AActor* Corpo, UPrimitiveComponent* Componente, UObject* Risorsa, int32 Indice, bool bMorto, bool bNemico)
    {
        if (!IsValid(Corpo) || Corpo == Giocatore->GetPawn() ||
            (Giocatore->GetPawn() && (Corpo->GetOwner() == Giocatore->GetPawn() ||
                (Componente && Componente->GetAttachmentRootActor() == Giocatore->GetPawn())))) return;
        FCampione Ora;
        Ora.Attore = Corpo->GetFName();
        Ora.Modello = Risorsa ? Risorsa->GetFName() : NAME_None;
        Ora.Agente = Indice;
        Ora.bNemico = bNemico;
        Ora.bMorto = bMorto;
        Ora.Frame = GFrameCounter;
        Ora.Punto = Componente ? Componente->Bounds.Origin : Corpo->GetActorLocation();
        Ora.bVisibile = Risorsa && Componente && Componente->IsRegistered() && Componente->IsVisible() &&
            !Componente->bHiddenInGame && !Corpo->IsHidden();
        const TWeakObjectPtr<AActor> Chiave(Corpo);
        FCampione* Vecchio = Storico.Find(Chiave);
        if (!Vecchio)
        {
            FCampione Assente = Ora;
            Assente.bVisibile = false;
            Assente.Agente = INDEX_NONE;
            Assente.Modello = NAME_None;
            if (Ora.bVisibile) Segnala(Corpo, Assente, Ora, TEXT("appare"));
            Storico.Add(Chiave, Ora);
            return;
        }
        if (Vecchio->bMorto && Indice == INDEX_NONE && !bNemico) Ora.bMorto = true;
        if (Vecchio->bVisibile != Ora.bVisibile)
            Segnala(Corpo, *Vecchio, Ora, Ora.bVisibile ? TEXT("ricompare") : TEXT("sparisce"));
        else if (Ora.bVisibile)
        {
            if (Vecchio->Agente != Indice && Indice == INDEX_NONE && Modo->Crowd.IsValidIndex(Vecchio->Agente) && Modo->Crowd[Vecchio->Agente].bDead)
                Ora.bMorto = true;
            else if (Vecchio->Agente != Indice) Segnala(Corpo, *Vecchio, Ora, TEXT("ricambio"));
            else if (Vecchio->Modello != Ora.Modello) Segnala(Corpo, *Vecchio, Ora, TEXT("modello"));
            else if (FVector::DistSquared(Vecchio->Punto, Ora.Punto) > 300. * 300.)
                Segnala(Corpo, *Vecchio, Ora, TEXT("salta"));
        }
        *Vecchio = Ora;
    };

    static TMap<AActor*, int32> Identita;
    Identita.Reset();
    Identita.Reserve(Modo->CrowdPool.Num());
    for (const FGolaCrowdBody& Slot : Modo->CrowdPool)
        if (AActor* Corpo = Slot.A.Get()) Identita.Add(Corpo, Slot.Agent);
    for (TActorIterator<ASkeletalMeshActor> It(Mondo); It; ++It)
    {
        USkeletalMeshComponent* Pelle = It->GetSkeletalMeshComponent();
        const int32* Indice = Identita.Find(*It);
        const int32 Agente = Indice ? *Indice : INDEX_NONE;
        Rileva(*It, Pelle, Pelle ? Pelle->GetSkeletalMeshAsset() : nullptr, Agente,
            Modo->Crowd.IsValidIndex(Agente) && Modo->Crowd[Agente].bDead, false);
    }
    Identita.Reset();
    for (TActorIterator<AGolaFoe> It(Mondo); It; ++It)
    {
        if (It->bRigged)
        {
            USkeletalMeshComponent* Pelle = It->GetMesh();
            Rileva(*It, Pelle, Pelle ? Pelle->GetSkeletalMeshAsset() : nullptr, INDEX_NONE, It->bDead, true);
        }
        else
        {
            UStaticMeshComponent* Base = It->Body;
            Rileva(*It, Base, Base ? Base->GetStaticMesh() : nullptr, INDEX_NONE, It->bDead, true);
        }
    }
    for (auto It = Storico.CreateIterator(); It; ++It)
    {
        if (It.Value().Frame == GFrameCounter) continue;
        if (It.Value().bVisibile)
        {
            FCampione Assente = It.Value();
            Assente.bVisibile = false;
            Assente.Modello = NAME_None;
            Assente.Agente = INDEX_NONE;
            Segnala(It.Key().Get(), It.Value(), Assente, TEXT("distrutto"));
        }
        It.RemoveCurrent();
    }
    UltimoFrame = GFrameCounter;
    UltimaCamera = Camera;
    UltimoAngolo = Angolo;
    return Sospetti;
}
