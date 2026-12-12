// Eclipse Zero · Relíquias (js/mundo/inventario.js do original): 7 bases, 6 raridades, atributos, valor e o gerador
// com a mesma semente do original (mulberry32), para o estoque do mercador sair igual ao do jogo web.

#pragma once

#include "CoreMinimal.h"
#include "EZRelics.generated.h"

USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZRelic
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) int32 Uid = 0;
	/** nucleo, placa, bateria, lente, servo, escudo, chip. */
	UPROPERTY(BlueprintReadOnly) FName Base;
	/** 0 Comum · 1 Incomum · 2 Rara · 3 Épica · 4 Lendária · 5 Mítica. */
	UPROPERTY(BlueprintReadOnly) int32 Rarity = 0;
	UPROPERTY(BlueprintReadOnly) int32 Level = 1;
	UPROPERTY(BlueprintReadOnly) FName Region;
	/** Aprimoramento do ferreiro (+1 a +5). */
	UPROPERTY(BlueprintReadOnly) int32 Upgrade = 0;
	/** dano, vida, energia, critico, veloc, defesa, recarga → valor (frações nos atributos em %). */
	UPROPERTY(BlueprintReadOnly) TMap<FName, float> Stats;
};

namespace EZRelics
{
	struct FBase { const TCHAR* Id; const TCHAR* Name; const TCHAR* Main; };
	struct FRarity { const TCHAR* Name; float K; float Weight; float Price; };
	struct FAttr { const TCHAR* Id; const TCHAR* Name; float Base; bool bPct; };

	/** WORLD_RELIQUIAS, WORLD_RARIDADES, WORLD_ATRIB e WORLD_SUFIXO do original. */
	const TArray<FBase>& Bases();
	const TArray<FRarity>& Rarities();
	const TArray<FAttr>& Attrs();
	FString RegionSuffix(FName Region);

	/** Gerador do original (mulberry32): mesma sequência para a mesma semente. */
	struct FMulberry32
	{
		uint32 Seed;
		explicit FMulberry32(uint32 InSeed) : Seed(InSeed) {}
		double Next();
	};

	int32 RollRarity(int32 Min, float Luck, FMulberry32& Rng);
	FEZRelic Generate(int32 Level, FName Region, int32 MinRarity, float Luck, FMulberry32& Rng);

	/** Valor de compra: round((12 + nível × 3) × preço da raridade × (1 + aprimoramento × 0,25)). Venda = 40%. */
	int32 Value(const FEZRelic& Relic);
	int32 SellValue(const FEZRelic& Relic);
	/** Nível do herói exigido: nível da relíquia − 4 (mínimo 1). */
	int32 RequiredLevel(const FEZRelic& Relic);
	FText DisplayName(const FEZRelic& Relic);
	FText StatsText(const FEZRelic& Relic);

	/** Estoque do mercador da região no dia (4 relíquias: níveis do hub + 1..4; a 4ª é Rara ou melhor). */
	TArray<FEZRelic> MerchantStock(FName Region, int32 Day, int32 HubLevel);
}
