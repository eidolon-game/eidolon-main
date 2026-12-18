#pragma once
#include "CoreMinimal.h"
#include "GolaTypes.h"
#include "GolaSkills.generated.h"

// ============================================================================
//  ALBERI DELLE ABILITÀ PERSONALI — come Cyberpunk 2077 (2.0), ma fantasy
//  - 5 ATTRIBUTI da 0 a 20: Forza, Riflessi, Tempra, Arcano, Sangue freddo. Si alzano coi PUNTI ATTRIBUTO (ad ogni livello).
//  - Ogni attributo ha il suo ALBERO; i perk stanno in 4 FASCE che si aprono con l'attributo a 4, 9, 15 e 20.
//  - I perk sono collegati: per prendere un perk serve il suo "genitore" (la linea nell'albero). In cima, a 20, il perk leggendario.
//  - Si comprano con PUNTI ABILITÀ (1 per livello, +1 ogni promozione di gilda). Tutti gli alberi sono aperti a tutti.
// ============================================================================

UENUM(BlueprintType)
enum class EGolaTree : uint8 { Corpo, Riflessi, Volonta, Lama, Baluardo, Arco, Polvere };   // Corpo = FORZA, Riflessi = RIFLESSI, Lama = TEMPRA, Volonta = ARCANO, Baluardo = SANGUE FREDDO (Arco e Polvere non si usano più)

USTRUCT(BlueprintType)
struct FGolaPerk {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Id;
	UPROPERTY(BlueprintReadOnly) EGolaTree Tree = EGolaTree::Corpo;
	UPROPERTY(BlueprintReadOnly) int32 Tier = 1;           // 1..4 (fasce a 4, 9, 15, 20)
	UPROPERTY(BlueprintReadOnly) FString Name;
	UPROPERTY(BlueprintReadOnly) FString Desc;
	UPROPERTY(BlueprintReadOnly) int32 Cost = 1;
	UPROPERTY(BlueprintReadOnly) FString Req;              // perk genitore (vuoto = nessuno)
};

struct FGolaSkillDB {
	static const TArray<FGolaPerk>& All();
	static const FGolaPerk* Find(const FString& Id);
	static FString TreeName(EGolaTree T);
	static FString TreeAttr(EGolaTree T);                  // attributo interno (Vita/Stamina/Forza/Destrezza/Spirito) che apre le fasce
	static FString AttrNome(EGolaTree T);                  // il nome che vede il giocatore (Forza, Riflessi, Tempra, Arcano, Sangue freddo)
	static FString AttrEffetto(EGolaTree T);               // cosa dà ogni punto dell'attributo
	static FLinearColor TreeColore(EGolaTree T);
	static int32 TierReq(int32 Tier) { return Tier <= 1 ? 4 : Tier == 2 ? 9 : Tier == 3 ? 15 : 20; }
	static constexpr int32 MaxAttr = 20;
	static EGolaTree TreeByIdx(int32 I) { static const EGolaTree L[5] = { EGolaTree::Corpo, EGolaTree::Riflessi, EGolaTree::Lama, EGolaTree::Volonta, EGolaTree::Baluardo }; return L[((I % 5) + 5) % 5]; }
	static EGolaTree ClassTree(EGolaClass C);
	static bool IsShared(EGolaTree T) { return true; }
};
