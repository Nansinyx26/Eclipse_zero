// Eclipse Zero · Sistema orbital (BP_EZ_OrbitalSystem do prompt): UM ator por nível gerencia todos os corpos
// celestes de um UEZOrbitalConfig. Os corpos vivem num espaço celeste local (SkyRoot) que acompanha a câmera, a
// 60–300 km, sem paralaxe nem problema de precisão no mundo de gameplay. Órbitas de Kepler (elipse, inclinação, nó,
// periastro, período em horas do relógio do mundo), rotação própria com inclinação axial, luas em volta do pai.
// O terminador vem do sol de verdade (a luz direcional que o UEZWorldClockSubsystem move); à noite o corpo marcado
// bLightsTheNight acende uma luz direcional própria (índice 1 da atmosfera, sem disco). Clima: a visibilidade de
// brilho/halo/luz acompanha a cobertura de nuvens com transição suave; as nuvens volumétricas cobrem os corpos.
// Comandos: ez.celeste.velocidade <x>, ez.celeste.horas <h>, ez.celeste.info, ez.celeste.teste [horas] [passo].

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZCelestialSystem.generated.h"

class UEZOrbitalConfig;
class UStaticMeshComponent;
class UDirectionalLightComponent;
class UMaterialInstanceDynamic;
class ADirectionalLight;
class UStaticMesh;
class UMaterialInterface;

/** Estado de um corpo em tempo de execução (componentes criados pelo sistema). */
USTRUCT()
struct FEZCelestialRuntime
{
	GENERATED_BODY()

	int32 DefIndex = INDEX_NONE;
	int32 ParentRuntime = INDEX_NONE;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Surface;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Atmosphere;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ring;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Mids;
	FVector LocalPos = FVector::ZeroVector;   // cm, relativo ao SkyRoot (= jogador)
};

UCLASS(Blueprintable)
class ECLIPSEZERO_API AEZCelestialSystem : public AActor
{
	GENERATED_BODY()

public:
	AEZCelestialSystem();

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual bool ShouldTickIfViewportsOnly() const override { return bPreviewInEditor; }

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Céu") TObjectPtr<UEZOrbitalConfig> Config;

	/** Mostra e anima o céu também no editor (fora do PIE). */
	UPROPERTY(EditAnywhere, Category = "Céu|Editor") bool bPreviewInEditor = true;
	/** Horas do céu mostradas no editor e quantas horas de céu passam por segundo real (0 = parado). */
	UPROPERTY(EditAnywhere, Category = "Céu|Editor") float EditorSkyHours = 0.f;
	UPROPERTY(EditAnywhere, Category = "Céu|Editor") float EditorHoursPerSecond = 0.f;
	/** Refaz os corpos (depois de editar o DA_EZ_OrbitalConfiguration). */
	UFUNCTION(CallInEditor, BlueprintCallable, Category = "Céu|Editor") void Rebuild();

	/** Multiplicador de tempo do céu (substitui o do Config; < 0 volta ao Config). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Céu") void SetTimeScale(float Scale) { TimeScaleOverride = Scale; }
	UFUNCTION(BlueprintPure, Category = "EZ|Céu") float GetTimeScale() const;
	UFUNCTION(BlueprintCallable, Category = "EZ|Céu") void SetSkyHours(float Hours);
	UFUNCTION(BlueprintPure, Category = "EZ|Céu") float GetSkyHours() const { return static_cast<float>(SkyHours); }
	/** 0 = dia, 1 = noite (pela elevação do sol). */
	UFUNCTION(BlueprintPure, Category = "EZ|Céu") float GetNightFactor() const { return Night; }
	/** 0..1: quanto do brilho, halo e luz noturna passa pelo clima atual. */
	UFUNCTION(BlueprintPure, Category = "EZ|Céu") float GetVisibility() const { return Visibility; }
	UFUNCTION(BlueprintPure, Category = "EZ|Céu") float GetNightLightIntensity() const;
	/** Direção (do jogador), elevação e diâmetro aparente (graus) de um corpo agora. */
	UFUNCTION(BlueprintPure, Category = "EZ|Céu") bool GetBodyView(FName Id, FVector& Direction, float& ElevationDeg, float& AngularDiameterDeg) const;
	/** Varre o céu por Hours horas (passo StepHours): menor elevação, maior salto entre passos e encontros entre
	 *  corpos (distância < soma dos raios). Devolve o relatório e grava no log. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Céu") FString RunOrbitCheck(float Hours = 240.f, float StepHours = 0.05f) const;
	/** Uma linha por corpo (direção, elevação, tamanho aparente). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Céu") FString DescribeSky() const;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Céu") TObjectPtr<USceneComponent> SkyRoot;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Céu") TObjectPtr<UDirectionalLightComponent> NightLight;

private:
	void Build();
	void Clear();
	UStaticMeshComponent* MakeMesh(const FString& Name, UStaticMesh* Mesh, UMaterialInterface* Material, FEZCelestialRuntime& R);
	/** Posições locais (cm) de todos os corpos no instante Hours, na ordem de Runtime. */
	void ComputePositions(double Hours, TArray<FVector>& Out) const;
	void ApplyTransforms();
	void UpdateLighting(float DeltaSeconds, bool bSnap);
	void FollowCamera();
	void AdvanceTime(float DeltaSeconds);
	ADirectionalLight* FindSun();
	int32 FindRuntime(FName Id) const;

	double SkyHours = 0.0;
	double EditorAccum = 0.0;
	double AppliedHours = -1.0e9;
	float LastClockHour = -1.f;
	float TimeScaleOverride = -1.f;
	float OrbitTimer = 0.f;
	float MaterialTimer = 0.f;
	float Night = 0.f;
	float Visibility = 1.f;
	float NightLightNow = 0.f;
	bool bStarted = false;
	int32 NightLightBody = INDEX_NONE;
	TWeakObjectPtr<ADirectionalLight> Sun;

	UPROPERTY(Transient) TArray<FEZCelestialRuntime> Runtime;
};
