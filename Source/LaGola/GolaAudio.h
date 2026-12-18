#pragma once
#include "CoreMinimal.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundAttenuation.h"

// ============================================================================
//  AUDIO DI LA GOLA — suoni procedurali generati da Tools/Blender/gen_sfx.py
//  (Content_Raw/Audio/S_*.wav -> /Game/LaGola/Audio, importati da gola_import3.py).
//  Tutto è "best effort": se l'asset non c'è non succede nulla, il gioco non si rompe.
//  Effetti 3D:  Colpo_Carne, Colpo_Metallo, Blocco, Freccia, Sparo, Ruggito, Morte_Mostro, Urlo_Goblin,
//               Passo, Pozione, Magia, Esplosione, Cassa, Porta, Colpo_Giocatore, Fuoco_Freddo, Livello, Boss, Cavalcatura
//  Ambienti (loop stereo): Amb_<Kit> per Sale/Bosco/Lago/Caldera/Mare/Pietra/Sole/Tempo/Ventre/Bocca, Amb_Soglia (città), Amb_Brace (Selva, 3D)
// ============================================================================
// ---------------------------------------------------------------- OPZIONI (Saved/opzioni.txt, una riga chiave=valore)
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
struct FGolaOpt {
	float Sfx = 1.f, Voci = 1.f, Ambiente = 1.f, Scossa = 1.f, Interfaccia = 1.f; bool bVoci = true;
	static FGolaOpt& Get() { static FGolaOpt O; static bool bLoaded = false; if (!bLoaded) { bLoaded = true; O.Load(); } return O; }
	static FString Path() { return FPaths::ProjectSavedDir() / TEXT("opzioni.txt"); }
	void Load() { TArray<FString> L; if (!FFileHelper::LoadFileToStringArray(L, *Path())) return;
		for (const FString& R : L) { FString K, V; if (!R.Split(TEXT("="), &K, &V)) continue; const float F = FCString::Atof(*V);
			if (K == TEXT("sfx")) Sfx = F; else if (K == TEXT("voci")) Voci = F; else if (K == TEXT("ambiente")) Ambiente = F; else if (K == TEXT("scossa")) Scossa = F; else if (K == TEXT("interfaccia")) Interfaccia = F; else if (K == TEXT("doppiaggio")) bVoci = F > 0.5f; }
		Clamp(); }
	void Clamp() { Sfx = FMath::Clamp(Sfx, 0.f, 1.f); Voci = FMath::Clamp(Voci, 0.f, 1.f); Ambiente = FMath::Clamp(Ambiente, 0.f, 1.f); Scossa = FMath::Clamp(Scossa, 0.f, 1.f); Interfaccia = FMath::Clamp(Interfaccia, 0.8f, 1.3f); }
	void Save() const { TArray<FString> L; L.Add(FString::Printf(TEXT("sfx=%.2f"), Sfx)); L.Add(FString::Printf(TEXT("voci=%.2f"), Voci)); L.Add(FString::Printf(TEXT("ambiente=%.2f"), Ambiente));
		L.Add(FString::Printf(TEXT("scossa=%.2f"), Scossa)); L.Add(FString::Printf(TEXT("interfaccia=%.2f"), Interfaccia)); L.Add(FString::Printf(TEXT("doppiaggio=%d"), bVoci ? 1 : 0));
		if (!FParse::Param(FCommandLine::Get(), TEXT("collaudo"))) FFileHelper::SaveStringArrayToFile(L, *Path()); }
};
/** (20 nov) suono per percorso, con memoria: chi c'e resta caricato, chi manca non si cerca piu. Prima ogni suono mancante (voci non doppiate,
 *  la campana) rifaceva LoadObject a vuoto, e ogni tentativo bloccava il gioco con un caricamento sincrono: 313 scatti in mezz'ora di partita di Brendon. */
LAGOLA_API USoundBase* GolaSoundPath(const FString& Package);
inline USoundBase* GolaSound(const FString& Name) { return GolaSoundPath(FString::Printf(TEXT("/Game/LaGola/Audio/S_%s"), *Name)); }
// attenuazione condivisa: pieno volume entro 6 m, sfuma fino a 30 m (i WAV non hanno attenuazione propria)
inline USoundAttenuation* GolaAttenuation() {
	static TWeakObjectPtr<USoundAttenuation> Cached;
	if (!Cached.IsValid()) {
		USoundAttenuation* A = NewObject<USoundAttenuation>(GetTransientPackage(), NAME_None, RF_Transient); A->AddToRoot();
		A->Attenuation.bAttenuate = true; A->Attenuation.bSpatialize = true; A->Attenuation.AttenuationShape = EAttenuationShape::Sphere;
		A->Attenuation.AttenuationShapeExtents = FVector(600.f); A->Attenuation.FalloffDistance = 2400.f;
		Cached = A;
	}
	return Cached.Get();
}
// suono 3D a una posizione (pitch leggermente casuale per non sembrare un disco rotto)
inline void GolaSfx(const UObject* WC, const FString& Name, const FVector& Loc, float Vol = 1.f, float Pitch = 1.f, float PitchJitter = 0.08f) {
	if (!WC) return;
	if (USoundBase* S = GolaSound(Name)) UGameplayStatics::PlaySoundAtLocation(WC, S, Loc, Vol * FGolaOpt::Get().Sfx, Pitch * FMath::FRandRange(1.f - PitchJitter, 1.f + PitchJitter), 0.f, GolaAttenuation());
}
// suono 2D (interfaccia, giocatore)
inline void GolaSfx2D(const UObject* WC, const FString& Name, float Vol = 1.f, float Pitch = 1.f) {
	if (!WC) return;
	if (USoundBase* S = GolaSound(Name)) UGameplayStatics::PlaySound2D(WC, S, Vol * FGolaOpt::Get().Sfx, Pitch);
}
