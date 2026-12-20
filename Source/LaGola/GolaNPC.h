#pragma once
#include "CoreMinimal.h"
#include "GolaTypes.h"
#include "GolaDialogue.h"
#include "GolaNPC.generated.h"

// ============================================================================
//  NPC VIVI DI SOGLIA
//  Ogni NPC ha: personalità fissa, emozioni che cambiano (8 di Plutchik + umore), memoria di ciò che il giocatore
//  gli ha fatto (a lui, ai parenti, agli amici), una rete sociale (parenti/amici/conoscenti), pregiudizi di specie
//  con una storia dietro (alcuni si ricredono, altri mai), routine su cicli di più giorni, consapevolezza del mondo
//  (piani, boss, Grigiore, onore, ricercato, asse Gola), e per alcuni una linea di romance.
// ============================================================================

UENUM(BlueprintType)
enum class EGolaSpecie : uint8 { Umano, Elfo, Orco, Nano, Fata, Demone, ElfoScuro };

UENUM(BlueprintType)
enum class EGolaEmo : uint8 { Gioia, Fiducia, Paura, Sorpresa, Tristezza, Disgusto, Rabbia, Attesa, N };

USTRUCT(BlueprintType)
struct FNpcMemory {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Kind;      // "parlato","quest_accettata","quest_finita","quest_abbandonata","aiuto","aiuto_amico","aiuto_parente","danno","danno_amico","crimine_visto","regalo","flirt","boss_ucciso","abbracciato_gola","ripudiato_gola"
	UPROPERTY(BlueprintReadOnly) float Valence = 0;  // -1..1 quanto gli è piaciuto
	UPROPERTY(BlueprintReadOnly) float Day = 0;      // giorno di gioco
	UPROPERTY(BlueprintReadOnly) FString Detail;
	UPROPERTY(BlueprintReadOnly) FString About;      // id dell'NPC coinvolto (se amico/parente)
};

USTRUCT(BlueprintType)
struct FNpcPrejudice {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) EGolaSpecie Specie = EGolaSpecie::Umano;
	UPROPERTY(BlueprintReadOnly) float Bias = 0;        // -1 odio ... +1 simpatia
	UPROPERTY(BlueprintReadOnly) float Rigidity = 0.5f; // 0 si ricrede in fretta ... 1 non cambia mai
	UPROPERTY(BlueprintReadOnly) FString Reason;        // "" nessuno, "aggredito", "parente_ucciso", "peggio", "educazione", "concilio"
};

USTRUCT(BlueprintType)
struct FNpcRoutineStep {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) int32 DayMod = 1;      // ciclo: ogni quanti giorni
	UPROPERTY(BlueprintReadOnly) int32 DayIdx = 0;      // quale giorno del ciclo
	UPROPERTY(BlueprintReadOnly) float H0 = 6;
	UPROPERTY(BlueprintReadOnly) float H1 = 22; // ore
	UPROPERTY(BlueprintReadOnly) FString Place;         // "casa","bottega","tempio","locanda","piazza","mercato","cimitero","argano","gilda","fucina","mura","esuli","assente"
	UPROPERTY(BlueprintReadOnly) FString Doing;         // testo per il giocatore
};

USTRUCT(BlueprintType)
struct FGolaNpcState {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Id;              // "sela","ghorza","brannoc","orwen","maud","oste","dorn","ysolde","padre_aldo","tam","nerys","vedova_irma"
	UPROPERTY(BlueprintReadOnly) FString Name;
	UPROPERTY(BlueprintReadOnly) EGolaSpecie Specie = EGolaSpecie::Umano;
	UPROPERTY(BlueprintReadOnly) FString Role;
	// personalità (Big Five, 0..1) e valori (-1..1)
	UPROPERTY(BlueprintReadOnly) float Apertura = .5f;
	UPROPERTY(BlueprintReadOnly) float Coscienza = .5f;
	UPROPERTY(BlueprintReadOnly) float Estroversione = .5f;
	UPROPERTY(BlueprintReadOnly) float Gradevolezza = .5f;
	UPROPERTY(BlueprintReadOnly) float Nevroticismo = .5f;
	UPROPERTY(BlueprintReadOnly) float ValOnore = 0;
	UPROPERTY(BlueprintReadOnly) float ValPieta = 0;
	UPROPERTY(BlueprintReadOnly) float ValAvidita = 0;
	UPROPERTY(BlueprintReadOnly) float ValConcilio = 0;
	UPROPERTY(BlueprintReadOnly) float ValGola = 0;   // ValGola: -1 ripudia ... +1 abbraccia
	// emozioni correnti 0..1 e umore di fondo -1..1
	UPROPERTY(BlueprintReadOnly) TArray<float> Emo;       // indice EGolaEmo
	UPROPERTY(BlueprintReadOnly) float Umore = 0;
	UPROPERTY(BlueprintReadOnly) float Lutto = 0;         // 0..1, scende lentamente
	// rapporto col giocatore
	UPROPERTY(BlueprintReadOnly) float Affinita = 0;
	UPROPERTY(BlueprintReadOnly) float Fiducia = 0;
	UPROPERTY(BlueprintReadOnly) float Paura = 0;
	UPROPERTY(BlueprintReadOnly) float Rispetto = 0;
	UPROPERTY(BlueprintReadOnly) float Romance = 0; // -100..100 (Romance 0..100)
	UPROPERTY(BlueprintReadOnly) bool bRomanceable = false;
	UPROPERTY(BlueprintReadOnly) bool bMet = false;
	UPROPERTY(BlueprintReadOnly) bool bOffended = false;
	UPROPERTY(BlueprintReadOnly) int32 Talks = 0;
	UPROPERTY(BlueprintReadOnly) TArray<FNpcMemory> Memory;
	UPROPERTY(BlueprintReadOnly) TArray<FNpcPrejudice> Prejudice;
	UPROPERTY(BlueprintReadOnly) TMap<FString, float> Social;   // id -> -1..1 (negativo: nemico; >0.6 amico; parenti marcati in Kin)
	UPROPERTY(BlueprintReadOnly) TSet<FString> Kin;             // parenti
	UPROPERTY(BlueprintReadOnly) TArray<FNpcRoutineStep> Routine;
	UPROPERTY(BlueprintReadOnly) FString Place = TEXT("casa");  // dove si trova adesso
	UPROPERTY(BlueprintReadOnly) FString Doing;
	UPROPERTY(BlueprintReadOnly) bool bAlive = true;
	UPROPERTY(BlueprintReadOnly) bool bLeftTown = false;
	UPROPERTY(BlueprintReadOnly) TArray<FString> Rumors;        // voci che ha sentito (id evento)
	float E(EGolaEmo K) const { return Emo.IsValidIndex((int32)K) ? Emo[(int32)K] : 0.f; }
};

/** Stato del mondo che gli NPC "vedono". Riempito dal GameMode ogni tick lento. */
USTRUCT(BlueprintType)
struct FGolaWorldView {
	GENERATED_BODY()
	int32 Day = 1; float Hour = 8; int32 DeepestFloor = 0; int32 BossesDead = 0; float CityGrigiore = 0; int32 Erranti = 0;
	float Onore = 0; float AsseGola = 0; int32 Wanted = 0; int32 Prigionie = 0; EGolaSpecie PlayerSpecie = EGolaSpecie::Umano; float PlayerLacer = 0; EGuildRank Rank = EGuildRank::F;
	TMap<FString, int32> RepSpecie;   // reputazione per specie (-100..100)
	TSet<FString> Flags;
};

struct FGolaNpcDB {
	static TArray<FGolaNpcState> Create();                                // i 12 abitanti di Soglia con rete sociale, pregiudizi e routine
	static FString SpecieName(EGolaSpecie S, bool bPlural = false);
	static FString RepKey(EGolaSpecie S);                                 // "Umani","Elfi",...
};

struct FGolaNpcBrain {
	/** Decadimento emozioni verso la baseline della personalità, routine, umore. Chiamare ogni ~10 s di gioco. */
	static void SlowTick(FGolaNpcState& N, const FGolaWorldView& W, float DtMinutes);
	/** Applica un evento a questo NPC (e lo registra in memoria). */
	static void Event(FGolaNpcState& N, const FString& Kind, float Valence, const FString& Detail, const FGolaWorldView& W, const FString& About = TEXT(""));
	/** Opinione complessiva sul giocatore, -1..1, combinando pregiudizio (attenuato dalla conoscenza), memoria, onore, asse Gola, voci. */
	static float Opinion(const FGolaNpcState& N, const FGolaWorldView& W);
	static float PrejudiceNow(const FNpcPrejudice& P, const FGolaNpcState& N);   // pregiudizio attuale verso una specie, dopo la conoscenza
	static FString Mood(const FGolaNpcState& N);                                 // etichetta dell'umore ("in lutto","sospettoso",...)
	static FString Greeting(const FGolaNpcState& N, const FGolaWorldView& W);    // saluto composto
	static FString WorldComment(const FGolaNpcState& N, const FGolaWorldView& W);// commento sul mondo
	/** Costruisce il menù di dialogo dinamico per questo NPC. */
	static FGolaDialogue BuildMenu(const FGolaNpcState& N, const FGolaWorldView& W);
	static void UpdateRoutine(FGolaNpcState& N, const FGolaWorldView& W);
	static bool WillTalk(const FGolaNpcState& N, const FGolaWorldView& W, FString& WhyNot);
	static bool RomanceAllowed(const FGolaNpcState& N, const FGolaWorldView& W);   // regole di specie (i nani solo fra nani)
};
