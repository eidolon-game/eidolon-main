#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FirstDescentScene/SceneRules.h"
#include "Private/Audio/EidolonMinuteAudio.h"
#include "FirstDescentSceneComponent.generated.h"

class AEidolonCharacter;
class AEidolonArenaEnemy;
class AStaticMeshActor;
class UAnimSequence;
class UAudioComponent;
class USoundWave;
class UStaticMeshComponent;

// Installed on the validated Minute pawn only. No map, defaults or save changes.
UCLASS(Transient)
class UFirstDescentSceneComponent final : public UActorComponent
{
    GENERATED_BODY()

public:
    UFirstDescentSceneComponent();
#if UE_BUILD_DEVELOPMENT
    static UFirstDescentSceneComponent* Find(AActor* Owner);
    static void Install(AEidolonCharacter* Player);
    static bool Italian(bool Default);
    void Spawned(AEidolonArenaEnemy& Target);
    void Opened(AStaticMeshActor* Bars, const FVector& Position, unsigned Id);
    void Exited();
    void Prepare(AEidolonArenaEnemy& Target);
    void Bite(AEidolonArenaEnemy& Target, bool InRange, bool Clear, float Requested, float Applied);
    void Hurt(float Applied, bool Guard, bool Fatal);
    bool CanFight() const;
    bool Swing(float Amount);
    void Dodge();
    void Guard();
    void Input(const TCHAR* Command);
    bool OverrideBody() const;
    void Camera(struct FMinimalViewInfo& View);
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFn) override;

private:
    using Pose = FirstDescentScene::Pose;
    void Setup(AEidolonCharacter& Player);
    void Play(Pose Next);
    void Stop();
    void TickPose(bool Grounded, bool Moving);
    void TickSwing();
    void TickBars();
    void Footfalls(bool Walking);
    void Emit(const EidolonMinuteAudio::Result& Result, const FVector* StepPosition = nullptr);
    void Event(const TCHAR* Kind, const TCHAR* Detail = TEXT("-")) const;
    double Time() const;

    FirstDescentScene::Motion Motion;
    EidolonMinuteAudio::Room Audio{1, 1};
    unsigned EnemyId = 0, StepId = 0, JumpId = 0, RollId = 0, SwingId = 0, BiteId = 0;
    float SwingDamage = 0.f;
    bool bAir = false, bJump = false, bGuardSpent = false, bAdvanced = false;
    bool bFootLow[2] = {false, false};
    bool bDiagnose = false, bOriginalCamera = false;
    double LastClipTime = -1., GateStart = -1.;
    FVector GateLocation = FVector::ZeroVector, LastEnemy = FVector::ZeroVector;
    double BattleWeight = 0.;
    FTransform Closed;
    TWeakObjectPtr<AStaticMeshActor> Grate;
    TWeakObjectPtr<AEidolonArenaEnemy> Enemy;
    TWeakObjectPtr<UAudioComponent> Warning;
#endif
    UPROPERTY(Transient) TObjectPtr<AEidolonCharacter> Hero;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Blade;
    UPROPERTY(Transient) TArray<TObjectPtr<UAnimSequence>> Clips;
    UPROPERTY(Transient) TArray<TObjectPtr<USoundWave>> Sounds;
};
