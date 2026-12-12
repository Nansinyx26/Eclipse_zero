// Eclipse Zero · Diretor de combate (AIDirector de js/enemies.js): limita quantos inimigos atacam ao
// mesmo tempo ("fichas") e distribui os ângulos de cerco em volta do herói.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EZCombatDirector.generated.h"

UCLASS()
class ECLIPSEZERO_API UEZCombatDirector : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Fichas simultâneas: 2 + nível da área / 2 (como no original). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Combat")
	void ResetForLevel(int32 AreaLevel) { MaxTokens = 2 + AreaLevel / 2; Tokens.Reset(); }

	bool RequestToken(AActor* Enemy);
	void ReleaseToken(AActor* Enemy);
	bool HasToken(const AActor* Enemy) const;

	/** Ângulo de cerco (rad) do inimigo: os que cercam o herói ficam igualmente espaçados. */
	float GetSlotAngle(const AActor* Enemy, const AActor* Hero);

	void RegisterEncircler(AActor* Enemy) { Encirclers.AddUnique(Enemy); }
	void UnregisterEncircler(AActor* Enemy) { Encirclers.Remove(Enemy); ReleaseToken(Enemy); }

private:
	int32 MaxTokens = 2;
	TSet<TWeakObjectPtr<AActor>> Tokens;
	TArray<TWeakObjectPtr<AActor>> Encirclers;
};
