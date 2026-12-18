#pragma once
#include "CoreMinimal.h"
#include "Engine/StaticMesh.h"
#include "GolaTypes.generated.h"

UENUM(BlueprintType)
enum class EGolaClass : uint8 { Spadaccino, Scudiero, Arciere, Pistolero };

UENUM(BlueprintType)
enum class EGolaFam : uint8 { Bestia, NonMorto, Spirito, Demone, Drago, Errante };

UENUM(BlueprintType)
enum class EGolaAtk : uint8 { Normale, Pesante, Imparabile, Proiettile, Onda, Carica };

UENUM(BlueprintType)
enum class EGuildRank : uint8 { F, E, D, C, B, A, S };

USTRUCT(BlueprintType)
struct FGolaAttackDef {
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EGolaAtk Kind = EGolaAtk::Normale;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Damage = 10.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Windup = 0.6f;   // telegraph seconds
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Range = 180.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Cooldown = 1.2f;
	bool Parryable() const { return Kind != EGolaAtk::Imparabile && Kind != EGolaAtk::Onda && Kind != EGolaAtk::Carica; }
};

USTRUCT(BlueprintType)
struct FGolaMobDef {
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Name;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EGolaFam Fam = EGolaFam::Bestia;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 MinFloor = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 MaxFloor = 10;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float BaseWeight = 10.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Growth = 0.1f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float HP = 40.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Speed = 300.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Scale = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor Tint = FLinearColor::White;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FGolaAttackDef> Attacks;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> Voice;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 XP = 10;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Shape = 0; // placeholder mesh variant
	// ---- ECOLOGIA: chi attacca chi, chi mangia chi ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Tier = 1;            // posto nella catena alimentare: 1 preda ... 4 predatore apicale
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bCarnivore = true;    // mangia i cadaveri delle famiglie in Prey
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bPack = false;        // branco: non attacca la propria specie, aiuta i simili
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bCraven = false;      // fugge quando ha poca vita
	// ---- GERARCHIE: clan, rango, carisma (goblin -> hobgoblin -> re dei goblin) ----
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Clan;              // stesso clan = stessa banda
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Rank = 0;            // 0 gregario, 1 capo, 2 re
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Leadership = 0.f;    // raggio di comando in cm (0 = non comanda)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor Aura = FLinearColor::Black; // colore dell'aura (nero = nessuna)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Wits = 1;            // intelligenza tattica 0..3
	float Weight(int32 F) const { return (F < MinFloor || F > MaxFloor) ? 0.f : BaseWeight * (1.f + Growth * (F - MinFloor)); }
};

USTRUCT(BlueprintType)
struct FGolaBossDef {
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Name;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString EvolvedName;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 LairFloor = 10;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bMini = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FGolaMobDef Mob;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FGolaAttackDef> EvolvedAttacks;
};

USTRUCT(BlueprintType)
struct FGolaWeaponDef {
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Name;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EGolaClass Cls = EGolaClass::Spadaccino;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Attack = 10.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Fuoco = 0, Gelo = 0, Tuono = 0, Sacro = 0, Bestia = 0, Spirito = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> Skills;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> EvolveTo;  // names of next weapons
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 EvolveLevel = 5;
};

inline float GolaStatMul(int32 F) { const float x = F - 1; return 1.f + 0.12f * x + 0.004f * x * x; }
inline float GolaEliteChance(int32 F) { return 0.02f + 0.008f * F; }

/** Carica una mesh segnaposto importata da Content_Raw/Meshes (SM_<Name>). nullptr se manca: il chiamante usa la primitiva. */
inline UStaticMesh* GolaMesh(const TCHAR* Name) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Meshes/SM_%s.SM_%s"), Name, Name)); }

// Ostilità fra famiglie (riga = aggressore, colonna = bersaglio). 0 = ignora, 1 = attacca se vicino, 2 = caccia (va a cercarla e la mangia).
inline int32 GolaHostility(EGolaFam A, EGolaFam B) {
	using F = EGolaFam;
	static const int32 H[6][6] = {
		/*            Bestia NonMorto Spirito Demone Drago Errante */
		/* Bestia   */ { 1,     0,       0,      0,     0,    2 },   // le bestie si contendono il territorio e mangiano gli Erranti (carne lenta)
		/* NonMorto */ { 2,     0,       0,      0,     0,    0 },   // i non morti divorano le bestie vive (ne cercano il calore)
		/* Spirito  */ { 0,     0,       0,      1,     0,    0 },   // gli spiriti odiano i demoni
		/* Demone   */ { 1,     1,       2,      0,     0,    1 },   // i demoni cacciano gli spiriti e picchiano chiunque
		/* Drago    */ { 2,     1,       0,      2,     0,    0 },   // i draghi mangiano bestie e demoni
		/* Errante  */ { 0,     0,       0,      0,     0,    0 } }; // gli Erranti non attaccano mai altri mostri: vagano
	return H[(int32)A][(int32)B];
}
