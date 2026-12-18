// ACQUA DEI PIANI (15 nov) — Brendon: "l'acqua esiste nei piani?". Prima no: nessun lago, pozza o cascata.
// Per ogni strato (materiali M_GolaAcqua / M_GolaCascata da Content\Python\gola_acqua.py):
//  - POZZE sul suolo (dischi d'acqua che sfumano ai bordi), del colore del luogo: salamoia a specchio nelle Cripte, pozze scure con le ninfee nel Bosco,
//    sorgenti turchesi fumanti nella Caldera, pozze di marea nel Mare, acido verde nel Ventre...
//  - il LAGO DEGLI ANNEGATI (21-30): gli affacci si riempiono d'acqua bassa (si guada: sotto c'è un fondo invisibile), con la nebbia sopra;
//  - CASCATE che scendono dalle pareti della Gola attorno allo strato (Bosco, Lago, Mare, Selva) e si perdono nel vuoto.
// La sentinella non considera "fuori dalle zone calpestabili" chi guada il lago (GolaInAcqua).
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "HAL/IConsoleManager.h"

float GolaRilievoQuota(float X, float Y);   // GolaPavimento.cpp
UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp

namespace {
struct FGaLago { FVector2D C; float R; float Z; };
TArray<FGaLago> GaLaghi;
struct FGaStile { FLinearColor Fondo, Riva; float Opac, Onde; int32 Pozze; bool bCascate; FLinearColor Cascata; };
// 0 Cripte, 1 Bosco, 2 Lago, 3 Caldera, 4 Mare, 5 Selva, 6 Sole Nero, 7 Tempo, 8 Ventre, 9 Bocca
const FGaStile GaStili[10] = {
	{ FLinearColor(0.35f, 0.36f, 0.38f), FLinearColor(0.75f, 0.76f, 0.78f), 0.55f, 0.25f, 10, false, FLinearColor::White },              // salamoia a specchio
	{ FLinearColor(0.02f, 0.05f, 0.03f), FLinearColor(0.08f, 0.16f, 0.1f),  0.85f, 0.6f,  14, true,  FLinearColor(0.75f, 0.85f, 0.8f) },  // pozze scure del bosco
	{ FLinearColor(0.01f, 0.05f, 0.07f), FLinearColor(0.1f, 0.18f, 0.2f),   0.88f, 1.0f,  10, true,  FLinearColor(0.7f, 0.82f, 0.88f) },  // il lago
	{ FLinearColor(0.02f, 0.25f, 0.3f),  FLinearColor(0.35f, 0.75f, 0.8f),  0.75f, 0.5f,  9,  false, FLinearColor::White },              // sorgenti turchesi
	{ FLinearColor(0.02f, 0.12f, 0.16f), FLinearColor(0.2f, 0.45f, 0.5f),   0.8f,  0.8f,  14, true,  FLinearColor(0.75f, 0.9f, 0.95f) },  // pozze di marea
	{ FLinearColor(0.04f, 0.06f, 0.05f), FLinearColor(0.2f, 0.25f, 0.22f),  0.75f, 0.5f,  8,  true,  FLinearColor(0.8f, 0.85f, 0.85f) },  // vasche calcaree
	{ FLinearColor(0.005f, 0.005f, 0.01f), FLinearColor(0.08f, 0.06f, 0.12f), 0.92f, 0.2f, 8, false, FLinearColor::White },              // specchi neri
	{ FLinearColor(0.08f, 0.06f, 0.05f), FLinearColor(0.25f, 0.2f, 0.16f),  0.7f,  0.4f,  6,  false, FLinearColor::White },              // pozzanghere di cenere
	{ FLinearColor(0.1f, 0.25f, 0.02f),  FLinearColor(0.45f, 0.7f, 0.1f),   0.85f, 0.35f, 10, false, FLinearColor::White },              // acido
	{ FLinearColor(0.15f, 0.02f, 0.02f), FLinearColor(0.4f, 0.08f, 0.06f),  0.9f,  0.3f,  6,  false, FLinearColor::White },              // saliva/sangue
};
AStaticMeshActor* GaPezzo(UWorld* W, TArray<AActor*>& FA, UStaticMesh* M, const FTransform& T, UMaterialInterface* Mat, bool bCol)
{
	if (!W || !M) return nullptr;
	AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(T.GetLocation(), T.Rotator()); if (!A) return nullptr;
	UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); A->SetActorScale3D(T.GetScale3D());
	if (Mat) for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Mat);
	C->SetCollisionEnabled(bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetCanEverAffectNavigation(false);
	FA.Add(A); return A;
}
}

void GolaAcquaPulisci() { GaLaghi.Reset(); }
bool GolaInAcqua(const FVector& L) { for (const FGaLago& G : GaLaghi) if (FVector2D::Distance(FVector2D(L.X, L.Y), G.C) < G.R && L.Z < G.Z + 250.f) return true; return false; }

void GolaAcquaPiano(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, const TArray<FBox2D>& Affacci, float RaggioCorona, int32 F)
{
	GaLaghi.Reset();
	if (!W || F <= 0 || F == 69 || Centri.Num() < 30) return;
	static UStaticMesh* Disco = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); if (Disco && !Disco->IsRooted()) Disco->AddToRoot();
	static UStaticMesh* Piano = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")); if (Piano && !Piano->IsRooted()) Piano->AddToRoot();
	static UMaterialInterface* MAcqua = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_GolaAcqua.M_GolaAcqua")); if (MAcqua && !MAcqua->IsRooted()) MAcqua->AddToRoot();
	static UMaterialInterface* MCascata = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_GolaCascata.M_GolaCascata")); if (MCascata && !MCascata->IsRooted()) MCascata->AddToRoot();
	if (!Disco || !MAcqua) { UE_LOG(LogTemp, Warning, TEXT("[Gola] acqua: mancano i materiali (lancia gola_acqua.py)")); return; }
	const int32 B = FMath::Clamp((F - 1) / 10, 0, 9); const FGaStile& S = GaStili[B]; UObject* Outer = W->GetWorldSettings();
	auto Mid = [&](float OpacMul) { UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(MAcqua, Outer);
		M->SetVectorParameterValue(TEXT("ColoreFondo"), S.Fondo); M->SetVectorParameterValue(TEXT("ColoreRiva"), S.Riva); M->SetScalarParameterValue(TEXT("Opacita"), S.Opac * OpacMul); M->SetScalarParameterValue(TEXT("Onde"), S.Onde); return M; };
	FRandomStream R(F * 6007 + 13); int32 NPozze = 0, NCascate = 0;
	UMaterialInstanceDynamic* MPozza = Mid(1.f);
	{ extern void GolaSezioniGruppi(TCHAR, float, TArray<FVector2D>&, TArray<float>&); TArray<FVector2D> MzG; TArray<float> MzR; GolaSezioniGruppi(TEXT('~'), 300.f, MzG, MzR);
	  if (F >= 21 && F <= 30) for (const TCHAR MzSym : { TEXT('H'), TEXT('b') }) { TArray<FVector2D> MzG2; TArray<float> MzR2; GolaSezioniGruppi(MzSym, 300.f, MzG2, MzR2); for (int32 j = 0; j < MzG2.Num(); j++) { MzG.Add(MzG2[j]); MzR.Add(FMath::Max(MzR2[j] * 1.7f + 200.f, 320.f)); } }   /* (23 nov) Lago: i tetti sommersi e le campane stanno nell acqua, non sulla sabbia */   /* (22 nov) piani a sezioni: la salamoia sta dove la pianta la disegna */
	  for (int32 k = 0; k < MzG.Num(); k++) { const float Rr = FMath::Clamp(MzR[k], 220.f, 1400.f);
		GaPezzo(W, FA, Disco, FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(MzG[k].X, MzG[k].Y, GolaRilievoQuota(MzG[k].X, MzG[k].Y) + 4.f), FVector(Rr / 50.f, Rr / 50.f * R.FRandRange(0.8f, 1.f), 0.01f)), MPozza, false); NPozze++; }
	  if (MzG.Num()) NPozze = FMath::Max(NPozze, S.Pozze - 3); }
	if (F >= 31 && F <= 40) { extern void GolaSezioniGruppi(TCHAR, float, TArray<FVector2D>&, TArray<float>&); TArray<FVector2D> MzL; TArray<float> MzRl; GolaSezioniGruppi(TEXT('l'), 300.f, MzL, MzRl);   /* (23 nov) Caldera: la lava delle sezioni = lo stesso disco d acqua, ma rosso cupo con la riva arancio, opaco e lento */
	  UMaterialInstanceDynamic* MLava = UMaterialInstanceDynamic::Create(MAcqua, Outer); MLava->SetVectorParameterValue(TEXT("ColoreFondo"), FLinearColor(0.06f, 0.012f, 0.004f)); MLava->SetVectorParameterValue(TEXT("ColoreRiva"), FLinearColor(1.f, 0.42f, 0.05f)); MLava->SetScalarParameterValue(TEXT("Opacita"), 1.f); MLava->SetScalarParameterValue(TEXT("Onde"), 0.15f);
	  for (int32 k = 0; k < MzL.Num(); k++) { const float Rr = FMath::Clamp(MzRl[k] + 160.f, 220.f, 1600.f);
		GaPezzo(W, FA, Disco, FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(MzL[k].X, MzL[k].Y, GolaRilievoQuota(MzL[k].X, MzL[k].Y) - 25.f), FVector(Rr / 50.f, Rr / 50.f * R.FRandRange(0.85f, 1.f), 0.01f)), MLava, false); } }   /* poche pozze a caso in piu */
	// POZZE sul suolo: dischi appena sopra il terreno, un po' ovali, mai una sopra l'altra
	TArray<FVector> Prese;
	for (int32 t = 0; t < 300 && NPozze < S.Pozze; t++) {
		const FVector C = Centri[R.RandRange(0, Centri.Num() - 1)]; bool bOk = true; for (const FVector& Q : Prese) if (FVector::Dist2D(Q, C) < 1800.f) { bOk = false; break; } if (!bOk) continue;
		const float Rx = R.FRandRange(160.f, 420.f), Ry = Rx * R.FRandRange(0.6f, 1.f);
		GaPezzo(W, FA, Disco, FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(C.X, C.Y, GolaRilievoQuota(C.X, C.Y) + 4.f), FVector(Rx / 50.f, Ry / 50.f, 0.01f)), MPozza, false);
		// ninfee nel Bosco e nel Lago (le foglie larghe della vegetazione, schiacciate sull'acqua)
		if (B == 1 || B == 2) if (UStaticMesh* Fg = GolaMeshPH(TEXT("calathea_orbifolia_01"))) for (int32 k = 0; k < 3; k++) { const FVector Fp(C.X + R.FRandRange(-0.5f, 0.5f) * Rx, C.Y + R.FRandRange(-0.5f, 0.5f) * Ry, GolaRilievoQuota(C.X, C.Y) + 5.f);
			GaPezzo(W, FA, Fg, FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), Fp, FVector(R.FRandRange(0.6f, 1.f), R.FRandRange(0.6f, 1.f), 0.05f)), nullptr, false); }
		Prese.Add(C); NPozze++;
	}
	// IL LAGO DEGLI ANNEGATI: gli affacci diventano acqua bassa che si guada
	if (B == 2) { UMaterialInstanceDynamic* MLago = Mid(1.f);
		for (const FBox2D& Bx : Affacci) { const FVector2D C = Bx.GetCenter(); const float Rg = FMath::Max(Bx.GetExtent().X, Bx.GetExtent().Y) * 1.25f; const float Z = GolaRilievoQuota(C.X, C.Y);
			GaPezzo(W, FA, Disco, FTransform(FRotator::ZeroRotator, FVector(C.X, C.Y, Z - 45.f), FVector(Rg / 50.f, Rg / 50.f, 0.01f)), MLago, false);
			if (AStaticMeshActor* Fondo = GaPezzo(W, FA, Disco, FTransform(FRotator::ZeroRotator, FVector(C.X, C.Y, Z - 125.f), FVector(Rg / 50.f, Rg / 50.f, 0.2f)), nullptr, true)) Fondo->GetStaticMeshComponent()->SetVisibility(false);   // il fondo che si guada
			GaLaghi.Add({ C, Rg, Z - 45.f }); } }
	// CASCATE dalle pareti della Gola: fogli che scendono dall'alto e si perdono sotto il bordo dello strato
	if (S.bCascate && Piano && MCascata) for (int32 k = 0, N = (B == 2 ? 7 : 5); k < N; k++) {
		const float A = (k + R.FRandRange(-0.3f, 0.3f)) / N * 2.f * PI; const FVector Dir(FMath::Cos(A), FMath::Sin(A), 0.f); const float Rr = RaggioCorona - R.FRandRange(600.f, 1100.f);
		const float Larg = R.FRandRange(900.f, 2000.f), Alt = R.FRandRange(6000.f, 9000.f); const float Ztop = R.FRandRange(3500.f, 6000.f);
		UMaterialInstanceDynamic* Mc = UMaterialInstanceDynamic::Create(MCascata, Outer); Mc->SetVectorParameterValue(TEXT("Colore"), S.Cascata); Mc->SetScalarParameterValue(TEXT("Forza"), 2.2f);   /* a 1,1 le cascate lontane si vedevano appena */
		// il piano base di Unreal è orizzontale (100x100): lo giro in verticale, di taglio rispetto al centro
		GaPezzo(W, FA, Piano, FTransform(FRotator(0.f, FMath::RadiansToDegrees(A) + 90.f, 90.f), FVector(Dir.X * Rr, Dir.Y * Rr, Ztop - Alt * 0.5f), FVector(Larg / 100.f, Alt / 100.f, 1.f)), Mc, false);   /* rollio 90: la V della texture va in verticale (il getto scorre lungo V) */
		NCascate++; }
	UE_LOG(LogTemp, Log, TEXT("[Gola] acqua del piano %d: %d pozze, %d laghi, %d cascate"), F, NPozze, GaLaghi.Num(), NCascate);
}

// per le foto di prova: un lago se c'è
bool GolaAcquaLago(FVector& Pos) { if (!GaLaghi.Num()) return false; Pos = FVector(GaLaghi[0].C.X, GaLaghi[0].C.Y, GaLaghi[0].Z); return true; }

// (23 nov notte) MARE SOPRA IL MARE — Brendon: "sembra davvero che sopra il cielo c'è il mare"; nel piano di sopra "una parte di mare".
// Piano 40: in fondo a ogni affaccio, al posto del buio, il mare (lo stesso che dal 41 in giù sta sopra la testa).
// Piani 41-50: una superficie d'acqua enorme a 60 m d'altezza, girata verso il basso (si vede da sotto), che segue la camera come il cielo.
namespace { TWeakObjectPtr<AStaticMeshActor> GaSoffitto; }
static UMaterialInstanceDynamic* GaMidMare(UObject* Outer, float Opac, float Scala = 1.f, float Vel = 1.f)
{
	static UMaterialInterface* MAcq = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_GolaAcqua.M_GolaAcqua")); if (MAcq && !MAcq->IsRooted()) MAcq->AddToRoot();
	if (!MAcq) return nullptr;
	UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(MAcq, Outer);
	M->SetVectorParameterValue(TEXT("ColoreFondo"), FLinearColor(0.008f, 0.05f, 0.075f)); M->SetVectorParameterValue(TEXT("ColoreRiva"), FLinearColor(0.1f, 0.28f, 0.34f));
	M->SetScalarParameterValue(TEXT("Opacita"), Opac); M->SetScalarParameterValue(TEXT("Onde"), 1.3f); M->SetScalarParameterValue(TEXT("Scala"), Scala); M->SetScalarParameterValue(TEXT("Velocita"), Vel); return M;
}
void GolaMareSotto(UWorld* W, TArray<AActor*>& FA, const FVector& C, float Lato)
{
	static UStaticMesh* PianoM = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")); if (PianoM && !PianoM->IsRooted()) PianoM->AddToRoot();
	if (!W || !PianoM) return;
	GaPezzo(W, FA, PianoM, FTransform(FRotator::ZeroRotator, C, FVector(Lato / 100.f, Lato / 100.f, 1.f)), GaMidMare(W->GetWorldSettings(), 0.96f, 8.f, 0.5f), false);
}
void GolaMareSoffitto(UWorld* W, int32 F, bool bAperto)
{
	if (!W) return;
	static const bool bMzSoloCielo = [] { FString V; return FParse::Value(FCommandLine::Get(), TEXT("clipmare="), V) && V == TEXT("A"); }();   /* clip A per Brendon: solo la cupola dipinta */
	static TAutoConsoleVariable<int32> CVMareSoff(TEXT("gola.MareSoffitto"), 0, TEXT("Superficie d acqua sopra la testa nel Mare Sepolto (1 accesa; Brendon 24 nov ha scelto il cielo dipinto)"));
	const bool bOn = bAperto && F >= 41 && F <= 50 && !bMzSoloCielo && CVMareSoff.GetValueOnGameThread() != 0;
	if (bOn && !GaSoffitto.IsValid()) {
		static UStaticMesh* PianoM = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")); if (PianoM && !PianoM->IsRooted()) PianoM->AddToRoot();
		TArray<AActor*> MzFA;
		if (AStaticMeshActor* A = GaPezzo(W, MzFA, PianoM, FTransform(FRotator(0.f, 0.f, 180.f), FVector(0, 0, 6000.f), FVector(3000.f, 3000.f, 1.f)), GaMidMare(W->GetWorldSettings(), 0.6f, 22.f, 0.35f), false)) {
			UStaticMeshComponent* Mc = A->GetStaticMeshComponent(); Mc->LDMaxDrawDistance = 0.f; Mc->bNeverDistanceCull = true; Mc->SetCullDistance(0.f);
			GaSoffitto = A; UE_LOG(LogTemp, Log, TEXT("[Gola] mare sul soffitto acceso"));
		}
	}
	if (GaSoffitto.IsValid()) GaSoffitto->SetActorHiddenInGame(!bOn);
}
void GolaMareSoffittoSegui(const FVector& Cam) { if (AStaticMeshActor* A = GaSoffitto.Get()) if (!A->IsHidden()) A->SetActorLocation(FVector(Cam.X, Cam.Y, 6000.f)); }
