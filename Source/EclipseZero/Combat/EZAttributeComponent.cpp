#include "Combat/EZAttributeComponent.h"

#include "Engine/World.h"

UEZAttributeComponent::UEZAttributeComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UEZAttributeComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!bDead && Energy < MaxEnergy && EnergyRegen > 0.f)
	{
		Energy = FMath::Min(MaxEnergy, Energy + EnergyRegen * DeltaTime);
	}
}

float UEZAttributeComponent::ApplyDamage(float Amount, AActor* Instigator, bool bCritical)
{
	if (bDead || Amount <= 0.f || IsInvulnerable())
	{
		return 0.f;
	}
	const float Applied = Amount * (1.f - FMath::Clamp(DamageReduction, 0.f, 0.9f));
	Health = FMath::Max(0.f, Health - Applied);
	OnDamaged.Broadcast(this, Applied, bCritical, Instigator);
	if (Health <= 0.f)
	{
		bDead = true;
		OnDeath.Broadcast(this, Instigator);
	}
	return Applied;
}

void UEZAttributeComponent::Heal(float Amount)
{
	if (!bDead && Amount > 0.f)
	{
		Health = FMath::Min(MaxHealth, Health + Amount);
	}
}

bool UEZAttributeComponent::SpendEnergy(float Amount)
{
	if (bDead || Energy < Amount)
	{
		return false;
	}
	Energy -= Amount;
	return true;
}

void UEZAttributeComponent::AddEnergy(float Amount)
{
	Energy = FMath::Clamp(Energy + Amount, 0.f, MaxEnergy);
}

void UEZAttributeComponent::SetInvulnerableFor(float Seconds)
{
	if (const UWorld* World = GetWorld())
	{
		InvulnerableUntil = FMath::Max(InvulnerableUntil, World->GetTimeSeconds() + Seconds);
	}
}

bool UEZAttributeComponent::IsInvulnerable() const
{
	const UWorld* World = GetWorld();
	return World && World->GetTimeSeconds() < InvulnerableUntil;
}

void UEZAttributeComponent::SetMaxValues(float NewMaxHealth, float NewMaxEnergy, bool bRefill)
{
	MaxHealth = FMath::Max(1.f, NewMaxHealth);
	MaxEnergy = FMath::Max(0.f, NewMaxEnergy);
	Health = bRefill ? MaxHealth : FMath::Min(Health, MaxHealth);
	Energy = bRefill ? MaxEnergy : FMath::Min(Energy, MaxEnergy);
}

void UEZAttributeComponent::Revive(float HealthFraction)
{
	bDead = false;
	Health = FMath::Max(1.f, MaxHealth * FMath::Clamp(HealthFraction, 0.f, 1.f));
}
