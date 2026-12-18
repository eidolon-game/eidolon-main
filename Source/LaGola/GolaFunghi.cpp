// FUNGHI A TESTA IN GIÙ E CORRENTI ASCENSIONALI (15 nov) — Brendon: "nella foresta a testa in giù potrebbe esserci un'area che scendendo ti permette di stare,
// più che su alberi su funghi a testa in giù; questi funghi sono enormi e quindi sono pedane; passando da una pedana all'altra si prosegue nel livello;
// alcune correnti ascensionali che ti permettono di passare nei punti di vuoto".
// Nel Bosco Rovesciato l'uscita non è più la corda: dall'orlo dell'affaccio si scende saltando di cappello in cappello (funghi capovolti: il gambo sale
// nella roccia, il cappello pende e la sua faccia piatta guarda in alto), girando attorno alla guglia; a metà un vuoto troppo largo si passa con una
// CORRENTE che ti solleva (spore dorate che salgono). Dal fungo più profondo si scende al piano dopo. Negli altri affacci una corrente permette di attraversare il vuoto.
// La sentinella non considera "fuori dalle zone calpestabili" chi sta su un cappello, né "caduta senza fine" chi galleggia in una corrente.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"

UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp

namespace {
struct FGfPedana { FVector Top; float R; };
struct FGfCorrente { FVector Base; float R; float ZTop; TWeakObjectPtr<UInstancedStaticMeshComponent> Ism; TArray<FVector> Pos; TArray<float> Sc; };   /* (15 nov) spore in un gruppo di istanze: prima 26 attori per corrente */
TArray<FGfPedana> GfPedane; TArray<FGfCorrente> GfCorrenti; bool GfInCorrente = false; float GfAirControlOrig = -1.f; bool GfNeon = false; bool GfOmbra = true; TWeakObjectPtr<UInstancedStaticMeshComponent> GfOrli;
UMaterialInterface* GfBagliore() { static UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo")); if (M && !M->IsRooted()) M->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */ return M; }
AStaticMeshActor* GfPezzo(UWorld* W, TArray<AActor*>& FA, UStaticMesh* M, const FTransform& T, UMaterialInterface* Mat, bool bCol)
{
	if (!W || !M) return nullptr;
	AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(T.GetLocation(), T.Rotator()); if (!A) return nullptr;
	UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); A->SetActorScale3D(T.GetScale3D());
	if (Mat) for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Mat);
	if (bCol) { C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); C->SetCollisionResponseToAllChannels(ECR_Block); } else C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCanEverAffectNavigation(false); C->SetCastShadow(GfOmbra); FA.Add(A); return A;
}
}

void GolaFunghiNeon(bool b) { GfNeon = b; }   /* piani 16-20: lamelle neon azzurre e viola (M_FungoNeon) */
void GolaFunghiPulisci() { GfPedane.Reset(); GfCorrenti.Reset(); GfInCorrente = false; GfOrli = nullptr; }
bool GolaSuPedana(const FVector& L) { for (const FGfPedana& P : GfPedane) if (FVector::Dist2D(L, P.Top) < P.R + 40.f && L.Z > P.Top.Z - 50.f && L.Z < P.Top.Z + 260.f) return true; return false; }
bool GolaInCorrente() { return GfInCorrente; }

// un fungo capovolto: faccia piatta del cappello in alto (si cammina lì), cappello che si stringe verso il basso, gambo che sale fino a GamboVerso
void GolaFungoPedana(UWorld* W, TArray<AActor*>& FA, const FVector& Top, float Diam, const FVector& GamboVerso, FRandomStream& R)
{
	static UStaticMesh* Cono = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cone.Cone")); if (Cono && !Cono->IsRooted()) Cono->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	static UStaticMesh* Cil = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); if (Cil && !Cil->IsRooted()) Cil->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	static UStaticMesh* Sfera = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")); if (Sfera && !Sfera->IsRooted()) Sfera->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	if (!Cono || !Cil) return;
	UObject* Outer = W->GetWorldSettings();
	UMaterialInterface* Carne = GcmPBR(Outer, TEXT("leaves_forest_ground"), 140.f, FLinearColor(0.95f, 0.78f, 0.55f));   // faccia del cappello: lamelle chiare
	UMaterialInterface* Pelle = GcmPBR(Outer, TEXT("weathered_peeling_timber"), 160.f, GfNeon ? FLinearColor(0.32f, 0.24f, 0.42f) : FLinearColor(0.75f, 0.42f, 0.25f));   // cappello e gambo: bruno-arancio (viola scuro nei piani neon)
	if (GfNeon) { static UMaterialInterface* Neon = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_FungoNeon.M_FungoNeon")); if (Neon && !Neon->IsRooted()) Neon->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
		if (Neon) { UMaterialInstanceDynamic* Mn = UMaterialInstanceDynamic::Create(Neon, Outer); const bool bViola = R.FRand() < 0.4f;
			Mn->SetVectorParameterValue(TEXT("ColoreA"), bViola ? FLinearColor(0.7f, 0.2f, 1.f) : FLinearColor(0.15f, 0.6f, 1.f)); Mn->SetVectorParameterValue(TEXT("ColoreB"), bViola ? FLinearColor(0.3f, 0.35f, 1.f) : FLinearColor(0.6f, 0.25f, 1.f));
			Mn->SetScalarParameterValue(TEXT("Forza"), 2.5f); Carne = Mn; } }
	const float H = Diam * 0.42f;
	// il cappello: cono capovolto (base piatta in alto = la pedana)
	GfPezzo(W, FA, Cono, FTransform(FRotator(180.f, R.FRandRange(0.f, 360.f), 0.f), Top - FVector(0, 0, H * 0.5f), FVector(Diam / 100.f, Diam / 100.f, H / 100.f)), Pelle, true);
	// la faccia con le lamelle, appena sopra
	GfPezzo(W, FA, Cil, FTransform(FRotator::ZeroRotator, Top - FVector(0, 0, 3.f), FVector(Diam * 0.96f / 100.f, Diam * 0.96f / 100.f, 0.06f)), Carne, true);
	// il gambo: dal cappello fino alla roccia sopra
	const FVector G0 = Top + FVector(0, 0, 4.f) + (GamboVerso - Top).GetSafeNormal2D() * Diam * 0.25f; const FVector Dg = GamboVerso - G0; const float Lg = Dg.Size();
	if (Lg > 50.f) GfPezzo(W, FA, Cil, FTransform(FRotationMatrix::MakeFromZ(Dg / Lg).Rotator(), G0 + Dg * 0.5f, FVector(Diam * 0.16f / 100.f, Diam * 0.16f / 100.f, Lg / 100.f)), Pelle, true);
	// orlo luminoso: spore dorate sotto il bordo del cappello
	if (Sfera && GfBagliore()) {   /* (15 nov) un solo gruppo di istanze per tutti gli orli del piano: prima 7 attori per fungo */
		if (!GfOrli.IsValid()) if (AActor* MzHo = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator)) { USceneComponent* Rt = NewObject<USceneComponent>(MzHo, TEXT("Orli")); MzHo->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(MzHo);
			UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(MzHo); I->SetStaticMesh(Sfera); I->SetupAttachment(Rt); I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(false); I->SetCanEverAffectNavigation(false); I->RegisterComponent();
			UMaterialInstanceDynamic* Md = UMaterialInstanceDynamic::Create(GfBagliore(), MzHo); Md->SetVectorParameterValue(TEXT("Colore"), GfNeon ? FLinearColor(0.4f, 0.8f, 1.f) : FLinearColor(1.f, 0.75f, 0.3f)); Md->SetScalarParameterValue(TEXT("Forza"), 1.2f); I->SetMaterial(0, Md); GfOrli = I; }
		if (UInstancedStaticMeshComponent* I = GfOrli.Get()) for (int32 k = 0; k < 7; k++) { const float A = k / 7.f * 2.f * PI + R.FRandRange(-0.2f, 0.2f);
			I->AddInstance(FTransform(FRotator::ZeroRotator, Top + FVector(FMath::Cos(A), FMath::Sin(A), 0.f) * Diam * 0.47f - FVector(0, 0, 30.f), FVector(0.12f)), true); } }
	GfPedane.Add({ Top, Diam * 0.5f });
}

// una colonna d'aria che sale: spore che salgono (le muove il Tick) e una luce tenue
void GolaCorrenteAggiungi(UWorld* W, TArray<AActor*>& FA, const FVector& Base, float Raggio, float ZTop)
{
	FGfCorrente C; C.Base = Base; C.R = Raggio; C.ZTop = ZTop;
	static UStaticMesh* Sfera = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")); if (Sfera && !Sfera->IsRooted()) Sfera->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	FRandomStream R(GetTypeHash(Base.ToString()));
	if (Sfera && GfBagliore()) if (AActor* H = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator)) {
		USceneComponent* Rt = NewObject<USceneComponent>(H, TEXT("Corrente")); H->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(H);
		UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(H); I->SetStaticMesh(Sfera); I->SetupAttachment(Rt); I->SetMobility(EComponentMobility::Movable);
		I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(false); I->SetCanEverAffectNavigation(false); I->RegisterComponent();
		UMaterialInstanceDynamic* Md = UMaterialInstanceDynamic::Create(GfBagliore(), H); Md->SetVectorParameterValue(TEXT("Colore"), FLinearColor(0.85f, 1.f, 0.55f)); Md->SetScalarParameterValue(TEXT("Forza"), 1.4f); I->SetMaterial(0, Md);
		TArray<FTransform> Tr;
		for (int32 k = 0; k < 26; k++) { const float A = R.FRandRange(0.f, 2.f * PI), D = Raggio * FMath::Sqrt(R.FRand()); const FVector P(Base.X + FMath::Cos(A) * D, Base.Y + FMath::Sin(A) * D, R.FRandRange(ZTop - 1800.f, ZTop + 200.f)); const float S = R.FRandRange(0.05f, 0.1f);
			C.Pos.Add(P); C.Sc.Add(S); Tr.Add(FTransform(FRotator::ZeroRotator, P, FVector(S))); }
		I->AddInstances(Tr, false, true); C.Ism = I; }
	if (APointLight* L = W->SpawnActor<APointLight>(FVector(Base.X, Base.Y, ZTop - 300.f), FRotator::ZeroRotator)) {
		L->PointLightComponent->SetLightColor(FLinearColor(0.8f, 1.f, 0.55f)); L->PointLightComponent->SetIntensity(3000.f); L->PointLightComponent->SetAttenuationRadius(Raggio * 3.f); L->PointLightComponent->SetCastShadows(false); FA.Add(L); }
	GfCorrenti.Add(C);
}

void GolaCorrentiTick(UWorld* W, float Dt)
{
	if (!W || GfCorrenti.Num() == 0) { GfInCorrente = false; return; }
	ACharacter* P = Cast<ACharacter>(UGameplayStatics::GetPlayerPawn(W, 0)); UCharacterMovementComponent* M = P ? P->GetCharacterMovement() : nullptr;
	bool bDentro = false;
	static int32 GfFot = 0; GfFot++; const FVector GfPl = P ? P->GetActorLocation() : FVector::ZeroVector;
	for (FGfCorrente& C : GfCorrenti) {
		if ((GfFot & 1) == 0 && FVector::Dist2D(GfPl, C.Base) < 6000.f)   /* (15 nov) spore mosse a fotogrammi alterni e solo vicino al giocatore: 200 attori a ogni fotogramma costavano */
		if (UInstancedStaticMeshComponent* I = C.Ism.Get()) { TArray<FTransform> Tr; Tr.Reserve(C.Pos.Num());
			for (int32 k = 0; k < C.Pos.Num(); k++) { FVector& L = C.Pos[k]; L.Z += Dt * 840.f; if (L.Z > C.ZTop + 250.f) L.Z -= 2000.f; Tr.Add(FTransform(FRotator::ZeroRotator, L, FVector(C.Sc[k]))); }
			I->BatchUpdateInstancesTransforms(0, Tr, true, true, true); }
		if (M && FVector::Dist2D(P->GetActorLocation(), C.Base) < C.R && P->GetActorLocation().Z < C.ZTop + 150.f && P->GetActorLocation().Z > C.ZTop - 450.f) bDentro = true;   /* solo nella sua fascia: non risucchia i funghi del giro sotto */
	}
	if (M) {
		if (bDentro) {
			if (GfAirControlOrig < 0.f) GfAirControlOrig = M->AirControl;
			M->AirControl = 1.f;
			if (M->MovementMode == MOVE_Walking) M->SetMovementMode(MOVE_Falling);
			M->Velocity.Z = FMath::FInterpTo(M->Velocity.Z, 520.f, Dt, 6.f);   // ti solleva dolcemente; in cima la gravità ti fa ondeggiare
		} else if (GfAirControlOrig >= 0.f) { M->AirControl = GfAirControlOrig; GfAirControlOrig = -1.f; }
	}
	GfInCorrente = bDentro;
}

// LA DISCESA DEI FUNGHI nell'affaccio d'uscita: dall'orlo giù a spirale attorno al centro, con un vuoto da passare in corrente; ritorna il cappello più profondo
FVector GolaFunghiDiscesa(UWorld* W, TArray<AActor*>& FA, const FVector& Orlo, const FVector& Centro, float Rg, int32 F)
{
	GfNeon = F >= 16;
	FRandomStream R(F * 313 + 11);
	const float Rr = FMath::Max(Rg * 0.7f, 320.f), Diam = 390.f, Passo = 330.f; const float Ang = Passo / Rr;
	// (15 nov) negli affacci stretti la spirale fa piu di un giro: niente vuoto con la corrente (passava sopra i funghi bassi e ti risucchiava) e giri separati di almeno 3,4 m
	const float PerGiro = 2.f * PI * Rr / Passo; const bool bVuoto = PerGiro > 10.f;   /* un giro sotto = almeno 10 x 48 cm: fuori dalla fascia della corrente (4,5 m) */ const float Gradino = FMath::Max(48.f, 340.f / FMath::Max(1.f, PerGiro));
	const FVector Ov = Orlo - Centro; float A = FMath::Atan2(Ov.Y, Ov.X); const float Verso = R.FRand() < 0.5f ? 1.f : -1.f;
	float Z = Orlo.Z - 45.f; FVector Ultimo = Orlo;
	auto Punto = [&](float An, float Zz, float Rad) { return FVector(Centro.X + FMath::Cos(An) * Rad, Centro.Y + FMath::Sin(An) * Rad, Zz); };
	auto Gambo = [&](const FVector& T) { const FVector Vc = (Centro - T).GetSafeNormal2D(); return T + Vc * Rr * 0.55f + FVector(0, 0, 650.f + R.FRandRange(0.f, 300.f)); };
	// il primo fungo sporge dall'orlo, poi la spirale
	{ const FVector T0 = Orlo + (Centro - Orlo).GetSafeNormal2D() * 160.f + FVector(0, 0, -45.f); GolaFungoPedana(W, FA, T0, Diam + 40.f, T0 + FVector(0, 0, 500.f), R); Ultimo = T0; Z = T0.Z; }
	for (int32 i = 1; i <= 13; i++) {
		if (i == 7 && bVuoto) {   // IL VUOTO: tre passi senza funghi, in mezzo la corrente che ti porta dall'altra parte
			const FVector Mid = Punto(A + Verso * Ang * 2.f, Z, Rr);
			GolaCorrenteAggiungi(W, FA, FVector(Mid.X, Mid.Y, Z - 4000.f), 260.f, Z + 220.f);
			A += Verso * Ang * 4.f;
		} else A += Verso * Ang;
		Z -= Gradino;   // gradino: si scende camminando e si risale saltando
		const FVector T = Punto(A, Z, Rr); const bool bUltimo = i == 13;
		GolaFungoPedana(W, FA, T, bUltimo ? Diam * 1.45f : Diam, Gambo(T), R); Ultimo = T;
	}
	if (APointLight* L = W->SpawnActor<APointLight>(Ultimo + FVector(0, 0, 220.f), FRotator::ZeroRotator)) {
		L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.8f, 0.4f)); L->PointLightComponent->SetIntensity(6000.f); L->PointLightComponent->SetAttenuationRadius(900.f); L->PointLightComponent->SetCastShadows(false); FA.Add(L); }
	UE_LOG(LogTemp, Log, TEXT("[Gola] discesa dei funghi: %d cappelli, %d correnti (giri di %.1f funghi, gradino %.0f cm); fondo a %.0f cm sotto l orlo"), GfPedane.Num(), bVuoto ? 1 : 0, PerGiro, Gradino, Orlo.Z - Ultimo.Z);
	return Ultimo;
}

// per le prove: base e cima della prima corrente del piano
bool GolaCorrentePrima(FVector& Base, float& ZTop) { if (!GfCorrenti.Num()) return false; Base = GfCorrenti[0].Base; ZTop = GfCorrenti[0].ZTop; return true; }

// (15 nov) PIANI 16-20: i FUNGHI CAPOVOLTI sopra lo strato (riferimento di Brendon: cappelli azzurri e viola neon, gambi che salgono a masse di roccia,
// passerelle di legno a zig-zag tra un cappello e l'altro). Scenografia alta, irraggiungibile: niente collisioni, poche mesh (la scheda è una 1660 Ti).
UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
void GolaFunghiCapovoltiCielo(UWorld* W, TArray<AActor*>& FA, float RaggioStrato, int32 F)
{
	if (!W || F < 16 || F > 20) return;
	static UStaticMesh* Cono = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cone.Cone")); if (Cono && !Cono->IsRooted()) Cono->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	static UStaticMesh* Cil = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); if (Cil && !Cil->IsRooted()) Cil->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	static UStaticMesh* Cubo = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); if (Cubo && !Cubo->IsRooted()) Cubo->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	UMaterialInterface* Neon = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_FungoNeon.M_FungoNeon"));
	if (!Cono || !Cil || !Cubo || !Neon) return;
	UObject* Outer = W->GetWorldSettings(); FRandomStream R(F * 4049 + 5); GfOmbra = false;   /* scenografia alta: niente ombre (giganti e costose) */
	UMaterialInterface* Pelle = GcmPBR(Outer, TEXT("weathered_peeling_timber"), 400.f, FLinearColor(0.3f, 0.22f, 0.4f));
	UMaterialInterface* Legno = GcmPBR(Outer, TEXT("weathered_peeling_timber"), 120.f, FLinearColor(0.6f, 0.5f, 0.42f));
	TArray<UStaticMesh*> Rocce; for (const TCHAR* Id : { TEXT("namaqualand_cliff_02"), TEXT("rock_face_01"), TEXT("namaqualand_cliff_01") }) if (UStaticMesh* M = GolaMeshPH(Id)) Rocce.Add(M);
	struct FCap { FVector Top; float D; }; TArray<FCap> Caps;
	for (int32 i = 0; i < 18; i++) {
		const float A = R.FRandRange(0.f, 2.f * PI), Rr = RaggioStrato * FMath::Sqrt(R.FRandRange(0.05f, 0.85f));
		const FVector Top(FMath::Cos(A) * Rr, FMath::Sin(A) * Rr, R.FRandRange(2800.f, 6500.f)); const float D = R.FRandRange(800.f, 2200.f); const float H = D * 0.35f;
		UMaterialInstanceDynamic* Mn = UMaterialInstanceDynamic::Create(Neon, Outer); const bool bViola = R.FRand() < 0.4f;
		Mn->SetVectorParameterValue(TEXT("ColoreA"), bViola ? FLinearColor(0.75f, 0.2f, 1.f) : FLinearColor(0.15f, 0.6f, 1.f)); Mn->SetVectorParameterValue(TEXT("ColoreB"), bViola ? FLinearColor(0.35f, 0.3f, 1.f) : FLinearColor(0.6f, 0.25f, 1.f));
		Mn->SetScalarParameterValue(TEXT("Forza"), 3.f); Mn->SetScalarParameterValue(TEXT("Lamelle"), 140.f);
		GfPezzo(W, FA, Cono, FTransform(FRotator(180.f, R.FRandRange(0.f, 360.f), 0.f), Top - FVector(0, 0, H * 0.5f), FVector(D / 100.f, D / 100.f, H / 100.f)), Pelle, false);
		GfPezzo(W, FA, Cil, FTransform(FRotator::ZeroRotator, Top + FVector(0, 0, 2.f), FVector(D * 0.97f / 100.f, D * 0.97f / 100.f, 0.05f)), Mn, false);
		// il gambo sale, un po' storto, fino alla roccia sospesa
		const FVector Su = Top + FVector(R.FRandRange(-600.f, 600.f), R.FRandRange(-600.f, 600.f), R.FRandRange(3500.f, 5500.f)); const FVector Dg = Su - Top; const float Gd = D * R.FRandRange(0.06f, 0.1f);
		GfPezzo(W, FA, Cil, FTransform(FRotationMatrix::MakeFromZ(Dg.GetSafeNormal()).Rotator(), Top + Dg * 0.5f, FVector(Gd / 100.f, Gd / 100.f, Dg.Size() / 100.f)), Pelle, false);
		if (Rocce.Num()) { UStaticMesh* Rm = Rocce[R.RandRange(0, Rocce.Num() - 1)]; const FVector Rs = Rm->GetBoundingBox().GetSize(); const float Sr = D * 1.3f / FMath::Max(1.f, (float)FMath::Max(Rs.X, Rs.Y));
			GfPezzo(W, FA, Rm, FTransform(FRotator(180.f, R.FRandRange(0.f, 360.f), 0.f), Su + FVector(0, 0, Rs.Z * Sr * 0.4f), FVector(Sr, Sr, Sr * 0.6f)), nullptr, false); }
		Caps.Add({ Top, D });
	}
	// passerelle di legno a zig-zag tra i cappelli vicini, e corde che salgono alla roccia
	for (int32 i = 0; i < Caps.Num(); i++) {
		int32 J = -1; float Bd = 1e12f; for (int32 j = 0; j < Caps.Num(); j++) if (j != i) { const float D2 = FVector::DistSquared(Caps[i].Top, Caps[j].Top); if (D2 < Bd) { Bd = D2; J = j; } }
		if (J < 0 || J < i || FMath::Sqrt(Bd) > 4500.f) continue;
		const FVector A0 = Caps[i].Top + (Caps[J].Top - Caps[i].Top).GetSafeNormal2D() * Caps[i].D * 0.45f, B0 = Caps[J].Top + (Caps[i].Top - Caps[J].Top).GetSafeNormal2D() * Caps[J].D * 0.45f;
		const FVector Lat = FVector::CrossProduct((B0 - A0).GetSafeNormal(), FVector::UpVector) * 260.f; FVector Prev = A0;
		for (int32 s = 1; s <= 4; s++) { const FVector Nx = (s == 4) ? B0 : FMath::Lerp(A0, B0, s / 4.f) + Lat * ((s % 2) ? 1.f : -1.f); const FVector Ds = Nx - Prev;
			GfPezzo(W, FA, Cubo, FTransform(FRotationMatrix::MakeFromX(Ds.GetSafeNormal()).Rotator(), Prev + Ds * 0.5f, FVector(Ds.Size() / 100.f, 1.1f, 0.08f)), Legno, false);
			GfPezzo(W, FA, Cil, FTransform(FRotator::ZeroRotator, Nx + FVector(0, 0, 1800.f), FVector(0.04f, 0.04f, 36.f)), Legno, false);   // la corda verso l'alto
			Prev = Nx; }
	}
	GfOmbra = true;
	UE_LOG(LogTemp, Log, TEXT("[Gola] funghi capovolti sopra lo strato %d: %d cappelli neon"), F, Caps.Num());
}
