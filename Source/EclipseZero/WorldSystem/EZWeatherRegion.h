#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WorldSystem/EZWeatherSubsystem.h"
#include "EZWeatherRegion.generated.h"

/**
 * Perfil climático de uma região do mundo (T-070). O UEZWeatherSubsystem usa a região mais próxima do jogador
 * (distância ÷ raio) e só sorteia os climas permitidos dela: neve em Asterion, poeira em Seraph, neblina e
 * tempestade nas terras sombrias… Colocado por Tools/Clima/regioes_clima.py a partir do campo "clima" do layout.
 * Sempre carregado (não depende do streaming do World Partition).
 */
UCLASS()
class ECLIPSEZERO_API AEZWeatherRegion : public AActor
{
	GENERATED_BODY()

public:
	AEZWeatherRegion();

	/** Raio de influência no plano (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Clima")
	float Radius = 30000.f;

	/** Perfil: campo, floresta, neve, deserto, costa, sombrio, devastado (preenche AllowedWeathers se vazio). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Clima")
	FName Profile = TEXT("campo");

	/** Climas permitidos aqui; vazio = os do perfil. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Clima")
	TArray<EEZWeather> AllowedWeathers;

	/** Clima ao chegar (se o atual não for permitido). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Clima")
	EEZWeather PreferredWeather = EEZWeather::PartlyCloudy;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Clima")
	FText PlaceName;

	/** Climas efetivos (os definidos ou os do perfil). */
	UFUNCTION(BlueprintPure, Category = "EZ|Clima")
	TArray<EEZWeather> GetWeathers() const;

	/** Climas e clima preferido de um perfil. */
	static bool GetProfile(FName Profile, TArray<EEZWeather>& OutWeathers, EEZWeather& OutPreferred);
};
