// LA GOLA IN CITTÀ, RIFATTA (13 nov) — Brendon: "la Gola è un tot brutta, generala, falla sembrare inquietante".
// Prima: 64 lastre-cubo verticali, un "labbro" di cubi inclinati e quattro anelli di massi. Ora:
// - un pozzo di roccia fotogrammetrica (pareti del pacchetto Lava Tube) a raggio irregolare che si allarga e si stringe scendendo, fino a ~70 m;
// - massi e speroni che sporgono dall'orlo verso il vuoto, catene che pendono nel buio;
// - nebbia locale (Local Fog Volume) che riempie il pozzo dal basso: più si guarda giù, più è latte grigio-rosso;
// - un bagliore rosso sul fondo che "respira" lentamente (GolaVoragineTick).
// Uso (dichiarazioni locali, nessun .h): void GolaVoragineCostruisci(UWorld*, FVector GC, float RG, TArray<AActor*>&); void GolaVoragineTick(float Dt);
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/LocalFogVolumeComponent.h"
#include "Engine/LocalFogVolume.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "HAL/IConsoleManager.h"

static TWeakObjectPtr<UPointLightComponent> GvLuceFondo;
static TWeakObjectPtr<UPointLightComponent> GvLuceMedia;
static float GvT = 0.f;

static UStaticMesh* GvMesh(const TCHAR* Cart, const TCHAR* N)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%s/%s.%s"), Cart, N, N), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (M) M->AddToRoot(); return M;
}

// raggio del pozzo all'angolo A (gradi) e alla quota Z (negativa): irregolare, con gole e pance
static float GvRaggio(float RG, float A, float Z)
{
	const float Ar = FMath::DegreesToRadians(A);
	const float Rumore = FMath::PerlinNoise2D(FVector2D(FMath::Cos(Ar) * 2.2f + 3.f, FMath::Sin(Ar) * 2.2f + Z / 2600.f)) * 520.f
	                   + FMath::PerlinNoise2D(FVector2D(FMath::Cos(Ar) * 6.f, FMath::Sin(Ar) * 6.f + Z / 900.f)) * 160.f;
	const float Pancia = FMath::Sin(-Z / 1900.f) * 380.f;           // si allarga e si stringe
	const float Imbuto = FMath::Clamp((-Z - 4500.f) / 2500.f, 0.f, 1.f) * -1400.f;   // in fondo si chiude un poco
	return RG + 120.f + Rumore + Pancia + Imbuto;
}

void GolaVoragineCostruisci(UWorld* W, FVector GC, float RG, TArray<AActor*>& FloorActors, UMaterialInterface* MatRoccia)
{
	if (!W) return;
	const TCHAR* LT = TEXT("/Game/BillemotdonggulLavaTubePack/Mesh");
	TArray<UStaticMesh*> Pareti; for (const TCHAR* N : { TEXT("SM_Wall01A"), TEXT("SM_Wall02A"), TEXT("SM_Wall02B"), TEXT("SM_Wall02C"), TEXT("SM_Wall02D"), TEXT("SM_Wall03A") }) if (UStaticMesh* M = GvMesh(LT, N)) Pareti.Add(M);
	TArray<UStaticMesh*> Massi; for (const TCHAR* N : { TEXT("SM_Rockfall01A"), TEXT("SM_Rockfall02A"), TEXT("SM_Rockfall03A"), TEXT("SM_Rockfall04A"), TEXT("SM_Rockfall05A"), TEXT("SM_Rockfall06A") }) if (UStaticMesh* M = GvMesh(LT, N)) Massi.Add(M);
	UStaticMesh* Catena = GvMesh(TEXT("/Game/MedievalDungeon/Meshes/Props"), TEXT("SM_Decor_Chains_A"));
	AActor* Host = W->SpawnActor<AActor>(GC, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("Voragine")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); Rt->SetWorldLocation(GC); FloorActors.Add(Host);   /* (14 nov) senza questo il tubo finiva centrato sull origine del mondo */
	TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> Hm;
	auto Inst = [&](UStaticMesh* M, const FTransform& T, float Cull) {
		UHierarchicalInstancedStaticMeshComponent*& C = Hm.FindOrAdd(M);
		if (!C) { C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); C->SetStaticMesh(M); C->SetupAttachment(Rt); C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetCastShadow(false); C->SetCullDistances(0, Cull); C->RegisterComponent(); }
		C->AddInstance(T, true); };
	FRandomStream R(6661);
	// 0) LA PARETE CONTINUA dietro i pezzi fotografici: un tubo di roccia a raggio irregolare che scende e si chiude a imbuto
	//    (i pezzi Lava Tube sono gusci sottili: tra uno e l'altro si vedeva il cielo bianco). Normali verso l'interno.
	if (MatRoccia) {
		UProceduralMeshComponent* Tb = NewObject<UProceduralMeshComponent>(Host, TEXT("GolaTubo")); Tb->SetupAttachment(Rt); Tb->SetCollisionEnabled(ECollisionEnabled::NoCollision); Tb->SetCastShadow(false);
		const int32 NA = 72, NZ = 26; const float Zfondo = -7600.f;
		TArray<FVector> V; TArray<int32> T; TArray<FVector> N; TArray<FVector2D> UV; TArray<FLinearColor> Cl; TArray<FProcMeshTangent> Tg;
		for (int32 j = 0; j <= NZ; j++) { const float Zj = -60.f + (Zfondo + 60.f) * j / NZ;
			for (int32 i = 0; i <= NA; i++) { const float A = 360.f * i / NA; const float Ar = FMath::DegreesToRadians(A);
				const float MzCost = FMath::Abs(FMath::PerlinNoise2D(FVector2D(A / 2.6f, Zj / 2600.f))) * 520.f;   /* (22 nov) costoloni verticali: la parete ha creste e canaloni, non e un cilindro liscio */
				const float MzCenge = FMath::Frac(Zj / 900.f + FMath::PerlinNoise2D(FVector2D(A / 14.f, 3.3f)) * 0.4f) < 0.18f ? 140.f : 0.f;   /* cenge orizzontali che rientrano */
				const float Rr = (j == NZ) ? 60.f : GvRaggio(RG, A, Zj) + 420.f + FMath::PerlinNoise2D(FVector2D(A / 9.f, Zj / 700.f)) * 330.f - MzCost + MzCenge;
				V.Add(FVector(FMath::Cos(Ar) * Rr, FMath::Sin(Ar) * Rr, Zj)); N.Add(FVector(-FMath::Cos(Ar), -FMath::Sin(Ar), 0.f)); UV.Add(FVector2D(A / 20.f, Zj / 600.f)); Cl.Add(FLinearColor::White); Tg.Add(FProcMeshTangent(-FMath::Sin(Ar), FMath::Cos(Ar), 0.f)); } }
		{ /* (22 nov) NORMALI VERE dalla superficie spostata: con le normali tutte orizzontali la luce era uniforme e la parete di fronte, vista dall orlo, sembrava un lago piatto */
		  for (int32 j = 0; j <= NZ; j++) for (int32 i = 0; i <= NA; i++) { const int32 Ix = j * (NA + 1) + i; const int32 Il = j * (NA + 1) + (i == 0 ? NA - 1 : i - 1), Ir = j * (NA + 1) + (i == NA ? 1 : i + 1);
			const int32 Iu = FMath::Max(j - 1, 0) * (NA + 1) + i, Id = FMath::Min(j + 1, NZ) * (NA + 1) + i;
			FVector Nn = FVector::CrossProduct(V[Ir] - V[Il], V[Id] - V[Iu]).GetSafeNormal(); const FVector Dentro(-V[Ix].X, -V[Ix].Y, 0.f); if (FVector::DotProduct(Nn, Dentro) < 0.f) Nn = -Nn; if (!Nn.IsNearlyZero()) N[Ix] = Nn; } }
		/* (21 nov) tre fasce: roccia nei primi 12 m, sempre piu scura fino a ~26 m, poi nero. Uniforme, il fondo illuminato a 75 m sembrava un pavimento piatto ("uno stagno") */
		TArray<int32> TF[7]; auto Fascia = [&](int32 j) -> TArray<int32>& { const int32 q = FMath::Min(7, j); return q == 0 ? T : TF[q - 1]; };   /* (22 nov) una fascia ogni 2,9 m: il buio arriva entro ~20 m */   /* (21 nov, 2) cinque fasce che scuriscono piano: le pareti si vedono scendere fino a ~50 m e in fondo prendono il rosso */
		for (int32 j = 0; j < NZ; j++) for (int32 i = 0; i < NA; i++) { const int32 a = j * (NA + 1) + i, b = a + 1, c = a + NA + 1, d = c + 1; Fascia(j).Append({ a, b, c, b, d, c, a, c, b, b, c, d }); }   /* entrambe le facce: si vede da dentro comunque sia girata */
		extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);
		UMaterialInterface* MzF[7]; { static const float MzT[7] = { 0.55f, 0.32f, 0.18f, 0.1f, 0.055f, 0.03f, 0.016f };   /* (22 nov) caduta esponenziale della luce nel pozzo */ for (int32 q = 0; q < 7; q++) MzF[q] = GcmPBR(Host, TEXT("rock_wall_13"), 700.f, FLinearColor(MzT[q], MzT[q] * 0.92f, MzT[q] * 0.88f)); }
		Tb->CreateMeshSection_LinearColor(0, V, T, N, UV, Cl, Tg, false); Tb->SetMaterial(0, MatRoccia);
		{ for (int32 q = 0; q < 7; q++) { Tb->CreateMeshSection_LinearColor(q + 1, V, TF[q], N, UV, Cl, Tg, false); Tb->SetMaterial(q + 1, MzF[q] ? MzF[q] : MatRoccia); } }
		Tb->RegisterComponent(); }
	// 0b) (21 nov) CASCATE nella Gola sotto la città: tre getti che escono dall'orlo, scendono lungo la parete e si perdono nella foschia.
	//     Da lontano sono il segno più chiaro che lì sotto c'è un vuoto profondo (prima sembrava uno stagno). Materiale M_GolaCascata (gola_acqua.py). gola.CascateGola 0 = spente.
	{ static IConsoleVariable* CvCg = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.CascateGola"), 0,   /* (22 nov) Brendon: niente cascate nella Gola, inutili */ TEXT("Cascate dentro la Gola di Soglia"), ECVF_Default);
	  UMaterialInterface* MzMc = CvCg->GetInt() ? LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_GolaCascata.M_GolaCascata"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
	  UStaticMesh* MzPiano = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	  if (MzMc && MzPiano) { static const float MzAng[3] = { 25.f, 150.f, 255.f }; static const float MzLarg[3] = { 900.f, 600.f, 1300.f };
		for (int32 k = 0; k < 3; k++) { const float A = MzAng[k]; const float Ar = FMath::DegreesToRadians(A); const float Rr = GvRaggio(RG, A, -1500.f) + 260.f; const float Alt = 6500.f;
			UStaticMeshComponent* Cc = NewObject<UStaticMeshComponent>(Host); Cc->SetupAttachment(Rt); Cc->SetStaticMesh(MzPiano); Cc->SetCollisionEnabled(ECollisionEnabled::NoCollision); Cc->SetCastShadow(false);
			Cc->SetRelativeTransform(FTransform(FRotator(0.f, A + 90.f, 90.f), FVector(FMath::Cos(Ar) * Rr, FMath::Sin(Ar) * Rr, -250.f - Alt * 0.5f), FVector(MzLarg[k] / 100.f, Alt / 100.f, 1.f)));
			UMaterialInstanceDynamic* Mc = UMaterialInstanceDynamic::Create(MzMc, Host); Mc->SetVectorParameterValue(TEXT("Colore"), FLinearColor(0.75f, 0.82f, 0.85f)); Mc->SetScalarParameterValue(TEXT("Forza"), 2.4f);
			Cc->SetMaterial(0, Mc); Cc->RegisterComponent(); }
		UE_LOG(LogTemp, Log, TEXT("[Gola] voragine: 3 cascate")); } }
	// 1) LE PARETI: anelli sfalsati di pareti di caverna fotografiche, rivolte verso il centro, a raggio irregolare
	int32 NP = 0;
	if (Pareti.Num())
		for (int32 Liv = 0; Liv < 3; Liv++) {   /* (14 nov) solo i 3 anelli alti: i pezzi fotogrammetrici sono pesanti (base pass 24 ms a Soglia); sotto c e nebbia e il tubo */
			const float Z = -250.f - Liv * 1050.f; const int32 N = 15;
			for (int32 q = 0; q < N; q++) {
				const float A = (q + (Liv % 2) * 0.5f + R.FRandRange(-0.15f, 0.15f)) / N * 360.f; const float Ar = FMath::DegreesToRadians(A);
				const FVector D(FMath::Cos(Ar), FMath::Sin(Ar), 0.f); const float Rr = GvRaggio(RG, A, Z);
				UStaticMesh* M = Pareti[R.RandRange(0, Pareti.Num() - 1)]; const FVector E = M->GetBoundingBox().GetExtent();
				const float Lato = FMath::Max3(1.f, (float)E.X, (float)E.Y) * 2.f; const float S = R.FRandRange(2000.f, 2600.f) / Lato;
				const bool bSott = (R.FRand() < 0.5f); const FRotator Rot(R.FRandRange(-12.f, 12.f), A + 180.f + R.FRandRange(-25.f, 25.f), bSott ? 180.f : 0.f);
				const FBox Bb = M->GetBoundingBox(); const float Sz = S * R.FRandRange(0.9f, 1.3f); const float Cima = (bSott ? -Bb.Min.Z : Bb.Max.Z) * Sz;   /* la cima del pezzo resta sotto l orlo */
				const float Zc = (-80.f - Liv * 1050.f) - Cima;
				Inst(M, FTransform(Rot, GC + D * (Rr - 150.f) + FVector(0, 0, Zc), FVector(S * 1.25f, S * 1.25f, Sz)), 11000.f); NP++; } }
	// 2) L'ORLO: speroni e massi che sporgono sul vuoto, inclinati verso il basso (niente cerchio perfetto)
	if (Massi.Num())
		for (int32 q = 0; q < 40; q++) {
			const float A = q / 40.f * 360.f + R.FRandRange(-2.f, 2.f); const float Ar = FMath::DegreesToRadians(A); const FVector D(FMath::Cos(Ar), FMath::Sin(Ar), 0.f);
			UStaticMesh* M = Massi[R.RandRange(0, Massi.Num() - 1)]; const FVector E = M->GetBoundingBox().GetExtent();
			const float S = R.FRandRange(500.f, 1100.f) / (2.f * FMath::Max3(1.f, (float)E.X, (float)E.Y));
			const float MzRag = S * FMath::Max3((float)E.X, (float)E.Y, (float)E.Z);   /* (20 nov) Brendon: "attorno alla Gola ci sono tutte le pietre, non si capisce che e una gola": i massi spuntavano sopra l orlo e facevano muro. Ora stanno tutti DENTRO il pozzo, con la cima almeno 1,5 m sotto il bordo: dall alto si vede l orlo e il vuoto */
			const float Rr = RG - 150.f - MzRag * 0.6f + R.FRandRange(-200.f, 0.f), Z = -150.f - MzRag - R.FRandRange(0.f, 600.f);
			Inst(M, FTransform(FRotator(R.FRandRange(15.f, 45.f), A + 180.f, R.FRandRange(-30.f, 30.f)), GC + D * Rr + FVector(0, 0, Z), FVector(S)), 9000.f); }
	// 3) CATENE che pendono nel buio da sotto l'orlo, a grappoli: qualcuno, un tempo, ci calava qualcosa
	if (Catena) {
		const FVector Ec = Catena->GetBoundingBox().GetExtent(); const float Hc = FMath::Max(1.f, (float)Ec.Z * 2.f);
		for (int32 g = 0; g < 9; g++) { const float A0 = g * 40.f + R.FRandRange(0.f, 25.f);
			for (int32 c = 0; c < 4; c++) { const float A = A0 + c * 1.6f; const float Ar = FMath::DegreesToRadians(A); const FVector D(FMath::Cos(Ar), FMath::Sin(Ar), 0.f);
				const float L = R.FRandRange(900.f, 2600.f); const float Sz = L / Hc;
				Inst(Catena, FTransform(FRotator(0, A, 0), GC + D * (RG - 380.f) + FVector(0, 0, -300.f - L * 0.5f), FVector(1.f, 1.f, Sz)), 14000.f); } } }
	// (23 nov) FIACCOLE SULLA PARETE: 10 luci calde a 4-9 m sotto l orlo, appoggiate alla roccia: la parete si vede scendere prima di sparire nel buio
	for (int32 k = 0; k < 10; k++) { const float Ar = FMath::DegreesToRadians(k * 36.f + R.FRandRange(-10.f, 10.f)); const FVector D(FMath::Cos(Ar), FMath::Sin(Ar), 0.f);
		if (APointLight* Lf = W->SpawnActor<APointLight>(GC + D * (RG - 260.f) + FVector(0, 0, -R.FRandRange(400.f, 900.f)), FRotator::ZeroRotator)) { UPointLightComponent* Pc = Lf->PointLightComponent;
			Pc->SetMobility(EComponentMobility::Movable); Pc->SetLightColor(FLinearColor(1.f, 0.55f, 0.25f)); Pc->SetIntensity(14000.f); Pc->SetAttenuationRadius(1800.f); Pc->SetCastShadows(false); Lf->Tags.Add(TEXT("GolaNoTerreno")); Lf->Tags.Add(TEXT("torcia")); FloorActors.Add(Lf); } }
	// 4) LA NEBBIA nel pozzo: riempie dal basso, color cenere con un velo rosso; dall'orlo si vede sparire tutto nel latte
	if (ALocalFogVolume* F = W->SpawnActor<ALocalFogVolume>(GC + FVector(0, 0, -3600.f), FRotator::ZeroRotator)) {   /* (21 nov, 2) di nuovo vicina all orlo ma NERA e densa: le pareti si vedono nei primi metri e poi spariscono nel buio (prima il fondo illuminato a 75 m sembrava un pavimento) */   /* (20 nov) prima la cima era a -3 m: dall orlo il pozzo sembrava un lago piatto e scuro. Ora parte a ~-32 m: si vedono le pareti scendere */
		const float Sc = (RG * 0.95f) / ULocalFogVolumeComponent::GetBaseVolumeSize();   /* la base (500) e il raggio: il volume resta dentro il pozzo */
		F->SetActorScale3D(FVector(Sc, Sc, 3000.f / ULocalFogVolumeComponent::GetBaseVolumeSize()));   /* cima a -3 m */   /* cima a ~ -6 m: niente nebbia sopra la città */
		if (ULocalFogVolumeComponent* C = F->GetComponent()) {
			C->SetRadialFogExtinction(0.06f); C->SetHeightFogExtinction(1.4f); C->SetHeightFogFalloff(450.f); C->SetHeightFogOffset(-0.55f);   /* (21 nov, 3) dall orlo era un disco nero piatto: ora le pareti si vedono scendere per decine di metri e la nebbia si addensa solo in fondo */   /* (14 nov) con Lumen le pareti prendevano luce dal cielo: buio piu vicino all orlo */   /* (14 nov) piu rada: dall alto era un disco pieno */
			C->SetFogAlbedo(FLinearColor(0.07f, 0.065f, 0.065f)); C->SetFogEmissive(FLinearColor(0.11f, 0.018f, 0.005f));   /* (23 nov) grigio chiaro al sole = disco piatto dall orlo: nebbia scura che arrossa in basso */   /* (21 nov, 4) foschia che sale dal fondo, chiara al sole e rossa dentro: da lontano il buco si legge profondo, non uno stagno */ C->SetFogPhaseG(0.2f);   /* (14 nov) nebbia scura che assorbe: prima chiara e illuminata dal cielo = latte bianco */ }
		FloorActors.Add(F); }
	// 5) LE LUCI: un rosso sul fondo che respira, e uno più debole a metà che illumina la nebbia da dentro
	if (APointLight* L = W->SpawnActor<APointLight>(GC + FVector(0, 0, -5200.f), FRotator::ZeroRotator)) { UPointLightComponent* C = L->PointLightComponent;
		C->SetIntensity(90000.f); C->SetLightColor(FLinearColor(0.75f, 0.06f, 0.03f)); C->SetAttenuationRadius(6500.f); C->SetCastShadows(false); GvLuceFondo = C; FloorActors.Add(L); }
	if (APointLight* L = W->SpawnActor<APointLight>(GC + FVector(0, 0, -2200.f), FRotator::ZeroRotator)) { UPointLightComponent* C = L->PointLightComponent;
		C->SetIntensity(30000.f); C->SetLightColor(FLinearColor(0.55f, 0.12f, 0.08f)); C->SetAttenuationRadius(4200.f); C->SetCastShadows(false); GvLuceMedia = C; FloorActors.Add(L); }
	UE_LOG(LogTemp, Log, TEXT("[Gola] voragine: %d pareti, %d massi sull'orlo, catene %s, nebbia e respiro rosso"), NP, Massi.Num() ? 70 : 0, Catena ? TEXT("si") : TEXT("no"));
}

void GolaVoragineTick(float Dt)
{
	GvT += Dt;
	// respiro lento e irregolare (~7 s), come qualcosa di vivo laggiù
	const float B = 0.55f + 0.45f * FMath::Pow(0.5f + 0.5f * FMath::Sin(GvT * 0.9f + FMath::Sin(GvT * 0.23f) * 1.7f), 2.2f);
	if (UPointLightComponent* C = GvLuceFondo.Get()) C->SetIntensity(90000.f * B);
	if (UPointLightComponent* C = GvLuceMedia.Get()) C->SetIntensity(30000.f * (0.7f + 0.3f * B));
}

// (14 nov) GUARDARE NELL'ABISSO: con l'esposizione automatica, guardando giù nel pozzo l'occhio "si adattava" e schiariva tutto (pareti grigie).
// Se la camera è sopra/vicino alla Gola e guarda in basso, si abbassa gradualmente la compensazione dell'esposizione: il buio resta buio.
#include "Engine/PostProcessVolume.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"
void GolaVoragineEsposizione(UWorld* W, bool bCitta, float Dt)
{
	static float Extra = 0.f; static float BiasBase = -999.f;
	if (!W) return;
	APlayerCameraManager* Cm = UGameplayStatics::GetPlayerCameraManager(W, 0); if (!Cm) return;
	float Target = 0.f;
	if (bCitta) { const FVector L = Cm->GetCameraLocation(); const FRotator R = Cm->GetCameraRotation();
		const float D = FVector2D::Distance(FVector2D(L), FVector2D(0.f, 10500.f));   // la Gola (BGola)
		if (D < 7500.f && R.Pitch < -25.f) Target = -1.8f * FMath::Clamp((-R.Pitch - 25.f) / 35.f, 0.f, 1.f) * FMath::Clamp((7500.f - D) / 1500.f, 0.f, 1.f); }
	Extra = FMath::FInterpTo(Extra, Target, Dt, 1.2f);
	for (TActorIterator<APostProcessVolume> It(W); It; ++It) { FPostProcessSettings& S = It->Settings;
		if (BiasBase < -100.f || (FMath::Abs(Extra) < 0.01f && FMath::Abs(Target) < 0.01f)) BiasBase = S.AutoExposureBias - (BiasBase < -100.f ? 0.f : 0.f);
		if (bCitta) { S.bOverride_AutoExposureBias = true; S.AutoExposureBias = -0.6f + Extra; } break; }
}

// (15 nov) GLI EX VOTO SULL'ORLO (Docs\SCHEDE_BIOMI.md, Soglia: "ex voto e candele sull'orlo"): candelieri, lanterne, ceste di offerte e piccole luci calde
// tutt'attorno alla Gola, per chi è sceso e non è tornato. Il terreno della conca li appoggia alla sua quota (GolaTerrenoApplica sposta gli oggetti della città).
UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
void GolaOrloExVoto(UWorld* W, const FVector& GC, float RG, TArray<AActor*>& FA)
{
	if (!W) return;
	const TCHAR* Ids[] = { TEXT("wooden_candlestick"), TEXT("brass_candleholders"), TEXT("Lantern_01"), TEXT("wicker_basket_01"), TEXT("wooden_lantern_01"), TEXT("wooden_bowl_01") };
	TArray<UStaticMesh*> M; for (const TCHAR* I : Ids) { M.Add(GolaMeshPH(I)); }
	FRandomStream R(4242); int32 N = 0, L = 0;
	for (int32 k = 0; k < 90; k++) {
		const float A = (k + R.FRandRange(-0.3f, 0.3f)) / 90.f * 2.f * PI; const float Rr = RG + R.FRandRange(120.f, 320.f);
		const FVector P = GC + FVector(FMath::Cos(A) * Rr, FMath::Sin(A) * Rr, 0.f);
		const int32 Q = R.RandRange(1, 3);
		for (int32 j = 0; j < Q; j++) { UStaticMesh* Mm = M[R.RandRange(0, M.Num() - 1)]; if (!Mm) continue;
			AStaticMeshActor* Ac = W->SpawnActor<AStaticMeshActor>(P + FVector(R.FRandRange(-60.f, 60.f), R.FRandRange(-60.f, 60.f), 0.f), FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f)); if (!Ac) continue;
			UStaticMeshComponent* C = Ac->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(Mm); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetCullDistance(6000.f);
			FA.Add(Ac); N++; }
		if (k % 6 == 0) if (APointLight* Pl = W->SpawnActor<APointLight>(P + FVector(0, 0, 60.f), FRotator::ZeroRotator)) {   // la fiammella delle candele
			Pl->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.6f, 0.25f)); Pl->PointLightComponent->SetIntensity(900.f); Pl->PointLightComponent->SetAttenuationRadius(450.f); Pl->PointLightComponent->SetCastShadows(false); FA.Add(Pl); L++; }
	}
	UE_LOG(LogTemp, Log, TEXT("[Gola] ex voto sull'orlo: %d oggetti, %d fiammelle"), N, L);
}

// (15 nov) IL CANALE CHE CADE NELLA VORAGINE (Docs\SCHEDE_BIOMI.md, Soglia: "un canale che cade nella voragine"): un ruscello di acqua (dischi allungati del
// materiale M_GolaAcqua, appoggiati al terreno della conca) che arriva all'orlo, e lì una cascata (M_GolaCascata) che precipita per 50 m nel buio.
float GolaTerrenoAltezza(float X, float Y);   // GolaTerreno.cpp
void GolaCanaleCascata(UWorld* W, const FVector& GC, float RG, TArray<AActor*>& FA)
{
	if (!W) return;
	UStaticMesh* Disco = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); UStaticMesh* Piano = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	UMaterialInterface* MA = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_GolaAcqua.M_GolaAcqua")); UMaterialInterface* MC = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_GolaCascata.M_GolaCascata"));
	if (!Disco || !Piano || !MA || !MC) return;
	UObject* Outer = W->GetWorldSettings();
	UMaterialInstanceDynamic* Ma = UMaterialInstanceDynamic::Create(MA, Outer); Ma->SetVectorParameterValue(TEXT("ColoreFondo"), FLinearColor(0.03f, 0.07f, 0.08f)); Ma->SetVectorParameterValue(TEXT("ColoreRiva"), FLinearColor(0.15f, 0.22f, 0.22f)); Ma->SetScalarParameterValue(TEXT("Onde"), 1.2f); Ma->SetScalarParameterValue(TEXT("Velocita"), 2.f);
	UMaterialInstanceDynamic* Mc = UMaterialInstanceDynamic::Create(MC, Outer); Mc->SetVectorParameterValue(TEXT("Colore"), FLinearColor(0.75f, 0.85f, 0.9f)); Mc->SetScalarParameterValue(TEXT("Forza"), 1.8f);
	auto Pezzo = [&](UStaticMesh* M, const FTransform& T, UMaterialInterface* Mat) { AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(T.GetLocation(), T.Rotator()); if (!A) return;
		UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); A->SetActorScale3D(T.GetScale3D()); C->SetMaterial(0, Mat);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); FA.Add(A); };
	const float Ang = FMath::DegreesToRadians(-120.f); const FVector Dir(FMath::Cos(Ang), FMath::Sin(Ang), 0.f); const FVector Orlo = GC + Dir * RG;
	const float Yaw = FMath::RadiansToDegrees(Ang);
	for (int32 k = 0; k < 9; k++) {   // il ruscello: dischi allungati e un po' sfalsati, dall'interno verso l'orlo
		const FVector P = Orlo + Dir * (250.f + k * 380.f) + FVector(-Dir.Y, Dir.X, 0.f) * FMath::Sin(k * 0.9f) * 120.f;
		Pezzo(Disco, FTransform(FRotator(0.f, Yaw, 0.f), FVector(P.X, P.Y, 3.f), FVector(560.f / 100.f, 220.f / 100.f, 0.01f)), Ma); }   /* quota 0: la conca li alza da sola (GolaTerrenoApplica) */
	// la cascata sull'orlo: giù nel buio della Gola
	const float Zt = GolaTerrenoAltezza(Orlo.X + Dir.X * 150.f, Orlo.Y + Dir.Y * 150.f) + 5.f;
	Pezzo(Piano, FTransform(FRotator(0.f, Yaw + 90.f, 90.f), FVector(Orlo.X, Orlo.Y, Zt - 2500.f), FVector(2.6f, 50.f, 1.f)), Mc);
	if (APointLight* L = W->SpawnActor<APointLight>(FVector(Orlo.X, Orlo.Y, 150.f), FRotator::ZeroRotator)) { L->PointLightComponent->SetLightColor(FLinearColor(0.7f, 0.85f, 0.9f)); L->PointLightComponent->SetIntensity(2000.f); L->PointLightComponent->SetAttenuationRadius(900.f); L->PointLightComponent->SetCastShadows(false); FA.Add(L); }
	UE_LOG(LogTemp, Log, TEXT("[Gola] canale e cascata nella Gola all'orlo (%.0f %.0f %.0f)"), Orlo.X, Orlo.Y, Zt);
}
