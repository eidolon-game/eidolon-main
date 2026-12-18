// GolaVfx: effetti di combattimento e di magia leggeri (pensati per una GTX 1660 Ti).
// Usa SOLO asset già nel progetto (particelle Cascade di MedievalDungeon/SoulCave, Niagara di TorchFire,
// mesh e materiali /Game/LaGola/VFX/SM_VFX_* e M_VFX_*, forme base dell'engine) più effetti fatti dal codice:
// lampo di luce senza ombre, anelli che si allargano, schegge che volano, scossa della camera, hit-stop.
// Tutte le funzioni hanno il prefisso GolaVfx_ (unity build: niente nomi uguali in altri .cpp).
// Niagara è creato per riflessione (classe /Script/Niagara.NiagaraComponent): il modulo NON ha bisogno di "Niagara" nel Build.cs.
// Dettagli e punti d'aggancio: Docs\VFX_E_MAGIE.md
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GolaVfx.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class UFXSystemComponent;

/** Elementi come in EGolaElem (GolaGear.h); -1 = colpo fisico senza elemento. */
namespace GolaVfxElem { enum : int32 { Fisico = -1, Fuoco = 0, Gelo = 1, Tuono = 2, Vento = 3, Sacro = 4, Vuoto = 5, Acqua = 6, Erba = 7 }; }

/** Descrizione di un effetto: tutto facoltativo. Le stringhe sono nomi brevi (Mesh = "Sfera" -> /Game/LaGola/VFX/SM_VFX_Sfera)
 *  oppure percorsi completi che iniziano con "/" (es. "/Engine/BasicShapes/Cube.Cube"). */
struct FGolaVfxDesc {
	// forma principale (si allarga da S0 a S1 in DurForma secondi, con ease-out; S1 < S0 = implosione)
	const TCHAR* Mesh = nullptr; const TCHAR* Mat = nullptr; FRotator Rot = FRotator::ZeroRotator;
	float S0 = 0.1f, S1 = 1.f, DurForma = 0.3f, Spin = 0.f; bool bPulsa = false;
	// lampo di luce (senza ombre, raggio <= 400)
	FLinearColor LuceCol = FLinearColor::White; float LuceI = 0.f, LuceR = 300.f, LuceDur = 0.12f; bool bSfarfalla = false;
	// particelle: percorso completo di un UParticleSystem (Cascade) o di un NiagaraSystem
	const TCHAR* Particella = nullptr; float PartScala = 1.f, PartDur = 0.4f; FRotator PartRot = FRotator::ZeroRotator;
	// schegge (max 4 per effetto): cubetti che volano attorno a SchDir e cadono
	int32 NSchegge = 0; const TCHAR* MatSchegge = nullptr; float SchVel = 450.f, SchScala = 0.05f, SchDur = 0.45f; FVector SchDir = FVector::UpVector; float SchGrav = 1400.f;
	bool bSangue = false;   // custom depth 1: resta a colori anche nella Soglia grigia (come SpawnVFX)
	// segue un attore (aure, effetti sul corpo); bLoop = resta acceso finché non lo spegni
	AActor* Segui = nullptr; bool bLoop = false;
};

/** Attore di un effetto, riciclato da un piccolo pool (max ~40 vivi). Tick solo mentre è acceso. */
UCLASS(NotBlueprintable, Transient)
class LAGOLA_API AGolaVfxBurst : public AActor {
	GENERATED_BODY()
public:
	AGolaVfxBurst();
	virtual void Tick(float Dt) override;
	void Avvia(const FVector& Pos, const FGolaVfxDesc& D);
	void Spegni();
	bool Acceso() const { return bAcceso; }
	bool InLoop() const { return bLoopOn; }
	bool LuceAccesa() const;
	float Avanzamento() const { return Durata > 0.f ? T / Durata : 1.f; }

	UPROPERTY() TObjectPtr<USceneComponent> Radice;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Forma;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Schegge;   // 4, create nel costruttore
	UPROPERTY() TObjectPtr<UPointLightComponent> Luce;
	UPROPERTY() TObjectPtr<UFXSystemComponent> Particelle;
private:
	bool bSegue = false, bAcceso = false, bLoopOn = false, bPulsaOn = false, bSfarf = false, bPartViva = false;
	float T = 0.f, Durata = 0.f, DurF = 0.f, FS0 = 1.f, FS1 = 1.f, SpinY = 0.f, LI0 = 0.f, LDur = 0.f, PDur = 0.f, SDur = 0.f, SGrav = 0.f;
	int32 NSch = 0; FVector SVel[4]; float SSc = 0.05f;
	TWeakObjectPtr<AActor> SeguiA; FVector Off = FVector::ZeroVector;
};

// ---------------------------------------------------------------- API
/** Effetto generico dalla descrizione (nullptr se troppo lontano dalla camera o pool pieno). */
LAGOLA_API AGolaVfxBurst* GolaVfx_Lancia(UWorld* Mondo, const FVector& Pos, const FGolaVfxDesc& D);
/** Colpo a segno: Normal = direzione del colpo (dall'attaccante al bersaglio): le schegge proseguono di lì. Forza = danno (scala l'effetto). */
LAGOLA_API void GolaVfx_Colpo(UWorld* Mondo, const FVector& Pos, const FVector& Normal, int32 Elemento, float Forza, bool bCritico);
/** Parata (scudo o spada). bPerfetta = parata perfetta / riposte: più grande + hit-stop. */
LAGOLA_API void GolaVfx_Parata(UWorld* Mondo, const FVector& Pos, const FVector& VersoAttaccante, bool bPerfetta);
/** Morte di un mostro. Scala = GetActorScale3D().Z del mostro; bGrande = padrone/capo. */
LAGOLA_API void GolaVfx_Morte(UWorld* Mondo, const FVector& Pos, int32 Elemento, float Scala, bool bGrande);
/** Lancio di una magia dalla mano (Pos) in direzione Dir. */
LAGOLA_API void GolaVfx_MagiaLancio(UWorld* Mondo, const FVector& Pos, const FVector& Dir, int32 Elemento, bool bForte);
/** Impatto della magia sul bersaglio (o al centro dell'esplosione). Raggio in cm (la forte ~420). */
LAGOLA_API void GolaVfx_MagiaImpatto(UWorld* Mondo, const FVector& Pos, int32 Elemento, float Raggio);
/** Aura dell'elemento attaccata a un attore (modalità Patto, arma incantata...). Ritorna l'effetto: spegnilo con GolaVfx_AuraSpegni. */
LAGOLA_API AGolaVfxBurst* GolaVfx_Aura(AActor* A, int32 Elemento);
LAGOLA_API void GolaVfx_AuraSpegni(AGolaVfxBurst* Aura);
/** Sangue: schegge rosso scuro nella direzione Dir. Quantita 0..1 (scala il numero di gocce). */
LAGOLA_API void GolaVfx_Sangue(UWorld* Mondo, const FVector& Pos, const FVector& Dir, float Quantita);
/** Scossa della camera del giocatore, attenuata con la distanza (usa AGolaCharacter::Kick). */
LAGOLA_API void GolaVfx_Scossa(UWorld* Mondo, const FVector& Pos, float Forza, float Raggio = 1800.f);
/** Hit-stop globale (rallenta il mondo per Dur secondi REALI). Non si sovrappone a rallentatori già in corso. */
LAGOLA_API void GolaVfx_HitStop(UWorld* Mondo, float Dur = 0.06f, float Dilatazione = 0.05f);
/** Colore dell'elemento (luce, numeri del danno...). */
LAGOLA_API FLinearColor GolaVfx_Colore(int32 Elemento);
