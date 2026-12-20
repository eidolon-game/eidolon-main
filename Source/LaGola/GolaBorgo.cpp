// ============================================================================
//  SOGLIA, IL BORGO (6 nov 2026)
//  Una cittadina medievale finta, non una metropoli. Ogni cosa ha un perché:
//  - al centro, attorno al Pozzo della Gola, il borgo fitto: case a schiera, bifamiliari, case-bottega, palazzetti dei mercanti;
//  - più fuori le corti con l'orto, il pollaio e l'albero; lungo le mura gli orti comuni e i frutteti;
//  - fuori dalle porte la campagna: campi di grano e di cavoli, maggese, pascoli recintati, fattorie con fienile, boschetti;
//  - cinque piazze con un carattere ciascuna; servizi del borgo (granaio, lavatoio, forno comune, cappella, posti di guardia);
//  - edicole votive del culto della Fiamma agli incroci; alcune case private dei notabili in cui si entra.
//  Tutto il riempimento è a ISTANZE (HISM): migliaia di pezzi = poche chiamate di disegno, e lontano si spengono.
// ============================================================================
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaAudio.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/PointLight.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/Texture.h"
#include "Components/StaticMeshComponent.h"
#include "HAL/IConsoleManager.h"
UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
UStaticMesh* GolaEnvMesh(const FString& Nome);   // GolaAssetReali.cpp: modello fotografico Poly Haven se c'è, altrimenti il vecchio kit

void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

namespace {
	// SOGLIA È COSTRUITA ATTORNO ALLA GOLA (come Orth attorno all'Abisso): la voragine al centro, i vicoli bassi tutt'intorno all'orlo,
	// poi il popolo, le botteghe e i mercati, poi i ricchi, il castello e le mura. Posizioni in coordinate polari attorno alla Gola (raggio cm, angolo gradi).
	const FVector BGola(0.f, 10500.f, 0.f);
	FVector BPol(float R, float ADeg) { const float A = FMath::DegreesToRadians(ADeg); return BGola + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0.f); }
	struct FPiazzaDef { const TCHAR* Nome; float Rr, Aa; int32 Tipo; };   // 0 statua e forca, 1 mercato coperto, 2 gogna, 3 pozzo dei fabbri, 4 fontana
	static const FPiazzaDef GPiazze[] = {
		{ TEXT("Piazza Reale"), 14350.f, 95.f, 0 }, { TEXT("Piazza del Mercato"), 14350.f, 320.f, 1 }, { TEXT("Piazza della Gogna"), 9850.f, 300.f, 2 },
		{ TEXT("Piazza dei Fabbri"), 14350.f, 115.f, 3 }, { TEXT("Piazza della Fontana"), 14350.f, 200.f, 4 } };
	struct FServDef { const TCHAR* Nome; const TCHAR* Desc; float Rr, Aa; int32 Tipo; };   // edifici del borgo: non si entra, ma hanno un senso e un cartello
	static const FServDef GServizi[] = {
		{ TEXT("Granaio comunale"), TEXT("Qui si tiene il grano dell'inverno. Il Concilio ne prende un decimo, il Re un altro decimo."), 16800.f, 0.f, 0 },
		{ TEXT("Lavatoio pubblico"), TEXT("Vasche di pietra e acqua che arriva dallo Stagno del Sale. Le lavandaie sanno tutto di tutti."), 10900.f, 20.f, 1 },
		{ TEXT("Forno comune"), TEXT("Chi non ha il forno in casa porta qui il pane da cuocere, con il suo segno inciso sopra."), 10900.f, 125.f, 2 },
		{ TEXT("Cappella dei Sette Ceri"), TEXT("Sette candele che non si spengono mai, una per ogni santo sceso nella Gola. Ci si ferma a pregare prima di scendere."), 10900.f, 240.f, 3 },
		{ TEXT("Posto di guardia della Porta Sud"), TEXT("La Vigilanza controlla chi entra e chi esce. Dazio sulle merci, niente su chi porta erba."), 18300.f, 262.f, 4 },
		{ TEXT("Posto di guardia della Porta Nord"), TEXT("La Vigilanza controlla chi entra e chi esce. Da qui passano i carri del grano."), 18300.f, 82.f, 4 },
		{ TEXT("Posto di guardia della Porta Ovest"), TEXT("La Vigilanza controlla chi entra e chi esce. Da qui arrivano i pellegrini."), 18300.f, 172.f, 4 },
		{ TEXT("Falegnameria e segheria"), TEXT("Tronchi dal boschetto fuori le mura, travi per le case, bare per il cimitero."), 16800.f, 300.f, 5 },
	};
	static const TCHAR* GBotteghe[] = { TEXT("Falegname"), TEXT("Vasaio"), TEXT("Tessitore"), TEXT("Candelaio — ceri per la Fiamma"), TEXT("Cordaio"), TEXT("Bottaio"), TEXT("Maniscalco"), TEXT("Ciabattino"),
		TEXT("Cestaio"), TEXT("Tintore"), TEXT("Speziale"), TEXT("Barbiere e cavadenti"), TEXT("Rilegatore"), TEXT("Fabbro di chiodi"), TEXT("Pellicciaio"), TEXT("Lanaiolo") };
	static const TCHAR* GFamiglie[] = { TEXT("Pietranera"), TEXT("Salbruno"), TEXT("Mezzacorda"), TEXT("Lunafonda"), TEXT("del Guado"), TEXT("Sette Pozzi"), TEXT("Ferrovecchio"), TEXT("dell'Argano"), TEXT("Cenere"), TEXT("di Soglia") };
}

void AGolaGameMode::BuildBorgo(TSet<FIntPoint>& Used, TFunctionRef<void(FVector, FVector, const TCHAR*, const TCHAR*, FLinearColor)> House) {
	FRandomStream R(2611);
	PiazzePos.Empty(); PiazzeNomi.Empty(); Edicole.Empty(); BottegaPos.Empty(); CampiPos.Empty(); OrtiPos.Empty(); FarmHomes.Empty(); PrivateHomes.Empty(); ServiziPos.Empty();
	PiazzePos.Add(FVector(0, 900, 0)); PiazzeNomi.Add(TEXT("Piazza del Pozzo"));   // la piazza originale, attorno alla Gola
	auto Env = [](const TCHAR* N) { return GolaEnvMesh(N); };
	UStaticMesh* Casa = Env(TEXT("Soglia_Casa")); UStaticMesh* Baracca = Env(TEXT("Soglia_Baracca")); UStaticMesh* MStalla = Env(TEXT("Soglia_Stalla"));
	UStaticMesh* Staccionata = Env(TEXT("Soglia_Staccionata")); UStaticMesh* Bancarella = Env(TEXT("Soglia_Bancarella")); UStaticMesh* Pozzo = Env(TEXT("Soglia_Pozzo"));
	UStaticMesh* Lampione = Env(TEXT("Soglia_Lampione")); UStaticMesh* Carro = Env(TEXT("Soglia_Carro")); UStaticMesh* Statua = Env(TEXT("Pietra_Statua_1")); UStaticMesh* Candele = Env(TEXT("Candele"));
	// ---- istanze: una per tipo di pezzo
	int32 TexForza = 0;   // la texture da usare per la prossima istanza (0 = la sceglie il colore)
	auto MakeISM = [&](UStaticMesh* M, FLinearColor Col, bool bCollide, float Cull) -> UHierarchicalInstancedStaticMeshComponent* {
		AActor* H = GetWorld()->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!H) return nullptr;
		USceneComponent* Root = NewObject<USceneComponent>(H, TEXT("Root")); H->SetRootComponent(Root); Root->RegisterComponent();
		UHierarchicalInstancedStaticMeshComponent* I = NewObject<UHierarchicalInstancedStaticMeshComponent>(H); I->SetupAttachment(Root); I->SetStaticMesh(M);
		I->SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); I->SetCullDistances(0, Cull); I->SetCastShadow(Cull > 15000.f);
		I->RegisterComponent();
		if (BaseMat && (M == CubeMesh || M == CylMesh || M == SphereMesh)) { UMaterialInterface* Tm = M != SphereMesh ? TexMatFor(H, Col, FVector(4, 4, 1), TexForza) : nullptr; TexForza = 0;
			if (Tm) I->SetMaterial(0, Tm); else { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(BaseMat, H); D->SetVectorParameterValue("Color", Col); I->SetMaterial(0, D); } }
		FloorActors.Add(H); return I; };
	auto Mk = [&](UStaticMesh* M, UStaticMesh* Fall, FLinearColor Col, bool bCol, float Cull) { return MakeISM(M ? M : Fall, Col, bCol, Cull); };
	UHierarchicalInstancedStaticMeshComponent* ICasa = Mk(Casa, CubeMesh, FLinearColor(0.42f, 0.36f, 0.3f), true, 22000.f);
	UHierarchicalInstancedStaticMeshComponent* IBar = Mk(Baracca, CubeMesh, FLinearColor(0.3f, 0.26f, 0.22f), true, 16000.f);
	UHierarchicalInstancedStaticMeshComponent* IStalla = Mk(MStalla, CubeMesh, FLinearColor(0.35f, 0.24f, 0.14f), true, 22000.f);
	UHierarchicalInstancedStaticMeshComponent* IFence = Staccionata ? MakeISM(Staccionata, FLinearColor::White, true, 9000.f) : nullptr;
	UHierarchicalInstancedStaticMeshComponent* IStall = Bancarella ? MakeISM(Bancarella, FLinearColor::White, true, 9000.f) : nullptr;
	UHierarchicalInstancedStaticMeshComponent* ITronco = MakeISM(CylMesh, FLinearColor(0.24f, 0.16f, 0.09f), true, 26000.f);
	UHierarchicalInstancedStaticMeshComponent* IChioma = MakeISM(SphereMesh, FLinearColor(0.16f, 0.3f, 0.12f), false, 26000.f);
	UHierarchicalInstancedStaticMeshComponent* IChioma2 = MakeISM(SphereMesh, FLinearColor(0.24f, 0.34f, 0.14f), false, 26000.f);   // frutteti: verde più chiaro
	UHierarchicalInstancedStaticMeshComponent* ICespuglio = MakeISM(SphereMesh, FLinearColor(0.18f, 0.28f, 0.12f), false, 7000.f);
	TexForza = 3; UHierarchicalInstancedStaticMeshComponent* IErba = MakeISM(CylMesh, FLinearColor(0.22f, 0.32f, 0.15f), false, 9000.f);
	TexForza = 3; UHierarchicalInstancedStaticMeshComponent* IOrto = MakeISM(CubeMesh, FLinearColor(0.2f, 0.36f, 0.14f), false, 9000.f);           // file di cavoli, rape, porri
	TexForza = 2; UHierarchicalInstancedStaticMeshComponent* ITerra = MakeISM(CubeMesh, FLinearColor(0.3f, 0.22f, 0.14f), false, 30000.f);          // terra lavorata, maggese
	UHierarchicalInstancedStaticMeshComponent* IGrano = MakeISM(CubeMesh, FLinearColor(0.72f, 0.6f, 0.3f), false, 30000.f);
	TexForza = 3; UHierarchicalInstancedStaticMeshComponent* IPrato = MakeISM(CubeMesh, FLinearColor(0.24f, 0.34f, 0.16f), false, 30000.f);
	UHierarchicalInstancedStaticMeshComponent* IFieno = MakeISM(CylMesh, FLinearColor(0.7f, 0.58f, 0.3f), true, 14000.f);
	TexForza = 4; UHierarchicalInstancedStaticMeshComponent* IPietra = MakeISM(CubeMesh, FLinearColor(0.55f, 0.53f, 0.5f), true, 16000.f);          // pavimenti delle piazze, vasche, muretti
	TexForza = 4; UHierarchicalInstancedStaticMeshComponent* IPavim = MakeISM(CubeMesh, FLinearColor(0.5f, 0.48f, 0.44f), false, 20000.f);
    // Un materiale condiviso per le travi, le staccionate di riserva e le piattaforme.
    // Mantieni TexMatFor se la copia locale non ha le texture del pontile.
    TexForza = 5;
    UHierarchicalInstancedStaticMeshComponent* ILegno = MakeISM(CubeMesh, FLinearColor(0.36f, 0.25f, 0.14f), true, 9000.f);
    if (ILegno)
    {
        extern UMaterialInterface* GcmPBR(UObject*, const TCHAR*, float, FLinearColor);
        if (UMaterialInterface* MzLegnoBorgo = GcmPBR(this, TEXT("medieval_wood"), 160.f, FLinearColor(0.68f, 0.56f, 0.43f)))
            ILegno->SetMaterial(0, MzLegnoBorgo);
    }
	UHierarchicalInstancedStaticMeshComponent* IAcqua = MakeISM(CubeMesh, FLinearColor(0.08f, 0.14f, 0.18f), false, 12000.f);
	UHierarchicalInstancedStaticMeshComponent* IAnimale = MakeISM(CubeMesh, FLinearColor(0.82f, 0.8f, 0.74f), false, 8000.f);         // pecore e galline (sagome finché non ci sono i modelli)
	TexForza = 1; UHierarchicalInstancedStaticMeshComponent* IStrada = MakeISM(CubeMesh, FLinearColor(0.34f, 0.28f, 0.2f), false, 40000.f);
	auto Add = [](UHierarchicalInstancedStaticMeshComponent* I, const FVector& P, const FVector& S, float Yaw = 0.f) { if (I) I->AddInstance(FTransform(FRotator(0, Yaw, 0), P, S)); };
	// le case vere del borgo (montate dal kit Quaternius in Blender): se non ci sono ancora, si usa la casa vecchia
	auto Mx = [&](const TCHAR* N) { UStaticMesh* M = Env(N); return M ? M : Casa; };
	UStaticMesh* MSchiera = Mx(TEXT("Borgo_Schiera")); UStaticMesh* MBifam = Mx(TEXT("Borgo_Bifamiliare")); UStaticMesh* MBottega = Mx(TEXT("Borgo_Bottega"));
	UStaticMesh* MPalazz = Mx(TEXT("Borgo_Palazzetto")); UStaticMesh* MContad = Mx(TEXT("Borgo_Contadino")); UStaticMesh* MCasetta = Mx(TEXT("Borgo_Casetta"));
	UHierarchicalInstancedStaticMeshComponent* ISchiera = Mk(MSchiera, CubeMesh, FLinearColor(0.42f, 0.36f, 0.3f), true, 24000.f); UHierarchicalInstancedStaticMeshComponent* IBifam = Mk(MBifam, CubeMesh, FLinearColor(0.42f, 0.36f, 0.3f), true, 24000.f);
	UHierarchicalInstancedStaticMeshComponent* IBottega = Mk(MBottega, CubeMesh, FLinearColor(0.42f, 0.36f, 0.3f), true, 24000.f); UHierarchicalInstancedStaticMeshComponent* IPalazz = Mk(MPalazz, CubeMesh, FLinearColor(0.42f, 0.36f, 0.3f), true, 26000.f);
	UHierarchicalInstancedStaticMeshComponent* IContad = Mk(MContad, CubeMesh, FLinearColor(0.42f, 0.36f, 0.3f), true, 24000.f); UHierarchicalInstancedStaticMeshComponent* ICasetta = Mk(MCasetta, CubeMesh, FLinearColor(0.42f, 0.36f, 0.3f), true, 22000.f);
	// la natura vera (Stylized Nature MegaKit, Quaternius): alberi, cespugli, erba, rocce. Se mancano, forme semplici.
	TArray<UHierarchicalInstancedStaticMeshComponent*> NatAlberi, NatFrutto, NatCespugli, NatErba, NatRocce;
	auto Nat = [&](TArray<UHierarchicalInstancedStaticMeshComponent*>& Arr, std::initializer_list<const TCHAR*> Nomi, bool bCol, float Cull) { for (const TCHAR* N : Nomi) if (UStaticMesh* M = Env(*FString::Printf(TEXT("Natura_%s"), N))) Arr.Add(MakeISM(M, FLinearColor::White, bCol, Cull)); };
	Nat(NatAlberi, { TEXT("CommonTree_1"), TEXT("CommonTree_2"), TEXT("CommonTree_3"), TEXT("CommonTree_4"), TEXT("CommonTree_5"), TEXT("Pine_1"), TEXT("Pine_2") }, true, 30000.f);
	Nat(NatFrutto, { TEXT("CommonTree_5"), TEXT("CommonTree_2") }, true, 26000.f);
	Nat(NatCespugli, { TEXT("Bush_Common"), TEXT("Bush_Common_Flowers"), TEXT("Plant_1_Big"), TEXT("Fern_1") }, false, 9000.f);
	Nat(NatErba, { TEXT("Grass_Common_Tall"), TEXT("Grass_Wispy_Tall"), TEXT("Flower_3_Group"), TEXT("Flower_4_Group") }, false, 7000.f);
	Nat(NatRocce, { TEXT("Rock_Medium_1"), TEXT("Rock_Medium_2"), TEXT("Rock_Medium_3") }, true, 30000.f);
	bool bAbeteVero = false;
	{ /* (21 nov) Brendon: "al posto della vegetazione e dei massi ci sono piramidi stilizzate, rendi il paesaggio realistico". Il kit Stylized Nature (Quaternius)
	     era in stile cartone: abeti a cono e chiome tonde. Ora alberi, cespugli, erba e rocce fotografici (Poly Haven; abete con Nanite). gola.NaturaVera 0 = vecchio kit. */
	  static IConsoleVariable* MzCvNv = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.NaturaVera"), 1, TEXT("1 = alberi, cespugli, erba e rocce fotografici"), ECVF_Default);
	  if (MzCvNv->GetInt() != 0) {
		extern UStaticMesh* GolaMeshPH(const FString& Id);
		if (UStaticMesh* MzFir = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Natura/SM_Abete_C_LOD.SM_Abete_C_LOD"), nullptr, LOAD_NoWarn | LOAD_Quiet)) if ([&]() { extern void GolaAbeteLOD(UStaticMesh*); GolaAbeteLOD(MzFir); return true; }())
			if (UHierarchicalInstancedStaticMeshComponent* MzI = MakeISM(MzFir, FLinearColor::White, false, 32000.f)) { MzI->MinLOD = 2; MzI->MarkRenderStateDirty();   /* (22 nov) in città mai il LOD0 da 505k triangoli: gli aghi di 5 abeti vicini costavano 19 ms di scheda */ NatAlberi.Reset(); NatFrutto.Reset(); NatAlberi.Add(MzI); bAbeteVero = true; }
		auto MzSostituisci = [&](TArray<UHierarchicalInstancedStaticMeshComponent*>& Arr, std::initializer_list<const TCHAR*> Ids, bool bCol, float Cull) {
			TArray<UHierarchicalInstancedStaticMeshComponent*> Nuovi; for (const TCHAR* Id : Ids) if (UStaticMesh* M = GolaMeshPH(Id)) if (UHierarchicalInstancedStaticMeshComponent* I = MakeISM(M, FLinearColor::White, bCol, Cull)) Nuovi.Add(I);
			if (Nuovi.Num()) Arr = Nuovi; };
		MzSostituisci(NatCespugli, { TEXT("shrub_01"), TEXT("shrub_02"), TEXT("shrub_03"), TEXT("shrub_04"), TEXT("fern_02") }, false, 9000.f);
		MzSostituisci(NatErba, { TEXT("grass_medium_01"), TEXT("grass_medium_02"), TEXT("nettle_plant") }, false, 7000.f);
		MzSostituisci(NatRocce, { TEXT("rock_moss_set_01"), TEXT("rock_moss_set_02"), TEXT("boulder_01"), TEXT("namaqualand_boulder_02") }, true, 30000.f);
		UE_LOG(LogTemp, Log, TEXT("[Gola] natura vera: abete %d, cespugli %d, erbe %d, rocce %d"), bAbeteVero ? 1 : 0, NatCespugli.Num(), NatErba.Num(), NatRocce.Num()); } }
	int32 NatI = 0;
	auto Tree = [&](const FVector& P, float Sc, bool bFrutto) {   // albero: quello vero se c'è, sennò tronco + due chiome sfalsate
		{ extern bool GolaStagnoDentro(float, float, float); if (GolaStagnoDentro(P.X, P.Y, 350.f)) return; }   /* niente alberi nell acqua dello stagno */
		TArray<UHierarchicalInstancedStaticMeshComponent*>& Ar = bFrutto && NatFrutto.Num() ? NatFrutto : NatAlberi;
		if (Ar.Num() && bAbeteVero && ((NatI++) % 2 == 1)) { if (NatCespugli.Num()) Add(NatCespugli[NatI % NatCespugli.Num()], P, FVector(Sc * 1.4f), (NatI * 37) % 360); return; }   /* (22 nov) un abete su due diventa un cespuglio: gli aghi mascherati costavano 10 ms di scheda */
		if (Ar.Num()) { Add(Ar[(NatI++) % Ar.Num()], P, FVector(Sc * (bAbeteVero ? 0.55f : 1.f) * (bFrutto ? 0.75f : 1.f)), (NatI * 53) % 360); return; }   /* l abete vero e alto 14,5 m */
		Add(ITronco, P + FVector(0, 0, 160 * Sc), FVector(0.35f, 0.35f, 3.2f) * Sc);
		Add(bFrutto ? IChioma2 : IChioma, P + FVector(0, 0, 380 * Sc), FVector(3.0f, 3.0f, 2.6f) * Sc);
		Add(bFrutto ? IChioma2 : IChioma, P + FVector(60, -40, 470 * Sc), FVector(2.0f, 2.0f, 1.8f) * Sc); };
	auto Bush = [&](const FVector& P, float Sc) { { extern bool GolaStagnoDentro(float, float, float); if (GolaStagnoDentro(P.X, P.Y, 250.f)) return; } if (NatCespugli.Num()) { Add(NatCespugli[(NatI++) % NatCespugli.Num()], P, FVector(Sc * 0.8f), (NatI * 71) % 360); return; } Add(ICespuglio, P + FVector(0, 0, 40 * Sc), FVector(1.2f, 1.2f, 0.9f) * Sc); };
	auto Grass = [&](const FVector& P, float Sc) { if (NatErba.Num()) { for (int32 g = 0; g < 4; g++) Add(NatErba[(NatI++) % NatErba.Num()], P + FVector((g % 2) * 120.f * Sc - 60.f, (g / 2) * 120.f * Sc - 60.f, -45), FVector(0.45f), (NatI * 97) % 360); return; } Add(IErba, P + FVector(0, 0, -46), FVector(3.f * Sc, 3.f * Sc, 0.04f)); };
	/* (20 nov) le case vere: generate pezzo per pezzo (GolaCasaProc.cpp) al posto dei modelli del vecchio kit; gola.CaseProc 0 = vecchio kit */
	extern bool GolaCasaKit(UWorld* W, TArray<AActor*>& FloorActors, UObject* Outer, UStaticMesh* Cubo, UMaterialInterface* MatBase); extern void GolaCasaLotto(int32 Tipo, const FVector& P, float Yaw, uint32 Seme);
	static IConsoleVariable* MzCvCase = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.CaseProc"), 1, TEXT("Case di Soglia generate (1) o vecchio kit (0)"), ECVF_Default);
	const bool bCaseProc = MzCvCase && MzCvCase->GetInt() != 0 && GolaCasaKit(GetWorld(), FloorActors, this, CubeMesh, BaseMat);
	auto HouseInst = [&](UHierarchicalInstancedStaticMeshComponent* I, UStaticMesh* M, const FVector& P, const FVector& S, float Yaw) {
		if (bCaseProc) { const int32 MzT = I == ISchiera ? 0 : I == IBifam ? 1 : I == IBottega ? 2 : I == IPalazz ? 3 : I == ICasetta ? 4 : I == IContad ? 5 : I == IBar ? 6 : I == ICasa ? 7 : -1;
			if (MzT >= 0) { GolaCasaLotto(MzT, P, Yaw, GetTypeHash(FIntPoint((int32)P.X, (int32)P.Y))); return; } }
		if (M && I) { const uint32 Hh = GetTypeHash(FIntPoint((int32)P.X, (int32)P.Y)); auto Rn = [&](int32 k) { return ((Hh >> (k * 5)) & 31) / 31.f - 0.5f; };   /* (14 nov) case un po fuori squadra e di misure diverse: niente borgo stampato */
			I->AddInstance(FTransform(FRotator(Rn(0) * 1.6f, Yaw + Rn(1) * 5.f, Rn(2) * 1.4f), P + FVector(0, 0, -6.f), S * FVector(1.f + Rn(3) * 0.12f, 1.f + Rn(4) * 0.1f, 1.f + Rn(5) * 0.16f))); } else if (M) Add(I, P, S, Yaw); else Add(I, P + FVector(0, 0, 140.f * S.Z), FVector(5.5f * S.X, 4.5f * S.Y, 2.8f * S.Z), Yaw); };
	auto Orto = [&](const FVector& C, float W, float L) {   // orto: terra scura + file di verdura
		Add(ITerra, C + FVector(0, 0, -47), FVector(W / 100.f, L / 100.f, 0.04f));
		for (float y = -L * 0.4f; y <= L * 0.4f; y += 110.f) Add(IOrto, C + FVector(0, y, -38), FVector(W * 0.85f / 100.f, 0.35f, 0.18f)); OrtiPos.Add(C); };
	auto Recinto = [&](const FVector& C, float Hx, float Hy) {   // staccionata attorno a un rettangolo
		if (!IFence) { for (int32 s = 0; s < 4; s++) Add(ILegno, C + (s < 2 ? FVector(0, s ? Hy : -Hy, 50) : FVector(s == 2 ? Hx : -Hx, 0, 50)), s < 2 ? FVector(Hx / 50.f, 0.08f, 1.f) : FVector(0.08f, Hy / 50.f, 1.f)); return; }
		for (float x = -Hx; x < Hx; x += 300.f) { Add(IFence, C + FVector(x + 150, Hy, 0), FVector(1)); Add(IFence, C + FVector(x + 150, -Hy, 0), FVector(1)); }
		for (float y = -Hy; y < Hy; y += 300.f) { Add(IFence, C + FVector(Hx, y + 150, 0), FVector(1), 90.f); Add(IFence, C + FVector(-Hx, y + 150, 0), FVector(1), 90.f); } };
	auto Cartello = [&](const FVector& P, const FString& Kind, const FString& Label) {
		AActor* M = Prop(CubeMesh, P + FVector(0, 0, 70), FVector(0.5f, 0.12f, 1.0f), FLinearColor(0.3f, 0.22f, 0.12f), false); if (M) Interactables.Add({M, Kind, Label}); return M; };

	// ---- 1) PIAZZE
	for (const FPiazzaDef& Pz : GPiazze) {
		const FVector C = BPol(Pz.Rr, Pz.Aa); PiazzePos.Add(C); PiazzeNomi.Add(Pz.Nome);
		Add(IPavim, C + FVector(0, 0, -46), FVector(19.f, 19.f, 0.05f));
		for (int32 t = 0; t < 4; t++) { const FVector K = C + FVector((t & 1) ? 780.f : -780.f, (t & 2) ? 780.f : -780.f, 0); Tree(K, R.FRandRange(0.9f, 1.15f), false); Add(ILegno, K + FVector(0, (t & 2) ? -170.f : 170.f, 25), FVector(1.6f, 0.4f, 0.45f)); }   // alberi agli angoli e panche sotto
		for (int32 l = 0; l < 2; l++) { const FVector Lp = C + FVector(l ? 520.f : -520.f, 0, 0); if (Lampione) Prop(Lampione, Lp, FVector(1), FLinearColor(1, 1, 1, 0)); else Prop(CylMesh, Lp + FVector(0, 0, 160), FVector(0.15f, 0.15f, 3.2f), FLinearColor(0.15f, 0.15f, 0.15f)); }
		switch (Pz.Tipo) {
		case 0: { Add(IPietra, C + FVector(0, 0, 60), FVector(2.4f, 2.4f, 1.2f));
            extern float GolaTerrenoAltezza(float, float);
            extern AActor* GolaStatuaArdovan(AGolaGameMode*, const FVector&);
            const FVector PiediRe = C + FVector(0., 0., GolaTerrenoAltezza(C.X, C.Y) + 120.);
            if (!GolaStatuaArdovan(this, PiediRe))
            {
                if (Statua) Prop(Statua, C + FVector(0, 0, 120), FVector(1.4f), FLinearColor(1, 1, 1, 0)); else Prop(CylMesh, C + FVector(0, 0, 300), FVector(0.8f, 0.8f, 3.6f), FLinearColor(0.6f, 0.6f, 0.58f));
            }
			Add(ILegno, C + FVector(-600, 450, 160), FVector(0.25f, 0.25f, 3.2f)); Add(ILegno, C + FVector(-480, 450, 160), FVector(0.25f, 0.25f, 3.2f)); Add(ILegno, C + FVector(-540, 450, 330), FVector(1.6f, 0.25f, 0.25f));   // la forca, vuota
			Cartello(C + FVector(0, -300, 0), TEXT("luogo:statua"), TEXT("Statua di Re Ardovan I, che accese la Fiamma")); break; }
		case 1: { for (int32 k = 0; k < 4; k++) Add(IPietra, C + FVector((k & 1) ? 450.f : -450.f, (k & 2) ? 350.f : -350.f, 200), FVector(0.5f, 0.5f, 4.f)); Add(ILegno, C + FVector(0, 0, 420), FVector(10.f, 8.f, 0.3f));   // loggia del mercato coperto
			if (IStall) for (int32 k = 0; k < 6; k++) Add(IStall, C + FVector(-300 + (k % 3) * 300, k < 3 ? -180.f : 180.f, 0), FVector(1)); if (Carro) Prop(Carro, C + FVector(650, -600, 0), FVector(1), FLinearColor(1, 1, 1, 0)); break; }
		case 2: { Add(ILegno, C + FVector(0, 0, 90), FVector(0.3f, 0.3f, 1.8f)); Add(ILegno, C + FVector(0, 0, 165), FVector(1.4f, 0.2f, 0.3f));   // gogna: palo e asse coi tre buchi
			Add(IPietra, C + FVector(0, 0, 10), FVector(2.f, 2.f, 0.2f)); Cartello(C + FVector(200, -150, 0), TEXT("luogo:gogna"), TEXT("La gogna. Qui si espone chi ha rubato poco o parlato troppo.")); break; }
		case 3: { if (Pozzo) Prop(Pozzo, C, FVector(1), FLinearColor(1, 1, 1, 0)); else Add(IPietra, C + FVector(0, 0, 50), FVector(1.6f, 1.6f, 1.f)); Add(ILegno, C + FVector(500, 400, 60), FVector(2.f, 1.f, 1.2f)); break; }   // pozzo e mucchio di legna per le forge
		default: { Add(IPietra, C + FVector(0, 0, 25), FVector(4.f, 4.f, 0.5f)); Add(IAcqua, C + FVector(0, 0, 40), FVector(3.6f, 3.6f, 0.05f)); Add(IPietra, C + FVector(0, 0, 120), FVector(0.6f, 0.6f, 2.f)); break; }   // fontana
		}
	}
	// ---- 2) SERVIZI DEL BORGO
	for (const FServDef& Sv : GServizi) {
		const FVector C = BPol(Sv.Rr, Sv.Aa); ServiziPos.Add(C);
		switch (Sv.Tipo) {
		case 0: HouseInst(IStalla, MStalla, C, FVector(2.2f, 2.0f, 2.2f), 0.f); for (int32 k = 0; k < 6; k++) Add(IFieno, C + FVector(-700 + k * 280, -800, 70), FVector(1.2f, 1.2f, 1.4f)); break;
		case 1: Add(IPietra, C + FVector(0, 0, 40), FVector(9.f, 3.f, 0.8f)); Add(IAcqua, C + FVector(0, 0, 70), FVector(8.6f, 2.6f, 0.05f)); for (int32 k = 0; k < 4; k++) Add(IPietra, C + FVector(-380 + k * 250, 0, 220), FVector(0.4f, 0.4f, 3.f)); Add(ILegno, C + FVector(0, 0, 380), FVector(11.f, 4.f, 0.25f)); break;
		case 2: HouseInst(ICasa, Casa, C, FVector(1.f, 1.f, 0.9f), 0.f); Add(IPietra, C + FVector(450, -300, 90), FVector(2.f, 2.f, 1.8f)); Add(ILegno, C + FVector(-450, -350, 50), FVector(2.f, 1.f, 1.f)); break;
		case 3: Add(IPietra, C + FVector(0, 0, 200), FVector(5.f, 7.f, 4.f)); Add(IPietra, C + FVector(0, 400, 550), FVector(1.2f, 1.2f, 3.f)); if (Candele) Prop(Candele, C + FVector(0, -420, 0), FVector(1), FLinearColor(1, 1, 1, 0)); break;
		case 4: Add(IPietra, C + FVector(0, 0, 160), FVector(4.f, 4.f, 3.2f)); Add(IPietra, C + FVector(250, 250, 400), FVector(1.6f, 1.6f, 8.f)); Add(ILegno, C + FVector(-500, -350, 60), FVector(0.3f, 4.f, 1.2f)); break;   // posto di guardia con torretta e sbarra
		default: HouseInst(IStalla, MStalla, C, FVector(1.6f, 1.4f, 1.6f), 90.f); for (int32 k = 0; k < 5; k++) Add(ITronco, C + FVector(-500, -400 + k * 70, 30 + (k % 2) * 60), FVector(0.3f, 0.3f, 3.f)); break;
		}
		Cartello(C + (Sv.Tipo == 3 ? FVector(120, -510, 0) : FVector(0, -1000.f, 0)), FString(TEXT("luogo:servizio")), FString::Printf(TEXT("%s — %s"), Sv.Nome, Sv.Desc));
		CityDoors.Add(FString(Sv.Nome), C + (Sv.Tipo == 3 ? FVector(0, -630, 0) : FVector(0, -900.f, 0)));
	}
	// ---- 3) LA GOLA AL CENTRO (come Orth attorno all'Abisso): la voragine, l'orlo, le piattaforme sul vuoto, gli argani dei Discensori
	const FVector GC = GolaVoragine; const float RG = GolaRaggio; const float RMura = 19500.f;
	{ /* (14 nov) disco nero del fondo tolto: era un cerchio perfetto visibile; ora il tubo di roccia si chiude a imbuto */   // il nero del fondo, che non si vede mai (13 nov: a 45 m, non più a livello del terreno)
	  { extern void GolaVoragineCostruisci(UWorld* W, FVector GC, float RG, TArray<AActor*>& FloorActors, UMaterialInterface* MatRoccia); UMaterialInstanceDynamic* MzBuio = BaseMat ? UMaterialInstanceDynamic::Create(BaseMat, this) : nullptr; if (MzBuio) MzBuio->SetVectorParameterValue("Color", FLinearColor(0.012f, 0.0105f, 0.01f)); { extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta); UMaterialInterface* MzParete = GcmPBR(this, TEXT("rock_wall_13"), 700.f, FLinearColor(0.42f, 0.38f, 0.35f));   /* (21 nov) le pareti del pozzo erano quasi nere e senza texture: dall orlo la Gola sembrava uno stagno piatto. Roccia vera, scurita: si vede la parete scendere */
	    GolaVoragineCostruisci(GetWorld(), GC, RG, FloorActors, MzParete ? MzParete : (UMaterialInterface*)MzBuio); } extern void GolaOrloExVoto(UWorld* W, const FVector& GC, float RG, TArray<AActor*>& FA); GolaOrloExVoto(GetWorld(), GC, RG, FloorActors); extern void GolaCanaleCascata(UWorld* W, const FVector& GC, float RG, TArray<AActor*>& FA); GolaCanaleCascata(GetWorld(), GC, RG, FloorActors);   /* (15 nov) ex voto e candele sull orlo */ }   /* (14 nov) parete di fondo quasi nera: fessure buie tra gli speroni */   /* (13 nov) la Gola rifatta: pareti fotografiche irregolari, speroni, catene, nebbia, respiro rosso (GolaVoragine.cpp) */
	  for (int32 a = 0; a < 0; a++) /* (13 nov) veli tolti: col sole sembravano un pavimento grigio */ Prop(CylMesh, GC + FVector(0, 0, -1600 - a * 900), FVector((RG - 600.f * (a + 1)) / 50.f, (RG - 600.f * (a + 1)) / 50.f, 0.05f), FLinearColor(0.008f, 0.0075f, 0.008f) * (3 - a), false);   /* (13 nov) veli di buio sempre più in basso (sotto 0.03 restano neri: sopra TexMatFor li vestiva di terra) */
	  for (int32 k = 0; k < 0; k++) { const float A = k / 64.f * 360.f;   /* (13 nov) lastre del pozzo tolte: ora pareti fotografiche */ const FVector D = (BPol(1.f, A) - BGola).GetSafeNormal2D(); const FVector Scw(3.f, 6.6f, 44.f); const FLinearColor Cw(0.04f, 0.036f, 0.034f);   /* (13 nov) la parete del pozzo: roccia verticale dal bordo del terreno fino al fondo (prima tra terra e veli si vedeva il cielo) */
		if (AActor* PozzoW = Prop(CubeMesh, GC + D * RG + FVector(0, 0, -2260), Scw, Cw, false)) { PozzoW->SetActorRotation(FRotator(0, A, 0));
			if (UMaterialInterface* Mw = TexMatFor(PozzoW, Cw, Scw, 21)) if (UStaticMeshComponent* Pc = PozzoW->FindComponentByClass<UStaticMeshComponent>()) Pc->SetMaterial(0, Mw); } }
	  const int32 NR = 96;
	  for (int32 k = 0; k < NR; k++) { const float A = k / (float)NR * 360.f; const FVector D = (BPol(1.f, A) - BGola).GetSafeNormal2D();
		const FVector Rp = GC + D * RG; (void)Rp;
		/* (20 nov) Brendon: "attorno alla Gola ci sono tutte le pietre: arrivando non capisci che e una gola, vedi un muro di sassi". Il parapetto era di 96 massi
		   alti 2-3 m. Ora: una staccionata bassa di legno sull'orlo (qui sotto, dopo il giro) e solo qualche sasso piccolo, fuori dal bordo: si vedono l'orlo e il vuoto. */
		if (NatRocce.Num() && k % 4 == 1 && FMath::Abs(FMath::FindDeltaAngleDegrees(A, 270.f)) > 7.f) Add(NatRocce[k % NatRocce.Num()], GC + D * (RG + 260.f + (k % 3) * 90.f) + FVector(0, 0, 10), FVector(0.45f + (k % 3) * 0.15f), A + k * 37.f);
		if (k % 12 == 6) {   // PIATTAFORMA di legno a sbalzo sul vuoto, con la ringhiera e una lanterna: da qui si guarda giù
			const FVector Pf = GC + D * (RG - 250.f);
			Add(ILegno, Pf + FVector(0, 0, 10), FVector(5.f, 3.f, 0.25f), A + 90.f);
			for (int32 s2 = -1; s2 <= 1; s2 += 2) Add(ILegno, Pf - D * 160.f + FVector(0, 0, -250), FVector(0.3f, 0.3f, 5.f), A + 90.f);
			Add(ILegno, Pf - D * 140.f + FVector(0, 0, 90), FVector(5.f, 0.12f, 0.12f), A + 90.f);
			{ const FVector MzTg(-D.Y, D.X, 0.f); for (int32 MzS = -1; MzS <= 1; MzS += 2) Add(ILegno, Pf + MzTg * (MzS * 245.f) + FVector(0, 0, 55), FVector(0.12f, 3.2f, 1.1f), A + 90.f); }   /* (21 nov) ringhiere ai lati della piattaforma: senza il vecchio muro di massi si cadeva nella Gola scendendo di lato (la prova a piedi e finita a -33 m) */
			if (Lampione) Prop(Lampione, Pf + D * 200.f, FVector(1), FLinearColor(1, 1, 1, 0)); }
		if (k % 24 == 18 && Carro) Prop(Carro, GC + D * (RG + 700.f), FVector(1), FLinearColor(1, 1, 1, 0)); }
	  { /* la staccionata dell'orlo: tratti da 3 m tangenti al bordo, aperta davanti alle piattaforme (hanno la loro ringhiera) */
		const float Rf = RG - 40.f; const int32 NF = FMath::CeilToInt(2.f * PI * Rf / 300.f);
		for (int32 f = 0; f < NF; f++) { const float MzAf = (f + 0.5f) / NF * 360.f; bool bVarco = false;
			for (int32 Mzk = 6; Mzk < NR; Mzk += 12) { const float MzAp = Mzk / (float)NR * 360.f; if (FMath::Abs(FMath::FindDeltaAngleDegrees(MzAf, MzAp)) < 2.6f) bVarco = true; }
			if (FMath::Abs(FMath::FindDeltaAngleDegrees(MzAf, 270.f)) < 3.6f) bVarco = true;   /* (22 nov) il varco del molo dei Discensori */
			if (bVarco) continue;
			const FVector MzDf = (BPol(1.f, MzAf) - BGola).GetSafeNormal2D(); const FVector MzPf = GC + MzDf * Rf;
			if (IFence) Add(IFence, MzPf + FVector(0, 0, -45), FVector(1.f, 1.f, 1.f), MzDf.Rotation().Yaw + 90.f);
			else Add(ILegno, MzPf + FVector(0, 0, 40), FVector(3.f, 0.1f, 1.f), MzDf.Rotation().Yaw + 90.f); } }
	  // gli argani dei Discensori sull'orlo (quello vero, con la gru, è a sud, sulla Piazza del Pozzo)
	  if (UStaticMesh* Gru = Env(TEXT("Argano_Marcio"))) for (float A : { 30.f, 150.f, 210.f, 330.f }) { AActor* X = Prop(Gru, GC + (BPol(1.f, A) - BGola).GetSafeNormal2D() * (RG + 350.f), FVector(1), FLinearColor(1, 1, 1, 0)); if (X) X->SetActorRotation(FRotator(0, A + 180.f, 0)); }
	  Cartello(GC + FVector(RG + 900.f, 0, 0), TEXT("luogo:servizio"), TEXT("L'orlo della Gola — Nessuno ne ha mai visto il fondo. Il Concilio dice che è una miniera. Il vento che sale dice altro.")); }
	// ---- 4) STRADE: quattro radiali dalle porte all'orlo, due anulari (la Via dell'Orlo dei vicoli e il Cerchio dei mercati)
	const float AnelloA = 9850.f, AnelloB = 14350.f;
	/* (22 nov) SOGLIA A SPIRALE (Brendon: "come Uzumaki, un buco nero che risucchia"): le quattro strade non sono piu raggi ma bracci di spirale logaritmica.
	   Partono dall orlo a sud (il molo dei Discensori), ovest (la balza delle corde), nord ed est, e girando salgono fino al margine della citta.
	   Angolo del braccio = angolo all orlo + Spir(r); la spirale taglia i raggi sempre con lo stesso angolo (circa 44 gradi). */
	const float MzSpTw = 55.f; auto Spir = [RG, MzSpTw](float Rq) { return MzSpTw * FMath::Loge(FMath::Max(Rq, RG) / RG); };
	const float MzSpAlfa = FMath::RadiansToDegrees(FMath::Atan(FMath::DegreesToRadians(MzSpTw)));
	extern bool GolaStradeNastro(); const bool MzNastro = GolaStradeNastro();   /* (22 nov) strade a nastro continuo (GolaStrade.cpp): niente lastre */
	if (!MzNastro) for (float A : { 0.f, 90.f, 180.f, 270.f }) for (float r = RG + 300.f; r < RMura + 9000.f; r += 1000.f * FMath::Cos(FMath::DegreesToRadians(MzSpAlfa))) Add(IStrada, BPol(r, A + Spir(r)) + FVector(0, 0, -49), FVector(4.f, 10.5f, 0.04f), A + Spir(r) + MzSpAlfa + 90.f);
	if (!MzNastro) for (float A : { 45.f, 135.f, 225.f, 315.f }) for (float r = RG + 300.f; r < RMura - 600.f; r += 1000.f * FMath::Cos(FMath::DegreesToRadians(MzSpAlfa))) Add(IStrada, BPol(r, A + Spir(r)) + FVector(0, 0, -49), FVector(2.8f, 10.5f, 0.04f), A + Spir(r) + MzSpAlfa + 90.f);   /* i vicoli a spirale tra un braccio e l altro */
	if (!MzNastro) for (float Rr : { AnelloA, AnelloB }) { const int32 N = FMath::CeilToInt(2.f * PI * Rr / 1000.f); for (int32 k = 0; k < N; k++) Add(IStrada, BPol(Rr, k * 360.f / N) + FVector(0, 0, -49), FVector(10.5f, 4.f, 0.04f), k * 360.f / N + 90.f); }
	auto SuStrada = [&](const FVector& P, float Margine) {
		const FVector Dv = P - BGola; const float Rr = Dv.Size2D(); const float A = FMath::RadiansToDegrees(FMath::Atan2(Dv.Y, Dv.X));
		for (float Ar : { 0.f, 90.f, 180.f, 270.f, 45.f, 135.f, 225.f, 315.f }) if (FMath::Abs(FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(A, Ar + Spir(Rr)))) * Rr * FMath::Cos(FMath::DegreesToRadians(MzSpAlfa)) < (FMath::Fmod(Ar, 90.f) > 1.f ? 330.f : 450.f) + Margine && (FMath::Fmod(Ar, 90.f) < 1.f || Rr < RMura - 600.f)) return true;   /* distanza dal braccio di spirale */
		return FMath::Abs(Rr - AnelloA) < 300.f + Margine || FMath::Abs(Rr - AnelloB) < 300.f + Margine; };
	// ---- 5) LA CORTE: le mura cingono solo il quartiere dei nobili, attorno al castello (a nord-est, sul cerchio esterno).
	//         Il resto della città è aperto: dalle strade radiali si esce nei campi da ogni parte. Una porta sola, verso la Gola, con le guardie
	const FVector Corte = BPol(24000.f, 100.f); const float RCorte = 9700.f;   // tre volte l'area di prima; il centro è spinto in fuori così le mura non tagliano le botteghe del Cerchio
	{ const FVector Dg = (BGola - Corte).GetSafeNormal2D(); const float AP = FMath::RadiansToDegrees(FMath::Atan2(Dg.Y, Dg.X));
	  const int32 N = FMath::CeilToInt(2.f * PI * RCorte / 1200.f);
	  for (int32 k = 0; k < N; k++) { const float A = k * 360.f / N; float Dd = FMath::Abs(FMath::FindDeltaAngleDegrees(A, AP)); if (Dd * PI / 180.f * RCorte < 750.f) continue;   // il varco della porta
		if (SuStrada(Corte + FVector(FMath::Cos(FMath::DegreesToRadians(A)), FMath::Sin(FMath::DegreesToRadians(A)), 0) * RCorte, 250.f)) continue;   // dove passa una strada, un varco con le guardie
		const FVector Wp = Corte + FVector(FMath::Cos(FMath::DegreesToRadians(A)), FMath::Sin(FMath::DegreesToRadians(A)), 0) * RCorte;
		if (FVector::Dist2D(Wp, BGola) > RMura + 4500.f) continue;   /* (21 nov) sulle montagne niente mura: salivano il monte a lastre bianche. La Corte e chiusa dalla roccia */
		/* (21 nov) sul pendio i segmenti erano appoggiati ognuno alla sua quota: una scalinata di blocchi bianchi che saliva sul monte. Ora ogni tratto si inclina
		   tra le quote dei suoi due capi, sporge un po' sul vicino e affonda sotto terra quanto serve (il passaggio del terreno non li tocca: GolaNoTerreno) */
		extern float GolaTerrenoAltezza(float X, float Y);
		const float MzYw = A + 90.f; const FVector MzXd(FMath::Cos(FMath::DegreesToRadians(MzYw)), FMath::Sin(FMath::DegreesToRadians(MzYw)), 0.f);
		const float MzH1 = GolaTerrenoAltezza(Wp.X + MzXd.X * 630.f, Wp.Y + MzXd.Y * 630.f), MzH0 = GolaTerrenoAltezza(Wp.X - MzXd.X * 630.f, Wp.Y - MzXd.Y * 630.f);
		const float MzPitch = FMath::RadiansToDegrees(FMath::Atan2(MzH1 - MzH0, 1260.f)); const float MzAff = 150.f + FMath::Abs(MzH1 - MzH0) * 0.3f;
		if (AActor* W = Prop(CubeMesh, FVector(Wp.X, Wp.Y, (MzH0 + MzH1) * 0.5f + 450.f - MzAff * 0.5f), FVector(13.4f, 2.f, 9.f + MzAff / 100.f), FLinearColor(0.5f, 0.47f, 0.42f))) { W->SetActorRotation(FRotator(MzPitch, MzYw, 0)); W->Tags.Add(TEXT("GolaNoTerreno"));
			{ extern UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta); static UMaterialInterface* MzMura = nullptr; if (!MzMura) { MzMura = GcmPBR(GetTransientPackage(), TEXT("castle_wall_slates"), 260.f, FLinearColor(0.42f, 0.41f, 0.39f)); if (MzMura) MzMura->AddToRoot(); }   /* (20 nov) mura di pietra vecchia, non bianche */
			  if (MzMura) if (UStaticMeshComponent* Wc = W->FindComponentByClass<UStaticMeshComponent>()) Wc->SetMaterial(0, MzMura); } }
		if (k % 6 == 0) Prop(CylMesh, Wp + FVector(0, 0, 650), FVector(3.6f, 3.6f, 13.f), FLinearColor(0.46f, 0.43f, 0.38f)); }   // le torri
	  const FVector Pt = Corte + Dg * RCorte; const FVector Lt(-Dg.Y, Dg.X, 0);
	  for (int32 t = -1; t <= 1; t += 2) { Prop(CylMesh, Pt + Lt * (t * 820.f) + FVector(0, 0, 750), FVector(4.5f, 4.5f, 15.f), FLinearColor(0.46f, 0.43f, 0.38f));   // i torrioni della porta
		if (UStaticMesh* Bn = Env(TEXT("Gend_Banner_2"))) if (AActor* X = Prop(Bn, Pt + Lt * (t * 820.f) + Dg * 260.f + FVector(0, 0, 500), FVector(1.6f), FLinearColor(1, 1, 1, 0))) X->SetActorRotation(FRotator(0, AP + 90.f, 0)); }
	  Prop(CubeMesh, Pt + FVector(0, 0, 1250), FVector(2.2f, 18.f, 2.f), FLinearColor(0.46f, 0.43f, 0.38f))->SetActorRotation(FRotator(0, AP, 0));   // l'arco sopra la porta
	  CityDoors.Add(TEXT("porta_corte"), Pt + Dg * 300.f);
	  Cartello(Pt + Dg * 700.f + Lt * 500.f, TEXT("luogo:servizio"), TEXT("La Corte — il quartiere dei nobili, attorno al castello. Le guardie lasciano passare chi ha affari a palazzo"));
	  // le uscite verso la campagna restano dove finiscono le quattro strade (niente mura: solo un cippo)
	  const float Porte[4] = { 90.f, 270.f, 0.f, 180.f };
	  for (int32 s2 = 0; s2 < 4; s2++) { Prop(CylMesh, BPol(RMura, Porte[s2] + Spir(RMura) + 2.5f) + FVector(0, 0, 90), FVector(0.8f, 0.8f, 1.8f), FLinearColor(0.45f, 0.42f, 0.38f)); CityDoors.Add(FString::Printf(TEXT("porta_%d"), s2), BPol(RMura, Porte[s2] + Spir(RMura))); } }
	// ---- 6) I LOTTI, ad anelli: più sei vicino alla Gola più sei povero. Le case guardano la voragine.
	TArray<TPair<FVector, float>> Occ;   // edifici speciali, piazze, servizi: lì non si costruisce
	for (const auto& Kv : CityDoors) if (!Kv.Key.StartsWith(TEXT("porta_"))) { static const TSet<FString> Grandi = { TEXT("arena"), TEXT("giardini"), TEXT("cimitero"), TEXT("caserma"), TEXT("addestramento"), TEXT("stalla_grande"), TEXT("mulino"), TEXT("teatro"), TEXT("tempio") };
		Occ.Add({ Kv.Value + FVector(0, 600, 0), Kv.Key == TEXT("castello") ? 2600.f : Grandi.Contains(Kv.Key) ? 1600.f : 1100.f }); }   // le botteghe del Cerchio sono piccole: tra l'una e l'altra resta posto per le case del popolo
	for (const FVector& P : PiazzePos) Occ.Add({ P, 1300.f }); for (const FVector& P : ServiziPos) Occ.Add({ P, 1100.f });
	auto Libero = [&](const FVector& P) { if (FMath::Abs(P.X) < 4200.f && P.Y > -3800.f && P.Y < 4600.f) return false;   // la piazza vecchia, attorno all'Argano
		if (FMath::Abs(FVector::Dist2D(P, Corte) - RCorte) < 900.f) return false;   // le mura della Corte
		for (const auto& O : Occ) if (FVector::DistSquared2D(O.Key, P) < O.Value * O.Value) return false; return !SuStrada(P, 300.f); };
	int32 Botteghe = 0, Private = 0, Homes = 0, Anello = 0;
	static TArray<FString> PrivLabels, PrivKinds; PrivLabels.Empty(); PrivKinds.Empty(); PrivLabels.Reserve(16); PrivKinds.Reserve(16);
	auto Home = [&](const FVector& P) { CityHomes.Add(P); Homes++; };
	for (float r = RG + 1500.f; r < RMura - 1100.f; r += 1450.f, Anello++) {
		const int32 N = FMath::Max(8, FMath::FloorToInt(2.f * PI * r / 1850.f));
		for (int32 k = 0; k < N; k++) {
			const float A = (k + (Anello % 2) * 0.5f) * 360.f / N + Spir(r); const FVector P = BPol(r, A); if (!Libero(P)) continue;
			const FVector Dc = (BGola - P).GetSafeNormal2D(); const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Dc.X, -Dc.Y)) + 18.f;   // la porta (-Y del modello) verso la Gola
			const float Roll = R.FRand();
			if (r < AnelloA) {   // I VICOLI BASSI: baracche addossate tutt'intorno all'orlo, panni stesi, niente verde
				for (int32 q = -1; q <= 1; q += 2) { const FVector Pq = P + FVector(-Dc.Y, Dc.X, 0) * (q * 420.f); HouseInst(IBar, Baracca, Pq, FVector(R.FRandRange(0.8f, 1.f)), Yaw + R.FRandRange(-12.f, 12.f)); Home(Pq + Dc * 330.f); }
				if (Roll < 0.3f) Add(ILegno, P - Dc * 300.f + FVector(0, 0, 220), FVector(7.f, 0.04f, 0.6f), Yaw);   // il filo dei panni tra una baracca e l'altra
				continue; }
			const bool bCorte = FVector::DistSquared2D(P, Corte) < RCorte * RCorte;
			if (!bCorte && r > RMura - 2600.f && Roll < 0.45f) {   // ai margini della città, fuori dalla Corte: le fattorie e i campi
				HouseInst(IContad, MContad, P, FVector(1), Yaw); Home(P + Dc * 500.f); FarmHomes.Add(P + Dc * 500.f); Recinto(P - Dc * 800.f, 400.f, 300.f); continue; }
			if (r < AnelloB || !bCorte) {   // IL POPOLO: case a schiera, botteghe, bifamiliari, corti (tutto quello che non è dentro le mura della Corte)
				if (Roll < 0.3f) { HouseInst(ISchiera, MSchiera, P, FVector(1), Yaw); Home(P + Dc * 420.f); }
				else if (Roll < 0.55f) { HouseInst(IBottega, MBottega, P, FVector(1), Yaw); Home(P + Dc * 450.f); if (IStall) Add(IStall, P + Dc * 650.f, FVector(0.8f), Yaw);
					Cartello(P + Dc * 600.f + FVector(-Dc.Y, Dc.X, 0) * 300.f, TEXT("luogo:bottega"), FString::Printf(TEXT("Bottega — %s"), GBotteghe[Botteghe % UE_ARRAY_COUNT(GBotteghe)])); BottegaPos.Add(P + Dc * 600.f); Botteghe++; }
				else if (Roll < 0.75f) { HouseInst(IBifam, MBifam, P, FVector(1), Yaw); const FVector Lt(-Dc.Y, Dc.X, 0); Home(P + Dc * 560.f + Lt * 300.f); Home(P + Dc * 560.f - Lt * 300.f); }
				else if (Roll < 0.9f || Private >= 10 || r < 12000.f) { HouseInst(ICasetta, MCasetta, P, FVector(1), Yaw); Home(P + Dc * 330.f); Orto(P - Dc * 650.f, 500, 300); Tree(P - Dc * 600.f + FVector(-Dc.Y, Dc.X, 0) * 400.f, 0.9f, R.FRand() < 0.5f); }
				else { const FString Fam = GFamiglie[Private % UE_ARRAY_COUNT(GFamiglie)]; PrivKinds.Add(FString::Printf(TEXT("casa_privata_%d"), Private)); PrivLabels.Add(FString::Printf(TEXT("Casa della famiglia %s"), *Fam));
					House(P, FVector(7, 6, 3.6f), *PrivKinds.Last(), *PrivLabels.Last(), FLinearColor(0.5f, 0.44f, 0.36f)); PrivateHomes.Add({ P + FVector(0, -720, 0), Fam }); Home(P + FVector(0, -720, 0)); Private++; }
				if (R.FRand() < 0.25f) Bush(P - Dc * 500.f, 1.f);
				continue; }
			// I RICCHI E I CAMPI LUNGO LE MURA: palazzetti con la corte, case private, orti, frutteti, fattorie
			if (r > RMura - 2600.f && Roll < 0.45f) {
				if (Roll < 0.2f) { HouseInst(IContad, MContad, P, FVector(1), Yaw); Home(P + Dc * 500.f); FarmHomes.Add(P + Dc * 500.f); Recinto(P - Dc * 800.f, 400.f, 300.f); for (int32 g = 0; g < 6; g++) Add(IAnimale, P - Dc * 800.f + FVector(R.FRandRange(-250, 250), R.FRandRange(-200, 200), -30), FVector(0.25f, 0.18f, 0.22f), R.FRandRange(0, 360)); }
				else if (Roll < 0.32f) { for (int32 a2 = 0; a2 < 9; a2++) Tree(P + FVector((a2 % 3 - 1) * 450.f, (a2 / 3 - 1) * 450.f, 0), 0.8f, true); }   // frutteto
				else { Orto(P, 900, 700); Add(ILegno, P + Dc * 500.f + FVector(0, 0, 80), FVector(1.f, 0.8f, 1.6f), Yaw); }
				continue; }
			if (Roll < 0.4f) { HouseInst(IPalazz, MPalazz, P, FVector(1), Yaw); Home(P + Dc * 520.f); Tree(P - Dc * 700.f, 1.1f, true); Add(IPietra, P - Dc * 900.f + FVector(0, 0, 70), FVector(12.f, 0.4f, 1.4f), Yaw); }
			else if (Roll < 0.55f && Private < 10) { const FString Fam = GFamiglie[Private % UE_ARRAY_COUNT(GFamiglie)]; PrivKinds.Add(FString::Printf(TEXT("casa_privata_%d"), Private)); PrivLabels.Add(FString::Printf(TEXT("Casa della famiglia %s"), *Fam));
				House(P, FVector(7, 6, 3.6f), *PrivKinds.Last(), *PrivLabels.Last(), FLinearColor(0.5f, 0.44f, 0.36f)); PrivateHomes.Add({ P + FVector(0, -720, 0), Fam }); Home(P + FVector(0, -720, 0)); Tree(P + FVector(600, 600, 0), 1.f, true); Private++; }
			else if (Roll < 0.8f) { HouseInst(IBifam, MBifam, P, FVector(1), Yaw); const FVector Lt(-Dc.Y, Dc.X, 0); Home(P + Dc * 560.f + Lt * 300.f); Home(P + Dc * 560.f - Lt * 300.f); Bush(P - Dc * 600.f, 1.1f); }
			else { HouseInst(ISchiera, MSchiera, P, FVector(1), Yaw); Home(P + Dc * 420.f); Tree(P - Dc * 600.f, 1.f, false); Grass(P - Dc * 900.f, 2.f); }
		}
	}
	// ---- 6a) (20 nov) I VICOLI tra un anello di case e l'altro: davanti alle porte un acciottolato largo 4,6 m (fango nei bassifondi). Prima era terra nuda.
	if (bCaseProc && !MzNastro) for (float r = RG + 1500.f; r < RMura - 1100.f; r += 1450.f) {
		const float Rv = r - 725.f; const int32 N = FMath::CeilToInt(2.f * PI * Rv / 800.f);
		for (int32 k = 0; k < N; k++) { const float A = k * 360.f / N; const FVector Pv = BPol(Rv, A);
			bool bDentro = false; for (const auto& O : Occ) if (FVector::DistSquared2D(O.Key, Pv) < FMath::Square(O.Value - 200.f)) { bDentro = true; break; } if (bDentro) continue;
			Add(r < AnelloA ? ITerra : IStrada, Pv + FVector(0, 0, -47), FVector(8.6f, 4.6f, 0.05f), A + 90.f); } }   /* la quota la mette il passaggio del terreno */
	// ---- 6b) DENTRO LA CORTE, oltre il vecchio margine della città: palazzi dei nobili con i giardini, viali alberati, fontane
	{ int32 Nob = 0;
	  for (float rr = 2600.f; rr < RCorte - 1300.f; rr += 1900.f) { const int32 N = FMath::Max(6, FMath::FloorToInt(2.f * PI * rr / 2300.f));
		for (int32 k = 0; k < N; k++) { const float A = (k + 0.5f) * 360.f / N; const FVector P = Corte + FVector(FMath::Cos(FMath::DegreesToRadians(A)), FMath::Sin(FMath::DegreesToRadians(A)), 0) * rr;
			if (FVector::Dist2D(P, BGola) < RMura - 1100.f) continue;   // qui ci sono già i lotti ad anello
			if (!Libero(P)) continue;
			const FVector Dc = (Corte - P).GetSafeNormal2D(); const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Dc.X, -Dc.Y));   // i palazzi guardano il castello
			const float Ro = R.FRand();
			if (Ro < 0.55f) { HouseInst(IPalazz, MPalazz, P, FVector(1.15f), Yaw); Home(P + Dc * 560.f); Tree(P - Dc * 800.f + FVector(-Dc.Y, Dc.X, 0) * 450.f, 1.2f, true); Tree(P - Dc * 800.f - FVector(-Dc.Y, Dc.X, 0) * 450.f, 1.2f, true); Bush(P + Dc * 900.f, 1.1f); Nob++; }
			else if (Ro < 0.75f) { for (int32 g = 0; g < 6; g++) Tree(P + FVector((g % 3 - 1) * 500.f, (g / 3 - 0.5f) * 700.f, 0), 1.f, R.FRand() < 0.4f); Grass(P, 2.5f); }   // il giardino all'italiana
			else if (Ro < 0.85f) { Add(IPietra, P + FVector(0, 0, 40), FVector(3.f, 3.f, 0.8f)); Add(IPietra, P + FVector(0, 0, 140), FVector(0.6f, 0.6f, 2.2f)); Bush(P + FVector(500, 0, 0), 1.f); Bush(P - FVector(500, 0, 0), 1.f); }   // la fontana
			else { HouseInst(IBifam, MBifam, P, FVector(1), Yaw); const FVector Lt(-Dc.Y, Dc.X, 0); Home(P + Dc * 560.f + Lt * 300.f); Home(P + Dc * 560.f - Lt * 300.f); }   // la servitù
		} }
	  Prop(CylMesh, Corte + FVector(0, 0, -50), FVector(RCorte / 50.f, RCorte / 50.f, 0.02f), FLinearColor(0.3f, 0.28f, 0.24f));   // il selciato chiaro della Corte
	  UE_LOG(LogTemp, Log, TEXT("[Gola] Corte: %d palazzi dei nobili"), Nob); }
	// ---- 7) EDICOLE agli incroci e VERDE lungo le strade
	for (float Rr : { AnelloA, AnelloB }) for (int32 k = 0; k < 8 && Edicole.Num() < 14; k++) { const float A = k * 45.f + 22.5f; const FVector E = BPol(Rr + 520.f, A); if (!Libero(E) && !SuStrada(E, -100.f)) {}
		Add(IPietra, E + FVector(0, 0, 70), FVector(0.6f, 0.6f, 1.4f)); Add(ILegno, E + FVector(0, 0, 155), FVector(0.9f, 0.9f, 0.12f));
		AActor* Cero = Prop(CylMesh, E + FVector(0, -32, 150), FVector(0.06f, 0.06f, 0.2f), FLinearColor(0.95f, 0.85f, 0.4f), false);
		if (Cero) Interactables.Add({Cero, TEXT("edicola"), TEXT("Edicola della Fiamma — prega")}); Edicole.Add(E); }
	for (int32 k = 0; k < 140; k++) { const float A = R.FRandRange(0.f, 360.f), Rr = R.FRandRange(AnelloA + 500.f, RMura - 600.f); const FVector P = BPol(Rr, A); if (!Libero(P)) continue;
		if (k % 3 == 0) Tree(P, R.FRandRange(0.8f, 1.2f), false); else if (k % 3 == 1) Bush(P, R.FRandRange(0.8f, 1.2f)); else Grass(P, 1.5f); }
	// ---- 8) CAMPAGNA fuori dalle mura: terreno, campi, pascoli, fattorie, boschetti
	/* (13 nov) il terreno ha un BUCO tondo sopra la Gola (prima la terra copriva la voragine): fasce di cubi che lasciano scoperto il cerchio */
	auto PezzoTerra = [&](TArray<AActor*>& OutT, float X0, float X1, float Y0, float Y1, float Zt, FLinearColor Ct) { if (X1 - X0 < 1.f || Y1 - Y0 < 1.f) return;
		if (AActor* Tp = Prop(CubeMesh, BGola + FVector((X0 + X1) * 0.5f, (Y0 + Y1) * 0.5f, Zt), FVector((X1 - X0) / 100.f, (Y1 - Y0) / 100.f, 1), Ct)) OutT.Add(Tp); };
	{ TArray<AActor*> TerreFuori; const float HO = 41000.f, HI = RMura - 200.f; const FLinearColor Cc(0.24f, 0.27f, 0.17f);   /* la campagna: buco quadrato dove c'è la terra battuta */
	  PezzoTerra(TerreFuori, -HO, HO, -HO, -HI, -56, Cc); PezzoTerra(TerreFuori, -HO, HO, HI, HO, -56, Cc); PezzoTerra(TerreFuori, -HO, -HI, -HI, HI, -56, Cc); PezzoTerra(TerreFuori, HI, HO, -HI, HI, -56, Cc); }
	{ TArray<AActor*> TerreM; const float Rb = RG - 150.f; const int32 NSt = 28; const FLinearColor CtM(0.26f, 0.24f, 0.2f);
	  PezzoTerra(TerreM, -RMura, RMura, -RMura, -Rb, -52, CtM); PezzoTerra(TerreM, -RMura, RMura, Rb, RMura, -52, CtM);
	  for (int32 St = 0; St < NSt; St++) { const float Y0 = -Rb + 2.f * Rb * St / NSt, Y1 = -Rb + 2.f * Rb * (St + 1) / NSt; const float Ym = FMath::Max(FMath::Abs(Y0), FMath::Abs(Y1));
		const float Wb = FMath::Sqrt(FMath::Max(0.f, Rb * Rb - Ym * Ym)); PezzoTerra(TerreM, -RMura, -Wb, Y0, Y1, -52, CtM); PezzoTerra(TerreM, Wb, RMura, Y0, Y1, -52, CtM); }
	  AActor* TerraM = TerreM.Num() ? TerreM[0] : nullptr;   /* la terra battuta dentro le mura: stessa texture della piazza */
	  if (UMaterialInterface* TriM = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Materials/M_GolaTriplanar2.M_GolaTriplanar2"), nullptr, LOAD_NoWarn | LOAD_Quiet)) if (TerraM) {
		UMaterialInstanceDynamic* TD = UMaterialInstanceDynamic::Create(TriM, TerraM);
		if (UTexture* T1 = LoadObject<UTexture>(nullptr, TEXT("/Game/LaGola/Textures/T_Terra_Piazza_D.T_Terra_Piazza_D"))) TD->SetTextureParameterValue("Albedo", T1);
		if (UTexture* T2 = LoadObject<UTexture>(nullptr, TEXT("/Game/LaGola/Textures/T_Terra_Piazza_N.T_Terra_Piazza_N"))) TD->SetTextureParameterValue("Normal", T2);
		if (UTexture* T3 = LoadObject<UTexture>(nullptr, TEXT("/Game/LaGola/Textures/T_Terra_Piazza_R.T_Terra_Piazza_R"))) TD->SetTextureParameterValue("Rough", T3);
		TD->SetScalarParameterValue("Tiling", 0.4f); TD->SetVectorParameterValue("Tint", FLinearColor(1.15f, 1.f, 0.8f));
		for (AActor* Tm : TerreM) if (UStaticMeshComponent* TC = Tm->FindComponentByClass<UStaticMeshComponent>()) TC->SetMaterial(0, TD); } }
	constexpr float Plot = 3200.f; int32 Farms = 0;
	for (float x = -40000.f + Plot * 0.5f; x < 40000.f; x += Plot) for (float y = -40000.f + Plot * 0.5f; y < 40000.f; y += Plot) {
		const FVector C = BGola + FVector(x, y, 0.f); const float Rad = FVector(x, y, 0).Size2D();
		if (Rad < RMura + 1800.f || Rad > 40000.f) continue; if (SuStrada(C, 700.f)) continue;   // lascia libere le strade che escono dalle porte
		if (FVector::Dist2D(C, Corte) < RCorte + 1200.f) continue;   // dentro le mura della Corte niente campi: lì ci sono i palazzi
		const float Far = (Rad - RMura) / (40000.f - RMura);
		const float Ro = R.FRand();
		if (Far > 0.72f && Ro < 0.75f) { for (int32 t = 0; t < 7; t++) Tree(C + FVector(R.FRandRange(-1400, 1400), R.FRandRange(-1400, 1400), 0), R.FRandRange(1.0f, 1.6f), false); continue; }   // il bosco all'orizzonte
		if (Ro < 0.32f) { Add(IGrano, C + FVector(0, 0, -30), FVector(Plot * 0.45f / 50.f, Plot * 0.45f / 50.f, 0.4f)); for (float rr = -1300.f; rr <= 1300.f; rr += 260.f) Add(ITerra, C + FVector(0, rr, -12), FVector(28.f, 0.25f, 0.1f)); CampiPos.Add(C); }   // grano
		else if (Ro < 0.47f) { Add(ITerra, C + FVector(0, 0, -45), FVector(Plot * 0.45f / 50.f, Plot * 0.45f / 50.f, 0.05f)); for (float rr = -1300.f; rr <= 1300.f; rr += 200.f) Add(IOrto, C + FVector(rr, 0, -36), FVector(0.4f, 27.f, 0.2f)); CampiPos.Add(C); }   // cavoli e rape
		else if (Ro < 0.58f) { Add(ITerra, C + FVector(0, 0, -45), FVector(Plot * 0.45f / 50.f, Plot * 0.45f / 50.f, 0.05f)); }   // maggese
		else if (Ro < 0.74f) { Add(IPrato, C + FVector(0, 0, -46), FVector(Plot * 0.45f / 50.f, Plot * 0.45f / 50.f, 0.05f)); Recinto(C, 1350.f, 1350.f);
			for (int32 a = 0; a < 12; a++) Add(IAnimale, C + FVector(R.FRandRange(-1100, 1100), R.FRandRange(-1100, 1100), -10), FVector(0.7f, 0.4f, 0.45f), R.FRandRange(0, 360)); CampiPos.Add(C); }   // pascolo
		else if (Ro < 0.84f && Far < 0.6f) { HouseInst(IContad, MContad, C + FVector(-600, -400, 0), FVector(1), 0.f); HouseInst(IStalla, MStalla, C + FVector(700, 300, 0), FVector(1.5f), 90.f);
			for (int32 k = 0; k < 5; k++) Add(IFieno, C + FVector(-900 + k * 300, 900, 70), FVector(1.1f, 1.1f, 1.3f)); Orto(C + FVector(-600, 600, 0), 900, 500);
			FarmHomes.Add(C + FVector(-600, -900, 0)); CityHomes.Add(C + FVector(-600, -900, 0)); Tree(C + FVector(1200, -1100, 0), 1.2f, true); Farms++; }   // fattoria
		else { Add(IPrato, C + FVector(0, 0, -46), FVector(Plot * 0.45f / 50.f, Plot * 0.45f / 50.f, 0.05f)); for (int32 t = 0; t < 3; t++) Tree(C + FVector(R.FRandRange(-1300, 1300), R.FRandRange(-1300, 1300), 0), R.FRandRange(0.9f, 1.4f), false); }
		if (R.FRand() < 0.25f) for (float h = -1500.f; h <= 1500.f; h += 260.f) Bush(C + FVector(h, 1580.f, 0), 1.1f);
	}
	// (12 nov) VITA DAVANTI ALLE CASE: botti, casse, secchi e ceste fotografici (Poly Haven CC0) di fianco agli ingressi.
	// Istanze (una chiamata di disegno per modello) e distanza di disegno 50 m: quasi gratis per la scheda video.
	{ static const TCHAR* Arredo[] = { TEXT("Barrel_01"), TEXT("barrel_03"), TEXT("wooden_crate_01"), TEXT("wooden_crate_02"), TEXT("wooden_bucket_01"), TEXT("wicker_basket_01"), TEXT("wicker_basket_02"), TEXT("old_military_crate") };
	  TArray<UStaticMesh*> Mm; for (const TCHAR* IdA : Arredo) if (UStaticMesh* MA = GolaMeshPH(IdA)) Mm.Add(MA);
	  if (Mm.Num() > 0) if (AActor* Host = GetWorld()->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator)) {
		USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("ArredoRoot")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FloorActors.Add(Host);
		TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> Hm; FRandomStream Ra(4242); int32 Pezzi = 0;
		for (const FVector& Hp : CityHomes) { if (Ra.FRand() > 0.6f) continue;
			const FVector Dc2 = (BGola - Hp).GetSafeNormal2D(); const FVector Lat(-Dc2.Y, Dc2.X, 0.f); const int32 Nq = Ra.RandRange(1, 3); const float Lato = Ra.FRand() < 0.5f ? -1.f : 1.f;
			for (int32 q = 0; q < Nq; q++) { UStaticMesh* MA = Mm[Ra.RandRange(0, Mm.Num() - 1)];
				const FVector Pos = Hp + Dc2 * Ra.FRandRange(330.f, 430.f) + Lat * Lato * (Ra.FRandRange(380.f, 520.f) + q * 75.f) + FVector(0, 0, -2.f);   /* il terreno del borgo arriva a circa z = 0 */
				if (SuStrada(Pos, 150.f)) continue;
				UHierarchicalInstancedStaticMeshComponent*& CA = Hm.FindOrAdd(MA);
				if (!CA) { CA = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); CA->SetStaticMesh(MA); CA->SetupAttachment(Rt); CA->SetCullDistances(0, 5000); CA->SetCastShadow(true); CA->RegisterComponent(); }
				CA->AddInstance(FTransform(FRotator(0, Ra.FRandRange(0.f, 360.f), 0), Pos)); Pezzi++; } }
		UE_LOG(LogTemp, Log, TEXT("[Gola] arredo fotografico del borgo: %d pezzi, %d modelli"), Pezzi, Hm.Num()); } }
	// (13 nov) VEGETAZIONE CUPA di Soglia: erba secca, ortiche, felci, rami secchi, ceppi e tronchi morti (Poly Haven CC0), negli spazi liberi.
	{ struct FVeg { const TCHAR* Id; int32 N; float S0, S1; bool bCol; float Cull; };
	  static const FVeg Veg[] = { { TEXT("grass_medium_01"), 420, 0.8f, 1.3f, false, 3500.f }, { TEXT("grass_medium_02"), 300, 0.8f, 1.3f, false, 3500.f }, { TEXT("nettle_plant"), 160, 0.8f, 1.2f, false, 3500.f },
		{ TEXT("fern_02"), 110, 0.7f, 1.1f, false, 3500.f }, { TEXT("dry_branches_medium_01"), 90, 0.8f, 1.3f, false, 5000.f }, { TEXT("dandelion_01"), 80, 0.9f, 1.2f, false, 2500.f },
		{ TEXT("tree_stump_01"), 45, 0.8f, 1.3f, true, 9000.f }, { TEXT("tree_stump_02"), 35, 0.8f, 1.3f, true, 9000.f }, { TEXT("dead_tree_trunk"), 30, 0.7f, 1.1f, true, 12000.f },
		{ TEXT("rock_07"), 40, 0.6f, 1.2f, true, 9000.f }, { TEXT("stone_01"), 60, 0.6f, 1.2f, true, 6000.f } };
	  if (AActor* HostV = GetWorld()->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator)) {
		USceneComponent* RtV = NewObject<USceneComponent>(HostV, TEXT("VegRoot")); HostV->SetRootComponent(RtV); RtV->RegisterComponent(); FloorActors.Add(HostV);
		FRandomStream Rv(1313); int32 Messi = 0;
		for (const FVeg& V : Veg) { UStaticMesh* MV = GolaMeshPH(V.Id); if (!MV) continue;
			UHierarchicalInstancedStaticMeshComponent* CV = NewObject<UHierarchicalInstancedStaticMeshComponent>(HostV); CV->SetStaticMesh(MV); CV->SetupAttachment(RtV); CV->SetCullDistances(0, V.Cull);
			CV->SetCollisionEnabled(V.bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); CV->SetCastShadow(V.bCol); CV->RegisterComponent();
			for (int32 n = 0; n < V.N * 3 && CV->GetInstanceCount() < V.N; n++) {
				const float Ang = Rv.FRandRange(0.f, 360.f), Rr = Rv.FRandRange(RG + 700.f, RMura + 2500.f); const FVector Pv = BPol(Rr, Ang);
				if (SuStrada(Pv, 260.f)) continue; if (FMath::Abs(Pv.X) < 3400.f && Pv.Y > -3400.f && Pv.Y < 3400.f) continue;   /* (13 nov) niente sterpaglia dentro la piazza vecchia né davanti alle sue porte */
				bool bVicina = false; for (const FVector& HhV : CityHomes) if (FVector::DistSquared2D(HhV, Pv) < 650.f * 650.f) { bVicina = true; break; } if (bVicina) continue;
				if (FVector::Dist2D(Pv, Corte) < RCorte - 300.f && Rv.FRand() < 0.7f) continue;
				{ extern bool GolaStagnoDentro(float, float, float); if (GolaStagnoDentro(Pv.X, Pv.Y, 700.f)) continue; }   /* (22 nov) lo stagno ha la sua riva (GolaStagno.cpp) */   // nella Corte dei nobili il verde è curato: poca sterpaglia
				CV->AddInstance(FTransform(FRotator(0, Rv.FRandRange(0.f, 360.f), 0), Pv + FVector(0, 0, -3.f), FVector(Rv.FRandRange(V.S0, V.S1)))); Messi++; } }
		UE_LOG(LogTemp, Log, TEXT("[Gola] vegetazione cupa di Soglia: %d piante"), Messi); } }
	CityDoors.Add(TEXT("campi"), CampiPos.Num() ? CampiPos[0] : BPol(RMura + 4000.f, 270.f));
	CityDoors.Add(TEXT("orti"), OrtiPos.Num() ? OrtiPos[0] : FVector::ZeroVector);
	UE_LOG(LogTemp, Log, TEXT("[Gola] borgo: %d piazze, %d case (abitazioni), %d botteghe, %d case private, %d edicole, %d campi, %d fattorie"), PiazzePos.Num(), Homes, Botteghe, Private, Edicole.Num(), CampiPos.Num(), Farms);
}

// dove sta ogni edificio speciale attorno alla Gola: anello (A vicoli bassi, B popolo e mercati, C ricchi, corte e milizia) e angolo
FVector AGolaGameMode::BorgoLuogo(const FString& K) const {
	static const TMap<FString, FVector2D> T = {
		// A — i vicoli bassi attorno all'orlo (r 8300)
		{ TEXT("covo"), { 8300, 200 } }, { TEXT("mercatonero"), { 8300, 215 } }, { TEXT("fumeria"), { 8300, 230 } }, { TEXT("bisca"), { 8300, 310 } }, { TEXT("piacere"), { 8300, 325 } },
		{ TEXT("ballo"), { 8300, 340 } }, { TEXT("pegni"), { 8300, 0 } }, { TEXT("bagni"), { 8300, 20 } }, { TEXT("conceria"), { 8300, 160 } },
		// B — il popolo, le botteghe, i mercati (r 12300)
		{ TEXT("emporio"), { 12300, 300 } }, { TEXT("armaiolo"), { 12300, 315 } }, { TEXT("frecciaio"), { 12300, 330 } }, { TEXT("gioielliere"), { 12300, 345 } }, { TEXT("sarto"), { 12300, 0 } },
		{ TEXT("alchimista"), { 12300, 15 } }, { TEXT("accessori"), { 12300, 30 } }, { TEXT("bazar"), { 12300, 45 } }, { TEXT("alimentari"), { 12300, 62 } }, { TEXT("baba"), { 12300, 78 } },
		{ TEXT("fabbri"), { 12300, 100 } }, { TEXT("panetteria"), { 12300, 116 } }, { TEXT("macelleria"), { 12300, 131 } }, { TEXT("taverna"), { 12300, 146 } }, { TEXT("scuola"), { 12300, 161 } },
		{ TEXT("biblioteca"), { 12300, 176 } }, { TEXT("guaritore"), { 12300, 190 } }, { TEXT("mercenari"), { 12300, 205 } }, { TEXT("orfanotrofio"), { 12300, 220 } }, { TEXT("casa_mia"), { 12300, 236 } },
		// C — i ricchi, la corte, la milizia, i mestieri grandi (r 16800)
		{ TEXT("castello"), { 16900, 105 } }, { TEXT("giardini"), { 21500, 94 } }, { TEXT("tribunale"), { 21000, 106 } }, { TEXT("banca"), { 18800, 112 } }, { TEXT("municipio"), { 18800, 92 } },
		{ TEXT("caserma"), { 16800, 155 } }, { TEXT("addestramento"), { 16800, 170 } }, { TEXT("arena"), { 16800, 188 } }, { TEXT("teatro"), { 16800, 45 } }, { TEXT("birrificio"), { 16800, 28 } },
		{ TEXT("mulino"), { 16800, 14 } }, { TEXT("stalla_grande"), { 16800, 330 } }, { TEXT("cimitero"), { 16800, 205 } }, { TEXT("pesca"), { 16800, 225 } }, { TEXT("canne"), { 16800, 238 } } };
	if (const FVector2D* V = T.Find(K)) return BPol(V->X, V->Y);
	return BPol(16800.f, 250.f);
}

// luoghi con indice: "piazza:2", "bottega:5", "campo:3", "orto:1"
bool AGolaGameMode::BorgoPlace(const FString& Kind, FVector& Out) const {
	auto Pick = [&](const TCHAR* Pre, const TArray<FVector>& A) { if (!Kind.StartsWith(Pre) || A.Num() == 0) return false; Out = A[FMath::Abs(FCString::Atoi(*Kind.Mid(FCString::Strlen(Pre)))) % A.Num()]; return true; };
	return Pick(TEXT("piazza:"), PiazzePos) || Pick(TEXT("bottega:"), BottegaPos) || Pick(TEXT("campo:"), CampiPos) || Pick(TEXT("orto:"), OrtiPos) || Pick(TEXT("edicola:"), Edicole);
}

// ============================================================================
//  IL CULTO DELLA FIAMMA VIGILE (la religione del Concilio)
//  Quando gli dei scesero nella Gola si portarono via la luce. Ne restò una scintilla, che Re Ardovan I accese sull'orlo del pozzo:
//  la Fiamma Vigile, che arde nella Chiesa. Il Concilio insegna che finché arde Soglia esiste, e che il grigio è la Gola che beve.
//  Clero: l'Alto Lettore, i Lumi (sacerdoti), gli Accoliti dei Ceri. I Sette Ceri: i santi scesi con una candela e mai tornati.
//  Ore: Lodi all'alba (6), Mezzodì (12), Vespro della Fiamma (19). Ogni settimo giorno è il Giorno della Fiamma: botteghe chiuse, messa,
//  e la sera la Notte dei Ceri, una processione di incappucciati con le candele che gira le piazze.
//  Il fuoco purifica: per questo il Concilio condanna al rogo.
// ============================================================================
void AGolaGameMode::FedeTick(float Dt, AGolaCharacter* P) {
	if (!P || CurrentFloor != 0) { for (auto& W : Processione) if (AActor* A = W.Get()) A->Destroy(); Processione.Empty(); return; }
	if (!InInterior()) {   // entri in una piazza: il suo nome
		int32 Qui = -1; for (int32 i = 0; i < PiazzePos.Num(); i++) if (FVector::DistSquared2D(PiazzePos[i], P->GetActorLocation()) < 1000.f * 1000.f) Qui = i;
		if (Qui != PiazzaQui) { PiazzaQui = Qui; if (Qui >= 0) { static const TCHAR* Sub[] = { TEXT("il Pozzo della Gola, l'Argano, la Gilda"), TEXT("la statua del primo Re, la forca, il Palazzo di Giustizia"), TEXT("la loggia del mercato, i banchi, i carri"), TEXT("la gogna, la taverna, l'ospizio"), TEXT("il pozzo dei fabbri, il fumo delle forge"), TEXT("la fontana, le panche, i vecchi che giocano a dadi") };
			ShowArea(PiazzeNomi[Qui].ToUpper(), Sub[FMath::Clamp(Qui, 0, (int32)UE_ARRAY_COUNT(Sub) - 1)]); } } }
	const int32 Hh = (int32)World.Hour; const int32 Key = World.Day * 100 + Hh;
	if (Key != FedeLastBell) { FedeLastBell = Key;
		if (Hh == 6) Msg(TEXT("Le campane delle Lodi. Dalla Chiesa un Lume canta il ringraziamento: la Fiamma ha vegliato un'altra notte."));
		else if (Hh == 12) Msg(TEXT("Mezzodì: un rintocco solo. Gli accoliti accendono il cero di mezzogiorno nella Cappella dei Sette Ceri."));
		else if (Hh == 19) Msg(World.Day % 7 == 0 ? TEXT("Vespro del Giorno della Fiamma. Stanotte c'è la processione dei Ceri: le botteghe sono chiuse da stamattina.") : TEXT("Vespro della Fiamma. Le botteghe chiudono le imposte, i devoti portano una candela in Chiesa."));
		else if (Hh == 8 && World.Day % 7 == 3) Msg(TEXT("Giorno di mercato: dalla campagna arrivano i carri. In Piazza del Mercato si vende di tutto, fino a mezzogiorno."));
		else if (Hh == 8 && World.Day % 7 == 0) Msg(TEXT("È il Giorno della Fiamma: si lavora solo per necessità. Alle dieci messa nella Chiesa della Fiamma, poi tutti in piazza."));
		if (Hh == 6 || Hh == 12 || Hh == 19) GolaSfx2D(this, TEXT("Campana"), 0.35f, 0.8f);
	}
	// Notte dei Ceri: ogni settimo giorno, dalle 21 alle 23, sedici incappucciati con le candele girano per le piazze
	const bool bProc = World.Day % 7 == 0 && World.Hour >= 21.f && World.Hour < 23.f && !InInterior();
	if (!bProc) { if (Processione.Num()) { for (auto& W : Processione) if (AActor* A = W.Get()) A->Destroy(); Processione.Empty(); } return; }
	if (Processione.Num() == 0 && PiazzePos.Num() >= 2) {
		Msg(TEXT("La Notte dei Ceri: una fila di incappucciati esce dalla Chiesa con le candele accese. Cantano piano i nomi dei Sette."));
		USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/LaGola/Creatures/Cittadino_3/SK_Cittadino_3.SK_Cittadino_3"));
		UAnimSequence* Walk = LoadObject<UAnimSequence>(nullptr, TEXT("/Game/LaGola/Creatures/Cittadino_3/A_Cittadino_3_Walk.A_Cittadino_3_Walk"));
		for (int32 k = 0; k < 16; k++) {
			AActor* A = nullptr;
			if (SK) if (ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(FVector(0, -2400 - k * 180.f, 0), FRotator::ZeroRotator)) { USkeletalMeshComponent* C = SA->GetSkeletalMeshComponent(); C->SetSkeletalMesh(SK); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); GolaGroundRig(SA, 0.f); TintByName(C, BaseMat, 6100 + k, FLinearColor(0.55f, 0.52f, 0.48f)); if (Walk) C->PlayAnimation(Walk, true); A = SA; }
			if (!A) A = Prop(CylMesh, FVector(0, -2400 - k * 180.f, 90), FVector(0.4f, 0.4f, 1.8f), FLinearColor(0.55f, 0.52f, 0.48f), false);
			if (A && k % 4 == 0) { APointLight* L = GetWorld()->SpawnActor<APointLight>(A->GetActorLocation() + FVector(0, 0, 150), FRotator::ZeroRotator); if (L) { L->PointLightComponent->SetIntensity(1800.f); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.7f, 0.35f)); L->PointLightComponent->SetAttenuationRadius(700.f); L->PointLightComponent->SetCastShadows(false); L->AttachToActor(A, FAttachmentTransformRules::KeepWorldTransform); Processione.Add(L); } }
			if (A) Processione.Add(A); }
		ProcS = 0.f; }
	// il percorso: Chiesa → tutte le piazze → Chiesa, a passo di processione (lento)
	ProcS += Dt * 70.f;
	TArray<FVector> Path; Path.Add(FVector(0, -2400, 0)); for (const FVector& Pz : PiazzePos) Path.Add(Pz); Path.Add(FVector(0, -2400, 0));
	float Tot = 0.f; for (int32 i = 1; i < Path.Num(); i++) Tot += FVector::Dist2D(Path[i - 1], Path[i]);
	int32 Who = 0;
	for (auto& W : Processione) { AActor* A = W.Get(); if (!A || A->IsA<APointLight>()) continue;
		float S = FMath::Fmod(FMath::Max(0.f, ProcS - Who * 170.f), Tot); Who++;
		for (int32 i = 1; i < Path.Num(); i++) { const float L = FVector::Dist2D(Path[i - 1], Path[i]); if (S <= L) { const FVector D = (Path[i] - Path[i - 1]).GetSafeNormal2D(); const FVector Pp = Path[i - 1] + D * S;
				A->SetActorLocation(FVector(Pp.X, Pp.Y, A->GetActorLocation().Z)); A->SetActorRotation(FRotator(0, D.Rotation().Yaw - 90.f, 0)); break; } S -= L; } }
}

bool AGolaGameMode::FedeInteract(const FString& K, AGolaCharacter* P) {
	if (!P) return false;
	if (K == TEXT("edicola")) {
		int32 Ei = 0; float Bd = 1e12f; for (int32 i = 0; i < Edicole.Num(); i++) { const float D = FVector::DistSquared2D(Edicole[i], P->GetActorLocation()); if (D < Bd) { Bd = D; Ei = i; } }
		const FString F = FString::Printf(TEXT("edicola_%d_%d"), Ei, World.Day);
		if (World.Onore < -10.f) { Msg(TEXT("Ti inginocchi. La fiammella del cero trema e si spegne. Una vecchia che passa si fa il segno della Fiamma e affretta il passo.")); return true; }
		if (Flags.Contains(F)) { Msg(TEXT("Hai già pregato qui oggi. Il cero brucia piano.")); return true; }
		Flags.Add(F); P->Vuoto = FMath::Max(0.f, P->Vuoto - 8.f);
		static const TCHAR* Pr[] = { TEXT("«Fiamma che vegli, non lasciarmi al buio.»"), TEXT("«Sette Ceri, scendete con me. Risalite con me.»"), TEXT("«Santa Ilaria del Sale, conta i miei passi.»"),
			TEXT("«San Corrado dalle Mani Bruciate, tieni acceso quello che io non so tenere.»"), TEXT("«Che la Gola beva altrove, stanotte.»") };
		Msg(FString::Printf(TEXT("Preghi all'edicola: %s Ti senti un po' più leggero. (Vuoto −8)"), Pr[(Ei + World.Day) % UE_ARRAY_COUNT(Pr)])); return true; }
	if (K == TEXT("luogo:bottega") || K == TEXT("luogo:servizio") || K == TEXT("luogo:statua") || K == TEXT("luogo:gogna")) {
		for (const FInteractable& I : Interactables) if (I.Kind == K && I.Actor && FVector::DistSquared2D(I.Actor->GetActorLocation(), P->GetActorLocation()) < 400.f * 400.f) { Msg(I.Label); break; }
		if (K == TEXT("luogo:bottega") && (World.Hour < 7.f || World.Hour > 19.f || World.Day % 7 == 0)) Msg(World.Day % 7 == 0 ? TEXT("Chiuso: è il Giorno della Fiamma.") : TEXT("Le imposte sono chiuse. Riapre all'alba."));
		return true; }
	if (K.StartsWith(TEXT("door:casa_privata_"))) {   // case private: di giorno bussi e ti fanno entrare; di notte entri di nascosto, ed è un reato
		const bool bNotte = World.Hour >= 21.f || World.Hour < 6.f;
		if (bNotte) { bool bWit = false; for (const FGolaCrowdAgent& A : Crowd) if (!A.bDead && !A.bInside && FVector::DistSquared2D(A.Pos, P->GetActorLocation()) < 1200.f * 1200.f) { bWit = true; break; }
			AddCrime(TEXT("violazione di domicilio"), 1, bWit, P->GetActorLocation()); Msg(bWit ? TEXT("Forzi la porta. Qualcuno, dalla strada, ti ha visto.") : TEXT("Forzi la porta senza far rumore. Dentro dormono.")); }
		else Msg(TEXT("Bussi. Ti aprono, ti squadrano, e ti fanno entrare: «Discensore. Che vuoi?»"));
		return false; }   // poi entra come in ogni casa
	return false;
}
