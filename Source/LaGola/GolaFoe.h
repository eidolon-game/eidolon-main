#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GolaTypes.h"
#include "GolaFoe.generated.h"

class AGolaCharacter; class UStaticMeshComponent;
// percezione: Ignaro (vive la sua vita) -> Sospetto (ha sentito/intravisto) -> Allerta (ti vede, combatte) -> Caccia (ti ha perso: va dove ti ha visto e cerca)
UENUM(BlueprintType) enum class EGolaAware : uint8 { Ignaro, Sospetto, Allerta, Caccia };
UENUM(BlueprintType) enum class EGolaOrder : uint8 { Libero, Assalto, Accerchia, Tenaglia, Proteggi, Ritirata, Imboscata };

// un passo di una combo dei boss. Act: 0 colpo, 1 balzo addosso, 2 salto indietro, 3 pioggia di cerchi, 4 ruggito
struct FGolaComboStep { EGolaAtk Kind = EGolaAtk::Normale; float Windup = 0.6f; uint8 Act = 0; };

UCLASS()
class LAGOLA_API AGolaFoe : public ACharacter {
	GENERATED_BODY()
public:
	AGolaFoe();
	virtual void Tick(float Dt) override;
	virtual void FellOutOfWorld(const class UDamageType& DmgType) override;   // padroni e capi caduti sotto il pavimento: rimessi nel piano invece di sparire
	bool bFeint = false; float FeintAt = 0.f, FeintGap = 0.f; int32 StyleSeen = 0; bool bForceStyle = false;   // stili di lotta per famiglia: finta, colpo ritardato, doppio morso, balzo spettrale
	// BOSS: finestra di punizione dopo i colpi grandi (esausto: fermo e prende +50%) e cerchi a terra dalla seconda fase
	float GroupT = 0.f; int32 Engaged = 0;
	// COMBO DEI BOSS: sequenze di mosse con un ritmo (es. veloce-veloce-lento, carica-soffio-schiacciata). Ogni combo finisce con il boss esausto: la finestra per punirlo.
	TArray<FGolaComboStep> ComboQ; float ComboCd = 4.f; bool bComboActive = false; FString ComboName;
	bool BuildBossCombo(); void ApplyComboStep(AGolaCharacter* P);   // ruoli di gruppo: quanti compagni ti stanno già addosso
	float ExhaustT = 0.f, BossAoeCd = 6.f; int32 ExhaustSeen = 0; TArray<FVector4> BossAoe;   // xyz = punto, w = secondi all'impatto
	float ArenaNarrowT = 0.f; void ArenaEvent(int32 Phase);
	void TriggerExhaust(); void SpawnBossAoE(AGolaCharacter* P); void BossAoeTick(float Dt, AGolaCharacter* P);
	void StyleOnStart(AGolaCharacter* P); FString StyleName() const; void TestStartAttack(AGolaCharacter* P) { StartAttack(P); } bool IsFeinting() const { return bFeint; }
	bool bChain = false; bool bLeashing = false; float DodgeCd = 0.f; bool TryDodge(AGolaCharacter* P); float GetWindup() const { return Windup; }   // secondo colpo della catena in corso
	float DeadT = 0.f; bool bPoofed = false; void Poof();   // morte: dopo l'animazione si dissolve in una nube di fumo e lascia monete
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* Body;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* Head;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* Ring; // telegraph ring

	UPROPERTY(BlueprintReadOnly) FGolaMobDef Def;
	UPROPERTY(BlueprintReadOnly) float HP = 40, MaxHP = 40;
	UPROPERTY(BlueprintReadOnly) bool bElite = false, bBoss = false, bMini = false, bDead = false, bEvolved = false, bPhantom = false, bCarriesKey = false;
	UPROPERTY(BlueprintReadOnly) int32 Floor = 1;
	UPROPERTY(BlueprintReadOnly) FString BossName;
	FString BossTitolo;          // aggiunto al nome nella barra ("l'Ingordo", "di Brace"): BossName resta quello del catalogo, usato per riconoscerlo
	uint32 ElemExtra = 0;        // elementi presi mangiando (minerali: il loro elemento + Sacro; umani: Vuoto), sommati a quelli del bioma
	bool bPortaChiave = false;   // il portatore della chiave: un po' più forte e riconoscibile
	// FASI DEI PADRONI (8 nov): sempre 2 barre; a fine barra 1 cutscene di evoluzione (se pronta) o furia; a metà barra 2 la fase 3 (se pronta)
	int32 Barra = 1; bool bMetaFatta = false, bInEvoluzione = false; int32 BrainIdx = -1; int32 FormaInArrivo = 0; bool bVitaPienaInArrivo = true;
	void Ricostruisci() { Build(); }   // Build è privata: per il GameMode (stadi e fasi dei padroni)

	void Init(const FGolaMobDef& D, int32 InFloor, bool bInElite);
	void InitBoss(const FGolaBossDef& B, int32 InFloor);
	void Evolve(const FGolaBossDef& B);
	void Hurt(float Dmg, AGolaCharacter* By);
	UPROPERTY() AGolaCharacter* LastHitter = nullptr;   // chi ha dato l'ultimo colpo (per sapere se la chiave l'hai presa tu)
	void HurtBy(AGolaFoe* Other, float Dmg);        // danno da un altro mostro
	bool bSeduce = false, bArresa = false, bOfferta = false; float OfferT = 0.f;   // succubi del Velluto: prima ti seducono, se rifiuti combattono; sono immortali: a zero si arrendono
	bool bGuard = false, bHostile = true; float PatrolT = 0;
	int32 ParriedCount = 0;   // quante volte il giocatore ha parato: l'IA cambia repertorio   // Vigilanza di Soglia
	UPROPERTY() AGolaFoe* Target = nullptr;          // mostro bersaglio (nullptr = il giocatore)
	float Fed = 0;                                   // quanto ha mangiato (0..3): a 3 diventa élite
	bool bFleeing = false; float Grudge = 0;         // rancore verso chi l'ha ferito per ultimo
	UPROPERTY() AGolaFoe* LastAttacker = nullptr;
	AGolaFoe* PickFoeTarget();
	void Eat(AGolaFoe* Corpse);
	void Stagger(float Secs);
	void Freeze(float Secs);
	void Voice();

	// ---- BANDA: capi, ordini, morale, aura ----
	UPROPERTY() AGolaFoe* Leader = nullptr;          // il capo che lo comanda (nullptr = libero)
	UPROPERTY(VisibleAnywhere) class UPointLightComponent* AuraLight = nullptr;
	EGolaOrder Order = EGolaOrder::Libero; int32 Slot = 0; int32 SlotCount = 1; float Morale = 1.f, CommandT = 2.f, WarbandT = 0.f, AuraT = 0.f;
	float Esitazione = 0.f; bool EsitaPronto = true; float SyncT = 0.f;
	uint8 Indole = 0; bool bProvocato = false;
	bool bRinforziFatti = false; float RinforziCheckT = 1.f, RinforziT = 0.f;   // l'ultimo del gruppo scappa e torna coi rinforzi (una volta sola)   // 0 aggressivo, 1 neutrale (risponde se colpito), 2 pauroso (scappa)  // branchi: esitazione dei goblin senza capo, segnale d'ondata del re
	bool bHasToken = true;                          // con un capo, solo chi ha il "gettone" attacca: gli altri accerchiano
	void ThinkWarband(AGolaCharacter* P);            // gregario: cerca un capo e ne esegue l'ordine
	void LeadWarband(AGolaCharacter* P);             // capo: legge la situazione e dà ordini
	void OnLeaderDied(AGolaFoe* Dead);
	TArray<AGolaFoe*> Followers() const;
	float AuraBonus() const;                         // danno extra se vicino a un capo
	// ---- corpo riggato (Blender v4) + animazioni ----
	FString CreatureRoot = TEXT("/Game/LaGola/Creatures");   // cartella del modello: Nemici (provvisori animati) o Creatures
	FString CreatureAsset;                       // nome asset in /Game/LaGola/Creatures/<Nome>
	FString CurAnim; float AnimLock = 0.f;          // animazione corrente; lock = non interrompere (attacchi, colpito)
	bool bRigged = false;
	float SpecialT = 6.f, CurseT = -1.f; bool bRake = false; int32 WaterSeen = -1;   // poteri unici dei mostri del folklore
	void FolkloreTick(float Dt, AGolaCharacter* P);
	void PlayAnim(const FString& Act, bool bLoop, float Lock = 0.f, float StrikeIn = -1.f);   // StrikeIn: fra quanti secondi deve arrivare il colpo (adatta la velocità dell'animazione)
	void UpdateAnim(float Dt);
	// ---- PERCEZIONE E VITA PROPRIA (GolaAI.cpp): non sanno dove sei finché non ti vedono, sentono o fiutano ----
	UPROPERTY(BlueprintReadOnly) EGolaAware Aware = EGolaAware::Ignaro;
	float Suspicion = 0.f, SenseT = 0.f, LostT = 0.f, SearchT = 0.f, IdleT = 0.f, LastHP = -1.f, HazardT = 0.f;
	float FoeStepT = 0.f;    // passi pesanti dei mostri grossi
	float AmbVoiceT = 5.f;   // respiro nel buio: verso basso ogni 9-20 s quando è ignaro e non lo vedi
	FVector LastKnown = FVector::ZeroVector, Home = FVector::ZeroVector, IdleGoal = FVector::ZeroVector;
	int32 IdleMode = -1;                             // 0 vaga, 1 sentinella, 2 dorme, 3 pattuglia, 4 segue il capo, 5 fluttua
	bool bSeen = false, bAlertedOnce = false;
	float VisionRange() const; float HearingMul() const;
	bool CanSee(class AGolaCharacter* P) const;
	void Sense(float Dt, class AGolaCharacter* P);  // aggiorna Aware
	void HearNoise(const FVector& Where, float Radius, bool bPlayer);
	void Alert(class AGolaCharacter* P, bool bShout); // passa l'allarme agli alleati vicini
	void IdleLife(float Dt, class AGolaCharacter* P); // routine quando non combatte
	void SearchFor(float Dt);                         // caccia: va all'ultima posizione nota e perlustra
	bool AvoidHazards(float Dt);                      // es. la Selva di Brace: chi non è di fuoco ne esce
	bool FireImmune() const;
	// ---- COMPORTAMENTI UNICI (GolaAI.cpp): statue che si muovono solo se non le guardi, granchi sul soffitto, il bambino che piange e chiama, la clessidra che riavvolge ----
	float EchoHP = -1.f, UniqueCd = 0.f; bool bOnCeiling = false, bRewound = false, bFrozenByGaze = false;
	bool UniqueTick(float Dt, class AGolaCharacter* P);
	// TATTICHE dei furbi (Wits >= 3, GolaAI.cpp): imboscata da soli dietro un angolo, attirare il giocatore sulle piastre a punte
	void RallyAfterFlight(class AGolaCharacter* P);   // dopo la fuga torna con dei compagni
	bool bUsurper = false;   // un capo che ha tradito il suo re (colpo di stato) e lotta per la corona
	int32 NemesisIdx = -1; bool bNemesisTaunted = false;   // >= 0: è una Nemesi (GolaAI.cpp, NemesisTick)
	int32 TacMode = 0; float TacT = 0.f, TacCd = 0.f; FVector TacPos = FVector::ZeroVector; int32 TacTrap = -1; bool bAmbushStrike = false;
	bool TacticsTick(float Dt, class AGolaCharacter* P);
	int32 BossPhase = 0; void BossPhaseTick(class AGolaCharacter* P);   // i boss cambiano fase a 2/3 e 1/3 della vita   // true = ha già deciso lui cosa fare in questo frame
	UPROPERTY() class UMaterialInstanceDynamic* BodyMID = nullptr;
	UPROPERTY() class UMaterialInstanceDynamic* RingMID = nullptr;

	FVector StuckPos = FVector::ZeroVector; float StuckT = 0.f;   // padroni incastrati nella scenografia: si sbloccano da soli
	FString DebugStato() const { return FString::Printf(TEXT("vel %.0f, esausto %.1f, barcolla %.1f, gelo %.1f, carica %.1f, timer %.1f, attacchi %d, controller %d"), GetVelocity().Size2D(), ExhaustT, StaggerT, FreezeT, Windup, AtkTimer, Def.Attacks.Num(), GetController() ? 1 : 0); }
private:
	float AtkTimer = 0, Windup = 0, StaggerT = 0, FreezeT = 0, VoiceT = 0, AggroRange = 1600;
	int32 CurAtk = -1;
	void StartAttack(AGolaCharacter* P);
	void Land(AGolaCharacter* P);
	float RethinkT = 0;
	void Build();
};
