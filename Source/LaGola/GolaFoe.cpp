#include "GolaFoe.h"
#include "GolaBakunawa.h"
#include "GolaProf.h"
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaCustodia.h"
#include "Components/StaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "AIController.h"
#include "Navigation/PathFollowingComponent.h"
#include "NavigationSystem.h"
#include "UObject/ConstructorHelpers.h"
#include "EngineUtils.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "GolaAudio.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/PackageName.h"
// LE CARICHE (18 nov) — Brendon: "se i mostri caricano potrebbero schiantarsi su muri, colonne, ostacoli"; "i boss non andranno mai nel vuoto, non si
// metterebbero mai a caricarmi se c'è un dirupo nell'area". La carica ora è uno slancio che dura ~0,8 s: colpisce il giocatore se gli passa addosso;
// se sbatte contro un ostacolo il mostro si schianta (barcolla, si ferisce, perde postura). Prima di caricare si controlla che sulla linea (e 4 m oltre)
// non ci sia vuoto. I padroni ricordano l'ultima casella sicura e non finiscono mai nel vuoto.
void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P);   // GolaPostura.cpp
void GolaVfx_Scossa(UWorld* Mondo, const FVector& Pos, float Forza, float Raggio);
namespace {
struct FGfCarica { float T = 0.f; FVector Dir = FVector::ZeroVector; bool bColpito = false; FGolaAttackDef A; };
TMap<TWeakObjectPtr<AGolaFoe>, FGfCarica> GfCariche;
TMap<TWeakObjectPtr<AGolaFoe>, FVector> GfSicuro;
// vero se la linea dal mostro al bersaglio (più 4 m di slancio) è tutta calpestabile
bool GfLineaSicura(const AGolaFoe* F, const FVector& Bersaglio)
{
	const AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F)); if (!GM || GM->CurrentFloor <= 0) return true;
	const FVector Da = F->GetActorLocation(); if (!GM->IsWalkableWorld(Da)) return true;   // fuori dalla griglia del piano (arene speciali): nessun controllo
	const FVector Dir = (Bersaglio - Da).GetSafeNormal2D(); const float Len = FVector::Dist2D(Da, Bersaglio) + 400.f;
	for (float s = 100.f; s <= Len; s += 100.f) if (!GM->IsWalkableWorld(Da + Dir * s)) return false;
	return true;
}
}
bool GolaCaricaSicura(const AGolaFoe* F, const FVector& Bersaglio) { return F && GfLineaSicura(F, Bersaglio); }

// LE MOSSE FIRMA (19 nov) — Brendon: "più attacchi dei mostri, a distanza solo dove ha senso". Ogni famiglia ha una mossa sua, con preavviso leggibile
// (anello rosso = non si para, schivala; arancio = si para). Solo mostri normali ed élite (i padroni hanno le loro combo), ogni ~8 s al massimo.
//  Bestia: BALZO (da 3 a 7,5 m ti salta addosso)          NonMorto: PRESA (ti afferra e ti tiene un attimo, ti dà Vuoto)
//  Spirito: SPARIZIONE (riappare alle tue spalle)          Demone: CERCHIO DI FIAMME (anello di fuoco attorno a sé, brucia)
//  Drago: COLPO DI CODA (anche dietro di sé, ti butta via)  Errante: DOPPIO COLPO (il secondo arriva quando credi sia finita)
namespace {
TMap<TWeakObjectPtr<AGolaFoe>, int32> GfFirma;    // mossa firma in preparazione
TMap<TWeakObjectPtr<AGolaFoe>, float> GfFirmaCd;  // tempo (mondo) dal quale può rifarla
uint32 GfFirmaSpiegata = 0;                       // la prima volta di ogni famiglia compare una riga che spiega la mossa
bool GfFirmaSempre = false; int32 GfFirmeFatte = 0;   // collaudo: forza la mossa firma e conta quelle andate a segno
}
void GolaFirmaSempre(bool b) { GfFirmaSempre = b; } int32 GolaFirmeFatte() { return GfFirmeFatte; }
int32 GolaFirmeViste() { int32 N = 0; for (int32 i = 0; i < 6; i++) if (GfFirmaSpiegata & (1u << i)) N++; return N; }
static float GfFirmaPrepara(AGolaFoe* F, AGolaCharacter* P, float D, bool bForza)
{
	if (!F || !P || F->bBoss || F->bMini || F->bComboActive) return -1.f;
	{ static const bool bTest = FParse::Param(FCommandLine::Get(), TEXT("collaudo")); if (bTest && !bForza) return -1.f; }   /* nel collaudo solo quando la prova le chiede: le altre prove devono restare prevedibili */
	UWorld* W = F->GetWorld(); const float Ora = W->GetTimeSeconds();
	if (!bForza) { if (const float* Cd = GfFirmaCd.Find(F)) if (Ora < *Cd) return -1.f; if (FMath::FRand() > 0.24f) return -1.f; }
	const int32 Fam = (int32)F->Def.Fam; float Wu = -1.f;
	const float R = F->Def.Attacks.Num() ? F->Def.Attacks[0].Range : 180.f;
	switch (Fam) {
	case 0: if (D < 750.f && GolaCaricaSicura(F, P->GetActorLocation())) Wu = 0.55f; break;
	case 1: if (D < R + 90.f) Wu = 0.8f; break;
	case 2: if (D < 900.f) { const FVector Dietro = P->GetActorLocation() - P->GetActorForwardVector() * 170.f;
		AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F)); FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(F); Q.AddIgnoredActor(P);
		const bool bLibero = !W->LineTraceSingleByChannel(H, P->GetActorLocation(), Dietro, ECC_WorldStatic, Q) && (!GM || GM->CurrentFloor <= 0 || GM->IsWalkableWorld(Dietro));
		if (bLibero) { if (GM) { GM->SpawnVFX(TEXT("Sfera"), F->GetActorLocation(), FRotator::ZeroRotator, 0.4f, 1.2f, 0.35f); GM->SpawnVFX(TEXT("Sfera"), Dietro, FRotator::ZeroRotator, 0.2f, 1.0f, 0.35f); }
			F->SetActorLocation(FVector(Dietro.X, Dietro.Y, F->GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
			F->SetActorRotation(FRotator(0, (P->GetActorLocation() - Dietro).Rotation().Yaw, 0)); Wu = 0.45f; } } break;
	case 3: if (D < 420.f) Wu = 0.9f; break;
	case 4: if (D < R + 220.f) Wu = 0.7f; break;
	case 5: if (D < R + 60.f) Wu = 0.5f; break;
	default: break; }
	if (Wu < 0.f) return -1.f;
	GfFirma.Add(F, Fam); GfFirmaCd.Add(F, Ora + 8.f);
	const bool bParabile = Fam == 2 || Fam == 5;
	if (F->RingMID) F->RingMID->SetVectorParameterValue("Color", bParabile ? FLinearColor(1.f, 0.5f, 0.05f) : FLinearColor(1.f, 0.02f, 0.02f));
	if (F->BodyMID) F->BodyMID->SetVectorParameterValue("Color", bParabile ? FLinearColor(1.f, 0.55f, 0.1f) : FLinearColor(1.f, 0.1f, 0.1f));
	if (F->Ring) F->Ring->SetVisibility(true);
	if (!bParabile) GolaSfx(F, TEXT("Colpo_Metallo"), F->GetActorLocation(), 0.4f, 2.1f);
	if (!(GfFirmaSpiegata & (1u << Fam))) { GfFirmaSpiegata |= 1u << Fam;
		static const TCHAR* Sp[6] = { TEXT("si raccoglie per un BALZO: scansati di lato"), TEXT("allunga le mani per una PRESA: non si para, rotola via"),
			TEXT("SPARISCE e riappare alle tue spalle: girati e para"), TEXT("accende un CERCHIO DI FIAMME attorno a sé: allontanati"),
			TEXT("prepara un COLPO DI CODA: arriva anche dietro di lui"), TEXT("finge di aver finito: il DOPPIO COLPO si para due volte") };
		if (AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F))) GM->Msg(FString::Printf(TEXT("%s %s"), *F->Def.Name, Sp[Fam])); }
	return Wu;
}
// risolve la mossa firma al momento del colpo; vero se l'ha gestita (il colpo normale non parte)
static bool GfFirmaColpo(AGolaFoe* F, AGolaCharacter* P, const FGolaAttackDef& A0)
{
	int32 Fam = -1; if (!GfFirma.RemoveAndCopyValue(F, Fam) || !P) return false;
	GfFirmeFatte++;
	UWorld* W = F->GetWorld(); AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F));
	const FVector To = (P->GetActorLocation() - F->GetActorLocation()); const float D = To.Size2D(); const FVector Dir = To.GetSafeNormal2D();
	const float Rc = F->GetSimpleCollisionRadius();
	FGolaAttackDef A = A0; TWeakObjectPtr<AGolaFoe> Wf = F; TWeakObjectPtr<AGolaCharacter> Wp = P;
	switch (Fam) {
	case 0: {   // BALZO: salta, colpisce all'atterraggio se sei ancora lì
		F->PlayAnim(TEXT("Jump"), false, 0.6f); F->LaunchCharacter(Dir * D * 1.25f + FVector(0, 0, 650.f), true, true);
		A.Kind = EGolaAtk::Carica; A.Damage *= 1.3f; FTimerHandle Th;
		W->GetTimerManager().SetTimer(Th, [Wf, Wp, A]() { AGolaFoe* X = Wf.Get(); AGolaCharacter* Y = Wp.Get(); if (!X || !Y || X->bDead) return;
			if (FVector::Dist2D(X->GetActorLocation(), Y->GetActorLocation()) < X->GetSimpleCollisionRadius() + 150.f) Y->ReceiveHit(X, A, X->GetActorLocation());
			if (AGolaGameMode* G2 = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(X))) G2->SpawnVFX(TEXT("Onda_Urto"), X->GetActorLocation() - FVector(0, 0, 70), FRotator::ZeroRotator, 0.2f, 1.4f, 0.35f); }, 0.55f, false);
		return true; }
	case 1: {   // PRESA
		F->PlayAnim(TEXT("Attack"), false, 0.6f);
		if (D <= A.Range + 70.f + Rc * 0.3f) { A.Kind = EGolaAtk::Imparabile; A.Damage *= 1.4f;
			if (P->ReceiveHit(F, A, F->GetActorLocation())) { P->Vuoto = FMath::Min(100.f, P->Vuoto + 4.f); P->bStaggered = true; P->StaggerT = FMath::Max(P->StaggerT, 0.9f); P->Say(FString::Printf(TEXT("%s ti afferra!"), *F->Def.Name)); } }
		return true; }
	case 3: {   // CERCHIO DI FIAMME
		if (GM) { GM->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.4f, 7.6f, 0.5f); GM->SpawnVFX(TEXT("Colonna_Fuoco"), F->GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.5f, 1.4f, 0.6f); }
		if (D < 380.f + Rc) { A.Kind = EGolaAtk::Onda; A.Damage *= 1.1f; if (P->ReceiveHit(F, A, F->GetActorLocation())) P->AccumulaStato(1, 30.f); }
		return true; }
	case 4: {   // COLPO DI CODA: tutto attorno
		F->PlayAnim(TEXT("Attack"), false, 0.6f);
		if (GM) GM->SpawnVFX(TEXT("Scia"), F->GetActorLocation(), FRotator(0, F->GetActorRotation().Yaw + 180.f, 0), 1.2f, 2.0f, 0.4f, 540.f, F);
		if (D < A.Range + 180.f + Rc * 0.3f) { A.Kind = EGolaAtk::Imparabile; A.Damage *= 1.2f; if (P->ReceiveHit(F, A, F->GetActorLocation())) P->LaunchCharacter(Dir * 900.f + FVector(0, 0, 300.f), true, true); }
		return true; }
	case 5: {   // DOPPIO COLPO: il primo subito, il secondo dopo 0,35 s (entrambi parabili)
		if (D <= A.Range + 60.f) P->ReceiveHit(F, A, F->GetActorLocation());
		FTimerHandle Th; A.Kind = EGolaAtk::Normale;
		W->GetTimerManager().SetTimer(Th, [Wf, Wp, A]() { AGolaFoe* X = Wf.Get(); AGolaCharacter* Y = Wp.Get(); if (!X || !Y || X->bDead) return;
			if (X->RingMID) X->RingMID->SetVectorParameterValue("Color", FLinearColor(1.f, 0.5f, 0.05f));
			X->PlayAnim(TEXT("Attack"), false, 0.4f);
			if (FVector::Dist2D(X->GetActorLocation(), Y->GetActorLocation()) <= A.Range + 80.f) Y->ReceiveHit(X, A, X->GetActorLocation()); }, 0.35f, false);
		return true; }
	default: return false;   // Spirito: dopo la sparizione il colpo è quello normale (parabile)
	}
}

static void GfCaricaTick(AGolaFoe* F, float Dt)
{
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F));
	// padroni e minori: mai nel vuoto
	if ((F->bBoss || F->bMini) && GM && GM->CurrentFloor > 0) {
		const FVector L = F->GetActorLocation(); const bool bSu = GM->IsWalkableWorld(L);
		if (bSu && F->GetCharacterMovement() && F->GetCharacterMovement()->IsMovingOnGround()) GfSicuro.FindOrAdd(F) = L;
		else if (!bSu) if (const FVector* S = GfSicuro.Find(F)) if (FVector::Dist2D(*S, L) > 150.f && F->GetCharacterMovement() && F->GetCharacterMovement()->IsFalling()) {
			F->SetActorLocation(*S + FVector(0, 0, 30.f), false, nullptr, ETeleportType::TeleportPhysics); F->GetCharacterMovement()->StopMovementImmediately(); }
	}
	FGfCarica* C = GfCariche.Find(F); if (!C) return;
	C->T += Dt; if (F->bDead || C->T > 0.85f) { GfCariche.Remove(F); return; }
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(F, 0));
	const FVector L = F->GetActorLocation(); const float R = F->GetSimpleCollisionRadius();
	if (P && !C->bColpito && FVector::Dist2D(P->GetActorLocation(), L) < R + 110.f + C->A.Range * 0.3f && FMath::Abs(P->GetActorLocation().Z - L.Z) < 200.f) { C->bColpito = true; P->ReceiveHit(F, C->A, L - C->Dir * 100.f); }
	if (C->T < 0.08f) return;   // il primo istante: lo slancio sta partendo
	FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(F); if (P) Q.AddIgnoredActor(P);
	const bool bMuro = F->GetWorld()->SweepSingleByChannel(H, L, L + C->Dir * (R + 60.f), FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeSphere(FMath::Max(30.f, R * 0.6f)), Q)
		&& H.ImpactNormal.Z < 0.6f;   // un muro, non il pavimento o una rampa
	if (!bMuro) return;
	// SCHIANTO
	GfCariche.Remove(F);
	const bool bGrosso = F->bBoss || F->bMini;
	F->GetCharacterMovement()->StopMovementImmediately();
	F->Stagger(bGrosso ? 1.2f : 1.8f);
	F->HurtBy(nullptr, F->MaxHP * (bGrosso ? 0.02f : 0.12f));
	GolaPosturaColpo(F, bGrosso ? 60.f : 45.f, P);
	if (GM) GM->SpawnVFX(TEXT("Onda_Urto"), H.ImpactPoint, FRotator::ZeroRotator, 0.35f, 1.4f, 0.4f);
	GolaVfx_Scossa(F->GetWorld(), H.ImpactPoint, 10.f, 1100.f);
	GolaSfx(F, TEXT("Colpo_Metallo"), H.ImpactPoint, 1.1f, 0.5f);
	if (P) P->Say(FString::Printf(TEXT("%s si schianta contro l'ostacolo!"), *F->Def.Name));
}


AGolaFoe::AGolaFoe() {
	PrimaryActorTick.bCanEverTick = true;
	// la camera del giocatore non deve sbattere contro mostri e guardie (prima finiva a 1 m dal personaggio)
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); GetMesh()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
	AIControllerClass = AAIController::StaticClass();
	GetCapsuleComponent()->InitCapsuleSize(40.f, 90.f); GetCapsuleComponent()->CanCharacterStepUpOn = ECB_No;   /* (28 nov) il protagonista non ci sale sopra */
	GetMesh()->SetVisibility(false);
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0, 540, 0);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cyl(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Sph(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Pla(TEXT("/Engine/BasicShapes/Plane.Plane"));
	Body = CreateDefaultSubobject<UStaticMeshComponent>("Body"); Body->SetupAttachment(RootComponent);
	if (Cyl.Succeeded()) Body->SetStaticMesh(Cyl.Object);
	Body->SetRelativeScale3D(FVector(0.8f, 0.8f, 1.6f)); Body->SetRelativeLocation(FVector(0,0,-10)); Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Head = CreateDefaultSubobject<UStaticMeshComponent>("Head"); Head->SetupAttachment(RootComponent);
	if (Sph.Succeeded()) Head->SetStaticMesh(Sph.Object);
	Head->SetRelativeScale3D(FVector(0.55f)); Head->SetRelativeLocation(FVector(0,0,95)); Head->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Ring = CreateDefaultSubobject<UStaticMeshComponent>("Ring"); Ring->SetupAttachment(RootComponent);
	if (Pla.Succeeded()) Ring->SetStaticMesh(Pla.Object);
	Ring->SetRelativeLocation(FVector(0,0,-88)); Ring->SetRelativeScale3D(FVector(3.f)); Ring->SetVisibility(false); Ring->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	AuraLight = CreateDefaultSubobject<UPointLightComponent>("Aura"); AuraLight->SetupAttachment(RootComponent);
	AuraLight->SetRelativeLocation(FVector(0,0,20)); AuraLight->SetIntensity(0.f); AuraLight->SetAttenuationRadius(420.f); AuraLight->SetCastShadows(false); AuraLight->SetVisibility(false);
}

void AGolaFoe::BeginPlay() { Super::BeginPlay(); GetMesh()->SetCanEverAffectNavigation(false); GetMesh()->bEnableUpdateRateOptimizations = true; Build();
	if (bBoss && Floor == 101 && Def.Name == TEXT("Abel")) {
		UNavigationSystemV1* MzNav101 = UNavigationSystemV1::GetCurrent(GetWorld());
		const ANavigationData* MzRete101 = MzNav101 ? MzNav101->GetDefaultNavDataInstance(FNavigationSystem::DontCreate) : nullptr;
		const FVector MzBase101 = GetActorLocation() - FVector(0.,0.,GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
		FNavLocation MzPunto101;
		const bool bMzNav101 = MzRete101 && MzNav101->ProjectPointToNavigation(MzBase101, MzPunto101, FVector(145.,145.,180.), MzRete101)
			&& FVector::Dist2D(MzBase101, MzPunto101.Location) <= 135. && FMath::Abs(MzPunto101.Location.Z - MzBase101.Z) <= 70.;
		UE_LOG(LogTemp, Display, TEXT("[ABEL_PASSO] attore=%s base=%s rete=%d appoggio=%d moto=diretto"), *GetName(), *MzBase101.ToString(), int32(MzRete101 != nullptr), int32(bMzNav101));
	}
}   /* (14 nov) URO: i mostri lontani o piccoli a schermo animano meno spesso (250 per piano) */

static UStaticMesh* MeshFor(const FString& Name) {
	static const TMap<FString, FString> M = {
		// blocco 1 — cripte di sale
		{TEXT("Medico della Peste"),TEXT("Cittadino_3")},   // il medico che scende nella Gola: corpo da cittadino, vestito di nero con becco e cappello (MedicoVesti)
		{TEXT("Ratto di sale"),TEXT("Ratto_Sale")}, {TEXT("Berretto Rosso"),TEXT("Berretto_Rosso")}, {TEXT("Ghoul"),TEXT("Ghoul")}, {TEXT("Scheletro di sale"),TEXT("Scheletro_Sale")}, {TEXT("Barghest"),TEXT("Barghest")}, {TEXT("Esploratore Smarrito"),TEXT("Esploratore_Smarrito")}, {TEXT("Soldato di Aurenne"),TEXT("Soldato_Aurenne")}, {TEXT("Mimic"),TEXT("Mimic")},
		{TEXT("Annis Faccia Blu"),TEXT("Annis_Faccia_Blu")}, {TEXT("Gashadokuro"),TEXT("Gashadokuro")}, {TEXT("Re delle Ossa Cave"),TEXT("Gashadokuro")},
		// blocco 2 — bosco rovesciato
		{TEXT("Spiritello di Leshy"),TEXT("Spiritello_Leshy")}, {TEXT("Jorogumo"),TEXT("Jorogumo")}, {TEXT("Peluda"),TEXT("Barghest")}, {TEXT("Strzyga"),TEXT("Strzyga")}, {TEXT("Nue"),TEXT("Nue")}, {TEXT("Pellegrino Senza Volto"),TEXT("Pellegrino_Senza_Volto")},
		{TEXT("Leshy Antico"),TEXT("Leshy_Antico")}, {TEXT("Chimera"),TEXT("Chimera")}, {TEXT("Chimera dai Tre Cuori"),TEXT("Chimera")},
		// blocco 3 — lago
		{TEXT("Kelpie"),TEXT("Kelpie")}, {TEXT("Annegata"),TEXT("Annegata")}, {TEXT("Bukavac"),TEXT("Cinghiale_Guerra")}, {TEXT("Each-uisge"),TEXT("Each_uisge")}, {TEXT("Grootslang giovane"),TEXT("Grootslang_Giovane")}, {TEXT("Coro degli Annegati"),TEXT("Coro_Annegati")},
		{TEXT("Bukavac Urlante"),TEXT("Cinghiale_Guerra")}, {TEXT("Nuckelavee"),TEXT("Nuckelavee")}, {TEXT("Nuckelavee Scorticato"),TEXT("Nuckelavee")},
		// blocco 4 — Caldera Bianca
		{TEXT("Salamandra di Brina"),TEXT("Salamandra_Brina")}, {TEXT("Fuoco Freddo"),TEXT("Fuoco_Freddo")}, {TEXT("Jotun della Caldera"),TEXT("Jotun_Caldera")}, {TEXT("Yuki-onna"),TEXT("Yuki_Onna")}, {TEXT("Discensore Gelato"),TEXT("Discensore_Gelato")},
		{TEXT("Cuore di Ghiaccio"),TEXT("Cuore_Ghiaccio")}, {TEXT("Surtr Capovolto"),TEXT("Surtr_Capovolto")},
		// 41-100 (mesh riusate finché non arrivano le definitive)
		{TEXT("Medusa Pendula"),TEXT("Fuoco_Freddo")}, {TEXT("Granchio di Soffitto"),TEXT("Jorogumo")}, {TEXT("Annegato Sospeso"),TEXT("Annegata")}, {TEXT("Sirena Rovescia"),TEXT("Yuki_Onna")}, {TEXT("Kraken Giovane"),TEXT("Jorogumo")}, {TEXT("Leviatano del Soffitto"),TEXT("Grootslang_Giovane")},
		{TEXT("Lupo di Basalto"),TEXT("Barghest")}, {TEXT("Statua che Respira"),TEXT("Soldato_Aurenne")}, {TEXT("Mantide di Quarzo"),TEXT("Jorogumo")}, {TEXT("Golem di Muschio"),TEXT("Leshy_Antico")}, {TEXT("Il Pastore Pietrificato"),TEXT("Pellegrino_Senza_Volto")}, {TEXT("Madre di Pietra"),TEXT("Annis_Faccia_Blu")}, {TEXT("Grootslang"),TEXT("Grootslang")}, {TEXT("Grootslang giovane"),TEXT("Grootslang")}, {TEXT("Nuckelavee"),TEXT("Nuckelavee")}, {TEXT("Nuckelavee Scorticato"),TEXT("Nuckelavee")},
		{TEXT("Hafgufa"),TEXT("Hafgufa")}, {TEXT("Hafgufa l'Arcipelago"),TEXT("Hafgufa")}, {TEXT("Bakunawa"),TEXT("Bakunawa")}, {TEXT("Bakunawa Mangialune"),TEXT("Bakunawa")}, {TEXT("Falag"),TEXT("Falag")}, {TEXT("Falag che Inghiotte"),TEXT("Falag")},
		{TEXT("Camazotz"),TEXT("Camazotz")}, {TEXT("Camazotz di Xibalba"),TEXT("Camazotz")}, {TEXT("Qalupalik"),TEXT("Qalupalik")}, {TEXT("Pesta"),TEXT("Pesta_Scopa")},
		{TEXT("Ombra Staccata"),TEXT("Famiglio_Spettro")}, {TEXT("Eco Solido"),TEXT("Cuore_Ghiaccio")}, {TEXT("Cieco Luminoso"),TEXT("Jotun_Caldera")}, {TEXT("Falena Nera"),TEXT("Falena_Nera")}, {TEXT("Il Portatore di Lanterna"),TEXT("Discensore_Gelato")}, {TEXT("Il Sole Nero"),TEXT("Fuoco_Freddo")},
		{TEXT("Vecchio Bambino"),TEXT("Ghoul")}, {TEXT("Soldato di Domani"),TEXT("Soldato_Aurenne")}, {TEXT("Clessidra Vivente"),TEXT("Cuore_Ghiaccio")}, {TEXT("Il Tuo Riflesso"),TEXT("Esploratore_Smarrito")}, {TEXT("Cronomante Cieco"),TEXT("NPC_Orwen")}, {TEXT("Ouroboros di Cenere"),TEXT("Grootslang_Giovane")},
		{TEXT("Polipo di Carne"),TEXT("Coro_Annegati")}, {TEXT("Denti Erranti"),TEXT("Mimic")}, {TEXT("Feto di Pietra"),TEXT("Annis_Faccia_Blu")}, {TEXT("Coro di Bocche"),TEXT("Coro_Annegati")}, {TEXT("La Lingua"),TEXT("Grootslang_Giovane")}, {TEXT("Il Cuore che Respira"),TEXT("Cuore_Ghiaccio")},
		{TEXT("Ricordo Mangiato"),TEXT("Errante_Citta")}, {TEXT("Dente del Patto"),TEXT("Jotun_Caldera")}, {TEXT("Fata Spenta"),TEXT("Yuki_Onna")}, {TEXT("Discensore di Rango S"),TEXT("Soldato_Aurenne")}, {TEXT("La Prima Gola"),TEXT("Pellegrino_Senza_Volto")}, {TEXT("Il Patto"),TEXT("Leshy_Antico")} };
	if (const FString* F = M.Find(Name)) return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Meshes/SM_%s.SM_%s"), **F, **F));
	return nullptr;
}
static FString CreatureFor(const FString& Name) {
	if (Name == TEXT("Abel, la voce nel buio")) return TEXT("Camazotz_di_Xibalba");
	if (Name == TEXT("Mangialune")) return TEXT("Bakunawa_Mangialune");
	// IL VELLUTO e LA CASA DEL PECCATO: modelli propri (succubi, regine, le trenta cortigiane, il marito)
	if (Name == TEXT("Succube")) return TEXT("Succube"); if (Name == TEXT("Succube Padrona")) return TEXT("Succube_Padrona"); if (Name == TEXT("Matrona del Velluto")) return TEXT("Matrona_Velluto");
	if (Name == TEXT("Marito")) return TEXT("Marito"); if (Name.StartsWith(TEXT("Cortigiana "))) return TEXT("Cortigiana_") + Name.Mid(11);
	{ static const TCHAR* Q[9][2] = { { TEXT("Scarlatta"), TEXT("Regina_Fuoco") }, { TEXT("Zaffira"), TEXT("Regina_Gelo") }, { TEXT("Marina"), TEXT("Regina_Acqua") }, { TEXT("Folgore"), TEXT("Regina_Tuono") }, { TEXT("Smeralda"), TEXT("Regina_Erba") },
		{ TEXT("Brezza"), TEXT("Regina_Vento") }, { TEXT("Aurora"), TEXT("Regina_Sacro") }, { TEXT("Notturna"), TEXT("Regina_Vuoto") }, { TEXT("Morrigan"), TEXT("Morrigan") } };
	  if (Name.Contains(TEXT("Regina"))) for (int32 q = 0; q < 9; q++) if (Name.StartsWith(Q[q][0])) return Q[q][1]; }
	static const TMap<FString, FString> M = {
		{TEXT("Incappucciato della Setta"),TEXT("Cittadino_3")}, {TEXT("Il Campanaro"),TEXT("Cittadino_3")}, {TEXT("La Badessa Velata"),TEXT("Cittadino_3")}, {TEXT("Nyx"),TEXT("Yuki_Onna")}, {TEXT("Nyx, Madre della Notte"),TEXT("Yuki_Onna")}, {TEXT("Erebo"),TEXT("Il_Patto")}, {TEXT("Mira"),TEXT("Cittadino_4")}, {TEXT("Abel"),TEXT("Camazotz_di_Xibalba")}, {TEXT("Abel, Signore dello Xilabà"),TEXT("Camazotz_di_Xibalba")}, {TEXT("Abel, l'Ultimo Pugnale"),TEXT("Camazotz_di_Xibalba")}, {TEXT("Eva, serva di Abel"),TEXT("Cittadino_2")}, {TEXT("Isaia, servo di Abel"),TEXT("Cittadino_1")}, {TEXT("Servo di Abel"),TEXT("Cittadino_3")}, {TEXT("Rahu"),TEXT("Surtr_dalla_Fiamma_Nera")}, {TEXT("Rahu, il Divoratore di Soli"),TEXT("Surtr_dalla_Fiamma_Nera")}, {TEXT("Rahu dell'Eclissi"),TEXT("Surtr_dalla_Fiamma_Nera")}, {TEXT("Erebo, l'Oscurità"),TEXT("Il_Patto")}, {TEXT("Erebo senza Notte"),TEXT("Il_Patto")}, {TEXT("Popolano infuriato"),TEXT("Cittadino_1")}, {TEXT("Avventore ubriaco"),TEXT("Cittadino_6")}, {TEXT("Avventuriero di spada"),TEXT("Cittadino_2")}, {TEXT("Mago avventuriero"),TEXT("Cittadino_5")}, {TEXT("Arciere avventuriero"),TEXT("Cittadino_4")},   // segnaposto finché non ci sono i modelli
		{TEXT("Goblin"),TEXT("Goblin")}, {TEXT("Hobgoblin"),TEXT("Hobgoblin")}, {TEXT("Re dei Goblin"),TEXT("Re_dei_Goblin")}, {TEXT("Berretto Rosso"),TEXT("Berretto_Rosso")},
		{TEXT("Ghoul"),TEXT("Ghoul")}, {TEXT("Ghoul Anziano"),TEXT("Ghoul_Anziano")}, {TEXT("Scheletro di sale"),TEXT("Scheletro_Sale")}, {TEXT("Capitano d'Ossa"),TEXT("Capitano_Ossa")},
		{TEXT("Gashadokuro"),TEXT("Gashadokuro")}, {TEXT("Re delle Ossa Cave"),TEXT("Re_delle_Ossa_Cave")}, {TEXT("Esploratore Smarrito"),TEXT("Esploratore_Smarrito")}, {TEXT("Soldato di Aurenne"),TEXT("Soldato_Aurenne")},
		{TEXT("Annis Faccia Blu"),TEXT("Annis_Faccia_Blu")}, {TEXT("Jotun della Caldera"),TEXT("Jotun_Caldera")}, {TEXT("Yuki-onna"),TEXT("Yuki_Onna")}, {TEXT("Barghest"),TEXT("Barghest")},
		{TEXT("Capobranco"),TEXT("Capobranco")}, {TEXT("Ratto di sale"),TEXT("Ratto_Sale")}, {TEXT("Ratto Madre"),TEXT("Ratto_Madre")}, {TEXT("Kelpie"),TEXT("Kelpie")}, {TEXT("Each-uisge"),TEXT("Each_uisge")},
		{TEXT("Bukavac"),TEXT("Bukavac")}, {TEXT("Bukavac Urlante"),TEXT("Bukavac_Urlante")}, {TEXT("Salamandra di Brina"),TEXT("Salamandra_Brina")}, {TEXT("Chimera"),TEXT("Chimera")}, {TEXT("Chimera dai Tre Cuori"),TEXT("Chimera_dai_Tre_Cuori")},
		{TEXT("Nue"),TEXT("Nue")}, {TEXT("Lupo di Basalto"),TEXT("Lupo_Basalto")}, {TEXT("Peluda"),TEXT("Peluda")}, {TEXT("Strzyga"),TEXT("Strzyga")}, {TEXT("Falena Nera"),TEXT("Falena_Nera")},
		{TEXT("Pellegrino Senza Volto"),TEXT("Pellegrino_Senza_Volto")}, {TEXT("Spiritello di Leshy"),TEXT("Spiritello_Leshy")}, {TEXT("Leshy Antico"),TEXT("Leshy_Antico")}, {TEXT("Fata Spenta"),TEXT("Fata_Spenta")},
		{TEXT("Discensore Gelato"),TEXT("Discensore_Gelato")}, {TEXT("Il Tuo Riflesso"),TEXT("Il_Tuo_Riflesso")}, {TEXT("Soldato di Domani"),TEXT("Soldato_di_Domani")}, {TEXT("Discensore di Rango S"),TEXT("Discensore_Rango_S")},
		{TEXT("Madre di Pietra"),TEXT("Madre_di_Pietra")}, {TEXT("Madre dai Mille Figli"),TEXT("Madre_dai_Mille_Figli")}, {TEXT("Cieco Luminoso"),TEXT("Cieco_Luminoso")}, {TEXT("Dente del Patto"),TEXT("Dente_del_Patto")},
		{TEXT("Vecchio Bambino"),TEXT("Vecchio_Bambino")}, {TEXT("Annegata"),TEXT("Annegata")}, {TEXT("Annegato Sospeso"),TEXT("Annegato_Sospeso")}, {TEXT("Sirena Rovescia"),TEXT("Sirena_Rovescia")},
		{TEXT("Statua che Respira"),TEXT("Statua_che_Respira")}, {TEXT("Il Pastore Pietrificato"),TEXT("Il_Pastore_Pietrificato")}, {TEXT("Il Pastore che Cammina"),TEXT("Il_Pastore_che_Cammina")}, {TEXT("Ombra Staccata"),TEXT("Ombra_Staccata")},
		{TEXT("Cronomante Cieco"),TEXT("Cronomante_Cieco")}, {TEXT("Cronomante che Vede"),TEXT("Cronomante_che_Vede")}, {TEXT("Ricordo Mangiato"),TEXT("Ricordo_Mangiato")}, {TEXT("Medusa Pendula"),TEXT("Medusa_Pendula")},
		{TEXT("Granchio di Soffitto"),TEXT("Granchio_di_Soffitto")}, {TEXT("Mantide di Quarzo"),TEXT("Mantide_di_Quarzo")}, {TEXT("Kraken Giovane"),TEXT("Kraken_Giovane")}, {TEXT("Kraken dalle Cento Braccia"),TEXT("Kraken_Cento_Braccia")},
		{TEXT("Golem di Muschio"),TEXT("Golem_di_Muschio")}, {TEXT("Eco Solido"),TEXT("Eco_Solido")}, {TEXT("Clessidra Vivente"),TEXT("Clessidra_Vivente")}, {TEXT("Ouroboros di Cenere"),TEXT("Ouroboros_di_Cenere")},
		{TEXT("Ouroboros Spezzato"),TEXT("Ouroboros_Spezzato")}, {TEXT("Polipo di Carne"),TEXT("Polipo_di_Carne")}, {TEXT("Denti Erranti"),TEXT("Denti_Erranti")}, {TEXT("Coro di Bocche"),TEXT("Coro_di_Bocche")},
		{TEXT("Coro degli Annegati"),TEXT("Coro_degli_Annegati")}, {TEXT("La Lingua"),TEXT("La_Lingua")}, {TEXT("La Lingua che Assaggia"),TEXT("La_Lingua_che_Assaggia")}, {TEXT("Feto di Pietra"),TEXT("Feto_di_Pietra")},
		{TEXT("La Prima Gola"),TEXT("La_Prima_Gola")}, {TEXT("La Prima Gola Sazia"),TEXT("La_Prima_Gola_Sazia")}, {TEXT("Il Patto"),TEXT("Il_Patto")}, {TEXT("Il Patto Spezzato"),TEXT("Il_Patto_Spezzato")},
		{TEXT("Jorogumo"),TEXT("Jorogumo")}, {TEXT("Fuoco Freddo"),TEXT("Fuoco_Freddo")}, {TEXT("Cuore di Ghiaccio"),TEXT("Cuore_di_Ghiaccio")}, {TEXT("Cuore di Ghiaccio Rovente"),TEXT("Cuore_di_Ghiaccio_Rovente")},
		{TEXT("Surtr Capovolto"),TEXT("Surtr_Capovolto")}, {TEXT("Surtr dalla Fiamma Nera"),TEXT("Surtr_dalla_Fiamma_Nera")}, {TEXT("Mimic"),TEXT("Mimic")}, {TEXT("Guardia della Vigilanza"),TEXT("Guardia_Vigilanza")},
		{TEXT("Grootslang"),TEXT("Grootslang")}, {TEXT("Grootslang giovane"),TEXT("Grootslang_giovane")}, {TEXT("Qalupalik"),TEXT("Qalupalik")}, {TEXT("Nuckelavee"),TEXT("Nuckelavee")},
		{TEXT("Nuckelavee Scorticato"),TEXT("Nuckelavee_Scorticato")}, {TEXT("Hafgufa"),TEXT("Hafgufa")}, {TEXT("Hafgufa l'Arcipelago"),TEXT("Hafgufa_lArcipelago")}, {TEXT("Camazotz"),TEXT("Camazotz")},
		{TEXT("Camazotz di Xibalba"),TEXT("Camazotz_di_Xibalba")}, {TEXT("Bakunawa"),TEXT("Bakunawa")}, {TEXT("Bakunawa Mangialune"),TEXT("Bakunawa_Mangialune")}, {TEXT("Falag"),TEXT("Falag")}, {TEXT("Falag che Inghiotte"),TEXT("Falag_che_Inghiotte")} };
	if (const FString* F = M.Find(Name)) return *F;
	// fallback: "Nome del Mostro" -> "Nome_del_Mostro" (se l'asset non esiste resta la static mesh)
	FString A = Name.Replace(TEXT(" "), TEXT("_")).Replace(TEXT("'"), TEXT("")).Replace(TEXT("-"), TEXT("_")); return A;
}
// Il nome del modello base serve anche per Abel, il cui Def.Name non e' Camazotz.
static const TCHAR* GfBaseCamazotzBakunawa(const FString& Modello) {
	if (Modello == TEXT("Camazotz_di_Xibalba") || Modello == TEXT("Camazotz")) return TEXT("Camazotz");
	if (Modello == TEXT("Bakunawa_Mangialune") || Modello == TEXT("Bakunawa")) return TEXT("Bakunawa");
	return nullptr;
}
// Una sola clip nel primo rig del Mimic. Il modello si abilita solo se il morso e lo scheletro coincidono.
static bool GfMimicVivo(const AGolaFoe* F) {
	return F->CreatureAsset == TEXT("Mimic") && F->CreatureRoot == TEXT("/Game/Eidolon/Vivi");
}
static USkeletalMesh* GfCaricaMimic() {
	USkeletalMesh* MzRig = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Eidolon/Vivi/Mimic/SK_Mimic.SK_Mimic"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!MzRig || !MzRig->GetSkeleton()) return nullptr;
	UAnimSequence* MzMorso = LoadObject<UAnimSequence>(nullptr, TEXT("/Game/Eidolon/Vivi/Mimic/A_Mimic_Morso.A_Mimic_Morso"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!MzMorso || MzMorso->GetSkeleton() != MzRig->GetSkeleton() || MzMorso->GetPlayLength() <= 0.f) return nullptr;
#if WITH_EDITOR
	MzMorso->WaitOnExistingCompression(true);
	if (!MzMorso->IsCompressedDataValid()) return nullptr;
#endif
	if (!MzMorso->IsRooted()) MzMorso->AddToRoot();
	return MzRig;
}
void GolaCaricaDopo(const FString& Package, TFunction<void(UObject*)> Fine);   /* GolaSentinella.cpp */
static bool GfClipEsiste(const AGolaFoe* F, const TCHAR* Act);
void AGolaFoe::PlayAnim(const FString& Act, bool bLoop, float Lock, float StrikeIn) {
	if (!bRigged || (Act == CurAnim && bLoop)) return;
	if (AnimLock > 0.f && Lock <= 0.f && Act != TEXT("Death")) return;
	if (!IsValid(this) || IsActorBeingDestroyed() || !GetMesh() || !GetMesh()->GetSkeletalMeshAsset()) return;
	// le animazioni si caricano UNA volta sola e si ricordano (anche quelle che non esistono): prima ogni mostro le cercava sul disco a ogni cambio,
	// con un caricamento sincrono a ogni secondo (gli scatti) e, a volte, un crash mentre il pacchetto era ancora a metà
	static TMap<FString, TWeakObjectPtr<UAnimSequence>> Cache; static TSet<FString> Mancano; static TSet<FString> InArrivo;   /* (24 nov) le clip arrivano in sottofondo: la prima posa (Idle) subito, le altre quando il disco le ha lette */
	auto Carica = [](const FString& Pth) -> UAnimSequence* { if (Mancano.Contains(Pth)) return nullptr; if (TWeakObjectPtr<UAnimSequence>* W = Cache.Find(Pth)) if (W->IsValid()) return W->Get();
		UAnimSequence* A = LoadObject<UAnimSequence>(nullptr, *Pth, nullptr, LOAD_NoWarn | LOAD_Quiet); if (A) { A->AddToRoot(); Cache.Add(Pth, A); } else Mancano.Add(Pth); return A; };   // AddToRoot: il garbage collector liberava l'animazione mentre l'istanza la usava ancora -> crash in SetAnimationAsset/IsChildOf (8 nov, 3 volte)
	const bool bMzMorso = GfMimicVivo(this);
	if (bMzMorso && !Act.StartsWith(TEXT("Attack")) && Act != TEXT("Bite")) {
		// A riposo il forziere rimane aperto. Non cercare clip inesistenti e non ripetere il morso in ciclo.
		CurAnim = Act;
		if (Act == TEXT("Death")) GetMesh()->Stop();
		return;
	}
	const TCHAR* MzClip = bMzMorso ? TEXT("Morso") : *Act;
	// Alcuni rig di Nemici hanno solo i nomi originali. Cerca sempre sul corpo effettivamente caricato.
	if (GfBaseCamazotzBakunawa(CreatureAsset) && !GfClipEsiste(this, *Act)) {
		if (Act == TEXT("Command")) {
			if (GfClipEsiste(this, TEXT("Roar"))) MzClip = TEXT("Roar");
			else return;  // il serpente privo di urlo conserva la posa corrente
		}
		else if (Act == TEXT("Hurt")) MzClip = TEXT("Hit");
		else if (Act == TEXT("Attack") || Act == TEXT("Attack2"))
			MzClip = GfClipEsiste(this, TEXT("Attack1")) ? TEXT("Attack1") : (Act == TEXT("Attack") ? TEXT("Attack2") : TEXT("Attack"));
	}
	// Balzo delle bestie senza Jump: usa un attacco dello stesso rig al contatto di GfFirmaColpo.
	if (!bMzMorso && Def.Fam == EGolaFam::Bestia && Act == TEXT("Jump") && !GfClipEsiste(this, TEXT("Jump"))) {
		MzClip = GfClipEsiste(this, TEXT("Attack2")) ? TEXT("Attack2") : TEXT("Attack");
		if (StrikeIn <= 0.f) StrikeIn = 0.55f;
	}
	const FString P = FString::Printf(TEXT("%s/%s/A_%s_%s.A_%s_%s"), *CreatureRoot, *CreatureAsset, *CreatureAsset, MzClip, *CreatureAsset, MzClip);

	if (Act == TEXT("Idle")) for (const TCHAR* MzC : { TEXT("Walk"), TEXT("Run"), TEXT("Attack"), TEXT("Attack2"), TEXT("Attack3"), TEXT("Hurt"), TEXT("Death") }) {
		const FString Pk = FString::Printf(TEXT("%s/%s/A_%s_%s"), *CreatureRoot, *CreatureAsset, *CreatureAsset, MzC); const FString Ob = Pk + TEXT(".") + FPaths::GetBaseFilename(Pk);
		if (InArrivo.Contains(Ob) || Mancano.Contains(Ob) || Cache.Contains(Ob)) continue;
		InArrivo.Add(Ob); GolaCaricaDopo(Pk, [Ob](UObject* O) { InArrivo.Remove(Ob); if (UAnimSequence* A = Cast<UAnimSequence>(O)) Cache.Add(Ob, A); else Mancano.Add(Ob); }); }
	if (InArrivo.Contains(P)) return;   /* non ancora letta: si riprova al prossimo fotogramma (UpdateAnim la richiede di nuovo) */
	UAnimSequence* S = Carica(P);
	if (!S && Act == TEXT("Run")) S = Carica(P.Replace(TEXT("_Run"), TEXT("_Walk")));
	if (!S) return;
	if (!S->GetSkeleton() || S->GetPlayLength() <= 0.f || S->GetSkeleton() != GetMesh()->GetSkeletalMeshAsset()->GetSkeleton()) return;   // scheletro diverso: niente animazione, niente crash
#if WITH_EDITOR
	S->WaitOnExistingCompression(true);   // nel gioco lanciato dall'editor le animazioni si comprimono in background: usarne una a metà compressione crashava (8 nov, partita automatica: PlayAnim -> 0xffffffffffffffff)
	if (!S->IsCompressedDataValid()) return;
#endif
	GetMesh()->PlayAnimation(S, bLoop && !bMzMorso); CurAnim = Act; AnimLock = Lock;
	if (StrikeIn > 0.f) {   // il fendente dell'animazione cade quando finisce il preavviso: si schiva guardando il corpo, non solo il cerchio
		const float Frac = bMzMorso ? 13.f / 30.f : FCString::Strcmp(MzClip, TEXT("Attack2")) == 0 ? 0.45f : Act == TEXT("Attack3") ? 0.3f : 0.35f;
		const float Rate = FMath::Clamp(S->GetPlayLength() * Frac / StrikeIn, 0.35f, 2.5f); GetMesh()->SetPlayRate(Rate); AnimLock = FMath::Max(Lock, StrikeIn + 0.25f); }
	else if (Act == TEXT("Death")) {
		// Poof nasconde il corpo anche se la clip non e' finita. Conserva la velocita' delle clip brevi.
		const float MzTempoMorte = FMath::Max(0.1f, (bBoss ? 2.6f : 1.5f) - DeadT);
		GetMesh()->SetPlayRate(FMath::Clamp(S->GetPlayLength() / MzTempoMorte, 1.f, 2.5f));
	}
	else GetMesh()->SetPlayRate(1.f);
}
/* (27 nov) ogni attacco la sua clip: i modelli hanno Attack, Attack1, Attack2, Attack3, Special, Roar, Hit, ma si usavano solo Attack e Attack2.
   Ruolo -> clip con controllo che esista (il modello si cambia senza toccare la logica: Docs/COMBATTIMENTO_NUOVO.md). */
static bool GfClipEsiste(const AGolaFoe* F, const TCHAR* Act) {
	static TMap<FString, bool> MzC; const FString K = F->CreatureRoot + TEXT("/") + F->CreatureAsset + TEXT("/") + Act;
	if (const bool* B = MzC.Find(K)) return *B;
	const bool bOk = FPackageName::DoesPackageExist(FString::Printf(TEXT("%s/%s/A_%s_%s"), *F->CreatureRoot, *F->CreatureAsset, *F->CreatureAsset, Act)); MzC.Add(K, bOk); return bOk; }
extern bool GolaMiraTiro(AGolaFoe* Mira, int32 IndiceAttacco);
static const TCHAR* GfClipAttacco(const AGolaFoe* F, int32 Atk, bool bHeavy) {
	if (GfMimicVivo(F)) return TEXT("Attack");   /* chiusura della mandibola al fotogramma 14 su 1-31 */
	const bool bGrande = F->Def.Attacks.IsValidIndex(Atk) && (F->Def.Attacks[Atk].Kind == EGolaAtk::Imparabile || F->Def.Attacks[Atk].Kind == EGolaAtk::Onda);
	if (bGrande && GfClipEsiste(F, TEXT("Special"))) return TEXT("Special");
	if (bGrande && GfBaseCamazotzBakunawa(F->CreatureAsset) && GfClipEsiste(F, TEXT("Attack2"))) return TEXT("Attack2");
	static const TCHAR* MzN[4] = { TEXT("Attack"), TEXT("Attack1"), TEXT("Attack2"), TEXT("Attack3") };
	const int32 MzS = bHeavy ? 2 : 0; for (int32 i = 0; i < 4; i++) { const TCHAR* C = MzN[(MzS + FMath::Max(0, Atk) + i) % 4]; if (GfClipEsiste(F, C)) return C; }
	return bHeavy ? TEXT("Attack2") : TEXT("Attack"); }
const TCHAR* GolaFoeClipFerita(const AGolaFoe* F) { return (FMath::FRand() < 0.5f && GfClipEsiste(F, TEXT("Hit"))) ? TEXT("Hit") : TEXT("Hurt"); }
void AGolaFoe::UpdateAnim(float Dt) {
	if (!bRigged) return;
	AnimLock = FMath::Max(0.f, AnimLock - Dt);
	if (bDead) { if (CurAnim != TEXT("Death")) PlayAnim(TEXT("Death"), false, 99.f); return; }
	if (StaggerT > 0) { if (CurAnim != TEXT("Hurt") && CurAnim != TEXT("Hit")) PlayAnim(GolaFoeClipFerita(this), false, 0.4f); return; }
	if (Windup > 0 && CurAtk >= 0 && !CurAnim.StartsWith(TEXT("Attack")) && CurAnim != TEXT("Special")) {
		if (Def.Name == TEXT("Mira") && GolaMiraTiro(this, CurAtk)) return;
		const bool bHeavy = Def.Attacks.IsValidIndex(CurAtk) && Def.Attacks[CurAtk].Kind != EGolaAtk::Normale; PlayAnim(GfClipAttacco(this, CurAtk, bHeavy), false, 0.9f, Windup); if (bHeavy && (bBoss || bMini || Def.Scale > 1.5f)) GolaSfx(this, TEXT("Ruggito"), GetActorLocation(), bBoss ? 1.1f : 0.7f, bBoss ? 0.8f : 1.f); return; }
	const float Spd = GetVelocity().Size2D();
	{ const float Corsa = FMath::Max(300.f, Def.Speed * 0.95f);   /* (13 nov) andature: la corsa parte quando va davvero di corsa (relativa alla sua velocità), e il passo segue la velocità */
	  PlayAnim(Spd > Corsa ? TEXT("Run") : Spd > 15.f ? TEXT("Walk") : TEXT("Idle"), true);
	  if (AnimLock <= 0.f && GetMesh()) { if (CurAnim == TEXT("Walk")) GetMesh()->SetPlayRate(FMath::Clamp(Spd / FMath::Max(80.f, Def.Speed * 0.6f), 0.5f, 1.5f)); else if (CurAnim == TEXT("Run")) GetMesh()->SetPlayRate(FMath::Clamp(Spd / FMath::Max(150.f, Def.Speed * 1.15f), 0.75f, 1.5f)); else if (CurAnim == TEXT("Idle")) GetMesh()->SetPlayRate(1.f); } }
	// i grossi si sentono arrivare: tonfi al ritmo del passo (più grave quanto più è grande)
	if (Spd > 15.f && (Def.Scale > 1.5f || bBoss)) { FoeStepT -= Dt; if (FoeStepT <= 0.f) { FoeStepT = FMath::Clamp(240.f / Spd, 0.35f, 0.9f); GolaSfx(this, TEXT("Passo"), GetActorLocation() - FVector(0, 0, 80), FMath::Min(1.f, 0.3f * Def.Scale), FMath::Clamp(1.1f - Def.Scale * 0.25f, 0.4f, 0.9f), 0.1f); } } else FoeStepT = 0.f;
}
/* (22 nov) IL RATTO VERO: Brendon, "mostri che non hanno manco i colori della pelle, ' terribile". Il ratto di sale era un gatto bianco low-poly.
   Ora e il ratto fotogrammetrico di Poly Haven (street_rat, CC0) con un animazione procedurale nel Tick: corsa a sobbalzi, annusare da fermo,
   impennata prima del morso, tremito quando e colpito, zampe all aria da morto. */
UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
static UStaticMesh* GfRattoMesh = nullptr; static FVector GfRattoPos = FVector::ZeroVector; static FRotator GfRattoRot = FRotator::ZeroRotator;
void AGolaFoe::Build() {
	bool bRattoVero = false;
	if (Def.Name.Contains(TEXT("Ratto")) && !FParse::Param(FCommandLine::Get(), TEXT("rattivecchi"))) { if (!GfRattoMesh) { GfRattoMesh = GolaMeshPH(TEXT("street_rat")); if (GfRattoMesh && !GfRattoMesh->IsRooted()) GfRattoMesh->AddToRoot(); }
	  if (GfRattoMesh) { const FBox Bb = GfRattoMesh->GetBoundingBox(); const FVector Sz = Bb.GetSize(); const bool bLungoX = Sz.X >= Sz.Y; const float Lung = FMath::Max(1.f, (float)FMath::Max(Sz.X, Sz.Y));
		const float Rel = 100.f / Lung;   /* x Def.Scale (0,6 il ratto, di piu la Madre) = 60 cm in gioco */
		GfRattoRot = FRotator(0.f, bLungoX ? 0.f : -90.f, 0.f); GfRattoPos = FVector(0.f, 0.f, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() - Bb.Min.Z * Rel);
		Body->SetStaticMesh(GfRattoMesh); Body->SetRelativeScale3D(FVector(Rel)); Body->SetRelativeLocation(GfRattoPos); Body->SetRelativeRotation(GfRattoRot); Body->SetVisibility(true);
		Head->SetVisibility(false); GetMesh()->SetVisibility(false); bRigged = false; bRattoVero = true; } }
	// corpo riggato se esiste l'asset di Blender v4, altrimenti la static mesh di prima
	CreatureAsset = CreatureFor(BossName.IsEmpty() ? Def.Name : (bEvolved ? BossName : Def.Name)); if (CreatureAsset.IsEmpty()) CreatureAsset = CreatureFor(Def.Name);
	if (Def.Name == TEXT("Regina delle Succubi") && !CreatureFor(BossName).IsEmpty()) CreatureAsset = CreatureFor(BossName);   // ogni regina ha il suo modello (capelli del suo elemento)
	if (Def.Name == TEXT("Pesta")) { bRake = (GetTypeHash(this) % 2) == 0; CreatureAsset = bRake ? TEXT("Pesta_Rastrello") : TEXT("Pesta_Scopa"); }
	if (!bRattoVero && !CreatureAsset.IsEmpty()) {
		// (8 nov) prima i NEMICI PROVVISORI animati (Quaternius CC0, /Game/LaGola/Nemici): si sostituiranno coi modelli veri; poi le creature di prima
		auto LoadSK = [this](const FString& A) { USkeletalMesh* Sk = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Nemici/%s/SK_%s.SK_%s"), *A, *A, *A), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (Sk) { CreatureRoot = TEXT("/Game/LaGola/Nemici"); return Sk; } CreatureRoot = TEXT("/Game/LaGola/Creatures"); return LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), *A, *A, *A)); };
		USkeletalMesh* SKf = Def.Name == TEXT("Mimic") && CreatureAsset == TEXT("Mimic") ? GfCaricaMimic() : nullptr;
		if (SKf) CreatureRoot = TEXT("/Game/Eidolon/Vivi");
		else SKf = LoadSK(CreatureAsset);
		if (!SKf) {
			const TCHAR* MzBase = GfBaseCamazotzBakunawa(CreatureAsset);
			const FString MzRiserva = MzBase ? FString(MzBase) : CreatureFor(Def.Name);
			if (CreatureAsset != MzRiserva) { CreatureAsset = MzRiserva; SKf = LoadSK(CreatureAsset); }
		}
		// RICOSTRUZIONE a metà partita (diventa élite mangiando, nuovo re della banda): se il modello è già quello non si tocca.
		// Reimpostarlo e riavviare l'animazione dentro il Tick del mostro faceva crashare Unreal (partita automatica dell'8 nov: Eat -> Build -> PlayAnim, accesso a 0xffffffffffffffff)
		const bool bGiaFatto = SKf && bRigged && GetMesh()->GetSkeletalMeshAsset() == SKf;
		if (USkeletalMesh* SK = bGiaFatto ? nullptr : SKf) {
			GetMesh()->SetSkeletalMesh(SK); GetMesh()->SetVisibility(true); GetMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
			GetMesh()->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight())); GetMesh()->SetRelativeRotation(FRotator(0, -90, 0));
			if (GfMimicVivo(this)) {
				// Larghezza della cassa grande, base sul terreno. La lingua sporge in avanti.
				const FBoxSphereBounds MzIngombro = SK->GetBounds();
				const float MzScalaCassa = 110.f / FMath::Max(1.f, float(MzIngombro.BoxExtent.X * 2.0));
				GetMesh()->SetRelativeScale3D(FVector(MzScalaCassa));
				GetMesh()->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() - (MzIngombro.Origin.Z - MzIngombro.BoxExtent.Z) * MzScalaCassa));
				UE_LOG(LogTemp, Log, TEXT("[MIMIC] rig e morso caricati, scala %.3f"), MzScalaCassa);
			}
			else { /* (23 nov) creature scaricate da Fab (materiali MI_Fab o figli di M_Gola_Creatura): hanno la loro misura vera, diversa dai provvisori. Si portano a 1,9 m e poi vale Def.Scale */
			  bool bMzFab = false; for (const FSkeletalMaterial& Sm : SK->GetMaterials()) { UMaterialInterface* Mi = Sm.MaterialInterface; if (Mi && (Mi->GetName().StartsWith(TEXT("MI_Fab_")) || (Mi->GetBaseMaterial() && Mi->GetBaseMaterial()->GetName() == TEXT("M_Gola_Creatura")) || (!Mi->GetPathName().StartsWith(TEXT("/Game/LaGola/")) && !Mi->GetPathName().StartsWith(TEXT("/Engine/")) && !Mi->GetPathName().StartsWith(TEXT("/InterchangeAssets/"))))) bMzFab = true; }   /* anche i pacchetti Fab in formato Unreal (Whisper, Vampyr, Kraken...) */
			  float MzRel = 1.f; if (bMzFab) { const FBoxSphereBounds Bs = SK->GetBounds(); const float Hs = FMath::Max(0.5f, (float)Bs.BoxExtent.Z * 2.f); MzRel = 190.f / Hs;
				GetMesh()->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() - (Bs.Origin.Z - Bs.BoxExtent.Z) * MzRel)); }
			  GetMesh()->SetRelativeScale3D(FVector(MzRel)); if (MzRel > 5.f) GetMesh()->SetBoundsScale(MzRel); }   /* (24 nov) modelli in metri ingranditi: senza, il motore li crede sempre lontani e usa il LOD piu povero (faccette) */
			if (!GfMimicVivo(this)) { /* (24 nov) PARTI separate dei pacchetti Fab (criniera e coda del Barghest...): SK_<Nome>_Parte1..4 nella stessa cartella, attaccate al corpo e guidate dalle sue ossa (leader pose) */
			  for (int32 MzPi = 1; MzPi <= 4; MzPi++) {
				USkeletalMesh* MzPs = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Nemici/%s/SK_%s_Parte%d.SK_%s_Parte%d"), *CreatureAsset, *CreatureAsset, MzPi, *CreatureAsset, MzPi), nullptr, LOAD_NoWarn | LOAD_Quiet);
				if (!MzPs) break;
				USkeletalMeshComponent* MzPc = NewObject<USkeletalMeshComponent>(this); MzPc->SetupAttachment(GetMesh()); MzPc->SetSkeletalMesh(MzPs); MzPc->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				MzPc->SetCanEverAffectNavigation(false); MzPc->SetBoundsScale(GetMesh()->BoundsScale); MzPc->RegisterComponent(); MzPc->SetLeaderPoseComponent(GetMesh()); } }
			Body->SetVisibility(false); Head->SetVisibility(false); bRigged = true; CurAnim.Empty(); PlayAnim(TEXT("Idle"), true);
		}
	}
	if (!bRigged && !bRattoVero) {
		const TCHAR* MzBase = GfBaseCamazotzBakunawa(CreatureAsset);
		const FString MzNomeStatico = MzBase ? FString(MzBase) : (bEvolved && !BossName.IsEmpty() ? BossName : Def.Name);
		if (UStaticMesh* SM = MeshFor(MzNomeStatico)) { Body->SetStaticMesh(SM); Body->SetRelativeScale3D(FVector(0.6f)); /* FBX da Blender già in cm */ Body->SetRelativeLocation(FVector(0,0,-90)); Head->SetVisibility(false); }
	}
	const bool bVelluto = CreatureAsset.StartsWith(TEXT("Succube")) || CreatureAsset.StartsWith(TEXT("Regina_")) || CreatureAsset.StartsWith(TEXT("Cortigiana_")) || CreatureAsset == TEXT("Morrigan") || CreatureAsset == TEXT("Marito") || CreatureAsset == TEXT("Matrona_Velluto");
	if (bRigged && !GfMimicVivo(this)) if (AGolaGameMode* GMt = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
		AGolaGameMode::TexturizeCreature(GetMesh(), GMt->BaseMat, Def.Tint, bVelluto); }   // trama vera su pelle, ossa, stracci (anche sui modelli provvisori: prendono la tinta del mostro)
	BodyMID = (bRigged || bRattoVero) ? nullptr : Body->CreateAndSetMaterialInstanceDynamic(0);   /* il ratto vero tiene i suoi materiali fotografici */
	if (BodyMID) BodyMID->SetVectorParameterValue("Color", Def.Tint);
	if (UMaterialInstanceDynamic* HM = Head->CreateAndSetMaterialInstanceDynamic(0)) HM->SetVectorParameterValue("Color", Def.Tint * 0.6f);
	RingMID = Ring->CreateAndSetMaterialInstanceDynamic(0);
	SetActorScale3D(FVector(Def.Scale * (bElite ? 1.25f : 1.f)));
	{ /* (1 dic) capsula larga quanto il corpo: con modelli tondi e larghi (Feto di Pietra all 85) il giocatore ci entrava dentro o ci saliva sopra */
	  UPrimitiveComponent* MzVis = (bBoss || bMini) ? nullptr : bRigged ? (UPrimitiveComponent*)GetMesh() : (UPrimitiveComponent*)Body; const float MzSc = FMath::Max(0.05f, GetActorScale3D().X);
	  if (MzVis) { const FBoxSphereBounds MzB = MzVis->CalcBounds(MzVis->GetComponentTransform()); const float MzR = FMath::Min(MzB.BoxExtent.X, MzB.BoxExtent.Y) * (bRigged ? 0.6f : 0.8f) / MzSc;
	    if (MzR > 45.f) GetCapsuleComponent()->SetCapsuleRadius(FMath::Min(MzR, GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight())); } }
	// placeholder shape variants (only when no FBX mesh)
	if (Head->IsVisible() && !bRigged && !bRattoVero) switch (Def.Shape) {
		case 1: Body->SetRelativeScale3D(FVector(1.3f, 1.3f, 1.0f)); break;             // squat beast
		case 2: Body->SetRelativeScale3D(FVector(0.5f, 0.5f, 2.2f)); break;             // tall spirit
		case 3: Head->SetRelativeScale3D(FVector(0.9f)); break;                           // big head (Annis)
		case 4: Body->SetRelativeScale3D(FVector(1.0f, 2.2f, 1.2f)); break;             // wide (chimera)
		case 5: Body->SetRelativeScale3D(FVector(0.6f, 0.6f, 2.6f)); Head->SetVisibility(false); break; // faceless pilgrim
		case 6: Body->SetRelativeScale3D(FVector(1.6f, 1.6f, 1.4f)); Head->SetRelativeScale3D(FVector(0.4f,0.4f,0.8f)); break; // drowned choir w/ bell
		default: break;
	}
	GetCharacterMovement()->MaxWalkSpeed = Def.Speed;
	// AURA: i capi (e i boss) "farmano aura": luce pulsante del loro colore
	FLinearColor AC = Def.Aura; if (AC == FLinearColor::Black && (bBoss || bMini)) AC = FLinearColor(0.9f, 0.15f, 0.05f);
	if (AC == FLinearColor::Black && bElite) AC = FLinearColor(1.f, 0.72f, 0.18f);   // gli élite (anche quelli che hanno mangiato abbastanza da crescere) brillano d'oro
	// i nemici comuni hanno una luce fioca e fredda addosso: nel buio del dungeon si leggono le sagome e le mosse
	if (AC == FLinearColor::Black && bHostile && !bGuard) { if (AuraLight) { AuraLight->SetVisibility(true); AuraLight->SetLightColor(FLinearColor(0.55f, 0.6f, 0.75f)); AuraLight->SetIntensity(380.f); AuraLight->SetAttenuationRadius(260.f + GetSimpleCollisionRadius()); AuraLight->SetRelativeLocation(FVector(60, 0, 90)); } return; }
	if (AuraLight) { const bool bOn = AC != FLinearColor::Black; AuraLight->SetVisibility(bOn); AuraLight->SetLightColor(AC); AuraLight->SetIntensity(bOn ? 2500.f + 2500.f * Def.Rank : 0.f); AuraLight->SetAttenuationRadius(300.f + 250.f * Def.Rank + (bBoss ? 500.f : 0.f)); }
	if (AuraLight && bVelluto) { AuraLight->SetRelativeLocation(FVector(-60.f, 0.f, 140.f)); AuraLight->SetIntensity(AuraLight->Intensity * 0.35f); }   // al Velluto l'alone sta sopra e dietro: dentro il corpo faceva una macchia bianca sul petto
}

void AGolaFoe::Init(const FGolaMobDef& D, int32 InFloor, bool bInElite) {
	if (D.Name.Contains(TEXT("Succub")) || D.Name == TEXT("Matrona del Velluto")) { bSeduce = true; bHostile = false;
		if (const AGolaGameMode* Gv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (Gv->bVellutoGuerra) { bSeduce = false; bHostile = true; } }   // a guerra iniziata, chi arriva combatte subito
	Def = D; Floor = InFloor; bElite = bInElite;
	// INDOLE (Brendon, 8 nov): non tutto ti attacca. Gli erbivori non ti badano (neutri: se li colpisci rispondono), i timidi scappano;
	// tra i predatori piccoli qualcuno è neutrale finché non lo provochi. Élite, capi e chi porta la chiave restano aggressivi.
	Indole = 0; bProvocato = false;
	if (!bInElite && D.Rank == 0 && D.Leadership <= 0.f) {
		if (!D.bCarnivore) Indole = D.bCraven ? 2 : 1;
		else if (D.Tier <= 1 && FMath::FRand() < 0.2f) Indole = 1;
		else if (D.bCraven && FMath::FRand() < 0.25f) Indole = 2; }
	if (FParse::Param(FCommandLine::Get(), TEXT("collaudo"))) Indole = 0;   // le prove di combattimento vogliono nemici che attaccano
	const float M = GolaStatMul(InFloor) * (bElite ? 2.2f : 1.f);
	MaxHP = HP = D.HP * M;
	for (auto& A : Def.Attacks) A.Damage *= GolaStatMul(InFloor) * (bElite ? 1.4f : 1.f);
	if (bElite) Def.Tint = FLinearColor(1.f, 0.85f, 0.2f);
	if (HasActorBegunPlay()) Build();
}
void AGolaFoe::InitBoss(const FGolaBossDef& B, int32 InFloor) {
	Init(B.Mob, InFloor, false); bBoss = !B.bMini; bMini = B.bMini; BossName = B.Name; AggroRange = 4000;
	MaxHP = HP = B.Mob.HP * GolaStatMul(InFloor) * (B.bMini ? 4.f : 9.f);
}
void AGolaFoe::Evolve(const FGolaBossDef& B) {
	bEvolved = true; BossName = B.EvolvedName; MaxHP *= 1.8f; HP = MaxHP; Def.Speed *= 1.25f;
	for (auto& A : Def.Attacks) A.Damage *= 1.5f;
	for (auto A : B.EvolvedAttacks) { A.Damage *= GolaStatMul(Floor); Def.Attacks.Add(A); }
	Def.Tint = FLinearColor(0.6f, 0.05f, 0.1f); Def.Scale *= 1.25f; Build();
	// la trasformazione si vede: colonna d'ombra, cerchio runico a terra, onda che spinge via
	if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
		const FVector Feet = GetActorLocation() - FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
		GMv->SpawnVFX(TEXT("Cerchio_Runico"), Feet + FVector(0, 0, 5), FRotator::ZeroRotator, 1.5f, 4.f, 1.6f, 90.f);
		GMv->SpawnVFX(TEXT("Colonna_Fuoco_Freddo"), Feet, FRotator::ZeroRotator, 1.2f, 2.6f, 1.2f, 45.f, this);
		GMv->SpawnVFX(TEXT("Onda_Urto"), Feet + FVector(0, 0, 20), FRotator::ZeroRotator, 0.5f, 9.f, 0.7f);
		GMv->MakeNoise(GetActorLocation(), 4000.f, false);
	}
	AnimLock = 0.f; PlayAnim(TEXT("Command"), false, 1.2f);   // urlo di trasformazione (dove l'animazione esiste)
}

void AGolaFoe::Hurt(float Dmg, AGolaCharacter* By) {
	LastHitter = By;
	if (By) { Target = nullptr; RethinkT = 4.f; bLeashing = false; bProvocato = true; if (Indole == 2) bFleeing = true; }   // chi ti colpisce diventa il bersaglio per qualche secondo; il neutrale ora risponde, il pauroso scappa
	if (bDead) return;
	if (bGuard) { bHostile = true; if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { if (GM->World.Wanted < 2) GM->AddCrime(TEXT("aggressione"), 2, true, GetActorLocation()); if (HP - Dmg <= 0) GM->AddCrime(TEXT("omicidio"), 3, true, GetActorLocation()); } }
	if (bArresa) return;   // una succube che si è arresa non si tocca più
	if (bSeduce || Def.Name.Contains(TEXT("Succub")) || Def.Name == TEXT("Matrona del Velluto")) if (AGolaGameMode* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
		if (By) GMv->VellutoGuerra(); if (HP - Dmg <= 0.f) { HP = 1.f; GMv->VellutoArresa(this); return; } }   // immortali: non muoiono, si arrendono
	if (bPhantom) { bDead = true; Destroy(); return; } // hallucination vanishes
	if (ExhaustT > 0.f) Dmg *= 1.5f;   // boss esausto: la finestra per punirlo
	if (bInEvoluzione) return;   // durante la cutscene di evoluzione non si tocca
	HP -= Dmg;
	if (bBoss && Floor == 101 && Def.Name == TEXT("Abel"))
	{
		if (const AGolaGameMode* MzFin = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)))
			if (MzFin->FinFase == 1 && MzFin->FinPasso != 2 && MzFin->FinAbel.Get() == this)
				HP = FMath::Max(HP, MaxHP / 3.f);
	}
	VoiceT = FMath::Min(VoiceT, 1.5f); if (HP > 0) PlayAnim(GolaFoeClipFerita(this), false, 0.35f);
	if (bBoss && BrainIdx >= 0) if (AGolaGameMode* GMb = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {   // FASI DEI PADRONI: 2 barre
		if (Barra == 1 && HP <= 0.f && GMb->BossFineBarra(this)) return;   /* fine della prima barra: con un evoluzione cutscene e fase 2, altrimenti muore (13 nov) */
		if (Barra == 2 && !bMetaFatta && HP > 0.f && HP <= MaxHP * 0.5f) { bMetaFatta = true; GMb->BossMetaBarra(this); } }   // metà della seconda: la fase 3
	GolaSfx(this, (Def.Name.Contains(TEXT("Statua")) || Def.Name.Contains(TEXT("Pietra")) || Def.Name.Contains(TEXT("Golem")) || Def.Name.Contains(TEXT("Scheletro")) || Def.Name.Contains(TEXT("Ossa"))) ? TEXT("Colpo_Metallo") : TEXT("Colpo_Carne"), GetActorLocation(), 0.9f);
	if (HP <= 0) GolaSfx(this, TEXT("Morte_Mostro"), GetActorLocation(), bBoss ? 1.2f : 0.8f, bBoss ? 0.7f : (Def.Scale > 1.6f ? 0.85f : 1.1f));
	else if (Def.Name.Contains(TEXT("Goblin")) && FMath::FRand() < 0.35f) GolaSfx(this, TEXT("Urlo_Goblin"), GetActorLocation(), 0.6f);
	if (HP <= 0) { bDead = true; if (Def.Leadership > 0) for (AGolaFoe* F : Followers()) F->OnLeaderDied(this); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->OnFoeDied(this); SetLifeSpan(30.f); GetCharacterMovement()->DisableMovement(); if (!bRigged) SetActorRotation(FRotator(0, GetActorRotation().Yaw, 80)); if (BodyMID) BodyMID->SetVectorParameterValue("Color", Def.Tint * 0.35f); Ring->SetVisibility(false); }
}
void AGolaFoe::Stagger(float S) { GfFirma.Remove(this); StaggerT = S; Windup = 0; CurAtk = -1; bFeint = false; FeintGap = 0.f; if (S > 0.3f) { ComboQ.Empty(); bComboActive = false; } Ring->SetVisibility(false); }
void AGolaFoe::Freeze(float S) { FreezeT = S; }
void AGolaFoe::Voice() { if (Def.Voice.Num() == 0) return; if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Shout(this, Def.Voice[FMath::RandRange(0, Def.Voice.Num()-1)]); }

void AGolaFoe::StartAttack(AGolaCharacter* P) {
	if (Def.Attacks.Num() == 0) return;
	if ((bBoss || bMini) && ComboQ.Num() == 0 && ComboCd <= 0.f && P && FMath::FRand() < (BossPhase >= 2 ? 0.75f : BossPhase == 1 ? 0.6f : 0.45f) && BuildBossCombo()) {   /* (27 nov) combo più frequenti */
		ComboCd = 4.5f; bComboActive = true;
		if (AGolaGameMode* GMc = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { GMc->Msg(FString::Printf(TEXT("%s: %s"), *(BossName.IsEmpty() ? Def.Name : BossName), *ComboName)); GMc->NoteCombo(BossName.IsEmpty() ? Def.Name : BossName, ComboName); }
		ApplyComboStep(P); return; }
	// IA: sceglie l'attacco adatto alla distanza (a distanza se lontano, pesante se il giocatore sta bloccando, imparabile se sta facendo parry spesso)
	const float D = P ? FVector::Dist(P->GetActorLocation(), GetActorLocation()) : 0.f;
	TArray<float> Wts; float Tot = 0;
	static TMap<TWeakObjectPtr<AGolaFoe>, int32> GfUltimoAtk; if (GfUltimoAtk.Num() > 400) GfUltimoAtk.Reset();   /* (27 nov) mai lo stesso attacco due volte di fila */
	const int32* GfUltimo = GfUltimoAtk.Find(this); const int32 GfUlt = GfUltimo ? *GfUltimo : -1;
	for (const FGolaAttackDef& A : Def.Attacks) {
		float w = 1.f;
		if (A.Kind == EGolaAtk::Proiettile) w = D > 500.f ? 4.f : 0.4f;
		else if (A.Kind == EGolaAtk::Carica) w = (P && !GfLineaSicura(this, P->GetActorLocation())) ? 0.f : D > 350.f ? 3.f : 0.3f;   /* (18 nov) mai una carica verso il vuoto */
		else if (D > A.Range + 120.f) w = 0.15f;
		if (P && P->bBlocking && (A.Kind == EGolaAtk::Pesante || A.Kind == EGolaAtk::Imparabile)) w *= 2.5f;   // rompe la guardia
		if (ParriedCount >= 2 && !A.Parryable()) w *= 3.f;                                                   // se lo pari sempre, passa agli imparabili
		if (A.Kind == EGolaAtk::Imparabile) w *= 0.6f;
		if (Def.Attacks.Num() > 1 && GfUlt == Wts.Num()) w *= 0.08f;
		Wts.Add(w); Tot += w;
	}
	float r = FMath::FRand() * Tot; CurAtk = 0; for (int32 i = 0; i < Wts.Num(); i++) { r -= Wts[i]; if (r <= 0) { CurAtk = i; break; } }
	GfUltimoAtk.Add(this, CurAtk);
	const FGolaAttackDef& A = Def.Attacks[CurAtk];
	Windup = A.Windup; AtkTimer = A.Cooldown + A.Windup;
	if (bBoss || bMini) { const float MzRt = FMath::FRand(); Windup *= MzRt < 0.3f ? 0.62f : MzRt < 0.72f ? 1.f : 1.6f; AtkTimer = A.Cooldown + Windup; }   /* (27 nov) i padroni cambiano ritmo: a volte lesti, a volte trattenuti */
	{ const float MzWu = GfFirmaPrepara(this, P, D, GfFirmaSempre); if (MzWu > 0.f) { Windup = MzWu; AtkTimer = A.Cooldown + MzWu; bAmbushStrike = false; return; } }   /* (19 nov) mossa firma della famiglia */
	if (bAmbushStrike) { bAmbushStrike = false; Windup *= 0.35f; AtkTimer = A.Cooldown + Windup; }   // dall'imboscata: colpisce quasi senza preavviso
	else StyleOnStart(P);
	// telegraph: orange = parryable, red = unparryable
	if (RingMID) RingMID->SetVectorParameterValue("Color", A.Parryable() ? FLinearColor(1.f, 0.5f, 0.05f) : FLinearColor(1.f, 0.02f, 0.02f));
	Ring->SetVisibility(true);
	if (BodyMID) BodyMID->SetVectorParameterValue("Color", A.Parryable() ? FLinearColor(1.f, 0.55f, 0.1f) : FLinearColor(1.f, 0.1f, 0.1f));
	if (P && D < 2000.f) if (AGolaGameMode* GMl = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMl->SpawnVFX(TEXT("Sfera"), GetActorLocation() + GetActorForwardVector() * GetSimpleCollisionRadius() * 0.9f + FVector(0, 0, 55.f * Def.Scale), FRotator::ZeroRotator, 0.12f, 0.55f, 0.18f);   /* lampo d'inizio carica */
	if (!A.Parryable() && P && D < 1800.f) GolaSfx(this, TEXT("Colpo_Metallo"), GetActorLocation(), 0.4f, 2.1f);   /* (19 nov) rintocco acuto: questo non si para, schivalo */
}
void AGolaFoe::Land(AGolaCharacter* P) {
	Ring->SetVisibility(false); if (BodyMID) BodyMID->SetVectorParameterValue("Color", Def.Tint);
	if (CurAtk < 0 || !P) return;
	FGolaAttackDef A = Def.Attacks[CurAtk]; CurAtk = -1;
	if (GfFirmaColpo(this, P, A)) return;   /* (19 nov) mossa firma */
	const float Dist = FVector::Dist(P->GetActorLocation(), GetActorLocation());
	if (Def.Name.StartsWith(TEXT("Camazotz")) || BossName.StartsWith(TEXT("Camazotz"))) { if (P->HP < P->MaxHP * 0.15f && Dist <= A.Range + 60.f) { A.Damage = P->MaxHP * 3.f; A.Kind = EGolaAtk::Imparabile; if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Msg(TEXT("Camazotz ti trova nel buio. Una sola falciata.")); } }
	if (Def.Name == TEXT("Qalupalik") && A.Kind == EGolaAtk::Carica && Dist < 600.f) { P->LaunchCharacter((GetActorLocation() - P->GetActorLocation()).GetSafeNormal2D() * 900.f, true, false); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Msg(TEXT("Unghie verdi ti afferrano: la Qalupalik ti trascina verso il ghiaccio!")); }
	if ((Def.Name.StartsWith(TEXT("Nuckelavee")) || BossName.StartsWith(TEXT("Nuckelavee"))) && A.Kind == EGolaAtk::Onda && Dist <= A.Range * 2.f) P->Vuoto = FMath::Min(100.f, P->Vuoto + 6.f);   // fiato di Grigiore
	if (bBoss && Floor == 70 && A.Kind == EGolaAtk::Onda) GolaBakunawa::Onda(this, A.Range * 2.f);
	if (A.Kind == EGolaAtk::Onda) { if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.4f, A.Range * 2.f / 100.f, 0.5f); if ((bBoss || bMini) && Def.Fam == EGolaFam::Demone) if (auto* GMm = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMm->SpawnVFX(TEXT("Meteora"), P->GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.6f, 1.4f, 0.6f, 30.f); if (Dist <= A.Range * 2.f) P->ReceiveHit(this, A, GetActorLocation()); return; }
	if (A.Kind == EGolaAtk::Carica && (Def.Name.Contains(TEXT("Succub")) || Def.Name == TEXT("Matrona del Velluto"))) {   // le succubi ti saltano addosso, ogni volta in modo diverso
		AGolaGameMode* GMs = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); const FVector Dir = (P->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(); const int32 V = FMath::RandRange(0, 3);
		static const TCHAR* AnimSalto[4] = { TEXT("Jump"), TEXT("FlyingKick"), TEXT("Bite"), TEXT("Attack") }; PlayAnim(AnimSalto[V], false, 0.8f);   // ogni salto ha il suo movimento
		if (V == 0) { LaunchCharacter(Dir * Dist * 1.1f + FVector(0, 0, 900.f), true, true); if (GMs) GMs->Msg(TEXT("La succube balza in alto e ti piomba addosso!")); }
		else if (V == 1) { LaunchCharacter(Dir * 2000.f + FVector(0, 0, 250.f), true, true); if (Dist <= A.Range * 1.5f) P->LaunchCharacter(Dir * 1300.f + FVector(0, 0, 420.f), true, true); if (GMs) { GMs->Msg(TEXT("CALCIO VOLANTE: ti arriva dritto in faccia e ti scaraventa via!")); GMs->SpawnVFX(TEXT("Onda_Urto"), P->GetActorLocation(), FRotator::ZeroRotator, 0.2f, 1.2f, 0.25f); } }
		else if (V == 2) { LaunchCharacter(Dir * Dist * 1.2f + FVector(0, 0, 600.f), true, true); if (Dist <= A.Range * 1.5f) P->AccumulaStato(0, 30.f); if (GMs) GMs->Msg(TEXT("Ti salta sulle spalle e ti morde il collo: veleno!")); }
		else { if (Dist <= A.Range * 1.5f) { P->LaunchCharacter(-Dir * FMath::Min(Dist, 500.f) * 2.f + FVector(0, 0, 150.f), true, true); P->AccumulaStato(3, 35.f); } if (GMs) { GMs->Msg(TEXT("Il frustino ti avvolge le gambe e ti tira a sé!")); GMs->SpawnVFX(TEXT("Catene"), P->GetActorLocation(), FRotator::ZeroRotator, 0.5f, 0.8f, 0.6f, 0.f, P); } }
		if (GMs) GMs->SpawnVFX(TEXT("Scia"), GetActorLocation(), FRotator(0, Dir.Rotation().Yaw + 90.f, 0), 1.f, 1.6f, 0.4f, 0.f, this);
		if (Dist <= A.Range * 1.5f) P->ReceiveHit(this, A, GetActorLocation()); return; }
	if (A.Kind == EGolaAtk::Carica) { if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Scia"), GetActorLocation(), FRotator(0, (P->GetActorLocation() - GetActorLocation()).Rotation().Yaw + 90.f, 0), 1.f, 1.6f, 0.4f, 0.f, this); { const FVector MzDir = (P->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(); LaunchCharacter(MzDir * 1400.f, true, false); FGfCarica& MzC = GfCariche.FindOrAdd(this); MzC = FGfCarica(); MzC.Dir = MzDir; MzC.A = A; } return; }   /* (18 nov) slancio: colpisce se ti passa addosso, si schianta sui muri */
	if (A.Kind == EGolaAtk::Proiettile) { if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->SpawnProjectile(this, A); return; }
	if (Dist <= A.Range + 60.f) {
		if (!bBoss && !bMini) { FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(this); Q.AddIgnoredActor(P);   // come il giocatore: niente colpi attraverso i muri (nella partita automatica un goblin uccideva il robot da dietro una parete)
			if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation() + FVector(0, 0, 20), P->GetActorLocation() + FVector(0, 0, 40), ECC_WorldStatic, Q) && H.Distance > 60.f) return; }
		P->ReceiveHit(this, A, GetActorLocation()); }
}

bool AGolaFoe::TryDodge(AGolaCharacter* P) {
	// i mostri più svegli (Wits) a volte schivano di lato il tuo fendente, se non stanno già attaccando
	if (bDead || bBoss || bMini || !P || Windup > 0.f || StaggerT > 0.f || FreezeT > 0.f || DodgeCd > 0.f || Aware != EGolaAware::Allerta) return false;
	static const bool bTest = FParse::Param(FCommandLine::Get(), TEXT("collaudo")); if (bTest) return false;   // nel collaudo i colpi devono andare a segno
	if (FMath::FRand() > 0.06f * Def.Wits) return false;
	DodgeCd = 3.5f; const FVector To = (P->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(); const FVector Side = FVector::CrossProduct(To, FVector::UpVector) * (FMath::RandBool() ? 1.f : -1.f);
	if (!GfLineaSicura(this, GetActorLocation() + Side * 50.f)) return false;   /* (18 nov) niente schivate verso il vuoto */
	LaunchCharacter(Side * 900.f - To * 250.f + FVector(0, 0, 120.f), true, true); GolaSfx(this, TEXT("Schivata"), GetActorLocation(), 0.5f);
	return true;
}
void AGolaFoe::Poof() {
	bPoofed = true; AGolaGameMode* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
	const FVector L = GetActorLocation(); const float Sz = FMath::Clamp(GetCapsuleComponent()->GetScaledCapsuleRadius() / 45.f, 0.6f, 4.f);
	if (G) { for (int32 i = 0; i < 7; i++) { const FVector O(FMath::FRandRange(-60.f, 60.f) * Sz, FMath::FRandRange(-60.f, 60.f) * Sz, FMath::FRandRange(-40.f, 70.f) * Sz); G->SpawnVFX(TEXT("Sfera"), L + O, FRotator::ZeroRotator, 0.25f * Sz, (0.9f + 0.1f * i) * Sz, 0.55f + i * 0.06f); }
		G->SpawnVFX(TEXT("Onda_Urto"), L - FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() - 5.f), FRotator::ZeroRotator, 0.2f * Sz, 1.1f * Sz, 0.5f);
		const int32 Coins = FMath::Max(1, FMath::RoundToInt((3.f + Def.XP * 0.15f) * (bBoss ? 6.f : bMini ? 3.f : bElite ? 2.f : 1.f) * FMath::FRandRange(0.8f, 1.25f)));
		G->DropCoins(L, Coins); }
	SetActorHiddenInGame(true); SetActorEnableCollision(false); SetLifeSpan(0.8f);
}
void GolaBossRequisitoTick(class AGolaFoe* F, float Dt);   /* GolaBossVita.cpp */
void GolaBossVelocita(class AGolaFoe* F);   /* GolaBossVita.cpp: il padrone è più veloce di tutti i mostri del suo piano */

void GolaBossFirmaTick(AGolaFoe* F, float Dt);   /* GolaBossFirme.cpp */
void AGolaFoe::Tick(float Dt) { GOLA_PROF("Mostri");
	const bool bMzAbel101 = bBoss && Floor == 101 && Def.Name == TEXT("Abel");
	/* Abel fronteggia il giocatore durante la dissolvenza. Un colpo interrompe subito l'ingresso. */
	if (bMzAbel101 && !bDead && HP >= MaxHP && GetGameTimeSinceCreation() < 2.8f) {
		Super::Tick(Dt);
		if (const APawn* MzEroe101 = UGameplayStatics::GetPlayerPawn(this, 0))
			SetActorRotation(FRotator(0., (MzEroe101->GetActorLocation() - GetActorLocation()).Rotation().Yaw, 0.));
		StuckPos = GetActorLocation();
		StuckT = 0.f;
		UpdateAnim(Dt);
		return;
	}
	if (!bDead && bBoss && Floor == 70 && GolaBakunawa::Attendi(this)) { Super::Tick(Dt); return; }
	if (GfRattoMesh && Body && Body->GetStaticMesh() == GfRattoMesh && Body->IsVisible()) {   /* il ratto vero: animazione procedurale */
		const float MzV = GetVelocity().Size2D(); const float MzT = GetWorld()->GetTimeSeconds() + (GetUniqueID() % 97) * 0.173f; float MzP = 0.f, MzR = 0.f, MzZ = 0.f, MzX = 0.f;
		if (bDead) { MzR = 165.f; MzZ = 14.f; }
		else { if (MzV > 15.f) { const float F = 14.f + MzV / 45.f; const float A = FMath::Min(1.f, MzV / 320.f); MzZ = FMath::Abs(FMath::Sin(MzT * F)) * 7.f * A; MzP = FMath::Sin(MzT * F * 2.f) * 7.f * A; }
		  else { MzP = FMath::Sin(MzT * 9.f) * 1.5f + (FMath::Frac(MzT * 0.35f) < 0.15f ? -8.f : 0.f); }   /* annusa, ogni tanto alza il muso */
		  if (Windup > 0.f) { MzP = -22.f; MzX = -12.f; MzZ = 6.f; }   /* si impenna prima del morso */
		  if (StaggerT > 0.f) MzR = FMath::Sin(MzT * 45.f) * 12.f; }
		Body->SetRelativeRotation((FRotator(MzP, 0.f, MzR).Quaternion() * GfRattoRot.Quaternion()).Rotator()); Body->SetRelativeLocation(GfRattoPos + FVector(MzX, 0.f, MzZ)); } GfCaricaTick(this, Dt); if ((bBoss || bMini) && !bDead) GolaBossFirmaTick(this, Dt);
	Super::Tick(Dt);
	{ extern int32 GolaArenaFase(); if (bBoss && GolaArenaFase() == 2) return; }   /* (28 nov) durante la cinematica dell arena il padrone ruggisce ma non attacca (saltava addosso al protagonista coi comandi bloccati) */
	if ((bBoss || bMini || Def.Scale > 1.5f) && GetMesh()) if (APlayerController* CPcf = UGameplayStatics::GetPlayerController(this, 0)) if (CPcf->PlayerCameraManager) {   /* (13 nov) la camera dentro un mostro gigante (le ossa di Gashadokuro riempivano lo schermo): il corpo sparisce finché la camera non ne esce */
		static TSet<TWeakObjectPtr<AGolaFoe>> Nascosti; const FBoxSphereBounds Bc = GetMesh()->Bounds; const FVector Cc = CPcf->PlayerCameraManager->GetCameraLocation();
		/* Le ali di Camazotz ampliano i limiti anche dietro la camera. */
		const bool bDentro = (!bMzAbel101 || FVector::Dist2D(Cc, GetActorLocation()) < GetCapsuleComponent()->GetScaledCapsuleRadius())
			&& FBox(Bc.Origin - Bc.BoxExtent * 0.85f, Bc.Origin + Bc.BoxExtent * 0.85f).IsInside(Cc);
		if (bDentro && GetMesh()->IsVisible()) { GetMesh()->SetVisibility(false, true); Nascosti.Add(this);
			if (bMzAbel101) UE_LOG(LogTemp, Display, TEXT("[ABEL_CAMERA] attore=%s visibile=0 motivo=camera_interna"), *GetName());
		}
		else if (!bDentro && Nascosti.Contains(this)) { Nascosti.Remove(this); GetMesh()->SetVisibility(true, true);
			if (bMzAbel101) UE_LOG(LogTemp, Display, TEXT("[ABEL_CAMERA] attore=%s visibile=1 motivo=camera_uscita"), *GetName());
		} }
	UpdateAnim(Dt);
	if (bDead) { DeadT += Dt; if (!bPoofed && DeadT > (bBoss ? 2.6f : 1.5f)) Poof(); return; }
	if (AuraLight && BossName.StartsWith(TEXT("Morrigan"))) {   // Morrigan ha tutti gli elementi: la sua aura scorre tra gli otto colori
		const float Tt = GetWorld()->GetTimeSeconds() * 0.6f; const int32 E0 = FMath::FloorToInt(Tt) % GOLA_NELEM; const float Fr = FMath::SmoothStep(0.f, 1.f, FMath::Frac(Tt));
		AuraLight->SetVisibility(true); AuraLight->SetLightColor(FMath::Lerp(FGolaGear::ElemColore(E0), FGolaGear::ElemColore((E0 + 1) % GOLA_NELEM), Fr)); }
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return;
	{ // CULLING: i mostri lontani che non ti hanno visto "dormono" (pensano 2 volte al secondo e non animano lo scheletro se non sono a schermo)
	  // (12 nov) tre livelli, come gli open world: vicini sempre; oltre 25 m (se non ti ha visto) ogni 0,15 s; oltre 60 m ogni 0,5 s.
	  // Anche il MOVIMENTO (CharacterMovement, che pesava a ogni fotogramma per tutti i ~150 mostri) segue lo stesso ritmo; le ossa solo se a schermo.
	  const float D2p = FVector::DistSquared2D(GetActorLocation(), P->GetActorLocation()); const bool bLibero = !bBoss && !bMini && Aware == EGolaAware::Ignaro;
	  const int32 Liv = !bLibero ? 0 : D2p > 6000.f * 6000.f ? 2 : D2p > 2500.f * 2500.f ? 1 : 0;
	  // (15 nov) nel Bosco in combattimento ~300 mostri "svegli" giravano tutti a ogni fotogramma (gioco 33-60 ms): anche chi ti ha visto rallenta con la distanza
	  // (oltre 20 m 20 volte al secondo, oltre 45 m 10, oltre 80 m 4), e il ritmo vale anche per il cervello (AIController), il percorso e lo scheletro.
	  const float MzDist = FMath::Sqrt(D2p);
	  const float WantSveglio = (bBoss || bMini) ? 0.f : MzDist > 8000.f ? 0.25f : MzDist > 4500.f ? 0.1f : MzDist > 2000.f ? 0.05f : 0.f;
	  const float Want = FMath::Max(Liv == 2 ? 0.5f : Liv == 1 ? 0.15f : 0.f, WantSveglio);
	  if (!FMath::IsNearlyEqual(GetActorTickInterval(), Want)) { SetActorTickInterval(Want);
        // Il movimento ha 8 passi da 50 ms. Lascia margine per i frame lunghi
        // senza aumentare la frequenza di logica, scheletro e navigazione.
        if (UCharacterMovementComponent* MzMovimento = GetCharacterMovement())
            MzMovimento->SetComponentTickInterval(FMath::Min(Want, 0.30f));
		if (GetMesh()) GetMesh()->SetComponentTickInterval(Want);
		if (AAIController* MzAI = Cast<AAIController>(GetController())) { MzAI->SetActorTickInterval(Want); if (UPathFollowingComponent* MzPF = MzAI->GetPathFollowingComponent()) MzPF->SetComponentTickInterval(Want); } }
	  if (GetMesh()) { GetMesh()->VisibilityBasedAnimTickOption = Liv > 0 || !bBoss ? EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered : EVisibilityBasedAnimTickOption::AlwaysTickPose; GetMesh()->bEnableUpdateRateOptimizations = true; } }
	if (FreezeT > 0) { FreezeT -= Dt; return; }
	if (bBoss || bMini) BossAoeTick(Dt, P); if (bBoss && BrainIdx >= 0) GolaBossRequisitoTick(this, Dt); if (bBoss && !bMini && FMath::FRand() < Dt / 3.f) GolaBossVelocita(this);   /* (13 nov) evoluzioni proprie del padrone (lava, radici, marea) */   // i cerchi a terra esplodono anche mentre il boss è esausto
	ComboCd = FMath::Max(0.f, ComboCd - Dt);
	if (ExhaustT > 0) { ExhaustT -= Dt; if (ExhaustT <= 0 && Ring) Ring->SetVisibility(false); }
	if (StaggerT > 0) { StaggerT -= Dt; return; }
	VoiceT -= Dt; if (VoiceT <= 0) { VoiceT = FMath::FRandRange(14.f, 30.f); if (FVector::Dist(P->GetActorLocation(), GetActorLocation()) < 1500) Voice(); }
	Grudge = FMath::Max(0.f, Grudge - Dt);
	if (bArresa) { if (AAIController* AI = Cast<AAIController>(GetController())) AI->StopMovement(); if (bHostile && Def.Name.Contains(TEXT("Succub"))) PlayAnim(TEXT("Kneel"), true); else if (Def.Name.StartsWith(TEXT("Cortigiana "))) PlayAnim((GetTypeHash(GetName()) % 4) == 0 ? TEXT("Dance") : TEXT("Idle"), true); return; }   // in ginocchio, vinta (le cortigiane aspettano, qualcuna balla)
	if (bSeduce && !bHostile) {   // succube: si avvicina sorridendo, ti fa la sua proposta; se te ne vai è un rifiuto
		AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); const float DP = FVector::Dist(P->GetActorLocation(), GetActorLocation());
		if (!bOfferta) { if (DP < 1300.f && (GetUniqueID() % 3u) == 0u) { if (AAIController* AI = Cast<AAIController>(GetController())) AI->MoveToActor(P, 170.f); GetCharacterMovement()->MaxWalkSpeed = Def.Speed * 0.35f; }
			if (DP < 260.f && GM) { bOfferta = true; OfferT = 0.f; GM->VellutoOffri(this); } }
		else if (GM) { OfferT += Dt; if (DP > 900.f) GM->VellutoRifiuto(this); }
		return; }
	const bool bMzTreguaDorn = bGuard && GolaCustodiaTregua(Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)));
	if (bMzTreguaDorn && bHostile)
	{
		bHostile = false;
		Stagger(0.f);
		PatrolT = 0.f;
	}
	if (bGuard && !bHostile) {   // guardia: pattuglia; se sei ricercato ti raggiunge e ti ferma
		AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); const float DP = FVector::Dist(P->GetActorLocation(), GetActorLocation());
		if (GM && !bMzTreguaDorn && GM->World.Wanted >= 2 && !GM->bInPrison) { PatrolT = 0.f; if (AAIController* AI = Cast<AAIController>(GetController())) AI->MoveToActor(P, 120.f); if (DP < 220.f) GM->GuardReached(this); }
		else { PatrolT -= Dt; if (PatrolT <= 0) { PatrolT = FMath::FRandRange(6.f, 12.f); if (AAIController* AI = Cast<AAIController>(GetController())) AI->MoveToLocation(FVector(FMath::FRandRange(-2000.f, 2000.f), FMath::FRandRange(-1500.f, 1200.f), 0), 80.f); } }
		return;
	}
	FolkloreTick(Dt, P);
	if ((bBoss || bMini) && P && GetActorLocation().Z < P->GetActorLocation().Z - 1500.f) {   // È CADUTO nel vuoto (sotto il pavimento): torna accanto al giocatore, su un punto con il pavimento
		const FVector Pp = P->GetActorLocation(); for (int32 k = 0; k < 8; k++) { FVector Tk = Pp + FRotator(0, k * 45.f, 0).Vector() * 300.f; FRotator Rr = GetActorRotation();
			FHitResult Gs; FCollisionQueryParams Qs; Qs.AddIgnoredActor(this); Qs.AddIgnoredActor(P); if (!GetWorld()->LineTraceSingleByChannel(Gs, Tk + FVector(0, 0, 200), Tk - FVector(0, 0, 600), ECC_WorldStatic, Qs)) continue;
			Tk.Z = Gs.ImpactPoint.Z + GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 10.f; if (GetWorld()->FindTeleportSpot(this, Tk, Rr) && TeleportTo(Tk, Rr, false, true)) { GetCharacterMovement()->Velocity = FVector::ZeroVector; break; } } }
	if (!bMzAbel101 && (bBoss || bMini) && Aware == EGolaAware::Allerta && Windup <= 0.f && ExhaustT <= 0.f && StaggerT <= 0.f) {   // ANTI-INCASTRO: se vuole avvicinarsi ma non si sposta da 1,5 s, salta in un punto libero verso di te
		const float DPst = FVector::Dist2D(GetActorLocation(), P->GetActorLocation()); const float RngSt = Def.Attacks.Num() ? Def.Attacks[0].Range : 200.f;
		if (DPst > RngSt * 0.85f && DPst < 2500.f && FVector::Dist2D(GetActorLocation(), StuckPos) < 25.f) {   /* solo da vicino: un padrone nato a 300 m "incastrato" saltava accanto a te (sesto piano "a 2 m") */ StuckT += Dt;
			if (StuckT > 1.5f) { StuckT = 0.f; const FVector DirSt = (GetActorLocation() - P->GetActorLocation()).GetSafeNormal2D(); FVector ToSt = P->GetActorLocation() + DirSt * FMath::Max(120.f, RngSt * 0.6f); ToSt.Z = GetActorLocation().Z;
				FRotator RotSt = GetActorRotation(); bool bOkSt = false;
				for (int32 k = 0; k < 8 && !bOkSt; k++) { FVector Tk = P->GetActorLocation() + DirSt.RotateAngleAxis(k * 45.f, FVector::UpVector) * FMath::Max(120.f, RngSt * 0.6f); Tk.Z = GetActorLocation().Z;
					FHitResult Gs; FCollisionQueryParams Qs; Qs.AddIgnoredActor(this); Qs.AddIgnoredActor(P);
					if (!GetWorld()->LineTraceSingleByChannel(Gs, Tk + FVector(0, 0, 200), Tk - FVector(0, 0, 600), ECC_WorldStatic, Qs)) continue;   // sotto non c'è pavimento: lì cadrebbe nel vuoto
					if (GetWorld()->FindTeleportSpot(this, Tk, RotSt)) bOkSt = TeleportTo(Tk, RotSt, false, true); }
				if (!bOkSt) SetActorLocation(ToSt + FVector(0, 0, 60), false, nullptr, ETeleportType::TeleportPhysics);   // nessun punto libero: lo spostiamo comunque (meglio un po' dentro un muro che fermo per sempre)
			} }
		else { StuckT = 0.f; StuckPos = GetActorLocation(); } }
	else if (P && !bBoss && !bMini && !bFleeing && bHostile && !bDead && Aware == EGolaAware::Allerta && Windup <= 0.f && StaggerT <= 0.f) {   /* (1 dic) ANTI-INCASTRO dei mostri comuni: "stuck and failed to move" 500-600 volte per partita. Fermo da 3 s mentre ti insegue: scivola 1,5 m verso di te in un punto libero */
		const float DPm = FVector::Dist2D(GetActorLocation(), P->GetActorLocation()); const float RngM = Def.Attacks.Num() ? Def.Attacks[0].Range : 200.f;
		if (DPm > RngM * 0.9f && DPm < 2500.f && FVector::Dist2D(GetActorLocation(), StuckPos) < 20.f) { StuckT += Dt;
			if (StuckT > 3.f) { StuckT = 0.f; const FVector DirM = (P->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(); FRotator RotM = GetActorRotation();
				for (int32 k = 0; k < 5; k++) { FVector Tk = GetActorLocation() + DirM.RotateAngleAxis((k % 2 ? 1.f : -1.f) * 35.f * ((k + 1) / 2), FVector::UpVector) * 150.f + FVector(0, 0, 40.f);
					FHitResult Gm; FCollisionQueryParams Qm; Qm.AddIgnoredActor(this); if (!GetWorld()->LineTraceSingleByChannel(Gm, Tk + FVector(0, 0, 150), Tk - FVector(0, 0, 400), ECC_WorldStatic, Qm)) continue;
					if (GetWorld()->FindTeleportSpot(this, Tk, RotM) && TeleportTo(Tk, RotM, false, true)) { GetCharacterMovement()->Velocity = FVector::ZeroVector; break; } } } }
		else { StuckT = 0.f; StuckPos = GetActorLocation(); } }
	// ---- PERCEZIONE (GolaAI.cpp): vede, sente, fiuta; i pericoli dell'ambiente vengono prima di tutto ----
	Sense(Dt, P);
	// GUINZAGLIO: un mostro comune trascinato troppo lontano dalla sua zona, e che non ti ha più a tiro, molla e torna a casa (e si rimette un po' in sesto)
	DodgeCd = FMath::Max(0.f, DodgeCd - Dt);
	if (!bBoss && !bMini && !bGuard && Aware == EGolaAware::Allerta && !Home.IsZero()) { const float DH = FVector::Dist2D(GetActorLocation(), Home), DP = FVector::Dist2D(GetActorLocation(), P->GetActorLocation());
		if (DH > 3200.f + Def.Wits * 400.f && DP > 900.f) { Aware = EGolaAware::Ignaro; Suspicion = 0.f; Target = nullptr; HP = FMath::Min(MaxHP, HP + MaxHP * 0.3f); bLeashing = true; } }
	if (bLeashing) { if (AAIController* AI = Cast<AAIController>(GetController())) AI->MoveToLocation(Home, 80.f); if (FVector::Dist2D(GetActorLocation(), Home) < 200.f || Aware == EGolaAware::Allerta) bLeashing = false; else return; }
	if (AvoidHazards(Dt)) return;
	{ extern bool GolaMossaTick(AGolaFoe*, AGolaCharacter*, float, float&, int32&, float&, float, float); if (GolaMossaTick(this, P, Dt, Windup, CurAtk, AtkTimer, StaggerT, FreezeT)) return; }   /* (27 nov) mosse uniche dei padroni (GolaMosse.cpp) */
	if (UniqueTick(Dt, P)) return; if (TacticsTick(Dt, P)) return;
	if (bBoss || bMini) BossPhaseTick(P);
	// ---- AURA pulsante ----
	if (AuraLight && AuraLight->IsVisible() && AuraLight->Intensity > 1000.f) { AuraT += Dt; AuraLight->SetIntensity((2500.f + 2500.f * Def.Rank) * (0.75f + 0.25f * FMath::Sin(AuraT * 2.6f))); }
	// ---- BANDA: i capi danno ordini, i gregari li eseguono (più organizzati e intelligenti del solito) ----
	WarbandT -= Dt;
	if (WarbandT <= 0) { WarbandT = 0.8f; if (Def.Leadership > 0) LeadWarband(P); else if (!Def.Clan.IsEmpty()) ThinkWarband(P); }
	if (Leader && IsValid(Leader) && !Leader->bDead && !Target && Aware == EGolaAware::Allerta) {
		const float DP = FVector::Dist(P->GetActorLocation(), GetActorLocation());
		AAIController* AI = Cast<AAIController>(GetController());
		const float Reach = Def.Attacks.Num() ? Def.Attacks[0].Range : 150.f;
		if (Order == EGolaOrder::Ritirata) { if (AI) AI->MoveToLocation(Leader->GetActorLocation() + FRotator(0, 360.f * Slot / FMath::Max(1, SlotCount), 0).Vector() * 250.f, 60.f); return; }
		if (Order == EGolaOrder::Proteggi) { const FVector Mid = FMath::Lerp(Leader->GetActorLocation(), P->GetActorLocation(), 0.35f) + FRotator(0, 360.f * Slot / FMath::Max(1, SlotCount), 0).Vector() * 160.f; if (AI && DP > Reach * 1.2f) { AI->MoveToLocation(Mid, 40.f); return; } }
		if (Order == EGolaOrder::Imboscata && DP > 700.f) { if (AI) AI->StopMovement(); return; }   // aspettano nascosti finché non sei vicino
		if (!bHasToken && Windup <= 0 && DP < Reach * 3.f) {   // senza gettone: accerchia a distanza, pronto a dare il cambio
			const float Base = Order == EGolaOrder::Tenaglia ? ((Slot % 2) ? 70.f : -70.f) + (P->GetActorRotation().Yaw + 180.f) : 360.f * Slot / FMath::Max(1, SlotCount);
			const FVector Spot = P->GetActorLocation() + FRotator(0, Base + 15.f * FMath::Sin(AuraT + Slot), 0).Vector() * (Reach * 2.2f);
			AuraT += Dt; if (AI) AI->MoveToLocation(Spot, 50.f); SetActorRotation(FRotator(0, (P->GetActorLocation() - GetActorLocation()).Rotation().Yaw, 0)); return;
		}
	}
	// ---- ECOLOGIA: ogni 1.5 s decide se preferisce un altro mostro al giocatore ----
	RethinkT -= Dt; if (RethinkT <= 0) { RethinkT = 1.5f; const bool bInLite = Target && IsValid(Target) && !Target->bDead && FVector::Dist(Target->GetActorLocation(), GetActorLocation()) < 1500.f && FMath::FRand() < 0.85f;   // una lite iniziata di solito si finisce
		if (!bInLite) Target = PickFoeTarget(); }
	if (Target && (Target->bDead || !IsValid(Target))) { if (Target && Target->bDead && Def.bCarnivore && FVector::Dist(Target->GetActorLocation(), GetActorLocation()) < 220.f) Eat(Target); Target = nullptr; }
	// ---- L'ULTIMO RIMASTO (Brendon, 8 nov): se hai ucciso tutti i suoi compagni si spaventa, scappa e chiama rinforzi. Solo la prima volta. ----
	if (!bRinforziFatti && !bBoss && !bMini && !bCarriesKey && Aware == EGolaAware::Allerta) { RinforziCheckT -= Dt;
		if (RinforziCheckT <= 0.f) { RinforziCheckT = 1.f; int32 Vivi = 0, Morti = 0;
			for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) { if (*It == this) continue; const bool bCompagno = (!Def.Clan.IsEmpty() && It->Def.Clan == Def.Clan) || It->Def.Name == Def.Name || (Leader && It->Leader == Leader);
				if (!bCompagno || FVector::Dist(It->GetActorLocation(), GetActorLocation()) > 2500.f) continue; if (It->bDead) Morti++; else Vivi++; }
			if (Vivi == 0 && Morti >= 2) { bRinforziFatti = true; bFleeing = true; RinforziT = 6.f; GolaSfx(this, Def.Name.Contains(TEXT("Goblin")) ? TEXT("Urlo_Goblin") : TEXT("Ruggito"), GetActorLocation(), 0.9f, 1.3f);
				if (auto* GMr = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMr->Shout(this, TEXT("No... NO! Aiuto! AIUTO!")); } } }
	if (RinforziT > 0.f) { RinforziT -= Dt; if (RinforziT <= 0.f) { bFleeing = false; if (auto* GMr = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMr->ChiamaRinforzi(this); } }
	// ---- (Brendon, 13 nov) I PICCOLI SCAPPANO DAL PADRONE: i mostri piccoli che se lo vedono vicino provano a fuggire (ma lui è più veloce di tutti) ----
	if (!bBoss && !bMini && !bCarriesKey && !bElite && Def.Scale < 1.2f && (GetUniqueID() % 5u) < 3u) if (AGolaGameMode* GMf = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)))
		if (AGolaFoe* Pd = GMf->ActiveBoss) if (IsValid(Pd) && !Pd->bDead && !Pd->bMini && Pd != this) { const FVector Via = GetActorLocation() - Pd->GetActorLocation();
			if (Via.SizeSquared2D() < 1100.f * 1100.f) { if (Target == Pd) Target = nullptr; if (AAIController* AIf = Cast<AAIController>(GetController())) AIf->MoveToLocation(GetActorLocation() + Via.GetSafeNormal2D() * 900.f, 50.f);
				GetCharacterMovement()->MaxWalkSpeed = Def.Speed * 1.3f; return; } }
	// ---- fuga dei codardi ----
	if (Def.bCraven && HP < MaxHP * 0.25f && !bBoss && !bMini) { bFleeing = true; }
	if (bFleeing) { const FVector Away = (GetActorLocation() - P->GetActorLocation()).GetSafeNormal2D(); GetCharacterMovement()->MaxWalkSpeed = Def.Speed * 1.45f;   /* chi scappa corre a perdifiato */ if (AAIController* AI = Cast<AAIController>(GetController())) AI->MoveToLocation(GetActorLocation() + Away * 900.f, 50.f); if (HP > MaxHP * 0.5f || FVector::Dist(P->GetActorLocation(), GetActorLocation()) > 2500.f) { bFleeing = false; RallyAfterFlight(P); } HP = FMath::Min(MaxHP, HP + Dt * 2.f); return; }
	// ---- erbivori: se il giocatore è lontano e non c'è preda, bruca le piante (cibo) e si cura ----
	if (!Target && !Def.bCarnivore && FVector::Dist(P->GetActorLocation(), GetActorLocation()) > 900.f) {
		AActor* Food = nullptr; float BD = 1400.f; for (TActorIterator<AActor> It(GetWorld()); It; ++It) if (It->Tags.Contains("cibo") && It->GetActorScale3D().X > 0.4f) { const float D = FVector::Dist(It->GetActorLocation(), GetActorLocation()); if (D < BD) { BD = D; Food = *It; } }
		if (Food) { if (BD > 160.f) { if (AAIController* AI = Cast<AAIController>(GetController())) AI->MoveToActor(Food, 100.f); } else { Food->SetActorScale3D(Food->GetActorScale3D() - FVector(0.01f)); HP = FMath::Min(MaxHP, HP + Dt * 3.f); Fed = FMath::Min(3.f, Fed + Dt * 0.02f); } return; }
	}
	// INDOLE: il pauroso scappa se ti avvicini; il neutrale fa la sua vita finché non lo provochi (o non porta la chiave)
	if (Indole == 2 && !bCarriesKey && FVector::Dist(P->GetActorLocation(), GetActorLocation()) < 900.f) { bFleeing = true; return; }
	if (Indole == 1 && !bProvocato && !bCarriesKey && !Target) { IdleLife(Dt, P); return; }
	// non sa dove sei: vive la sua vita, o ti cerca dove ti ha visto l'ultima volta
	if (!Target && Aware != EGolaAware::Allerta) { IdleLife(Dt, P); return; }
	if (!Leader && GetCharacterMovement()->MaxWalkSpeed < Def.Speed * 0.6f) GetCharacterMovement()->MaxWalkSpeed = Def.Speed * 0.8f;   /* dal passeggio si parte, poi l andatura la decide la distanza */
	AActor* Goal = Target ? (AActor*)Target : (AActor*)P;
	const float Dist = FVector::Dist(Goal->GetActorLocation(), GetActorLocation());
	{ // (Brendon, 13 nov) ANDATURE COME GLI ANIMALI: da lontano carica di corsa, a media distanza trotta, vicino rallenta e prende le misure.
	  UCharacterMovementComponent* GCm = GetCharacterMovement(); if (!Leader && Windup <= 0.f && GCm->MaxWalkSpeed <= Def.Speed * 1.5f) {
		const float Andatura = Dist > 1200.f ? 1.35f : Dist > 500.f ? 1.f : (bBoss ? 1.f : 0.72f);
		GCm->MaxWalkSpeed = FMath::FInterpTo(GCm->MaxWalkSpeed, Def.Speed * Andatura, Dt, 3.f); } }
	if (FeintGap > 0.f) { FeintGap -= Dt; if (FeintGap <= 0.f && CurAtk >= 0) { Windup = 0.3f; Ring->SetVisibility(true); SetActorRotation(FRotator(0, (P->GetActorLocation() - GetActorLocation()).Rotation().Yaw, 0)); PlayAnim(TEXT("Attack"), false, 0.6f, 0.3f); } return; }   // dopo la finta: colpo vero, rapido
	if (bFeint && Windup > 0 && Windup <= FeintAt) { bFeint = false; Windup = 0.f; FeintGap = 0.22f; Ring->SetVisibility(false); if (BodyMID) BodyMID->SetVectorParameterValue("Color", Def.Tint); PlayAnim(TEXT("Idle"), true); return; }   // FINTA: il cerchio si spegne... e si riaccende subito
{ static TMap<TWeakObjectPtr<AGolaFoe>, float> GfWuMax;   /* (19 nov) l'anello di preavviso si stringe fino all'impatto: quando è piccolo, è il momento del parry */	  if (Windup > 0.f && Ring->IsVisible()) { float& Wm = GfWuMax.FindOrAdd(this); if (Windup > Wm) Wm = Windup; const float K = Wm > 0.f ? FMath::Clamp(Windup / Wm, 0.f, 1.f) : 0.f; Ring->SetRelativeScale3D(FVector(3.f * (0.3f + 0.7f * K))); }	  else if (GfWuMax.Remove(this) > 0) Ring->SetRelativeScale3D(FVector(3.f)); }
	if (Windup > 0) { Windup -= Dt; if (Windup <= 0) { if (Target) { const FGolaAttackDef& A = Def.Attacks[FMath::Max(0, CurAtk)]; CurAtk = -1; Ring->SetVisibility(false); if (BodyMID) BodyMID->SetVectorParameterValue("Color", Def.Tint); if (Dist <= A.Range + 80.f) Target->HurtBy(this, A.Damage * 0.8f); } else { const int32 Was = CurAtk; Land(P);
		if (ComboQ.Num() > 0) { ApplyComboStep(P); return; }   // combo: la mossa successiva parte subito
		if (bComboActive) { bComboActive = false; TriggerExhaust(); return; }   // fine combo: esausto, punisci
		// catena: élite, capi e boss a volte legano un secondo colpo rapido (si vede dal cerchio che si riaccende)
		if (!bChain && Was >= 0 && Def.Attacks.IsValidIndex(Was) && Def.Attacks[Was].Kind == EGolaAtk::Normale && (bElite || bMini || bBoss || Def.Rank > 0 || Def.Fam == EGolaFam::Bestia) && FMath::FRand() < (bBoss ? 0.5f : Def.Fam == EGolaFam::Bestia && !bElite ? 0.28f : 0.35f) && FVector::Dist(P->GetActorLocation(), GetActorLocation()) < Def.Attacks[Was].Range + 150.f) {
			bChain = true; CurAtk = Was; Windup = 0.38f; Ring->SetVisibility(true); SetActorRotation(FRotator(0, (P->GetActorLocation() - GetActorLocation()).Rotation().Yaw, 0)); PlayAnim(TEXT("Attack2"), false, 0.6f, 0.38f); }
		else if (!bChain && Def.Fam == EGolaFam::Drago && Was >= 0 && Def.Attacks.IsValidIndex(Was) && Def.Attacks[Was].Kind == EGolaAtk::Pesante) { int32 Ow = -1; for (int32 i = 0; i < Def.Attacks.Num(); i++) if (Def.Attacks[i].Kind == EGolaAtk::Onda) Ow = i;
			if (Ow >= 0 && FMath::FRand() < 0.75f) { bChain = true; CurAtk = Ow; Windup = 0.55f; if (RingMID) RingMID->SetVectorParameterValue("Color", FLinearColor(1.f, 0.02f, 0.02f)); Ring->SetVisibility(true); PlayAnim(TEXT("Attack2"), false, 0.8f, 0.55f); } else bChain = false; }
		else bChain = false;
		if (!bChain && (bBoss || bMini) && Was >= 0 && Def.Attacks.IsValidIndex(Was) && (Def.Attacks[Was].Kind == EGolaAtk::Imparabile || Def.Attacks[Was].Kind == EGolaAtk::Onda || Def.Attacks[Was].Kind == EGolaAtk::Carica)) TriggerExhaust(); } } return; }
	AtkTimer -= Dt;
	if (!Target && Dist > AggroRange) return;
	const float Reach = (Def.Attacks.Num() ? Def.Attacks[0].Range : 150.f);
	if (Dist > Reach * 0.9f) {
		// accerchiamento: ogni mostro punta a un lato diverso del bersaglio (angolo dall'hash), così non si ammassano in fila
		const float Ang = (float)(GetTypeHash(this) % 360); FVector Side = FRotator(0, Ang, 0).Vector() * Reach * 0.5f;
		// RUOLI DI GRUPPO: se un compagno ti sta già addosso, chi arriva dopo ti gira alle spalle; chi tira da lontano resta indietro
		GroupT -= Dt; if (GroupT <= 0.f) { GroupT = 0.5f; Engaged = 0; if (!Target) for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (*It != this && !It->bDead && It->bHostile && FVector::Dist2D(It->GetActorLocation(), P->GetActorLocation()) < 300.f) Engaged++; }
		bool bRangedRole = false; for (const FGolaAttackDef& A : Def.Attacks) if (A.Kind == EGolaAtk::Proiettile) bRangedRole = true;
		if (!Target && Engaged > 0 && !bBoss) {
			if (bRangedRole) { const FVector Away = (GetActorLocation() - P->GetActorLocation()).GetSafeNormal2D(); if (AAIController* AI = Cast<AAIController>(GetController())) { if (Dist < 600.f) AI->MoveToLocation(P->GetActorLocation() + Away * 850.f, 60.f); else if (AtkTimer <= 0 && Dist < 1300.f) { AI->StopMovement(); SetActorRotation(FRotator(0, (P->GetActorLocation() - GetActorLocation()).Rotation().Yaw, 0)); StartAttack(P); } } return; }   // arciere: tiene la distanza e tira mentre gli altri ti tengono occupato
			Side = -P->GetActorForwardVector().GetSafeNormal2D() * Reach * 0.8f + FRotator(0, Ang, 0).Vector() * Reach * 0.25f;   // aggiratore: dietro di te, dove non guardi
		}
		if (bMzAbel101) {
			/* Il Fondo è fuori dalla città. Anche senza NavMesh, passa dal movimento con collisione.
			   Se trova un ostacolo devia per mezzo secondo, poi riprende la direzione del bersaglio. */
			const FVector MzVerso101 = (Goal->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
			if (StuckT < 0.f) StuckT = FMath::Min(0.f, StuckT + Dt);
			else if (FVector::Dist2D(GetActorLocation(), StuckPos) >= 20.) { StuckPos = GetActorLocation(); StuckT = 0.f; }
			else if ((StuckT += Dt) >= .45f) StuckT = -.5f;
			AddMovementInput(StuckT < 0.f ? MzVerso101.RotateAngleAxis(75., FVector::UpVector) : MzVerso101);
		} else if (AAIController* AI = Cast<AAIController>(GetController())) { if (Dist > Reach * 2.5f) AI->MoveToActor(Goal, Reach * 0.6f); else AI->MoveToLocation(Goal->GetActorLocation() + Side, 40.f); }
	} else {
		SetActorRotation(FRotator(0, (Goal->GetActorLocation() - GetActorLocation()).Rotation().Yaw, 0));
		// BRANCHI (Brendon, 8 nov): i piccoli (goblin) vanno in gruppo. SENZA capo attaccano scoordinati: esitano a caso, si pestano i piedi
		// (se un compagno sta già caricando lì accanto aspettano), a volte partono in ritardo. Con un HOBGOBLIN si danno il turno (gettoni);
		// con il RE dei goblin attaccano a ONDATE sincronizzate da più lati (SyncT condiviso, vedi LeadWarband).
		bool bAspetta = false;
		if (AtkTimer <= 0 && !bBoss && !bMini && !Def.Clan.IsEmpty() && Def.Rank == 0) {
			const AGolaFoe* Capo = (Leader && IsValid(Leader) && !Leader->bDead) ? Leader : nullptr;
			if (!Capo) {   // scoordinati
				if (Esitazione <= 0.f && EsitaPronto) { Esitazione = FMath::FRandRange(0.f, 1.4f); EsitaPronto = false; }
				if (Esitazione > 0.f) { Esitazione -= Dt; bAspetta = true; }
				else { for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (*It != this && !It->bDead && It->Def.Clan == Def.Clan && It->Windup > 0.f && FVector::Dist2D(It->GetActorLocation(), GetActorLocation()) < 140.f && FMath::FRand() < 0.5f) { bAspetta = true; Esitazione = FMath::FRandRange(0.2f, 0.6f); break; } }
			}
			else if (Capo->Def.Rank >= 2 && bHasToken && SyncT > GetWorld()->GetTimeSeconds()) bAspetta = true;   // il re: aspetta il segnale e colpiscono insieme
		}
		if (AtkTimer <= 0 && !bAspetta) { EsitaPronto = true; if (AAIController* AI = Cast<AAIController>(GetController())) AI->StopMovement(); StartAttack(P); }
		else { // in attesa del cooldown gira attorno al bersaglio (strafe) e si tiene a distanza se è un tiratore
			const bool bRanged = Def.Attacks.Num() && Def.Attacks[0].Kind == EGolaAtk::Proiettile; const FVector To = (Goal->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
			const FVector Strafe = FVector::CrossProduct(To, FVector::UpVector) * ((GetTypeHash(this) % 2) ? 1.f : -1.f);
			AddMovementInput(bRanged && Dist < Reach * 0.5f ? -To : Strafe, 0.6f);
		}
	}
}

// Sceglie un altro mostro come bersaglio secondo la tabella di ostilità, il rancore e la fame. nullptr = giocatore.
AGolaFoe* AGolaFoe::PickFoeTarget() {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	const float DP = P ? FVector::Dist(P->GetActorLocation(), GetActorLocation()) : 1e9f;
	if (Def.Fam == EGolaFam::Errante) return nullptr;
	if (LastAttacker && IsValid(LastAttacker) && !LastAttacker->bDead && !LastAttacker->bBoss && Grudge > 0 && FVector::Dist(LastAttacker->GetActorLocation(), GetActorLocation()) < 1500.f) return LastAttacker;  // rancore: risponde a chi l'ha morso
	AGolaFoe* Best = nullptr; float BestScore = 0;
	// (Brendon, 8 nov) si attaccano tra loro solo OGNI TANTO: di solito il bersaglio sei tu; la fame (le carcasse) e il rancore restano
	const bool bLite = FMath::FRand() < 0.2f;
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) {
		AGolaFoe* O = *It; if (O == this || O->bPhantom) continue; if (O->bBoss && !O->bDead) continue;   /* (Brendon, 13 nov) i mostri non attaccano mai i padroni */
		if (!bLite && !O->bDead) continue;
		const float D = FVector::Dist(O->GetActorLocation(), GetActorLocation()); if (D > 1400.f) continue;
		if (O->bDead) { if (Def.bCarnivore && GolaHostility(Def.Fam, O->Def.Fam) == 2 && Fed < 3.f && D < 900.f) { const float S = 3.f - D / 900.f; if (S > BestScore) { BestScore = S; Best = O; } } continue; }
		if (Def.bPack && O->Def.Name == Def.Name) continue;                       // stesso branco
		if (!Def.Clan.IsEmpty() && O->Def.Clan == Def.Clan) continue;            // stesso clan: non si attaccano
		const int32 Hs = GolaHostility(Def.Fam, O->Def.Fam); if (Hs == 0) continue;
		if (O->Def.Tier > Def.Tier + 1 && !bElite) continue;                       // non sfida chi è troppo sopra nella catena
		float S = (Hs == 2 ? 2.f : 0.8f) + (O->Def.Tier < Def.Tier ? 0.6f : 0.f) - D / 1400.f + (O->HP < O->MaxHP * 0.3f ? 0.7f : 0.f);
		if (bBoss) S *= 0.5f;                                                       // i boss preferiscono il giocatore
		if (S > BestScore) { BestScore = S; Best = O; }
	}
	// il giocatore vince se è vicino e il mostro non ha una preda molto migliore
	if (P && DP < 700.f && BestScore < 1.6f) return nullptr;
	return Best;
}
void AGolaFoe::HurtBy(AGolaFoe* Other, float Dmg) {
	LastHitter = nullptr;
	if (bDead) return; if (bBoss && Other && !Other->bBoss) return;   /* (13 nov) nessun mostro ferisce un padrone */ if (Other) { LastAttacker = Other; Grudge = FMath::Max(Grudge, 12.f); }
	// l'usurpatore uccide il re: prende la corona (rango, carisma, aura) e la banda lo segue
	if (Other && Other->bUsurper && !Other->bDead && Def.Rank >= 2 && HP - Dmg <= 0) {
		Other->bUsurper = false; Other->Def.Rank = Def.Rank; Other->Def.Leadership = FMath::Max(Other->Def.Leadership, Def.Leadership); Other->Def.Aura = Def.Aura;
		Other->MaxHP *= 1.3f; Other->HP = FMath::Max(Other->HP, Other->MaxHP * 0.7f); Other->Build();
		if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { GM->Shout(Other, TEXT("Il re è morto. Inchinatevi.")); GM->Msg(TEXT("La banda ha un nuovo re.")); }
		for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && *It != Other && It->Def.Clan == Def.Clan && (It->Leader == this || It->Leader == nullptr)) It->Leader = Other;
	}
	if (bInEvoluzione) return;
	HP -= Dmg; if (bBoss && BrainIdx >= 0 && Barra == 1 && HP <= 0) { if (auto* GMb = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMb->BossFineBarra(this)) return; }   // anche se lo ferisce un altro mostro: 2 barre
	if (HP <= 0) { bDead = true; if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { GM->OnFoeDied(this); GM->KillsByTier.FindOrAdd(Def.Tier)++; } SetLifeSpan(25.f); GetCharacterMovement()->DisableMovement(); if (!bRigged) SetActorRotation(FRotator(0, GetActorRotation().Yaw, 80)); if (BodyMID) BodyMID->SetVectorParameterValue("Color", Def.Tint * 0.35f); Ring->SetVisibility(false); }
	if (Def.bPack && Other) for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->Def.Name == Def.Name && !It->bDead && FVector::Dist(It->GetActorLocation(), GetActorLocation()) < 1200.f) { It->LastAttacker = Other; It->Grudge = 10.f; }  // il branco risponde
}
void AGolaFoe::FellOutOfWorld(const UDamageType& DmgType) {
	if (!bDead && bBoss && Floor == 70 && GolaBakunawa::Recupera(this)) return;
	// un padrone che cade fuori dal mondo (comparso mentre il pavimento caricava ancora) spariva per sempre: niente padrone = tana che non si chiude.
	// Collaudo dell'8 nov: "Nuckelavee: mai comparso" al primo caricamento del suo modello. Ora torna su una casella calpestabile.
	if (!bDead && (bBoss || bMini || NemesisIdx >= 0 || bCarriesKey)) if (AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GM->CurrentFloor > 0) {
		const FVector L = GM->TileToWorld(GM->RandomWalkable(), 220.f); SetActorLocation(L, false, nullptr, ETeleportType::TeleportPhysics);
		if (GetCharacterMovement()) GetCharacterMovement()->StopMovementImmediately();
		UE_LOG(LogTemp, Warning, TEXT("[Gola] %s era caduto fuori dal mondo: rimesso nel piano a (%.0f, %.0f)"), *(BossName.IsEmpty() ? Def.Name : BossName), L.X, L.Y); return; }
	Super::FellOutOfWorld(DmgType);
}
void AGolaFoe::Eat(AGolaFoe* Corpse) {
	if (!Corpse || !Corpse->bDead) return;
	if ((bBoss || bMini) && (Corpse->Def.Fam == EGolaFam::Errante || Corpse->Def.Name.Contains(TEXT("Esplorator")) || Corpse->Def.Name.Contains(TEXT("Soldat")) || Corpse->Def.Name.Contains(TEXT("Discensor"))))
		if (AGolaGameMode* GMu = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMu->BossMangiaUmano(this);   // un padrone che divora un umano: sale il suo Vuoto
	Fed += 1.f; HP = FMath::Min(MaxHP, HP + MaxHP * 0.25f); Corpse->Destroy();
	if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Shout(this, FString::Printf(TEXT("%s divora %s."), *Def.Name, *Corpse->Def.Name));
	if (Fed >= 3.f && !bElite && !bBoss && !bMini) { bElite = true; MaxHP *= 2.2f; HP = MaxHP; for (auto& A : Def.Attacks) A.Damage *= 1.4f; Def.Tint = FLinearColor(1.f, 0.85f, 0.2f); Def.XP *= 3; Build(); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Msg(FString::Printf(TEXT("%s ha mangiato abbastanza: è diventato ÉLITE."), *Def.Name)); }
}

// =====================================================================================
//  BANDE E CAPI — goblin, hobgoblin e re dei goblin (e ogni clan con un capo carismatico)
// =====================================================================================
TArray<AGolaFoe*> AGolaFoe::Followers() const {
	TArray<AGolaFoe*> Out;
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->Leader == this && !It->bDead) Out.Add(*It);
	return Out;
}
float AGolaFoe::AuraBonus() const { return (Leader && IsValid(Leader) && !Leader->bDead && FVector::Dist(Leader->GetActorLocation(), GetActorLocation()) < Leader->Def.Leadership) ? 0.15f + 0.15f * Leader->Def.Rank : 0.f; }
void AGolaFoe::ThinkWarband(AGolaCharacter* P) {
	// un gregario senza capo cerca il capo più carismatico del suo clan in zona
	if (Leader && (!IsValid(Leader) || Leader->bDead)) Leader = nullptr;
	if (!Leader) {
		AGolaFoe* Best = nullptr; float BS = 0;
		for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) {
			if (*It == this || It->bDead || It->Def.Clan != Def.Clan || It->Def.Rank <= Def.Rank || It->Def.Leadership <= 0) continue;
			const float D = FVector::Dist(It->GetActorLocation(), GetActorLocation()); if (D > It->Def.Leadership * 1.5f) continue;
			const float S = It->Def.Rank * 2.f + It->Def.Leadership / 1000.f - D / 2000.f; if (S > BS) { BS = S; Best = *It; }
		}
		if (Best) { Leader = Best; Morale = 1.f; }
	}
	if (Leader && Aware == EGolaAware::Allerta) { GetCharacterMovement()->MaxWalkSpeed = Def.Speed * (1.f + 0.1f * Leader->Def.Rank); }
}
void AGolaFoe::LeadWarband(AGolaCharacter* P) {
	// anche un capo può seguire un re
	if (Def.Rank < 2 && !bUsurper) ThinkWarband(P);   // l'usurpatore non torna dal re
	// COLPO DI STATO: un capo ambizioso vede il re ferito e lo tradisce; metà della banda sceglie lui.
	// Il giocatore può approfittarne (o aspettare chi vince: il vincitore prende la corona e la banda).
	if (Def.Rank == 1 && !bUsurper && Leader && IsValid(Leader) && !Leader->bDead && Leader->Def.Rank >= 2 && HP > MaxHP * 0.6f && Leader->HP < Leader->MaxHP * 0.4f
		&& FMath::FRand() < 0.025f * (1 + Def.Wits)) {
		AGolaFoe* King = Leader; bUsurper = true; Leader = nullptr;
		LastAttacker = King; Grudge = 60.f; King->LastAttacker = this; King->Grudge = 60.f;
		for (AGolaFoe* X : King->Followers()) if (X != this && FMath::RandBool()) { X->Leader = this; X->LastAttacker = King; X->Grudge = 30.f; }
		if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
			GM->Shout(this, FString::Printf(TEXT("Sei vecchio e debole, %s. La corona è mia!"), *King->Def.Name));
			GM->Msg(TEXT("Un capo tradisce il suo re: la banda si spacca in due."));
		}
		PlayAnim(TEXT("Command"), false, 1.0f);
	}
	TArray<AGolaFoe*> F = Followers(); const int32 N = F.Num();
	for (int32 i = 0; i < N; i++) { F[i]->Slot = i; F[i]->SlotCount = N; }
	CommandT -= 0.8f;
	const float DP = FVector::Dist(P->GetActorLocation(), GetActorLocation());
	if (CommandT <= 0 && DP < Def.Leadership * 1.5f && Aware == EGolaAware::Allerta) {
		CommandT = FMath::FRandRange(6.f, 10.f) - Def.Wits;
		// legge la battaglia
		const float PHp = P->HP / FMath::Max(1.f, P->MaxHP); const float MyHp = HP / FMath::Max(1.f, MaxHP);
		EGolaOrder O = EGolaOrder::Accerchia; FString Line;
		if (N == 0) O = EGolaOrder::Libero;
		else if (PHp < 0.3f) { O = EGolaOrder::Assalto; Line = TEXT("È debole! TUTTI ADDOSSO!"); }
		else if (MyHp < 0.4f) { O = EGolaOrder::Proteggi; Line = TEXT("A me! Fate muro!"); }
		else if (N <= 2 && Def.Wits >= 2) { O = EGolaOrder::Ritirata; Line = TEXT("Indietro... raggruppatevi."); }
		else if (P->bBlocking || Def.Wits >= 2 && FMath::RandBool()) { O = EGolaOrder::Tenaglia; Line = TEXT("Ai fianchi! Prendetelo da dietro!"); }
		else if (DP > 1200.f && Def.Wits >= 1) { O = EGolaOrder::Imboscata; Line = TEXT("Zitti. Lasciatelo venire."); }
		else { O = EGolaOrder::Accerchia; Line = TEXT("Circondatelo!"); }
		for (AGolaFoe* X : F) X->Order = O;
		// gettoni d'attacco: quanti colpiscono insieme (più il capo è sveglio, più attacchi a ondate coordinate)
		const int32 Tokens = O == EGolaOrder::Assalto ? N : FMath::Clamp(1 + Def.Rank, 1, 3);
		for (int32 i = 0; i < N; i++) F[i]->bHasToken = ((i + (int32)(GetWorld()->GetTimeSeconds() / 4.f)) % FMath::Max(1, N)) < Tokens;
		if (Def.Rank >= 2) { const float Segnale = GetWorld()->GetTimeSeconds() + 0.9f; for (AGolaFoe* X : F) X->SyncT = Segnale; GolaSfx(this, TEXT("Ruggito"), GetActorLocation(), 0.5f, 1.2f); }   // il re dà il segnale: l'ondata parte tutta insieme
		if (!Line.IsEmpty()) { PlayAnim(TEXT("Command"), false, 1.2f); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Shout(this, Line); }
	}
	// il re promuove un gregario élite a capo quando i capi cadono
	if (Def.Rank >= 2) { int32 Chiefs = 0; AGolaFoe* Cand = nullptr; for (AGolaFoe* X : F) { if (X->Def.Rank >= 1) Chiefs++; else if (X->bElite && !Cand) Cand = X; }
		if (Chiefs == 0 && Cand) { Cand->Def.Rank = 1; Cand->Def.Leadership = 1800.f; Cand->Def.Aura = FLinearColor(0.9f, 0.1f, 0.05f); Cand->Leader = this; Cand->Build(); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Shout(this, FString::Printf(TEXT("Tu. Da oggi comandi tu.")));
	} }
}
void AGolaFoe::OnLeaderDied(AGolaFoe* Dead) {
	Leader = nullptr; bHasToken = true; Order = EGolaOrder::Libero;
	// morale: senza capo la banda si sbanda... o impazzisce di rabbia
	Morale -= 0.5f + 0.25f * Dead->Def.Rank;
	if (FMath::FRand() < 0.35f + 0.1f * Def.Wits) { bFleeing = true; }   // rotta
	else { for (auto& A : Def.Attacks) A.Damage *= 1.3f; Def.Speed *= 1.15f; GetCharacterMovement()->MaxWalkSpeed = Def.Speed; if (BodyMID) BodyMID->SetVectorParameterValue("Color", FLinearColor(0.8f, 0.1f, 0.05f)); } // furia
}

// ===================== POTERI UNICI DEI MOSTRI DEL FOLKLORE =====================
void AGolaFoe::FolkloreTick(float Dt, AGolaCharacter* P) {
	if (!P) return; AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); if (!GM) return;
	const float D = FVector::Dist(P->GetActorLocation(), GetActorLocation());
	const FString& N = Def.Name;
	// PESTA: entra nella stanza e spazza. Scopa = chi resta muore; rastrello = qualcuno resta (ti lascia a un filo).
	if (N == TEXT("Pesta")) {
		if (CurseT < 0.f && D < 900.f) { CurseT = 10.f; WaterSeen = P->AcquaBenedetta; GM->Msg(bRake ? TEXT("La Pesta alza il RASTRELLO. Qualcuno resterà... scappa dalla stanza o bevi acqua benedetta.") : TEXT("La Pesta alza la SCOPA. Nessuno resterà. ESCI DALLA STANZA (10 s) o bevi acqua benedetta.")); }
		if (CurseT > 0.f) { CurseT -= Dt;
			if (D > 1600.f) { CurseT = -1.f; GM->Msg(TEXT("Sei uscito dalla sua stanza. La Pesta spazza altrove.")); }
			else if (CurseT <= 0.f) { P->HP = bRake ? FMath::Min(P->HP, P->MaxHP * 0.05f) : 0.f; GM->Msg(bRake ? TEXT("Il rastrello passa. Sei rimasto tu, per poco.") : TEXT("La scopa passa.")); CurseT = -2.f; }
			if (CurseT > 0.f && P->AcquaBenedetta < WaterSeen) { CurseT = -1.f; GM->Msg(TEXT("L'acqua benedetta ti lava di dosso la peste.")); } }
		return;
	}
	// HAFGUFA: un profumo dalla bocca attira tutto ciò che nuota... e te.
	if (N == TEXT("Hafgufa") || BossName.StartsWith(TEXT("Hafgufa"))) {
		SpecialT -= Dt; if (SpecialT <= 0.f && D < 3500.f) { SpecialT = 9.f; P->LaunchCharacter((GetActorLocation() - P->GetActorLocation()).GetSafeNormal2D() * 1100.f, true, false); GM->Msg(TEXT("Un profumo dolciastro ti tira verso la bocca dell'Hafgufa."));
			for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (*It != this && !It->bDead && !It->bBoss && FVector::Dist(It->GetActorLocation(), GetActorLocation()) < 2500.f) It->LaunchCharacter((GetActorLocation() - It->GetActorLocation()).GetSafeNormal2D() * 900.f, true, false); }
		return;
	}
	// BAKUNAWA: ha inghiottito la luna della Gola. Mentre vive, il Sole Nero spegne le luci vicine al giocatore (il buio cresce).
	if (N == TEXT("Bakunawa") || BossName.StartsWith(TEXT("Bakunawa"))) {
		SpecialT -= Dt; if (SpecialT <= 0.f && D < 3000.f) { SpecialT = 14.f; P->Vuoto = FMath::Min(100.f, P->Vuoto + 4.f); GM->Msg(TEXT("La Bakunawa apre le fauci: dentro, la luna. Fuori, solo buio.")); }
		return;
	}
	// FALAG: il Ventre si contrae con lui. Le pareti stringono: ogni tanto un'onda di carne scaraventa il giocatore.
	if (N == TEXT("Falag") || BossName.StartsWith(TEXT("Falag"))) {
		SpecialT -= Dt; if (SpecialT <= 0.f && D < 4000.f) { SpecialT = 11.f; P->LaunchCharacter(FVector(FMath::FRandRange(-1.f,1.f), FMath::FRandRange(-1.f,1.f), 0.6f).GetSafeNormal() * 900.f, true, true); GM->Msg(TEXT("Il Ventre si contrae: Falag si muove dentro le pareti.")); }
	}
}

// chi è scappato non torna da solo: raduna fino a tre simili nei dintorni e li riporta dove ti ha visto l'ultima volta
void AGolaFoe::RallyAfterFlight(AGolaCharacter* P) {
	if (!P || bBoss || bMini || Def.Wits < 1) return;
	int32 N = 0;
	for (TActorIterator<AGolaFoe> It(GetWorld()); It && N < 3; ++It) {
		AGolaFoe* O = *It; if (O == this || O->bDead || O->bBoss || O->bMini || O->Aware == EGolaAware::Allerta) continue;
		const bool bKin = O->Def.Name == Def.Name || (!Def.Clan.IsEmpty() && O->Def.Clan == Def.Clan) || (O->Def.Fam == Def.Fam && FMath::FRand() < 0.4f);
		if (!bKin || FVector::Dist(O->GetActorLocation(), GetActorLocation()) > 1800.f) continue;
		O->Aware = EGolaAware::Caccia; O->LastKnown = P->GetActorLocation(); O->SearchT = 20.f; O->IdleMode = -1; N++;
	}
	if (N > 0) {
		Aware = EGolaAware::Caccia; LastKnown = P->GetActorLocation(); SearchT = 20.f;
		if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Msg(FString::Printf(TEXT("Il %s che era scappato torna, e non è solo."), *Def.Name));
	}
}

// ---------------- STILI DI LOTTA PER FAMIGLIA ----------------
// Ogni famiglia ha un "trucco" che il giocatore impara a leggere: è la parte del combattimento che resta valida
// qualunque modello o animazione arrivi dopo (sono regole, non grafica).
//  Non-morti: colpo RITARDATO (il cerchio resta acceso più a lungo: chi para d'istinto para a vuoto)
//  Erranti e Demoni: FINTA (il cerchio si spegne a metà e si riaccende con un colpo rapido: chi rotola subito si fa prendere)
//  Bestie: DOPPIO MORSO (anche le comuni legano un secondo morso, vedi la catena)
//  Spiriti: BALZO (prima di colpire scivolano di lato: il colpo arriva da un'altra direzione)
//  Draghi: dopo un colpo pesante, quasi sempre l'onda
FString AGolaFoe::StyleName() const {
	switch (Def.Fam) { case EGolaFam::NonMorto: return TEXT("colpo ritardato"); case EGolaFam::Errante: case EGolaFam::Demone: return TEXT("finta"); case EGolaFam::Bestia: return TEXT("doppio morso"); case EGolaFam::Spirito: return TEXT("balzo spettrale"); case EGolaFam::Drago: return TEXT("onda dopo il pesante"); default: return FString(); }
}
void AGolaFoe::StyleOnStart(AGolaCharacter* P) {
	if (CurAtk < 0 || !Def.Attacks.IsValidIndex(CurAtk) || !P) return;
	const FGolaAttackDef& A = Def.Attacks[CurAtk]; const bool bMelee = A.Kind == EGolaAtk::Normale || A.Kind == EGolaAtk::Pesante; bFeint = false;
	static const bool bTest = FParse::Param(FCommandLine::Get(), TEXT("collaudo")) && !FParse::Param(FCommandLine::Get(), TEXT("stili"));
	if (bTest && !bForceStyle) return;   // il collaudo dei comandi vuole colpi prevedibili (lo stile ha il suo test)
	const float K = bForceStyle ? 1.f : (bElite || bMini || bBoss ? 1.3f : 1.f);
	bool bUsed = false;
	switch (Def.Fam) {
	case EGolaFam::NonMorto: if (bMelee && FMath::FRand() < 0.4f * K) { const float Extra = FMath::FRandRange(0.25f, 0.5f); Windup += Extra; AtkTimer += Extra; bUsed = true; } break;
	case EGolaFam::Errante: case EGolaFam::Demone: if (bMelee && A.Windup > 0.35f && FMath::FRand() < 0.22f * K) { bFeint = true; FeintAt = Windup * 0.45f; AtkTimer += 0.5f; bUsed = true; } break;
	case EGolaFam::Spirito: if (bMelee && FMath::FRand() < 0.3f * K) { const FVector To = (P->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(); const FVector Side = FVector::CrossProduct(To, FVector::UpVector) * (FMath::RandBool() ? 1.f : -1.f);
		const FVector Dst = P->GetActorLocation() + Side * 160.f - To * 40.f; FHitResult H; if (!GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), Dst, ECC_WorldStatic)) { SetActorLocation(Dst + FVector(0, 0, 10), true); SetActorRotation(FRotator(0, (P->GetActorLocation() - Dst).Rotation().Yaw, 0)); GolaSfx(this, TEXT("Magia"), Dst, 0.5f, 1.3f); bUsed = true; } } break;
	case EGolaFam::Drago: if (A.Kind == EGolaAtk::Pesante) { bUsed = true; } break;   // l'onda segue dal Land (sotto)
	default: break; }
	if (bUsed && StyleSeen++ == 0) if (AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
		static TSet<uint8> Told; if (!Told.Contains((uint8)Def.Fam)) { Told.Add((uint8)Def.Fam);
			GM->Msg(Def.Fam == EGolaFam::NonMorto ? TEXT("I morti trattengono il colpo: aspetta che cada, poi para.") : Def.Fam == EGolaFam::Spirito ? TEXT("Gli spiriti scivolano di lato prima di colpire: guarda dove riappare il cerchio.") : Def.Fam == EGolaFam::Drago ? TEXT("Dopo il colpo pesante il drago sbuffa un'onda: allontanati, non parare.") : TEXT("Attento alle finte: se il cerchio si spegne, il colpo vero arriva subito dopo.")); } }
}

// ---------------- BOSS: FINESTRA DI PUNIZIONE E CERCHI A TERRA ----------------
// Dopo un colpo imparabile, un'onda o una carica il boss resta "esausto" per un attimo: fermo, cerchio bianco, prende +50%.
// È la regola che insegna a NON attaccare a caso: schiva il colpo grande, poi punisci.
void AGolaFoe::TriggerExhaust() {
	const float T = bBoss ? 1.6f : 1.2f; ExhaustT = T; StaggerT = FMath::Max(StaggerT, T); Windup = 0.f; CurAtk = -1;
	if (RingMID) RingMID->SetVectorParameterValue("Color", FLinearColor(1.f, 1.f, 1.f)); if (Ring) Ring->SetVisibility(true);
	PlayAnim(TEXT("Hurt"), false, T * 0.6f);
	if (ExhaustSeen++ == 0) if (AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { static bool bTold = false; if (!bTold) { bTold = true; GM->Msg(FString::Printf(TEXT("%s ha dato tutto in quel colpo: è esausto. COLPISCILO ORA (cerchio bianco: +50%%)."), *(BossName.IsEmpty() ? Def.Name : BossName))); } }
}
// Dalla seconda fase: cerchi rossi sotto i piedi del giocatore, esplodono dopo 1,3 s. Uno sempre dove sei, gli altri attorno: muoviti.
void AGolaFoe::SpawnBossAoE(AGolaCharacter* P) {
	if (!P) return; const int32 N = BossPhase >= 2 ? 4 : 2; const FVector C = P->GetActorLocation() - FVector(0, 0, 80);
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
	for (int32 i = 0; i < N; i++) { const FVector Pt = i == 0 ? C : C + FRotator(0, FMath::FRandRange(0.f, 360.f), 0).Vector() * FMath::FRandRange(260.f, 520.f);
		BossAoe.Add(FVector4(Pt.X, Pt.Y, Pt.Z, 1.3f)); if (GM) GM->SpawnVFX(TEXT("Onda_Urto"), Pt, FRotator::ZeroRotator, 2.2f, 2.3f, 1.3f, 40.f); }
	static bool bTold = false; if (!bTold && GM) { bTold = true; GM->Msg(TEXT("Cerchi a terra: tra un secondo esplodono. Esci dal cerchio, non pararlo.")); }
}
// EVENTI DELLA TANA: a ogni cambio di fase l'arena stessa attacca, con uno schema fisso per blocco (si impara, è uguale per tutti).
// Fase 1: anello di cerchi sul bordo — vai verso il centro. Fase 2: croce che parte dal centro e corre verso fuori — esci dalle diagonali;
// poi ogni 12 s il bordo torna a bruciare (la tana si stringe).
void AGolaFoe::ArenaEvent(int32 Phase) {
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); if (!GM) return;
	const int32 Blk = FMath::Max(0, GM->CurrentFloor / 10 - 1); const float Rot = (Blk % 4) * 22.5f; const FVector C = GM->TileToWorld(GM->Lair, 80.f) - FVector(0, 0, 80);
	auto Add = [&](const FVector& Pt, float T) { BossAoe.Add(FVector4(Pt.X, Pt.Y, Pt.Z, T)); GM->SpawnVFX(TEXT("Onda_Urto"), Pt, FRotator::ZeroRotator, 2.2f, 2.3f, T, 40.f); };
	if (Phase == 1) { for (int32 i = 0; i < 12; i++) Add(C + FRotator(0, Rot + i * 30.f, 0).Vector() * GM->Tile * 6.2f, 2.0f);
		// seconda ondata, propria della tana di questo blocco (stessa forma dell'arena, stessi ripari)
		auto At = [&](int32 dx, int32 dy, float T) { Add(C + FVector(dx * GM->Tile, dy * GM->Tile, 0.f), T); };
		switch (Blk) {
		case 0: for (int32 sx = -1; sx <= 1; sx += 2) for (int32 sy = -1; sy <= 1; sy += 2) { At(2 * sx, 2 * sy, 3.2f); At(1 * sx, 3 * sy, 3.4f); At(3 * sx, 1 * sy, 3.4f); } GM->Msg(TEXT("Le ossa piovono dal soffitto: riparati dietro un pilastro.")); break;
		case 1: for (int32 i = 0; i < 10; i++) Add(C + FRotator(0, i * 36.f, 0).Vector() * GM->Tile * 3.6f, 3.2f); GM->Msg(TEXT("Le radici dell'albero si torcono: allontanati dal tronco.")); break;
		case 2: for (int32 r = 4; r <= 7; r++) { At(r, 0, 3.0f + r * 0.1f); At(-r, 0, 3.0f + r * 0.1f); At(0, r, 3.0f + r * 0.1f); At(0, -r, 3.0f + r * 0.1f); } GM->Msg(TEXT("L'acqua sale sulle passerelle: resta vicino al centro.")); break;
		case 3: for (int32 d = 2; d <= 6; d++) { At(d + 1, d, 3.2f); At(-d - 1, d, 3.2f); At(d + 1, -d, 3.2f); At(-d - 1, -d, 3.2f); } GM->Msg(TEXT("La lava della X si allarga: stai lontano dalle crepe.")); break;
		case 4: for (int32 y = -6; y <= 6; y += 2) for (int32 x = -2; x <= 2; x += 2) At(x, y, 2.8f + (y + 6) * 0.12f); GM->Msg(TEXT("Un'onda attraversa la nave da prua a poppa: aspetta che passi, poi entra.")); break;
		case 5: for (int32 i = 0; i < 8; i++) Add(C + FRotator(0, i * 45.f, 0).Vector() * GM->Tile * 4.0f, 3.2f); GM->Msg(TEXT("Le statue guardano verso il centro: non restare davanti a loro.")); break;
		default: GM->Msg(TEXT("La tana si sveglia: il bordo brucia. Verso il centro!")); break; }
		}
	else { for (int32 a = 0; a < 4; a++) for (int32 r = 1; r <= 7; r++) Add(C + FRotator(0, Rot + a * 90.f, 0).Vector() * GM->Tile * r, 1.4f + r * 0.18f);
		Add(C, 1.4f); ArenaNarrowT = 12.f; GM->Msg(TEXT("La croce corre verso fuori: mettiti in diagonale.")); }
}
void AGolaFoe::BossAoeTick(float Dt, AGolaCharacter* P) {
	if (ArenaNarrowT > 0.f && !bDead) { ArenaNarrowT -= Dt; if (ArenaNarrowT <= 0.f) { ArenaNarrowT = 12.f; if (AGolaGameMode* G2 = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { const FVector C = G2->TileToWorld(G2->Lair, 0.f) - FVector(0, 0, 0); const float Rot = FMath::FRandRange(0.f, 30.f);
		for (int32 i = 0; i < 12; i++) { const FVector Pt = FVector(C.X, C.Y, GetActorLocation().Z - 80.f) + FRotator(0, Rot + i * 30.f, 0).Vector() * G2->Tile * 6.2f; BossAoe.Add(FVector4(Pt.X, Pt.Y, Pt.Z, 2.0f)); G2->SpawnVFX(TEXT("Onda_Urto"), Pt, FRotator::ZeroRotator, 2.2f, 2.3f, 2.0f, 40.f); } } } }
	if (BossPhase >= 1 && !bDead && P && (Aware == EGolaAware::Allerta || Aware == EGolaAware::Caccia) && FVector::Dist(P->GetActorLocation(), GetActorLocation()) < 2200.f) { BossAoeCd -= Dt; if (BossAoeCd <= 0.f) { BossAoeCd = BossPhase >= 2 ? FMath::FRandRange(5.f, 7.f) : FMath::FRandRange(8.f, 11.f); SpawnBossAoE(P); } }
	AGolaGameMode* GM = nullptr;
	for (int32 i = BossAoe.Num() - 1; i >= 0; i--) { BossAoe[i].W -= Dt; if (BossAoe[i].W > 0.f) continue;
		const FVector Pt(BossAoe[i].X, BossAoe[i].Y, BossAoe[i].Z); BossAoe.RemoveAt(i);
		if (!GM) GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); if (GM) GM->SpawnVFX(TEXT("Colonna_Fuoco"), Pt, FRotator::ZeroRotator, 0.6f, 1.2f, 0.5f);
		GolaSfx(this, TEXT("Esplosione"), Pt, 0.8f);
		if (P && FVector::Dist2D(P->GetActorLocation(), Pt) < 220.f) { float Mx = 20.f; for (const FGolaAttackDef& A : Def.Attacks) Mx = FMath::Max(Mx, A.Damage); FGolaAttackDef Hit; Hit.Kind = EGolaAtk::Onda; Hit.Damage = Mx * 0.55f; P->ReceiveHit(this, Hit, Pt); } }
}

// ---------------- COMBO DEI BOSS ----------------
// Ogni padrone ha le sue combo con un ritmo da imparare; chi non ne ha di proprie usa quelle della sua famiglia.
bool AGolaFoe::BuildBossCombo() {
	using K = EGolaAtk; const FString N = BossName.IsEmpty() ? Def.Name : BossName; ComboQ.Empty();
	auto S = [this](K Kind, float W, uint8 Act = 0) { FGolaComboStep St; St.Kind = Kind; St.Windup = W; St.Act = Act; ComboQ.Add(St); };
	/* (27 nov, Brendon: "i boss devono attaccare in modo interessante, più pattern, a volte più lenti e a volte più veloci") 4 schemi per padrone:
	   i suoi due (sotto) + RAFFICA (tanti colpi rapidissimi e uno schianto) + COLPO TRATTENUTO (carica lunghissima, poi due colpi lampo). Mai lo stesso due volte di fila. */
	static TMap<TWeakObjectPtr<AGolaFoe>, int32> GfUltCombo; if (GfUltCombo.Num() > 200) GfUltCombo.Reset(); int32& MzUc = GfUltCombo.FindOrAdd(this, -1);
	int32 MzMc = FMath::RandRange(0, 3); if (MzMc == MzUc) MzMc = (MzMc + 1 + FMath::RandRange(0, 2)) % 4; MzUc = MzMc;
	if (MzMc == 2) { ComboName = TEXT("Raffica (veloce, veloce, veloce... schianto)"); const int32 MzNr = 4 + FMath::Clamp((int32)BossPhase, 0, 2); for (int32 q = 0; q < MzNr; q++) S(K::Normale, FMath::FRandRange(0.22f, 0.3f)); S(K::Pesante, 0.85f); return true; }
	if (MzMc == 3) { ComboName = TEXT("Colpo Trattenuto (aspetta... aspetta... ORA)"); S(K::Normale, 0.45f); S(K::Pesante, 1.75f); S(K::Normale, 0.24f); S(K::Normale, 0.24f); return true; }
	const bool bAlt = MzMc == 1;
	if (N.Contains(TEXT("Annis"))) { if (bAlt) { ComboName = TEXT("Dita Lunghe (veloce, veloce... lento)"); S(K::Normale, 0.45f); S(K::Normale, 0.3f); S(K::Pesante, 1.15f); } else { ComboName = TEXT("Ninna Nanna (sparisce e riappare)"); S(K::Normale, 0.6f, 1); S(K::Proiettile, 0.7f, 2); S(K::Normale, 0.5f, 1); } }
	else if (N.Contains(TEXT("Gashadokuro")) || N.Contains(TEXT("Ossa Cave"))) { if (bAlt) { ComboName = TEXT("Schiacciata a Tre Tempi"); S(K::Pesante, 0.9f); S(K::Pesante, 0.7f); S(K::Onda, 1.3f); } else { ComboName = TEXT("La Fossa si Apre"); S(K::Normale, 0.4f, 4); S(K::Onda, 0.8f, 3); S(K::Pesante, 1.0f); } }
	else if (N.Contains(TEXT("Leshy"))) { ComboName = bAlt ? TEXT("Il Bosco Cammina") : TEXT("Radici dal Basso"); if (bAlt) { S(K::Normale, 0.5f, 1); S(K::Normale, 0.4f, 1); S(K::Onda, 1.2f); } else { S(K::Onda, 0.8f, 3); S(K::Normale, 0.5f); S(K::Imparabile, 1.2f); } }
	else if (N.Contains(TEXT("Chimera"))) { if (bAlt) { ComboName = TEXT("Tre Teste (carica, soffio, morso)"); S(K::Carica, 0.8f); S(K::Proiettile, 0.6f, 2); S(K::Pesante, 0.9f); } else { ComboName = TEXT("Giravolta del Serpente"); S(K::Pesante, 0.7f); S(K::Pesante, 0.45f); S(K::Onda, 1.1f); } }
	else if (N.Contains(TEXT("Bukavac"))) { ComboName = TEXT("Urlo e Doppia Carica"); S(K::Normale, 0.6f, 4); S(K::Carica, 0.7f); S(K::Carica, 0.5f); }
	else if (N.Contains(TEXT("Nuckelavee"))) { if (bAlt) { ComboName = TEXT("Cavaliere Scorticato"); S(K::Carica, 0.8f); S(K::Normale, 0.35f); S(K::Normale, 0.35f); S(K::Onda, 1.2f); } else { ComboName = TEXT("Fiato di Grigiore"); S(K::Onda, 0.9f, 3); S(K::Onda, 1.1f); } }
	else if (N.Contains(TEXT("Surtr"))) { ComboName = TEXT("Spada che si Allunga"); S(K::Pesante, 0.8f); S(K::Pesante, 0.8f, 2); S(K::Carica, 0.6f); S(K::Onda, 1.4f, 3); }
	else if (N.Contains(TEXT("Kraken")) || N.Contains(TEXT("Hafgufa"))) { ComboName = TEXT("Braccia dal Soffitto"); S(K::Pesante, 0.9f, 3); S(K::Pesante, 0.6f); S(K::Onda, 1.3f); }
	else if (N.Contains(TEXT("Camazotz"))) { ComboName = TEXT("Le Torce si Spengono"); S(K::Normale, 0.5f, 1); S(K::Normale, 0.5f, 1); S(K::Pesante, 0.9f, 1); }
	else if (N.Contains(TEXT("Cuore di Ghiaccio"))) { if (bAlt) { ComboName = TEXT("Inverno che Scende"); S(K::Proiettile, 0.6f, 2); S(K::Proiettile, 0.45f); S(K::Onda, 1.4f, 3); } else { ComboName = TEXT("Battito Gelato (lento... lento... ORA)"); S(K::Pesante, 1.1f); S(K::Pesante, 1.1f); S(K::Imparabile, 0.55f); } }
	else if (N.Contains(TEXT("Pastore"))) { if (bAlt) { ComboName = TEXT("Il Gregge di Pietra"); S(K::Normale, 0.6f, 4); S(K::Carica, 0.7f); S(K::Pesante, 0.9f); } else { ComboName = TEXT("Bastone che Conta (uno, due, tre... quattro)"); S(K::Normale, 0.5f); S(K::Normale, 0.5f); S(K::Normale, 0.5f); S(K::Imparabile, 0.9f); } }
	else if (N.Contains(TEXT("Madre di Pietra")) || N.Contains(TEXT("Mille Figli"))) { if (bAlt) { ComboName = TEXT("Partorire la Frana"); S(K::Onda, 0.9f, 3); S(K::Onda, 0.9f, 3); S(K::Pesante, 1.0f); } else { ComboName = TEXT("Abbraccio di Cava"); S(K::Carica, 0.8f); S(K::Imparabile, 1.0f, 1); } }
	else if (N.Contains(TEXT("Bakunawa"))) { if (bAlt) { ComboName = TEXT("Mangiare la Luna (si inabissa e risale)"); S(K::Normale, 0.6f, 2); S(K::Carica, 0.9f); S(K::Onda, 1.2f, 3); } else { ComboName = TEXT("Spire di Marea"); S(K::Pesante, 0.7f); S(K::Pesante, 0.55f, 1); S(K::Proiettile, 0.6f); } }
	else if (N.Contains(TEXT("Cronomante"))) { if (bAlt) { ComboName = TEXT("Il Tempo Inciampa (ritardo, ritardo, subito)"); S(K::Normale, 1.1f); S(K::Normale, 1.1f); S(K::Normale, 0.3f); S(K::Imparabile, 1.0f); } else { ComboName = TEXT("Ieri e Domani (appare dietro di te)"); S(K::Proiettile, 0.6f, 2); S(K::Normale, 0.45f, 1); S(K::Normale, 0.45f, 1); } }
	else if (N.Contains(TEXT("Ouroboros"))) { if (bAlt) { ComboName = TEXT("La Coda in Bocca (il cerchio si chiude)"); S(K::Carica, 0.7f); S(K::Carica, 0.6f); S(K::Carica, 0.5f); S(K::Onda, 1.3f); } else { ComboName = TEXT("Cenere che Ricade"); S(K::Proiettile, 0.5f, 3); S(K::Proiettile, 0.5f); S(K::Pesante, 1.0f); } }
	else if (N.Contains(TEXT("La Lingua"))) { if (bAlt) { ComboName = TEXT("Assaggio (ti tira a sé)"); S(K::Proiettile, 0.5f); S(K::Normale, 0.35f, 1); S(K::Imparabile, 0.9f); } else { ComboName = TEXT("Parole Sbagliate (una finta, poi la vera)"); S(K::Normale, 0.9f); S(K::Normale, 0.3f); S(K::Pesante, 0.8f, 4); } }
	else if (N.Contains(TEXT("Falag"))) { if (bAlt) { ComboName = TEXT("Inghiottire il Ponte"); S(K::Onda, 1.0f, 3); S(K::Carica, 0.8f); S(K::Onda, 1.0f, 3); } else { ComboName = TEXT("Le Fauci sotto i Piedi"); S(K::Pesante, 0.8f, 2); S(K::Imparabile, 1.2f, 3); } }
	else if (N.Contains(TEXT("Prima Gola"))) { if (bAlt) { ComboName = TEXT("Respiro della Gola (aspira, poi soffia)"); S(K::Normale, 0.8f, 4); S(K::Onda, 1.5f); S(K::Proiettile, 0.5f, 2); S(K::Proiettile, 0.5f); } else { ComboName = TEXT("Denti di Ogni Piano"); S(K::Pesante, 0.7f); S(K::Pesante, 0.7f, 1); S(K::Pesante, 0.7f, 1); S(K::Imparabile, 1.0f, 3); } }
	else if (N.Contains(TEXT("Erebo"))) { if (bAlt) { ComboName = TEXT("Notte senza Stelle"); S(K::Onda, 1.0f, 2); S(K::Carica, 0.6f); S(K::Normale, 0.35f); S(K::Imparabile, 1.2f, 3); } else { ComboName = TEXT("L'Abbraccio del Buio"); S(K::Normale, 0.4f); S(K::Pesante, 0.9f, 2); S(K::Onda, 0.8f); S(K::Imparabile, 1.3f, 4); } }
	else if (N.Contains(TEXT("Nyx"))) { if (bAlt) { ComboName = TEXT("Ninna Nanna"); S(K::Proiettile, 0.6f); S(K::Proiettile, 0.5f); S(K::Onda, 1.0f, 2); } else { ComboName = TEXT("Il Velo della Notte"); S(K::Normale, 0.4f); S(K::Normale, 0.4f); S(K::Imparabile, 1.4f, 3); } }
	else if (N.Contains(TEXT("Rahu"))) { if (bAlt) { ComboName = TEXT("Eclissi Totale"); S(K::Onda, 1.2f, 3); S(K::Proiettile, 0.5f); S(K::Imparabile, 1.4f, 4); } else { ComboName = TEXT("Il Morso del Sole"); S(K::Normale, 0.4f); S(K::Pesante, 0.8f, 2); S(K::Carica, 0.6f); } }
	else if (N.Contains(TEXT("Abel"))) { if (bAlt) { ComboName = TEXT("L'Angolo non Spazzato"); S(K::Carica, 0.5f); S(K::Normale, 0.25f); S(K::Normale, 0.25f); S(K::Imparabile, 1.1f, 3); } else { ComboName = TEXT("Sette Pugnalate"); for (int32 q = 0; q < 6; q++) S(K::Normale, 0.22f); S(K::Pesante, 0.7f, 2); } }
	else if (N.Contains(TEXT("Il Patto"))) { if (bAlt) { ComboName = TEXT("Clausola (ti ripete le tue mosse)"); S(K::Normale, 0.4f); S(K::Normale, 0.4f); S(K::Pesante, 0.9f, 2); S(K::Carica, 0.6f); S(K::Imparabile, 1.0f, 3); } else { ComboName = TEXT("Firma col Sangue"); S(K::Imparabile, 1.3f, 4); S(K::Onda, 0.9f, 3); S(K::Normale, 0.35f, 1); S(K::Pesante, 0.8f); } }
	else switch (Def.Fam) {   // famiglia: combo generiche, ma con il loro carattere
		case EGolaFam::Bestia:   ComboName = TEXT("Assalto"); S(K::Carica, 0.7f); S(K::Normale, 0.35f); S(K::Normale, 0.35f); break;
		case EGolaFam::NonMorto: ComboName = TEXT("Colpo Trattenuto"); S(K::Pesante, 1.2f); S(K::Onda, 1.0f); break;
		case EGolaFam::Spirito:  ComboName = TEXT("Danza Spettrale"); S(K::Normale, 0.5f, 1); S(K::Normale, 0.5f, 1); S(K::Proiettile, 0.6f, 2); break;
		case EGolaFam::Demone:   ComboName = TEXT("Inganno"); S(K::Normale, 0.4f); S(K::Normale, 0.9f); S(K::Imparabile, 1.1f); break;
		case EGolaFam::Drago:    ComboName = TEXT("Soffio e Coda"); S(K::Proiettile, 0.6f, 2); S(K::Proiettile, 0.5f); S(K::Onda, 1.3f); break;
		default:                 ComboName = TEXT("Ricordo di Discensore"); S(K::Normale, 0.4f); S(K::Normale, 0.4f); S(K::Imparabile, 1.0f); break;
	}
	return ComboQ.Num() > 0;
}
void AGolaFoe::ApplyComboStep(AGolaCharacter* P) {
	if (ComboQ.Num() == 0 || !P) return; FGolaComboStep St = ComboQ[0]; ComboQ.RemoveAt(0);
	if (St.Kind == EGolaAtk::Carica && !GfLineaSicura(this, P->GetActorLocation())) St.Kind = EGolaAtk::Pesante;   /* (18 nov) dirupo sulla linea: niente carica */
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
	const FVector To = (P->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
	// la mossa: l'attacco del boss del tipo richiesto (se non lo ha, il suo colpo più simile)
	int32 Idx = -1; for (int32 i = 0; i < Def.Attacks.Num(); i++) if (Def.Attacks[i].Kind == St.Kind) { Idx = i; break; }
	if (Idx < 0) { const bool bWantFar = St.Kind == EGolaAtk::Proiettile || St.Kind == EGolaAtk::Carica; for (int32 i = 0; i < Def.Attacks.Num(); i++) { const EGolaAtk Kk = Def.Attacks[i].Kind; if (bWantFar ? (Kk == EGolaAtk::Proiettile || Kk == EGolaAtk::Carica || Kk == EGolaAtk::Onda) : (Kk != EGolaAtk::Proiettile)) { Idx = i; break; } } }
	if (Idx < 0) Idx = 0;
	if (St.Act == 1) { const FVector Side = FVector::CrossProduct(To, FVector::UpVector) * (FMath::RandBool() ? 1.f : -1.f); const FVector Dst = P->GetActorLocation() + Side * 220.f - To * 60.f; FHitResult H;   // balzo: riappare al tuo fianco
		if (!GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), Dst, ECC_WorldStatic)) { if (GM) GM->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.3f, 1.2f, 0.3f); SetActorLocation(Dst + FVector(0, 0, 10), true); GolaSfx(this, TEXT("Magia"), Dst, 0.6f, 0.8f); } }
	if (St.Act == 2 && GfLineaSicura(this, GetActorLocation() - To * 50.f)) LaunchCharacter(-To * 1100.f + FVector(0, 0, 350.f), true, true);   // salto indietro (mai verso il vuoto): prende le distanze
	if (St.Act == 3) SpawnBossAoE(P);                                                     // pioggia di cerchi mentre carica il colpo
	if (St.Act == 4) { PlayAnim(TEXT("Command"), false, 0.8f); GolaSfx(this, TEXT("Ruggito"), GetActorLocation(), 1.f, 0.75f); if (GM) GM->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.4f, 2.5f, 0.6f); }
	CurAtk = Idx; const FGolaAttackDef& A = Def.Attacks[Idx];
	Windup = St.Windup + (St.Act == 4 ? 0.6f : 0.f); AtkTimer = Windup + 0.25f;
	SetActorRotation(FRotator(0, (P->GetActorLocation() - GetActorLocation()).Rotation().Yaw, 0));
	if (RingMID) RingMID->SetVectorParameterValue("Color", A.Parryable() ? FLinearColor(1.f, 0.5f, 0.05f) : FLinearColor(1.f, 0.02f, 0.02f)); if (Ring) Ring->SetVisibility(true);
	if (St.Act != 4) PlayAnim(A.Kind == EGolaAtk::Normale ? TEXT("Attack") : TEXT("Attack2"), false, 0.9f, Windup);
}

// (24 nov) per le prove (-fotomostro): la cartella del modello di un mostro dal suo nome
FString GolaCreaturaPer(const FString& Nome) { return CreatureFor(Nome); }
