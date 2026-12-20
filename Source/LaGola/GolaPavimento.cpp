// RILIEVO DEI PIANI (14 nov) — Brendon: "è tutta roba piatta". Prima: pavimento a quota 0 ovunque, soffitto a 4,2 m ovunque.
// Ora ogni piano dall'11 in giù ha un CAMPO DI QUOTE continuo (dossi, conche, salite: fino a qualche metro, pendenze sempre percorribili)
// e un soffitto ad altezza variabile (strettoie basse e sale alte). TileToWorld (GolaGameMode.h) aggiunge la quota, così tutto ciò che il
// generatore appoggia su una casella (muri, oggetti, torce, mostri, arrivo del giocatore) segue il terreno senza cambiare il generatore.
// Il pavimento e il soffitto sono UNA mesh procedurale continua (niente giunture), il pavimento con collisione e navmesh.
#include "CoreMinimal.h"
#include "GolaGameMode.h"
#include "ProceduralMeshComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "AI/NavigationSystemBase.h"

static float GRilAmp = 0.f; static int32 GRilSeme = 0; static float GRilLimite = 0.f;

void GolaRilievoImposta(float Amp, int32 Seme, float MezzoLato) { GRilAmp = Amp; GRilSeme = Seme; GRilLimite = MezzoLato; }
float GolaRilievoAmpiezza() { return GRilAmp; }

// quota del terreno in un punto del mondo (0 fuori dai piani col rilievo: città, interni, Cripte)
float GolaRilievoQuota(float X, float Y)
{
	if (GRilAmp <= 0.f || FMath::Abs(X) > GRilLimite || FMath::Abs(Y) > GRilLimite) return 0.f;
	const FVector2D P(X + GRilSeme * 517.f, Y - GRilSeme * 293.f);
	const float Grande = 0.5f + 0.72f * FMath::PerlinNoise2D(P / 3100.f);                 // colline e conche larghe (lunghezza d'onda ~30 m)
	const float Medio = 0.22f * FMath::PerlinNoise2D(P / 1150.f + FVector2D(31.f, 7.f));   // dossi
	return GRilAmp * FMath::Pow(FMath::Clamp(Grande + Medio, 0.f, 1.f), 1.25f);
}

// (14 nov) COMPRESSIONE ED ESPANSIONE: l'altezza del soffitto dipende dalla distanza dal muro più vicino (in caselle):
// corridoi e bordi bassi (3,2 m), centro delle sale alto (fino a ~9 m nelle sale grandi). La griglia delle distanze la calcola il generatore.
static TArray<uint8> GRilDist; static int32 GRilN = 0; static float GRilTile = 260.f;
void GolaRilievoDistanze(const TArray<uint8>& Dist, int32 MapN, float Tile) { GRilDist = Dist; GRilN = MapN; GRilTile = Tile; }
static float GRilDistAt(float X, float Y)   // bilineare, in caselle
{
	if (GRilN <= 0 || GRilDist.Num() != GRilN * GRilN) return -1.f;
	const float fx = X / GRilTile + GRilN / 2, fy = Y / GRilTile + GRilN / 2; const int32 x0 = FMath::FloorToInt(fx), y0 = FMath::FloorToInt(fy);
	auto G = [&](int32 x, int32 y) { return (x < 0 || y < 0 || x >= GRilN || y >= GRilN) ? 0.f : (float)GRilDist[y * GRilN + x]; };
	const float ax = fx - x0, ay = fy - y0;
	return FMath::Lerp(FMath::Lerp(G(x0, y0), G(x0 + 1, y0), ax), FMath::Lerp(G(x0, y0 + 1), G(x0 + 1, y0 + 1), ax), ay);
}
// altezza del soffitto sopra il pavimento in quel punto: da strettoia (3,4 m) a sala alta (fino a ~8 m)
float GolaRilievoSoffitto(float X, float Y)
{
	if (GRilAmp <= 0.f || FMath::Abs(X) > GRilLimite || FMath::Abs(Y) > GRilLimite) return 465.f;
	const FVector2D P(X - GRilSeme * 211.f, Y + GRilSeme * 389.f);
	const float N = FMath::Clamp(0.5f + 0.8f * FMath::PerlinNoise2D(P / 2300.f), 0.f, 1.f);
	const float Dd = GRilDistAt(X, Y); if (Dd < 0.f) return 340.f + 460.f * N * N;
	const float Sala = FMath::SmoothStep(0.8f, 6.5f, Dd);   /* 0 = corridoio o bordo, 1 = centro di una sala grande */
	return 320.f + Sala * (260.f + 360.f * N) + 60.f * N;
}

static float GpH(float X, float Y, int32 S)
{
	const FVector2D P(X + S * 131.f, Y - S * 71.f);
	const float Lastre = FMath::PerlinNoise2D(P / 140.f) * 2.2f;                   // pietre sconnesse
	const float Crepe = FMath::Abs(FMath::PerlinNoise2D(P / 260.f + FVector2D(9.f, 3.f)));
	return GolaRilievoQuota(X, Y) + Lastre - (Crepe < 0.04f ? (0.04f - Crepe) * 60.f : 0.f);
}
static float GpS(float X, float Y, int32 S)   // quota assoluta del soffitto, con la roccia che pende
{
	const FVector2D P(X - S * 57.f, Y + S * 113.f);
	return GolaRilievoQuota(X, Y) + GolaRilievoSoffitto(X, Y) + FMath::PerlinNoise2D(P / 330.f) * 34.f + FMath::Abs(FMath::PerlinNoise2D(P / 120.f)) * -22.f;
}

void GolaPavimentoContinuo(UWorld* W, TArray<AActor*>& FloorActors, const TArray<FVector>& Centri, float Tile, UMaterialInterface* Mat, int32 Seme, UMaterialInterface* MatSoffitto)
{
	if (!W || Centri.Num() == 0) return;
	const int32 Sub = 3; const float Passo = Tile / Sub;
	AActor* A = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!A) return;
	USceneComponent* Rt = NewObject<USceneComponent>(A, TEXT("PavRoot")); A->SetRootComponent(Rt); Rt->RegisterComponent();
	const bool bRil = GRilAmp > 0.f;
	// (14 nov) a BLOCCHI di 12x12 caselle: con una mesh unica il navmesh dinamico rileggeva tutto il piano a ogni aggiornamento (gioco a 70 ms)
	const float LatoB = Tile * 12.f; TMap<FIntPoint, TArray<FVector>> Blocchi;
	for (const FVector& C : Centri) Blocchi.FindOrAdd(FIntPoint(FMath::FloorToInt(C.X / LatoB), FMath::FloorToInt(C.Y / LatoB))).Add(C);
	int32 NV = 0;
	for (const TPair<FIntPoint, TArray<FVector>>& Bl : Blocchi) {
		UProceduralMeshComponent* PM = NewObject<UProceduralMeshComponent>(A); PM->SetupAttachment(Rt);
		PM->bUseAsyncCooking = false; PM->SetCastShadow(false); PM->SetCanEverAffectNavigation(bRil);
		if (bRil) { PM->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); PM->SetCollisionObjectType(ECC_WorldStatic); PM->SetCollisionResponseToAllChannels(ECR_Block); }
		else PM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		for (int32 Sez = 0; Sez < (MatSoffitto ? 2 : 1); Sez++) {
			const bool bSoff = Sez == 1;
			TMap<FIntPoint, int32> Idx; TArray<FVector> V; TArray<int32> T; TArray<FVector> N; TArray<FVector2D> UV; TArray<FLinearColor> Cl; TArray<FProcMeshTangent> Tg;
			auto Alt = [&](float X, float Y) { return bSoff ? GpS(X, Y, Seme) : GpH(X, Y, Seme); };
			auto Vert = [&](int32 gx, int32 gy) -> int32 {
				const FIntPoint K(gx, gy); if (const int32* F = Idx.Find(K)) return *F;
				const float X = (gx + 0.5f) * Passo, Y = (gy + 0.5f) * Passo; const float E = 25.f;   /* i bordi delle caselle cadono a meta passo */
				FVector Nn = FVector(Alt(X - E, Y) - Alt(X + E, Y), Alt(X, Y - E) - Alt(X, Y + E), 2.f * E).GetSafeNormal(); if (bSoff) Nn = -Nn;
				const int32 I = V.Add(FVector(X, Y, Alt(X, Y))); N.Add(Nn); UV.Add(FVector2D(X, Y) / 300.f); Cl.Add(FLinearColor::White); Tg.Add(FProcMeshTangent(1, 0, 0));
				Idx.Add(K, I); return I; };
			for (const FVector& C : Bl.Value) {
				const int32 gx0 = FMath::RoundToInt((C.X - Tile * 0.5f) / Passo - 0.5f), gy0 = FMath::RoundToInt((C.Y - Tile * 0.5f) / Passo - 0.5f);
				for (int32 j = 0; j < Sub; j++) for (int32 i = 0; i < Sub; i++) {
					const int32 a = Vert(gx0 + i, gy0 + j), b = Vert(gx0 + i + 1, gy0 + j), c = Vert(gx0 + i, gy0 + j + 1), d = Vert(gx0 + i + 1, gy0 + j + 1);
					if (bSoff) T.Append({ a, b, c, b, d, c }); else T.Append({ a, c, b, b, c, d }); } }
			PM->CreateMeshSection_LinearColor(Sez, V, T, N, UV, Cl, Tg, !bSoff && bRil);
			if (UMaterialInterface* Mm = bSoff ? MatSoffitto : Mat) PM->SetMaterial(Sez, Mm);
			NV += V.Num();
		}
		PM->RegisterComponent(); if (bRil) FNavigationSystem::UpdateComponentData(*PM);
	}
	FloorActors.Add(A);
	UE_LOG(LogTemp, Log, TEXT("[Gola] pavimento%s continuo: %d caselle in %d blocchi, %d vertici, rilievo fino a %.0f cm"), MatSoffitto ? TEXT(" e soffitto") : TEXT(""), Centri.Num(), Blocchi.Num(), NV, GRilAmp);
}

// (25 nov) LA ROCCIA PIENA: con 7 stanze per piano, fuori dai muri restava una piana nera e le pareti sembravano quinte di cartone. Ora tutto cio che non e
// stanza e un altopiano di roccia che parte dalla cima dei muri e sale: le stanze sono scavate nella pietra. Una mesh senza collisione, a blocchi.
void GolaRocciaPiena(UWorld* W, TArray<AActor*>& FloorActors, const TArray<uint8>& Map, const TArray<uint8>& Vuoto, int32 MapN, float Tile, UMaterialInterface* Mat, int32 Seme, float AltMuro)
{
	if (!W || MapN < 8 || Map.Num() != MapN * MapN || !Mat) return;
	TArray<int32> Dist; Dist.Init(-1, MapN * MapN); TArray<int32> Q; Q.Reserve(MapN * MapN);
	for (int32 i = 0; i < Map.Num(); i++) if (Map[i] || (Vuoto.IsValidIndex(i) && Vuoto[i])) { Dist[i] = 0; Q.Add(i); }
	for (int32 k = 0; k < Q.Num(); k++) { const int32 x = Q[k] % MapN, y = Q[k] / MapN; for (int32 dy = -1; dy <= 1; dy++) for (int32 dx = -1; dx <= 1; dx++) { const int32 u = x + dx, v = y + dy; if (u < 0 || v < 0 || u >= MapN || v >= MapN || Dist[v * MapN + u] >= 0) continue; Dist[v * MapN + u] = Dist[Q[k]] + 1; Q.Add(v * MapN + u); } }
	auto Pieno = [&](int32 x, int32 y) { return x < 0 || y < 0 || x >= MapN || y >= MapN || Dist[y * MapN + x] > 0; };
	auto Mondo = [&](int32 x, int32 y) { return FVector2D((x - MapN / 2 - 0.5f) * Tile, (y - MapN / 2 - 0.5f) * Tile); };   /* angolo in alto a sinistra della casella */
	auto Quota = [&](int32 x, int32 y) {   /* vertice = angolo tra quattro caselle: la distanza piu piccola delle quattro */
		int32 D = 99; for (int32 b = -1; b <= 0; b++) for (int32 a = -1; a <= 0; a++) { const int32 u = x + a, v = y + b; D = FMath::Min(D, (u < 0 || v < 0 || u >= MapN || v >= MapN) ? 99 : Dist[v * MapN + u]); }
		const FVector2D P = Mondo(x, y); const float Muro = AltMuro > 0.f ? AltMuro : GolaRilievoSoffitto(P.X, P.Y) + 175.f; const float B = GolaRilievoQuota(P.X, P.Y) + Muro;
		if (D <= 0) return B; const FVector2D Pn(P.X + Seme * 91.f, P.Y - Seme * 47.f);
		const float Sali = FMath::Min(D, 14) * 95.f; const float N = FMath::PerlinNoise2D(Pn / 1500.f) * 420.f + FMath::PerlinNoise2D(Pn / 520.f) * 190.f + FMath::Abs(FMath::PerlinNoise2D(Pn / 260.f)) * -120.f;
		return B + Sali + N * FMath::Clamp(D / 4.f, 0.15f, 1.f); };
	AActor* A = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!A) return; FloorActors.Add(A);
	USceneComponent* Rt = NewObject<USceneComponent>(A, TEXT("RocciaRoot")); A->SetRootComponent(Rt); Rt->RegisterComponent();
	const int32 Bl = 26; int32 Nq = 0;
	// GolaRocciaPiena viene chiamata solo sui piani a cielo aperto.
	const AGolaGameMode* MzPiano = W->GetAuthGameMode<AGolaGameMode>();
	const bool bMzCripte = MzPiano && MzPiano->CurrentFloor >= 1 && MzPiano->CurrentFloor <= 10;
	int32 MzFianchi = 0;
	for (int32 by = 0; by < MapN; by += Bl) for (int32 bx = 0; bx < MapN; bx += Bl) {
		TArray<FVector> V, Nr; TArray<int32> T; TArray<FVector2D> Uv; TArray<FLinearColor> Cc; TArray<FProcMeshTangent> Tg; TMap<int32, int32> Ix;
		auto Vert = [&](int32 x, int32 y) { const int32 K = y * (MapN + 1) + x; if (const int32* F = Ix.Find(K)) return *F; const FVector2D P = Mondo(x, y); const float H = Quota(x, y);
			const FVector Nv = FVector(Quota(x - 1, y) - Quota(x + 1, y), Quota(x, y - 1) - Quota(x, y + 1), 2.f * Tile).GetSafeNormal(); Ix.Add(K, V.Num()); V.Add(FVector(P.X, P.Y, H)); Nr.Add(Nv); Uv.Add(P / 300.f); Tg.Add(FProcMeshTangent(1, 0, 0)); return V.Num() - 1; };
		for (int32 y = by; y < FMath::Min(by + Bl, MapN); y++) for (int32 x = bx; x < FMath::Min(bx + Bl, MapN); x++) { if (!Pieno(x, y)) continue;
			const int32 a = Vert(x, y), b = Vert(x + 1, y), c = Vert(x, y + 1), d = Vert(x + 1, y + 1); T.Append({ a, c, b, b, c, d }); Nq++;
			// Il dorso da solo lascia vedere il cielo sotto la roccia. La prima
			// fascia (Dist 1) contiene i muri modulari e la nicchia della scala.
			// Rivestire solo il confine 2 -> 1, dentro la roccia, senza toccare
			// aperture, affacci, collisioni o le caselle della mappa.
			if (!bMzCripte || Dist[y * MapN + x] != 2) continue;
			auto MzFianco = [&](int32 MzX, int32 MzY, int32 MzDa, int32 MzA)
			{
				if (MzX < 0 || MzY < 0 || MzX >= MapN || MzY >= MapN ||
					Dist[MzY * MapN + MzX] != 1) return;
				// Copie per valore prima di accrescere V. I bordi superiori coincidono
				// con la superficie anche fra due blocchi procedurali diversi.
				const FVector MzP = V[MzDa], MzQ = V[MzA];
				const FVector MzU = (MzQ - MzP).GetSafeNormal2D();
				const FVector MzNormale(-MzU.Y, MzU.X, 0.);
				const int32 MzBase = V.Num();
				for (int32 MzK = 0; MzK < 4; ++MzK)
				{
					FVector MzVertice = (MzK % 2 == 0) ? MzP : MzQ;
					if (MzK >= 2) MzVertice.Z = -6000.; // fondo degli affacci
					V.Add(MzVertice);
					Nr.Add(MzNormale);
					Uv.Add(FVector2D(FVector::DotProduct(MzVertice, MzU), -MzVertice.Z) / 300.);
					Tg.Add(FProcMeshTangent(MzU, false));
				}
				T.Append({ MzBase, MzBase + 2, MzBase + 1, MzBase + 1, MzBase + 2, MzBase + 3 });
				++MzFianchi;
			};
			MzFianco(x - 1, y, a, c);
			MzFianco(x + 1, y, d, b);
			MzFianco(x, y - 1, b, a);
			MzFianco(x, y + 1, c, d);
		}
		if (T.Num() == 0) continue;
		UProceduralMeshComponent* PM = NewObject<UProceduralMeshComponent>(A); PM->SetupAttachment(Rt); PM->bUseAsyncCooking = false; PM->SetCollisionEnabled(ECollisionEnabled::NoCollision); PM->SetCanEverAffectNavigation(false); PM->SetCastShadow(false); PM->RegisterComponent();
		PM->CreateMeshSection_LinearColor(0, V, T, Nr, Uv, Cc, Tg, false); PM->SetMaterial(0, Mat); }
	if (bMzCripte)
		UE_LOG(LogTemp, Log, TEXT("[CRIPTE09] piano=%d fianchi=%d arretramento_cm=%.0f"), MzPiano->CurrentFloor, MzFianchi, Tile);
	UE_LOG(LogTemp, Log, TEXT("[Gola] roccia piena: %d caselle"), Nq);
}
