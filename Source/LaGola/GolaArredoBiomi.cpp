// ARREDO DEGLI STRATI PROFONDI (15 nov) — Sole Nero, Tempo, Ventre e Bocca avevano un suolo spoglio (lì non crescono piante). Arredo coerente col luogo, con asset già nel progetto,
// in gruppi di istanze senza collisioni (mai intralcio ai percorsi): Sole Nero: schegge d'ossidiana e qualche cristallo viola che brilla; Rovescio del Tempo: massi fermi a mezz'aria
// e colonne spezzate; Ventre: ossa sparse (femori, costole, crani: la Gola digerisce); Bocca: denti che spuntano dal terreno.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"

UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
float GolaRilievoQuota(float X, float Y);     // GolaPavimento.cpp

void GolaArredoBioma(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, int32 F)
{
	if (!W || Centri.Num() < 30 || F == 69) return;
	const int32 B = FMath::Clamp((F - 1) / 10, 0, 9); if (B < 6 && B != 0) return;   /* (20 nov) anche le Cripte di Sale (1-10): erano un piazzale vuoto */
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("Arredo")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(Host);
	TMap<UStaticMesh*, UHierarchicalInstancedStaticMeshComponent*> Pool;
	auto Metti = [&](UStaticMesh* M, const FTransform& T, UMaterialInterface* Mat, bool bOmbra) { if (!M) return;
		UHierarchicalInstancedStaticMeshComponent*& C = Pool.FindOrAdd(M);
		if (!C) { C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); C->SetStaticMesh(M); C->SetupAttachment(Rt); C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetCastShadow(bOmbra); C->SetCanEverAffectNavigation(false); C->SetCullDistances(5000, 7000); if (Mat) C->SetMaterial(0, Mat); C->RegisterComponent(); }
		C->AddInstance(T, true); };
	auto Mesh = [](const TCHAR* P) { UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, P, nullptr, LOAD_NoWarn | LOAD_Quiet); return M; };
	auto Alto = [](UStaticMesh* M, float Cm) { return M ? Cm / FMath::Max(1.f, (float)M->GetBoundingBox().GetSize().GetMax()) : 1.f; };
	FRandomStream R(F * 9001 + 7); int32 N = 0;
	const int32 Quanti = B == 0 ? FMath::Min(800, Centri.Num() / 2) : FMath::Min(260, Centri.Num() / 5);   /* (20 nov) le Cripte piu fitte: con 260 pezzi su un piano enorme non si vedeva niente */
	for (int32 i = 0; i < Quanti; i++) {
		const FVector C = Centri[R.RandRange(0, Centri.Num() - 1)]; const FVector P(C.X + R.FRandRange(-110.f, 110.f), C.Y + R.FRandRange(-110.f, 110.f), GolaRilievoQuota(C.X, C.Y));
		switch (B) {
		case 6: {   // SOLE NERO: schegge d'ossidiana
			static UStaticMesh* Cono = nullptr; if (!Cono) { Cono = GolaMeshPH(TEXT("rock_07")); if (!Cono) Cono = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cone.Cone")); if (Cono) Cono->AddToRoot(); }   /* (23 nov) roccia vera stirata: i coni lisci sembravano plastica */
			static UMaterialInterface* Oss = nullptr; if (!Oss) { Oss = GcmPBR(W->GetWorldSettings(), TEXT("old_stone_wall"), 90.f, FLinearColor(0.04f, 0.035f, 0.06f)); if (Oss) Oss->AddToRoot(); }   /* con radice: il GC la liberava */
			const float H = R.FRandRange(120.f, 420.f);
			{ const FVector Bs = Cono ? Cono->GetBoundingBox().GetSize() : FVector(100.f); const FVector Sc(H * 0.28f / FMath::Max(1.f, (float)Bs.X), H * 0.28f / FMath::Max(1.f, (float)Bs.Y), H / FMath::Max(1.f, (float)Bs.Z));
			  Metti(Cono, FTransform(FRotator(R.FRandRange(-25.f, 25.f), R.FRandRange(0.f, 360.f), R.FRandRange(-25.f, 25.f)), P + FVector(0, 0, -H * 0.1f), Sc), Oss, true); } N++;
			break; }
		case 7: {   // ROVESCIO DEL TEMPO: massi fermi a mezz'aria e colonne spezzate inclinate
			if (R.FRand() < 0.6f) { UStaticMesh* Mb = GolaMeshPH(R.FRand() < 0.5f ? TEXT("namaqualand_boulder_02") : TEXT("namaqualand_boulder_05"));
				Metti(Mb, FTransform(FRotator(R.FRandRange(0.f, 360.f), R.FRandRange(0.f, 360.f), R.FRandRange(0.f, 360.f)), P + FVector(0, 0, R.FRandRange(180.f, 600.f)), FVector(Alto(Mb, R.FRandRange(60.f, 220.f)))), nullptr, false); }
			else { UStaticMesh* Pz = Mesh(TEXT("/Game/MedievalDungeon/Meshes/Architecture/Crypt/SM_Crypt_Pillar.SM_Crypt_Pillar"));
				Metti(Pz, FTransform(FRotator(R.FRandRange(-35.f, 35.f), R.FRandRange(0.f, 360.f), R.FRandRange(-35.f, 35.f)), P + FVector(0, 0, R.FRandRange(-80.f, 40.f)), FVector(Alto(Pz, R.FRandRange(180.f, 380.f)))), nullptr, true); }
			N++; break; }
		case 8: {   // IL VENTRE: ossa sparse
			static const TCHAR* Ossa[] = { TEXT("SM_Femur"), TEXT("SM_RibCage"), TEXT("SM_Cranium"), TEXT("SM_Pelvis"), TEXT("SM_Humerus"), TEXT("SM_Femur") };
			const int32 k = R.RandRange(0, 5); UStaticMesh* Mo = Mesh(*FString::Printf(TEXT("/Game/Human_Skeleton/Meshes/%s.%s"), Ossa[k], Ossa[k]));
			Metti(Mo, FTransform(FRotator(R.FRandRange(-80.f, 80.f), R.FRandRange(0.f, 360.f), R.FRandRange(-80.f, 80.f)), P + FVector(0, 0, 8.f), FVector(Alto(Mo, k == 1 ? R.FRandRange(90.f, 160.f) : R.FRandRange(40.f, 110.f)))), nullptr, false); N++;
			break; }
		case 9: {   // LA BOCCA: denti che spuntano dal terreno
			static const TCHAR* Denti[] = { TEXT("SM_LowerCanine"), TEXT("SM_LowerFirstMolar"), TEXT("SM_LowerFirstPremolar"), TEXT("SM_LowerCentralIncisor") };
			const int32 k = R.RandRange(0, 3); UStaticMesh* Md = Mesh(*FString::Printf(TEXT("/Game/Human_Skeleton/Meshes/%s.%s"), Denti[k], Denti[k]));
			Metti(Md, FTransform(FRotator(R.FRandRange(-15.f, 15.f), R.FRandRange(0.f, 360.f), R.FRandRange(-15.f, 15.f)), P + FVector(0, 0, -30.f), FVector(Alto(Md, R.FRandRange(150.f, 420.f)))), nullptr, true); N++;
			break; }
		case 0: {   // CRIPTE DI SALE: sepolture con le candele, pilastri spezzati, statue incappucciate, gargoyle, terra smossa, vasi e ossa
			auto Dg = [&](const TCHAR* Nm) { return Mesh(*FString::Printf(TEXT("/Game/MedievalDungeon/Meshes/Props/%s.%s"), Nm, Nm)); };
			const float Ro = R.FRand(); const float Yw = R.FRandRange(0.f, 360.f);
			if (Ro < 0.18f) { UStaticMesh* Cf = Dg(R.FRand() < 0.6f ? TEXT("SM_Stone_Coffin") : TEXT("SM_Coffin")); Metti(Cf, FTransform(FRotator(0.f, Yw, 0.f), P, FVector(Alto(Cf, R.FRandRange(200.f, 230.f)))), nullptr, true);
				for (int32 c = 0; c < 4; c++) { static const TCHAR* Cn[] = { TEXT("SM_Candle_Used_A"), TEXT("SM_Candle_Used_B"), TEXT("SM_Candle_Used_C") }; UStaticMesh* Ca = Dg(Cn[R.RandRange(0, 2)]);
					const FVector Off = FRotator(0.f, Yw, 0.f).RotateVector(FVector((c & 1) ? 120.f : -120.f, (c & 2) ? 55.f : -55.f, 0.f)); Metti(Ca, FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), P + Off, FVector(Alto(Ca, R.FRandRange(18.f, 34.f)))), nullptr, false); } }
			else if (Ro < 0.3f) { UStaticMesh* Pz = Mesh(TEXT("/Game/MedievalDungeon/Meshes/Architecture/Crypt/SM_Crypt_Pillar.SM_Crypt_Pillar")); const bool bRotto = R.FRand() < 0.5f;
				Metti(Pz, FTransform(bRotto ? FRotator(R.FRandRange(70.f, 90.f), Yw, 0.f) : FRotator(0.f, Yw, 0.f), P + FVector(0, 0, bRotto ? 30.f : 0.f), FVector(Alto(Pz, bRotto ? R.FRandRange(150.f, 260.f) : R.FRandRange(320.f, 420.f)))), nullptr, true); }
			else if (Ro < 0.38f) { UStaticMesh* St = Dg(R.FRand() < 0.7f ? TEXT("SM_Statue_Hooded") : TEXT("SM_Gargoyle_Statue_On_Stand")); Metti(St, FTransform(FRotator(0.f, Yw, 0.f), P, FVector(Alto(St, R.FRandRange(200.f, 290.f)))), nullptr, true); }
			else if (Ro < 0.58f) { static const TCHAR* Mu[] = { TEXT("SM_Dirt_Mound_A"), TEXT("SM_Dirt_Mound_B"), TEXT("SM_Dirt_Mound_C"), TEXT("SM_Dirt_Mound_D") }; UStaticMesh* Dm = Dg(Mu[R.RandRange(0, 3)]); Metti(Dm, FTransform(FRotator(0.f, Yw, 0.f), P + FVector(0, 0, -6.f), FVector(Alto(Dm, R.FRandRange(120.f, 260.f)))), nullptr, false); }
			else if (Ro < 0.72f) { static const TCHAR* Po[] = { TEXT("SM_Pot_A_Complete"), TEXT("SM_Pot_B_Complete"), TEXT("SM_Pot_C_Complete"), TEXT("SM_Pot_B_Body") }; for (int32 k2 = 0; k2 < R.RandRange(1, 3); k2++) { UStaticMesh* Pm = Dg(Po[R.RandRange(0, 3)]); Metti(Pm, FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), P + FVector(R.FRandRange(-60.f, 60.f), R.FRandRange(-60.f, 60.f), 0.f), FVector(Alto(Pm, R.FRandRange(45.f, 80.f)))), nullptr, false); } }
			else { static const TCHAR* Os[] = { TEXT("SM_Cranium"), TEXT("SM_Femur"), TEXT("SM_RibCage"), TEXT("SM_Pelvis") }; for (int32 k2 = 0; k2 < R.RandRange(2, 5); k2++) { const int32 Ko = R.RandRange(0, 3); UStaticMesh* Mo = Mesh(*FString::Printf(TEXT("/Game/Human_Skeleton/Meshes/%s.%s"), Os[Ko], Os[Ko]));
				Metti(Mo, FTransform(FRotator(R.FRandRange(-80.f, 80.f), R.FRandRange(0.f, 360.f), R.FRandRange(-80.f, 80.f)), P + FVector(R.FRandRange(-70.f, 70.f), R.FRandRange(-70.f, 70.f), 6.f), FVector(Alto(Mo, Ko == 2 ? 70.f : R.FRandRange(25.f, 50.f)))), nullptr, false); } }
			N++; break; }
		default: break;
		}
	}
	// SOLE NERO: qualche cristallo viola che brilla tra le schegge
	if (B == 6) if (UStaticMesh* Cr = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cone.Cone"))) if (UMaterialInterface* Bg = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo"))) {
		UMaterialInstanceDynamic* Mv = UMaterialInstanceDynamic::Create(Bg, Host); Mv->SetVectorParameterValue(TEXT("Colore"), FLinearColor(0.6f, 0.2f, 1.f)); Mv->SetScalarParameterValue(TEXT("Forza"), 1.5f);
		UHierarchicalInstancedStaticMeshComponent* Cv = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); Cv->SetStaticMesh(Cr); Cv->SetupAttachment(Rt); Cv->SetCollisionEnabled(ECollisionEnabled::NoCollision); Cv->SetCastShadow(false); Cv->SetMaterial(0, Mv); Cv->RegisterComponent();
		for (int32 i = 0; i < 40; i++) { const FVector C = Centri[R.RandRange(0, Centri.Num() - 1)]; const float H = R.FRandRange(40.f, 120.f);
			Cv->AddInstance(FTransform(FRotator(R.FRandRange(-20.f, 20.f), R.FRandRange(0.f, 360.f), R.FRandRange(-20.f, 20.f)), FVector(C.X, C.Y, GolaRilievoQuota(C.X, C.Y) + H * 0.4f), FVector(H * 0.2f / 100.f, H * 0.2f / 100.f, H / 100.f)), true); } }
	UE_LOG(LogTemp, Log, TEXT("[Gola] arredo dello strato %d: %d pezzi"), B, N);
}
