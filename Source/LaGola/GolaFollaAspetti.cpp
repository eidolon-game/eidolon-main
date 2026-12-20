#include "GolaFollaAspetti.h"
#include "GolaGameMode.h"
#include "GolaAnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/Skeleton.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/PackageName.h"

namespace GolaFolla
{
	static bool Compatibile(const USkeletalMesh* Corpo, const UAnimSequence* Posa)
	{
		return IsValid(Corpo) && IsValid(Posa) && Corpo->GetSkeleton() &&
			Corpo->GetSkeleton() == Posa->GetSkeleton() && Posa->GetPlayLength() > 0.f;
	}

	static UAnimSequence* CaricaPosa(const FString& Percorso)
	{
		if (!FPackageName::DoesPackageExist(Percorso)) return nullptr;
		UAnimSequence* Posa = LoadObject<UAnimSequence>(nullptr, *(Percorso + TEXT(".") + FPackageName::GetShortName(Percorso)));
		if (!Posa) return nullptr;
#if WITH_EDITOR
		Posa->WaitOnExistingCompression(true);
		if (!Posa->IsCompressedDataValid()) return nullptr;
#endif
		return Posa;
	}
}

void UGolaFollaAspetti::Prepara(bool bUmani)
{
	Modelli.Reset();
	TMap<FString, UAnimSequence*> Sequenze;
	auto Aggiungi = [&](const FString& Tipo, bool bUmano, bool bDonna)
	{
		const FString Radice = bUmano ? FString(TEXT("/Game/LaGola/NPC/Umani/")) :
			FString::Printf(TEXT("/Game/LaGola/Creatures/%s/"), *Tipo);
		const FString Pacco = Radice + TEXT("SK_") + Tipo;
		if (!FPackageName::DoesPackageExist(Pacco)) return;
		USkeletalMesh* Corpo = LoadObject<USkeletalMesh>(nullptr, *(Pacco + TEXT(".SK_") + Tipo));
		if (!Corpo || !Corpo->GetSkeleton()) return;
		FGolaModelloFolla Voce;
		Voce.Nome = Tipo;
		Voce.Corpo = Corpo;
		Voce.bUmano = bUmano;
		Voce.bDonna = bDonna;
		for (const TCHAR* Nome : { TEXT("Idle"), TEXT("Walk"), TEXT("Run"), TEXT("Attack"),
			TEXT("Attack2"), TEXT("Idle2"), TEXT("Idle3"), TEXT("Idle4") })
		{
			const FString Chiave(Nome);
			if (!bUmano && Chiave.StartsWith(TEXT("Idle")) && Chiave != TEXT("Idle")) continue;
			const FString Percorso = bUmano
				? Radice + TEXT("Anim2/A_Umano_") + (Chiave.StartsWith(TEXT("Attack")) ? TEXT("") : TEXT("Civ")) + Chiave
				: Radice + TEXT("A_") + Tipo + TEXT("_") + Chiave;
			if (!Sequenze.Contains(Percorso)) Sequenze.Add(Percorso, GolaFolla::CaricaPosa(Percorso));
			if (UAnimSequence* Posa = Sequenze.FindRef(Percorso); GolaFolla::Compatibile(Corpo, Posa))
				Voce.Pose.Add(Chiave, Posa);
		}
		if (!Voce.Pose.Contains(TEXT("Idle")) || !Voce.Pose.Contains(TEXT("Walk"))) return;
		if (bUmano)
		{
			USkeleton* Rig = Corpo->GetSkeleton();
			if (!Modelli.ContainsByPredicate([Rig](const FGolaModelloFolla& Altro) { return Altro.Corpo->GetSkeleton() == Rig; }))
				for (int32 Osso = 0; Osso < Rig->GetReferenceSkeleton().GetNum(); ++Osso)
					Rig->SetBoneTranslationRetargetingMode(Osso, EBoneTranslationRetargetingMode::Skeleton);
		}
		Modelli.Add(MoveTemp(Voce));
	};
	if (bUmani)
	{
		Aggiungi(TEXT("Umano_01_UomoAdulto"), true, false);
		Aggiungi(TEXT("Umano_02_DonnaAdulta"), true, true);
		Aggiungi(TEXT("Umano_03_UomoAnziano"), true, false);
		Aggiungi(TEXT("Umano_04_DonnaAnziana"), true, true);
		Aggiungi(TEXT("Umano_05_Ragazzo"), true, false);
		Aggiungi(TEXT("Umano_06_Ragazza"), true, true);
	}
	if (Modelli.IsEmpty())
		for (int32 Numero = 1; Numero <= 6; ++Numero)
			Aggiungi(FString::Printf(TEXT("Cittadino_%d"), Numero), false, false);
}

uint8 UGolaFollaAspetti::Scegli(const FGolaCrowdAgent& Abitante) const
{
	check(!Modelli.IsEmpty());
	TArray<uint8, TInlineAllocator<6>> Candidati;
	for (int32 Indice = 0; Indice < Modelli.Num(); ++Indice)
		if (!Modelli[Indice].bUmano || Modelli[Indice].bDonna == Abitante.bFemale)
			Candidati.Add(static_cast<uint8>(Indice));
	// Look nasce dallo stesso flusso deterministico del nome. Si risolve una sola volta.
	return Candidati.IsEmpty() ? static_cast<uint8>(Abitante.Look % Modelli.Num())
		: Candidati[Abitante.Look % Candidati.Num()];
}

bool UGolaFollaAspetti::Vesti(FGolaCrowdBody& Posto, const FGolaCrowdAgent& Abitante, UMaterialInterface* Base) const
{
	ASkeletalMeshActor* Figura = Cast<ASkeletalMeshActor>(Posto.A.Get());
	if (!Figura || !Figura->IsHidden() || Posto.Agent >= 0 || Abitante.bDead || Abitante.Body >= 0 ||
		!Modelli.IsValidIndex(Abitante.Look)) return false;
	const FGolaModelloFolla& Voce = Modelli[Abitante.Look];
	USkeletalMeshComponent* Pelle = Figura->GetSkeletalMeshComponent();
	if (!Pelle || !GolaFolla::Compatibile(Voce.Corpo.Get(), Voce.Pose.FindRef(TEXT("Idle")).Get())) return false;

	if (Posto.Spada.IsValid()) Posto.Spada->Destroy();
	Posto.Spada.Reset();
	Posto.Anim.Reset();
	// Anche a parità di mesh il proxy delle fusioni o il nodo singolo è del precedente agente.
	Pelle->SetAnimInstanceClass(nullptr);
	if (Pelle->GetAnimInstance()) return false;
	Pelle->SetAnimationMode(EAnimationMode::AnimationBlueprint, false);
	Pelle->EmptyOverrideMaterials();
	Pelle->ClearMorphTargets();
	if (Pelle->GetSkeletalMeshAsset() != Voce.Corpo.Get()) Pelle->SetSkeletalMesh(Voce.Corpo.Get(), true);
	Pelle->GlobalAnimRateScale = 1.f;
	Pelle->bPauseAnims = false;
	if (Voce.bUmano)
	{
		Pelle->SetAnimInstanceClass(UGolaAnimInstance::StaticClass());
		if (!Cast<UGolaAnimInstance>(Pelle->GetAnimInstance())) return false;
	}
	else
	{
		Pelle->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		if (!Pelle->GetAnimInstance()) return false;
		static const FLinearColor Panni[] = {
			{0.35f, 0.22f, 0.12f}, {0.18f, 0.25f, 0.33f}, {0.4f, 0.12f, 0.1f},
			{0.25f, 0.3f, 0.16f}, {0.45f, 0.38f, 0.26f}, {0.28f, 0.2f, 0.3f}, {0.15f, 0.15f, 0.17f}
		};
		AGolaGameMode::TintByName(Pelle, Base, Abitante.Seed0, Panni[Abitante.Seed0 % UE_ARRAY_COUNT(Panni)]);
	}
	Posto.Asset = Voce.Nome;
	const TCHAR* Inizio = Abitante.FleeT > 0.f ? TEXT("Run") : Abitante.bMoving ? TEXT("Walk") : TEXT("Idle");
	if (!Anima(Posto, Abitante, Pelle, Inizio)) return false;
	Pelle->TickAnimation(0.f, false);
	Pelle->RefreshBoneTransforms();
	return true;
}

bool UGolaFollaAspetti::Anima(FGolaCrowdBody& Posto, const FGolaCrowdAgent& Abitante,
	USkeletalMeshComponent* Pelle, const TCHAR* Azione) const
{
	if (!Pelle || !Modelli.IsValidIndex(Abitante.Look)) return false;
	const FGolaModelloFolla& Voce = Modelli[Abitante.Look];
	if (Pelle->GetSkeletalMeshAsset() != Voce.Corpo.Get()) return false;
	FString Chiave(Azione);
	if (Voce.bUmano && Chiave == TEXT("Idle") && Abitante.Seed0 % 4u)
		Chiave = FString::Printf(TEXT("Idle%u"), 1u + Abitante.Seed0 % 4u);
	UAnimSequence* Posa = Voce.Pose.FindRef(Chiave).Get();
	if (!Posa && Chiave == TEXT("Run")) Posa = Voce.Pose.FindRef(TEXT("Walk")).Get();
	if (!Posa) Posa = Voce.Pose.FindRef(TEXT("Idle")).Get();
	if (!GolaFolla::Compatibile(Voce.Corpo.Get(), Posa)) return false;
#if WITH_EDITOR
	// La preparazione ha già atteso la compressione. In Tick si rinvia senza bloccare.
	if (!Posa->IsCompressedDataValid()) return false;
#endif
	if (Voce.bUmano)
	{
		UGolaAnimInstance* Istanza = Cast<UGolaAnimInstance>(Pelle->GetAnimInstance());
		if (!Istanza) return false;
		const bool Prima = Posto.Anim.IsEmpty();
		Istanza->Gioca(Posa, true, Prima ? 0.f : 0.25f, !Prima);
	}
	else
	{
		Pelle->PlayAnimation(Posa, true);
		Pelle->SetPlayRate(1.f);
		Pelle->SetPosition(0.f, false);
	}
	Posto.Anim = Azione;
	return true;
}
