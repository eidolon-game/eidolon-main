#include "GolaWeapons.h"
#include <initializer_list>

static FGolaEvoBranch Br(const TCHAR* To, std::initializer_list<TPair<FString, float>> Req, const TCHAR* Desc) { FGolaEvoBranch B; B.To = To; for (auto& R : Req) B.Req.Add(R.Key, R.Value); B.Desc = Desc; return B; }
static TPair<FString, float> R(const TCHAR* K, float V) { return TPair<FString, float>(K, V); }
static FGolaWeaponNode W(const TCHAR* Name, EGolaClass C, int32 Tier, float Atk, const TCHAR* Skill, const TCHAR* Mesh, const TCHAR* Lore, TArray<FGolaEvoBranch> Br = {}) { FGolaWeaponNode N; N.Name = Name; N.Cls = C; N.Tier = Tier; N.Base.Attacco = Atk; N.Skill = Skill; N.Mesh = Mesh; N.Lore = Lore; N.Branches = Br; return N; }

const TArray<FGolaWeaponNode>& FGolaWeaponDB::All() {
	static TArray<FGolaWeaponNode> DB;
	if (DB.Num()) return DB;
	using C = EGolaClass;
	// =============== SPADACCINO ===============
	DB.Add(W(TEXT("Spada Corta"), C::Spadaccino, 1, 14, TEXT(""), TEXT("Spada_Corta"), TEXT("Ferro di Soglia. Taglia, e basta."), {
		Br(TEXT("Lama di Brace"), { R(TEXT("Attacco"), 30), R(TEXT("Fuoco"), 25) }, TEXT("Rovente: brucia le Bestie.")),
		Br(TEXT("Filo d'Inverno"), { R(TEXT("Attacco"), 30), R(TEXT("Gelo"), 25) }, TEXT("Gelida: rallenta chi colpisce.")),
		Br(TEXT("Lama del Sale"), { R(TEXT("Attacco"), 28), R(TEXT("NonMorto"), 30) }, TEXT("Sale nero nel ferro: i Non morti non si rialzano.")) }));
	DB.Add(W(TEXT("Lama di Brace"), C::Spadaccino, 2, 34, TEXT("Colpo di brace: il 4° colpo incendia"), TEXT("Spada_Corta"), TEXT("Temprata nel Fuoco Freddo della Caldera."), {
		Br(TEXT("Mannaia del Cacciatore"), { R(TEXT("Attacco"), 70), R(TEXT("Fuoco"), 60), R(TEXT("Bestia"), 60) }, TEXT("Pesante, spezza le corazze.")),
		Br(TEXT("Lingua di Surtr"), { R(TEXT("Attacco"), 80), R(TEXT("Fuoco"), 90), R(TEXT("Vuoto"), 40) }, TEXT("Fiamma nera: danni x Vuoto.")) }));
	DB.Add(W(TEXT("Filo d'Inverno"), C::Spadaccino, 2, 32, TEXT("Ogni parry perfetto congela 2 s"), TEXT("Spada_Corta"), TEXT("Non si scalda mai."), {
		Br(TEXT("Zanna di Yuki"), { R(TEXT("Attacco"), 70), R(TEXT("Gelo"), 90), R(TEXT("Spirito"), 50) }, TEXT("Sottile, attraversa gli Spiriti.")),
		Br(TEXT("Mannaia del Cacciatore"), { R(TEXT("Attacco"), 75), R(TEXT("Gelo"), 50), R(TEXT("Bestia"), 60) }, TEXT("")) }));
	DB.Add(W(TEXT("Lama del Sale"), C::Spadaccino, 2, 30, TEXT("+50% danni ai Non morti"), TEXT("Spada_Corta"), TEXT("Le lapidi elfiche la riconoscono."), {
		Br(TEXT("Spada dei Nomi"), { R(TEXT("Attacco"), 65), R(TEXT("NonMorto"), 80), R(TEXT("Sacro"), 50) }, TEXT("Ogni Non morto ucciso sussurra il proprio nome: +1 Onore ogni 10.")) }));
	DB.Add(W(TEXT("Mannaia del Cacciatore"), C::Spadaccino, 3, 78, TEXT("Colpo pesante: stordisce sempre"), TEXT("Spada_Corta"), TEXT("Brannock ne ha forgiate tre. Due sono nella Gola."), {
		Br(TEXT("Giudizio delle Bestie"), { R(TEXT("Attacco"), 140), R(TEXT("Bestia"), 150), R(TEXT("Fuoco"), 80) }, TEXT("Leggendaria: i predatori fuggono alla sua vista.")) }));
	DB.Add(W(TEXT("Lingua di Surtr"), C::Spadaccino, 3, 90, TEXT("Danni +1% per punto di Vuoto"), TEXT("Spada_Corta"), TEXT("Abbracciare la Gola ha un filo."), {
		Br(TEXT("Lama del Patto"), { R(TEXT("Attacco"), 160), R(TEXT("Vuoto"), 150), R(TEXT("Fuoco"), 120) }, TEXT("Leggendaria: ogni colpo mangia un pezzo di Patto.")) }));
	DB.Add(W(TEXT("Zanna di Yuki"), C::Spadaccino, 3, 76, TEXT("Attraversa gli Spiriti: ignorano le difese"), TEXT("Spada_Corta"), TEXT("")));
	DB.Add(W(TEXT("Spada dei Nomi"), C::Spadaccino, 3, 70, TEXT("Sacro: cura 2 HP a uccisione"), TEXT("Spada_Corta"), TEXT("")));
	DB.Add(W(TEXT("Giudizio delle Bestie"), C::Spadaccino, 4, 150, TEXT("Le Bestie sotto il tuo tier fuggono"), TEXT("Spada_Corta"), TEXT("")));
	DB.Add(W(TEXT("Lama del Patto"), C::Spadaccino, 5, 190, TEXT("Finale: taglia il Patto"), TEXT("Spada_Corta"), TEXT("")));
	// =============== SCUDIERO ===============
	DB.Add(W(TEXT("Mazza di Ferro"), C::Scudiero, 1, 16, TEXT(""), TEXT("Spada_Corta"), TEXT("Pesa. È il punto."), {
		Br(TEXT("Mazza del Giudizio"), { R(TEXT("Attacco"), 32), R(TEXT("Sacro"), 25) }, TEXT("Benedetta dal Concilio.")),
		Br(TEXT("Martello di Vorrmund"), { R(TEXT("Attacco"), 35), R(TEXT("Tuono"), 25) }, TEXT("Nanico: il tuono nelle giunture.")),
		Br(TEXT("Clava d'Osso"), { R(TEXT("Attacco"), 30), R(TEXT("Bestia"), 30) }, TEXT("Femore di Gashadokuro.")) }));
	DB.Add(W(TEXT("Mazza del Giudizio"), C::Scudiero, 2, 36, TEXT("Guardia perfetta: onda sacra"), TEXT("Spada_Corta"), TEXT(""), {
		Br(TEXT("Martello del Concilio"), { R(TEXT("Attacco"), 75), R(TEXT("Sacro"), 90), R(TEXT("NonMorto"), 50) }, TEXT("Ripudio fatto ferro.")) }));
	DB.Add(W(TEXT("Martello di Vorrmund"), C::Scudiero, 2, 40, TEXT("Colpo pesante: fulmine a catena"), TEXT("Spada_Corta"), TEXT(""), {
		Br(TEXT("Maglio della Caldera"), { R(TEXT("Attacco"), 85), R(TEXT("Tuono"), 70), R(TEXT("Gelo"), 60) }, TEXT("")) }));
	DB.Add(W(TEXT("Clava d'Osso"), C::Scudiero, 2, 34, TEXT("+40% ai Non morti e alle Bestie"), TEXT("Spada_Corta"), TEXT(""), {
		Br(TEXT("Maglio della Caldera"), { R(TEXT("Attacco"), 80), R(TEXT("Bestia"), 80), R(TEXT("Gelo"), 40) }, TEXT("")) }));
	DB.Add(W(TEXT("Martello del Concilio"), C::Scudiero, 3, 84, TEXT("Sacro: gli Erranti si fermano"), TEXT("Spada_Corta"), TEXT(""), {
		Br(TEXT("Baluardo del Patto"), { R(TEXT("Attacco"), 170), R(TEXT("Sacro"), 160) }, TEXT("Leggendaria.")) }));
	DB.Add(W(TEXT("Maglio della Caldera"), C::Scudiero, 3, 95, TEXT("Onda di gelo a terra"), TEXT("Spada_Corta"), TEXT(""), {
		Br(TEXT("Baluardo del Patto"), { R(TEXT("Attacco"), 180), R(TEXT("Tuono"), 120), R(TEXT("Gelo"), 120) }, TEXT("")) }));
	DB.Add(W(TEXT("Baluardo del Patto"), C::Scudiero, 5, 200, TEXT("Finale"), TEXT("Spada_Corta"), TEXT("")));
	// =============== ARCIERE ===============
	DB.Add(W(TEXT("Arco Corto"), C::Arciere, 1, 11, TEXT(""), TEXT("Arco"), TEXT("Tasso di Soglia."), {
		Br(TEXT("Arco della Nebbia"), { R(TEXT("Attacco"), 26), R(TEXT("Spirito"), 25) }, TEXT("Frecce che non si vedono arrivare.")),
		Br(TEXT("Arco di Spine"), { R(TEXT("Attacco"), 28), R(TEXT("Bestia"), 25) }, TEXT("Spine del Bosco rovesciato: sanguinano.")),
		Br(TEXT("Arco del Tuono"), { R(TEXT("Attacco"), 26), R(TEXT("Tuono"), 25) }, TEXT("")) }));
	DB.Add(W(TEXT("Arco della Nebbia"), C::Arciere, 2, 28, TEXT("Carica piena: freccia invisibile, x1.5"), TEXT("Arco"), TEXT(""), {
		Br(TEXT("Arco di Nerys"), { R(TEXT("Attacco"), 60), R(TEXT("Spirito"), 80), R(TEXT("Sacro"), 40) }, TEXT("Le fate lo cantano.")) }));
	DB.Add(W(TEXT("Arco di Spine"), C::Arciere, 2, 30, TEXT("Sanguinamento 5 s"), TEXT("Arco"), TEXT(""), {
		Br(TEXT("Arco del Leshy"), { R(TEXT("Attacco"), 65), R(TEXT("Bestia"), 90), R(TEXT("Vuoto"), 30) }, TEXT("")) }));
	DB.Add(W(TEXT("Arco del Tuono"), C::Arciere, 2, 28, TEXT("Freccia a catena"), TEXT("Arco"), TEXT(""), {
		Br(TEXT("Arco del Leshy"), { R(TEXT("Attacco"), 65), R(TEXT("Tuono"), 70), R(TEXT("Bestia"), 50) }, TEXT("")) }));
	DB.Add(W(TEXT("Arco di Nerys"), C::Arciere, 3, 66, TEXT("Frecce che inseguono"), TEXT("Arco"), TEXT(""), { Br(TEXT("Arco del Patto"), { R(TEXT("Attacco"), 150), R(TEXT("Spirito"), 150) }, TEXT("Leggendaria.")) }));
	DB.Add(W(TEXT("Arco del Leshy"), C::Arciere, 3, 72, TEXT("Radici: immobilizza 2 s"), TEXT("Arco"), TEXT(""), { Br(TEXT("Arco del Patto"), { R(TEXT("Attacco"), 150), R(TEXT("Bestia"), 150) }, TEXT("")) }));
	DB.Add(W(TEXT("Arco del Patto"), C::Arciere, 5, 170, TEXT("Finale"), TEXT("Arco"), TEXT("")));
	// =============== PISTOLERO ===============
	DB.Add(W(TEXT("Archibugio Runico"), C::Pistolero, 1, 30, TEXT(""), TEXT("Pistola"), TEXT("Rune naniche incise a mano."), {
		Br(TEXT("Canna del Fulmine"), { R(TEXT("Attacco"), 60), R(TEXT("Tuono"), 25) }, TEXT("")),
		Br(TEXT("Rosa di Fata"), { R(TEXT("Attacco"), 55), R(TEXT("Spirito"), 25), R(TEXT("Sacro"), 15) }, TEXT("")),
		Br(TEXT("Bocca di Brace"), { R(TEXT("Attacco"), 60), R(TEXT("Fuoco"), 25) }, TEXT("")) }));
	DB.Add(W(TEXT("Canna del Fulmine"), C::Pistolero, 2, 70, TEXT("Ultimo colpo: fulmine"), TEXT("Pistola"), TEXT(""), { Br(TEXT("Tuono di Vorrmund"), { R(TEXT("Attacco"), 140), R(TEXT("Tuono"), 90) }, TEXT("")) }));
	DB.Add(W(TEXT("Rosa di Fata"), C::Pistolero, 2, 62, TEXT("I proiettili attraversano gli Spiriti"), TEXT("Pistola"), TEXT(""), { Br(TEXT("Canto di Nerys"), { R(TEXT("Attacco"), 130), R(TEXT("Spirito"), 90), R(TEXT("Sacro"), 60) }, TEXT("")) }));
	DB.Add(W(TEXT("Bocca di Brace"), C::Pistolero, 2, 72, TEXT("Incendia"), TEXT("Pistola"), TEXT(""), { Br(TEXT("Tuono di Vorrmund"), { R(TEXT("Attacco"), 140), R(TEXT("Fuoco"), 80), R(TEXT("Tuono"), 50) }, TEXT("")) }));
	DB.Add(W(TEXT("Tuono di Vorrmund"), C::Pistolero, 3, 150, TEXT("Tamburo +4"), TEXT("Pistola"), TEXT(""), { Br(TEXT("Archibugio del Patto"), { R(TEXT("Attacco"), 300), R(TEXT("Tuono"), 160) }, TEXT("Leggendaria.")) }));
	DB.Add(W(TEXT("Canto di Nerys"), C::Pistolero, 3, 140, TEXT("Proiettili sacri: curano gli alleati"), TEXT("Pistola"), TEXT(""), { Br(TEXT("Archibugio del Patto"), { R(TEXT("Attacco"), 300), R(TEXT("Spirito"), 160) }, TEXT("")) }));
	DB.Add(W(TEXT("Archibugio del Patto"), C::Pistolero, 5, 360, TEXT("Finale"), TEXT("Pistola"), TEXT("")));
	return DB;
}
const FGolaWeaponNode* FGolaWeaponDB::Find(const FString& N) { for (const auto& W : All()) if (W.Name == N) return &W; return nullptr; }
const FGolaWeaponNode* FGolaWeaponDB::Starter(EGolaClass C) { for (const auto& W : All()) if (W.Cls == C && W.Tier == 1) return &W; return nullptr; }
int32 FGolaWeaponDB::BranchProgress(const FGolaWeaponStats& S, const FGolaEvoBranch& B, FString& Missing) {
	int32 Ok = 0; Missing.Empty();
	for (auto& Kv : B.Req) { if (S.Get(Kv.Key) >= Kv.Value) Ok++; else Missing += FString::Printf(TEXT("%s %.0f/%.0f  "), *Kv.Key, S.Get(Kv.Key), Kv.Value); }
	return Ok;
}
FString FGolaWeaponDB::AffinityOf(EGolaFam F) { switch (F) { case EGolaFam::Bestia: return TEXT("Bestia"); case EGolaFam::NonMorto: return TEXT("NonMorto"); case EGolaFam::Spirito: return TEXT("Spirito"); case EGolaFam::Demone: return TEXT("Fuoco"); case EGolaFam::Drago: return TEXT("Tuono"); default: return TEXT("Vuoto"); } }
FString FGolaWeaponDB::GemStat(const FString& M) {
	if (M.Contains(TEXT("Brace")) || M.Contains(TEXT("Cenere"))) return TEXT("Fuoco"); if (M.Contains(TEXT("Brina")) || M.Contains(TEXT("Ghiaccio"))) return TEXT("Gelo"); if (M.Contains(TEXT("Tuono")) || M.Contains(TEXT("Rame"))) return TEXT("Tuono");
	if (M.Contains(TEXT("Sale"))) return TEXT("Sacro"); if (M.Contains(TEXT("Vuoto")) || M.Contains(TEXT("Grigio"))) return TEXT("Vuoto"); if (M.Contains(TEXT("Zanna")) || M.Contains(TEXT("Pelle"))) return TEXT("Bestia"); if (M.Contains(TEXT("Spora")) || M.Contains(TEXT("Lanterna"))) return TEXT("Spirito"); if (M.Contains(TEXT("Osso"))) return TEXT("NonMorto");
	return TEXT("Attacco");
}
