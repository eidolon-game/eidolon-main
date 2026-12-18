// ASSET REALISTICI (12 nov): quando il codice chiede un pezzo del vecchio kit (/Game/LaGola/Env/SM_<nome>), se esiste un modello
// fotografico Poly Haven (CC0) equivalente in /Game/LaGola/PH/<id>/<id>_2k si usa quello. Se non c'è (non ancora importato) resta il vecchio.
// Si usa con: UStaticMesh* GolaEnvMesh(const FString& Nome);   (dichiarazione locale nei .cpp, nessun .h da cambiare)
#include "CoreMinimal.h"
#include "Engine/StaticMesh.h"
#include "UObject/UObjectGlobals.h"
#include "Misc/PackageName.h"

// Un riferimento debole permette di liberare i modelli tra due piani.
// I pacchetti assenti vengono cercati una sola volta nella sessione.
UStaticMesh* GolaNuovoModello(const TCHAR* Gruppo, const TCHAR* Nome)
{
	if (!Gruppo || !*Gruppo || !Nome || !*Nome) return nullptr;
	const FString Pacchetto = FCString::Strcmp(Gruppo, TEXT("Oggetti")) == 0
		? FString::Printf(TEXT("/Game/Eidolon/Oggetti/%s/SM_%s"), Nome, Nome)
		: FString::Printf(TEXT("/Game/Eidolon/%s/SM_%s"), Gruppo, Nome);
	static TMap<FString, TWeakObjectPtr<UStaticMesh>> Caricati;
	static TSet<FString> Assenti;
	if (const auto* Gia = Caricati.Find(Pacchetto))
		if (UStaticMesh* Attivo = Gia->Get()) return Attivo;
	if (Assenti.Contains(Pacchetto)) return nullptr;
	if (!FPackageName::DoesPackageExist(Pacchetto)) {
		Assenti.Add(Pacchetto);
		return nullptr;
	}
	const FString Via = Pacchetto + TEXT(".SM_") + Nome;
	UStaticMesh* Modello = LoadObject<UStaticMesh>(nullptr, *Via, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (Modello) Caricati.Add(Pacchetto, Modello);
	else UE_LOG(LogTemp, Warning, TEXT("[ARTE] Impossibile caricare %s"), *Via);
	return Modello;
}

static UStaticMesh* GolaPH(const TCHAR* Id)
{
	static TMap<FString, UStaticMesh*> Cache;
	if (UStaticMesh** F = Cache.Find(Id)) return *F;
	// l'import Interchange mette le mesh in PH/<id>/<id>_2k/StaticMeshes/: <id>_2k se il modello è in un pezzo solo, <id>_2k_Unito se unito dopo
	UStaticMesh* M = nullptr;
	if (Id[0] == TEXT('/')) { M = LoadObject<UStaticMesh>(nullptr, Id, nullptr, LOAD_NoWarn | LOAD_Quiet); if (M) M->AddToRoot(); Cache.Add(Id, M); return M; }   /* (13 nov) percorso completo: pezzi dei pacchetti Fab */
	for (const TCHAR* Suf : { TEXT("_2k"), TEXT("_2k_Unito"), TEXT(""), TEXT("_a"), TEXT("_a_LOD0") }) {   /* (14 nov) piante a varianti: la prima */
		const FString Nm = FString(Id) + Suf;
		M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/PH/%s/%s_2k/StaticMeshes/%s.%s"), Id, Id, *Nm, *Nm), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (M) break; }
	if (M) M->AddToRoot();   // come le altre risorse del progetto: mai liberate dal GC mentre la scena le usa
	Cache.Add(Id, M); return M;
}

// i pezzi del kit che hanno un sostituto fotografico (con alternative: si prende il primo importato)
static const TMap<FString, TArray<const TCHAR*>>& GolaSostituti()
{
	static const TMap<FString, TArray<const TCHAR*>> S = {
		{ TEXT("Gend_Barrel"),          { TEXT("Barrel_01"), TEXT("barrel_03"), TEXT("wine_barrel_01") } },
		{ TEXT("Gend_Crate_Wooden"),    { TEXT("wooden_crate_01"), TEXT("old_military_crate") } },
		{ TEXT("Cassa_Piccola"),        { TEXT("wooden_crate_02"), TEXT("old_military_crate") } },
		{ TEXT("Gend_Table_Large"),     { TEXT("WoodenTable_02"), TEXT("WoodenTable_01") } },
		{ TEXT("Gend_Stool"),           { TEXT("wooden_stool_01"), TEXT("folding_wooden_stool") } },
		{ TEXT("Gend_Chest_Wood"),      { TEXT("treasure_chest") } },
		{ TEXT("Gend_Bucket_Wooden_1"), { TEXT("wooden_bucket_01") } },
		{ TEXT("Sale_Pilastro"),        { TEXT("/Game/MedievalDungeon/Meshes/Architecture/Crypt/SM_Crypt_Pillar.SM_Crypt_Pillar") } },
		{ TEXT("Sale_Lapide"),          { TEXT("/Game/MedievalDungeon/Meshes/Props/SM_Stone_Coffin.SM_Stone_Coffin") } },
		{ TEXT("Pietra_Statua_1"),      { TEXT("/Game/MedievalDungeon/Meshes/Props/SM_Statue_Hooded.SM_Statue_Hooded") } },
		{ TEXT("Pietra_Statua_2"),      { TEXT("/Game/MedievalDungeon/Meshes/Props/SM_Gargoyle_Statue_On_Stand.SM_Gargoyle_Statue_On_Stand") } },
		{ TEXT("Pietra_Statua_3"),      { TEXT("/Game/MedievalDungeon/Meshes/Props/SM_Statue_Hooded_Metal.SM_Statue_Hooded_Metal") } },
		{ TEXT("Stalattiti_Ghiaccio"),  { TEXT("/Game/SoulCave/Environment/Meshes/Merged/SM_MergedMesh_Cave_Rocks_Stalactite_01_7.SM_MergedMesh_Cave_Rocks_Stalactite_01_7") } },
		{ TEXT("Mare_Scoglio"),         { TEXT("/Game/SoulCave/Environment/Meshes/Merged/SM_RiverRocksBIG.SM_RiverRocksBIG"), TEXT("/Game/SoulCave/Environment/Meshes/Merged/SM_RiverRocksBIG3.SM_RiverRocksBIG3") } },
		{ TEXT("Sole_Obelisco"),        { TEXT("/Game/SoulCave/Environment/Meshes/Building/SM_Cave_Rock_Pillar01REDO.SM_Cave_Rock_Pillar01REDO") } },
		{ TEXT("Brace_Roccia_Lava"),    { TEXT("/Game/BillemotdonggulLavaTubePack/Mesh/SM_Rockfall03A.SM_Rockfall03A") } },
		{ TEXT("Falo_Bivacco"),         { TEXT("/Game/MedievalDungeon/Meshes/Architecture/Dungeon/SM_Fire_Pit.SM_Fire_Pit") } },   /* (13 nov) il falò di Blender era cubi bianchi e assi piatte */
	};
	return S;
}

UStaticMesh* GolaEnvMesh(const FString& Nome)
{
	static TSet<FString> Assenti;
	if (Assenti.Contains(Nome)) return nullptr;
	if (const TArray<const TCHAR*>* Alt = GolaSostituti().Find(Nome))
		for (const TCHAR* Id : *Alt) if (UStaticMesh* M = GolaPH(Id)) return M;
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Env/SM_%s.SM_%s"), *Nome, *Nome), nullptr, LOAD_NoWarn | LOAD_Quiet)) return M;
	/* (18 dic) unione Eidolon: se il pezzo della Gola manca, il modello provvisorio del GPT di Simone (/Game/Eidolon/Modelli, Eidolon/Strumenti/importa_modelli_gpt.py) */
	static const TMap<FString, const TCHAR*> EidRiserva = {
		{ TEXT("Falo_Bivacco"),  TEXT("SM_Abyss001_CheckpointBrazier") },
		{ TEXT("Braciere"),      TEXT("SM_Abyss001_CheckpointBrazier") },
		{ TEXT("Cancello_Boss"), TEXT("SM_Abyss001_CombatGate") },
		{ TEXT("Ossario"),       TEXT("SM_valdris_funerary_urn") },
		{ TEXT("Gend_Table_Large"), TEXT("SM_Guild_RegistrationDesk") },
	};
	if (const TCHAR* const* EidN = EidRiserva.Find(Nome)) {
		/* gli FBX dei props stanno in <nome>/<nome>; i GLB uniti in <nome senza SM_>/SM_<nome> */
		const FString EidAsset(*EidN);
		const bool bEidProp = EidAsset.StartsWith(TEXT("SM_Abyss")) || EidAsset.StartsWith(TEXT("SM_Guild")) || EidAsset.StartsWith(TEXT("SM_Veyr"));
		const FString EidCartella = bEidProp ? EidAsset : EidAsset.RightChop(3);
		if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Eidolon/Modelli/%s/%s.%s"), *EidCartella, *EidN, *EidN), nullptr, LOAD_NoWarn | LOAD_Quiet)) return M;
	}
	Assenti.Add(Nome);
	return nullptr;
}

// un modello Poly Haven qualsiasi per nome (per l'arredo nuovo); nullptr se non importato
UStaticMesh* GolaMeshPH(const FString& Id) { return GolaPH(*Id); }

// (14 nov) tutte le varianti di una pianta Poly Haven (<id>_a, _b, ... oppure <id>_a_LOD0 ...); se non ne ha, il modello unico
void GolaMeshPHVarianti(const FString& Id, TArray<UStaticMesh*>& Out)
{
	for (TCHAR L = TEXT('a'); L <= TEXT('h'); L++) for (const TCHAR* Suf : { TEXT(""), TEXT("_LOD0") }) {
		const FString Nm = FString::Printf(TEXT("%s_%c%s"), *Id, L, Suf);
		if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/PH/%s/%s_2k/StaticMeshes/%s.%s"), *Id, *Id, *Nm, *Nm), nullptr, LOAD_NoWarn | LOAD_Quiet)) { M->AddToRoot(); Out.Add(M); break; } }
	if (Out.Num() == 0) if (UStaticMesh* M = GolaPH(*Id)) Out.Add(M);
}
