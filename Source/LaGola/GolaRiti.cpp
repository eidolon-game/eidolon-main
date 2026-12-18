// IL RITO DELLE ARMI (Brendon, 8 nov): il prete del Tempio BENEDICE, il tizio losco del Mercato Nero MALEDICE.
// Benedire o maledire inverte la natura dell'arma (Sacro +20 <-> Vuoto +20): l'arma diventa la sua versione specchiata del catalogo
// (benedetta <-> maledetta, reliquia benedetta <-> reliquia maledetta). Costa il 50% del prezzo dell'arma e il 50% della vita
// per UN piano a tua scelta, ma del bioma in cui sei adesso (se sei al 39 non puoi scegliere il 5, che è più facile).
// Il rituale del pentacolo: una bocca col cerchio nero e le manine inghiotte l'arma e la sputa maledetta.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "Kismet/GameplayStatics.h"

void AGolaGameMode::RitiCostruisci() {
	if (const FVector* Tp = CityDoors.Find(TEXT("temple"))) {   // l'altare del Lume del Concilio, accanto alla porta del Tempio
		const FVector L = *Tp + FVector(260, 160, 0);
		Prop(CubeMesh, L + FVector(0, 0, 45), FVector(1.2f, 0.7f, 0.9f), FLinearColor(0.85f, 0.82f, 0.74f), true);
		Prop(CylMesh, L + FVector(0, 0, 110), FVector(0.08f, 0.08f, 0.3f), FLinearColor(1.f, 0.85f, 0.5f), false);   // il cero
		AActor* A = Prop(CubeMesh, L + FVector(0, 0, 60), FVector(0.4f), FLinearColor(1, 1, 1), false); if (A) if (UStaticMeshComponent* C = A->FindComponentByClass<UStaticMeshComponent>()) C->SetVisibility(false);
		Interactables.Add({ A, TEXT("rito:benedici"), TEXT("Altare del Lume — Benedici l'arma (metà del prezzo e metà vita per un piano)") }); }
	if (const FVector* Mn = CityDoors.Find(TEXT("mercatonero"))) {   // il pentacolo: cerchio nero, la bocca, le manine
		const FVector L = *Mn + FVector(320, -260, 0);
		Prop(CylMesh, L + FVector(0, 0, 2), FVector(2.2f, 2.2f, 0.02f), FLinearColor(0.25f, 0.02f, 0.03f), false);
		Prop(CylMesh, L + FVector(0, 0, 4), FVector(1.6f, 1.6f, 0.02f), FLinearColor(0.01f, 0.01f, 0.01f), false);   // il cerchio nero
		for (int32 k = 0; k < 5; k++) { const float An = k * 2.f * PI / 5.f + PI * 0.5f; Prop(CubeMesh, L + FVector(FMath::Cos(An) * 95.f, FMath::Sin(An) * 95.f, 6), FVector(0.9f, 0.05f, 0.02f), FLinearColor(0.6f, 0.05f, 0.05f), false)->SetActorRotation(FRotator(0, FMath::RadiansToDegrees(An) + 90.f + 36.f, 0)); }
		Prop(SphereMesh, L + FVector(0, 0, 18), FVector(0.55f, 0.55f, 0.25f), FLinearColor(0.35f, 0.08f, 0.1f), false);   // la bocca
		for (int32 k = 0; k < 6; k++) { const float An = k * PI / 3.f; Prop(CubeMesh, L + FVector(FMath::Cos(An) * 38.f, FMath::Sin(An) * 38.f, 22), FVector(0.06f, 0.025f, 0.12f), FLinearColor(0.55f, 0.42f, 0.38f), false)->SetActorRotation(FRotator(25.f, FMath::RadiansToDegrees(An), 0)); }   // le manine
		AActor* A = Prop(CubeMesh, L + FVector(0, 0, 40), FVector(0.5f), FLinearColor(1, 1, 1), false); if (A) if (UStaticMeshComponent* C = A->FindComponentByClass<UStaticMeshComponent>()) C->SetVisibility(false);
		Interactables.Add({ A, TEXT("rito:maledici"), TEXT("Il pentacolo — Fai maledire l'arma (metà del prezzo e metà vita per un piano)") }); }
}

static FString GolaIdSpecchio(const FString& Id) { if (Id.EndsWith(TEXT("-B"))) return Id.LeftChop(2) + TEXT("-M"); if (Id.EndsWith(TEXT("-M"))) return Id.LeftChop(2) + TEXT("-B"); return FString(); }

void AGolaGameMode::RitoApri(bool bBenedici) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P || !P->Armi.IsValidIndex(P->ArmaSel)) return;
	const FGolaArma& A = P->Armi[P->ArmaSel]; const FGolaArmaDef* D = FGolaGear::Arma(A.Def);
	const TCHAR* Chi = bBenedici ? TEXT("Il Lume del Concilio") : TEXT("Il mercante del pentacolo");
	if (!D || !D->bCatalogo || D->Natura == 0) { Msg(FString::Printf(TEXT("%s guarda l'arma e scuote la testa: «Questa non ha ancora una natura. Falla crescere, poi torna.»"), Chi)); return; }
	if ((bBenedici && D->Natura > 0) || (!bBenedici && D->Natura < 0)) { Msg(bBenedici ? TEXT("«È già benedetta. Non si benedice due volte la stessa luce.»") : TEXT("Il mercante ride: «Più maledetta di così? Non vendo miracoli al contrario.»")); return; }
	const FGolaArmaDef* Sp = FGolaGear::Arma(GolaIdSpecchio(D->Id)); if (!Sp) { Msg(TEXT("«Quest'arma non ha un'altra faccia.»")); return; }
	const int32 Costo = FMath::Max(50, D->Prezzo / 2);
	// i piani del bioma in cui sei adesso (fin dove sei sceso): lì pagherai con metà della vita
	const int32 Rif = FMath::Max(1, CurrentFloor > 0 ? CurrentFloor : DeepestFloor); const int32 B0 = ((Rif - 1) / 10) * 10 + 1, B1 = FMath::Min(B0 + 9, FMath::Max(B0, DeepestFloor));
	FGolaDialogue Dl; Dl.Id = TEXT("rito"); FGolaNode N; N.Speaker = Chi;
	if (bBenedici) N.Line = FString::Printf(TEXT("«%s diventerà %s. La Chiesa chiede %d monete. E la Fiamma vuole metà del tuo respiro, per un piano. Scegli quale.»"), *D->Nome, *Sp->Nome, Costo);
	else N.Line = FString::Printf(TEXT("«%s? La bocca la mangia e la sputa %s. %d monete. E metà della tua vita per un piano, laggiù. Quale?»"), *D->Nome, *Sp->Nome, Costo);
	for (int32 f = B0; f <= B1 && N.Choices.Num() < 10; f++) { FGolaChoice Ch; Ch.Text = FString::Printf(TEXT("Il piano %d"), f); Ch.Flag = FString::Printf(TEXT("rito_%d_%d"), bBenedici ? 1 : 0, f); Ch.Next = -1; N.Choices.Add(Ch); }
	{ FGolaChoice Ch; Ch.Text = TEXT("Non adesso."); Ch.Flag = TEXT("rito_no"); Ch.Next = -1; N.Choices.Add(Ch); }
	Dl.Nodes.Add(N); CurDlg = Dl; DlgNode = 0; DlgNpc.Empty();
}

bool AGolaGameMode::RitoScelta(const FString& F) {
	DlgNode = -1; if (F == TEXT("rito_no")) { Msg(TEXT("«Quando vuoi. L'arma non scappa.»")); return true; }
	TArray<FString> Pz; F.ParseIntoArray(Pz, TEXT("_")); if (Pz.Num() < 3) return true;
	const bool bBenedici = Pz[1] == TEXT("1"); const int32 Piano = FCString::Atoi(*Pz[2]);
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P || !P->Armi.IsValidIndex(P->ArmaSel)) return true;
	FGolaArma& A = P->Armi[P->ArmaSel]; const FGolaArmaDef* D = FGolaGear::Arma(A.Def); if (!D) return true;
	const FGolaArmaDef* Sp = FGolaGear::Arma(GolaIdSpecchio(D->Id)); if (!Sp) return true;
	const int32 Costo = FMath::Max(50, D->Prezzo / 2);
	if (P->Monete < Costo) { Msg(FString::Printf(TEXT("Servono %d monete. Ne hai %d."), Costo, P->Monete)); return true; }
	P->Monete -= Costo; const FString Prima = D->Nome;
	A.Def = Sp->Nome; Swap(A.V.Elem[4], A.V.Elem[5]);   // Sacro +20 <-> Vuoto +20: la natura si inverte, il resto dell'arma resta tuo
	RitoPianoPenale = Piano;
	if (bBenedici) Msg(FString::Printf(TEXT("Il Lume immerge %s nella fiamma bianca. Ne esce %s. Al piano %d la Fiamma si prenderà metà del tuo respiro."), *Prima, *Sp->Nome, Piano));
	else Msg(FString::Printf(TEXT("La bocca nel cerchio nero si apre. Le manine prendono %s e la tirano giù. Un rumore di ossa. La sputa: %s. Al piano %d pagherai con metà della vita."), *Prima, *Sp->Nome, Piano));
	return true;
}
