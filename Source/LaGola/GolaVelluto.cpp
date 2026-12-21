// IL VELLUTO — piano 69 della Gola e la casa di Soglia dove finiscono le succubi sconfitte.
// Piano 69: reception all'ingresso, salottini con divanetti, tende di velluto, pali da lap dance su pedane, candele, luce rossa.
// A Soglia (Casa del Peccato): all'inizio ci lavorano le cortigiane, poi arrivano anche le succubi vinte; si entra gratis, ma la discesa successiva la fai con la vita massima ridotta di un quarto.
// Torna normale completando un piano o una missione della Gilda che era ancora a zero quando sei passato dal Velluto.
#include "GolaTraccia.h"
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaPatto.h"
#include "GolaGear.h"
#include "GolaNinna.h"
#include "AIController.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
UStaticMesh* GolaEnvMesh(const FString& Nome);   // GolaAssetReali.cpp: modello fotografico Poly Haven se c'è, altrimenti il vecchio kit

void AGolaGameMode::BuildVelluto(const TArray<FIntRect>& Rooms) {
	bVellutoGuerra = false; bVellutoVinto = Flags.Contains(TEXT("velluto_vinto"));   // dopo la vittoria il Velluto ti accoglie da amico
	auto Env = [](const TCHAR* N) { return GolaEnvMesh(N); };
	const FLinearColor Velluto(0.42f, 0.02f, 0.06f), Viola(0.25f, 0.03f, 0.22f), Nero(0.03f, 0.02f, 0.025f), Oro(0.85f, 0.62f, 0.2f), Cromo(0.8f, 0.8f, 0.85f), Legno(0.18f, 0.08f, 0.05f);
	auto Luce = [&](const FVector& At, float I, const FLinearColor& C, float R) { APointLight* L = GetWorld()->SpawnActor<APointLight>(At, FRotator::ZeroRotator); if (!L) return; L->PointLightComponent->SetIntensity(I); L->PointLightComponent->SetLightColor(C); L->PointLightComponent->SetAttenuationRadius(R); L->PointLightComponent->SetCastShadows(false); L->Tags.Add(TEXT("torcia")); FloorActors.Add(L); FloorLights.Add(L); };
	// divanetto: seduta, schienale e braccioli di velluto, con cuscini
	auto Divanetto = [&](const FVector& At, float Yaw, const FLinearColor& C) {
		const FRotator R(0, Yaw, 0); auto At2 = [&](const FVector& Off) { return At + R.RotateVector(Off); };
		auto Pz = [&](const FVector& Off, const FVector& Sc, const FLinearColor& Cc) { if (AActor* A = Prop(CubeMesh, At2(Off), Sc, Cc)) A->SetActorRotation(R); };
		Pz(FVector(0, 0, 22), FVector(1.9f, 0.8f, 0.44f), C); Pz(FVector(0, 34, 62), FVector(1.9f, 0.16f, 0.8f), C);
		Pz(FVector(-88, 0, 42), FVector(0.16f, 0.8f, 0.5f), C); Pz(FVector(88, 0, 42), FVector(0.16f, 0.8f, 0.5f), C);
		for (int32 k = -1; k <= 1; k += 2) Pz(FVector(k * 45, 18, 56), FVector(0.4f, 0.14f, 0.34f), Oro); };
	// pedana tonda col palo cromato e un faretto
	auto Palo = [&](const FVector& At) { Prop(CylMesh, At + FVector(0, 0, 10), FVector(1.8f, 1.8f, 0.2f), Nero); Prop(CylMesh, At + FVector(0, 0, 22), FVector(1.9f, 1.9f, 0.04f), Oro, false);
		Prop(CylMesh, At + FVector(0, 0, 160), FVector(0.07f, 0.07f, 2.8f), Cromo); Luce(At + FVector(0, 0, 330), 2600.f, FLinearColor(1.f, 0.2f, 0.45f), 600.f); };
	auto Tenda = [&](const FVector& At, float Yaw, const FLinearColor& C) { if (AActor* A = Prop(CubeMesh, At + FVector(0, 0, 160), FVector(1.6f, 0.06f, 3.2f), C, false)) A->SetActorRotation(FRotator(0, Yaw, 0)); };
	UStaticMesh* Candele = Env(TEXT("Candele"));

	// ---- RECEPTION all'ingresso, accanto alla scala da cui arrivi ----
	FIntPoint Rc = StairsUp; for (const FIntPoint& D : { FIntPoint(3, 0), FIntPoint(-3, 0), FIntPoint(0, 3), FIntPoint(0, -3), FIntPoint(2, 2), FIntPoint(-2, -2) }) if (Walk(StairsUp + D)) { Rc = StairsUp + D; break; }
	const FVector RP = TileToWorld(Rc);
	Prop(CubeMesh, RP + FVector(0, 0, 55), FVector(3.2f, 0.8f, 1.1f), Legno);            // bancone
	Prop(CubeMesh, RP + FVector(0, 0, 112), FVector(3.4f, 0.95f, 0.06f), Oro, false);   // piano d'ottone
	Prop(CylMesh, RP + FVector(90, 0, 122), FVector(0.12f, 0.12f, 0.1f), Oro, false);    // il campanello
	if (Candele) Prop(Candele, RP + FVector(-110, 0, 115), FVector(1.f), FLinearColor(1, 1, 1, 0), false);
	Prop(CubeMesh, RP + FVector(0, 0, 1), FVector(1.4f, 9.f, 0.02f), Velluto, false);    // passatoia rossa verso le stanze
	if (AActor* Ins = Prop(CubeMesh, RP + FVector(0, 70, 230), FVector(2.6f, 0.08f, 0.9f), Nero, false)) Interactables.Add({ Ins, TEXT("velluto_reception"), TEXT("Reception del Velluto — «Ingresso libero. Si paga all'uscita.»") });
	Luce(RP + FVector(0, 0, 280), 3200.f, FLinearColor(1.f, 0.25f, 0.3f), 900.f);
	Divanetto(RP + FVector(-320, -160, 0), 90.f, Viola); Divanetto(RP + FVector(320, -160, 0), -90.f, Viola);

	// ---- LE STANZE: ognuna un salottino diverso ----
	int32 Idx = 0;
	for (const FIntRect& R : Rooms) { if (R.Width() < 3 || R.Height() < 3) continue;
		const FVector C = TileToWorld(FIntPoint((R.Min.X + R.Max.X) / 2, (R.Min.Y + R.Max.Y) / 2)); const float HX = R.Width() * Tile * 0.5f - 120.f, HY = R.Height() * Tile * 0.5f - 120.f;
		const FLinearColor Col = Idx % 3 == 0 ? Velluto : Idx % 3 == 1 ? Viola : FLinearColor(0.08f, 0.02f, 0.1f);
		switch (Idx % 4) {
		case 0: Divanetto(C + FVector(0, HY - 60, 0), 0.f, Col); Divanetto(C + FVector(-HX + 60, 0, 0), 90.f, Col); Prop(CylMesh, C + FVector(0, 0, 35), FVector(0.9f, 0.9f, 0.7f), Nero); break;   // salotto con tavolino
		case 1: Palo(C); Divanetto(C + FVector(0, HY - 60, 0), 0.f, Col); Divanetto(C + FVector(0, -HY + 60, 0), 180.f, Col); break;   // sala col palo
		case 2: Prop(CubeMesh, C + FVector(0, 0, 30), FVector(2.2f, 2.6f, 0.6f), Col); Prop(CubeMesh, C + FVector(0, 120, 90), FVector(2.4f, 0.2f, 1.8f), Nero);   // alcova con letto a baldacchino
			for (int32 sx = -1; sx <= 1; sx += 2) for (int32 sy = -1; sy <= 1; sy += 2) Prop(CylMesh, C + FVector(sx * 105, sy * 125, 120), FVector(0.08f, 0.08f, 2.4f), Oro);
			Tenda(C + FVector(0, -150, 0), 0.f, Col); break;
		default: Palo(C + FVector(-HX * 0.4f, 0, 0)); Palo(C + FVector(HX * 0.4f, 0, 0)); Divanetto(C + FVector(0, HY - 60, 0), 0.f, Col); break;   // doppio palo
		}
		Tenda(C + FVector(-HX, -HY, 0), 45.f, Col); Tenda(C + FVector(HX, HY, 0), 45.f, Col);
		if (Candele) Prop(Candele, C + FVector(HX - 40, -HY + 40, 0), FVector(1.f), FLinearColor(1, 1, 1, 0), false);
		Luce(C + FVector(0, 0, 300), 2200.f, Idx % 2 ? FLinearColor(1.f, 0.12f, 0.25f) : FLinearColor(0.75f, 0.2f, 1.f), FMath::Max(HX, HY) + 500.f);
		if (++Idx >= 60) break; }
	// ---- LA SALA DELLE REGINE: la stanza più grande e lontana dall'ingresso. Sei regine, una per elemento, e la Regina dai capelli neri ----
	{ int32 Best = -1; float BS = -1.f; for (int32 i = 0; i < Rooms.Num(); i++) { const FIntRect& R = Rooms[i]; const float Sc = R.Area() * (1.f + FVector2D::Distance(FVector2D(R.Min + R.Max) * 0.5f, FVector2D(StairsUp)) / 40.f); if (Sc > BS) { BS = Sc; Best = i; } }
	  const FGolaMobDef* Base = Mobs.FindByPredicate([](const FGolaMobDef& M) { return M.Name == TEXT("Matrona del Velluto"); });
	  if (Best >= 0 && Base) { const FIntRect& R = Rooms[Best]; const FVector C = TileToWorld(FIntPoint((R.Min.X + R.Max.X) / 2, (R.Min.Y + R.Max.Y) / 2));
		Prop(CubeMesh, C + FVector(0, 0, 12), FVector(6.f, 6.f, 0.24f), Velluto); Palo(C);
		// capelli dai colori accesissimi e metallizzati (l'alone della regina ne prende il colore, i modelli li avranno lucidi come metallo)
		struct FRegina { const TCHAR* Nome; FLinearColor Capelli; FVector Off; const TCHAR* Frase; };
		const FRegina Regine[9] = {   // una regina per elemento, ognuna coi capelli del suo colore, e sopra tutte la Regina, coi capelli neri
			{ TEXT("Scarlatta, Regina del Fuoco"), FLinearColor(2.4f, 0.12f, 0.08f), FVector(-300, -260, 0), TEXT("Capelli rosso metallico. Ti brucia con le unghie e con i baci.") },
			{ TEXT("Zaffira, Regina del Gelo"), FLinearColor(1.2f, 2.2f, 2.8f), FVector(300, -260, 0), TEXT("Capelli azzurro ghiaccio metallizzati: il suo frustino ti gela.") },
			{ TEXT("Marina, Regina dell'Acqua"), FLinearColor(0.05f, 0.35f, 2.8f), FVector(0, -420, 0), TEXT("Capelli blu metallizzati come il mare di notte: ti trascina sotto.") },
			{ TEXT("Folgore, Regina del Tuono"), FLinearColor(2.6f, 2.0f, 0.3f), FVector(-420, 60, 0), TEXT("Bionda, capelli oro metallizzati: ogni bacio è una scossa.") },
			{ TEXT("Smeralda, Regina dell'Erba"), FLinearColor(0.2f, 2.6f, 0.5f), FVector(420, 60, 0), TEXT("Capelli verde smeraldo metallizzati: i suoi baci sanno di veleno e di prato.") },
			{ TEXT("Brezza, Regina del Vento"), FLinearColor(1.9f, 2.0f, 2.2f), FVector(-540, -120, 0), TEXT("Capelli argento metallizzati che non stanno mai fermi: ti fa volare via con un calcio.") },
			{ TEXT("Aurora, Regina del Sacro"), FLinearColor(2.6f, 2.5f, 2.3f), FVector(-260, 380, 0), TEXT("Capelli bianco platino che brillano: la sua luce ti acceca.") },
			{ TEXT("Notturna, Regina del Vuoto"), FLinearColor(1.4f, 0.15f, 2.6f), FVector(260, 380, 0), TEXT("Capelli viola metallico: il suo vuoto ti entra dentro.") },
			{ TEXT("Morrigan, la Regina del Velluto"), FLinearColor(0.25f, 0.25f, 0.32f), FVector(0, -150, 0), TEXT("Capelli neri come l'inchiostro, lucidi come metallo. Ha tutti gli elementi; le altre si inchinano a lei.") } };
		for (int32 q = 0; q < 9; q++) { FGolaBossDef B; B.Name = Regine[q].Nome; B.EvolvedName = B.Name; B.LairFloor = 69; B.bMini = false; B.Mob = *Base; B.Mob.Name = TEXT("Regina delle Succubi"); B.Mob.Tint = FLinearColor(0.05f, 0.02f, 0.03f); B.Mob.Aura = Regine[q].Capelli; B.Mob.Scale = q == 8 ? 1.4f : 1.25f;
			B.Mob.Voice = { TEXT("Le mie ragazze? Le hai prese tu. Ora prendi anche noi, se ci riesci."), TEXT("In ginocchio davanti alle regine."), Regine[q].Frase };
			const FTransform T(C + Regine[q].Off + FVector(0, 0, 120));
			if (AGolaFoe* Fq = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), T)) { Fq->InitBoss(B, 69); Fq->MaxHP *= q == 8 ? 0.9f : 0.45f; Fq->HP = Fq->MaxHP; Fq->FinishSpawning(T); if (!ActiveBoss) ActiveBoss = Fq; } }
		Luce(C + FVector(0, 0, 360), 5200.f, FLinearColor(1.f, 0.1f, 0.3f), 1600.f); } }
	Msg(TEXT("Piano 69 — IL VELLUTO. Moquette rossa, musica lontana, profumo dolce. Una voce dalla reception: «Benvenuto, Discensore. Ingresso libero. Le regine ti aspettano in fondo.»"));
}

void AGolaGameMode::BordelloEntra(AGolaCharacter* P, int32 Scelta) {
	if (!P) return; const int32 N = Rep.FindRef(TEXT("succubi_bordello"));
	if (Flags.Contains(TEXT("succubi_stanco"))) { Msg(TEXT("La tenutaria ti guarda e ride: «Sei ancora a pezzi dall'ultima volta. Torna quando ti sarai rimesso in piedi.»")); return; }
	Flags.Add(TEXT("succubi_stanco")); Rep.Add(TEXT("succubi_piano"), 0);
	for (FGolaQuest& Q : Quests) Q.bValeSuccubi = (Q.Have == 0);   // valgono solo le missioni ancora a zero
	World.Hour += 3.f; if (World.Hour >= 24.f) { World.Hour -= 24.f; World.Day++; }
	FadeNero(3.5f, TEXT("..."));
	P->HP = FMath::Min(P->HP, P->MaxHP * (1.f - P->Lacer / 200.f) * 0.75f);
	if (Scelta >= 0) { Msg(FString::Printf(TEXT("Scegli %s. Ti prende per mano e ti porta su un divanetto; le tende si chiudono... e la notte passa. L'ingresso era gratis, ma ne esci svuotato: la prossima discesa la fai con un quarto di vita massima in meno. Ti rimetti in sesto completando un piano della Gola o una missione della Gilda che non avevi ancora iniziato."), *CortigianaNome(Scelta))); return; }
	if (N <= 0) Msg(TEXT("La tenutaria ti affida a una cortigiana. Ti fa accomodare su un divanetto, le tende si chiudono... e la notte passa. L'ingresso era gratis, ma ne esci svuotato: la prossima discesa la fai con un quarto di vita massima in meno. Ti rimetti in sesto completando un piano della Gola o una missione della Gilda che non avevi ancora iniziato. (Dicono che giù, al piano 69, ci sia chi non si stanca mai.)"));
	else Msg(FString::Printf(TEXT("Alla Casa del Peccato lavorano le cortigiane e %d succubi del piano 69. Ti fanno accomodare su un divanetto, le tende si chiudono... e la notte passa. L'ingresso era gratis, ma ne esci svuotato: la prossima discesa la fai con un quarto di vita massima in meno. Ti rimetti in sesto completando un piano della Gola o una missione della Gilda che non avevi ancora iniziato."), N));
}

void AGolaGameMode::SuccubiPiano(int32 F) {
	if (F <= 0 || !Flags.Contains(TEXT("succubi_stanco"))) return;
	int32& Da = Rep.FindOrAdd(TEXT("succubi_piano"));
	if (Da <= 0) { Da = F; return; }   // primo piano della discesa: va completato
	if (F > Da) SuccubiLibera(TEXT("Hai completato un piano della Gola"));
}

void AGolaGameMode::SuccubiLibera(const FString& Come) {
	if (!Flags.Contains(TEXT("succubi_stanco"))) return; Flags.Remove(TEXT("succubi_stanco")); Rep.Remove(TEXT("succubi_piano"));
	Msg(Come + TEXT(": la stanchezza del peccato se ne va. Torni alla tua vita massima."));
}

// ---- le succubi del piano 69: prima seducono; se rifiuti, te ne vai o provi a scendere, combattono. Sono immortali: a zero si arrendono ----
static bool GolaEReginaVelluto(const AGolaFoe* F) { return F && F->Def.Name == TEXT("Regina delle Succubi"); }
static FString GolaNomeSuccube(const AGolaFoe* F) { return F->BossName.IsEmpty() ? F->Def.Name : F->BossName; }

void AGolaGameMode::VellutoOffri(AGolaFoe* F) {
	if (!F || bVellutoGuerra) return;
	static double Ultima = -100.0; const double Ora = GetWorld()->GetTimeSeconds(); if (Ora - Ultima < 7.0 && Ora >= Ultima) { F->bOfferta = false; return; } Ultima = Ora;   // una proposta alla volta, non un coro
	static const TCHAR* Inviti[5] = { TEXT("«Hai l'aria stanca, Discensore. Siediti con me, sul divanetto...»"), TEXT("«Non serve combattere. Resta un po'. Solo un po'.»"), TEXT("«Le regine non devono sapere niente. Vieni.»"), TEXT("«Il piano di sotto può aspettare. Io no.»"), TEXT("«Ti tolgo io il peso della spada. Fidati.»") };
	Interactables.RemoveAll([](const FInteractable& I) { return I.Kind.StartsWith(TEXT("succube:")); });
	Interactables.Add({ F, TEXT("succube:") + F->GetName(), FString::Printf(TEXT("Accetta l'invito — %s"), *GolaNomeSuccube(F)) });
	Shout(F, Inviti[FMath::RandRange(0, 4)]);
	Msg(FString::Printf(TEXT("%s ti si avvicina. [Interagisci] per accettare · allontanati o colpiscila per rifiutare."), *GolaNomeSuccube(F)));
}
void AGolaGameMode::VellutoRifiuto(AGolaFoe* F) { if (!F) return; F->bSeduce = false; F->bArresa = true; Interactables.RemoveAll([](const FInteractable& I) { return I.Kind.StartsWith(TEXT("succube:")); });
	if (bVellutoVinto) { Shout(F, TEXT("«Te ne vai già? Va bene... ma passa quando vuoi a trovarci.» *occhiolino*")); return; }
	Shout(F, TEXT("«Mi rifiuti? Che peccato... allora giochiamo in un altro modo.»")); VellutoGuerra(); }
void AGolaGameMode::VellutoAccetta(AGolaFoe* F) {
	if (!F || bVellutoGuerra) return; AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	Interactables.RemoveAll([](const FInteractable& I) { return I.Kind.StartsWith(TEXT("succube:")); });
	F->bSeduce = false; F->bArresa = true;   // soddisfatta: ti lascia in pace
	FadeNero(3.f, TEXT("..."));
	const bool bGia = Flags.Contains(TEXT("succubi_stanco"));
	Flags.Add(TEXT("succubi_stanco")); Rep.Add(TEXT("succubi_piano"), 0); for (FGolaQuest& Q : Quests) Q.bValeSuccubi = (Q.Have == 0);
	if (P) P->HP = FMath::Min(P->HP, P->MaxHP * (1.f - P->Lacer / 200.f) * 0.75f);
	Msg(bGia ? FString::Printf(TEXT("%s ti porta dietro una tenda. Il tempo si scioglie. Eri già svuotato: non ti resta molto altro da dare."), *GolaNomeSuccube(F))
		: FString::Printf(TEXT("%s ti porta dietro una tenda e il tempo si scioglie. Ne esci svuotato: vita massima -25%% finché non completi un piano o una missione della Gilda ancora da iniziare."), *GolaNomeSuccube(F)));
}
bool AGolaGameMode::VellutoBloccato() {
	if (bVellutoVinto || CurrentFloor != 69) return false;
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (GolaEReginaVelluto(*It) && !It->bArresa && !It->bDead) return true; return false;
}
void AGolaGameMode::VellutoGuerra() {
	if (bVellutoGuerra || bVellutoVinto || CurrentFloor != 69) return; bVellutoGuerra = true;
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	Interactables.RemoveAll([](const FInteractable& I) { return I.Kind.StartsWith(TEXT("succube:")); });
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->bSeduce && !It->bArresa && !It->bDead) { It->bSeduce = false; It->bHostile = true;
		if (P) { It->Aware = EGolaAware::Caccia; It->LastKnown = P->GetActorLocation(); It->SearchT = 30.f; } }
	Msg(TEXT("La musica si ferma. Le tende si chiudono, le porte si sbarrano. «Hai rifiutato le regine del Velluto.» Da qui non esci finché non vinci."));
}
void AGolaGameMode::VellutoArresa(AGolaFoe* F) {
	if (!F || F->bArresa) return; F->bArresa = true; F->bHostile = false; F->bSeduce = false; F->Stagger(0.5f);
	if (AAIController* AI = Cast<AAIController>(F->GetController())) AI->StopMovement();
	int32& N = Rep.FindOrAdd(TEXT("succubi_bordello"));
	static const TCHAR* Resta[4] = { TEXT("«Passa quando vuoi a trovarci, Discensore... ti teniamo il divanetto caldo.» *occhiolino*"), TEXT("«Mi hai battuta. Mi piaci. Torna a trovarmi, eh?» *ti sfiora la guancia*"), TEXT("«La porta per te è sempre aperta... quella sul retro.» *ride*"), TEXT("«Non dirlo alle regine, ma sei il primo che mi fa divertire così.»") };
	static const TCHAR* Va[3] = { TEXT("«Basta, basta! Hai vinto... vengo su a Soglia. Per te.»"), TEXT("«Mi trasferisco alla Casa del Peccato. Così ti vedo più spesso.» *occhiolino*"), TEXT("«Quaggiù mi annoio. Su a Soglia ci sei tu.»") };
	const bool bVa = !GolaEReginaVelluto(F) && FMath::FRand() < 0.55f;   // alcune si trasferiscono alla Casa del Peccato, altre restano qui ad aspettarti
	if (bVa) N++;
	Shout(F, GolaEReginaVelluto(F) ? TEXT("«...Va bene. Hai vinto tu. E ammetto che mi piaci.»") : bVa ? Va[FMath::RandRange(0, 2)] : Resta[FMath::RandRange(0, 3)]);
	if (!Flags.Contains(TEXT("velluto_spiegato"))) { Flags.Add(TEXT("velluto_spiegato")); Msg(TEXT("Le succubi non muoiono: si arrendono. Ti hanno preso in simpatia: alcune si trasferiscono alla Casa del Peccato, altre restano al piano 69 ad aspettarti.")); }
	if (!GolaEReginaVelluto(F)) return;
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (GolaEReginaVelluto(*It) && !It->bArresa) { Msg(FString::Printf(TEXT("%s si inginocchia. Le altre regine combattono ancora."), *GolaNomeSuccube(F))); return; }
	// tutte le regine in ginocchio: hai vinto. Si arrendono tutte, nessuna muore
	bVellutoVinto = true; bVellutoGuerra = false; int32 Altre = 0;
	int32 Restano = 0;
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if ((It->bSeduce || It->Def.Name.Contains(TEXT("Succub")) || It->Def.Name == TEXT("Matrona del Velluto")) && !It->bArresa && !It->bDead) { It->bArresa = true; It->bHostile = false; It->bSeduce = false; if (FMath::FRand() < 0.55f) Altre++; else Restano++; }
	N += Altre; ActiveBoss = nullptr; BossBarName.Empty();
	const bool bMzPrimaResa = !Flags.Contains(TEXT("velluto_vinto"));
	Flags.Add(TEXT("velluto_vinto"));
	if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) {
		if (!P->bHasFloorKey) GolaTraccia(FString::Printf(TEXT("chiave %d"), CurrentFloor));
		P->bHasFloorKey = true;
		if (bMzPrimaResa && CurrentFloor == 69 && P->HP > 0.f)
		{
			if (World.Onore >= 0.f)
			{
				Flags.Add(TEXT("morrigan_risparmiata"));
				GolaPatto::Morrigan(this);
				GolaIndizioDialogo(this, TEXT("morrigan_risparmiata"), P);
				UE_LOG(LogTemp, Display, TEXT("[REGINE] resa=verso"));
			}
			else
			{
				const FGolaAccessorio* MzSole = FGolaGear::Accessorio(TEXT("Pietra del Sole"));
				const FGolaAccessorio* MzLuna = FGolaGear::Accessorio(TEXT("Pietra della Luna"));
				if (MzSole && MzLuna && !Flags.Contains(TEXT("velluto_corone")))
				{
					P->Borsa.Add(*MzSole);
					P->Borsa.Add(*MzLuna);
					Flags.Add(TEXT("velluto_corone"));
					Msg(TEXT("Prendi dalle corone la Pietra del Sole e la Pietra della Luna. Morrigan tace."));
					UE_LOG(LogTemp, Display, TEXT("[REGINE] resa=corone gemme=2"));
				}
			}
			SaveGame(TEXT("resa delle regine"));
		}
	}
	Shout(F, TEXT("«Le porte sono aperte, Discensore. Ma passa quando vuoi a trovarci... noi regine non dimentichiamo chi ci ha battute.» *occhiolino*"));
	Msg(FString::Printf(TEXT("HAI VINTO IL VELLUTO. Le regine e la loro Regina dai capelli neri si inginocchiano, e con loro tutte le succubi: nessuna muore, sono immortali. Si vede che gli piaci. %d si trasferiscono alla Casa del Peccato (ora sono %d), %d restano quaggiù e ti salutano con un occhiolino. Le porte si aprono."), Altre, N, Restano));
}

// ---- LA CASA DEL PECCATO, dopo l'arrivo delle succubi: i cittadini ci vanno da soli, consenzienti; non riescono a resistere.
// Qualcuno non torna. Nessuno dice niente: se ne parla solo a mezza voce, se gli chiedi.
void AGolaGameMode::PeccatoGiorno() {
	const int32 N = Rep.FindRef(TEXT("succubi_bordello")); if (N <= 0 || Flags.Contains(TEXT("massacro_velluto")) || Crowd.Num() == 0) return;
	const int32 Morti = FMath::Clamp(1 + N / 6, 1, 3); int32 Fatti = 0;
	const int32 Moglie = (Rep.FindRef(TEXT("moglie_stato")) > 0 && Rep.FindRef(TEXT("moglie_stato")) < 7) ? Rep.FindRef(TEXT("moglie_ag")) : -1;
	for (int32 Tent = 0; Tent < 40 && Fatti < Morti; Tent++) { const int32 Ix = FMath::RandRange(0, Crowd.Num() - 1); if (Ix == Moglie) continue; FGolaCrowdAgent& A = Crowd[Ix];
		if (A.bDead || A.Role.Contains(TEXT("Guardia")) || A.Role == TEXT("Re") || A.Role == TEXT("Regina") || A.Role == TEXT("Principessa") || A.Role == TEXT("Cortigiana")) continue;
		A.bDead = true; if (CrowdPool.IsValidIndex(A.Body)) CrowdPool[A.Body].Agent = -1; A.Body = -1; Fatti++; }
	int32& Tot = Rep.FindOrAdd(TEXT("peccato_morti")); Tot += Fatti;
	{ int32& St = Rep.FindOrAdd(TEXT("moglie_stato")); if ((St == 2 || St == 3) && World.Day > Rep.FindRef(TEXT("moglie_giorno"))) St = 4; }   // il marito trovato con la succube non arriva al giorno dopo
	if (Fatti > 0 && (Tot <= 3 || World.Day % 4 == 0)) {
		static const TCHAR* Alba[] = { TEXT("All'alba due becchini portano fuori qualcuno dalla porta di servizio della Casa del Peccato. Sorride ancora. Nessuno si ferma a guardare."),
			TEXT("Un banco del mercato resta chiuso. Il padrone stanotte era alla Casa del Peccato. La moglie dice solo: «C'è andato lui.»"),
			TEXT("Sulla soglia della Casa del Peccato, un mazzo di fiori secchi. Il nome sul biglietto è stato cancellato."),
			TEXT("Un altro letto vuoto nei bassifondi. Lo sapevano tutti dove andava. Lo sapeva anche lui.") };
		Msg(Alba[FMath::RandRange(0, 3)]); }
}

// ---- MISSIONE: LA MOGLIE CHE ASPETTA. Il marito non torna da giorni; lo trovi alla Casa del Peccato con una succube; il giorno dopo è morto.
// Stati (Rep moglie_stato): 1 cercalo, 2 trovato, 3 lei lo sa, 4 è morto (non lo sa nessuno), 5 lo sai tu, 6 lei è vedova, 7 chiusa
static const TCHAR* GolaMariti[] = { TEXT("Bertoldo"), TEXT("Anselmo"), TEXT("Gualtiero"), TEXT("Ruggero"), TEXT("Ottone"), TEXT("Ivo") };
bool AGolaGameMode::MoglieInteract(int32 Body, AGolaCharacter* P) {
	if (!P || !CrowdPool.IsValidIndex(Body) || CrowdPool[Body].Agent < 0 || !Crowd.IsValidIndex(CrowdPool[Body].Agent)) return false;
	const int32 Ag = CrowdPool[Body].Agent; FGolaCrowdAgent& A = Crowd[Ag]; int32& St = Rep.FindOrAdd(TEXT("moglie_stato"));
	const FString Mar = GolaMariti[FMath::Abs(Rep.FindRef(TEXT("moglie_n"))) % UE_ARRAY_COUNT(GolaMariti)];
	if (St == 0 || St == 7) {   // una moglie qualunque, se le succubi sono già in città
		if (Rep.FindRef(TEXT("succubi_bordello")) <= 0 || !A.bFemale || A.bDead || (A.Seed % 5u) != 0u || A.Role == TEXT("Cortigiana")) return false;
		if (St == 7) { Rep.FindOrAdd(TEXT("moglie_n"))++; } const FString M2 = GolaMariti[Rep.FindRef(TEXT("moglie_n")) % UE_ARRAY_COUNT(GolaMariti)];
		St = 1; Rep.Add(TEXT("moglie_ag"), Ag);
		Msg(FString::Printf(TEXT("%s (%s), furiosa: «Tu! Sei un Discensore, no? Mio marito %s non torna a casa da quattro giorni. QUATTRO. Il lavoro, dice. Io lo so dov'è il suo lavoro. Trovalo e portamelo qui per un orecchio!»  (Missione: cerca %s — prova alla Casa del Peccato)"), *A.Name, *A.Role, *M2, *M2));
		return true; }
	if (Ag != Rep.FindRef(TEXT("moglie_ag"))) return false;
	if (St == 1) { Msg(FString::Printf(TEXT("%s: «Allora? Non stare lì impalato. %s. Trovalo.»"), *A.Name, *Mar)); return true; }
	if (St == 2) { St = 3; Msg(FString::Printf(TEXT("%s ascolta senza muoversi. «Con una di quelle.» Stringe il grembiule fino a farsi diventare bianche le nocche. «Torna là e dillo a quella cosa che %s ha una casa. Che ha una moglie.»"), *A.Name, *Mar)); return true; }
	if (St == 3) { Msg(FString::Printf(TEXT("%s: «Gliel'hai detto? Torna da lui. Ti prego.»"), *A.Name)); return true; }
	if (St == 4 || St == 5) { St = 6; AddOnore(2.f, TEXT("hai detto la verità a una vedova"));
		Msg(FString::Printf(TEXT("Glielo dici. %s non piange subito. Si siede sulla soglia. «Lo sapevo. Lo sapevo dalla prima sera.» Poi piange.  (Parla ancora con lei, se vuoi restarle accanto.)"), *A.Name)); return true; }
	if (St == 6) { const double Ora = GetWorld()->GetTimeSeconds();
		if (Ora - MoglieInvitoT < 12.0) { St = 7; MoglieInvitoT = -100.0; FadeNero(3.5f, TEXT("...")); World.Hour += 6.f; if (World.Hour >= 24.f) { World.Hour -= 24.f; World.Day++; }
			Msg(FString::Printf(TEXT("Resti. La notte passa. Al mattino %s ti prepara qualcosa di caldo e per la prima volta da giorni sorride. «Non dirlo a nessuno.» Non lo dici a nessuno."), *A.Name)); return true; }
		MoglieInvitoT = Ora; Msg(FString::Printf(TEXT("%s ti prende la mano. «Non voglio stare sola, stanotte. Resti?»  (Parla di nuovo con lei per restare, oppure vai via)"), *A.Name)); return true; }
	return false;
}
void AGolaGameMode::MoglieInterno(const FVector& O, float W, float D) {
	const int32 St = Rep.FindRef(TEXT("moglie_stato")); if (St != 1 && St != 3 && St != 4) return;
	const FVector Pm = O + FVector(W / 2 - 200, 60, 0);
	if (St == 4) { if (AActor* Ld = Prop(CubeMesh, Pm + FVector(0, 0, 25), FVector(1.9f, 0.8f, 0.5f), FLinearColor(0.3f, 0.02f, 0.06f))) { InteriorActors.Add(Ld); Interactables.Add({ Ld, TEXT("moglie_vuoto"), TEXT("Il divanetto dove stava lui") }); } return; }
	AActor* Uomo = nullptr;   // il marito: modello vero, seduto sul divanetto, pallido e felice
	{ FGolaMobDef Gm; Gm.Name = TEXT("Marito"); Gm.Fam = EGolaFam::Errante; Gm.HP = 30; Gm.Speed = 0; Gm.Scale = 1.f; Gm.XP = 0; Gm.Tint = FLinearColor(0.8f, 0.75f, 0.7f); Gm.Attacks = { FGolaAttackDef{} }; Gm.Voice = { TEXT("«Dille che sto bene. Torno domani.»") };
	  const FTransform Tm(FRotator(0, -90, 0), Pm + FVector(0, -10, 100));
	  if (AGolaFoe* Mf = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), Tm)) { Mf->Init(Gm, 1, false); Mf->bHostile = false; Mf->bArresa = true; Mf->FinishSpawning(Tm); InteriorActors.Add(Mf); Uomo = Mf; } }
	if (!Uomo) { Uomo = Prop(CylMesh, Pm + FVector(0, 0, 85), FVector(0.45f, 0.45f, 1.7f), FLinearColor(0.35f, 0.28f, 0.22f)); if (Uomo) InteriorActors.Add(Uomo); }
	AActor* Div = Prop(CubeMesh, Pm + FVector(0, 0, 25), FVector(1.9f, 0.8f, 0.5f), FLinearColor(0.42f, 0.02f, 0.06f)); if (Div) InteriorActors.Add(Div);
	if (const FGolaMobDef* Ds = Mobs.FindByPredicate([](const FGolaMobDef& M) { return M.Name == TEXT("Succube"); })) { const FVector At = Pm + FVector(110, 0, 110);
		if (AGolaFoe* Sf = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(FRotator(0, 180, 0), At))) { Sf->Init(*Ds, 69, false); Sf->bSeduce = false; Sf->bHostile = false; Sf->bArresa = true;
			Sf->Def.Voice = { TEXT("«Shh. Non svegliarlo. È così felice.»"), TEXT("«È venuto da solo, Discensore. Tutti vengono da soli.»") }; Sf->FinishSpawning(FTransform(FRotator(0, 180, 0), At)); InteriorActors.Add(Sf); } }
	if (Uomo) Interactables.Add({ Uomo, TEXT("moglie_marito"), FString::Printf(TEXT("Parla con %s"), GolaMariti[Rep.FindRef(TEXT("moglie_n")) % UE_ARRAY_COUNT(GolaMariti)]) });
}
void AGolaGameMode::MoglieCasa(const FString& K, AGolaCharacter* P) {
	int32& St = Rep.FindOrAdd(TEXT("moglie_stato")); const FString Mar = GolaMariti[Rep.FindRef(TEXT("moglie_n")) % UE_ARRAY_COUNT(GolaMariti)];
	if (K == TEXT("moglie_marito")) {
		if (St == 1) { St = 2; Rep.Add(TEXT("moglie_giorno"), World.Day);
			Msg(FString::Printf(TEXT("%s è pallido, magrissimo, felice. Accanto a lui una succube gli accarezza i capelli. «Mia moglie? Dille che sto bene. Dille che... no. Non dirle niente. Torno domani. Domani.» Non si alza."), *Mar)); }
		else if (St == 3) Msg(FString::Printf(TEXT("«Ha detto così? Che ho una casa?» %s ride piano, senza fiato. «Domani. Te lo giuro. Domani torno.» La succube ti guarda e scuote la testa, dolce."), *Mar));
		return; }
	if (K == TEXT("moglie_vuoto") && St == 4) { St = 5;
		Msg(TEXT("Il divanetto è vuoto. La tenutaria si avvicina: «Il tuo amico? Stanotte. Non ha sofferto, se è questo che vuoi sapere. Sorrideva.» Qualcuno dovrà dirlo a sua moglie.")); }
}

// ---- LE TRENTA CORTIGIANE della Casa del Peccato: per tutti i gusti, ognuna col suo nome, il suo colore e il suo modo di fare; scegli tu con chi.
// Corpi (per i modelli): da snelle a curvy leggere (un po' più di seno e fianchi), sempre con pochissima pancia; nessuna grassa. Altezze diverse.
namespace { struct FCortigiana { const TCHAR* Nome; const TCHAR* Come; FLinearColor Tinta; const TCHAR* Frase; };
	const FCortigiana GCortigiane[30] = {
		{ TEXT("Rosalba"), TEXT("rossa e ridente"), FLinearColor(0.7f, 0.12f, 0.12f), TEXT("«Ridi, Discensore. Qui sotto si ride, sopra si muore.»") },
		{ TEXT("Ilaria"), TEXT("timida, legge poesie"), FLinearColor(0.55f, 0.55f, 0.75f), TEXT("«Ti leggo qualcosa? Le parole fanno meno male del dungeon.»") },
		{ TEXT("Morgana"), TEXT("occhi da strega"), FLinearColor(0.25f, 0.1f, 0.35f), TEXT("«Vedo la Gola nei tuoi occhi. Vieni, te la tolgo per una notte.»") },
		{ TEXT("Bianca"), TEXT("pelle di latte, voce bassa"), FLinearColor(0.9f, 0.88f, 0.85f), TEXT("«Parla piano. Qui le pareti ascoltano.»") },
		{ TEXT("Zelia"), TEXT("ballerina del sud"), FLinearColor(0.85f, 0.5f, 0.1f), TEXT("«Balli con me prima? Poi vediamo.»") },
		{ TEXT("Vera"), TEXT("ex Discensore, cicatrice sul collo"), FLinearColor(0.35f, 0.35f, 0.3f), TEXT("«Anch'io scendevo. Poi ho trovato un lavoro dove si muore meno.»") },
		{ TEXT("Ninfa"), TEXT("capelli verdi, ride di tutto"), FLinearColor(0.2f, 0.6f, 0.35f), TEXT("«Hai la faccia di uno che ha visto un drago. L'hai visto? Raccontami!»") },
		{ TEXT("Clotilde"), TEXT("matura, elegante"), FLinearColor(0.45f, 0.08f, 0.15f), TEXT("«I ragazzi vanno da quelle giovani. Gli uomini vengono da me.»") },
		{ TEXT("Perla"), TEXT("gemme ovunque"), FLinearColor(0.85f, 0.85f, 0.95f), TEXT("«Mi hai portato qualcosa che luccica? Scherzo. Quasi.»") },
		{ TEXT("Sabina"), TEXT("del porto, lingua lunga"), FLinearColor(0.2f, 0.35f, 0.55f), TEXT("«Al porto ne ho sentite tante. Tu ne hai una nuova?»") },
		{ TEXT("Lucrezia"), TEXT("nobile decaduta"), FLinearColor(0.55f, 0.15f, 0.45f), TEXT("«Mia madre aveva un palazzo nella Corte. Io ho un divanetto. Accomodati.»") },
		{ TEXT("Tea"), TEXT("dolce, porta il tè"), FLinearColor(0.6f, 0.45f, 0.3f), TEXT("«Tè caldo? Per prima cosa ti scaldo le mani.»") },
		{ TEXT("Giada"), TEXT("occhi verdi, sguardo duro"), FLinearColor(0.1f, 0.5f, 0.3f), TEXT("«Non parlo molto. Non serve.»") },
		{ TEXT("Fiamma"), TEXT("capelli di fuoco, temperamento uguale"), FLinearColor(0.95f, 0.3f, 0.05f), TEXT("«Se mi fai arrabbiare ti butto fuori dalla finestra. Con affetto.»") },
		{ TEXT("Selene"), TEXT("lavora solo di notte"), FLinearColor(0.7f, 0.75f, 0.9f), TEXT("«La luna non scende nella Gola. Io sì, ogni tanto, nei sogni.»") },
		{ TEXT("Marta"), TEXT("ex lavandaia, mani forti"), FLinearColor(0.5f, 0.4f, 0.35f), TEXT("«Ti sciolgo le spalle. Le hai di pietra.»") },
		{ TEXT("Ondina"), TEXT("canta canzoni del mare"), FLinearColor(0.15f, 0.55f, 0.7f), TEXT("«Ti canto quella del pescatore che non tornò. È bella, giuro.»") },
		{ TEXT("Viola"), TEXT("profuma di violette"), FLinearColor(0.45f, 0.25f, 0.65f), TEXT("«Senti? Violette. Le compro dalla vecchia del mercato, l'unica cosa pulita di Soglia.»") },
		{ TEXT("Agata"), TEXT("gioca a carte, bara"), FLinearColor(0.3f, 0.15f, 0.1f), TEXT("«Una mano a carte? Se vinci tu, decidi tu.»") },
		{ TEXT("Elettra"), TEXT("vivace, non sta mai ferma"), FLinearColor(0.95f, 0.85f, 0.2f), TEXT("«Dai dai dai, che la notte è corta!»") },
		{ TEXT("Nives"), TEXT("dal nord, fredda poi no"), FLinearColor(0.8f, 0.9f, 1.f), TEXT("«Da noi si dice: il ghiaccio si scioglie piano. Siediti.»") },
		{ TEXT("Dalia"), TEXT("fiori nei capelli"), FLinearColor(0.85f, 0.35f, 0.5f), TEXT("«Un fiore per te. Lo so, i Discensori non portano fiori. Tienilo lo stesso.»") },
		{ TEXT("Ginevra"), TEXT("sogna di andarsene"), FLinearColor(0.75f, 0.6f, 0.35f), TEXT("«Un giorno prendo l'argano e salgo, e non torno più. Tu sai cosa c'è lassù?»") },
		{ TEXT("Mora"), TEXT("pelle scura, risata enorme"), FLinearColor(0.3f, 0.18f, 0.12f), TEXT("«Ah! Un altro Discensore serio. Vieni, ti faccio ridere io.»") },
		{ TEXT("Iole"), TEXT("tatuaggi di serpenti"), FLinearColor(0.2f, 0.4f, 0.15f), TEXT("«Ognuno di questi serpenti è un uomo che mi ha detto bugie.»") },
		{ TEXT("Livia"), TEXT("ex attrice del Teatro dei Bardi"), FLinearColor(0.65f, 0.2f, 0.25f), TEXT("«Stasera recito la parte della ragazza innamorata. Ti piace?»") },
		{ TEXT("Orsola"), TEXT("alta e atletica, ride piano"), FLinearColor(0.45f, 0.3f, 0.2f), TEXT("«Non avere paura. Sono alta, ma sono gentile.»") },
		{ TEXT("Cinzia"), TEXT("vende segreti"), FLinearColor(0.35f, 0.3f, 0.5f), TEXT("«So chi va con chi in tutta Soglia. Anche nella Corte. Vuoi sapere?»") },
		{ TEXT("Miele"), TEXT("dolcissima, parla di cibo"), FLinearColor(0.95f, 0.7f, 0.25f), TEXT("«Hai mangiato? Sei magrissimo. Prima ti do da mangiare.»") },
		{ TEXT("Notte"), TEXT("non dice il suo vero nome"), FLinearColor(0.05f, 0.04f, 0.08f), TEXT("«Il mio nome? Chiamami come vuoi. Domani non te lo ricorderai.»") } };
}
FString AGolaGameMode::CortigianaNome(int32 i) { return GCortigiane[FMath::Clamp(i, 0, 29)].Nome; }
void AGolaGameMode::CortigianeInterno(const FVector& O, float W, float D) {
	// (13 nov, Brendon) LA CASA DEL PECCATO come un locale da spogliarello medievale: palco con i pali a ovest, stanzini privati con la tenda
	// lungo la parete est e ai lati dell'ingresso, il bancone a nord, e il CENTRO SGOMBRO (circa 20 x 18 m) per uno scontro con un padrone.
	// Le ballerine sono sempre vestite: il locale è sensuale, mai esplicito (le scene private vanno in dissolvenza).
	const FLinearColor Velluto(0.42f, 0.02f, 0.06f), Prugna(0.25f, 0.03f, 0.22f), Oro(0.85f, 0.62f, 0.2f), Legno(0.22f, 0.12f, 0.07f);
	auto Bx = [&](FVector L, FVector Sz, FLinearColor C, bool bCol = true) -> AActor* { AActor* A = Prop(CubeMesh, O + L, Sz / 100.f, C, bCol); if (A) InteriorActors.Add(A); return A; };
	auto Cy = [&](FVector L, FVector Sz, FLinearColor C, bool bCol = true) -> AActor* { AActor* A = Prop(CylMesh, O + L, Sz / 100.f, C, bCol); if (A) InteriorActors.Add(A); return A; };
	auto Luce = [&](FVector L, float I, FLinearColor C, float R) { if (APointLight* Lp = GetWorld()->SpawnActor<APointLight>(O + L, FRotator::ZeroRotator)) {
		Lp->PointLightComponent->SetIntensity(I); Lp->PointLightComponent->SetLightColor(C); Lp->PointLightComponent->SetAttenuationRadius(R); Lp->PointLightComponent->SetCastShadows(false); InteriorActors.Add(Lp); } };
	auto Cortigiana = [&](int32 k, FVector At, float Yaw, bool bPalco) {
		const FCortigiana& Cg = GCortigiane[FMath::Clamp(k, 0, 29)];
		FGolaMobDef G; G.Name = FString(TEXT("Cortigiana ")) + Cg.Nome; G.Fam = EGolaFam::Errante; G.HP = 30; G.Speed = 0; G.Scale = 0.85f + 0.04f * (k % 5); G.XP = 0; G.Tint = Cg.Tinta; G.Attacks = { FGolaAttackDef{} };
		G.Voice = { Cg.Frase };
		const FTransform T(FRotator(0, Yaw, 0), O + At + FVector(0, 0, 110));
		if (AGolaFoe* Cf = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), T)) { Cf->Init(G, 1, false); Cf->bHostile = false; Cf->bArresa = true; Cf->FinishSpawning(T); InteriorActors.Add(Cf);
			Interactables.Add({ Cf, FString::Printf(TEXT("cortigiana:%d"), k), bPalco ? FString::Printf(TEXT("%s balla sul palco — Scegli (%s)"), Cg.Nome, Cg.Come) : FString::Printf(TEXT("Scegli %s — %s"), Cg.Nome, Cg.Come) }); } };
	// ---- IL PALCO (ovest): pedana rialzata col bordo dorato, tre pali, tre ballerine, luci rosa e viola dall'alto
	const float Px = -W / 2 + 420.f, PW = 560.f, PD = 1100.f;
	Bx(FVector(Px, 0, 30), FVector(PW, PD, 60), Prugna);
	Bx(FVector(Px + PW / 2 + 6, 0, 32), FVector(12, PD + 20, 64), Oro * 0.7f, false);
	for (int32 p = 0; p < 3; p++) { const FVector Pp(Px + 40.f, -340.f + p * 340.f, 0.f);
		Cy(Pp + FVector(0, 0, 60 + 210), FVector(9, 9, 420), Oro, false); Cy(Pp + FVector(0, 0, 66), FVector(60, 60, 12), Oro * 0.5f, false);
		Cortigiana(p, Pp + FVector(45.f, 0, 60.f), 0.f, true);
		Luce(Pp + FVector(120, 0, 420), 5200.f, p == 1 ? FLinearColor(0.75f, 0.2f, 0.85f) : FLinearColor(1.f, 0.25f, 0.45f), 700.f); }
	Bx(FVector(-W / 2 + 20, 0, 300), FVector(20, PD + 200, 600), Velluto * 0.8f, false);   // il drappo di velluto dietro il palco
	// tavolini tondi a semicerchio davanti al palco (il resto della sala resta vuoto)
	for (int32 t = 0; t < 4; t++) { const FVector Tp(Px + PW / 2 + 260.f, -480.f + t * 320.f, 0.f);
		UStaticMesh* Tm = GolaMeshPH(TEXT("round_wooden_table_02")); UStaticMesh* Sg = GolaMeshPH(TEXT("wooden_stool_01"));
		if (Tm) { if (AActor* A = Prop(Tm, O + Tp, FVector(1.f), FLinearColor(1, 1, 1, 0))) InteriorActors.Add(A); } else Cy(Tp + FVector(0, 0, 38), FVector(80, 80, 76), Legno);
		if (Sg) for (int32 s2 = 0; s2 < 2; s2++) if (AActor* A = Prop(Sg, O + Tp + FVector(s2 ? 70.f : -70.f, 40.f, 0.f), FVector(1.f), FLinearColor(1, 1, 1, 0), false)) InteriorActors.Add(A); }
	// ---- GLI STANZINI PRIVATI: 6 lungo la parete est, 4 ai lati dell'ingresso (sud). Pareti, tenda socchiusa, divanetto, lume rosso; la cortigiana aspetta sulla soglia
	const float SW = 300.f, SD = 300.f, SH = 300.f;
	auto Stanzino = [&](FVector C, float Yaw, int32 k) {   // C = centro dello stanzino; Yaw = verso dove si apre (la sala)
		const FRotator R(0, Yaw, 0); auto Q = [&](FVector Loc) { return C + R.RotateVector(Loc); };
		auto Pz = [&](FVector Loc, FVector Sz, FLinearColor Cl, bool bCol) { if (AActor* A = Bx(Q(Loc), Sz, Cl, bCol)) A->SetActorRotation(R); };
		Pz(FVector(-SD / 2, 0, SH / 2), FVector(16, SW, SH), Velluto * 0.7f, true);               // fondo
		Pz(FVector(0, -SW / 2, SH / 2), FVector(SD, 16, SH), Legno, true);                          // pareti laterali
		Pz(FVector(0, SW / 2, SH / 2), FVector(SD, 16, SH), Legno, true);
		Pz(FVector(SD / 2, -SW / 4 - 20, SH / 2 + 20), FVector(8, SW / 2 - 40, SH - 40), Velluto, false);   // tenda socchiusa
		Pz(FVector(-SD / 2 + 70, 0, 25), FVector(90, SW - 70, 50), Prugna, true);                   // divanetto
		Pz(FVector(-SD / 2 + 25, 0, 75), FVector(30, SW - 70, 70), Prugna * 0.8f, false);
		Pz(FVector(0, 0, SH + 8), FVector(SD + 10, SW + 10, 16), Legno * 0.8f, true);               // tettoia
		Luce(Q(FVector(-40, 0, SH - 60)), 900.f, FLinearColor(1.f, 0.2f, 0.18f), 300.f);
		Cortigiana(k, Q(FVector(SD / 2 + 70, SW / 4, 0)), Yaw + 180.f, false); };
	for (int32 s3 = 0; s3 < 6; s3++) Stanzino(FVector(W / 2 - SD / 2 - 20, -D / 2 + 520.f + s3 * (SW + 40.f), 0), 180.f, 3 + s3);
	for (int32 s4 = 0; s4 < 2; s4++) { Stanzino(FVector(-W / 2 + 760.f + s4 * (SW + 40.f), -D / 2 + SD / 2 + 20, 0), 90.f, 9 + s4);
		Stanzino(FVector(W / 2 - 1100.f + s4 * (SW + 40.f), -D / 2 + SD / 2 + 20, 0), 90.f, 11 + s4); }
	// un giro di colonne dorate attorno al centro: delimitano l'arena senza ingombrarla (raggio ~ 9 m)
	for (int32 c2 = 0; c2 < 10; c2++) { const float Ac = c2 * 36.f + 18.f; const FVector Cp(FMath::Cos(FMath::DegreesToRadians(Ac)) * 1050.f + 150.f, FMath::Sin(FMath::DegreesToRadians(Ac)) * 900.f, 0.f);
		Cy(Cp + FVector(0, 0, 300), FVector(46, 46, 600), Oro * 0.45f); Cy(Cp + FVector(0, 0, 8), FVector(70, 70, 16), Oro * 0.3f, false); }
	for (int32 l2 = -1; l2 <= 1; l2 += 2) if (UStaticMesh* Lm = GolaMeshPH(TEXT("lantern_chandelier_01"))) if (AActor* A = Prop(Lm, O + FVector(150.f + l2 * 500.f, 0, 430), FVector(1.4f), FLinearColor(1, 1, 1, 0), false)) InteriorActors.Add(A);
	// luce della sala: bassa e calda, rossa ai margini; il centro resta in penombra (lo spazio dello scontro)
	Luce(FVector(0, 0, 520), 2600.f, FLinearColor(0.9f, 0.45f, 0.35f), 1800.f);
	Luce(FVector(W / 4, D / 4, 420), 2200.f, FLinearColor(0.8f, 0.15f, 0.3f), 1200.f);
	Luce(FVector(W / 4, -D / 4, 420), 2200.f, FLinearColor(0.8f, 0.15f, 0.3f), 1200.f);
}

