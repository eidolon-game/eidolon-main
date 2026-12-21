#pragma once
#include "CoreMinimal.h"
#include "GolaTypes.h"
#include "GolaWeapons.generated.h"

// ============================================================================
//  ARMI STILE DARK CLOUD
//  Ogni arma ha statistiche che crescono uccidendo (ABS -> livello: +1 Attacco e +punti nelle affinità del mostro ucciso),
//  si potenziano con i MATERIALI della Gola (gemme di affinità: Fuoco, Gelo, Tuono, Sacro, Vuoto, Bestia, Spirito, Nonmorto),
//  e EVOLVONO alla fucina quando raggiungono le SOGLIE del ramo scelto. Ogni arma ha fino a 3 rami.
//  WHP = durata: a 0 l'arma fa 1/4 dei danni; si ripara con olio/alla fucina.
// ============================================================================

USTRUCT(BlueprintType)
struct FGolaWeaponStats {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) float Attacco = 10;
	UPROPERTY(BlueprintReadOnly) float Fuoco = 0;
	UPROPERTY(BlueprintReadOnly) float Gelo = 0;
	UPROPERTY(BlueprintReadOnly) float Tuono = 0;
	UPROPERTY(BlueprintReadOnly) float Sacro = 0;
	UPROPERTY(BlueprintReadOnly) float Vuoto = 0;
	UPROPERTY(BlueprintReadOnly) float Bestia = 0;
	UPROPERTY(BlueprintReadOnly) float Spirito = 0;
	UPROPERTY(BlueprintReadOnly) float NonMorto = 0;
	float Get(const FString& K) const { return K == "Attacco" ? Attacco : K == "Fuoco" ? Fuoco : K == "Gelo" ? Gelo : K == "Tuono" ? Tuono : K == "Sacro" ? Sacro : K == "Vuoto" ? Vuoto : K == "Bestia" ? Bestia : K == "Spirito" ? Spirito : NonMorto; }
	float& Ref(const FString& K) { return K == "Attacco" ? Attacco : K == "Fuoco" ? Fuoco : K == "Gelo" ? Gelo : K == "Tuono" ? Tuono : K == "Sacro" ? Sacro : K == "Vuoto" ? Vuoto : K == "Bestia" ? Bestia : K == "Spirito" ? Spirito : NonMorto; }
};

USTRUCT(BlueprintType)
struct FGolaEvoBranch {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString To;                       // nome arma risultante
	UPROPERTY(BlueprintReadOnly) TMap<FString, float> Req;        // statistica -> soglia
	UPROPERTY(BlueprintReadOnly) FString Desc;
};

USTRUCT(BlueprintType)
struct FGolaWeaponNode {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Name;
	UPROPERTY(BlueprintReadOnly) EGolaClass Cls = EGolaClass::Spadaccino;
	UPROPERTY(BlueprintReadOnly) int32 Tier = 1;                    // 1 base .. 5 leggendaria
	UPROPERTY(BlueprintReadOnly) FGolaWeaponStats Base;
	UPROPERTY(BlueprintReadOnly) TArray<FGolaEvoBranch> Branches;
	UPROPERTY(BlueprintReadOnly) FString Skill;                     // abilità speciale innata
	UPROPERTY(BlueprintReadOnly) FString Mesh;                      // SM_ name
	UPROPERTY(BlueprintReadOnly) FString Lore;
};

struct FGolaWeaponDB {
	static const TArray<FGolaWeaponNode>& All();
	static const FGolaWeaponNode* Find(const FString& Name);
	static const FGolaWeaponNode* Starter(EGolaClass C);
	/** Quante soglie del ramo sono soddisfatte (per mostrare il progresso). */
	static int32 BranchProgress(const FGolaWeaponStats& S, const FGolaEvoBranch& B, FString& Missing);
	/** Che affinità dà uccidere questa famiglia. */
	static FString AffinityOf(EGolaFam F);
	/** Gemme: materiale -> statistica. */
	static FString GemStat(const FString& Material);
};
