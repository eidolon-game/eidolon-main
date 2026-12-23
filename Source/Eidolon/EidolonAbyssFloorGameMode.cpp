#include "EidolonAbyssFloorGameMode.h"
#if UE_BUILD_DEVELOPMENT
#include "Private/FirstDescentScene/FirstDescentSceneComponent.h"
#endif

#include "EidolonCampaignSubsystem.h"
#include "World/EidolonCampaignProbe.h"
#include "World/EidolonBrazierProbe.h"
#include "EidolonCharacter.h"
#include "Combat/EidolonCrawlerReview.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Engine/GameInstance.h"
#include "Components/StaticMeshComponent.h"
#include "Quest/EidolonDescentScene.h"
#include "Sound/SoundWave.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/TargetPoint.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Internationalization/Culture.h"
#include "Internationalization/Internationalization.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
#include "UObject/Package.h"

namespace
{
    const FName AbyssMap(TEXT("/Game/Eidolon/Maps/AbyssFloor001"));
    const FString SurfaceMap(TEXT("/Game/Eidolon/Maps/ValdrisPrologue"));
    constexpr int32 ArrivalStep = 1;
    constexpr int32 EncounterStep = 2;
    constexpr int32 AnomalyStep = 3;
    constexpr int32 SurfaceStep = 4;
    constexpr double InteractionDistance = 180.0;

    const TCHAR* FloorText(const TCHAR* English, const TCHAR* Italian)
    {
        bool bItalian = FInternationalization::Get().GetCurrentLanguage()->GetTwoLetterISOLanguageName() == TEXT("it");
#if UE_BUILD_DEVELOPMENT
        bItalian = UFirstDescentSceneComponent::Italian(bItalian);
#endif
        return bItalian ? Italian : English;
    }

    template <typename ActorType>
    ActorType* FindFloorActor(UWorld& World, FName Tag)
    {
        ActorType* Found = nullptr;
        for (TActorIterator<AActor> It(&World); It; ++It)
        {
            if (It->IsActorBeingDestroyed() || !It->ActorHasTag(Tag)) continue;
            if (Found) return nullptr;
            Found = Cast<ActorType>(*It);
            if (!Found) return nullptr;
        }
        return Found;
    }

    EidolonFirstDescent::Event MakeEvent(int32 Step)
    {
        const auto Index = static_cast<std::size_t>(Step);
        return {2, "mq_02", Index, EidolonFirstDescent::Steps[Index]};
    }

#if UE_BUILD_DEVELOPMENT
    EidolonMinute::Sample MinuteSample(const AEidolonCharacter& Player)
    {
        const FVector Location = Player.GetActorLocation();
        return {Location.X, Location.Y, Player.GetVelocity().Size2D(),
                Player.GetCharacterMovement()->IsMovingOnGround()};
    }
#endif
}

AEidolonAbyssFloorGameMode::AEidolonAbyssFloorGameMode()
{
#if UE_BUILD_DEVELOPMENT
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = false;
#endif
}

void AEidolonAbyssFloorGameMode::StartPlay()
{
    AGameModeBase::StartPlay();
    bFloorBound = BindFloor();
    if (!bFloorBound)
    {
        FloorNotice = FloorText(TEXT("First Descent layout is incomplete."), TEXT("La Prima Discesa è incompleta."));
        UE_LOG(LogTemp, Error, TEXT("AbyssFloor001 is missing a unique native encounter binding."));
        return;
    }

#if UE_BUILD_DEVELOPMENT
    if (EidolonBrazierProbe::Requested())
    {
        EidolonBrazierProbe::Run(GetWorld(), Checkpoint->GetActorLocation());
        return;
    }
#endif
    auto* Campaign = GetCampaign();
    if (!Campaign) return;
#if UE_BUILD_DEVELOPMENT
    const auto& Probe = EidolonCampaignProbe::Get();
    if (Probe.bMinute)
    {
        SetGateOpen(false);
        if (Probe.Slot.IsEmpty() || UGameplayStatics::DoesSaveGameExist(Probe.Slot, 0)
            || Campaign->CurrentChapter().Id != 1 || Campaign->GetFirstDescentCursor() != 0
            || !CrawlerTemplate.IsValid())
        {
            bFloorBound = false;
            FloorNotice = FloorText(TEXT("Check the room and use a new QA profile."),
                                    TEXT("Verifica la sala e usa un nuovo profilo QA."));
            UE_LOG(LogTemp, Error, TEXT("EIDOLON_MINUTE event=rejected"));
            return;
        }
        Minute.Emplace();
        UFirstDescentSceneComponent::Install(Cast<AEidolonCharacter>(UGameplayStatics::GetPlayerCharacter(this, 0)));
        SetActorTickEnabled(true);
    }
#endif
    if (auto* Sound = LoadObject<USoundWave>(nullptr,
        TEXT("/Game/Eidolon/FirstDescent/Audio/sfx_amb_abyss_floor_01.sfx_amb_abyss_floor_01")))
        UGameplayStatics::SpawnSound2D(this, Sound, 0.4f);
#if UE_BUILD_DEVELOPMENT
    if (Minute.IsSet()) return;
#endif
    if (Campaign->CurrentChapter().Id == 3)
    {
        UpdateGate(Campaign->GetFirstDescentCursor());
        return;
    }
    if (Campaign->CurrentChapter().Id != 2) return;
    const int32 Cursor = Campaign->GetFirstDescentCursor();
#if UE_BUILD_DEVELOPMENT
    if (Cursor == ArrivalStep && !EidolonCampaignProbe::Get().Slot.IsEmpty())
        UE_LOG(LogTemp, Display, TEXT("EIDOLON_QA event=map name=AbyssFloor001 chapter=%d cursor=%d objective=abyss_floor_1"),
            Campaign->CurrentChapter().Id, Cursor);
#endif
    UpdateGate(Cursor);
    auto* Player = Cast<AEidolonCharacter>(UGameplayStatics::GetPlayerCharacter(this, 0));
    if (Cursor == ArrivalStep && IsActivePlayer(Player))
    {
        ArriveAtFloor(*Campaign, *Player);
        return;
    }
    if (Cursor >= EncounterStep && Cursor <= SurfaceStep && IsActivePlayer(Player))
    {
        const FVector Respawn = Checkpoint->GetActorLocation() + FVector(0, 0, 110);
        Player->TeleportTo(Respawn, Checkpoint->GetActorRotation());
    }
    if (Cursor == EncounterStep) SpawnNextCrawler();
}

#if UE_BUILD_DEVELOPMENT
void AEidolonAbyssFloorGameMode::LogMinute(const TCHAR* Event, const AActor& Actor) const
{
    auto* Player = Cast<AEidolonCharacter>(UGameplayStatics::GetPlayerCharacter(this, 0));
    if (FCString::Strcmp(Event, TEXT("entry")) == 0) UFirstDescentSceneComponent::Install(Player);
    if (FCString::Strcmp(Event, TEXT("exit")) == 0)
        if (auto* Scene = UFirstDescentSceneComponent::Find(Player)) Scene->Exited();
    const FVector P = Actor.GetActorLocation();
    UE_LOG(LogTemp, Display, TEXT("EIDOLON_MINUTE event=%s t=%.4f x=%.2f y=%.2f id=%u"),
           Event, Minute->Elapsed(), P.X, P.Y, Actor.GetUniqueID());
}

void AEidolonAbyssFloorGameMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Minute.IsSet() || !Gate.IsValid()) return;
    const auto* Player = Cast<AEidolonCharacter>(UGameplayStatics::GetPlayerCharacter(this, 0));
    if (!IsActivePlayer(Player)) return;

    using EidolonMinute::Phase;
    const auto Before = Minute->GetPhase();
    auto Sample = MinuteSample(*Player);
    if (!bSawJump && Player->GetCharacterMovement()->IsFalling()
        && !Player->IsDodging() && Player->GetVelocity().Z > 0.)
    {
        bSawJump = true;
        LogMinute(TEXT("jump"), *Player);
    }
    if (bSawJump && !bSawLanding && Sample.Grounded)
    {
        bSawLanding = true;
        LogMinute(TEXT("land"), *Player);
    }
    if (bSawLanding && !bSawDodge && Player->IsDodging())
    {
        bSawDodge = true;
        LogMinute(TEXT("dodge"), *Player);
    }
    // Keep tracking position and play time while the player completes the input sequence.
    if (Before == Phase::Camera && !bSawDodge) Sample.Grounded = false;
    Minute->Observe(Sample, DeltaSeconds);
    if (Before == Minute->GetPhase()) return;
    switch (Minute->GetPhase())
    {
        case Phase::Approach: LogMinute(TEXT("entry"), *Player); break;
        case Phase::Camera:
            LogMinute(Before == Phase::Movement ? TEXT("movement_reset") : TEXT("checkpoint"), *Player);
            break;
        case Phase::Movement: LogMinute(TEXT("movement"), *Player); break;
        case Phase::Ready:    LogMinute(TEXT("ready"), *Player); break;
        case Phase::Complete:
            LogMinute(TEXT("exit"), *Player);
            SetActorTickEnabled(false);
            break;
        default: break;
    }
}
#endif

bool AEidolonAbyssFloorGameMode::BindFloor()
{
    UWorld* World = GetWorld();
    if (!World || UGameplayStatics::GetCurrentLevelName(this) != TEXT("AbyssFloor001")
        || FPackageName::GetLongPackagePath(World->GetPackage()->GetName()) != TEXT("/Game/Eidolon/Maps"))
    {
        return false;
    }

    Entry = FindFloorActor<ATargetPoint>(*World, TEXT("abyss_001_entry"));
    Checkpoint = FindFloorActor<ATargetPoint>(*World, TEXT("checkpoint_abyss_001"));
    Anomaly = FindFloorActor<ATargetPoint>(*World, TEXT("first_anomaly"));
    SurfaceExit = FindFloorActor<ATargetPoint>(*World, TEXT("surface_exit"));
    Riven = FindFloorActor<ATargetPoint>(*World, TEXT("abyss_001_riven"));
    CrawlerSpawns[0] = FindFloorActor<ATargetPoint>(*World, TEXT("abyss_001_crawler_01"));
    CrawlerSpawns[1] = FindFloorActor<ATargetPoint>(*World, TEXT("abyss_001_crawler_02"));
    Grate = FindFloorActor<AStaticMeshActor>(*World, TEXT("abyss_001_grate"));
    CrawlerTemplate = FindFloorActor<AStaticMeshActor>(*World, TEXT("abyss_001_crawler_model"));
    Gate = FindFloorActor<AStaticMeshActor>(*World, TEXT("abyss_001_combat_gate"));

    return Entry.IsValid() && Checkpoint.IsValid() && Anomaly.IsValid() && SurfaceExit.IsValid()
        && CrawlerSpawns[0].IsValid() && CrawlerSpawns[1].IsValid() && Gate.IsValid()
        && Interactions.BindTarget(ArrivalStep, "abyss_001", *Entry.Get())
        && Interactions.BindTarget(AnomalyStep, "anomaly", *Anomaly.Get())
        && Interactions.BindTarget(SurfaceStep, "valdris_abyss", *SurfaceExit.Get());
}

UEidolonCampaignSubsystem* AEidolonAbyssFloorGameMode::GetCampaign() const
{
    UGameInstance* Instance = GetGameInstance();
    return Instance ? Instance->GetSubsystem<UEidolonCampaignSubsystem>() : nullptr;
}

bool AEidolonAbyssFloorGameMode::IsActivePlayer(const AEidolonCharacter* Player) const
{
    const UWorld* World = GetWorld();
    const APlayerController* Controller = World ? World->GetFirstPlayerController() : nullptr;
    return IsValid(Player) && Player->GetWorld() == World && !Player->IsDefeated()
        && Controller && Controller->GetPawn() == Player;
}

bool AEidolonAbyssFloorGameMode::CommitStep(UEidolonCampaignSubsystem& Campaign, int32 Step)
{
    if (!Campaign.CommitFirstDescentEvent(MakeEvent(Step)))
    {
        FloorNotice = FloorText(TEXT("Progress could not be saved. Interact to retry."),
                               TEXT("Impossibile salvare i progressi. Interagisci per riprovare."));
        return false;
    }
    FloorNotice.Reset();
    UpdateGate(Campaign.GetFirstDescentCursor());
    return true;
}

void AEidolonAbyssFloorGameMode::ArriveAtFloor(UEidolonCampaignSubsystem& Campaign, const AEidolonCharacter& Player)
{
    const ATargetPoint* Marker = Entry.Get();
    if (Marker && Interactions.CanInteract(Player, *Marker, ArrivalStep, MakeEvent(ArrivalStep), InteractionDistance)
        && CommitStep(Campaign, ArrivalStep))
    {
        SpawnNextCrawler();
    }
}

void AEidolonAbyssFloorGameMode::SpawnNextCrawler()
{
    if (IsValid(ActiveCrawler.Get()) || DefeatedCrawlers >= CrawlerCount) return;
    ATargetPoint* Spawn = CrawlerSpawns[DefeatedCrawlers].Get();
    if (!Spawn) return;

    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::DontSpawnIfColliding;
    ActiveCrawler = GetWorld()->SpawnActor<AEidolonFirstDescentCrawler>(
        Spawn->GetActorLocation() + FVector(0, 0, 55), Spawn->GetActorRotation(), Params);
    if (IsValid(ActiveCrawler.Get()))
    {
        bool bCreditObjective = true;
#if UE_BUILD_DEVELOPMENT
        if (Minute.IsSet())
        {
            if (!Minute->Spawned(ActiveCrawler->GetUniqueID()))
            {
                ActiveCrawler->Destroy();
                ActiveCrawler = nullptr;
                return;
            }
            bCreditObjective = false;
            LogMinute(TEXT("spawn"), *ActiveCrawler);
            if (auto* Scene = UFirstDescentSceneComponent::Find(UGameplayStatics::GetPlayerCharacter(this, 0)))
                Scene->Spawned(*ActiveCrawler);
        }
#endif
        ActiveCrawler->Configure(TEXT("first_descent_crawler"), 1, bCreditObjective);
        ActiveCrawler->OnEncounterDefeated.AddUObject(this, &AEidolonAbyssFloorGameMode::ConfirmCrawlerDefeat);
        if (const auto* Model = CrawlerTemplate.Get()) ActiveCrawler->ConfigureModel(*Model);
        FloorNotice.Reset();
        return;
    }
    FloorNotice = FloorText(TEXT("Crawler could not spawn. Clear the spawn point and interact."),
                            TEXT("Il mostro non è comparso. Libera il punto di comparsa e interagisci."));
}

void AEidolonAbyssFloorGameMode::ConfirmCrawlerDefeat(AEidolonArenaEnemy& Crawler)
{
#if UE_BUILD_DEVELOPMENT
    if (Minute.IsSet())
    {
        if (ActiveCrawler.Get() == &Crawler && Crawler.HasAuthority() && Crawler.GetWorld() == GetWorld()
            && Crawler.GetHealth() == 0.f && Minute->Defeated(Crawler.GetUniqueID()))
        {
            LogMinute(TEXT("defeat"), Crawler);
            ActiveCrawler = nullptr;
            SetGateOpen(true);
            if (Gate.IsValid())
                if (auto* Scene = UFirstDescentSceneComponent::Find(UGameplayStatics::GetPlayerCharacter(this, 0)))
                    Scene->Opened(Grate.Get(), Gate->GetActorLocation(), Crawler.GetUniqueID());
        }
        return;
    }
#endif
    auto* Campaign = GetCampaign();
    if (ActiveCrawler.Get() != &Crawler || !Campaign || Campaign->GetFirstDescentCursor() != EncounterStep) return;
    ActiveCrawler = nullptr;
    ++DefeatedCrawlers;
    if (DefeatedCrawlers == CrawlerCount)
    {
        CommitStep(*Campaign, EncounterStep);
    }
    else
    {
        SpawnNextCrawler();
    }
}

void AEidolonAbyssFloorGameMode::UpdateGate(int32 Cursor)
{
    const auto* Campaign = GetCampaign();
    SetGateOpen(Campaign && EidolonFirstDescent::OpenTutorialGate(Campaign->CurrentChapter().Id, Cursor));
}

void AEidolonAbyssFloorGameMode::SetGateOpen(bool bOpen)
{
    if (auto* Door = Gate.Get())
    {
        Door->SetActorEnableCollision(!bOpen);
        Door->SetActorHiddenInGame(bOpen || Grate.IsValid());
        if (auto* Bars = Grate.Get()) Bars->SetActorHiddenInGame(bOpen);
    }
}

void AEidolonAbyssFloorGameMode::Interact(AEidolonCharacter* Player)
{
    auto* Campaign = GetCampaign();
    if (!bFloorBound || !Gate.IsValid() || !IsActivePlayer(Player) || !Campaign
        || !Campaign->GetEnding().IsNone())
    {
        return;
    }
#if UE_BUILD_DEVELOPMENT
    if (Minute.IsSet())
    {
        if (Minute->CanSpawn(MinuteSample(*Player)))
            SpawnNextCrawler();
        else if (Minute->GetPhase() == EidolonMinute::Phase::Ready)
            FloorNotice = FloorText(TEXT("Step away from the nest, stop and interact again."),
                                    TEXT("Allontanati dal nido, fermati e interagisci di nuovo."));
        return;
    }
#endif
    if (Campaign->CurrentChapter().Id == 3)
    {
        InteractOnSecondDay(*Campaign, *Player);
        return;
    }
    if (Campaign->CurrentChapter().Id != 2) return;

    switch (Campaign->GetFirstDescentCursor())
    {
        case ArrivalStep:
            ArriveAtFloor(*Campaign, *Player);
            break;
        case EncounterStep:
            if (DefeatedCrawlers == CrawlerCount)
                CommitStep(*Campaign, EncounterStep);
            else
                SpawnNextCrawler();
            break;
        case AnomalyStep:
            if (const ATargetPoint* Marker = Anomaly.Get();
                Marker && Interactions.CanInteract(*Player, *Marker, AnomalyStep, MakeEvent(AnomalyStep), InteractionDistance))
            {
                if (!bAnomalyObserved)
                    bAnomalyObserved = true;
                else if (CommitStep(*Campaign, AnomalyStep))
                    bAnomalyObserved = false;
            }
            break;
        case SurfaceStep:
            if (const ATargetPoint* Marker = SurfaceExit.Get();
                Marker && Interactions.CanReachTarget(*Player, *Marker, SurfaceStep, InteractionDistance))
            {
                if (!FPackageName::DoesPackageExist(SurfaceMap) || !Campaign->RequestFirstDescentSurfaceReturn())
                {
                    FloorNotice = FloorText(TEXT("The route to Valdris is unavailable."),
                                            TEXT("Il passaggio per Valdris non è disponibile."));
                    return;
                }
                UGameplayStatics::OpenLevel(this, FName(*SurfaceMap));
            }
            break;
        default:
            break;
    }
}

void AEidolonAbyssFloorGameMode::InteractOnSecondDay(UEidolonCampaignSubsystem& Campaign, const AEidolonCharacter& Player)
{
    if (Campaign.HasFlag(TEXT("chapter_3_riven_spoken")))
    {
        const auto* Exit = SurfaceExit.Get();
        if (Exit && EidolonQuest::CanReachInteractionTarget(Player, *Exit, InteractionDistance) &&
            FPackageName::DoesPackageExist(SurfaceMap))
        {
            UGameplayStatics::OpenLevel(this, FName(*SurfaceMap));
        }
        return;
    }

    const auto* Companion = Riven.Get();
    if (!Companion)
    {
        FloorNotice = FloorText(TEXT("Riven's scene marker is missing."),
                               TEXT("Il punto della scena di Riven è mancante."));
        return;
    }
    if (!EidolonQuest::CanReachInteractionTarget(Player, *Companion, InteractionDistance)) return;
    const auto Chapter = Campaign.CurrentChapter();
    if (Chapter.Dialogue.IsValidIndex(RivenLine))
    {
        RivenDialogue = Chapter.Dialogue[RivenLine++];
        return;
    }
    if (!Campaign.CommitRivenConversation())
    {
        FloorNotice = FloorText(TEXT("Progress could not be saved. Interact to retry."),
                               TEXT("Impossibile salvare i progressi. Interagisci per riprovare."));
        return;
    }
    FloorNotice.Reset();
}

void AEidolonAbyssFloorGameMode::ReloadCheckpoint()
{
#if UE_BUILD_DEVELOPMENT
    if (EidolonCampaignProbe::Get().bMinute)
    {
        // A fresh world resets only this room. No load or progression, even after defeat.
        if (Minute.IsSet()) UGameplayStatics::OpenLevel(this, AbyssMap);
        return;
    }
#endif
    if (auto* Campaign = GetCampaign())
    {
        if (!Campaign->LoadCampaign())
        {
            UE_LOG(LogTemp, Warning, TEXT("Abyss floor checkpoint could not be read. Preserving the current campaign state."));
        }
        UGameplayStatics::OpenLevel(this, AbyssMap);
    }
}

#if UE_BUILD_DEVELOPMENT
FString AEidolonAbyssFloorGameMode::MinutePrompt() const
{
    using EidolonMinute::Phase;
    const auto Current = Minute->GetPhase();
    if (Current == Phase::Entry || Current == Phase::Approach || Current == Phase::Camera)
    {
        if (!bSawJump) return FloorText(TEXT("Move ahead and jump (Space / A)."), TEXT("Avanza e salta (Spazio / A)."));
        if (!bSawLanding) return FloorText(TEXT("Land on the stone."), TEXT("Atterra sulla pietra."));
        if (!bSawDodge) return FloorText(TEXT("Dodge forward (Q / B)."), TEXT("Schiva in avanti (Q / B)."));
        if (Current != Phase::Camera)
            return FloorText(TEXT("Pass the checkpoint."), TEXT("Supera il punto di controllo."));
        const auto* Player = UGameplayStatics::GetPlayerCharacter(this, 0);
        if (!Player) return {};
        const FVector P = Player->GetActorLocation();
        const auto* Hint = P.X > 1140. ? FloorText(TEXT("Back to the entrance"), TEXT("Torna all'ingresso"))
                                      : FloorText(TEXT("Stop at the hall entrance"), TEXT("Fermati all'ingresso"));
        return FString::Printf(TEXT("%s (%.1f m)"), Hint, FVector(P.X - 1100., P.Y - 500., 0.).Size2D() / 100.);
    }
    if (Current == Phase::Movement)
    {
        const double Time = Minute->MovementSeconds();
        if (Time < 15.)
        {
            const auto* Hint = Time < 3. ? FloorText(TEXT("Stand still"), TEXT("Resta fermo"))
                : Time < 9. ? FloorText(TEXT("Walk forward"), TEXT("Cammina in avanti"))
                : Time < 12. ? FloorText(TEXT("Turn right"), TEXT("Svolta a destra"))
                : FloorText(TEXT("Slow down and stop"), TEXT("Rallenta e fermati"));
            const int32 Remaining = FMath::CeilToInt(static_cast<float>(15. - Time));
            return FString::Printf(TEXT("%s (%d s)"), Hint, Remaining);
        }
        return FloorText(TEXT("Step forward and stop."), TEXT("Fai un passo avanti e fermati."));
    }
    if (Current == Phase::Ready || Current == Phase::Encounter)
    {
        const auto* Scene = UFirstDescentSceneComponent::Find(UGameplayStatics::GetPlayerCharacter(this, 0));
        if (Scene && !Scene->CanFight())
            return FloorText(TEXT("Test blocked. Check sword, grip and attack clip."),
                             TEXT("Prova bloccata. Controlla spada, presa e clip di attacco."));
    }
    if (Current == Phase::Ready)
        return FloorText(TEXT("Wake the Crawler (E / X)."), TEXT("Risveglia lo Strisciante (E / X)."));
    if (Current == Phase::Encounter)
    {
        if (IsValid(ActiveCrawler.Get()) && ActiveCrawler->IsPreparingAttack())
            return FloorText(TEXT("Incoming strike! Dodge or block."), TEXT("Colpo in arrivo! Schiva o para."));
        return FloorText(TEXT("Defeat the Crawler."), TEXT("Sconfiggi lo Strisciante."));
    }
    if (Current == Phase::Gate)
        return FloorText(TEXT("Pass through the open gate."), TEXT("Attraversa il cancello aperto."));
    return FloorText(TEXT("Room cleared. R / Y to play again."), TEXT("Sala superata. R / Y per riprovare."));
}
#endif

FString AEidolonAbyssFloorGameMode::GetPrompt() const
{
    if (!FloorNotice.IsEmpty()) return FloorNotice;
#if UE_BUILD_DEVELOPMENT
    if (Minute.IsSet()) return MinutePrompt();
#endif
    const auto* Campaign = GetCampaign();
    if (Campaign && Campaign->CurrentChapter().Id == 3)
    {
        return Campaign->HasFlag(TEXT("chapter_3_riven_spoken"))
            ? FloorText(TEXT("Return to the surface."), TEXT("Torna in superficie."))
            : FloorText(TEXT("Speak to Riven past the checkpoint."), TEXT("Parla con Riven oltre il checkpoint."));
    }
    if (!Campaign || Campaign->CurrentChapter().Id != 2)
        return FloorText(TEXT("Start the descent at the Guild."), TEXT("Inizia la discesa dalla Gilda."));

    switch (Campaign->GetFirstDescentCursor())
    {
        case ArrivalStep:
            return FloorText(TEXT("E / X or Square at the entrance."), TEXT("E / X o Quadrato all'ingresso."));
        case EncounterStep:
            if (IsValid(ActiveCrawler.Get()) && ActiveCrawler->IsPreparingAttack())
                return FloorText(TEXT("Incoming strike! Dodge or block."), TEXT("Colpo in arrivo! Schiva o para."));
            return FloorText(TEXT("Defeat the crawlers."), TEXT("Sconfiggi gli Striscianti."));
        case AnomalyStep:
            return bAnomalyObserved
                ? FloorText(TEXT("E / X or Square to continue."), TEXT("E / X o Quadrato per proseguire."))
                : FloorText(TEXT("Investigate beyond the gate. E / X or Square."),
                            TEXT("Esamina la sala oltre il cancello. E / X o Quadrato."));
        case SurfaceStep:
            return FloorText(TEXT("E / X or Square at the surface exit."), TEXT("E / X o Quadrato all'uscita verso la superficie."));
        default:
            return FloorText(TEXT("Start the descent at the Guild."), TEXT("Inizia la discesa dalla Gilda."));
    }
}

FString AEidolonAbyssFloorGameMode::GetNarrative() const
{
    if (const auto* Campaign = GetCampaign(); Campaign && Campaign->CurrentChapter().Id == 3)
        return FloorText(TEXT("The Weight of Memories | Abyss, floor 1"),
                         TEXT("Il peso dei ricordi | Abisso, livello 1"));
    return FloorText(TEXT("First Descent | Abyss, floor 1"), TEXT("Prima Discesa | Abisso, livello 1"));
}

FString AEidolonAbyssFloorGameMode::GetDialogue() const
{
    if (!RivenDialogue.IsEmpty()) return RivenDialogue;
    return bAnomalyObserved
        ? FloorText(TEXT("[The chamber warps. A muffled voice echoes briefly.]"),
                    TEXT("[La sala si deforma. Una voce indistinta risuona per un istante.]"))
        : TEXT("");
}

AEidolonFirstDescentCrawler::AEidolonFirstDescentCrawler()
{
    Visual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("CrawlerVisual"));
    Visual->SetupAttachment(GetRootComponent());
    Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Visual->SetGenerateOverlapEvents(false);
    StrikeRig = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("CrawlerStrikeRig"));
    StrikeRig->SetupAttachment(GetRootComponent());
    StrikeRig->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    StrikeRig->SetGenerateOverlapEvents(false);
    StrikeRig->SetVisibility(false);
}

bool AEidolonFirstDescentCrawler::HasStrikeRig() const
{
    return StrikeRig->GetSkeletalMeshAsset() != nullptr;
}

float AEidolonFirstDescentCrawler::StrikeTime() const
{
    return EidolonCrawlerReview::ClipTime(IsInWindup(), AttackPreparation(), RecoveryRemaining());
}

FVector AEidolonFirstDescentCrawler::ThroatReference() const
{
    // Approximate the centre of the lower throat in the authored tutorial mesh.
    // This landmark is for framing only. Damage uses the original collision root.
    if (HasStrikeRig())
    {
        const FVector Right = StrikeRig->GetSocketLocation(TEXT("jaw_1"));
        const FVector Left = StrikeRig->GetSocketLocation(TEXT("jaw_-1"));
        return (Right + Left) * .5 - FVector(0,0,4.4);
    }
    return GetActorLocation() + FVector(0,0,-30) + ThroatDirection * 35.f;
}

void AEidolonFirstDescentCrawler::ConfigureModel(const AStaticMeshActor& Model)
{
    const auto* Component = Model.GetStaticMeshComponent();
    if (!Component || !Component->GetStaticMesh()) return;
    if (!Visual->SetStaticMesh(Component->GetStaticMesh())) return;
    Alignment = Model.GetActorQuat();
    Visual->SetRelativeTransform(FTransform(Alignment, FVector(0,0,-55), Model.GetActorScale3D()));
    // Keep the native sphere as the swept collision root only.
    GetRootComponent()->SetVisibility(false, false);
    int32 RequestedReach = 0;
#if !UE_BUILD_SHIPPING
    FParse::Value(FCommandLine::Get(), TEXT("EidolonCompareReach="), RequestedReach);
#endif
    SetEncounterReach(EidolonCrawlerReview::ReachForTrial(RequestedReach));
    const TCHAR* RigPath = TEXT("/Game/Eidolon/FirstDescent/Rig/SK_CrawlerStrike");
    if (!FPackageName::DoesPackageExist(RigPath)) return;
    auto* Mesh = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Eidolon/FirstDescent/Rig/SK_CrawlerStrike.SK_CrawlerStrike"));
    auto* Clip = LoadObject<UAnimSequence>(nullptr, TEXT("/Game/Eidolon/FirstDescent/Rig/A_CrawlerStrike.A_CrawlerStrike"));
    if (!Mesh || !Clip || !Mesh->GetSkeleton() || Mesh->GetSkeleton() != Clip->GetSkeleton()
        || !FMath::IsNearlyEqual(Clip->GetPlayLength(), EidolonCrawlerReview::Duration, .01f))
    {
        UE_LOG(LogTemp, Error, TEXT("EIDOLON unexpected Crawler rig or clip, discard rig test"));
        return;
    }
#if WITH_EDITOR
    // Keep the static crawler visible until its animation can safely be evaluated.
    Clip->WaitOnExistingCompression(true);
    if (!Clip->IsCompressedDataValid())
    {
        UE_LOG(LogTemp, Warning, TEXT("EIDOLON Crawler clip is not ready, keeping static mesh"));
        return;
    }
#endif
    StrikeRig->SetSkeletalMeshAsset(Mesh);
    StrikeRig->SetRelativeTransform(Visual->GetRelativeTransform());
    const FVector Size = Mesh->GetBounds().BoxExtent * 2.0 * StrikeRig->GetRelativeScale3D().GetAbs();
    if (StrikeRig->GetBoneIndex(TEXT("head")) == INDEX_NONE
        || StrikeRig->GetBoneIndex(TEXT("jaw_1")) == INDEX_NONE
        || StrikeRig->GetBoneIndex(TEXT("jaw_-1")) == INDEX_NONE || Size.Z < 60.0 || Size.Z > 78.0
        || Size.GetMax() < 105.0 || Size.GetMax() > 135.0)
    {
        StrikeRig->SetSkeletalMeshAsset(nullptr);
        UE_LOG(LogTemp, Error, TEXT("EIDOLON wrong Crawler bounds or missing head, discard rig test"));
        return;
    }
    StrikeRig->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    StrikeRig->PlayAnimation(Clip, false);
    StrikeRig->SetPlayRate(0.f);
    StrikeRig->SetPosition(0.f, false);
    StrikeRig->SetVisibility(true);
    Visual->SetVisibility(false);
    UE_LOG(LogTemp, Display, TEXT("EIDOLON Crawler rig bound reach=%.0f size=%s"), TrialReach(), *Size.ToString());
}

void AEidolonFirstDescentCrawler::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Visual->GetStaticMesh()) return;
    const auto* Player = UGameplayStatics::GetPlayerPawn(this, 0);
    if (!Player) return;
    const FVector Offset = Player->GetActorLocation() - GetActorLocation();
    ThroatDirection = Offset.GetSafeNormal2D();
    if (HasStrikeRig())
    {
        StrikeRig->SetRelativeRotation(FRotator(0,Offset.Rotation().Yaw,0).Quaternion() * Alignment);
        StrikeRig->SetPosition(StrikeTime(), false);
        return;
    }
    const float Preparation = AttackPreparation();
    const FRotator Facing(12.f * Preparation, Offset.Rotation().Yaw, 0.f);
    Visual->SetRelativeRotation(Facing.Quaternion() * Alignment);
    Visual->SetRelativeLocation(FVector(0,0,-55 + 12.f * Preparation));
}

float AEidolonFirstDescentCrawler::TakeDamage(float Amount, const FDamageEvent& Event,
                                             AController* DamageInstigator, AActor* Causer)
{
    auto* Mode = GetWorld()->GetAuthGameMode<AEidolonAbyssFloorGameMode>();
    auto* Player = Cast<AEidolonCharacter>(Causer);
    if (!FMath::IsFinite(Amount) || Amount <= 0.0f || !Mode || Mode->ActiveCrawler.Get() != this || !Mode->IsActivePlayer(Player)
        || !DamageInstigator || Player->GetController() != DamageInstigator)
    {
        return 0.0f;
    }

    // The delegate fires once, while the defeated actor still exists.
    return Super::TakeDamage(Amount, Event, DamageInstigator, Causer);
}

const AActor* AEidolonAbyssFloorGameMode::FirstDescentDestination() const
{
    const auto* Campaign = GetCampaign();
    if (!Campaign || !bFloorBound) return nullptr;
#if UE_BUILD_DEVELOPMENT
    if (Minute.IsSet())
    {
        using EidolonMinute::Phase;
        switch (Minute->GetPhase())
        {
            case Phase::Entry: return Entry.Get();
            case Phase::Approach: return Checkpoint.Get();
            case Phase::Encounter: return ActiveCrawler.Get();
            case Phase::Gate: return Gate.Get();
            default: return nullptr;
        }
    }
#endif
    if (Campaign->CurrentChapter().Id == 3)
        return Campaign->HasFlag(TEXT("chapter_3_riven_spoken")) ? SurfaceExit.Get() : Riven.Get();
    if (Campaign->CurrentChapter().Id != 2) return nullptr;
    switch (Campaign->GetFirstDescentCursor())
    {
        case ArrivalStep: return Entry.Get();
        case EncounterStep: return ActiveCrawler.Get();
        case AnomalyStep: return Anomaly.Get();
        case SurfaceStep: return SurfaceExit.Get();
        default: return nullptr;
    }
}
