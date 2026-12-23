#include "EidolonCharacter.h"
#if UE_BUILD_DEVELOPMENT
#include "Private/FirstDescentScene/FirstDescentSceneComponent.h"
#endif
#include "Animation/EidolonAnimationPolicy.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/PackageName.h"
#if !UE_BUILD_SHIPPING
#include "UnrealClient.h"
#endif
#include "EidolonAbyssFloorGameMode.h"
#include "Combat/EidolonCrawlerReview.h"
#include "UI/EidolonDescentLayout.h"
#include "UI/EidolonVeyrReferences.h"
#include "World/EidolonValdrisPrologueGameMode.h"
#include "World/EidolonCampaignProbe.h"
#include "EidolonCampaignSubsystem.h"
#include "Engine/GameInstance.h"
#include "Camera/CameraTypes.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "InputCoreTypes.h"
#include "EidolonArenaEnemy.h"
#include "EidolonGameMode.h"
#include "EidolonMeleeReach.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/ConstructorHelpers.h"

AEidolonCharacter::AEidolonCharacter()
{
    PrimaryActorTick.bCanEverTick = true;
    PrototypeBody = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PrototypeBody"));
    PrototypeBody->SetupAttachment(RootComponent);
    PrototypeBody->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    PrototypeBody->SetRelativeScale3D(FVector(0.65f, 0.65f, 1.6f));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> BodyMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
    if (BodyMesh.Succeeded()) PrototypeBody->SetStaticMesh(BodyMesh.Object);
    GetCapsuleComponent()->InitCapsuleSize(42.f, 96.f);
    bUseControllerRotationPitch = false;
    bUseControllerRotationYaw = false;
    bUseControllerRotationRoll = false;
    auto* Movement = GetCharacterMovement();
    Movement->bOrientRotationToMovement = true;
    Movement->RotationRate = FRotator(0.f, 540.f, 0.f);
    Movement->MaxWalkSpeed = WalkSpeed;
    Movement->JumpZVelocity = 500.f;
    Movement->AirControl = 0.25f;
    CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
    CameraBoom->SetupAttachment(RootComponent);
    CameraBoom->TargetArmLength = 350.f;
    CameraBoom->SocketOffset = FVector(0.f, 45.f, 60.f);
    CameraBoom->bUsePawnControlRotation = true;
    CameraBoom->bDoCollisionTest = true;
    FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
    FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
    FollowCamera->bUsePawnControlRotation = false;
}

void AEidolonCharacter::BeginPlay()
{
    Super::BeginPlay();
    // Only the two authored scenes with overlapping warm fixtures need compensation.
    const FString EntryMap = UGameplayStatics::GetCurrentLevelName(this, true);
    if (EntryMap == TEXT("ValdrisPrologue") || EntryMap == TEXT("AbyssFloor001"))
    {
        auto& Exposure = FollowCamera->PostProcessSettings;
        Exposure.bOverride_AutoExposureBias = true;
        Exposure.AutoExposureBias = EntryMap == TEXT("ValdrisPrologue") ? -2.0f : -1.0f;
    }
    USkeletalMeshComponent* Body = GetMesh();
    if (!Body || Body->GetSkeletalMeshAsset() || FParse::Param(FCommandLine::Get(), TEXT("EidolonPrototypeBody"))) return;
    const FString Folder(TEXT("/Game/Eidolon/Characters/Kael/R03Fit/"));
    const FString Model = Folder + TEXT("SK_Kael");
    if (!FPackageName::DoesPackageExist(Model)) return;
    USkeletalMesh* Rig = LoadObject<USkeletalMesh>(nullptr, *(Model + TEXT(".SK_Kael")));
    if (!Rig || !Rig->GetSkeleton()) return;

    // Completare il controllo prima di modificare il corpo o nascondere il prototipo.
    const TCHAR* Roles[] = { TEXT("Idle"), TEXT("Walk"), TEXT("Start"), TEXT("Stride"),
        TEXT("TurnLeft90"), TEXT("Approach"), TEXT("Brake"), TEXT("Guild15") };
    TArray<TObjectPtr<UAnimSequence>> Loaded;
    for (const TCHAR* KaelClipRole : Roles)
    {
        const FString Name = FString(TEXT("A_Kael_")) + KaelClipRole;
        const FString Package = Folder + Name;
        UAnimSequence* Clip = FPackageName::DoesPackageExist(Package)
            ? LoadObject<UAnimSequence>(nullptr, *(Package + TEXT(".") + Name)) : nullptr;
        if (!Clip || Clip->GetSkeleton() != Rig->GetSkeleton() || !(Clip->GetPlayLength() > 0.f))
        {
            UE_LOG(LogTemp, Warning, TEXT("[KAEL] Clip non disponibile o incompatibile %s"), KaelClipRole);
            return;
        }
#if WITH_EDITOR
        Clip->WaitOnExistingCompression(true);
        if (!Clip->IsCompressedDataValid()) return;
#endif
        Loaded.Add(Clip);
    }
    KaelClips = MoveTemp(Loaded);
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Body->SetGenerateOverlapEvents(false);
    Body->SetSkeletalMesh(Rig);
    // Kael faces +Y after glTF import. Align the mesh with the forward axis of the capsule (+X).
    Body->SetRelativeLocationAndRotation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()), FRotator(0, -90, 0));
    Body->SetVisibility(true);
    PrototypeBody->SetVisibility(false);
#if !UE_BUILD_SHIPPING
    bKaelProbe = FParse::Param(FCommandLine::Get(), TEXT("EidolonProvaKael"));
    if (bKaelProbe)
    {
        Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        if (FParse::Param(FCommandLine::Get(), TEXT("EidolonFotoKael")))
            Body->PlayAnimation(KaelClips[0].Get(), true);
    }
#endif
    UpdateKaelBody();
    UE_LOG(LogTemp, Display, TEXT("[KAEL] Corpo attivo %s, %d clip"), *Rig->GetPathName(), KaelClips.Num());
}

void AEidolonCharacter::UpdateKaelBody()
{
    if (KaelClips.IsEmpty()) return;
    USkeletalMeshComponent* Body = GetMesh();
#if !UE_BUILD_SHIPPING
    if (bKaelProbe)
    {
        // A cold editor may still be preparing the materials during the first poses.
        if (KaelPlaying == INDEX_NONE && GetWorld()->GetTimeSeconds() < 6.f
            && FParse::Param(FCommandLine::Get(), TEXT("EidolonFotoKael"))) return;
        if (KaelPlaying != INDEX_NONE)
        {
            UAnimSingleNodeInstance* Player = Body->GetSingleNodeInstance();
            UAnimSequence* Clip = KaelClips[KaelPlaying].Get();
            if (!Player || Player->GetCurrentAsset() != Clip || !Body->IsVisible() || PrototypeBody->IsVisible())
            {
                UE_LOG(LogTemp, Error, TEXT("[KAEL] Riproduzione interrotta o corpo errato %s"), *Clip->GetName());
                bKaelProbe = false;
                KaelPlaying = INDEX_NONE;
                return;
            }
            // A running player can still show a bind pose. Compare evaluated bones, excluding the root.
            const auto& Poses = Body->GetComponentSpaceTransforms();
            if (Player->GetCurrentTime() > 0.05f && Poses.Num() > 1)
            {
                if (KaelFirstPose.IsEmpty()) KaelFirstPose = Poses;
                else if (KaelFirstPose.Num() == Poses.Num() && !bKaelPoseChanged)
                {
                    for (int32 Bone = 1; Bone < Poses.Num(); ++Bone)
                    {
                        if (!Poses[Bone].Equals(KaelFirstPose[Bone], 0.001f))
                        {
                            bKaelPoseChanged = true;
                            break;
                        }
                    }
                }
            }
            if (!bKaelCaptured && bKaelPoseChanged && Player->GetCurrentTime() >= 0.5f * Clip->GetPlayLength()
                && FParse::Param(FCommandLine::Get(), TEXT("EidolonFotoKael")))
            {
                FScreenshotRequest::RequestScreenshot(Clip->GetName(), false, true);
                bKaelCaptured = true;
            }
            if (Player->GetCurrentTime() + 0.001f < Clip->GetPlayLength()) return;
            if (!bKaelPoseChanged)
            {
                UE_LOG(LogTemp, Error, TEXT("[KAEL] Posa immobile %s"), *Clip->GetName());
                bKaelProbe = false;
                KaelPlaying = INDEX_NONE;
                return;
            }
            UE_LOG(LogTemp, Display, TEXT("[KAEL] Riprodotta %s %.3f"), *Clip->GetName(), Player->GetCurrentTime());
        }
        KaelFirstPose.Reset();
        bKaelCaptured = false;
        bKaelPoseChanged = false;
        ++KaelPlaying;
        if (KaelPlaying < KaelClips.Num())
        {
            Body->PlayAnimation(KaelClips[KaelPlaying].Get(), false);
            return;
        }
        UE_LOG(LogTemp, Display, TEXT("[KAEL] PASS 8 clip sul personaggio"));
        if (FParse::Param(FCommandLine::Get(), TEXT("unattended"))
            && FParse::Param(FCommandLine::Get(), TEXT("RenderOffscreen")))
        {
            FPlatformMisc::RequestExit(false);
        }
        KaelPlaying = INDEX_NONE;
        bKaelProbe = false;
    }
#endif
#if UE_BUILD_DEVELOPMENT
    if (const auto* Scene = UFirstDescentSceneComponent::Find(this); Scene && Scene->OverrideBody())
    {
        KaelPlaying = INDEX_NONE;
        return;
    }
#endif
    EidolonAnimation::FSnapshot Pose;
    Pose.SpeedCm = static_cast<float>(GetVelocity().Size2D());
    Pose.bDead = IsDefeated();
    const auto State = EidolonAnimation::Resolve(Pose);
    // Idle e Walk sono le sole clip cicliche sul posto. Le altre includono lo spostamento della radice.
    const int32 Next = (State == EidolonAnimation::EState::Walk || State == EidolonAnimation::EState::Run) ? 1 : 0;
    if (Next != KaelPlaying)
    {
        Body->PlayAnimation(KaelClips[Next].Get(), true);
        KaelPlaying = Next;
    }
    Body->SetPlayRate(Next ? FMath::Clamp(Pose.SpeedCm / 87.2f, 0.35f, 2.f) : 1.f);
}

void AEidolonCharacter::BuildInputMapping()
{
    if (Mapping) return;
    Mapping = NewObject<UInputMappingContext>(this);
    const auto MakeAction = [this](EInputActionValueType Type)
    {
        auto* Action = NewObject<UInputAction>(this);
        Action->ValueType = Type;
        return Action;
    };
    const auto Axis = EInputActionValueType::Axis1D;
    PauseAction = MakeAction(EInputActionValueType::Boolean);
    CaptionAction = MakeAction(EInputActionValueType::Boolean);
    ViewAction = MakeAction(EInputActionValueType::Boolean);
    PauseAction->bTriggerWhenPaused = true;
    CaptionAction->bTriggerWhenPaused = true;
    ViewAction->bTriggerWhenPaused = true;
    ForwardAction = MakeAction(Axis);
    RightAction = MakeAction(Axis);
    MouseYawAction = MakeAction(Axis);
    MousePitchAction = MakeAction(Axis);
    StickYawAction = MakeAction(Axis);
    StickPitchAction = MakeAction(Axis);
    JumpAction = MakeAction(EInputActionValueType::Boolean);
    SprintAction = MakeAction(EInputActionValueType::Boolean);
    LightAction = MakeAction(EInputActionValueType::Boolean);
    HeavyAction = MakeAction(EInputActionValueType::Boolean);
    DodgeAction = MakeAction(EInputActionValueType::Boolean);
    BlockAction = MakeAction(EInputActionValueType::Boolean);
    RestartAction = MakeAction(EInputActionValueType::Boolean);
    MemoryAction = MakeAction(EInputActionValueType::Boolean);
    InteractAction = MakeAction(EInputActionValueType::Boolean);
    EndingOne = MakeAction(EInputActionValueType::Boolean);
    EndingTwo = MakeAction(EInputActionValueType::Boolean);
    EndingThree = MakeAction(EInputActionValueType::Boolean);
    EndingFour = MakeAction(EInputActionValueType::Boolean);
    const auto Map = [this](UInputAction* Action, FKey Key, bool bNegate = false, bool bDeadZone = false)
    {
        auto& Binding = Mapping->MapKey(Action, Key);
        if (bDeadZone)
        {
            auto* Modifier = NewObject<UInputModifierDeadZone>(Mapping);
            Modifier->LowerThreshold = 0.15f;
            Modifier->UpperThreshold = 1.f;
            Binding.Modifiers.Add(Modifier);
        }
        if (bNegate) Binding.Modifiers.Add(NewObject<UInputModifierNegate>(Mapping));
    };
    Map(PauseAction, EKeys::P);
    Map(PauseAction, EKeys::Gamepad_Special_Right);
    Map(CaptionAction, EKeys::Tab);
    Map(CaptionAction, EKeys::Gamepad_Special_Left);
    Map(ViewAction, EKeys::H);
    Map(ViewAction, EKeys::Gamepad_LeftTrigger);
    Map(ForwardAction, EKeys::W);
    Map(ForwardAction, EKeys::S, true);
    Map(RightAction, EKeys::D);
    Map(RightAction, EKeys::A, true);
    Map(ForwardAction, EKeys::Gamepad_LeftY, false, true);
    Map(RightAction, EKeys::Gamepad_LeftX, false, true);
    Map(MouseYawAction, EKeys::MouseX);
    Map(MousePitchAction, EKeys::MouseY, true);
    Map(StickYawAction, EKeys::Gamepad_RightX, false, true);
    Map(StickPitchAction, EKeys::Gamepad_RightY, true, true);
    Map(JumpAction, EKeys::SpaceBar);
    Map(JumpAction, EKeys::Gamepad_FaceButton_Bottom);
    Map(SprintAction, EKeys::LeftShift);
    Map(SprintAction, EKeys::Gamepad_LeftThumbstick);
    Map(LightAction, EKeys::LeftMouseButton);
    Map(LightAction, EKeys::Gamepad_RightShoulder);
    Map(HeavyAction, EKeys::RightMouseButton);
    Map(HeavyAction, EKeys::Gamepad_RightTrigger);
    Map(DodgeAction, EKeys::Q);
    Map(DodgeAction, EKeys::Gamepad_FaceButton_Right);
    Map(BlockAction, EKeys::F);
    Map(BlockAction, EKeys::Gamepad_LeftShoulder);
    Map(RestartAction, EKeys::R);
    Map(RestartAction, EKeys::Gamepad_FaceButton_Top);
    Map(MemoryAction, EKeys::M);
    Map(MemoryAction, EKeys::Gamepad_RightThumbstick);
    Map(InteractAction, EKeys::E);
    Map(InteractAction, EKeys::Gamepad_FaceButton_Left);
    Map(EndingOne, EKeys::One);
    Map(EndingTwo, EKeys::Two);
    Map(EndingThree, EKeys::Three);
    Map(EndingFour, EKeys::Four);
    Map(EndingOne, EKeys::Gamepad_DPad_Up);
    Map(EndingTwo, EKeys::Gamepad_DPad_Right);
    Map(EndingThree, EKeys::Gamepad_DPad_Down);
    Map(EndingFour, EKeys::Gamepad_DPad_Left);
}

void AEidolonCharacter::PawnClientRestart()
{
    Super::PawnClientRestart();
    if (GConfig)
    {
        GConfig->GetInt(TEXT("Eidolon.Presentation"), TEXT("Captions"), CaptionPercent, GGameUserSettingsIni);
        GConfig->GetBool(TEXT("Eidolon.Presentation"), TEXT("ClearView"), bClearView, GGameUserSettingsIni);
        CaptionPercent = EidolonLayout::CaptionPercent(CaptionPercent);
    }
#if !UE_BUILD_SHIPPING
    bReviewHouse = GetWorld()->GetAuthGameMode<AEidolonValdrisPrologueGameMode>()
        && FParse::Param(FCommandLine::Get(), TEXT("EidolonVeyrReview"));
    if (GetWorld()->GetAuthGameMode<AEidolonAbyssFloorGameMode>())
    {
        int32 Shoulder = -1;
        FParse::Value(FCommandLine::Get(), TEXT("EidolonShoulder="), Shoulder);
        CameraBoom->SocketOffset.Y = EidolonCrawlerReview::ShoulderForTrial(Shoulder);
        bMeasureView = FParse::Param(FCommandLine::Get(), TEXT("EidolonMeasure"));
    }
#endif
    StopSprint();
    BuildInputMapping();
    if (auto* PC = Cast<APlayerController>(GetController()))
    {
        if (auto* LP = PC->GetLocalPlayer())
        {
            if (auto* Subsystem = LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
            {
                Subsystem->RemoveMappingContext(Mapping);
                Subsystem->AddMappingContext(Mapping, 0);
            }
        }
    }
}

void AEidolonCharacter::RemoveInputMapping()
{
    if (auto* PC = Cast<APlayerController>(GetController()))
        if (auto* LP = PC->GetLocalPlayer())
            if (auto* Subsystem = LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
                if (Mapping) Subsystem->RemoveMappingContext(Mapping);
}

void AEidolonCharacter::UnPossessed()
{
    if (bReadingMenu) UGameplayStatics::SetGamePaused(this, false);
    bReadingMenu = false;
    RemoveInputMapping();
    StopSprint();
    Super::UnPossessed();
}

void AEidolonCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    BuildInputMapping();
    auto* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
    if (!ensure(Input)) return;
    Input->BindAction(PauseAction, ETriggerEvent::Started, this, &AEidolonCharacter::ToggleReadingMenu);
    Input->BindAction(CaptionAction, ETriggerEvent::Started, this, &AEidolonCharacter::ChangeCaptions);
    Input->BindAction(ViewAction, ETriggerEvent::Started, this, &AEidolonCharacter::ChangeClearView);
    Input->BindAction(LightAction, ETriggerEvent::Started, this, &AEidolonCharacter::LightAttack);
    Input->BindAction(HeavyAction, ETriggerEvent::Started, this, &AEidolonCharacter::HeavyAttack);
    Input->BindAction(DodgeAction, ETriggerEvent::Started, this, &AEidolonCharacter::Dodge);
    Input->BindAction(BlockAction, ETriggerEvent::Started, this, &AEidolonCharacter::StartBlock);
    Input->BindAction(BlockAction, ETriggerEvent::Completed, this, &AEidolonCharacter::EndBlock);
    Input->BindAction(BlockAction, ETriggerEvent::Canceled, this, &AEidolonCharacter::EndBlock);
    Input->BindAction(RestartAction, ETriggerEvent::Started, this, &AEidolonCharacter::RestartArena);
    Input->BindAction(MemoryAction, ETriggerEvent::Started, this, &AEidolonCharacter::RecoverMemory);
    Input->BindAction(InteractAction, ETriggerEvent::Started, this, &AEidolonCharacter::Interact);
    Input->BindAction(EndingOne, ETriggerEvent::Started, this, &AEidolonCharacter::ChooseOne);
    Input->BindAction(EndingTwo, ETriggerEvent::Started, this, &AEidolonCharacter::ChooseTwo);
    Input->BindAction(EndingThree, ETriggerEvent::Started, this, &AEidolonCharacter::ChooseThree);
    Input->BindAction(EndingFour, ETriggerEvent::Started, this, &AEidolonCharacter::ChooseFour);
    Input->BindAction(ForwardAction, ETriggerEvent::Triggered, this, &AEidolonCharacter::MoveForward);
    Input->BindAction(RightAction, ETriggerEvent::Triggered, this, &AEidolonCharacter::MoveRight);
    Input->BindAction(MouseYawAction, ETriggerEvent::Triggered, this, &AEidolonCharacter::MouseYaw);
    Input->BindAction(MousePitchAction, ETriggerEvent::Triggered, this, &AEidolonCharacter::MousePitch);
    Input->BindAction(StickYawAction, ETriggerEvent::Triggered, this, &AEidolonCharacter::StickYaw);
    Input->BindAction(StickPitchAction, ETriggerEvent::Triggered, this, &AEidolonCharacter::StickPitch);
    Input->BindAction(JumpAction, ETriggerEvent::Started, this, &AEidolonCharacter::StartJump);
    Input->BindAction(JumpAction, ETriggerEvent::Completed, this, &AEidolonCharacter::EndJump);
    Input->BindAction(JumpAction, ETriggerEvent::Canceled, this, &AEidolonCharacter::EndJump);
    Input->BindAction(SprintAction, ETriggerEvent::Started, this, &AEidolonCharacter::StartSprint);
    Input->BindAction(SprintAction, ETriggerEvent::Completed, this, &AEidolonCharacter::StopSprint);
    Input->BindAction(SprintAction, ETriggerEvent::Canceled, this, &AEidolonCharacter::StopSprint);
}

void AEidolonCharacter::MoveForward(const FInputActionValue& Value)
{
    if (!Controller || IsDefeated()) return;
    const FRotator Yaw(0.f, Controller->GetControlRotation().Yaw, 0.f);
    AddMovementInput(Yaw.Vector(), Value.Get<float>());
}
void AEidolonCharacter::MoveRight(const FInputActionValue& Value)
{
    if (!Controller || IsDefeated()) return;
    const FRotator Yaw(0.f, Controller->GetControlRotation().Yaw, 0.f);
    AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y), Value.Get<float>());
}
void AEidolonCharacter::MouseYaw(const FInputActionValue& Value) { AddControllerYawInput(Value.Get<float>()); }
void AEidolonCharacter::MousePitch(const FInputActionValue& Value) { AddControllerPitchInput(Value.Get<float>()); }
void AEidolonCharacter::StickYaw(const FInputActionValue& Value) { AddControllerYawInput(Value.Get<float>() * StickLookDegreesPerSecond * GetWorld()->GetDeltaSeconds()); }
void AEidolonCharacter::StickPitch(const FInputActionValue& Value) { AddControllerPitchInput(Value.Get<float>() * StickLookDegreesPerSecond * GetWorld()->GetDeltaSeconds()); }
void AEidolonCharacter::StartJump()
{
#if UE_BUILD_DEVELOPMENT
    if (auto* Scene = UFirstDescentSceneComponent::Find(this)) Scene->Input(TEXT("Jump"));
#endif
    if (!IsDefeated()) Jump();
}
void AEidolonCharacter::EndJump() { StopJumping(); }
void AEidolonCharacter::StartSprint() { if (!IsDefeated() && !bBlocking) GetCharacterMovement()->MaxWalkSpeed = SprintSpeed; }
void AEidolonCharacter::StopSprint() { GetCharacterMovement()->MaxWalkSpeed = WalkSpeed; }

#if UE_BUILD_DEVELOPMENT && WITH_EDITOR
namespace
{
    enum class EValdrisProbePass { Disabled, Register, Resume };

    EValdrisProbePass ValdrisProbePass()
    {
        const TCHAR* Args = FCommandLine::Get();
        const bool bRegister = FParse::Param(Args, TEXT("EidolonValdrisRegister"));
        const bool bResume = FParse::Param(Args, TEXT("EidolonValdrisResume"));
        if (bRegister == bResume || !FParse::Param(Args, TEXT("game"))
            || !FParse::Param(Args, TEXT("unattended")) || !FParse::Param(Args, TEXT("RenderOffscreen"))
            || !FParse::Param(Args, TEXT("GolaLeggera")) || FParse::Param(Args, TEXT("EidolonProvaKael"))
            || EidolonCampaignProbe::Get().Slot.IsEmpty())
            return EValdrisProbePass::Disabled;
        return bResume ? EValdrisProbePass::Resume : EValdrisProbePass::Register;
    }

    // One isolated -game process per pass. Use the same movement, distance and quest gates as play.
    void TickValdrisProbe(AEidolonCharacter& Player, bool bObservedMovement)
    {
        static const EValdrisProbePass Pass = ValdrisProbePass();
        static bool bFinished = false;
        if (Pass == EValdrisProbePass::Disabled || bFinished || !Player.IsLocallyControlled()) return;

        UWorld* World = Player.GetWorld();
        auto* Mode = World->GetAuthGameMode<AEidolonValdrisPrologueGameMode>();
        if (!Mode || World->GetTimeSeconds() < 1.f) return;
        auto* Instance = Player.GetGameInstance();
        const auto* Campaign = Instance ? Instance->GetSubsystem<UEidolonCampaignSubsystem>() : nullptr;
        const bool bResume = Pass == EValdrisProbePass::Resume;
        static const bool bInitiallyOccupied = UGameplayStatics::DoesSaveGameExist(EidolonCampaignProbe::Get().Slot, 0);
        const auto Finish = [bResume](bool bSuccess)
        {
            bFinished = true;
            UE_LOG(LogTemp, Display, TEXT("[VALDRIS] pass=%s result=%s"),
                bResume ? TEXT("Resume") : TEXT("Register"), bSuccess ? TEXT("PASS") : TEXT("FAIL"));
            FPlatformMisc::RequestExit(false);
        };
        if (bInitiallyOccupied != bResume || !Campaign || Player.IsDefeated() || World->GetTimeSeconds() > 60.f)
        {
            Finish(false);
            return;
        }

        const int32 Chapter = Campaign->CurrentChapter().Id;
        const int32 Cursor = Campaign->GetFirstDescentCursor();
        if (bResume || Cursor != 0)
        {
            // The second process must exit without any interaction or new write.
            Finish(Chapter == 2 && Cursor == 1 && (bResume || bObservedMovement));
            return;
        }
        const AActor* Goal = Mode->FirstDescentDestination();
        if (!Goal || (Chapter != 1 && Chapter != 2))
        {
            Finish(false);
            return;
        }
        if (!Player.GetCharacterMovement()->IsMovingOnGround()) return;
        const FVector Delta = Goal->GetActorLocation() - Player.GetActorLocation();
        if (Delta.SizeSquared2D() > 170.0 * 170.0)
            Player.AddMovementInput(Delta.GetSafeNormal2D());
        else
            Mode->Interact(&Player);
    }
}
#endif

void AEidolonCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
#if UE_BUILD_DEVELOPMENT
    if (!ProbeMotion.Recorded && !EidolonCampaignProbe::Get().Slot.IsEmpty() && IsLocallyControlled()
        && GetWorld()->GetAuthGameMode<AEidolonValdrisPrologueGameMode>())
    {
        const auto* Movement = GetCharacterMovement();
        const FVector Here = GetActorLocation();
        const bool bWalking = !IsDefeated() && Movement->IsMovingOnGround()
            && FVector::DotProduct(GetLastMovementInputVector(), GetVelocity()) > 0.0;
        const int32 Distance = ProbeMotion.Observe(bWalking, Here.X, Here.Y, DeltaSeconds, Movement->MaxWalkSpeed);
        if (Distance > 0)
            UE_LOG(LogTemp, Display, TEXT("EIDOLON_QA event=move map=ValdrisPrologue cm=%d"), Distance);
    }
#if WITH_EDITOR
    TickValdrisProbe(*this, ProbeMotion.Recorded);
#endif
#endif
    UpdateKaelBody();
    UpdateCrawlerView();
#if !UE_BUILD_SHIPPING
    if (bReviewHouse)
    {
        auto* PC = Cast<APlayerController>(GetController());
        auto* Instance = GetGameInstance();
        auto* State = Instance ? Instance->GetSubsystem<UEidolonCampaignSubsystem>() : nullptr;
        const int32 ChapterId = State ? State->CurrentChapter().Id : 0;
        if (!State || !EidolonVeyrReferences::CanCapture(ChapterId, State->HasVeyrEvidence()))
            ReferenceShot = 0;
        else if (PC && PC->WasInputKeyJustPressed(EKeys::F7))
        {
            ReferenceShot = (ReferenceShot + 1) % (EidolonVeyrReferences::Count+1);
            UE_LOG(LogTemp, Display, TEXT("EIDOLON_VEYR chapter=%d shot=%d"), ChapterId, ReferenceShot);
        }
    }
#endif
    AttackCooldown = FMath::Max(0.f, AttackCooldown - DeltaSeconds);
    InvulnerableTime = FMath::Max(0.f, InvulnerableTime - DeltaSeconds);
    if (!IsDefeated() && !bBlocking) Stamina = FMath::Min(100.f, Stamina + 18.f * DeltaSeconds);
}
float AEidolonCharacter::TakeDamage(float Amount, const FDamageEvent& Event, AController* DamageInstigator, AActor* Causer)
{
    if (IsDefeated() || InvulnerableTime > 0.f || Amount <= 0.f) return 0.f;
    const bool bGuardSpent = bBlocking && Stamina >= 12.f;
    if (bGuardSpent) { Stamina -= 12.f; Amount *= 0.25f; }
    const float Applied = FMath::Min(Health, Amount);
    Health -= Applied;
    if (IsDefeated()) { GetCharacterMovement()->DisableMovement(); bBlocking = false; }
#if UE_BUILD_DEVELOPMENT
    if (auto* Scene = UFirstDescentSceneComponent::Find(this))
        Scene->Hurt(Applied, bGuardSpent, IsDefeated());
#endif
    return Applied;
}
void AEidolonCharacter::Attack(float Damage, float Cost, float Cooldown)
{
#if UE_BUILD_DEVELOPMENT
    auto* Scene = UFirstDescentSceneComponent::Find(this);
    if (Scene) Scene->Input(TEXT("Light"));
#endif
    if (IsDefeated() || bBlocking || AttackCooldown > 0.f || Stamina < Cost) return;
#if UE_BUILD_DEVELOPMENT
    if (Scene)
    {
        if (Scene->Swing(Damage))
        {
            Stamina -= Cost;
            AttackCooldown = Cooldown;
        }
        return;
    }
#endif
    Stamina -= Cost;
    AttackCooldown = Cooldown;
    AEidolonArenaEnemy* Target = nullptr;
    constexpr float Reach = 260.f;
    double BestDistanceSquared = 0.0;
    for (TActorIterator<AEidolonArenaEnemy> It(GetWorld()); It; ++It)
    {
        if (It->IsActorBeingDestroyed()) continue;
        const FVector Offset = It->GetActorLocation() - GetActorLocation();
        const double DistanceSquared = Offset.SizeSquared();
        if (!EidolonMelee::IsWithinReach(Offset, Reach)
            || (Target && DistanceSquared >= BestDistanceSquared)
            || FVector::DotProduct(GetActorForwardVector(), Offset.GetSafeNormal2D()) < 0.25f) continue;
        FHitResult Hit;
        FCollisionQueryParams Params;
        Params.AddIgnoredActor(this);
        if (GetWorld()->LineTraceSingleByChannel(Hit, GetActorLocation(), It->GetActorLocation(), ECC_Visibility, Params) && Hit.GetActor() != *It) continue;
        BestDistanceSquared = DistanceSquared;
        Target = *It;
    }
    if (Target) UGameplayStatics::ApplyDamage(Target, Damage, GetController(), this, nullptr);
}
void AEidolonCharacter::LightAttack() { Attack(20.f, 12.f, 0.45f); }
void AEidolonCharacter::HeavyAttack()
{
#if UE_BUILD_DEVELOPMENT
    // No heavy asset in the one-attack study. Never deal a second, invisible attack.
    if (auto* Scene = UFirstDescentSceneComponent::Find(this)) { Scene->Input(TEXT("Heavy_unavailable")); return; }
#endif
    Attack(40.f, 28.f, 0.95f);
}
void AEidolonCharacter::Dodge()
{
#if UE_BUILD_DEVELOPMENT
    auto* Scene = UFirstDescentSceneComponent::Find(this);
    if (Scene) Scene->Input(TEXT("Dodge"));
#endif
    if (IsDefeated() || bBlocking || Stamina < 25.f || InvulnerableTime > 0.f || !GetCharacterMovement()->IsMovingOnGround()) return;
    Stamina -= 25.f;
    InvulnerableTime = 0.3f;
    FVector Direction = GetLastMovementInputVector().GetSafeNormal2D();
    if (Direction.IsNearlyZero()) Direction = GetActorForwardVector();
    LaunchCharacter(Direction * 850.f + FVector(0.f,0.f,100.f), true, true);
#if UE_BUILD_DEVELOPMENT
    if (Scene) Scene->Dodge();
#endif
}
void AEidolonCharacter::StartBlock()
{
    if (IsDefeated()) return;
    bBlocking = true;
    StopSprint();
#if UE_BUILD_DEVELOPMENT
    if (auto* Scene = UFirstDescentSceneComponent::Find(this)) Scene->Guard();
#endif
}
void AEidolonCharacter::EndBlock() { bBlocking = false; }
void AEidolonCharacter::RestartArena() { if (auto* GM = GetWorld()->GetAuthGameMode<AEidolonGameMode>()) GM->ReloadCheckpoint(); }
void AEidolonCharacter::Interact() { if (!IsDefeated()) if (auto* GM = GetWorld()->GetAuthGameMode<AEidolonGameMode>()) GM->Interact(this); }
void AEidolonCharacter::ChooseOne() { if (!IsDefeated()) if (auto* GM = GetWorld()->GetAuthGameMode<AEidolonGameMode>()) GM->SelectEnding(1); }
void AEidolonCharacter::ChooseTwo() { if (!IsDefeated()) if (auto* GM = GetWorld()->GetAuthGameMode<AEidolonGameMode>()) GM->SelectEnding(2); }
void AEidolonCharacter::ChooseThree() { if (!IsDefeated()) if (auto* GM = GetWorld()->GetAuthGameMode<AEidolonGameMode>()) GM->SelectEnding(3); }
void AEidolonCharacter::ChooseFour() { if (!IsDefeated()) if (auto* GM = GetWorld()->GetAuthGameMode<AEidolonGameMode>()) GM->SelectEnding(4); }

void AEidolonCharacter::RecoverMemory() { if (!IsDefeated()) if (auto* GM = GetWorld()->GetAuthGameMode<AEidolonGameMode>()) GM->RecoverMemory(this); }

void AEidolonCharacter::ToggleReadingMenu()
{
    const auto* Mode = GetWorld()->GetAuthGameMode<AEidolonGameMode>();
    if (!Mode || !Mode->UsesFirstDescentHUD() || (!bReadingMenu && UGameplayStatics::IsGamePaused(this))) return;
    UGameplayStatics::SetGamePaused(this, !bReadingMenu);
    bReadingMenu = UGameplayStatics::IsGamePaused(this);
    if (bReadingMenu)
    {
        StopSprint();
        EndBlock();
        StopJumping();
    }
}

void AEidolonCharacter::ChangeCaptions()
{
    if (!bReadingMenu) return;
    CaptionPercent = EidolonLayout::NextCaption(CaptionPercent);
    if (GConfig)
    {
        GConfig->SetInt(TEXT("Eidolon.Presentation"), TEXT("Captions"), CaptionPercent, GGameUserSettingsIni);
        GConfig->Flush(false, GGameUserSettingsIni);
    }
}

void AEidolonCharacter::ChangeClearView()
{
    if (!bReadingMenu) return;
    bClearView = !bClearView;
    if (GConfig)
    {
        GConfig->SetBool(TEXT("Eidolon.Presentation"), TEXT("ClearView"), bClearView, GGameUserSettingsIni);
        GConfig->Flush(false, GGameUserSettingsIni);
    }
}

void AEidolonCharacter::UpdateCrawlerView()
{
    const auto* Floor = GetWorld()->GetAuthGameMode<AEidolonAbyssFloorGameMode>();
    if (!Floor) return;
    UPrimitiveComponent* VisibleBody = KaelClips.IsEmpty()
        ? static_cast<UPrimitiveComponent*>(PrototypeBody.Get()) : static_cast<UPrimitiveComponent*>(GetMesh());
    const auto* Crawler = Cast<AEidolonFirstDescentCrawler>(Floor->FirstDescentDestination());
    auto* PC = Cast<APlayerController>(GetController());
    if (!IsValid(Crawler) || !PC || IsDefeated() || (!bClearView && !bMeasureView))
    {
        if (!VisibleBody->IsVisible()) VisibleBody->SetVisibility(true);
        return;
    }
    FVector Eye;
    FRotator Look;
    PC->GetPlayerViewPoint(Eye, Look);
    const FVector Throat = Crawler->ThroatReference();
    const auto Box = VisibleBody->Bounds.GetBox().ExpandBy(VisibleBody->IsVisible() ? 0.0 : 4.0);
    const bool bCrosses = Box.IsInside(Eye) || FMath::LineBoxIntersection(Box, Eye, Throat, Throat-Eye);
    const bool bHide = bClearView && bCrosses && FVector::DotProduct(Look.Vector(), Throat-Eye)>0;
    if (VisibleBody->IsVisible() == bHide) VisibleBody->SetVisibility(!bHide);
#if !UE_BUILD_SHIPPING
    if (bMeasureView)
    {
        FCollisionQueryParams Params;
        Params.AddIgnoredActor(this);
        Params.AddIgnoredActor(Crawler);
        const bool bWall = GetWorld()->LineTraceTestByChannel(Eye, Throat, ECC_Visibility, Params);
        FVector2D Screen(-1,-1);
        int32 Width=0, Height=0;
        PC->GetViewportSize(Width,Height);
        const bool bInFrame = PC->ProjectWorldLocationToScreen(Throat,Screen)
            && Screen.X>=0 && Screen.X<Width && Screen.Y>=0 && Screen.Y<Height;
        UE_LOG(LogTemp, Display, TEXT("EIDOLON_VIEW t=%.4f rig=%d reach=%.0f shoulder=%.0f distance=%.2f clip=%.4f body=%d aid=%d hidden=%d wall=%d frame=%d u=%.1f v=%.1f w=%d h=%d eye=%s rot=%s"),
            GetWorld()->GetTimeSeconds(), int32(Crawler->HasStrikeRig()), Crawler->TrialReach(), CameraBoom->SocketOffset.Y,
            (Crawler->GetActorLocation()-GetActorLocation()).Size2D(), Crawler->StrikeTime(),
            int32(bCrosses),int32(bClearView),int32(bHide),int32(bWall),int32(bInFrame),Screen.X,Screen.Y,Width,Height,*Eye.ToString(),*Look.ToString());
    }
#endif
}

void AEidolonCharacter::CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult)
{
    Super::CalcCamera(DeltaTime, OutResult);
#if UE_BUILD_DEVELOPMENT
    if (auto* Scene = UFirstDescentSceneComponent::Find(this)) Scene->Camera(OutResult);
#endif
#if !UE_BUILD_SHIPPING
    if (ReferenceShot > 0 && ReferenceShot <= EidolonVeyrReferences::Count)
    {
        const auto& S = EidolonVeyrReferences::Shots[ReferenceShot-1];
        OutResult.Location = FVector(S.X,S.Y,S.Z);
        OutResult.Rotation = (FVector(S.AimX,S.AimY,S.AimZ)-OutResult.Location).Rotation();
        OutResult.FOV = static_cast<float>(S.HorizontalFov);
    }
#endif
}
