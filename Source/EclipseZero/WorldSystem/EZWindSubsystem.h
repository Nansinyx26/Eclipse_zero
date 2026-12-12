#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EZWindSubsystem.generated.h"

/**
 * Vento do jogo. Calcula o vento base (direção, velocidade, intensidade) com rajadas suaves e envia ao plugin
 * Dynamic Wind (balanço das árvores com esqueleto) e à cvar/parâmetro global que os materiais podem ler.
 * O clima (T-070) só precisa chamar SetBaseWind / SetGusts. Comando de teste: ez.Vento <intensidade> [velocidade]
 * [direção° (yaw)] [rajadas 0–1].
 */
UCLASS()
class ECLIPSEZERO_API UEZWindSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UEZWindSubsystem, STATGROUP_Tickables); }
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

	/** Vento base. Intensidade: 0 = calmaria, 1 = brisa normal, 3+ = tempestade. Velocidade: rapidez do balanço. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Vento")
	void SetBaseWind(float Intensity, float Speed, float DirectionYaw, float BlendSeconds = 4.f);

	/** Rajadas: força (0–1 do vento base a mais) e período médio (s). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Vento")
	void SetGusts(float Strength, float PeriodSeconds = 6.f);

	UFUNCTION(BlueprintPure, Category = "EZ|Vento")
	float GetCurrentIntensity() const { return CurrentIntensity; }

	UFUNCTION(BlueprintPure, Category = "EZ|Vento")
	FVector GetWindDirection() const;

private:
	void PushToDynamicWind();

	float TargetIntensity = 1.f;
	float StartIntensity = 1.f;
	float BaseIntensity = 1.f;
	float BlendTime = 0.f;
	float BlendDuration = 0.f;
	float Speed = 15.f;
	float DirectionYaw = 35.f;
	float GustStrength = 0.35f;
	float GustPeriod = 6.f;
	float Clock = 0.f;
	float PushTimer = 0.f;
	float CurrentIntensity = 1.f;
};
