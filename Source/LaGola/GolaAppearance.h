#pragma once
#include "CoreMinimal.h"
#include "GolaNPC.h"
#include "GolaAppearance.generated.h"

// ============================================================================
//  CREATORE DEL PERSONAGGIO — stile Cyberpunk 2077 / Aion 2
//  Tutto è un numero 0..1 (slider) o una scelta. Si applica allo scheletro con morph target quando arriveranno
//  i modelli definitivi; con i segnaposto scala le ossa (SetBoneScale) e cambia i materiali.
//  La SPECIE cambia anche come gli NPC ti trattano (pregiudizi, reputazione per specie).
//  Specie giocabili: Umano, Elfo, Elfo scuro, Orco, Nano, Demone. Le FATE non sono giocabili (solo NPC e lore).
// ============================================================================

UENUM(BlueprintType)
enum class EGolaSesso : uint8 { Femminile, Maschile, Neutro };

USTRUCT(BlueprintType)
struct FGolaAppearance {
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Nome = TEXT("Portatore");
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EGolaSpecie Specie = EGolaSpecie::Umano;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EGolaSesso Sesso = EGolaSesso::Maschile;     // tipo di corpo
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Voce = 0;                               // 0 grave .. 3 acuta, indipendente dal corpo
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Genitali = 0;                           // 0 nessuno, 1, 2 (come Cyberpunk: scelta libera, indipendente dal corpo)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float GenitaliDim = .5f;                     // slider 0..1, range ampio
	// --- corpo (0..1, 0.5 = medio) stile Aion 2 ---
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Altezza = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Corporatura = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Muscoli = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Grasso = .4f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Spalle = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Torace = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Seno = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Vita = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Fianchi = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Glutei = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Braccia = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Mani = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Gambe = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Cosce = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Polpacci = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Piedi = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Collo = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Testa = .5f;
	// --- volto ---
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 VoltoBase = 0;                          // preset 0..9
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Mascella = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Zigomi = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Mento = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Naso = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float NasoLargo = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Occhi = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float OcchiDist = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Bocca = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Labbra = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Orecchie = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Fronte = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TMap<FString, float> Tratti;                 // (24 nov) tratti in piu del volto (GolaPgTratti) e TipoPelle
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Eta = .3f;                              // rughe
	// --- colori e dettagli ---
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor Pelle = FLinearColor(0.75f, 0.58f, 0.48f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor OcchiColore = FLinearColor(0.3f, 0.25f, 0.15f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Capelli = 0;                            // stile 0..15
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor CapelliColore = FLinearColor(0.1f, 0.08f, 0.06f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Barba = 0;                              // 0 niente .. 6
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Sopracciglia = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Cicatrici = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Tatuaggi = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Trucco = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Piercing = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 TrattoSpecie = 0;                       // orecchie elfiche / zanne orchesche / corna demoniache / ali di fata: variante
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Corna = 0;                              // 0 nessuna .. 7 stili (per ogni specie; i demoni le hanno di default)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float CornaLung = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float CornaCurva = .5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor CornaColore = FLinearColor(0.15f, 0.1f, 0.08f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bEterocromia = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor OcchioDestro = FLinearColor(0.3f, 0.25f, 0.15f);

	// Range degli slider: 0..1 copre da molto sotto la media a MOLTO sopra (fino a x3 del medio per muscoli, seno, glutei, genitali; x2.2 per il resto)
	static float Wide(float V) { return V < .5f ? 0.35f + V * 1.3f : 1.f + (V - .5f) * 4.f; }     // 0.35 .. 1 .. 3.0
	static float Mid(float V) { return V < .5f ? 0.6f + V * 0.8f : 1.f + (V - .5f) * 2.4f; }      // 0.6 .. 1 .. 2.2
	/** Scala delle ossa per i segnaposto (finché non ci sono i morph target). */
	FVector BoneScale(const FName& Bone) const;
	// Altezza per specie: ogni specie ha un minimo e un TETTO. I nani non possono essere alti (max 140 cm).
	void HeightRange(float& Lo, float& Hi) const { switch (Specie) { case EGolaSpecie::Nano: Lo = 110; Hi = 140; break; case EGolaSpecie::Orco: Lo = 175; Hi = 225; break; case EGolaSpecie::Elfo: case EGolaSpecie::ElfoScuro: Lo = 160; Hi = 200; break; case EGolaSpecie::Demone: Lo = 165; Hi = 215; break; default: Lo = 150; Hi = 200; } }
	float HeightCm() const { float Lo, Hi; HeightRange(Lo, Hi); return Lo + Altezza * (Hi - Lo); }
	FString Describe() const;
};

/** Menù del creatore (testuale sul HUD finché non c'è l'UI definitiva): pagine Corpo / Volto / Colori / Specie. */
struct FGolaCreator {
	static const TArray<FString>& Fields();                           // nomi dei campi nell'ordine delle pagine
	static float Get(const FGolaAppearance& A, const FString& Field);
	static void Set(FGolaAppearance& A, const FString& Field, float V);
	static void Randomize(FGolaAppearance& A);
	static const TArray<FLinearColor>& Palette(const FString& Field);   // ColorePelle / ColoreCapelli / ColoreOcchi
	static FLinearColor* ColorRef(FGolaAppearance& A, const FString& Field);
	static int32 NearestPal(const FGolaAppearance& A, const FString& Field);
};
