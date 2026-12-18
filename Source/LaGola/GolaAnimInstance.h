// =====================================================================================
//  GolaAnimInstance (20 nov) — animazioni del giocatore che si FONDONO invece di scattare.
//  Brendon: "mi sembra tutto molto legnoso". Prima il corpo usava il nodo singolo (PlayAnimation): ogni cambio
//  (fermo -> cammina -> corre -> colpo) era un taglio netto. Qui ogni animazione nuova entra in dissolvenza sopra
//  la precedente (tempo scelto da chi la chiama), camminata e corsa si danno il cambio a passo allineato.
//  Tutto in C++ (niente Animation Blueprint da fare nell'editor): il proxy valuta le pose e le mescola.
//  Quando ci sarà un AnimBP vero (motion matching, IK dei piedi) si sostituisce solo questa classe.
// =====================================================================================
#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "GolaAnimInstance.generated.h"

class UAnimSequence;

struct FGolaAnimStrato {
	UAnimSequence* Seq = nullptr;   // radicata (AddToRoot) da chi la carica: non sparisce mentre la si usa
	float T = 0.f, Rate = 1.f, Peso = 0.f, Fusione = 0.2f;
	bool bLoop = true;
};

struct FGolaAnimProxy : public FAnimInstanceProxy {
	FGolaAnimProxy() {}
	FGolaAnimProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	TArray<FGolaAnimStrato> Strati;   // copia per la valutazione (anche su un altro thread)
	bool bFissaBacino = false;
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	virtual bool Evaluate(FPoseContext& Output) override;
};

UCLASS(Transient, NotBlueprintable)
class LAGOLA_API UGolaAnimInstance : public UAnimInstance {
	GENERATED_BODY()
public:
	/** Fa partire S con una dissolvenza di Fusione secondi sopra quello che c'era. bAllineaPasso: stessa fase del passo (camminata <-> corsa). */
	void Gioca(UAnimSequence* S, bool bLoop, float Fusione, bool bAllineaPasso = false);
	void Velocita(float R) { if (Strati.Num()) Strati.Last().Rate = R; }
	float Lunghezza() const;
	/** (20 nov) corpo MetaHuman: radice e bacino restano nella posa di riposo (le animazioni riadattate li spostavano di decine di metri) */
	bool bFissaBacino = false;
	TArray<FGolaAnimStrato> Strati;   // dal più vecchio al più nuovo
	virtual void NativeUpdateAnimation(float Dt) override;
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FGolaAnimProxy(this); }
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* P) override { delete static_cast<FGolaAnimProxy*>(P); }
};

/** Comodità per chi non sa se il corpo usa ancora il nodo singolo (manichino) o le fusioni. */
LAGOLA_API void GolaAnimGioca(class USkeletalMeshComponent* M, UAnimSequence* S, bool bLoop, float Fusione, bool bAllineaPasso = false);
LAGOLA_API void GolaAnimRate(class USkeletalMeshComponent* M, float R);
LAGOLA_API float GolaAnimLunghezza(class USkeletalMeshComponent* M);
