// Eclipse Zero · Quem reage a golpes (heróis e inimigos): atordoamento, empurrão, elevação.

#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "EZHittable.generated.h"

USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZHitReaction
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) TObjectPtr<AActor> Instigator = nullptr;
	UPROPERTY(BlueprintReadOnly) float Damage = 0.f;
	UPROPERTY(BlueprintReadOnly) bool bCritical = false;
	UPROPERTY(BlueprintReadOnly) bool bHeavy = false;
	/** Direção horizontal do empurrão (normalizada). */
	UPROPERTY(BlueprintReadOnly) FVector KnockDirection = FVector::ForwardVector;
	UPROPERTY(BlueprintReadOnly) float Knockback = 0.f;
	UPROPERTY(BlueprintReadOnly) float Launch = 0.f;
	UPROPERTY(BlueprintReadOnly) float Stun = 0.f;
};

UINTERFACE(MinimalAPI, BlueprintType)
class UEZHittable : public UInterface
{
	GENERATED_BODY()
};

class ECLIPSEZERO_API IEZHittable
{
	GENERATED_BODY()

public:
	/** Chamado depois que o dano foi aplicado (Damage > 0). */
	UFUNCTION(BlueprintNativeEvent, Category = "EZ|Combat")
	void ReceiveCombatHit(const FEZHitReaction& Reaction);
};
