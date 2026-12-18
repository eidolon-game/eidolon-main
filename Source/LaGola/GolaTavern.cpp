// TAVERNA DEL MULO ZOPPO: alcol e piatti fatti con le creature della Gola. Menu 9.
// Ogni piatto dà subito qualcosa e un effetto a tempo (Cibo): rigenerazione, stamina, resistenza al Vuoto, coraggio.
// L'alcol rende coraggiosi e un po' storti: più ne bevi, più la vista ondeggia (Ebbrezza) e il coraggio sale.
// Se hai pescato o raccolto qualcosa, il cuoco lo cucina per pochi spiccioli (porti tu la materia prima).
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "Kismet/GameplayStatics.h"

namespace {
	// Effetto: 0 rigenera vita, 1 stamina, 2 tiene lontano il Vuoto, 3 coraggio (danno)
	struct FPiatto { const TCHAR* Nome; const TCHAR* Desc; int32 Prezzo; const TCHAR* Serve; float Vita; float Sete; int32 Effetto; float Durata; float Alcol; };
	const FPiatto GMenu[] = {
		{ TEXT("Birra del Mulo"),            TEXT("Scura, tiepida, onesta."),                                 5, TEXT(""), 10, 25, 3,  90, 1.f },
		{ TEXT("Grappa di sale nero"),       TEXT("Brucia la gola. E anche la paura."),                     12, TEXT(""),  0, 5,  3, 180, 2.f },
		{ TEXT("Vino delle cave"),           TEXT("Sa di ferro. Lo bevono i Discensori prima di scendere."), 15, TEXT(""),  5, 15, 2, 150, 1.f },
		{ TEXT("Spiedo di ratto del sale"),  TEXT("Croccante fuori. Dentro meglio non chiedere."),          10, TEXT(""), 25, 0,  0,  60, 0.f },
		{ TEXT("Zuppa d'occhi di Errante"),  TEXT("Ti guardano mentre li mangi."),                          25, TEXT(""), 40, 10, 2, 240, 0.f },
		{ TEXT("Stufato di Bestia della Gola"), TEXT("Pesante. Ti tiene in piedi per ore."),                30, TEXT(""), 60, 0,  1, 300, 0.f },
		{ TEXT("Lingua di Spettro in salamoia"), TEXT("Fredda, trasparente. Il Vuoto non ti trova."),       45, TEXT(""), 20, 0,  2, 400, 0.f },
		{ TEXT("Cuore di drago giovane"),    TEXT("Raro. Batte ancora, un poco, nel piatto."),             220, TEXT(""), 999, 20, 0, 600, 0.f },
		{ TEXT("Il tuo pesce, alla brace"),  TEXT("Porti il pesce, il cuoco ci mette il fuoco."),            3, TEXT("Pesce: "), 35, 5, 0, 180, 0.f },
	};
	constexpr int32 NMenu = UE_ARRAY_COUNT(GMenu);
}

int32 AGolaGameMode::TavernaNum() { return NMenu; }
FString AGolaGameMode::TavernaRiga(int32 i) const {
	if (i < 0 || i >= NMenu) return TEXT(""); const FPiatto& Q = GMenu[i];
	if (*Q.Serve) { int32 N = 0; for (const auto& Kv : Materials) if (Kv.Key.StartsWith(Q.Serve)) N += Kv.Value; return FString::Printf(TEXT("%s — %d monete   (pesci: %d)"), Q.Nome, Q.Prezzo, N); }
	return FString::Printf(TEXT("%s — %d monete"), Q.Nome, Q.Prezzo);
}
FString AGolaGameMode::TavernaDesc(int32 i) { return i >= 0 && i < NMenu ? GMenu[i].Desc : TEXT(""); }

void AGolaGameMode::TavernaApri() { MenuSel = 0; OpenMenu(9);
	static const TCHAR* Benv[] = { TEXT("Taverniere: «Siediti. Qui si mangia quello che la Gola ci restituisce.»"), TEXT("Taverniere: «Il cuoco dice che oggi la zuppa ti guarda meno del solito.»"), TEXT("Cameriera: «Birra? O qualcosa che ti faccia dimenticare il piano dove sei stato?»") };
	Msg(Benv[FMath::RandRange(0, 2)]); }

bool AGolaGameMode::TavernaOrdina(int32 i, AGolaCharacter* P) {
	if (!P || i < 0 || i >= NMenu) return false; const FPiatto& Q = GMenu[i];
	if (P->Monete < Q.Prezzo) { Msg(TEXT("Taverniere: «Qui si paga prima. Sempre.»")); return false; }
	if (*Q.Serve) {   // cucinano il tuo pesce: ne serve uno
		FString Key; for (const auto& Kv : Materials) if (Kv.Key.StartsWith(Q.Serve) && Kv.Value > 0) { Key = Kv.Key; break; }
		if (Key.IsEmpty()) { Msg(TEXT("Cuoco: «E il pesce? Lo pesco io? Vai allo Stagno del Sale.»")); return false; }
		Materials[Key]--; Msg(FString::Printf(TEXT("Cuoco: «%s. Bello. Due minuti.»"), *Key.Mid(7))); }
	P->Monete -= Q.Prezzo;
	P->HP = FMath::Min(P->MaxHP, P->HP + Q.Vita); P->Sete = FMath::Min(100.f, P->Sete + Q.Sete);
	CiboEffetto = Q.Effetto; CiboT = Q.Durata; CiboNome = Q.Nome;
	if (Q.Alcol > 0.f) { Ebbrezza = FMath::Min(6.f, Ebbrezza + Q.Alcol); if (Ebbrezza >= 5.f) Msg(TEXT("La taverna gira. Il pavimento è d'accordo con te solo a metà.")); }
	Msg(FString::Printf(TEXT("%s: %s"), Q.Nome, Q.Desc)); return true;
}

/** Effetti a tempo del cibo e dell'alcol (in città e nella Gola). */
void AGolaGameMode::CiboTick(float Dt, AGolaCharacter* P) {
	if (!P) return;
	if (Ebbrezza > 0.f) Ebbrezza = FMath::Max(0.f, Ebbrezza - Dt / 60.f);   // un'unità al minuto
	if (CiboT <= 0.f) return; CiboT -= Dt;
	switch (CiboEffetto) {
		case 0: P->HP = FMath::Min(P->MaxHP, P->HP + 1.5f * Dt); break;
		case 1: P->Stamina = FMath::Min(P->MaxStamina, P->Stamina + 6.f * Dt); break;
		case 2: P->AddVuoto(-0.8f * Dt); break;
		default: break;   // 3 coraggio: lo legge CiboMulDanno()
	}
	if (CiboT <= 0.f) { Msg(FString::Printf(TEXT("L'effetto di %s è passato."), *CiboNome)); CiboEffetto = -1; }
}
float AGolaGameMode::CiboMulDanno() const { return (CiboT > 0.f && CiboEffetto == 3 ? 1.1f : 1.f) * (1.f + 0.03f * FMath::Min(Ebbrezza, 4.f)); }
