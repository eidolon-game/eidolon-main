// (22 nov) LO STAGNO DEL SALE — Brendon: "metti un laghetto da qualche parte nella città in cui poi potrai pescare".
// Prima era un cubo d'acqua piatto appoggiato sul prato (da PS2). Ora:
//  - il terreno ha una CONCA vera (GolaStagnoQuota, chiamata da GolaTerrenoAltezza): un ripiano spianato con dentro una buca dalla riva irregolare;
//  - l'acqua è un piano grande a quota fissa: è la riva del terreno a tagliarla, quindi il bordo segue le curve della conca;
//  - sassi muschiosi e massi sulla riva, ciuffi alti d'erba come giunchi, ortiche e felci, un tronco morto sdraiato nell'acqua;
//  - un pontile di assi vecchie su pali, dalla riva sud verso il centro, con due barche tirate in secca e una ormeggiata.
// Tutto con il tag GolaNoTerreno (le quote sono già quelle vere, il passaggio del terreno non deve alzarle una seconda volta).
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"

UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
float GolaTerrenoAltezza(float X, float Y);   // GolaTerreno.cpp

namespace {
// BorgoLuogo("pesca") = anello 16800, angolo 225 attorno al centro della Gola (0, 10500)
const FVector2D GsgC(-11879.4f, -1379.4f);
const float GsgR = 1050.f;   // raggio medio della riva
float GsgRiva(float Ang) { return GsgR * (1.f + 0.17f * FMath::Sin(3.f * Ang + 1.1f) + 0.09f * FMath::Sin(5.f * Ang + 2.3f) + 0.05f * FMath::Sin(9.f * Ang + 0.4f)); }
float GsgBase = 0.f; bool bGsgBase = false;
}

float GolaStagnoLivello() { return GsgBase - 40.f; }
bool GolaStagnoDentro(float X, float Y, float Margine) { const FVector2D D(X - GsgC.X, Y - GsgC.Y); return D.Size() < GsgRiva(FMath::Atan2(D.Y, D.X)) + Margine; }

// la conca: ripiano piatto attorno (le case vicine restano dritte), buca dalla riva irregolare, fondo a -1,7 m
float GolaStagnoQuota(float X, float Y, float H, float HCentro)
{
	const FVector2D D(X - GsgC.X, Y - GsgC.Y); const float Dd = D.Size(); if (Dd > GsgR * 1.4f + 1700.f) return H;
	if (!bGsgBase) { GsgBase = HCentro; bGsgBase = true; }
	const float Rs = GsgRiva(FMath::Atan2(D.Y, D.X));
	const float Spiana = 1.f - FMath::SmoothStep(Rs + 450.f, Rs + 1500.f, Dd);
	float Hn = FMath::Lerp(H, GsgBase, Spiana);
	const float Buca = 1.f - FMath::SmoothStep(Rs - 520.f, Rs + 260.f, Dd);   // la riva scende dolce: a Rs il terreno è circa al pelo dell'acqua
	Hn -= Buca * 170.f + Buca * Buca * 40.f;
	return Hn;
}

void GolaStagnoCostruisci(UWorld* W, TArray<AActor*>& FA)
{
	if (!IsValid(W)) return;
	GolaTerrenoAltezza(GsgC.X, GsgC.Y);   /* fissa la quota del ripiano (GsgBase) se il terreno non l'ha ancora chiesta */
	const float Zw = GolaStagnoLivello(); UObject* Outer = W->GetWorldSettings();
	if (!IsValid(Outer)) return;
	int32 Pezzi = 0;
	auto Pezzo = [&](UStaticMesh* M, const FTransform& T, UMaterialInterface* Mat, bool bCol, bool bOmbra) -> AStaticMeshActor* {
		if (!M) return nullptr; AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(T.GetLocation(), T.Rotator()); if (!A) return nullptr;
		UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); A->SetActorScale3D(T.GetScale3D());
		if (Mat) for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Mat);
		C->SetCollisionEnabled(bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); C->SetCastShadow(bOmbra); C->SetCanEverAffectNavigation(bCol);
		A->Tags.Add(TEXT("GolaNoTerreno")); FA.Add(A); Pezzi++; return A; };
	// Dopo ClearFloor le risorse della visita precedente possono essere state raccolte.
	UStaticMesh* Disco = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	UStaticMesh* Cubo = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	UMaterialInterface* MAcqua = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_GolaAcqua.M_GolaAcqua"));
	// 1) l'acqua: un disco largo più della conca, a quota fissa; la riva del terreno lo taglia
	UMaterialInstanceDynamic* MStagno = IsValid(Disco) && IsValid(MAcqua)
		? UMaterialInstanceDynamic::Create(MAcqua, Outer) : nullptr;
	if (IsValid(MStagno)) {
		UMaterialInstanceDynamic* M = MStagno;
		M->SetVectorParameterValue(TEXT("ColoreFondo"), FLinearColor(0.012f, 0.03f, 0.028f)); M->SetVectorParameterValue(TEXT("ColoreRiva"), FLinearColor(0.07f, 0.1f, 0.07f));
		M->SetScalarParameterValue(TEXT("Opacita"), 0.9f); M->SetScalarParameterValue(TEXT("Onde"), 0.35f);
		const float Rd = GsgR * 1.32f; Pezzo(Disco, FTransform(FRotator::ZeroRotator, FVector(GsgC.X, GsgC.Y, Zw), FVector(Rd / 50.f, Rd / 50.f, 0.01f)), M, false, false); }
	FRandomStream R(2251);
	// 2) la riva: sassi muschiosi, massi, sassi piccoli (sparsi lungo la linea dell'acqua, un po' dentro e un po' fuori)
	{ struct FS { const TCHAR* Id; int32 N; float S0, S1, Dent0, Dent1; bool bCol; };
	  static const FS Sassi[] = { { TEXT("rock_moss_set_01"), 3, 0.55f, 0.8f, 20.f, 200.f, true }, { TEXT("rock_moss_set_02"), 3, 0.55f, 0.8f, 40.f, 220.f, true },
		{ TEXT("boulder_01"), 3, 0.5f, 0.8f, 60.f, 260.f, true }, { TEXT("stone_01"), 30, 0.6f, 1.3f, -90.f, 120.f, false }, { TEXT("rock_07"), 5, 0.5f, 0.9f, -60.f, 200.f, true } };
	  for (const FS& S : Sassi) { UStaticMesh* M = GolaMeshPH(S.Id); if (!M) continue;
		for (int32 k = 0; k < S.N; k++) { const float A = R.FRandRange(0.f, 2.f * PI); if (A > 4.45f && A < 4.95f) continue;   /* lascia libero il pontile (sud) */
			const float Rr = GsgRiva(A) + R.FRandRange(S.Dent0, S.Dent1); const float X = GsgC.X + FMath::Cos(A) * Rr, Y = GsgC.Y + FMath::Sin(A) * Rr;
			const float Z = FMath::Max(GolaTerrenoAltezza(X, Y), Zw - 25.f) - 12.f;
			Pezzo(M, FTransform(FRotator(R.FRandRange(-8.f, 8.f), R.FRandRange(0.f, 360.f), R.FRandRange(-8.f, 8.f)), FVector(X, Y, Z), FVector(R.FRandRange(S.S0, S.S1))), nullptr, S.bCol, true); } } }
	// 3) giunchi ed erbe di riva in istanze: ciuffi d'erba stirati in alto sul bordo dell'acqua, ortiche e felci più indietro
	if (AActor* Host = W->SpawnActor<AActor>(FVector(GsgC.X, GsgC.Y, 0.f), FRotator::ZeroRotator)) {
		USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("StagnoRoot")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); Host->Tags.Add(TEXT("GolaNoTerreno")); FA.Add(Host);
		struct FV { const TCHAR* Id; int32 N; float Dent0, Dent1; FVector S0, S1; };
		static const FV Veg[] = { { TEXT("grass_medium_01"), 150, -90.f, 60.f, FVector(0.9f, 0.9f, 1.6f), FVector(1.3f, 1.3f, 2.4f) }, { TEXT("grass_medium_02"), 110, -60.f, 90.f, FVector(0.9f, 0.9f, 1.4f), FVector(1.3f, 1.3f, 2.1f) },
			{ TEXT("nettle_plant"), 40, 80.f, 320.f, FVector(0.9f), FVector(1.3f) }, { TEXT("fern_02"), 36, 100.f, 380.f, FVector(0.8f), FVector(1.2f) }, { TEXT("weed_plant_02"), 30, 40.f, 260.f, FVector(0.8f), FVector(1.2f) } };
		for (const FV& V : Veg) { UStaticMesh* M = GolaMeshPH(V.Id); if (!M) continue;
			UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); C->SetStaticMesh(M); C->SetupAttachment(Rt);
			C->SetCullDistances(0, 6000); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->RegisterComponent();
			for (int32 k = 0; k < V.N; k++) { const float A = R.FRandRange(0.f, 2.f * PI); if (A > 4.5f && A < 4.9f && V.Dent0 < 0.f) continue;
				const float Rr = GsgRiva(A) + R.FRandRange(V.Dent0, V.Dent1); const float X = GsgC.X + FMath::Cos(A) * Rr, Y = GsgC.Y + FMath::Sin(A) * Rr;
				const float Z = FMath::Max(GolaTerrenoAltezza(X, Y), Zw - 30.f) - 4.f; const float Sk = R.FRand();
				C->AddInstance(FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(X, Y, Z), FMath::Lerp(V.S0, V.S1, Sk)), true); } } }
	// 4) un tronco morto sdraiato mezzo nell'acqua
	if (UStaticMesh* Tr = GolaMeshPH(TEXT("dead_tree_trunk"))) { const float A = 0.9f; const float Rr = GsgRiva(A) - 80.f;
		Pezzo(Tr, FTransform(FRotator(0.f, FMath::RadiansToDegrees(A) + 70.f, 4.f), FVector(GsgC.X + FMath::Cos(A) * Rr, GsgC.Y + FMath::Sin(A) * Rr, Zw - 30.f), FVector(1.1f)), nullptr, true, true); }
	// 5) il pontile: assi vecchie su pali, dalla riva sud (dove sta il segno "Stagno del Sale") verso il centro
	if (Cubo) {
		UMaterialInterface* MAssi = GcmPBR(Outer, TEXT("old_planks_02"), 160.f, FLinearColor(0.78f, 0.7f, 0.6f));
		UMaterialInterface* MPali = GcmPBR(Outer, TEXT("medieval_wood"), 120.f, FLinearColor(0.55f, 0.48f, 0.4f));
		const float A = 1.5f * PI; const float R0 = GsgRiva(A) + 260.f, R1 = GsgRiva(A) - 620.f;   // da terra ferma a ~6 m dentro l'acqua
		const FVector2D Dir(FMath::Cos(A), FMath::Sin(A)); const float Zp = Zw + 38.f; const float Lung = R0 - R1;
		const FVector2D Mid = GsgC + Dir * ((R0 + R1) * 0.5f);
		const float Yaw = FMath::RadiansToDegrees(A);
		// le assi una per una (larghe 22 cm, con fessure e qualche asse storta): un blocco unico sembrava un parquet
		const int32 NAssi = FMath::FloorToInt(Lung / 25.f);
		for (int32 i = 0; i < NAssi; i++) { const float t = (i + 0.5f) * 25.f - Lung * 0.5f; const FVector2D P = Mid + Dir * t;
			if (R.FRand() < 0.04f) continue;   /* un'asse mancante */
			Pezzo(Cubo, FTransform(FRotator(R.FRandRange(-1.2f, 1.2f), Yaw + 90.f + R.FRandRange(-1.5f, 1.5f), R.FRandRange(-1.f, 1.f)), FVector(P.X, P.Y, Zp + R.FRandRange(-1.5f, 1.5f)), FVector(R.FRandRange(1.75f, 1.9f), 0.22f, 0.05f)), MAssi, true, true); }
		// travi sotto le assi e pali conficcati nel fondo, a coppie ogni 1,6 m
		const FVector2D Lat(-Dir.Y, Dir.X);
		for (int32 s = -1; s <= 1; s += 2) { const FVector2D P = Mid + Lat * (s * 70.f);
			Pezzo(Cubo, FTransform(FRotator(0.f, Yaw, 0.f), FVector(P.X, P.Y, Zp - 9.f), FVector(Lung / 100.f, 0.14f, 0.14f)), MPali, false, true); }
		for (float t = -Lung * 0.5f + 40.f; t <= Lung * 0.5f; t += 160.f) for (int32 s = -1; s <= 1; s += 2) { const FVector2D P = Mid + Dir * t + Lat * (s * 82.f);
			const float Zf = GolaTerrenoAltezza(P.X, P.Y) - 40.f; const float Ht = Zp + 30.f - Zf;
			Pezzo(Disco, FTransform(FRotator(R.FRandRange(-2.f, 2.f), 0.f, R.FRandRange(-2.f, 2.f)), FVector(P.X, P.Y, Zf + Ht * 0.5f), FVector(0.17f, 0.17f, Ht / 100.f)), MPali, true, true); }
		// in fondo al pontile: una bitta, una lanterna appesa al palo, un secchio e una cesta di pesci
		const FVector2D Fine = GsgC + Dir * (R1 + 40.f);
		if (UStaticMesh* L = GolaMeshPH(TEXT("wooden_lantern_01"))) Pezzo(L, FTransform(FRotator::ZeroRotator, FVector(Fine.X + Lat.X * 82.f, Fine.Y + Lat.Y * 82.f, Zp + 40.f), FVector(1.f)), nullptr, false, false);
		if (UStaticMesh* S = GolaMeshPH(TEXT("wooden_bucket_02"))) Pezzo(S, FTransform(FRotator(0.f, 30.f, 0.f), FVector(Fine.X - Lat.X * 45.f, Fine.Y - Lat.Y * 45.f, Zp + 6.f), FVector(1.f)), nullptr, false, true);
		if (UStaticMesh* C = GolaMeshPH(TEXT("wicker_basket_02"))) { const FVector2D P = Mid + Dir * (Lung * 0.2f) + Lat * 40.f; Pezzo(C, FTransform(FRotator(0.f, 75.f, 0.f), FVector(P.X, P.Y, Zp + 6.f), FVector(1.f)), nullptr, false, true); }
		// le barche: due rovesciate in secca sulla riva, una ormeggiata di fianco al pontile (scafo di assi: un cubo lungo stretto e due fianchi)
		auto Barca = [&](FVector2D P, float YawB, float Z, bool bRovescia) {
			const FRotator Rb(0.f, YawB, bRovescia ? 180.f : 0.f); const FVector Fw = Rb.RotateVector(FVector(1, 0, 0)), Sd = Rb.RotateVector(FVector(0, 1, 0)); const FVector Cb(P.X, P.Y, Z);
			Pezzo(Cubo, FTransform(Rb, Cb, FVector(3.2f, 0.9f, 0.06f)), MAssi, true, true);   // fondo
			for (int32 s = -1; s <= 1; s += 2) Pezzo(Cubo, FTransform(FRotator(Rb.Pitch, YawB, Rb.Roll + s * 28.f), Cb + Sd * (s * 52.f) + FVector(0, 0, bRovescia ? -18.f : 18.f), FVector(3.3f, 0.06f, 0.42f)), MAssi, true, true);   // fianchi aperti a V
			Pezzo(Cubo, FTransform(Rb, Cb + Fw * 158.f + FVector(0, 0, bRovescia ? -16.f : 16.f), FVector(0.08f, 1.15f, 0.4f)), MAssi, false, true);   // poppa
			Pezzo(Cubo, FTransform(FRotator(0.f, YawB + 90.f, 0.f), Cb - Fw * 150.f + FVector(0, 0, bRovescia ? -18.f : 18.f), FVector(0.5f, 0.08f, 0.44f)), MAssi, false, true); };   // prua
		{ const float Ab = 1.5f * PI + 0.42f; const FVector2D P = GsgC + FVector2D(FMath::Cos(Ab), FMath::Sin(Ab)) * (GsgRiva(Ab) + 260.f); Barca(P, FMath::RadiansToDegrees(Ab) + 80.f, GolaTerrenoAltezza(P.X, P.Y) + 30.f, true); }
		{ const float Ab = 1.5f * PI - 0.5f; const FVector2D P = GsgC + FVector2D(FMath::Cos(Ab), FMath::Sin(Ab)) * (GsgRiva(Ab) + 300.f); Barca(P, FMath::RadiansToDegrees(Ab) + 100.f, GolaTerrenoAltezza(P.X, P.Y) + 30.f, true); }
		{ const FVector2D P = Mid + Dir * (-Lung * 0.25f) + Lat * 190.f; Barca(P, Yaw + 4.f, Zw + 6.f, false); }
	}
	UE_LOG(LogTemp, Log, TEXT("[Gola] stagno del Sale: %d pezzi, acqua a %.0f"), Pezzi, Zw);
}
