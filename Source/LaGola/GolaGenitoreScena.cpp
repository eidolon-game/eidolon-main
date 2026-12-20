// Una sola figura di scena. Identita, luogo e momento della caduta spettano al chiamante.
#include "GolaGameMode.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"

extern void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

namespace GolaGenitorePrivato
{
	static const FName Isaia(TEXT("GolaGenitoreScena_Isaia"));
	static const FName Eva(TEXT("GolaGenitoreScena_Eva"));
	static const FName Ferito(TEXT("GolaGenitoreScena_Ferito"));
	static const FName Caduto(TEXT("GolaGenitoreScena_Caduto"));

	static ASkeletalMeshActor* Cerca(AGolaGameMode* GM)
	{
		// I normali familiari della casa e le comparse della folla possono usare lo stesso corpo.
		for (const TArray<AActor*>* Lista : { &GM->InteriorActors, &GM->FloorActors })
			for (AActor* Figura : *Lista)
				if (IsValid(Figura) && !Figura->IsActorBeingDestroyed() &&
					(Figura->ActorHasTag(Isaia) || Figura->ActorHasTag(Eva)))
					return Cast<ASkeletalMeshActor>(Figura);
		return nullptr;
	}

	static const TCHAR* Modello(bool bIsaia)
	{
		return bIsaia ? TEXT("Cittadino_1") : TEXT("Cittadino_2");
	}

	static UAnimSequence* Posa(USkeletalMesh* Corpo, const TCHAR* Id, const TCHAR* Ruolo)
	{
		if (!IsValid(Corpo) || !Corpo->GetSkeleton()) return nullptr;
		const FString Percorso = FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_%s.A_%s_%s"),
			Id, Id, Ruolo, Id, Ruolo);
		UAnimSequence* Clip = LoadObject<UAnimSequence>(nullptr, *Percorso, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!IsValid(Clip) || Clip->GetSkeleton() != Corpo->GetSkeleton() || Clip->GetPlayLength() <= 0.f)
			return nullptr;
#if WITH_EDITOR
		Clip->WaitOnExistingCompression(true);
		if (!Clip->IsCompressedDataValid()) return nullptr;
#endif
		return Clip;
	}
}

AActor* GolaGenitoreScena(AGolaGameMode* GM, const FVector& Suolo, bool bIsaia, bool bFerito, bool bInterno)
{
	using namespace GolaGenitorePrivato;
	if (!IsValid(GM) || !GM->GetWorld() || Suolo.ContainsNaN()) return nullptr;

	TArray<AActor*>& Attori = bInterno ? GM->InteriorActors : GM->FloorActors;
	const FName Identita = bIsaia ? Isaia : Eva;
	ASkeletalMeshActor* Precedente = Cerca(GM);
	const bool bRiusa = Precedente && IsValid(Precedente->GetSkeletalMeshComponent()) &&
		Precedente->ActorHasTag(Identita) && Attori.Contains(Precedente);
	if (bRiusa && (Precedente->ActorHasTag(Caduto) || Precedente->ActorHasTag(Ferito) == bFerito))
	{
		// Una richiesta ripetuta non riavvia l'attesa e non interrompe la caduta.
		if (!Precedente->ActorHasTag(Caduto))
		{
			Precedente->SetActorLocation(Suolo);
			GolaGroundRig(Precedente, Suolo.Z);
		}
		return Precedente;
	}

	const TCHAR* Id = Modello(bIsaia);
	USkeletalMesh* Corpo = bRiusa ? Precedente->GetSkeletalMeshComponent()->GetSkeletalMeshAsset() :
		LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"),
			Id, Id, Id), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UAnimSequence* Clip = Posa(Corpo, Id, bFerito ? TEXT("Hurt") : TEXT("Idle"));
	if (!Clip)
	{
		UE_LOG(LogTemp, Warning, TEXT("[GENITORE] Corpo o posa non validi per %s, ferito=%d"), Id, int32(bFerito));
		return nullptr;
	}

	ASkeletalMeshActor* Figura = bRiusa ? Precedente :
		GM->GetWorld()->SpawnActor<ASkeletalMeshActor>(Suolo, FRotator(0., -130., 0.));
	if (!Figura) return nullptr;
	USkeletalMeshComponent* Parte = Figura->GetSkeletalMeshComponent();
	if (!IsValid(Parte))
	{
		if (!bRiusa) Figura->Destroy();
		return nullptr;
	}
	if (!bRiusa)
	{
		Figura->SetActorTickEnabled(false);
		Figura->SetActorEnableCollision(false);
		Parte->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Parte->SetGenerateOverlapEvents(false);
		Parte->SetSkeletalMesh(Corpo);
		const double Altezza = Corpo->GetImportedBounds().BoxExtent.Z * 2.;
		if (Altezza >= 1. && Altezza <= 2.5) Figura->SetActorScale3D(FVector(100.));
		Parte->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		Figura->Tags.Add(Identita);
		Figura->Tags.Add(TEXT("GolaNoTerreno"));
		if (Precedente)
		{
			GM->InteriorActors.Remove(Precedente);
			GM->FloorActors.Remove(Precedente);
			Precedente->Destroy();
		}
		Attori.AddUnique(Figura);
	}
	else Figura->SetActorLocation(Suolo);
	GolaGroundRig(Figura, Suolo.Z);
	Parte->PlayAnimation(Clip, !bFerito);
	if (bFerito)
	{
		// Mantieni una posa intermedia invece di ripetere il sussulto.
		Parte->SetPosition(Clip->GetPlayLength() * 0.5f, false);
		Parte->Stop();
		Figura->Tags.AddUnique(Ferito);
	}
	else Figura->Tags.Remove(Ferito);
	return Figura;
}

void GolaGenitoreCade(AGolaGameMode* GM)
{
	using namespace GolaGenitorePrivato;
	if (!IsValid(GM) || !GM->GetWorld()) return;
	ASkeletalMeshActor* Figura = Cerca(GM);
	if (!Figura || Figura->ActorHasTag(Caduto)) return;
	USkeletalMeshComponent* Parte = Figura->GetSkeletalMeshComponent();
	if (!IsValid(Parte)) return;
	const TCHAR* Id = Modello(Figura->ActorHasTag(Isaia));
	UAnimSequence* Clip = Posa(Parte->GetSkeletalMeshAsset(), Id, TEXT("Death"));
	if (!Clip)
	{
		UE_LOG(LogTemp, Warning, TEXT("[GENITORE] Caduta non valida per %s"), Id);
		return;
	}
	Parte->PlayAnimation(Clip, false);
	Figura->Tags.AddUnique(Caduto);
}
