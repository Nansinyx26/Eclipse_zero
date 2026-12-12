#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EZWeatherSubsystem.generated.h"

/** Os 14 estados do clima (pedido P-23, DOC_CLIMA_DINAMICO.md). */
UENUM(BlueprintType)
enum class EEZWeather : uint8
{
	Clear,          // céu limpo
	PartlyCloudy,   // parcialmente nublado
	Cloudy,         // nublado
	Overcast,       // encoberto
	LightFog,       // neblina leve
	DenseFog,       // neblina densa
	LightRain,      // chuva fraca
	ModerateRain,   // chuva moderada
	HeavyRain,      // chuva intensa
	Storm,          // tempestade
	Thunderstorm,   // tempestade elétrica
	LightSnow,      // neve leve
	Blizzard,       // nevasca
	Duststorm,      // tempestade de poeira (biomas secos)
};

/** Parâmetros de um estado do clima. Todos se misturam suavemente entre estados. */
USTRUCT(BlueprintType)
struct FEZWeatherState
{
	GENERATED_BODY()

	/** Nuvens volumétricas (material da engine: Cloud_GlobalCoverage, Cloud_GlobalDensity, StormClouds). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float CloudCoverage = 0.3f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float CloudDensity = 0.5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float StormClouds = 0.f;
	/** Multiplicadores sobre a luz original do mapa (o sol continua girando pelo relógio do mundo). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float SunMultiplier = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float SkyMultiplier = 1.f;
	/** Multiplicador da densidade da neblina de altura e se a neblina volumétrica liga (0/1). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float FogMultiplier = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float VolumetricFog = 0.f;
	/** Precipitação 0..1 (chuva, neve, poeira). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Rain = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Snow = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Dust = 0.f;
	/** Vento (UEZWindSubsystem): intensidade, velocidade do balanço, rajadas 0..1. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Wind = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float WindSpeed = 15.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Gusts = 0.35f;
	/** Relâmpagos (tempestade elétrica). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Lightning = 0.f;
};

/**
 * Clima dinâmico do Eclipse Zero (T-070). Um por mundo de jogo. Mistura o estado atual com o próximo durante a
 * transição e aplica nas nuvens, no sol, no céu, na neblina, no vento, na chuva/neve (seguindo o jogador, sem
 * atravessar ambientes fechados: AEZAmbientZone), nos relâmpagos e na MPC_Weather (materiais molhados, poças, neve).
 * Não mexe no horário: o sol continua com o UEZWorldClockSubsystem.
 * Comandos (só desenvolvimento): weather.clear, weather.rain, weather.storm… weather.set <estado> [s], weather.auto 0|1.
 */
UCLASS()
class ECLIPSEZERO_API UEZWeatherSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UEZWeatherSubsystem, STATGROUP_Tickables); }
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

	/** Muda o clima com transição (s). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Clima")
	void SetWeather(EEZWeather NewWeather, float TransitionSeconds = 30.f);

	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	EEZWeather GetWeather() const { return Target; }

	/** Progresso da transição atual (0..1). */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	float GetTransitionAlpha() const;

	/** Valores aplicados agora (misturados). */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	FEZWeatherState GetCurrentState() const { return Current; }

	/** Umidade e neve acumuladas nas superfícies (0..1), sobem/descem aos poucos. */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	float GetWetness() const { return Wetness; }
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	float GetSnowCover() const { return SnowCover; }

	/** Ciclo automático: troca de clima por conta própria seguindo transições naturais. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Clima")
	void SetAutomatic(bool bEnable) { bAutomatic = bEnable; NextAutoChange = 0.0; }

	/** Climas permitidos na região atual (perfil por bioma); vazio = todos. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Clima")
	void SetAllowedWeathers(const TArray<EEZWeather>& Allowed) { AllowedWeathers = Allowed; }

	/** Preset de um estado (para ajuste fino e testes). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Clima")
	FEZWeatherState GetPreset(EEZWeather Weather) const;

	UFUNCTION(BlueprintCallable, Category = "EZ|Clima")
	void SetPreset(EEZWeather Weather, const FEZWeatherState& State) { Presets.Add(Weather, State); }

	/** Relâmpagos disparados nesta sessão (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	int32 GetLightningCount() const { return LightningCount; }

	/** Poças (0..1): enchem só com chuva moderada/forte e secam DEPOIS das superfícies (~5 min). */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	float GetPuddles() const { return Puddles; }

	/** Raios visíveis (AEZLightningBolt) e trovões tocados nesta sessão; distância (m) e atraso (s) do último. */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	int32 GetBoltCount() const { return BoltCount; }
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	int32 GetThunderCount() const { return ThunderCount; }
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	float GetLastStrikeDistance() const { return LastStrikeDistance; }
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	float GetLastThunderDelay() const { return LastThunderDelay; }

	/** Dispara um raio agora (testes): DistanceMeters < 0 = sorteia; bBolt = falso só clarão nas nuvens;
	 *  RelativeYaw = graus em relação à câmera (fora de ±180 = sorteia). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Clima")
	void TriggerLightning(float DistanceMeters = -1.f, bool bBolt = true, float RelativeYaw = 999.f);

	/** Componentes de chuva/neve ativos agora (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	int32 GetActivePrecipitation() const;

	/** Região climática em que o jogador está (perfil por bioma, AEZWeatherRegion); vazio se não há regiões. */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	FString GetCurrentRegionName() const;

	/** Nível de qualidade do clima 0 Baixo .. 3 Ultra (emissores de chuva, neblina volumétrica); -1 = segue o
	 *  Scalability de efeitos. Comando: weather.quality <0-3|-1>. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Clima")
	void SetQualityLevel(int32 Level) { QualityOverride = FMath::Clamp(Level, -1, 3); }

	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	int32 GetQualityLevel() const;

	static FString WeatherName(EEZWeather W);
	static bool ParseWeather(const FString& Name, EEZWeather& Out);

private:
	void FillDefaultPresets();
	void FindSceneActors();
	void Apply(float DeltaTime);
	void UpdatePrecipitation(float DeltaTime);
	void UpdateLightning(float DeltaTime);
	void ChooseNextAutomatic();
	void UpdateRegion();
	static FEZWeatherState Blend(const FEZWeatherState& A, const FEZWeatherState& B, float T);

	TMap<EEZWeather, FEZWeatherState> Presets;
	EEZWeather From = EEZWeather::PartlyCloudy;
	EEZWeather Target = EEZWeather::PartlyCloudy;
	FEZWeatherState FromState;
	FEZWeatherState Current;
	float TransitionTime = 0.f;
	float TransitionDuration = 0.f;
	float Wetness = 0.f;
	float SnowCover = 0.f;
	float ApplyTimer = 0.f;
	bool bAutomatic = true;
	double NextAutoChange = 0.0;
	TArray<EEZWeather> AllowedWeathers;
	TWeakObjectPtr<class AEZWeatherRegion> CurrentRegion;
	float RegionTimer = 0.f;
	int32 QualityOverride = -1;

	// cena (mundo aberto): guardados na primeira vez, com os valores originais do mapa
	bool bSceneFound = false;
	TWeakObjectPtr<class UDirectionalLightComponent> SunLight;
	TWeakObjectPtr<class USkyLightComponent> SkyLight;
	TWeakObjectPtr<class UExponentialHeightFogComponent> HeightFog;
	TWeakObjectPtr<class UVolumetricCloudComponent> Clouds;
	UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> CloudMID;
	float BaseSun = 6.f;
	float BaseSky = 1.f;
	float BaseFog = 0.04f;
	FLinearColor BaseFogColor = FLinearColor::Black;
	UPROPERTY() TObjectPtr<class UMaterialParameterCollection> WeatherMPC;

	// precipitação presa à câmera
	UPROPERTY() TArray<TObjectPtr<class UParticleSystemComponent>> RainComps;
	UPROPERTY() TObjectPtr<class UParticleSystemComponent> SplashComp;
	UPROPERTY() TObjectPtr<class UParticleSystemComponent> SnowComp;
	UPROPERTY() TObjectPtr<class UAudioComponent> RainAudio;
	UPROPERTY() TObjectPtr<AActor> FxAnchor;

	// relâmpagos: clarão no céu, raio visível (AEZLightningBolt) e trovão com atraso pela distância
	double NextLightning = 0.0;
	float FlashLeft = 0.f;
	float FlashStrength = 1.f;
	bool bBoltFlash = false;
	int32 LightningCount = 0;
	int32 BoltCount = 0;
	int32 ThunderCount = 0;
	float LastStrikeDistance = 0.f;
	float LastThunderDelay = 0.f;
	TWeakObjectPtr<class AEZLightningBolt> Bolt;
	void PlayThunder(float DistanceMeters);

	// poças (acumulador próprio) e vento forte (som)
	float Puddles = 0.f;
	UPROPERTY() TObjectPtr<class UAudioComponent> WindAudio;
};
