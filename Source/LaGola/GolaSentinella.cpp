// LA SENTINELLA (12 nov, richiesta di Brendon): registra le prestazioni e gli stati anomali, e rimette in salvo il giocatore.
//  - ogni 5 s una riga [PERF] nel log e in Saved\prestazioni.txt: FPS, ms di gioco / disegno / scheda video, quanti attori, luci, NPC, dove sei
//  - ogni 0,25 s controlla il giocatore: sotto la mappa, dentro il pavimento o un muro, fuori dalle caselle calpestabili, fermo mentre spinge
//    -> riga [ANOMALIA] nel log e in Saved\anomalie.txt (con l'ultima posizione sicura) e, se serve, lo riporta sull'ultima posizione sicura.
#include "GolaTraccia.h"
#include "GolaGameMode.h"
#include "GolaMemoria.h"
#include "GolaCharacter.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/PlatformTime.h"
#include "RHI.h"
#include "GolaProf.h"

extern ENGINE_API float GAverageFPS;

static TMap<FString, double> GProfTot;
void GolaProfAdd(const TCHAR* Nome, double Ms) { GProfTot.FindOrAdd(Nome) += Ms; }
FString GolaProfReport(int32 Fotogrammi)
{
	GProfTot.ValueSort([](double A, double B) { return A > B; }); FString R; int32 k = 0;
	for (const auto& Kv : GProfTot) { if (k++ >= 6) break; R += FString::Printf(TEXT(" %s %.2f"), *Kv.Key, Kv.Value / FMath::Max(1, Fotogrammi)); }
	GProfTot.Reset(); return R;
}

namespace
{
	struct FSentinella
	{
		TArray<FVector> Sicure;          // ultime posizioni sicure (a terra, non incastrato)
		uint64 FotogrammaPerf = 0; double ProssimoPerf = 0.0, ProssimoCheck = 0.0, ProssimaSicura = 0.0;
		float FermoT = 0.f, FuoriT = 0.f, IncastroT = 0.f, CadutaT = 0.f;
		FVector UltimaPos = FVector::ZeroVector;
		int32 UltimoPiano = -999; FString UltimoInterno;
		double UltimaAnomalia = -100.0;
	};
	FSentinella GS;

	void ScriviRiga(const TCHAR* File, const FString& Riga)
	{
		const FString P = FPaths::ProjectSavedDir() / File;
		FFileHelper::SaveStringToFile(Riga + LINE_TERMINATOR, *P, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
	}

	FString Dove(AGolaGameMode* GM)
	{
		if (GM->InInterior()) return FString::Printf(TEXT("interno:%s"), *GM->InteriorKind);
		return GM->CurrentFloor <= 0 ? FString(TEXT("Soglia")) : FString::Printf(TEXT("piano %d"), GM->CurrentFloor);
	}
}

void GolaSentinellaTick(AGolaGameMode* GM, float Dt)
{
	if (!GM || !GM->GetWorld()) return;
	UWorld* W = GM->GetWorld();
	const double Ora = FPlatformTime::Seconds();
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0));

	// cambio di luogo: le posizioni sicure di prima non valgono più
	if (GM->CurrentFloor != GS.UltimoPiano || GM->InteriorKind != GS.UltimoInterno)
	{
		GS.Sicure.Reset(); GS.UltimoPiano = GM->CurrentFloor; GS.UltimoInterno = GM->InteriorKind;
		GS.FermoT = GS.FuoriT = GS.IncastroT = GS.CadutaT = 0.f; GS.ProssimaSicura = Ora + 2.0;   // 2 s per assestarsi dopo il caricamento
	}

	// ---- prestazioni ----
	if (Ora >= GS.ProssimoPerf)
	{
		GS.ProssimoPerf = Ora + 5.0;
		const int32 Fot = (int32)FMath::Max<uint64>(1, GFrameCounter - GS.FotogrammaPerf); GS.FotogrammaPerf = GFrameCounter; const FString Prof = GolaProfReport(Fot);
		const float GameMs = FPlatformTime::ToMilliseconds(GGameThreadTime), DrawMs = FPlatformTime::ToMilliseconds(GRenderThreadTime);
		const float GpuMs = FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
		int32 Attori = 0, Luci = 0, LuciOmbra = 0, Scheletri = 0, ScheletriVisti = 0;
		for (TActorIterator<AActor> It(W); It; ++It) Attori++;
		for (TObjectIterator<UPointLightComponent> It; It; ++It) if (It->GetWorld() == W && It->IsRegistered() && It->IsVisible()) { Luci++; if (It->CastShadows) LuciOmbra++; }
		for (TObjectIterator<USkeletalMeshComponent> It; It; ++It) if (It->GetWorld() == W && It->IsRegistered()) { Scheletri++; if (It->WasRecentlyRendered(0.5f)) ScheletriVisti++; }
		const FVector L = P ? P->GetActorLocation() : FVector::ZeroVector;
		const FString R = FString::Printf(TEXT("[PERF] %s fps %.0f | gioco %.1f ms disegno %.1f ms scheda %.1f ms | attori %d luci %d (ombre %d) scheletri %d (visti %d) | %s (%.0f %.0f %.0f) | ms:%s"),
			*FDateTime::Now().ToString(TEXT("%H:%M:%S")), GAverageFPS, GameMs, DrawMs, GpuMs, Attori, Luci, LuciOmbra, Scheletri, ScheletriVisti, *Dove(GM), L.X, L.Y, L.Z, *Prof);
		UE_LOG(LogTemp, Warning, TEXT("%s"), *R); ScriviRiga(TEXT("prestazioni.txt"), R);
		// (15 nov) -statdump: ogni 30 s nei piani, chi tiene il thread di gioco (classi di componenti che fanno Tick) + medie delle statistiche del motore
		static double MzProxDump = 0.0;
		if (GM->CurrentFloor > 0 && Ora >= MzProxDump && FParse::Param(FCommandLine::Get(), TEXT("statdump"))) { MzProxDump = Ora + 30.0;
			TMap<FString, int32> MzCl; for (TObjectIterator<UActorComponent> It; It; ++It) if (It->GetWorld() == W && It->IsRegistered() && It->IsComponentTickEnabled()) MzCl.FindOrAdd(It->GetClass()->GetName())++;
			for (TActorIterator<AActor> It(W); It; ++It) if (It->IsActorTickEnabled()) MzCl.FindOrAdd(TEXT("Attore:") + It->GetClass()->GetName())++;
			MzCl.ValueSort([](int32 A, int32 B) { return A > B; }); FString MzS; int32 MzN = 0; for (const TPair<FString, int32>& Kv : MzCl) { if (MzN++ >= 12) break; MzS += FString::Printf(TEXT(" %s=%d"), *Kv.Key, Kv.Value); }
			UE_LOG(LogTemp, Warning, TEXT("[TICK] %s"), *MzS); ScriviRiga(TEXT("prestazioni.txt"), TEXT("[TICK]") + MzS);
			if (GEngine) { static bool bMzStat = false; if (!bMzStat) { bMzStat = true; GEngine->Exec(W, TEXT("stat game")); } GEngine->Exec(W, TEXT("stat dumpave -num=60 -ms=0.4")); } }
	}

	// ---- stati anomali ----
	if (!P || Ora < GS.ProssimoCheck) return;
	const float Passo = 0.25f; GS.ProssimoCheck = Ora + Passo;
	UCharacterMovementComponent* MC = P->GetCharacterMovement(); UCapsuleComponent* Cap = P->GetCapsuleComponent();
	if (!MC || !Cap) return;
	const FVector L = P->GetActorLocation();
	const bool bATerra = MC->IsMovingOnGround();
	const bool bSpinge = !MC->GetLastInputVector().IsNearlyZero();
	const bool bVolo = MC->MovementMode == MOVE_Flying || MC->MovementMode == MOVE_None;   // cinematiche, argano, corde: non toccare
	bool bIncastrato = false;
	{
		FCollisionQueryParams Q(SCENE_QUERY_STAT(GolaSentinella), false, P);
		const float R = Cap->GetScaledCapsuleRadius() * 0.8f, H = Cap->GetScaledCapsuleHalfHeight() * 0.8f;
		bIncastrato = W->OverlapBlockingTestByChannel(L, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(R, H), Q);
	}
	const bool bDungeon = GM->CurrentFloor > 0 && !GM->InInterior();
	extern bool GolaSuPedana(const FVector& L); extern bool GolaInCorrente(); extern bool GolaInAcqua(const FVector& L);   /* (15 nov) funghi-pedana e correnti del Bosco Rovesciato (GolaFunghi.cpp) */
	extern bool GolaArenaAttiva();   /* (28 nov) la stanza del padrone sta fuori dalle caselle del piano */
	extern bool GolaStanzaBossDentro(const FVector& L);
	const bool bFuori = bDungeon && bATerra && !GolaArenaAttiva() && !GolaStanzaBossDentro(L) && !GM->IsWalkableWorld(L) && !GolaSuPedana(L) && !GolaInAcqua(L);
	const float Mosso = FVector::Dist2D(L, GS.UltimaPos); GS.UltimaPos = L;
	if (Mosso > 2000.f) { GS.Sicure.Reset(); GS.IncastroT = GS.FuoriT = GS.CadutaT = GS.FermoT = 0.f; GS.ProssimaSicura = Ora + 1.0; return; }   // (13 nov) teletrasporto (foto, prove, porte): le posizioni sicure di prima non valgono

	GS.IncastroT = (bIncastrato && (bSpinge || !bATerra)) ? GS.IncastroT + Passo : 0.f;   // stare fermi a contatto con un oggetto non è un incastro
	GS.FuoriT = bFuori ? GS.FuoriT + Passo : 0.f;
	GS.CadutaT = (!bATerra && !bVolo && MC->IsFalling() && !GolaInCorrente()) ? GS.CadutaT + Passo : 0.f;
	GS.FermoT = (bSpinge && Mosso < 2.f && GM->MenuKind == 0) ? GS.FermoT + Passo : 0.f;

	// posizione sicura: a terra, libero, su una casella buona, una volta al secondo
	if (Ora >= GS.ProssimaSicura && bATerra && !bIncastrato && !bFuori && !bVolo)
	{
		GS.ProssimaSicura = Ora + 1.0;
		if (GS.Sicure.Num() == 0 || FVector::Dist(GS.Sicure.Last(), L) > 60.f) { GS.Sicure.Add(L); if (GS.Sicure.Num() > 12) GS.Sicure.RemoveAt(0); }
	}

	FString Tipo;
	if (L.Z < -3000.f) Tipo = TEXT("sotto la mappa");
	else if (GS.IncastroT >= 2.0f) Tipo = TEXT("dentro il pavimento o un muro");
	else if (GS.CadutaT >= 6.f) Tipo = TEXT("caduta senza fine");
	else if (GS.FuoriT >= 3.f) Tipo = TEXT("fuori dalle zone calpestabili");
	else if (GS.FermoT >= 4.f) Tipo = TEXT("bloccato (spinge ma non si muove)");
	if (Tipo.IsEmpty() || Ora - GS.UltimaAnomalia < 3.0) return;
	GS.UltimaAnomalia = Ora;

	const FVector Salva = GS.Sicure.Num() ? GS.Sicure[FMath::Max(0, GS.Sicure.Num() - 2)] : FVector::ZeroVector;   // la penultima: l'ultima potrebbe già essere sul bordo del guaio
	const FString R = FString::Printf(TEXT("[ANOMALIA] %s %s | %s | pos (%.0f %.0f %.0f) vel %.0f modo %d a terra %d incastro %.1fs fuori %.1fs caduta %.1fs fermo %.1fs | ultima sicura (%.0f %.0f %.0f) su %d"),
		*FDateTime::Now().ToString(TEXT("%Y-%m-%d %H:%M:%S")), *Tipo, *Dove(GM), L.X, L.Y, L.Z, P->GetVelocity().Size(), (int32)MC->MovementMode, bATerra ? 1 : 0,
		GS.IncastroT, GS.FuoriT, GS.CadutaT, GS.FermoT, Salva.X, Salva.Y, Salva.Z, GS.Sicure.Num());
	UE_LOG(LogTemp, Warning, TEXT("%s"), *R); ScriviRiga(TEXT("anomalie.txt"), R);

	// rimetti in salvo (non per il "bloccato" semplice: può essere un muro vero davanti)
	if (Tipo != TEXT("bloccato (spinge ma non si muove)") && GS.Sicure.Num() > 0)
	{
		GolaTracciaAiuto(); P->SetActorLocation(Salva + FVector(0, 0, 20.f), false, nullptr, ETeleportType::TeleportPhysics);
		MC->Velocity = FVector::ZeroVector; MC->SetMovementMode(MOVE_Walking);
		GS.IncastroT = GS.FuoriT = GS.CadutaT = GS.FermoT = 0.f;
		GM->Msg(TEXT("La Gola ti ha spinto dove non dovevi stare: torni indietro di qualche passo."));
	}
	else if (Tipo == TEXT("bloccato (spinge ma non si muove)") && GS.FermoT >= 10.f && GS.Sicure.Num() > 0)
	{   // dieci secondi a spingere contro il nulla: è un incastro vero
		GolaTracciaAiuto(); P->SetActorLocation(Salva + FVector(0, 0, 20.f), false, nullptr, ETeleportType::TeleportPhysics); GS.FermoT = 0.f;
	}
}

// (20 nov) cache dei suoni (vedi GolaSoundPath in GolaAudio.h): il pacchetto mancante si verifica sul disco una volta sola, senza caricare nulla
#include "Misc/PackageName.h"
#include "Sound/SoundBase.h"
USoundBase* GolaSoundPath(const FString& Package) {
	if (GolaSenzaAudio()) return nullptr;
	static TMap<FString, TWeakObjectPtr<USoundBase>> Trovati; static TSet<FString> Mancanti;
	if (Mancanti.Contains(Package)) return nullptr;
	if (TWeakObjectPtr<USoundBase>* F = Trovati.Find(Package)) if (F->IsValid()) return F->Get();
	if (!FPackageName::DoesPackageExist(Package)) { Mancanti.Add(Package); return nullptr; }
	const FString Nome = FPackageName::GetShortName(Package);
	USoundBase* S = LoadObject<USoundBase>(nullptr, *(Package + TEXT(".") + Nome), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!S) { Mancanti.Add(Package); return nullptr; }
	// La cache contiene riferimenti deboli. I canali attivi conservano il suono.
    Trovati.Add(Package, S); return S;
}

// (24 nov) CARICAMENTO IN SOTTOFONDO: nella partita di Brendon ogni animazione e ogni voce al primo uso fermava il gioco fino a 1 s (disco meccanico).
// Le animazioni rimangono protette. L'audio di dialoghi e musica vive nei componenti che lo riproducono.
#include "UObject/UObjectGlobals.h"
#include "UObject/Package.h"
void GolaCaricaDopo(const FString& Package, TFunction<void(UObject*)> Fine) {
	static TSet<FString> MancantiCd;
	if (MancantiCd.Contains(Package) || !FPackageName::DoesPackageExist(Package)) { MancantiCd.Add(Package); Fine(nullptr); return; }
	const FString NomeCd = FPackageName::GetShortName(Package);
	LoadPackageAsync(Package, FLoadPackageAsyncDelegate::CreateLambda([NomeCd, Fine](const FName&, UPackage* Pk, EAsyncLoadingResult::Type Esito) {
		UObject* O = (Pk && Esito == EAsyncLoadingResult::Succeeded) ? StaticFindObject(UObject::StaticClass(), Pk, *NomeCd) : nullptr;
		if (O && !O->IsRooted() && !O->IsA<USoundBase>()) O->AddToRoot();
		Fine(O); }));
}
// i suoni di gioco (12 MB in tutto) si preparano all avvio
void GolaSuoniPrepara() {
	static bool bFattoSp = false; if (bFattoSp) return; bFattoSp = true;
	TArray<FString> Fl; IFileManager::Get().FindFiles(Fl, *(FPaths::ProjectContentDir() / TEXT("LaGola/Audio/S_*.uasset")), true, false);
	if (!GolaSenzaAudio()) for (const FString& F : Fl)
    {
        const FString NomeSuono = FPaths::GetBaseFilename(F);
        if (NomeSuono.StartsWith(TEXT("S_Amb_"))) continue;
        if (GolaMemoriaRidotta() && NomeSuono != TEXT("S_Passo") && NomeSuono != TEXT("S_Colpo_Carne") &&
            NomeSuono != TEXT("S_Colpo_Metallo") && NomeSuono != TEXT("S_Blocco")) continue;
        GolaCaricaDopo(TEXT("/Game/LaGola/Audio/") + NomeSuono, [](UObject*) {});
    }
	/* le animazioni del giocatore e della folla: senza, ogni gesto nuovo si leggeva dal disco a meta partita (e il garbage collector le buttava) */
	for (const TCHAR* Cart : { TEXT("LaGola/Creatures/Gola_Corpo"), TEXT("LaGola/NPC/Umani/Anim2") }) {
		TArray<FString> An; IFileManager::Get().FindFiles(An, *(FPaths::ProjectContentDir() / Cart / TEXT("A_*.uasset")), true, false);
		for (const FString& F : An)
        {
            const FString NomeAnim = FPaths::GetBaseFilename(F);
            if (GolaMemoriaRidotta() && !NomeAnim.EndsWith(TEXT("Idle")) && !NomeAnim.EndsWith(TEXT("Walk")) &&
                !NomeAnim.EndsWith(TEXT("Run"))) continue;
            GolaCaricaDopo(FString(TEXT("/Game/")) + Cart + TEXT("/") + NomeAnim, [](UObject*) {});
        }
    }
}
