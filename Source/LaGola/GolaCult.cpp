// LA SETTA DELLA TERZA CAMPANA — catena di storia giocabile:
//  1) In città: prendi uno dei due incappucciati mentre scappa -> CAMPANA D'OSSIDIANA.
//  2) Piano 50: un muro con una campana incisa. Con la campana si apre: BASE NASCOSTA. Ti aspettano: scontro (incappucciati + il Campanaro).
//     Dopo: 3 indizi sull'altare -> portano al cimitero di Soglia.
//  3) Cimitero: lapide senza nome -> COVO. Scontro, la Badessa Velata. Provi a fermarli ma non ci riesci: la Badessa fugge.
//     3 indizi nuovi (sempre più vicini a casa tua). Dove faranno il rito non lo sai.
//  4) Piano 75: lo scopri solo quando ci arrivi. CUTSCENE: il sacrificio di massa (raccontato per allusioni) e l'evocazione di NYX, Madre della Notte. Scontro.
#include "GolaTraccia.h"
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaNinna.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Animation/SkeletalMeshActor.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GolaAudio.h"
void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

namespace {
	const FVector GOS[3] = { FVector(0, 0, 0), FVector(160000.f, 0.f, 0.f), FVector(200000.f, 0.f, 0.f) };   // 1 base (piano 50), 2 covo (sotto il cimitero)
	const TCHAR* GIndizi[7] = { TEXT(""),
		TEXT("Un registro di nomi, tutti cancellati tranne gli ultimi. Accanto a ogni nome un piano della Gola, sempre più profondo. In fondo, a mano: «La terza campana suonerà a Soglia. La campana muta ci aspetta tra i morti.»"),
		TEXT("Una mappa di Soglia disegnata col sale nero. Il cimitero è cerchiato tre volte. Sotto c'è scritto: «Dove nessuno porta più fiori.»"),
		TEXT("Una lettera mai spedita: «Sorella Badessa, il Campanaro tiene la porta del cinquantesimo. Quando i sacrifici saranno abbastanza, la Notte aprirà gli occhi. Non dite niente ai fedeli di quanti ne servono.»"),
		TEXT("Disegni di una culla. Tanti, tutti uguali, tutti fatti da mani diverse. Sotto ognuno: «Lui dorme dove nessuno spazza.»"),
		TEXT("Un libro di nascite di Soglia, strappato. È rimasta una sola pagina, di nove lune fa. Il nome è stato graffiato via, ma l'indirizzo no: è il tuo quartiere."),
		TEXT("Un biglietto bagnato: «Quando la casa sarà marcia abbastanza, aprirà gli occhi. La sorella veglia, senza sapere cosa veglia. Lasciatela fare.»") };
}

// ---------------------------------------------------------------- 1) LA CAMPANA D'OSSIDIANA
bool AGolaGameMode::SettaPrendi(AGolaCharacter* P) {
	if (!P || Flags.Contains(TEXT("campana_ossidiana")) || !bCultFleeing) return false;   // si prende solo mentre scappano: devi raggiungerli (meglio a cavallo)
	Flags.Add(TEXT("campana_ossidiana")); GolaSfx2D(this, TEXT("Colpo_Metallo"), 0.9f, 0.6f);
	Msg(TEXT("Afferri il cappuccio: la figura si divincola e sparisce nei vicoli. Ti resta in mano una piccola CAMPANA D'OSSIDIANA, fredda, senza batacchio. Ha inciso un numero: 50."));
	for (FGolaCultist& C : Cult) if (C.A.IsValid()) C.A->Destroy(); Cult.Empty(); CultT = 600.f; return true;
}

// ---------------------------------------------------------------- 2) IL MURO DEL PIANO 50
void AGolaGameMode::SettaPiano(int32 F) {
	if (F == 50 && !Flags.Contains(TEXT("setta_base_fatta"))) {
		const FIntPoint T = RandomWalkable(); AActor* M = Prop(CubeMesh, TileToWorld(T, 150), FVector(2.4f, 0.4f, 3.f), FLinearColor(0.12f, 0.1f, 0.11f));
		if (M) Interactables.Add({M, TEXT("setta_muro"), TEXT("Un muro con una campana incisa")}); }
	if (F == 75 && Flags.Contains(TEXT("setta_covo_fatto")) && !Flags.Contains(TEXT("nyx_evocata"))) { FTimerHandle Th; GetWorldTimerManager().SetTimer(Th, [this]() { if (CurrentFloor == 75) CutsceneEvocazione(); }, 2.f, false); }
}

FGolaMobDef AGolaGameMode::SettaMob(int32 Tipo) const {   // 0 incappucciato, 1 tiratore, 2 Campanaro, 3 Badessa
	FGolaMobDef G; G.Fam = EGolaFam::Demone; G.Tint = FLinearColor(0.08f, 0.04f, 0.05f); G.Wits = 2; G.XP = 40;
	G.Name = Tipo == 2 ? TEXT("Il Campanaro") : Tipo == 3 ? TEXT("La Badessa Velata") : TEXT("Incappucciato della Setta");
	G.HP = Tipo == 2 ? 1800 : Tipo == 3 ? 2600 : Tipo == 1 ? 160 : 240; G.Speed = Tipo >= 2 ? 360 : 430; G.Scale = Tipo >= 2 ? 1.25f : 1.f;
	FGolaAttackDef A; A.Damage = Tipo >= 2 ? 45 : 22; A.Range = 170; A.Windup = 0.55f; A.Cooldown = 1.2f; G.Attacks.Add(A);
	if (Tipo == 1 || Tipo == 3) { FGolaAttackDef Pr; Pr.Kind = EGolaAtk::Proiettile; Pr.Damage = Tipo == 3 ? 40 : 18; Pr.Range = 1400; Pr.Windup = 0.6f; Pr.Cooldown = 2.2f; G.Attacks.Add(Pr); }
	if (Tipo >= 2) { FGolaAttackDef On; On.Kind = EGolaAtk::Onda; On.Damage = 55; On.Range = 450; On.Windup = 1.2f; On.Cooldown = 5.f; G.Attacks.Add(On); }
	return G;
}

void AGolaGameMode::EnterSetta(int32 Q) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P || Q < 1 || Q > 2) return;
	const FVector Back = P->GetActorLocation() + FVector(0, 0, 40);
	if (InInterior()) ExitInterior();
	InteriorKind = Q == 1 ? TEXT("setta_base") : TEXT("setta_covo"); InteriorReturn = Back; SettaFoes.Empty();
	const FVector O = GOS[Q]; auto Add = [&](AActor* X) { if (X) InteriorActors.Add(X); return X; };
	const FLinearColor Pietra(0.14f, 0.12f, 0.13f), Rosso(0.35f, 0.05f, 0.05f);
	Add(Prop(CubeMesh, O + FVector(0, 0, -20), FVector(30.f, 22.f, 0.4f), Pietra)); Add(Prop(CubeMesh, O + FVector(0, 0, 700), FVector(30.f, 22.f, 0.4f), Pietra));
	for (int32 s = 0; s < 4; s++) { const bool bX = s < 2; const float Sg = (s % 2) ? 1.f : -1.f; Add(Prop(CubeMesh, O + (bX ? FVector(Sg * 1500.f, 0, 340) : FVector(0, Sg * 1100.f, 340)), bX ? FVector(0.6f, 22.f, 7.f) : FVector(30.f, 0.6f, 7.f), Pietra)); }
	AActor* Alt = Add(Prop(CubeMesh, O + FVector(0, 800, 60), FVector(3.f, 1.4f, 1.2f), Rosso));   // l'altare
	for (int32 k = 0; k < 8; k++) Add(Prop(CylMesh, O + FVector(-1200 + k * 340, 950, 80), FVector(0.15f, 0.15f, 1.f), FLinearColor(0.9f, 0.85f, 0.7f)));   // candele
	{ APointLight* L = GetWorld()->SpawnActor<APointLight>(O + FVector(0, 600, 350), FRotator::ZeroRotator); if (L) { L->PointLightComponent->SetIntensity(7000); L->PointLightComponent->SetAttenuationRadius(3500); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.25f, 0.2f)); InteriorActors.Add(L); } }
	AActor* Ex = Add(Prop(CubeMesh, O + FVector(0, -1050, 120), FVector(2.f, 0.3f, 2.4f), FLinearColor(0.08f, 0.07f, 0.07f))); if (Ex) Interactables.Add({Ex, TEXT("setta_esci"), TEXT("Torna indietro")});
	(void)Alt;
	// LO SCONTRO: ti aspettavano
	auto Spawn = [&](int32 Tipo, const FVector& At) { const FGolaMobDef G = SettaMob(Tipo); AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
		if (!F) return; F->Init(G, Q == 1 ? 50 : 55, Tipo >= 2); F->bHostile = true; F->FinishSpawning(FTransform(At)); InteriorActors.Add(F); FloorActors.Add(F); SettaFoes.Add(F); };
	const int32 NInc = Q == 1 ? 8 : 6;
	for (int32 k = 0; k < NInc; k++) Spawn(k % 3 == 2 ? 1 : 0, O + FVector(-1100 + k * (2200.f / NInc), 300 + (k % 2) * 250, 120));
	Spawn(Q == 1 ? 2 : 3, O + FVector(0, 650, 140));
	P->SetActorLocation(O + FVector(0, -850, 120));
	ShowArea(Q == 1 ? TEXT("LA BASE DELLA SETTA") : TEXT("IL COVO DELLA TERZA CAMPANA"), Q == 1 ? TEXT("piano 50 — dietro il muro della campana") : TEXT("sotto il cimitero di Soglia"));
	Msg(Q == 1 ? TEXT("Il Campanaro: «Ti abbiamo sentito scendere. Ogni passo, un rintocco. Fratelli: la porta deve restare chiusa.»")
	           : TEXT("La Badessa Velata: «Sei arrivato fin qui seguendo le briciole che abbiamo lasciato cadere? Allora sei in ritardo come tutti.»"));
	GolaSfx2D(this, TEXT("Boss"), 0.9f, 0.8f);
}

void AGolaGameMode::SettaTick(float Dt, AGolaCharacter* P) {
	if (!InteriorKind.StartsWith(TEXT("setta_")) || !P) return;
	const int32 Q = InteriorKind == TEXT("setta_base") ? 1 : 2; const FString Done = Q == 1 ? TEXT("setta_base_fatta") : TEXT("setta_covo_fatto");
	// la Badessa non si lascia uccidere: sotto un terzo della vita fugge (provi a fermarli, ma non ci riesci)
	for (const TWeakObjectPtr<AGolaFoe>& W : SettaFoes) if (AGolaFoe* F = W.Get()) if (!F->bDead && F->Def.Name == TEXT("La Badessa Velata") && F->HP < F->MaxHP * 0.33f) {
		SpawnVFX(TEXT("Sfera"), F->GetActorLocation(), FRotator::ZeroRotator, 0.4f, 3.f, 0.5f); F->Destroy();
		Msg(TEXT("La Badessa sorride sotto il velo, alza le braccia e si sbriciola in sale nero. La sua voce resta nella stanza: «Troppo tardi, figlio di Soglia. Troppo tardi da nove lune.»")); }
	int32 Vivi = 0; for (const TWeakObjectPtr<AGolaFoe>& W : SettaFoes) if (W.IsValid() && !W->bDead) Vivi++;
	if (Vivi > 0 || Flags.Contains(Done)) return;
	Flags.Add(Done); AddOnore(4, TEXT("hai spezzato una cellula della setta"));
	const FVector O = GOS[Q];
	for (int32 i = 0; i < 3; i++) { const int32 Ix = (Q - 1) * 3 + i + 1; AActor* D = Prop(CubeMesh, O + FVector(-500 + i * 500, 800, 140), FVector(0.5f, 0.35f, 0.08f), FLinearColor(0.85f, 0.8f, 0.65f), false);
		if (D) { InteriorActors.Add(D); Interactables.Add({D, FString::Printf(TEXT("indizio:%d"), Ix), TEXT("Carte sull'altare — Leggi")}); } }
	Msg(Q == 1 ? TEXT("L'ultimo incappucciato cade. Sull'altare restano delle carte.") : TEXT("È finita, qui. Ma la Badessa è scappata, e con lei il rito. Sull'altare restano delle carte."));
	if (Q == 1) Flags.Add(TEXT("setta_lapide"));   // gli indizi portano al cimitero
}

FString AGolaGameMode::SettaIndizio(int32 i) { return GIndizi[FMath::Clamp(i, 1, 6)]; }

// la lapide nel cimitero di Soglia (compare dopo la base del piano 50)
void AGolaGameMode::SettaCitta() {
	if (!Flags.Contains(TEXT("setta_lapide")) || Flags.Contains(TEXT("setta_covo_fatto"))) return;
	const FVector* C = CityDoors.Find(TEXT("cimitero")); if (!C) return;
	AActor* L = Prop(CubeMesh, *C + FVector(300, 400, 60), FVector(0.6f, 0.2f, 1.1f), FLinearColor(0.3f, 0.3f, 0.32f));
	if (L) Interactables.Add({L, TEXT("setta_lapide"), TEXT("Una lapide senza nome, con una campana incisa")});
}

// ---------------------------------------------------------------- 4) PIANO 75: L'EVOCAZIONE
void AGolaGameMode::CutsceneEvocazione() {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P || CutLine >= 0) return;
	Flags.Add(TEXT("nyx_evocata"));
	const FVector PL = P->GetActorLocation(); const FVector Fw = FRotator(0, P->GetControlRotation().Yaw, 0).Vector(); CutCentro = PL + Fw * 1100.f; CutCentro.Z = PL.Z - 80.f;
	P->GetCharacterMovement()->DisableMovement();
	USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/LaGola/Creatures/Cittadino_3/SK_Cittadino_3.SK_Cittadino_3"));
	CutFigure.Empty();
	for (int32 k = 0; k < 40; k++) { const float A = k / 40.f * 2.f * PI; const float R = k < 20 ? 520.f : 760.f; const FVector L = CutCentro + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0);
		AActor* X = nullptr;
		if (SK) if (ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(L, FRotator(0, FMath::RadiansToDegrees(A) + 90.f, 0))) { SA->GetSkeletalMeshComponent()->SetSkeletalMesh(SK); SA->GetSkeletalMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); GolaGroundRig(SA, 0.f); TintByName(SA->GetSkeletalMeshComponent(), BaseMat, 9000 + k, FLinearColor(0.08f, 0.04f, 0.05f)); X = SA; }
		if (!X) X = Prop(CylMesh, L + FVector(0, 0, 90), FVector(0.4f, 0.4f, 1.8f), FLinearColor(0.08f, 0.04f, 0.05f), false);
		if (X) { FloorActors.Add(X); CutFigure.Add(X); } }
	if (AActor* Al = Prop(CubeMesh, CutCentro + FVector(0, 0, 50), FVector(2.f, 2.f, 1.f), FLinearColor(0.3f, 0.05f, 0.05f), false)) FloorActors.Add(Al);
	CutLine = 0; CutT = 0.f; GolaSfx2D(this, TEXT("Boss"), 0.7f, 0.5f);
}
const TCHAR* AGolaGameMode::CutTesto(int32 L) {
	static const TCHAR* T[] = {
		TEXT("Al centro del piano c'è una luce che non viene da nessuna parte."),
		TEXT("Sono decine, poi centinaia. Tonache nere in cerchio, le mani nelle mani. La Badessa Velata canta."),
		TEXT("Uno alla volta si inginocchiano davanti all'altare. Uno alla volta non si rialzano più."),
		TEXT("Il sale sotto di loro diventa nero. Il canto continua anche quando restano in pochi."),
		TEXT("L'ultima a inginocchiarsi è la Badessa. Ti guarda. Sorride."),
		TEXT("Il sole nero del piano trema. Qualcosa lo tiene tra i denti."),
		TEXT("RAHU, IL DIVORATORE DI SOLI") };
	return T[FMath::Clamp(L, 0, 6)];
}
void AGolaGameMode::CutsceneTick(float Dt, AGolaCharacter* P) {
	if (CutLine < 0 || !P) return; CutT += Dt;
	if (CutLine >= 2 && CutLine <= 4) {   // le figure cadono una dopo l'altra (si inginocchiano e restano a terra: niente sangue, niente dettagli)
		const int32 Giu = FMath::Clamp((int32)(((CutLine - 2) * 4.f + CutT) / 12.f * CutFigure.Num()), 0, CutFigure.Num());
		for (int32 k = 0; k < Giu; k++) if (AActor* X = CutFigure[k].Get()) { const FRotator R = X->GetActorRotation(); if (FMath::Abs(R.Roll) < 80.f) { X->SetActorRotation(FRotator(R.Pitch, R.Yaw, 85.f)); X->AddActorWorldOffset(FVector(0, 0, -60)); } } }
	if (CutT >= (CutLine == 6 ? 2.5f : 4.f)) { CutT = 0.f; CutLine++;
		if (CutLine == 5) { SpawnVFX(TEXT("Sfera"), CutCentro + FVector(0, 0, 200), FRotator::ZeroRotator, 1.f, 8.f, 1.5f); DarkT = 8.f; GolaSfx2D(this, TEXT("Esplosione"), 1.f, 0.5f); }
		if (CutLine == 7) { CutLine = -1; P->GetCharacterMovement()->SetMovementMode(MOVE_Walking); SpawnNyx(); } }
}
void AGolaGameMode::SpawnNyx() { SpawnRahu(); }   // (vecchio nome) la setta al piano 75 non evoca Nyx: evoca RAHU
// RAHU, IL DIVORATORE DI SOLI: il dio che la setta della terza campana adora. Una testa immortale che inghiotte la luce (le eclissi).
// Nyx ed Erebo sono gli dei DELLA GOLA, a casa loro al piano 100; Rahu è uno straniero che la setta chiama dentro, per bere quello che resta.
void AGolaGameMode::SpawnRahu() {
	FGolaBossDef B; B.Name = TEXT("Rahu, il Divoratore di Soli"); B.EvolvedName = TEXT("Rahu dell'Eclissi"); B.LairFloor = 75; B.bMini = false;
	FGolaMobDef& M = B.Mob; M.Name = TEXT("Rahu"); M.Fam = EGolaFam::Demone; M.HP = 3200; M.Speed = 380; M.Scale = 3.0f; M.Tint = FLinearColor(0.35f, 0.36f, 0.4f); M.Aura = FLinearColor(0.9f, 0.15f, 0.05f); M.XP = 14000; M.Wits = 3;
	auto At2 = [](EGolaAtk K, float D, float W, float R, float C) { FGolaAttackDef A; A.Kind = K; A.Damage = D; A.Windup = W; A.Range = R; A.Cooldown = C; return A; };
	M.Attacks = { At2(EGolaAtk::Normale, 170, 0.6f, 340, 1.3f),        // il morso
		At2(EGolaAtk::Proiettile, 130, 0.7f, 2200, 1.5f),                // i raggi rossi dagli occhi
		At2(EGolaAtk::Onda, 210, 1.4f, 750, 4.f),                        // l'eclissi che si allarga
		At2(EGolaAtk::Imparabile, 340, 1.7f, 480, 6.f) };                // inghiottire
	B.EvolvedAttacks = M.Attacks;
	const FVector At = CutCentro + FVector(0, 0, 220);
	AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!F) return;
	F->InitBoss(B, 75); F->FinishSpawning(FTransform(At)); FloorActors.Add(F); ActiveBoss = F; BossBarName = F->BossName; RahuF = F; bRahuEclissi = false;
	Msg(TEXT("Il sole del piano diventa nero, come morso. Sopra il cerchio dei morti si apre una bocca grande come il cielo, e sopra la bocca due occhi rossi. Non c'è un corpo: solo una testa coronata."));
}
AGolaFoe* AGolaGameMode::SpawnNyxAt(const FVector& At, int32 Piano) {
	FGolaBossDef B; B.Name = TEXT("Nyx, Madre della Notte"); B.EvolvedName = B.Name; B.LairFloor = Piano; B.bMini = false;
	FGolaMobDef& M = B.Mob; M.Name = TEXT("Nyx"); M.Fam = EGolaFam::Spirito; M.HP = Piano >= 100 ? 9000 : 2600; M.Speed = 400; M.Scale = 2.6f; M.Tint = FLinearColor(0.05f, 0.05f, 0.12f); M.Aura = FLinearColor(0.2f, 0.1f, 0.5f); M.XP = Piano >= 100 ? 20000 : 12000; M.Wits = 3;
	auto At2 = [](EGolaAtk K, float D, float W, float R, float C) { FGolaAttackDef A; A.Kind = K; A.Damage = D; A.Windup = W; A.Range = R; A.Cooldown = C; return A; };
	const float Mul = Piano >= 100 ? 1.6f : 1.f;
	M.Attacks = { At2(EGolaAtk::Normale, 160 * Mul, 0.6f, 320, 1.4f), At2(EGolaAtk::Onda, 200 * Mul, 1.4f, 700, 4.f), At2(EGolaAtk::Proiettile, 120 * Mul, 0.7f, 2000, 1.6f), At2(EGolaAtk::Imparabile, 320 * Mul, 1.6f, 450, 6.f) };
	B.EvolvedAttacks = M.Attacks;
	AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!F) return nullptr;
	F->InitBoss(B, Piano); F->FinishSpawning(FTransform(At)); FloorActors.Add(F); CoppiaNyx = F; return F;
}

// ---------------------------------------------------------------- EREBO E NYX, PIANO 100
// Lui l'Oscurità, lei la Notte: amanti, nessun legame di sangue. Il buio della Gola è il loro. Si combattono insieme;
// quando uno dei due cade, l'altro impazzisce di dolore (più forte, più veloce). Morti entrambi, la luce torna nella Gola. Dopo di loro resta solo il fratello.
extern bool GolaArenaAttiva();
extern bool GolaStanzaBossDentro(const FVector& L);
extern bool GolaConfermaCanto(AGolaGameMode* GM, AGolaCharacter* P, bool bRestaNyx);

namespace {
	// Stato transitorio sul superstite. Il corpo dell'altra divinità può già essere sparito.
	const FName GcLuttoVisto(TEXT("Gola.Canto.Lutto"));
	const FName GcPremutoO(TEXT("Gola.Canto.Tastiera"));
	const FName GcPremutoPad(TEXT("Gola.Canto.Pad"));
	const TCHAR* const GcCantaNyx = TEXT("Canta con Nyx e resta con lei  ·  Tieni [O] o [B/Cerchio] per 1 s");
	const TCHAR* const GcCantaErebo = TEXT("Canta per Erebo e resta con lui  ·  Tieni [O] o [B/Cerchio] per 1 s");

	bool GcPuoCantare(EGolaSesso MzSesso, bool bRestaNyx)
	{
		return MzSesso == EGolaSesso::Neutro ||
			(bRestaNyx ? MzSesso == EGolaSesso::Maschile : MzSesso == EGolaSesso::Femminile);
	}

	void GcNascondiCanto(AGolaCharacter* P)
	{
		if (P && (P->LastMsg == GcCantaNyx || P->LastMsg == GcCantaErebo))
		{
			P->LastMsg.Empty();
			P->LastMsgT = 0.f;
		}
	}

	bool GcCantoTick(AGolaGameMode* GM, AGolaCharacter* P, AGolaFoe* MzVivo, bool bRestaNyx)
	{
		APlayerController* MzPC = P ? Cast<APlayerController>(P->GetController()) : nullptr;
		const TCHAR* MzInvito = bRestaNyx ? GcCantaNyx : GcCantaErebo;
		const bool bMzVisibile = P && P->LastMsg == MzInvito && P->LastMsgT > 0.f;
		if (!P || !MzPC || P->HP <= 0.f || P->DeathFx > 0.f || P->bAttacking || P->UIState != 3 || P->bCreatorOpen ||
			GM->bPaused || GM->MenuKind != 0 || GM->InDialogue() || P->bSkillsOpen || GM->QteAttivo() ||
			GolaArenaAttiva() || !MzVivo->Tags.Contains(GcLuttoVisto) || MzVivo->HP <= 0.f || MzVivo->bInEvoluzione ||
			!GolaStanzaBossDentro(P->GetActorLocation()) || !GcPuoCantare(P->Look.Sesso, bRestaNyx) ||
			!GolaSetteVersi(GM) || (!bMzVisibile && P->LastMsgT > 0.f && !P->LastMsg.IsEmpty()))
		{
			MzVivo->Tags.Remove(GcPremutoO);
			MzVivo->Tags.Remove(GcPremutoPad);
			GcNascondiCanto(P);
			return false;
		}

		// Mostra il comando senza reinserirlo nel diario a ogni fotogramma.
		if (!bMzVisibile) P->LastMsg = MzInvito;
		P->LastMsgT = 1.1f;
		auto MzConferma = [&](const FKey& MzTasto, FName MzSegno) {
			if (!bMzVisibile || MzPC->IsInputKeyDown(EKeys::Gamepad_LeftShoulder) ||
				!MzPC->IsInputKeyDown(MzTasto))
			{
				MzVivo->Tags.Remove(MzSegno);
				return false;
			}
			if (MzPC->WasInputKeyJustPressed(MzTasto)) MzVivo->Tags.AddUnique(MzSegno);
			return MzVivo->Tags.Contains(MzSegno) && MzPC->GetInputKeyTimeDown(MzTasto) >= 1.f;
		};
		if (!MzConferma(EKeys::O, GcPremutoO) && !MzConferma(EKeys::Gamepad_FaceButton_Right, GcPremutoPad))
			return false;

		// Consumare la pressione prima del congedo. Anche un rifiuto richiede un nuovo gesto.
		MzVivo->Tags.Remove(GcPremutoO);
		MzVivo->Tags.Remove(GcPremutoPad);
		GcNascondiCanto(P);
		return GolaConfermaCanto(GM, P, bRestaNyx);
	}
}

void AGolaGameMode::CoppiaInizia(AGolaFoe* Erebo, const FVector& At) {
	Flags.Remove(TEXT("duello_nyx")); Flags.Remove(TEXT("duello_erebo"));
	CoppiaErebo = Erebo; bCoppiaLutto = false;
	CoppiaNyx.Reset();
	if (!SpawnNyxAt(At + FVector(400, 300, 0), 100))
	{
		Msg(TEXT("Nyx non è apparsa. Torna al piano per riprovare il duello."));
		return;
	}
	Msg(TEXT("Gli dei della Gola sono a casa: un uomo fatto di buio e una donna fatta di notte. Lei gli posa la testa sulla spalla. Lui ti guarda come si guarda una candela da spegnere."));
	if (Flags.Contains(TEXT("rahu_sconfitto"))) Msg(TEXT("Nyx: «Hai battuto lo straniero che la setta ci aveva portato in casa. Grazie, Portatore. Adesso tocca a te.»"));
}
void AGolaGameMode::CoppiaTick(float Dt, AGolaCharacter* P) {
	// piano 75: RAHU. A metà vita fa l'ECLISSI (buio, più veloce, più forte). Sconfitto, la testa non muore: si ritira nel sole nero.
	if (CurrentFloor == 75) if (AGolaFoe* R = RahuF.Get()) {
		if (!R->bDead && !bRahuEclissi && R->HP < R->MaxHP * 0.5f) { bRahuEclissi = true; DarkT = 10.f; R->Def.Speed *= 1.25f; for (FGolaAttackDef& A : R->Def.Attacks) A.Damage *= 1.3f;
			SpawnVFX(TEXT("Sfera"), R->GetActorLocation() + FVector(0, 0, 300), FRotator::ZeroRotator, 1.f, 9.f, 2.f); GolaSfx2D(this, TEXT("Boss"), 0.9f, 0.4f);
			Msg(TEXT("ECLISSI. Rahu inghiotte il sole nero del piano: per dieci secondi c'è solo il rosso dei suoi occhi.")); }
		if (R->bDead && !Flags.Contains(TEXT("rahu_sconfitto"))) { Flags.Add(TEXT("rahu_sconfitto")); RahuF = nullptr;
			Msg(TEXT("La testa di Rahu rotola tra i morti della setta, ride, e si scioglie nel sole nero. «Una testa non muore, Portatore. Ci rivedremo alla prossima eclissi.»")); } }
	if (CurrentFloor != 100) return;
	if (Flags.Contains(TEXT("ninna_nyx")) || Flags.Contains(TEXT("ninna_erebo"))) return;
	AGolaFoe* E = CoppiaErebo.Get(); AGolaFoe* N = CoppiaNyx.Get();
	const bool bE = E && !E->bDead, bN = N && !N->bDead;
	if (!bCoppiaLutto && (CoppiaErebo.IsValid() || CoppiaNyx.IsValid()) && bE != bN) {   // ne è caduto uno: il lutto
		bCoppiaLutto = true; AGolaFoe* Viva = bE ? E : N;
		// Una mancata comparsa o un attore rimosso non valgono come morte.
		if (E && N && E->bDead != N->bDead && !GolaArenaAttiva()) Viva->Tags.AddUnique(GcLuttoVisto);
		Viva->Def.Speed *= 1.3f; for (FGolaAttackDef& A : Viva->Def.Attacks) { A.Damage *= 1.5f; A.Cooldown *= 0.75f; } Viva->HP = FMath::Min(Viva->MaxHP, Viva->HP + Viva->MaxHP * 0.3f);
		if (ActiveBoss != Viva) { ActiveBoss = Viva; BossBarName = Viva->BossName; }
		Msg(bE ? TEXT("Erebo s'inginocchia accanto a lei. Non urla. Il buio intorno diventa così fitto che senti la sua mano stringerti il cuore. «Tu mi hai tolto la Notte.»")
			: TEXT("Nyx tiene la testa di Erebo in grembo e canta una ninna nanna senza parole. Poi alza gli occhi su di te, e non sono più occhi. «Ora tocca a te, Portatore.»")); }
	if (bCoppiaLutto && bE != bN && !Flags.Contains(TEXT("coppia_morta"))) {
		// bN identifica Nyx (Sacra). Se rimane Erebo (Vuoto) vale false.
		if (GcCantoTick(this, P, bN ? N : E, bN)) return;
	} else if (bCoppiaLutto) {
		GcNascondiCanto(P);
	}
	if ((bCoppiaLutto || (E && N)) && !bE && !bN && !Flags.Contains(TEXT("coppia_morta"))) {   // morti tutti e due: la Gola torna a vedere
		if (GolaArenaAttiva() || !Flags.Contains(TEXT("duello_nyx")) || !Flags.Contains(TEXT("duello_erebo"))) return;
		GolaTraccia(TEXT("padroni_sconfitti 100"));
		Flags.Add(TEXT("coppia_morta")); GolaMoodRefresh();
		Msg(TEXT("Il buio si strappa come un velo. Per la prima volta la Gola è piena di luce, fino in fondo. E in fondo, da qualche parte, ride un bambino."));
	}
}
