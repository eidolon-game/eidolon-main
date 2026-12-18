#include "GolaPerks.h"

void FGolaPersonaggio::Init() { if (Ab.Num() != (int32)EGolaAbilita::Num) { Ab.Init(FGolaAbilitaStato(), (int32)EGolaAbilita::Num); } }

const TCHAR* FGolaPerks::Nome(EGolaAbilita A) {
	static const TCHAR* N[] = { TEXT("Una mano"), TEXT("Due mani"), TEXT("Tiro"), TEXT("Parata"), TEXT("Armatura pesante"), TEXT("Fucina"),
		TEXT("Distruzione"), TEXT("Sacro"), TEXT("Vuoto"), TEXT("Evocazione"), TEXT("Incantamento"),
		TEXT("Armatura leggera"), TEXT("Acrobazia"), TEXT("Furtività"), TEXT("Alchimia"), TEXT("Eloquenza") };
	const int32 i = (int32)A; return i >= 0 && i < (int32)EGolaAbilita::Num ? N[i] : TEXT("?");
}
int32 FGolaPerks::Cielo(EGolaAbilita A) { const int32 i = (int32)A; return i <= 5 ? 0 : i <= 10 ? 1 : 2; }

const TArray<FGolaTalentoDef>& FGolaPerks::Talenti() {
	using E = EGolaAbilita;
	// costellazioni: ogni abilità ha una radice in basso (grado 1..5) e rami verso l'alto. Numeri provvisori.
	static const TArray<FGolaTalentoDef> T = {
		{ TEXT("um_armaiolo"), E::UnaMano, TEXT("Armaiolo"), TEXT("+20% danni con le armi a una mano per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("um_filo"), E::UnaMano, TEXT("Lama affilata"), TEXT("+5% critico con le armi a una mano"), 30, 1, TEXT("um_armaiolo"), 0.3f, 0.7f },
		{ TEXT("um_sangue"), E::UnaMano, TEXT("Mano sanguinaria"), TEXT("Assorbi vita +3% con le armi a una mano"), 50, 1, TEXT("um_filo"), 0.25f, 0.5f },
		{ TEXT("um_doppio"), E::UnaMano, TEXT("Doppio filo"), TEXT("Due armi: +25% velocità"), 30, 1, TEXT("um_armaiolo"), 0.7f, 0.7f },
		{ TEXT("um_mortale"), E::UnaMano, TEXT("Colpo mortale"), TEXT("Critici ×2,5"), 70, 1, TEXT("um_sangue"), 0.3f, 0.3f },
		{ TEXT("um_danza"), E::UnaMano, TEXT("Danza di lame"), TEXT("Dopo la schivata perfetta, 3 colpi rapidi"), 90, 1, TEXT("um_mortale"), 0.5f, 0.1f },
		{ TEXT("dm_barbaro"), E::DueMani, TEXT("Barbaro"), TEXT("+20% danni con le armi a due mani per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("dm_spacca"), E::DueMani, TEXT("Spaccaossa"), TEXT("I colpi pesanti ignorano il 25% della difesa"), 40, 1, TEXT("dm_barbaro"), 0.3f, 0.6f },
		{ TEXT("dm_mulino"), E::DueMani, TEXT("Mulinello"), TEXT("Il colpo caricato colpisce tutt'intorno"), 50, 1, TEXT("dm_barbaro"), 0.7f, 0.6f },
		{ TEXT("dm_terremoto"), E::DueMani, TEXT("Terremoto"), TEXT("I colpi caricati stordiscono"), 80, 1, TEXT("dm_mulino"), 0.6f, 0.25f },
		{ TEXT("ti_occhio"), E::Tiro, TEXT("Occhio d'aquila"), TEXT("+20% danni a distanza per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("ti_fiato"), E::Tiro, TEXT("Fiato trattenuto"), TEXT("Mirando, il tempo rallenta"), 40, 1, TEXT("ti_occhio"), 0.3f, 0.6f },
		{ TEXT("ti_raffica"), E::Tiro, TEXT("Raffica"), TEXT("Ricarica il 30% più veloce"), 50, 1, TEXT("ti_occhio"), 0.7f, 0.6f },
		{ TEXT("ti_trapasso"), E::Tiro, TEXT("Trapasso"), TEXT("Le frecce attraversano 2 nemici"), 80, 1, TEXT("ti_raffica"), 0.6f, 0.25f },
		{ TEXT("pa_muro"), E::Parata, TEXT("Muro di scudi"), TEXT("Parare costa il 20% di stamina in meno per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("pa_riposta"), E::Parata, TEXT("Riposta"), TEXT("La parata perfetta rende il prossimo colpo critico"), 40, 1, TEXT("pa_muro"), 0.3f, 0.6f },
		{ TEXT("pa_urto"), E::Parata, TEXT("Urto di scudo"), TEXT("La parata spinge via il nemico"), 50, 1, TEXT("pa_muro"), 0.7f, 0.6f },
		{ TEXT("pa_imparabile"), E::Parata, TEXT("Contro l'imparabile"), TEXT("Puoi parare a metà anche i colpi imparabili"), 90, 1, TEXT("pa_riposta"), 0.4f, 0.2f },
		{ TEXT("ap_ferro"), E::ArmaturaPesante, TEXT("Pelle di ferro"), TEXT("+20% difesa delle armature pesanti per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("ap_rocca"), E::ArmaturaPesante, TEXT("Rocca"), TEXT("Non barcolli ai colpi pesanti"), 50, 1, TEXT("ap_ferro"), 0.4f, 0.55f },
		{ TEXT("ap_conquista"), E::ArmaturaPesante, TEXT("Conquistatore"), TEXT("Set completo pesante: +25% danni"), 80, 1, TEXT("ap_rocca"), 0.5f, 0.2f },
		{ TEXT("fu_mano"), E::Fucina, TEXT("Mano del fabbro"), TEXT("Riparare costa il 20% in meno per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("fu_incastro"), E::Fucina, TEXT("Incastro saldo"), TEXT("Le armi hanno 1 slot in più"), 40, 1, TEXT("fu_mano"), 0.3f, 0.6f },
		{ TEXT("fu_tempra"), E::Fucina, TEXT("Tempra"), TEXT("Le armi si consumano la metà"), 50, 1, TEXT("fu_mano"), 0.7f, 0.6f },
		{ TEXT("fu_capolavoro"), E::Fucina, TEXT("Capolavoro"), TEXT("Le armature arrivano a +7"), 80, 1, TEXT("fu_tempra"), 0.6f, 0.25f },
		{ TEXT("di_novizio"), E::Distruzione, TEXT("Fiamma viva"), TEXT("+20% danni elementali per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("di_brace"), E::Distruzione, TEXT("Brace"), TEXT("Il fuoco brucia per 3 secondi"), 40, 1, TEXT("di_novizio"), 0.2f, 0.6f },
		{ TEXT("di_brina"), E::Distruzione, TEXT("Brina"), TEXT("Il gelo rallenta"), 40, 1, TEXT("di_novizio"), 0.5f, 0.6f },
		{ TEXT("di_scarica"), E::Distruzione, TEXT("Scarica"), TEXT("Il tuono salta a un secondo nemico"), 40, 1, TEXT("di_novizio"), 0.8f, 0.6f },
		{ TEXT("di_cataclisma"), E::Distruzione, TEXT("Cataclisma"), TEXT("Gli elementi esplodono quando uccidi"), 90, 1, TEXT("di_brina"), 0.5f, 0.15f },
		{ TEXT("sa_cura"), E::Sacro, TEXT("Mani calde"), TEXT("+20% cure per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("sa_esorcista"), E::Sacro, TEXT("Esorcista"), TEXT("+40% danni sacri ai non morti"), 40, 1, TEXT("sa_cura"), 0.3f, 0.6f },
		{ TEXT("sa_aura"), E::Sacro, TEXT("Aura"), TEXT("Rigeneri lentamente la vita"), 60, 1, TEXT("sa_cura"), 0.7f, 0.6f },
		{ TEXT("sa_risveglio"), E::Sacro, TEXT("Risveglio"), TEXT("Una volta per piano torni in piedi"), 90, 1, TEXT("sa_aura"), 0.6f, 0.2f },
		{ TEXT("vu_ombra"), E::Vuoto, TEXT("Ombra"), TEXT("+20% danni del Vuoto per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("vu_prosciuga"), E::Vuoto, TEXT("Prosciugare"), TEXT("Il Vuoto ti restituisce vita"), 40, 1, TEXT("vu_ombra"), 0.3f, 0.6f },
		{ TEXT("vu_terrore"), E::Vuoto, TEXT("Terrore"), TEXT("I nemici deboli scappano"), 60, 1, TEXT("vu_ombra"), 0.7f, 0.6f },
		{ TEXT("ev_legame"), E::Evocazione, TEXT("Legame"), TEXT("+20% forza del famiglio per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("ev_doppio"), E::Evocazione, TEXT("Doppio richiamo"), TEXT("Due famigli insieme"), 70, 1, TEXT("ev_legame"), 0.5f, 0.4f },
		{ TEXT("in_sintesi"), E::Incantamento, TEXT("Sintesi"), TEXT("Le sfere conservano il 70% invece del 60%"), 0, 3, nullptr, 0.5f, 0.92f },
		{ TEXT("in_abs"), E::Incantamento, TEXT("Sete d'ABS"), TEXT("+25% ABS alle armi"), 30, 1, TEXT("in_sintesi"), 0.3f, 0.6f },
		{ TEXT("in_gemme"), E::Incantamento, TEXT("Occhio per le gemme"), TEXT("Le gemme danno il 30% in più"), 50, 1, TEXT("in_sintesi"), 0.7f, 0.6f },
		{ TEXT("al_agile"), E::ArmaturaLeggera, TEXT("Agile"), TEXT("+20% difesa delle armature leggere per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("al_vento"), E::ArmaturaLeggera, TEXT("Vento addosso"), TEXT("Set leggero: la stamina si ricarica il 30% più in fretta"), 50, 1, TEXT("al_agile"), 0.5f, 0.5f },
		{ TEXT("ac_capriola"), E::Acrobazia, TEXT("Capriola"), TEXT("Schivare costa il 15% di stamina in meno per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("ac_perfetta"), E::Acrobazia, TEXT("Tempismo"), TEXT("La finestra della schivata perfetta è più larga"), 40, 1, TEXT("ac_capriola"), 0.3f, 0.6f },
		{ TEXT("ac_affondo"), E::Acrobazia, TEXT("Affondo"), TEXT("Il colpo dopo la schivata fa ×2,2"), 60, 1, TEXT("ac_capriola"), 0.7f, 0.6f },
		{ TEXT("fu_ombra"), E::Furtivita, TEXT("Passo d'ombra"), TEXT("Rumore -20% per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("fu_pugnale"), E::Furtivita, TEXT("Pugnale nel buio"), TEXT("Colpo alle spalle ×3"), 40, 1, TEXT("fu_ombra"), 0.3f, 0.6f },
		{ TEXT("fu_borseggio"), E::Furtivita, TEXT("Mani leste"), TEXT("Nessuno ti borseggia più"), 30, 1, TEXT("fu_ombra"), 0.7f, 0.6f },
		{ TEXT("alc_erbe"), E::Alchimia, TEXT("Erborista"), TEXT("Pozioni +20% per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("alc_veleni"), E::Alchimia, TEXT("Veleni"), TEXT("Puoi avvelenare le armi"), 40, 1, TEXT("alc_erbe"), 0.5f, 0.5f },
		{ TEXT("el_mercante"), E::Eloquenza, TEXT("Mercante"), TEXT("Prezzi -10% per grado"), 0, 5, nullptr, 0.5f, 0.92f },
		{ TEXT("el_lingua"), E::Eloquenza, TEXT("Lingua d'argento"), TEXT("Più opzioni di dialogo e taglie ridotte"), 50, 1, TEXT("el_mercante"), 0.5f, 0.5f },
	};
	return T;
}
const FGolaTalentoDef* FGolaPerks::Talento(const FString& Id) { for (const FGolaTalentoDef& T : Talenti()) if (Id == T.Id) return &T; return nullptr; }

int32 FGolaPerks::Usa(FGolaPersonaggio& P, EGolaAbilita A, float Quanto) {
	P.Init(); FGolaAbilitaStato& S = P.Ab[(int32)A]; if (S.Livello >= 100.f || Quanto <= 0.f) return 0;
	S.Xp += Quanto; int32 Su = 0;
	while (S.Xp >= XpPerLivello(S.Livello) && S.Livello < 100.f) {
		S.Xp -= XpPerLivello(S.Livello); S.Livello += 1.f; Su++;
		P.XpPersonaggio += S.Livello;   // come Skyrim: l'esperienza del personaggio è il nuovo livello dell'abilità
		while (P.XpPersonaggio >= (P.Livello + 3) * 25.f) { P.XpPersonaggio -= (P.Livello + 3) * 25.f; P.Livello++; P.PuntiTalento++; P.LivelliDaScegliere++; }
	}
	return Su;
}
bool FGolaPerks::Prendibile(const FGolaPersonaggio& P, const FString& Id, FString& Perche) {
	const FGolaTalentoDef* T = Talento(Id); if (!T) { Perche = TEXT("Talento sconosciuto."); return false; }
	const int32 G = P.Grado(Id); if (G >= T->Gradi) { Perche = TEXT("Già al massimo."); return false; }
	const int32 Need = T->Req + G * 20; const float Lv = P.Ab.IsValidIndex((int32)T->Ab) ? P.Ab[(int32)T->Ab].Livello : 15.f;
	if (Lv < Need) { Perche = FString::Printf(TEXT("Serve %s %d (hai %.0f)."), Nome(T->Ab), Need, Lv); return false; }
	if (T->Prima && !P.Ha(T->Prima)) { const FGolaTalentoDef* Pr = Talento(T->Prima); Perche = FString::Printf(TEXT("Prima serve \"%s\"."), Pr ? Pr->Nome : T->Prima); return false; }
	if (P.PuntiTalento <= 0) { Perche = TEXT("Nessun punto talento."); return false; }
	return true;
}
bool FGolaPerks::Prendi(FGolaPersonaggio& P, const FString& Id) { FString W; if (!Prendibile(P, Id, W)) return false; P.Talenti.FindOrAdd(Id)++; P.PuntiTalento--; return true; }
bool FGolaPerks::RendiLeggendaria(FGolaPersonaggio& P, EGolaAbilita A) {
	P.Init(); FGolaAbilitaStato& S = P.Ab[(int32)A]; if (S.Livello < 100.f) return false;
	int32 Rid = 0; for (const FGolaTalentoDef& T : Talenti()) if (T.Ab == A) { const int32 G = P.Grado(T.Id); Rid += G; P.Talenti.Remove(T.Id); }
	P.PuntiTalento += Rid; S.Livello = 15.f; S.Xp = 0.f; S.Leggendaria++; return true;
}
bool FGolaPerks::ScegliLivello(FGolaPersonaggio& P, int32 Q, float& Vita, float& Stamina, float& Magia) {
	if (P.LivelliDaScegliere <= 0) return false; P.LivelliDaScegliere--; if (Q == 0) Vita += 10.f; else if (Q == 1) Stamina += 10.f; else { Magia += 10.f; P.Magia += 10.f; } return true;
}
float FGolaPerks::MulDanno(const FGolaPersonaggio& P, EGolaAbilita AA) {
	const float Lv = P.Ab.IsValidIndex((int32)AA) ? P.Ab[(int32)AA].Livello : 15.f; float M = 1.f + (Lv - 15.f) * 0.005f;   // l'abilità stessa aumenta il danno (fino a +42%)
	const TCHAR* Root = AA == EGolaAbilita::UnaMano ? TEXT("um_armaiolo") : AA == EGolaAbilita::DueMani ? TEXT("dm_barbaro") : AA == EGolaAbilita::Tiro ? TEXT("ti_occhio") : nullptr;
	if (Root) M *= 1.f + 0.2f * P.Grado(Root); return M;
}
float FGolaPerks::BonusCritico(const FGolaPersonaggio& P, EGolaAbilita AA) { return (AA == EGolaAbilita::UnaMano && P.Ha(TEXT("um_filo"))) ? 0.05f : 0.f; }
float FGolaPerks::AssorbiVita(const FGolaPersonaggio& P, EGolaAbilita AA) { return (AA == EGolaAbilita::UnaMano && P.Ha(TEXT("um_sangue"))) ? 0.03f : 0.f; }
float FGolaPerks::MulDifesa(const FGolaPersonaggio& P, bool bPesante) { return 1.f + 0.2f * P.Grado(bPesante ? TEXT("ap_ferro") : TEXT("al_agile")); }
float FGolaPerks::MulPrezzo(const FGolaPersonaggio& P) { return FMath::Max(0.5f, 1.f - 0.1f * P.Grado(TEXT("el_mercante"))); }
