// Eclipse Zero · Raio visível da tempestade elétrica (DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md, F2).
// Canal principal em zigue-zague (passeio aleatório que volta ao ponto de impacto) com 2–4 galhos, feito de cilindros
// do engine com o material M_EZ_Raio (unlit, emissivo). Tremula em 2–3 pulsos (como o raio real, que re-descarrega
// pelo mesmo canal) e some em ~0,6 s. Luz pontual curta no impacto quando o raio cai perto. Criado e destruído pelo
// UEZWeatherSubsystem; não é colocado no mapa. O efeito Niagara de spline do projeto foi testado e descartado para o
// céu: em escala de quilômetros as faíscas laterais viram riscos atravessando o céu (Docs/Evidencias/Clima_Mundo).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZLightningBolt.generated.h"

class UMaterialInstanceDynamic;
class UPointLightComponent;
class UStaticMesh;

UCLASS(NotPlaceable, Transient)
class ECLIPSEZERO_API AEZLightningBolt : public AActor
{
	GENERATED_BODY()

public:
	AEZLightningBolt();
	virtual void Tick(float DeltaSeconds) override;

	/** Monta o raio de Top (nuvem) até Ground (impacto). Radius = raio do canal principal (cm, cresce com a distância
	 *  para continuar visível); bLight = luz pontual curta no impacto (raios perto). Seed fixa a forma (testes). */
	void Strike(const FVector& Top, const FVector& Ground, float Radius, bool bLight, int32 Seed);

	/** Brilho relativo agora (0..1): segue os pulsos; o céu do clima pisca junto. */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	float GetEnvelope() const;

	/** Segmentos montados (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	int32 GetSegmentCount() const { return Segments.Num(); }

private:
	void AddChannel(const FVector& A, const FVector& B, float Radius, int32 Steps, float Wander, FRandomStream& Rand,
		TArray<FVector>* OutPoints);
	void AddSegment(const FVector& A, const FVector& B, float Radius);

	UPROPERTY() TObjectPtr<UStaticMesh> Cylinder;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> MID;
	UPROPERTY() TObjectPtr<UPointLightComponent> ImpactLight;
	UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Segments;

	float Age = 0.f;
	float Life = 0.6f;
	float LightIntensity = 0.f;
	/** Pulsos: início (s), duração (s), força (0..1). */
	TArray<FVector3f> Pulses;
};
