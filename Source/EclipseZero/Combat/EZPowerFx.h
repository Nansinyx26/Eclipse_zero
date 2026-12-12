// Eclipse Zero · Efeitos em FASES dos poderes do Kael (refinamento AAA, 2026-11-29; magia AZUL).
// Um ator acompanha o herói da preparação ao pós-efeito, em camadas:
//   energia atraída (Niagara NS_EZ_Poder_Fluxo com velocidade negativa) na lâmina ou no corpo,
//   fita de luz presa à ponta da espada (NS_EZ_Poder_Fita),
//   círculo de runas no chão (M_EZ_PortalRunas) que acende na carga e pulsa no lançamento,
//   cristais orbitando (SM_PortalCristal) que surgem na carga e são lançados para fora,
//   luz azul que cresce e volta ao normal (intensidade baixa: o efeito não pode estourar em branco),
//   partículas que ficam pairando e sobem devagar no pós-efeito (NS_EZ_Poder_Fluxo para cima).
// O dono (UEZAbilityComponent ou UEZTravelSubsystem) chama SetPhase a cada quadro e Finish no fim.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZPowerFx.generated.h"

class ACharacter;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UNiagaraComponent;
class UPointLightComponent;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class EEZCastPhase : uint8
{
	None,
	Prep,
	Charge,
	Release,
	After
};

/** Aparência das camadas de um poder. */
USTRUCT(BlueprintType)
struct FEZPowerFxStyle
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor Color = FLinearColor(0.25f, 0.6f, 1.f);
	/** Raio do círculo de runas no chão (cm); 0 = sem círculo. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float RuneRadius = 0.f;
	/** Cristais que orbitam o Kael na carga (0 = nenhum) e o raio da órbita. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 OrbitCrystals = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float OrbitRadius = 120.f;
	/** Energia atraída: raio de onde as partículas partem e quantas por pulso de 0,06 s no máximo da carga. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float GatherRadius = 140.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 GatherCount = 6;
	/** A energia converge para a lâmina (true) ou para o peito (false). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bGatherOnSword = true;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bSwordRibbon = true;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float LightCandelas = 10.f;
	/** Partículas pairando no pós-efeito (por pulso). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 LingerCount = 4;
};

UCLASS()
class ECLIPSEZERO_API AEZPowerFx : public AActor
{
	GENERATED_BODY()

public:
	AEZPowerFx();

	/** Cria preso ao herói (nos pés) com o estilo; AfterTime = duração do pós-efeito. */
	static AEZPowerFx* SpawnFor(ACharacter* Hero, const FEZPowerFxStyle& Style, float AfterTime);

	/** Fase atual e o quanto dela já passou (0–1). */
	void SetPhase(EEZCastPhase Phase, float Alpha);

	/** Fim: no cancelamento some em 0,3 s; senão solta do herói e dissipa durante o pós-efeito. */
	void Finish(bool bCancelled);

	/** Sistema Niagara solto (estouro, cristais, fluxo) com a cor e os parâmetros comuns. */
	static UNiagaraComponent* SpawnNiagara(UObject* Ctx, const TCHAR* SystemPath, const FVector& Where, const FRotator& Rot,
		const FLinearColor& Color, int32 Count, float Speed, float Radius);

	static const TCHAR* EstouroPath;
	static const TCHAR* FluxoPath;
	static const TCHAR* FitaPath;
	static const TCHAR* CristaisPath;

	virtual void Tick(float DeltaSeconds) override;

private:
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Runes;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Crystals;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Light;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> RunesMid;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> CrystalMid;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> Gather;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> Ribbon;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> Linger;

	void Init(ACharacter* Hero, const FEZPowerFxStyle& InStyle, float InAfterTime);
	void UpdateCrystals(float Spread, float Scale);

	FEZPowerFxStyle Style;
	EEZCastPhase Phase = EEZCastPhase::None;
	float PhaseAlpha = 0.f;
	float AfterTime = 1.f;
	float FadeTime = -1.f;      // >= 0: dissipando
	float FadeDuration = 1.f;
	float Spin = 0.f;
	float CrystalSpread = 0.f;  // 0 = em órbita; > 0 = lançados para fora
	float RuneLevel = 0.f;
	float LightLevel = 0.f;
};
