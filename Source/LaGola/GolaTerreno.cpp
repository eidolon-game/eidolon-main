// TERRENO NATURALE DI SOGLIA (13 nov) — Brendon: "quale mondo è perfettamente piatto?"
// Prima il suolo della città e della campagna erano grandi cubi piatti. Qui si costruisce una mesh di terreno con rilievi a più scale
// (rumore di Perlin frattale): appena ondulato dentro le mura, colline dolci in campagna, un orlo rialzato e irregolare attorno alla Gola.
// Poi tutto ciò che era appoggiato a z ~ 0 (case, alberi, lampioni, istanze di vegetazione) viene alzato/abbassato sull'altezza del terreno.
// Uso (dichiarazione locale, nessun .h): void GolaTerrenoApplica(UWorld* W, TArray<AActor*>& FloorActors, UStaticMesh* Cubo);
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "Engine/World.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "StaticMeshResources.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "AI/NavigationSystemBase.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"

static const FVector2D GtCentro(0.f, 10500.f);   // la Gola (BGola in GolaBorgo.cpp)
static const float GtRGola = 6000.f, GtRMura = 19500.f, GtROut = 41000.f, GtRBuco = 6000.f - 150.f;

static float GtFbm(const FVector2D& P, float Scala, int32 Ott)
{
	float A = 0.f, Amp = 1.f, Som = 0.f; FVector2D Q = P / Scala;
	for (int32 i = 0; i < Ott; i++) { A += FMath::PerlinNoise2D(Q) * Amp; Som += Amp; Amp *= 0.5f; Q = Q * 2.03f + FVector2D(17.3f, -9.1f); }
	return A / FMath::Max(Som, 0.001f);
}

// (14 nov, riferimenti di Brendon) SOGLIA È UNA CONCA: dall'orlo della Gola il terreno sale a TERRAZZE fino alle mura (+18 m), poi una
// fascia dolce per campi e fattorie, poi una CORONA DI MONTAGNE che chiude l'orizzonte (fino a ~90 m), e oltre scende verso il mare.
static float GtAltezzaGrezza(float X, float Y)
{
	const FVector2D P(X, Y); const float R = FVector2D::Distance(P, GtCentro);
	if (R > GtROut + 2000.f) return 0.f;                                                     // interni e altri luoghi lontani: piatti
	float H = GtFbm(P, 2600.f, 3) * 26.f;                                                     // ondulazione minuta ovunque
	// terrazze dentro le mura: 5 ripiani larghi, raccordati da rampe dolci (~18 gradi)
	{ const float Rn = R + GtFbm(P + FVector2D(-3100.f, 777.f), 3400.f, 2) * 900.f; /* (21 nov) terrazze non più cerchi perfetti (da sopra sembravano gradinate di uno stadio) */ const float t = FMath::Clamp((Rn - (GtRGola + 900.f)) / (GtRMura - GtRGola - 900.f), 0.f, 1.f) * 5.f; const float Fr = FMath::Frac(t);
	  const float Rip = FMath::FloorToFloat(t) + FMath::Lerp(FMath::SmoothStep(0.62f, 1.f, Fr), Fr, 0.25f); H += Rip / 5.f * 2600.f; }   /* (22 nov, IMBUTO) gradoni più netti e un dislivello maggiore (26 m): i ripiani restano piani per le case dritte */
	// (22 nov) SOGLIA A IMBUTO (Brendon: "come se la Gola stesse risucchiando tutto"): solo il terreno scende, gli edifici restano dritti.
	//  - vicino all orlo il terreno precipita (vortice): 6 m di caduta negli ultimi 22 m prima del pozzo;
	//  - un'ondulazione a spirale logaritmica alta ~1,2 m che si stringe verso il centro, come acqua che gira nello scarico.
	{ const float Ang = FMath::Atan2(P.Y - GtCentro.Y, P.X - GtCentro.X);
	  const float Dentro = FMath::Clamp((R - GtRGola) / (GtRMura - GtRGola), 0.f, 1.f);
	  const float Spirale = FMath::Sin(4.f * Ang + 7.f * FMath::Loge(FMath::Max(R, GtRGola) / GtRGola));
	  H += Spirale * 120.f * FMath::SmoothStep(0.f, 0.12f, Dentro) * (1.f - FMath::SmoothStep(0.75f, 1.f, Dentro));
	  H += FMath::SmoothStep(GtRGola, GtRGola + 2200.f, R) * 600.f; }   /* l orlo resta a quota zero (pozzo e massi sono a quota fissa): sale tutto il resto, ripido subito dopo l orlo */
	// fuori le mura: campi in lieve salita, poi le montagne
	const float Fu = R - GtRMura;
	if (Fu > 0.f) {
		H += FMath::SmoothStep(0.f, 7000.f, Fu) * 500.f;
		const float Cresta = FMath::SmoothStep(6500.f, 15500.f, Fu) * (1.f - 0.85f * FMath::SmoothStep(16500.f, 21500.f, Fu));
		H += Cresta * (6200.f + GtFbm(P + FVector2D(5000.f, 0.f), 5200.f, 4) * 5200.f + FMath::Abs(GtFbm(P, 1700.f, 2)) * 1400.f); }
	const float Orlo = 1.f - FMath::SmoothStep(0.f, 1100.f, FMath::Abs(R - (GtRGola + 700.f)));
	H += Orlo * (22.f + GtFbm(P, 800.f, 2) * 18.f);                                           // l'orlo della Gola un po' rialzato, irregolare
	return H;
}
// (19 nov) RIPIANO DELLA PIAZZA E DELLA CHIESA: la mesh della chiesa (origine a 0,-1900) si allunga di 3-20 m verso nord fin sopra la piazza, con il
// pavimento in un pezzo solo. Alzata con l'altezza del suo punto d'origine (più a monte delle terrazze) il pavimento galleggiava a 7 m sopra il falò e la
// folla (3,6 m): da sotto era un soffitto nero bucato. Qui la piazza e l'impronta della chiesa stanno su un ripiano piatto a quota unica: chiesa, falò,
// lampioni e folla usano questa funzione, quindi stanno tutti alla stessa quota (il pavimento della chiesa resta 17 cm sotto il terreno).
// Ora la chiesa è girata di 180° (GolaGameMode, House): il corpo sta a sud della piazza; il ripiano copre piazza e chiesa (centro 0,-2000, piatto per 21 m).
float GolaTerrenoAltezza(float X, float Y)
{
	static const FVector2D GtRip(0.f, -2000.f); static const float GtRipH = GtAltezzaGrezza(0.f, -2000.f);
	const float D = FVector2D::Distance(FVector2D(X, Y), GtRip);
	const float A = 1.f - FMath::SmoothStep(2150.f, 3500.f, D);
	const float H = GtAltezzaGrezza(X, Y);
	extern float GolaStagnoQuota(float, float, float, float); static const float GtStagnoH = GtAltezzaGrezza(-11879.4f, -1379.4f);   /* (22 nov) la conca dello stagno (GolaStagno.cpp) */
	return GolaStagnoQuota(X, Y, A > 0.f ? FMath::Lerp(H, GtRipH, A) : H, GtStagnoH);
}

static FVector GtNormale(float X, float Y)
{
	const float E = 60.f; const float Hx = GolaTerrenoAltezza(X + E, Y) - GolaTerrenoAltezza(X - E, Y), Hy = GolaTerrenoAltezza(X, Y + E) - GolaTerrenoAltezza(X, Y - E);
	return FVector(-Hx, -Hy, 2.f * E).GetSafeNormal();
}

// Il terreno e i bordi delle vie condividono la stessa proiezione e gli stessi pesi.
// R = pietra, G = prato, B = variazione di luce diffusa. Nessun campionamento per frame.
FLinearColor GolaSuoloCenerePesi(float X, float Y)
{
	const FVector2D MzP(X, Y);
	const float MzR = FVector2D::Distance(MzP, GtCentro);
	const float MzMacchia = FMath::Clamp(0.5f + 0.8f * GtFbm(MzP, 1700.f, 2), 0.f, 1.f);
	const float MzCampo = FMath::SmoothStep(GtRMura - 2400.f, GtRMura + 2300.f, MzR + 1250.f * (MzMacchia - 0.5f));
	const float MzBosco = MzCampo * (1.f - FMath::SmoothStep(GtRMura + 7000.f, GtRMura + 10800.f, MzR));
	const float MzErba = FMath::Lerp(0.035f + 0.24f * MzMacchia, 0.65f + 0.35f * MzMacchia, MzBosco);
	return FLinearColor(0.f, MzErba, 0.78f + 0.22f * MzMacchia, 1.f);
}

// una griglia di terreno: celle Passo, triangoli tenuti se Tieni(centro) ; i vertici dentro il buco della Gola vengono spinti sull'orlo
// (20 nov) anello [RMin, RMax): i vertici fuori vengono spinti sui due cerchi, cosi le sezioni (citta, campagna, monti) si cuciono senza scalini ne fessure
static void GtGriglia(UProceduralMeshComponent* PM, int32 Sez, float Passo, float Mezzo, float RMin, float RMax, UMaterialInterface* Mat, bool bCenere = false)
{
	const int32 N = FMath::CeilToInt(2.f * Mezzo / Passo) + 1;
	TArray<FVector> V; TArray<int32> T; TArray<FVector> Nr; TArray<FVector2D> UV; TArray<FLinearColor> Col; TArray<FProcMeshTangent> Tg;
	TArray<int32> Idx; Idx.Init(-1, N * N);
	auto Vert = [&](int32 i, int32 j) -> int32 {
		int32& Id = Idx[j * N + i]; if (Id >= 0) return Id;
		float X = GtCentro.X - Mezzo + i * Passo, Y = GtCentro.Y - Mezzo + j * Passo;
		const FVector2D D(X - GtCentro.X, Y - GtCentro.Y); const float R = D.Size();
		const float Rmn = FMath::Max(RMin, GtRBuco); const float Rc = FMath::Clamp(R, Rmn, RMax); if (Rc != R) { const FVector2D Dn = R > 1.f ? D / R : FVector2D(1.f, 0.f); X = GtCentro.X + Dn.X * Rc; Y = GtCentro.Y + Dn.Y * Rc; }   // orli puliti (Gola, mura, monti), non a scalini
		Id = V.Add(FVector(X, Y, GolaTerrenoAltezza(X, Y) - 2.f)); Nr.Add(GtNormale(X, Y)); UV.Add(FVector2D(X, Y) / 400.f);
		Col.Add(bCenere ? GolaSuoloCenerePesi(X, Y) : FLinearColor::White); Tg.Add(FProcMeshTangent(1.f, 0.f, 0.f));
		return Id; };
	for (int32 j = 0; j + 1 < N; j++) for (int32 i = 0; i + 1 < N; i++) {
		const float Cx = GtCentro.X - Mezzo + (i + 0.5f) * Passo, Cy = GtCentro.Y - Mezzo + (j + 0.5f) * Passo;
		(void)Cx; (void)Cy; float RkMin = 1e9f, RkMax = 0.f;
		for (int32 k = 0; k < 4; k++) { const float Xk = GtCentro.X - Mezzo + (i + (k & 1)) * Passo, Yk = GtCentro.Y - Mezzo + (j + (k >> 1)) * Passo; const float Rk = FVector2D::Distance(FVector2D(Xk, Yk), GtCentro); RkMin = FMath::Min(RkMin, Rk); RkMax = FMath::Max(RkMax, Rk); }
		if (RkMax < FMath::Max(RMin, GtRBuco) || RkMin >= RMax) continue;   // cella fuori dall anello (o tutta nel buco della Gola)
		const int32 A = Vert(i, j), B = Vert(i + 1, j), C = Vert(i, j + 1), Dd = Vert(i + 1, j + 1);
		T.Append({ A, C, B, B, C, Dd });
	}
	PM->CreateMeshSection_LinearColor(Sez, V, T, Nr, UV, Col, Tg, true);
	if (Mat) PM->SetMaterial(Sez, Mat);
	UE_LOG(LogTemp, Log, TEXT("[Gola] terreno sezione %d: %d vertici, %d triangoli"), Sez, V.Num(), T.Num() / 3);
}

// (21 nov) l'abete con LOD montato da Geometry Script non ha distanze di cambio: restava sempre al LOD0 da 505 mila triangoli (7 fps).
// Le distanze si scrivono nei dati di rendering: LOD1 sotto il 35% dello schermo, LOD2 sotto il 12%.
void GolaAbeteLOD(UStaticMesh* M)
{
	if (!M || !M->GetRenderData()) return; FStaticMeshRenderData* Rd = M->GetRenderData(); static const float Sz[] = { 1.f, 0.6f, 0.18f, 0.05f };   /* (22 nov) LOD0 solo da vicinissimo: gli aghi mascherati sono la voce più cara della scheda */   /* (21 nov) provato 0.22/0.08: troppi abeti al LOD0 da 505k triangoli, la scheda da 12 a 42 ms */
	for (int32 i = 0; i < MAX_STATIC_MESH_LODS; i++) Rd->ScreenSize[i].Default = i < UE_ARRAY_COUNT(Sz) ? Sz[i] : 0.f;
	M->bAutoComputeLODScreenSize = false;
	UE_LOG(LogTemp, Log, TEXT("[Gola] abete: %d LOD, distanze 1 / 0.35 / 0.12"), Rd->LODResources.Num());
}
void GolaTerrenoApplica(UWorld* W, TArray<AActor*>& FloorActors, UStaticMesh* Cubo)
{
	if (!W) return;
	// 1) i vecchi cubi piatti del suolo: se ne prende il materiale, poi spariscono (anche la collisione)
	UMaterialInterface* MatDentro = nullptr; UMaterialInterface* MatFuori = nullptr; TSet<AActor*> Suolo;
	for (AActor* A : FloorActors) { AStaticMeshActor* Sa = Cast<AStaticMeshActor>(A); if (!Sa) continue; UStaticMeshComponent* C = Sa->GetStaticMeshComponent();
		if (!C || C->GetStaticMesh() != Cubo) continue; const FVector L = Sa->GetActorLocation(), S = Sa->GetActorScale3D();
		if (L.Z > -60.f && L.Z < -48.f && FMath::Max(S.X, S.Y) > 30.f && S.Z < 1.5f) { Suolo.Add(Sa);
			if (L.Z > -54.f) { if (!MatDentro) MatDentro = C->GetMaterial(0); } else if (!MatFuori) MatFuori = C->GetMaterial(0); } }
	if (Suolo.Num() == 0) { UE_LOG(LogTemp, Warning, TEXT("[Gola] terreno: nessun suolo piatto trovato, lascio com'era")); return; }
	// 2) la mesh del terreno: dentro le mura celle da 2 m, fuori da 7 m
	AActor* TA = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!TA) return;
	UProceduralMeshComponent* PM = NewObject<UProceduralMeshComponent>(TA, TEXT("Terreno")); TA->SetRootComponent(PM); PM->bUseAsyncCooking = false; PM->SetCastShadow(true);   /* registrato DOPO le sezioni: prima il navmesh lo ignorava ("Empty bounds") */
	PM->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); PM->SetCollisionObjectType(ECC_WorldStatic); PM->SetCollisionResponseToAllChannels(ECR_Block);
	UMaterialInterface* MzVieCenere = nullptr;
	static IConsoleVariable* MzCvCenere = IConsoleManager::Get().RegisterConsoleVariable(
		TEXT("gola.SuoloCenere"), 1, TEXT("Soglia: raccordo in terra, prato e pietra al prossimo ingresso"), ECVF_Default);
	{ extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta); static IConsoleVariable* MzCvPc = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.PratoCitta"), 1, TEXT("1 = suolo della città a prato calpestato (0 = terra battuta)"), ECVF_Default);
	  if (MzCvPc->GetInt() != 0)
      {
          UMaterialInterface* MzPc = GcmPBR(W, TEXT("aerial_grass_rock"), 340.f, FLinearColor(0.76f, 0.84f, 0.6f));
          if (MzPc) MatDentro = MzPc;
          else if (MzCvCenere && MzCvCenere->GetInt() != 0)
          {
              // La coppia è indivisibile: con un'importazione interrotta restano le vecchie UV.
              UMaterialInterface* MzSuolo = LoadObject<UMaterialInterface>(nullptr,
                  TEXT("/Game/LaGola/Strade/M_SuoloCenere.M_SuoloCenere"), nullptr, LOAD_NoWarn | LOAD_Quiet);
              if (MzSuolo) MzVieCenere = LoadObject<UMaterialInterface>(nullptr,
                  TEXT("/Game/LaGola/Strade/M_VieCenere.M_VieCenere"), nullptr, LOAD_NoWarn | LOAD_Quiet);
              if (MzVieCenere)
              {
                  MatDentro = MatFuori = MzSuolo;
                  UE_LOG(LogTemp, Display, TEXT("[TERRENO] Cenere superficie=%s vie=%s"), *GetNameSafe(MzSuolo), *GetNameSafe(MzVieCenere));
              }
          }
          if (!MzVieCenere && !MzPc)
          {
              if (UMaterialInterface* MzTerra = LoadObject<UMaterialInterface>(nullptr,
                  TEXT("/Game/LaGola/Strade/M_Terra.M_Terra"), nullptr, LOAD_NoWarn | LOAD_Quiet))
              {
                  MatDentro = MatFuori = MzTerra;
                  UE_LOG(LogTemp, Display, TEXT("[TERRENO] Soglia e campagna usano la terra battuta locale"));
              }
          }
      } }   /* (21 nov) dentro le mura era tutta terra battuta marrone: ora prato calpestato, le strade (pezzi a parte) restano lastricate */
	auto MzMacro = [](UMaterialInterface* M) { if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(M)) D->SetScalarParameterValue(TEXT("Macro"), 0.4f); };   /* (21 nov) seconda scala della texture solo sul terreno (sulle case faceva quadrettoni) */
	MzMacro(MatDentro);
	GtGriglia(PM, 0, 200.f, GtRMura + 400.f, 0.f, GtRMura, MatDentro, MzVieCenere != nullptr);
	{ extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta); if (UMaterialInterface* MzCamp = GcmPBR(W, TEXT("aerial_grass_rock"), 380.f, FLinearColor(0.72f, 0.9f, 0.58f))) MatFuori = MzCamp; }   /* (20 nov) campagna: prato fotografico con sassi (Poly Haven aerial_grass_rock); il sottobosco forest_floor al sole sembrava sabbia beige */
	MzMacro(MatFuori);
	GtGriglia(PM, 1, 400.f, GtROut, GtRMura, GtRMura + 7000.f, MatFuori ? MatFuori : MatDentro, MzVieCenere != nullptr);   /* (21 nov) celle da 4 m (erano 7: facce piatte e ombre a spigolo, "piramidi") */
	{ extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta); UMaterialInterface* MzRoccia = GcmPBR(W, TEXT("rock_wall_10"), 1400.f, FLinearColor(0.62f, 0.6f, 0.56f));
	  { extern UMaterialInterface* GcmPendio(UObject* Outer, const TCHAR* IdA, float ScA, FLinearColor TintA, const TCHAR* IdB, float ScB, FLinearColor TintB, float Soglia);
	    if (UMaterialInterface* MzPend = GcmPendio(W, TEXT("aerial_grass_rock"), 420.f, FLinearColor(0.64f, 0.82f, 0.52f), TEXT("rock_wall_10"), 1400.f, FLinearColor(0.62f, 0.6f, 0.56f), 0.66f)) MzRoccia = MzPend; }   /* (21 nov) monti: prato sui pendii dolci, roccia sulle pareti (erano tutti roccia beige) */   /* (14 nov) la corona di montagne: roccia a grande scala, non terra chiara */
	  GtGriglia(PM, 2, 450.f, GtROut, GtRMura + 7000.f, 1e9f, MzRoccia ? MzRoccia : MatFuori, MzVieCenere && !MzRoccia); }
	PM->RegisterComponent(); FNavigationSystem::UpdateComponentData(*PM);
	for (AActor* A : Suolo) { A->SetActorHiddenInGame(true); A->SetActorEnableCollision(false); }
	// 3) tutto ciò che stava appoggiato a terra segue il terreno
	int32 Spostati = 0, Istanze = 0;
	for (AActor* A : FloorActors) {
		if (!A || Suolo.Contains(A) || A->Tags.Contains(TEXT("GolaNoTerreno"))) continue; const FVector L = A->GetActorLocation();
		TArray<UInstancedStaticMeshComponent*> Ism; A->GetComponents(Ism);
		bool bIst = false;
		for (UInstancedStaticMeshComponent* C : Ism) { const int32 Nn = C->GetInstanceCount(); if (Nn == 0) continue; bIst = true;
			for (int32 k = 0; k < Nn; k++) { FTransform Tw; if (!C->GetInstanceTransform(k, Tw, true)) continue; const FVector P = Tw.GetLocation();
				const float Rp = FVector2D::Distance(FVector2D(P), GtCentro); if (Rp < GtRBuco - 50.f || Rp > GtROut + 500.f || P.Z < -60.f || P.Z > 600.f) continue;
				float MzZ = GolaTerrenoAltezza(P.X, P.Y); const FVector MzSc = Tw.GetScale3D() * 50.f;   /* (20 nov) pezzi larghi (campi, prati, aie) sui pendii: alla quota del punto piu basso, mai sospesi; troppo ripidi = via */
				if (FMath::Max(MzSc.X, MzSc.Y) > 250.f && MzSc.Z < 60.f && Rp > GtRMura + 300.f) {   /* solo in campagna: in citta le piattaforme sull orlo della Gola hanno il vuoto sotto un lato (il collaudo ci cadeva) */ float MzMin = MzZ, MzMax = MzZ; for (int32 Mc = 0; Mc < 4; Mc++) { const FVector MzO = Tw.GetRotation().RotateVector(FVector((Mc & 1) ? MzSc.X : -MzSc.X, (Mc & 2) ? MzSc.Y : -MzSc.Y, 0.f)); const float Hc = GolaTerrenoAltezza(P.X + MzO.X, P.Y + MzO.Y); MzMin = FMath::Min(MzMin, Hc); MzMax = FMath::Max(MzMax, Hc); }
					if (MzMax - MzMin > 450.f) Tw.SetScale3D(FVector(0.001f)); MzZ = MzMin; }
					else if (FMath::Max(MzSc.X, MzSc.Y) > 150.f && MzSc.Z < 8.f && P.Z < -30.f && Rp <= GtRMura + 300.f) {   /* (22 nov) in citta, sul terreno a imbuto, le lastre sottili (strade, vicoli, selciati) si inclinano col pendio: piatte bucavano il suolo e spuntavano a triangoli chiari */
						const FVector MzFx = Tw.GetRotation().GetAxisX(), MzFy = Tw.GetRotation().GetAxisY();
						const float MzHxp = GolaTerrenoAltezza(P.X + MzFx.X * MzSc.X, P.Y + MzFx.Y * MzSc.X), MzHxm = GolaTerrenoAltezza(P.X - MzFx.X * MzSc.X, P.Y - MzFx.Y * MzSc.X);
						const float MzHyp = GolaTerrenoAltezza(P.X + MzFy.X * MzSc.Y, P.Y + MzFy.Y * MzSc.Y), MzHym = GolaTerrenoAltezza(P.X - MzFy.X * MzSc.Y, P.Y - MzFy.Y * MzSc.Y);
						const FVector MzX2 = (MzFx * 2.f * MzSc.X + FVector(0, 0, MzHxp - MzHxm)).GetSafeNormal(), MzY2 = (MzFy * 2.f * MzSc.Y + FVector(0, 0, MzHyp - MzHym)).GetSafeNormal();
						Tw.SetRotation(FRotationMatrix::MakeFromXY(MzX2, MzY2).ToQuat()); MzZ = (MzHxp + MzHxm + MzHyp + MzHym) * 0.25f + 3.f - P.Z; }   /* quota assoluta: 3 cm sopra il suolo */
				Tw.AddToTranslation(FVector(0, 0, MzZ)); C->UpdateInstanceTransform(k, Tw, true, false, true); Istanze++; }
			C->MarkRenderStateDirty(); }
		if (bIst) continue;
		const float R = FVector2D::Distance(FVector2D(L), GtCentro);
		if (R < GtRBuco - 50.f || R > GtROut + 500.f || L.Z < -60.f || L.Z > 600.f) continue;
		float MzZa = GolaTerrenoAltezza(L.X, L.Y); { FVector MzOr, MzEx; A->GetActorBounds(false, MzOr, MzEx); if (FMath::Max(MzEx.X, MzEx.Y) > 250.f && MzEx.Z < 60.f && R > GtRMura + 300.f) { float MzMn = MzZa, MzMx = MzZa;   /* (20 nov) lastre larghe: al punto piu basso */
			for (int32 Mc = 0; Mc < 4; Mc++) { const float Hc = GolaTerrenoAltezza(MzOr.X + ((Mc & 1) ? MzEx.X : -MzEx.X), MzOr.Y + ((Mc & 2) ? MzEx.Y : -MzEx.Y)); MzMn = FMath::Min(MzMn, Hc); MzMx = FMath::Max(MzMx, Hc); }
			if (MzMx - MzMn > 450.f) A->SetActorHiddenInGame(true); MzZa = MzMn; }
		  else if (FMath::Max(MzEx.X, MzEx.Y) > 150.f && MzEx.Z < 12.f && L.Z < 0.f && R <= GtRMura + 300.f) {   /* (22 nov) lastre singole in citta (aree aperte, selciati): inclinate col pendio come le strade */
			const FQuat MzQ = A->GetActorQuat(); const FVector MzS = A->GetActorScale3D() * 50.f; const FVector MzFx = MzQ.GetAxisX(), MzFy = MzQ.GetAxisY();
			const float MzHxp = GolaTerrenoAltezza(L.X + MzFx.X * MzS.X, L.Y + MzFx.Y * MzS.X), MzHxm = GolaTerrenoAltezza(L.X - MzFx.X * MzS.X, L.Y - MzFx.Y * MzS.X);
			const float MzHyp = GolaTerrenoAltezza(L.X + MzFy.X * MzS.Y, L.Y + MzFy.Y * MzS.Y), MzHym = GolaTerrenoAltezza(L.X - MzFy.X * MzS.Y, L.Y - MzFy.Y * MzS.Y);
			A->SetActorRotation(FRotationMatrix::MakeFromXY((MzFx * 2.f * MzS.X + FVector(0, 0, MzHxp - MzHxm)).GetSafeNormal(), (MzFy * 2.f * MzS.Y + FVector(0, 0, MzHyp - MzHym)).GetSafeNormal()).ToQuat());
			MzZa = (MzHxp + MzHxm + MzHyp + MzHym) * 0.25f + 4.f + MzEx.Z - L.Z; }
		  else if (FMath::Max(MzEx.X, MzEx.Y) > 200.f && MzEx.Z >= 60.f && MzEx.Z < 900.f && R > GtRGola + 4000.f) {   /* lontano dall orlo: vicino alla Gola un angolo vede il fondo del buco */ float MzMn = MzZa, MzMx = MzZa;   /* (20 nov) muri sui pendii: dal punto piu basso e allungati fino a coprire il dislivello (prima salivano a scalini staccati) */
			for (int32 Mc = 0; Mc < 4; Mc++) { const float Hc = GolaTerrenoAltezza(MzOr.X + ((Mc & 1) ? MzEx.X : -MzEx.X), MzOr.Y + ((Mc & 2) ? MzEx.Y : -MzEx.Y)); MzMn = FMath::Min(MzMn, Hc); MzMx = FMath::Max(MzMx, Hc); }
			if (MzMx - MzMn > 40.f && MzMx - MzMn < 700.f) { const float Dh = MzMx - MzMn; FVector Sc3 = A->GetActorScale3D(); const float Fz = (2.f * MzEx.Z + Dh) / (2.f * MzEx.Z); A->SetActorScale3D(FVector(Sc3.X, Sc3.Y, Sc3.Z * Fz)); MzZa = MzMn + Dh * 0.5f; }   /* centro alzato di meta dislivello: base sul punto piu basso, cima sopra il piu alto */
			} }
        if (APointLight* MzPunto = Cast<APointLight>(A))
        {
            if (UPointLightComponent* MzComponente = MzPunto->PointLightComponent)
            {
                if (MzComponente->Mobility != EComponentMobility::Movable)
                {
                    MzComponente->SetMobility(EComponentMobility::Movable);
                    MzComponente->SetCastShadows(false);
                }
            }
        }
		A->SetActorLocation(L + FVector(0, 0, MzZa), false, nullptr, ETeleportType::TeleportPhysics); Spostati++;
	}
	{ extern void GolaStagnoCostruisci(UWorld*, TArray<AActor*>&); GolaStagnoCostruisci(W, FloorActors); }
	{ extern void GolaMoloCostruisci(UWorld*, TArray<AActor*>&); GolaMoloCostruisci(W, FloorActors); }
	{ extern void GolaCordeCostruisci(UWorld*, TArray<AActor*>&); GolaCordeCostruisci(W, FloorActors); }
	{ extern void GolaCaseVillageRiempi(UWorld*, TArray<AActor*>&, int32); GolaCaseVillageRiempi(W, FloorActors, 150); }   /* (22 nov) case vere nei quartieri rimasti a prato (GolaCaseVillage.cpp) */
	{ extern void GolaBaraccheCostruisci(UWorld*, TArray<AActor*>&); GolaBaraccheCostruisci(W, FloorActors); }
	{ extern void GolaStradeCostruisci(UWorld*, TArray<AActor*>&, UMaterialInterface*); GolaStradeCostruisci(W, FloorActors, MzVieCenere); }
	{ extern void GolaCarriCenere(const TArray<AActor*>&, UProceduralMeshComponent*); GolaCarriCenere(FloorActors, PM); }
	{ extern void GolaAbissoCostruisci(UWorld*, TArray<AActor*>&); GolaAbissoCostruisci(W, FloorActors); }   /* (22 nov) luci, ponteggi e scala nell abisso (GolaMolo.cpp) */   /* (22 nov) strade a nastro (GolaStrade.cpp) */   /* (22 nov) i Bassifondi sull orlo (GolaBaracche.cpp) */   /* (22 nov) la balza delle corde (GolaMolo.cpp) */   /* (22 nov) il molo dei Discensori (GolaMolo.cpp) */   /* (22 nov) lo stagno del Sale: acqua, riva, pontile (GolaStagno.cpp) */
	{ /* (21 nov) IL BOSCO. Brendon: "rendi il paesaggio realistico, con sassi, foreste: pensa a un open world". Oltre le mura c'era una piana bruna e vuota.
	     Abeti fotogrammetrici Poly Haven con Nanite (gola_natura_import.py): macchie fitte dove il rumore e alto, alberi radi altrove, mai sui pendii troppo ripidi;
	     da 26 m oltre le mura fino ai fianchi delle montagne. gola.Bosco 0 = spento, N = numero di alberi. */
	  static IConsoleVariable* MzCvB = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.Bosco"), 2600,   /* (21 nov) 5000 impostori = 3-4 ms di pixel mascherati sovrapposti sui monti */ TEXT("Alberi del bosco attorno a Soglia (0 = niente)"), ECVF_Default);
	  const int32 MzNB = MzCvB->GetInt();
	  UStaticMesh* MzAbete = MzNB > 0 ? LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Natura/SM_Abete_C_LOD.SM_Abete_C_LOD"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
	  if (MzAbete) { AActor* BA = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator);
		USceneComponent* BR = NewObject<USceneComponent>(BA, TEXT("Root")); BA->SetRootComponent(BR); BR->RegisterComponent(); BA->Tags.Add(TEXT("GolaNoTerreno"));
		UHierarchicalInstancedStaticMeshComponent* BI = NewObject<UHierarchicalInstancedStaticMeshComponent>(BA, TEXT("Bosco"));   /* HISM: LOD e visibilita per gruppi di alberi (con un ISM semplice tutto il bosco usava il LOD0 e si disegnava sempre: 10 fps) */ BI->SetupAttachment(BR); BI->SetStaticMesh(MzAbete);
		GolaAbeteLOD(MzAbete); { static IConsoleVariable* MzCvBl = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.BoscoLOD"), 0, TEXT("0 = LOD automatico, N = forza il LOD N-1 per tutto il bosco (prove)"), ECVF_Default); if (MzCvBl->GetInt() > 0) BI->SetForcedLodModel(MzCvBl->GetInt()); }
		BI->SetCollisionEnabled(ECollisionEnabled::NoCollision); BI->SetCanEverAffectNavigation(false); BI->SetCastShadow(false); BI->SetCullDistances(0, 60000.f);   /* il bosco lontano senza ombre: 1800 alberi nelle cascate costavano troppo */
		/* (21 nov) gli alberi lontani (pendici dei monti) sono IMPOSTORI: tre piani incrociati con la foto dell'abete (Tools/Blender/albero_impostore.py).
		   Il fogliame vero costava 45 ms di scheda su 54: veri restano solo gli alberi della fascia dei campi, dove si cammina. */
		UHierarchicalInstancedStaticMeshComponent* BImp = nullptr;
		if (UStaticMesh* MzImp = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Natura/SM_Abete_Impostore/SM_Abete_Impostore/StaticMeshes/SM_Abete_Impostore.SM_Abete_Impostore"), nullptr, LOAD_NoWarn | LOAD_Quiet)) {
			BImp = NewObject<UHierarchicalInstancedStaticMeshComponent>(BA, TEXT("BoscoLontano")); BImp->SetupAttachment(BR); BImp->SetStaticMesh(MzImp);
			BImp->SetCollisionEnabled(ECollisionEnabled::NoCollision); BImp->SetCanEverAffectNavigation(false); BImp->SetCastShadow(false); BImp->SetCullDistances(0, 90000.f); }
		BI->SetCullDistances(0, 25000.f);
		FRandomStream MzR(4217); int32 Messi = 0, Tentativi = 0, Lontani = 0;
		while (Messi < MzNB && Tentativi < MzNB * 12) { Tentativi++;
			const float Ang = MzR.FRandRange(0.f, 2.f * PI), Rr = FMath::Sqrt(MzR.FRandRange(FMath::Square(GtRMura + 2600.f), FMath::Square(GtROut - 4000.f)));
			const FVector2D P = GtCentro + FVector2D(FMath::Cos(Ang), FMath::Sin(Ang)) * Rr;
			const float Macchia = GtFbm(P + FVector2D(900.f, -300.f), 4200.f, 3);   /* macchie di bosco */
			const float Soglia = Rr < GtRMura + 7000.f ? 0.18f : 0.0f;             /* nella fascia dei campi solo boschetti; sulle pendici bosco pieno */
			if (Macchia < Soglia && MzR.FRand() > 0.06f) continue;
			const FVector Nr = GtNormale(P.X, P.Y); if (Nr.Z < (Rr > GtRMura + 3600.f ? 0.6f : 0.78f)) continue;      /* niente alberi sulle pareti ripide; (21 nov) sulle pendici fino a ~53 gradi: i monti erano roccia nuda con quattro alberi */
			const float Sc = MzR.FRandRange(0.65f, 1.35f) * (Rr > GtRMura + 9000.f ? 1.1f : 0.9f);
			const FTransform MzT(FRotator(MzR.FRandRange(-3.f, 3.f), MzR.FRandRange(0.f, 360.f), MzR.FRandRange(-3.f, 3.f)), FVector(P.X, P.Y, GolaTerrenoAltezza(P.X, P.Y) - 30.f), FVector(Sc));
			if (BImp && Rr > GtRMura + 3600.f) { BImp->AddInstance(MzT); Lontani++; } else { if (Messi - Lontani >= 85) continue; BI->AddInstance(MzT); }   /* (21 nov) al massimo 85 abeti veri vicino alle mura (pesano 505k triangoli): con 5000 alberi erano raddoppiati */
			Messi++; }
		BI->RegisterComponent(); if (BImp) BImp->RegisterComponent(); FloorActors.Add(BA);
		UE_LOG(LogTemp, Log, TEXT("[Gola] bosco: %d abeti, di cui %d impostori lontani"), Messi, Lontani); } }
	FloorActors.Add(TA);
	UE_LOG(LogTemp, Log, TEXT("[Gola] terreno naturale: %d cubi piatti tolti, %d oggetti e %d istanze appoggiati sul terreno"), Suolo.Num(), Spostati, Istanze);
}
