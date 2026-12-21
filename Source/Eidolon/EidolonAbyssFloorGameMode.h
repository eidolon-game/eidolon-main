#pragma once

#include "CoreMinimal.h"
#include "EidolonArenaEnemy.h"
#include "EidolonGameMode.h"
#include "Quest/EidolonFirstDescentInteraction.h"
#if UE_BUILD_DEVELOPMENT
#include "Quest/EidolonMinuteRules.h"
#endif
#include "EidolonAbyssFloorGameMode.generated.h"

class AStaticMeshActor;
class ATargetPoint;
class UStaticMeshComponent;
class AEidolonCharacter;
class UEidolonCampaignSubsystem;
class AEidolonFirstDescentCrawler;

UCLASS()
class EIDOLON_API AEidolonAbyssFloorGameMode : public AEidolonGameMode
{
    GENERATED_BODY()

public:
    AEidolonAbyssFloorGameMode();
    virtual void StartPlay() override;
#if UE_BUILD_DEVELOPMENT
    virtual void Tick(float DeltaSeconds) override;
#endif
    virtual void Interact(AEidolonCharacter* Player) override;
    virtual void ReloadCheckpoint() override;
    virtual FString GetPrompt() const override;
    virtual FString GetNarrative() const override;
    virtual FString GetDialogue() const override;
    const AActor* FirstDescentDestination() const override;
    bool UsesFirstDescentHUD() const override { return true; }
    bool ShowsArenaObjectiveCounter() const override { return false; }
    virtual void SelectEnding(int32) override {}
    virtual void RecoverMemory(AEidolonCharacter*) override {}

private:
    friend class AEidolonFirstDescentCrawler;
    static constexpr int32 CrawlerCount = 2;

    bool BindFloor();
    UEidolonCampaignSubsystem* GetCampaign() const;
    bool IsActivePlayer(const AEidolonCharacter* Player) const;
    bool CommitStep(UEidolonCampaignSubsystem& Campaign, int32 Step);
    void ArriveAtFloor(UEidolonCampaignSubsystem& Campaign, const AEidolonCharacter& Player);
    void InteractOnSecondDay(UEidolonCampaignSubsystem& Campaign, const AEidolonCharacter& Player);
    void SpawnNextCrawler();
    void ConfirmCrawlerDefeat(AEidolonArenaEnemy& Crawler);
    void UpdateGate(int32 Cursor);
    void SetGateOpen(bool bOpen);

#if UE_BUILD_DEVELOPMENT
    TOptional<EidolonMinute::Run> Minute;
    bool bSawJump = false;
    bool bSawLanding = false;
    bool bSawDodge = false;
    void LogMinute(const TCHAR* Event, const AActor& Actor) const;
    FString MinutePrompt() const;
#endif

    FEidolonFirstDescentInteraction Interactions;
    TWeakObjectPtr<ATargetPoint> Entry;
    TWeakObjectPtr<ATargetPoint> Checkpoint;
    TWeakObjectPtr<ATargetPoint> Anomaly;
    TWeakObjectPtr<ATargetPoint> SurfaceExit;
    TWeakObjectPtr<ATargetPoint> Riven;
    TWeakObjectPtr<ATargetPoint> CrawlerSpawns[CrawlerCount];
    TWeakObjectPtr<AStaticMeshActor> Gate;
    TWeakObjectPtr<AStaticMeshActor> Grate;
    TWeakObjectPtr<AStaticMeshActor> CrawlerTemplate;
    UPROPERTY() TObjectPtr<AEidolonFirstDescentCrawler> ActiveCrawler;
    int32 DefeatedCrawlers = 0;
    bool bFloorBound = false;
    bool bAnomalyObserved = false;
    FString FloorNotice;
    FString RivenDialogue;
    int32 RivenLine = 0;
};

UCLASS()
class EIDOLON_API AEidolonFirstDescentCrawler : public AEidolonArenaEnemy
{
    GENERATED_BODY()

public:
    AEidolonFirstDescentCrawler();
    void ConfigureModel(const AStaticMeshActor& Model);
    void Tick(float DeltaSeconds) override;
    bool IsPreparingAttack() const { return IsInWindup(); }
    bool HasStrikeRig() const;
    FVector ThroatReference() const;
    float TrialReach() const { return GetEncounterReach(); }
    float StrikeTime() const;
    virtual float TakeDamage(float Amount, const FDamageEvent& Event,
                             AController* DamageInstigator, AActor* Causer) override;

private:
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Visual;
    UPROPERTY() TObjectPtr<class USkeletalMeshComponent> StrikeRig;
    FVector ThroatDirection = FVector::ForwardVector;
    FQuat Alignment = FQuat::Identity;
};
