// =====================================================================================
//  LA GOLA — IA v5: percezione, vita propria dei mostri, caccia, allarmi, pericoli,
//  e il "regista" del dungeon (la Gola respira: quiete, crescita, picco, respiro).
// =====================================================================================
#include "GolaFoe.h"
#include "Engine/CollisionProfile.h"
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "AIController.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "CollisionQueryParams.h"
#include "Engine/StaticMeshActor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GolaAudio.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Components/PointLightComponent.h"
UStaticMesh* GolaEnvMesh(const FString& Nome);   // GolaAssetReali.cpp: modello fotografico Poly Haven se c'è, altrimenti il vecchio kit

static AGolaGameMode* GM_(const UObject* O) { return Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(O)); }

// ---------------------------------------------------------------- SENSI PER FAMIGLIA
//  Bestie: vista media, FIUTO a corto raggio (ti sentono anche dietro un muro).
//  Non morti: vista corta ma non si stancano mai di cercare.  Spiriti: vedono attraverso i muri, cono stretto.
//  Demoni e draghi: vista lunga.  Erranti: quasi ciechi, udito finissimo.
float AGolaFoe::VisionRange() const {
	float R = 1300.f;
	switch (Def.Fam) { case EGolaFam::Bestia: R = 1100.f; break; case EGolaFam::NonMorto: R = 950.f; break; case EGolaFam::Spirito: R = 900.f; break;
		case EGolaFam::Demone: R = 1600.f; break; case EGolaFam::Drago: R = 2100.f; break; case EGolaFam::Errante: R = 550.f; break; default: break; }
	if (bElite) R *= 1.2f; if (Def.Rank > 0) R *= 1.15f;
	if (Def.Name.StartsWith(TEXT("Cieco"))) return 0.f;                               // il Cieco Luminoso non vede: ascolta
	if (IdleMode == 2 && Aware == EGolaAware::Ignaro) R *= 0.35f;                     // chi dorme vede poco
	if (const AGolaGameMode* G = GM_(this)) if (G->DarkT > 0.f) R *= 0.5f;           // eclissi del Sole Nero
	return R;
}
float AGolaFoe::HearingMul() const {
	float H = 1.f; if (Def.Name.StartsWith(TEXT("Cieco"))) H = 3.f; else if (Def.Fam == EGolaFam::Errante) H = 2.f; else if (Def.Fam == EGolaFam::Bestia) H = 1.3f; else if (Def.Fam == EGolaFam::NonMorto) H = 0.8f;
	if (IdleMode == 2 && Aware == EGolaAware::Ignaro) H *= 0.6f; return H;
}
bool AGolaFoe::CanSee(AGolaCharacter* P) const {
	const FVector To = P->GetActorLocation() - GetActorLocation(); const float D = To.Size();
	if (P->bInFurtiva() && D > 140.f) return false;   // modalità Furtiva: ti vedono solo se ci sbattono contro
	if (D > VisionRange()) return false;
	if (D > 260.f) {   // cono visivo (~150°, gli spiriti ~100°)
		const float Cos = FVector::DotProduct(GetActorForwardVector(), To.GetSafeNormal());
		if (Cos < (Def.Fam == EGolaFam::Spirito ? 0.6f : 0.25f)) return false;
	}
	if (Def.Fam == EGolaFam::Spirito) return true;   // attraversano la pietra
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(GolaSight), false, this); Q.AddIgnoredActor(P);
	return !GetWorld()->LineTraceSingleByChannel(H, GetActorLocation() + FVector(0, 0, 60), P->GetActorLocation() + FVector(0, 0, 50), ECC_Visibility, Q);
}
bool AGolaFoe::FireImmune() const {
	return Def.Name.Contains(TEXT("Salamandra")) || Def.Name.Contains(TEXT("Fuoco")) || Def.Name.Contains(TEXT("Surtr")) || Def.Name.Contains(TEXT("Brace")) || Def.Fam == EGolaFam::Drago || Def.Fam == EGolaFam::Demone || bBoss;
}

// ---------------------------------------------------------------- PERCEZIONE
void AGolaFoe::Sense(float Dt, AGolaCharacter* P) {
	if (Home.IsZero()) Home = GetActorLocation();
	// boss e mini-boss: la tana è loro, sanno sempre dove sei
	if (bBoss || bMini || bGuard || bPhantom) { if (bBoss && Aware != EGolaAware::Allerta) GolaSfx2D(this, TEXT("Boss"), 0.9f); Aware = EGolaAware::Allerta; LastKnown = P->GetActorLocation(); return; }
	// colpito: si sveglia subito (e se dormiva, il colpo vale doppio: colpo nel sonno)
	if (LastHP >= 0.f && HP < LastHP - 0.01f) {
		if (IdleMode == 2 && Aware == EGolaAware::Ignaro) { const float Extra = (LastHP - HP); HP -= Extra; if (AGolaGameMode* G = GM_(this)) G->Msg(FString::Printf(TEXT("Colpo nel sonno: %s non ti ha visto arrivare (danno doppio)."), *Def.Name)); if (HP <= 0) Hurt(0.1f, P); }
		Aware = EGolaAware::Allerta; Suspicion = 1.f; LastKnown = P->GetActorLocation(); LostT = 0.f; IdleMode = -1; Alert(P, true);
	}
	LastHP = HP;
	SenseT -= Dt; if (SenseT > 0.f) return; const float Step = 0.25f; SenseT = Step;
	const float D = FVector::Dist(P->GetActorLocation(), GetActorLocation());
	bSeen = CanSee(P);
	// qualcosa respira nel buio: un verso basso e lontano dai mostri che non hai ancora visto (ti dice che il piano è abitato)
	AmbVoiceT -= Step; if (AmbVoiceT <= 0.f) { AmbVoiceT = FMath::FRandRange(9.f, 20.f); if (Aware == EGolaAware::Ignaro && D < 1900.f && D > 300.f && IdleMode != 2) GolaSfx(this, Def.Name.Contains(TEXT("Goblin")) ? TEXT("Urlo_Goblin") : TEXT("Ruggito"), GetActorLocation(), 0.22f, Def.Name.Contains(TEXT("Goblin")) ? 0.8f : 0.5f, 0.15f); }
	const bool bSmell = Def.Fam == EGolaFam::Bestia && D < 480.f && IdleMode != 2;
	// un capo sveglio sveglia la banda
	if (Leader && IsValid(Leader) && !Leader->bDead && Leader->Aware == EGolaAware::Allerta && Aware != EGolaAware::Allerta) { Aware = EGolaAware::Allerta; LastKnown = Leader->LastKnown; IdleMode = -1; }
	if (bSeen || bSmell) {
		// più sei vicino (e illuminato dalla Selva di Brace) più in fretta ti riconosce
		float Rate = FMath::GetMappedRangeValueClamped(FVector2f(200.f, VisionRange()), FVector2f(4.f, 0.6f), D);
		if (AGolaGameMode* G = GM_(this)) if (G->InBrace(P->GetActorLocation())) Rate *= 1.8f;
		if (P->GetVelocity().Size2D() < 50.f) Rate *= 0.6f;   // fermo nell'ombra si nota meno
		Suspicion = FMath::Min(1.5f, Suspicion + Rate * Step * (bSmell && !bSeen ? 0.7f : 1.f));
		LastKnown = P->GetActorLocation();
		if (Suspicion >= 1.f) { if (Aware != EGolaAware::Allerta) { Aware = EGolaAware::Allerta; IdleMode = -1; Alert(P, !bAlertedOnce); bAlertedOnce = true; } LostT = 0.f; }
		else if (Aware == EGolaAware::Ignaro) { Aware = EGolaAware::Sospetto; SetActorRotation(FRotator(0, (LastKnown - GetActorLocation()).Rotation().Yaw, 0)); GolaSfx(this, TEXT("Ruggito"), GetActorLocation(), 0.25f, 0.55f); }
	} else {
		if (Aware == EGolaAware::Allerta) {
			LostT += Step;
			// combattimento ravvicinato: non ti perde di vista solo perché sei dietro di lui
			if (D < 350.f) LostT = 0.f;
			if (LostT > 1.6f + Def.Wits * 0.6f) { Aware = EGolaAware::Caccia; SearchT = 9.f + Def.Wits * 4.f + (Def.Fam == EGolaFam::NonMorto ? 10.f : 0.f); }
		} else if (Aware != EGolaAware::Caccia) { Suspicion = FMath::Max(0.f, Suspicion - 0.12f * Step); if (Suspicion <= 0.f && Aware == EGolaAware::Sospetto) Aware = EGolaAware::Ignaro; }
	}
}
void AGolaFoe::HearNoise(const FVector& Where, float Radius, bool bPlayer) {
	if (bDead || bBoss || bMini || bGuard) return;
	const float D = FVector::Dist(Where, GetActorLocation()); if (D > Radius * HearingMul()) return;
	if (Aware == EGolaAware::Allerta) return;
	LastKnown = Where; IdleMode = -1;
	// rumore forte e vicino: va a vedere subito (caccia); lontano/flebile: si insospettisce e si gira
	if (D < Radius * 0.5f * HearingMul()) { Aware = EGolaAware::Caccia; SearchT = 7.f + Def.Wits * 3.f; }
	else { Aware = EGolaAware::Sospetto; Suspicion = FMath::Max(Suspicion, 0.5f); SetActorRotation(FRotator(0, (Where - GetActorLocation()).Rotation().Yaw, 0)); }
}
void AGolaFoe::Alert(AGolaCharacter* P, bool bShout) {
	// il verso d'allarme: SENTI che ti ha visto (goblin urlano, bestie e draghi ruggiscono, il resto ringhia)
	if (bShout) { const bool bGob = Def.Name.Contains(TEXT("Goblin")); GolaSfx(this, bGob ? TEXT("Urlo_Goblin") : TEXT("Ruggito"), GetActorLocation(), bGob ? 0.8f : (Def.Scale > 1.4f ? 0.9f : 0.5f), bGob ? 1.f : (Def.Fam == EGolaFam::Bestia || Def.Fam == EGolaFam::Drago ? 1.f : 0.75f)); }
	// l'allarme corre: stesso clan, stessa specie, branco, chi segue lo stesso capo
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) {
		AGolaFoe* O = *It; if (O == this || O->bDead || O->Aware == EGolaAware::Allerta) continue;
		const bool bAlly = (!Def.Clan.IsEmpty() && O->Def.Clan == Def.Clan) || O->Def.Name == Def.Name || (Leader && O->Leader == Leader) || O->Leader == this;
		if (!bAlly) continue; const float D = FVector::Dist(O->GetActorLocation(), GetActorLocation());
		if (D < 1500.f) { O->Aware = EGolaAware::Caccia; O->LastKnown = P ? P->GetActorLocation() : LastKnown; O->SearchT = 10.f; O->IdleMode = -1; }
	}
	if (bShout) {   // lo stesso mostro non ripete il suo grido più di una volta ogni 25 s (nella partita "smette di vagare" tornava di continuo)
		static TMap<TWeakObjectPtr<AGolaFoe>, float> LastShout; const float Now = GetWorld()->GetTimeSeconds();
		if (const float* T = LastShout.Find(this)) if (Now - *T < 25.f) bShout = false;
		if (bShout) LastShout.Add(this, Now); }
	if (bShout) if (AGolaGameMode* G = GM_(this)) {
		static const TCHAR* Bestia[] = { TEXT("ringhia: ti ha fiutato."), TEXT("ulula: il branco sa dove sei.") };
		static const TCHAR* Morto[] = { TEXT("gira la testa con uno scricchiolio. Ti ha visto."), TEXT("batte le ossa: un richiamo per gli altri.") };
		static const TCHAR* Altro[] = { TEXT("«Eccolo! È qui!»"), TEXT("«Un Discensore! Svegliatevi!»"), TEXT("«Carne fresca dall'alto!»") };
		FString L;
		if (Def.Fam == EGolaFam::Bestia) L = Def.Name + TEXT(" ") + Bestia[FMath::RandRange(0, 1)];
		else if (Def.Fam == EGolaFam::NonMorto) L = Def.Name + TEXT(" ") + Morto[FMath::RandRange(0, 1)];
		else if (Def.Fam == EGolaFam::Errante) L = Def.Name + TEXT(" smette di vagare. Si volta verso di te.");
		else L = Altro[FMath::RandRange(0, 2)];
		G->Shout(this, L); if (Def.Rank > 0) PlayAnim(TEXT("Command"), false, 1.0f);
	}
}

// ---------------------------------------------------------------- VITA PROPRIA
void AGolaFoe::IdleLife(float Dt, AGolaCharacter* P) {
	AAIController* AI = Cast<AAIController>(GetController()); if (!AI) return;
	UCharacterMovementComponent* CM = GetCharacterMovement();
	if (Aware == EGolaAware::Sospetto) {   // si ferma, guarda verso il rumore, fa due passi per capire
		CM->MaxWalkSpeed = Def.Speed * 0.35f; IdleT -= Dt;
		if (IdleT <= 0.f) { IdleT = FMath::FRandRange(1.5f, 3.f); AI->MoveToLocation(FMath::Lerp(GetActorLocation(), LastKnown, 0.25f), 40.f); }
		return;
	}
	if (Aware == EGolaAware::Caccia) { SearchFor(Dt); return; }
	// IGNARO: ognuno vive la sua vita
	if (IdleMode < 0) {
		if (Leader && IsValid(Leader) && !Leader->bDead) IdleMode = 4;
		else if (Def.Rank > 0) IdleMode = 3;
		else if (Def.Fam == EGolaFam::Spirito) IdleMode = 5;
		else if (Def.Fam == EGolaFam::NonMorto) IdleMode = FMath::FRand() < 0.6f ? 1 : 0;
		else if (Def.Fam == EGolaFam::Errante) IdleMode = 0;
		else IdleMode = FMath::FRand() < 0.3f ? 2 : 0;
		IdleT = 0.f;
	}
	IdleT -= Dt; CM->MaxWalkSpeed = Def.Speed * (IdleMode == 3 ? 0.5f : 0.38f);
	switch (IdleMode) {
	case 0:   // vaga nei dintorni della sua tana; le bestie annusano il terreno
		if (IdleT <= 0.f) { IdleT = FMath::FRandRange(4.f, 9.f);
			if (FMath::FRand() < 0.35f) { AI->StopMovement(); PlayAnim(Def.Fam == EGolaFam::Bestia ? TEXT("Eat") : TEXT("Idle"), true, 2.5f); }
			else { const FVector G = Home + FVector(FMath::FRandRange(-500.f, 500.f), FMath::FRandRange(-500.f, 500.f), 0); AI->MoveToLocation(G, 60.f); } }
		break;
	case 1:   // sentinella: ferma, ogni tanto si gira a scrutare
		if (IdleT <= 0.f) { IdleT = FMath::FRandRange(3.f, 6.f); if (FVector::Dist(GetActorLocation(), Home) > 150.f) AI->MoveToLocation(Home, 40.f); else SetActorRotation(FRotator(0, GetActorRotation().Yaw + FMath::FRandRange(-120.f, 120.f), 0)); }
		break;
	case 2:   // dorme / siede (chi è umanoide si siede davvero): colpirlo ora fa il doppio
		if (IdleT <= 0.f) { IdleT = 6.f; AI->StopMovement(); PlayAnim(TEXT("Sit"), true, 6.5f); }
		break;
	case 3:   // pattuglia del capo tra le stanze del piano
		if (IdleT <= 0.f) { IdleT = FMath::FRandRange(10.f, 18.f); if (AGolaGameMode* G = GM_(this)) { IdleGoal = G->TileToWorld(G->RandomWalkable(), GetActorLocation().Z); AI->MoveToLocation(IdleGoal, 80.f); } if (FMath::FRand() < 0.3f) PlayAnim(TEXT("Command"), false, 1.f); }
		break;
	case 4:   // segue il capo in formazione larga
		if (IdleT <= 0.f && Leader && IsValid(Leader)) { IdleT = 1.2f; const FVector Spot = Leader->GetActorLocation() + FRotator(0, Leader->GetActorRotation().Yaw + 150.f + 60.f * (Slot % 3 - 1), 0).Vector() * (180.f + 70.f * (Slot / 3)); if (FVector::Dist(Spot, GetActorLocation()) > 120.f) AI->MoveToLocation(Spot, 50.f); }
		if (!Leader || !IsValid(Leader) || Leader->bDead) IdleMode = -1;
		break;
	case 5:   // gli spiriti fluttuano in cerchi lenti attorno al punto dove sono morti
		if (IdleT <= 0.f) { IdleT = 3.f; const float A = GetWorld()->GetTimeSeconds() * 0.3f + (GetTypeHash(this) % 100); AI->MoveToLocation(Home + FVector(FMath::Cos(A), FMath::Sin(A), 0) * 350.f, 40.f); }
		break;
	default: break;
	}
}
void AGolaFoe::SearchFor(float Dt) {
	AAIController* AI = Cast<AAIController>(GetController()); if (!AI) return;
	GetCharacterMovement()->MaxWalkSpeed = Def.Speed * 0.8f; SearchT -= Dt; IdleT -= Dt;
	// i gregari di un capo sveglio perlustrano a ventaglio (organizzati), gli altri vanno dritti all'ultimo punto
	FVector Center = LastKnown;
	if (Leader && IsValid(Leader) && !Leader->bDead && Leader->Def.Wits >= 1) Center = Leader->LastKnown + FRotator(0, 360.f * Slot / FMath::Max(1, SlotCount), 0).Vector() * 450.f;
	if (IdleT <= 0.f) {
		IdleT = FMath::FRandRange(2.f, 3.5f);
		const bool bAtSpot = FVector::Dist2D(GetActorLocation(), Center) < 200.f;
		const FVector G = bAtSpot ? Center + FVector(FMath::FRandRange(-600.f, 600.f), FMath::FRandRange(-600.f, 600.f), 0) : Center;
		AI->MoveToLocation(G, 60.f);
		if (bAtSpot && FMath::FRand() < 0.4f) if (AGolaGameMode* GG = GM_(this)) if (FMath::FRand() < 0.25f) GG->Shout(this, Def.Fam == EGolaFam::Bestia ? Def.Name + TEXT(" fiuta l'aria.") : TEXT("«Dov'è andato...?»"));
	}
	if (SearchT <= 0.f) { Aware = EGolaAware::Sospetto; Suspicion = 0.4f; IdleMode = -1; if (FMath::FRand() < 0.5f) Home = GetActorLocation(); }   // si arrende: ora questa è la sua zona
}
bool AGolaFoe::AvoidHazards(float Dt) {
	AGolaGameMode* G = GM_(this); if (!G || FireImmune()) return false;
	if (!G->InBrace(GetActorLocation())) { HazardT = 0.f; return false; }
	// è nella Selva di Brace: brucia e scappa verso il bordo più vicino (puoi attirarli dentro!)
	HazardT += Dt; HurtBy(nullptr, MaxHP * 0.04f * Dt);
	if (AAIController* AI = Cast<AAIController>(GetController())) {
		const FVector C = G->TileToWorld(G->BraceRoom.Min + (G->BraceRoom.Max - G->BraceRoom.Min) / 2, GetActorLocation().Z);
		AI->MoveToLocation(GetActorLocation() + (GetActorLocation() - C).GetSafeNormal2D() * 700.f, 50.f);
	}
	if (HazardT > 0.f && HazardT < Dt * 1.5f) G->Shout(this, Def.Name + TEXT(" prende fuoco tra gli alberi di brace!"));
	return HazardT < 2.5f;   // dopo un po' combatte comunque, in preda al panico
}

// ---------------------------------------------------------------- RUMORI DEL GIOCATORE
void AGolaGameMode::MakeNoise(const FVector& Where, float Radius, bool bPlayer) {
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) It->HearNoise(Where, Radius, bPlayer);
}
void AGolaGameMode::NoiseTick(float Dt, AGolaCharacter* P) {
	NoiseT -= Dt; if (NoiseT > 0.f) return; NoiseT = 0.35f;
	const float V = P->GetVelocity().Size2D(); float R = 0.f;
	if (V > 450.f) R = 750.f; else if (V > 60.f) R = 300.f;           // corsa / passo
	if (P->bRolling) R = FMath::Max(R, 520.f);
	if (P->bAttacking) R = FMath::Max(R, 1050.f);                      // acciaio contro acciaio
	if (PrevAmmo >= 0 && P->Ammo < PrevAmmo) R = FMath::Max(R, 2600.f); // uno sparo sveglia mezzo piano
	PrevAmmo = P->Ammo;
	if (P->bMounted && V > 60.f) R *= 1.6f;
	if (R > 0.f) MakeNoise(P->GetActorLocation(), R, true);
}

// ---------------------------------------------------------------- REGISTA: LA GOLA RESPIRA
void AGolaGameMode::DirectorTick(float Dt, AGolaCharacter* P) {
	if (CurrentFloor <= 0) { Tension = 0.f; DirPhase = 0; return; }
	if (PrevPlayerHP >= 0.f && P->HP < PrevPlayerHP) RecentDmg += PrevPlayerHP - P->HP; PrevPlayerHP = P->HP;
	RecentDmg = FMath::Max(0.f, RecentDmg - Dt * P->MaxHP * 0.04f);
	DarkT = FMath::Max(0.f, DarkT - Dt);
	DirT -= Dt; if (DirT > 0.f) return; DirT = 1.f;
	int32 Hunting = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && (It->Aware == EGolaAware::Allerta || It->Aware == EGolaAware::Caccia)) Hunting++;
	const float HpLost = 1.f - P->HP / FMath::Max(1.f, P->MaxHP);
	const float Target = FMath::Clamp(RecentDmg / FMath::Max(1.f, P->MaxHP) * 1.6f + Hunting * 0.1f + HpLost * 0.5f + P->Vuoto / 400.f, 0.f, 1.f);
	Tension = FMath::FInterpTo(Tension, Target, 1.f, 0.6f);
	switch (DirPhase) {
	case 0:   // QUIETE: il silenzio dura poco, laggiù
		CalmT += 1.f;
		if (Tension > 0.45f) { DirPhase = 1; CalmT = 0.f; }
		else if (CalmT > FMath::FRandRange(45.f, 75.f)) {
			// la Gola manda qualcuno a cercarti: i mostri ignari più vicini sentono "qualcosa" dove sei
			int32 Sent = 0;
			for (TActorIterator<AGolaFoe> It(GetWorld()); It && Sent < 3; ++It) if (!It->bDead && It->Aware == EGolaAware::Ignaro && !It->bBoss && FVector::Dist(It->GetActorLocation(), P->GetActorLocation()) < 4500.f) { It->Aware = EGolaAware::Caccia; It->LastKnown = P->GetActorLocation() + FVector(FMath::FRandRange(-500.f, 500.f), FMath::FRandRange(-500.f, 500.f), 0); It->SearchT = 20.f; It->IdleMode = -1; Sent++; }
			if (Sent == 0) SpawnMob(CurrentFloor, false);
			static const TCHAR* Omen[] = { TEXT("Qualcosa si è accorto di te. Passi, lontano, che si avvicinano."), TEXT("Le pareti trattengono il fiato. Poi, un richiamo."), TEXT("Senti grattare, dietro la pietra.") };
			Msg(Omen[FMath::RandRange(0, 2)]); CalmT = 0.f; DirPhase = 1;
		}
		break;
	case 1:   // CRESCITA
		if (Tension > 0.8f) { DirPhase = 2; Msg(TEXT("Il cuore ti batte nelle orecchie. La Gola ha fame.")); }
		else if (Tension < 0.2f) DirPhase = 0;
		break;
	case 2:   // PICCO: niente rinforzi; se stai crollando, i codardi esitano
		SpawnT = FMath::Max(SpawnT, 15.f);
		if (HpLost > 0.75f) for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->Def.bCraven && FMath::FRand() < 0.2f) It->bFleeing = true;
		if (Tension < 0.5f) { DirPhase = 3; CalmT = 0.f; }
		break;
	case 3:   // RESPIRO: 25 secondi senza nuovi arrivi, per leccarsi le ferite
		CalmT += 1.f; SpawnT = FMath::Max(SpawnT, 10.f);
		if (CalmT > 25.f) { DirPhase = 0; CalmT = 0.f; }
		break;
	default: DirPhase = 0;
	}
	BiomeEventT -= 1.f; if (BiomeEventT <= 0.f) { BiomeEventT = FMath::FRandRange(70.f, 140.f); if (DirPhase != 2) BiomeEvent(P); }
}
void AGolaGameMode::BiomeEvent(AGolaCharacter* P) {
	const int32 B = (CurrentFloor - 1) / 10; const FVector PL = P->GetActorLocation();
	switch (B) {
	case 0: Msg(TEXT("Le lapidi sussurrano il tuo nome. Ora tutti sanno che sei qui.")); MakeNoise(PL, 1800.f, false); SpawnVFX(TEXT("Cerchio_Runico"), PL - FVector(0, 0, 88), FRotator::ZeroRotator, 0.4f, 1.6f, 3.f, 40.f); break;
	case 1: Msg(TEXT("Dal soffitto piovono spore del Bosco Rovesciato. Respiri a fatica.")); P->Stamina = FMath::Max(0.f, P->Stamina - 40.f); break;
	case 2: Msg(TEXT("L'acqua del Lago sale di un palmo, poi si ritira. Qualcosa è stato svegliato.")); for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->Aware == EGolaAware::Ignaro && FMath::FRand() < 0.4f) It->HearNoise(PL, 99999.f, false); break;
	case 3: Msg(TEXT("Il criovulcano erutta ghiaccio. Il fuoco della Caldera è freddo come la tua sete.")); P->AddVuoto(2.f);
		for (int32 k = 0; k < 4; k++) SpawnVFX(TEXT("Spuntoni_Ghiaccio"), PL + FRotator(0.f, 90.f * k + 45.f, 0.f).Vector() * 450.f - FVector(0, 0, 90), FRotator(0.f, 30.f * k, 0.f), 0.1f, 1.f, 2.5f); break;
	case 4: Msg(TEXT("Il mare sopra la tua testa ondeggia. Per un attimo, cadi verso l'alto.")); P->LaunchCharacter(FVector(0, 0, 650.f), false, true); break;
	case 5: { Msg(TEXT("Le statue si sono mosse mentre non guardavi.")); for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bBoss && It->Aware != EGolaAware::Allerta && FMath::FRand() < 0.3f) { const FVector Off = FRotator(0, FMath::FRandRange(0.f, 360.f), 0).Vector() * 1200.f; It->SetActorLocation(PL + Off, false, nullptr, ETeleportType::TeleportPhysics); } } break;
	case 6: Msg(TEXT("Il Sole Nero si eclissa: per venti secondi i mostri sono ciechi quanto te.")); DarkT = 20.f; break;
	case 7: { Msg(TEXT("Il tempo si riavvolge di un respiro: le ferite di tutti si invertono.")); for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) It->HP = FMath::Clamp(It->MaxHP - It->HP, It->MaxHP * 0.2f, It->MaxHP); } break;
	case 8: Msg(TEXT("Il Ventre si contrae. Le pareti ti spingono verso il basso.")); P->LaunchCharacter(FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0).GetSafeNormal() * 1100.f, true, false); break;
	default: Msg(TEXT("La Bocca deglutisce. Un ricordo ti scivola via.")); P->AddVuoto(3.f); SpawnVFX(TEXT("Tentacoli"), PL + P->GetActorForwardVector() * 300.f - FVector(0, 0, 90), FRotator::ZeroRotator, 0.2f, 1.4f, 2.f, 30.f); break;
	}
}

// ---------------------------------------------------------------- PERICOLI AMBIENTALI
void AGolaGameMode::HazardTick(float Dt, AGolaCharacter* P) {
	if (CurrentFloor <= 0 || BraceRoom.Area() <= 0) return;
	BraceSayT -= Dt;
	if (InBrace(P->GetActorLocation())) {
		// la Selva di Brace scotta: non uccide da sola, ma ti consuma (e illumina: i mostri ti riconoscono prima)
		P->HP = FMath::Max(1.f, P->HP - P->MaxHP * 0.012f * Dt);
		if (BraceSayT <= 0.f) { BraceSayT = 20.f; P->Say(TEXT("Gli alberi di brace respirano fuoco. Attira qui chi non è fatto di fiamma.")); }
	}
}

// ---------------------------------------------------------------- VFX DEI POTERI
UMaterialInterface* GolaVfxAdditivo(const FString& NomeMat);   /* GolaVfx.cpp */
AActor* AGolaGameMode::SpawnVFX(const TCHAR* Name, const FVector& Loc, const FRotator& Rot, float S0, float S1, float Life, float SpinYaw, AActor* Follow) {
	static TMap<FString, TObjectPtr<UStaticMesh>> VxCache; UStaticMesh* M = nullptr; if (TObjectPtr<UStaticMesh>* VxC0 = VxCache.Find(Name)) M = *VxC0; else { M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/VFX/SM_VFX_%s.SM_VFX_%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet); if (M) M->AddToRoot(); VxCache.Add(Name, M); }   /* (29 nov) cache: ogni effetto rifaceva un caricamento sincrono (scatti) */ if (!M) return nullptr;
	AStaticMeshActor* A = GetWorld()->SpawnActor<AStaticMeshActor>(Loc, Rot); if (!A) return nullptr;
	A->SetMobility(EComponentMobility::Movable); UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetStaticMesh(M);
	if (FCString::Strstr(Name, TEXT("Sangue"))) { C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(1); }   // sangue: a colori anche nella Soglia grigia
	// gli effetti non devono MAI essere solidi: un anello che segue il giocatore e su cui lui "sta in piedi" lo trascinava in cielo (ascensore infinito)
	C->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCollisionResponseToAllChannels(ECR_Ignore);
	C->CanCharacterStepUpOn = ECB_No; C->SetGenerateOverlapEvents(false); C->SetCastShadow(false); A->SetActorEnableCollision(false); A->SetActorScale3D(FVector(S0));
	{ const FString VN(Name); const TCHAR* Snd = VN.Contains(TEXT("Fuoco_Freddo")) || VN.Contains(TEXT("Spuntoni")) ? TEXT("Fuoco_Freddo") : (VN.Contains(TEXT("Meteora")) || VN.Contains(TEXT("Onda_Urto")) || VN.Contains(TEXT("Colonna_Fuoco")) || VN.Contains(TEXT("Bocca_Vuoto"))) ? TEXT("Esplosione") : (VN.Contains(TEXT("Fulmine")) ? TEXT("Sparo") : (VN.Contains(TEXT("Cerchio")) || VN.Contains(TEXT("Anello")) || VN.Contains(TEXT("Sfera")) || VN.Contains(TEXT("Ali")) ? TEXT("Magia") : nullptr));
	  if (Snd) GolaSfx(this, Snd, Loc, 0.7f); }   // ogni potere ha il suo suono
	FGolaVfx V; V.A = A; V.Life = FMath::Max(0.05f, Life); V.S0 = S0; V.S1 = S1; V.SpinYaw = SpinYaw; V.Follow = Follow; if (Follow) V.Off = Loc - Follow->GetActorLocation();
{ const FString VxN(Name); for (int32 i = 0; i < C->GetNumMaterials(); i++) { UMaterialInterface* Om = C->GetMaterial(i); if (UMaterialInterface* Ad = GolaVfxAdditivo(Om ? Om->GetName() : VxN)) { UMaterialInstanceDynamic* AdM = Cast<UMaterialInstanceDynamic>(Ad); UMaterialInstanceDynamic* Mz = UMaterialInstanceDynamic::Create(AdM && AdM->Parent ? AdM->Parent.Get() : Ad, A); if (AdM && Mz) Mz->CopyParameterOverrides(AdM); C->SetMaterial(i, Mz); } } }   /* (28 nov) una MID non puo avere per padre un altra MID: il motore ripiegava sul grigio (mezzelune e onde grigie) */   /* istanza propria: VfxTick la sfuma */   /* (13 nov) effetti additivi: prima lastre bianche opache */
	Vfx.Add(V); A->SetLifeSpan(Life + 0.5f); return A;
}
void AGolaGameMode::VfxTick(float Dt) {
	for (int32 i = Vfx.Num() - 1; i >= 0; --i) {
		FGolaVfx& V = Vfx[i]; AActor* A = V.A.Get(); V.T += Dt;
		if (!A || V.T >= V.Life) { if (A) A->Destroy(); Vfx.RemoveAtSwap(i); continue; }
		const float k = V.T / V.Life; const float E = 1.f - FMath::Square(1.f - k);   // ease-out
		A->SetActorScale3D(FVector(FMath::Lerp(V.S0, V.S1, E)));
		if (AStaticMeshActor* VxSa = Cast<AStaticMeshActor>(A)) { UStaticMeshComponent* VxC = VxSa->GetStaticMeshComponent(); const float VxD = k < 0.15f ? k / 0.15f : 1.f - FMath::Square((k - 0.15f) / 0.85f);   /* (13 nov) entra e sfuma, niente lastre che spariscono di colpo */
			for (int32 VxI = 0; VxC && VxI < VxC->GetNumMaterials(); VxI++) if (UMaterialInstanceDynamic* VxM = Cast<UMaterialInstanceDynamic>(VxC->GetMaterial(VxI))) VxM->SetScalarParameterValue(TEXT("Dissolvenza"), FMath::Clamp(VxD, 0.f, 1.f)); }
		if (V.SpinYaw != 0.f) A->AddActorWorldRotation(FRotator(0.f, V.SpinYaw * Dt, 0.f));
		if (AActor* F = V.Follow.Get()) A->SetActorLocation(F->GetActorLocation() + V.Off);
	}
}

// ---------------------------------------------------------------- COMPORTAMENTI UNICI
bool AGolaFoe::UniqueTick(float Dt, AGolaCharacter* P) {
	if (bBoss || bMini) return false;
	AAIController* AI = Cast<AAIController>(GetController()); AGolaGameMode* G = GM_(this);
	UniqueCd = FMath::Max(0.f, UniqueCd - Dt);
	const FVector To = GetActorLocation() - P->GetActorLocation(); const float D = To.Size();
	const FString& N = Def.Name;
	// STATUE CHE RESPIRANO: si muovono solo quando non le guardi. Se le guardi, pietra. Se ti giri... sono più vicine.
	if (N.StartsWith(TEXT("Statua"))) {
		FVector Look = P->GetControlRotation().Vector(); Look.Z = 0; Look.Normalize();
		const bool bWatched = D < 2600.f && FVector::DotProduct(Look, To.GetSafeNormal2D()) > 0.55f && CanSee(P);
		if (bWatched) { if (AI) AI->StopMovement(); GetCharacterMovement()->StopMovementImmediately(); if (USkeletalMeshComponent* M = GetMesh()) M->bPauseAnims = true; bFrozenByGaze = true; return true; }
		if (bFrozenByGaze) { if (USkeletalMeshComponent* M = GetMesh()) M->bPauseAnims = false; bFrozenByGaze = false; }
		if (Aware == EGolaAware::Allerta) GetCharacterMovement()->MaxWalkSpeed = Def.Speed * 1.7f;   // quando non guardi, corrono
		return false;
	}
	// GRANCHI DI SOFFITTO e MEDUSE PENDULE: aspettano appesi al soffitto e ti cadono addosso quando passi sotto
	if (N.StartsWith(TEXT("Granchio")) || N.StartsWith(TEXT("Medusa"))) {
		if (Aware == EGolaAware::Ignaro && !bOnCeiling && UniqueCd <= 0.f) {
			bOnCeiling = true; GetCharacterMovement()->SetMovementMode(MOVE_Flying); SetActorLocation(GetActorLocation() + FVector(0, 0, 230.f), false, nullptr, ETeleportType::TeleportPhysics);
			SetActorRotation(FRotator(0, GetActorRotation().Yaw, 180.f));
		}
		if (bOnCeiling) {
			if (AI) AI->StopMovement();
			if (FVector::Dist2D(GetActorLocation(), P->GetActorLocation()) < 260.f || Aware == EGolaAware::Allerta) {
				bOnCeiling = false; UniqueCd = 20.f; SetActorRotation(FRotator(0, GetActorRotation().Yaw, 0)); GetCharacterMovement()->SetMovementMode(MOVE_Falling);
				Aware = EGolaAware::Allerta; Suspicion = 1.f; LastKnown = P->GetActorLocation(); AtkTimer = 0.4f;
				if (G) G->Msg(FString::Printf(TEXT("Qualcosa cade dal soffitto: %s!"), *N));
				if (FVector::Dist2D(GetActorLocation(), P->GetActorLocation()) < 200.f) { FGolaAttackDef A; A.Kind = EGolaAtk::Pesante; A.Damage = (Def.Attacks.Num() ? Def.Attacks[0].Damage : 10.f) * 1.5f; P->ReceiveHit(this, A, GetActorLocation()); }
				return false;
			}
			return true;
		}
		return false;
	}
	// OMBRA STACCATA: invisibile lontano; quando ti caccia, si sposta nella tua ombra (dietro di te)
	if (N.StartsWith(TEXT("Ombra"))) {
		SetActorHiddenInGame(D > 650.f && Aware != EGolaAware::Allerta);
		if (Aware == EGolaAware::Allerta && UniqueCd <= 0.f && D > 400.f) {
			UniqueCd = 9.f; const FVector Behind = P->GetActorLocation() - P->GetActorForwardVector() * 180.f;
			SetActorLocation(FVector(Behind.X, Behind.Y, GetActorLocation().Z), true, nullptr, ETeleportType::TeleportPhysics);
			if (G) G->Shout(this, TEXT("La tua ombra non è più sotto i tuoi piedi."));
		}
		return false;
	}
	// FALENA NERA: attratta dalla luce. Vola verso la Selva di Brace e ronza attorno ai fuochi; ti segue se brilli.
	if (N.StartsWith(TEXT("Falena")) && Aware != EGolaAware::Allerta && G && G->BraceRoom.Area() > 0) {
		if (AI && UniqueCd <= 0.f) { UniqueCd = 3.f; const FVector C = G->TileToWorld(G->BraceRoom.Min + (G->BraceRoom.Max - G->BraceRoom.Min) / 2, GetActorLocation().Z); AI->MoveToLocation(C + FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f).Vector() * 300.f, 50.f); }
		if (G->InBrace(P->GetActorLocation()) && D < 1200.f) { Aware = EGolaAware::Allerta; LastKnown = P->GetActorLocation(); }
		return Aware != EGolaAware::Allerta;
	}
	// VECCHIO BAMBINO: non combatte. Scappa piangendo, e il pianto chiama tutti i mostri del piano verso di lui.
	if (N.StartsWith(TEXT("Vecchio Bambino"))) {
		if (Aware == EGolaAware::Allerta || Aware == EGolaAware::Caccia) {
			if (AI && D < 900.f) AI->MoveToLocation(GetActorLocation() + To.GetSafeNormal2D() * 700.f, 50.f);
			if (UniqueCd <= 0.f && G) { UniqueCd = 6.f; G->MakeNoise(GetActorLocation(), 2400.f, false); G->Shout(this, TEXT("Il Vecchio Bambino piange: «Nonno! NONNO!» Qualcosa risponde, nel buio.")); PlayAnim(TEXT("Hurt"), false, 0.8f); }
			return true;
		}
		return false;
	}
	// CLESSIDRA VIVENTE: la prima volta che scende sotto metà vita, gira su se stessa e il tempo torna indietro (vita piena, torna dov'era)
	if (N.StartsWith(TEXT("Clessidra")) && !bRewound && HP < MaxHP * 0.5f && HP > 0.f) {
		bRewound = true; HP = MaxHP; SetActorLocation(Home.IsZero() ? GetActorLocation() : Home + FVector(0, 0, 50), false, nullptr, ETeleportType::TeleportPhysics);
		PlayAnim(TEXT("Attack2"), false, 1.f); if (G) { G->Msg(TEXT("La Clessidra Vivente si capovolge: le sue ferite non sono mai successe.")); G->SpawnVFX(TEXT("Cerchio_Runico"), GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.3f, 1.2f, 1.2f, -180.f); }
		return true;
	}
	// ECO SOLIDO: restituisce parte di ogni colpo che riceve (l'eco del tuo stesso colpo)
	if (N.StartsWith(TEXT("Eco"))) {
		if (EchoHP >= 0.f && HP < EchoHP - 0.5f && D < 600.f) { FGolaAttackDef A; A.Kind = EGolaAtk::Imparabile; A.Damage = (EchoHP - HP) * 0.3f; P->ReceiveHit(this, A, GetActorLocation()); if (G && UniqueCd <= 0.f) { UniqueCd = 5.f; G->Shout(this, TEXT("Il tuo colpo ti torna indietro, un attimo dopo.")); } }
		EchoHP = HP; return false;
	}
	// IL TUO RIFLESSO: se pari, para anche lui (metà del danno torna indietro nella sua vita)
	if (N.StartsWith(TEXT("Il Tuo Riflesso"))) {
		if (EchoHP >= 0.f && HP < EchoHP && P->bBlocking) HP = FMath::Min(MaxHP, HP + (EchoHP - HP) * 0.5f);
		EchoHP = HP; return false;
	}
	return false;
}

// ---------------------------------------------------------------- FOLLA DI SOGLIA
static FVector CitizenSpot(float Hour) {
	// di giorno: piazza, mercato, pozzo; di sera: attorno al fuoco del bivacco
	if (Hour > 19.f || Hour < 7.f) return FVector(FMath::FRandRange(-450.f, 450.f), -400.f + FMath::FRandRange(-450.f, 450.f), 0.f);
	switch (FMath::RandRange(0, 3)) {
		case 0: return FVector(FMath::FRandRange(-400.f, 900.f), -1150.f + FMath::FRandRange(-200.f, 200.f), 0.f);   // bancarelle
		case 1: return FVector(-500.f + FMath::FRandRange(-250.f, 250.f), -500.f + FMath::FRandRange(-250.f, 250.f), 0.f); // pozzo
		default: return FVector(FMath::FRandRange(-900.f, 900.f), FMath::FRandRange(-1300.f, 400.f), 0.f);
	}
}
void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);
void AGolaGameMode::BuildCitizens() {
	Citizens.Empty();
	const bool bNight = World.Hour > 21.5f || World.Hour < 6.f;
	const int32 N = FMath::Max(2, (bNight ? 4 : 12) - World.ErrantiInCitta / 2);   // più Erranti in città, meno gente per strada
	for (int32 i = 0; i < N; i++) {
		const FString As = FString::Printf(TEXT("Cittadino_%d"), 1 + i % 6);
		USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), *As, *As, *As)); if (!SK) return;
		const FVector L = CitizenSpot(World.Hour);
		ASkeletalMeshActor* A = GetWorld()->SpawnActor<ASkeletalMeshActor>(L, FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f)); if (!A) continue; A->GetSkeletalMeshComponent()->SetCanEverAffectNavigation(false);
		A->GetSkeletalMeshComponent()->SetSkeletalMesh(SK); A->GetSkeletalMeshComponent()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		A->GetSkeletalMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); A->SetActorScale3D(FVector(FMath::FRandRange(0.93f, 1.06f))); GolaGroundRig(A, 0.f);
		FloorActors.Add(A); FGolaCitizen C; C.A = A; C.Asset = As; C.Goal = CitizenSpot(World.Hour); C.WaitT = FMath::FRandRange(0.f, 6.f); Citizens.Add(C); CitizenPlay(Citizens.Last(), TEXT("Idle"));
	}
}
void AGolaGameMode::CitizenPlay(FGolaCitizen& C, const TCHAR* Act) {
	if (C.Anim == Act) return; ASkeletalMeshActor* SA = Cast<ASkeletalMeshActor>(C.A.Get()); if (!SA) return;
	if (UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_%s.A_%s_%s"), *C.Asset, *C.Asset, Act, *C.Asset, Act))) { SA->GetSkeletalMeshComponent()->PlayAnimation(S, true); C.Anim = Act; }
}
void AGolaGameMode::CitizensTick(float Dt, AGolaCharacter* P) {
	CrowdMsgT -= Dt; const FVector PL = P->GetActorLocation();
	const bool bDanger = World.Wanted >= 2 || (P->bAttacking && World.Wanted >= 1);
	for (FGolaCitizen& C : Citizens) {
		AActor* A = C.A.Get(); if (!A) continue; C.GreetCd = FMath::Max(0.f, C.GreetCd - Dt);
		const FVector Loc = A->GetActorLocation(); const FVector FromP = Loc - PL; const float DP = FromP.Size2D();
		// paura: se sei ricercato o colpisci qualcuno, la gente scappa urlando
		if ((bDanger && DP < 900.f) || (P->bAttacking && DP < 350.f)) {
			if (!C.bFleeing && CrowdMsgT <= 0.f) { CrowdMsgT = 15.f; Msg(TEXT("La gente di Soglia scappa urlando. Qualcuno corre a chiamare la Vigilanza.")); }
			C.bFleeing = true; C.Goal = Loc + FromP.GetSafeNormal2D() * 900.f; C.Goal.X = FMath::Clamp(C.Goal.X, -2600.f, 2600.f); C.Goal.Y = FMath::Clamp(C.Goal.Y, -2600.f, 2600.f); C.WaitT = 0.f;
		} else if (C.bFleeing && DP > 1500.f) { C.bFleeing = false; C.WaitT = FMath::FRandRange(3.f, 6.f); }
		// grigiore alto: ti girano alla larga
		if (!C.bFleeing && P->Lacer > 60.f && DP < 320.f) { C.Goal = Loc + FromP.GetSafeNormal2D() * 400.f; C.WaitT = 0.f; }
		if (C.WaitT > 0.f) {
			C.WaitT -= Dt;
			// due cittadini fermi vicini chiacchierano
			bool bTalk = false; for (const FGolaCitizen& O : Citizens) if (&O != &C && O.A.IsValid() && O.WaitT > 0.f && FVector::Dist2D(O.A->GetActorLocation(), Loc) < 220.f) { bTalk = true; break; }
			CitizenPlay(C, bTalk ? TEXT("Talk") : TEXT("Idle"));
			// saluto al Discensore che passa (se non sei un pericolo)
			if (DP < 260.f && C.GreetCd <= 0.f && CrowdMsgT <= 0.f && World.Wanted == 0 && FMath::FRand() < 0.02f) {
				static const TCHAR* Hi[] = { TEXT("«Discensore. Torna vivo, stavolta.»"), TEXT("«Hai visto mio fratello, laggiù? Aveva una sciarpa rossa.»"), TEXT("«Il Concilio dice che la Gola è solo una miniera. Tu ci credi?»"), TEXT("«Non guardarmi così. Ho ancora tutti i miei ricordi.»") };
				Msg(P->Lacer > 60.f ? FString(TEXT("Un cittadino si fa il segno del sole e abbassa lo sguardo.")) : FString(Hi[FMath::RandRange(0, 3)])); C.GreetCd = 60.f; CrowdMsgT = 12.f;
				A->SetActorRotation(FRotator(0.f, (-FromP).Rotation().Yaw - 90.f, 0.f));
			}
			if (C.WaitT <= 0.f) C.Goal = CitizenSpot(World.Hour);
			continue;
		}
		// cammina verso la meta
		const FVector To = FVector(C.Goal.X - Loc.X, C.Goal.Y - Loc.Y, 0.f); const float Dist = To.Size();
		if (Dist < 30.f) { C.WaitT = C.bFleeing ? 1.f : FMath::FRandRange(4.f, 12.f); continue; }
		const float Speed = C.bFleeing ? 380.f : 120.f; const FVector Step = To / Dist * FMath::Min(Dist, Speed * Dt);
		A->SetActorLocation(FVector(Loc.X + Step.X, Loc.Y + Step.Y, Loc.Z));
		A->SetActorRotation(FMath::RInterpTo(A->GetActorRotation(), FRotator(0.f, To.Rotation().Yaw - 90.f, 0.f), Dt, 6.f));
		CitizenPlay(C, C.bFleeing ? TEXT("Run") : TEXT("Walk"));
	}
}

// ---------------------------------------------------------------- FASI DEI BOSS
void AGolaFoe::BossPhaseTick(AGolaCharacter* P) {
	const float Pct = HP / FMath::Max(1.f, MaxHP); const int32 Want = Pct < 0.34f ? 2 : Pct < 0.67f ? 1 : 0;
	if (Want <= BossPhase) return; BossPhase = Want; AGolaGameMode* G = GM_(this); if (!G) return;
	if (bBoss && G->CurrentFloor % 10 == 0) ArenaEvent(Want);   // la tana reagisce alla fase (schema fisso per blocco: uguale per tutti)
	const FString& N = BossName.IsEmpty() ? Def.Name : BossName;
	// battute per fase: ogni padrone della Gola cambia voce quando è ferito
	struct FL { const TCHAR* Key; const TCHAR* L1; const TCHAR* L2; };
	static const FL Lines[] = {
		{ TEXT("Gashadokuro"), TEXT("Le ossa dei morti di fame si staccano dalle pareti e lo raggiungono."), TEXT("Il gigante d'ossa si smonta e si ricompone, più alto.") },
		{ TEXT("Chimera"), TEXT("La testa di capra comincia a recitare una preghiera al contrario."), TEXT("I tre cuori battono insieme: la Chimera non sente più dolore.") },
		{ TEXT("Surtr"), TEXT("La spada nera si allunga di un metro di fiamma."), TEXT("Surtr pianta la spada a terra: il soffitto brucia.") },
		{ TEXT("Kraken"), TEXT("Altre braccia emergono dal mare sopra di te."), TEXT("Il Kraken apre l'occhio. È dorato. Ti vede.") },
		{ TEXT("Hafgufa"), TEXT("Il profumo si fa più dolce. Le gambe vogliono andare verso la bocca."), TEXT("L'isola si capovolge: era un dorso.") },
		{ TEXT("Camazotz"), TEXT("Le torce si spengono una alla volta."), TEXT("Camazotz smette di volare. Cammina. È peggio.") },
		{ TEXT("Bakunawa"), TEXT("La luna nella sua gola si incrina."), TEXT("Bakunawa stringe la luna. La luce rubata pulsa sotto le squame.") },
		{ TEXT("Cronomante"), TEXT("«Ho visto questo momento mille volte. Muori sempre qui.»"), TEXT("«...Non in questa. Perché non in questa?»") },
		{ TEXT("Ouroboros"), TEXT("Il serpente si morde la coda: le sue ferite ricominciano."), TEXT("L'anello si spezza. Il tempo scorre in avanti, e fa male.") },
		{ TEXT("Lingua"), TEXT("La Lingua ha sentito il tuo sapore. Lo vuole ancora."), TEXT("La Gola intera deglutisce attorno a te.") },
		{ TEXT("Prima Gola"), TEXT("«Anch'io ero un Discensore.»"), TEXT("«Resta. Saremo la Seconda Gola.»") },
		{ TEXT("Patto"), TEXT("I volti nella corteccia aprono gli occhi. Sono i tuoi antenati."), TEXT("Il cuore d'oro del Patto batte allo stesso ritmo del tuo.") },
		{ TEXT("Falag"), TEXT("Il serpente-sotto-il-mondo stringe le spire: le pareti si avvicinano."), TEXT("Falag inghiotte la stanza. Sei dentro.") },
	};
	FString L = BossPhase == 1 ? FString::Printf(TEXT("%s è ferito, e si fa più furbo."), *N) : FString::Printf(TEXT("%s è allo stremo: ora combatte senza paura."), *N);
	for (const FL& X : Lines) if (N.Contains(X.Key)) { L = BossPhase == 1 ? X.L1 : X.L2; break; }
	G->Msg(L); PlayAnim(TEXT("Command"), false, 1.2f);
	G->SpawnVFX(BossPhase == 1 ? TEXT("Onda_Urto") : TEXT("Colonna_Fuoco"), GetActorLocation() - FVector(0, 0, 90), FRotator::ZeroRotator, 0.4f, BossPhase == 1 ? 3.5f : 1.6f, 1.2f, 60.f);
	if (BossPhase == 1) {
		// fase 2: chiama rinforzi dal suo piano e diventa più veloce
		for (int32 i = 0; i < (bMini ? 1 : 3); i++) G->SpawnMob(Floor, true);
		Def.Speed *= 1.15f; GetCharacterMovement()->MaxWalkSpeed = Def.Speed;
	} else {
		// fase 3: disperazione — colpi più forti e più frequenti, niente più ritirate
		for (FGolaAttackDef& A : Def.Attacks) { A.Damage *= 1.2f; A.Cooldown *= 0.7f; A.Windup *= 0.85f; }
		bFleeing = false; Def.bCraven = false;
		if (AuraLight) { AuraLight->SetVisibility(true); AuraLight->SetLightColor(FLinearColor(1.f, 0.1f, 0.05f)); AuraLight->SetAttenuationRadius(1200.f); }
	}
}

// ---------------------------------------------------------------- FAUNA DEL DUNGEON
void AGolaGameMode::BuildFauna(int32 F) {
	Critters.Empty(); ColoniesAlarmed.Empty();
	auto Mesh = [](const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Meshes/SM_Fauna_%s.SM_Fauna_%s"), N, N)); };
	auto Add = [&](UStaticMesh* M, const FVector& L, int32 Kind, int32 Colony, float Scale) {
		if (!M) return; AActor* A = Prop(M, L, FVector(Scale), FLinearColor(1, 1, 1, 0), false); if (!A) return;
		FGolaCritter C; C.A = A; C.Home = L; C.Kind = Kind; C.Colony = Colony; C.Phase = FMath::FRandRange(0.f, 6.28f); Critters.Add(C);
		if (Kind == 0) A->SetActorRotation(FRotator(0.f, FMath::FRandRange(0.f, 360.f), 180.f));   // appesi a testa in giù
	};
	// pipistrelli: 2-4 colonie appese al soffitto (non nel Sole Nero, troppa luce; non nella Bocca, lì non vive niente)
	const int32 Biome = (F - 1) / 10;
	if (Biome != 6 && Biome != 9) if (UStaticMesh* Bat = Mesh(TEXT("Pipistrello"))) {
		const int32 NC = FMath::RandRange(2, 4);
		for (int32 c = 0; c < NC; c++) { const FVector R = TileToWorld(RandomWalkable(), 340.f); const int32 N = FMath::RandRange(6, 11);
			for (int32 i = 0; i < N; i++) Add(Bat, R + FVector(FMath::FRandRange(-120.f, 120.f), FMath::FRandRange(-120.f, 120.f), FMath::FRandRange(-10.f, 10.f)), 0, c, 1.f); }
	}
	// lucciole nel Bosco Rovesciato e sul Lago
	if (Biome == 1 || Biome == 2) if (UStaticMesh* Ff = Mesh(TEXT("Lucciola")))
		for (int32 i = 0; i < 40; i++) Add(Ff, TileToWorld(RandomWalkable(), FMath::FRandRange(60.f, 260.f)), 1, 0, 1.f);
	// striscianti per bioma: scarabei nelle cripte e fra le statue, granchietti su lago e mare, vermi nel Ventre (Colony 1 = verme che si contrae)
	{ const TCHAR* CN = nullptr; int32 NC = 0, Col = 0;
	  switch (Biome) { case 0: case 5: CN = TEXT("Scarabeo"); NC = 22; break; case 2: CN = TEXT("Granchietto"); NC = 14; break; case 4: CN = TEXT("Granchietto"); NC = 24; break; case 8: CN = TEXT("Verme"); NC = 30; Col = 1; break; default: break; }
	  if (CN) if (UStaticMesh* Cr = Mesh(CN)) for (int32 i = 0; i < NC; i++) Add(Cr, TileToWorld(RandomWalkable(), 2.f), 3, Col, FMath::FRandRange(0.8f, 1.3f)); }
	// falene nel Bosco e nella Caldera, farfalle d'ottone (meccaniche) nei piani del Tempo
	{ const TCHAR* MN = (Biome == 1 || Biome == 3) ? TEXT("Falena") : Biome == 7 ? TEXT("Farfalla_Ottone") : nullptr;
	  if (MN) if (UStaticMesh* Mo = Mesh(MN)) for (int32 i = 0; i < 18; i++) Add(Mo, TileToWorld(RandomWalkable(), FMath::FRandRange(80.f, 240.f)), 4, 0, 1.f); }
	// braci che salgono nella Selva di Brace
	if (BraceRoom.Area() > 0) if (UStaticMesh* Em = Mesh(TEXT("Brace")))
		for (int32 i = 0; i < 30; i++) Add(Em, TileToWorld(FIntPoint(FMath::RandRange(BraceRoom.Min.X, BraceRoom.Max.X - 1), FMath::RandRange(BraceRoom.Min.Y, BraceRoom.Max.Y - 1)), FMath::FRandRange(0.f, 300.f)), 2, 0, 1.f);
}
void AGolaGameMode::FaunaTick(float Dt, AGolaCharacter* P) {
	const FVector PL = P->GetActorLocation(); const float T = GetWorld()->GetTimeSeconds();
	const bool bLoud = P->bAttacking || P->GetVelocity().Size2D() > 450.f;
	for (FGolaCritter& C : Critters) {
		AActor* A = C.A.Get(); if (!A) continue; const FVector L = A->GetActorLocation();
		switch (C.Kind) {
		case 0: {   // PIPISTRELLO
			const float D = FVector::Dist(PL, C.Home);
			if (C.ScareT == 0.f && (D < 380.f || (bLoud && D < 750.f))) {   // (negativo = appena tornati al posatoio, non si rispaventano subito)
				// l'intera colonia si alza in volo
				for (FGolaCritter& O : Critters) if (O.Kind == 0 && O.Colony == C.Colony) { O.ScareT = FMath::FRandRange(5.f, 8.f); O.Vel = (FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-0.6f, 0.2f)) + (C.Home - PL).GetSafeNormal() * 0.8f).GetSafeNormal() * 520.f; }
				if (!ColoniesAlarmed.Contains(C.Colony)) {   // lo stormo tradisce la tua posizione
					ColoniesAlarmed.Add(C.Colony); MakeNoise(C.Home, 1500.f, false);
					Msg(TEXT("Uno stormo di pipistrelli si alza strillando. Qualcosa, laggiù, ora sa dove sei."));
				}
			}
			if (C.ScareT > 0.f) {
				C.ScareT -= Dt;
				// volo erratico: sterzate, evita il giocatore, resta sotto il soffitto, poi torna al posatoio
				const FVector Jit(FMath::Sin(T * 7.f + C.Phase), FMath::Cos(T * 6.1f + C.Phase * 1.3f), FMath::Sin(T * 5.3f + C.Phase * 0.7f) * 0.5f);
				FVector Want = C.ScareT < 2.f ? (C.Home - L).GetSafeNormal() * 420.f : C.Vel + Jit * 300.f;
				if (FVector::Dist(L, PL) < 250.f) Want += (L - PL).GetSafeNormal() * 400.f;
				C.Vel = FMath::VInterpTo(C.Vel, Want, Dt, 3.f);
				FVector NL = L + C.Vel * Dt; NL.Z = FMath::Clamp(NL.Z, 120.f, 350.f);
				A->SetActorLocation(NL); A->SetActorRotation(FRotator(0.f, C.Vel.Rotation().Yaw - 90.f, 0.f));
				A->SetActorScale3D(FVector(0.35f + 0.65f * FMath::Abs(FMath::Sin(T * 14.f + C.Phase)), 1.f, 1.f));   // battito d'ali
				if (C.ScareT <= 0.f) { A->SetActorLocation(C.Home); A->SetActorRotation(FRotator(0.f, FMath::FRandRange(0.f, 360.f), 180.f)); A->SetActorScale3D(FVector(1.f)); C.ScareT = -6.f; }
			} else if (C.ScareT < 0.f) { C.ScareT = FMath::Min(0.f, C.ScareT + Dt); if (C.ScareT >= 0.f && FVector::Dist(PL, C.Home) > 900.f) ColoniesAlarmed.Remove(C.Colony); }
			break; }
		case 1: {   // LUCCIOLA: deriva lenta, si scosta da te, pulsa
			FVector Off(FMath::Sin(T * 0.7f + C.Phase) * 80.f, FMath::Cos(T * 0.5f + C.Phase * 1.7f) * 80.f, FMath::Sin(T * 1.1f + C.Phase) * 30.f);
			if (FVector::Dist2D(PL, C.Home) < 200.f) C.Home += (C.Home - PL).GetSafeNormal2D() * 60.f * Dt;
			A->SetActorLocation(C.Home + Off); A->SetActorScale3D(FVector(0.6f + 0.6f * FMath::Max(0.f, FMath::Sin(T * 2.5f + C.Phase))));
			break; }
		case 2: {   // BRACE: sale ondeggiando, si spegne in alto e rinasce a terra
			FVector NL = L + FVector(FMath::Sin(T * 2.f + C.Phase) * 20.f * Dt, FMath::Cos(T * 1.7f + C.Phase) * 20.f * Dt, 60.f * Dt);
			if (NL.Z > 380.f) NL = FVector(C.Home.X + FMath::FRandRange(-100.f, 100.f), C.Home.Y + FMath::FRandRange(-100.f, 100.f), 10.f);
			A->SetActorLocation(NL); A->SetActorScale3D(FVector(FMath::Clamp(1.2f - NL.Z / 400.f, 0.15f, 1.2f)));
			break; }
		case 3: {   // STRISCIANTI (scarabei, granchietti, vermi): girano attorno alla tana, scappano quando ti avvicini, si rifanno una tana altrove
			const float DP = FVector::Dist2D(PL, L);
			C.ScareT -= Dt;
			if (DP < 320.f) { C.Vel = (L - PL).GetSafeNormal2D() * 260.f; C.ScareT = 0.6f; }   // fuga
			else if (C.ScareT <= 0.f) {   // nuova direzione: piccoli scatti e pause
				C.ScareT = FMath::FRandRange(0.6f, 2.2f);
				const FVector ToHome = C.Home - L;
				C.Vel = FMath::FRand() < 0.35f ? FVector::ZeroVector : (FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0.f).GetSafeNormal() * 45.f + (ToHome.Size2D() > 160.f ? ToHome.GetSafeNormal2D() * 40.f : FVector::ZeroVector));
			}
			FVector NL = L + C.Vel * Dt; NL.Z = C.Home.Z;
			if (FVector::Dist2D(NL, C.Home) > 700.f) C.Home = NL;          // scappato lontano: questa è la nuova tana
			A->SetActorLocation(NL);
			if (!C.Vel.IsNearlyZero()) A->SetActorRotation(FRotator(0.f, C.Vel.Rotation().Yaw - 90.f, 0.f));
			if (C.Colony == 1) A->SetActorScale3D(FVector(1.f + 0.12f * FMath::Sin(T * 9.f + C.Phase), 1.f, 1.f));   // il verme si contrae
			break; }
		case 4: {   // FALENE e farfalle d'ottone: svolazzano a otto attorno a un punto, attirate dalla tua luce
			if (FVector::Dist(PL, C.Home) < 550.f) C.Home = FMath::VInterpTo(C.Home, PL + FVector(0, 0, 90.f), Dt, 0.35f);
			const FVector Off(FMath::Sin(T * 1.3f + C.Phase) * 110.f, FMath::Sin(T * 2.6f + C.Phase) * 60.f, FMath::Sin(T * 1.9f + C.Phase * 1.4f) * 35.f);
			FVector NL = C.Home + Off; if (FVector::Dist(NL, PL + FVector(0, 0, 90.f)) < 70.f) NL += (NL - PL).GetSafeNormal() * 70.f;
			const FVector V = NL - L; A->SetActorLocation(NL);
			if (!V.IsNearlyZero()) A->SetActorRotation(FRotator(0.f, V.Rotation().Yaw - 90.f, 0.f));
			A->SetActorScale3D(FVector(0.25f + 0.75f * FMath::Abs(FMath::Sin(T * 18.f + C.Phase)), 1.f, 1.f));   // battito d'ali
			break; }
		default: break;
		}
	}
}

// ---------------------------------------------------------------- TRAPPOLE
void AGolaGameMode::BuildTraps(int32 F, const TArray<FIntRect>& Rooms) {
	Traps.Empty();
	auto Env = [](const TCHAR* N) { return GolaEnvMesh(N); };
	UStaticMesh* Pl = Env(TEXT("Trappola_Piastra")); UStaticMesh* Sp = Env(TEXT("Trappola_Punte")); UStaticMesh* Bl = Env(TEXT("Lama_Pendolo"));
	if (!Pl || !Sp) return;
	// i corridoi: caselle percorribili fuori da ogni stanza
	TArray<FIntPoint> Corr;
	for (int32 y = 1; y < MapN - 1; y++) for (int32 x = 1; x < MapN - 1; x++) { const FIntPoint T(x, y); if (!Walk(T)) continue; bool bRoom = false; for (const FIntRect& R : Rooms) if (R.Contains(T)) { bRoom = true; break; } if (!bRoom && FVector::Dist2D(TileToWorld(T), TileToWorld(StairsUp)) > 900.f) Corr.Add(T); }
	if (Corr.Num() == 0) return;
	const int32 N = FMath::Min(Corr.Num() / 6, 3 + F / 12);
	for (int32 i = 0; i < N; i++) {
		const FIntPoint T = Corr[FMath::RandRange(0, Corr.Num() - 1)]; const FVector L = TileToWorld(T, 0.f);
		FGolaTrap Tr; Tr.Loc = L; Tr.Phase = FMath::FRandRange(0.f, 6.28f);
		// pendolo se il corridoio corre in una direzione chiara e c'è la mesh, altrimenti piastra con punte
		const bool bEW = Walk(T + FIntPoint(1, 0)) && Walk(T - FIntPoint(1, 0)); const bool bNS = Walk(T + FIntPoint(0, 1)) && Walk(T - FIntPoint(0, 1));
		if (Bl && (bEW != bNS) && FMath::FRand() < 0.4f) { Tr.Kind = 1; Tr.Yaw = bEW ? 90.f : 0.f; Tr.Blade = Prop(Bl, L + FVector(0, 0, 370.f), FVector(1.f), FLinearColor(1, 1, 1, 0), false); }
		else { Tr.Kind = 0; Tr.Plate = Prop(Pl, L, FVector(1.f), FLinearColor(1, 1, 1, 0), false); Tr.Blade = Prop(Sp, L - FVector(0, 0, 80.f), FVector(1.f), FLinearColor(1, 1, 1, 0), false); }
		Traps.Add(Tr);
	}
}
void AGolaGameMode::TrapTick(float Dt, AGolaCharacter* P) {
	const FVector PL = P->GetActorLocation();
	for (FGolaTrap& Tr : Traps) {
		AActor* B = Tr.Blade.Get(); if (!B) continue; Tr.Cd = FMath::Max(0.f, Tr.Cd - Dt);
		if (Tr.Kind == 1) {   // LAMA A PENDOLO: oscilla sempre, colpisce chi passa sotto nel momento sbagliato
			Tr.T += Dt; const float Ang = 55.f * FMath::Sin(Tr.T * 1.8f + Tr.Phase);
			B->SetActorRotation(FRotator(0.f, Tr.Yaw, Ang));
			const FVector Tip = Tr.Loc + FVector(0, 0, 370.f) + FRotator(0.f, Tr.Yaw, Ang).RotateVector(FVector(0, 0, -300.f));
			if (FVector::Dist(Tip, PL) < 110.f && Tr.Cd <= 0.f) { FGolaAttackDef A; A.Kind = EGolaAtk::Imparabile; A.Damage = 18.f + CurrentFloor * 0.8f; if (P->ReceiveHit(nullptr, A, Tip)) { Tr.Cd = 1.f; Msg(TEXT("La lama a pendolo ti apre la carne.")); } }
			for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bBoss && !It->bMini && It->Def.Wits < 2 && FVector::Dist(Tip, It->GetActorLocation()) < 110.f) It->HurtBy(nullptr, It->MaxHP * 0.25f * Dt * 4.f);
			continue;
		}
		// PIASTRA: si arma quando ci passa sopra qualcuno, le punte salgono dopo mezzo secondo
		const bool bPlayerOn = FVector::Dist2D(PL, Tr.Loc) < 120.f && PL.Z < 200.f;
		AGolaFoe* Victim = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->Def.Wits < 2 && !It->bBoss && FVector::Dist2D(It->GetActorLocation(), Tr.Loc) < 120.f) { Victim = *It; break; }
		if (Tr.T <= 0.f && Tr.Cd <= 0.f && (bPlayerOn || Victim)) Tr.T = 0.01f;   // click
		if (Tr.T > 0.f) {
			Tr.T += Dt; const float Up = FMath::Clamp((Tr.T - 0.45f) / 0.08f, 0.f, 1.f) * (1.f - FMath::Clamp((Tr.T - 1.6f) / 0.4f, 0.f, 1.f));
			B->SetActorLocation(Tr.Loc - FVector(0, 0, 80.f * (1.f - Up)));
			if (Tr.T > 0.45f && Tr.T < 0.6f) {
				if (bPlayerOn && Tr.Cd <= 0.f) { FGolaAttackDef A; A.Kind = EGolaAtk::Imparabile; A.Damage = 22.f + CurrentFloor; if (P->ReceiveHit(nullptr, A, Tr.Loc)) Msg(TEXT("Clic. Le punte escono dal pavimento.")); Tr.Cd = 0.3f; }
				for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bBoss && It->Def.Wits < 2 && FVector::Dist2D(It->GetActorLocation(), Tr.Loc) < 120.f && Tr.Cd <= 0.f) { It->HurtBy(nullptr, It->MaxHP * 0.3f); Shout(*It, It->Def.Name + TEXT(" finisce sulle punte.")); }
			}
			if (Tr.T > 2.0f) { Tr.T = 0.f; Tr.Cd = 2.5f; }
		}
	}
}

// =====================================================================================================================
// TATTICHE DEI FURBI — solo mostri con Wits >= 3, mai i boss, mai chi segue un capo (lì decide il capo).
//  1) IMBOSCATA: in Caccia (sa più o meno dove sei ma non ti vede) non ti viene incontro: sceglie un punto vicino
//     a dove ti ha sentito ma FUORI dalla linea di vista, si acquatta e aspetta. Quando sbuchi a portata scatta
//     con il primo colpo quasi senza preavviso (windup x0.35).
//  2) ESCA: in combattimento, se c'è una piastra a punte carica vicina, si mette dall'altra parte della piastra
//     e ti provoca; se la attraversi per inseguirlo, le punte salgono sotto di te. I mostri stupidi ci cadono,
//     questi le usano.
// =====================================================================================================================
bool AGolaFoe::TacticsTick(float Dt, AGolaCharacter* P) {
	TacCd = FMath::Max(0.f, TacCd - Dt);
	if (!P || bBoss || bMini || Def.Wits < 3 || Leader || Def.Leadership > 0 || bFleeing || bDead || Windup > 0.f) { TacMode = 0; return false; }
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); if (!GM) return false;
	AAIController* AI = Cast<AAIController>(GetController());
	const FVector Me = GetActorLocation(), PL = P->GetActorLocation();
	auto Clear = [&](const FVector& From, const FVector& To) {
		FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(GolaTac), false, this); Q.AddIgnoredActor(P);
		return !GetWorld()->LineTraceSingleByChannel(H, From, To, ECC_Visibility, Q);
	};

	// ---------------- 1) IMBOSCATA ----------------
	if (TacMode == 1) {
		TacT -= Dt;
		if (Aware == EGolaAware::Allerta) {   // ti ha visto da vicino: scatta
			TacMode = 0; TacCd = 20.f;
			if (FVector::Dist(Me, PL) < 650.f) { bAmbushStrike = true; AtkTimer = FMath::Min(AtkTimer, 0.1f); GM->Shout(this, Def.Name + TEXT(" esce dall'ombra.")); }
			return false;
		}
		if (TacT <= 0.f || Aware == EGolaAware::Ignaro) { TacMode = 0; TacCd = 12.f; return false; }   // si è stancato di aspettare
		if (FVector::Dist2D(Me, TacPos) > 80.f) { if (AI) AI->MoveToLocation(TacPos, 40.f); }
		else { if (AI) AI->StopMovement(); SetActorRotation(FRotator(0, (LastKnown - Me).Rotation().Yaw, 0)); PlayAnim(TEXT("Idle"), true); }
		return true;
	}
	if (TacMode == 0 && TacCd <= 0.f && Aware == EGolaAware::Caccia && FVector::Dist(Me, LastKnown) < 1600.f) {
		// cerca un punto a 300-700 cm da dove ti ha sentito, dal quale NON si vede quel punto (dietro un angolo/colonna)
		FVector Best = FVector::ZeroVector; float BestD = 1e9f;
		for (int32 k = 0; k < 16; k++) {
			const FVector Cand = LastKnown + FRotator(0, 22.5f * k, 0).Vector() * FMath::FRandRange(300.f, 700.f);
			if (!GM->IsWalkableWorld(Cand)) continue;
			if (Clear(Cand + FVector(0, 0, 60), LastKnown + FVector(0, 0, 60))) continue;   // da lì si vede: inutile
			const float D = FVector::Dist2D(Cand, Me); if (D < BestD) { BestD = D; Best = Cand; }
		}
		if (BestD < 1400.f) { TacMode = 1; TacPos = Best; TacT = FMath::FRandRange(10.f, 18.f); return true; }
		TacCd = 6.f;
	}

	// ---------------- 2) ESCA SULLE PUNTE ----------------
	if (TacMode == 2) {
		TacT -= Dt;
		if (!GM->Traps.IsValidIndex(TacTrap) || GM->Traps[TacTrap].Cd > 0.f || TacT <= 0.f || Aware != EGolaAware::Allerta || HP < MaxHP * 0.3f) { TacMode = 0; TacCd = 15.f; return false; }
		const FVector TL = GM->Traps[TacTrap].Loc;
		TacPos = TL + (TL - PL).GetSafeNormal2D() * 260.f;                     // sempre dall'altra parte della piastra rispetto a te
		if (FVector::Dist2D(PL, TL) < 150.f) { TacMode = 0; TacCd = 15.f; return false; }   // ci sei sopra: torna a combattere
		if (FVector::Dist2D(Me, TacPos) > 90.f) { if (AI) AI->MoveToLocation(TacPos, 50.f); }
		else { if (AI) AI->StopMovement(); SetActorRotation(FRotator(0, (PL - Me).Rotation().Yaw, 0)); PlayAnim(TEXT("Idle"), true); }
		return true;
	}
	if (TacMode == 0 && TacCd <= 0.f && Aware == EGolaAware::Allerta && !Target && HP > MaxHP * 0.4f) {
		const float DP = FVector::Dist2D(Me, PL);
		if (DP > 250.f && DP < 1300.f) {
			for (int32 i = 0; i < GM->Traps.Num(); i++) {
				const FGolaTrap& Tr = GM->Traps[i]; if (Tr.Kind != 0 || Tr.Cd > 0.f) continue;
				const float DT = FVector::Dist2D(Me, Tr.Loc), DPT = FVector::Dist2D(PL, Tr.Loc);
				if (DT < 900.f && DPT > 250.f && DPT < 1100.f) {
					TacMode = 2; TacTrap = i; TacT = 9.f;
					GM->Shout(this, Def.Name + TEXT(" arretra e ti fa cenno di avvicinarti."));
					return true;
				}
			}
		}
		TacCd = 4.f;
	}
	return false;
}

// =====================================================================================================================
// NEMESI — il mostro che ti uccide non torna nel mucchio: prende un nome, si fa più forte e ti aspetta sul suo piano.
//  - Muori (colpito da un mostro negli ultimi 8 s, non un boss): quel mostro diventa "<Nome> <Titolo>", salvato nel mondo.
//  - Se ti uccide di nuovo: un'uccisione in più, più vita e più danno, il titolo cresce.
//  - Quando scendi sul suo piano (o uno accanto) è lì: élite, aura viola, barra della vita in basso quando è vicino,
//    ti deride appena ti vede. Ucciderlo vale 4 volte l'esperienza e la Gilda ne parla.
//  - Al massimo 6 nemesi vive: la più vecchia viene dimenticata.
// =====================================================================================================================
void AGolaGameMode::NemesisOnPlayerDied(AGolaCharacter* P) {
	if (!P || CurrentFloor <= 0) return;
	AGolaFoe* K = P->LastHitBy.Get();
	if (!K || K->bBoss || K->bMini || K->bPhantom || GetWorld()->GetTimeSeconds() - P->LastHitTime > 8.f) return;
	if (World.Nemeses.IsValidIndex(K->NemesisIdx)) {   // ti ha ucciso di nuovo
		FGolaNemesis& N = World.Nemeses[K->NemesisIdx]; N.Kills++; N.Floor = CurrentFloor;
		if (N.Kills == 3) N.Title += TEXT(", Flagello di Soglia");
		Msg(FString::Printf(TEXT("%s ti ha ucciso di nuovo (%d volte). Ride ancora."), *N.Full(), N.Kills));
		return;
	}
	static const TCHAR* Generic[] = { TEXT("lo Sventratore"), TEXT("Ammazzaeroi"), TEXT("che Ride"), TEXT("Bevisangue"), TEXT("Mezzocranio"), TEXT("il Paziente"), TEXT("che Ricorda"), TEXT("Spezzaossa"), TEXT("Mangiaombre"), TEXT("dal Sorriso Rotto") };
	const TCHAR* ByClass = P->Cls == EGolaClass::Arciere ? TEXT("Mangiafrecce") : P->Cls == EGolaClass::Pistolero ? TEXT("che Non Teme il Tuono") : P->Cls == EGolaClass::Scudiero ? TEXT("Rompiscudi") : TEXT("Spezzalame");
	FGolaNemesis N; N.Mob = K->Def.Name; N.Floor = CurrentFloor; N.Kills = 1;
	N.Title = FMath::FRand() < 0.5f ? FString(ByClass) : FString(Generic[FMath::RandRange(0, (int32)UE_ARRAY_COUNT(Generic) - 1)]);
	int32 Alive = 0; for (const FGolaNemesis& E : World.Nemeses) if (E.bAlive) Alive++;
	if (Alive >= 6) for (FGolaNemesis& E : World.Nemeses) if (E.bAlive) { E.bAlive = false; break; }   // la più vecchia viene dimenticata
	World.Nemeses.Add(N);
	Msg(FString::Printf(TEXT("%s ti ha ucciso. Da oggi lo chiamano %s. Ti aspetta al piano %d."), *K->Def.Name, *N.Full(), N.Floor));
}

void AGolaGameMode::SpawnNemeses(int32 F) {
	NemesisFoe = nullptr; bNemesisBar = false;
	for (int32 i = 0; i < World.Nemeses.Num(); i++) {
		const FGolaNemesis& N = World.Nemeses[i];
		if (!N.bAlive || FMath::Abs(N.Floor - F) > 1) continue;
		if (N.Floor != F && FMath::FRand() < 0.5f) continue;            // sui piani accanto c'è solo a volte: ti cerca
		const FGolaMobDef* Base = Mobs.FindByPredicate([&](const FGolaMobDef& M) { return M.Name == N.Mob; });
		if (!Base) continue;
		FGolaMobDef D = *Base; const float K = 1.f + 0.35f * N.Kills;
		D.HP *= K; for (auto& A : D.Attacks) A.Damage *= (1.f + 0.2f * N.Kills);
		D.Aura = FLinearColor(0.55f, 0.05f, 0.65f); D.XP *= 4; D.Wits = FMath::Max(D.Wits, 3); D.bCraven = false;
		FIntPoint T = RandomWalkable();
		for (int32 k = 0; k < 8 && FVector::Dist2D(TileToWorld(T), TileToWorld(StairsUp)) < 2000.f; k++) T = RandomWalkable();
		AGolaFoe* Foe = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(TileToWorld(T, 120)));
		if (!Foe) continue;
		Foe->Init(D, F, true); Foe->NemesisIdx = i;
		Foe->FinishSpawning(FTransform(TileToWorld(T, 120)));
		NemesisFoe = Foe;
		Msg(FString::Printf(TEXT("Una risata che conosci, da qualche parte nel buio: %s è su questo piano."), *N.Full()));
		break;                                                          // una nemesi per piano basta
	}
}

void AGolaGameMode::NemesisTick(float Dt, AGolaCharacter* P) {
	AGolaFoe* N = NemesisFoe.Get();
	const bool bValid = N && !N->bDead && World.Nemeses.IsValidIndex(N->NemesisIdx);
	if (bValid && !N->bNemesisTaunted && N->Aware == EGolaAware::Allerta && FVector::Dist(N->GetActorLocation(), P->GetActorLocation()) < 1800.f) {
		N->bNemesisTaunted = true; const FGolaNemesis& E = World.Nemeses[N->NemesisIdx];
		static const TCHAR* Taunts[] = { TEXT("Di nuovo tu? L'ultima volta sei caduto così facilmente."), TEXT("Ho ancora il tuo sangue sotto le unghie."),
			TEXT("Ti ho aspettato. Gli altri mi chiamano col nome che mi hai dato tu."), TEXT("Sei tornato per morire nello stesso punto?") };
		Shout(N, FString::Printf(TEXT("(%s) %s"), *E.Title, E.Kills >= 2 ? TEXT("Quante volte devo ucciderti perché tu capisca?") : Taunts[FMath::RandRange(0, 3)]));   // Shout aggiunge già il nome
	}
	// barra della vita in basso quando è vicino (se non c'è già un boss)
	const bool bNear = bValid && FVector::Dist(N->GetActorLocation(), P->GetActorLocation()) < 2500.f && N->Aware != EGolaAware::Ignaro;
	if ((!ActiveBoss || ActiveBoss->bDead) && bNear) { BossBarName = TEXT("Nemesi — ") + World.Nemeses[N->NemesisIdx].Full(); BossBarPct = N->HP / N->MaxHP; bNemesisBar = true; }
	else if (bNemesisBar) { bNemesisBar = false; if (!ActiveBoss || ActiveBoss->bDead) BossBarName.Empty(); }
}

void AGolaGameMode::NemesisOnFoeDied(AGolaFoe* F) {
	if (!F || !World.Nemeses.IsValidIndex(F->NemesisIdx)) return;
	FGolaNemesis& N = World.Nemeses[F->NemesisIdx]; if (!N.bAlive) return;
	N.bAlive = false; if (bNemesisBar) { bNemesisBar = false; BossBarName.Empty(); }
	Msg(FString::Printf(TEXT("Hai vendicato la tua morte: %s è caduto. Soglia lo saprà prima di sera."), *N.Full()));
	World.Onore = FMath::Min(100.f, World.Onore + 3.f);
}
