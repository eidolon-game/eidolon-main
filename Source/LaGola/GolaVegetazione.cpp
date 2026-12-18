// VEGETAZIONE DEGLI STRATI (14 nov) — Brendon: "uno dei biomi lo voglio nella vegetazione, estremamente rigoglioso"; "vegetazione coerente col luogo".
// A piano costruito sparge piante fotografiche (Poly Haven CC0, /Game/LaGola/PH) sulle caselle calpestabili, appoggiate sul rilievo:
// tappeto basso (felci, fiori, erbe), arbusti, radici, e ALBERI GIGANTI radi che fanno da punti di riferimento. La densità dipende dal bioma:
// il Bosco (11-20) è il più fitto. Intorno al piano una CORONA DI PARETI DI ROCCIA altissime: è la parete della Gola, lontana.
// Tutto in HISM con distanza di disegno (la scheda è una 1660 Ti). Uso: void GolaVegetazionePiano(UWorld*, TArray<AActor*>&, const TArray<FVector>& Centri, float Tile, int32 F, float MezzoLato);
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"

UStaticMesh* GolaMeshPH(const FString& Id); void GolaMeshPHVarianti(const FString& Id, TArray<UStaticMesh*>& Out);   // GolaAssetReali.cpp
float GolaRilievoQuota(float X, float Y);     // GolaPavimento.cpp

namespace {
struct FGvSpecie { const TCHAR* Id; float PerCasella; float S0, S1; float Cull; float AltezzaCm; bool bOmbra; };   // AltezzaCm > 0: la pianta viene scalata a quell'altezza (alberi giganti)
}

// (15 nov) IL BOSCO ROVESCIATO — Brendon: "gli alberi a testa in giù devi contestualizzarli". Nel secondo strato la Gola piega la crescita:
// gli alberi nascono dalla roccia SOPRA e crescono verso il basso, verso la luce rossa che sale dal fondo. Pendono dalle pareti della Gola
// (la corona di roccia attorno allo strato) e da GUGLIE che sorgono dagli affacci, con le radici aggrappate alla pietra e liane di radici nel vuoto.
// Ogni albero è composto: tronco fotografico capovolto (Nanite) + chioma di fronde capovolte + liane + sperone di muschio all'attacco.
static void GolaBoscoRovesciato(UWorld* W, AActor* Host, USceneComponent* Rt, const TArray<FBox2D>& Affacci, float RaggioCorona, int32 F)
{
	auto Carica = [](std::initializer_list<const TCHAR*> Ids) { TArray<UStaticMesh*> O; for (const TCHAR* I : Ids) if (UStaticMesh* M = GolaMeshPH(I)) O.Add(M); return O; };
	TArray<UStaticMesh*> Tronchi = Carica({ TEXT("dead_tree_trunk"), TEXT("dead_tree_trunk_02"), TEXT("quiver_tree_01"), TEXT("quiver_tree_02") });
	Tronchi.RemoveAll([](UStaticMesh* M) { const FVector S = M->GetBoundingBox().GetSize(); return S.Z < FMath::Max(S.X, S.Y); });   /* (15 nov) i dead_tree_trunk sono tronchi sdraiati: appesi sembravano travi. Solo modelli verticali */
	const TArray<UStaticMesh*> Conifere = Carica({ TEXT("fir_sapling"), TEXT("pine_sapling_small") });
	const TArray<UStaticMesh*> Fronde = Carica({ TEXT("shrub_04"), TEXT("wild_rooibos_bush"), TEXT("pachira_aquatica_01"), TEXT("shrub_03"), TEXT("fern_02") });
	const TArray<UStaticMesh*> Liane = Carica({ TEXT("single_root"), TEXT("pine_roots"), TEXT("root_cluster_01") });
	const TArray<UStaticMesh*> Rocce = Carica({ TEXT("namaqualand_cliff_02"), TEXT("namaqualand_cliff_01"), TEXT("rock_face_01"), TEXT("rock_face_02") });
	const TArray<UStaticMesh*> Muschio = Carica({ TEXT("rock_moss_set_01"), TEXT("rock_moss_set_02") });
	if ((!Tronchi.Num() && !Conifere.Num()) || !Rocce.Num()) { UE_LOG(LogTemp, Warning, TEXT("[Gola] bosco rovesciato: mancano tronchi o rocce")); return; }
	TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> Pool;
	auto Metti = [&](UStaticMesh* M, const FTransform& T, bool bOmbra) {
		UHierarchicalInstancedStaticMeshComponent*& C = Pool.FindOrAdd(M);
		if (!C) { C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); C->SetStaticMesh(M); C->SetupAttachment(Rt); C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetCastShadow(bOmbra); C->SetCanEverAffectNavigation(false); C->RegisterComponent(); }
		C->AddInstance(T, true); };
	FRandomStream R(F * 4421 + 17); int32 NAlberi = 0;
	auto Pesca = [&](const TArray<UStaticMesh*>& A) { return A[R.RandRange(0, A.Num() - 1)]; };
	// un albero capovolto appeso al punto P (sotto la roccia): cresce verso il basso, piegato di Tilt gradi in direzione Yaw
	auto Albero = [&](const FVector& P, float Yaw, float Tilt, float H, bool bOmbra) {
		const bool bConifera = Conifere.Num() && (!Tronchi.Num() || R.FRand() < 0.35f);
		UStaticMesh* M = bConifera ? Pesca(Conifere) : Pesca(Tronchi);
		const FRotator Rot(Tilt, Yaw, 180.f); const FQuat Q(Rot);
		const FBox Bb = M->GetBoundingBox(); const float Sc = H / FMath::Max(1.f, (float)Bb.GetSize().Z);
		const FVector Lb = FVector((Bb.Min.X + Bb.Max.X) * 0.5f, (Bb.Min.Y + Bb.Max.Y) * 0.5f, Bb.Min.Z) * Sc;
		Metti(M, FTransform(Rot, P + FVector(0, 0, 80.f) - Q.RotateVector(Lb), FVector(Sc)), bOmbra);
		const FVector Asse = Q.RotateVector(FVector(0, 0, 1));   /* punta verso il basso */
		// la chioma: fronde capovolte lungo l'ultimo tratto del tronco (le conifere hanno già i loro rami: poche)
		if (Fronde.Num()) for (int32 k = 0, N = bConifera ? 2 : R.RandRange(6, 9); k < N; k++) {
			UStaticMesh* Fm = Pesca(Fronde); const FBox Fb = Fm->GetBoundingBox(); const float Fh = FMath::Max(1.f, (float)Fb.GetSize().Z);
			const float t = R.FRandRange(0.45f, 1.02f); const float Fs = H * R.FRandRange(0.16f, 0.3f) / Fh;
			const FVector Lat = FVector(R.FRandRange(-1.f, 1.f), R.FRandRange(-1.f, 1.f), R.FRandRange(-0.3f, 0.3f)) * H * 0.22f * t;
			Metti(Fm, FTransform(FRotator(R.FRandRange(-35.f, 35.f), R.FRandRange(0.f, 360.f), 180.f + R.FRandRange(-40.f, 40.f)), P + Asse * (t * H) + Lat, FVector(Fs)), false); }
		// liane di radici che penzolano accanto al tronco
		if (Liane.Num()) for (int32 k = 0, N = R.RandRange(1, 3); k < N; k++) {
			UStaticMesh* Lm = Pesca(Liane); const FBox Lbx = Lm->GetBoundingBox(); const float Ls = H * R.FRandRange(0.25f, 0.45f) / FMath::Max(1.f, (float)Lbx.GetSize().GetMax());
			Metti(Lm, FTransform(FRotator(R.FRandRange(-10.f, 10.f), R.FRandRange(0.f, 360.f), 180.f), P + FVector(R.FRandRange(-250.f, 250.f), R.FRandRange(-250.f, 250.f), 120.f), FVector(Ls, Ls, Ls * R.FRandRange(1.8f, 3.f))), false); }
		// lo sperone di muschio che copre l'attacco alla roccia
		if (Muschio.Num()) { UStaticMesh* Mm = Pesca(Muschio); const float Ms = H * 0.32f / FMath::Max(1.f, (float)Mm->GetBoundingBox().GetSize().GetMax());
			Metti(Mm, FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 180.f), P + FVector(0, 0, 60.f), FVector(Ms)), false); }
		NAlberi++; };
	// 1) GUGLIE DAGLI AFFACCI: una colonna di roccia sale dal vuoto, il cappello sporge, gli alberi pendono tutt'attorno sopra il baratro
	for (const FBox2D& Bx : Affacci) {
		const FVector2D C2 = Bx.GetCenter(); const float Rg = FMath::Min(Bx.GetExtent().X, Bx.GetExtent().Y); if (Rg < 220.f) continue;
		const float Z0 = GolaRilievoQuota(C2.X, C2.Y); const float Ztop = Z0 + R.FRandRange(2300.f, 3400.f), Zb = Z0 - 4500.f;
		UStaticMesh* Rm = Pesca(Rocce); const FBox Rb = Rm->GetBoundingBox(); const FVector Rs = Rb.GetSize();
		const FVector Sc(Rg * 0.95f / FMath::Max(1.f, (float)Rs.X), Rg * 0.95f / FMath::Max(1.f, (float)Rs.Y), (Ztop - Zb) / FMath::Max(1.f, (float)Rs.Z));
		const float Yg = R.FRandRange(0.f, 360.f); const FQuat Qg(FRotator(0.f, Yg, 0.f));
		Metti(Rm, FTransform(Qg, FVector(C2.X, C2.Y, Zb) - Qg.RotateVector(FVector((Rb.Min.X + Rb.Max.X) * 0.5f, (Rb.Min.Y + Rb.Max.Y) * 0.5f, Rb.Min.Z) * Sc), Sc), true);
		// il cappello: la stessa roccia schiacciata e allargata, sporge oltre l'orlo
		UStaticMesh* Cm = Pesca(Rocce); const FBox Cb = Cm->GetBoundingBox(); const FVector Cs = Cb.GetSize();
		const FVector Sc2(Rg * 2.6f / FMath::Max(1.f, (float)Cs.X), Rg * 2.6f / FMath::Max(1.f, (float)Cs.Y), 750.f / FMath::Max(1.f, (float)Cs.Z)); const FQuat Qc(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f));
		Metti(Cm, FTransform(Qc, FVector(C2.X, C2.Y, Ztop - 400.f) - Qc.RotateVector(FVector((Cb.Min.X + Cb.Max.X) * 0.5f, (Cb.Min.Y + Cb.Max.Y) * 0.5f, Cb.Min.Z) * Sc2), Sc2), true);
		for (int32 k = 0, N = R.RandRange(3, 4); k < N; k++) { const float A = (k + R.FRandRange(-0.25f, 0.25f)) / N * 360.f; const FVector Dir = FRotator(0.f, A, 0.f).Vector();
			Albero(FVector(C2.X, C2.Y, Ztop - 420.f) + Dir * Rg * R.FRandRange(0.75f, 1.15f), A, R.FRandRange(12.f, 32.f), R.FRandRange(1100.f, 1700.f), true); }
	}
	// 2) LE PARETI DELLA GOLA: alberi giganti che escono dalla roccia della corona e si piegano giù verso il centro, a quote diverse
	for (int32 k = 0, N = 22; k < N; k++) {
		const float A = (k + R.FRandRange(-0.35f, 0.35f)) / N * 2.f * PI; const FVector2D Dir(FMath::Cos(A), FMath::Sin(A));
		const float Rr = RaggioCorona - R.FRandRange(900.f, 1600.f); const FVector P(Dir.X * Rr, Dir.Y * Rr, R.FRandRange(2600.f, 7000.f));
		Albero(P, FMath::RadiansToDegrees(A) + 180.f + R.FRandRange(-20.f, 20.f), R.FRandRange(30.f, 55.f), R.FRandRange(1800.f, 3000.f), false);
	}
	// 3) LA FORMA GIGANTE DELLO STRATO (Docs\SCHEDE_BIOMI.md): l'ALBERO COLOSSALE CAPOVOLTO. Una massa di roccia sospesa altissima sopra il centro del piano,
	// da cui pende un albero enorme verso il vuoto, con altri alberi e radici giganti attorno. Si vede da ogni punto dello strato.
	{ const FVector Cm(R.FRandRange(-2500.f, 2500.f), R.FRandRange(-2500.f, 2500.f), 9500.f);
	  for (int32 k = 0; k < 3; k++) { UStaticMesh* Rm = Pesca(Rocce); const FBox Rb = Rm->GetBoundingBox(); const FVector Rs = Rb.GetSize();
		const FVector Sc(4200.f / FMath::Max(1.f, (float)Rs.X), 4200.f / FMath::Max(1.f, (float)Rs.Y), (k == 0 ? 2600.f : 1600.f) / FMath::Max(1.f, (float)Rs.Z)); const FQuat Q(FRotator(k == 0 ? 0.f : 180.f, k * 120.f, 0.f));
		Metti(Rm, FTransform(Q, Cm + FVector(0, 0, k == 0 ? -400.f : -900.f) - Q.RotateVector(FVector((Rb.Min.X + Rb.Max.X) * 0.5f, (Rb.Min.Y + Rb.Max.Y) * 0.5f, Rb.Min.Z) * Sc), Sc), true); }
	  if (Tronchi.Num() || Conifere.Num()) { UStaticMesh* Gm = Tronchi.Num() ? Tronchi.Last() : Conifere[0]; const FBox Gb = Gm->GetBoundingBox(); const float Gs = 6500.f / FMath::Max(1.f, (float)Gb.GetSize().Z);
		const FQuat Qg(FRotator(0.f, R.FRandRange(0.f, 360.f), 180.f));
		Metti(Gm, FTransform(Qg, Cm + FVector(0, 0, -800.f) - Qg.RotateVector(FVector((Gb.Min.X + Gb.Max.X) * 0.5f, (Gb.Min.Y + Gb.Max.Y) * 0.5f, Gb.Min.Z) * Gs), FVector(Gs)), true); }
	  for (int32 k = 0; k < 7; k++) { const float A = k / 7.f * 360.f; const FVector Dir = FRotator(0.f, A, 0.f).Vector();
		Albero(Cm + Dir * R.FRandRange(1300.f, 1900.f) + FVector(0, 0, -900.f), A, R.FRandRange(20.f, 45.f), R.FRandRange(2500.f, 3800.f), false); }
	  if (Liane.Num()) for (int32 k = 0; k < 10; k++) { UStaticMesh* Lm = Pesca(Liane); const float Ls = 1800.f / FMath::Max(1.f, (float)Lm->GetBoundingBox().GetSize().GetMax());
		Metti(Lm, FTransform(FRotator(R.FRandRange(-15.f, 15.f), R.FRandRange(0.f, 360.f), 180.f), Cm + FVector(R.FRandRange(-1600.f, 1600.f), R.FRandRange(-1600.f, 1600.f), -1000.f), FVector(Ls, Ls, Ls * 2.5f)), false); } }
	UE_LOG(LogTemp, Log, TEXT("[Gola] bosco rovesciato: %d alberi capovolti, %d guglie dagli affacci"), NAlberi, Affacci.Num());
}

// (15 nov) Brendon: "la vegetazione la voglio coerente col luogo". Prima ogni strato usava le piante del Bosco, cambiava solo la densità
// (felci e fiori nella Caldera di ghiaccio). Ora ogni strato ha le sue specie.
static bool GvAmmessa(int32 B, const TCHAR* Id)
{
	static const TArray<FString> Liste[10] = {
		{},
		{ TEXT("fern_02"), TEXT("shrub_sorrel_01"), TEXT("flower_empodium"), TEXT("anthurium_botany_01"), TEXT("weed_plant_02"), TEXT("calathea_orbifolia_01"), TEXT("flower_gazania"), TEXT("shrub_03"),
		  TEXT("grass_medium_01"), TEXT("moss_01"), TEXT("nettle_plant"), TEXT("dandelion_01"), TEXT("shrub_04"), TEXT("pachira_aquatica_01"), TEXT("wild_rooibos_bush"), TEXT("single_root"), TEXT("root_cluster_01"),
		  TEXT("rock_moss_set_01"), TEXT("jacaranda_tree"), TEXT("quiver_tree_01"), TEXT("quiver_tree_02"), TEXT("fir_sapling"), TEXT("pine_sapling_small") },   // Bosco: tutto
		{ TEXT("fern_02"), TEXT("shrub_sorrel_01"), TEXT("weed_plant_02"), TEXT("grass_medium_01"), TEXT("grass_medium_02"), TEXT("nettle_plant"), TEXT("single_root"), TEXT("root_cluster_01"),
		  TEXT("rock_moss_set_01"), TEXT("dry_branches_medium_01"), TEXT("tree_stump_01"), TEXT("fir_sapling") },   // Lago: canneti, erbe, ceppi
		{ TEXT("crystalline_iceplant"), TEXT("dry_branches_medium_01"), TEXT("rock_moss_set_01"), TEXT("tree_stump_02"), TEXT("pine_sapling_small") },   // Caldera: piante cristalline e rami secchi
		{ TEXT("rock_moss_set_01"), TEXT("root_cluster_01"), TEXT("crystalline_iceplant"), TEXT("anthurium_botany_01"), TEXT("single_root"), TEXT("moss_01") },   // Mare: muschi e radici a corallo
		{ TEXT("rock_moss_set_01"), TEXT("moss_01"), TEXT("dry_branches_medium_01"), TEXT("single_root"), TEXT("weed_plant_02"), TEXT("quiver_tree_01"), TEXT("quiver_tree_02") },   // Selva di Pietra
		{ TEXT("dry_branches_medium_01"), TEXT("tree_stump_01"), TEXT("single_root") },   // Sole Nero: secco
		{ TEXT("dry_branches_medium_01"), TEXT("tree_stump_02"), TEXT("root_cluster_01"), TEXT("grass_medium_02") },   // Tempo: carbonizzato
		{}, {} };
	const TArray<FString>& L = Liste[FMath::Clamp(B, 0, 9)]; return L.Num() == 0 || L.Contains(FString(Id));
}

void GolaVegetazionePiano(UWorld* W, TArray<AActor*>& FloorActors, const TArray<FVector>& Centri, float Tile, int32 F, float MezzoLato, const TArray<FBox2D>& Affacci)
{
	if (!W || Centri.Num() == 0 || F < 11 || F == 69) return;
{ extern void GolaFormaGigante(UWorld* W, TArray<AActor*>& FA, float RaggioCorona, int32 F); GolaFormaGigante(W, FloorActors, MezzoLato * 1.42f + 3000.f, F); extern void GolaAffacciPareti(UWorld* W, TArray<AActor*>& FA, const TArray<FBox2D>& Affacci, int32 F); GolaAffacciPareti(W, FloorActors, Affacci, F); }   /* (15 nov) la forma gigante dello strato (GolaFormeGiganti.cpp), anche dove non crescono piante */
	const int32 B = FMath::Clamp((F - 1) / 10, 0, 9);
	// densità generale per bioma (1 = Bosco rigoglioso)
	static const float Dens[10] = { 0.f, 1.f, 0.45f, 0.25f, 0.3f, 0.35f, 0.15f, 0.25f, 0.f, 0.f };   /* (15 nov) un po piu fitti gli strati secchi: ora hanno solo le loro specie */
	const float D = Dens[B]; if (D <= 0.f) return;
	static const FGvSpecie Specie[] = {
		// tappeto basso (leggero: tanti)
		{ TEXT("fern_02"),               0.55f, 0.9f, 1.8f, 1800.f, 0.f, false },
		{ TEXT("shrub_sorrel_01"),       0.45f, 1.0f, 2.0f, 1500.f, 0.f, false },
		{ TEXT("flower_empodium"),       0.40f, 1.0f, 1.8f, 1400.f, 0.f, false },
		{ TEXT("anthurium_botany_01"),   0.18f, 0.9f, 1.6f, 1800.f, 0.f, false },
		{ TEXT("weed_plant_02"),         0.20f, 0.9f, 1.6f, 1500.f, 0.f, false },
		{ TEXT("calathea_orbifolia_01"), 0.12f, 1.0f, 2.2f, 1800.f, 0.f, false },
		{ TEXT("flower_gazania"),        0.14f, 1.0f, 1.6f, 1400.f, 0.f, false },
		{ TEXT("shrub_03"),              0.10f, 1.0f, 1.8f, 2200.f, 0.f, false },
		{ TEXT("grass_medium_01"),       0.40f, 0.9f, 1.6f, 1400.f, 0.f, false },   /* (15 nov) specie nuove per la vegetazione coerente di ogni strato */
		{ TEXT("grass_medium_02"),       0.30f, 0.9f, 1.6f, 1400.f, 0.f, false },
		{ TEXT("moss_01"),               0.15f, 0.8f, 1.6f, 1600.f, 0.f, false },
		{ TEXT("nettle_plant"),          0.12f, 0.9f, 1.5f, 1500.f, 0.f, false },
		{ TEXT("dandelion_01"),          0.10f, 0.9f, 1.5f, 1300.f, 0.f, false },
		{ TEXT("crystalline_iceplant"),  0.35f, 0.9f, 2.0f, 1800.f, 0.f, false },
		{ TEXT("dry_branches_medium_01"),0.05f, 0.8f, 1.4f, 2500.f, 70.f, false },
		{ TEXT("tree_stump_01"),         0.012f, 0.8f, 1.3f, 3500.f, 70.f, true },
		{ TEXT("tree_stump_02"),         0.012f, 0.8f, 1.3f, 3500.f, 80.f, true },
		// arbusti e radici
		{ TEXT("shrub_04"),              0.035f, 0.8f, 1.3f, 3500.f, 130.f, true },
		{ TEXT("pachira_aquatica_01"),   0.03f, 0.8f, 1.4f, 4500.f, 260.f, true },
		{ TEXT("wild_rooibos_bush"),     0.03f, 0.8f, 1.3f, 3500.f, 150.f, true },
		{ TEXT("single_root"),           0.02f, 0.8f, 1.5f, 4000.f, 90.f, true },
		{ TEXT("root_cluster_01"),       0.012f, 0.8f, 1.5f, 4500.f, 140.f, true },
		{ TEXT("rock_moss_set_01"),      0.02f, 0.7f, 1.6f, 4500.f, 120.f, true },
		// alberi GIGANTI (radi, visibili da lontano)
		{ TEXT("jacaranda_tree"),        0.010f, 0.9f, 1.2f, 26000.f, 2600.f, true },
		{ TEXT("quiver_tree_01"),        0.006f, 0.9f, 1.2f, 26000.f, 2000.f, true },
		{ TEXT("quiver_tree_02"),        0.006f, 0.9f, 1.2f, 26000.f, 1800.f, true },
		{ TEXT("fir_sapling"),           0.012f, 0.9f, 1.3f, 22000.f, 1100.f, true },
		{ TEXT("pine_sapling_small"),    0.012f, 0.9f, 1.3f, 22000.f, 900.f, true },
	};
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("Vegetazione")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FloorActors.Add(Host);
	FRandomStream R(F * 9173 + 5); int32 Tot = 0, Tipi = 0;
	for (const FGvSpecie& S : Specie) { if (!GvAmmessa(B, S.Id)) continue;
		TArray<UStaticMesh*> Var; GolaMeshPHVarianti(S.Id, Var); if (Var.Num() == 0) continue; Tipi++; if (Var.Num() > 2) Var.SetNum(2);   /* (14 nov) max 2 varianti: decine di gruppi di istanze costavano fps */
		for (UStaticMesh* M : Var) {
		UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); C->SetStaticMesh(M); C->SetupAttachment(Rt);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(S.bOmbra); C->SetCullDistances(FMath::RoundToInt(S.Cull * 0.75f), FMath::RoundToInt(S.Cull)); C->SetCanEverAffectNavigation(false); C->RegisterComponent();
		const FBox Bb = M->GetBoundingBox(); const float Hm = FMath::Max(1.f, (float)Bb.GetSize().Z);
		const float Base = S.AltezzaCm > 0.f ? S.AltezzaCm / Hm : 1.f;
		const float P = S.PerCasella * D / Var.Num() * (S.AltezzaCm > 0.f ? 1.f : 0.6f); TArray<FTransform> MzTr;   /* (14 nov) tappeto al 60%: 14 mila piante davano 20 fps */
		for (const FVector& Ce : Centri) {
			int32 N = FMath::FloorToInt(P); if (R.FRand() < P - N) N++;
			for (int32 k = 0; k < N; k++) {
				const float X = Ce.X + R.FRandRange(-0.5f, 0.5f) * Tile, Y = Ce.Y + R.FRandRange(-0.5f, 0.5f) * Tile;
				const float Sc = Base * R.FRandRange(S.S0, S.S1);
				MzTr.Add(FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(X, Y, GolaRilievoQuota(X, Y) - Bb.Min.Z * Sc - 4.f), FVector(Sc))); Tot++; } }
		if (MzTr.Num()) C->AddInstances(MzTr, false, true); }   /* in blocco: una per una il piano ci metteva 29 s a caricarsi */
	}
	// LA PARETE DELLA GOLA attorno allo strato: pareti di roccia enormi, sfalsate, più alte di ogni cosa
	{ TArray<UStaticMesh*> Par; for (const TCHAR* Id : { TEXT("namaqualand_cliff_02"), TEXT("namaqualand_cliff_01"), TEXT("rock_face_01"), TEXT("rock_face_02"), TEXT("mountainside") }) if (UStaticMesh* M = GolaMeshPH(Id)) Par.Add(M);
	  if (Par.Num()) { TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> Hm; const int32 Np = 46; const float Rr = MezzoLato * 1.42f + 3000.f;
		for (int32 q = 0; q < Np * 2; q++) { const int32 Giro = q / Np; const float A = (q % Np + (Giro ? 0.5f : 0.f) + R.FRandRange(-0.2f, 0.2f)) / Np * 2.f * PI;
			UStaticMesh* M = Par[R.RandRange(0, Par.Num() - 1)]; UHierarchicalInstancedStaticMeshComponent*& C = Hm.FindOrAdd(M);
			if (!C) { C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); C->SetStaticMesh(M); C->SetupAttachment(Rt); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetCanEverAffectNavigation(false); C->RegisterComponent(); }
			const FBox Bb = M->GetBoundingBox(); const FVector Sz = Bb.GetSize(); const float Larg = FMath::Max3(1.f, (float)Sz.X, (float)Sz.Y);
			const float Sc = (2.f * PI * Rr / Np) * 1.7f / Larg; const float Dist = Rr + Giro * 2600.f + R.FRandRange(-600.f, 600.f);
			C->AddInstance(FTransform(FRotator(R.FRandRange(-6.f, 6.f), FMath::RadiansToDegrees(A) + 90.f + R.FRandRange(-18.f, 18.f), 0.f),
				FVector(FMath::Cos(A) * Dist, FMath::Sin(A) * Dist, -1800.f + Giro * 5200.f - Bb.Min.Z * Sc), FVector(Sc, Sc, Sc * R.FRandRange(1.6f, 2.6f))), true); } } }
	if (B == 1) GolaBoscoRovesciato(W, Host, Rt, Affacci, MezzoLato * 1.42f + 3000.f, F);
	if (B == 1 && F <= 15) { extern void GolaFunghiTorrePiano(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, int32 F); GolaFunghiTorrePiano(W, FloorActors, Centri, F); }   /* (15 nov) i funghi-torre coi ponti dei primi piani del Bosco */
	if (B == 1 && F >= 16) { extern void GolaFunghiCapovoltiCielo(UWorld* W, TArray<AActor*>& FA, float RaggioStrato, int32 F); GolaFunghiCapovoltiCielo(W, FloorActors, MezzoLato * 1.1f, F); }   /* (15 nov) i funghi capovolti neon degli ultimi 5 piani del Bosco */
	UE_LOG(LogTemp, Log, TEXT("[Gola] vegetazione dello strato %d: %d piante di %d specie (densità %.2f)"), F, Tot, Tipi, D);
}

// (15 nov) PARETI DI ROCCIA DENTRO GLI AFFACCI: dal vuoto si vedevano i quadrati scuri del sotto-pavimento. Ogni affaccio ha ora la sua gola di roccia che scende.
void GolaAffacciPareti(UWorld* W, TArray<AActor*>& FA, const TArray<FBox2D>& Affacci, int32 F)
{
	if (!W || !Affacci.Num()) return;
	TArray<UStaticMesh*> Rocce; for (const TCHAR* Id : { TEXT("rock_face_01"), TEXT("rock_face_02"), TEXT("namaqualand_cliff_01") }) if (UStaticMesh* M = GolaMeshPH(Id)) Rocce.Add(M);
	if (!Rocce.Num()) return;
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("AffacciPareti")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(Host);
	TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> Pool; FRandomStream R(F * 811 + 3); int32 N = 0;
	for (const FBox2D& Bx : Affacci) {
		const FVector2D C = Bx.GetCenter(); const float Rg = FMath::Max(Bx.GetExtent().X, Bx.GetExtent().Y); const float Z = GolaRilievoQuota(C.X, C.Y);
		const int32 Np = FMath::Clamp(FMath::RoundToInt(2.f * PI * Rg / 450.f), 8, 20);
		for (int32 k = 0; k < Np; k++) { const float A = (k + R.FRandRange(-0.2f, 0.2f)) / Np * 2.f * PI; const FVector2D D2(FMath::Cos(A), FMath::Sin(A));
			UStaticMesh* M = Rocce[R.RandRange(0, Rocce.Num() - 1)]; UHierarchicalInstancedStaticMeshComponent*& Hc = Pool.FindOrAdd(M);
			if (!Hc) { Hc = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); Hc->SetStaticMesh(M); Hc->SetupAttachment(Rt); Hc->SetCollisionEnabled(ECollisionEnabled::NoCollision); Hc->SetCastShadow(false); Hc->SetCanEverAffectNavigation(false); Hc->RegisterComponent(); }
			const FBox Bb = M->GetBoundingBox(); const FVector Sz = Bb.GetSize(); const float Larg = FMath::Max3(1.f, (float)Sz.X, (float)Sz.Y);
			const float S = (2.f * PI * Rg / Np) * 1.6f / Larg; const float Alt = 3200.f;
			const FVector P(C.X + D2.X * Rg * 1.02f, C.Y + D2.Y * Rg * 1.02f, Z - 40.f - Alt);
			Hc->AddInstance(FTransform(FRotator(0.f, FMath::RadiansToDegrees(A) + 90.f + R.FRandRange(-15.f, 15.f), 0.f), P - FVector(0, 0, Bb.Min.Z * (Alt / FMath::Max(1.f, (float)Sz.Z))), FVector(S, S, Alt / FMath::Max(1.f, (float)Sz.Z))), true); N++; }
	}
	UE_LOG(LogTemp, Log, TEXT("[Gola] pareti negli affacci: %d rocce in %d affacci"), N, Affacci.Num());
}
