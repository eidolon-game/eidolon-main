// Il corpo di Mira è lo stesso che appare in casa e nel duello anticipato.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

extern void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

AActor* GolaMiraFondo(AGolaGameMode* GM, const FVector& Suolo, bool bRipresa)
{
	if (!GM || !GM->GetWorld() || GM->Flags.Contains(TEXT("mira_morta"))) return nullptr;
	if (GM->FinMiraA.IsValid()) return GM->FinMiraA.Get();
	USkeletalMesh* CorpoMira = LoadObject<USkeletalMesh>(nullptr,
		TEXT("/Game/LaGola/Creatures/Cittadino_4/SK_Cittadino_4.SK_Cittadino_4"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UAnimSequence* CadutaMira = LoadObject<UAnimSequence>(nullptr,
		TEXT("/Game/LaGola/Creatures/Cittadino_4/A_Cittadino_4_Death.A_Cittadino_4_Death"), nullptr, LOAD_NoWarn | LOAD_Quiet);
#if WITH_EDITOR
	if (CadutaMira)
	{
		CadutaMira->WaitOnExistingCompression(true);
		if (!CadutaMira->IsCompressedDataValid()) CadutaMira = nullptr;
	}
#endif
	if (!CorpoMira || !CadutaMira || !CorpoMira->GetSkeleton() ||
		CadutaMira->GetSkeleton() != CorpoMira->GetSkeleton() || CadutaMira->GetPlayLength() <= 0.f)
	{
		UE_LOG(LogTemp, Warning, TEXT("[MIRA_FONDO] KO corpo o posa incompatibile"));
		return nullptr;
	}
	ASkeletalMeshActor* Figura = GM->GetWorld()->SpawnActor<ASkeletalMeshActor>(Suolo, FRotator(0, -130, 0));
	if (!Figura) return nullptr;
	USkeletalMeshComponent* Parte = Figura->GetSkeletalMeshComponent();
	Parte->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Parte->SetGenerateOverlapEvents(false);
	Parte->SetSkeletalMesh(CorpoMira);
	const double MzAltezza = CorpoMira->GetImportedBounds().BoxExtent.Z * 2.;
	if (MzAltezza >= 1. && MzAltezza <= 2.5) Figura->SetActorScale3D(FVector(100.));
	Parte->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	GolaGroundRig(Figura, Suolo.Z);
	Parte->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	Parte->PlayAnimation(CadutaMira, false);
	if (bRipresa)
	{
		Parte->SetPosition(FMath::Max(0.f, CadutaMira->GetPlayLength() - .02f), false);
		Parte->Stop();
	}
	GM->InteriorActors.Add(Figura);
	GM->FinMiraA = Figura;
	UE_LOG(LogTemp, Display, TEXT("[MIRA_FONDO] corpo=%s ripresa=%d posizione=%s"),
		*CorpoMira->GetName(), bRipresa ? 1 : 0, *Suolo.ToCompactString());
	return Figura;
}

void GolaMiraSaluto(AGolaGameMode* GM, AGolaCharacter* P)
{
	if (!GM || !P || !GM->FinMiraA.IsValid() || !GM->InInterior()) return;
	APlayerController* PC = Cast<APlayerController>(P->GetController());
	if (!PC || !PC->IsLocalController() || PC->GetViewTarget() != P) return;
	const FVector Testa = P->GetPawnViewLocation();
	const FVector Punto = GM->FinMiraA->GetActorLocation() + FVector(0, 0, 35);
	FCollisionQueryParams Query;
	Query.AddIgnoredActor(P);
	Query.AddIgnoredActor(GM->FinMiraA.Get());
	if (GM->GetWorld()->LineTraceTestByChannel(Testa, Punto, ECC_Visibility, Query)) return;
	// Un solo orientamento. Nessuna camera permanente e nessun cambio dei comandi.
	FRotator Vista = (Punto - Testa).Rotation();
	Vista.Pitch = FMath::Clamp(Vista.Pitch, -42., 0.);
	PC->SetControlRotation(Vista);
	UE_LOG(LogTemp, Display, TEXT("[MIRA_FONDO] saluto linea_libera=1"));
}
