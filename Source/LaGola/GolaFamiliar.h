#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GolaFamiliar.generated.h"

class AGolaCharacter; class AGolaFoe; class UStaticMeshComponent; class UPointLightComponent;

UENUM(BlueprintType)
enum class EFamiliarKind : uint8 {
	Corvo,      // esploratore: rivela la mappa a raggio doppio, trova le casse con la chiave, segnala i mimic
	Lucciola,   // luce + cura: illumina, cura lentamente, abbassa il Vuoto quando riposi
	Salamandra, // combattente: morde i nemici, assorbe il primo colpo imparabile ogni 20 s
	Spettro     // del Grigiore: si ottiene solo oltre 50% di Lacerazione; raddoppia i Doni ma mangia la tua vita
};

/** Famiglio: compagno fluttuante che segue il Portatore. Si ottiene da Sela (corvo), dall'erborista (lucciola),
 *  da Brannock (salamandra) o dal Vuoto stesso (spettro). Livella con l'XP del giocatore. Uno per volta. */
UCLASS()
class LAGOLA_API AGolaFamiliar : public AActor {
	GENERATED_BODY()
public:
	AGolaFamiliar();
	virtual void Tick(float Dt) override;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* Body;
	UPROPERTY(VisibleAnywhere) UPointLightComponent* Glow;
	UPROPERTY(BlueprintReadOnly) EFamiliarKind Kind = EFamiliarKind::Corvo;
	UPROPERTY(BlueprintReadOnly) int32 Level = 1;
	UPROPERTY(BlueprintReadOnly) FString Name;
	UPROPERTY() AGolaCharacter* Owner_ = nullptr;
	float BiteCd = 0, ShieldCd = 0, HealT = 0, ScoutT = 0, BobT = 0;
	bool bShieldReady = true; bool bModel = false;   // true se ha un modello di Blender (scala e materiali suoi)
	void Init(EFamiliarKind K, AGolaCharacter* P);
	/** Called by character before taking an unparryable hit; returns true if absorbed. */
	bool TryAbsorb();
	FString Describe() const;
};
