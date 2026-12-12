// Eclipse Zero · Relógio do mundo (WorldTime de js/mundo/tempo.js): a hora vai de 0 a 24 e um dia inteiro dura
// DaySeconds segundos reais (original: 10 min, configurável). Começa às 9 h. Ao virar o dia, o mercador renova o
// estoque (WorldDay do inventário). O sol (primeira luz direcional móvel do mundo) acompanha a hora.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EZWorldClock.generated.h"

class ADirectionalLight;

UCLASS()
class ECLIPSEZERO_API UEZWorldClockSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UEZWorldClockSubsystem, STATGROUP_Tickables); }

	UFUNCTION(BlueprintCallable, Category = "EZ|Time")
	void SetHour(float NewHour);

	UFUNCTION(BlueprintPure, Category = "EZ|Time")
	float GetHour() const { return Hour; }

	/** Segundos de jogo desde o início (ritmo das conversas entre moradores). */
	UFUNCTION(BlueprintPure, Category = "EZ|Time")
	float GetElapsed() const { return Elapsed; }

	/** MADRUGADA, AMANHECER, DIA, ENTARDECER, NOITE (WorldTime.fase). */
	UFUNCTION(BlueprintPure, Category = "EZ|Time")
	FText GetPhaseText() const;

	/** "09:30 · DIA" */
	UFUNCTION(BlueprintPure, Category = "EZ|Time")
	FText GetClockText() const;

	/** Duração do dia em segundos reais (WORLD_TEMPO.dia_seg = 600). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Time") float DaySeconds = 600.f;

	/** Multiplicador do relógio (testes). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Time") float TimeScale = 1.f;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	void UpdateSun();

	float Hour = 9.f;
	float Elapsed = 0.f;
	float SunTimer = 0.f;
	bool bSunSearched = false;
	float SunYaw = 0.f;
	TWeakObjectPtr<ADirectionalLight> Sun;
};
