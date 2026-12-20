#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GolaFollaAspetti.generated.h"

class UAnimSequence;
class USkeletalMesh;
class USkeletalMeshComponent;
class UMaterialInterface;
struct FGolaCrowdAgent;
struct FGolaCrowdBody;

USTRUCT()
struct FGolaModelloFolla
{
	GENERATED_BODY()

	FString Nome;
	bool bUmano = false;
	bool bDonna = false;
	UPROPERTY(Transient) TObjectPtr<USkeletalMesh> Corpo = nullptr;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<UAnimSequence>> Pose;
};

// Il catalogo vive con il GameMode. Anche una variante che nessun corpo indossa
// in questo momento resta disponibile senza ricerche su disco durante il ricambio.
UCLASS(Transient)
class UGolaFollaAspetti : public UActorComponent
{
	GENERATED_BODY()
public:
	void Prepara(bool bUmani);
	uint8 Scegli(const FGolaCrowdAgent& Abitante) const;
	bool Vesti(FGolaCrowdBody& Posto, const FGolaCrowdAgent& Abitante, UMaterialInterface* Base) const;
	bool Anima(FGolaCrowdBody& Posto, const FGolaCrowdAgent& Abitante, USkeletalMeshComponent* Pelle, const TCHAR* Azione) const;
	UPROPERTY(Transient) TArray<FGolaModelloFolla> Modelli;
};
