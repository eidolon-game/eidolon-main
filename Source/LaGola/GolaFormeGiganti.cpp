// LE FORME GIGANTI DEGLI STRATI (15 nov) — Docs\SCHEDE_BIOMI.md: "ogni mappa ha UNA forma gigante dominante". Fuori dalla corona di roccia, alte abbastanza
// da vedersi da ogni punto dello strato, fatte con asset già nel progetto ingranditi decine di volte (scheletro umano, statua, la chiesa di Soglia, rocce):
//  Lago (21-30): la TORRE SOMMERSA (la chiesa affondata e inclinata, una luce nelle finestre); Caldera (31-40): la COLONNA DI FIAMMA GELATA;
//  Mare (41-50): il CRANIO e la spina di un leviatano; Selva (51-60): il GIGANTE PIETRIFICATO (statua con la spada, sepolto a metà);
//  Tempo (71-80): la CATTEDRALE SPEZZATA, sospesa a metà crollo coi frammenti; Ventre (81-90): la CASSA TORACICA COLOSSALE sopra lo strato;
//  Bocca (91-100): l'ANELLO DI DENTI grandi come torri. (Bosco: l'albero colossale capovolto è in GolaVegetazione.cpp; Sole Nero: il sole nero è nel cielo.)
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"

UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp

extern UStaticMesh* GolaNuovoModello(const TCHAR*,const TCHAR*);

namespace {
// Un solo riferimento lontano, indipendente dalle colonne minori della pianta.
// Il bordo inferiore del piedistallo resta oltre il limite di gioco anche
// quando il sorteggio inclina di quindici gradi la direzione dominante.
static bool GfgCascata(UWorld* W, TArray<AActor*>& FA, const FVector& Asse,
    float MezzoLato, float Corona, float Yaw, FVector& Fuoco)
{
    UStaticMesh* M = GolaNuovoModello(TEXT("Monumenti"),TEXT("M01_A"));
    if (!IsValid(M) || M->GetStaticMaterials().Num() < 3) return false;
    for (const FStaticMaterial& Voce : M->GetStaticMaterials())
        if (!Voce.MaterialInterface) return false;
    const FBox B = M->GetBoundingBox();
    if (!B.IsValid || B.GetSize().ContainsNaN()) return false;
    const FVector Dim = B.GetSize();
    // L'import può unire la cornice bassa a due nodi oppure ometterla.
    // La vena principale dev'essere verticale in entrambi i casi.
    if (Dim.Z < 3800. || Dim.Z > 3960. || Dim.X < 1550. || Dim.X > 2680. ||
        Dim.Y < 1500. || Dim.Y > 2680. || B.Min.Z > 2. || B.Min.Z < -130.) return false;
    const double D = .5*(MezzoLato+Corona);
    const FVector Centro = Asse*D;
    const double LatoLibero = FMath::Max(FMath::Abs(Centro.X),FMath::Abs(Centro.Y))-MezzoLato;
    const double Margine = FMath::Min(LatoLibero,Corona-D)-225.;
    if (Margine < 800.) return false;
    const double ScalaZ = D*.79/Dim.Z;
    const double ScalaXY = FMath::Min(ScalaZ,Margine/B.GetExtent().Size2D());
    if (ScalaXY < ScalaZ*.42) return false;
    const FVector Scala(ScalaXY,ScalaXY,ScalaZ);
    const FRotator Rot(0.,Yaw,0.);
    const FVector Base(B.GetCenter().X,B.GetCenter().Y,0.);
    const FVector Pos = Centro-Rot.RotateVector(Base*Scala)-FVector(0.,0.,410.);
    AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(Pos,Rot);
    if (!A) return false;
    UStaticMeshComponent* Corpi = A->GetStaticMeshComponent();
    Corpi->SetMobility(EComponentMobility::Movable);
    Corpi->SetCanEverAffectNavigation(false);
    Corpi->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Corpi->SetGenerateOverlapEvents(false);
    Corpi->SetCastShadow(false);
    Corpi->bNeverDistanceCull = true;
    if (!Corpi->SetStaticMesh(M)) { A->Destroy(); return false; }
    A->SetActorScale3D(Scala);
    A->Tags.Add(TEXT("GolaCascataSale"));
    FA.Add(A);
    Fuoco = Centro+FVector(0.,0.,B.Max.Z*ScalaZ*.58-410.);
    UE_LOG(LogTemp,Log,TEXT("[SALINA] cascata=%s quota=%.0f margine=%.0f mira=%s"),
        *A->GetName(),B.Max.Z*ScalaZ-410.,Margine,*Fuoco.ToString());
    return true;
}

UStaticMesh* GfgMesh(const TCHAR* Path) { UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet); return M; }
AStaticMeshActor* GfgPezzo(UWorld* W, TArray<AActor*>& FA, UStaticMesh* M, const FVector& Pos, const FRotator& Rot, float AltezzaCm, UMaterialInterface* Mat = nullptr)
{
	if (!W || !M) return nullptr;
	const FBox B = M->GetBoundingBox(); const float Sc = AltezzaCm / FMath::Max(1.f, (float)B.GetSize().GetMax());
	AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(Pos, Rot); if (!A) return nullptr;
	UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); A->SetActorScale3D(FVector(Sc));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetCanEverAffectNavigation(false); C->bNeverDistanceCull = true; C->SetCullDistance(0.f);
	if (Mat) for (int32 i = 0; i < C->GetNumMaterials(); i++) C->SetMaterial(i, Mat);
	UE_LOG(LogTemp, Log, TEXT("[Gola] forma: %s a (%.0f %.0f %.0f) scala %.1f, ingombro %.0f m"), *M->GetName(), Pos.X, Pos.Y, Pos.Z, Sc, C->Bounds.BoxExtent.GetMax() * 0.02f);
	FA.Add(A); return A;
}
void GfgLuce(UWorld* W, TArray<AActor*>& FA, const FVector& P, FLinearColor Col, float Int, float Rad)
{
	if (APointLight* L = W->SpawnActor<APointLight>(P, FRotator::ZeroRotator)) { L->PointLightComponent->SetLightColor(Col); L->PointLightComponent->SetIntensity(Int); L->PointLightComponent->SetAttenuationRadius(Rad); L->PointLightComponent->SetCastShadows(false); FA.Add(L); }
}
}

void GolaFormaGigante(UWorld* W, TArray<AActor*>& FA, float RaggioCorona, int32 F)
{
	if (!W || F <= 0 || F == 69) return;
	const int32 B = FMath::Clamp((F - 1) / 10, 0, 9); FRandomStream R(F * 1301 + 77);
	// (15 nov) dentro la corona ma fuori dal piano giocabile (il quadrato): oltre la corona le pareti alte la nascondevano (vista dall alto). Direzione vicina a un asse, cosi resta fuori dal quadrato.
	const float MezzoLato = FMath::Max(2000.f, (RaggioCorona - 3000.f) / 1.42f);
	const float A = (R.RandRange(0, 3) * 90.f + R.FRandRange(-15.f, 15.f)) * PI / 180.f; const FVector Dir(FMath::Cos(A), FMath::Sin(A), 0.f); const float Yaw = FMath::RadiansToDegrees(A) + 180.f;
	const FVector Lontano = Dir * (MezzoLato * 1.22f + 2500.f);
	extern FVector GolaFormaGigantePos; GolaFormaGigantePos = Lontano + FVector(0, 0, Lontano.Size2D() * 0.55f);
	UObject* Outer = W->GetWorldSettings(); const TCHAR* Cosa = TEXT("");
	switch (B) {
	case 0: {
		if (GfgCascata(W, FA, Dir, MezzoLato, RaggioCorona, Yaw, GolaFormaGigantePos))
		{
			Cosa = TEXT("cascata di sale");
			break;
		}
		// Se manca il monumento restano i massi del primo allestimento.
		UStaticMesh* Rc = GolaMeshPH(TEXT("rock_face_01")); if (!Rc) Rc = GolaMeshPH(TEXT("rock_face_02"));
		if (Rc) { UMaterialInterface* Sl = GcmPBR(Outer, TEXT("old_stone_wall"), 1800.f, FLinearColor(1.6f, 1.6f, 1.65f)); const float Dl = Lontano.Size2D();
			for (int32 k = 0; k < 6; k++) GfgPezzo(W, FA, Rc, Lontano + FVector(R.FRandRange(-1500.f, 1500.f), R.FRandRange(-1500.f, 1500.f), -2000.f + k * Dl * 0.18f), FRotator(R.FRandRange(-5.f, 5.f), R.FRandRange(0.f, 360.f), 0.f), Dl * (0.33f - k * 0.025f), Sl);
			GfgLuce(W, FA, Lontano + FVector(0, 0, Dl * 0.5f), FLinearColor(0.75f, 0.9f, 1.f), 300000.f, Dl * 0.4f); Cosa = TEXT("colonna di sale"); }
		break; }
	case 2: {   // LA TORRE SOMMERSA: la chiesa di Soglia, enorme, affondata e inclinata; una luce calda nelle finestre
		if (UStaticMesh* Ch = GfgMesh(TEXT("/Game/LaGola/Env/SM_Soglia_Chiesa.SM_Soglia_Chiesa"))) {
			const float Dl = Lontano.Size2D(); GfgPezzo(W, FA, Ch, Lontano + FVector(0, 0, -Dl * 0.4f), FRotator(9.f, Yaw, -6.f), Dl * 1.25f, GcmPBR(Outer, TEXT("old_stone_wall"), 1500.f, FLinearColor(0.22f, 0.24f, 0.25f)));   /* scura: chiara si confondeva col cielo coperto e la nebbia del Lago */
			GfgLuce(W, FA, Lontano + FVector(0, 0, Dl * 0.62f), FLinearColor(1.f, 0.65f, 0.3f), 900000.f, Dl * 0.5f); Cosa = TEXT("torre sommersa"); }
		break; }
	case 3: {   // LA COLONNA DI FIAMMA GELATA: rocce verticali sovrapposte color ghiaccio con un bagliore ciano dentro
		UStaticMesh* Rc = GolaMeshPH(TEXT("rock_face_02")); if (!Rc) Rc = GolaMeshPH(TEXT("rock_face_01"));
		if (Rc) { UMaterialInterface* Gh = GcmPBR(Outer, TEXT("old_stone_wall"), 2000.f, FLinearColor(0.75f, 0.92f, 1.f));
			const float Dl = Lontano.Size2D(); for (int32 k = 0; k < 6; k++) GfgPezzo(W, FA, Rc, Lontano + FVector(R.FRandRange(-1500.f, 1500.f), R.FRandRange(-1500.f, 1500.f), -2000.f + k * Dl * 0.18f), FRotator(R.FRandRange(-6.f, 6.f), R.FRandRange(0.f, 360.f), 0.f), Dl * (0.35f - k * 0.03f), Gh);   /* (15 nov) alta quanto la distanza: spunta sempre sopra la corona */
			for (int32 k = 0; k < 4; k++) GfgLuce(W, FA, Lontano + FVector(0, 0, 4000.f + k * 7000.f), FLinearColor(0.35f, 0.85f, 1.f), 250000.f, 7000.f); Cosa = TEXT("colonna di fiamma gelata"); }
		// (15 nov) le LINGUE DI FIAMMA ferme a mezz aria: coni azzurri luminosi e trasparenti attorno e sopra la colonna (prima erano solo rocce grigie)
		if (UStaticMesh* Cn = GfgMesh(TEXT("/Engine/BasicShapes/Cone.Cone"))) if (UMaterialInterface* Bg = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo"))) {
			const float Dl = Lontano.Size2D(); UMaterialInstanceDynamic* Mf = UMaterialInstanceDynamic::Create(Bg, Outer); Mf->SetVectorParameterValue(TEXT("Colore"), FLinearColor(0.3f, 0.75f, 1.f)); Mf->SetScalarParameterValue(TEXT("Forza"), 0.9f);
			for (int32 k = 0; k < 14; k++) { const float Zf = Dl * R.FRandRange(0.25f, 1.15f); const float Af = R.FRandRange(0.f, 2.f * PI); const float Rf = Dl * 0.06f * (1.2f - Zf / (Dl * 1.3f));
				if (AStaticMeshActor* Fa = GfgPezzo(W, FA, Cn, Lontano + FVector(FMath::Cos(Af) * Rf, FMath::Sin(Af) * Rf, Zf), FRotator(R.FRandRange(-12.f, 12.f), R.FRandRange(0.f, 360.f), R.FRandRange(-12.f, 12.f)), Dl * R.FRandRange(0.12f, 0.3f), Mf)) Fa->SetActorScale3D(Fa->GetActorScale3D() * FVector(0.3f, 0.3f, 1.f)); } }   /* lingue strette e alte */
		break; }
	case 4: {   // IL LEVIATANO: cranio enorme a metà sepolto e la spina che si perde dietro la parete
		if (UStaticMesh* Cr = GfgMesh(TEXT("/Game/Human_Skeleton/Meshes/SM_Cranium.SM_Cranium"))) GfgPezzo(W, FA, Cr, Lontano + FVector(0, 0, Lontano.Size2D() * 0.1f), FRotator(-15.f, Yaw + 180.f, 10.f), Lontano.Size2D() * 0.75f);   /* girato: dall altra parte era un uovo liscio */
		if (UStaticMesh* Mx = GfgMesh(TEXT("/Game/Human_Skeleton/Meshes/SM_Jaw.SM_Jaw"))) GfgPezzo(W, FA, Mx, Lontano + FVector(0, 0, -6000.f) + Dir * 3000.f, FRotator(20.f, Yaw + 15.f, 0.f), 20000.f);
		if (UStaticMesh* Rb = GfgMesh(TEXT("/Game/Human_Skeleton/Meshes/SM_RibCage.SM_RibCage"))) GfgPezzo(W, FA, Rb, Lontano + Dir * 16000.f + FVector(0, 0, -2000.f), FRotator(80.f, Yaw, 0.f), 30000.f);
		Cosa = TEXT("leviatano"); break; }
	case 5: {   // IL GIGANTE PIETRIFICATO: la statua con la spada, enorme, sepolta fino al petto
		if (UStaticMesh* St = GfgMesh(TEXT("/Game/TA_Sample_Statue/Models/SM_TA_Sample_Statue_01.SM_TA_Sample_Statue_01"))) GfgPezzo(W, FA, St, Lontano + FVector(0, 0, -12000.f), FRotator(-8.f, Yaw, 4.f), 42000.f);
		if (UStaticMesh* Sw = GfgMesh(TEXT("/Game/TA_Sample_Statue/Models/SM_TA_Sample_Sword_01.SM_TA_Sample_Sword_01"))) GfgPezzo(W, FA, Sw, Lontano + Dir * -4000.f + FVector(R.FRandRange(-5000.f, 5000.f), 0.f, -3000.f), FRotator(70.f, Yaw + 40.f, 0.f), 30000.f);
		Cosa = TEXT("gigante pietrificato"); break; }
	case 7: {   // LA CATTEDRALE SPEZZATA: la chiesa in aria, inclinata, e i frammenti fermi a metà caduta
		if (UStaticMesh* Ch = GfgMesh(TEXT("/Game/LaGola/Env/SM_Soglia_Chiesa.SM_Soglia_Chiesa"))) {
			UMaterialInterface* Pt = GcmPBR(Outer, TEXT("old_stone_wall"), 1500.f, FLinearColor(0.5f, 0.46f, 0.42f));
			GfgPezzo(W, FA, Ch, Lontano + FVector(0, 0, Lontano.Size2D() * 0.45f), FRotator(28.f, Yaw, -14.f), Lontano.Size2D() * 0.7f, Pt);
			UStaticMesh* Pz = GfgMesh(TEXT("/Game/MedievalDungeon/Meshes/Architecture/Crypt/SM_Crypt_Pillar.SM_Crypt_Pillar")); UStaticMesh* Rc = GolaMeshPH(TEXT("namaqualand_boulder_02"));
			for (int32 k = 0; k < 18; k++) { UStaticMesh* M = (k % 2 && Pz) ? Pz : Rc; GfgPezzo(W, FA, M, Lontano + FVector(R.FRandRange(-9000.f, 9000.f), R.FRandRange(-9000.f, 9000.f), R.FRandRange(Lontano.Size2D() * 0.3f, Lontano.Size2D() * 0.9f)), FRotator(R.FRandRange(0.f, 360.f), R.FRandRange(0.f, 360.f), R.FRandRange(0.f, 360.f)), R.FRandRange(1500.f, 4000.f), Pt); }
			GfgLuce(W, FA, Lontano + FVector(0, 0, 9000.f), FLinearColor(1.f, 0.55f, 0.25f), 200000.f, 9000.f); Cosa = TEXT("cattedrale spezzata"); }
		break; }
	case 8: {   // LA CASSA TORACICA COLOSSALE: s'inarca sopra tutto lo strato, la spina sullo sfondo
		UMaterialInterface* Os = GcmPBR(Outer, TEXT("damaged_plaster"), 3200.f, FLinearColor(0.82f, 0.7f, 0.54f));   /* (24 nov) osso vecchio e scrostato: prima era liscio color pelle */
		if (UStaticMesh* Rb = GfgMesh(TEXT("/Game/Human_Skeleton/Meshes/SM_RibCage.SM_RibCage"))) GfgPezzo(W, FA, Rb, FVector(0, 0, 4000.f), FRotator(0.f, Yaw, 0.f), RaggioCorona * 2.6f, Os);
		if (UStaticMesh* Pv = GfgMesh(TEXT("/Game/Human_Skeleton/Meshes/SM_Pelvis.SM_Pelvis"))) GfgPezzo(W, FA, Pv, Lontano + FVector(0, 0, -3000.f), FRotator(0.f, Yaw, 0.f), 30000.f, Os);
		GfgLuce(W, FA, FVector(0, 0, 12000.f), FLinearColor(1.f, 0.25f, 0.2f), 300000.f, 30000.f); Cosa = TEXT("cassa toracica colossale"); break; }
	case 9: {   // L'ANELLO DI DENTI: tutt'attorno allo strato, grandi come torri
		UMaterialInterface* Sm = GcmPBR(Outer, TEXT("damaged_plaster"), 2600.f, FLinearColor(0.95f, 0.8f, 0.5f));   /* (24 nov) smalto ingiallito e scheggiato */
		static const TCHAR* Denti[] = { TEXT("SM_LowerCanine"), TEXT("SM_LowerFirstMolar"), TEXT("SM_LowerFirstPremolar"), TEXT("SM_LowerCentralIncisor"), TEXT("SM_LowerSecondMolar") };
		for (int32 k = 0; k < 16; k++) { const float Ak = k / 16.f * 2.f * PI; const FVector Dk(FMath::Cos(Ak), FMath::Sin(Ak), 0.f);
			if (UStaticMesh* Dm = GfgMesh(*FString::Printf(TEXT("/Game/Human_Skeleton/Meshes/%s.%s"), Denti[k % 5], Denti[k % 5])))
				GfgPezzo(W, FA, Dm, Dk * (RaggioCorona + 5000.f) + FVector(0, 0, -2500.f), FRotator(R.FRandRange(-10.f, 10.f), FMath::RadiansToDegrees(Ak), R.FRandRange(-12.f, 12.f)), R.FRandRange(14000.f, 22000.f), Sm); }
		Cosa = TEXT("anello di denti"); break; }
	default: return;
	}
	UE_LOG(LogTemp, Log, TEXT("[Gola] forma gigante dello strato %d: %s"), B, Cosa);
}
FVector GolaFormaGigantePos = FVector::ZeroVector;   // per le prove fotografiche
