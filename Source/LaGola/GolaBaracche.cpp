// (22 nov) I BASSIFONDI SULL'ORLO — Brendon: "i bassifondi attorno alla Gola" (Soglia a imbuto: più ti avvicini al pozzo, più sei povero).
// Una corona di baracche tra l'orlo e la Via dell'Orlo, stretta e disordinata:
//  - baracche di assi verticali messe una per una (con fessure, assi storte, una porta, una finestrella con lo scuro), tetto a una falda di assi;
//  - il terreno a imbuto scende verso il pozzo: le baracche restano DRITTE su un tavolato con le palafitte dove il suolo cala;
//  - alcune sporgono oltre l'orlo, su pali piantati nella parete della Gola;
//  - corde col bucato tra una baracca e l'altra, lanterne, botti e casse davanti alle porte.
// Lasciano liberi le strade radiali, il molo dei Discensori (sud), la balza delle corde (ovest), le piattaforme e gli argani sull'orlo, le case già costruite.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"

UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
float GolaTerrenoAltezza(float X, float Y);   // GolaTerreno.cpp
bool GolaCasaLibera(const FVector& P, float Yaw, float Larg, float Prof, float Margine);   // GolaCasaProc.cpp

namespace {
const FVector2D GbC(0.f, 10500.f); const float GbRG = 6000.f;
bool GbVietato(float ADeg, float R)
{
	auto Vicino = [&](float A0, float Metri) { return FMath::Abs(FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(ADeg, A0))) * R < Metri; };
	for (float A : { 0.f, 90.f, 180.f, 270.f, 45.f, 135.f, 225.f, 315.f }) if (Vicino(A + 55.f * FMath::Loge(FMath::Max(R, GbRG) / GbRG), 1100.f)) return true;   /* le strade a spirale (GolaBorgo) */
	if (Vicino(270.f, 1500.f) || Vicino(180.f, 1700.f)) return true;                            // molo dei Discensori, balza delle corde
	for (float A : { 30.f, 150.f, 210.f, 330.f }) if (Vicino(A, 700.f)) return true;           // argani sull'orlo
	for (int32 k = 0; k < 8; k++) if (Vicino(22.5f + k * 45.f, 650.f)) return true;           // piattaforme panoramiche
	return false;
}
}

void GolaBaraccheCostruisci(UWorld* W, TArray<AActor*>& FA)
{
	if (!W) return;
	static UStaticMesh* Cubo = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	static UStaticMesh* Cil = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (!Cubo || !Cil) return;
	UObject* Outer = W->GetWorldSettings();
	AActor* Host = W->SpawnActor<AActor>(FVector(GbC.X, GbC.Y, 0.f), FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("BaraccheRoot")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); Host->Tags.Add(TEXT("GolaNoTerreno")); FA.Add(Host);
	auto Gruppo = [&](UStaticMesh* M, UMaterialInterface* Mat, bool bCol, float Cull) { UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); C->SetStaticMesh(M); C->SetupAttachment(Rt);
		if (Mat) C->SetMaterial(0, Mat); C->SetCollisionEnabled(bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(bCol); C->SetCastShadow(true); C->SetCullDistances(0, Cull); C->RegisterComponent(); return C; };
	// tre legni diversi (grigio slavato, bruno, quasi nero) per non avere baracche tutte uguali
	UHierarchicalInstancedStaticMeshComponent* GLegno[3] = {
		Gruppo(Cubo, GcmPBR(Outer, TEXT("raw_plank_wall"), 180.f, FLinearColor(0.62f, 0.58f, 0.52f)), false, 14000.f),
		Gruppo(Cubo, GcmPBR(Outer, TEXT("weathered_peeling_timber"), 180.f, FLinearColor(0.55f, 0.46f, 0.37f)), false, 14000.f),
		Gruppo(Cubo, GcmPBR(Outer, TEXT("old_planks_02"), 180.f, FLinearColor(0.38f, 0.33f, 0.29f)), false, 14000.f) };
	UHierarchicalInstancedStaticMeshComponent* GTetto = Gruppo(Cubo, GcmPBR(Outer, TEXT("roof_planks"), 220.f, FLinearColor(0.5f, 0.46f, 0.4f)), false, 16000.f);
	UHierarchicalInstancedStaticMeshComponent* GPali = Gruppo(Cil, GcmPBR(Outer, TEXT("medieval_wood"), 140.f, FLinearColor(0.42f, 0.36f, 0.3f)), true, 14000.f);
	UHierarchicalInstancedStaticMeshComponent* GTrave = Gruppo(Cubo, GcmPBR(Outer, TEXT("medieval_wood"), 140.f, FLinearColor(0.42f, 0.36f, 0.3f)), true, 14000.f);
	UHierarchicalInstancedStaticMeshComponent* GBuio = Gruppo(Cubo, GcmPBR(Outer, TEXT("old_planks_02"), 200.f, FLinearColor(0.025f, 0.022f, 0.02f)), true, 14000.f);   // il fondo scuro dietro le assi (dalle fessure si vede buio, non il cielo); fa da collisione
	UHierarchicalInstancedStaticMeshComponent* GPanni[3] = {
		Gruppo(Cubo, GcmPBR(Outer, TEXT("damaged_plaster"), 90.f, FLinearColor(0.75f, 0.72f, 0.64f)), false, 7000.f),
		Gruppo(Cubo, GcmPBR(Outer, TEXT("damaged_plaster"), 90.f, FLinearColor(0.42f, 0.12f, 0.08f)), false, 7000.f),
		Gruppo(Cubo, GcmPBR(Outer, TEXT("damaged_plaster"), 90.f, FLinearColor(0.2f, 0.25f, 0.32f)), false, 7000.f) };
	UHierarchicalInstancedStaticMeshComponent* GCorda = Gruppo(Cil, GcmPBR(Outer, TEXT("reed_roof_04"), 40.f, FLinearColor(0.7f, 0.6f, 0.45f)), false, 7000.f);
	auto Asta = [&](UHierarchicalInstancedStaticMeshComponent* G, FVector A, FVector B, float Diam) { const FVector D = B - A; const float L = D.Size(); if (L < 1.f) return;
		G->AddInstance(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, D / L), (A + B) * 0.5f, FVector(Diam / 100.f, Diam / 100.f, L / 100.f)), true); };
	FRandomStream R(6661); int32 Fatte = 0, Sbalzo = 0; TArray<FVector> Porte; TArray<FVector> Gronde;
	TArray<UStaticMesh*> Arredi; for (const TCHAR* Id : { TEXT("Barrel_01"), TEXT("barrel_03"), TEXT("wooden_crate_01"), TEXT("wooden_crate_02"), TEXT("wooden_bucket_01"), TEXT("wicker_basket_01") }) if (UStaticMesh* M = GolaMeshPH(Id)) Arredi.Add(M);
	TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> GArr;
	for (int32 t = 0; t < 900 && Fatte < 70; t++) {
		const float ADeg = R.FRandRange(0.f, 360.f);
		const bool bOrlo = R.FRand() < 0.22f;   // sporge sull'orlo, sulle palafitte nella parete
		const float Rr = bOrlo ? R.FRandRange(GbRG - 200.f, GbRG + 150.f) : R.FRandRange(GbRG + 550.f, GbRG + 2300.f);
		if (GbVietato(ADeg, Rr)) continue;
		const float Ar = FMath::DegreesToRadians(ADeg); const FVector2D Dir(FMath::Cos(Ar), FMath::Sin(Ar));
		const FVector2D C2 = GbC + Dir * Rr; const float Larg = R.FRandRange(320.f, 520.f), Prof = R.FRandRange(280.f, 400.f), Alt = R.FRandRange(230.f, 290.f);
		const float Yaw = ADeg + 180.f + R.FRandRange(-12.f, 12.f);   // la porta guarda il pozzo
		const FVector P(C2.X, C2.Y, 0.f);
		if (!GolaCasaLibera(P, Yaw, Prof, Larg, 120.f)) continue;
		// le baracche non si toccano tra loro (se ne tiene traccia nella stessa lista delle case)
		extern void GolaCasaOccupa(const FVector&, float, float, float);
		// quote: il tavolato sta sopra il punto più alto dell'impronta
		const FRotator Ro(0.f, Yaw, 0.f); const FVector Fx = Ro.RotateVector(FVector(1, 0, 0)), Fy = Ro.RotateVector(FVector(0, 1, 0));
		float Zmax = -1e9f, Zmin = 1e9f; for (int32 c = 0; c < 9; c++) { const FVector Q = P + Fx * ((c % 3 - 1) * Prof * 0.5f) + Fy * ((c / 3 - 1) * Larg * 0.5f); const float Rq = FVector2D::Distance(FVector2D(Q), GbC);
			const float H = Rq < GbRG ? -1e9f : GolaTerrenoAltezza(Q.X, Q.Y); Zmax = FMath::Max(Zmax, H); Zmin = FMath::Min(Zmin, Rq < GbRG ? -400.f : H); }
		if (Zmax < -1e8f) continue;
		if (!bOrlo && Zmax - Zmin > 260.f) continue;   // troppo ripido anche per le palafitte
		GolaCasaOccupa(P, Yaw, Prof, Larg);
		const float Zb = Zmax + 20.f; UHierarchicalInstancedStaticMeshComponent* GL = GLegno[R.RandRange(0, 2)];
		auto Loc = [&](float X, float Y, float Z) { return P + Fx * X + Fy * Y + FVector(0.f, 0.f, Z); };
		auto Pezzo = [&](UHierarchicalInstancedStaticMeshComponent* G, float X, float Y, float Z, FVector Cm, FRotator Extra = FRotator::ZeroRotator) { G->AddInstance(FTransform((Ro.Quaternion() * Extra.Quaternion()).Rotator(), Loc(X, Y, Z), Cm / 100.f), true); };
		// tavolato e palafitte (pali dove il suolo è più basso di 25 cm; sull'orlo scendono di 4 m nella parete)
		Pezzo(GTrave, 0.f, 0.f, Zb - 8.f, FVector(Prof + 20.f, Larg + 20.f, 14.f));
		for (int32 c = 0; c < 9; c++) { const float X = (c % 3 - 1) * (Prof * 0.5f), Y = (c / 3 - 1) * (Larg * 0.5f); const FVector Q = Loc(X, Y, 0.f); const float Rq = FVector2D::Distance(FVector2D(Q), GbC);
			const float Hs = Rq < GbRG + 30.f ? Zb - 420.f : GolaTerrenoAltezza(Q.X, Q.Y) - 25.f; if (Zb - Hs > 40.f) Asta(GPali, FVector(Q.X, Q.Y, Hs), FVector(Q.X, Q.Y, Zb - 10.f), R.FRandRange(14.f, 20.f)); }
		// pareti di assi verticali (22 cm, con fessure): fronte (+X) con la porta, retro, due fianchi (uno con la finestrella)
		const float Assa = 22.f;
		auto Parete = [&](float X0, float Y0, float X1, float Y1, float H0, float H1, int32 Buco) {   // Buco: 0 nessuno, 1 porta, 2 finestra
			const FVector2D A(X0, Y0), B(X1, Y1); const float L = FVector2D::Distance(A, B); const int32 N = FMath::Max(1, FMath::FloorToInt(L / (Assa + 1.5f)));
			const float Yw = FMath::RadiansToDegrees(FMath::Atan2(Y1 - Y0, X1 - X0));
			// il fondo scuro, appena dentro
			const FVector2D In = FVector2D(-(Y1 - Y0), X1 - X0).GetSafeNormal() * 4.f; const FVector2D M = (A + B) * 0.5f + In;
			Pezzo(GBuio, M.X, M.Y, Zb + (H0 + H1) * 0.25f, FVector(L, 2.f, (H0 + H1) * 0.5f), FRotator(0.f, Yw, 0.f));
			for (int32 i = 0; i < N; i++) { const float Tt = (i + 0.5f) / N; if (R.FRand() < 0.03f) continue;   // un'asse mancante
				const FVector2D Q = FMath::Lerp(A, B, Tt); const float H = FMath::Lerp(H0, H1, Tt) + R.FRandRange(-6.f, 4.f); const float Off = R.FRandRange(-1.5f, 1.5f);
				const FRotator Ex(R.FRandRange(-1.2f, 1.2f), Yw, R.FRandRange(-1.f, 1.f));
				const bool bInBuco = Buco > 0 && FMath::Abs(Tt - 0.5f) * L < (Buco == 1 ? 48.f : 32.f);
				if (!bInBuco) { Pezzo(GL, Q.X - In.X * 0.4f * Off, Q.Y - In.Y * 0.4f * Off, Zb + H * 0.5f, FVector(Assa, 3.f, H), Ex); continue; }
				if (Buco == 1) Pezzo(GL, Q.X, Q.Y, Zb + 195.f + (H - 195.f) * 0.5f, FVector(Assa, 3.f, FMath::Max(H - 195.f, 5.f)), Ex);   // sopra la porta
				else { Pezzo(GL, Q.X, Q.Y, Zb + 55.f, FVector(Assa, 3.f, 110.f), Ex); Pezzo(GL, Q.X, Q.Y, Zb + 165.f + (H - 165.f) * 0.5f, FVector(Assa, 3.f, FMath::Max(H - 165.f, 5.f)), Ex); } }
			if (Buco == 1) { const FVector2D Q = (A + B) * 0.5f; Pezzo(GL, Q.X - In.X * 2.f, Q.Y - In.Y * 2.f, Zb + 196.f, FVector(110.f, 6.f, 8.f), FRotator(0.f, Yw, 0.f));   // architrave
				const FVector2D Qp = Q + FVector2D(B - A).GetSafeNormal() * 46.f - In * 9.f; Pezzo(GL, Qp.X, Qp.Y, Zb + 96.f, FVector(4.f, 88.f, 190.f), FRotator(0.f, Yw + 90.f - 62.f, 0.f)); }   // l'uscio socchiuso
			if (Buco == 2) { const FVector2D Q = (A + B) * 0.5f - In * 3.f; Pezzo(GL, Q.X, Q.Y, Zb + 110.f, FVector(76.f, 6.f, 6.f), FRotator(0.f, Yw, 0.f)); Pezzo(GL, Q.X, Q.Y, Zb + 166.f, FVector(76.f, 6.f, 6.f), FRotator(0.f, Yw, 0.f));
				const FVector2D Qs = Q + FVector2D(B - A).GetSafeNormal() * 66.f - In * 6.f; Pezzo(GL, Qs.X, Qs.Y, Zb + 138.f, FVector(62.f, 3.f, 58.f), FRotator(0.f, Yw + 35.f, 0.f)); } };   // lo scuro aperto
		const float Hf = Alt, Hr = Alt - 55.f, hx = Prof * 0.5f, hy = Larg * 0.5f;   // la falda scende verso il retro
		Parete(hx, -hy, hx, hy, Hf, Hf, 1);
		Parete(-hx, hy, -hx, -hy, Hr, Hr, 0);
		Parete(-hx, -hy, hx, -hy, Hr, Hf, R.FRand() < 0.6f ? 2 : 0);
		Parete(hx, hy, -hx, hy, Hf, Hr, 0);
		for (int32 c = 0; c < 4; c++) { const float X = (c & 1) ? hx : -hx, Y = (c & 2) ? hy : -hy; Pezzo(GTrave, X, Y, Zb + ((c & 1) ? Hf : Hr) * 0.5f, FVector(11.f, 11.f, (c & 1) ? Hf : Hr)); }
		// tetto: assi lungo la falda, sporgenti, qualcuna rattoppata; due travetti sotto
		{ const float Pend = FMath::RadiansToDegrees(FMath::Atan2(Hf - Hr, Prof)); const float Lf = FMath::Sqrt(FMath::Square(Prof + 70.f) + FMath::Square(Hf - Hr));
		  for (float Y = -hy - 25.f; Y <= hy + 25.f; Y += 27.f) Pezzo(GTetto, 0.f, Y + R.FRandRange(-2.f, 2.f), Zb + (Hf + Hr) * 0.5f + 6.f + R.FRandRange(-1.f, 1.f), FVector(Lf, 26.f, 3.f), FRotator(-Pend + R.FRandRange(-1.f, 1.f), 0.f, R.FRandRange(-1.5f, 1.5f)));
		  for (int32 s = -1; s <= 1; s += 2) Pezzo(GTrave, 0.f, s * (hy - 30.f), Zb + (Hf + Hr) * 0.5f - 4.f, FVector(Lf, 9.f, 9.f), FRotator(-Pend, 0.f, 0.f)); }
		// una tettoia di tela sopra metà delle porte, una cassa o un barile davanti
		if (R.FRand() < 0.5f) Pezzo(GPanni[R.RandRange(0, 2)], hx + 55.f, 0.f, Zb + Hf - 25.f, FVector(110.f, 170.f, 2.f), FRotator(-18.f, 0.f, 0.f));
		if (Arredi.Num()) for (int32 a = 0, Na = R.RandRange(0, 2); a < Na; a++) { UStaticMesh* M = Arredi[R.RandRange(0, Arredi.Num() - 1)];
			UHierarchicalInstancedStaticMeshComponent*& G = GArr.FindOrAdd(M); if (!G) G = Gruppo(M, nullptr, true, 6000.f);
			const FVector Q = Loc(hx + R.FRandRange(40.f, 90.f), (a == 0 ? -1.f : 1.f) * R.FRandRange(80.f, hy), 0.f); const float Zq = FVector2D::Distance(FVector2D(Q), GbC) < GbRG + 60.f ? Zb : FMath::Max(GolaTerrenoAltezza(Q.X, Q.Y), Zb - 30.f);
			G->AddInstance(FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(Q.X, Q.Y, Zq)), true); }
		Porte.Add(Loc(hx + 40.f, 0.f, Zb)); Gronde.Add(Loc(hx, (R.FRand() < 0.5f ? -hy : hy), Zb + Hf - 15.f));
		Fatte++; if (bOrlo) Sbalzo++;
	}
	// corde del bucato tra gronde vicine (3-9 m), con i panni appesi
	int32 Corde = 0;
	for (int32 i = 0; i < Gronde.Num(); i++) for (int32 j = i + 1; j < Gronde.Num(); j++) { const float D = FVector::Dist(Gronde[i], Gronde[j]); if (D < 300.f || D > 900.f || R.FRand() > 0.45f) continue;
		const FVector A = Gronde[i], B = Gronde[j]; const FVector Mid = (A + B) * 0.5f - FVector(0.f, 0.f, 35.f);
		Asta(GCorda, A, Mid, 1.6f); Asta(GCorda, Mid, B, 1.6f);
		const FVector Dir = (B - A).GetSafeNormal(); const float Yw = Dir.Rotation().Yaw;
		for (float t = 0.15f; t < 0.85f; t += R.FRandRange(0.09f, 0.16f)) { const float Sag = 35.f * (1.f - FMath::Square(2.f * t - 1.f)); const FVector Q = FMath::Lerp(A, B, t) - FVector(0.f, 0.f, Sag);
			const float Hp = R.FRandRange(45.f, 95.f), Lp = R.FRandRange(35.f, 70.f);
			GPanni[R.RandRange(0, 2)]->AddInstance(FTransform(FRotator(R.FRandRange(-4.f, 4.f), Yw, R.FRandRange(-6.f, 6.f)), Q - FVector(0.f, 0.f, Hp * 0.5f), FVector(Lp / 100.f, 0.012f, Hp / 100.f)), true); }
		if (++Corde > 40) break; }
	UE_LOG(LogTemp, Log, TEXT("[Gola] bassifondi sull'orlo: %d baracche (%d a sbalzo), %d corde del bucato"), Fatte, Sbalzo, Corde);
}
