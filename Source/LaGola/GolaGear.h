#pragma once
#include "CoreMinimal.h"
#include "GolaTypes.h"
#include "GolaGear.generated.h"

// ============================================================================
//  EQUIPAGGIAMENTO STILE DARK CLOUD (struttura; i numeri sono provvisori, si bilanciano giocando)
//  Arma: 4 statistiche + WHP + 6 elementi + 6 ammazza-famiglia + abilità innate + slot + ABS/livello + evoluzioni.
//  A WHP 0 l'arma SI PERDE (tranne quella iniziale). Al livello successivo l'arma ASSORBE gli accessori negli slot.
//  Dal +5 un'arma si può sciogliere in SFERA DI SINTESI (60% dei valori) da incastonare in un'altra.
//  SLOT COME DARK CLOUD: 1 slot BLU riservato alla sfera (una sola per arma) + da 1 a 5 slot normali (max 6 in tutto).
//  Un accessorio incastonato NON si toglie più: resta lì finché il livello successivo lo assorbe.
//  Raramente, dopo un livello o un'evoluzione, uno slot normale diventa x2 (raddoppia l'accessorio; mai lo slot blu).
//  Armatura: 7 posti, Difesa, peso, resistenze, effetto, slot per gemme da armatura, miglioramento +0..+5.
// ============================================================================

UENUM(BlueprintType) enum class EGolaElem : uint8 { Fuoco, Gelo, Tuono, Vento, Sacro, Vuoto, Acqua, Erba, Num UMETA(Hidden) };
#define GOLA_NELEM 8   // Fuoco, Gelo, Tuono, Vento, Sacro, Vuoto, Acqua, Erba (Acqua ed Erba in fondo: i salvataggi vecchi restano validi)
UENUM(BlueprintType) enum class EGolaArmaTipo : uint8 { Spada, Spadone, Ascia, Mazza, Lancia, Pugnali, Arco, Balestra, Bastone, Pistola, PistolaPesante, DoppiePistole, LamaLunga, SpadaCorta, DoppieLame };   // i nuovi in fondo: i salvataggi vecchi restano validi
UENUM(BlueprintType) enum class EGolaPosto : uint8 { Elmo, Corpo, Guanti, Stivali, Anello1, Anello2, Amuleto, Num UMETA(Hidden) };

/** Abilità innate (anche delle armature): bit in una maschera. */
namespace GolaAbil {
	enum : uint32 { AssorbiVita = 1 << 0, Critico = 1 << 1, AbsSu = 1 << 2, Furto = 1 << 3, Veleno = 1 << 4, NonSiSpezza = 1 << 5, Riflessi = 1 << 6, RubaAnima = 1 << 7,
	                Rigenerazione = 1 << 8, Spine = 1 << 9, AssorbiMagia = 1 << 10, PassoSilenzioso = 1 << 11, UltimoRespiro = 1 << 12, Count = 13 };
	const TCHAR* Nome(int32 Bit);
}

/** Tutti i valori che un'arma (o un accessorio, o una sfera) può portare. */
USTRUCT(BlueprintType)
struct FGolaArmaValori {
	GENERATED_BODY()
	UPROPERTY() float Attacco = 0;
	UPROPERTY() float Resistenza = 0;
	UPROPERTY() float Velocita = 0;
	UPROPERTY() float Magia = 0;
	UPROPERTY() float Elem[8];      // Fuoco, Gelo, Tuono, Vento, Sacro, Vuoto, Acqua, Erba (0..99)
	UPROPERTY() float Anti[6];      // per EGolaFam: Bestia, NonMorto, Spirito, Demone, Drago, Errante (0..99)
	UPROPERTY() uint32 Abil = 0;
	FGolaArmaValori() { for (int32 i = 0; i < GOLA_NELEM; i++) Elem[i] = 0.f; for (int32 i = 0; i < 6; i++) Anti[i] = 0.f; }
	FGolaArmaValori& operator+=(const FGolaArmaValori& O);
	FGolaArmaValori Scala(float K) const;                   // per le sfere (abilità comprese)
	void Limita();                                          // elementi e anti 0..99, statistiche >= 0
};

/** Accessorio da incastonare: pietra, sigillo, rinforzo, gemma, sfera di sintesi. */
USTRUCT(BlueprintType)
struct FGolaAccessorio {
	GENERATED_BODY()
	UPROPERTY() FString Nome;
	UPROPERTY() FGolaArmaValori V;
	UPROPERTY() bool bSfera = false;                        // creata sciogliendo un'arma
	UPROPERTY() bool bDaArmatura = false;                   // gemma da armatura (resistenze)
	UPROPERTY() float Res[8];        // solo per le gemme da armatura
	UPROPERTY() float Difesa = 0;
	UPROPERTY() int32 Prezzo = 100;
	FGolaAccessorio() { for (int32 i = 0; i < GOLA_NELEM; i++) Res[i] = 0.f; }
};

/** Ramo di evoluzione: soglie da raggiungere per diventare un'altra arma. */
USTRUCT(BlueprintType)
struct FGolaRamo {
	GENERATED_BODY()
	UPROPERTY() FString Verso;
	UPROPERTY() FGolaArmaValori Soglie;                     // 0 = nessun requisito su quel valore
};

/** Definizione (catalogo) di un'arma. */
USTRUCT(BlueprintType)
struct FGolaArmaDef {
	GENERATED_BODY()
	UPROPERTY() FString Nome;
	UPROPERTY() EGolaArmaTipo Tipo = EGolaArmaTipo::Spada;
	UPROPERTY() FGolaArmaValori Base;
	UPROPERTY() float WHPMax = 40;
	UPROPERTY() int32 Slot = 2;
	UPROPERTY() int32 Prezzo = 300;
	UPROPERTY() TArray<FGolaRamo> Rami;
	UPROPERTY() FString Desc;
	// CATALOGO (Tools\genera_armi.py -> Content\Dati\armi.json): id della versione, etichetta ("arma benedetta", "reliquia maledetta"...), natura +1/-1
	UPROPERTY() FString Id; UPROPERTY() FString Etichetta; UPROPERTY() int32 Natura = 0; UPROPERTY() int32 Livello = 0; UPROPERTY() int32 Linea = 0;
	UPROPERTY() int32 PianoMin = 1; UPROPERTY() FString Dove; UPROPERTY() bool bCatalogo = false; UPROPERTY() bool bVendibile = true; UPROPERTY() FString ElemDom;
};

/** Un'arma posseduta. */
USTRUCT(BlueprintType)
struct FGolaArma {
	GENERATED_BODY()
	UPROPERTY() FString Def;                                // nome nel catalogo
	UPROPERTY() FGolaArmaValori V;                          // valori attuali (base + livelli + assorbiti)
	UPROPERTY() float WHP = 40;
	UPROPERTY() float WHPMax = 40;
	UPROPERTY() float ABS = 0;
	UPROPERTY() int32 Livello = 0;                          // +0, +1, ...
	UPROPERTY() int32 SlotN = 2;                            // slot NORMALI (1..5), più lo slot blu della sfera
	UPROPERTY() TArray<FGolaAccessorio> Slot;               // SlotN posizioni; Nome vuoto = slot libero
	UPROPERTY() FGolaAccessorio Sfera;                      // slot blu (Nome vuoto = libero)
	UPROPERTY() int32 X2Mask = 0;                           // bit i = slot normale i raddoppiato
	static constexpr int32 MaxSlotNormali = 5;
	bool SlotLibero(int32 i) const { return !Slot.IsValidIndex(i) || Slot[i].Nome.IsEmpty(); }
	bool SlotX2(int32 i) const { return (X2Mask >> i) & 1; }
	int32 SlotPieni() const { int32 n = 0; for (const FGolaAccessorio& X : Slot) if (!X.Nome.IsEmpty()) n++; return n; }
	UPROPERTY() bool bIniziale = false;                     // l'arma iniziale non si perde mai
	FGolaArmaValori Totale() const;                         // valori + accessori incastonati
	float AbsPerLivello() const { return 30.f + 12.f * Livello; }
};

/** Pezzo d'armatura. */
USTRUCT(BlueprintType)
struct FGolaArmatura {
	GENERATED_BODY()
	UPROPERTY() FString Nome;
	UPROPERTY() EGolaPosto Posto = EGolaPosto::Corpo;
	UPROPERTY() bool bPesante = false;
	UPROPERTY() float Difesa = 5;
	UPROPERTY() float Res[8];        // -0.5 .. +0.75 (frazione di danno elementale ridotta)
	UPROPERTY() uint32 Abil = 0;
	UPROPERTY() int32 SlotN = 1;
	UPROPERTY() TArray<FGolaAccessorio> Slot;
	UPROPERTY() int32 Miglioria = 0;                        // +0..+5 alla fucina
	UPROPERTY() int32 Prezzo = 200;
	FGolaArmatura() { for (int32 i = 0; i < GOLA_NELEM; i++) Res[i] = 0.f; }
	float DifesaTot() const;
};

/** Debolezze di un bersaglio: moltiplicatore per elemento (-1 immune .. +1 doppio) e difese. */
struct FGolaBersaglio {
	EGolaFam Fam = EGolaFam::Bestia;
	float Debol[8] = { 0, 0, 0, 0, 0, 0, 0, 0 };
	float Difesa = 0, DifesaMagica = 0;
};

/** Risultato di un colpo. */
struct FGolaColpo {
	float Fisico = 0, Elementale = 0, Totale = 0, Cura = 0, Barcollamento = 0;
	bool bCritico = false; int32 ElemPrincipale = -1;
};

struct FGolaGear {
	static const TArray<FGolaArmaDef>& Armi();
	static const FGolaArmaDef* Arma(const FString& Nome);   // per nome o per id del catalogo
	static void CaricaCatalogo(TArray<FGolaArmaDef>& A);
	static bool DueMani(EGolaArmaTipo T);        // due mani: niente scudo né magia nell'altra mano
	static bool DaFuoco(EGolaArmaTipo T);        // pistole: stile a colpi e ricarica
	static bool ConScudo(EGolaArmaTipo T);       // armi che si possono portare con lo scudo
	static const TCHAR* NomeTipo(EGolaArmaTipo T);
	static const TArray<FGolaAccessorio>& Accessori();
	static const FGolaAccessorio* Accessorio(const FString& Nome);
	static const TArray<FGolaArmatura>& Armature();
	static FGolaArma Nuova(const FString& Def, bool bIniziale = false);
	/** Incastona (come Dark Cloud): la sfera va solo nello slot blu; il resto nello slot Pos (o nel primo libero, preferendo un x2).
	 *  false se occupato/pieno. Non esiste lo "sfila": si assorbe al livello. */
	static bool Incastona(FGolaArma& A, const FGolaAccessorio& X, int32 Pos = -1);
	/** Probabilità che a ogni livello/evoluzione nasca uno slot x2 (rara). */
	static constexpr float ProbX2 = 0.04f;
	static void TiraX2(FGolaArma& A, FRandomStream* R = nullptr);
	/** ABS dall'uccisione; ritorna i livelli guadagnati. L'ABS in eccesso al livello si perde (come Dark Cloud). */
	static int32 DaiABS(FGolaArma& A, float Punti);
	/** Usura per colpo; true se l'arma si è appena rotta (WHP a 0). Chi chiama la toglie se non è l'iniziale. */
	static bool Usura(FGolaArma& A, float Quanto = 1.f);
	static void Ripara(FGolaArma& A, float Frazione = 1.f);
	/** Rami di evoluzione disponibili ora (soglie raggiunte). */
	static TArray<FString> EvoluzioniPronte(const FGolaArma& A);
	/** Quanto manca per ogni soglia di un ramo (per le barre del menu): 0..1 per valore richiesto. */
	static float ProgressoRamo(const FGolaArma& A, const FGolaRamo& R);
	static bool Evolvi(FGolaArma& A, const FString& Verso);
	/** Sfera di sintesi: solo dal +5. */
	static bool Sciogli(const FGolaArma& A, FGolaAccessorio& Out);
	/** Il calcolo del danno: arma, bonus dell'abilità d'arma e dei talenti, bersaglio. */
	static FGolaColpo Danno(const FGolaArmaValori& V, float MulFisico, float MulElem, float CritBonus, float CritMul, float AssorbiFraz, const FGolaBersaglio& B, FRandomStream* R = nullptr);
	/** Debolezze elementali di base per famiglia (provvisorie; i singoli mostri potranno sovrascriverle). */
	static FGolaBersaglio BersaglioFamiglia(EGolaFam F, float Difesa = 0.f);
	static const TCHAR* ElemNome(int32 E); static uint32 DeboleA(int32 E);   // tabella delle debolezze: maschera degli elementi che battono E
	static FLinearColor ElemColore(int32 E);
};
