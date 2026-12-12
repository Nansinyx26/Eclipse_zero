// Eclipse Zero · Efeitos rápidos dos poderes do Kael, cada um com forma própria (pedido: "evitar que todas as
// habilidades sejam variações de explosões vermelhas"):
//   Circle  círculo de runas no chão que acende durante a carga (Explosão Arcana) e some
//   Shock   anel que se expande rente ao chão (a onda de choque da Explosão)
//   Implode distorção esférica que encolhe no lugar de onde o Kael some (Avanço Dimensional)
//   Explode distorção que se abre onde ele reaparece / onde a onda bate numa parede
// Materiais: M_EZ_PortalRunas e M_EZ_AnelLuz (portais) e M_EZ_EsferaArcana (Tools/Poderes); luz que acompanha.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZArcaneFx.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;

UENUM(BlueprintType)
enum class EEZArcaneFxKind : uint8
{
	Circle, Shock, Implode, Explode
};

UCLASS()
class ECLIPSEZERO_API AEZArcaneFx : public AActor
{
	GENERATED_BODY()

public:
	AEZArcaneFx();

	virtual void Tick(float DeltaSeconds) override;

	/** Raio em cm; Duration em s (Circle: Charge = tempo da carga antes do pulso). */
	void Init(EEZArcaneFxKind InKind, float InRadius, float InDuration, const FLinearColor& InColor, float InCharge = 0.f);

	static AEZArcaneFx* Spawn(UWorld* World, const FVector& Where, EEZArcaneFxKind Kind, float Radius, float Duration,
		const FLinearColor& Color, float Charge = 0.f);

private:
	void Apply(float K);

	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Light;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Dyn;

	EEZArcaneFxKind Kind = EEZArcaneFxKind::Shock;
	FLinearColor Color = FLinearColor::Red;
	float Radius = 300.f;
	float Duration = 0.5f;
	float Charge = 0.f;
	float Age = 0.f;
};
