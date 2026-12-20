// ============================================================================
//  IL FINALE (6 nov 2026, idea di Brendon)
//  Dopo Erebo e Nyx (piano 100) si scende al PIANO 101, il fondo: lì c'è Abel, il fratellino, Signore dello Xilabà.
//  FASE 1 (piano 101): lo scontro con Abel. A un terzo della vita rivela la verità: la parte finale della Gola è un GIGANTE
//    addormentato, e lui lo sta risvegliando per dominare il mondo. Ha infettato tutto il villaggio: sono suoi servi. Abel sale.
//  IL VILLAGGIO: torni a Soglia e tutti, abitanti e NPC, ti attaccano. Devi sconfiggerli tutti.
//    Il superstite dipende dall'indagine. Tra i servi può tornare soltanto la prima vittima.
//  FASE 2 (fuori): Abel tira fuori il gigante dalla Gola. Scontro a TASTI A TEMPO (quick time event): devi ucciderlo.
//  FASE 3 (fuori, dentro il gigante): gli entri dentro, lo squarci da dentro, gli dai fuoco. Abel esce fuori: lo finisci, e muore.
//  Poi, se Mira è stata pugnalata, muore tra le tue braccia ricordandoti la zuppa.
// ============================================================================
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaAudio.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace {
	const FVector GOF(240000.f, 0.f, 0.f);   // il fondo (piano 101)
	const FVector GOG(280000.f, 0.f, 0.f);   // dentro il gigante
	FGolaAttackDef FinAtk(EGolaAtk K, float D, float W, float R, float C) { FGolaAttackDef A; A.Kind = K; A.Damage = D; A.Windup = W; A.Range = R; A.Cooldown = C; return A; }
}

#include "GolaTraccia.h"
#include "GolaNinna.h"
#include "GolaFamigliaFinale.inl"

bool GolaVarnCrea(AGolaGameMode* GM, const FVector& Base);
bool GolaVarnPosa(AGolaGameMode* GM, const FVector& Base);
void GolaVarnFine(AGolaGameMode* GM);
void GolaVarnPrepara(AGolaGameMode* GM);

extern AActor* GolaMiraFondo(AGolaGameMode* GM, const FVector& Suolo, bool bRipresa);
extern void GolaMiraSaluto(AGolaGameMode* GM, AGolaCharacter* P);
extern bool GolaArenaAttiva();
extern bool GolaStanzaBossDentro(const FVector& L);

bool GolaConfermaCanto(AGolaGameMode* GM, AGolaCharacter* P, bool bRestaNyx)
{
	if (!GM || !P || P->HP <= 0.f || GM->CurrentFloor != 100 || GM->FinFase != 0 ||
		!GM->bLairOpen || !GM->bCoppiaLutto || !GolaSetteVersi(GM) || GolaArenaAttiva() ||
		!GolaStanzaBossDentro(P->GetActorLocation()) || GM->Flags.Contains(TEXT("coppia_morta")) ||
		GM->Flags.Contains(TEXT("ninna_nyx")) || GM->Flags.Contains(TEXT("ninna_erebo"))) return false;
	const EGolaSesso Sesso = P->Look.Sesso;
	if (Sesso != EGolaSesso::Neutro && Sesso != (bRestaNyx ? EGolaSesso::Maschile : EGolaSesso::Femminile)) return false;
	const int32 Indice = GM->MajorBrainOf(100);
	AGolaFoe* Vivo = bRestaNyx ? GM->CoppiaNyx.Get() : GM->CoppiaErebo.Get();
	AGolaFoe* Caduto = bRestaNyx ? GM->CoppiaErebo.Get() : GM->CoppiaNyx.Get();
	if (!GM->Brains.IsValidIndex(Indice) || !Vivo || Vivo->bDead || Vivo->HP <= 0 ||
		!Vivo->Tags.Contains(FName(TEXT("Gola.Canto.Lutto"))) ||
		!GM->Flags.Contains(bRestaNyx ? TEXT("duello_erebo") : TEXT("duello_nyx")) || (Caduto && !Caduto->bDead)) return false;
	const FString Patto = bRestaNyx ? TEXT("ninna_nyx") : TEXT("ninna_erebo");
	GM->Flags.Add(Patto);
	GM->Brains[Indice].bAlive = false;
	GM->ActiveBoss = nullptr;
	GM->BossBarName.Empty();
	GM->CoppiaErebo.Reset();
	GM->CoppiaNyx.Reset();
	GM->bCoppiaLutto = false;
	Vivo->bHostile = false;
	Vivo->Destroy();  // congedo, senza bottino o seconda uccisione
	P->SetActorLocation(GM->TileToWorld(GM->Lair, 140.f), false, nullptr, ETeleportType::TeleportPhysics);
	GM->ShowArea(bRestaNyx ? TEXT("IL CANTO DI NYX") : TEXT("IL CANTO DI EREBO"), GolaVerso(7));
	GM->Msg(TEXT("Il gigante dorme. Raggiungi il gancio e scendi da Abel."));
	GolaTraccia(Patto);
	GM->SaveGame(TEXT("ninna_nanna"));
	return true;
}

namespace GolaEpilogo
{
	bool Canto(const AGolaGameMode* GM)
	{
		return GolaSetteVersi(GM) && (GM->Flags.Contains(TEXT("ninna_nyx")) != GM->Flags.Contains(TEXT("ninna_erebo")));
	}

	bool Offerta(const AGolaGameMode* GM)
	{
		return GM->World.Onore <= -60.f && GM->World.AsseGola >= 60.f && !Canto(GM);
	}

	void Dialogo(AGolaGameMode* GM, const TCHAR* Id, const TCHAR* Chi, const TCHAR* Frase,
		const TCHAR* Prima, const TCHAR* Seconda = nullptr)
	{
		GM->CurDlg = FGolaDialogue();
		GM->CurDlg.Id = Id;
		FGolaNode Nodo;
		Nodo.Speaker = Chi;
		Nodo.Line = Frase;
		FGolaChoice A;
		A.Text = Prima;
		Nodo.Choices.Add(A);
		if (Seconda)
		{
			FGolaChoice B;
			B.Text = Seconda;
			Nodo.Choices.Add(B);
		}
		GM->CurDlg.Nodes.Add(Nodo);
		GM->DlgNode = 0;
	}

	void Seconda(AGolaGameMode* GM, AGolaFoe* A)
	{
		GM->FinPasso = 2;
		GM->FinT = 0.f;
		GM->Flags.Add(TEXT("fin_ombra"));
		UE_LOG(LogTemp, Display, TEXT("[EPILOGO] sonno seconda_fase"));
		A->BossName = TEXT("Abel, la voce nel buio");
		GM->BossBarName = A->BossName;
		A->HP = A->MaxHP / 3.f;
		A->Def.Speed *= 1.18f;
		// Conservare gli indici dell'attacco già in corso. Cambiano le finestre
		// di recupero. Si aggiunge un'onda con un preavviso riconoscibile.
		for (FGolaAttackDef& Colpo : A->Def.Attacks) Colpo.Cooldown *= .72f;
		FGolaAttackDef Onda;
		Onda.Kind = EGolaAtk::Onda;
		Onda.Damage = A->Def.Attacks.IsEmpty() ? 120.f : A->Def.Attacks[0].Damage * 1.25f;
		Onda.Windup = 1.05f;
		Onda.Range = 510.f;
		Onda.Cooldown = 3.4f;
		A->Def.Attacks.Add(Onda);
		GM->ShowArea(A->BossName, TEXT("Varn dorme ancora. Evita l'onda."));
		GM->Msg(TEXT("Abel chiama il gigante. Al posto del risveglio gli risponde l'ultima nota della canzone."));
		GolaTraccia(TEXT("abel_seconda_fase"));
		GM->SaveGame(TEXT("fin_ombra"));
	}
}

extern bool GolaVarnCamera(AGolaGameMode* GM, FVector Base, bool bDeciso);
extern void GolaVarnBattito(AGolaGameMode* GM);
extern bool GolaMiraArco(AGolaFoe* Mira);
extern bool GolaNerysAttende(const AGolaGameMode* GM);
extern bool GolaNerysBalza(AGolaGameMode* GM, AGolaCharacter* P);
extern void GolaNerysChiudi(AGolaGameMode* GM);
#include "GolaFinaleZero.inl"

void AGolaGameMode::FinaleScegli(int32 Idx)
{
	AGolaCharacter* MzP = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	const FString MzId = CurDlg.Id;
	DlgNode = -1;
	if (!MzP || MzP->HP <= 0.f || GolaEpilogo::Canto(this) || Idx < 0 || Idx > 1) return;
	if (MzId == TEXT("fin_nerys_mappa"))
	{
		if (Idx == 0 && FinFase == 3 && FinPasso == 8 && QteOk >= QteN && GolaNerysAttende(this))
		{
			Flags.Add(TEXT("nerys_mappa"));
			UE_LOG(LogTemp, Display, TEXT("[NERYS] mappa ricevuta"));
		}
		return;
	}
	if (MzId == TEXT("fin_offerta") && FinFase == 1 && FinPasso == 3)
	{
		if (Idx == 1 && GolaEpilogo::Offerta(this))
		{
			Flags.Add(TEXT("fin_alleanza"));
			GolaTraccia(TEXT("offerta_accettata"));
		}
		FinPasso = 1;
		FinT = 0.f;
		MzP->IFrames = 6.f;
		SaveGame(TEXT("fin_offerta"));
		return;
	}
	if (MzId != TEXT("fin_cuore") || FinFase != 4 || FinPasso != 0 || FinSquarci != 3) return;
	const bool bMzPatto = Flags.Contains(TEXT("fin_alleanza"));
	const bool bMzBevi = bMzPatto || Idx == 1;
	if (bMzBevi && World.Onore >= 0.f) return;
	FinPasso = 1;
	FinT = 0.f;
	if (!bMzBevi && World.Onore < 0.f) Flags.Add(TEXT("fin_cenere"));
	Flags.Add(bMzBevi ? TEXT("fin_bevi") : TEXT("fin_brucia"));
	GolaTraccia(bMzBevi ? TEXT("bevi") : TEXT("brucia"));
	if (bMzBevi)
	{
		Msg(bMzPatto ? TEXT("«Prima io. Sono il più piccolo.» Abel si china. Tradisci il patto. Il suo cuore diventa tuo, poi bevi da quello di Varn.")
			: TEXT("Bevi. Il cuore di Varn perde un battito. Poi riprende al ritmo del tuo."));
		if (bMzPatto)
		{
			Flags.Add(TEXT("fin_abel_caduto"));
			GolaTraccia(TEXT("abel_sconfitto"));
		}
	}
	else
	{
		for (int32 k = 0; k < 8; ++k)
			SpawnVFX(TEXT("Colonna_Fuoco"), GOG + FRotator(0, k * 45.f, 0).Vector() * FMath::FRandRange(300.f, 1500.f), FRotator::ZeroRotator, .8f, 2.f, 12.f);
		GolaSfx2D(this, TEXT("Esplosione"), 1.f, .6f);
		Msg(TEXT("Dai fuoco al cuore del gigante. Brucia come una lanterna enorme."));
	}
	SaveGame(TEXT("scelta_cuore"));
}

AGolaFoe* AGolaGameMode::FinaleAbel(const FVector& At, bool bUltimo) {
	FGolaBossDef B; B.Name = bUltimo ? TEXT("Abel, l'Ultimo Pugnale") : TEXT("Abel, Signore dello Xilabà"); B.EvolvedName = B.Name; B.LairFloor = 101; B.bMini = false;
	FGolaMobDef& M = B.Mob; M.Name = TEXT("Abel"); M.Fam = EGolaFam::Demone; M.HP = bUltimo ? 6000 : 12000; M.Speed = 520; M.Scale = 1.6f; M.Tint = FLinearColor(0.08f, 0.07f, 0.06f); M.Aura = FLinearColor(0.6f, 0.05f, 0.05f); M.XP = 30000; M.Wits = 3;
	M.Attacks = { FinAtk(EGolaAtk::Normale, 120, 0.35f, 220, 0.6f),      // pugnalate rapide
		FinAtk(EGolaAtk::Proiettile, 140, 0.5f, 1800, 1.4f),             // pugnale d'ossidiana lanciato
		FinAtk(EGolaAtk::Carica, 200, 0.7f, 700, 3.f),                    // scatto dall'ombra
		FinAtk(EGolaAtk::Imparabile, 380, 1.4f, 300, 6.f) };              // il colpo dall'angolo non spazzato
	B.EvolvedAttacks = M.Attacks;
	AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!F) return nullptr;
	F->InitBoss(B, 101); F->FinishSpawning(FTransform(At)); FloorActors.Add(F); ActiveBoss = F; BossBarName = F->BossName; FinAbel = F; return F;
}

void AGolaGameMode::FinaleChiudi()
{
	if (FinFase == 3 && FinPasso == 8) GolaNerysChiudi(this);
	if (FinFase == 3 || FinGigante.Num()) GolaVarnFine(this);
	for (auto& MzPezzo : FinGigante) if (AActor* MzParte = MzPezzo.Get()) MzParte->Destroy();
	FinGigante.Empty();
	FinGiganteOff.Empty();
	FinServi.Empty();
	FinAbel.Reset();
	FinDuelloMira.Reset();
	FinMiraA.Reset();
	bFinMira = false;
	FinFase = 0;
	FinPasso = 0;
	QteKind = -1;
	QteOk = 0;
	FinUltimoAvviso = -1;
	FinOndaT = 0.f;
	if (CurDlg.Id.StartsWith(TEXT("fin_")) || CurDlg.Id.StartsWith(TEXT("zero_"))) DlgNode = -1;
}

void AGolaGameMode::FinaleGigante()
{
	if (!Flags.Contains(TEXT("fin_alleanza"))) for (FGolaCrowdAgent& Ag : Crowd) Ag.bDead = true;
	ShowArea(TEXT("IL GIGANTE DELLA GOLA"), TEXT("Abel lo tira fuori dal pozzo"));
	Msg(TEXT("Il silenzio dura un respiro. Poi la terra trema fino alle mura. Nel cuore di Soglia, dalla Gola emerge una testa grande come il castello. Il gigante si aggrappa all'orlo, allunga un braccio e appoggia la mano sulle case, che si piegano come grano. Sulla sua spalla c'è Abel."));
	// Il gigante emerge dalla voragine al centro di Soglia.
	const FVector Gb = GolaVoragine + FVector(0, 0, -15000);
	FinGigante.Empty(); FinGiganteOff.Empty();
	if (!GolaVarnCrea(this, Gb))
	{
		auto Pezzo = [&](UStaticMesh* M, const FVector& Off, const FVector& S, FLinearColor C, const FRotator& Rr) { if (AActor* X = Prop(M, Gb + Off, S, C, false)) { X->SetActorRotation(Rr); FinGigante.Add(X); FinGiganteOff.Add(Off); } };
		const FLinearColor Sale(0.78f, 0.76f, 0.7f), Carne(0.45f, 0.3f, 0.28f);
		Pezzo(CylMesh, FVector(0, 0, 4000), FVector(55.f, 45.f, 90.f), Sale, FRotator::ZeroRotator);               // il busto (90 m)
		Pezzo(SphereMesh, FVector(0, -800, 10500), FVector(40.f, 36.f, 38.f), Carne, FRotator::ZeroRotator);       // la testa
		Pezzo(SphereMesh, FVector(-1400, -2600, 11000), FVector(5.f, 5.f, 5.f), FLinearColor(0.9f, 0.1f, 0.05f), FRotator::ZeroRotator);   // gli occhi rossi
		Pezzo(SphereMesh, FVector(1400, -2600, 11000), FVector(5.f, 5.f, 5.f), FLinearColor(0.9f, 0.1f, 0.05f), FRotator::ZeroRotator);
		Pezzo(CylMesh, FVector(-4200, 0, 6500), FVector(16.f, 16.f, 70.f), Sale, FRotator(0, 0, 15.f));          // il braccio sinistro, aggrappato all'orlo
		Pezzo(CylMesh, FVector(3000, -8000, 5500), FVector(15.f, 15.f, 110.f), Sale, FRotator(-62.f, 90.f, 0));   // il braccio destro, allungato verso Soglia
		Pezzo(SphereMesh, FVector(3000, -16500, 1200), FVector(22.f, 26.f, 10.f), Carne, FRotator::ZeroRotator);  // la mano, appoggiata oltre le mura
	}
}

void AGolaGameMode::FinaleRiprendi()
{
	if (FinFase != 0) return;
	if (Flags.Contains(TEXT("finale_fatto"))) return;
	AGolaCharacter* MzP = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!MzP || MzP->HP <= 0.f) return;
	if (Flags.Contains(TEXT("zero_mira"))) { GolaFinaleZero::Ritorno(this, MzP); return; }
	if (!Flags.Contains(TEXT("fin_iniziato")) || DeepestFloor < 101) return;
	// I salvataggi conservano la decisione, ogni scontro riparte dall'inizio della fase.
	if (Flags.Contains(TEXT("fin_dentro")) && !GolaEpilogo::Canto(this))
	{
		FinaleDentro(MzP);
		return;
	}
	if (Flags.Contains(TEXT("fin_qte")) && !GolaEpilogo::Canto(this))
	{
		EnterCity();
		FinFase = 3;
		FinPasso = 0;
		FinT = 0.f;
		QteKind = -1;
		QteOk = 0;
		FinaleGigante();
		return;
	}
	EnterFinale();
}

void AGolaGameMode::EnterFinale() {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return;
	if (Flags.Contains(TEXT("finale_fatto"))) { Msg(TEXT("La storia è già conclusa.")); return; }
	if (InInterior()) ExitInterior();
	ClearFloor(); CurrentFloor = 101; DeepestFloor = FMath::Max(DeepestFloor, 101);
	InteriorKind = TEXT("finale_fondo"); InteriorReturn = GOF; FinFase = 1; FinT = 0.f; FinPasso = 0;
    GolaVarnPrepara(this);
	auto Add = [&](AActor* X) { if (X) InteriorActors.Add(X); return X; };
	// il fondo: un cerchio di sale bianco, e al centro la culla
	Add(Prop(CylMesh, GOF + FVector(0, 0, -50), FVector(60.f, 60.f, 1.f), FLinearColor(0.85f, 0.83f, 0.78f)));
	for (int32 k = 0; k < 28; k++) { const float A = k / 28.f * 2.f * PI; if (AActor* MzParete = Add(Prop(CubeMesh, GOF + FVector(FMath::Cos(A) * 2900.f, FMath::Sin(A) * 2900.f, 400), FVector(6.5f, 1.f, 9.f), FLinearColor(0.7f, 0.68f, 0.62f)))) MzParete->SetActorRotation(FRotator(0, FMath::RadiansToDegrees(A) + 90.f, 0)); }
	// Il volume di collisione resta semplice anche con il modello dettagliato.
    extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);
    const FVector MzBaseCulla = GOF + FVector(0, 600, 0);
    // Dal punto di ingresso la camera è a 26 m. A qualità bassa il limite dei piccoli oggetti è 24 m.
    // La culla resta visibile in tutto il Fondo senza alterare la distanza degli altri arredi.
    auto MzCullaInSala = [](AActor* MzParte, const TCHAR* MzTipo)
    {
        if (!IsValid(MzParte)) return;
        if (UStaticMeshComponent* MzCorpoCulla = MzParte->FindComponentByClass<UStaticMeshComponent>())
        {
            const float MzPrima = MzCorpoCulla->LDMaxDrawDistance;
            MzCorpoCulla->bNeverDistanceCull = true;
            MzCorpoCulla->SetCullDistance(0.f);
            UE_LOG(LogTemp, Display, TEXT("[CULLA_VISTA] tipo=%s prima=%.1f dopo=%.1f"), MzTipo, MzPrima, MzCorpoCulla->LDMaxDrawDistance);
        }
    };
    AActor* MzBloccoCulla = Add(Prop(CubeMesh, MzBaseCulla + FVector(0,0,25), FVector(.9,.6,.5), FLinearColor(.42f,.28f,.16f)));
    MzCullaInSala(MzBloccoCulla, TEXT("blocco"));
    if (UStaticMesh* MzCulla = GolaNuovoModello(TEXT("Oggetti"), TEXT("CullaCenere")))
    {
        const FBox MzLimiti = MzCulla->GetBoundingBox();
        const FVector MzMisure = MzLimiti.GetSize();
        if (MzMisure.Z > 0.01 && MzMisure.X > 0.01 && MzMisure.Y > 0.01)
        {
            const double MzScala = 50.0 / MzMisure.Z;
            const bool bMzRuota = MzMisure.Y > MzMisure.X;
            const FRotator MzRotazione(0, bMzRuota ? 90 : 0, 0);
            const FVector MzCentro(MzLimiti.GetCenter().X, MzLimiti.GetCenter().Y, MzLimiti.Min.Z);
            const FVector MzOrigine = MzBaseCulla - MzRotazione.RotateVector(MzCentro * MzScala);
            if (AActor* MzVista = Add(Prop(MzCulla, MzOrigine, FVector(MzScala), FLinearColor(1,1,1,0), false)))
            {
                MzVista->SetActorRotation(MzRotazione);
                MzCullaInSala(MzVista, TEXT("modello"));
                if (MzBloccoCulla) MzBloccoCulla->SetActorHiddenInGame(true);
                UE_LOG(LogTemp, Log, TEXT("[FINALE] CullaCenere altezza=50 cm"));
            }
        }
    }
	if (APointLight* L = GetWorld()->SpawnActor<APointLight>(GOF + FVector(0, 0, 900), FRotator::ZeroRotator)) { L->PointLightComponent->SetIntensity(GolaEpilogo::Canto(this) ? 3400.f : 9000.f); L->PointLightComponent->SetAttenuationRadius(5000.f); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.85f, 0.75f)); Add(L); }
	bFinMira = (FamPath == 2 || World.Onore >= 0.f) && !GolaFamigliaFinale::Strage(this) && !Flags.Contains(TEXT("mira_morta"));   // Mira è qui: Abel l'ha portata giù con sé
	const bool bMzGiaFerita = Flags.Contains(TEXT("mira_pugnalata"));
	if (bFinMira && !Flags.Contains(TEXT("fin_villaggio")))
		GolaMiraFondo(this, GOF + FVector(350.f, 470.f, 0.f), bMzGiaFerita);
	// Ingresso obliquo a 19 m da Abel, con la culla di lato rispetto al duello.
    const FVector MzIngresso = GOF + FVector(-1140., -1220., 120.);
    const FVector MzDuello = GOF + FVector(0., 300., 160.);
    if (!P->SetActorLocation(MzIngresso)) { EnterCity(); return; }
    const double MzYaw = (MzDuello - MzIngresso).Rotation().Yaw;
    P->SetActorRotation(FRotator(0., MzYaw, 0.));
    if (AController* MzOcchi = P->GetController())
        MzOcchi->SetControlRotation(FRotator(-6.5, MzYaw, 0.));
    UE_LOG(LogTemp, Display, TEXT("[FONDO] ingresso=%s asse=%.2f distanza=%.1f"),
        *MzIngresso.ToString(), MzYaw, FVector::Dist2D(MzIngresso, MzDuello));
	ShowArea(TEXT("PIANO 101 — IL FONDO"), TEXT("sale bianco, una culla vuota, e tuo fratello"));
	Msg(TEXT("In fondo alla Gola non c'è il Cuore del Patto. C'è una culla. E in piedi accanto alla culla, alto come un uomo, c'è Abel."));
	if (bFinMira && !bMzGiaFerita) { Flags.Add(TEXT("mira_pugnalata")); Msg(TEXT("Mira è lì. Ti vede, prova a chiamarti. Abel le si avvicina senza fretta e la pugnala, una volta, sotto le costole. «Lei voleva la zuppa. Io volevo il mondo.»")); }
	GolaFamigliaFinale::Fondo(this, GOF + FVector(-260., 500., 0.));
	if (!FinaleAbel(MzDuello, false)) { Msg(TEXT("Impossibile iniziare il duello.")); EnterCity(); return; }
	Flags.Add(TEXT("fin_iniziato"));
	if (TracciaDa == 100) GolaTraccia(TEXT("uscita_giocata 100"));
	TracciaDa = 0;
	GolaTraccia(TEXT("finale_fondo 101"));
	GolaTraccia(TEXT("abel_prima_fase"));
	if (GolaEpilogo::Canto(this) && Flags.Contains(TEXT("fin_ombra"))) GolaEpilogo::Seconda(this, FinAbel.Get());
	else if (!GolaEpilogo::Canto(this) && Flags.Contains(TEXT("fin_villaggio")))
	{
		FinPasso = 1;
		FinT = 6.f;
	}
	SaveGame(TEXT("finale"));
}

void AGolaGameMode::FinaleTick(float Dt, AGolaCharacter* P) {
	if (GolaFinaleZero::PrimaDelDuello(this, P, Dt)) return;
	if (FinFase == 6 && !bPaused && !InDialogue() && P && P->HP > 0.f)
	{
		AGolaFoe* MzMira = FinDuelloMira.Get();
		if (MzMira && MzMira->bDead && !Flags.Contains(TEXT("zero_mira_vinta")))
		{
			Flags.Add(TEXT("zero_mira_vinta"));
			SaveGame(TEXT("zero_mira_vinta"));
		}
		if (!MzMira && !Flags.Contains(TEXT("zero_mira_vinta"))) { EnterCity(); return; }
		if (Flags.Contains(TEXT("zero_mira_vinta")))
		{
			ActiveBoss = nullptr;
			BossBarName.Empty();
			GolaEpilogo::Dialogo(this, TEXT("zero_giudizio"), TEXT("Mira"), TEXT("La freccia cade. Mira ti guarda. Cosa fai?"),
				TEXT("Risparmiala"), TEXT("Uccidila"));
		}
		return;
	}
	if (FinFase == 5 && !InDialogue()) { EnterCity(); return; }
	if (FinFase <= 0 || FinFase >= 5 || !P || P->HP <= 0.f || bPaused || InDialogue()) return;
	FinT += Dt;
	switch (FinFase) {
	case 1: {   // FASE 1: Abel al piano 101. A un terzo della vita, la verità
		AGolaFoe* A = FinAbel.Get();
		if (FinPasso == 3) FinPasso = 1;  // un dialogo chiuso senza scelta rifiuta l'offerta
		if (FinPasso == 2 && GolaEpilogo::Canto(this))
		{
			if (A && A->bDead) FinaleFine(P);
			else if (!A) { Msg(TEXT("Duello interrotto. Rientra al fondo per riprovare.")); EnterCity(); }
			break;
		}
		if (FinPasso == 0 && (!A || A->bDead)) { Msg(TEXT("Duello interrotto.")); EnterCity(); break; }
		if (FinPasso == 0 && A->HP <= A->MaxHP / 3.f) {
			if (GolaEpilogo::Canto(this)) { GolaEpilogo::Seconda(this, A); break; }
			FinPasso = 1; FinT = 0.f; P->IFrames = 6.f;
			A->SetActorTickEnabled(false);
			A->SetActorEnableCollision(false);
			A->GetCharacterMovement()->DisableMovement();
			Flags.Add(TEXT("fin_villaggio"));
			if (GolaEpilogo::Offerta(this) && !FParse::Param(FCommandLine::Get(), TEXT("collaudo")))
			{
				FinPasso = 3;
				GolaEpilogo::Dialogo(this, TEXT("fin_offerta"), TEXT("Abel"), TEXT("Due fratelli, un mondo. Vieni con me a Soglia?"),
					TEXT("Rifiuta. Difendi Soglia"), TEXT("Accetta. Unisciti alla folla"));
				break;
			}
			Msg(TEXT("Abel ride. «Credevi che la Gola fosse un pozzo? È una bocca. Io sono sceso per svegliare chi ce l'ha.»"));
			Msg(TEXT("Il sale sotto i tuoi piedi respira. Sotto il fondo c'è una spalla, poi una costola grande come una strada: la parte finale della Gola è un GIGANTE."));
			Msg(TEXT("«Il villaggio è già mio. Li ho toccati uno a uno, negli angoli che nessuno spazza. Vai a casa, fratello. Ti stanno aspettando.»")); }
		if (FinPasso == 1 && FinT > 6.f) {   // Abel sale nel buio; tu torni a Soglia, e Soglia è sua
			if (A) A->Destroy(); FinAbel = nullptr; ActiveBoss = nullptr; BossBarName.Empty();
			ExitInterior(); EnterCity(); FinFase = 2; FinT = 0.f; FinPasso = 0; FinUccisi = 0; FinServi.Empty(); FinOndaT = .50f;
			FinServiTot = 0; for (const FGolaCrowdAgent& Ag : Crowd) if (!Ag.bDead) FinServiTot++;
			for (FGolaCrowdAgent& Ag : Crowd) { Ag.bInside = true; if (CrowdPool.IsValidIndex(Ag.Body)) { if (AActor* X = CrowdPool[Ag.Body].A.Get()) X->SetActorHiddenInGame(true); CrowdPool[Ag.Body].Agent = -1; } Ag.Body = -1; }   // nessuno vive più la sua vita
			const bool bMzAlleato = Flags.Contains(TEXT("fin_alleanza"));
			FinServiTot = bMzAlleato ? 12 : FMath::Max(1, FinServiTot);
			SaveGame(TEXT("fin_villaggio"));
			if (bMzAlleato)
			{
				ShowArea(TEXT("SOGLIA — IL PATTO"), TEXT("Spezza la difesa della Gilda"));
				Msg(TEXT("La folla apre un varco. Le ultime guardie si schierano tra te e l'Argano."));
				break;
			}
			ShowArea(TEXT("SOGLIA — I SERVI DI ABEL"), TEXT("tutto il villaggio ti attacca: sconfiggili tutti"));
			Msg(FString::Printf(TEXT("Soglia è in silenzio. Poi le porte si aprono tutte insieme. Hanno gli occhi neri, tutti: il fornaio, le guardie, le lavandaie, il vecchio Tobia. Sono %d."), FinServiTot)); }
		break; }
	case 2: {   // IL VILLAGGIO: arrivano a ondate, fino all'ultimo
		int32 Vivi = 0; for (int32 i = FinServi.Num() - 1; i >= 0; i--) { AGolaFoe* F = FinServi[i].Get(); if (!F || F->bDead) { FinServi.RemoveAt(i); if (F && F->bDead) FinUccisi++; continue; } Vivi++; }
		const int32 Restano = FMath::Max(0, FinServiTot - FinUccisi);
		auto MzOndata = [&](int32 N, bool bCasa) -> int32
		{
			if (N <= 0 || Vivi >= 14) return 0;
			TArray<FTransform> Uscite;
			GolaVarchiServi(this, P, N, bCasa, Uscite);
			int32 Creati = 0;
			for (const FTransform& Uscita : Uscite)
			{
				if (Creati >= N || Vivi >= 14) break;
				AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), Uscita, nullptr, nullptr,
					ESpawnActorCollisionHandlingMethod::DontSpawnIfColliding);
				if (!F) continue;
				FGolaMobDef G;
				G.Name = Flags.Contains(TEXT("fin_alleanza")) ? TEXT("Avventuriero di spada") : TEXT("Servo di Abel");
				const auto MzRialzato = GolaFamigliaFinale::Rialzato(this);
				if (MzRialzato == GolaFamigliaFinale::EGenitore::Eva) G.Name = TEXT("Eva, serva di Abel");
				if (MzRialzato == GolaFamigliaFinale::EGenitore::Isaia) G.Name = TEXT("Isaia, servo di Abel");
				G.Fam = EGolaFam::Errante; G.HP = 70; G.Speed = 360; G.Scale = 1.f;
				G.Tint = FLinearColor(0.2f, 0.2f, 0.22f); G.XP = 4;
				G.Attacks = { FinAtk(EGolaAtk::Normale, 9, 0.45f, 130, 1.f) };
				F->Init(G, 101, false);
				F->bHostile = true;
				F->Aware = EGolaAware::Allerta;
				F->Indole = 0;
				F->bRinforziFatti = true;
				F->LastKnown = P->GetActorLocation();
				F->Suspicion = 1.f;
				F->FinishSpawning(Uscita);
				if (!IsValid(F) || F->IsActorBeingDestroyed()) continue;
				GolaRiscontroServo(F, Uscita, bCasa);
				if (MzRialzato != GolaFamigliaFinale::EGenitore::Assente)
				{
					GolaFamigliaFinale::AspettoRialzato(F, MzRialzato);
					Flags.Add(TEXT("fam_servi"));
					UE_LOG(LogTemp, Display, TEXT("[GENITORE] tra i servi id=%s nome=%s"), *F->GetName(), *G.Name);
				}
				FloorActors.Add(F);
				FinServi.Add(F);
				if (bCasa) ++FinServiTot;
				++Vivi;
				++Creati;
			}
			return Creati;
		};
		FinOndaT -= Dt;
		if (FinOndaT <= 0.f && Vivi < 14 && Restano > Vivi)
		{
			const int32 N = FMath::Min3(4, Restano - Vivi, 14 - Vivi);
			FinOndaT = MzOndata(N, false) > 0 ? 1.5f : .35f;
		}
		bool bMzCasa = false;
		const bool bMzAttendi = GolaFamigliaFinale::Casa(this, P, Restano, bMzCasa);
		if (bMzCasa) MzOndata(10, true);
		if (!Flags.Contains(TEXT("fin_alleanza")) && FinUccisi % 25 == 0 && FinUccisi > 0 && FinUccisi != FinUltimoAvviso) { FinUltimoAvviso = FinUccisi; Msg(FString::Printf(TEXT("Servi di Abel rimasti: %d"), FinServiTot - FinUccisi)); }
		if (FinUccisi >= FinServiTot && !bMzAttendi) {   // il villaggio è caduto: dalla Gola sale il gigante
			GolaTraccia(TEXT("soglia_servi_superata"));
			FinFase = 3; FinT = 0.f; FinPasso = 0; QteOk = 0; QteKind = -1;
			Flags.Add(TEXT("fin_qte"));
			FinaleGigante();
			SaveGame(TEXT("fin_qte"));
		}
		break; }
	case 3: {   // FASE 2: il gigante esce dalla Gola. Tasti a tempo
		if (FinPasso == 8)
		{
			GolaNerysChiudi(this);
			FinaleDentro(P);
			break;
		}
		const float Su = FMath::Clamp(FinT / 8.f, 0.f, 1.f); const float Z = -15000.f + 15000.f * FMath::InterpEaseOut(0.f, 1.f, Su, 2.f) + (QteOk >= QteN ? -15000.f * FMath::Clamp((FinT - FinCadeT) / 5.f, 0.f, 1.f) : 0.f);
		if (!GolaVarnPosa(this, GolaVoragine + FVector(0, 0, Z)))
			for (int32 i = 0; i < FinGigante.Num(); i++) if (AActor* X = FinGigante[i].Get()) X->SetActorLocation(GolaVoragine + FVector(0, 0, Z) + FinGiganteOff[i]);
		if (FinT < 8.5f) break;
		if (QteOk >= QteN) { if (FinT - FinCadeT > 5.5f) {   // è caduto: gli entri dentro
				GolaVarnFine(this);
				for (auto& W : FinGigante) if (AActor* X = W.Get()) X->Destroy();
				FinGigante.Empty();
				FinGiganteOff.Empty();
				if (GolaNerysAttende(this) && !Flags.Contains(TEXT("nerys_mappa")))
				{
					FinPasso = 8;
					P->DlgSel = 0;
					DlgNpc.Empty();
					if (!GolaNerysBalza(this, P)) UE_LOG(LogTemp, Warning, TEXT("[NERYS] ripiego dialogo senza inquadratura"));
					GolaEpilogo::Dialogo(this, TEXT("fin_nerys_mappa"), TEXT("Nerys"),
						TEXT("Disegnavo per la setta. Questa carta è per te. Ho segnato un varco che recide la vena alle tue spalle. Le altre due portano al cuore."),
						TEXT("Prendi la mappa ed entra"), TEXT("Entra senza la mappa"));
					break;
				}
				FinaleDentro(P); } break; }
		if (QteKind < 0) { QteKind = FMath::RandRange(0, 2); QteMax = FMath::Lerp(1.9f, 1.1f, QteOk / (float)FMath::Max(1, QteN - 1)); QteT = QteMax;
			static const TCHAR* Cosa[] = { TEXT("La mano del gigante cala sulla piazza."), TEXT("Il gigante spalanca la bocca: dentro c'è la Gola."), TEXT("Abel lancia pugnali dalla spalla."), TEXT("Il gigante ti afferra per una gamba."), TEXT("Una costola si stacca e cade."), TEXT("Ti arrampichi sul braccio, verso la gola."), TEXT("L'occhio rosso è a un passo.") };
			Msg(Cosa[QteOk % UE_ARRAY_COUNT(Cosa)]); }
		QteT -= Dt;
		if (QteT <= 0.f) { QteKind = -1; P->HP = FMath::Max(1.f, P->HP - P->MaxHP * 0.12f); P->Kick(18.f, 0.25f); Msg(TEXT("Troppo lento: il colpo ti prende in pieno.")); }
		break; }
	case 4: {   // Dentro il gigante
		GolaVarnBattito(this);
		if (FinPasso == 1 && FinT > 3.f)
		{
			if (Flags.Contains(TEXT("fin_alleanza")) && Flags.Contains(TEXT("fin_abel_caduto"))) { FinaleFine(P); break; }
			// La posizione di chi ha appena usato il cuore può coincidere con il vecchio ingresso.
			// Cerca il fianco libero a distanza di duello, sul lato del giocatore.
			const FVector MzCentro = GOG + FVector(0., 900., 0.);
			const FVector MzQui = P->GetActorLocation();
			const FVector MzRaggio = (MzQui - MzCentro).GetSafeNormal2D();
			const FVector MzVerso = MzRaggio.IsNearlyZero() ? FVector(0., -1., 0.) : MzRaggio;
			const FVector MzLato(-MzVerso.Y, MzVerso.X, 0.);
			FCollisionQueryParams MzFiltro;
			MzFiltro.AddIgnoredActor(P);
			FVector MzVarco = GOG + FVector(0., 350., 160.);
			bool bMzLibero = false;
			for (double MzSegno : { -1., 1. })
			{
				const FVector MzDa = MzCentro + MzVerso * 350. + MzLato * (MzSegno * 500.) + FVector(0., 0., 160.);
				if (GetWorld()->OverlapBlockingTestByChannel(MzDa, FQuat::Identity, ECC_Pawn,
					FCollisionShape::MakeCapsule(68.f, 148.f), MzFiltro)) continue;
				if (GetWorld()->LineTraceTestByChannel(P->GetPawnViewLocation(), MzDa, ECC_Visibility, MzFiltro)) continue;
				MzVarco = MzDa;
				bMzLibero = true;
				break;
			}
			AGolaFoe* MzRiemerso = FinaleAbel(MzVarco, true);
			if (!MzRiemerso) { FinT = 0.f; break; }
			const FVector MzAsse = MzRiemerso->GetActorLocation() - MzQui;
			// Un solo orientamento alla riemersione. Il braccio della camera interna è 115 cm a destra.
			if (AController* MzSguardo = P->GetController(); MzSguardo && MzAsse.Size2D() > 115.
				&& FVector::DotProduct(MzSguardo->GetControlRotation().Vector().GetSafeNormal2D(), -MzVerso) >= .6)
			{
				const double MzAngolo = FMath::RadiansToDegrees(FMath::Asin(115. / MzAsse.Size2D()));
				MzSguardo->SetControlRotation(FRotator(-12., MzAsse.Rotation().Yaw - MzAngolo, 0.));
			}
			UE_LOG(LogTemp, Display, TEXT("[ABEL_RITORNO] fianco=%d distanza=%.1f corpo=%s rig=%d punto=%s"),
				bMzLibero, MzAsse.Size2D(), *MzRiemerso->CreatureAsset, MzRiemerso->bRigged, *MzVarco.ToString());
			FinPasso = 2;
			GolaTraccia(TEXT("abel_riemerso"));
			Msg(Flags.Contains(TEXT("fin_bevi")) ? TEXT("Abel risale le vene. «Era MIO!»")
				: TEXT("Abel esce dal fuoco, nero, con il pugnale fuso alla mano. «Era mio. Era MIO.»"));
		}
		if (FinPasso == 2)
		{
			AGolaFoe* MzAbel = FinAbel.Get();
			if (MzAbel && MzAbel->bDead) FinaleFine(P);
			else if (!MzAbel) { Msg(TEXT("Duello interrotto. Rientra al fondo per riprovare.")); EnterCity(); }
		}
		break; }
	default: break;
	}
}

void AGolaGameMode::QtePremi(int32 K, AGolaCharacter* P) {
	if (FinFase != 3 || QteKind < 0 || !P || P->HP <= 0.f) return;
	if (K == QteKind) { QteOk++; QteKind = -1; P->Kick(10.f, 0.12f); GolaSfx2D(this, TEXT("Colpo_Carne"), 0.9f, 0.6f);
		if (QteOk >= QteN) { GolaTraccia(TEXT("gigante_qte 7/7")); FinCadeT = FinT; Msg(TEXT("Affondi la lama nell'occhio rosso fino all'elsa. Il gigante urla, e l'urlo è la Gola. Poi cade all'indietro, nel pozzo da cui è uscito, e la sua bocca resta aperta.")); }
		else Msg(FString::Printf(TEXT("Fatto! (%d/%d)"), QteOk, QteN)); }
	else { QteKind = -1; P->HP = FMath::Max(1.f, P->HP - P->MaxHP * 0.12f); P->Kick(18.f, 0.25f); Msg(TEXT("Sbagliato: il gigante ti scaraventa via.")); }
}

void AGolaGameMode::FinaleDentro(AGolaCharacter* P) {
	if (!P) return;
	Flags.Add(TEXT("fin_dentro"));

	InteriorKind = TEXT("finale_gigante"); InteriorReturn = GOG; FinFase = 4; FinT = 0.f; FinPasso = 0; FinSquarci = 0;
	auto Add = [&](AActor* X) { if (X) InteriorActors.Add(X); return X; };
	const FLinearColor Carne(0.42f, 0.16f, 0.14f), Vena(0.55f, 0.08f, 0.1f);
	auto MzRientra = [&]() {
		UE_LOG(LogTemp, Warning, TEXT("[CUORE] ingresso incompleto, ripresa all'Argano"));
		EnterCity();
		Msg(TEXT("Il passaggio si è chiuso. Torna all’Argano per rientrare."));
	};
	if (!CylMesh || !Add(Prop(CylMesh, GOG + FVector(0, 0, -50), FVector(40.f, 40.f, 1.f), Carne)))
	{
		MzRientra();
		return;
	}
	const bool bMzDeciso = Flags.Contains(TEXT("fin_bevi")) || Flags.Contains(TEXT("fin_brucia"));
	const bool bMzMappa = Flags.Contains(TEXT("nerys_mappa")) && GolaNerysAttende(this);
	if (bMzDeciso) { FinSquarci = 3; FinPasso = 1; }
	else if (bMzMappa) FinSquarci = 1;
	auto MzRipiego = [&]() {
		if (!SphereMesh) return false;
		for (int32 k = 0; k < 16; k++)
		{
			const float A = k / 16.f * 2.f * PI;
			AActor* MzCostola = Add(Prop(CylMesh, GOG + FVector(FMath::Cos(A) * 1900.f, FMath::Sin(A) * 1900.f, 600),
				FVector(2.4f, 2.4f, 12.f), FLinearColor(0.85f, 0.8f, 0.7f)));
			if (IsValid(MzCostola)) MzCostola->SetActorRotation(FRotator(0, 0, 25.f));
		}
		for (int32 v = 0; !bMzDeciso && v < 3 - FinSquarci; v++)
		{
			const float A = v / 3.f * 2.f * PI + 0.5f;
			const FVector Vp = GOG + FVector(FMath::Cos(A) * 1300.f, FMath::Sin(A) * 1300.f, 120);
			AActor* X = Add(Prop(CylMesh, Vp, FVector(1.f, 1.f, 3.f), Vena));
			if (!IsValid(X)) return false;
			Interactables.Add({X, TEXT("fin_squarcia"), TEXT("Squarcia la vena del gigante")});
		}
		AActor* Cuore = Add(Prop(SphereMesh, GOG + FVector(0, 900, 200), FVector(4.f, 4.f, 4.f), FLinearColor(0.7f, 0.12f, 0.1f)));
		if (!IsValid(Cuore)) return false;
		Interactables.Add({Cuore, TEXT("fin_fuoco"), TEXT("Cuore di Varn")});
		return true;
	};
	if (!GolaVarnCamera(this, GOG, bMzDeciso) && !MzRipiego()) { MzRientra(); return; }
	if (APointLight* L = GetWorld()->SpawnActor<APointLight>(GOG + FVector(0, 0, 700), FRotator::ZeroRotator)) { L->PointLightComponent->SetIntensity(5000.f); L->PointLightComponent->SetAttenuationRadius(3000.f); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.4f, 0.3f)); Add(L); }
	const FVector MzIngresso = GOG + FVector(0, -690, 120);
	if (!P->SetActorLocationAndRotation(MzIngresso, FRotator(0, 90, 0), false, nullptr, ETeleportType::TeleportPhysics)
		|| !P->GetActorLocation().Equals(MzIngresso, 1.f))
	{
		MzRientra();
		return;
	}
	P->GetCharacterMovement()->StopMovementImmediately();
	if (AController* MzRegia = P->GetController()) MzRegia->SetControlRotation(FRotator(-9.f, 90.f, 0.f));
	UE_LOG(LogTemp, Display, TEXT("[CUORE] ingresso=%s deciso=%d vene=%d"), *MzIngresso.ToString(), bMzDeciso ? 1 : 0, FinSquarci);
	GolaTraccia(TEXT("finale_gigante"));
	P->HP = FMath::Max(P->HP, P->MaxHP * 0.5f);
	if (bMzDeciso) { ShowArea(TEXT("DENTRO IL GIGANTE"), TEXT("Il cuore ha già scelto un ritmo.")); return; }
	SaveGame(TEXT("fin_dentro"));
	if (bMzMappa)
	{
		ShowArea(TEXT("LA MAPPA DI NERYS"), TEXT("Apri le due vene davanti a te"));
		Msg(TEXT("Una croce segna il ramo già interrotto dietro l’ingresso. Le due vene laterali pulsano ancora."));
		return;
	}
	ShowArea(TEXT("DENTRO IL GIGANTE"), TEXT("Apri le tre vene, poi raggiungi il cuore"));
	Msg(TEXT("Scivoli giù per la sua gola. Dentro è caldo, e batte. Tre vene grosse come tronchi portano il sangue al cuore."));
}

bool AGolaGameMode::FinaleInteract(const FString& K, AGolaCharacter* P) {
	if (FinFase != 4 || !P || P->HP <= 0.f || InDialogue()) return false;
	if (K == TEXT("fin_squarcia")) {
		const FInteractable* MzVena = FocusInteractable(P);
		if (FinPasso != 0 || FinSquarci >= 3 || !MzVena || MzVena->Kind != K ||
			!IsValid(MzVena->Actor) || MzVena->Actor->IsHidden()) return true;
		for (int32 i = Interactables.Num() - 1; i >= 0; i--) if (&Interactables[i] == MzVena) {
			SpawnVFX(TEXT("Sangue"), Interactables[i].Actor->GetActorLocation(), FRotator::ZeroRotator, 1.f, 3.f, 1.f); Interactables[i].Actor->SetActorEnableCollision(false);
			Interactables[i].Actor->SetActorHiddenInGame(true);
			Interactables.RemoveAt(i);
			FocusActor.Reset();
			FinSquarci++; if (FinSquarci == 3) GolaTraccia(TEXT("vene 3/3"));
			Msg(FinSquarci < 3 ? FString::Printf(TEXT("Squarci la vena: il gigante sussulta. (%d/3)"), FinSquarci) : FString(TEXT("Anche l'ultima vena è aperta. Il cuore batte a vuoto. Ora scegli il destino del cuore."))); return true; }
		return true; }
	if (K == TEXT("fin_fuoco")) {
		const FInteractable* MzPunto = FocusInteractable(P);
		if (!MzPunto || MzPunto->Kind != K || !IsValid(MzPunto->Actor) || MzPunto->Actor->IsHidden()) return true;
		if (FinSquarci < 3) { Msg(TEXT("Il cuore è troppo pieno di sangue per bruciare. Squarcia prima le vene.")); return true; }
		if (FinPasso != 0) return true;
		if (Flags.Contains(TEXT("fin_alleanza")) && World.Onore < 0.f)
			GolaEpilogo::Dialogo(this, TEXT("fin_cuore"), TEXT("Abel"), TEXT("Prima io. Sono il più piccolo."),
				TEXT("Tradisci Abel e bevi il cuore"));
		else
		{
			Flags.Remove(TEXT("fin_alleanza"));
			GolaEpilogo::Dialogo(this, TEXT("fin_cuore"), TEXT("Il cuore di Varn"), TEXT("Il battito riempie la sala. Cosa scegli?"),
				TEXT("Brucia"), World.Onore < 0.f ? TEXT("Bevi") : nullptr);
		}
		return true; }
	return false;
}

void AGolaGameMode::FinaleFine(AGolaCharacter* P)
{
	if (!P || P->HP <= 0.f || Flags.Contains(TEXT("finale_fatto"))) return;
	const bool bMzCanto = GolaEpilogo::Canto(this);
	const bool bMzPatto = Flags.Contains(TEXT("fin_alleanza")) && Flags.Contains(TEXT("fin_abel_caduto"));
	const bool bMzBevi = Flags.Contains(TEXT("fin_bevi"));
	if (bMzCanto)
	{
		if (FinFase != 1 || FinPasso != 2 || !Flags.Contains(TEXT("fin_ombra"))) return;
	}
	else if (FinFase != 4 || FinSquarci != 3 || bMzBevi == Flags.Contains(TEXT("fin_brucia"))
		|| (bMzPatto ? (!bMzBevi || FinPasso != 1) : FinPasso != 2)) return;
	if (!bMzPatto)
	{
		if (!FinAbel.IsValid() || !FinAbel->bDead) return;
		GolaTraccia(TEXT("abel_sconfitto"));
		// In assenza di rig non lasciare le forme di collisione davanti al saluto.
		if (!FinAbel->bRigged)
		{
			UE_LOG(LogTemp, Warning, TEXT("[ABEL_RITORNO] corpo di ripiego a fine duello"));
			FinAbel->SetActorEnableCollision(false);
			FinAbel->SetActorHiddenInGame(true);
		}
	}
	const bool bMzSaluto = Flags.Contains(TEXT("mira_pugnalata")) && !Flags.Contains(TEXT("mira_morta")) &&
		!bMzBevi && !Flags.Contains(TEXT("fin_cenere"));
	if (bMzSaluto)
	{
		if (!bMzCanto) GolaMiraFondo(this, GOG + FVector(340, 620, 0), true);
		GolaMiraSaluto(this, P);
	}
	GolaFamigliaFinale::Addio(this, (bMzCanto ? GOF : GOG) + FVector(-260., 500., 0.), bMzCanto);
	FinFase = 5;
	FinPasso = 3;
	Flags.Add(TEXT("finale_fatto"));
	Flags.Add(TEXT("mira_morta"));
	ActiveBoss = nullptr;
	BossBarName.Empty();
	FString MzTitolo, MzVoce;
	if (bMzCanto)
	{
		const bool bMzNyx = Flags.Contains(TEXT("ninna_nyx"));
		const bool bMzSacro = World.Onore >= 20.f, bMzVuoto = World.Onore <= -20.f;
		Msg(TEXT("Abel si sbriciola in sale nero nella culla. Sotto di te Varn dorme ancora."));
		if (bMzSaluto) Msg(TEXT("Porti Mira fino al bordo dell'Argano. Alla promessa della zuppa risponde con un ultimo sorriso."));
		if (bMzNyx && bMzVuoto)
		{
			Flags.Add(TEXT("esito_guerra"));
			MzTitolo = TEXT("La Gola in guerra");
			MzVoce = TEXT("Nyx canta. Tu le contendi il sonno. A Soglia il mercato fiorisce di giorno e la terra trema ogni notte.");
		}
		else if (!bMzNyx && bMzSacro)
		{
			Flags.Add(TEXT("esito_giorno_notte"));
			MzTitolo = TEXT("Giorno e notte");
			MzVoce = TEXT("Tu porti la luce ed Erebo il buio. A Soglia per un'ora, prima di sera, tornano tutti i colori.");
		}
		else if (bMzNyx)
		{
			Flags.Add(bMzSacro ? TEXT("esito_alba") : TEXT("esito_nyx_neutro"));
			MzTitolo = bMzSacro ? TEXT("L'alba") : TEXT("Il canto di Nyx");
			MzVoce = bMzSacro ? TEXT("Basta il canto di Nyx. Il Grigiore si ferma, la Fiamma si spegne. Accanto alla scodella vuota cresce un fiore sconosciuto.")
				: TEXT("Custodisci il sonno con Nyx. Riaprono i mercati. Dal camino del Tempio sale meno cenere.");
		}
		else
		{
			Flags.Add(bMzVuoto ? TEXT("esito_notte") : TEXT("esito_erebo_neutro"));
			MzTitolo = bMzVuoto ? TEXT("La notte senza fine") : TEXT("La veglia di Erebo");
			MzVoce = bMzVuoto ? TEXT("Con Erebo cancelli la luce una casa alla volta. I ratti escono in pieno giorno. Si dissolve l'ultima lanterna.")
				: TEXT("Tu ed Erebo vegliate nel buio. Meno luce e meno roghi. Le strade si fanno dure, ma Soglia resiste.");
		}
	}
	else if (bMzBevi)
	{
		Flags.Add(TEXT("esito_tredicesimo"));
		MzTitolo = TEXT("Il Tredicesimo Signore");
		MzVoce = TEXT("Il cuore di Abel è tuo. I dodici Signori si inginocchiano. A Soglia resta a colori soltanto la tomba di Mira. Nella culla di sale ora dormi tu.");
	}
	else
	{
		const bool bMzCenere = Flags.Contains(TEXT("fin_cenere"));
		Flags.Add(bMzCenere ? TEXT("esito_cenere") : TEXT("esito_promessa"));
		MzTitolo = bMzCenere ? TEXT("Cenere") : TEXT("La prossima volta");
		MzVoce = bMzCenere ? TEXT("Abel si scioglie nel sale. La Gola si chiude. A casa restano due scodelle fredde e il silenzio di Soglia.")
			: bMzSaluto
			? TEXT("Abel si sbriciola. Mira sorride e chiude gli occhi fra le tue braccia.")
			: TEXT("Abel si sbriciola nel sale. Il Tempio è freddo. A casa il posto di Mira resta vuoto.");
		if (!bMzCenere && Flags.Contains(TEXT("eva_salva")) && GolaFamigliaFinale::Vivo(this) == GolaFamigliaFinale::EGenitore::Eva)
			MzVoce += TEXT(" Con Eva prepari la zuppa. È perfetta. Lei assaggia e piange. «Manca qualcosa.»");
		else if (!bMzCenere && Flags.Contains(TEXT("isaia_sacrificio")))
			MzVoce += TEXT(" Prepari la zuppa da solo. Metti in tavola due scodelle in più. Manca qualcosa.");
	}
	UE_LOG(LogTemp, Display, TEXT("[EPILOGO] concluso sonno=%d"), bMzCanto ? 1 : 0);
	ShowArea(MzTitolo, TEXT("FINE"));
	GolaEpilogo::Dialogo(this, TEXT("fin_epilogo"), *MzTitolo, *MzVoce, TEXT("Ritorna a Soglia"));
	if (bMzSaluto)
	{
		FGolaNode Saluto;
		Saluto.Speaker = TEXT("Mira");
		Saluto.Line = Flags.Contains(TEXT("mira_ricetta_perfetta"))
			? TEXT("«Sale nero, miele e fungo lucente. Te li ricordi ancora? Quando torniamo a casa la finiamo, vero?»")
			: MiraUltimeParole();
		FGolaChoice Risposta;
		Risposta.Text = TEXT("Sì. Stavolta la finiamo insieme.");
		Risposta.Next = 1;
		Saluto.Choices.Add(Risposta);
		CurDlg.Nodes.Insert(Saluto, 0);
		UE_LOG(LogTemp, Display, TEXT("[MIRA_FONDO] promessa ricetta=%d"),
			Flags.Contains(TEXT("mira_ricetta_perfetta")) ? 1 : 0);
	}
	if (Flags.Contains(TEXT("fin_addio_genitore")))
	{
		FGolaNode Addio;
		Addio.Speaker = Flags.Contains(TEXT("fam_dubbio_papa")) ? TEXT("Isaia") : TEXT("Eva");
		Addio.Line = TEXT("Tu… te lo ricordavi? Quando è nato?");
		FGolaChoice Silenzio;
		Silenzio.Text = TEXT("La voce si spegne prima che tu possa rispondere.");
		Silenzio.Next = 1;
		Addio.Choices.Add(Silenzio);
		CurDlg.Nodes.Insert(Addio, 0);
	}
	SaveGame(TEXT("finale_fatto"));
	GolaTraccia(TEXT("fine finale_fatto"));
}
