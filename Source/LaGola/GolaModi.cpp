// LA GOLA — mani, magia, mossa speciale e modalità (7 novembre, idee di Brendon)
// - L'arma decide le mani: a due mani niente scudo né magia ("non puoi usare la magia senza le mani").
// - Mossa speciale: L1+R1 insieme (tastiera X). Una sola, cambia con l'arma in mano.
// - Modalità: L3+R3 insieme (tastiera T). Legate agli alberi delle abilità (fasce 9/15/20), una alla volta, con durata e ricarica.
#include "GolaCharacter.h"
#include "GolaVfx.h"
#include "GolaFoe.h"
#include "GolaGameMode.h"
#include "GolaGear.h"
#include "GolaSkills.h"
#include "GolaAudio.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/CameraComponent.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"

namespace {
	AGolaGameMode* GM_(const UObject* W) { return Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(W)); }
	// le 16 modalità degli alberi: indice = albero * 3 + fascia (fascia 0 = 9, 1 = 15, 2 = 20); 12 = Tradimento (fascia 20 della Volontà, insieme al Patto)
	enum EModo { MBerserk = 0, MBestia, MRabbia, MFurtiva, MAttimo, MMarchio, MDanza, MSpecchio, MVolo, MVuoto, MNecro, MPatto, MTradimento, MFortezza, MCorazza, MRespiro, MTempesta, MSanta, MSangue, MEco, NumModi };   // le ultime 4 sono RARE: non vengono dagli alberi
	struct FModoDef { const TCHAR* Nome; float Dur, Cd; int32 Albero, Fascia; const TCHAR* Desc; };
	const FModoDef GModi[NumModi] = {
		{ TEXT("Berserk"), 12, 90, 0, 0, TEXT("Colpi devastanti, non ti fermi quando ti colpiscono e senti meno dolore. Prezzo: perdi vita e non puoi parare.") },
		{ TEXT("Bestia"), 12, 75, 0, 1, TEXT("Corri e salti come una bestia, ogni colpo ti restituisce vita. Prezzo: niente magia.") },
		{ TEXT("Rabbia del Sangue"), 12, 90, 0, 2, TEXT("Più vita ti manca, più danni fai.") },
		{ TEXT("Furtiva"), 15, 60, 1, 0, TEXT("Silenzioso e quasi invisibile: i colpi alle spalle sono quasi letali. Prezzo: se ti scoprono sei fragile.") },
		{ TEXT("Attimo Eterno"), 4, 60, 1, 1, TEXT("Il mondo rallenta quasi fino a fermarsi, tu no. Prezzo: sete e fiatone alla fine.") },
		{ TEXT("Marchio del Cacciatore"), 10, 75, 1, 2, TEXT("I nemici vicini vengono segnati e colpiti uno dopo l'altro in un lampo.") },
		{ TEXT("Danza delle Lame"), 12, 75, 2, 0, TEXT("Attacchi rapidissimi, gli elementi ruotano sull'arma. Prezzo: consumi molta stamina.") },
		{ TEXT("Specchio"), 10, 75, 2, 1, TEXT("Pari tutto da solo e rimandi i colpi. Prezzo: fai meno danni.") },
		{ TEXT("Volo"), 12, 75, 2, 2, TEXT("Salti altissimi e scatti in aria. Prezzo: la stamina scende in fretta.") },
		{ TEXT("Vuoto"), 10, 90, 3, 0, TEXT("La magia non costa nulla e fa il doppio. Prezzo: sale la disperazione.") },
		{ TEXT("Necromanzia"), 10, 90, 3, 1, TEXT("Chi uccidi si rialza come spirito e colpisce i nemici vicini. Prezzo: ogni servo ti costa vita.") },
		{ TEXT("Patto"), 10, 90, 3, 2, TEXT("Danni enormi del tuo elemento (Sacro o Vuoto secondo il karma). Prezzo: più vulnerabile all'elemento opposto.") },
		{ TEXT("Tradimento"), 10, 90, 3, 2, TEXT("Colpisci con l'elemento contrario al tuo karma. Prezzo: l'elemento tradito ti ferisce di più. La tua natura non cambia.") },
		{ TEXT("Fortezza"), 10, 90, 4, 0, TEXT("Un'aura che ti protegge, ti cura e respinge i nemici. Prezzo: ti muovi lento.") },
		{ TEXT("Corazza Viva"), 12, 90, 4, 1, TEXT("Un'armatura nera e viva ti copre: ignori il dolore. Prezzo: ti consuma la vita.") },
		{ TEXT("Ultimo Respiro"), 10, 90, 4, 2, TEXT("Se cadi mentre è attiva ti rialzi con metà vita (una volta per attivazione).") },
		// RARE (Albero -1): si sbloccano con imprese, non con gli attributi
		{ TEXT("Tempesta"), 12, 75, -1, 0, TEXT("Gli otto elementi girano sulla tua arma: ogni colpo trova la debolezza del nemico. Si ottiene vincendo il Velluto.") },
		{ TEXT("Santa"), 10, 90, -1, 1, TEXT("Un'aura di luce ti cura e brucia non morti, demoni ed erranti. Prezzo: ti muovi lento. Si ottiene col karma alto (60).") },
		{ TEXT("Sangue Rubato"), 12, 75, -1, 2, TEXT("Ogni colpo ti restituisce molta vita, finché non ti ferisce qualcuno. Si ottiene abbattendo 3 padroni della Gola.") },
		{ TEXT("Eco"), 12, 90, -1, 3, TEXT("Ogni tuo colpo ha un'eco che colpisce di nuovo a metà forza. Si ottiene arrivando al piano 50.") },
	};
	const int32 GSoglie[3] = { 9, 15, 20 };
	// elemento che batte E nella tabella delle debolezze (per il prezzo del Patto); Sacro e Vuoto si battono a vicenda
	uint32 Opposti(int32 E) { return E == 4 ? (1u << 5) : E == 5 ? (1u << 4) : FGolaGear::DeboleA(E); }
}

// ------------------------------------------------------------------ MANI E MAGIA
bool AGolaCharacter::ArmaADueMani() { const FGolaArma* A = ArmaInMano(); const FGolaArmaDef* D = A ? FGolaGear::Arma(A->Def) : nullptr; return D && FGolaGear::DueMani(D->Tipo); }
FString AGolaCharacter::DescMani() {
	const FGolaArma* A = ArmaInMano(); const FGolaArmaDef* D = A ? FGolaGear::Arma(A->Def) : nullptr;
	if (ManoSx == 3) return FString::Printf(TEXT("Magia in entrambe le mani (%s)"), FGolaGear::ElemNome(ElemMagia));
	const FString Dx = D ? FString::Printf(TEXT("%s (%s%s)"), *A->Def, FGolaGear::NomeTipo(D->Tipo), FGolaGear::DueMani(D->Tipo) ? TEXT(", due mani") : TEXT("")) : FString(TEXT("mani nude"));
	if (D && FGolaGear::DueMani(D->Tipo)) return Dx;
	return Dx + (ManoSx == 1 ? TEXT("  +  scudo") : ManoSx == 2 ? FString::Printf(TEXT("  +  magia di %s"), FGolaGear::ElemNome(ElemMagia)) : TEXT("  +  mano libera"));
}
void AGolaCharacter::CicloManoSx() {
	const FGolaArma* A = ArmaInMano(); const FGolaArmaDef* D = A ? FGolaGear::Arma(A->Def) : nullptr;
	for (int32 k = 0; k < 4; k++) { ManoSx = (ManoSx + 1) % 4;
		if (ManoSx == 0 || ManoSx == 3) break;                                   // mano libera e magia a due mani sono sempre possibili
		if (D && FGolaGear::DueMani(D->Tipo)) continue;                           // a due mani niente scudo né magia nell'altra mano
		if (ManoSx == 1 && !(D && FGolaGear::ConScudo(D->Tipo))) continue;        // lo scudo solo con spade, spade corte, lame lunghe e mazze
		break; }
	AdeguaStileAllArma(); Say(DescMani());
}
void AGolaCharacter::CicloElemMagia() {
	// Sacro e Vuoto seguono il karma: col karma buono il Vuoto no, col karma cattivo il Sacro no (per l'opposto c'è il Tradimento)
	const AGolaGameMode* G = GM_(this); const bool bBuono = !G || G->World.Onore >= 0.f;
	for (int32 k = 0; k < GOLA_NELEM; k++) { ElemMagia = (ElemMagia + 1) % GOLA_NELEM; if ((ElemMagia == 5 && bBuono) || (ElemMagia == 4 && !bBuono)) continue; break; }
	Say(FString::Printf(TEXT("Magia: %s"), FGolaGear::ElemNome(ElemMagia)));
}
// ------------------------------------------------------------------ MAGIE ALLA SKYRIM (27 nov)
// Fuoco e Gelo: GETTO continuo finché tieni il tasto (consuma stamina). Gli altri elementi si CARICANO tenendo premuto (fino a 1 s, danno fino a x2,3)
// e partono al rilascio: Tuono salta su altri 2 nemici, Vento respinge, Vuoto esplode ad area, Sacro cura, Acqua ed Erba bloccano.
// Magia in entrambe le mani: il tasto forte piazza una RUNA a terra che esplode quando un nemico ci passa sopra.
static float GmgCarica = 0.f; static bool GmgGetto = false, GmgTiene = false, GmgForteTiene = false; static double GmgDa = 0.0; static float GmgGettoT = 0.f, GmgOrbT = 0.f;
struct FGmgRuna { FVector P; double Fine; float Pot; int32 Elem; }; static TArray<FGmgRuna> GmgRune;
static bool GmgEGetto(int32 E) { return E == 0 || E == 1; }
void GolaMagiaPremi(AGolaCharacter* P, bool bForte) {
	if (!P) return; if (bForte) { if (GmgForteTiene) return; GmgForteTiene = true; P->LanciaMagia(true); return; }
	if (GmgTiene) return; GmgTiene = true; GmgDa = FPlatformTime::Seconds(); GmgCarica = 0.f; GmgGettoT = 0.f; GmgOrbT = 0.f; }
void GolaMagiaRilascia(AGolaCharacter* P, bool bForte) {
	if (!P) return; if (bForte) { GmgForteTiene = false; return; }
	if (!GmgTiene) return; GmgTiene = false;
	if (GmgEGetto(P->ElemMagia)) return;   // il getto si ferma da solo
	GmgCarica = FMath::Clamp((float)(FPlatformTime::Seconds() - GmgDa) / 1.0f, 0.f, 1.f); P->LanciaMagia(false); GmgCarica = 0.f; }
void GolaMagiaTick(AGolaCharacter* P, float Dt) {
	if (!P) return; AGolaGameMode* G = GM_(P);
	if (GmgTiene) {
		if (GmgEGetto(P->ElemMagia)) { GmgGettoT -= Dt; if (GmgGettoT <= 0.f) { GmgGettoT = 0.13f; GmgGetto = true; P->LanciaMagia(false); GmgGetto = false; } }
		else if (G) { GmgOrbT -= Dt; if (GmgOrbT <= 0.f) { GmgOrbT = 0.12f; const float C = FMath::Clamp((float)(FPlatformTime::Seconds() - GmgDa), 0.f, 1.f);   // sfera che cresce nella mano
			G->SpawnVFX(TEXT("Sfera"), P->GetActorLocation() + P->GetActorForwardVector() * 55.f + P->GetActorRightVector() * 25.f + FVector(0, 0, 45.f), FRotator::ZeroRotator, 0.08f + 0.22f * C, 0.1f + 0.25f * C, 0.14f, 0.f, P); } } }
	if (GmgRune.Num() && G) { const double Ora = FPlatformTime::Seconds();
		for (int32 i = GmgRune.Num() - 1; i >= 0; i--) { FGmgRuna& R = GmgRune[i]; bool bScatta = Ora > R.Fine;
			if (!bScatta) for (TActorIterator<AGolaFoe> It(P->GetWorld()); It; ++It) if (!It->bDead && It->bHostile && FVector::Dist2D(It->GetActorLocation(), R.P) < 220.f) { bScatta = true; break; }
			if (!bScatta) continue;
			GolaVfx_MagiaImpatto(P->GetWorld(), R.P, R.Elem, 380.f); G->SpawnVFX(TEXT("Onda_Urto"), R.P, FRotator::ZeroRotator, 0.4f, 3.8f, 0.45f); GolaSfx(P, TEXT("Esplosione"), R.P, 1.f, 0.9f); P->Kick(8.f, 0.3f);
			for (TActorIterator<AGolaFoe> It(P->GetWorld()); It; ++It) if (!It->bDead && FVector::Dist2D(It->GetActorLocation(), R.P) < 380.f) { It->Hurt(R.Pot, P); if (!It->bDead) It->Stagger(0.9f); }
			GmgRune.RemoveAt(i); } }
}
void AGolaCharacter::LanciaMagia(bool bForte) {
	if (MagiaCd > 0.f && !GmgGetto) return;
	if (const AGolaGameMode* Gm = GM_(this)) if (Gm->MenuKind > 0 || Gm->InDialogue()) return;
	const bool bGratis = ModoAtt == MVuoto; const float Costo = bGratis ? 0.f : (GmgGetto ? 2.6f : bForte ? 22.f : 9.f + 9.f * GmgCarica);
	if (Stamina < Costo) { if (!GmgGetto) Say(TEXT("Troppo stanco per la magia.")); GmgTiene = false; return; }
	Stamina -= Costo; if (!GmgGetto) MagiaCd = bForte ? 1.1f : 0.45f; if (bGratis) AccumulaStato(5, GmgGetto ? 0.6f : bForte ? 6.f : 3.f);   // modalità Vuoto: gratis, ma sale la disperazione
	const FGolaArma* A = ArmaInMano(); const float MagArma = A ? A->Totale().Magia : 0.f;
	const float Pot0 = (10.f + Pg.Magia * 0.35f + StatSpirito * 2.5f + MagArma * 0.5f) * (bForte ? 2.2f : 1.f) * (ManoSx == 3 ? 1.35f : 1.f) * (bGratis ? 2.f : 1.f);
	if (GmgGetto) {   // GETTO: fiamme o gelo in un cono stretto davanti, a raffica
		const float Pg_ = Pot0 * 0.3f; AGolaGameMode* G = GM_(this);
		if (G) for (int32 k = 1; k <= 3; k++) G->SpawnVFX(ElemMagia == 0 ? TEXT("Colonna_Fuoco") : TEXT("Colonna_Fuoco_Freddo"), GetActorLocation() + GetActorForwardVector() * (90.f + k * 160.f) + FVector(0, 0, -40.f), FRotator::ZeroRotator, 0.15f + k * 0.06f, 0.3f + k * 0.08f, 0.25f);
		if (PlayerAnimCur != TEXT("Cast")) PlayerAnim(TEXT("Cast"), false, 0.3f);
		ElemColpoMagico = ElemMagia; MagiaPotenza = Pg_; bColpoMagico = true;
		for (AGolaFoe* F : FoesInCone(650.f, 20.f)) { DealDamage(F, Pg_, false); if (ElemMagia == 1 && !F->bDead && FMath::FRand() < 0.15f) F->Stagger(0.3f); }
		bColpoMagico = false; UsaAbilita(EGolaAbilita::Distruzione, Pg_ / 20.f); return; }
	if (bForte && ManoSx == 3) {   // RUNA: trappola a terra dove guardi (o sotto il nemico agganciato)
		FVector Rp = (LockTarget.IsValid() && !LockTarget->bDead) ? LockTarget->GetActorLocation() : GetActorLocation() + FRotator(0, GetControlRotation().Yaw, 0).Vector() * 450.f; Rp.Z = GetActorLocation().Z - 85.f;
		FGmgRuna R; R.P = Rp; R.Fine = FPlatformTime::Seconds() + 20.0; R.Pot = Pot0 * 1.2f; R.Elem = ElemMagia; GmgRune.Add(R); if (GmgRune.Num() > 3) GmgRune.RemoveAt(0);
		if (AGolaGameMode* G = GM_(this)) G->SpawnVFX(TEXT("Cerchio_Runico"), Rp, FRotator::ZeroRotator, 2.0f, 2.1f, 20.f, 40.f);
		PlayerAnim(TEXT("CastAOE"), false, 0.6f); GolaSfx(this, TEXT("Magia"), GetActorLocation(), 0.8f, 0.6f); Say(TEXT("Runa piazzata")); return; }
	const float Pot = Pot0 * (1.f + 1.3f * GmgCarica);   // carica: fino a x2,3
	PlayerAnim(bForte ? TEXT("CastAOE") : TEXT("Cast"), false, bForte ? 0.7f : 0.35f); GolaSfx(this, TEXT("Magia"), GetActorLocation(), 0.8f, bForte ? 0.8f : 1.2f);
	GolaVfx_MagiaLancio(GetWorld(), GetActorLocation() + GetActorForwardVector() * 50.f + FVector(0, 0, 40), GetActorForwardVector(), ElemMagia, bForte);
	TArray<AGolaFoe*> Bers;
	if (bForte) Bers = FoesInCone(420.f, 180.f);                                   // la magia forte esplode attorno a te
	else { AGolaFoe* Best = (LockTarget.IsValid() && !LockTarget->bDead) ? LockTarget.Get() : nullptr; float Bd = 1e9f;
		if (!Best) for (AGolaFoe* F : FoesInCone(1800.f, 22.f)) { const float D2 = FVector::DistSquared(F->GetActorLocation(), GetActorLocation()); if (D2 < Bd) { Bd = D2; Best = F; } }
		if (Best) Bers.Add(Best); }
	ElemColpoMagico = ElemMagia; MagiaPotenza = Pot; bColpoMagico = true;
	for (AGolaFoe* F : Bers) DealDamage(F, Pot, false);
	if (!bForte && Bers.Num()) { AGolaFoe* B0 = Bers[0]; AGolaGameMode* G = GM_(this); const FVector C0 = B0->GetActorLocation();   /* (27 nov) ogni elemento ha il suo carattere */
		if (ElemMagia == 2) { int32 Nc = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It && Nc < 2; ++It) if (*It != B0 && !It->bDead && It->bHostile && FVector::Dist(It->GetActorLocation(), C0) < 550.f) {   // TUONO: salta su altri due
				DealDamage(*It, Pot * 0.6f, false); if (G) G->SpawnVFX(TEXT("Fulmine"), (C0 + It->GetActorLocation()) * 0.5f, (It->GetActorLocation() - C0).Rotation(), 0.6f, 1.0f, 0.2f); Nc++; } }
		else if (ElemMagia == 3) { if (!B0->bDead && !B0->bBoss) B0->LaunchCharacter((C0 - GetActorLocation()).GetSafeNormal2D() * (700.f + 600.f * GmgCarica) + FVector(0, 0, 250.f), true, true); }   // VENTO: respinge
		else if (ElemMagia == 5) { for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (*It != B0 && !It->bDead && It->bHostile && FVector::Dist(It->GetActorLocation(), C0) < 260.f + 140.f * GmgCarica) DealDamage(*It, Pot * 0.7f, false); }   // VUOTO: esplode ad area
		else if (ElemMagia == 4) { HP = FMath::Min(MaxHP, HP + Pot * 0.15f); }   // SACRO: ti cura un poco
		else if ((ElemMagia == 6 || ElemMagia == 7) && !B0->bDead) B0->Stagger(0.5f + 0.7f * GmgCarica);   // ACQUA / ERBA: lo blocca
		if (GmgCarica > 0.6f) Kick(6.f + 6.f * GmgCarica, 0.2f); }
	bColpoMagico = false;
	UsaAbilita(EGolaAbilita::Distruzione, Pot / 12.f);
	if (AGolaGameMode* G = GM_(this)) { const FVector To = Bers.Num() && !bForte ? Bers[0]->GetActorLocation() : GetActorLocation() + GetActorForwardVector() * 600.f;
		GolaVfx_MagiaImpatto(G->GetWorld(), bForte ? GetActorLocation() : To, ElemMagia, bForte ? 420.f : 160.f); }
}

// ------------------------------------------------------------------ COMBINAZIONI DI TASTI (L1+R1, L3+R3)
// I due tasti di una coppia restano i Doni (L1, R1, L3) e la visuale (R3) se premuti da soli: si aspetta un attimo per vedere se arriva l'altro.
bool AGolaCharacter::ChordGate(int32 Id) {
	if (bChordRun) return false;
	const int32 Compagno = Id == 1 ? 2 : Id == 2 ? 1 : Id == 3 ? 4 : 3;
	if (ChordPend == Compagno && ChordT > 0.f) { ChordPend = 0; ChordT = 0.f; if (Id <= 2) MossaSpeciale(); else AttivaModalita(); return true; }
	ChordPend = Id; ChordT = 0.15f; return true;
}

// ------------------------------------------------------------------ MOSSA SPECIALE
void AGolaCharacter::MossaSpeciale() {
	if (BarraMossa < 100.f) { extern float GolaFameVal(); extern bool GolaFameSpendi(float Q);   /* (19 nov) la Fame paga la mossa speciale se la barra non è piena */
		if (bMounted || bRolling || bStaggered || !GolaFameSpendi(60.f)) { Say(FString::Printf(TEXT("Mossa speciale non pronta (%.0f%%) — oppure 60 di Fame (hai %.0f)."), BarraMossa, GolaFameVal())); return; }
		BarraMossa = 100.f; }
	if (bMounted || bRolling || bStaggered) return;
	BarraMossa = 0.f; AGolaGameMode* G = GM_(this);
	const FGolaArma* A = ArmaInMano(); const FGolaArmaDef* D = A ? FGolaGear::Arma(A->Def) : nullptr; const EGolaArmaTipo T = D ? D->Tipo : EGolaArmaTipo::Spada;
	const float Base = FMath::Max(10.f, A ? A->Totale().Attacco : Weapon.Attack) * (1.f + 0.04f * StatForza);
	auto Colpo = [&](float R, float Ang, float Mul, float Stag) { int32 N = 0; for (AGolaFoe* F : FoesInCone(R, Ang)) { DealDamage(F, Base * Mul, true); if (!F->bDead && Stag > 0.f) F->Stagger(Stag); N++; } return N; };
	using X = EGolaArmaTipo; FString Nome; int32 N = 0;
	if (ManoSx == 3 || T == X::Bastone) { Nome = FString::Printf(TEXT("Cataclisma di %s"), FGolaGear::ElemNome(ElemMagia)); MagiaCd = 0.f; const float S0 = Stamina; Stamina = MaxStamina; LanciaMagia(true); MagiaCd = 0.f; LanciaMagia(true); Stamina = S0; }
	else if (T == X::Spadone || T == X::Ascia || T == X::Mazza) { Nome = TEXT("Spaccaterra"); N = Colpo(480.f, 180.f, 3.2f, 1.6f); if (G) G->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 85), FRotator::ZeroRotator, 0.3f, 2.4f, 0.5f); Kick(22.f, 0.4f); }
	else if (T == X::DoppieLame || T == X::Pugnali) { Nome = TEXT("Raffica di tagli"); for (int32 k = 0; k < 6; k++) N = FMath::Max(N, Colpo(260.f, 90.f, 0.8f, 0.2f)); if (G) G->SpawnVFX(TEXT("Lame_Orbitanti"), GetActorLocation(), FRotator::ZeroRotator, 1.0f, 1.6f, 0.5f, 900.f, this); }
	else if (T == X::DoppiePistole) { Nome = TEXT("Pioggia di piombo"); for (AGolaFoe* F : FoesInCone(1600.f, 70.f)) { DealDamage(F, Base * 1.6f, true); N++; } Ammo = MaxAmmo; }
	else if (T == X::PistolaPesante || T == X::Pistola) { Nome = TEXT("Colpo perforante"); for (AGolaFoe* F : FoesInCone(2400.f, 8.f)) { DealDamage(F, Base * (T == X::PistolaPesante ? 5.f : 3.2f), true); if (!F->bDead) F->Stagger(1.2f); N++; } Ammo = MaxAmmo; }
	else if (T == X::Arco || T == X::Balestra) { Nome = TEXT("Freccia che trapassa"); for (AGolaFoe* F : FoesInCone(2600.f, 6.f)) { DealDamage(F, Base * 3.5f, true); N++; } }
	else if (ManoSx == 1) { Nome = TEXT("Carica di scudo"); LaunchCharacter(GetActorForwardVector() * 1400.f + FVector(0, 0, 60), true, false); N = Colpo(320.f, 70.f, 1.8f, 2.5f); }
	else if (T == X::Lancia || T == X::LamaLunga) { Nome = TEXT("Affondo lungo"); LaunchCharacter(GetActorForwardVector() * 1100.f, true, false); N = Colpo(520.f, 25.f, 3.f, 0.8f); }
	else { Nome = TEXT("Fendente del Discensore"); N = Colpo(360.f, 180.f, 2.6f, 0.8f); if (G) G->SpawnVFX(TEXT("Lame_Orbitanti"), GetActorLocation(), FRotator::ZeroRotator, 1.0f, 1.9f, 0.5f, 900.f, this); }
	PlayerAnimLock = 0.f; PlayerAnim(TEXT("Attack3"), false, 0.6f); GolaSfx(this, TEXT("Esplosione"), GetActorLocation(), 0.9f, 1.1f);
	Say(N > 0 ? FString::Printf(TEXT("MOSSA SPECIALE: %s — %d colpiti"), *Nome, N) : FString::Printf(TEXT("MOSSA SPECIALE: %s"), *Nome));
}

// ------------------------------------------------------------------ MODALITÀ
const TCHAR* AGolaCharacter::NomeModo(int32 M) { return M >= 0 && M < NumModi ? GModi[M].Nome : TEXT("nessuna"); }
FString AGolaCharacter::DescModo(int32 M) { return M >= 0 && M < NumModi ? FString::Printf(TEXT("%s (%.0f s, ricarica %.0f s): %s"), GModi[M].Nome, GModi[M].Dur, GModi[M].Cd, GModi[M].Desc) : FString(); }
TArray<int32> AGolaCharacter::ModalitaSbloccate() {
	TArray<int32> L;
	for (int32 m = 0; m < NumModi; m++) { const FModoDef& D = GModi[m]; if (D.Albero >= 0 && AttrValue(FGolaSkillDB::TreeAttr(FGolaSkillDB::TreeByIdx(D.Albero))) >= GSoglie[D.Fascia]) L.Add(m); }
	if (const AGolaGameMode* G = GM_(this)) {   // le rare
		if (G->Flags.Contains(TEXT("velluto_vinto"))) L.Add(MTempesta);
		if (G->World.Onore >= 60.f) L.Add(MSanta);
		if (G->World.BossesDead >= 3) L.Add(MSangue);
		if (G->DeepestFloor >= 50) L.Add(MEco); }
	return L;
}
void AGolaCharacter::CicloModalita() {
	const TArray<int32> L = ModalitaSbloccate();
	if (!L.Num()) { Say(TEXT("Nessuna modalità: si sbloccano portando un attributo a 9, 15 e 20 nell'albero delle abilità.")); return; }
	const int32 I = L.Find(ModoScelto); ModoScelto = L[(I + 1) % L.Num()]; Say(DescModo(ModoScelto));
}
int32 AGolaCharacter::ElemPatto() const {
	const AGolaGameMode* G = GM_(this); const bool bBuono = !G || G->World.Onore >= 0.f;
	if (ModoAtt == MTradimento) return bBuono ? 5 : 4;                                   // tradisci la tua natura: Vuoto se sei buono, Sacro se sei cattivo
	if (ElemMagia == 4 || ElemMagia == 5) return bBuono ? 4 : 5;                        // col Patto Sacro e Vuoto seguono il karma
	return ElemMagia;
}
void AGolaCharacter::AttivaModalita() {
	if (ModoAtt >= 0) { Say(FString::Printf(TEXT("%s è già attiva."), NomeModo(ModoAtt))); return; }
	const TArray<int32> L = ModalitaSbloccate();
	if (!L.Num()) { Say(TEXT("Nessuna modalità sbloccata: porta un attributo a 9 nell'albero delle abilità.")); return; }
	if (!L.Contains(ModoScelto)) ModoScelto = L[0];
	if (ModoCd.Num() < NumModi) ModoCd.SetNumZeroed(NumModi);
	const int32 M = ModoScelto; const FModoDef& D = GModi[M];
	float CdAlbero = 0.f; for (int32 m = 0; m < NumModi; m++) if (m == M || (D.Albero >= 0 && GModi[m].Albero == D.Albero)) CdAlbero = FMath::Max(CdAlbero, ModoCd[m]);   // le modalità dello stesso albero condividono la ricarica
	if (CdAlbero > 0.f) { Say(FString::Printf(TEXT("%s si ricarica: %.0f s"), D.Nome, CdAlbero)); return; }
	if (BarraModo < 100.f) { Say(FString::Printf(TEXT("Barra della modalità al %.0f%%: combatti per riempirla."), BarraModo)); return; }
	BarraModo = 0.f; ModoAtt = M; const bool bLegg = D.Albero >= 0 && AttrValue(FGolaSkillDB::TreeAttr(FGolaSkillDB::TreeByIdx(D.Albero))) >= 20 && D.Fascia < 2;
	ModoDur = D.Dur * (bLegg ? 1.5f : 1.f); ModoT = ModoDur; bModoRespiro = false; ModoVuln = 0;
	if (M == MPatto || M == MTradimento) { const int32 E = ElemPatto(); ModoVuln = M == MPatto ? Opposti(E) : (1u << (E == 4 ? 5 : 4)); }   // Patto: l'opposto ti ferisce di più; Tradimento: l'elemento tradito
	if (M == MFortezza || M == MSanta) GetCharacterMovement()->MaxWalkSpeed = 300.f;
	if (M == MBestia || M == MVolo) { GetCharacterMovement()->MaxWalkSpeed = 760.f; GetCharacterMovement()->JumpZVelocity = M == MVolo ? 1300.f : 900.f; JumpMaxCount = M == MVolo ? 3 : 2; }
	if (M == MMarchio) { int32 N = 0; for (AGolaFoe* F : FoesInCone(1400.f, 180.f)) { if (N >= 5) break; DealDamage(F, FMath::Max(10.f, Weapon.Attack) * 2.5f, true); if (!F->bDead) F->Stagger(1.f); N++; } Say(FString::Printf(TEXT("Marchio del Cacciatore: %d segnati e colpiti"), N)); }
	PlayerAnimLock = 0.f; PlayerAnim(TEXT("Command"), false, 0.6f); GolaSfx(this, TEXT("Magia"), GetActorLocation(), 1.f, 0.7f); Kick(10.f, 0.3f);
	if (AGolaGameMode* G = GM_(this)) G->SpawnVFX(TEXT("Cerchio_Runico"), GetActorLocation() - FVector(0, 0, 88), FRotator::ZeroRotator, 0.5f, 1.2f, FMath::Min(ModoDur, 3.f), 25.f, this);
	Say(FString::Printf(TEXT("MODALITÀ %s — %.0f secondi"), D.Nome, ModoDur));
}
void AGolaCharacter::FineModalita() {
	if (ModoAtt < 0) return;
	const int32 M = ModoAtt; if (ModoCd.Num() < NumModi) ModoCd.SetNumZeroed(NumModi); ModoCd[M] = GModi[M].Cd; ModoAtt = -1; ModoVuln = 0;
	GetCharacterMovement()->MaxWalkSpeed = 520.f; GetCharacterMovement()->JumpZVelocity = 600.f; JumpMaxCount = 1; CustomTimeDilation = 1.f;
	if (M == MAttimo) { UGameplayStatics::SetGlobalTimeDilation(this, 1.f); Sete = FMath::Max(0.f, Sete - 12.f); Stamina = FMath::Max(0.f, Stamina - 30.f); Say(TEXT("Il tempo riparte. Hai il fiatone.")); }
	else Say(FString::Printf(TEXT("%s finita."), GModi[M].Nome));
}
void AGolaCharacter::ModoTick(float Dt) {
	if (ChordT > 0.f) { ChordT -= Dt / FMath::Max(0.05f, CustomTimeDilation); if (ChordT <= 0.f && ChordPend) { const int32 Id = ChordPend; ChordPend = 0; bChordRun = true; if (Id == 1) Dono1(); else if (Id == 2) Dono2(); else if (Id == 3) Dono3(); else ToggleView(); bChordRun = false; } }
	if (ModoCd.Num() < NumModi) ModoCd.SetNumZeroed(NumModi);
	for (float& C : ModoCd) C = FMath::Max(0.f, C - Dt);
	MagiaCd = FMath::Max(0.f, MagiaCd - Dt);
	if (ModoAtt < 0) return;
	ModoT -= Dt / FMath::Max(0.05f, CustomTimeDilation);   // durata in tempo reale anche con l'Attimo Eterno
	switch (ModoAtt) {
	case MBerserk: HP = FMath::Max(1.f, HP - MaxHP * 0.012f * Dt); bBlocking = false; break;
	case MCorazza: HP = FMath::Max(1.f, HP - MaxHP * 0.018f * Dt); break;
	case MDanza: Stamina = FMath::Max(0.f, Stamina - 6.f * Dt); if (Stamina <= 0.f) ModoT = 0.f; break;
	case MVolo: Stamina = FMath::Max(0.f, Stamina - 5.f * Dt); if (Stamina <= 0.f) ModoT = 0.f; break;
	case MSanta: HP = FMath::Min(MaxHP, HP + MaxHP * 0.025f * Dt); for (AGolaFoe* F : FoesInCone(380.f, 180.f)) if (F->Def.Fam == EGolaFam::NonMorto || F->Def.Fam == EGolaFam::Demone || F->Def.Fam == EGolaFam::Errante) F->Hurt(12.f * Dt, this); break;
	case MFortezza: HP = FMath::Min(MaxHP, HP + MaxHP * 0.03f * Dt); for (AGolaFoe* F : FoesInCone(220.f, 180.f)) F->LaunchCharacter((F->GetActorLocation() - GetActorLocation()).GetSafeNormal2D() * 500.f, true, false); break;
	case MAttimo: UGameplayStatics::SetGlobalTimeDilation(this, 0.2f); CustomTimeDilation = 4.f; break;   // il mondo a un quinto, tu quasi normale
	default: break; }
	if (ModoT <= 0.f) FineModalita();
}
float AGolaCharacter::ModoMulDanno() const {
	switch (ModoAtt) {
	case MBerserk: return 1.8f; case MBestia: return 1.25f; case MCorazza: return 1.3f; case MDanza: return 1.2f; case MSpecchio: return 0.7f;
	case MPatto: case MTradimento: return 1.7f; case MFurtiva: return 2.5f; case MTempesta: return 1.15f; case MEco: return 1.f; case MSangue: return 1.1f;   // Tempesta ed Eco ora fanno davvero quello che promettono (elemento debole, colpo doppio)
	case MRabbia: return 1.f + 1.5f * (1.f - FMath::Clamp(HP / FMath::Max(1.f, MaxHP), 0.f, 1.f));
	default: return 1.f; }
}
float AGolaCharacter::ModoMulSubito() const {
	switch (ModoAtt) { case MBerserk: return 0.7f; case MCorazza: return 0.45f; case MFortezza: return 0.55f; case MFurtiva: return 1.4f; case MSpecchio: return 0.3f; default: return 1.f; }
}
