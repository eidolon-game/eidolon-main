// =====================================================================================
//  GolaCasaProc (20 nov) — le case di Soglia costruite pezzo per pezzo, al posto dei "cubi" del vecchio kit.
//  Brendon: "la città sono dei cubi di merda… fammi case iperrealistiche stile medievale, nei bassifondi più cupe,
//  edifici commerciali con un bello stile coerente". Ogni casa: zoccolo e piano terra in pietra, piani alti a graticcio
//  (travi scure su intonaco) che sporgono sulla strada, tetto ripido di coppi con timpano, comignolo, finestre
//  incassate con scuri, porta con architrave; le botteghe hanno la tettoia. I lotti diventano file di 2-3 case attaccate.
//  Tutto con pochi pezzi istanziati (HISM, un cubo) e materiali fotografici Poly Haven proiettati nel mondo (GcmPBR):
//  centinaia di case costano poche chiamate di disegno. Per passare a modelli veri (Megascans) si cambia solo GolaCasaKit.
//  Nessun .h: le funzioni si dichiarano dove servono (GolaBorgo.cpp).
// =====================================================================================
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"

UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp

namespace {
	enum ECkPezzo : int32 { CkPietra, CkPietraScura, CkIntonaco, CkIntonacoGiallo, CkIntonacoScuro, CkLegno, CkCoppi, CkArdesia, CkPaglia, CkVetro, CkScuri, CkPorta, CkPrisma, CkPrismaGiallo, CkPrismaScuro, CkPrismaPietra, CkSelciato, CkFango, CkN };
	struct FCkKit { UInstancedStaticMeshComponent* I[CkN] = {}; bool bPronto = false; };
	FCkKit GCk;
	TArray<UInstancedStaticMeshComponent*> GCkProp;
	/* (20 nov) impronte delle case gia costruite: rettangoli ruotati in pianta. Le file del borgo arrivano da lotti vicini con angoli diversi
	   e si compenetravano agli angoli (foto case_06): una casa che toccherebbe un'altra viene saltata. */
	struct FCkImpronta { FVector2D C, Ax, Ay; float Hx, Hy; };
	TArray<FCkImpronta> GCkImpronte;
	FCkImpronta CkImpronta(const FVector& P, float Yaw, float Larg, float Prof, float Margine) {
		const float Rd = FMath::DegreesToRadians(Yaw); FCkImpronta I; I.C = FVector2D(P.X, P.Y); I.Ax = FVector2D(FMath::Cos(Rd), FMath::Sin(Rd)); I.Ay = FVector2D(-I.Ax.Y, I.Ax.X);
		I.Hx = Larg * 0.5f + Margine; I.Hy = Prof * 0.5f + Margine; return I; }
	bool CkToccano(const FCkImpronta& A, const FCkImpronta& B) {   /* assi separatori dei due rettangoli */
		const FVector2D D = B.C - A.C;
		for (const FVector2D& L : { A.Ax, A.Ay, B.Ax, B.Ay }) {
			const float Ra = A.Hx * FMath::Abs(FVector2D::DotProduct(A.Ax, L)) + A.Hy * FMath::Abs(FVector2D::DotProduct(A.Ay, L));
			const float Rb = B.Hx * FMath::Abs(FVector2D::DotProduct(B.Ax, L)) + B.Hy * FMath::Abs(FVector2D::DotProduct(B.Ay, L));
			if (FMath::Abs(FVector2D::DotProduct(D, L)) > Ra + Rb) return false; }
		return true; }
	int32 GCkSaltate = 0;
	bool CkLibero(const FCkImpronta& N, int32 Fino) { for (int32 i = 0; i < FMath::Min(Fino, GCkImpronte.Num()); i++) if (CkToccano(N, GCkImpronte[i])) return false; return true; }   /* solo le case delle file precedenti: quelle della stessa fila sono attaccate apposta */
	UInstancedStaticMeshComponent* CkNuovo(UWorld* W, TArray<AActor*>& FA, UStaticMesh* Cubo, UMaterialInterface* M, bool bColl, float Cull, bool bOmbra) {
		AActor* H = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!H) return nullptr;
		H->Tags.Add(TEXT("GolaNoTerreno"));   /* le case si appoggiano da sole (GolaCasaLotto): il passaggio del terreno non le deve sollevare a pezzi */
		USceneComponent* R = NewObject<USceneComponent>(H, TEXT("Root")); H->SetRootComponent(R); R->RegisterComponent();
		UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(H);   /* (20 nov) ISM semplice: con HISM sparivano piani interi e tetti (alberi dei gruppi non aggiornati) */ I->SetupAttachment(R); I->SetStaticMesh(Cubo);
		I->SetCollisionEnabled(bColl ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); I->SetCullDistances(0, Cull); I->SetCastShadow(bOmbra);
		I->bReceivesDecals = false; I->RegisterComponent(); if (M) I->SetMaterial(0, M);
		FA.Add(H); return I;
	}
}

/** Prepara i pezzi (una volta per città). Ritorna false se manca il cubo. */
static TWeakObjectPtr<UWorld> GCkW; static TArray<AActor*>* GCkFA = nullptr;   /* (22 nov) per posare le case del villaggio (GolaCaseVillage.cpp) dentro GolaCasaLotto */
bool GolaCasaKit(UWorld* W, TArray<AActor*>& FloorActors, UObject* Outer, UStaticMesh* Cubo, UMaterialInterface* MatBase) {
	GCkW = W; GCkFA = &FloorActors;
	static TWeakObjectPtr<UInstancedStaticMeshComponent> GCkGuardia;
	if (GCk.bPronto && GCkGuardia.IsValid() && GCkGuardia->GetWorld() == W) return true;   /* riferimento debole: al ritorno in citta i pezzi vecchi sono gia distrutti (crash del 20 nov) */   /* gia pronto in questa citta (edifici speciali + borgo) */
	GCk = FCkKit(); GCkImpronte.Reset(); if (!W || !Cubo) return false;
	// Una tinta per gruppo di istanze quando il pacchetto fotografico non e disponibile.
    auto Pbr = [&](const TCHAR* Id, float Sc, FLinearColor T) -> UMaterialInterface* {
        if (UMaterialInterface* Completo = GcmPBR(Outer, Id, Sc, T)) return Completo;
        if (!MatBase) return nullptr;
        const FString NomeSuperficie(Id);
        FLinearColor Riflesso(0.18f, 0.16f, 0.14f);
        if (NomeSuperficie.Contains(TEXT("plaster"))) Riflesso = FLinearColor(0.49f, 0.42f, 0.33f);
        else if (NomeSuperficie.Contains(TEXT("slates"))) Riflesso = FLinearColor(0.055f, 0.063f, 0.085f);
        else if (NomeSuperficie.Contains(TEXT("clay"))) Riflesso = FLinearColor(0.21f, 0.082f, 0.048f);
        else if (NomeSuperficie.Contains(TEXT("thatch"))) Riflesso = FLinearColor(0.33f, 0.23f, 0.125f);
        else if (NomeSuperficie.Contains(TEXT("wood")) || NomeSuperficie.Contains(TEXT("timber")) || NomeSuperficie.Contains(TEXT("muddy")))
            Riflesso = FLinearColor(0.145f, 0.082f, 0.046f);
        UMaterialInstanceDynamic* Riserva = UMaterialInstanceDynamic::Create(MatBase, Outer);
        Riserva->SetVectorParameterValue("Color", Riflesso * T);
        return Riserva;
    };
	auto Tinta = [&](FLinearColor C) -> UMaterialInterface* { if (!MatBase) return nullptr; UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(MatBase, Outer); D->SetVectorParameterValue("Color", C); return D; };
	GCk.I[CkPietra]        = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("old_stone_wall"), 240.f, FLinearColor(0.95f, 0.92f, 0.88f)), true, 45000.f, true);   /* (21 nov) muri e tetti spariscono INSIEME: prima i muri a 320 m e i tetti a 400 m, e in lontananza restavano solo tetti a terra ("piramidi") */
	GCk.I[CkPietraScura]   = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("mossy_stone_wall"), 240.f, FLinearColor(0.62f, 0.62f, 0.6f)), true, 45000.f, true);   /* (21 nov) muri e tetti spariscono INSIEME: prima i muri a 320 m e i tetti a 400 m, e in lontananza restavano solo tetti a terra ("piramidi") */
	GCk.I[CkIntonaco]      = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("damaged_plaster"), 320.f, FLinearColor(0.9f, 0.86f, 0.78f)), true, 45000.f, true);   /* (21 nov) muri e tetti spariscono INSIEME: prima i muri a 320 m e i tetti a 400 m, e in lontananza restavano solo tetti a terra ("piramidi") */
	GCk.I[CkIntonacoGiallo]= CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("yellow_plaster"), 320.f, FLinearColor(0.85f, 0.8f, 0.7f)), true, 45000.f, true);   /* (21 nov) muri e tetti spariscono INSIEME: prima i muri a 320 m e i tetti a 400 m, e in lontananza restavano solo tetti a terra ("piramidi") */
	GCk.I[CkIntonacoScuro] = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("worn_mossy_plasterwall"), 320.f, FLinearColor(0.55f, 0.52f, 0.48f)), true, 45000.f, true);   /* (21 nov) muri e tetti spariscono INSIEME: prima i muri a 320 m e i tetti a 400 m, e in lontananza restavano solo tetti a terra ("piramidi") */
	GCk.I[CkLegno]         = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("weathered_peeling_timber"), 140.f, FLinearColor(0.32f, 0.26f, 0.22f)), false, 15000.f, false);
	GCk.I[CkCoppi]         = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("clay_roof_tiles_02"), 220.f, FLinearColor(0.78f, 0.7f, 0.64f)), true, 45000.f, true);
	GCk.I[CkArdesia]       = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("roof_slates_02"), 200.f, FLinearColor(0.7f, 0.7f, 0.72f)), true, 45000.f, true);
	GCk.I[CkPaglia]        = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("thatch_roof_angled"), 260.f, FLinearColor(0.6f, 0.55f, 0.48f)), true, 45000.f, true);
	GCk.I[CkVetro]         = CkNuovo(W, FloorActors, Cubo, Tinta(FLinearColor(0.012f, 0.013f, 0.016f)), false, 12000.f, false);   /* sotto 0.03: resta nero (TexMatFor non lo veste) */
	GCk.I[CkScuri]         = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("wood_shutter"), 120.f, FLinearColor(0.7f, 0.65f, 0.6f)), false, 9000.f, false);
	GCk.I[CkPorta]         = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("wooden_gate"), 160.f, FLinearColor(0.75f, 0.68f, 0.6f)), true, 12000.f, false);
	GCk.I[CkSelciato]      = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("cobblestone_floor_08"), 220.f, FLinearColor(0.85f, 0.82f, 0.78f)), true, 20000.f, false);
	GCk.I[CkFango]         = CkNuovo(W, FloorActors, Cubo, Pbr(TEXT("muddy_tracks"), 300.f, FLinearColor(0.6f, 0.55f, 0.5f)), true, 20000.f, false);
	{ UStaticMesh* Pm = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/GS/SM_GS_Prisma.SM_GS_Prisma"), nullptr, LOAD_NoWarn | LOAD_Quiet);   /* timpani: prisma triangolare (gola_gs_prisma.py) */
	  for (int32 Mz = 0; Mz < 4; Mz++) { const int32 Src = Mz == 0 ? CkIntonaco : Mz == 1 ? CkIntonacoGiallo : Mz == 2 ? CkIntonacoScuro : CkPietra;
		GCk.I[CkPrisma + Mz] = Pm && GCk.I[Src] ? CkNuovo(W, FloorActors, Pm, GCk.I[Src]->GetMaterial(0), true, 45000.f, true) : nullptr; } }
	// oggetti della vita di strada (modelli fotografici Poly Haven, uno per tipo, istanziati)
	GCkProp.Reset();
	for (const TCHAR* Id : { TEXT("Barrel_01"), TEXT("wine_barrel_01"), TEXT("wooden_crate_01"), TEXT("wooden_crate_02"), TEXT("old_military_crate"), TEXT("wooden_bucket_01"), TEXT("wicker_basket_01"),
			TEXT("wooden_broom"), TEXT("wooden_lantern_01"), TEXT("wooden_ladder"), TEXT("weed_plant_02"), TEXT("nettle_plant"), TEXT("wooden_barrels_01"), TEXT("wicker_basket_02") }) {
		UStaticMesh* M = GolaMeshPH(Id); UInstancedStaticMeshComponent* I = nullptr;
		if (M) { I = CkNuovo(W, FloorActors, M, nullptr, FCString::Strstr(Id, TEXT("plant")) == nullptr, 7000.f, false); if (I) I->SetMaterial(0, nullptr); }   // i materiali del modello
		GCkProp.Add(I); }
	GCkGuardia = GCk.I[CkPietra];
	GCk.bPronto = true; return true;
}

/**
 * Una casa. P = centro della pianta al livello del suolo; Yaw = la facciata (lato -Y locale) guarda verso Yaw-90 come nel vecchio kit.
 * Larg/Prof in cm, Piani 1..4. Stile: 0 popolo, 1 bassifondi (cupa, scura, storta, paglia), 2 bottega, 3 ricca (pietra squadrata, ardesia).
 */
float GolaTerrenoAltezza(float X, float Y);   // GolaTerreno.cpp
void GolaCasaProc(const FVector& P, float Yaw, float Larg, float Prof, int32 Piani, int32 Stile, uint32 Seme) {
	if (!GCk.bPronto) return;
	if (FParse::Param(FCommandLine::Get(), TEXT("fotocase"))) UE_LOG(LogTemp, Warning, TEXT("[CASE] n%d %.0f %.0f yaw %.0f %.0fx%.0f"), GCkImpronte.Num(), P.X, P.Y, Yaw, Larg, Prof);
	GCkImpronte.Add(CkImpronta(P, Yaw, Larg, Prof, 0.f));   /* ogni casa costruita (anche gli edifici speciali) occupa il suo rettangolo */
	FRandomStream R((int32)Seme);
	const FRotator Ry(0.f, Yaw, 0.f);
	const bool bBassi = Stile == 1, bRicca = Stile == 3, bBott = Stile == 2;
	auto Box = [&](int32 Pz, const FVector& C, const FVector& Sz, const FRotator& Rl = FRotator::ZeroRotator) {
		if (UInstancedStaticMeshComponent* I = GCk.I[Pz]) I->AddInstance(FTransform((Ry.Quaternion() * Rl.Quaternion()).Rotator(), P + Ry.RotateVector(C), Sz / 100.f)); };
	const float Hg = bBassi ? 280.f : 330.f, Hu = bBassi ? 250.f : 285.f, J = bBassi ? 18.f : 32.f;   // altezze dei piani, sporgenza per piano
	const int32 Nu = FMath::Clamp(Piani - 1, 0, 3);
	const int32 Muro = bBassi ? CkPietraScura : CkPietra;
	const int32 Into = bBassi ? CkIntonacoScuro : (bRicca ? CkIntonaco : (R.FRand() < 0.3f ? CkIntonacoGiallo : CkIntonaco));
	const bool bGraticcio = !bRicca || R.FRand() < 0.3f;
	// --- zoccolo e piano terra in pietra (affonda 1,6 m: sul terreno in pendenza non resta mai sospeso)
	Box(Muro, FVector(0, 0, (Hg - 320.f) * 0.5f), FVector(Larg, Prof, Hg + 320.f));   /* zoccolo profondo: il terreno a conca e in pendenza */
	if (bRicca) { Box(CkPietra, FVector(0, 0, Hg + 8.f), FVector(Larg + 16.f, Prof + 16.f, 16.f)); }   // cornice marcapiano
	// --- piani alti: intonaco, sporgenti; travi a graticcio sopra
	float Zb = Hg; float D = Prof;
	for (int32 f = 1; f <= Nu; f++) {
		D = Prof + 2.f * J * f; const float Zc = Zb + Hu * 0.5f;
		Box(bRicca && !bGraticcio ? CkPietra : Into, FVector(0, 0, Zc), FVector(Larg, D, Hu));
		if (J > 0.f) Box(CkLegno, FVector(0, 0, Zb + 6.f), FVector(Larg + 6.f, D + 6.f, 14.f));   // trave del solaio che sporge
		if (bGraticcio) {
			for (int32 Fc = 0; Fc < 2; Fc++) { const float Yf = (Fc ? 1.f : -1.f) * (D * 0.5f + 2.f);
				Box(CkLegno, FVector(0, Yf, Zb + 10.f), FVector(Larg + 4.f, 7.f, 18.f)); Box(CkLegno, FVector(0, Yf, Zb + Hu - 8.f), FVector(Larg + 4.f, 7.f, 16.f));   // dormiente e trave alta
				const int32 Np = FMath::Max(2, FMath::RoundToInt(Larg / 130.f)); const float Ps = Larg / Np;
				for (int32 k = 0; k <= Np; k++) Box(CkLegno, FVector(-Larg * 0.5f + k * Ps, Yf, Zb + Hu * 0.5f), FVector(13.f, 7.f, Hu - 10.f));   // ritti
				for (int32 k = 0; k < Np; k++) if ((k == 0 || k == Np - 1) && R.FRand() < 0.85f) {   // saette in diagonale agli angoli
					const float Ang = FMath::RadiansToDegrees(FMath::Atan2(Hu - 30.f, Ps)) * (k == 0 ? 1.f : -1.f); const float Lg = FMath::Sqrt(FMath::Square(Hu - 30.f) + Ps * Ps);
					Box(CkLegno, FVector(-Larg * 0.5f + (k + 0.5f) * Ps, Yf, Zb + Hu * 0.5f), FVector(Lg, 6.f, 11.f), FRotator(Ang, 0.f, 0.f)); }
				if (R.FRand() < 0.5f) Box(CkLegno, FVector(0, Yf, Zb + Hu * 0.45f), FVector(Larg, 6.f, 11.f)); }   // traverso a metà
			for (int32 Sd = 0; Sd < 2; Sd++) { const float Xf = (Sd ? 1.f : -1.f) * (Larg * 0.5f + 2.f);   // fianchi: angoli e trave
				Box(CkLegno, FVector(Xf, -D * 0.5f + 6.f, Zb + Hu * 0.5f), FVector(7.f, 13.f, Hu)); Box(CkLegno, FVector(Xf, D * 0.5f - 6.f, Zb + Hu * 0.5f), FVector(7.f, 13.f, Hu));
				Box(CkLegno, FVector(Xf, 0, Zb + Hu - 8.f), FVector(7.f, D, 16.f)); } }
		// finestre del piano: incassate (nero), davanzale, scuri aperti
		const int32 Nf = FMath::Clamp(FMath::FloorToInt(Larg / (bRicca ? 200.f : 230.f)), 1, 4); const float Fs = Larg / Nf;
		for (int32 Fc = 0; Fc < 2; Fc++) { const float Sgn = Fc ? 1.f : -1.f; const float Yw = Sgn * (D * 0.5f + 1.f);
			for (int32 k = 0; k < Nf; k++) { if (R.FRand() < (Fc ? 0.35f : 0.1f)) continue; const float Xw = -Larg * 0.5f + (k + 0.5f) * Fs; const float Ww = bBassi ? 55.f : 70.f, Hw = bBassi ? 80.f : 110.f, Zw = Zb + Hu * 0.52f;
				Box(CkVetro, FVector(Xw, Yw, Zw), FVector(Ww, 4.f, Hw));
				Box(CkLegno, FVector(Xw, Yw + Sgn * 4.f, Zw - Hw * 0.5f - 6.f), FVector(Ww + 24.f, 14.f, 10.f));   // davanzale
				Box(CkLegno, FVector(Xw, Yw + Sgn * 3.f, Zw + Hw * 0.5f + 6.f), FVector(Ww + 16.f, 8.f, 12.f));    // architrave
				if (!bBassi || R.FRand() < 0.5f) for (int32 s = 0; s < 2; s++) Box(CkScuri, FVector(Xw + (s ? 1.f : -1.f) * (Ww * 0.5f + Ww * 0.27f), Yw + Sgn * 3.f, Zw), FVector(Ww * 0.5f, 4.f, Hw + 4.f), FRotator(0.f, (s ? 1.f : -1.f) * Sgn * R.FRandRange(0.f, 25.f), 0.f)); } }
		Zb += Hu;
	}
	// --- vita di strada davanti alla casa: barili, casse, secchi, scope, lanterne, scale; erbacce ai piedi dei muri dei bassifondi
	if (GCkProp.Num() >= 14) {
		auto Pr = [&](int32 K, const FVector& C, float Yw, float Sc = 1.f) { if (UInstancedStaticMeshComponent* I = GCkProp[K]) I->AddInstance(FTransform(FRotator(0.f, Yaw + Yw, 0.f), P + Ry.RotateVector(C), FVector(Sc))); };
		const float Yf = -(Prof * 0.5f) - 45.f; const float Xd = bBott ? -Larg * 0.28f : 0.f;
		const int32 Nc = bBassi ? R.RandRange(1, 4) : (bBott ? R.RandRange(2, 4) : R.RandRange(0, 2));
		for (int32 k = 0; k < Nc; k++) { float Xo = R.FRandRange(-Larg * 0.45f, Larg * 0.45f); if (FMath::Abs(Xo - Xd) < 90.f) Xo += Xo > Xd ? 110.f : -110.f;
			static const int32 Mix[] = { 0, 1, 2, 3, 4, 5, 6, 12, 13 }; Pr(Mix[R.RandRange(0, UE_ARRAY_COUNT(Mix) - 1)], FVector(Xo, Yf + R.FRandRange(-15.f, 25.f), 0.f), R.FRandRange(0.f, 360.f), R.FRandRange(0.85f, 1.1f)); }
		if (R.FRand() < 0.25f) Pr(7, FVector(Xd + R.FRandRange(70.f, 110.f), Yf + 25.f, 0.f), 20.f);                                    // scopa appoggiata
		if (!bBassi && R.FRand() < 0.55f) Pr(8, FVector(Xd + 85.f, -(Prof * 0.5f) - 18.f, 225.f), 0.f, 0.9f);                           // lanterna accanto alla porta
		if (R.FRand() < 0.12f) Pr(9, FVector(R.FRandRange(-Larg * 0.4f, Larg * 0.4f), Yf + 10.f, 0.f), 0.f);                            // scala a pioli
		if (bBassi) for (int32 k = 0; k < 3; k++) Pr(R.FRand() < 0.5f ? 10 : 11, FVector(R.FRandRange(-Larg * 0.5f, Larg * 0.5f), -(Prof * 0.5f) - 15.f, 0.f), R.FRandRange(0.f, 360.f), R.FRandRange(0.6f, 1.f));
		if (bBott) { const float Xb = Larg * 0.18f; Pr(6, FVector(Xb - 40.f, -(Prof * 0.5f) - 30.f, 101.f), 0.f, 0.8f); Pr(13, FVector(Xb + 50.f, -(Prof * 0.5f) - 30.f, 101.f), 30.f, 0.8f); }   // merce sul banco
	}
	// --- insegna appesa delle botteghe: mensola di legno e tavola
	if (bBott) { const float Xs = -Larg * 0.28f + 120.f, Ys = -(Prof * 0.5f) - 55.f;
		Box(CkLegno, FVector(Xs, Ys + 20.f, 300.f), FVector(8.f, 90.f, 8.f)); Box(CkScuri, FVector(Xs, Ys - 15.f, 255.f), FVector(70.f, 5.f, 50.f)); }
	// --- panni stesi nei bassifondi: una corda tra la casa e il vicolo, tre panni scoloriti
	if (bBassi && R.FRand() < 0.45f) { const float Zc = Hg + 40.f; Box(CkLegno, FVector(0.f, -(Prof * 0.5f) - 170.f, Zc), FVector(Larg * 0.9f, 2.f, 2.f));
		for (int32 k = 0; k < 3; k++) Box(k == 1 ? CkIntonacoGiallo : CkIntonacoScuro, FVector(-Larg * 0.3f + k * Larg * 0.3f, -(Prof * 0.5f) - 170.f, Zc - 35.f), FVector(R.FRandRange(45.f, 70.f), 2.f, R.FRandRange(50.f, 80.f))); }
	// --- piano terra: porta (o bottega) sul fronte, finestrelle
	{ const float Yf = -(Prof * 0.5f + 1.f); const float Xp = bBott ? -Larg * 0.28f : R.FRandRange(-Larg * 0.25f, Larg * 0.25f);
	  Box(CkPorta, FVector(Xp, Yf, 105.f), FVector(bRicca ? 130.f : 105.f, 8.f, 210.f));
	  Box(bRicca ? CkPietra : CkLegno, FVector(Xp, Yf - 4.f, 222.f), FVector(bRicca ? 170.f : 135.f, 16.f, bRicca ? 30.f : 18.f));   // architrave
	  Box(Muro, FVector(Xp, Yf - 18.f, 6.f), FVector(150.f, 40.f, 14.f));   // gradino
	  if (bBott) { const float Xb = Larg * 0.18f, Wb = Larg * 0.42f;   // bottega: vano aperto scuro, banco, tettoia inclinata sostenuta da mensole
		Box(CkVetro, FVector(Xb, Yf, 150.f), FVector(Wb, 4.f, 160.f)); Box(CkLegno, FVector(Xb, Yf - 30.f, 95.f), FVector(Wb + 20.f, 60.f, 12.f));
		Box(CkLegno, FVector(Xb, Yf - 70.f, 268.f), FVector(Wb + 60.f, 150.f, 7.f), FRotator(0.f, 0.f, -18.f));
		for (int32 s = 0; s < 2; s++) Box(CkLegno, FVector(Xb + (s ? 1.f : -1.f) * Wb * 0.45f, Yf - 50.f, 240.f), FVector(8.f, 90.f, 8.f), FRotator(0.f, 0.f, 35.f)); }
	  else if (Larg > 450.f) { const float Xw = Xp + (Xp < 0.f ? 1.f : -1.f) * Larg * 0.35f; Box(CkVetro, FVector(Xw, Yf, 190.f), FVector(55.f, 4.f, 70.f)); Box(CkLegno, FVector(Xw, Yf - 4.f, 150.f), FVector(75.f, 12.f, 10.f)); } }
	// --- tetto (sistema del tetto: X' = luce tra le gronde, Y' = colmo). Sottotetto: due lastre spesse sotto le falde, la parte sotto la gronda resta dentro l'ultimo piano;
	//     le loro testate formano il timpano triangolare. Falde di coppi/ardesia/paglia con 45 cm di sporto, colmo, comignolo.
	const bool bColmoY = Larg < Prof * 1.15f;   /* timpano sulla strada (case strette) o falde sulla strada */
	const float Span = bColmoY ? Larg : D, Len = bColmoY ? D : Larg; const float Pend = bBassi ? 40.f : (bRicca ? 48.f : R.FRandRange(48.f, 56.f));
	const float Pr = FMath::DegreesToRadians(Pend), Sn = FMath::Sin(Pr), Cs = FMath::Cos(Pr);
	const float Hr = Span * 0.5f * FMath::Tan(Pr), Lato = Span * 0.5f / Cs, Spess = Span * 0.5f * Sn + 6.f;
	const int32 Tetto = bRicca ? CkArdesia : (bBassi && R.FRand() < 0.6f ? CkPaglia : CkCoppi);
	const FRotator Rr(0.f, bColmoY ? 0.f : 90.f, 0.f);
	auto RBox = [&](int32 Pz, const FVector& C, const FVector& Sz, const FRotator& Rl = FRotator::ZeroRotator) { Box(Pz, Rr.RotateVector(C), Sz, (Rr.Quaternion() * Rl.Quaternion()).Rotator()); };
	{ const int32 Pz = Into == CkIntonacoGiallo ? CkPrismaGiallo : Into == CkIntonacoScuro ? CkPrismaScuro : (bRicca && !bGraticcio) ? CkPrismaPietra : CkPrisma;   /* sottotetto: prisma che fa i due timpani */
	  if (GCk.I[Pz]) RBox(Pz, FVector(0.f, 0.f, Zb), FVector(Span - 2.f, Len - 2.f, Hr - 4.f)); }
	for (int32 s = 0; s < 2; s++) { const float Sg = s ? 1.f : -1.f;
		const FVector M(Sg * Span * 0.25f, 0.f, Zb + Hr * 0.5f);                 // metà della falda
		const FVector Nin(-Sg * Sn, 0.f, -Cs), Nout(Sg * Sn, 0.f, Cs), Giu(Sg * Cs, 0.f, -Sn);
		const FRotator Rt(-Sg * Pend, 0.f, 0.f);
		RBox(Tetto, M + Nout * 7.f + Giu * 22.f, FVector(Lato + 46.f, Len + 70.f, 14.f), Rt);       // falda con lo sporto in gronda e sui timpani
		RBox(CkLegno, M + Nout * 2.f + Giu * (Lato * 0.5f + 40.f) - FVector(0, 0, 10.f), FVector(10.f, Len + 70.f, 12.f), Rt); }   // canale di gronda
	RBox(CkLegno, FVector(0.f, 0.f, Zb + Hr + 6.f), FVector(18.f, Len + 74.f, 18.f));   // colmo
	UE_LOG(LogTemp, Log, TEXT("[CASA] P=(%.0f %.0f %.0f) yaw %.0f %.0fx%.0f piani %d stile %d colmoY %d Zb %.0f Hr %.0f"), P.X, P.Y, P.Z, Yaw, Larg, Prof, Piani, Stile, bColmoY ? 1 : 0, Zb, Hr);
	if (bColmoY && bGraticcio) { const float Yt = -(D * 0.5f + 3.f);   // travi a V sul timpano verso la strada
		for (int32 s = 0; s < 2; s++) { const float Sg = s ? 1.f : -1.f; Box(CkLegno, FVector(Sg * Span * 0.25f, Yt, Zb + Hr * 0.5f - 6.f), FVector(Lato, 7.f, 14.f), FRotator(-Sg * Pend, 0.f, 0.f)); }
		Box(CkLegno, FVector(0.f, Yt, Zb + Hr * 0.45f), FVector(13.f, 7.f, Hr * 0.9f)); Box(CkLegno, FVector(0.f, Yt, Zb + 8.f), FVector(Span, 7.f, 16.f));
		if (Hr > 180.f) { Box(CkVetro, FVector(0.f, Yt + 1.f, Zb + Hr * 0.35f), FVector(45.f, 4.f, 60.f)); } }   // finestrella del solaio
	if (R.FRand() < (bBassi ? 0.45f : 0.75f)) { const float Yc = R.FRandRange(-Len * 0.3f, Len * 0.3f);   // comignolo sulla falda
		RBox(Muro, FVector(Span * 0.18f, Yc, Zb + Hr * 0.7f), FVector(55.f, 55.f, Hr * 0.6f + 140.f)); RBox(Muro, FVector(Span * 0.18f, Yc, Zb + Hr + 75.f), FVector(70.f, 70.f, 12.f)); }
}

/**
 * Un lotto del vecchio borgo: Tipo 0 schiera, 1 bifamiliare, 2 bottega, 3 palazzetto, 4 casetta, 5 contadino, 6 baracca, 7 casa.
 * Le case di città diventano file di 2-3 case attaccate lungo la strada (asse X locale), di larghezze e altezze diverse.
 */
void GolaCasaLotto(int32 Tipo, const FVector& P, float Yaw, uint32 Seme) {
	if (GCkW.IsValid() && GCkFA) {   /* (22 nov) al posto della fila di case procedurali, una casa vera del Medieval Village (palazzetti di pietra esclusi) */
		extern bool GolaCaseVillageAttive(); extern float GolaCaseVillageRaggio(uint32); extern bool GolaCaseVillagePosa(UWorld*, TArray<AActor*>&, const FVector&, float, uint32, float);
		if (GolaCaseVillageAttive()) {   /* le file di citta (schiera, bifamiliare, bottega, casa) diventano due case vere affiancate lungo la strada */
			const int32 Nv = (Tipo <= 2 || Tipo == 7) ? 2 : 1; const FVector AxV = FRotator(0.f, Yaw, 0.f).RotateVector(FVector(1, 0, 0)); int32 Fatte = 0;
			for (int32 v = 0; v < Nv; v++) { const uint32 Sv = Seme + v * 7919u; const float Rv = GolaCaseVillageRaggio(Sv); const FVector Pv = Nv == 1 ? P : P + AxV * ((v == 0 ? -1.f : 1.f) * (Rv + 60.f));
				if (CkLibero(CkImpronta(Pv, Yaw, Rv * 2.f, Rv * 2.f, 60.f), GCkImpronte.Num()) && GolaCaseVillagePosa(GCkW.Get(), *GCkFA, Pv, Yaw, Sv, 1.f)) { GCkImpronte.Add(CkImpronta(Pv, Yaw, Rv * 2.f, Rv * 2.f, 0.f)); Fatte++; } }
			if (Fatte > 0) return; } }
	FRandomStream R((int32)Seme);
	const FRotator Ry(0.f, Yaw, 0.f); const FVector Ax = Ry.RotateVector(FVector(1, 0, 0));
	auto Fila = [&](int32 N, float LMin, float LMax, int32 PMin, int32 PMax, int32 Stile, float ProfMin, float ProfMax) {
		const int32 BaseFila = GCkImpronte.Num(); TArray<float> W; float Tot = 0.f; for (int32 i = 0; i < N; i++) { W.Add(R.FRandRange(LMin, LMax)); Tot += W.Last(); }
		{ /* selciato davanti alla fila (fango nei bassifondi), a pezzi da 3 m che seguono il terreno */ const int32 Ns = FMath::Max(1, FMath::CeilToInt((Tot + 300.f) / 300.f)); const float Ls = (Tot + 300.f) / Ns;
		  for (int32 s = 0; s < Ns; s++) { const FVector Ps = P + Ax * (-(Tot + 300.f) * 0.5f + (s + 0.5f) * Ls) + Ry.RotateVector(FVector(0, -ProfMin * 0.5f - 230.f, 0)); const float Zs = GolaTerrenoAltezza(Ps.X, Ps.Y);
			if (UInstancedStaticMeshComponent* Is = GCk.I[Stile == 1 ? CkFango : CkSelciato]) Is->AddInstance(FTransform(FRotator(0.f, Yaw, 0.f), FVector(Ps.X, Ps.Y, Zs - 3.f), FVector((Ls + 6.f) / 100.f, 4.6f, 0.08f))); } }
		float X = -Tot * 0.5f;
		for (int32 i = 0; i < N; i++) { const float Xc = X + W[i] * 0.5f; X += W[i];
			const float Pr = R.FRandRange(ProfMin, ProfMax); const float Ys = R.FRandRange(-40.f, 40.f);   // facciate non allineate al millimetro
			{ FVector Pc = P + Ax * Xc + Ry.RotateVector(FVector(0, Ys + (Pr - ProfMin) * 0.5f, 0)); const FVector Fr = Pc + Ry.RotateVector(FVector(0, -Pr * 0.5f, 0)); Pc.Z = FMath::Min(GolaTerrenoAltezza(Pc.X, Pc.Y), GolaTerrenoAltezza(Fr.X, Fr.Y)) - 8.f;   /* (20 nov) sul terreno vero, alla quota piu bassa tra centro e porta */
			const float YawC = Yaw + R.FRandRange(-1.5f, 1.5f); const int32 PianiC = R.RandRange(PMin, PMax); const uint32 SemeC = R.GetUnsignedInt();
			if (!CkLibero(CkImpronta(Pc, YawC, W[i] - 4.f, Pr, 150.f), BaseFila)) { if (++GCkSaltate % 10 == 1) UE_LOG(LogTemp, Warning, TEXT("[CASE] case saltate perche toccavano un altro lotto: %d"), GCkSaltate); continue; }   /* toccherebbe una casa di un altro lotto: meglio un vicolo */
			GolaCasaProc(Pc, YawC, W[i] - 4.f, Pr, PianiC, (Stile == 2 && i != N / 2) ? 0 : Stile, SemeC); } } };
	switch (Tipo) {
	case 0: Fila(3, 420.f, 600.f, 2, 4, 0, 800.f, 1050.f); break;              // schiera
	case 1: Fila(2, 560.f, 720.f, 2, 3, 0, 800.f, 1000.f); break;              // bifamiliare
	case 2: Fila(3, 450.f, 620.f, 2, 3, 2, 850.f, 1050.f); break;              // bottega al centro della fila
	case 3: Fila(1, 1100.f, 1350.f, 3, 4, 3, 1000.f, 1250.f); break;           // palazzetto
	case 4: Fila(1, 600.f, 760.f, 1, 2, 0, 700.f, 850.f); break;               // casetta con l'orto
	case 5: Fila(1, 800.f, 1000.f, 1, 2, 1, 850.f, 1000.f); break;             // casa contadina, paglia
	case 6: Fila(2, 380.f, 480.f, 1, 2, 1, 520.f, 650.f); break;               // baracche dei bassifondi
	default: Fila(1, 700.f, 900.f, 2, 3, 0, 800.f, 1000.f); break;
	}
}
/* (20 nov) gli edifici speciali fatti con un modello (chiesa, torre, stalla): occupano il loro rettangolo, le file del borgo li evitano */
void GolaCasaOccupa(const FVector& P, float Yaw, float Larg, float Prof) { if (GCk.bPronto) GCkImpronte.Add(CkImpronta(P, Yaw, Larg, Prof, 0.f)); }

// (22 nov) per chi costruisce dopo le case (baracche dei Bassifondi): il rettangolo è libero da case ed edifici speciali?
bool GolaCasaLibera(const FVector& P, float Yaw, float Larg, float Prof, float Margine) { return CkLibero(CkImpronta(P, Yaw, Larg, Prof, Margine), GCkImpronte.Num()); }
