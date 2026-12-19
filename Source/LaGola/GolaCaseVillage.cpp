// (22 nov) LE CASE VERE DI SOGLIA — Brendon: "le case fanno schifo e sono stilizzate, c'è un limite tra iperrealismo e PS2".
// Le case procedurali di cubi lasciano il posto alle 12 case del Medieval Village Megascans Sample (Quixel, gratis su Fab): ognuna è stata montata
// a mano dagli artisti pezzo per pezzo (muri di tronchi e tavole, travi, pali, porte, scuri, tetti di scandole con la paglia sopra, staccionate,
// lanterne, oggetti). Tools/village_case.pl le ha ricavate dalla mappa del campione in Content_Raw/Dati/case_village.txt (pezzi relativi al centro).
// Qui una casa si posa su un lotto: girata verso la strada, DRITTA, alla quota del punto più alto sotto di lei; dove il terreno a imbuto scende
// uno zoccolo di pietra la regge (niente case in pendenza). Tutti i pezzi uguali di tutte le case sono un'unica istanza (poche chiamate di disegno).
// gola.CaseVillage 0 = di nuovo le case procedurali.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "HAL/IConsoleManager.h"

UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
float GolaTerrenoAltezza(float X, float Y);   // GolaTerreno.cpp

namespace {
struct FGcvPezzo { UStaticMesh* M = nullptr; FVector D; FRotator R; FVector S; bool bPaglia = false; };
struct FGcvCasa { TArray<FGcvPezzo> P; float Raggio = 800.f; float RaggioMuri = 500.f; bool bMulino = false; };
TArray<FGcvCasa> GcvCase; bool bGcvLetto = false;
TWeakObjectPtr<UWorld> GcvMondo; TWeakObjectPtr<AActor> GcvHost; TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> GcvIst; UHierarchicalInstancedStaticMeshComponent* GcvZoccolo = nullptr;
int32 GcvPosate = 0; int32 GcvMulini = 0;

void GcvLeggi()
{
	if (bGcvLetto) return; bGcvLetto = true;
	TArray<FString> Righe; if (!FFileHelper::LoadFileToStringArray(Righe, *(FPaths::ProjectDir() / TEXT("Content_Raw/Dati/case_village.txt")))) { UE_LOG(LogTemp, Warning, TEXT("[CASE] manca case_village.txt")); return; }
	TMap<FString, UStaticMesh*> Cache; int32 Mancanti = 0;
	for (const FString& Rg : Righe) {
		if (Rg.IsEmpty() || Rg.StartsWith(TEXT("#"))) continue;
		if (Rg.StartsWith(TEXT("@casa"))) { GcvCase.AddDefaulted(); TArray<FString> C; Rg.ParseIntoArray(C, TEXT("\t")); if (C.Num() >= 4) GcvCase.Last().Raggio = FCString::Atof(*C[3]); continue; }
		if (!GcvCase.Num()) continue;
		TArray<FString> C; Rg.ParseIntoArray(C, TEXT("\t")); if (C.Num() < 4) continue;
		UStaticMesh** Mc = Cache.Find(C[0]);
		if (!Mc) { const FString Nome = FPaths::GetBaseFilename(C[0]); UStaticMesh* M = FPackageName::DoesPackageExist(C[0]) ? LoadObject<UStaticMesh>(nullptr, *(C[0] + TEXT(".") + Nome), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr; if (M && !M->IsRooted()) M->AddToRoot(); if (!M) Mancanti++; Mc = &Cache.Add(C[0], M); }
		if (!*Mc) continue;
		TArray<FString> L, Ro, S; C[1].ParseIntoArray(L, TEXT(" ")); C[2].ParseIntoArray(Ro, TEXT(" ")); C[3].ParseIntoArray(S, TEXT(" ")); if (L.Num() < 3 || Ro.Num() < 3 || S.Num() < 3) continue;
		FGcvPezzo P; P.M = *Mc; P.D = FVector(FCString::Atof(*L[0]), FCString::Atof(*L[1]), FCString::Atof(*L[2])); P.R = FRotator(FCString::Atof(*Ro[0]), FCString::Atof(*Ro[1]), FCString::Atof(*Ro[2]));
		P.S = FVector(FCString::Atof(*S[0]), FCString::Atof(*S[1]), FCString::Atof(*S[2])); P.bPaglia = C[0].Contains(TEXT("Thatch"));
		// scarta il "contorno" lontano dalla casa (oggetti del villaggio raccolti dal raggio): restano casa, porticato e qualche cosa a ridosso
		if (FVector2D(P.D).Size() > 720.f && !P.bPaglia) continue;
		GcvCase.Last().P.Add(P); }
	for (FGcvCasa& K : GcvCase) for (const FGcvPezzo& P : K.P) if (P.M->GetName().Contains(TEXT("Windmill"))) { K.bMulino = true; break; }   /* (22 nov) il mulino a vento: uno solo in citta */
	for (FGcvCasa& K : GcvCase) { float Rm = 0.f; for (const FGcvPezzo& P : K.P) if (!P.bPaglia && (P.M->GetName().Contains(TEXT("Wall")) || P.M->GetName().Contains(TEXT("Post")) || P.M->GetName().Contains(TEXT("Pole")))) Rm = FMath::Max(Rm, FVector2D(P.D).Size()); K.RaggioMuri = FMath::Clamp(Rm, 300.f, 700.f); }
	GcvCase.RemoveAll([](const FGcvCasa& K) { return K.P.Num() < 30; });
	UE_LOG(LogTemp, Log, TEXT("[CASE] case del villaggio: %d (mesh mancanti %d)"), GcvCase.Num(), Mancanti);
}
}

bool GolaCaseVillageAttive() { static IConsoleVariable* Cv = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.CaseVillage"), 1, TEXT("Case vere del Medieval Village (1) o case procedurali (0)"), ECVF_Default); GcvLeggi(); return Cv->GetInt() != 0 && GcvCase.Num() > 0 && !FParse::Param(FCommandLine::Get(), TEXT("nocasevillage")); }
float GolaCaseVillageRaggio(uint32 Seme) { GcvLeggi(); return GcvCase.Num() ? GcvCase[Seme % GcvCase.Num()].RaggioMuri : 500.f; }

// posa una casa del villaggio con il centro in P; Yaw = verso la strada. Ritorna false se non ci sono case caricate.
bool GolaCaseVillagePosa(UWorld* W, TArray<AActor*>& FA, const FVector& P, float Yaw, uint32 Seme, float Scala)
{
	if (!W || !GolaCaseVillageAttive()) return false;
	if (GcvMondo.Get() != W || !GcvHost.IsValid()) {   // nuova città: nuovo contenitore delle istanze
		GcvMondo = W; GcvIst.Reset(); GcvZoccolo = nullptr; GcvPosate = 0; GcvMulini = 0;
		AActor* H = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!H) return false;
		USceneComponent* Rt = NewObject<USceneComponent>(H, TEXT("CaseVillage")); H->SetRootComponent(Rt); Rt->RegisterComponent(); H->Tags.Add(TEXT("GolaNoTerreno")); FA.Add(H); GcvHost = H; }
	AActor* H = GcvHost.Get();
	int32 MzIdx = Seme % GcvCase.Num(); if (GcvCase[MzIdx].bMulino && GcvMulini > 0) MzIdx = (MzIdx + 1) % GcvCase.Num(); if (GcvCase[MzIdx].bMulino) GcvMulini++;
	const FGcvCasa& K = GcvCase[MzIdx];
	const FRotator Ry(0.f, Yaw + (Seme % 4) * 90.f, 0.f);   // ogni casa ha un lato "bello" diverso: la si gira di un quarto a caso
	// quota: il punto più alto sotto i muri (la casa resta dritta); quanto scende il terreno sotto, lo copre lo zoccolo
	float Zmax = -1e9f, Zmin = 1e9f;
	for (int32 k = 0; k < 13; k++) { const float A = k * 2.f * PI / 12.f; const float Rr = k == 12 ? 0.f : K.RaggioMuri * 0.9f * Scala; const float H0 = GolaTerrenoAltezza(P.X + FMath::Cos(A) * Rr, P.Y + FMath::Sin(A) * Rr); Zmax = FMath::Max(Zmax, H0); Zmin = FMath::Min(Zmin, H0); }
	const float Zb = Zmax + 5.f - FMath::Min(120.f, (Zmax - Zmin) * 0.4f);   /* (22 nov) sui pendii il lato a monte si interra un poco (fino a 1,2 m): lo zoccolo a valle resta basso */
	if (Zb - Zmin > 350.f) return true;   /* troppo ripido: niente casa (prima veniva uno zoccolo di pietra alto metri che chiudeva la vista) */
	static IConsoleVariable* MzCvPaglia = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.CasePaglia"), 1, TEXT("Ciuffi di paglia sui tetti delle case del villaggio (0 = solo il tetto)"), ECVF_Default);
	for (const FGcvPezzo& Pz : K.P) {
		if (Pz.bPaglia && (MzCvPaglia->GetInt() == 0 || FParse::Param(FCommandLine::Get(), TEXT("nopaglia")))) continue;
		UHierarchicalInstancedStaticMeshComponent*& G = GcvIst.FindOrAdd(Pz.M);
		if (!G) { G = NewObject<UHierarchicalInstancedStaticMeshComponent>(H); G->SetStaticMesh(Pz.M); G->SetupAttachment(H->GetRootComponent());
			const FBox Bb = Pz.M->GetBoundingBox(); const float Dim = Bb.GetSize().Size();
			G->SetCullDistances(0, Pz.bPaglia ? 7000.f : FMath::Clamp(Dim * 28.f, 3500.f, 30000.f)); G->SetCastShadow(!Pz.bPaglia && Dim > 220.f);   /* (22 nov) ombre solo dai pezzi grandi, la paglia sta sopra un tetto che la fa gia */ G->bAffectDistanceFieldLighting = false;
			G->SetCollisionEnabled(Dim > 150.f && !Pz.bPaglia ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); G->SetCanEverAffectNavigation(Dim > 150.f && !Pz.bPaglia); G->RegisterComponent(); }
		const FVector Wp = P + Ry.RotateVector(FVector(Pz.D.X, Pz.D.Y, 0.f) * Scala) + FVector(0.f, 0.f, Zb + Pz.D.Z * Scala);
		const FQuat Q = Ry.Quaternion() * Pz.R.Quaternion();
		G->AddInstance(FTransform(Q, Wp, Pz.S * Scala), true); }
	// lo zoccolo di pietra a secco, se il terreno scende più di 25 cm
	if (Zb - Zmin > 25.f) {
		if (!GcvZoccolo) { GcvZoccolo = NewObject<UHierarchicalInstancedStaticMeshComponent>(H); GcvZoccolo->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"))); GcvZoccolo->SetupAttachment(H->GetRootComponent());
			if (UMaterialInterface* Mz = GcmPBR(H, TEXT("stacked_stone_wall"), 200.f, FLinearColor(0.7f, 0.68f, 0.64f))) GcvZoccolo->SetMaterial(0, Mz); GcvZoccolo->SetCullDistances(0, 30000.f); GcvZoccolo->RegisterComponent(); }
		const float Hz = Zb - Zmin + 20.f; const float L = K.RaggioMuri * 1.5f * Scala;
		GcvZoccolo->AddInstance(FTransform(Ry, FVector(P.X, P.Y, Zb - Hz * 0.5f - 2.f), FVector(L / 100.f, L / 100.f, Hz / 100.f)), true); }
	GcvPosate++; if (GcvPosate % 25 == 0) { int32 MzTot = 0; for (const auto& Kv : GcvIst) MzTot += Kv.Value->GetInstanceCount(); UE_LOG(LogTemp, Log, TEXT("[CASE] case del villaggio posate: %d (%d pezzi, %d mesh)"), GcvPosate, MzTot, GcvIst.Num()); }
	return true;
}

// (22 nov) RIEMPIMENTO: i lotti ad anelli lasciavano quartieri di solo prato (le strade a spirale, i pendii e le sovrapposizioni ne scartano tanti).
// Dopo il terreno si cercano posti liberi nella città: niente strade (bracci, anelli, vicoli), niente stagno, Gola, Corte; e un test fisico sopra il
// suolo controlla che lì non ci sia già nulla (edifici speciali, case, alberi, bancarelle). La casa guarda il pozzo.
bool GolaStagnoDentro(float X, float Y, float Margine);   // GolaStagno.cpp
void GolaCasaOccupa(const FVector& P, float Yaw, float Larg, float Prof);   // GolaCasaProc.cpp
bool GolaCasaLibera(const FVector& P, float Yaw, float Larg, float Prof, float Margine);
void GolaCaseVillageRiempi(UWorld* W, TArray<AActor*>& FA, int32 Quante)
{
	if (!W || !GolaCaseVillageAttive()) return;
	const FVector2D C(0.f, 10500.f); const float RG = 6000.f; FRandomStream R(5150); int32 Messe = 0; int32 NoStr = 0, NoImp = 0, NoFis = 0, NoAltro = 0;
	for (int32 t = 0; t < 14000 && Messe < Quante; t++) {
		const float Rr = R.FRandRange(RG + 1700.f, 18300.f), A = R.FRandRange(0.f, 360.f); const uint32 Seme = R.GetUnsignedInt(); const float Rv = GolaCaseVillageRaggio(Seme);
		const FVector P(C.X + FMath::Cos(FMath::DegreesToRadians(A)) * Rr, C.Y + FMath::Sin(FMath::DegreesToRadians(A)) * Rr, 0.f);
		bool bNo = false;
		for (float A0 : { 0.f, 90.f, 180.f, 270.f, 45.f, 135.f, 225.f, 315.f }) { const float As = A0 + 55.f * FMath::Loge(Rr / RG); if (FMath::Abs(FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(A, As))) * Rr * 0.72f < Rv * 0.7f + 330.f) { bNo = true; break; } }
		if (bNo || FMath::Abs(Rr - 9850.f) < Rv + 380.f || FMath::Abs(Rr - 14350.f) < Rv + 380.f) { NoStr++; continue; }
		/* i vicoli ad anello non bloccano: il nastro si interrompe dove c e una casa */
		if (FMath::Abs(P.X) < 4200.f && P.Y > -3800.f && P.Y < 4600.f) continue;   // la piazza vecchia
		if (GolaStagnoDentro(P.X, P.Y, Rv + 500.f)) continue;
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(C.Y - P.Y, C.X - P.X)) - 90.f;
		if (!GolaCasaLibera(P, Yaw, Rv * 2.f, Rv * 2.f, 40.f)) { NoImp++; continue; }
		const float Zc = GolaTerrenoAltezza(P.X, P.Y);
		FCollisionQueryParams Qp(SCENE_QUERY_STAT(GcvRiempi), false); FCollisionObjectQueryParams Op; Op.AddObjectTypesToQuery(ECC_WorldStatic); Op.AddObjectTypesToQuery(ECC_WorldDynamic);
		if (W->OverlapAnyTestByObjectType(FVector(P.X, P.Y, Zc + 520.f), FQuat::Identity, Op, FCollisionShape::MakeBox(FVector(Rv + 80.f, Rv + 80.f, 250.f)), Qp)) { NoFis++; continue; }
		if (GolaCaseVillagePosa(W, FA, P, Yaw, Seme, 1.f)) { GolaCasaOccupa(P, Yaw, Rv * 2.f, Rv * 2.f); Messe++; } }
	UE_LOG(LogTemp, Log, TEXT("[CASE] riempimento: %d case del villaggio in piu (scartate: strade %d, impronte %d, ostacoli %d)"), Messe, NoStr, NoImp, NoFis); (void)NoAltro;
}
