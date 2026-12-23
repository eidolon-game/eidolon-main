#include "FirstDescentSceneComponent.h"

#if UE_BUILD_DEVELOPMENT
#include "EidolonCharacter.h"
#include "EidolonAbyssFloorGameMode.h"
#include "EidolonMeleeReach.h"
#include "World/EidolonCampaignProbe.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Camera/CameraTypes.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Sound/SoundWave.h"
#endif

UFirstDescentSceneComponent::UFirstDescentSceneComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
}

#if UE_BUILD_DEVELOPMENT
namespace
{
    namespace Rules = FirstDescentScene;
    namespace Sfx = EidolonMinuteAudio;
    constexpr const TCHAR* Names[] = { TEXT("base"), TEXT("Jump"), TEXT("Dodge"), TEXT("Light"), TEXT("Hit") };
    constexpr double Lengths[] = { 0., Rules::JumpEnd, Rules::DodgeEnd, Rules::SwingEnd, Rules::HitEnd };
    const FName Grip(TEXT("RecruitGrip_R"));
    // Imported skeleton names measured by Windows (#250). GLB names are diagnostic only.
    const FName GripBone(TEXT("Hand_R"));
    const FName FootBones[] = { TEXT("Foot_L"), TEXT("Foot_R") };

    void ReportBone(const USkeletalMeshComponent& Body, FName Imported, FName Source)
    {
        const int32 Index = Body.GetBoneIndex(Imported);
        const FName Parent = Index != INDEX_NONE ? Body.GetParentBone(Imported) : NAME_None;
        UE_LOG(LogTemp, Display, TEXT("EIDOLON_RIG bone=%s index=%d parent=%s source=%s source_index=%d"),
            *Imported.ToString(), Index, *Parent.ToString(), *Source.ToString(), Body.GetBoneIndex(Source));
    }

    template<class T>
    T* LoadSceneAsset(const FString& Name)
    {
        const FString Path = TEXT("/Game/Eidolon/FirstDescent/Scene/") + Name;
        return FPackageName::DoesPackageExist(Path)
            ? LoadObject<T>(nullptr, *(Path + TEXT(".") + Name)) : nullptr;
    }

    bool Requested()
    {
        const auto& Probe = EidolonCampaignProbe::Get();
        return Probe.bMinute && !Probe.Slot.IsEmpty() && FParse::Param(FCommandLine::Get(), TEXT("EidolonScene"));
    }
}

UFirstDescentSceneComponent* UFirstDescentSceneComponent::Find(AActor* Owner)
{
    return Owner ? Owner->FindComponentByClass<UFirstDescentSceneComponent>() : nullptr;
}

void UFirstDescentSceneComponent::Install(AEidolonCharacter* Player)
{
    if (!Requested() || !Player || Find(Player)) return;
    auto* Session = NewObject<UFirstDescentSceneComponent>(Player);
    Player->AddInstanceComponent(Session);
    Session->RegisterComponent();
    Session->Setup(*Player);
}

bool UFirstDescentSceneComponent::Italian(bool Default)
{
    if (!Requested()) return Default;
    FString Culture;
    if (!FParse::Value(FCommandLine::Get(), TEXT("-culture="), Culture)) return Default;
    if (Culture.Equals(TEXT("it"), ESearchCase::IgnoreCase)) return true;
    if (Culture.Equals(TEXT("en"), ESearchCase::IgnoreCase)) return false;
    return Default;
}

double UFirstDescentSceneComponent::Time() const { return GetWorld()->GetTimeSeconds(); }

void UFirstDescentSceneComponent::Event(const TCHAR* Kind, const TCHAR* Detail) const
{
    UE_LOG(LogTemp, Display, TEXT("EIDOLON_SCENE t=%.4f event=%s detail=%s action=%u swing=%u bite=%u"),
        Time(), Kind, Detail, Motion.Serial, SwingId, BiteId);
}

void UFirstDescentSceneComponent::Input(const TCHAR* Command) { Event(TEXT("input"), Command); }

void UFirstDescentSceneComponent::Setup(AEidolonCharacter& Player)
{
    Hero = &Player;
    bDiagnose = FParse::Param(FCommandLine::Get(), TEXT("EidolonMeasure"));
    bOriginalCamera = FParse::Param(FCommandLine::Get(), TEXT("EidolonSceneCameraA"));
    Event(TEXT("begin"), bOriginalCamera ? TEXT("camera_A") : TEXT("camera_B"));
    auto* Body = Player.GetMesh();
    auto* Mesh = Body->GetSkeletalMeshAsset();
    Clips.SetNum(UE_ARRAY_COUNT(Names));
    for (int32 I = 1; I < Clips.Num(); ++I)
    {
        auto* Clip = LoadSceneAsset<UAnimSequence>(FString(TEXT("A_Kael_")) + Names[I]);
        bool Usable = Mesh && Mesh->GetSkeleton() && Clip && Clip->GetSkeleton() == Mesh->GetSkeleton()
            && !Clip->HasRootMotion() && FMath::Abs(Clip->GetPlayLength() - Lengths[I]) <= .01;
#if WITH_EDITOR
        if (Usable)
        {
            Clip->WaitOnExistingCompression(true);
            Usable = Clip->IsCompressedDataValid();
        }
#endif
        if (Usable) Clips[I] = Clip;
        Event(Usable ? TEXT("clip_bound") : TEXT("clip_missing_or_incompatible"), Names[I]);
    }
    auto* Model = LoadSceneAsset<UStaticMesh>(TEXT("SM_ValdrisRecruitSword"));
    if (Mesh && bDiagnose)
    {
        ReportBone(*Body, GripBone, TEXT("Hand.R"));
        ReportBone(*Body, FootBones[0], TEXT("Foot.L"));
        ReportBone(*Body, FootBones[1], TEXT("Foot.R"));
        UE_LOG(LogTemp, Display, TEXT("EIDOLON_RIG socket=%s exists=%d bone=%s"),
            *Grip.ToString(), int32(Body->DoesSocketExist(Grip)), *Body->GetSocketBoneName(Grip).ToString());
    }
    // The local Windows socket is the grip centre, +Z along the blade. No guessed bone fallback.
    if (Mesh && Model && Body->GetBoneIndex(GripBone) != INDEX_NONE
        && Body->DoesSocketExist(Grip) && Body->GetSocketBoneName(Grip) == GripBone
        && FMath::Abs(Model->GetBounds().BoxExtent.Z * 2. - 102.2) < .5)
    {
        auto* Weapon = NewObject<UStaticMeshComponent>(&Player);
        Player.AddInstanceComponent(Weapon);
        Weapon->SetMobility(EComponentMobility::Movable);
        Weapon->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Weapon->SetGenerateOverlapEvents(false);
        Weapon->SetCanEverAffectNavigation(false);
        Weapon->SetStaticMesh(Model);
        Weapon->SetupAttachment(Body, Grip);
        Weapon->SetRelativeLocation(FVector(0, 0, -1.5));
        Weapon->RegisterComponent();
        if (Weapon->IsRegistered() && Weapon->GetStaticMesh() == Model && Weapon->GetAttachParent() == Body
            && Weapon->GetAttachSocketName() == Grip && Weapon->GetComponentScale().Equals(FVector::OneVector, .005))
            Blade = Weapon;
        else Weapon->DestroyComponent();
    }
    Event(Blade ? TEXT("equipped") : TEXT("equipment_missing_or_incompatible"), TEXT("Valdris02"));
    for (const auto& Entry : Sfx::Catalog)
    {
        auto* Wave = LoadSceneAsset<USoundWave>(UTF8_TO_TCHAR(Entry.Id));
        if (Wave && Wave->bLooping) Wave = nullptr;
        Sounds.Add(Wave);
        if (!Wave) Event(TEXT("sound_unavailable"), UTF8_TO_TCHAR(Entry.Id));
    }
}

void UFirstDescentSceneComponent::Spawned(AEidolonArenaEnemy& Target)
{
    Enemy = &Target;
    EnemyId = Target.GetUniqueID();
    LastEnemy = Target.GetActorLocation();
    if (Audio.Spawn(1, EnemyId)) Event(TEXT("spawn"));
}

void UFirstDescentSceneComponent::Emit(const Sfx::Result& Result, const FVector* StepPosition)
{
    if (Result.FadeWindup && Warning.IsValid()) Warning->FadeOut(.04f, 0.f);
    for (unsigned I = 0; I < Result.Count; ++I)
    {
        const auto& Cue = Result.Plays[I];
        const int32 Index = static_cast<int32>(Cue.Clip);
        if (!Sounds[Index]) continue;
        FVector At = Hero->GetActorLocation();
        if (Cue.At == Sfx::Point::Gate) At = GateLocation;
        if (Cue.At == Sfx::Point::Crawler || Cue.At == Sfx::Point::Jaws)
        {
            At = Enemy.IsValid() ? Enemy->GetActorLocation() : LastEnemy;
            if (Cue.At == Sfx::Point::Jaws)
                if (auto* Crawler = Cast<AEidolonFirstDescentCrawler>(Enemy.Get())) At = Crawler->ThroatReference();
        }
        if (Cue.At == Sfx::Point::LeftFoot || Cue.At == Sfx::Point::RightFoot)
        {
            if (!StepPosition) continue;
            At = *StepPosition;
            if (bDiagnose)
                UE_LOG(LogTemp, Display, TEXT("EIDOLON_RIG step=%u bone=%s x=%.3f y=%.3f z=%.3f"),
                    StepId, *FootBones[Cue.At == Sfx::Point::LeftFoot ? 0 : 1].ToString(), At.X, At.Y, At.Z);
        }
        auto* Playing = UGameplayStatics::SpawnSoundAtLocation(this, Sounds[Index], At, FRotator::ZeroRotator, Cue.Gain);
        if (Cue.Clip == Sfx::Sound::Windup) Warning = Playing;
        Event(Playing ? TEXT("sound_spawned") : TEXT("sound_failed"), UTF8_TO_TCHAR(Sfx::Catalog[Index].Event));
    }
}

void UFirstDescentSceneComponent::Prepare(AEidolonArenaEnemy& Target)
{
    if (&Target != Enemy.Get()) return;
    ++BiteId;
    bGuardSpent = false;
    Event(TEXT("windup"));
    Emit(Audio.PrepareBite({1, EnemyId, BiteId}));
}

void UFirstDescentSceneComponent::Bite(AEidolonArenaEnemy& Target, bool InRange, bool Clear, float RequestedDamage, float Applied)
{
    if (&Target != Enemy.Get()) return;
    UE_LOG(LogTemp, Display, TEXT("EIDOLON_SCENE t=%.4f event=bite bite=%u range=%d clear=%d guard=%d applied=%.2f"),
        Time(), BiteId, int32(InRange), int32(Clear), int32(bGuardSpent), Applied);
    Emit(Audio.Bite({1, EnemyId, BiteId}, RequestedDamage, Applied, bGuardSpent));
}

void UFirstDescentSceneComponent::Hurt(float Applied, bool Guarded, bool Fatal)
{
    bGuardSpent = Guarded;
    if (Fatal) Stop();
    else if (!Guarded && Applied > 0.f && Hero->GetVelocity().Size2D() < 5.
             && Hero->GetCharacterMovement()->IsMovingOnGround()) Play(Pose::Hit);
}

bool UFirstDescentSceneComponent::OverrideBody() const
{
    return Motion.Current != Pose::Locomotion;
}

void UFirstDescentSceneComponent::Stop()
{
    if (Motion.Pending)
    {
        Event(TEXT("cancel"), TEXT("Light"));
        Emit(Audio.Sword({1, 1, SwingId}, true, 0, 0.f));
    }
    Motion.Current = Pose::Locomotion;
    Motion.Pending = false;
}

void UFirstDescentSceneComponent::Play(Pose Next)
{
    Stop();
    const int32 Index = static_cast<int32>(Next);
    Motion.Begin(Next, Time());
    if (Next != Pose::Hit) Event(TEXT("accepted"), Names[Index]);
    if (!Clips[Index])
    {
        Event(TEXT("clip_unavailable"), Names[Index]);
        Stop();
        return;
    }
    bAdvanced = false;
    LastClipTime = Next == Pose::Jump ? Rules::JumpOff : 0.;
    auto* Body = Hero->GetMesh();
    Body->PlayAnimation(Clips[Index], false);
    Body->SetPlayRate(1.f);
    if (Next == Pose::Jump)
    {
        Body->SetPosition(Rules::JumpOff, false);
        Body->SetPlayRate(static_cast<float>((Rules::JumpDown - Rules::JumpOff) / .773));
    }
    Event(TEXT("clip_requested"), Names[Index]);
}

bool UFirstDescentSceneComponent::CanFight() const
{
    return IsValid(Blade.Get()) && Clips.IsValidIndex(static_cast<int32>(Pose::Light))
        && IsValid(Clips[static_cast<int32>(Pose::Light)].Get());
}

bool UFirstDescentSceneComponent::Swing(float Amount)
{
    if (!CanFight() || !Hero->GetCharacterMovement()->IsMovingOnGround()
        || Hero->IsDodging() || Motion.Pending)
    {
        Event(TEXT("rejected"), TEXT("Light"));
        return false;
    }
    ++SwingId;
    SwingDamage = Amount;
    Play(Pose::Light);
    return true;
}

void UFirstDescentSceneComponent::TickSwing()
{
    // One resolution. The line tests the imported rigid blade against the original
    // collision root, not the triangles of the visual model. No damage from notifies.
    const double Now = Time();
    if (!Motion.Pending || Now - Motion.Start < Rules::ContactStart) return;
    auto* Target = Enemy.Get();
    bool Contact = false;
    bool Eligible = false;
    if (Target && Blade && bAdvanced && Now - Motion.Start <= Rules::ContactEnd)
    {
        const FVector Delta = Target->GetActorLocation() - Hero->GetActorLocation();
        const FVector Base = Blade->GetComponentLocation();
        const FVector Axis = Blade->GetUpVector();
        FHitResult Hit;
        FCollisionQueryParams Params;
        Params.AddIgnoredActor(Hero.Get());
        Contact = GetWorld()->LineTraceSingleByChannel(Hit, Base + Axis * 13., Base + Axis * 91., ECC_Visibility, Params)
            && Hit.GetActor() == Target;
        Eligible = EidolonMelee::IsWithinReach(Delta, 260.f)
            && FVector::DotProduct(Hero->GetActorForwardVector(), Delta.GetSafeNormal2D()) >= .25
            && (!GetWorld()->LineTraceSingleByChannel(Hit, Hero->GetActorLocation(), Target->GetActorLocation(),
                 ECC_Visibility, Params) || Hit.GetActor() == Target);
        if (Contact) Event(TEXT("blade_contact"), Eligible ? TEXT("eligible") : TEXT("blocked"));
    }
    const auto Result = Motion.Resolve(Now, Contact && Eligible);
    if (Result == Rules::Motion::Decision::Wait) return;
    float Applied = 0.f;
    if (Result == Rules::Motion::Decision::Strike)
    {
        LastEnemy = Target->GetActorLocation();
        Applied = UGameplayStatics::ApplyDamage(Target, SwingDamage, Hero->GetController(), Hero.Get(), nullptr);
    }
    UE_LOG(LogTemp, Display, TEXT("EIDOLON_SCENE t=%.4f event=sword_result swing=%u contact=%d applied=%.2f"),
        Now, SwingId, int32(Contact), Applied);
    Emit(Audio.Sword({1, 1, SwingId}, true, Contact ? EnemyId : 0, Applied));
}

void UFirstDescentSceneComponent::Dodge()
{
    Play(Pose::Dodge);
    Emit(Audio.Dodge({1, 1, ++RollId}, true));
}

void UFirstDescentSceneComponent::Guard()
{
    if (Motion.Current == Pose::Hit || Motion.Current == Pose::Light) Stop();
}

void UFirstDescentSceneComponent::TickPose(bool Grounded, bool Moving)
{
    auto* Body = Hero->GetMesh();
    if (Hero->IsDefeated()) { Stop(); return; }
    const bool Landed = bAir && Grounded;
    if (!bAir && !Grounded && !Hero->IsDodging() && Hero->GetVelocity().Z > 0.)
    {
        bJump = true;
        Play(Pose::Jump);
        Emit(Audio.TakeOff({1, 1, ++JumpId}));
    }
    if (Landed && bJump)
    {
        bJump = false;
        Event(TEXT("land"));
        Emit(Audio.Land({1, 1, JumpId}));
    }
    bAir = !Grounded;
    if (!OverrideBody()) return;
    const int32 Index = static_cast<int32>(Motion.Current);
    auto* Node = Body->GetSingleNodeInstance();
    if (!Node || Node->GetCurrentAsset() != Clips[Index].Get())
    {
        Event(TEXT("clip_lost"), Names[Index]);
        Stop();
        return;
    }
    const double Pos = Node->GetCurrentTime();
    if (bDiagnose)
        UE_LOG(LogTemp, Display, TEXT("EIDOLON_SCENE t=%.4f event=sample frame=%llu action=%u name=%s pos=%.4f visible=%d"),
            Time(), static_cast<unsigned long long>(GFrameCounter), Motion.Serial, Names[Index], Pos, int32(Body->IsVisible()));
    if (!bAdvanced && LastClipTime >= 0. && Pos > LastClipTime && Body->IsVisible())
    {
        bAdvanced = true;
        Event(TEXT("clip_advanced"), Names[Index]);
    }
    LastClipTime = Pos;
    if (Motion.Current == Pose::Light) TickSwing();
    const bool Recover = Landed || (Grounded && Motion.Current == Pose::Dodge && Time() - Motion.Start > .08);
    const double Sample = Motion.Sample(Time(), Recover, Moving, Hero->IsDefeated());
    if (Sample < 0.)
    {
        Event(TEXT("release"), Names[Index]);
        Stop();
        return;
    }
    if (Motion.Current == Pose::Jump || Motion.Current == Pose::Dodge)
    {
        if (Recover) Body->SetPlayRate(1.f);
        if (FMath::Abs(Pos - Sample) > .016 || Landed) Body->SetPosition(static_cast<float>(Sample), false);
    }
}

void UFirstDescentSceneComponent::Footfalls(bool Walking)
{
    auto* Body = Hero->GetMesh();
    for (int32 I = 0; I < 2; ++I)
    {
        const FName Bone = FootBones[I];
        if (Body->GetBoneIndex(Bone) == INDEX_NONE) continue;
        const FVector Position = Body->GetBoneLocation(Bone, EBoneSpaces::WorldSpace);
        const double Height = Position.Z - Body->GetComponentLocation().Z;
        const bool Low = Height < (bFootLow[I] ? 15. : 11.);
        if (Walking && Low && !bFootLow[I])
        {
            const auto Foot = I ? Sfx::Point::RightFoot : Sfx::Point::LeftFoot;
            Emit(Audio.Step({1, 1, ++StepId}, Foot, true, false), &Position);
        }
        bFootLow[I] = Low;
    }
}

void UFirstDescentSceneComponent::Opened(AStaticMeshActor* Bars, const FVector& Position, unsigned Id)
{
    GateLocation = Position;
    Emit(Audio.GateOpened(1, Id));
    Event(TEXT("gate_released"));
    if (!Bars || Bars->GetStaticMeshComponent()->Mobility != EComponentMobility::Movable
        || Bars->GetStaticMeshComponent()->GetCollisionEnabled() != ECollisionEnabled::NoCollision)
    {
        Event(TEXT("gate_fallback"), TEXT("binding"));
        return;
    }
    Grate = Bars;
    Closed = Bars->GetActorTransform();
    GateStart = Time();
    TickBars();
}

void UFirstDescentSceneComponent::TickBars()
{
    auto* Bars = Grate.Get();
    if (!Bars) return;
    const double Age = GateStart < 0. ? 68. / 60. : Time() - GateStart;
    const auto P = Rules::Gate(Age);
    // Closed: X toward the exit, Y across the aisle. Swing into the far side.
    const FVector Origin = Closed.GetLocation();
    const FVector Pin = Origin + FVector(1.5, -72., 0.);
    const FQuat Swing(FVector::UpVector, FMath::DegreesToRadians(-P.AngleDeg));
    const FVector Centre = Pin + Swing.RotateVector(Origin - Pin) + FVector(0., 0., P.LiftCm);
    const FVector Pawn = Swing.UnrotateVector(Hero->GetActorLocation() - Centre);
    if (Rules::Overlaps(Pawn.X, Pawn.Y, 46.) ||
        !Bars->SetActorLocationAndRotation(Centre, Swing * Closed.GetRotation(), false))
    {
        Bars->SetActorHiddenInGame(true);
        Grate.Reset();
        Event(TEXT("gate_fallback"), TEXT("clearance_or_transform"));
        return;
    }
    Bars->SetActorHiddenInGame(false);
    if (Age >= 68. / 60. && GateStart >= 0.)
    {
        Event(TEXT("gate_open_pose"));
        GateStart = -1.;
    }
}

void UFirstDescentSceneComponent::Exited()
{
    Emit(Audio.Exit(1, 1));
    Event(TEXT("exit"));
}

void UFirstDescentSceneComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFn)
{
    Super::TickComponent(DeltaTime, TickType, TickFn);
    if (!IsValid(Hero.Get())) return;
    BattleWeight = FMath::FInterpConstantTo(BattleWeight, Enemy.IsValid() ? 1. : 0., static_cast<double>(DeltaTime), 3.);
    const bool Grounded = Hero->GetCharacterMovement()->IsMovingOnGround();
    const bool Moving = !Hero->GetLastMovementInputVector().IsNearlyZero();
    const bool Walking = Grounded && Moving && !bAir && !OverrideBody() && !Hero->IsDefeated()
        && Hero->GetVelocity().Size2D() > 5.;
    TickPose(Grounded, Moving);
    Footfalls(Walking);
    TickBars();
    if (Blade && Blade->IsVisible() != Hero->GetMesh()->IsVisible())
        Blade->SetVisibility(Hero->GetMesh()->IsVisible());
}

void UFirstDescentSceneComponent::Camera(FMinimalViewInfo& View)
{
    const FVector Centre = Hero->GetActorLocation();
    const FVector Right = FRotator(0., View.Rotation.Yaw, 0.).RotateVector(FVector::RightVector);
    if (!bOriginalCamera)
    {
        // Keep the normal arm solver and sweep the new sightline as well.
        const auto Aim = Rules::Framing(Rules::Ease(BattleWeight));
        const double Side = FVector::DotProduct(View.Location - Centre, Right);
        const FVector Forward = View.Rotation.Vector();
        const double Pull = FMath::Max(0., FVector::DotProduct(Centre - View.Location, Forward) - 190.);
        const FVector End = View.Location + Right * FMath::Max(0., Aim.Side - Side)
            + Forward * FMath::Min(Pull, Aim.Forward);
        FCollisionQueryParams Query;
        Query.AddIgnoredActor(Hero.Get());
        FHitResult Hit;
        const bool Blocked = GetWorld()->SweepSingleByChannel(Hit, Centre, End, FQuat::Identity,
            ECC_Camera, FCollisionShape::MakeSphere(12.f), Query);
        if (!Blocked) View.Location = End;
        else if (!Hit.bStartPenetrating) View.Location = Hit.Location;
        View.Rotation.Pitch = FMath::Clamp(View.Rotation.Pitch + Aim.Pitch, -89., 89.);
    }
    if (bDiagnose)
        UE_LOG(LogTemp, Display, TEXT("EIDOLON_SCENE t=%.4f event=camera frame=%llu cm=%.2f eye=%s rot=%s fov=%.2f"),
            Time(), static_cast<unsigned long long>(GFrameCounter), (View.Location-Centre).Size(),
            *View.Location.ToString(), *View.Rotation.ToString(), View.FOV);
}
#endif
