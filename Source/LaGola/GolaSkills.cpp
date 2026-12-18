#include "GolaSkills.h"

// Alberi personali alla Cyberpunk 2077, in chiave fantasy.
// Ogni perk: fascia (4/9/15/20 nell'attributo), genitore (la linea che lo collega nell'albero), costo.
static FGolaPerk P(const TCHAR* Id, EGolaTree T, int32 Tier, const TCHAR* Name, const TCHAR* Desc, const TCHAR* Req = TEXT("")) {
	FGolaPerk K; K.Id = Id; K.Tree = T; K.Tier = Tier; K.Name = Name; K.Desc = Desc; K.Req = Req; K.Cost = Tier >= 4 ? 3 : Tier == 3 ? 2 : 1; return K;
}

const TArray<FGolaPerk>& FGolaSkillDB::All() {
	static TArray<FGolaPerk> DB;
	if (DB.Num()) return DB;
	using T = EGolaTree;
	// ================= FORZA — IL TORO (corpo a corpo, colpi pesanti, sangue) =================
	DB.Add(P(TEXT("filo_vivo"),        T::Corpo, 1, TEXT("Filo vivo"),          TEXT("+15% danni con le armi da mischia.")));
	DB.Add(P(TEXT("spalle_larghe"),    T::Corpo, 1, TEXT("Spalle larghe"),      TEXT("Afferri oggetti del doppio del peso e li lanci più forte.")));
	DB.Add(P(TEXT("furia_della_gola"), T::Corpo, 2, TEXT("Furia della Gola"),   TEXT("Sotto il 30% di vita i tuoi colpi fanno +40% danni."), TEXT("filo_vivo")));
	DB.Add(P(TEXT("contraccolpo"),     T::Corpo, 2, TEXT("Contraccolpo"),       TEXT("La Risposta dopo un parry perfetto fa x3.5 invece di x2.5."), TEXT("filo_vivo")));
	DB.Add(P(TEXT("punta_pesante"),    T::Corpo, 2, TEXT("Braccio d'acciaio"),  TEXT("Tiro d'arco a carica piena: stordisce il bersaglio."), TEXT("spalle_larghe")));
	DB.Add(P(TEXT("danza_di_lame"),    T::Corpo, 3, TEXT("Danza di lame"),      TEXT("Il 4° colpo in combo colpisce tutti i nemici in un cono."), TEXT("contraccolpo")));
	DB.Add(P(TEXT("urto_di_scudo"),    T::Corpo, 3, TEXT("Urto di scudo"),      TEXT("La guardia perfetta riflette i proiettili e scaglia via i nemici."), TEXT("spalle_larghe")));
	DB.Add(P(TEXT("mietitore"),        T::Corpo, 4, TEXT("IL MIETITORE"),       TEXT("Leggendario. I nemici (non i boss) sotto il 15% di vita muoiono al primo colpo."), TEXT("furia_della_gola")));
	// ================= RIFLESSI — IL FALCO (schivate, arco, polvere da sparo) =================
	DB.Add(P(TEXT("piede_leggero"),    T::Riflessi, 1, TEXT("Piede leggero"),   TEXT("La rotolata costa -30% stamina.")));
	DB.Add(P(TEXT("corda_tesa"),       T::Riflessi, 1, TEXT("Corda tesa"),      TEXT("Carica dell'arco 30% più rapida.")));
	DB.Add(P(TEXT("schivata_ombra"),   T::Riflessi, 2, TEXT("Schivata d'ombra"), TEXT("I-frame della rotolata +0.15s."), TEXT("piede_leggero")));
	DB.Add(P(TEXT("mano_lesta"),       T::Riflessi, 2, TEXT("Mano lesta"),      TEXT("Ricarichi la pistola in metà tempo."), TEXT("corda_tesa")));
	DB.Add(P(TEXT("tamburo_largo"),    T::Riflessi, 2, TEXT("Tamburo largo"),   TEXT("+2 colpi nel tamburo."), TEXT("corda_tesa")));
	DB.Add(P(TEXT("occhio_freddo"),    T::Riflessi, 3, TEXT("Occhio freddo"),   TEXT("Finestra di parry +50%. Il telegraph rosso dura di più."), TEXT("schivata_ombra")));
	DB.Add(P(TEXT("pioggia"),          T::Riflessi, 3, TEXT("Pioggia"),         TEXT("Il tiro a carica piena spara 3 frecce a ventaglio."), TEXT("mano_lesta")));
	DB.Add(P(TEXT("tempo_lento"),      T::Riflessi, 4, TEXT("IL TEMPO DEL FALCO"), TEXT("Leggendario. Parry perfetto: slow-motion più lungo e stamina piena."), TEXT("occhio_freddo")));
	// ================= TEMPRA — LA QUERCIA (resistenza, cure, mestiere delle armi) =================
	DB.Add(P(TEXT("pelle_dura"),       T::Lama, 1, TEXT("Pelle dura"),          TEXT("-10% danni subiti.")));
	DB.Add(P(TEXT("gola_di_pietra"),   T::Lama, 1, TEXT("Gola di pietra"),      TEXT("La Sete scende del 35% più lenta.")));
	DB.Add(P(TEXT("muro"),             T::Lama, 2, TEXT("Muro"),                TEXT("Bloccare costa -40% stamina."), TEXT("pelle_dura")));
	DB.Add(P(TEXT("sangue_denso"),     T::Lama, 2, TEXT("Sangue denso"),        TEXT("Le Erbe amare curano +25 e non alzano il Grigiore."), TEXT("gola_di_pietra")));
	DB.Add(P(TEXT("alchimista"),       T::Lama, 2, TEXT("Mani d'alchimista"),   TEXT("Olio e cote durano il 50% in più; le cure curano +15."), TEXT("gola_di_pietra")));
	DB.Add(P(TEXT("guardia_di_ferro"), T::Lama, 3, TEXT("Guardia di ferro"),    TEXT("Finestra della guardia perfetta 0.25s; stordisce il nemico."), TEXT("muro")));
	DB.Add(P(TEXT("mani_di_fabbro"),   T::Lama, 3, TEXT("Mani di fabbro"),      TEXT("Le tue armi si consumano il 30% più lentamente."), TEXT("alchimista")));
	DB.Add(P(TEXT("arma_viva"),        T::Lama, 3, TEXT("Arma viva"),           TEXT("L'arma in mano si ripara da sola: +1 di integrità ogni 10 secondi."), TEXT("mani_di_fabbro")));
	DB.Add(P(TEXT("seconda_vita"),     T::Lama, 4, TEXT("LA RADICE NON MUORE"), TEXT("Leggendario. Una volta per piano, un colpo mortale ti lascia a 1 HP."), TEXT("guardia_di_ferro")));
	// ================= ARCANO — IL CORVO (elementi, Vuoto, famiglio, stati) =================
	DB.Add(P(TEXT("mente_chiusa"),     T::Volonta, 1, TEXT("Mente chiusa"),     TEXT("Il Vuoto sale del 25% più lento.")));
	DB.Add(P(TEXT("acqua_viva"),       T::Volonta, 1, TEXT("Acqua viva"),       TEXT("L'Acqua benedetta cura anche 20 HP e -10 Vuoto.")));
	DB.Add(P(TEXT("eco_elementale"),   T::Volonta, 2, TEXT("Eco elementale"),   TEXT("+20% alla parte elementale dei tuoi colpi."), TEXT("mente_chiusa")));
	DB.Add(P(TEXT("patto_famiglio"),   T::Volonta, 2, TEXT("Patto col famiglio"), TEXT("Le abilità del famiglio sono +50% efficaci."), TEXT("acqua_viva")));
	DB.Add(P(TEXT("tempesta_degli_otto"), T::Volonta, 3, TEXT("Tempesta degli Otto"), TEXT("Gli elementi della tua arma lasciano il loro stato sui nemici il doppio delle volte."), TEXT("eco_elementale")));
	DB.Add(P(TEXT("abbraccio_grigio"), T::Volonta, 3, TEXT("Abbraccio grigio"), TEXT("I Doni del Grigiore hanno cooldown -25%."), TEXT("patto_famiglio")));
	DB.Add(P(TEXT("voce_del_fondo"),   T::Volonta, 4, TEXT("LA VOCE DEL FONDO"), TEXT("Leggendario. A Vuoto >= 75 i danni salgono del 50% invece del 25%."), TEXT("abbraccio_grigio")));
	// ================= SANGUE FREDDO — LA SERPE (critici, colpi a sorpresa, nervi, affari) =================
	DB.Add(P(TEXT("fiato_lungo"),      T::Baluardo, 1, TEXT("Fiato lungo"),     TEXT("+30% rigenerazione stamina.")));
	DB.Add(P(TEXT("occhio_del_mercante"), T::Baluardo, 1, TEXT("Lingua di serpe"), TEXT("Nei negozi paghi il 10% in meno.")));
	DB.Add(P(TEXT("nervi_saldi"),      T::Baluardo, 2, TEXT("Nervi saldi"),     TEXT("+10% probabilità di critico."), TEXT("fiato_lungo")));
	DB.Add(P(TEXT("colpo_nell_ombra"), T::Baluardo, 2, TEXT("Colpo nell'ombra"), TEXT("+50% danni ai nemici che non ti hanno ancora visto."), TEXT("fiato_lungo")));
	DB.Add(P(TEXT("ultimo_colpo"),     T::Baluardo, 3, TEXT("Ultimo colpo"),    TEXT("L'ultimo proiettile del tamburo fa danni x3."), TEXT("nervi_saldi")));
	DB.Add(P(TEXT("morso_della_serpe"), T::Baluardo, 3, TEXT("Morso della serpe"), TEXT("I critici avvelenano il nemico."), TEXT("colpo_nell_ombra")));
	DB.Add(P(TEXT("occhio_del_corvo"), T::Baluardo, 4, TEXT("SANGUE DI GHIACCIO"), TEXT("Leggendario. I critici fanno x3 invece di x2."), TEXT("nervi_saldi")));
	return DB;
}
const FGolaPerk* FGolaSkillDB::Find(const FString& Id) { for (const FGolaPerk& K : All()) if (K.Id == Id) return &K; return nullptr; }
FString FGolaSkillDB::TreeName(EGolaTree T) {
	switch (T) { case EGolaTree::Corpo: return TEXT("IL TORO"); case EGolaTree::Riflessi: return TEXT("IL FALCO"); case EGolaTree::Lama: return TEXT("LA QUERCIA");
		case EGolaTree::Volonta: return TEXT("IL CORVO"); default: return TEXT("LA SERPE"); }
}
FString FGolaSkillDB::AttrNome(EGolaTree T) {
	switch (T) { case EGolaTree::Corpo: return TEXT("FORZA"); case EGolaTree::Riflessi: return TEXT("RIFLESSI"); case EGolaTree::Lama: return TEXT("TEMPRA");
		case EGolaTree::Volonta: return TEXT("ARCANO"); default: return TEXT("SANGUE FREDDO"); }
}
FString FGolaSkillDB::AttrEffetto(EGolaTree T) {
	switch (T) { case EGolaTree::Corpo: return TEXT("Ogni punto: +3% danni in mischia, +2 vita massima");
		case EGolaTree::Riflessi: return TEXT("Ogni punto: +3% danni a distanza, +0.5% critico");
		case EGolaTree::Lama: return TEXT("Ogni punto: +5 vita massima, -2% usura delle armi");
		case EGolaTree::Volonta: return TEXT("Ogni punto: +2% danni elementali, -4% Vuoto");
		default: return TEXT("Ogni punto: +3 stamina massima, +3% rigenerazione stamina"); }
}
FString FGolaSkillDB::TreeAttr(EGolaTree T) {
	switch (T) { case EGolaTree::Corpo: return TEXT("Forza"); case EGolaTree::Riflessi: case EGolaTree::Arco: case EGolaTree::Polvere: return TEXT("Destrezza"); case EGolaTree::Lama: return TEXT("Vita"); case EGolaTree::Volonta: return TEXT("Spirito"); default: return TEXT("Stamina"); }
}
FLinearColor FGolaSkillDB::TreeColore(EGolaTree T) {
	switch (T) { case EGolaTree::Corpo: return FLinearColor(0.95f, 0.25f, 0.2f); case EGolaTree::Riflessi: return FLinearColor(0.35f, 0.95f, 0.45f); case EGolaTree::Lama: return FLinearColor(0.98f, 0.72f, 0.25f);
		case EGolaTree::Volonta: return FLinearColor(0.72f, 0.4f, 1.f); default: return FLinearColor(0.4f, 0.85f, 1.f); }
}
EGolaTree FGolaSkillDB::ClassTree(EGolaClass C) {
	switch (C) { case EGolaClass::Spadaccino: return EGolaTree::Corpo; case EGolaClass::Scudiero: return EGolaTree::Lama; case EGolaClass::Arciere: return EGolaTree::Riflessi; default: return EGolaTree::Baluardo; }
}
