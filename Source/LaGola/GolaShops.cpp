// NEGOZI STILE DARK CLOUD (menu 11): COMPRA / VENDI. Ogni bottega ha il suo catalogo:
//  fabbri = armi (quelle con prezzo nel catalogo GolaGear), frecciaio = archi e balestre, armaiolo = armature pesanti,
//  sarto = armature leggere, gioielliere = anelli/amuleti e gemme, accessori (L'Occhio di Vetro) = pietre, sigilli, rinforzi.
// Vendi: armi (non l'iniziale, non quella in mano), accessori della borsa, pesci e materiali. Si vende a metà prezzo.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "Kismet/GameplayStatics.h"

// IL CATALOGO NEI NEGOZI (Docs\CATALOGO_ARMI.md): solo armi di livello 1. Linee 1-3 a Soglia, 4-5 al primo avamposto, 6-7 al secondo, 8 al terzo, 9 al quarto;
// la linea 10 solo nei forzieri e dai padroni. Benedette e maledette. Ogni giorno la bottega espone una scelta diversa (8 pezzi), solo fin dove sei sceso.
static void GolaCatalogoInNegozio(AGolaGameMode* GM, int32 LMin, int32 LMax, bool bArchi, float Mul) {
	TArray<const FGolaArmaDef*> Cand;
	for (const FGolaArmaDef& D : FGolaGear::Armi()) if (D.bCatalogo && D.bVendibile && D.Livello == 1 && D.Linea >= LMin && D.Linea <= LMax && D.PianoMin <= FMath::Max(1, GM->DeepestFloor) + 10
		&& ((D.Tipo == EGolaArmaTipo::Arco || D.Tipo == EGolaArmaTipo::Balestra) == bArchi)) Cand.Add(&D);
	FRandomStream Rs(GM->World.Day * 7919 + LMin * 31 + (bArchi ? 5 : 0));
	for (int32 k = 0; k < 8 && Cand.Num(); k++) { const int32 i = Rs.RandRange(0, Cand.Num() - 1); GM->NegozioVoci.Add({ 0, Cand[i]->Nome, FMath::RoundToInt(Cand[i]->Prezzo * Mul) }); Cand.RemoveAtSwap(i); }
}
void AGolaGameMode::NegozioApri(const FString& Kind) {
	NegozioKind = Kind; NegozioTab = 0; MenuSel = 0; NegozioVoci.Empty();
	if (Kind == TEXT("fabbri") || Kind == TEXT("frecciaio")) GolaCatalogoInNegozio(this, 1, 3, Kind == TEXT("frecciaio"), 1.f);
	else if (Kind.StartsWith(TEXT("avamposto"))) { const int32 Na = FMath::Clamp(FCString::Atoi(*Kind.Mid(9)), 1, 4); static const int32 Lm[4][2] = { { 4, 5 }, { 6, 7 }, { 8, 8 }, { 9, 9 } };
		GolaCatalogoInNegozio(this, Lm[Na - 1][0], Lm[Na - 1][1], false, 1.f + 0.25f * Na); GolaCatalogoInNegozio(this, Lm[Na - 1][0], Lm[Na - 1][1], true, 1.f + 0.25f * Na); }
	if (Kind == TEXT("fabbri") || Kind == TEXT("frecciaio")) { const bool bArchi = Kind == TEXT("frecciaio");
		for (const FGolaArmaDef& D : FGolaGear::Armi()) if (!D.bCatalogo && D.Prezzo > 0 && ((D.Tipo == EGolaArmaTipo::Arco || D.Tipo == EGolaArmaTipo::Balestra) == bArchi)) NegozioVoci.Add({ 0, D.Nome, D.Prezzo }); }
	else if (Kind == TEXT("armaiolo") || Kind == TEXT("sarto")) { const bool bPes = Kind == TEXT("armaiolo");
		for (const FGolaArmatura& A : FGolaGear::Armature()) if (A.Posto != EGolaPosto::Anello1 && A.Posto != EGolaPosto::Anello2 && A.Posto != EGolaPosto::Amuleto && A.bPesante == bPes) NegozioVoci.Add({ 1, A.Nome, A.Prezzo }); }
	else if (Kind == TEXT("gioielliere")) {
		for (const FGolaArmatura& A : FGolaGear::Armature()) if (A.Posto == EGolaPosto::Anello1 || A.Posto == EGolaPosto::Anello2 || A.Posto == EGolaPosto::Amuleto) NegozioVoci.Add({ 1, A.Nome, A.Prezzo });
		for (const FGolaAccessorio& X : FGolaGear::Accessori()) if (X.Prezzo >= 2000 || X.bDaArmatura) NegozioVoci.Add({ 2, X.Nome, X.Prezzo }); }
	else if (Kind.StartsWith(TEXT("avamposto"))) {   // AVAMPOSTI: merce di valore più alto a ogni avamposto (armi evolute, gemme, pezzi pesanti), prezzi da fondo della Gola
		const int32 N = FMath::Clamp(FCString::Atoi(*Kind.Mid(9)), 1, 4); const float Mul = 1.f + 0.25f * N;
		const float AtkMin = 25.f + 15.f * (N - 1), AtkMax = 45.f + 25.f * N;
		for (const FGolaArmaDef& D : FGolaGear::Armi()) if (!D.bCatalogo && D.Nome != TEXT("Spada Reale di Ardovan") && D.Nome != TEXT("Lama dello Stagno") && D.Base.Attacco >= AtkMin && D.Base.Attacco <= AtkMax)
			NegozioVoci.Add({ 0, D.Nome, FMath::RoundToInt(FMath::Max(D.Prezzo, (int32)(D.Base.Attacco * 45.f)) * Mul) });
		for (const FGolaArmatura& A : FGolaGear::Armature()) if (A.Prezzo >= 300 + 300 * (N - 1)) NegozioVoci.Add({ 1, A.Nome, FMath::RoundToInt(A.Prezzo * Mul) });
		for (const FGolaAccessorio& X : FGolaGear::Accessori()) if (!X.bSfera && (X.Prezzo >= 2000 || (N == 1 && X.Prezzo >= 300))) { if (N < 3 && X.Prezzo >= 8000) continue; NegozioVoci.Add({ 2, X.Nome, FMath::RoundToInt(X.Prezzo * Mul) }); } }
	else if (Kind == TEXT("medico") || Kind == TEXT("medico_gola")) {   // i medici della peste: cure; nella Gola costano 5 volte tanto
		const int32 Mul = Kind == TEXT("medico_gola") ? 5 : 1;
		NegozioVoci.Add({ 5, TEXT("Erba curativa"), 15 * Mul }); NegozioVoci.Add({ 5, TEXT("Acqua benedetta"), 12 * Mul }); NegozioVoci.Add({ 5, TEXT("Erba amara"), 20 * Mul });
		for (const auto& C : { TPair<const TCHAR*, int32>(TEXT("Antidoto"), 40), TPair<const TCHAR*, int32>(TEXT("Unguento di malva"), 50), TPair<const TCHAR*, int32>(TEXT("Sale"), 45), TPair<const TCHAR*, int32>(TEXT("Ambra isolante"), 60) }) NegozioVoci.Add({ 3, C.Key, C.Value * Mul });
		OpenMenu(11); Msg(Mul > 1 ? TEXT("Medico: «Quaggiù le cure costano cinque volte. E pago la metà di quello che porti. Prendere o lasciare.»") : TEXT("Medico: «Cure per il corpo. Per il resto, la Fiamma Vigile.»")); return; }
	else if (Kind == TEXT("erborista")) {   // la bottega di Maud ora usa la manina come gli altri negozi (tipo 5: erbe, acqua, bussola)
		NegozioVoci.Add({ 5, TEXT("Erba curativa"), 15 }); NegozioVoci.Add({ 5, TEXT("Acqua benedetta"), 12 }); NegozioVoci.Add({ 5, TEXT("Erba amara"), 20 });
		if (AGolaCharacter* Pe = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) { if (!Pe->bHasCompass) NegozioVoci.Add({ 5, TEXT("Bussola di sangue"), 120 }); } }
	else if (Kind == TEXT("canne")) { NegozioVoci.Add({ 4, TEXT("Canna di salice"), 120 }); NegozioVoci.Add({ 4, TEXT("Canna di frassino"), 600 }); NegozioVoci.Add({ 4, TEXT("Canna d'osso di drago"), 3500 }); }   // la bottega delle canne vicino allo stagno
	else if (Kind != TEXT("alchimista")) { for (const FGolaAccessorio& X : FGolaGear::Accessori()) if (X.Prezzo < 2000 && !X.bDaArmatura) NegozioVoci.Add({ 2, X.Nome, X.Prezzo }); }
	if (Kind == TEXT("fabbri") || Kind.StartsWith(TEXT("avamposto"))) NegozioVoci.Add({ 3, TEXT("Trappola a ganasce"), 35 });   /* (15 nov) Brendon: trappole per i mostri nel negozio di armi; [U] per posarle (GolaTrappole.cpp) */
	// consumabili (tipo 3): polveri e sostanze per l'arma dal fabbro; cure degli stati dall'alchimista
	if (Kind == TEXT("fabbri") || Kind == TEXT("frecciaio") || Kind.StartsWith(TEXT("avamposto"))) for (const auto& C : { TPair<const TCHAR*, int32>(TEXT("Polvere riparatrice"), 60), TPair<const TCHAR*, int32>(TEXT("Cote"), 80), TPair<const TCHAR*, int32>(TEXT("Olio d'arma"), 150), TPair<const TCHAR*, int32>(TEXT("Polvere d'ABS"), 300) }) NegozioVoci.Add({ 3, C.Key, C.Value });
	if (Kind == TEXT("alchimista") || Kind == TEXT("guaritore") || Kind.StartsWith(TEXT("avamposto"))) for (const auto& C : { TPair<const TCHAR*, int32>(TEXT("Antidoto"), 40), TPair<const TCHAR*, int32>(TEXT("Unguento di malva"), 50), TPair<const TCHAR*, int32>(TEXT("Sale"), 45), TPair<const TCHAR*, int32>(TEXT("Ambra isolante"), 60), TPair<const TCHAR*, int32>(TEXT("Lacrima d'ombra"), 120), TPair<const TCHAR*, int32>(TEXT("Candela benedetta"), 120) }) NegozioVoci.Add({ 3, C.Key, C.Value });
	{ extern void GolaStoriePrezzi(AGolaGameMode*); GolaStoriePrezzi(this); }   /* (21 nov) le storie cambiano i prezzi (stoprezzi:<cosa>=<percento>) */
	OpenMenu(11);
	static const TCHAR* Ciao[] = { TEXT("«Guarda pure. Toccare costa, ma guardare no.»"), TEXT("«Roba buona. Quella cattiva la vendo ai Discensori nuovi.»"), TEXT("«Se torni vivo, ti faccio lo sconto. Se no, me lo fai tu.»") };
	Msg(Ciao[FMath::RandRange(0, 2)]);
}

TArray<FString> AGolaGameMode::NegozioVendibili(AGolaCharacter* P) const {
	TArray<FString> Out; if (!P) return Out;
	for (int32 i = 0; i < P->Armi.Num(); i++) if (!P->Armi[i].bIniziale && i != P->ArmaSel) Out.Add(FString::Printf(TEXT("a:%d"), i));
	for (int32 i = 0; i < P->Borsa.Num(); i++) Out.Add(FString::Printf(TEXT("b:%d"), i));
	for (const auto& Kv : Materials) if (Kv.Value > 0) Out.Add(TEXT("m:") + Kv.Key);
	return Out;
}
int32 AGolaGameMode::NegozioPrezzoVendita(AGolaCharacter* P, const FString& Id) const {
	if (!P) return 0;
	if (NegozioKind == TEXT("medico_gola")) { const_cast<AGolaGameMode*>(this)->NegozioKind = TEXT("medico_gola_base"); const int32 Pieno = NegozioPrezzoVendita(P, Id); const_cast<AGolaGameMode*>(this)->NegozioKind = TEXT("medico_gola"); return FMath::Max(1, Pieno / 2); }   // il medico della Gola paga la metà dei negozi di città
	if (Id.StartsWith(TEXT("a:"))) { const int32 i = FCString::Atoi(*Id.Mid(2)); if (!P->Armi.IsValidIndex(i)) return 0; const FGolaArmaDef* D = FGolaGear::Arma(P->Armi[i].Def); return FMath::Max(20, (D ? FMath::Max(D->Prezzo, 400) : 200) / 2 + P->Armi[i].Livello * 30); }
	if (Id.StartsWith(TEXT("b:"))) { const int32 i = FCString::Atoi(*Id.Mid(2)); return P->Borsa.IsValidIndex(i) ? FMath::Max(10, P->Borsa[i].bSfera ? 300 : P->Borsa[i].Prezzo / 2) : 0; }
	if (Id.StartsWith(TEXT("m:"))) return Id.Contains(TEXT("Pesce:")) ? 8 : 5;
	return 0;
}
FString AGolaGameMode::NegozioNomeVendibile(AGolaCharacter* P, const FString& Id) const {
	if (!P) return TEXT("");
	if (Id.StartsWith(TEXT("a:"))) { const int32 i = FCString::Atoi(*Id.Mid(2)); return P->Armi.IsValidIndex(i) ? FString::Printf(TEXT("%s +%d"), *P->Armi[i].Def, P->Armi[i].Livello) : TEXT(""); }
	if (Id.StartsWith(TEXT("b:"))) { const int32 i = FCString::Atoi(*Id.Mid(2)); return P->Borsa.IsValidIndex(i) ? P->Borsa[i].Nome : TEXT(""); }
	if (Id.StartsWith(TEXT("m:"))) return FString::Printf(TEXT("%s x%d"), *Id.Mid(2), Materials.FindRef(Id.Mid(2)));
	return TEXT("");
}

bool AGolaGameMode::NegozioCompra(int32 i, AGolaCharacter* P) {
	if (!P || !NegozioVoci.IsValidIndex(i)) return false; const FGolaVoceNegozio& V = NegozioVoci[i]; const int32 Pr = ShopPrice(V.Prezzo, P);
	if (P->Monete < Pr) { Msg(TEXT("«Non bastano. Torna quando la Gola ti avrà pagato.»")); return false; }
	if (V.Tipo == 0) { if (P->Armi.Num() >= 30) { Msg(TEXT("Non hai più posto per le armi.")); return false; } P->Armi.Add(FGolaGear::Nuova(V.Nome)); }
	else if (V.Tipo == 1) { const FGolaArmatura* A = nullptr; for (const FGolaArmatura& X : FGolaGear::Armature()) if (X.Nome == V.Nome) { A = &X; break; } if (!A) return false;
		// si indossa subito: rimpiazza il pezzo dello stesso posto (anelli: due posti)
		int32 Ix = -1; for (int32 k = 0; k < P->Indossa.Num(); k++) if (P->Indossa[k].Posto == A->Posto) { Ix = k; break; }
		if (Ix >= 0 && (A->Posto == EGolaPosto::Anello1 || A->Posto == EGolaPosto::Anello2)) { int32 Anelli = 0; for (const FGolaArmatura& X : P->Indossa) if (X.Posto == EGolaPosto::Anello1 || X.Posto == EGolaPosto::Anello2) Anelli++; if (Anelli < 2) Ix = -1; }
		if (Ix >= 0) { Msg(FString::Printf(TEXT("%s finisce nella borsa delle armature (menu EQUIPAGGIAMENTO)."), *P->Indossa[Ix].Nome)); if (P->ArmatureBorsa.Num() < 30) P->ArmatureBorsa.Add(P->Indossa[Ix]); P->Indossa[Ix] = *A; } else P->Indossa.Add(*A); }
	else if (V.Tipo == 3) Materials.FindOrAdd(V.Nome)++;
	else if (V.Tipo == 5) {   // erborista
		if (V.Nome == TEXT("Erba curativa")) P->Potions++;
		else if (V.Nome == TEXT("Acqua benedetta")) { if (P->AcquaBenedetta >= 5) { Msg(TEXT("«Hai già cinque fiasche. Non ne porti di più.»")); return false; } P->AcquaBenedetta++; }
		else if (V.Nome == TEXT("Erba amara")) P->AddVuoto(-30.f);
		else if (V.Nome == TEXT("Bussola di sangue")) { if (P->bHasCompass) { Msg(TEXT("«Ne hai già una. Ne esiste una sola per testa.»")); return false; } P->bHasCompass = true; NegozioVoci.RemoveAt(i); P->Monete -= Pr; Msg(FString::Printf(TEXT("Comprato: %s (-%d). Premi B per usarla."), TEXT("Bussola di sangue"), Pr)); return true; }
		else return false; }
	else if (V.Tipo == 4) { const int32 Lv = V.Nome == TEXT("Canna di salice") ? 1 : V.Nome == TEXT("Canna di frassino") ? 2 : 3;
		if (CannaLv() >= Lv) { Msg(TEXT("«Ne hai già una così, o migliore. Non te la vendo due volte.»")); return false; }
		Flags.Add(FString::Printf(TEXT("canna_%d"), Lv)); Msg(Lv == 1 ? TEXT("«Con questa puoi pescare allo Stagno del Sale. Tieni la lenza tesa, non strappare.»") : TEXT("«Una canna così regge anche i pesci che mordono il sale.»")); }   // consumabile: va nella borsa degli oggetti
	else { const FGolaAccessorio* X = FGolaGear::Accessorio(V.Nome); if (!X) return false; P->Borsa.Add(*X); }
	P->Monete -= Pr; Msg(FString::Printf(TEXT("Comprato: %s (-%d)"), *V.Nome, Pr)); return true;
}
bool AGolaGameMode::NegozioVendi(const FString& Id, AGolaCharacter* P) {
	if (!P) return false; const int32 Pr = NegozioPrezzoVendita(P, Id); if (Pr <= 0) return false; const FString N = NegozioNomeVendibile(P, Id);
	if (Id.StartsWith(TEXT("a:"))) { const int32 i = FCString::Atoi(*Id.Mid(2)); if (!P->Armi.IsValidIndex(i) || P->Armi[i].bIniziale || i == P->ArmaSel) return false; const int32 Cur = P->ArmaSel; P->Armi.RemoveAt(i); if (Cur > i) P->ArmaSel = Cur - 1; }
	else if (Id.StartsWith(TEXT("b:"))) { const int32 i = FCString::Atoi(*Id.Mid(2)); if (!P->Borsa.IsValidIndex(i)) return false; P->Borsa.RemoveAt(i); }
	else if (Id.StartsWith(TEXT("m:"))) { int32* Q = Materials.Find(Id.Mid(2)); if (!Q || *Q <= 0) return false; (*Q)--; }
	P->Monete += Pr; Msg(FString::Printf(TEXT("Venduto: %s (+%d)"), *N, Pr)); return true;
}
