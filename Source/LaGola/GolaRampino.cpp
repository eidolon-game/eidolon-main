// IL RAMPINO (15 nov) — Brendon: "una specie di corda/rampino che ti permette di andare in aree che normalmente non sarebbe possibile visitare senza combinare
// rampino con corrente ascensionale"; "integrarlo nel gameplay come elemento per scalare o andare in aree".
// PUNTI D'AGGANCIO: anelli di ferro con una luce d'ambra, piantati nella roccia. Guardane uno entro 16 m (e con la vista libera): si illumina;
// [Y] o la rotella del mouse lancia il rampino e la corda ti tira fin lì (si atterra sul punto d'arrivo dell'anello).
// AREE SEGRETE: certi anelli sono troppo alti per raggiungerli da terra: ci arrivi solo facendoti alzare prima da una corrente ascensionale.
// Uso: GolaAncoraAggiungi(World, FloorActors, Anello, Arrivo); GolaRampinoTick(World, Dt) a ogni fotogramma; GolaRampinoPulisci() a ogni piano.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaAudio.h"
#include "GolaFoe.h"
#include "EngineUtils.h"

// IL RAMPINO IN COMBATTIMENTO (18 nov) — Brendon: "rendi tutto più divertente con il rampino, come Just Cause ma non troppo op: forte ma non un dio".
// Guarda un mostro (entro 14 m, vista libera) quando non c'è un anello in mira e premi [L1+Cerchio / rotella]:
//  - mostro piccolo: STRAPPO, lo tiri verso di te e arriva sbilanciato (se stava caricando un colpo, anche a distanza, lo interrompi);
//  - mostro grosso, élite, padrone: LANCIO, la corda tira te e lo colpisci con un calcio volante (postura; ai padroni poca e niente barcollo).
// Limiti: 2 cariche di corda, una torna ogni 5 s; i padroni non si tirano mai (e quindi mai nel vuoto).
void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P);   // GolaPostura.cpp

namespace {
struct FGrAncora { FVector Pos, Arrivo; TWeakObjectPtr<AStaticMeshActor> Luce; TWeakObjectPtr<UMaterialInstanceDynamic> Md; };
TArray<FGrAncora> GrAncore; int32 GrMira = -1; int32 GrTiro = -1; float GrTiroT = 0.f; TWeakObjectPtr<AStaticMeshActor> GrCorda;
const float GrPortata = 1600.f;
TWeakObjectPtr<AGolaFoe> GrFoeMira, GrFoeTiro; float GrFoeT = 0.f; float GrCariche = 2.f; const float GrFoePortata = 1400.f;
TWeakObjectPtr<AGolaFoe> GrPreso; float GrPresoT = 0.f;   /* (19 nov) strappo: il mostro viene trascinato verso di te per qualche decimo di secondo */
bool GrPiccolo(const AGolaFoe* F) { return F && !F->bBoss && !F->bMini && !F->bElite && F->Def.Scale <= 1.35f; }
void GrCordaVerso(AStaticMeshActor* C, const FVector& Da, const FVector& A)
{
	if (!C) return; const FVector Dc = A - Da; C->SetActorHiddenInGame(false);
	C->SetActorLocationAndRotation(Da + Dc * 0.5f, FRotationMatrix::MakeFromZ(Dc.GetSafeNormal()).Rotator()); C->SetActorScale3D(FVector(0.03f, 0.03f, Dc.Size() / 100.f));
}
void GrCreaCorda(UWorld* W, const FVector& Pos)
{
	if (GrCorda.IsValid() || !W) return;
	static UStaticMesh* Cil = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); if (Cil && !Cil->IsRooted()) Cil->AddToRoot();
	if (AStaticMeshActor* C = W->SpawnActor<AStaticMeshActor>(Pos, FRotator::ZeroRotator)) { C->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); C->GetStaticMeshComponent()->SetStaticMesh(Cil);
		C->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->GetStaticMeshComponent()->SetCastShadow(false); GrCorda = C; }
}
// lo strappo vero e proprio (usato anche dal collaudo)
void GrStrappo(AGolaCharacter* P, AGolaFoe* F)
{
	F->SetActorTickInterval(0.f); if (F->GetCharacterMovement()) F->GetCharacterMovement()->SetComponentTickInterval(0.f);   /* (19 nov) un mostro lontano "dorme" (movimento ogni 0,5 s): lo strappo lo sveglia */
	const FVector D = P->GetActorLocation() - F->GetActorLocation(); const float Dist = D.Size2D();
	const bool bCaricava = F->GetWindup() > 0.f;
	F->LaunchCharacter(FVector(0, 0, 300.f), true, true); GrPreso = F; GrPresoT = 0.75f; (void)Dist;   /* si stacca da terra; lo trascina il tick (prima solo una spinta: con attrito e ostacoli a volte faceva 2 m invece di 8) */
	F->Stagger(bCaricava ? 1.6f : 1.1f);
	GolaPosturaColpo(F, bCaricava ? 40.f : 22.f, P);
	P->Say(bCaricava ? FString::Printf(TEXT("STRAPPO — %s interrotto e sbilanciato!"), *F->Def.Name) : FString::Printf(TEXT("STRAPPO — %s arriva sbilanciato"), *F->Def.Name));
}
}

void GolaRampinoPulisci() { GrAncore.Reset(); GrMira = GrTiro = -1; GrCorda = nullptr; GrFoeMira = nullptr; GrFoeTiro = nullptr; GrPreso = nullptr; GrCariche = 2.f; }
float GolaRampinoCariche() { return GrCariche; }

void GolaAncoraAggiungi(UWorld* W, TArray<AActor*>& FA, const FVector& Anello, const FVector& Arrivo)
{
	if (!W) return;
	static UStaticMesh* Sfera = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")); if (Sfera && !Sfera->IsRooted()) Sfera->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	static UStaticMesh* Cil = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); if (Cil && !Cil->IsRooted()) Cil->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	static UMaterialInterface* Bagliore = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo")); if (Bagliore && !Bagliore->IsRooted()) Bagliore->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	FGrAncora A; A.Pos = Anello; A.Arrivo = Arrivo;
	if (Cil) if (AStaticMeshActor* F = W->SpawnActor<AStaticMeshActor>(Anello, FRotator(90.f, 0.f, 0.f))) {   // l'anello di ferro (un disco scuro)
		F->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); F->GetStaticMeshComponent()->SetStaticMesh(Cil); F->SetActorScale3D(FVector(0.5f, 0.5f, 0.08f));
		F->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); FA.Add(F); }
	if (Sfera && Bagliore) if (AStaticMeshActor* L = W->SpawnActor<AStaticMeshActor>(Anello, FRotator::ZeroRotator)) {   // la luce d'ambra che lo fa vedere da lontano
		L->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); L->GetStaticMeshComponent()->SetStaticMesh(Sfera); L->SetActorScale3D(FVector(0.3f));
		L->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); L->GetStaticMeshComponent()->SetCastShadow(false);
		UMaterialInstanceDynamic* Md = UMaterialInstanceDynamic::Create(Bagliore, L); Md->SetVectorParameterValue(TEXT("Colore"), FLinearColor(1.f, 0.6f, 0.2f)); Md->SetScalarParameterValue(TEXT("Forza"), 1.5f);
		L->GetStaticMeshComponent()->SetMaterial(0, Md); A.Luce = L; A.Md = Md; FA.Add(L); }
	GrAncore.Add(A);
}

void GolaRampinoTick(UWorld* W, float Dt)
{
	if (!W) return;
	GrCariche = FMath::Min(2.f, GrCariche + Dt / 5.f);
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(W, 0)); APlayerController* PC = W->GetFirstPlayerController();
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(W));
	if (!P || !PC || !PC->PlayerCameraManager || !GM) return;
	UCharacterMovementComponent* M = P->GetCharacterMovement();
	const float T = W->GetTimeSeconds();
	// TIRO in corso: la corda ti porta all'anello
	if (GrTiro >= 0 && GrAncore.IsValidIndex(GrTiro)) {
		GrTiroT += Dt; const FGrAncora& A = GrAncore[GrTiro]; const FVector L = P->GetActorLocation(); const FVector D = A.Arrivo + FVector(0, 0, 100.f) - L;
		if (D.Size() < 140.f || GrTiroT > 3.f) { GrTiro = -1; M->SetMovementMode(MOVE_Falling); M->Velocity = FVector(0, 0, 150.f); if (AStaticMeshActor* C = GrCorda.Get()) C->SetActorHiddenInGame(true); GolaSfx(P, TEXT("Porta"), L, 0.4f, 1.6f); }
		else { M->SetMovementMode(MOVE_Flying); M->Velocity = D.GetSafeNormal() * FMath::Min(2200.f, 600.f + GrTiroT * 3000.f);
			if (AStaticMeshActor* C = GrCorda.Get()) { const FVector H = L + FVector(0, 0, 60.f); const FVector Dc = A.Pos - H; C->SetActorHiddenInGame(false);
				C->SetActorLocationAndRotation(H + Dc * 0.5f, FRotationMatrix::MakeFromZ(Dc.GetSafeNormal()).Rotator()); C->SetActorScale3D(FVector(0.03f, 0.03f, Dc.Size() / 100.f)); } }
		return;
	}
if (AGolaFoe* Fp = GrPreso.Get()) { GrPresoT -= Dt;   /* STRAPPO in corso */		const FVector Dp = P->GetActorLocation() - Fp->GetActorLocation(); const float Lp = Dp.Size2D(); const float Stop = 130.f + Fp->GetSimpleCollisionRadius();		if (Fp->bDead || GrPresoT <= 0.f || Lp <= Stop) GrPreso = nullptr;		else { FHitResult Hh; Fp->SetActorLocation(Fp->GetActorLocation() + Dp.GetSafeNormal2D() * FMath::Min(Lp - Stop, 2300.f * Dt), true, &Hh);			if (Hh.bBlockingHit && Hh.ImpactNormal.Z < 0.5f) { FHitResult Hh2; Fp->SetActorLocation(Fp->GetActorLocation() + FVector(0, 0, 90.f) + Dp.GetSafeNormal2D() * FMath::Min(Lp - Stop, 2300.f * Dt), true, &Hh2); if (Hh2.bBlockingHit && Hh2.ImpactNormal.Z < 0.5f) GrPreso = nullptr; } } }   /* (30 nov) un gradino o un altro mostro fermavano lo strappo dopo 2 m: ora lo scavalca */
	// LANCIO in corso: la corda ti porta sul mostro grosso, calcio volante all'arrivo
	if (AGolaFoe* Ft = GrFoeTiro.Get()) {
		GrFoeT += Dt; const FVector L = P->GetActorLocation(); const FVector Fp = Ft->GetActorLocation(); const FVector D = Fp - L;
		const float Arrivo = 120.f + Ft->GetSimpleCollisionRadius();
		if (Ft->bDead || GrFoeT > 1.6f) { GrFoeTiro = nullptr; M->SetMovementMode(MOVE_Falling); if (AStaticMeshActor* C = GrCorda.Get()) C->SetActorHiddenInGame(true); return; }
		if (D.Size() < Arrivo) {
			GrFoeTiro = nullptr; M->SetMovementMode(MOVE_Falling); M->Velocity = -D.GetSafeNormal2D() * 650.f + FVector(0, 0, 480.f);   // rimbalzi indietro: niente calci a raffica
			if (AStaticMeshActor* C = GrCorda.Get()) C->SetActorHiddenInGame(true);
			const bool bGrosso = Ft->bBoss || Ft->bMini;
			Ft->Hurt(Ft->MaxHP * (bGrosso ? 0.012f : 0.07f), P);
			GolaPosturaColpo(Ft, bGrosso ? 22.f : 30.f, P);
			if (!bGrosso) Ft->Stagger(0.6f);
			GM->SpawnVFX(TEXT("Onda_Urto"), Fp, FRotator::ZeroRotator, 0.25f, 1.2f, 0.35f);
			GolaSfx(P, TEXT("Colpo_Metallo"), Fp, 0.9f, 0.8f);
			P->Say(FString::Printf(TEXT("CALCIO DI CORDA su %s"), *Ft->Def.Name));
			return;
		}
		M->SetMovementMode(MOVE_Flying); M->Velocity = D.GetSafeNormal() * FMath::Min(2600.f, 900.f + GrFoeT * 4000.f);
		GrCordaVerso(GrCorda.Get(), L + FVector(0, 0, 60.f), Fp + FVector(0, 0, 40.f));
		return;
	}
	static float GrMiraT = 0.f; GrMiraT -= Dt; const bool bMiraOra = GrMiraT <= 0.f; if (bMiraOra) GrMiraT = 0.1f;   /* (15 nov) la mira si ricalcola 10 volte al secondo (raggi di controllo) */
	// MIRA: l'anello più centrato davanti alla camera, entro la portata e con la vista libera
	const FVector Cam = PC->PlayerCameraManager->GetCameraLocation(), Fw = PC->PlayerCameraManager->GetCameraRotation().Vector();
	int32 Best = bMiraOra ? -1 : GrMira; float BestS = 0.f; FCollisionQueryParams Q; Q.AddIgnoredActor(P);
	if (bMiraOra) for (int32 i = 0; i < GrAncore.Num(); i++) {
		const FGrAncora& A = GrAncore[i]; const float Dp = FVector::Dist(A.Pos, P->GetActorLocation()); if (Dp > GrPortata) continue;
		const float Dot = FVector::DotProduct((A.Pos - Cam).GetSafeNormal(), Fw); if (Dot < 0.88f || Dot <= BestS) continue;
		FHitResult H; if (W->LineTraceSingleByChannel(H, P->GetActorLocation() + FVector(0, 0, 60.f), A.Pos, ECC_Visibility, Q) && FVector::Dist(H.ImpactPoint, A.Pos) > 120.f) continue;
		Best = i; BestS = Dot;
	}
	for (int32 i = 0; i < GrAncore.Num(); i++) if (UMaterialInstanceDynamic* Md = GrAncore[i].Md.Get()) Md->SetScalarParameterValue(TEXT("Forza"), i == Best ? 4.f + 1.5f * FMath::Sin(T * 10.f) : 1.5f);
	if (Best != GrMira && Best >= 0) P->Say(TEXT("[L1+Cerchio / rotella] Rampino"));
	GrMira = Best;
	if (Best >= 0 && GM->MenuKind == 0 && !GM->InDialogue() && (PC->WasInputKeyJustPressed(EKeys::Y) || PC->WasInputKeyJustPressed(EKeys::MiddleMouseButton))) {
		GrTiro = Best; GrTiroT = 0.f; GolaSfx(P, TEXT("Colpo_Metallo"), P->GetActorLocation(), 0.5f, 1.4f);
		if (!GrCorda.IsValid()) { static UStaticMesh* Cil = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); if (Cil && !Cil->IsRooted()) Cil->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
			if (AStaticMeshActor* C = W->SpawnActor<AStaticMeshActor>(P->GetActorLocation(), FRotator::ZeroRotator)) { C->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); C->GetStaticMeshComponent()->SetStaticMesh(Cil);
				C->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->GetStaticMeshComponent()->SetCastShadow(false); GrCorda = C; } }
	}
	// MIRA SUI MOSTRI (solo se nessun anello è in mira): il più centrato davanti alla camera, entro 14 m e con la vista libera
	static float GrVisT = 0.f; static TWeakObjectPtr<AGolaFoe> GrVisF;
	if (GrVisT > 0.f) { GrVisT -= Dt; AGolaFoe* Fv = GrVisF.Get();
		if (GrVisT <= 0.f || !Fv) { if (AStaticMeshActor* C = GrCorda.Get()) C->SetActorHiddenInGame(true); GrVisT = 0.f; }
		else GrCordaVerso(GrCorda.Get(), P->GetActorLocation() + FVector(0, 0, 60.f), Fv->GetActorLocation() + FVector(0, 0, 40.f)); }
	if (Best >= 0 || GM->MenuKind != 0 || GM->InDialogue()) { GrFoeMira = nullptr; return; }
	if (bMiraOra) {
		AGolaFoe* Bf = nullptr; float Bs = 0.f;
		for (TActorIterator<AGolaFoe> It(W); It; ++It) { AGolaFoe* F = *It;
			if (F->bDead || !F->bHostile || F->bGuard) continue;
			const float Dp = FVector::Dist(F->GetActorLocation(), P->GetActorLocation()); if (Dp > GrFoePortata || Dp < 250.f) continue;
			const float Dot = FVector::DotProduct((F->GetActorLocation() - Cam).GetSafeNormal(), Fw); if (Dot < 0.93f || Dot <= Bs) continue;
			FHitResult H; FCollisionQueryParams Qf; Qf.AddIgnoredActor(P); Qf.AddIgnoredActor(F);
			if (W->LineTraceSingleByChannel(H, P->GetActorLocation() + FVector(0, 0, 60.f), F->GetActorLocation() + FVector(0, 0, 30.f), ECC_WorldStatic, Qf)) continue;
			Bf = F; Bs = Dot; }
		if (Bf && Bf != GrFoeMira.Get()) P->Say(GrPiccolo(Bf) ? TEXT("[L1+Cerchio / rotella] Strappo: tiralo a te") : TEXT("[L1+Cerchio / rotella] Lancio: calcio di corda"));
		GrFoeMira = Bf;
	}
	AGolaFoe* Fm = GrFoeMira.Get();
	if (Fm && !Fm->bDead && (PC->WasInputKeyJustPressed(EKeys::Y) || PC->WasInputKeyJustPressed(EKeys::MiddleMouseButton))) {
		{ extern bool GolaFameSpendi(float Q); if (GrCariche < 1.f) { if (!GolaFameSpendi(25.f)) { P->Say(TEXT("La corda si sta riavvolgendo... (o 25 di Fame)")); return; } GrCariche += 1.f; P->Say(TEXT("La Fame tende la corda")); } }   /* (19 nov) senza cariche il rampino costa Fame */
		GrCariche -= 1.f; GrCreaCorda(W, P->GetActorLocation()); GolaSfx(P, TEXT("Colpo_Metallo"), P->GetActorLocation(), 0.5f, 1.5f);
		if (GrPiccolo(Fm)) { GrStrappo(P, Fm); GrVisT = 0.25f; GrVisF = Fm; }
		else { GrFoeTiro = Fm; GrFoeT = 0.f; }
	}
}

// per il collaudo: strappo sul mostro indicato; ritorna false se non è un mostro piccolo
bool GolaRampinoStrappoProva(AGolaCharacter* P, AGolaFoe* F) { if (!P || !F || !GrPiccolo(F)) return false; GrStrappo(P, F); return true; }

// per il collaudo: tira il giocatore verso l'anello più vicino (senza mira) e dice dove deve arrivare
bool GolaRampinoProva(AGolaCharacter* P, FVector& Arrivo)
{
	if (!P || GrAncore.Num() == 0) return false; int32 Best = -1; float Bd = 1e18f;
	for (int32 i = 0; i < GrAncore.Num(); i++) { const float D2 = FVector::DistSquared(GrAncore[i].Pos, P->GetActorLocation()); if (D2 < Bd) { Bd = D2; Best = i; } }
	const FVector Dir = (GrAncore[Best].Pos - P->GetActorLocation()).GetSafeNormal();
	P->SetActorLocation(GrAncore[Best].Pos - Dir * 900.f, false, nullptr, ETeleportType::TeleportPhysics);   // a 9 m dall'anello, sulla sua linea
	GrTiro = Best; GrTiroT = 0.f; Arrivo = GrAncore[Best].Arrivo; return true;
}
int32 GolaRampinoAncore() { return GrAncore.Num(); }
