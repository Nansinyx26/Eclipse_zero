// Eclipse Zero · Portal de viagem rápida entre cidades seguras (o 'portal' das zonas do original, js/world.js:
// placa roxa no centro da zona, ativada ao entrar, [E] "Viajar" abre o mapa de viagem). Aqui é uma estrutura
// monumental: arco do original (arco_braseiros nas cidades medievais, arco_neon na Metrópole), superfície dimensional,
// anel de runas no chão, cristais e luz. Estados: inativo (ainda não ativado: runas fracas), ativo (energia circulando)
// e viagem (pulso forte). Ativado ao chegar perto pela primeira vez. Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WorldSystem/EZInteractable.h"
#include "EZPortal.generated.h"

class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;

UCLASS()
class ECLIPSEZERO_API AEZPortal : public AActor, public IEZInteractable
{
	GENERATED_BODY()

public:
	AEZPortal();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void Interact_Implementation(APawn* InstigatorPawn) override;
	virtual FText GetInteractPrompt_Implementation() const override;

	/** Id da zona do original (aurora, velmora_clareira, metro_centro...). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Portal") FName ZoneId;
	/** Nome mostrado (o da zona no original). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Portal") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Portal") FText RegionName;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Portal") int32 ZoneLevel = 1;
	/** Cidade principal (Aurora): sempre é destino, mesmo antes de ativada; visual especial. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Portal") bool bMainCity = false;
	/** Distância (cm) que ativa o portal na primeira visita. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Portal") float ActivationRadius = 900.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Portal") FLinearColor EnergyColor = FLinearColor(0.2f, 0.55f, 1.f);
	/** Luz no máximo (candelas). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Portal") float LightCandelas = 60.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Portal") TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Portal") TObjectPtr<UStaticMeshComponent> Arch;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Portal") TObjectPtr<UStaticMeshComponent> Surface;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Portal") TObjectPtr<UStaticMeshComponent> RuneRing;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Portal") TObjectPtr<UInstancedStaticMeshComponent> Crystals;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Portal") TObjectPtr<UInstancedStaticMeshComponent> Motes;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Portal") TObjectPtr<UPointLightComponent> Light;
	/** Onde o herói chega (na frente do arco, olhando para fora). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Portal") TObjectPtr<USceneComponent> Arrival;

	UFUNCTION(BlueprintPure, Category = "EZ|Portal")
	bool IsActivated() const;

	UFUNCTION(BlueprintPure, Category = "EZ|Portal")
	FTransform GetArrivalTransform() const;

	/** Pulso de energia (ativação, partida, chegada). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Portal")
	void PlayBurst(float Strength = 1.f);

	/** 0 = inativo, 1 = ativo (suavizado); para testes. */
	UFUNCTION(BlueprintPure, Category = "EZ|Portal")
	float GetActivationLevel() const { return Activation; }

private:
	void SetMaterialParams();

	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Dynamics;
	float Activation = 0.f;
	float Burst = 0.f;
	float CheckTimer = 0.f;
};
