#include "Inventory/EZInventoryComponent.h"

#include "Abilities/EZProgressionComponent.h"
#include "Characters/EZHeroDefinition.h"
#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatComponent.h"
#include "EclipseZero.h"

UEZInventoryComponent::UEZInventoryComponent()
{
	WeaponTable = TSoftObjectPtr<UDataTable>(FSoftObjectPath(TEXT("/Game/EclipseZero/Data/Items/DT_Weapons.DT_Weapons")));
}

bool UEZInventoryComponent::GetWeaponDef(FName WeaponId, FEZWeaponDef& OutDef) const
{
	const UDataTable* Table = WeaponTable.LoadSynchronous();
	const FEZWeaponDef* Row = Table ? Table->FindRow<FEZWeaponDef>(WeaponId, TEXT("EZInventory"), false) : nullptr;
	if (Row)
	{
		OutDef = *Row;
	}
	return Row != nullptr;
}

void UEZInventoryComponent::InitForHero(UEZHeroDefinition* Hero)
{
	if (!Hero)
	{
		return;
	}
	HeroId = Hero->HeroId;
	OwnedWeapons.Reset();
	EquippedWeapon = NAME_None;
	for (const FName& Id : Hero->WeaponIds)
	{
		AddWeapon(Id);
	}
	for (const FName& Id : OwnedWeapons)
	{
		FEZWeaponDef Def;
		if (GetWeaponDef(Id, Def) && !Def.bGadget)
		{
			EquipWeapon(Id);
			break;
		}
	}
	OnInventoryChanged.Broadcast();
}

bool UEZInventoryComponent::AddWeapon(FName WeaponId)
{
	FEZWeaponDef Def;
	if (!GetWeaponDef(WeaponId, Def) || OwnedWeapons.Contains(WeaponId))
	{
		return false;
	}
	OwnedWeapons.Add(WeaponId);
	OnInventoryChanged.Broadcast();
	return true;
}

bool UEZInventoryComponent::EquipWeapon(FName WeaponId)
{
	FEZWeaponDef Def;
	if (!OwnedWeapons.Contains(WeaponId) || !GetWeaponDef(WeaponId, Def) || Def.bGadget)
	{
		return false;
	}
	if (Def.Owner != HeroId && Def.Owner != TEXT("all"))
	{
		return false;   // arma de outro herói
	}
	EquippedWeapon = WeaponId;
	if (UEZCombatComponent* Combat = GetOwner()->FindComponentByClass<UEZCombatComponent>())
	{
		Combat->CombatStyle = Def.CombatStyle.IsNone() ? HeroId : Def.CombatStyle;
	}
	UE_LOG(LogEclipseZero, Log, TEXT("Arma equipada: %s."), *Def.DisplayName.ToString());
	OnInventoryChanged.Broadcast();
	return true;
}

void UEZInventoryComponent::AddSouls(int32 Amount)
{
	// No original as "almas" dos inimigos e as "células" dos baús são o mesmo banco (stats.soulsBank),
	// mostrado como CÉLULAS na HUD: tudo vai para Cells.
	AddCells(Amount);
}

void UEZInventoryComponent::AddRelic(FEZRelic Relic)
{
	if (Relics.Num() >= MaxItems)
	{
		AddCells(EZRelics::SellValue(Relic));   // mochila cheia: vende na hora
		return;
	}
	Relic.Uid = NextRelicUid++;
	Relics.Add(Relic);
	OnInventoryChanged.Broadcast();
}

bool UEZInventoryComponent::SellRelic(int32 Uid)
{
	const int32 Index = Relics.IndexOfByPredicate([Uid](const FEZRelic& R) { return R.Uid == Uid; });
	if (Index == INDEX_NONE)
	{
		return false;
	}
	AddCells(EZRelics::SellValue(Relics[Index]));
	EquippedRelics.Remove(Uid);
	Relics.RemoveAt(Index);
	ApplyEquipmentStats();
	OnInventoryChanged.Broadcast();
	return true;
}

bool UEZInventoryComponent::EquipRelic(int32 Uid)
{
	const FEZRelic* Relic = Relics.FindByPredicate([Uid](const FEZRelic& R) { return R.Uid == Uid; });
	const UEZProgressionComponent* Prog = GetOwner()->FindComponentByClass<UEZProgressionComponent>();
	if (!Relic || EquippedRelics.Contains(Uid) || EquippedRelics.Num() >= RelicSlots
		|| (Prog && Prog->Level < EZRelics::RequiredLevel(*Relic)))
	{
		return false;
	}
	EquippedRelics.Add(Uid);
	ApplyEquipmentStats();
	OnInventoryChanged.Broadcast();
	return true;
}

bool UEZInventoryComponent::UnequipRelic(int32 Uid)
{
	const bool bRemoved = EquippedRelics.Remove(Uid) > 0;
	if (bRemoved)
	{
		ApplyEquipmentStats();
		OnInventoryChanged.Broadcast();
	}
	return bRemoved;
}

TArray<FEZRelic> UEZInventoryComponent::GetMerchantStock(FName Region, int32 HubLevel) const
{
	TArray<FEZRelic> Stock = EZRelics::MerchantStock(Region, WorldDay, HubLevel);
	for (int32 I = 0; I < Stock.Num(); ++I)
	{
		Stock[I].Uid = MerchantBought.Contains(FName(*FString::Printf(TEXT("%s_%d_%d"), *Region.ToString(), WorldDay, I))) ? -1 : I;
	}
	return Stock;
}

bool UEZInventoryComponent::BuyMerchantRelic(FName Region, int32 HubLevel, int32 StockIndex)
{
	const FName Key(*FString::Printf(TEXT("%s_%d_%d"), *Region.ToString(), WorldDay, StockIndex));
	const TArray<FEZRelic> Stock = EZRelics::MerchantStock(Region, WorldDay, HubLevel);
	if (!Stock.IsValidIndex(StockIndex) || MerchantBought.Contains(Key) || Relics.Num() >= MaxItems
		|| !SpendCells(EZRelics::Value(Stock[StockIndex])))
	{
		return false;
	}
	MerchantBought.Add(Key);
	AddRelic(Stock[StockIndex]);
	return true;
}

bool UEZInventoryComponent::BuyCapsule(int32 Price)
{
	if (Capsules >= MaxCapsules || !SpendCells(Price))
	{
		return false;
	}
	++Capsules;
	OnInventoryChanged.Broadcast();
	return true;
}

bool UEZInventoryComponent::UseCapsule()
{
	UEZAttributeComponent* Attr = GetOwner()->FindComponentByClass<UEZAttributeComponent>();
	if (Capsules <= 0 || !Attr || Attr->IsDead() || Attr->Health >= Attr->MaxHealth)
	{
		return false;
	}
	--Capsules;
	Attr->Heal(Attr->MaxHealth * 0.4f);
	OnInventoryChanged.Broadcast();
	return true;
}

float UEZInventoryComponent::GetEquippedStat(FName Stat) const
{
	float Total = 0.f;
	for (const FEZRelic& R : Relics)
	{
		if (EquippedRelics.Contains(R.Uid))
		{
			if (const float* V = R.Stats.Find(Stat))
			{
				Total += *V * (1.f + R.Upgrade * 0.1f);
			}
		}
	}
	return Total;
}

void UEZInventoryComponent::ApplyEquipmentStats()
{
	// Os ganhos de nível são a base; as relíquias somam em cima (Player.recalc do original)
	if (UEZProgressionComponent* Prog = GetOwner()->FindComponentByClass<UEZProgressionComponent>())
	{
		Prog->ApplyLevelStats(false, false);
	}
	if (UEZAttributeComponent* Attr = GetOwner()->FindComponentByClass<UEZAttributeComponent>())
	{
		Attr->SetMaxValues(Attr->MaxHealth + GetEquippedStat(TEXT("vida")), Attr->MaxEnergy + GetEquippedStat(TEXT("energia")), false);
		Attr->DamageReduction += GetEquippedStat(TEXT("defesa"));
	}
	if (UEZCombatComponent* Combat = GetOwner()->FindComponentByClass<UEZCombatComponent>())
	{
		Combat->DamageMult += GetEquippedStat(TEXT("dano"));
		Combat->CritChance += GetEquippedStat(TEXT("critico"));
	}
}

void UEZInventoryComponent::AddCells(int32 Amount)
{
	Cells = FMath::Max(0, Cells + Amount);
	OnInventoryChanged.Broadcast();
}

bool UEZInventoryComponent::SpendCells(int32 Amount)
{
	if (Amount < 0 || Cells < Amount)
	{
		return false;
	}
	Cells -= Amount;
	OnInventoryChanged.Broadcast();
	return true;
}

void UEZInventoryComponent::AddItem(FName ItemId, int32 Count)
{
	int32& Current = Items.FindOrAdd(ItemId);
	Current = FMath::Max(0, Current + Count);
	OnInventoryChanged.Broadcast();
}

void UEZInventoryComponent::RestoreState(int32 InSouls, const TMap<FName, int32>& InItems, const TArray<FName>& InWeapons, FName InEquipped)
{
	Souls = FMath::Max(0, InSouls);
	Items = InItems;
	for (const FName& Id : InWeapons)
	{
		AddWeapon(Id);
	}
	if (!InEquipped.IsNone())
	{
		EquipWeapon(InEquipped);
	}
	OnInventoryChanged.Broadcast();
}
