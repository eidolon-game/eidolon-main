// MECCANICHE FIRMA DEI PADRONI (19 nov) — Docs\COMBATTIMENTO.md, punto 7. Ogni padrone dei primi blocchi ha un gesto suo, leggibile, che cambia
// il modo di combatterlo (non solo "più vita e più danno"):
//  - ANNIS FACCIA BLU: sotto l'80% della vita si avvolge nel VELO e sparisce per 3 s; restano solo i fuochi fatui dei suoi passi. Se la colpisci, riappare.
//  - GASHADOKURO: la MANO DELLA FOSSA — un cerchio sotto i tuoi piedi, 1,3 s dopo una mano d'ossa esce dal suolo (non si para: spostati).
//    Se lo lasci stare 10 s le sue ossa si ricompongono (vita che torna): stare lontani non paga.
//  - LESHY ANTICO: al 66% e al 33% della vita chiama due Spiritelli dal bosco.
//  - CHIMERA: le TRE TESTE si alternano ogni 12 s; la testa di leone sputa fuoco (brucia), quella di serpe veleno, quella di capra carica (già sua).
//  - BUKAVAC URLANTE: l'URLO ogni 15 s (1,1 s di preavviso) stordisce entro 9 m, a meno di rotolare nell'istante giusto.
//  - NUCKELAVEE: sotto metà vita lascia una scia di Grigiore (veleno e Vuoto) che dura 7 s.
//  - CUORE DI GHIACCIO: fermo vicino a lui ti congeli; ogni 16 s spuntoni sotto di te e attorno.
//  - SURTR CAPOVOLTO: PIOGGIA DI BRACI, cinque cerchi (uno dove stai andando), colonne di fuoco 1,4 s dopo; più spesso sotto metà vita.
// Modulo a parte, senza campi negli header.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GolaFoe.h"
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaAudio.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"

namespace {
struct FGbfStato { float T = 3.5f, VeloT = 0.f, UltimoHP = -1.f, CalmaT = 0.f, ManoT = 0.f; FVector ManoPos = FVector::ZeroVector; int32 Chiamate = 0, Testa = 0; bool bMano = false; TArray<FVector> Segni; float SegniT = 0.f, FermoT = 0.f, ScieT = 0.f; TArray<FVector4> Scie; FVector UltimaPosP = FVector::ZeroVector; };
TMap<TWeakObjectPtr<AGolaFoe>, FGbfStato> GbfMappa;
int32 GbfGesti = 0;
FString GbfNome(const AGolaFoe* F) { return F->BossName.IsEmpty() ? F->Def.Name : F->BossName; }
FGolaAttackDef GbfAtk(const AGolaFoe* F, EGolaAtk K, float Mul)
{
	FGolaAttackDef A; if (F->Def.Attacks.Num()) A = F->Def.Attacks[0];
	A.Kind = K; A.Damage *= Mul; return A;
}
}
int32 GolaBossGesti() { return GbfGesti; }
void GolaBossFirmePulisci() { GbfMappa.Reset(); }

void GolaBossFirmaTick(AGolaFoe* F, float Dt)
{
	if (!F || F->bDead || !(F->bBoss || F->bMini)) return;
	UWorld* W = F->GetWorld(); AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(F, 0)); if (!P) return;
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F)); if (!GM) return;
	const FString N = GbfNome(F);
	const int32 Tipo = N.Contains(TEXT("Annis")) ? 0 : N.Contains(TEXT("Gashadokuro")) ? 1 : N.Contains(TEXT("Leshy")) ? 2 : N.Contains(TEXT("Chimera")) ? 3 : N.Contains(TEXT("Bukavac")) ? 4 : N.Contains(TEXT("Nuckelavee")) ? 5 : N.Contains(TEXT("Cuore di Ghiaccio")) ? 6 : N.Contains(TEXT("Surtr")) ? 7 : N.Contains(TEXT("Kraken")) ? 8 : N.Contains(TEXT("Hafgufa")) ? 9 : N.Contains(TEXT("Pastore")) ? 10 : N.Contains(TEXT("Madre di Pietra")) ? 11 : -1;
	if (Tipo < 0) return;
	FGbfStato& S = GbfMappa.FindOrAdd(F);
	const bool bColpito = S.UltimoHP >= 0.f && F->HP < S.UltimoHP - 0.5f; S.UltimoHP = F->HP;
	const float Dp = FVector::Dist2D(F->GetActorLocation(), P->GetActorLocation());
	if (Dp > 3000.f) return;   // lontano: niente gesti
	const float Hf = F->MaxHP > 0.f ? F->HP / F->MaxHP : 1.f;
	S.T -= Dt;
	switch (Tipo) {
	case 0: {   // ANNIS: il velo
		if (S.VeloT > 0.f) { S.VeloT -= Dt;
			static float Passi = 0.f; Passi -= Dt; if (Passi <= 0.f) { Passi = 0.35f; GM->SpawnVFX(TEXT("Sfera"), F->GetActorLocation() - FVector(0, 0, 70), FRotator::ZeroRotator, 0.1f, 0.3f, 0.9f); }
			if (S.VeloT <= 0.f || bColpito) { S.VeloT = 0.f; if (F->GetMesh()) F->GetMesh()->SetVisibility(true, true); if (bColpito) P->Say(TEXT("Annis riappare: l'hai presa!")); } }
		else if (Hf < 0.8f && S.T <= 0.f) { S.T = 18.f; S.VeloT = 3.f; GbfGesti++;
			if (F->GetMesh()) F->GetMesh()->SetVisibility(false, true);
			GM->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation() - FVector(0, 0, 70), FRotator::ZeroRotator, 0.3f, 1.6f, 0.5f);
			GM->Msg(TEXT("Annis si avvolge nel VELO e sparisce: segui i fuochi fatui dei suoi passi")); }
		break; }
	case 1: {   // GASHADOKURO: la mano della fossa + le ossa che si ricompongono
		if (bColpito) S.CalmaT = 0.f; else S.CalmaT += Dt;
		if (S.CalmaT > 10.f && F->HP < F->MaxHP) { F->HP = FMath::Min(F->MaxHP, F->HP + F->MaxHP * 0.005f * Dt); S.UltimoHP = F->HP;
			static float Avviso = 0.f; Avviso -= Dt; if (Avviso <= 0.f) { Avviso = 12.f; GM->Msg(TEXT("Le ossa di Gashadokuro si ricompongono: non dargli tregua")); } }
		if (S.bMano) { S.ManoT -= Dt;
			if (S.ManoT <= 0.f) { S.bMano = false;
				GM->SpawnVFX(TEXT("Onda_Urto"), S.ManoPos, FRotator::ZeroRotator, 0.2f, 2.4f, 0.45f); GolaSfx(F, TEXT("Colpo_Metallo"), S.ManoPos, 1.f, 0.5f);
				if (FVector::Dist2D(P->GetActorLocation(), S.ManoPos) < 230.f) { if (P->ReceiveHit(F, GbfAtk(F, EGolaAtk::Imparabile, 1.3f), S.ManoPos)) P->LaunchCharacter(FVector(0, 0, 700.f), true, true); } } }
		else if (S.T <= 0.f) { S.T = 14.f; S.bMano = true; S.ManoT = 1.3f; GbfGesti++;
			S.ManoPos = P->GetActorLocation() - FVector(0, 0, P->GetSimpleCollisionCylinderExtent().Z - 5.f);
			GM->SpawnVFX(TEXT("Cerchio_Runico"), S.ManoPos, FRotator::ZeroRotator, 2.2f, 2.3f, 1.3f, 120.f);
			if (S.Chiamate == 0) { S.Chiamate = 1; GM->Msg(TEXT("Un cerchio sotto i tuoi piedi: la MANO DELLA FOSSA sta per uscire, spostati!")); } }
		break; }
	case 2: {   // LESHY: chiama gli spiritelli
		const int32 Voluti = Hf < 0.33f ? 2 : Hf < 0.66f ? 1 : 0;
		if (S.Chiamate < Voluti) { S.Chiamate++; GbfGesti++;
			const FGolaMobDef* Sd = nullptr; for (const FGolaMobDef& M : GM->Mobs) if (M.Name == TEXT("Spiritello di Leshy")) { Sd = &M; break; }
			if (Sd) for (int32 i = 0; i < 2; i++) {
				const FVector At = F->GetActorLocation() + FRotator(0, F->GetActorRotation().Yaw + (i ? 70.f : -70.f), 0).Vector() * 260.f + FVector(0, 0, 60);
				AGolaFoe* Sp = W->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
				if (!Sp) continue; Sp->Init(*Sd, FMath::Max(1, GM->CurrentFloor), false); Sp->bHostile = true; Sp->FinishSpawning(FTransform(At));
				GM->SpawnVFX(TEXT("Anello_Cura"), At - FVector(0, 0, 60), FRotator::ZeroRotator, 0.3f, 1.2f, 0.6f); }
			GM->Msg(TEXT("Leshy chiama il bosco: due Spiritelli escono dalle radici")); }
		break; }
	case 3: {   // CHIMERA: le tre teste
		if (S.bMano) { S.ManoT -= Dt;
			if (S.ManoT <= 0.f) { S.bMano = false;
				const FVector Fw = F->GetActorForwardVector(); const FVector Tp = (P->GetActorLocation() - F->GetActorLocation());
				GM->SpawnVFX(S.Testa == 0 ? TEXT("Colonna_Fuoco") : TEXT("Anello_Cura"), F->GetActorLocation() + Fw * 300.f - FVector(0, 0, 60), FRotator::ZeroRotator, 0.4f, 2.0f, 0.6f);
				if (Tp.Size2D() < 750.f && FVector::DotProduct(Fw, Tp.GetSafeNormal2D()) > 0.7f) {
					if (P->ReceiveHit(F, GbfAtk(F, EGolaAtk::Onda, 0.9f), F->GetActorLocation())) P->AccumulaStato(S.Testa == 0 ? 1 : 0, 35.f); } } }
		else if (S.T <= 0.f) { S.T = 12.f; S.Testa = (S.Testa + 1) % 3; GbfGesti++;
			if (S.Testa == 2) { GM->Msg(TEXT("La testa di capra abbassa le corna: preparati alle cariche")); }
			else { S.bMano = true; S.ManoT = 1.0f; F->SetActorRotation(FRotator(0, (P->GetActorLocation() - F->GetActorLocation()).Rotation().Yaw, 0));
				if (F->Ring) F->Ring->SetVisibility(true);
				GM->Msg(S.Testa == 0 ? TEXT("La testa di leone si gonfia: FUOCO davanti a lei, mettiti di lato") : TEXT("La testa di serpe sibila: VELENO davanti a lei, mettiti di lato")); } }
		break; }
	case 4: {   // BUKAVAC URLANTE: l'URLO che stordisce (lo eviti solo rotolando nell'istante giusto o stando lontano)
		if (S.bMano) { S.ManoT -= Dt;
			if (S.ManoT <= 0.f) { S.bMano = false;
				GM->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.5f, 18.f, 0.6f); GolaSfx(F, TEXT("Ruggito"), F->GetActorLocation(), 1.4f, 0.6f);
				if (Dp < 900.f && !P->bRolling && P->IFrames <= 0.f) { P->bStaggered = true; P->StaggerT = FMath::Max(P->StaggerT, 1.1f); P->Say(TEXT("L'urlo del Bukavac ti stordisce!")); }
				else if (Dp < 900.f) P->Say(TEXT("Hai rotolato nell'urlo: illeso")); } }
		else if (S.T <= 0.f) { S.T = 15.f; S.bMano = true; S.ManoT = 1.1f; GbfGesti++; if (F->Ring) F->Ring->SetVisibility(true);
			GolaSfx(F, TEXT("Colpo_Metallo"), F->GetActorLocation(), 0.4f, 2.1f);
			if (S.Chiamate == 0) { S.Chiamate = 1; GM->Msg(TEXT("Il Bukavac gonfia il petto: l'URLO sta per arrivare, allontanati o rotola all'ultimo")); } }
		break; }
	case 5: {   // NUCKELAVEE: sotto metà vita lascia dietro di sé una scia di Grigiore che avvelena
		if (Hf < 0.5f) { S.ScieT -= Dt;
			if (S.ScieT <= 0.f) { S.ScieT = 0.45f; const FVector Pz = F->GetActorLocation() - FVector(0, 0, F->GetSimpleCollisionCylinderExtent().Z - 5.f);
				S.Scie.Add(FVector4(Pz.X, Pz.Y, Pz.Z, W->GetTimeSeconds() + 7.f)); GM->SpawnVFX(TEXT("Cerchio_Runico"), Pz, FRotator::ZeroRotator, 1.1f, 1.2f, 7.f, 20.f);
				if (S.Chiamate == 0) { S.Chiamate = 1; GbfGesti++; GM->Msg(TEXT("Il Nuckelavee sanguina Grigiore: non calpestare la sua scia")); } } }
		for (int32 i = S.Scie.Num() - 1; i >= 0; i--) { if (W->GetTimeSeconds() > S.Scie[i].W) { S.Scie.RemoveAt(i); continue; }
			if (FVector::Dist2D(P->GetActorLocation(), FVector(S.Scie[i].X, S.Scie[i].Y, 0)) < 120.f) { P->AccumulaStato(0, 18.f * Dt); P->Vuoto = FMath::Min(100.f, P->Vuoto + 1.5f * Dt); } }
		break; }
	case 6: {   // CUORE DI GHIACCIO: se resti fermo vicino a lui ti congeli; ogni 16 s spuntoni di ghiaccio attorno a te
		if (FVector::Dist2D(P->GetActorLocation(), S.UltimaPosP) < 60.f * Dt && Dp < 1300.f) S.FermoT += Dt; else S.FermoT = 0.f;
		S.UltimaPosP = P->GetActorLocation();
		if (S.FermoT > 1.5f) { P->AccumulaStato(2, 20.f * Dt); if (S.Chiamate == 0) { S.Chiamate = 1; GM->Msg(TEXT("Il gelo ti sale dai piedi: vicino al Cuore di Ghiaccio non restare fermo")); } }
		if (S.Segni.Num()) { S.SegniT -= Dt;
			if (S.SegniT <= 0.f) { for (const FVector& Sg : S.Segni) { GM->SpawnVFX(TEXT("Spuntoni_Ghiaccio"), Sg, FRotator::ZeroRotator, 0.6f, 1.1f, 1.4f);
					if (FVector::Dist2D(P->GetActorLocation(), Sg) < 170.f) { if (P->ReceiveHit(F, GbfAtk(F, EGolaAtk::Imparabile, 0.9f), Sg)) P->AccumulaStato(2, 25.f); } }
				S.Segni.Reset(); } }
		else if (S.T <= 0.f) { S.T = 16.f; S.SegniT = 1.2f; GbfGesti++; const FVector Pp = P->GetActorLocation() - FVector(0, 0, P->GetSimpleCollisionCylinderExtent().Z - 5.f);
			S.Segni.Add(Pp); for (int32 k = 0; k < 3; k++) S.Segni.Add(Pp + FRotator(0, k * 120.f + FMath::FRandRange(0.f, 60.f), 0).Vector() * FMath::FRandRange(220.f, 380.f));
			for (const FVector& Sg : S.Segni) GM->SpawnVFX(TEXT("Cerchio_Runico"), Sg, FRotator::ZeroRotator, 1.6f, 1.7f, 1.2f, 90.f); }
		break; }
	case 7: {   // SURTR CAPOVOLTO: PIOGGIA DI BRACI, cinque cerchi attorno a te e colonne di fuoco 1,4 s dopo
		if (S.Segni.Num()) { S.SegniT -= Dt;
			if (S.SegniT <= 0.f) { for (const FVector& Sg : S.Segni) { GM->SpawnVFX(TEXT("Colonna_Fuoco"), Sg, FRotator::ZeroRotator, 0.5f, 1.3f, 0.9f);
					if (FVector::Dist2D(P->GetActorLocation(), Sg) < 180.f) { if (P->ReceiveHit(F, GbfAtk(F, EGolaAtk::Onda, 0.8f), Sg)) P->AccumulaStato(1, 30.f); } }
				S.Segni.Reset(); } }
		else if (S.T <= 0.f) { S.T = Hf < 0.5f ? 9.f : 13.f; S.SegniT = 1.4f; GbfGesti++; const FVector Pp = P->GetActorLocation() - FVector(0, 0, P->GetSimpleCollisionCylinderExtent().Z - 5.f);
			S.Segni.Add(Pp + P->GetVelocity().GetSafeNormal2D() * 250.f);   // uno dove stai andando
			for (int32 k = 0; k < 4; k++) S.Segni.Add(Pp + FRotator(0, k * 90.f + FMath::FRandRange(0.f, 45.f), 0).Vector() * FMath::FRandRange(180.f, 420.f));
			for (const FVector& Sg : S.Segni) GM->SpawnVFX(TEXT("Cerchio_Runico"), Sg, FRotator::ZeroRotator, 1.7f, 1.8f, 1.4f, 140.f);
			if (S.Chiamate == 0) { S.Chiamate = 1; GM->Msg(TEXT("Surtr fa piovere braci: esci dai cerchi rossi")); } }
		break; }
	case 8: {   // KRAKEN GIOVANE: TENTACOLI che escono dal suolo uno dopo l'altro inseguendoti (cerchio, 1 s dopo il colpo)
		if (S.Segni.Num()) { S.SegniT -= Dt; S.ManoT -= Dt;
			if (S.ManoT <= 0.f && S.Testa < 4) { S.ManoT = 0.45f; S.Testa++; const FVector Pp = P->GetActorLocation() - FVector(0, 0, P->GetSimpleCollisionCylinderExtent().Z - 5.f);
				S.Segni.Add(Pp); GM->SpawnVFX(TEXT("Cerchio_Runico"), Pp, FRotator::ZeroRotator, 1.4f, 1.5f, 1.0f, 100.f); }
			if (S.SegniT <= 0.f) { const FVector Sg = S.Segni[0]; S.Segni.RemoveAt(0); S.SegniT = 0.45f;
				GM->SpawnVFX(TEXT("Onda_Urto"), Sg, FRotator::ZeroRotator, 0.2f, 1.8f, 0.4f);
				if (FVector::Dist2D(P->GetActorLocation(), Sg) < 160.f) { if (P->ReceiveHit(F, GbfAtk(F, EGolaAtk::Imparabile, 0.8f), Sg)) P->LaunchCharacter(FVector(0, 0, 650.f), true, true); } } }
		else if (S.T <= 0.f) { S.T = 14.f; S.SegniT = 1.0f; S.ManoT = 0.45f; S.Testa = 1; GbfGesti++; const FVector Pp = P->GetActorLocation() - FVector(0, 0, P->GetSimpleCollisionCylinderExtent().Z - 5.f);
			S.Segni.Add(Pp); GM->SpawnVFX(TEXT("Cerchio_Runico"), Pp, FRotator::ZeroRotator, 1.4f, 1.5f, 1.0f, 100.f);
			if (S.Chiamate == 0) { S.Chiamate = 1; GM->Msg(TEXT("I tentacoli del Kraken ti inseguono dal fondo: non fermarti")); } }
		break; }
	case 9: {   // HAFGUFA: RISUCCHIO verso la sua bocca per 2,5 s, poi un'ondata attorno a sé
		if (S.bMano) { S.ManoT -= Dt;
			if (Dp < 1600.f && !P->bRolling) P->AddMovementInput((F->GetActorLocation() - P->GetActorLocation()).GetSafeNormal2D(), 0.75f, true);
			if (S.ManoT <= 0.f) { S.bMano = false; GM->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.4f, 9.5f, 0.5f);
				if (Dp < 480.f + F->GetSimpleCollisionRadius()) P->ReceiveHit(F, GbfAtk(F, EGolaAtk::Onda, 1.2f), F->GetActorLocation()); } }
		else if (S.T <= 0.f) { S.T = 15.f; S.bMano = true; S.ManoT = 2.5f; GbfGesti++; if (F->Ring) F->Ring->SetVisibility(true);
			GolaSfx(F, TEXT("Colpo_Metallo"), F->GetActorLocation(), 0.4f, 2.1f);
			if (S.Chiamate == 0) { S.Chiamate = 1; GM->Msg(TEXT("Hafgufa apre le fauci e ti RISUCCHIA: corri via o rotola, poi arriva l'ondata")); } }
		break; }
	case 10: {   // IL PASTORE PIETRIFICATO: al 66% e al 33% della vita sveglia due statue del suo gregge
		const int32 Voluti = Hf < 0.33f ? 2 : Hf < 0.66f ? 1 : 0;
		if (S.Chiamate < Voluti) { S.Chiamate++; GbfGesti++;
			const FGolaMobDef* Sd = nullptr; for (const FGolaMobDef& M : GM->Mobs) if (M.Name == TEXT("Statua che Respira")) { Sd = &M; break; }
			if (Sd) for (int32 i = 0; i < 2; i++) {
				const FVector At = F->GetActorLocation() + FRotator(0, F->GetActorRotation().Yaw + (i ? 110.f : -110.f), 0).Vector() * 320.f + FVector(0, 0, 80);
				AGolaFoe* Sp = W->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
				if (!Sp) continue; Sp->Init(*Sd, FMath::Max(1, GM->CurrentFloor), false); Sp->bHostile = true; Sp->FinishSpawning(FTransform(At));
				GM->SpawnVFX(TEXT("Onda_Urto"), At - FVector(0, 0, 70), FRotator::ZeroRotator, 0.3f, 1.6f, 0.5f); }
			GM->Msg(TEXT("Il Pastore batte il bastone: due statue del gregge si svegliano")); }
		break; }
	case 11: {   // MADRE DI PIETRA: lo SGUARDO — 1,5 s di preavviso, poi chi la sta guardando resta pietrificato. Girati!
		if (S.bMano) { S.ManoT -= Dt;
			if (S.ManoT <= 0.f) { S.bMano = false; GM->SpawnVFX(TEXT("Sfera"), F->GetActorLocation() + FVector(0, 0, 120.f * F->Def.Scale), FRotator::ZeroRotator, 0.3f, 3.5f, 0.4f);
				bool bGuarda = false;
				if (APlayerController* Pc = W->GetFirstPlayerController()) if (Pc->PlayerCameraManager) {
					const FVector Cf = Pc->PlayerCameraManager->GetCameraRotation().Vector(); const FVector Tb = (F->GetActorLocation() - Pc->PlayerCameraManager->GetCameraLocation()).GetSafeNormal();
					bGuarda = FVector::DotProduct(Cf, Tb) > 0.55f; }
				if (bGuarda && Dp < 2600.f) { P->AccumulaStato(3, 70.f); P->bStaggered = true; P->StaggerT = FMath::Max(P->StaggerT, 1.6f); P->Say(TEXT("La guardavi negli occhi: sei di pietra!")); }
				else if (Dp < 2600.f) P->Say(TEXT("Hai distolto lo sguardo in tempo")); } }
		else if (S.T <= 0.f) { S.T = 16.f; S.bMano = true; S.ManoT = 1.5f; GbfGesti++;
			GolaSfx(F, TEXT("Colpo_Metallo"), F->GetActorLocation(), 0.5f, 1.6f);
			GM->Msg(TEXT("La Madre di Pietra apre gli occhi: GIRATI DALL'ALTRA PARTE")); }
		break; }
	default: break; }
}
