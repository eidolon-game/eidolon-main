// LA GOLA — i bassifondi di Soglia: i tossici di cenere, la storia di Lenzo, i medici della peste (richieste di Brendon 9-11, 8 nov 2026)
// - Agli angoli dei bassifondi figure smagrite e spente, sedute o sdraiate contro i muri, che chiedono monete o cenere bianca.
//   Raccontato per allusioni, come il resto della cenere bianca nel gioco: niente dettagli dell'uso, niente scene grafiche.
// - LENZO: ti chiede monete. Se non gliele dai, resta lì. Se gliele dai, la volta dopo lo trovi alterato: ti ringrazia, giura che è l'ultima
//   volta, gli cola il sangue dal naso. Vai a chiamare un medico: quando torni è morto per terra, con la gente attorno.
// - I MEDICI DELLA PESTE: neri, mantello, cappello a tesa larga, maschera a becco bianca. Ospedale nei bassifondi, carri medici per la città.
//   Nella Gola, a caso, un medico in una zona tranquilla (1 piano su 5, 1 su 50 in quelli dei padroni): vende cure a 5 volte il prezzo,
//   compra la metà dei negozi di città. I mostri che gli porti addosso lo attaccano: si difende, ma può morire.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaAudio.h"
#include "Kismet/GameplayStatics.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "EngineUtils.h"
#include "TimerManager.h"

void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

namespace {
	UAnimSequence* AnimCitt(const FString& As, const TCHAR* Act) {
		UAnimSequence* A = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_%s.A_%s_%s"), *As, *As, Act, *As, Act), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (A) { A->AddToRoot();   // mai liberata mentre è in uso (vedi i crash dei mostri dell'8 nov)
#if WITH_EDITOR
			A->WaitOnExistingCompression(true); if (!A->IsCompressedDataValid()) return nullptr;
#endif
		} return A; }
	// trova un punto di strada libero attorno a C (niente muri): raggio da R0 a R1
	bool PuntoLibero(UWorld* W, const FVector& C, float R0, float R1, FVector& Out) {
		for (int32 t = 0; t < 30; t++) { const FVector P = C + FRotator(0, FMath::FRandRange(0.f, 360.f), 0).Vector() * FMath::FRandRange(R0, R1);
			FHitResult H; if (!W->LineTraceSingleByChannel(H, P + FVector(0, 0, 600), P - FVector(0, 0, 600), ECC_WorldStatic)) continue;
			const FVector G = H.ImpactPoint; FCollisionQueryParams Q; if (W->OverlapAnyTestByChannel(G + FVector(0, 0, 100), FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeSphere(45.f), Q)) continue;
			Out = G; return true; }
		return false; }
}

// la maschera a becco, il cappello a tesa larga, tutto nero: il medico della peste
void AGolaGameMode::MedicoVesti(USkeletalMeshComponent* K, uint32 Seme) {
	if (!K) return; TintByName(K, BaseMat, Seme, FLinearColor(0.025f, 0.022f, 0.025f));
	auto Pezzo = [&](UStaticMesh* M, FVector Loc, FRotator Rot, FVector Sc, FLinearColor C) { UStaticMeshComponent* X = NewObject<UStaticMeshComponent>(K->GetOwner()); if (!X || !M) return;
		X->SetStaticMesh(M); X->SetCollisionEnabled(ECollisionEnabled::NoCollision); X->RegisterComponent(); X->AttachToComponent(K, FAttachmentTransformRules::KeepRelativeTransform, TEXT("head"));
		X->SetRelativeLocationAndRotation(Loc, Rot); X->SetWorldScale3D(Sc); if (UMaterialInstanceDynamic* Mi = UMaterialInstanceDynamic::Create(BaseMat, X)) { Mi->SetVectorParameterValue("Color", C); X->SetMaterial(0, Mi); } };
	// gli assi dell'osso della testa cambiano da rig a rig: becco in avanti (+Y del rig MakeHuman), cappello sopra (+Z)
	Pezzo(SphereMesh, FVector(0, 14, 2), FRotator(0, 0, 90), FVector(0.1f, 0.1f, 0.3f), FLinearColor(0.85f, 0.82f, 0.74f));   // il becco
	Pezzo(CylMesh, FVector(0, 0, 16), FRotator::ZeroRotator, FVector(0.62f, 0.62f, 0.03f), FLinearColor(0.02f, 0.02f, 0.02f));    // tesa larga
	Pezzo(CylMesh, FVector(0, 0, 24), FRotator::ZeroRotator, FVector(0.28f, 0.28f, 0.2f), FLinearColor(0.02f, 0.02f, 0.02f));     // cupola
}

AActor* AGolaGameMode::FiguraCitta(const FString& As, const FVector& L, float Yaw, const TCHAR* Anim, bool bLoop, FLinearColor Col, uint32 Seme) {
	USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), *As, *As, *As)); if (!SK) return nullptr;
	ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(L, FRotator(0, Yaw, 0)); if (!SA) return nullptr;
	USkeletalMeshComponent* C = SA->GetSkeletalMeshComponent(); C->SetSkeletalMesh(SK); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	GolaGroundRig(SA, L.Z); TintByName(C, BaseMat, Seme, Col);
	if (UAnimSequence* An = AnimCitt(As, Anim)) C->PlayAnimation(An, bLoop);
	FloorActors.Add(SA); return SA;
}

void AGolaGameMode::BassifondiCostruisci() {
	FVector C = FVector(9000.f, -9000.f, 0.f); for (const FInteractable& I : Interactables) if (I.Actor && I.Label.Contains(TEXT("Tombino dei bassifondi"))) { C = I.Actor->GetActorLocation(); break; }
	BassiC = C; TossiciCostruisci(); OspedaleCostruisci();
}
void AGolaGameMode::TossiciCostruisci() {
	Tossici.Empty(); LenzoA = nullptr; const FVector C = BassiC;
	// i tossici di cenere: seduti o sdraiati contro i muri, smagriti e spenti
	static const TCHAR* Chi[8] = { TEXT("Lenzo"), TEXT("una donna senza età"), TEXT("un ragazzo coi denti grigi"), TEXT("un vecchio Discensore"), TEXT("una figura nel mantello"), TEXT("un uomo che conta le dita"), TEXT("una ragazza scalza"), TEXT("qualcuno che dorme") };
	const bool bMorto = Flags.Contains(TEXT("lenzo_morto")), bDato = Flags.Contains(TEXT("lenzo_dato"));
	if (bDato && !Flags.Contains(TEXT("lenzo_alterato"))) Flags.Add(TEXT("lenzo_alterato"));   // la volta dopo che gli hai dato le monete lo trovi alterato
	for (int32 i = 0; i < 8; i++) { FVector L; if (!PuntoLibero(GetWorld(), C, i == 0 ? 300.f : 450.f, i == 0 ? 600.f : 1500.f, L)) continue;
		const FString As = FString::Printf(TEXT("Cittadino_%d"), 1 + (i * 5) % 6); const bool bSdraiato = (i == 0 && bMorto) || (i != 0 && i % 3 == 0);
		const FLinearColor Pal = FLinearColor(0.28f, 0.27f, 0.25f);   // vestiti spenti
		AActor* A = FiguraCitta(As, L, FMath::FRandRange(0.f, 360.f), bSdraiato ? TEXT("Death") : TEXT("Sit"), !bSdraiato, Pal, 7000 + i);
		if (!A) continue; A->SetActorScale3D(FVector(0.88f, 0.88f, 0.97f));   // smagriti
		if (i == 0 && Flags.Contains(TEXT("lenzo_alterato")) && !bMorto) if (USkeletalMeshComponent* K = Cast<ASkeletalMeshActor>(A)->GetSkeletalMeshComponent()) { if (UAnimSequence* An = AnimCitt(As, TEXT("Idle"))) K->PlayAnimation(An, true); K->SetPlayRate(0.55f); }   // alterato: in piedi, ondeggia lento
		Tossici.Add(A); if (i == 0) LenzoA = A;
		const FString Lb = i == 0 ? (bMorto ? FString(TEXT("Lenzo — non respira più")) : FString(TEXT("Parla — Lenzo, contro il muro"))) : FString::Printf(TEXT("Parla — %s, contro il muro"), Chi[i]);
		Interactables.Add({ A, FString::Printf(TEXT("tossico:%d"), i), Lb });
		if (i == 0 && bMorto) for (int32 k = 0; k < 4; k++) { const float Ag = k * 90.f + 20.f; const FVector Gl = L + FRotator(0, Ag, 0).Vector() * 170.f;   // la gente attorno
			FiguraCitta(FString::Printf(TEXT("Cittadino_%d"), 1 + (k + 2) % 6), Gl, Ag + 180.f, TEXT("Idle"), true, FLinearColor(0.35f, 0.3f, 0.26f), 7100 + k); } }
}
void AGolaGameMode::OspedaleCostruisci() {
	const FVector C = BassiC;
	// l'OSPEDALE dei medici della peste: una tenda bianca grande, due medici
	{ FVector H; if (PuntoLibero(GetWorld(), C, 1600.f, 2600.f, H)) {
		Prop(CubeMesh, H + FVector(0, 0, 160), FVector(6.f, 4.f, 3.2f), FLinearColor(0.78f, 0.76f, 0.7f));   // la tenda
		Prop(CubeMesh, H + FVector(0, -205, 230), FVector(0.25f, 0.05f, 1.2f), FLinearColor(0.5f, 0.05f, 0.05f), false); Prop(CubeMesh, H + FVector(0, -205, 260), FVector(1.f, 0.05f, 0.25f), FLinearColor(0.5f, 0.05f, 0.05f), false);   // il segno sul telo
		for (int32 k = 0; k < 2; k++) if (AActor* Md = FiguraCitta(FString::Printf(TEXT("Cittadino_%d"), 3 + k), H + FVector(-180.f + k * 360.f, -330.f, 0), 180.f, TEXT("Idle"), true, FLinearColor::Black, 7300 + k)) {
			MedicoVesti(Cast<ASkeletalMeshActor>(Md)->GetSkeletalMeshComponent(), 7300 + k); Interactables.Add({ Md, TEXT("medico_citta"), TEXT("Parla — medico della peste (ospedale: cure)") }); } } }
	// i CARRI MEDICI sparsi per la città, ognuno col suo medico
	UStaticMesh* Carro = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Env/SM_Soglia_Carro.SM_Soglia_Carro"));
	for (int32 c = 0; c < 3 && c < PiazzePos.Num(); c++) { FVector Cl; if (!PuntoLibero(GetWorld(), PiazzePos[(c * 2 + 1) % PiazzePos.Num()], 700.f, 1200.f, Cl)) continue;
		if (Carro) { if (AActor* Cr = Prop(Carro, Cl, FVector(1.f), FLinearColor(0.82f, 0.8f, 0.74f))) Cr->SetActorRotation(FRotator(0, c * 70.f, 0)); }
		if (AActor* Md = FiguraCitta(TEXT("Cittadino_5"), Cl + FVector(220, 0, 0), 90.f, TEXT("Idle"), true, FLinearColor::Black, 7400 + c)) { MedicoVesti(Cast<ASkeletalMeshActor>(Md)->GetSkeletalMeshComponent(), 7400 + c);
			Interactables.Add({ Md, TEXT("medico_citta"), TEXT("Parla — medico della peste (carro medico: cure)") }); } }
}

void AGolaGameMode::TossicoParla(int32 i) {
	static const TCHAR* Biasci[] = { TEXT("«...una moneta... solo una... per mangiare, giuro...»"), TEXT("«Hai della neve bianca? No? ...allora una moneta. Una.»"), TEXT("Non ti guarda. Si gratta il braccio fino a farlo diventare rosso."),
		TEXT("«Ero un Discensore anch'io. Rango C. Poi... poi niente.»"), TEXT("«Non dirlo a mia madre. Lei crede che lavoro al porto.»"), TEXT("Dorme, o fa finta. Ha le labbra grigie.") };
	if (i != 0) { Msg(Biasci[(i + World.Day) % UE_ARRAY_COUNT(Biasci)]); return; }
	if (Flags.Contains(TEXT("lenzo_morto"))) { Msg(TEXT("Lenzo è per terra, gli occhi aperti verso un cielo che da qui non si vede. La gente attorno non dice niente. Qualcuno gli ha già preso le scarpe.")); return; }
	if (Flags.Contains(TEXT("lenzo_medico"))) { Msg(TEXT("Lenzo trema. «...il medico... sta arrivando?»")); return; }
	FGolaDialogue Dl; Dl.Id = TEXT("lenzo");
	auto Nodo = [&](const TCHAR* Chi, const TCHAR* Riga, TArray<TPair<const TCHAR*, const TCHAR*>> Scelte) { FGolaNode N; N.Speaker = Chi; N.Line = Riga;
		for (const auto& S : Scelte) { FGolaChoice Ch; Ch.Text = S.Key; Ch.Flag = S.Value; Ch.Next = S.Value[0] ? -1 : Dl.Nodes.Num() + 1; N.Choices.Add(Ch); } Dl.Nodes.Add(N); };
	if (Flags.Contains(TEXT("lenzo_alterato"))) {   // la volta dopo: alterato, il naso che sanguina
		Nodo(TEXT("Lenzo"), TEXT("«Ehi... ehi, Discensore! Grazie per le monete. Davvero. Sei uno buono, tu.»"), { { TEXT("Le hai spese per la cenere, vero? Si vede che sei fatto."), TEXT("") } });
		Nodo(TEXT("Lenzo"), TEXT("«Io? No... no, cioè... è l'ultima volta. Te lo giuro, l'ultima. Domani smetto.»"), { { TEXT("..."), TEXT("") } });
		Nodo(TEXT(""), TEXT("Gli cola un filo di sangue dal naso. Se lo asciuga col dorso della mano, come se niente fosse, e ride."), { { TEXT("Resta qui. Vado a chiamare un medico."), TEXT("tossico_medico") }, { TEXT("(Te ne vai.)"), TEXT("tossico_via") } });
	} else if (Flags.Contains(TEXT("lenzo_dato"))) { Msg(TEXT("Lenzo non c'è. Sul muro, dove stava seduto, qualcuno ha disegnato un sole bianco.")); return; }
	else Nodo(TEXT("Lenzo"), TEXT("«Discensore... hai qualche moneta? Per mangiare. Giuro. Solo per mangiare.»"), { { TEXT("Dagli 10 monete."), TEXT("tossico_dai") }, { TEXT("Non ho niente per te."), TEXT("tossico_no") } });
	CurDlg = Dl; DlgNode = 0; DlgNpc.Empty();
}

bool AGolaGameMode::TossicoScelta(const FString& F) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); DlgNode = -1;
	if (F == TEXT("tossico_dai")) { if (!P || P->Monete < 10) { Msg(TEXT("Non hai dieci monete. Lenzo ride, senza cattiveria: «Neanche tu, eh?»")); return true; }
		P->Monete -= 10; Flags.Add(TEXT("lenzo_dato")); Msg(TEXT("Lenzo prende le monete con due dita, come se scottassero. «Grazie. Grazie davvero.» Sparisce nel vicolo, svelto."));
		if (AActor* L = LenzoA.Get()) L->SetActorHiddenInGame(true); return true; }
	if (F == TEXT("tossico_no")) { Msg(TEXT("Lenzo abbassa la testa. Resta lì, contro il muro.")); return true; }
	if (F == TEXT("tossico_medico")) { Flags.Add(TEXT("lenzo_medico")); Msg(TEXT("Corri. L'ospedale dei medici della peste è nei bassifondi, una tenda bianca. O un carro medico, in piazza. Fai presto.")); return true; }
	if (F == TEXT("tossico_via")) { Msg(TEXT("Te ne vai. Dietro di te, Lenzo ride ancora.")); return true; }
	return false;
}

void AGolaGameMode::MedicoCitta(AGolaCharacter* P) {
	if (Flags.Contains(TEXT("lenzo_medico")) && !Flags.Contains(TEXT("lenzo_morto"))) {   // il medico arriva tardi: quando torni Lenzo è morto, con la gente attorno
		Flags.Add(TEXT("lenzo_morto")); Msg(TEXT("Il medico ascolta senza dire niente, prende la borsa e ti segue. Il becco bianco ondeggia a ogni passo."));
		for (TWeakObjectPtr<AActor>& T : Tossici) if (AActor* A = T.Get()) { for (int32 k = Interactables.Num() - 1; k >= 0; k--) if (Interactables[k].Actor == A) Interactables.RemoveAt(k); A->Destroy(); }
		BassifondiRifaiLenzo();
		FTimerHandle Tm; GetWorldTimerManager().SetTimer(Tm, [this]() { Msg(TEXT("Quando arrivate, Lenzo è per terra. Attorno c'è gente: nessuno lo tocca. Il medico si china, gli chiude gli occhi. «Troppo tardi. Lo è sempre, con la cenere.»")); }, 3.f, false);
		return; }
	NegozioApri(TEXT("medico"));
}

void AGolaGameMode::BassifondiRifaiLenzo() {   // ricostruisce i tossici (Lenzo morto, la gente attorno) senza rifare la città
	TArray<FInteractable> Tenuti; for (const FInteractable& I : Interactables) if (!I.Kind.StartsWith(TEXT("tossico:"))) Tenuti.Add(I); Interactables = Tenuti;
	TossiciCostruisci();
}

void AGolaGameMode::MedicoGolaSpawn(int32 F) {
	MedicoGola = nullptr; if (F <= 0 || F == 69) return;
	const float Prob = F % 10 == 0 ? 1.f / 50.f : 1.f / 5.f; if (FMath::FRand() >= Prob) return;   // 1 piano su 5, 1 su 50 in quelli dei padroni
	FIntPoint Best = RandomWalkable(); int32 BestN = 99999;   // una zona con pochi mostri, non sull'arrivo
	for (int32 t = 0; t < 40; t++) { const FIntPoint T = RandomWalkable(); const FVector L = TileToWorld(T); if (FVector::Dist2D(L, TileToWorld(StairsUp)) < 1500.f) continue; int32 N = 0;
		for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && FVector::DistSquared2D(It->GetActorLocation(), L) < 1500.f * 1500.f) N++;
		if (N < BestN) { BestN = N; Best = T; } }
	FGolaMobDef D; D.Name = TEXT("Medico della Peste"); D.Fam = EGolaFam::Errante; D.HP = 260.f; D.Speed = 230.f; D.Scale = 1.f; D.Tint = FLinearColor(0.03f, 0.03f, 0.03f); D.XP = 0; D.Tier = 1; D.bCarnivore = false;
	D.Attacks = { FGolaAttackDef{} }; D.Attacks[0].Damage = 14.f; D.Attacks[0].Range = 170.f; D.Attacks[0].Windup = 0.6f; D.Attacks[0].Cooldown = 1.4f;   // si difende col bastone
	D.Voice = { TEXT("«Tossisci? Fammi vedere la lingua.»"), TEXT("«Le cure costano. Quaggiù tutto costa cinque volte.»"), TEXT("«Non portarmi i mostri addosso. Ho una sola vita, come te.»") };
	const FVector At = TileToWorld(Best, 110);
	AGolaFoe* M = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!M) return;
	M->Init(D, F, false); M->bHostile = false; M->FinishSpawning(FTransform(At)); FloorActors.Add(M); MedicoGola = M;
	MedicoVesti(M->GetMesh(), 7500 + F);
	Interactables.Add({ M, TEXT("medico_gola"), TEXT("Parla — medico della peste (cure a caro prezzo, compra quello che porti)") });
	Msg(TEXT("Da qualche parte, in una sala tranquilla, c'è odore di erbe e aceto: un medico della peste è sceso fin qui."));
}
