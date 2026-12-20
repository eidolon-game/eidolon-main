// La scena si svolge sulla Balza delle Corde dopo i gesti del gigante.
// Il personaggio resta dov'è. La camera torna al proprietario prima del cambio di stanza.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaAnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

extern FVector GolaCordeArrivo();
extern void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

bool GolaNerysAttende(const AGolaGameMode* GM)
{
	if (!GM || !GM->Flags.Contains(TEXT("nerys_libera")) ||
		GM->Flags.Contains(TEXT("nerys_denunciata")) || GM->Flags.Contains(TEXT("nerys_uccisa"))) return false;
	for (const auto& MzNpc : GM->Npcs)
		if (MzNpc.Id == TEXT("nerys")) return MzNpc.bAlive;
	return false;
}

void GolaNerysChiudi(AGolaGameMode* GM)
{
	if (!GM) return;
	APlayerController* MzPc = UGameplayStatics::GetPlayerController(GM, 0);
	for (int32 I = GM->FloorActors.Num() - 1; I >= 0; --I)
	{
		AActor* Parte = GM->FloorActors[I];
		if (!IsValid(Parte) || !Parte->ActorHasTag(TEXT("NerysBalza"))) continue;
		if (MzPc && MzPc->GetViewTarget() == Parte && MzPc->GetPawn()) MzPc->SetViewTarget(MzPc->GetPawn());
		Parte->Destroy();
		GM->FloorActors.RemoveAtSwap(I);
	}
}

bool GolaNerysBalza(AGolaGameMode* GM, AGolaCharacter* P)
{
	if (!GolaNerysAttende(GM) || !P || !GM->GetWorld()) return false;
	APlayerController* MzPc = Cast<APlayerController>(P->GetController());
	if (!MzPc || !MzPc->IsLocalController() || MzPc->GetViewTarget() != P) return false;
	UWorld* MzMondo = GM->GetWorld();
	const FVector Arrivo = GolaCordeArrivo();
	FCollisionQueryParams Filtro;
	Filtro.AddIgnoredActor(P);
	FHitResult Pavimento;
	// In mezzo ai due argani. Misuriamo la quota delle assi sopra il terreno.
	const FVector Centro = Arrivo + FVector(135, 0, 0);
	if (!MzMondo->LineTraceSingleByChannel(Pavimento, Centro + FVector(0,0,85),
		Centro - FVector(0,0,180), ECC_Visibility, Filtro) ||
		Pavimento.bStartPenetrating || Pavimento.ImpactNormal.Z < 0.8f) return false;
	const FVector Suolo = Pavimento.ImpactPoint;
	const FVector Fuoco = Suolo + FVector(0, 0, 97);
	const FVector Occhio = Suolo + FVector(-218, -55, 126);
	if (MzMondo->LineTraceTestByChannel(Occhio, Fuoco, ECC_Visibility, Filtro)) return false;
	USkeletalMesh* Corpo = LoadObject<USkeletalMesh>(nullptr,
		TEXT("/Game/LaGola/NPC/Umani/SK_Umano_06_Ragazza.SK_Umano_06_Ragazza"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UAnimSequence* Voce = LoadObject<UAnimSequence>(nullptr,
		TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_CivIdle2.A_Umano_CivIdle2"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Voce) Voce = LoadObject<UAnimSequence>(nullptr,
		TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_CivIdle.A_Umano_CivIdle"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Corpo || !Voce || !Corpo->GetSkeleton() || Corpo->GetSkeleton() != Voce->GetSkeleton()) return false;
#if WITH_EDITOR
	Voce->WaitOnExistingCompression(true);
	if (!Voce->IsCompressedDataValid()) return false;
#endif
	ASkeletalMeshActor* Fata = MzMondo->SpawnActor<ASkeletalMeshActor>(Suolo, FRotator(0, (Occhio - Fuoco).Rotation().Yaw - 90., 0));
	if (!Fata) return false;
	USkeletalMeshComponent* Pelle = Fata->GetSkeletalMeshComponent();
	Pelle->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Pelle->SetSkeletalMesh(Corpo);
	Fata->SetActorScale3D(FVector(.86f));
	GolaGroundRig(Fata, Suolo.Z);
	Pelle->SetAnimationMode(EAnimationMode::AnimationBlueprint);
	Pelle->SetAnimInstanceClass(UGolaAnimInstance::StaticClass());
	if (!Voce->IsRooted()) Voce->AddToRoot();
	GolaAnimGioca(Pelle, Voce, true, 0.f);
	ACameraActor* Vista = MzMondo->SpawnActor<ACameraActor>(Occhio, (Fuoco + FVector(0, 30, 0) - Occhio).Rotation());
	if (!Vista) { Fata->Destroy(); return false; }
	Vista->GetCameraComponent()->bConstrainAspectRatio = false;
	Vista->GetCameraComponent()->SetFieldOfView(68.f);
	Fata->Tags.Add(TEXT("NerysBalza"));
	Vista->Tags.Add(TEXT("NerysBalza"));
	GM->FloorActors.Add(Fata);
	GM->FloorActors.Add(Vista);
	MzPc->SetViewTarget(Vista);
	UE_LOG(LogTemp, Display, TEXT("[NERYS] balza corpo=%s posa=%s quota=%.1f"), *Corpo->GetName(), *Voce->GetName(), Suolo.Z);
	return true;
}
