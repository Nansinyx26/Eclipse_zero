// Eclipse Zero · Inventário e equipamento do herói.
// Armas de WEAPON_DEFS (js/data/weapons.js → DT_Weapons): cada herói tem as dele (owner) e as de todos ('all').
// Equipar troca o estilo de combate quando a arma pede (pistola do Orion → combos orion_pistol, como
// Player.combatStyle do original). Almas (souls de ENEMY_TYPES) vêm dos inimigos derrotados.
// Armaduras, relíquias, consumíveis e fabricação entram na Fase 12 em cima deste componente.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/DataTable.h"
#include "Inventory/EZRelics.h"
#include "EZInventoryComponent.generated.h"

class UEZHeroDefinition;
class UStaticMesh;

/** Uma arma de WEAPON_DEFS. Comprimento e empunhadura de tools/importar_arma.py (ARMAS). */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZWeaponDef : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText DisplayName;
	/** Herói dono (kael, lyra...) ou all. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Owner;
	/** sword, bow, axe, hammer, staff, drone, blades, pistol, grenade, armor. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Kind;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, meta = (MultiLine = true)) FText Description;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Damage = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Range = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Speed = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Crit = 0.f;
	/** Equipamento levado junto (granada): não entra na troca de arma. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bGadget = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bImplemented = true;
	/** Estilo de combate ao equipar (vazio = o do herói). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName CombatStyle;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UStaticMesh> Mesh;
	/** Comprimento real (cm) e posição da mão ao longo dele (0 = base, 1 = ponta). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float LengthCm = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float GripFraction = 0.f;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FEZOnInventoryChanged);

UCLASS(ClassGroup = (EclipseZero), meta = (BlueprintSpawnableComponent))
class ECLIPSEZERO_API UEZInventoryComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEZInventoryComponent();

	/** Começa com as armas da ficha do herói e equipa a primeira que não é acessório. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	void InitForHero(UEZHeroDefinition* Hero);

	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	bool EquipWeapon(FName WeaponId);

	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	void AddSouls(int32 Amount);

	/** Células: a moeda dos mercadores e dos baús do original ("se tiver células"). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	void AddCells(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	bool SpendCells(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	void AddItem(FName ItemId, int32 Count = 1);

	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	bool AddWeapon(FName WeaponId);

	UFUNCTION(BlueprintPure, Category = "EZ|Inventory")
	bool GetWeaponDef(FName WeaponId, FEZWeaponDef& OutDef) const;

	// ---- Relíquias, cápsulas e mercador (WorldInv do original) -----------------------------------
	static constexpr int32 MaxItems = 24;      // MAX
	static constexpr int32 RelicSlots = 3;     // SLOTS
	static constexpr int32 MaxCapsules = 5;    // CAPS

	/** Guarda na mochila; cheia: vende na hora (como ganhar() do original). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Relics") void AddRelic(FEZRelic Relic);
	UFUNCTION(BlueprintCallable, Category = "EZ|Relics") bool SellRelic(int32 Uid);
	UFUNCTION(BlueprintCallable, Category = "EZ|Relics") bool EquipRelic(int32 Uid);
	UFUNCTION(BlueprintCallable, Category = "EZ|Relics") bool UnequipRelic(int32 Uid);
	/** Estoque do mercador da região no dia (sem os já comprados). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Relics") TArray<FEZRelic> GetMerchantStock(FName Region, int32 HubLevel) const;
	UFUNCTION(BlueprintCallable, Category = "EZ|Relics") bool BuyMerchantRelic(FName Region, int32 HubLevel, int32 StockIndex);
	UFUNCTION(BlueprintCallable, Category = "EZ|Relics") bool BuyCapsule(int32 Price);
	/** Cápsula de reparo: cura 40% da vida (tecla 5 no original). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Relics") bool UseCapsule();
	/** Soma dos atributos das relíquias equipadas (dano, vida, energia, critico, veloc, defesa, recarga). */
	UFUNCTION(BlueprintPure, Category = "EZ|Relics") float GetEquippedStat(FName Stat) const;
	/** Aplica as relíquias equipadas no combate e nos atributos (depois dos ganhos de nível). */
	void ApplyEquipmentStats();

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Relics") TArray<FEZRelic> Relics;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Relics") TArray<int32> EquippedRelics;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Relics") int32 Capsules = 1;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Relics") int32 NextRelicUid = 1;
	/** Dia do mundo (js/mundo/tempo.js; o relógio do mundo entra com o sistema de tempo). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Relics") int32 WorldDay = 1;
	/** Itens do estoque já comprados: "<regiao>_<dia>_<índice>". */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Relics") TArray<FName> MerchantBought;

	/** Restaura do salvamento (mantém a arma equipada se ainda for válida). */
	void RestoreState(int32 InSouls, const TMap<FName, int32>& InItems, const TArray<FName>& InWeapons, FName InEquipped);

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Inventory") int32 Souls = 0;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Inventory") int32 Cells = 0;
	/** Baús já abertos por este personagem (ChestId). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Inventory") TArray<FName> OpenedChests;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Inventory") TMap<FName, int32> Items;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Inventory") TArray<FName> OwnedWeapons;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Inventory") FName EquippedWeapon;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Inventory")
	TSoftObjectPtr<UDataTable> WeaponTable;

	UPROPERTY(BlueprintAssignable, Category = "EZ|Inventory")
	FEZOnInventoryChanged OnInventoryChanged;

private:
	FName HeroId;
};
