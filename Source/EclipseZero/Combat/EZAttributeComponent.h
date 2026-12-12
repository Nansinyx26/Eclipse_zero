// Eclipse Zero · Vida, energia, invencibilidade e morte (heróis e inimigos).

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Combat/EZCombatTypes.h"
#include "EZAttributeComponent.generated.h"

class UEZAttributeComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_FourParams(FEZOnDamaged, UEZAttributeComponent*, Attributes, float, Damage, bool, bCritical, AActor*, Instigator);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FEZOnDeath, UEZAttributeComponent*, Attributes, AActor*, Killer);

UCLASS(ClassGroup = (EclipseZero), meta = (BlueprintSpawnableComponent))
class ECLIPSEZERO_API UEZAttributeComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEZAttributeComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Aplica dano (já com crítico e multiplicadores). Retorna o dano aplicado (0 se invencível ou morto). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Attributes")
	float ApplyDamage(float Amount, AActor* Instigator, bool bCritical);

	UFUNCTION(BlueprintCallable, Category = "EZ|Attributes")
	void Heal(float Amount);

	UFUNCTION(BlueprintCallable, Category = "EZ|Attributes")
	bool SpendEnergy(float Amount);

	UFUNCTION(BlueprintCallable, Category = "EZ|Attributes")
	void AddEnergy(float Amount);

	UFUNCTION(BlueprintCallable, Category = "EZ|Attributes")
	void SetInvulnerableFor(float Seconds);

	UFUNCTION(BlueprintPure, Category = "EZ|Attributes")
	bool IsInvulnerable() const;

	UFUNCTION(BlueprintPure, Category = "EZ|Attributes")
	bool IsDead() const { return bDead; }

	/** Define os máximos; bRefill enche vida e energia. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Attributes")
	void SetMaxValues(float NewMaxHealth, float NewMaxEnergy, bool bRefill);

	/** Revive com a vida indicada (fração do máximo). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Attributes")
	void Revive(float HealthFraction = 1.f);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Attributes")
	EEZTeam Team = EEZTeam::Enemies;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Attributes")
	float MaxHealth = 100.f;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadWrite, Category = "EZ|Attributes")
	float Health = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Attributes")
	float MaxEnergy = 100.f;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadWrite, Category = "EZ|Attributes")
	float Energy = 100.f;

	/** Recuperação de energia por segundo (BASE_STATS.regen = 2,5 no original). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Attributes")
	float EnergyRegen = 2.5f;

	/** Fração do dano ignorada (defesa/armadura). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Attributes")
	float DamageReduction = 0.f;

	UPROPERTY(BlueprintAssignable, Category = "EZ|Attributes")
	FEZOnDamaged OnDamaged;

	UPROPERTY(BlueprintAssignable, Category = "EZ|Attributes")
	FEZOnDeath OnDeath;

private:
	bool bDead = false;
	double InvulnerableUntil = 0.0;
};
