// Eclipse Zero · Nível, experiência e pontos de habilidade (PROG de js/progression.js):
//   XP para sair do nível L = round(45 × L^1,5 + 55); pontos ao alcançar L = 2 a cada 5 níveis, senão 1;
//   por nível acima do 1: +8 vida, +4 energia, +4% dano, +5% poder (defesa e mobilidade rendem 1/4 depois do 39).

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EZProgressionComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FEZOnLevelUp, int32, NewLevel, int32, PointsGained);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FEZOnXPGained, int32, Amount, int32, TotalXP);

UCLASS(ClassGroup = (EclipseZero), meta = (BlueprintSpawnableComponent))
class ECLIPSEZERO_API UEZProgressionComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	static constexpr int32 MaxLevel = 100;

	UFUNCTION(BlueprintPure, Category = "EZ|Progression")
	static int32 XpToNext(int32 Level) { return FMath::RoundToInt(45.0 * FMath::Pow(static_cast<double>(Level), 1.5) + 55.0); }

	UFUNCTION(BlueprintPure, Category = "EZ|Progression")
	static int32 PointsAt(int32 Level) { return Level % 5 == 0 ? 2 : 1; }

	/** Nível "suave" para defesa e mobilidade (PROG.nivelSuave). */
	static float SoftLevel(int32 Level) { return Level <= 39 ? Level : 39.f + (Level - 39) * 0.25f; }

	UFUNCTION(BlueprintCallable, Category = "EZ|Progression")
	void AddXP(int32 Amount);

	/** Base (nível 1) da ficha do herói: os ganhos por nível somam em cima. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Progression")
	void SetBaseStats(float InBaseHealth, float InBaseEnergy);

	/** Recalcula vida/energia máximas e multiplicadores do combate a partir do nível. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Progression")
	void ApplyLevelStats(bool bRefill, bool bIncludeEquipment = true);

	/** Restaura do salvamento. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Progression")
	void RestoreState(int32 InLevel, int32 InXP, int32 InSkillPoints, const TMap<FName, int32>& InSkills);

	UFUNCTION(BlueprintCallable, Category = "EZ|Progression")
	bool LearnSkill(FName SkillId, int32 MaxSkillLevel = 3);

	UFUNCTION(BlueprintPure, Category = "EZ|Progression")
	float GetXPFraction() const { return Level >= MaxLevel ? 1.f : static_cast<float>(XP) / XpToNext(Level); }

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Progression") int32 Level = 1;
	/** Experiência dentro do nível atual. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Progression") int32 XP = 0;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Progression") int32 SkillPoints = 0;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Progression") TMap<FName, int32> SkillLevels;

	UPROPERTY(BlueprintAssignable, Category = "EZ|Progression") FEZOnLevelUp OnLevelUp;
	UPROPERTY(BlueprintAssignable, Category = "EZ|Progression") FEZOnXPGained OnXPGained;

private:
	void PushUnlocksToCombat() const;

	float BaseHealth = 100.f;
	float BaseEnergy = 100.f;
};
