#pragma once
#include "CoreMinimal.h"
#include "GolaPerks.generated.h"

// ============================================================================
//  ABILITÀ STILE SKYRIM (niente classi): 16 abilità che salgono USANDOLE (15 -> 100).
//  Ogni salita di abilità dà esperienza al personaggio; a ogni livello del personaggio: +Vita/+Stamina/+Magia a scelta e 1 punto talento.
//  Ogni abilità ha la sua costellazione di talenti: requisito di livello d'abilità + talento precedente; alcuni hanno più gradi.
//  Arrivata a 100 un'abilità si può rendere LEGGENDARIA: torna a 15 e restituisce i suoi punti talento.
//  I numeri sono provvisori (si bilanciano giocando).
// ============================================================================

UENUM(BlueprintType)
enum class EGolaAbilita : uint8 {
	UnaMano, DueMani, Tiro, Parata, ArmaturaPesante, Fucina,                 // Guerriero (rosso)
	Distruzione, Sacro, Vuoto, Evocazione, Incantamento,                     // Mago (blu)
	ArmaturaLeggera, Acrobazia, Furtivita, Alchimia, Eloquenza,              // Ladro (verde)
	Num UMETA(Hidden)
};

struct FGolaTalentoDef {
	const TCHAR* Id; EGolaAbilita Ab; const TCHAR* Nome; const TCHAR* Desc;
	int32 Req;            // livello d'abilità richiesto per il 1° grado
	int32 Gradi;          // 1..5 (ogni grado richiede +20 di livello d'abilità)
	const TCHAR* Prima;   // talento precedente sulla linea (nullptr = radice)
	float X, Y;           // posizione nella costellazione (0..1)
};

USTRUCT(BlueprintType)
struct FGolaAbilitaStato {
	GENERATED_BODY()
	UPROPERTY() float Livello = 15.f;      // 15..100
	UPROPERTY() float Xp = 0.f;            // verso il prossimo livello
	UPROPERTY() int32 Leggendaria = 0;     // quante volte è stata resa leggendaria
};

USTRUCT(BlueprintType)
struct FGolaPersonaggio {
	GENERATED_BODY()
	UPROPERTY() TArray<FGolaAbilitaStato> Ab;          // EGolaAbilita::Num elementi
	UPROPERTY() TMap<FString, int32> Talenti;          // id -> grado
	UPROPERTY() int32 Livello = 1;
	UPROPERTY() float XpPersonaggio = 0.f;
	UPROPERTY() int32 PuntiTalento = 0;
	UPROPERTY() int32 LivelliDaScegliere = 0;          // livelli in cui devi ancora scegliere Vita/Stamina/Magia
	UPROPERTY() float Magia = 0.f;                     // MAGIA scelta ai livelli: +1% di danno elementale per punto (le gemme e le armi elementali rendono di più)
	void Init();
	int32 Grado(const FString& Id) const { const int32* G = Talenti.Find(Id); return G ? *G : 0; }
	bool Ha(const FString& Id) const { return Grado(Id) > 0; }
};

struct FGolaPerks {
	static const TArray<FGolaTalentoDef>& Talenti();
	static const FGolaTalentoDef* Talento(const FString& Id);
	static const TCHAR* Nome(EGolaAbilita A);
	static int32 Cielo(EGolaAbilita A);                          // 0 guerriero, 1 mago, 2 ladro
	/** Usare un'abilità: Quanto = esperienza grezza (es. danno inflitto/10). Ritorna i livelli d'abilità guadagnati. */
	static int32 Usa(FGolaPersonaggio& P, EGolaAbilita A, float Quanto);
	static float XpPerLivello(float Livello) { return 10.f + Livello * Livello * 0.12f; }
	/** Si può prendere il prossimo grado? Motivo nel testo se no. */
	static bool Prendibile(const FGolaPersonaggio& P, const FString& Id, FString& Perche);
	static bool Prendi(FGolaPersonaggio& P, const FString& Id);
	static bool RendiLeggendaria(FGolaPersonaggio& P, EGolaAbilita A);
	/** Scelta del livello: 0 Vita, 1 Stamina, 2 Magia (+10). */
	static bool ScegliLivello(FGolaPersonaggio& P, int32 Quale, float& Vita, float& Stamina, float& Magia);
	/** Bonus comuni letti dal combattimento. */
	static float MulDanno(const FGolaPersonaggio& P, EGolaAbilita ArmaAbilita);
	static float BonusCritico(const FGolaPersonaggio& P, EGolaAbilita ArmaAbilita);
	static float AssorbiVita(const FGolaPersonaggio& P, EGolaAbilita ArmaAbilita);
	static float MulDifesa(const FGolaPersonaggio& P, bool bPesante);
	static float MulPrezzo(const FGolaPersonaggio& P);           // < 1 = compri a meno
};
