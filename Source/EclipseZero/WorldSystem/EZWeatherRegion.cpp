#include "WorldSystem/EZWeatherRegion.h"

AEZWeatherRegion::AEZWeatherRegion()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Raiz"));
#if WITH_EDITORONLY_DATA
	bIsSpatiallyLoaded = false;       // sempre carregado: o clima precisa saber de todas as regiões
#endif
}

TArray<EEZWeather> AEZWeatherRegion::GetWeathers() const
{
	if (AllowedWeathers.Num() > 0)
	{
		return AllowedWeathers;
	}
	TArray<EEZWeather> L;
	EEZWeather P;
	GetProfile(Profile, L, P);
	return L;
}

bool AEZWeatherRegion::GetProfile(FName Profile, TArray<EEZWeather>& Out, EEZWeather& Preferred)
{
	using W = EEZWeather;
	const FString N = Profile.ToString().ToLower();
	if (N == TEXT("floresta"))
	{
		Out = {W::PartlyCloudy, W::Cloudy, W::Overcast, W::LightFog, W::DenseFog, W::LightRain, W::ModerateRain, W::HeavyRain, W::Storm, W::Thunderstorm};
		Preferred = W::LightFog;
	}
	else if (N == TEXT("neve"))
	{
		Out = {W::Clear, W::PartlyCloudy, W::Cloudy, W::Overcast, W::LightFog, W::LightSnow, W::Blizzard};
		Preferred = W::LightSnow;
	}
	else if (N == TEXT("deserto"))
	{
		Out = {W::Clear, W::PartlyCloudy, W::Cloudy, W::Duststorm};
		Preferred = W::Clear;
	}
	else if (N == TEXT("costa"))
	{
		Out = {W::Clear, W::PartlyCloudy, W::Cloudy, W::Overcast, W::LightFog, W::LightRain, W::ModerateRain, W::HeavyRain, W::Storm, W::Thunderstorm};
		Preferred = W::PartlyCloudy;
	}
	else if (N == TEXT("sombrio"))
	{
		Out = {W::Cloudy, W::Overcast, W::LightFog, W::DenseFog, W::LightRain, W::ModerateRain, W::Storm, W::Thunderstorm};
		Preferred = W::Overcast;
	}
	else if (N == TEXT("devastado"))
	{
		Out = {W::Clear, W::Cloudy, W::Overcast, W::DenseFog, W::Duststorm, W::Storm, W::Thunderstorm};
		Preferred = W::Overcast;
	}
	else   // campo (padrão)
	{
		Out = {W::Clear, W::PartlyCloudy, W::Cloudy, W::Overcast, W::LightFog, W::LightRain, W::ModerateRain, W::HeavyRain, W::Storm, W::Thunderstorm};
		Preferred = W::PartlyCloudy;
		return N == TEXT("campo");
	}
	return true;
}
