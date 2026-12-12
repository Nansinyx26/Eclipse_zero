// Eclipse Zero · Funções de combate compartilhadas: formas de acerto (Hitbox.test de js/combat.js),
// busca de alvos hostis e aplicação de um golpe (dano + reação).

#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Combat/EZCombatTypes.h"
#include "EZCombatStatics.generated.h"

class UEZAttributeComponent;

UCLASS()
class ECLIPSEZERO_API UEZCombatStatics : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Testa um alvo (centro + raio) contra uma forma, no plano XY. Mesma regra do jogo web. */
	static bool TestShape(EEZHitShape Shape, float Range, float ArcHalfAngle, float Radius, float Offset, float Length, float Width,
		const FVector& Origin, const FVector& Direction2D, const FVector& TargetLocation, float TargetRadius);

	static bool TestAttackShape(const FEZAttackDef& Def, const FVector& Origin, const FVector& Direction2D, const AActor* Target);

	/** Alcance máximo da forma (para a busca de candidatos). */
	static float ShapeReach(const FEZAttackDef& Def);

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	static UEZAttributeComponent* GetAttributes(const AActor* Actor);

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	static bool AreHostile(const AActor* A, const AActor* B);

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	static float GetActorRadius(const AActor* Actor);

	/** Atores vivos hostis a Source dentro do raio (cm), com tolerância vertical. */
	static void FindHostilesInRadius(const AActor* Source, float Radius, TArray<AActor*>& OutActors);

	/** Aplica dano e reação. Retorna o resultado (Damage = 0 se o alvo estava invencível). */
	static FEZHitResult ApplyHit(AActor* Attacker, AActor* Target, float Damage, bool bCritical, const FVector& KnockDirection,
		float Knockback, float Launch, float Stun, bool bHeavy, FName AttackId);
};
