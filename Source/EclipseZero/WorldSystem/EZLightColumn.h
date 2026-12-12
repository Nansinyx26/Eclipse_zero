// Eclipse Zero · Coluna de luz do Retorno à Aurora (js/mundo/cidade.js desenhar: coluna que SOBE na canalização, com
// anéis e brilho dourado, e DESCE na chegada à praça). Cilindro e anéis com materiais aditivos (Tools/Portais) e uma
// luz. SetProgress(0–1) durante a canalização; PlayArrival(s) anima sozinha a descida e se destrói.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZLightColumn.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;

UCLASS()
class ECLIPSEZERO_API AEZLightColumn : public AActor
{
	GENERATED_BODY()

public:
	AEZLightColumn();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Canalização: 0 = começo, 1 = clarão. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	void SetProgress(float K);

	/** Chegada: a coluna desce em Seconds e o ator some. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	void PlayArrival(float Seconds = 1.1f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Travel") FLinearColor Color = FLinearColor(0.3f, 0.65f, 1.f);   // azul: identidade mágica do Kael (2026-11-29)

private:
	void Apply(float K);

	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Column;
	UPROPERTY(VisibleAnywhere) TArray<TObjectPtr<UStaticMeshComponent>> Rings;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Light;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Dynamics;
	float ArrivalTotal = -1.f;
	float ArrivalTime = 0.f;
	float Spin = 0.f;
};
