// (24 nov) PRECARICA DEGLI STRATI. Brendon: "il gioco e lentissimo per andare nei piani". Dei 60 s di discesa, 40 erano mostri e pezzi letti dal disco meccanico
// uno alla volta a gioco fermo. Ora: 1) entrando in un piano si annota cosa usa quello strato (Saved/Precarica/strato_N.txt, si arricchisce da solo);
// 2) in citta si preparano in sottofondo, uno per volta, i pezzi dello strato piu profondo raggiunto; dal piano 8 di ogni blocco quelli dello strato dopo;
// 3) restano in memoria finche servono. Con meno di 1,5 GB liberi si sospende.
#include "GolaGameMode.h"
#include "GolaMemoria.h"
#include "GolaFoe.h"
#include "GolaCharacter.h"
#include "GolaAppearance.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/FileHelper.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif
#include "Engine/Engine.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "UObject/StrongObjectPtr.h"
#include "UObject/Package.h"
#include "HAL/PlatformMemory.h"
#include "HAL/IConsoleManager.h"
#include "UnrealClient.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"

static TAutoConsoleVariable<int32> CVarGolaPrecarica(TEXT("gola.Precarica"), 1, TEXT("1 = prepara in sottofondo i pezzi del prossimo strato"));
static int32 GpStrato = -1, GpIndice = 0, GpInVolo = 0, GpFatti = 0, GpPianoVisto = -1; static float GpAttesa = 0.f; static double GpT0 = 0.0;
static TArray<FString> GpLista;
static TMap<FString, TStrongObjectPtr<UObject>> GpTenuti;
static uint32 GpGenerazione = 0;
static uint64 GpByteTenuti = 0;
static constexpr uint64 GpBilancio = 64ull * 1024 * 1024;

// Lascia lavorare il GC nel normale punto sicuro del frame. Una richiesta gia'
// in volo non deve ripopolare la cache dopo il rilascio o un cambio di mondo.
static void GpRilascia()
{
    ++GpGenerazione;
    GpTenuti.Reset();
    GpByteTenuti = 0;
    GpStrato = -1;
    GpIndice = 0;
    GpLista.Reset();
}

static bool GpSospendi(UWorld* Mondo)
{
    static TWeakObjectPtr<UWorld> Precedente;
    static double ProssimaMisura = 0.;
    static bool Sospesa = false;
    if (Precedente.Get() != Mondo)
    {
        GpRilascia();
        Precedente = Mondo;
        GpPianoVisto = -1;
        GpAttesa = 0.f;
        ProssimaMisura = 0.;
        Sospesa = false;
    }
    const double Ora = FPlatformTime::Seconds();
    if (Ora < ProssimaMisura) return Sospesa;
    ProssimaMisura = Ora + 1.;
    const uint64 Disponibile = FPlatformMemory::GetStats().AvailablePhysical >> 20;
    const uint64 Minimo = GolaMemoriaRidotta() ? 2560ull : 1536ull;
    const bool Ferma = Disponibile < Minimo + (Sospesa ? 768ull : 0ull);
    if (Ferma != Sospesa)
    {
        UE_LOG(LogTemp, Display, TEXT("[MEMORIA] precarica=%s liberiMiB=%llu pacchetti=%d"),
            Ferma ? TEXT("sospesa") : TEXT("ripresa"), Disponibile, GpTenuti.Num());
        if (Ferma) GpRilascia();
        Sospesa = Ferma;
    }
    return Sospesa;
}

static FString GpFile(int32 S) { return FPaths::ProjectSavedDir() / TEXT("Precarica") / FString::Printf(TEXT("strato_%d.txt"), S); }

static void GpAnnota(UWorld* W, int32 Piano)
{
	const int32 S = Piano <= 0 ? 99 : (Piano - 1) / 10; TArray<FString> Righe; FFileHelper::LoadFileToStringArray(Righe, *GpFile(S));
	TSet<FString> Tutti(Righe); const int32 Prima = Tutti.Num(); TArray<FString> Ske, Sta;
	for (TActorIterator<AActor> It(W); It; ++It) {
		if (AGolaFoe* Fo = Cast<AGolaFoe>(*It)) if (!Fo->CreatureAsset.IsEmpty()) for (const TCHAR* Cl : { TEXT("Idle"), TEXT("Walk"), TEXT("Run"), TEXT("Attack"), TEXT("Attack2"), TEXT("Hurt"), TEXT("Death") }) {
			const FString P = FString::Printf(TEXT("%s/%s/A_%s_%s"), *Fo->CreatureRoot, *Fo->CreatureAsset, *Fo->CreatureAsset, Cl); if (!Tutti.Contains(P) && FPackageName::DoesPackageExist(P)) { Tutti.Add(P); Sta.Add(P); } }
		TInlineComponentArray<UMeshComponent*> Cs(*It);
		for (UMeshComponent* C : Cs) { UObject* M = nullptr; bool bSk = false;
			if (UStaticMeshComponent* Sc = Cast<UStaticMeshComponent>(C)) M = Sc->GetStaticMesh(); else if (USkeletalMeshComponent* Kc = Cast<USkeletalMeshComponent>(C)) { M = Kc->GetSkeletalMeshAsset(); bSk = true; }
			if (!M) continue; const FString P = M->GetOutermost()->GetName(); if (!P.StartsWith(TEXT("/Game/")) || P.Contains(TEXT("Gola_Corpo"))) continue;
			if (!Tutti.Contains(P)) { Tutti.Add(P); (bSk ? Ske : Sta).Add(P); } } }
	if (Tutti.Num() == Prima) return;
	Ske.Append(Righe); Ske.Append(Sta); if (Ske.Num() > 600) Ske.SetNum(600);   /* i corpi dei mostri prima: sono la parte piu lenta */
	FFileHelper::SaveStringArrayToFile(Ske, *GpFile(S), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	UE_LOG(LogTemp, Log, TEXT("[PRECARICA] strato %d: annotati %d pezzi (%d nuovi)"), S, Tutti.Num(), Tutti.Num() - Prima);
}

#include "Components/InstancedStaticMeshComponent.h"
#include "StaticMeshResources.h"
/* (24 nov) -triangoli: classifica dei modelli piu pesanti del piano (triangoli x copie), coi LOD, le ombre e la distanza di scomparsa */
static void GpTriangoli(UWorld* W)
{
	/* pezzi con la scacchiera del motore (materiale mancante) */
	for (TActorIterator<AActor> It(W); It; ++It) { TInlineComponentArray<UMeshComponent*> Cs(*It); for (UMeshComponent* C : Cs) { if (!C->IsVisible()) continue; for (int32 i = 0; i < C->GetNumMaterials(); i++) { UMaterialInterface* Mi = C->GetMaterial(i); if (Mi && !Mi->GetName().Contains(TEXT("WorldGrid")) && Mi->GetName() != TEXT("DefaultMaterial") && Mi->GetName() != TEXT("BasicShapeMaterial")) continue; UStaticMeshComponent* Sc = Cast<UStaticMeshComponent>(C); UE_LOG(LogTemp, Warning, TEXT("[SCACCHI] %s slot %d (%s) %s %s scala %s"), Sc && Sc->GetStaticMesh() ? *Sc->GetStaticMesh()->GetName() : *C->GetName(), i, Mi ? *Mi->GetName() : TEXT("nullo"), *It->GetName(), *C->GetComponentLocation().ToCompactString(), *C->GetComponentScale().ToCompactString()); break; } } }
	struct FV { int64 Tri = 0; int32 Copie = 0, Lod = 0, Base = 0, Ombra = 0; float Cull = 0; }; TMap<UStaticMesh*, FV> M; int64 Tot = 0;
	for (TActorIterator<AActor> It(W); It; ++It) { TInlineComponentArray<UStaticMeshComponent*> Cs(*It);
		for (UStaticMeshComponent* C : Cs) { UStaticMesh* Sm = C->GetStaticMesh(); if (!Sm || !C->IsVisible() || It->IsHidden() || !Sm->GetRenderData() || Sm->GetRenderData()->LODResources.Num() == 0) continue;
			const int32 N = Cast<UInstancedStaticMeshComponent>(C) ? CastChecked<UInstancedStaticMeshComponent>(C)->GetInstanceCount() : 1; const int32 T = Sm->GetRenderData()->LODResources[0].GetNumTriangles();
			FV& V = M.FindOrAdd(Sm); V.Base = T; V.Lod = Sm->GetRenderData()->LODResources.Num(); V.Copie += N; V.Tri += (int64)T * N; if (C->CastShadow) V.Ombra += N; V.Cull = C->LDMaxDrawDistance; if (UInstancedStaticMeshComponent* Is = Cast<UInstancedStaticMeshComponent>(C)) V.Cull = Is->InstanceEndCullDistance; Tot += (int64)T * N; } }
	M.ValueSort([](const FV& A, const FV& B) { return A.Tri > B.Tri; }); int32 K = 0;
	UE_LOG(LogTemp, Warning, TEXT("[TRIANGOLI] totale %.1f milioni"), Tot / 1e6);
	for (auto& P : M) { if (K++ >= 28) break; UE_LOG(LogTemp, Warning, TEXT("[TRIANGOLI] %6.2f M = %d x %d | LOD %d | ombra %d | sparisce %.0f | %s"), P.Value.Tri / 1e6, P.Value.Base, P.Value.Copie, P.Value.Lod, P.Value.Ombra, P.Value.Cull, *P.Key->GetPathName()); }
}
/* (25 nov) pezzi senza materiale (si vedeva la scacchiera del motore: sassi fluttuanti, cristalli, fonte, spada iniziale): si vestono entrando nel piano o in citta */
extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);
static void GpVestiNudi(AGolaGameMode* GM)
{
	int32 N = 0; UMaterialInterface* Roccia = GcmPBR(GM, TEXT("rock_wall_10"), 300.f, FLinearColor(0.75f, 0.75f, 0.75f));
	auto Tinta = [&](FLinearColor C) -> UMaterialInterface* { static TMap<uint32, TWeakObjectPtr<UMaterialInstanceDynamic>> Ca; const uint32 K = C.ToFColor(true).ToPackedARGB(); if (TWeakObjectPtr<UMaterialInstanceDynamic>* W = Ca.Find(K)) if (W->IsValid()) return W->Get(); if (!GM->BaseMat) return nullptr; UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(GM->BaseMat, GM); D->SetVectorParameterValue("Color", C); Ca.Add(K, D); return D; };
	if (!Roccia) Roccia = Tinta(FLinearColor(0.125f, 0.105f, 0.085f));
    for (TActorIterator<AActor> It(GM->GetWorld()); It; ++It) { TInlineComponentArray<UStaticMeshComponent*> Cs(*It); for (UStaticMeshComponent* C : Cs) { UStaticMesh* Sm = C->GetStaticMesh(); if (!Sm) continue; const FString Nm = Sm->GetName();
		for (int32 i = 0; i < C->GetNumMaterials(); i++) { UMaterialInterface* Mi = C->GetMaterial(i); if (Mi && !Mi->GetName().Contains(TEXT("WorldGrid")) && Mi->GetName() != TEXT("DefaultMaterial")) continue;
			UMaterialInterface* Nuovo = Nm.Contains(TEXT("Cristallo")) ? Tinta(FLinearColor(0.16f, 0.3f, 0.38f)) : Nm.Contains(TEXT("Spada")) || Nm.Contains(TEXT("SM_W_")) || Nm.Contains(TEXT("Lama")) ? Tinta(FLinearColor(0.3f, 0.31f, 0.33f)) : Nm.Contains(TEXT("Cylinder")) ? Tinta(FLinearColor(0.08f, 0.075f, 0.07f)) : Roccia;
			if (Nuovo) { C->SetMaterial(i, Nuovo); N++; } } } }
	if (N) UE_LOG(LogTemp, Log, TEXT("[Gola] pezzi senza materiale vestiti: %d"), N);
}
/* (25 nov) uscita e tana raggiungibili a piedi dall arrivo? (BFS sulle caselle; righe [RAGGIUNGIBILE] nel registro) */
static void GpRaggiungibile(AGolaGameMode* GM)
{
	const int32 N = GM->MapN; if (GM->CurrentFloor <= 0 || N <= 0) return; TArray<uint8> V; V.Init(0, N * N); TArray<FIntPoint> Q; Q.Add(GM->StairsUp); V[FMath::Clamp(GM->StairsUp.Y * N + GM->StairsUp.X, 0, N * N - 1)] = 1; int32 Tot = 0, Walk = 0;
	for (int32 k = 0; k < Q.Num(); k++) { static const FIntPoint Dq[4] = { {0,-1},{1,0},{0,1},{-1,0} }; for (const FIntPoint& D : Dq) { const FIntPoint P = Q[k] + D; if (P.X < 0 || P.Y < 0 || P.X >= N || P.Y >= N || V[P.Y * N + P.X] || !GM->Walk(P)) continue; V[P.Y * N + P.X] = 1; Q.Add(P); } }
	Tot = Q.Num(); for (int32 i = 0; i < N * N; i++) if (GM->Walk(FIntPoint(i % N, i / N))) Walk++;
	auto Vicino = [&](const FVector& L) { const int32 x = FMath::RoundToInt(L.X / GM->Tile) + N / 2, y = FMath::RoundToInt(L.Y / GM->Tile) + N / 2; for (int32 dy = -3; dy <= 3; dy++) for (int32 dx = -3; dx <= 3; dx++) { const int32 u = x + dx, v = y + dy; if (u >= 0 && v >= 0 && u < N && v < N && V[v * N + u]) return true; } return false; };
	bool bUsc = Vicino(GM->TileToWorld(GM->StairsDown)), bTana = false; for (const FInteractable& I : GM->Interactables) if (I.Actor && (I.Kind == TEXT("stairs_down") || I.Kind == TEXT("bocca"))) bUsc |= Vicino(I.Actor->GetActorLocation());
	if (GM->CurrentFloor % 10 == 0) bTana = Vicino(GM->TileToWorld(GM->Lair));
	UE_LOG(LogTemp, Warning, TEXT("[RAGGIUNGIBILE] piano %d: caselle %d/%d, uscita %s%s"), GM->CurrentFloor, Tot, Walk, bUsc ? TEXT("si") : TEXT("NO"), GM->CurrentFloor % 10 == 0 ? (bTana ? TEXT(", tana si") : TEXT(", tana NO")) : TEXT(""));
}
/* (29 nov) -scaldaddc: prepara nella cache (Zen/DDC) texture, modelli e animazioni dell elenco Saved/Precarica/scalda.txt
   (scritto da Content/Python/gola_scalda_ddc.py), poi chiude il gioco. Nel gioco avviato dall editor ogni pezzo mai costruito
   si costruiva in partita (scatti di 1-4,6 s); il commandlet non ha il renderer e non li costruisce. Righe [SCALDA] nel registro. */
static bool GpScaldaTick(AGolaGameMode* GM)
{
	static const bool bScalda = FParse::Param(FCommandLine::Get(), TEXT("scaldaddc")); if (!bScalda) return false;
	static TArray<FString> SdLista; static int32 SdI = -1; static double SdT0 = 0.0;
	if (SdI < 0) { FFileHelper::LoadFileToStringArray(SdLista, *(FPaths::ProjectSavedDir() / TEXT("Precarica") / TEXT("scalda.txt"))); SdI = 0; SdT0 = FPlatformTime::Seconds();
		UE_LOG(LogTemp, Warning, TEXT("[SCALDA] elenco: %d pezzi"), SdLista.Num()); }
	const double SdTick = FPlatformTime::Seconds();
	while (SdI < SdLista.Num() && FPlatformTime::Seconds() - SdTick < 0.5) {
		const FString Sp = SdLista[SdI++].TrimStartAndEnd(); if (Sp.IsEmpty()) continue;
		const FString Sn = Sp + TEXT(".") + FPackageName::GetShortName(Sp);
		LoadObject<UObject>(nullptr, *Sn, nullptr, LOAD_NoWarn | LOAD_Quiet);
#if WITH_EDITOR
		if (SdI % 25 == 0) FAssetCompilingManager::Get().FinishAllCompilation();
#endif
		if (SdI % 200 == 0) { UE_LOG(LogTemp, Warning, TEXT("[SCALDA] %d/%d (%.0f s)"), SdI, SdLista.Num(), FPlatformTime::Seconds() - SdT0); if (GEngine) GEngine->ForceGarbageCollection(true); }
	}
	if (SdI >= SdLista.Num()) {
#if WITH_EDITOR
		FAssetCompilingManager::Get().FinishAllCompilation();
#endif
		UE_LOG(LogTemp, Warning, TEXT("[SCALDA] FINE: %d pezzi in %.0f s"), SdLista.Num(), FPlatformTime::Seconds() - SdT0); FPlatformMisc::RequestExit(false); SdI = SdLista.Num() + 1000000; }
	return true;
}
void GolaPrecaricaTick(AGolaGameMode* GM, float Dt)
{
	if (GpScaldaTick(GM)) return;
    if (!GM) return;
    if (CVarGolaPrecarica.GetValueOnGameThread() == 0 || FParse::Param(FCommandLine::Get(), TEXT("collaudo")))
    {
        if (GpStrato >= 0 || !GpTenuti.IsEmpty()) GpRilascia();
        return;
    }
    const bool bSospendi = GpSospendi(GM->GetWorld());
	GpAttesa -= Dt; if (GpAttesa > 0.f) return; GpAttesa = 0.1f;
	const int32 F = GM->CurrentFloor;
	/* -annotastrati: giro automatico (piani 3, 8, 13, 18 ...) per riempire gli elenchi di tutti gli strati, poi il gioco si chiude */
	static const bool bGiro = FParse::Param(FCommandLine::Get(), TEXT("annotastrati")); static int32 GiroK = 0; static float GiroT = 20.f; static bool bGk = false; if (!bGk) { bGk = true; FParse::Value(FCommandLine::Get(), TEXT("girostrati="), GiroK); }
	/* foto del giro: arrivo (4 s dopo) e una stanza a caso (9 s dopo) in Saved/Foto/piano_NN_*.png */
	static int32 GfFase = 0; if (bGiro && GM->CurrentFloor > 0 && FParse::Param(FCommandLine::Get(), TEXT("fotogiro"))) {
		APlayerController* GfPc = GM->GetWorld()->GetFirstPlayerController(); APawn* GfP = GfPc ? GfPc->GetPawn() : nullptr; static int32 GfPiano = 0; if (GfPiano != GM->CurrentFloor) { GfPiano = GM->CurrentFloor; GfFase = 0; }
		auto Scatta = [&](const TCHAR* N) { FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Foto") / FString::Printf(TEXT("piano_%03d_%s.png"), GfPiano, N), false, false); };
		if (GfFase == 0 && GiroT < 17.f) { Scatta(TEXT("arrivo")); GfFase = 1; }
		else if (GfFase == 1 && GiroT < 15.f) { if (GfP && GM->ZoneRects.Num() > 2) { const FIntRect Zr = GM->ZoneRects[FMath::RandRange(1, GM->ZoneRects.Num() - 2)]; for (int32 k = 0; k < 400; k++) { const FIntPoint Q(FMath::RandRange(Zr.Min.X + 3, Zr.Max.X - 4), FMath::RandRange(Zr.Min.Y + 3, Zr.Max.Y - 4)); if (GM->Walk(Q) && GM->Walk(Q + FIntPoint(1, 0)) && GM->Walk(Q - FIntPoint(1, 0))) { GfP->SetActorLocation(GM->TileToWorld(Q, 160)); const FVector Cz = GM->TileToWorld(Zr.Min + (Zr.Max - Zr.Min) / 2); GfPc->SetControlRotation(FRotator(-10.f, (Cz - GM->TileToWorld(Q)).Rotation().Yaw, 0.f)); break; } } } GfFase = 2; }
		else if (GfFase == 2 && GiroT < 8.f) { Scatta(TEXT("stanza")); GfFase = 3; } }
	if (bGiro) { GiroT -= 0.1f; if (GiroT <= 0.f) { if (AGolaCharacter* GfC = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0))) if (GfC->UIState != 3) { FGolaCreator::Randomize(GfC->Look); GfC->ApplyLook(); GfC->StartPlay(); GfC->bGodMode = true; } GiroT = FParse::Param(FCommandLine::Get(), TEXT("fotogiro")) ? 21.f : 7.f; static const bool bDecine = FParse::Param(FCommandLine::Get(), TEXT("girodecine")); const int32 Pn = bDecine ? 10 * (++GiroK) : 3 + 5 * GiroK++; if (Pn > 100) { FPlatformMisc::RequestExit(false); return; } const double T0 = FPlatformTime::Seconds(); GM->EnterFloor(Pn); UE_LOG(LogTemp, Warning, TEXT("[PRECARICA] giro: piano %d costruito in %.1f s"), Pn, FPlatformTime::Seconds() - T0); } }
	if (F != GpPianoVisto) { GpPianoVisto = F; GpVestiNudi(GM); GpRaggiungibile(GM); if (F <= 100 && (!bSospendi || bGiro)) GpAnnota(GM->GetWorld(), F); if (FParse::Param(FCommandLine::Get(), TEXT("triangoli"))) GpTriangoli(GM->GetWorld()); GpAttesa = F > 0 ? 20.f : 8.f; return; }   /* prima si lascia respirare l arrivo */
	if (bSospendi) return;
	int32 Vuole = F <= 0 ? FMath::Clamp((FMath::Max(1, GM->DeepestFloor) - 1) / 10, 0, 9) : F > 100 ? -1 : (F - 1) / 10;
	if (F > 0 && F < 100 && (F - 1) % 10 >= 7) Vuole++;
	if (Vuole < 0) { if (GpStrato >= 0) GpRilascia(); return; }
	if (Vuole != GpStrato) { GpRilascia(); GpStrato = Vuole; GpIndice = 0; GpFatti = 0; GpT0 = FPlatformTime::Seconds(); GpLista.Reset(); FFileHelper::LoadFileToStringArray(GpLista, *GpFile(Vuole));
	}
	if (F <= 0 && !GM->InInterior() && !GM->InDialogue() && !UGameplayStatics::IsGamePaused(GM)) { const AGolaCharacter* MzPc = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0)); if (MzPc && MzPc->UIState == 3 && !FParse::Param(FCommandLine::Get(), TEXT("annotastrati"))) return; }   /* (29 nov) in citta si prepara solo dentro gli edifici, nei dialoghi, in pausa o nel creatore: per strada ogni pezzo letto dall editor bloccava 0,6-1,5 s */
	if (GpInVolo > 0 || GpIndice >= GpLista.Num()) return;   /* uno per volta: il disco serve anche al gioco */
    if (GolaMemoriaRidotta() && (GpTenuti.Num() >= 32 || GpByteTenuti >= GpBilancio)) return;
	const FString Pk = GpLista[GpIndice++]; if (Pk.IsEmpty() || GpTenuti.Contains(Pk) || !FPackageName::DoesPackageExist(Pk)) return;
	const FString Nome = FPackageName::GetShortName(Pk); if (Nome.StartsWith(TEXT("SK_")) && !FParse::Param(FCommandLine::Get(), TEXT("precaricask"))) return;   /* (29 nov) i modelli scheletrici no: dall editor si leggono tutti sul thread del gioco (1-4,6 s di blocco in citta); si caricano con la schermata del piano */
	GpInVolo++; const int32 Mio = GpStrato; const uint32 Richiesta = GpGenerazione;
	LoadPackageAsync(Pk, FLoadPackageAsyncDelegate::CreateLambda([Pk, Nome, Mio, Richiesta](const FName&, UPackage* P, EAsyncLoadingResult::Type Esito) {
		GpInVolo--; if (!P || Esito != EAsyncLoadingResult::Succeeded || Mio != GpStrato || Richiesta != GpGenerazione) return;
		if (UObject* O = StaticFindObject(UObject::StaticClass(), P, *Nome))
        {
            if (GolaMemoriaRidotta())
            {
                const uint64 Costo = O->GetResourceSizeBytes(EResourceSizeMode::EstimatedTotal);
                if (Costo > GpBilancio - GpByteTenuti) return;
                GpByteTenuti += Costo;
            }
            GpTenuti.Add(Pk, TStrongObjectPtr<UObject>(O));
        }
		GpFatti++; if (GpIndice >= GpLista.Num()) UE_LOG(LogTemp, Log, TEXT("[PRECARICA] strato %d pronto: %d pezzi in %.0f s"), Mio, GpFatti, FPlatformTime::Seconds() - GpT0); }));
}
