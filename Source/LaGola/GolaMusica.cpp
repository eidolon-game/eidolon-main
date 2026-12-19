// MUSICA (27 nov) — Brendon: "musichette per l'ambientazione e musiche diverse se c'è un pericolo o no; città e piani avranno musiche diverse;
// anche i boss saranno unici". Tre stati: CALMA, PERICOLO (un mostro ti ha visto o stai combattendo), PADRONE (tema unico per ogni padrone).
// Ogni ambiente ha i suoi brani: Soglia, interni, i 10 biomi dei piani, il Velluto. I brani si cercano per nome in /Game/LaGola/Musica:
//   M_<Ambiente>_Calma, M_<Ambiente>_Pericolo, M_Boss_<NomeSenzaSpazi>   (es. M_Soglia_Calma, M_Bosco_Pericolo, M_Boss_Gashadokuro)
// con ripieghi (M_Piani_Calma, M_Pericolo, M_Boss) se un brano manca: si aggiungono brani senza toccare il codice.
// Due canali che si danno il cambio con dissolvenza; caricamento in sottofondo (niente scatti). Volume: gola.Musica (0-1).
#include "CoreMinimal.h"
#include "GolaGameMode.h"
#include "GolaMemoria.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaAudio.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "Components/AudioComponent.h"
#include "Misc/PackageName.h"
#include "Misc/App.h"
#if !UE_BUILD_SHIPPING
#include "GolaProvaAudio.h"
#endif

static float GMusVol = 0.55f;
static FAutoConsoleVariableRef CVarMusVol(TEXT("gola.Musica"), GMusVol, TEXT("Volume della musica (0-1)"));
static float GMusDissolvenza = 2.5f;
static FAutoConsoleVariableRef CVarMusDis(TEXT("gola.MusicaDissolvenza"), GMusDissolvenza, TEXT("Secondi di dissolvenza fra un brano e l'altro"));

namespace {
	TWeakObjectPtr<UAudioComponent> GmCanale[2]; int32 GmAttivo = 0;
	FString GmBranoOra;          // pacchetto del brano che suona
	FString GmVoluto;            // pacchetto voluto (in caricamento)
	float GmPericoloT = 0.f;     // il pericolo resta qualche secondo dopo l'ultimo segnale (niente musica che salta)
	float GmControlloT = 0.f;
	TMap<FString, bool> GmEsiste;
	TSet<FString> GmInArrivo;
}
void GolaCaricaDopo(const FString& Package, TFunction<void(UObject*)> Fine);   /* GolaSentinella.cpp */

static bool GmC(const FString& Nome) {   // il brano c'è?
	if (const bool* B = GmEsiste.Find(Nome)) return *B; const bool bOk = FPackageName::DoesPackageExist(TEXT("/Game/LaGola/Musica/") + Nome); GmEsiste.Add(Nome, bOk); return bOk; }
static FString GmPrimo(std::initializer_list<FString> Nomi) { for (const FString& N : Nomi) if (!N.IsEmpty() && GmC(N)) return TEXT("/Game/LaGola/Musica/") + N; return FString(); }

static FString GmAmbiente(AGolaGameMode* GM) {
	if (GM->CurrentFloor <= 0) return GM->InInterior() ? (TEXT("Interno_") + GM->InteriorKind) : TEXT("Soglia");
	if (GM->CurrentFloor == 69) return TEXT("Velluto");
	static const TCHAR* Bio[10] = { TEXT("Cripte"), TEXT("Bosco"), TEXT("Lago"), TEXT("Caldera"), TEXT("Mare"), TEXT("Pietra"), TEXT("Sole"), TEXT("Tempo"), TEXT("Ventre"), TEXT("Bocca") };
	return Bio[FMath::Clamp((GM->CurrentFloor - 1) / 10, 0, 9)];
}

static void GmSuona(UObject* WC, const FString& Pacchetto) {
	if (Pacchetto == GmBranoOra) return;
	if (Pacchetto.IsEmpty()) {   // silenzio: sfuma quello che suona
		if (UAudioComponent* A = GmCanale[GmAttivo].Get()) A->FadeOut(GMusDissolvenza, 0.f); GmBranoOra.Empty(); return; }
	GmVoluto = Pacchetto;
	const FString Ob = Pacchetto + TEXT(".") + FPaths::GetBaseFilename(Pacchetto);
	if (GmInArrivo.Contains(Ob)) return;
	if (USoundBase* Gia = FindObject<USoundBase>(nullptr, *Ob)) {
		if (UAudioComponent* Vec = GmCanale[GmAttivo].Get()) Vec->FadeOut(GMusDissolvenza, 0.f);
		GmAttivo = 1 - GmAttivo; UAudioComponent* Nu = GmCanale[GmAttivo].Get();
		if (!Nu) { Nu = UGameplayStatics::CreateSound2D(WC, Gia, 1.f, 1.f, 0.f, nullptr, true, false); if (Nu) { Nu->bIsUISound = false; Nu->bAutoDestroy = false; Nu->AddToRoot(); } GmCanale[GmAttivo] = Nu; }
		if (!Nu) return;
		Nu->SetSound(Gia); Nu->SetVolumeMultiplier(GMusVol * FGolaOpt::Get().Ambiente); Nu->FadeIn(GMusDissolvenza, 1.f, 0.f);
		GmBranoOra = Pacchetto; UE_LOG(LogTemp, Warning, TEXT("[MUSICA] %s"), *Pacchetto); return; }
	GmInArrivo.Add(Ob);
	TWeakObjectPtr<UObject> WWc = WC;
	GolaCaricaDopo(Pacchetto, [Ob, Pacchetto, WWc](UObject* O) { GmInArrivo.Remove(Ob); if (Cast<USoundBase>(O)) { if (GmVoluto == Pacchetto && WWc.IsValid()) GmSuona(WWc.Get(), Pacchetto); } else GmEsiste.Add(FPaths::GetBaseFilename(Pacchetto), false); });
}

void GolaMusicaTick(AGolaCharacter* P, float Dt) {
	if (GolaSenzaAudio()) return;
	if (!P || P->UIState != 3) return;   // solo in partita (il creatore del personaggio ha la sua atmosfera)
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P)); if (!GM) return;
	const float RDt = FApp::GetDeltaTime(); GmControlloT -= RDt; GmPericoloT = FMath::Max(0.f, GmPericoloT - RDt);
	if (UAudioComponent* A = GmCanale[GmAttivo].Get()) if (A->IsPlaying()) A->SetVolumeMultiplier(GMusVol * FGolaOpt::Get().Ambiente);
	if (GmControlloT > 0.f) return; GmControlloT = 0.5f;
	// PADRONE: vivo, sveglio e vicino (o l'arena) -> il suo tema
	extern int32 GolaArenaFase(); const int32 Af = GolaArenaFase();
	AGolaFoe* B = GM->ActiveBoss; FString Voluto;
	if (B && !B->bDead && ((Af >= 2 && Af <= 3) || (B->Aware == EGolaAware::Allerta && FVector::Dist2D(B->GetActorLocation(), P->GetActorLocation()) < 4500.f))) {
		FString Nb = B->BossName.IsEmpty() ? B->Def.Name : B->BossName; Nb.ReplaceInline(TEXT(" "), TEXT("")); Nb.ReplaceInline(TEXT("'"), TEXT("")); Nb.ReplaceInline(TEXT(","), TEXT("")); for (TCHAR& MzCh : Nb) { if (MzCh == 0xE0 || MzCh == 0xE1) MzCh = TEXT('a'); else if (MzCh == 0xE8 || MzCh == 0xE9) MzCh = TEXT('e'); else if (MzCh == 0xEC) MzCh = TEXT('i'); else if (MzCh == 0xF2) MzCh = TEXT('o'); else if (MzCh == 0xF9) MzCh = TEXT('u'); }   /* niente accenti nei nomi degli asset */
		Voluto = GmPrimo({ TEXT("M_Boss_") + Nb, B->bMini ? FString(TEXT("M_MezzoPadrone")) : FString(), TEXT("M_Boss") });
		GmPericoloT = 8.f; }
	if (Voluto.IsEmpty()) {
		// PERICOLO: un mostro ostile ti ha visto entro 25 m, o hai appena dato/preso colpi
		for (TActorIterator<AGolaFoe> It(P->GetWorld()); It; ++It) if (!It->bDead && It->bHostile && It->Aware == EGolaAware::Allerta && FVector::DistSquared2D(It->GetActorLocation(), P->GetActorLocation()) < 2500.f * 2500.f) { GmPericoloT = FMath::Max(GmPericoloT, 6.f); break; }
		if (P->bAttacking && GM->CurrentFloor > 0) GmPericoloT = FMath::Max(GmPericoloT, 3.f);
		const FString Amb = GmAmbiente(GM); const bool bPiano = GM->CurrentFloor > 0;
		Voluto = GmPericoloT > 0.f ? GmPrimo({ TEXT("M_") + Amb + TEXT("_Pericolo"), bPiano ? FString(TEXT("M_Piani_Pericolo")) : FString(), TEXT("M_Pericolo") })
		                           : GmPrimo({ TEXT("M_") + Amb + TEXT("_Calma"), bPiano ? FString(TEXT("M_Piani_Calma")) : FString(TEXT("M_Soglia_Calma")) });
	}
	GmSuona(P, Voluto);
}
