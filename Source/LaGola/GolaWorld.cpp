#include "GolaWorld.h"

// ============================================================================
//  DECISIONI CHE CAMBIANO IL MONDO — ogni scelta è irreversibile e muove città, NPC, onore e asse Gola.
// ============================================================================
const TArray<FGolaDecisions::FDef>& FGolaDecisions::All() {
	static const TArray<FDef> D = {
		{ TEXT("argano"),    TEXT("Il Concilio vuole chiudere l'Argano di notte."),         TEXT("Sostieni la chiusura (ripudio)"),          TEXT("Sabota la serratura (abbraccio)") },
		{ TEXT("erranti"),   TEXT("Gli Erranti in piazza: Dorn vuole bruciarli."),          TEXT("Lascia che li brucino"),                   TEXT("Portali fuori dalle mura, vivi") },
		{ TEXT("sale"),      TEXT("Sela ha il sale nero: può riscrivere i nomi sulle lapidi elfiche, ma il Concilio lo vieta."), TEXT("Consegna il sale al tempio"), TEXT("Aiuta Sela, di notte") },
		{ TEXT("tam"),       TEXT("Tam vuole scendere da solo nella Gola."),                 TEXT("Legalo alla stalla e avvisa Sela"),        TEXT("Scendi con lui, insegnagli") },
		{ TEXT("irma"),      TEXT("Hai trovato ciò che resta del marito di Irma, al piano 7."), TEXT("Dille la verità"),                    TEXT("Dille che è vivo, più in basso") },
		{ TEXT("gilda"),     TEXT("Orwen ti offre il rango in cambio di un silenzio: un Discensore è morto per colpa sua."), TEXT("Rifiuta e denuncia"), TEXT("Accetta il rango") },
		{ TEXT("tempio"),    TEXT("Padre Aldo vuole benedire la tua arma: perderà il Vuoto ma anche i Doni."), TEXT("Fatti benedire (ripudio)"), TEXT("Rifiuta (abbraccio)") },
		{ TEXT("dorn"),      TEXT("Dorn accetta una mazzetta per chiudere un occhio sui tuoi crimini."), TEXT("Paga"),                     TEXT("Denuncialo alla Gilda") },
		{ TEXT("bocca"),     TEXT("Al piano 91 La Bocca ti offre di passare senza chiave: devi lasciarle un ricordo."), TEXT("Lascia il ricordo (abbraccio)"), TEXT("Trova la chiave (ripudio)") },
		{ TEXT("patto"),     TEXT("Il fondo. Il Patto è davanti a te: il furto che tiene in vita gli umani e spegne le fate."), TEXT("Rinnova il Patto: l'umanità vive, le fate si estinguono in un secolo"), TEXT("Distruggi il Patto: il mondo guarisce, gli umani (e tu) muoiono"), TEXT("Diventa il Patto: fine delle guerre, inizio di una tirannia che sei tu") },
	};
	return D;
}

static void NpcEvent(TArray<FGolaNpcState>& N, const FString& Id, const FString& Kind, float Val, const FString& Detail, const FGolaWorldView& W) { for (auto& X : N) if (X.Id == Id) FGolaNpcBrain::Event(X, Kind, Val, Detail, W); }
static void AllEvent(TArray<FGolaNpcState>& N, const FString& Kind, float Val, const FString& Detail, const FGolaWorldView& W) { for (auto& X : N) FGolaNpcBrain::Event(X, Kind, Val, Detail, W); }

void FGolaDecisions::Apply(const FString& Id, const FString& C, FGolaWorldState& W, TArray<FGolaNpcState>& Npcs, TSet<FString>& Flags, FString& Out) {
	if (W.Decisions.Contains(Id)) { Out = TEXT("Hai già deciso. Il mondo non torna indietro."); return; }
	W.Decisions.Add(Id, C); Flags.Add(TEXT("dec_") + Id + TEXT("_") + C);
	FGolaWorldView V; V.Day = W.Day; V.Hour = W.Hour; V.Flags = Flags; V.Onore = W.Onore; V.AsseGola = W.AsseGola;
	const bool bA = (C == "A");
	if (Id == "argano") {
		if (bA) { W.AsseGola -= 25; W.Onore += 10; W.CityGrigiore = FMath::Max(0.f, W.CityGrigiore - 0.15f); AllEvent(Npcs, "ripudiato_gola", 1, TEXT("ha fatto chiudere l'Argano di notte"), V); Out = TEXT("L'Argano si chiude al tramonto. La città dorme meglio. I Discensori ti odiano: niente discese notturne, e l'Argano costa 1 materiale a corsa."); Flags.Add("argano_chiuso"); }
		else { W.AsseGola += 25; W.Onore -= 15; AllEvent(Npcs, "abbracciato_gola", 1, TEXT("ha sabotato la serratura dell'Argano"), V); NpcEvent(Npcs, "orwen", "aiuto", 1, TEXT("l'Argano resta aperto"), V); NpcEvent(Npcs, "padre_aldo", "danno", 1, TEXT("ha sabotato la serratura"), V); Out = TEXT("La serratura è rotta per sempre. Di notte salgono cose dall'Argano: +1 Errante in città ogni settimana."); Flags.Add("argano_rotto"); }
	} else if (Id == "erranti") {
		if (bA) { W.Onore -= 10; W.CityGrigiore = FMath::Max(0.f, W.CityGrigiore - 0.2f); W.ErrantiInCitta = 0; NpcEvent(Npcs, "vedova_irma", "lutto", 1, TEXT("hanno bruciato gli Erranti"), V); NpcEvent(Npcs, "dorn", "aiuto", 1, TEXT("ha lasciato bruciare gli Erranti"), V); NpcEvent(Npcs, "sela", "danno_amico", 1, TEXT("ha lasciato bruciare gli Erranti"), V); NpcEvent(Npcs, "maud", "crimine_visto", 1, TEXT("il rogo"), V); Out = TEXT("Il rogo brucia tutta la notte. La piazza è pulita. Irma ha riconosciuto una voce nel fuoco."); }
		else { W.Onore += 15; W.AsseGola += 10; NpcEvent(Npcs, "dorn", "danno", 1, TEXT("ha portato via gli Erranti"), V); NpcEvent(Npcs, "sela", "aiuto", 1, TEXT("ha salvato gli Erranti"), V); NpcEvent(Npcs, "tam", "aiuto", 1, TEXT("ha salvato gli Erranti"), V); NpcEvent(Npcs, "maud", "aiuto", 1, TEXT("pietà per gli Erranti"), V); Out = TEXT("Li porti oltre le mura. Vagano verso l'Argano. Uno di loro ti segue a distanza, ogni giorno."); Flags.Add("errante_seguace"); }
	} else if (Id == "sale") {
		if (bA) { W.Onore += 5; W.AsseGola -= 10; NpcEvent(Npcs, "sela", "danno", 1, TEXT("ha consegnato il sale al tempio"), V); NpcEvent(Npcs, "tam", "danno_parente", 1, TEXT("ha tradito Sela"), V); NpcEvent(Npcs, "padre_aldo", "aiuto", 1, TEXT("ha consegnato il sale"), V); NpcEvent(Npcs, "vedova_irma", "aiuto_amico", 1, TEXT("obbedisce al Concilio"), V); Out = TEXT("Il sale brucia sull'altare. Sela lascia il quartiere degli esuli per tre giorni."); }
		else { W.Onore += 10; W.AsseGola += 5; NpcEvent(Npcs, "sela", "quest_finita", 1, TEXT("ha riscritto i nomi"), V); NpcEvent(Npcs, "tam", "aiuto_parente", 1, TEXT("ha aiutato Sela"), V); NpcEvent(Npcs, "ghorza", "aiuto_amico", 1, TEXT("ha aiutato Sela"), V); NpcEvent(Npcs, "padre_aldo", "crimine_visto", 1, TEXT("profanazione del cimitero"), V); FGolaCrime Cr; Cr.Kind = TEXT("profanazione"); Cr.Severity = 1; Cr.Day = W.Day; Cr.bWitnessed = false; W.Crimes.Add(Cr); Out = TEXT("All'alba le lapidi elfiche hanno di nuovo i nomi. Il Concilio apre un'inchiesta."); }
	} else if (Id == "tam") {
		if (bA) { W.Onore += 5; NpcEvent(Npcs, "sela", "aiuto_parente", 1, TEXT("ha fermato Tam"), V); NpcEvent(Npcs, "tam", "danno", 0.5f, TEXT("l'ha legato"), V); Out = TEXT("Tam ti odia per una settimana. Sela ti deve la vita del fratello."); }
		else { W.AsseGola += 10; NpcEvent(Npcs, "tam", "quest_finita", 1, TEXT("l'ha portato giù"), V); if (FMath::FRand() < 0.35f) { NpcEvent(Npcs, "sela", "lutto", 1, TEXT("Tam non è tornato"), V); for (auto& X : Npcs) if (X.Id == "tam") { X.bAlive = false; } Out = TEXT("Al piano 2 Tam corre avanti. Non lo ritrovi. Sela non ti parlerà più."); Flags.Add("tam_morto"); } else { NpcEvent(Npcs, "sela", "aiuto_parente", 0.6f, TEXT("ha portato Tam giù e su, vivo"), V); Out = TEXT("Tam torna con una zanna di ratto e gli occhi grandi. Sela non sa se abbracciarti o colpirti."); } }
	} else if (Id == "irma") {
		if (bA) { W.Onore += 10; NpcEvent(Npcs, "vedova_irma", "lutto", 1, TEXT("verità sul marito"), V); NpcEvent(Npcs, "vedova_irma", "aiuto", 0.5f, TEXT("le ha detto la verità"), V); NpcEvent(Npcs, "maud", "aiuto_parente", 1, TEXT("verità a sua madre"), V); Out = TEXT("Irma smette di aspettare all'Argano. Dopo un mese, per la prima volta, esce in piazza."); }
		else { W.Onore -= 10; NpcEvent(Npcs, "vedova_irma", "aiuto", 1, TEXT("una bugia dolce"), V); NpcEvent(Npcs, "maud", "danno_parente", 0.5f, TEXT("ha mentito a sua madre"), V); Out = TEXT("Irma sorride. Tornerà all'Argano ogni giorno, finché non morirà. Maud lo sa."); }
	} else if (Id == "gilda") {
		if (bA) { W.Onore += 20; NpcEvent(Npcs, "orwen", "danno", 1, TEXT("l'ha denunciata"), V); NpcEvent(Npcs, "nerys", "danno_amico", 1, TEXT("ha denunciato Orwen"), V); NpcEvent(Npcs, "padre_aldo", "aiuto", 1, TEXT("ha denunciato la Gilda"), V); NpcEvent(Npcs, "dorn", "aiuto", 1, TEXT("onesto"), V); Out = TEXT("Orwen resta Maestra, ma la Gilda ti paga la metà. Dorn ti rispetta."); Flags.Add("gilda_meta"); }
		else { W.Onore -= 20; NpcEvent(Npcs, "orwen", "aiuto", 1, TEXT("ha accettato il patto"), V); Out = TEXT("Rango in più. Un nome in meno nel registro. Lo porti addosso."); Flags.Add("gilda_rango_bonus"); }
	} else if (Id == "tempio") {
		if (bA) { W.AsseGola -= 30; W.Onore += 10; AllEvent(Npcs, "ripudiato_gola", 1, TEXT("si è fatto benedire"), V); Out = TEXT("L'arma è fredda e pulita. I Doni del Grigiore tacciono finché la porti. Il Vuoto sale la metà."); Flags.Add("arma_benedetta"); }
		else { W.AsseGola += 15; NpcEvent(Npcs, "padre_aldo", "danno", 0.5f, TEXT("ha rifiutato la benedizione"), V); NpcEvent(Npcs, "orwen", "aiuto", 0.5f, TEXT("non si è fatto addomesticare"), V); Out = TEXT("Aldo chiude il libro. «Allora sei già suo.»"); }
	} else if (Id == "dorn") {
		if (bA) { W.Onore -= 10; W.Wanted = 0; W.Taglia = 0; NpcEvent(Npcs, "dorn", "regalo", 1, TEXT("mazzetta"), V); FGolaCrime Cr; Cr.Kind = TEXT("corruzione"); Cr.Severity = 1; Cr.Day = W.Day; Cr.bWitnessed = false; W.Crimes.Add(Cr); Out = TEXT("La taglia sparisce. Dorn ora sa che paghi."); }
		else { W.Onore += 15; NpcEvent(Npcs, "dorn", "danno", 1, TEXT("l'ha denunciato"), V); NpcEvent(Npcs, "orwen", "aiuto", 1, TEXT("ha denunciato Dorn"), V); NpcEvent(Npcs, "ghorza", "aiuto", 1, TEXT("ha denunciato Dorn"), V); NpcEvent(Npcs, "oste", "danno_amico", 1, TEXT("ha denunciato Dorn"), V); Out = TEXT("Dorn resta capitano, ma la Gilda lo tiene d'occhio. Le guardie ti fermano più spesso."); Flags.Add("dorn_nemico"); }
	} else if (Id == "bocca") {
		if (bA) { W.AsseGola += 30; AllEvent(Npcs, "abbracciato_gola", 1, TEXT("ha dato un ricordo alla Bocca"), V); Out = TEXT("Dimentichi il nome di qualcuno a Soglia. Per sempre. La Bocca ti lascia passare senza chiave fino al fondo."); Flags.Add("bocca_patto"); }
		else { W.AsseGola -= 10; W.Onore += 5; Out = TEXT("Cerchi la chiave. La Bocca ride, ma aspetta."); }
	} else if (Id == "patto") {
		Flags.Add(TEXT("finale_") + C);
		if (bA) { W.Onore += 20; W.AsseGola -= 50; Out = TEXT("FINALE — IL RINNOVO. Risali con le mani sporche di luce. Soglia festeggia; nel quartiere degli esuli Nerys non c'è più. Le fate hanno cent'anni. Tu ne hai meno: il Grigiore non si ferma."); }
		else if (C == "B") { W.Onore += 40; W.AsseGola -= 100; for (auto& X : Npcs) FGolaNpcBrain::Event(X, "lutto", 1, TEXT("il Patto è spezzato"), V); Out = TEXT("FINALE — LA ROTTURA. Il Patto si sbriciola. Le lapidi elfiche fioriscono. A Soglia le campane suonano da sole mentre gli umani, uno a uno, si siedono e non si rialzano. Anche tu. Il mondo respira."); }
		else { W.AsseGola += 100; W.Onore -= 60; Out = TEXT("FINALE — IL NUOVO PATTO. Assorbi il Cuore. Le guerre finiscono perché nessuno osa più. Soglia ti chiama con un nome che non è il tuo. Ogni NPC ti teme. Ogni NPC ti obbedisce. Nessuno ti ama."); }
	}
	W.Onore = FMath::Clamp(W.Onore, -100.f, 100.f); W.AsseGola = FMath::Clamp(W.AsseGola, -100.f, 100.f);
	W.Rumors.Add(TPair<FString, float>(TEXT("dec_") + Id, (float)W.Day));
}
