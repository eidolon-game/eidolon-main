// Varn, la montagna addormentata. GolaFinale conserva tempi, danni e scelte.
// L'intero scheletro è sostituibile, senza aggiungere dipendenze al GameMode.
#include "GolaGameMode.h"
#include "Camera/CameraActor.h"
#include "CollisionQueryParams.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Components/MeshComponent.h"
#include "MaterialShared.h"
#include "Materials/MaterialRenderProxy.h"
#include "RHIGlobals.h"
#include "RenderingThread.h"
#include "Misc/App.h"
#include <atomic>
#include "GolaVarnAttesa.inl"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Materials/MaterialInstance.h"
#include "Misc/PackageName.h"
#include "TimerManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Math/RotationMatrix.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "GolaVarnPosa.inl"

extern UStaticMesh* GolaNuovoModello(const TCHAR* Gruppo, const TCHAR* Nome);
extern float GolaTerrenoAltezza(float X, float Y);
bool GolaVarnPosa(AGolaGameMode* GM, const FVector& Base);
void GolaVarnFine(AGolaGameMode* GM);

namespace GolaVarn
{
    // Quote estreme espresse in metri. Controlliamo anche assi e perni,
    // perché un'importazione con origine ricentrata separerebbe gli arti.
    struct FModule
    {
        const TCHAR* Name;
        V Low, High;
    };
    static constexpr FModule Modules[] =
    {
        {TEXT("VarnBusto"), {-41.29,-26.31,-21.}, {42.38,26.16,97.}},
        {TEXT("VarnTesta"), {-22.53,-23.33,-2.}, {22.41,18.16,46.57}},
        {TEXT("VarnMandibola"), {-14.85,-20.20,-16.48}, {14.88,2.13,2.81}},
        {TEXT("VarnCostola"), {-10.25,-3.45,-3.62}, {18.2,37.08,10.33}},
        {TEXT("VarnOmeroS"), {-14.01,-60.84,-11.93}, {12.04,7.,15.01}},
        {TEXT("VarnAvambraccioS"), {-11.75,-64.32,-8.84}, {11.81,4.15,14.4}},
        {TEXT("VarnManoS"), {-10.22,-33.85,-7.62}, {16.86,3.,5.44}},
        {TEXT("VarnOmeroD"), {-11.68,-60.84,-11.94}, {14.07,7.,15.03}},
        {TEXT("VarnAvambraccioD"), {-11.75,-64.32,-8.84}, {11.8,4.15,14.25}},
        {TEXT("VarnManoD"), {-10.19,-17.15,-5.61}, {10.75,3.,5.44}},
        {TEXT("VarnDitaD"), {-11.67,-19.85,-5.73}, {11.64,1.20,2.26}},
        {TEXT("VarnPolliceD"), {-10.45,-15.32,-6.50}, {1.66,3.94,3.35}},
        {TEXT("VarnAbel"), {-2.82,-1.68,-4.40}, {3.94,3.86,2.18}},
        {TEXT("VarnPugnali"), {-.76,-.84,-.28}, {.76,.52,.06}}
    };
    static_assert(UE_ARRAY_COUNT(Modules) == Parts);

    // Solo un intero transita dal rendering al gioco. Nessun accesso
    // agli attori o alla stanza quando la richiesta è sul filo di disegno.
    struct FDrawCheck
    {
        std::atomic<int32> Missing{-1};
    };

    struct FPreVision
    {
        AttesaIngresso Clock;
        TArray<TWeakObjectPtr<UMeshComponent>> Skyline;
        TSharedPtr<FDrawCheck, ESPMode::ThreadSafe> PendingDraw;
        Shot Opening{};
        int32 LastModels = -1;
        int32 LastMaterials = -1;
        int32 LastRender = -1;
        int32 Checks = 0;
        int32 Count = 0;
    };

    struct FScene
    {
        TWeakObjectPtr<AGolaGameMode> Owner;
        TWeakObjectPtr<ACameraActor> Lens;
        TWeakObjectPtr<AActor> Before;
        Beats Timeline{};
        Terrain Height{};
        int32 LastCheck = -1;
        FPreVision Prep;
    };

    static TArray<FScene> Sessions;
    static FVector UEVec(V Q) { return FVector(Q.x, Q.y, Q.z); }
    static FQuat UERotation(const Frame& F)
    {
        return FRotationMatrix::MakeFromXY(UEVec(F.i), UEVec(F.j)).ToQuat();
    }

    static bool Ready(UStaticMesh* Mesh, const FModule& Module)
    {
        if (!IsValid(Mesh) || Mesh->GetStaticMaterials().IsEmpty()) return false;
        const FBox Bounds = Mesh->GetBoundingBox();
        if (!Bounds.IsValid || !Bounds.Min.Equals(UEVec(Module.Low)*100., 2.) ||
            !Bounds.Max.Equals(UEVec(Module.High)*100., 2.)) return false;
        for (const FStaticMaterial& Entry : Mesh->GetStaticMaterials())
            if (!Entry.MaterialInterface) return false;
        return true;
    }

    static FScene* Find(const AGolaGameMode* GM)
    {
        return Sessions.FindByPredicate([GM](const FScene& S) { return S.Owner.Get() == GM; });
    }

    // La sola proprietà forte della richiesta è nel timer del mondo.
    // Chiudere il finale o perdere il GameMode la rilascia, anche se il
    // giocatore abbandona prima del gigante. Niente puntatori di gioco statici.
    struct FStream
    {
        TSharedPtr<FStreamableHandle> Request;
        FTimerHandle Timer;
        TWeakObjectPtr<AGolaGameMode> Owner;
        int32 Pending = -1;
        int32 Loaded = -1;
        int32 Missing = 0;
    };

    static TArray<TWeakPtr<FStream>> PendingScenes;

    static bool Busy(UMaterialInterface* Material)
    {
#if WITH_EDITOR
        for (int32 Level=0; Level<16 && IsValid(Material); ++Level)
        {
            if (Material->IsCompiling()) return true;
            const UMaterialInstance* Instance = Cast<UMaterialInstance>(Material);
            Material = Instance ? Instance->Parent.Get() : nullptr;
        }
#endif
        return false;
    }

    // Si controllano le forme realmente esposte, comprese le sostituzioni
    // applicate al componente. L'avanzamento della richiesta asincrona da solo
    // non dice se il motore sta ancora disegnando il materiale di riserva.
    static void GatherBackdrop(AGolaGameMode* GM, FPreVision& Prep)
    {
        const FName Ground(TEXT("Terreno"));
        for (AActor* A : GM->FloorActors)
        {
            if (!IsValid(A) || A->IsHidden()) continue;
            UMeshComponent* Front = Cast<UMeshComponent>(A->GetRootComponent());
            if (!IsValid(Front) || !Front->IsVisible()) continue;
            if (Front->GetFName() == Ground)
                Prep.Skyline.Add(Front);
            else if (A->ActorHasTag(TEXT("GolaEsternoCenere")))
            {
                const FVector Delta = A->GetActorLocation() - GM->GolaVoragine;
                if (FMath::Abs(Delta.X) <= 9700. && Delta.Y >= -19500. && Delta.Y <= -4200.)
                    Prep.Skyline.Add(Front);
            }
        }
    }

    static void DispatchDrawCheck(FPreVision& Prep, ERHIFeatureLevel::Type Feature,
                                  TArray<const FMaterialRenderProxy*>&& Proxies)
    {
        // I proxy sono consegnati subito alla stessa coda che ne gestisce
        // il rilascio. Il risultato rimane valido anche uscendo dalla scena.
        auto Reply = MakeShared<FDrawCheck, ESPMode::ThreadSafe>();
        Prep.PendingDraw = Reply;
        ENQUEUE_RENDER_COMMAND(GolaVarnVerificaMateriali)(
            [Reply, Feature, Batch = MoveTemp(Proxies)](FRHICommandListImmediate&)
            {
                int32 Missing = 0;
                for (const FMaterialRenderProxy* Proxy : Batch)
                {
                    const FMaterial* Actual = Proxy->GetMaterialNoFallback(Feature);
                    const FMaterialShaderMap* Map = Actual ? Actual->GetRenderingThreadShaderMap() : nullptr;
                    if (!Map || !Actual->IsRenderingThreadShaderMapComplete() ||
                        !Map->IsCompilationFinalized() || !Map->CompiledSuccessfully() ||
                        !Map->IsValidForRendering())
                        ++Missing;
                }
                Reply->Missing.store(Missing, std::memory_order_release);
            });
    }

    static void Sample(AGolaGameMode* GM, FPreVision& Prep)
    {
        TArray<const FMaterialRenderProxy*> Proxies;
        TSet<UMaterialInterface*> Seen;
        int32 Models = 0, Materials = 0;
        FName First;
        const ERHIFeatureLevel::Type Feature = GM->GetWorld()->GetFeatureLevel();
        const EShaderPlatform Platform = GetFeatureLevelShaderPlatform(Feature);
        auto Inspect = [&](UMeshComponent* Shape)
        {
            if (!IsValid(Shape) || !Shape->IsRegistered()) { ++Models; return; }
            if (const UStaticMeshComponent* Part = Cast<UStaticMeshComponent>(Shape))
            {
                const UStaticMesh* Mesh = Part->GetStaticMesh();
                if (!IsValid(Mesh) || Mesh->IsCompiling()) { ++Models; return; }
            }
            const int32 Slots = Shape->GetNumMaterials();
            if (Slots <= 0) { ++Models; return; }
            for (int32 Slot = 0; Slot < Slots; ++Slot)
            {
                UMaterialInterface* Mat = Shape->GetMaterial(Slot);
                if (!IsValid(Mat)) { ++Materials; continue; }
                if (Seen.Contains(Mat)) continue;
                Seen.Add(Mat);
                if (Busy(Mat) || !Mat->IsComplete())
                {
                    if (First.IsNone()) First = Mat->GetFName();
                    ++Materials;
                    continue;
                }
                const FMaterialResource* Res = Mat->GetMaterialResource(Platform);
                const FMaterialShaderMap* Map = Res ? Res->GetGameThreadShaderMap() : nullptr;
                if (!Map || !Res->IsGameThreadShaderMapComplete() ||
                    !Map->IsCompilationFinalized() || !Map->CompiledSuccessfully() ||
                    !Map->IsValidForRendering())
                {
                    if (First.IsNone()) First = Mat->GetFName();
                    ++Materials;
                    continue;
                }
                const FMaterialRenderProxy* Proxy = Mat->GetRenderProxy();
                if (Proxy) Proxies.AddUnique(Proxy);
                else ++Materials;
            }
        };
        for (const TWeakObjectPtr<AActor>& Ref : GM->FinGigante)
        {
            AActor* A = Ref.Get();
            Inspect(A ? Cast<UMeshComponent>(A->GetRootComponent()) : nullptr);
        }
        for (const TWeakObjectPtr<UMeshComponent>& Ref : Prep.Skyline)
            if (UMeshComponent* Shape = Ref.Get())
                if (Shape->IsRegistered() && Shape->IsVisible()) Inspect(Shape);

        ++Prep.Checks;
        Prep.Count = Seen.Num();
        if (Prep.LastModels != Models || Prep.LastMaterials != Materials)
        {
            UE_LOG(LogTemp, Display, TEXT("[VARN_ATTESA] t=%.3f modelli=%d materiali=%d unici=%d sfondo=%d primo=%s"),
                Prep.Clock.Trascorso, Models, Materials, Prep.Count, Prep.Skyline.Num(), *First.ToString());
            Prep.LastModels = Models;
            Prep.LastMaterials = Materials;
        }
        if (Models || Materials || Proxies.IsEmpty())
        {
            Prep.Clock.Registra(false);
            return;
        }
        DispatchDrawCheck(Prep, Feature, MoveTemp(Proxies));
    }

    static void CheckStream(const TSharedPtr<FStream>& Stream, int32 Phase, bool bForce)
    {
        if (!Stream || !Stream->Request || !Stream->Request->HasLoadCompleted()) return;
        if (!bForce && Stream->Pending == 0) return;
        TArray<UStaticMesh*> Loaded;
        Stream->Request->GetLoadedAssets(Loaded);
        int32 Count = 0, Waiting = 0;
        for (UStaticMesh* Mesh : Loaded)
        {
            if (!IsValid(Mesh)) continue;
            ++Count;
            if (Mesh->IsCompiling()) { ++Waiting; continue; }
            for (const FStaticMaterial& Entry : Mesh->GetStaticMaterials())
                if (Busy(Entry.MaterialInterface.Get())) { ++Waiting; break; }
        }
        if (bForce || Stream->Pending != Waiting || Stream->Loaded != Count)
            UE_LOG(LogTemp, Display, TEXT("[VARN_MAT] fase=%d caricati=%d assenti=%d in_preparazione=%d"),
                Phase,Count,Stream->Missing+Loaded.Num()-Count,Waiting);
        Stream->Loaded = Count;
        Stream->Pending = Waiting;
    }

    static TSharedPtr<FStream> FindStream(AGolaGameMode* GM)
    {
        PendingScenes.RemoveAll([](const TWeakPtr<FStream>& Ref){ return !Ref.IsValid(); });
        for (const TWeakPtr<FStream>& Ref : PendingScenes)
            if (TSharedPtr<FStream> Batch = Ref.Pin())
                if (Batch->Owner.Get() == GM) return Batch;
        return {};
    }

    // Solo una lettura all'emersione. Le collisioni dei negozi sono più
    // basse dei colmi dei tetti. Qui servono i vertici della parte visibile.
    static double Roofs(AGolaGameMode* GM, double Plaza)
    {
        const FVector Origin = GM->GolaVoragine;
        double Roof = Plaza;
        for (AActor* House : GM->FloorActors)
        {
            if (!IsValid(House) || House->IsHidden() || !House->ActorHasTag(TEXT("GolaEsternoCenere"))) continue;
            const UStaticMeshComponent* Front = Cast<UStaticMeshComponent>(House->GetRootComponent());
            const UStaticMesh* Mesh = Front ? Front->GetStaticMesh() : nullptr;
            if (!IsValid(Mesh) || !Front->IsVisible()) continue;
            const FBox B = Mesh->GetBoundingBox().TransformBy(Front->GetComponentTransform());
            if (!B.IsValid || B.Max.X < Origin.X-450. || B.Min.X > Origin.X+3100. ||
                B.Max.Y < Origin.Y-11950. || B.Min.Y > Origin.Y-7700.) continue;
            Roof = FMath::Max(Roof,(B.Max.Z-Origin.Z)*.01+1.75);
        }
        UE_LOG(LogTemp, Display, TEXT("[VARN_PRESA] piazza_m=%.2f appoggio_m=%.2f"),Plaza,Roof);
        return Roof;
    }

    static void CheckHand(AGolaGameMode* GM, FScene& Scene, const Pose& P)
    {
        const int32 Beat = Scene.Timeline.last;
        if ((Beat != 0 && Beat != 3) || Scene.LastCheck == Beat || !Scene.Lens.IsValid() ||
            Scene.Timeline.Age(Beat,GM->FinT) < .31) return;
        Scene.LastCheck = Beat;
        const FVector Start = GM->GolaVoragine + UEVec(P.shot.from)*100.;
        const V Aim[] = {P.part[HandR].Point({0.,-7.,0.}),
            P.part[Knuckles].Point({-6.,-9.,-.5}), P.part[Knuckles].Point({6.,-9.,-.5}),
            P.part[Knuckles].Point({0.,-15.,-2.}), P.part[Thumb].Point({-6.,-7.,-1.})};
        int32 Clear = 0;
        FString Obstacle = TEXT("-");
        FCollisionQueryParams Filter(SCENE_QUERY_STAT(GolaVarnPresa),false,Scene.Lens.Get());
        for (const V Target : Aim)
        {
            FHitResult Hit;
            if (GM->GetWorld()->LineTraceSingleByChannel(Hit,Start,GM->GolaVoragine+UEVec(Target)*100.,ECC_Visibility,Filter))
                Obstacle = GetNameSafe(Hit.GetActor());
            else ++Clear;
        }
        UE_LOG(LogTemp, Display, TEXT("[VARN_PRESA] gesto=%d t=%.3f liberi=%d/5 ostacolo=%s camera=%s"),
            Beat,GM->FinT,Clear,*Obstacle,*Start.ToCompactString());
    }

    static void FrameCamera(AGolaGameMode* GM, FScene& Scene, const Shot& Original)
    {
        ACameraActor* Lens = Scene.Lens.Get();
        if (!Lens) return;
        // Se occorre tempo, la vista scorre piano sopra i tetti finché la
        // montagna è ancora nel pozzo. Rientra sull'asse prima dell'emersione.
        Shot View = Original;
        const double Delay = Scene.Prep.Clock.Trascorso;
        const double Slide = Ease(.68, 3.8, Delay) * (1.-Ease(0., 1.32, GM->FinT));
        if (Slide > 0.)
        {
            View.from = View.from + V{5.*std::sin(Delay*.36), -2.6, 4.6}*Slide;
            View.to = View.to + V{1.7*std::sin(.36*Delay), 0., 16.+.8*std::sin(Delay*.53)}*Slide;
        }
        const FRotator Rotation = (UEVec(View.to)-UEVec(View.from)).Rotation();
        Lens->SetActorLocationAndRotation(GM->GolaVoragine + UEVec(View.from)*100., Rotation);
        double Angle = View.fov;
        if (Scene.Timeline.last == 3 || Scene.Timeline.last == 0)
        {
            // Conserva l'ampiezza verticale della presa anche in formato panoramico.
            int32 W = 0, H = 0;
            if (const APlayerController* LocalPC = UGameplayStatics::GetPlayerController(GM,0))
                LocalPC->GetViewportSize(W,H);
            if (H > 0 && W*9 > H*16)
                Angle = 2.*FMath::RadiansToDegrees(std::atan(std::tan(FMath::DegreesToRadians(Angle*.5))*W*9./(H*16.)));
        }
        Lens->GetCameraComponent()->SetFieldOfView(static_cast<float>(Angle));
    }
}

namespace GVarn = GolaVarn;

// Il GameMode consulta la regia prima del primo incremento di FinT, sia
// entrando da Soglia sia riprendendo dal salvataggio dei gesti.
bool GolaVarnPronto(AGolaGameMode* GM, float Dt)
{
    if (!IsValid(GM) || GM->FinFase != 3 || GM->FinT != 0.f || GM->FinPasso != 0 ||
        GM->FinGigante.Num() != GVarn::Parts || !GM->GetWorld() || !FApp::CanEverRender() || GUsingNullRHI)
        return true;
    GVarn::FScene* Scene = GVarn::Find(GM);
    if (!Scene) return true;
    GVarn::FPreVision& Prep = Scene->Prep;
    if (Prep.Clock.Via) return true;
    if (Prep.Clock.Avanza(Dt))
    {
        UE_LOG(LogTemp, Warning, TEXT("[VARN_ATTESA] esito=limite t=%.3f modelli=%d materiali=%d disegno=%d campioni=%d"),
            Prep.Clock.Trascorso, Prep.LastModels, Prep.LastMaterials, Prep.LastRender, Prep.Checks);
        Prep.PendingDraw.Reset();
        return true;
    }
    if (Prep.Clock.Trascorso > .68) GVarn::FrameCamera(GM, *Scene, Prep.Opening);
    if (Prep.PendingDraw)
    {
        const int32 Missing = Prep.PendingDraw->Missing.load(std::memory_order_acquire);
        if (Missing < 0) return false;
        Prep.PendingDraw.Reset();
        if (Prep.LastRender != Missing)
        {
            UE_LOG(LogTemp, Display, TEXT("[VARN_ATTESA] t=%.3f disegno=%d"), Prep.Clock.Trascorso, Missing);
            Prep.LastRender = Missing;
        }
        if (Prep.Clock.Registra(Missing == 0))
        {
            UE_LOG(LogTemp, Display, TEXT("[VARN_ATTESA] esito=pronto t=%.3f conferme=%d unici=%d campioni=%d"),
                Prep.Clock.Trascorso, Prep.Clock.Conferme, Prep.Count, Prep.Checks);
            return true;
        }
    }
    if (Prep.Clock.DaControllare()) GVarn::Sample(GM, Prep);
    return false;
}

// Richiesta anticipata solo al Fondo. Nessun caricamento in più durante la
// partita ordinaria. Il montaggio conserva il ripiego in assenza dei modelli.
void GolaVarnPrepara(AGolaGameMode* GM)
{
    if (!IsValid(GM) || !GM->GetWorld() || GM->FinFase < 1 || GM->FinFase > 3 ||
        !UAssetManager::IsInitialized() || GVarn::FindStream(GM)) return;
    FStreamableAsyncLoadParams Params;
    TSharedPtr<GVarn::FStream> Stream = MakeShared<GVarn::FStream>();
    Stream->Owner = GM;
    auto Reserve = [&](const TCHAR* Name)
    {
        const FString Package = FString::Printf(TEXT("/Game/Eidolon/Oggetti/%s/SM_%s"),Name,Name);
        if (!FPackageName::DoesPackageExist(Package)) { ++Stream->Missing; return; }
        Params.TargetsToStream.Emplace(Package+TEXT(".SM_")+Name);
    };
    // La ripresa diretta dei gesti sta già aprendo i pezzi del corpo.
    if (GM->FinFase < 3)
        for (const GVarn::FModule& Module : GVarn::Modules) Reserve(Module.Name);
    for (const TCHAR* Name : {TEXT("VarnCatino"),TEXT("VarnArteria"),TEXT("VarnAfflusso"),
                              TEXT("VarnCuore"),TEXT("VarnTizzone")}) Reserve(Name);
    const int32 Count = Params.TargetsToStream.Num();
    if (!Count) return;
    Stream->Request = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Params),TEXT("VarnAlFondo"));
    if (!Stream->Request) return;
    GVarn::PendingScenes.Add(Stream);
    FTimerDelegate Life = FTimerDelegate::CreateWeakLambda(GM,[GM,Stream]()
    {
        if (GM->FinFase >= 1 && GM->FinFase <= 3)
        {
            GVarn::CheckStream(Stream,GM->FinFase,false);
            return;
        }
        // La camera del cuore possiede ormai i propri modelli, oppure
        // il giocatore ha interrotto lo scontro. Libera anche la richiesta.
        FTimerHandle Token = Stream->Timer;
        UE_LOG(LogTemp, Display, TEXT("[VARN_MAT] rilascio fase=%d"),GM->FinFase);
        GM->GetWorldTimerManager().ClearTimer(Token);
    });
    GM->GetWorldTimerManager().SetTimer(Stream->Timer,Life,.5f,true);
    UE_LOG(LogTemp, Display, TEXT("[VARN_MAT] anticipo fase=%d richiesti=%d assenti=%d"),
        GM->FinFase,Count,Stream->Missing);
}

bool GolaVarnCrea(AGolaGameMode* GM, const FVector& Base)
{
    if (!GM || !GM->GetWorld() || GM->FinGigante.Num() || GM->FinGiganteOff.Num()) return false;
    GolaVarnFine(GM);
    if (TSharedPtr<GVarn::FStream> Pre = GVarn::FindStream(GM))
        GVarn::CheckStream(Pre,GM->FinFase,true);
    else GolaVarnPrepara(GM);
    GVarn::Sessions.RemoveAll([](const GVarn::FScene& Old) { return !Old.Owner.IsValid(); });
    UStaticMesh* Meshes[GVarn::Parts]{};
    for (int32 N = 0; N < GVarn::Parts; ++N)
    {
        const GVarn::FModule& Module = GVarn::Modules[N];
        Meshes[N] = GolaNuovoModello(TEXT("Oggetti"), Module.Name);
        if (!GVarn::Ready(Meshes[N], Module))
        {
            UE_LOG(LogTemp, Warning, TEXT("[VARN] Ripiego integrale, verificare %s, materiali e origine"), Module.Name);
            return false;
        }
    }

    FActorSpawnParameters Options;
    Options.Owner = GM;
    Options.ObjectFlags |= RF_Transient;
    Options.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    AStaticMeshActor* Pieces[GVarn::Parts]{};
    for (int32 N = 0; N < GVarn::Parts; ++N)
    {
        AStaticMeshActor* Piece = GM->GetWorld()->SpawnActor<AStaticMeshActor>(Base, FRotator::ZeroRotator, Options);
        Pieces[N] = Piece;
        UStaticMeshComponent* Shape = Piece ? Piece->GetStaticMeshComponent() : nullptr;
        if (Shape)
        {
            Shape->SetMobility(EComponentMobility::Movable);
            Shape->SetCanEverAffectNavigation(false);
            Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Shape->SetGenerateOverlapEvents(false);
            Shape->bNeverDistanceCull = true;
            Shape->SetCastShadow(N != GVarn::Blades);
        }
        if (!Shape || !Shape->SetStaticMesh(Meshes[N]))
        {
            for (AStaticMeshActor* OwnPiece : Pieces) if (OwnPiece) OwnPiece->Destroy();
            UE_LOG(LogTemp, Warning, TEXT("[VARN] Ripiego integrale, creazione fallita %s"), GVarn::Modules[N].Name);
            return false;
        }
    }

    GVarn::FScene& Scene = GVarn::Sessions.AddDefaulted_GetRef();
    Scene.Owner = GM;
    GVarn::GatherBackdrop(GM, Scene.Prep);
    Scene.Height.plaza = GolaTerrenoAltezza(1200.f, -2000.f)*.01;
    Scene.Height.roofs = GVarn::Roofs(GM,Scene.Height.plaza);
    Scene.Height.left = GolaTerrenoAltezza(-4900.f, 4700.f)*.01;
    for (AStaticMeshActor* Piece : Pieces)
    {
        GM->FloorActors.Add(Piece);
        GM->FinGigante.Add(Piece);
        GM->FinGiganteOff.Add(FVector::ZeroVector);
    }

    APlayerController* PC = UGameplayStatics::GetPlayerController(GM, 0);
    const bool bRegia = PC && PC->IsLocalController() && !FParse::Param(FCommandLine::Get(), TEXT("noregiavarn"));
    if (bRegia)
    {
        Scene.Before = PC->GetViewTarget();
        Scene.Lens = GM->GetWorld()->SpawnActor<ACameraActor>(Base, FRotator::ZeroRotator, Options);
        if (ACameraActor* Lens = Scene.Lens.Get()) Lens->GetCameraComponent()->bConstrainAspectRatio = false;
    }
    GolaVarnPosa(GM, Base);
    if (bRegia && Scene.Lens.IsValid()) PC->SetViewTargetWithBlend(Scene.Lens.Get(), .42f, VTBlend_Cubic);
    UE_LOG(LogTemp, Display, TEXT("[VARN] Pronto pezzi=%d regia=%d piazza=%.2f orlo=%.2f"),
           GM->FinGigante.Num(), Scene.Lens.IsValid()?1:0, Scene.Height.plaza, Scene.Height.left);
    return true;
}

bool GolaVarnPosa(AGolaGameMode* GM, const FVector& Base)
{
    if (!GM || GM->FinGigante.Num() != GVarn::Parts || GM->FinGiganteOff.Num() != GVarn::Parts) return false;
    GVarn::FScene* Scene = GVarn::Find(GM);
    if (!Scene) return false;
    const int Previous = Scene->Timeline.last;
    Scene->Timeline.Observe(GM->FinT, GM->QteOk, GM->QteN, GM->FinCadeT);
    const GVarn::Pose P = GVarn::Evaluate(GM->FinT, (Base.Z-GM->GolaVoragine.Z)*.01, Scene->Height, Scene->Timeline);
    for (int32 N = 0; N < GVarn::Parts; ++N)
    {
        AActor* Piece = GM->FinGigante[N].Get();
        if (!Piece) continue;
        const bool bHidden = (N == GVarn::Blades && !P.showBlades) || (N == GVarn::Rib && !P.showRib);
        if (Piece->IsHidden() != bHidden) Piece->SetActorHiddenInGame(bHidden);
        const FVector Location = GM->GolaVoragine + GVarn::UEVec(P.part[N].p)*100.;
        GM->FinGiganteOff[N] = Location-Base;
        if (!bHidden) Piece->SetActorLocationAndRotation(Location, GVarn::UERotation(P.part[N]));
    }
    if (GM->FinT == 0.f) Scene->Prep.Opening = P.shot;
    GVarn::FrameCamera(GM, *Scene, P.shot);
    GVarn::CheckHand(GM, *Scene, P);
    if (Scene->Timeline.last != Previous)
        UE_LOG(LogTemp, Display, TEXT("[VARN] Gesto=%d t=%.3f testa_m=%.2f polso_m=%.2f"),
               Scene->Timeline.last, GM->FinT, P.part[GVarn::Head].p.z, P.part[GVarn::HandR].p.z);
    return true;
}

void GolaVarnFine(AGolaGameMode* GM)
{
    if (!GM) return;
    GVarn::FScene* Scene = GVarn::Find(GM);
    if (!Scene) return;
    ACameraActor* Lens = Scene->Lens.Get();
    if (Lens)
    {
        APlayerController* PC = UGameplayStatics::GetPlayerController(GM, 0);
        const bool bInIngresso = PC && PC->PlayerCameraManager &&
            PC->PlayerCameraManager->PendingViewTarget.Target == Lens;
        if (PC && (PC->GetViewTarget() == Lens || bInIngresso))
        {
            AActor* ReturnTarget = Scene->Before.Get();
            if (!ReturnTarget) ReturnTarget = PC->GetPawn();
            if (ReturnTarget) PC->SetViewTarget(ReturnTarget);
        }
        Lens->Destroy();
    }
    GVarn::Sessions.RemoveAll([GM](const GVarn::FScene& S) { return S.Owner.Get() == GM; });
    UE_LOG(LogTemp, Display, TEXT("[VARN] Fine regia, controllo restituito"));
}
