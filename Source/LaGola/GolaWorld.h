#pragma once
#include "CoreMinimal.h"
#include "GolaNPC.h"
#include "GolaWorld.generated.h"

// ============================================================================
//  IL MONDO CHE REAGISCE: calendario, onore, asse Gola, Vigilanza (ricercato/prigione), voci, decisioni.
// ============================================================================

USTRUCT(BlueprintType)
struct FGolaCrime {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Kind;   // "aggressione","furto","discesa_illegale","omicidio","profanazione","evasione","corruzione"
	UPROPERTY(BlueprintReadOnly) int32 Severity = 1;
	UPROPERTY(BlueprintReadOnly) float Day = 0;
	UPROPERTY(BlueprintReadOnly) bool bWitnessed = true;
};

// NEMESI: il mostro che ti ha ucciso prende un nome, diventa più forte e ti aspetta sul suo piano (si salva)
USTRUCT(BlueprintType)
struct FGolaNemesis {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Mob;            // nome del mostro (chiave in Mobs)
	UPROPERTY(BlueprintReadOnly) FString Title;          // "lo Sventratore", "Spezzalame"...
	UPROPERTY(BlueprintReadOnly) int32 Floor = 1;
	UPROPERTY(BlueprintReadOnly) int32 Kills = 1;        // quante volte ti ha ucciso
	UPROPERTY(BlueprintReadOnly) bool bAlive = true;
	FString Full() const { return Mob + TEXT(" ") + Title; }
};

USTRUCT(BlueprintType)
struct FGolaWorldState {
	GENERATED_BODY()
	// calendario: 1 giorno di gioco = 24 minuti reali (1 min reale = 1 ora)
	UPROPERTY(BlueprintReadOnly) int32 Day = 1; UPROPERTY(BlueprintReadOnly) float Hour = 8.f;
	// onore -100..100 (come ti giudica il mondo) e asse Gola -100 ripudio .. +100 abbraccio
	UPROPERTY(BlueprintReadOnly) float Onore = 0; UPROPERTY(BlueprintReadOnly) float AsseGola = 0;
	// Vigilanza
	UPROPERTY(BlueprintReadOnly) int32 Wanted = 0;            // 0 libero, 1 sospettato, 2 ricercato, 3 taglia, 4 nemico di Soglia
	UPROPERTY(BlueprintReadOnly) float Taglia = 0;            // materiali per cancellare
	UPROPERTY(BlueprintReadOnly) float WantedDecay = 0;       // giorni dall'ultimo crimine
	UPROPERTY(BlueprintReadOnly) int32 Prigionie = 0; UPROPERTY(BlueprintReadOnly) float PrisonT = 0;   // secondi reali in cella
	UPROPERTY(BlueprintReadOnly) TArray<FGolaCrime> Crimes;
	// città
	UPROPERTY(BlueprintReadOnly) float CityGrigiore = 0;      // 0..1: cresce con i piani scesi e l'asse Gola, scende con le vittorie "pulite"
	UPROPERTY(BlueprintReadOnly) int32 ErrantiInCitta = 0;
	UPROPERTY(BlueprintReadOnly) int32 BossesDead = 0;
	// decisioni irreversibili (id -> scelta)
	UPROPERTY(BlueprintReadOnly) TMap<FString, FString> Decisions;
	UPROPERTY(BlueprintReadOnly) TArray<FGolaNemesis> Nemeses;  // chi ti ha ucciso e ti aspetta là sotto
	// voci: eventi che si propagano fra gli NPC lungo la rete sociale
	TArray<TPair<FString, float>> Rumors;                     // (id evento, giorno)
	float SlowT = 0;
};

/** Decisioni che cambiano il mondo (prese in dialoghi o in eventi). Ognuna muove onore/asse Gola/NPC/città. */
struct FGolaDecisions {
	struct FDef { FString Id; FString Title; FString OptionA; FString OptionB; FString OptionC; };
	static const TArray<FDef>& All();
	/** Applica la scelta: effetti su stato mondo, NPC e flags. */
	static void Apply(const FString& Id, const FString& Choice, FGolaWorldState& W, TArray<FGolaNpcState>& Npcs, TSet<FString>& Flags, FString& OutMsg);
};
