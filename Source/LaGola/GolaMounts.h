#pragma once
#include "CoreMinimal.h"
#include "GolaMounts.generated.h"

// ============================================================================
//  SCUDERIE DI SOGLIA — cavalcature vere (struttura; numeri a sentimento, si bilanciano giocando)
//  - 9 razze, ognuna con statistiche base e un aspetto (per ora usa uno dei 3 modelli: cavallo, cervo, cinghiale).
//  - Ogni animale è unico: statistiche con variazione, 1-2 tratti, nome, età, legame con te, fame, salute.
//  - In scuderia: compra/vendi, nutri (fieno, avena, mele, carne), addestra (costa monete e giorni), ferratura e bardatura,
//    allevamento (due animali della stessa famiglia -> un puledro che eredita tratti e statistiche dopo 3 giorni),
//    corse con scommesse contro 5 rivali. Box massimo 4 (si allarga comprandone altri).
//  - In gioco: Velocità -> velocità in sella; Resistenza -> quanto galoppa; Coraggio -> non scappa vicino ai boss;
//    Carico -> borse (oggetti in più); Legame alto -> arriva prima al fischio e ti difende se è Mordace.
// ============================================================================

namespace GolaTratto {
	enum : uint32 { ZoccoloAcciaio = 1 << 0, Nuotatore = 1 << 1, Notturno = 1 << 2, Testardo = 1 << 3, Fedele = 1 << 4, Pauroso = 1 << 5, Instancabile = 1 << 6, Mordace = 1 << 7, Count = 8 };
	const TCHAR* Nome(int32 Bit); const TCHAR* Desc(int32 Bit);
}

USTRUCT(BlueprintType)
struct FGolaCavalcatura {
	GENERATED_BODY()
	UPROPERTY() FString Nome;
	UPROPERTY() int32 Razza = 0;
	UPROPERTY() float Velocita = 50;
	UPROPERTY() float Resistenza = 50;
	UPROPERTY() float Coraggio = 50;
	UPROPERTY() float Carico = 50;   // 0..100
	UPROPERTY() float Legame = 10;
	UPROPERTY() float Fame = 0;
	UPROPERTY() float Salute = 100;                        // 0..100 (Fame 100 = affamato)
	UPROPERTY() int32 Eta = 0;                                                     // giorni
	UPROPERTY() uint32 Tratti = 0;
	UPROPERTY() int32 Ferri = 0;                                                   // 0..3 (maniscalco)
	UPROPERTY() int32 Bardatura = 0;                                               // 0 nessuna, 1 sella, 2 sella+borse, 3 corazza
	UPROPERTY() int32 AddestraGiorni = 0; UPROPERTY() int32 AddestraStat = -1;     // addestramento in corso
	UPROPERTY() int32 Vittorie = 0;
	float VelocitaSella() const;     // moltiplicatore velocità di galoppo
	int32 BorseExtra() const;        // slot di inventario in più
};

/** Gravidanza/puledro in arrivo. */
USTRUCT(BlueprintType)
struct FGolaPuledro {
	GENERATED_BODY()
	UPROPERTY() FGolaCavalcatura Figlio;
	UPROPERTY() int32 Giorni = 3;
};

struct FGolaRazza { const TCHAR* Nome; int32 Famiglia; int32 Modello; float V, R, C, K; int32 Prezzo; const TCHAR* Desc; };

struct FGolaScuderia {
	static const TArray<FGolaRazza>& Razze();
	static FGolaCavalcatura Nasce(int32 Razza, FRandomStream& R);
	static int32 PrezzoVendita(const FGolaCavalcatura& C);
	/** Cibo: 0 fieno, 1 avena, 2 mele, 3 carne (solo carnivori). Ritorna false se non lo mangia. */
	static bool Nutri(FGolaCavalcatura& C, int32 Cibo);
	static int32 PrezzoCibo(int32 Cibo);
	/** Addestramento: stat 0 vel, 1 res, 2 cor, 3 car. Dura 2 giorni, costa in base al livello. */
	static int32 PrezzoAddestra(const FGolaCavalcatura& C, int32 Stat);
	static bool Addestra(FGolaCavalcatura& C, int32 Stat);
	/** Un giorno che passa in scuderia: fame, età, addestramento che finisce, salute. */
	static void Giorno(FGolaCavalcatura& C, bool bInScuderia);
	/** Allevamento: stessa famiglia, entrambi adulti (Eta >= 5). */
	static bool PuoAllevare(const FGolaCavalcatura& A, const FGolaCavalcatura& B);
	static FGolaCavalcatura Figlio(const FGolaCavalcatura& A, const FGolaCavalcatura& B, FRandomStream& R);
	/** Corsa: posizione d'arrivo (1 = primo) contro 5 rivali; Log con il racconto. */
	static int32 Corsa(const FGolaCavalcatura& C, FRandomStream& R, FString& Log);
	static FString Scheda(const FGolaCavalcatura& C);
};
