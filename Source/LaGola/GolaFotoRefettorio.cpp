#include "GolaFotoRefettorio.h"

#if !UE_BUILD_SHIPPING
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Components/StaticMeshComponent.h"
#include "ContentStreaming.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif

int32 GolaFotoRefettorioPiano()
{
    const TCHAR* Riga = FCommandLine::Get();
    if (!FParse::Param(Riga, TEXT("foto")) || !FParse::Param(Riga, TEXT("fotorefettorio"))) return 0;
    int32 Piano = 5;
    FParse::Value(Riga, TEXT("fotopiano="), Piano);
    return Piano >= 1 && Piano <= 10 ? Piano : -1;
}

namespace GolaMensaFoto
{
    struct FSerie
    {
        TWeakObjectPtr<AGolaCharacter> Giocatore;
        TWeakObjectPtr<AActor> Soggetto;
        FString Id, Nome;
        double Inizio = 0., Stabile = -1.;
        uint64 Ultimo = 0;
        int32 Frame = 0;
    };

    // Nessun arredo o personaggio spostato per far stare la camera.
    static bool Libera(UWorld* W, AActor* A, bool bCamino, const FVector& Occhi)
    {
        const FTransform T = A->GetActorTransform();
        const double Lato = bCamino ? 144. : 210.;
        const double Fronte = bCamino ? -31. : 0.;
        const double Altezza = bCamino ? 148. : 85.;
        FCollisionQueryParams Param(SCENE_QUERY_STAT(GolaMensaVista),false,A);
        const FCollisionShape Lente = FCollisionShape::MakeSphere(9.f);
        for (const FVector& Q : {FVector(0.,Fronte,Altezza), FVector(-Lato,Fronte,Altezza),
                                  FVector(Lato,Fronte,Altezza), FVector(0.,Fronte,bCamino?285.:116.),
                                  FVector(0.,Fronte,bCamino?30.:50.)})
        {
            if (W->SweepTestByChannel(Occhi,T.TransformPosition(Q),FQuat::Identity,
                                      ECC_Visibility,Lente,Param)) return false;
        }
        return true;
    }

    static AActor* Inquadra(AGolaCharacter* P, AGolaGameMode* GM, APlayerController* PC, bool bCamino)
    {
        UWorld* W = GM->GetWorld();
        const UCharacterMovementComponent* Passo = P->GetCharacterMovement();
        if (!W || !Passo) return nullptr;
        const FName Tag(bCamino ? TEXT("GolaCaminoSpento") : TEXT("GolaMensa"));
        const FName Mesh(bCamino ? TEXT("SM_RefettorioCamino") : TEXT("SM_RefettorioMensa"));
        const double Tavola[] = {-34.,-22.,-12.,0.,18.,32.};
        const double Parete[] = {-12.,0.,12.,-21.,21.,-6.};
        const double Distanze[] = {596.,630.,680.};
        for (int32 I=0; I<6; ++I)
        for (const double D : Distanze)
        for (AActor* A : GM->FloorActors)
        {
            if (!IsValid(A) || !A->ActorHasTag(Tag) || A->IsHidden()) continue;
            const UStaticMeshComponent* Vista = Cast<UStaticMeshComponent>(A->GetRootComponent());
            if (!Vista || !Vista->IsRegistered() || !Vista->IsVisible() || !Vista->GetStaticMesh() ||
                Vista->GetStaticMesh()->GetFName()!=Mesh) continue;
            const FTransform T = A->GetActorTransform();
            const double R = FMath::DegreesToRadians(bCamino ? Parete[I] : Tavola[I]);
            FVector Piedi = T.TransformPosition(FVector(D*FMath::Sin(R),-D*FMath::Cos(R),0.));
            if (!GM->IsWalkableWorld(Piedi)) continue;
            const FIntPoint Cella(FMath::RoundToInt32(Piedi.X/GM->Tile)+GM->MapN/2,
                                  FMath::RoundToInt32(Piedi.Y/GM->Tile)+GM->MapN/2);
            if (GM->IsVoid(Cella) || GM->IsNicchia(Cella)) continue;
            Piedi.Z = GolaRilievoQuota(float(Piedi.X),float(Piedi.Y));
            FHitResult Suolo;
            const FVector Sonda(0.,0.,70.);
            if (!W->LineTraceSingleByChannel(Suolo,Piedi+Sonda,Piedi-Sonda,ECC_Pawn) ||
                !Suolo.IsValidBlockingHit() || !Passo->IsWalkable(Suolo) ||
                FMath::Abs(Suolo.ImpactPoint.Z-Piedi.Z)>25.) continue;
            const FVector Occhi = Suolo.ImpactPoint+FVector(0.,0.,170.);
            if (W->OverlapBlockingTestByChannel(Suolo.ImpactPoint+FVector(0.,0.,96.),FQuat::Identity,
                    ECC_Pawn,FCollisionShape::MakeCapsule(38.f,90.f)) ||
                !Libera(W,A,bCamino,Occhi)) continue;
            const FVector Bersaglio = T.TransformPosition(bCamino ? FVector(0.,-27.,161.) : FVector(0.,0.,85.));
            const FRotator Direzione = (Bersaglio-Occhi).Rotation();
            if (!IsValid(P->PhotoCam))
                P->PhotoCam = W->SpawnActor<ACameraActor>(Occhi,Direzione);
            if (!IsValid(P->PhotoCam) || !P->PhotoCam->GetCameraComponent()) return nullptr;
            P->PhotoCam->GetCameraComponent()->SetFieldOfView(72.f);
            P->PhotoCam->SetActorLocationAndRotation(Occhi,Direzione);
            PC->SetViewTarget(P->PhotoCam);
            UE_LOG(LogTemp,Display,TEXT("[FOTO_MENSA] oggetto=%s attore=%s occhi=%s mira=%s distanza=%.1f"),
                *Mesh.ToString(),*A->GetName(),*Occhi.ToCompactString(),*Bersaglio.ToCompactString(),D);
            return A;
        }
        return nullptr;
    }

    // Verifica il campo effettivo del fotogramma, anche con schermi non 16:9.
    static bool Margini(APlayerController* PC, AActor* A)
    {
        const UStaticMeshComponent* Vista = Cast<UStaticMeshComponent>(A->GetRootComponent());
        if (!Vista || !Vista->GetStaticMesh() || A->IsHidden() || !Vista->IsVisible()) return false;
        int32 L=0, H=0;
        PC->GetViewportSize(L,H);
        if (L<=0 || H<=0) return false;
        const FBox B = Vista->GetStaticMesh()->GetBoundingBox();
        if (!B.IsValid) return false;
        const FTransform T = Vista->GetComponentTransform();
        FBox2D Pixel(ForceInit);
        for (int32 K=0; K<8; ++K)
        {
            const FVector Q((K&1)?B.Max.X:B.Min.X,(K&2)?B.Max.Y:B.Min.Y,(K&4)?B.Max.Z:B.Min.Z);
            FVector2D V;
            if (!PC->ProjectWorldLocationToScreen(T.TransformPosition(Q),V) || V.ContainsNaN() ||
                V.X<.04*L || V.X>.96*L || V.Y<.04*H || V.Y>.96*H) return false;
            Pixel+=V;
        }
        return Pixel.GetSize().X>.28*L && Pixel.GetSize().Y>.21*H;
    }
}

bool GolaFotoRefettorio(AGolaCharacter* P, AGolaGameMode* GM, APlayerController* PC,
                        TFunctionRef<void(const TCHAR*)> Scatta)
{
    using namespace GolaMensaFoto;
    const int32 Piano = GolaFotoRefettorioPiano();
    if (Piano==0) return false;
    if (!IsValid(P) || !IsValid(PC)) return true;
    static FSerie Serie;
    const double Ora = FPlatformTime::Seconds();
    auto Fine = [&](bool bOk,const TCHAR* Motivo)
    {
        UE_LOG(LogTemp,Display,TEXT("[FOTO_MENSA] id=%s passo=%d esito=%s motivo=%s"),
               *Serie.Id,P->PhotoStep,bOk?TEXT("DUE_FILE"):TEXT("KO"),Motivo);
        P->PhotoStep = -1;
        Serie = FSerie{};
        PC->ConsoleCommand(TEXT("quit"));
        return true;
    };
    if (!IsValid(GM) || Piano<1) return Fine(false,TEXT("piano_non_valido"));
    if (P->PhotoStep==0)
    {
        Serie = FSerie{};
        Serie.Giocatore = P;
        Serie.Id = FGuid::NewGuid().ToString(EGuidFormats::Digits);
        if (P->UIState==2) P->CloseCreator(true);
        else if (P->UIState!=3) P->StartPlay();
        GM->CloseMenu();
        GM->EnterFloor(Piano);
        P->PhotoStep=1;
        P->PhotoT=0.f;
        Serie.Inizio=FPlatformTime::Seconds();
        UE_LOG(LogTemp,Display,TEXT("[FOTO_MENSA] id=%s piano=%d assistita=1"),*Serie.Id,Piano);
        return true;
    }
    if (Serie.Giocatore.Get()!=P || GM->CurrentFloor!=Piano || P->PhotoStep<1 || P->PhotoStep>4)
        return Fine(false,TEXT("stato_inatteso"));
    const bool bCamino = P->PhotoStep>=3;
    if ((P->PhotoStep%2)==0)
    {
        const FString File = FPaths::ProjectSavedDir()/TEXT("Foto")/(Serie.Nome+TEXT(".png"));
        if (Ora-Serie.Inizio>20.) return Fine(false,TEXT("scrittura_non_confermata"));
        if (Ora-Serie.Inizio<.7 || FScreenshotRequest::IsScreenshotRequested() ||
            IFileManager::Get().FileSize(*File)<128) return true;
        if (bCamino) return Fine(true,TEXT("verificare_immagini"));
        Serie.Inizio=Ora;
        Serie.Soggetto.Reset();
        Serie.Stabile=-1.;
        Serie.Frame=0;
        ++P->PhotoStep;
        P->PhotoT=0.f;
        return true;
    }

    if (!Serie.Soggetto.IsValid())
    {
        if (Ora-Serie.Inizio<.75) return true;
        Serie.Soggetto = Inquadra(P,GM,PC,bCamino);
        if (!Serie.Soggetto.IsValid()) return Fine(false,bCamino?TEXT("camino_non_visibile"):TEXT("mensa_non_visibile"));
        Serie.Inizio=Ora;
        Serie.Stabile=-1.;
        Serie.Frame=0;
        return true;
    }
    if (!IsValid(P->PhotoCam) || PC->GetViewTarget()!=P->PhotoCam)
        return Fine(false,TEXT("camera_cambiata"));
    int32 Compilazioni = 0;
#if WITH_EDITOR
    Compilazioni=FAssetCompilingManager::Get().GetNumRemainingAssets();
#endif
    const int32 Richieste=IStreamingManager::Get().GetNumWantingResources();
    const double Attesa=Ora-Serie.Inizio;
    if (Attesa>=120.)
    {
        UE_LOG(LogTemp,Warning,TEXT("[FOTO_MENSA] compilazioni=%d richieste=%d stabili=%d"),
               Compilazioni,Richieste,Serie.Frame);
        return Fine(false,TEXT("attesa_scaduta"));
    }
    if (Compilazioni || Richieste || GM->FadeNeroT>0.f || FScreenshotRequest::IsScreenshotRequested() ||
        Serie.Ultimo+1<GFrameCounter)
    {
        Serie.Stabile=-1.;
        Serie.Frame=0;
    }
    else if (Serie.Ultimo!=GFrameCounter)
    {
        if (Serie.Stabile<0.) Serie.Stabile=Ora;
        ++Serie.Frame;
    }
    Serie.Ultimo=GFrameCounter;
    if (Attesa<5. || Serie.Frame<30 || Serie.Stabile<0. || Ora-Serie.Stabile<1.5) return true;
    if (!Margini(PC,Serie.Soggetto.Get())) return Fine(false,TEXT("oggetto_tagliato"));
    if (!Libera(GM->GetWorld(),Serie.Soggetto.Get(),bCamino,P->PhotoCam->GetActorLocation()))
        return Fine(false,TEXT("vista_coperta"));
    Serie.Nome=FString::Printf(TEXT("refettorio_%s_%s"),*Serie.Id,bCamino?TEXT("02_Camino"):TEXT("01_Mensa"));
    UE_LOG(LogTemp,Display,TEXT("[FOTO_MENSA] id=%s scatto=%s attesa=%.2f stabile=%.2f frame=%d compilazioni=%d richieste=%d"),
        *Serie.Id,*Serie.Nome,Attesa,Ora-Serie.Stabile,Serie.Frame,Compilazioni,Richieste);
    Scatta(*Serie.Nome);
    ++P->PhotoStep;
    P->PhotoT=0.f;
    Serie.Inizio=Ora;
    return true;
}
#endif
