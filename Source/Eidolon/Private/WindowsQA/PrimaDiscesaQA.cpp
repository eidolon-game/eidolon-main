#include "PrimaDiscesaQA.h"

#if PLATFORM_WINDOWS && UE_BUILD_DEVELOPMENT
#include "CoreMinimal.h"
#include "Animation/AnimationAsset.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "AudioDevice.h"
#include "Camera/PlayerCameraManager.h"
#include "CollisionQueryParams.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/TargetPoint.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedActionKeyMapping.h"
#include "EnhancedPlayerInput.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/SecureHash.h"
#include "UnrealClient.h"
#include "../../EidolonAbyssFloorGameMode.h"
#include "../../EidolonCampaignSubsystem.h"
#include "../../EidolonCharacter.h"
#include "../../World/EidolonCampaignProbe.h"
#include "../../World/EidolonValdrisPrologueGameMode.h"

namespace PrimaDiscesaQA
{
    // Una sola partita per processo. L'unico canale di comando è l'input del giocatore.
    struct FDrive
    {
        APlayerController& PC;
        UEnhancedPlayerInput& Input;
        double Dt;

        void Axis(const FKey& Key, double Value) const
        {
            for (const auto& Binding : Input.GetEnhancedActionMappingsView())
            {
                if (Binding.Key == Key && Binding.Action)
                {
                    Input.InjectInputForAction(Binding.Action, FInputActionValue(static_cast<float>(Value)));
                    return;
                }
            }
        }

        void Move(double DesiredYaw, double Speed, double ViewYaw) const
        {
            const double Current = PC.GetControlRotation().Yaw;
            const double Angle = FMath::DegreesToRadians(DesiredYaw - Current);
            const double Fraction = FMath::Clamp(Speed / 400., 0., 1.);
            Axis(EKeys::W, Fraction * FMath::Cos(Angle));
            Axis(EKeys::D, Fraction * FMath::Sin(Angle));
            const double Turn = FMath::FindDeltaAngleDegrees(Current, ViewYaw);
            Axis(EKeys::Gamepad_RightX, FMath::Clamp(Turn / (120. * Dt), -1., 1.));
        }
    };

    static bool HasBody(AEidolonCharacter& Player)
    {
        const auto* Mesh = Player.GetMesh();
        const auto* Rig = Mesh ? Mesh->GetSkeletalMeshAsset() : nullptr;
        return Rig && Mesh->IsVisible() && !Player.IsHidden()
            && Rig->GetPathName() == TEXT("/Game/Eidolon/Characters/Kael/R03Fit/SK_Kael.SK_Kael");
    }

    static bool HasCube(AEidolonCharacter& Player)
    {
        TInlineComponentArray<UStaticMeshComponent*> Pieces(&Player);
        for (auto* Piece : Pieces)
            if (Piece->GetFName() == TEXT("PrototypeBody")) return Piece->IsVisible();
        return false;
    }

    static void Sample(AEidolonCharacter& Player, APlayerController& PC, double Time, double Wall, bool bEnemy)
    {
        FVector View;
        FRotator Rotation;
        PC.GetPlayerViewPoint(View, Rotation);
        int32 Width = 0, Height = 0;
        PC.GetViewportSize(Width, Height);
        const double Fov = PC.PlayerCameraManager ? PC.PlayerCameraManager->GetFOVAngle() : 0.;
        const FVector Point = Player.GetActorLocation();
        auto* Node = Player.GetMesh()->GetSingleNodeInstance();
        auto* Clip = Node ? Node->GetCurrentAsset() : nullptr;
        UE_LOG(LogTemp, Display, TEXT("EIDOLON_MOV15 {\"t\":%.6f,\"wall\":%.6f,\"frame\":%llu,")
            TEXT("\"x\":%.3f,\"y\":%.3f,\"z\":%.3f,\"yaw\":%.3f,\"speed\":%.3f,")
            TEXT("\"cx\":%.3f,\"cy\":%.3f,\"cz\":%.3f,\"cyaw\":%.3f,\"pitch\":%.3f,\"fov\":%.3f,")
            TEXT("\"clip\":\"%s\",\"pos\":%.5f,\"kael\":%d,\"cube\":%d,\"aggro\":%d,\"w\":%d,\"h\":%d}"),
            Time, Wall, static_cast<unsigned long long>(GFrameCounter),
            Point.X, Point.Y, Point.Z, Player.GetActorRotation().Yaw, Player.GetVelocity().Size2D(),
            View.X, View.Y, View.Z, Rotation.Yaw, Rotation.Pitch, Fov,
            *GetNameSafe(Clip), Node ? Node->GetCurrentTime() : -1.f,
            int32(HasBody(Player)), int32(HasCube(Player)), int32(bEnemy), Width, Height);
    }

    // Osservazione prima degli input del fotogramma. Non forzare l'aggiornamento delle ossa
    // o la visibilità del personaggio. Le posizioni degli snodi non sono punti della suola.
    static void MeasurePose(AEidolonCharacter& Player, APlayerController& PC, double Time, double WallTime)
    {
        const auto* Mesh = Player.GetMesh();
        const auto* Capsule = Player.GetCapsuleComponent();
        const auto* BodyMovement = Player.GetCharacterMovement();
        auto* Instance = Player.GetMesh()->GetSingleNodeInstance();
        const auto* Clip = Instance ? Instance->GetCurrentAsset() : nullptr;
        const FVector Centre = Player.GetActorLocation();
        const FVector Velocity = Player.GetVelocity();
        FVector View;
        FRotator Rotation;
        PC.GetPlayerViewPoint(View, Rotation);
        const double Height = Capsule->GetScaledCapsuleHalfHeight();
        const double Fov = PC.PlayerCameraManager ? PC.PlayerCameraManager->GetFOVAngle() : 0.;
        const bool bGround = BodyMovement->IsMovingOnGround();
        const bool bSupport = bGround && BodyMovement->CurrentFloor.IsWalkableFloor();
        const double FloorZ = bSupport ? BodyMovement->CurrentFloor.HitResult.ImpactPoint.Z : 0.;
        // Il raggio verticale misura la luce sull'asse della capsula, non prova un urto.
        FHitResult Hit;
        FCollisionQueryParams Query;
        Query.AddIgnoredActor(&Player);
        const bool bAbove = Player.GetWorld()->LineTraceSingleByChannel(
            Hit, Centre, Centre + FVector::UpVector * 500., ECC_Visibility, Query);
        const auto Joint = [Mesh](FName Name) -> FString
        {
            if (Mesh->GetBoneIndex(Name) == INDEX_NONE) return TEXT("null");
            const FVector P = Mesh->GetBoneLocation(Name, EBoneSpaces::WorldSpace);
            return FString::Printf(TEXT("[%.3f,%.3f,%.3f]"), P.X, P.Y, P.Z);
        };
        const FString Left = Joint(TEXT("Foot_L")), Right = Joint(TEXT("Foot_R"));
        const FString Hips = Joint(TEXT("Pelvis")), Hand = Joint(TEXT("Hand_R"));
        UE_LOG(LogTemp, Display, TEXT("PD_POSE {\"frame\":%llu,\"t\":%.6f,\"wall\":%.6f,\"id\":%u,")
            TEXT("\"p\":[%.3f,%.3f,%.3f],\"v\":[%.3f,%.3f,%.3f],\"half\":%.3f,")
            TEXT("\"eye\":[%.3f,%.3f,%.3f],\"fov\":%.3f,\"yaw\":%.3f,\"pitch\":%.3f,")
            TEXT("\"ground\":%d,\"dodge\":%d,\"support\":%d,\"floor_z\":%.3f,\"above\":%d,\"roof_z\":%.3f,")
            TEXT("\"clip\":\"%s\",\"pos\":%.5f,\"left\":%s,\"right\":%s,\"hips\":%s,\"hand\":%s}"),
            static_cast<unsigned long long>(GFrameCounter), Time, WallTime, Player.GetUniqueID(),
            Centre.X, Centre.Y, Centre.Z, Velocity.X, Velocity.Y, Velocity.Z, Height,
            View.X, View.Y, View.Z, Fov, Rotation.Yaw, Rotation.Pitch,
            int32(bGround), int32(Player.IsDodging()), int32(bSupport), FloorZ,
            int32(bAbove), bAbove ? Hit.ImpactPoint.Z : 0., *GetNameSafe(Clip),
            Instance ? Instance->GetCurrentTime() : -1.f, *Left, *Right, *Hips, *Hand);
    }

    // Solo il submix del mondo di prova. Il renderer offline non apre l'uscita audio.
    struct FRoomMix
    {
        FString Path;
        const FAudioDevice* StartedOn = nullptr;

        bool Configure(FString UserDir)
        {
            FPaths::NormalizeDirectoryName(UserDir);
            const FString& Profile = EidolonCampaignProbe::Get().Profile;
            const FString Parent = FPaths::GetCleanFilename(FPaths::GetPath(UserDir));
            const FString Saved = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir());
            if (UserDir.Contains(TEXT("..")) || FPaths::GetCleanFilename(UserDir) != TEXT("Utente")
                || (Parent != TEXT("QA_Editor_") + Profile && Parent != TEXT("QA_Win64_") + Profile)
                || !FPaths::IsSamePath(Saved, UserDir / TEXT("Saved"))) return false;
            Path = Saved / TEXT("MixQA.f32");
            return !IFileManager::Get().FileExists(*Path);
        }

        bool Begin(UWorld& World, double Time)
        {
            if (Path.IsEmpty()) return true;
            FAudioDevice* Device = World.GetAudioDeviceRaw();
            if (!Device || StartedOn || !FApp::IsAudioMuted() || !Device->IsNonRealtime()
                || Device->GetRenderMode() != Audio::EDeviceRenderMode::Deterministic) return false;
            StartedOn = Device;
            Device->StartRecording(nullptr, 80.f);
            UE_LOG(LogTemp, Display, TEXT("PD_MIX start t=%.6f offline=1 mute=1 run=%s"),
                Time, *EidolonCampaignProbe::Get().Run);
            return true;
        }

        bool End(UWorld* World, double Time, bool bKeep)
        {
            if (!StartedOn) return Path.IsEmpty() || !bKeep;
            FAudioDevice* Device = World ? World->GetAudioDeviceRaw() : nullptr;
            if (Device != StartedOn) return false;
            StartedOn = nullptr;
            float Channels = 0.f, Rate = 0.f;
            const auto& Data = Device->StopRecording(nullptr, Channels, Rate);
            if (!bKeep) return true;
            if (Channels != 2.f || (Rate != 48000.f && Rate != 44100.f) || Data.Num() <= 0
                || Data.Num() % 2 != 0 || !FApp::IsAudioMuted() || !Device->IsNonRealtime()) return false;
            const int64 Size = int64(Data.Num()) * sizeof(float);
            const TArrayView64<const uint8> Bytes(reinterpret_cast<const uint8*>(Data.GetData()), Size);
            if (!FFileHelper::SaveArrayToFile(Bytes, *Path, &IFileManager::Get(), FILEWRITE_NoReplaceExisting)
                || IFileManager::Get().FileSize(*Path) != Size) return false;
            const FString Digest = FSHA1::HashBuffer(Data.GetData(), Size).ToString();
            UE_LOG(LogTemp, Display, TEXT("PD_MIX stop t=%.6f channels=2 hz=%d frames=%d sha1=%s run=%s"),
                Time, int32(Rate), Data.Num() / 2, *Digest, *EidolonCampaignProbe::Get().Run);
            return true;
        }
    };

    struct FRun
    {
        FString Route;
        FRoomMix Mix;
        FKey Held;
        TWeakObjectPtr<UWorld> Scene;
        TWeakObjectPtr<AStaticMeshActor> Gate;
        TWeakObjectPtr<AEidolonFirstDescentCrawler> Enemy;
        double Time = 0., Ready = 0., NextKey = 0., NextShot = 0., NextLog = 0.;
        double WalkStart = -1., WallStart = 0., ExitAt = -1., StepStart = 0.;
        int32 LastChapter = -1, LastCursor = -1, Enemies = 0, Defeated = 0, Shots = 0;
        bool bStarted = false, bFinished = false, bSeries = false, bWalkingDone = false;
        bool bJumpPressed = false, bAirborne = false, bLanded = false, bDodgePressed = false;
        bool bDodged = false, bCrossed = false, bWindup = false, bClosed = false;
        bool bGamepad = false, bMeasures = false;
        int32 Hits = 0, Mark = 0, Pass = 0, WakeAttempts = 0;
        double StartClock = 0.;
        float LastHp = 1.f;
        double DeathAt = -1.;
        bool bRestart = false, bReturned = false;
        FVector GroundStart = FVector::ZeroVector, Checkpoint = FVector::ZeroVector;

        bool IsResume() const { return Route.StartsWith(TEXT("Ripresa")); }

        void Finish(bool bSuccess, const TCHAR* Reason)
        {
            if (bFinished) return;
            bFinished = true;
            if (!Mix.End(Scene.Get(), Time, bSuccess) && bSuccess)
            {
                bSuccess = false;
                Reason = TEXT("mix_capture");
            }
            UE_LOG(LogTemp, Display, TEXT("EIDOLON_WIN route=%s result=%s reason=%s elapsed=%.3f ")
                TEXT("enemies=%d defeated=%d jump=%d land=%d dodge=%d crossed=%d requests=%d"),
                *Route, bSuccess ? TEXT("PASS") : TEXT("FAIL"), Reason, Time, Enemies, Defeated,
                int32(bAirborne), int32(bLanded), int32(bDodged), int32(bCrossed), Shots);
            FPlatformMisc::RequestExit(false);
        }

        void Capture(const TCHAR* Label)
        {
            if (FScreenshotRequest::IsScreenshotRequested()) return;
            const FString Name = FString::Printf(TEXT("Eidolon_%s_%04d_%s"), *Route, ++Shots, Label);
            const FString Folder = FPaths::ScreenShotDir();
            IFileManager::Get().MakeDirectory(*Folder, true);
            FScreenshotRequest::RequestScreenshot(Folder / Name, false, false, false, FIntRect(), true);
            UE_LOG(LogTemp, Display, TEXT("PD_SHOT request=%s t=%.4f frame=%llu"),
                *Name, Time, static_cast<unsigned long long>(GFrameCounter));
        }

        bool Press(APlayerController& PC, const FKey& Key, double Cooldown)
        {
            if (Held.IsValid() || Time < NextKey) return false;
            Held = Key;
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key, IE_Pressed, 1.f));
            UE_LOG(LogTemp, Display, TEXT("PD_INPUT key=%s t=%.4f"), *Key.ToString(), Time);
            NextKey = Time + Cooldown;
            return true;
        }

        void OnDefeated(AEidolonArenaEnemy& Target)
        {
            if (Enemy.Get() != &Target || Target.GetHealth() > 0.f) return;
            ++Defeated;
            UE_LOG(LogTemp, Display, TEXT("PD_DEFEAT id=%u t=%.4f"), Target.GetUniqueID(), Time);
            Enemy.Reset();
        }

        void ObserveEnemy(AEidolonFirstDescentCrawler* Crawler)
        {
            if (!Crawler || Enemy.Get() == Crawler) return;
            Enemy = Crawler;
            ++Enemies;
            Crawler->OnEncounterDefeated.AddRaw(this, &FRun::OnDefeated);
            const FVector At = Crawler->GetActorLocation();
            UE_LOG(LogTemp, Display, TEXT("PD_ENEMY id=%u t=%.4f x=%.1f y=%.1f rig=%d"),
                Crawler->GetUniqueID(), Time, At.X, At.Y, int32(Crawler->HasStrikeRig()));
            if (!Crawler->HasStrikeRig()) Finish(false, TEXT("rig"));
        }

        void Fight(AEidolonCharacter& Player, const FDrive& Drive)
        {
            auto* Crawler = Enemy.Get();
            if (!Crawler) return;
            const FVector ToEnemy = Crawler->GetActorLocation() - Player.GetActorLocation();
            const double Yaw = ToEnemy.Rotation().Yaw;
            const bool bFacing = FVector::DotProduct(Player.GetActorForwardVector(), ToEnemy.GetSafeNormal2D()) > 0.6;
            Drive.Move(Yaw, !bFacing || ToEnemy.Size2D() > 182. ? 170. : 0., Yaw);
            if (Crawler->IsPreparingAttack() && !bWindup)
            {
                bWindup = true;
                Capture(TEXT("Preavviso"));
            }
            if (bFacing && ToEnemy.Size() < 235.)
                Press(Drive.PC, bGamepad ? EKeys::Gamepad_RightShoulder : EKeys::LeftMouseButton, .6);
        }

        void Approach(const AEidolonGameMode& Mode, AEidolonCharacter& Player, const FDrive& Drive, bool bFloor)
        {
            const AActor* Goal = Mode.FirstDescentDestination();
            if (!Goal) return;
            const FVector ToGoal = Goal->GetActorLocation() - Player.GetActorLocation();
            const double Yaw = ToGoal.Rotation().Yaw;
            const double Range = ToGoal.Size2D();
            // Il passaggio lascia 33 cm liberi per lato. Allineamento prima del varco.
            if (bFloor && !bCrossed && Goal->GetActorLocation().X > 2000.)
            {
                const FVector ToCenter = FVector(1800., 500., 98.) - Player.GetActorLocation();
                if (ToCenter.X > 10. || FMath::Abs(ToCenter.Y) > 15.)
                {
                    Drive.Move(ToCenter.Rotation().Yaw, FMath::Min(250., ToCenter.Size2D() * 4.), 0.);
                    return;
                }
            }
            if (Range > 145.)
                Drive.Move(Yaw, FMath::Clamp((Range - 115.) * 3., 75., 360.), Yaw);
            else
            {
                Drive.Move(Yaw, 0., Yaw);
                if (Time - StepStart > 1.25 && Player.GetCharacterMovement()->IsMovingOnGround())
                    Press(Drive.PC, bGamepad ? EKeys::Gamepad_FaceButton_Left : EKeys::E, 1.4);
            }
        }

        bool Traverse(AEidolonCharacter& Player, const FDrive& Drive)
        {
            const FVector Here = Player.GetActorLocation();
            const auto* Movement = Player.GetCharacterMovement();
            if (!bJumpPressed)
            {
                if (Here.X < 240.)
                    Drive.Move(0., 155., 0.);
                else if (Movement->IsMovingOnGround())
                    bJumpPressed = Press(Drive.PC, bGamepad ? EKeys::Gamepad_FaceButton_Bottom : EKeys::SpaceBar, .4);
            }
            else if (!bLanded)
            {
                if (!bAirborne && Movement->IsFalling() && Player.GetVelocity().Z > 0.)
                {
                    bAirborne = true;
                    UE_LOG(LogTemp, Display, TEXT("PD_JUMP t=%.4f vz=%.2f gravity=%.2f"), Time,
                        Player.GetVelocity().Z, Movement->GetGravityZ());
                    Capture(TEXT("Stacco"));
                }
                if (bAirborne && Movement->IsMovingOnGround())
                {
                    bLanded = true;
                    UE_LOG(LogTemp, Display, TEXT("PD_LAND t=%.4f x=%.2f z=%.2f"), Time, Here.X, Here.Z);
                    Capture(TEXT("Atterraggio"));
                }
            }
            else if (!bDodgePressed)
            {
                Drive.Move(0., 160., 0.);
                if (Here.X >= 450. && Movement->IsMovingOnGround())
                    bDodgePressed = Press(Drive.PC, bGamepad ? EKeys::Gamepad_FaceButton_Right : EKeys::Q, .4);
            }
            else if (Player.IsDodging())
            {
                if (!bDodged && Player.GetVelocity().Size2D() > 425.)
                {
                    bDodged = true;
                    UE_LOG(LogTemp, Display, TEXT("PD_DODGE t=%.4f x=%.2f v=%.2f"),
                        Time, Here.X, Player.GetVelocity().Size2D());
                    Capture(TEXT("Schivata"));
                }
            }
            else if (bDodged && Movement->IsMovingOnGround()) return true;
            return false;
        }

        void Recovery(AEidolonCharacter& Player, const FDrive& Drive)
        {
            // Si espone Kael allo Strisciante reale. Nessuna chiamata diretta a danni o ricarica.
            if (!Gate.IsValid() || !Gate->GetActorEnableCollision() || LastChapter != 2 || LastCursor != 2
                || Defeated != 0 || !Enemy.IsValid()) return Finish(false, TEXT("checkpoint_state"));
            const FVector Here = Player.GetActorLocation();
            const float Fraction = Player.GetHealthFraction();
            if (bReturned)
            {
                if (Player.IsDefeated() || Enemies != 2) return Finish(false, TEXT("second_life"));
                if (ExitAt < 0.)
                {
                    if (GroundStart.IsZero())
                    {
                        if (!Player.GetCharacterMovement()->IsMovingOnGround()) return;
                        if (FVector::Dist2D(Here, Checkpoint) > 40. || Fraction < .999f)
                            return Finish(false, TEXT("checkpoint_position"));
                        GroundStart = Here;
                        Capture(TEXT("Rientro"));
                        UE_LOG(LogTemp, Display, TEXT("PD_RETURN t=%.4f x=%.2f y=%.2f z=%.2f hp=%.3f distance=%.2f gate=closed"),
                            Time, Here.X, Here.Y, Here.Z, Fraction, FVector::Dist2D(Here, Checkpoint));
                    }
                    const double Moved = Here.X - GroundStart.X;
                    if (Moved >= 100. && Player.GetCharacterMovement()->IsMovingOnGround() &&
                        Player.GetLastMovementInputVector().X > 0. && Player.GetVelocity().X > 0.)
                    {
                        UE_LOG(LogTemp, Display, TEXT("PD_CONTROL t=%.4f delta=%.2f v=%.2f"), Time, Moved, Player.GetVelocity().X);
                        Capture(TEXT("Controllo"));
                        ExitAt = Time + 1.;
                    }
                    else Drive.Move(0., 120., 0.);
                }
                return;
            }
            if (Enemies != 1 || Fraction > LastHp) return Finish(false, TEXT("unexpected_heal"));
            if (Fraction < LastHp)
            {
                ++Hits;
                UE_LOG(LogTemp, Display, TEXT("PD_DAMAGE hit=%d t=%.4f from=%.3f to=%.3f enemy=%u"),
                    Hits, Time, LastHp, Fraction, Enemy->GetUniqueID());
                LastHp = Fraction;
            }
            if (Player.IsDefeated())
            {
                if (Hits < 2 || Fraction > 0.f) return Finish(false, TEXT("unexpected_death"));
                if (DeathAt < 0.)
                {
                    DeathAt = Time;
                    Capture(TEXT("Sconfitta"));
                    UE_LOG(LogTemp, Display, TEXT("PD_DEATH t=%.4f hits=%d chapter=2 cursor=2 gate=closed"), Time, Hits);
                }
                if (!bRestart && Time >= DeathAt + 1.5)
                    bRestart = Press(Drive.PC, bGamepad ? EKeys::Gamepad_FaceButton_Top : EKeys::R, 1.);
                return;
            }
            const FVector Offset = Enemy->GetActorLocation() - Here;
            const double TargetYaw = Offset.Rotation().Yaw;
            Drive.Move(TargetYaw, Offset.Size2D() > 118. ? 132. : 0., TargetYaw);
        }

        void Minute(const AEidolonGameMode& Mode, AEidolonCharacter& Player, const FDrive& Drive)
        {
            // Le regole dello scenario e l'attivazione dello Strisciante appartengono al gioco.
            // Se la variante isolata manca o compare un nemico prima del tempo, la prova fallisce.
            const FVector Position = Player.GetActorLocation();
            if (!bWalkingDone)
            {
                if (Enemies) return Finish(false, TEXT("early_spawn"));
                if (WalkStart < 0.)
                {
                    const FVector Delta = FVector(1100., 500., 98.) - Position;
                    if (Delta.Size2D() > 4.)
                    {
                        Drive.Move(Delta.Rotation().Yaw, FMath::Min(155., Delta.Size2D() * 3.), 0.);
                        return;
                    }
                    if (Player.GetVelocity().Size2D() > 3.) return;
                    WalkStart = Time;
                    WallStart = FPlatformTime::Seconds();
                }
                const double Elapsed = Time - WalkStart;
                Sample(Player, Drive.PC, Elapsed, FPlatformTime::Seconds() - WallStart, Enemy.IsValid());
                const FCommand Command = Walk(Elapsed + Drive.Dt * .5);
                Drive.Move(Command.Yaw, Command.Speed, Command.Yaw);
                if (Elapsed < 15.) return;
                bWalkingDone = true;
                if (Route == TEXT("Movimento"))
                {
                    UE_LOG(LogTemp, Display, TEXT("PD_MOV_END t=%.4f duration=%.4f wall=%.4f"),
                        Time, Elapsed, FPlatformTime::Seconds() - WallStart);
                    Capture(TEXT("Arresto"));
                    ExitAt = Time + 1.;
                }
                else UE_LOG(LogTemp, Display, TEXT("PD_WAIT_ENCOUNTER t=%.4f"), Time);
                return;
            }
            if (!Enemies) return Wake(Mode, Player, Drive);
            if (Enemy.IsValid()) return Fight(Player, Drive);
            if (Defeated != 1 || Gate->GetActorEnableCollision())
                return Finish(false, TEXT("missing_defeat"));
            if (!bCrossed)
            {
                const FVector Delta = FVector(1810., 500., 98.) - Position;
                if (FMath::Abs(Delta.Y) > 10. || Delta.X > 15.)
                    Drive.Move(Delta.Rotation().Yaw, FMath::Min(160., Delta.Size2D() * 3.), 0.);
                else Drive.Move(0., 130., 0.);
                return;
            }

            // Si torna indietro usando gli assi, poi si ripassa senza un secondo credito.
            const bool bReturn = Pass == 1;
            if (bReturn ? Position.X > 1900. : Position.X < 2160.)
            {
                Drive.Move(bReturn ? 180. : 0., 125., 0.);
                return;
            }
            if (!Player.GetCharacterMovement()->IsMovingOnGround()) return;
            const TCHAR* Label = Pass == 0 ? TEXT("outbound") : bReturn ? TEXT("inside") : TEXT("outside");
            UE_LOG(LogTemp, Display, TEXT("PD_REPASS step=%s t=%.4f x=%.2f y=%.2f wall=%.4f"),
                Label, Time, Position.X, Position.Y, FPlatformTime::Seconds() - StartClock);
            Capture(Label);
            if (++Pass == 3) ExitAt = Time + 2.;
        }

        void Wake(const AEidolonGameMode& Mode, AEidolonCharacter& Player, const FDrive& Drive)
        {
            // Si legge lo stesso suggerimento di gioco mostrato al giocatore.
            // La prova rimane compilabile anche su una base senza la variante S1.
            const FVector Here = Player.GetActorLocation();
            if (WakeAttempts == 0)
            {
                if (!Mode.GetPrompt().EndsWith(TEXT("(E / X).")))
                {
                    if (Time > WalkStart + 19.) Finish(false, TEXT("not_ready"));
                    return;
                }
                if (Mark < static_cast<int32>(UE_ARRAY_COUNT(Survey)))
                {
                    const auto& Target = Survey[Mark];
                    const FVector Delta = FVector(Target.X, Target.Y, Here.Z) - Here;
                    if (Delta.Size2D() > 8.)
                    {
                        Drive.Move(Delta.Rotation().Yaw, FMath::Min(Target.Speed, Delta.Size2D() * 3.), Target.ViewYaw);
                        return;
                    }
                    ++Mark;
                    UE_LOG(LogTemp, Display, TEXT("PD_SURVEY step=%d t=%.4f x=%.2f y=%.2f"), Mark, Time, Here.X, Here.Y);
                    Capture(TEXT("Sala"));
                    return;
                }
            }
            Drive.Move(0., 0., 0.);
            if (Time < NextKey) return;
            if (WakeAttempts >= 3) return Finish(false, TEXT("no_spawn"));
            if (Player.GetVelocity().Size2D() > 3. || !Player.GetCharacterMovement()->IsMovingOnGround()
                || FVector::Dist2D(Here, FVector(1500., 500., Here.Z)) <= 92.) return;
            if (Press(Drive.PC, bGamepad ? EKeys::Gamepad_FaceButton_Left : EKeys::E, 1.3))
                ++WakeAttempts;
        }

        void Tick(UWorld* World, ELevelTick TickType, float Dt)
        {
            if (bFinished || !World || World->WorldType != EWorldType::Game || !World->HasBegunPlay()
                || TickType != LEVELTICK_All || Dt <= 0.f) return;
            Time += Dt;
            if (Time > 210.) return Finish(false, TEXT("timeout"));
            auto* PC = World->GetFirstPlayerController();
            auto* Player = PC ? Cast<AEidolonCharacter>(PC->GetPawn()) : nullptr;
            auto* Input = PC ? Cast<UEnhancedPlayerInput>(PC->PlayerInput.Get()) : nullptr;
            auto* Mode = World->GetAuthGameMode<AEidolonGameMode>();
            auto* Instance = World->GetGameInstance();
            const auto* State = Instance ? Instance->GetSubsystem<UEidolonCampaignSubsystem>() : nullptr;
            if (!Player || !Input || !Mode || !State || !PC->IsLocalController()) return;
            if (Held.IsValid())
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Held, IE_Released, 0.f));
                Held = FKey();
            }
            const bool bFloor = Mode->IsA<AEidolonAbyssFloorGameMode>();
            const bool bMovementOnly = Route == TEXT("Movimento");
            const bool bMinute = Route == TEXT("Minuto") || bMovementOnly;
            const bool bRecover = Route == TEXT("Rientro");
            if (Scene.Get() != World)
            {
                const FString Level = World->GetPackage()->GetName();
                if (bFloor ? Level != TEXT("/Game/Eidolon/Maps/AbyssFloor001") :
                    (!Mode->IsA<AEidolonValdrisPrologueGameMode>() || Level != TEXT("/Game/Eidolon/Maps/ValdrisPrologue")))
                    return Finish(false, TEXT("map"));
                if (!bStarted)
                {
                    const bool bOccupied = UGameplayStatics::DoesSaveGameExist(EidolonCampaignProbe::Get().Slot, 0);
                    if (bOccupied != IsResume() || bMinute != bFloor) return Finish(false, TEXT("start"));
                    StartClock = FPlatformTime::Seconds();
                    bStarted = true;
                }
                else if (bMinute || IsResume()) return Finish(false, TEXT("travel"));
                if (bRecover && bRestart)
                {
                    if (!bFloor || bReturned || DeathAt < 0.) return Finish(false, TEXT("restart_travel"));
                    bReturned = true;
                    Enemy.Reset();
                    int32 Found = 0;
                    for (TActorIterator<ATargetPoint> It(World); It; ++It)
                    {
                        if (It->ActorHasTag(TEXT("checkpoint_abyss_001")))
                        {
                            Checkpoint = It->GetActorLocation();
                            ++Found;
                        }
                    }
                    if (Found != 1) return Finish(false, TEXT("marker"));
                }
                Scene = World;
                Gate.Reset();
                if (bFloor)
                {
                    for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
                        if (It->ActorHasTag(TEXT("abyss_001_combat_gate"))) Gate = *It;
                    if (!Gate.IsValid() || !Gate->GetActorEnableCollision()) return Finish(false, TEXT("gate_initial"));
                    bClosed = true;
                }
                UE_LOG(LogTemp, Display, TEXT("PD_MAP name=%s t=%.4f"), *Level, Time);
                if (!Mix.Begin(*World, Time)) return Finish(false, TEXT("mix_device"));
                Ready = Time + 1.5;
                NextShot = NextLog = Ready;
                LastCursor = -1;
            }
            if (Time < Ready) return;
            if (!HasBody(*Player) || HasCube(*Player)) return Finish(false, TEXT("kael"));
            if (Player->IsDefeated() && !(bRecover && bFloor)) return Finish(false, TEXT("defeat"));
            const FVector Here = Player->GetActorLocation();
            const int32 Chapter = State->CurrentChapter().Id;
            const int32 Cursor = State->GetFirstDescentCursor();
            if (bMinute && (Chapter != 1 || Cursor != 0 || !bFloor || !Gate.IsValid()
                || Gate->GetActorEnableCollision() != (Defeated == 0)))
                return Finish(false, TEXT("motion_state"));
            if (bMeasures && bMinute)
                MeasurePose(*Player, *PC, Time, FPlatformTime::Seconds() - StartClock);
            if (Chapter != LastChapter || Cursor != LastCursor)
            {
                LastChapter = Chapter;
                LastCursor = Cursor;
                StepStart = Time;
                UE_LOG(LogTemp, Display, TEXT("PD_STEP chapter=%d cursor=%d t=%.4f"), Chapter, Cursor, Time);
                Capture(*FString::Printf(TEXT("C%02d_P%02d"), Chapter, Cursor));
            }
            if (Time >= NextLog)
            {
                UE_LOG(LogTemp, Display, TEXT("PD_TRACE t=%.4f x=%.2f y=%.2f z=%.2f speed=%.1f hp=%.2f floor=%d frame=%llu"),
                    Time, Here.X, Here.Y, Here.Z, Player->GetVelocity().Size2D(), Player->GetHealthFraction(),
                    int32(bFloor), static_cast<unsigned long long>(GFrameCounter));
                NextLog = Time + (bFloor && !bLanded ? .025 : .2);
            }
            if (Time >= NextShot)
            {
                Capture(bFloor ? TEXT("Abisso") : TEXT("Valdris"));
                NextShot = Time + (bSeries ? .095 : 3.);
            }
            if (ExitAt >= 0.)
            {
                if (Time >= ExitAt)
                    Finish(true, TEXT("input_path"));
                return;
            }
            if (IsResume())
            {
                const bool bGuild = Route == TEXT("RipresaGilda");
                if (!(bGuild ? Chapter == 2 && Cursor == 1 : Chapter == 3 && Cursor == 7 && State->HasVeyrEvidence()))
                    return Finish(false, TEXT("restore"));
                ExitAt = Time + 2.;
                return;
            }
            const FDrive Drive{*PC, *Input, Dt};
            if (bFloor)
            {
                if (!Gate.IsValid()) return Finish(false, TEXT("gate_lost"));
                if (bMinute && Here.X >= 1950. && Here.X <= 2110. && FMath::Abs(Here.Y - 500.) > 33.)
                    return Finish(false, TEXT("off_axis"));
                if (!bCrossed && Here.X >= 2055.)
                {
                    if (!bClosed || Gate->GetActorEnableCollision() || FMath::Abs(Here.Y - 500.) > 33.)
                        return Finish(false, TEXT("crossing"));
                    if (bMinute && (Defeated != 1 || Time < 60. || FPlatformTime::Seconds() - StartClock < 60.))
                        return Finish(false, TEXT("early_exit"));
                    bCrossed = true;
                    UE_LOG(LogTemp, Display, TEXT("PD_GATE t=%.4f x=%.2f y=%.2f defeated=%d"), Time, Here.X, Here.Y, Defeated);
                    Capture(TEXT("Cancello"));
                }
                for (TActorIterator<AEidolonFirstDescentCrawler> It(World); It; ++It)
                {
                    if (It->IsActorBeingDestroyed()) continue;
                    if (Enemy.IsValid() && Enemy.Get() != *It) return Finish(false, TEXT("overlap"));
                    ObserveEnemy(*It);
                }
                if (bFinished) return;
                if (bRecover)
                {
                    if (Cursor == 1 && !bRestart && !Enemies) return Approach(*Mode, *Player, Drive, true);
                    return Recovery(*Player, Drive);
                }
                if (bMinute && (Enemies > 1 || ((!bWalkingDone || bMovementOnly || !WakeAttempts) && Enemies))) return Finish(false, TEXT("spawn"));
                if (!bDodged || Player->IsDodging() || Player->GetCharacterMovement()->IsFalling())
                {
                    if (!Traverse(*Player, Drive)) return;
                }
                if (bMinute) return Minute(*Mode, *Player, Drive);
                if (Enemy.IsValid()) return Fight(*Player, Drive);
            }
            else if ((Route == TEXT("Gilda") && Chapter == 2 && Cursor == 1)
                || (Route == TEXT("Noah") && Chapter == 3 && Cursor == 7 && State->HasVeyrEvidence()))
            {
                if (Route == TEXT("Noah") && (Enemies != 2 || Defeated != 2 || !bCrossed || !bDodged))
                    return Finish(false, TEXT("incomplete"));
                ExitAt = Time + 2.;
                return;
            }
            Approach(*Mode, *Player, Drive, bFloor);
        }
    };

    static FDelayedAutoRegisterHelper Install(EDelayedRegisterRunPhase::EndOfEngineInit, []
    {
        const TCHAR* Args = FCommandLine::Get();
        FString Route, UserDir;
        if (!FApp::IsGame() || IsRunningCommandlet() || !FParse::Value(Args, TEXT("EidolonQA="), Route)
            || !FParse::Value(Args, TEXT("-UserDir="), UserDir) || UserDir.Len() < 4
            || (!UserDir.StartsWith(TEXT("D:/")) && !UserDir.StartsWith(TEXT("D:\\")))
            || !FParse::Param(Args, TEXT("unattended")) || !FParse::Param(Args, TEXT("RenderOffscreen"))
            || EidolonCampaignProbe::Get().Slot.IsEmpty() || FParse::Param(Args, TEXT("EnableSound"))
            || FParse::Param(Args, TEXT("EidolonProvaKael")) || FParse::Param(Args, TEXT("EidolonValdrisRegister"))
            || FParse::Param(Args, TEXT("EidolonValdrisResume"))) return;
        if (Route != TEXT("Gilda") && Route != TEXT("RipresaGilda") && Route != TEXT("Noah")
            && Route != TEXT("RipresaNoah") && Route != TEXT("Minuto") && Route != TEXT("Rientro")
            && Route != TEXT("Movimento")) return;
        static FRun Run;
        const bool bNoSound = FParse::Param(Args, TEXT("NoSound"));
        if (FParse::Param(Args, TEXT("EidolonMixQA")))
        {
            if (Route != TEXT("Minuto") || bNoSound || !FApp::IsAudioMuted()
                || !FParse::Param(Args, TEXT("DeterministicAudio")) || !Run.Mix.Configure(UserDir)) return;
        }
        else if (!bNoSound) return;
        Run.Route = Route;
        Run.bSeries = FParse::Param(Args, TEXT("EidolonSerie"));
        Run.bGamepad = FParse::Param(Args, TEXT("EidolonGamepadQA"));
        Run.bMeasures = FParse::Param(Args, TEXT("EidolonRilievi"));
        UE_LOG(LogTemp, Display, TEXT("PD_DRIVER mode=assisted route=%s pad_buttons=%d"),
            *Route, int32(Run.bGamepad));
        FWorldDelegates::OnWorldPreActorTick.AddRaw(&Run, &FRun::Tick);
    });
}
#endif
