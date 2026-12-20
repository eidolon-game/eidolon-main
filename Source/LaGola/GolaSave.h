#pragma once
#include "CoreMinimal.h"
#include "GolaMounts.h"
#include "GolaGear.h"
#include "GolaPerks.h"
#include "GameFramework/SaveGame.h"
#include "GolaNPC.h"
#include "GolaWorld.h"
#include "GolaAppearance.h"
#include "GolaWeapons.h"
#include "GolaSave.generated.h"

// ============================================================================
//  SALVATAGGIO — slot "LaGola_0". Si salva al fuoco (bivacco e Soglia), alla Pietra del Ritorno e con F5; F9 carica.
//  Il dungeon NON si salva (è procedurale): al caricamento si riparte da Soglia o dall'ultimo checkpoint.
// ============================================================================
UCLASS()
class LAGOLA_API UGolaSaveGame : public USaveGame {
	GENERATED_BODY()
public:
	UPROPERTY() int32 Version = 1;
	// personaggio
	UPROPERTY() FGolaAppearance Look;
	UPROPERTY() uint8 Cls = 0;
	UPROPERTY() float HP = 100;
	UPROPERTY() float MaxHP = 100;
	UPROPERTY() float Stamina = 100;
	UPROPERTY() float MaxStamina = 100;
	UPROPERTY() float Vuoto = 0;
	UPROPERTY() float Lacer = 0;
	UPROPERTY() float Sete = 100;
	UPROPERTY() int32 Level = 1;
	UPROPERTY() int32 XP = 0;
	UPROPERTY() int32 StatVita = 0;
	UPROPERTY() int32 StatStamina = 0;
	UPROPERTY() int32 StatForza = 0;
	UPROPERTY() int32 StatDestrezza = 0;
	UPROPERTY() int32 StatSpirito = 0;
	UPROPERTY() int32 FreePoints = 0;
	UPROPERTY() int32 PerkPoints = 0;
	UPROPERTY() TArray<FString> Perks;
	UPROPERTY() uint8 Rank = 0; UPROPERTY() int32 GuildPoints = 0;
	UPROPERTY() int32 Potions = 2;
	UPROPERTY() int32 AcquaBenedetta = 2; UPROPERTY() bool bHasCompass = false; UPROPERTY() int32 Familiar = -1; UPROPERTY() int32 Monete = 0;
	UPROPERTY() int32 MountsOwned = 0;
	UPROPERTY() int32 MountKind = 0; UPROPERTY() int32 BountyNeed = 0;
	UPROPERTY() int32 BountyHave = 0;
	UPROPERTY() int32 BountyFloor = 1;
	UPROPERTY() int32 BountyPay = 0;
	UPROPERTY() int32 BountyPts = 0; UPROPERTY() FString BountyText; UPROPERTY() FString QuestsSer;
	UPROPERTY() FString WeaponName; UPROPERTY() FGolaWeaponStats WStats; UPROPERTY() int32 WeaponLevel = 1;
	UPROPERTY() int32 WeaponABS = 0; UPROPERTY() float WeaponWHP = 100;
	// mondo
	UPROPERTY() FGolaWorldState World;
	UPROPERTY() TArray<FGolaNpcState> Npcs;
	UPROPERTY() TArray<FString> Flags;
	UPROPERTY() TMap<FString, int32> BestiaryKills; UPROPERTY() TMap<FString, FString> BestiaryInfo; UPROPERTY() TMap<FString, FString> BestiaryCombos; UPROPERTY() TArray<FGolaCavalcatura> Stalla; UPROPERTY() TArray<FGolaPuledro> Puledri; UPROPERTY() TArray<FGolaArma> Armi; UPROPERTY() TArray<FGolaArmatura> Indossa; UPROPERTY() TArray<FGolaArmatura> ArmatureBorsa; UPROPERTY() int32 ArmaSel = -1; UPROPERTY() int32 MiraChieste = 0; UPROPERTY() int32 VisitaGiorno = 5; UPROPERTY() int32 CityChaos = 0; UPROPERTY() int32 PrincipeFloor = -1; UPROPERTY() float FamDegrado = 0.f; UPROPERTY() TMap<FString, float> FamLegame; UPROPERTY() float MiraLegame = 10.f; UPROPERTY() TMap<FString, int32> MiraFatte; UPROPERTY() int32 FamPath = 0; UPROPERTY() int32 FamPositive = 0; UPROPERTY() int32 FamPosDay = 0; UPROPERTY() int32 SewerQuest = 0; UPROPERTY() int32 SewerRats = 0; UPROPERTY() int32 StallaSel = -1; UPROPERTY() int32 StallaBox = 4;   // bestiario: uccisi per specie e scheda
	UPROPERTY() TArray<FGolaArma> BauleArmi; UPROPERTY() TArray<FGolaAccessorio> BauleAcc;
	UPROPERTY() FGolaPersonaggio Pg; UPROPERTY() TArray<FGolaAccessorio> Borsa; UPROPERTY() int32 PuntiPesca = 0;
	UPROPERTY() int32 ReStagno = 0; UPROPERTY() TMap<FString, int32> Esche; UPROPERTY() TMap<FString, FString> RegistroPesca;
	UPROPERTY() TMap<FString, int32> Rep;
	UPROPERTY() TArray<FString> Attivi;   // ACTIVE ITEM
	UPROPERTY() TArray<float> Stati;   // stati alterati in corso
	UPROPERTY() TMap<FString, int32> Materials;
	UPROPERTY() int32 Checkpoint = 1;
	UPROPERTY() int32 DeepestFloor = 0;
	UPROPERTY() int32 SaleCollected = 0;
	UPROPERTY() TArray<bool> BossAlive;
	UPROPERTY() TArray<int32> BossKills;
	UPROPERTY() TArray<int32> BossStato;   // padroni (8 nov): bit 0 evoluto in giro, 1 mostri, 2 minerali, 3 in tana, 4 caccia; 8-11 comparse al sesto piano; 12-15 cristalli; 16+ umani divorati
	UPROPERTY() float MediaMostri = 200.f;
	UPROPERTY() FDateTime SavedAt;
};
