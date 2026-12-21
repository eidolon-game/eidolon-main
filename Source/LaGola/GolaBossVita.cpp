// LA GOLA — la vita dei padroni (regole di Brendon, 8 novembre 2026)
// - Restano nella tana finché nel loro blocco non hai ucciso quanti mostri ci sono, in media, in 12 piani (SogliaCaccia).
// - Al SESTO piano del loro blocco (6, 16, 26...) compaiono due volte: la prima è fissa (la prima volta che ci arrivi), la seconda a caso.
// - Dopo la soglia fanno UNA caccia sul tuo piano; se non li uccidi tornano nella tana e ci restano (WorldTick, GolaGameMode.cpp).
// - Tre evoluzioni possibili (i REQUISITI): una mentre vagano (AddEvo), due nella tana: mangiando mostri, e mangiando i CRISTALLI DI
//   MINERALE della tana, che danno il loro elemento (mai Sacro né Vuoto) e il colore, più sempre il Sacro. Gli umani divorati danno il Vuoto.
// - L'evoluzione SI VEDE IN COMBATTIMENTO: il padrone ha 2 barre; quando la prima finisce e ha un'evoluzione pronta parte la cutscene e
//   si rialza evoluto (barra 2); a metà della barra 2, se ne ha un'altra pronta, la fase 3. La volta dopo riparte dall'ultima forma vista.
// - Niente caccia né sesto piano per Erebo e Nyx (blocco 91-100).
#include "GolaGameMode.h"
#include "GolaBakunawa.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaGear.h"
#include "GolaAudio.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "TimerManager.h"

namespace {
	const TCHAR* GEpitetiMostri[5] = { TEXT("l'Ingordo"), TEXT("il Satollo"), TEXT("dalle Mille Bocche"), TEXT("Mai Sazio"), TEXT("Gonfio di Carne") };
	const TCHAR* SuffissoMinerale(int32 E) {
		switch (E) { case 0: return TEXT("di Brace"); case 1: return TEXT("di Brina"); case 2: return TEXT("del Tuono"); case 3: return TEXT("dei Venti");
			case 6: return TEXT("degli Abissi"); case 7: return TEXT("delle Spine"); default: return TEXT(""); } }
	void ApplicaMostri(AGolaFoe* F) { F->MaxHP *= 1.5f; F->HP = FMath::Min(F->MaxHP, F->HP * 1.5f); for (auto& A : F->Def.Attacks) A.Damage *= 1.3f; F->Def.Scale *= 1.1f; F->Def.Tint = F->Def.Tint * 0.7f; }
	void ApplicaMinerali(AGolaFoe* F, int32 E) { if (E < 0) return; F->ElemExtra |= (1u << E) | (1u << 4); F->Def.Tint = FGolaGear::ElemColore(E); for (auto& A : F->Def.Attacks) A.Damage *= 1.2f; F->MaxHP *= 1.2f; F->HP = FMath::Min(F->MaxHP, F->HP * 1.2f); }
}

int32 AGolaGameMode::BossElemMinerale(int32 B) { static const int32 Mins[6] = { 0, 1, 2, 3, 6, 7 }; return Mins[(FMath::Abs(B) * 5 + 2) % 6]; }   // Fuoco, Gelo, Tuono, Vento, Acqua, Erba: fisso per ogni tana

TArray<int32> AGolaGameMode::BossForme(int32 B) const {
	TArray<int32> L; if (!Brains.IsValidIndex(B)) return L; const FBossBrain& Br = Brains[B];
	if (Br.bEvolved) L.Add(1); if (Br.bEvoMostri) L.Add(2); if (Br.bEvoMinerali) L.Add(3); return L; }

FString AGolaGameMode::BossTitolo(int32 B) const {   // solo le forme che hai già visto
	if (!Brains.IsValidIndex(B)) return FString(); const FBossBrain& Br = Brains[B]; const TArray<int32> L = BossForme(B); FString T;
	for (int32 k = 0; k < FMath::Min(Br.StadioVisto, L.Num()); k++) { if (L[k] == 2) T += FString(TEXT(", ")) + GEpitetiMostri[FMath::Abs(B) % 5];
		if (L[k] == 3) T += FString(TEXT(" ")) + SuffissoMinerale(Br.ElemMin >= 0 ? Br.ElemMin : BossElemMinerale(B)); }
	if (Br.Umani >= 3) T += TEXT(", Divoratore di Uomini");
	return T;
}

/* (13 nov, Brendon) ha un'evoluzione esistenziale se ha soddisfatto uno dei requisiti: divorato mostri in giro o nella tana, i cristalli della tana, o almeno 3 Discensori */
static bool GolaBossPronto(const FBossBrain& Br) { return Br.bEvolved || Br.bEvoMostri || Br.bEvoMinerali || Br.Umani >= 3; }

/* L'ASCESA (13 nov): la vera seconda fase del padrone vagante, una forma mai vista: pattern d'attacco tutti nuovi (raffica, carica, onda, proiettili, colpo imparabile), più grosso, più scuro, più veloce */
static void GolaApplicaAscesa(AGolaFoe* F) {
	float Dm = 10.f; for (const FGolaAttackDef& A : F->Def.Attacks) Dm = FMath::Max(Dm, A.Damage);
	TArray<FGolaAttackDef> Nuovi; auto Ad = [&](EGolaAtk K, float D, float W, float R, float C) { FGolaAttackDef A; A.Kind = K; A.Damage = Dm * D; A.Windup = W; A.Range = R; A.Cooldown = C; Nuovi.Add(A); };
	Ad(EGolaAtk::Normale, 0.7f, 0.35f, 230.f, 0.9f); Ad(EGolaAtk::Carica, 1.1f, 0.7f, 950.f, 4.f); Ad(EGolaAtk::Onda, 1.2f, 1.f, 700.f, 5.f); Ad(EGolaAtk::Proiettile, 0.6f, 0.5f, 1500.f, 2.5f); Ad(EGolaAtk::Imparabile, 1.5f, 1.2f, 280.f, 6.f);
	F->Stagger(0.f); F->Def.Attacks = Nuovi; F->MaxHP *= 1.4f; F->Def.Speed *= 1.15f; F->Def.Scale *= 1.12f; F->Def.Tint = F->Def.Tint * 0.45f;
}

static void GolaApplicaForma(AGolaGameMode* GM, AGolaFoe* F, int32 B, int32 Forma) {
	const FBossBrain& Br = GM->Brains[B];
	if (Forma == 0) { F->Evolve(GM->Bosses[Br.Index]); if (Br.bEvoMostri) ApplicaMostri(F); if (Br.bEvoMinerali) ApplicaMinerali(F, Br.ElemMin >= 0 ? Br.ElemMin : AGolaGameMode::BossElemMinerale(B)); }   // tutte le evoluzioni pronte, in un colpo solo
	else if (Forma == 1) F->Evolve(GM->Bosses[Br.Index]);   // nome evoluto del catalogo (Evolve fa già colonna d'ombra e cerchio runico)
	else if (Forma == 2) ApplicaMostri(F);
	else if (Forma == 3) ApplicaMinerali(F, Br.ElemMin >= 0 ? Br.ElemMin : AGolaGameMode::BossElemMinerale(B));
	else if (Forma == 4) GolaApplicaAscesa(F);
}

void AGolaGameMode::BossApplicaStadi(AGolaFoe* Foe, int32 B) {   // alla comparsa: forma base; il vagante invece è già evoluto (la vecchia fase 2 diventa la sua fase 1)
	if (!Foe || !Brains.IsValidIndex(B)) return; FBossBrain& Br = Brains[B]; Foe->BrainIdx = B; Foe->Barra = 1; Foe->bMetaFatta = false;
	bool bRifai = false;
	if (Br.bVagante) { GolaApplicaForma(this, Foe, B, 0); bRifai = Br.bEvoMostri || Br.bEvoMinerali; Br.StadioVisto = BossForme(B).Num(); }
	Foe->HP = Foe->MaxHP;
	if (Br.Umani > 0) { Foe->ElemExtra |= 1u << 5; const float K = 1.f + 0.05f * FMath::Min(Br.Umani, 10); for (auto& A : Foe->Def.Attacks) A.Damage *= K; }   // più umani, più Vuoto
	Foe->BossTitolo = BossTitolo(B) + (Br.bVagante ? TEXT(", l'Errante") : TEXT(""));
	if (bRifai) Foe->Ricostruisci();   // colore e taglia (fuori dal Tick del mostro)
}

bool AGolaGameMode::BossFineBarra(AGolaFoe* F) {   // (13 nov) l'evoluzione si vede quando lo uccidi: seconda fase con pattern nuovi. Senza evoluzione muore qui.
	if (!F) return false; if (F->bInEvoluzione) return true; const int32 B = F->BrainIdx; if (!Brains.IsValidIndex(B)) return false;
	const FBossBrain& Br = Brains[B];
	if (Br.bVagante) { F->Barra = 2; F->bMetaFatta = true; F->HP = 1.f; BossTrasforma(F, 4, true); return true; }   // l'Ascesa
	if (GolaBossPronto(Br)) { F->Barra = 2; F->bMetaFatta = true; F->HP = 1.f; BossTrasforma(F, 0, true); return true; }   // l'evoluzione esistenziale
	return false;
}

void AGolaGameMode::BossMetaBarra(AGolaFoe* F) {}   // (13 nov) niente più fase 3: i padroni hanno al massimo 2 fasi

void AGolaGameMode::RimescolaVaganti() {   // a ogni ingresso nel dungeon: ogni padrone vagante si sposta in un piano a caso del suo blocco
	for (int32 b = 0; b < Brains.Num(); b++) { FBossBrain& Bv = Brains[b]; if (!Bv.bAlive || !Bv.bVagante) continue;
		Bv.Floor = FMath::RandRange(Bv.BlockMin(), Bv.BlockMax()); Bv.bRoaming = false; Bv.bTraveling = false; Bv.bCaccia = false;
		UE_LOG(LogTemp, Warning, TEXT("[Gola] padrone vagante %s: questa volta al piano %d"), *Bosses[b].Name, Bv.Floor); }
}

void AGolaGameMode::BossTrasforma(AGolaFoe* F, int32 Forma, bool bVitaPiena) {
	if (!F) return; F->bInEvoluzione = true; F->FormaInArrivo = Forma; F->bVitaPienaInArrivo = bVitaPiena; F->HP = FMath::Max(F->HP, 1.f);
	F->CustomTimeDilation = 0.f;   // fermo durante la trasformazione (e invulnerabile: Hurt lo salta)
	UGameplayStatics::SetGlobalTimeDilation(this, 0.3f);   // rallentatore per tutti
	const FVector Feet = F->GetActorLocation() - FVector(0, 0, 90.f * F->GetActorScale3D().Z);
	SpawnVFX(TEXT("Cerchio_Runico"), Feet + FVector(0, 0, 5), FRotator::ZeroRotator, 1.f, 3.5f, 1.2f, 90.f);
	SpawnVFX(TEXT("Colonna_Fuoco_Freddo"), Feet, FRotator::ZeroRotator, 1.f, 2.2f, 1.2f, 45.f, F);
	const TCHAR* Riga = Forma == 4 ? TEXT("Cade, e quello che si rialza non ha più niente della bestia di prima: l'abisso gli ha dato una forma che nessuno ha mai visto.")
		: Forma == 2 ? TEXT("Le ossa scricchiolano, la pelle si apre: sta mangiando quello che ha mangiato.") : Forma == 3 ? TEXT("La luce dei cristalli gli corre sotto la pelle: brucia, e gli piace.")
		: TEXT("Il corpo si spezza e si ricompone. Qualcosa di nuovo esce dalla carne vecchia.");
	Msg(FString::Printf(TEXT("%s — %s"), *F->BossName, Riga));
	GolaSfx2D(this, TEXT("Ruggito"), 1.f, 0.6f);
	TWeakObjectPtr<AGolaFoe> W = F; FTimerHandle Th;
	GetWorldTimerManager().SetTimer(Th, [this, W]() { if (AGolaFoe* X = W.Get()) BossFinisciEvoluzione(X); else UGameplayStatics::SetGlobalTimeDilation(this, 1.f); }, 0.85f, false);   // ~3 s reali col rallentatore
}

void AGolaGameMode::BossFinisciEvoluzione(AGolaFoe* F) {
	UGameplayStatics::SetGlobalTimeDilation(this, 1.f);
	if (!F || !F->bInEvoluzione) return; const int32 B = F->BrainIdx;
	const float Fr = F->HP / FMath::Max(1.f, F->MaxHP);
	if (Brains.IsValidIndex(B)) { GolaApplicaForma(this, F, B, F->FormaInArrivo); Brains[B].StadioVisto = BossForme(B).Num();
		F->BossTitolo = BossTitolo(B) + (Brains[B].bVagante ? TEXT(", l'Errante") : TEXT("")) + (F->FormaInArrivo == 4 ? TEXT(" — l'Asceso") : TEXT("")); }
	F->HP = F->bVitaPienaInArrivo ? F->MaxHP : FMath::Max(1.f, F->MaxHP * Fr);
	F->bInEvoluzione = false; F->CustomTimeDilation = 1.f; if (F->FormaInArrivo != 1) F->Ricostruisci();
	ShowArea(TEXT("FASE 2"), F->BossName + F->BossTitolo);
	BossBarName = F->BossName + F->BossTitolo;
}

void AGolaGameMode::BossEvolviTana(int32 B, bool bMinerali) {   // requisito raggiunto nella tana: lo vedrai evolvere in combattimento
	if (!Brains.IsValidIndex(B)) return; FBossBrain& Br = Brains[B];
	if (bMinerali) { if (Br.bEvoMinerali) return; Br.bEvoMinerali = true; Br.ElemMin = BossElemMinerale(B); Br.Cristalli = 0; }
	else { if (Br.bEvoMostri) return; Br.bEvoMostri = true; }
	const bool bQui = CurrentFloor >= Br.BlockMin() && CurrentFloor <= Br.BlockMax();
	if (bQui) Msg(bMinerali ? FString::Printf(TEXT("Dal fondo del blocco arriva un bagliore: %s ha divorato i cristalli della sua tana."), *Bosses[B].Name)
		: FString::Printf(TEXT("Il blocco è più silenzioso: %s ha mangiato i mostri attorno alla sua tana."), *Bosses[B].Name));
}

void AGolaGameMode::BossMangiaUmano(AGolaFoe* Boss) {
	if (!Boss) return;
	for (int32 b = 0; b < Brains.Num(); b++) if (Bosses[b].Name == Boss->BossName || Bosses[b].EvolvedName == Boss->BossName) {
		FBossBrain& Br = Brains[b]; Br.Umani++; Boss->ElemExtra |= 1u << 5; Boss->BossTitolo = BossTitolo(b);
		if (Br.Umani == 1 || Br.Umani == 3) Msg(FString::Printf(TEXT("%s divora un uomo. Il buio gli si attacca addosso: il suo Vuoto cresce."), *Boss->BossName));
		return; }
}

void AGolaGameMode::BossSestoPiano(int32 F) {
	for (int32 b = 0; b < Brains.Num(); b++) { FBossBrain& B = Brains[b];
		if (!B.bAlive || Bosses[b].bMini || B.LairFloor > 96 || F != B.SestoPiano()) continue;
		if (B.bInTana || B.bCaccia || B.bTraveling || B.bRoaming || B.bVagante || B.Floor != B.LairFloor) continue;
		const bool bVa = B.Sesto == 0 || (B.Sesto == 1 && FMath::FRand() < 0.35f);   // la prima comparsa è sempre la stessa: la prima volta che arrivi qui
		if (!bVa) continue;
		B.Sesto++; B.Floor = F; B.bRoaming = true; B.RoamT = FMath::FRandRange(150.f, 210.f);   // lo spawn lo fa EnterFloor subito dopo (Brains con Floor == F)
		Msg(FString::Printf(TEXT("Il pavimento trema sotto i piedi. %s è salito fin qui, al sesto piano del suo blocco."), *Bosses[b].Name));
	}
}

void AGolaGameMode::BossTanaCristalli(int32 F) {
	if (F % 10 != 0) return; const int32 B = MajorBrainOf(F); if (B < 0 || !Brains[B].bAlive || Brains[B].bEvoMinerali || Brains[B].Cristalli <= 0) return;
	const int32 E = BossElemMinerale(B); const FLinearColor C = FGolaGear::ElemColore(E);
	int32 Messi = 0;
	for (int32 t = 0; t < 60 && Messi < Brains[B].Cristalli; t++) {
		const FIntPoint T = Lair + FIntPoint(FMath::RandRange(-4, 4), FMath::RandRange(-4, 4)); if (!Walk(T) || T == Lair) continue;
		AActor* X = Prop(CubeMesh, TileToWorld(T, 45.f), FVector(0.35f, 0.35f, 0.9f), C, false); if (!X) continue;
		X->SetActorRotation(FRotator(FMath::FRandRange(-15.f, 15.f), FMath::FRandRange(0.f, 360.f), FMath::FRandRange(-15.f, 15.f)));
		Interactables.Add({ X, FString::Printf(TEXT("cristallo:%d"), B), FString::Printf(TEXT("Cristallo di minerale %s — Raccogli (il padrone lo mangerebbe)"), FGolaGear::ElemNome(E)) });
		Messi++; }
}

/* (13 nov, Brendon) "nel caso tu non riesca a sconfiggerlo lo troverai vagante in uno dei piani": muori mentre combatti un padrone -> torni a Soglia,
   e lui sparisce nel suo blocco GIA' EVOLUTO al livello più alto. A ogni ingresso nel dungeon è in un piano diverso dei suoi 10. */
void AGolaGameMode::BossSconfittaTua(AGolaCharacter* P) {
	AGolaFoe* Bf = ActiveBoss; if (!Bf || Bf->bDead || Bf->bMini || !Brains.IsValidIndex(Bf->BrainIdx)) return;
	FBossBrain& Bv = Brains[Bf->BrainIdx]; if (GolaBakunawa::Fissa(Bv)) return; if (Bv.bVagante || Bv.LairFloor > 96) { bRimescolaVaganti = true; return; }   // Erebo e Nyx non lasciano la loro tana
	const bool bIngaggiato = Bf->HP < Bf->MaxHP * 0.995f || Bf->Barra == 2 || (P && FVector::Dist2D(Bf->GetActorLocation(), P->GetActorLocation()) < 2500.f);
	if (!bIngaggiato) return;
	Bv.bVagante = true; Bv.bEvolved = true; Bv.bEvoMostri = true; Bv.bEvoMinerali = true; if (Bv.ElemMin < 0) Bv.ElemMin = BossElemMinerale(Bf->BrainIdx);
	Bv.bRoaming = false; Bv.bTraveling = false; Bv.bCaccia = false; bRimescolaVaganti = true;
	Msg(FString::Printf(TEXT("%s non ti ha finito. Si è preso quello che voleva ed è sparito nel suo blocco: lo ritroverai evoluto, in un piano qualsiasi."), *Bosses[Bf->BrainIdx].Name));
}

// (13 nov) EVOLUZIONI PROPRIE DEL PADRONE, oltre a quelle in comune (mostri mangiati, cristalli, Discensori divorati).
// Alcuni padroni, a metà della prima barra, corrono verso il loro elemento nella tana e ci restano: se resistono abbastanza
// a lungo senza essere colpiti forte, ottengono l'evoluzione (che si vedrà quando li "uccidi": seconda fase).
// Puoi impedirlo: se gli togli il 12% della vita mentre è immerso, l'immersione si spezza.
//   piano 20 (Bosco): le radici dell'albero al centro — 9 s;   piano 30 (Mare): la marea sulle passerelle — 9 s;   piano 40 (Caldera): la lava della X — 7 s.
struct FGolaRequisitoStato { TWeakObjectPtr<AGolaFoe> Foe; bool bTentato = false; float T = 0.f, HPInizio = 0.f; bool bImmerso = false; };
static TMap<int32, FGolaRequisitoStato> GolaRequisiti;
void GolaBossRequisitoTick(AGolaFoe* F, float Dt) {
	if (!F || F->bDead || F->bInEvoluzione || F->Barra != 1) return;
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F)); if (!GM || !GM->Brains.IsValidIndex(F->BrainIdx) || !GM->Bosses.IsValidIndex(F->BrainIdx)) return;
	FBossBrain& Br = GM->Brains[F->BrainIdx]; const FGolaBossDef& Bd = GM->Bosses[F->BrainIdx];
	if (Br.bVagante || Bd.bMini || GM->CurrentFloor != Bd.LairFloor) return;
	const int32 Blk = Bd.LairFloor / 10 - 1; if (Blk < 1 || Blk > 3) return;
	FGolaRequisitoStato& S = GolaRequisiti.FindOrAdd(F->BrainIdx); if (S.Foe.Get() != F) { S = FGolaRequisitoStato(); S.Foe = F; }
	const FVector C = GM->TileToWorld(GM->Lair, 80.f) - FVector(0, 0, 80); const float Tl = GM->Tile;
	const float Serve = Blk == 3 ? 7.f : 9.f;
	if (!S.bTentato) {
		if (GolaBossPronto(Br) || F->HP > F->MaxHP * 0.5f) return;   // già pronto, o ancora troppo in forze per pensarci
		AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(F, 0)); if (!P || FVector::Dist2D(P->GetActorLocation(), F->GetActorLocation()) > 2500.f) return;
		S.bTentato = true;
		TArray<FVector2D> Posti; if (Blk == 1) Posti.Add(FVector2D(0, 0));
		else if (Blk == 2) { Posti = { FVector2D(5, 0), FVector2D(-5, 0), FVector2D(0, 5), FVector2D(0, -5) }; }
		else { Posti = { FVector2D(4, 3), FVector2D(-4, 3), FVector2D(4, -3), FVector2D(-4, -3) }; }
		FVector Best = C; float BD = FLT_MAX; for (const FVector2D& Pz : Posti) { const FVector W = C + FVector(Pz.X * Tl, Pz.Y * Tl, 0.f); const float Dd = FVector::Dist2D(W, F->GetActorLocation()); if (Dd < BD) { BD = Dd; Best = W; } }
		Best.Z = F->GetActorLocation().Z;
		GM->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation(), FRotator::ZeroRotator, 1.5f, 2.5f, 0.6f);
		F->SetActorLocation(Best, false, nullptr, ETeleportType::TeleportPhysics); F->Stagger(Serve + 0.3f);
		GM->SpawnVFX(Blk == 3 ? TEXT("Colonna_Fuoco") : TEXT("Onda_Urto"), Best, FRotator::ZeroRotator, 2.f, 3.2f, Serve, 30.f);
		S.bImmerso = true; S.T = 0.f; S.HPInizio = F->HP;
		const TCHAR* Cosa = Blk == 3 ? TEXT("balza nella lava e ci affonda fino al petto") : Blk == 2 ? TEXT("si getta nella marea e lascia che l'acqua lo copra") : TEXT("si aggrappa alle radici dell'albero, che gli entrano nella carne");
		GM->Msg(FString::Printf(TEXT("%s %s. Colpiscilo forte prima che finisca, o si prenderà la sua evoluzione."), *F->BossName, Cosa));
		GM->Shout(F, Blk == 3 ? TEXT("Il fuoco mi riconosce.") : Blk == 2 ? TEXT("Il mare non dimentica i suoi figli.") : TEXT("Le radici bevono per me."));
		return; }
	if (!S.bImmerso) return;
	if (S.HPInizio - F->HP >= F->MaxHP * 0.12f) { S.bImmerso = false; F->Stagger(0.f);
		GM->Msg(FString::Printf(TEXT("Hai spezzato l'immersione di %s: questa volta non evolverà."), *F->BossName)); return; }
	S.T += Dt; if (S.T < Serve) return;
	S.bImmerso = false; F->Stagger(0.f); Br.bEvolved = true;
	GM->Msg(FString::Printf(TEXT("%s esce dal suo elemento cambiato. Quando cadrà, si rialzerà diverso."), *F->BossName));
	GM->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation(), FRotator::ZeroRotator, 2.f, 4.f, 1.f);
}

// (Brendon, 13 nov) Il padrone è più veloce di tutti i mostri del suo piano: ogni ~3 s si allinea al più veloce (+12%).
void GolaBossVelocita(AGolaFoe* F) {
	if (!F || F->bDead || !F->GetWorld()) return; float Mx = 0.f;
	for (TActorIterator<AGolaFoe> It(F->GetWorld()); It; ++It) if (!It->bDead && !It->bBoss && !It->bPhantom) Mx = FMath::Max(Mx, It->Def.Speed);
	const float Serve = Mx * 1.12f; if (F->Def.Speed >= Serve) return;
	F->Def.Speed = Serve; if (UCharacterMovementComponent* CM = F->GetCharacterMovement()) CM->MaxWalkSpeed = FMath::Max(CM->MaxWalkSpeed, Serve);
}
