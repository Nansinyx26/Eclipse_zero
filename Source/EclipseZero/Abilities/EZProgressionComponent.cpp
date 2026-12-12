#include "Abilities/EZProgressionComponent.h"

#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatComponent.h"
#include "EclipseZero.h"
#include "Inventory/EZInventoryComponent.h"

void UEZProgressionComponent::AddXP(int32 Amount)
{
	if (Amount <= 0 || Level >= MaxLevel)
	{
		return;
	}
	XP += Amount;
	int32 Gained = 0;
	while (Level < MaxLevel && XP >= XpToNext(Level))
	{
		XP -= XpToNext(Level);
		++Level;
		const int32 Points = PointsAt(Level);
		SkillPoints += Points;
		Gained += Points;
	}
	OnXPGained.Broadcast(Amount, XP);
	if (Gained > 0)
	{
		ApplyLevelStats(true);
		UE_LOG(LogEclipseZero, Log, TEXT("Nível %d (+%d pontos de habilidade)."), Level, Gained);
		OnLevelUp.Broadcast(Level, Gained);
	}
}

void UEZProgressionComponent::SetBaseStats(float InBaseHealth, float InBaseEnergy)
{
	BaseHealth = InBaseHealth;
	BaseEnergy = InBaseEnergy;
}

void UEZProgressionComponent::ApplyLevelStats(bool bRefill, bool bIncludeEquipment)
{
	const int32 Above = Level - 1;
	if (UEZAttributeComponent* Attr = GetOwner()->FindComponentByClass<UEZAttributeComponent>())
	{
		Attr->SetMaxValues(BaseHealth + 8.f * Above, BaseEnergy + 4.f * Above, bRefill);
		Attr->DamageReduction = 0.008f * (SoftLevel(Level) - 1.f);
	}
	if (UEZCombatComponent* Combat = GetOwner()->FindComponentByClass<UEZCombatComponent>())
	{
		Combat->DamageMult = 1.f + 0.04f * Above;
		Combat->PowerMult = 1.f + 0.05f * Above;
	}
	PushUnlocksToCombat();
	if (bIncludeEquipment)
	{
		if (UEZInventoryComponent* Inv = GetOwner()->FindComponentByClass<UEZInventoryComponent>())
		{
			Inv->ApplyEquipmentStats();   // relíquias equipadas somam em cima do nível
		}
	}
}

void UEZProgressionComponent::RestoreState(int32 InLevel, int32 InXP, int32 InSkillPoints, const TMap<FName, int32>& InSkills)
{
	Level = FMath::Clamp(InLevel, 1, MaxLevel);
	XP = FMath::Max(0, InXP);
	SkillPoints = FMath::Max(0, InSkillPoints);
	SkillLevels = InSkills;
	ApplyLevelStats(false);
}

bool UEZProgressionComponent::LearnSkill(FName SkillId, int32 MaxSkillLevel)
{
	int32& Current = SkillLevels.FindOrAdd(SkillId);
	if (SkillPoints <= 0 || Current >= MaxSkillLevel)
	{
		return false;
	}
	++Current;
	--SkillPoints;
	PushUnlocksToCombat();
	return true;
}

void UEZProgressionComponent::PushUnlocksToCombat() const
{
	if (UEZCombatComponent* Combat = GetOwner()->FindComponentByClass<UEZCombatComponent>())
	{
		Combat->Unlocked.Reset();
		for (const TPair<FName, int32>& Skill : SkillLevels)
		{
			if (Skill.Value > 0)
			{
				Combat->Unlocked.Add(Skill.Key);
			}
		}
	}
}
