#include "WorldSystem/EZWeatherSubsystem.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "EclipseZero.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Particles/ParticleSystem.h"
#include "Particles/ParticleSystemComponent.h"
#include "Sound/SoundBase.h"
#include "Scalability.h"
#include "TimerManager.h"
#include "WorldSystem/EZAmbientZone.h"
#include "WorldSystem/EZLightningBolt.h"
#include "WorldSystem/EZWeatherRegion.h"
#include "WorldSystem/EZWindSubsystem.h"

namespace
{
	// Recursos (pacotes grátis já no projeto): chuva e respingos do Soul: City (Epic), neve do Particles Wind Control
	// System, som de chuva do Soul: City. MPC criada por Tools/Clima/criar_mpc_clima.py.
	const TCHAR* RainFx = TEXT("/Game/SoulCity/Effects/Particles/Water/P_RainStorm.P_RainStorm");
	const TCHAR* SplashFx = TEXT("/Game/SoulCity/Effects/Particles/Water/P_RainGroundSplash.P_RainGroundSplash");
	const TCHAR* SnowFx = TEXT("/Game/Particles_Wind_Control_System/Blueprints/Components/Particles/P_Snow.P_Snow");
	const TCHAR* RainSound = TEXT("/Game/SoulCity/Sound/Cue/AmbientLooping/Rain_Heavy_Ext_Cue.Rain_Heavy_Ext_Cue");
	const TCHAR* MpcPath = TEXT("/Game/EclipseZero/Clima/MPC_Weather.MPC_Weather");
	// trovão: derivados do thunder.mp3 do jogo original (Tools/Clima/criar_recursos_raio.py); vento forte do Soul: City
	const TCHAR* ThunderNearSound = TEXT("/Game/EclipseZero/Audio/Clima/SW_Trovao_Perto.SW_Trovao_Perto");
	const TCHAR* ThunderFarSound = TEXT("/Game/EclipseZero/Audio/Clima/SW_Trovao_Distante.SW_Trovao_Distante");
	const TCHAR* WindSound = TEXT("/Game/SoulCity/Sound/Wav/AmbientLooping/WindExterior01.WindExterior01");
	const int32 MaxRainEmitters = 4;
	const float SoundSpeed = 343.f;        // m/s: atraso do trovão
	const float BoltMinDistance = 500.f;   // m
	const float BoltMaxDistance = 3500.f;  // m

	UEZWeatherSubsystem* WeatherOf(UWorld* World)
	{
		return World ? World->GetSubsystem<UEZWeatherSubsystem>() : nullptr;
	}

#if !UE_BUILD_SHIPPING
	// Comandos de teste (não existem na versão final): weather.<estado> [segundos], weather.set, weather.auto
	void Mudar(UWorld* World, EEZWeather W, const TArray<FString>& Args)
	{
		if (UEZWeatherSubsystem* S = WeatherOf(World))
		{
			S->SetAutomatic(false);
			S->SetWeather(W, Args.Num() > 0 ? FCString::Atof(*Args[0]) : 8.f);
		}
	}
#define EZ_CMD_CLIMA(Nome, Estado) \
	FAutoConsoleCommandWithWorldAndArgs GEZClima_##Estado(TEXT("weather." Nome), TEXT("Clima de teste: weather." Nome " [segundos de transição]"), \
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W) { Mudar(W, EEZWeather::Estado, A); }));
	EZ_CMD_CLIMA("clear", Clear)
	EZ_CMD_CLIMA("partly_cloudy", PartlyCloudy)
	EZ_CMD_CLIMA("cloudy", Cloudy)
	EZ_CMD_CLIMA("overcast", Overcast)
	EZ_CMD_CLIMA("fog", LightFog)
	EZ_CMD_CLIMA("dense_fog", DenseFog)
	EZ_CMD_CLIMA("light_rain", LightRain)
	EZ_CMD_CLIMA("rain", ModerateRain)
	EZ_CMD_CLIMA("heavy_rain", HeavyRain)
	EZ_CMD_CLIMA("storm", Storm)
	EZ_CMD_CLIMA("thunderstorm", Thunderstorm)
	EZ_CMD_CLIMA("snow", LightSnow)
	EZ_CMD_CLIMA("blizzard", Blizzard)
	EZ_CMD_CLIMA("duststorm", Duststorm)
#undef EZ_CMD_CLIMA

	FAutoConsoleCommandWithWorldAndArgs GEZClimaSet(TEXT("weather.set"), TEXT("weather.set <estado> [segundos]"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
		{
			EEZWeather E;
			if (A.Num() > 0 && UEZWeatherSubsystem::ParseWeather(A[0], E))
			{
				TArray<FString> Resto(A);
				Resto.RemoveAt(0);
				Mudar(W, E, Resto);
			}
		}));
	FAutoConsoleCommandWithWorldAndArgs GEZClimaQual(TEXT("weather.quality"), TEXT("weather.quality <0 Baixo .. 3 Ultra | -1 automático>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
		{
			if (UEZWeatherSubsystem* S = WeatherOf(W))
			{
				S->SetQualityLevel(A.Num() > 0 ? FCString::Atoi(*A[0]) : -1);
			}
		}));
	FAutoConsoleCommandWithWorldAndArgs GEZClimaAuto(TEXT("weather.auto"), TEXT("weather.auto 0|1 (ciclo automático)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
		{
			if (UEZWeatherSubsystem* S = WeatherOf(W))
			{
				S->SetAutomatic(A.Num() == 0 || FCString::Atoi(*A[0]) != 0);
			}
		}));
	FAutoConsoleCommandWithWorldAndArgs GEZClimaRaio(TEXT("weather.lightning"),
		TEXT("weather.lightning [distância em m] [0 = só clarão nas nuvens]: dispara um relâmpago agora (com trovão)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
		{
			if (UEZWeatherSubsystem* S = WeatherOf(W))
			{
				S->TriggerLightning(A.Num() > 0 ? FCString::Atof(*A[0]) : -1.f, A.Num() < 2 || FCString::Atoi(*A[1]) != 0);
			}
		}));
#endif
}

FString UEZWeatherSubsystem::WeatherName(EEZWeather W)
{
	return StaticEnum<EEZWeather>()->GetNameStringByValue(int64(W));
}

bool UEZWeatherSubsystem::ParseWeather(const FString& Name, EEZWeather& Out)
{
	const int64 V = StaticEnum<EEZWeather>()->GetValueByNameString(Name);
	if (V == INDEX_NONE)
	{
		return false;
	}
	Out = EEZWeather(V);
	return true;
}

bool UEZWeatherSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

void UEZWeatherSubsystem::FillDefaultPresets()
{
	auto P = [this](EEZWeather W, double Cov, double Dens, double StormC, double Sun, double Sky, double Fog, double Vol,
		double Rain, double Snow, double Dust, double Wind, double Speed, double Gust, double Light)
	{
		FEZWeatherState S;
		S.CloudCoverage = Cov; S.CloudDensity = Dens; S.StormClouds = StormC; S.SunMultiplier = Sun; S.SkyMultiplier = Sky;
		S.FogMultiplier = Fog; S.VolumetricFog = Vol; S.Rain = Rain; S.Snow = Snow; S.Dust = Dust;
		S.Wind = Wind; S.WindSpeed = Speed; S.Gusts = Gust; S.Lightning = Light;
		Presets.Add(W, S);
	};
	//                          nuvem dens  temp  sol   céu   nebl  vol chuva neve pó  vento vel  raj  raio
	P(EEZWeather::Clear, 0.15, 0.4, 0.0, 1.0, 1.0, 0.8, 0, 0, 0, 0, 0.6, 12, 0.2, 0);
	P(EEZWeather::PartlyCloudy, 0.40, 0.5, 0.0, 0.95, 1.0, 1.0, 0, 0, 0, 0, 1.0, 15, 0.35, 0);
	P(EEZWeather::Cloudy, 0.65, 0.6, 0.1, 0.75, 0.9, 1.2, 0, 0, 0, 0, 1.2, 16, 0.4, 0);
	P(EEZWeather::Overcast, 0.90, 0.7, 0.2, 0.55, 0.8, 1.6, 0, 0, 0, 0, 1.3, 18, 0.4, 0);
	P(EEZWeather::LightFog, 0.50, 0.5, 0.0, 0.7, 0.9, 6.0, 1, 0, 0, 0, 0.4, 10, 0.15, 0);
	P(EEZWeather::DenseFog, 0.70, 0.6, 0.1, 0.45, 0.8, 18.0, 1, 0, 0, 0, 0.2, 8, 0.1, 0);
	P(EEZWeather::LightRain, 0.75, 0.7, 0.2, 0.6, 0.85, 2.0, 0, 0.3, 0, 0, 1.3, 18, 0.4, 0);
	P(EEZWeather::ModerateRain, 0.85, 0.8, 0.4, 0.45, 0.75, 3.0, 0, 0.6, 0, 0, 1.8, 22, 0.5, 0);
	P(EEZWeather::HeavyRain, 0.95, 0.85, 0.6, 0.5, 1.0, 4.0, 1, 1.0, 0, 0, 2.4, 26, 0.6, 0);
	P(EEZWeather::Storm, 1.0, 0.85, 0.85, 0.45, 0.95, 4.0, 1, 1.0, 0, 0, 3.2, 30, 0.8, 0);
	P(EEZWeather::Thunderstorm, 1.0, 0.8, 0.9, 0.42, 0.9, 4.0, 1, 1.0, 0, 0, 3.4, 32, 0.85, 1);
	P(EEZWeather::LightSnow, 0.80, 0.7, 0.1, 0.6, 0.85, 3.0, 0, 0, 0.4, 0, 0.8, 12, 0.3, 0);
	P(EEZWeather::Blizzard, 1.0, 1.0, 0.3, 0.35, 0.7, 14.0, 1, 0, 1.0, 0, 3.5, 35, 0.9, 0);
	P(EEZWeather::Duststorm, 0.30, 0.4, 0.0, 0.45, 0.7, 12.0, 1, 0, 0, 1, 3.0, 30, 0.8, 0);
}

FEZWeatherState UEZWeatherSubsystem::GetPreset(EEZWeather Weather) const
{
	const FEZWeatherState* S = Presets.Find(Weather);
	return S ? *S : FEZWeatherState();
}

void UEZWeatherSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FillDefaultPresets();
	Current = GetPreset(Target);
	FromState = Current;
	WeatherMPC = LoadObject<UMaterialParameterCollection>(nullptr, MpcPath);
}

void UEZWeatherSubsystem::Deinitialize()
{
	if (FxAnchor)
	{
		FxAnchor->Destroy();
		FxAnchor = nullptr;
	}
	Super::Deinitialize();
}

FEZWeatherState UEZWeatherSubsystem::Blend(const FEZWeatherState& A, const FEZWeatherState& B, float T)
{
	FEZWeatherState R;
#define EZL(F) R.F = FMath::Lerp(A.F, B.F, T);
	EZL(CloudCoverage) EZL(CloudDensity) EZL(StormClouds) EZL(SunMultiplier) EZL(SkyMultiplier) EZL(FogMultiplier)
	EZL(VolumetricFog) EZL(Rain) EZL(Snow) EZL(Dust) EZL(Wind) EZL(WindSpeed) EZL(Gusts) EZL(Lightning)
#undef EZL
	return R;
}

float UEZWeatherSubsystem::GetTransitionAlpha() const
{
	return TransitionDuration > 0.f ? FMath::Clamp(TransitionTime / TransitionDuration, 0.f, 1.f) : 1.f;
}

void UEZWeatherSubsystem::SetWeather(EEZWeather NewWeather, float TransitionSeconds)
{
	FromState = Current;          // parte de onde está agora (transição no meio de outra continua suave)
	From = Target;
	Target = NewWeather;
	TransitionTime = 0.f;
	TransitionDuration = FMath::Max(0.f, TransitionSeconds);
	const FEZWeatherState T = GetPreset(NewWeather);
	if (UEZWindSubsystem* Wind = GetWorld()->GetSubsystem<UEZWindSubsystem>())
	{
		Wind->SetBaseWind(T.Wind, T.WindSpeed, Wind->GetWindDirection().Rotation().Yaw, FMath::Max(2.f, TransitionSeconds));
		Wind->SetGusts(T.Gusts);
	}
	NextLightning = GetWorld()->GetTimeSeconds() + FMath::FRandRange(4.f, 10.f);
	UE_LOG(LogEclipseZero, Log, TEXT("Clima: %s -> %s em %.0f s."), *WeatherName(From), *WeatherName(Target), TransitionSeconds);
}

void UEZWeatherSubsystem::FindSceneActors()
{
	bSceneFound = true;
	UWorld* World = GetWorld();
	for (TActorIterator<ADirectionalLight> It(World); It; ++It)
	{
		UDirectionalLightComponent* L = Cast<UDirectionalLightComponent>(It->GetLightComponent());
		if (L && L->Mobility == EComponentMobility::Movable && (!SunLight.IsValid() || L->Intensity > SunLight->Intensity))
		{
			SunLight = L;
			BaseSun = L->Intensity;
		}
	}
	for (TActorIterator<ASkyLight> It(World); It; ++It)
	{
		SkyLight = It->GetLightComponent();
		BaseSky = SkyLight.IsValid() ? SkyLight->Intensity : 1.f;
		break;
	}
	for (TActorIterator<AExponentialHeightFog> It(World); It; ++It)
	{
		HeightFog = It->GetComponent();
		BaseFog = HeightFog.IsValid() ? HeightFog->FogDensity : 0.04f;
		BaseFogColor = HeightFog.IsValid() ? HeightFog->FogInscatteringLuminance : FLinearColor::Black;
		break;
	}
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		if (UVolumetricCloudComponent* C = It->FindComponentByClass<UVolumetricCloudComponent>())
		{
			Clouds = C;
			UMaterialInterface* M = C->GetMaterial() ? C->GetMaterial() : C->Material.LoadSynchronous();
			if (M)
			{
				CloudMID = UMaterialInstanceDynamic::Create(M, this);
				C->SetMaterial(CloudMID);
			}
			break;
		}
	}
	UE_LOG(LogEclipseZero, Log, TEXT("Clima: sol %s (%.1f), céu %s, neblina %s, nuvens %s."), SunLight.IsValid() ? TEXT("ok") : TEXT("-"),
		BaseSun, SkyLight.IsValid() ? TEXT("ok") : TEXT("-"), HeightFog.IsValid() ? TEXT("ok") : TEXT("-"), CloudMID ? TEXT("ok") : TEXT("-"));
}

void UEZWeatherSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || !World->GetFirstPlayerController())
	{
		return;
	}
	if (!bSceneFound)
	{
		FindSceneActors();
	}
	RegionTimer -= DeltaTime;
	if (RegionTimer <= 0.f)
	{
		RegionTimer = 2.f;
		UpdateRegion();
	}
	if (bAutomatic && World->GetTimeSeconds() >= NextAutoChange)
	{
		ChooseNextAutomatic();
	}
	TransitionTime += DeltaTime;
	const float A = GetTransitionAlpha();
	Current = Blend(FromState, GetPreset(Target), A * A * (3.f - 2.f * A));       // curva suave (smoothstep)

	// superfícies: molham com a chuva e secam devagar; a neve acumula e derrete (mais rápido com chuva)
	Wetness = FMath::Clamp(Wetness + (Current.Rain > 0.05f ? DeltaTime * Current.Rain / 40.f : -DeltaTime / 120.f), 0.f, 1.f);
	SnowCover = FMath::Clamp(SnowCover + (Current.Snow > 0.05f ? DeltaTime * Current.Snow / 90.f
		: -DeltaTime * (Current.Rain > 0.05f ? 1.f / 60.f : 1.f / 180.f)), 0.f, 1.f);
	// poças: só chuva moderada para cima, com o chão já encharcado, enchem em ~1 min; sem chuva secam em ~5 min,
	// DEPOIS das superfícies (umidade seca em ~2 min): a rua clareia primeiro e as poças ficam um tempo
	const float PuddleTarget = FMath::Clamp((Current.Rain - 0.3f) / 0.5f, 0.f, 1.f);
	if (Current.Rain > 0.05f)
	{
		Puddles += (Wetness > 0.6f && Puddles < PuddleTarget) ? DeltaTime / 60.f : (Puddles > PuddleTarget ? -DeltaTime / 600.f : 0.f);
	}
	else
	{
		Puddles -= DeltaTime / 300.f;
	}
	Puddles = FMath::Clamp(Puddles, 0.f, 1.f);

	UpdateLightning(DeltaTime);
	UpdatePrecipitation(DeltaTime);
	ApplyTimer -= DeltaTime;
	if (ApplyTimer <= 0.f || FlashLeft > 0.f)
	{
		ApplyTimer = 0.1f;        // 10×/s basta para transições de dezenas de segundos
		Apply(DeltaTime);
	}
}

void UEZWeatherSubsystem::Apply(float DeltaTime)
{
	const bool bInside = AEZAmbientZone::IsPlayerSheltered(this);
	// clarão: segue os pulsos do raio visível; sem raio (clarão dentro das nuvens) é um pulso de 0,25 s que volta suave
	float Flash = FlashLeft > 0.f ? FMath::Clamp(FlashLeft / 0.25f, 0.f, 1.f) : 0.f;
	if (bBoltFlash)
	{
		Flash = Bolt.IsValid() ? Bolt->GetEnvelope() : 0.f;   // raio já apagou: o céu não volta a piscar
	}
	Flash *= FlashStrength;
	if (SunLight.IsValid())
	{
		SunLight->SetIntensity(BaseSun * Current.SunMultiplier + BaseSun * 0.6f * Flash);
	}
	if (SkyLight.IsValid())
	{
		SkyLight->SetIntensity(BaseSky * Current.SkyMultiplier + BaseSky * 4.f * Flash);
	}
	if (HeightFog.IsValid())
	{
		HeightFog->SetFogDensity(BaseFog * Current.FogMultiplier);
		HeightFog->SetVolumetricFog(Current.VolumetricFog > 0.5f && GetQualityLevel() >= 2);
		// cor da neblina: o mapa usa luminância 0 (só a atmosfera colore). Com a densidade ×4..×18 do mau tempo isso
		// escurece tudo (céu "azul-noite" na chuva); acinzenta conforme a densidade sobe: cinza-claro na neblina e na
		// nevasca, cinza-chumbo nas tempestades, amarelo na poeira. Volta à cor original no tempo limpo.
		const float Peso = FMath::Clamp((Current.FogMultiplier - 1.f) / 3.f, 0.f, 1.f);
		const float Lum = FMath::Lerp(0.9f, 0.42f, FMath::Clamp(Current.StormClouds, 0.f, 1.f));
		FLinearColor Cinza = FLinearColor(0.5f, 0.52f, 0.56f) * (Lum / 0.52f);
		Cinza = FLinearColor::LerpUsingHSV(Cinza, FLinearColor(0.85f, 0.62f, 0.34f), FMath::Clamp(Current.Dust, 0.f, 1.f));
		HeightFog->SetFogInscatteringColor(FMath::Lerp(BaseFogColor, Cinza, Peso));
	}
	if (CloudMID)
	{
		// escala do material da engine (m_SimpleVolumetricCloud): cobertura padrão −0,2 e densidade 0,008
		CloudMID->SetScalarParameterValue(TEXT("Cloud_GlobalCoverage"), FMath::Lerp(-0.45f, 0.35f, Current.CloudCoverage));
		CloudMID->SetScalarParameterValue(TEXT("Cloud_GlobalDensity"), FMath::Lerp(0.004f, 0.03f, Current.CloudDensity));
		CloudMID->SetScalarParameterValue(TEXT("StormClouds"), Current.StormClouds);
	}
	if (WeatherMPC)
	{
		UWorld* W = GetWorld();
		const UEZWindSubsystem* Wind = W->GetSubsystem<UEZWindSubsystem>();
		UKismetMaterialLibrary::SetScalarParameterValue(W, WeatherMPC, TEXT("RainIntensity"), bInside ? 0.f : Current.Rain);
		// abrigado (interiores da Aurora, caverna da Metrópole): as salas usam os mesmos materiais da rua e não se vê o
		// lado de fora, então os materiais aparecem secos; os valores reais continuam e voltam ao sair
		const float Out = bInside ? 0.f : 1.f;
		UKismetMaterialLibrary::SetScalarParameterValue(W, WeatherMPC, TEXT("Wetness"), Wetness * Out);
		UKismetMaterialLibrary::SetScalarParameterValue(W, WeatherMPC, TEXT("PuddleAmount"), Puddles * Out);
		UKismetMaterialLibrary::SetScalarParameterValue(W, WeatherMPC, TEXT("SnowAmount"), SnowCover * Out);
		UKismetMaterialLibrary::SetScalarParameterValue(W, WeatherMPC, TEXT("WindIntensity"), Wind ? Wind->GetCurrentIntensity() : Current.Wind);
		UKismetMaterialLibrary::SetScalarParameterValue(W, WeatherMPC, TEXT("DustIntensity"), Current.Dust);
		UKismetMaterialLibrary::SetScalarParameterValue(W, WeatherMPC, TEXT("FogIntensity"), FMath::Clamp(Current.FogMultiplier / 18.f, 0.f, 1.f));
		UKismetMaterialLibrary::SetScalarParameterValue(W, WeatherMPC, TEXT("CloudCoverage"), Current.CloudCoverage);
	}
}

void UEZWeatherSubsystem::UpdatePrecipitation(float DeltaTime)
{
	UWorld* World = GetWorld();
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(World, 0);
	if (!Cam)
	{
		return;
	}
	const bool bInside = AEZAmbientZone::IsPlayerSheltered(this);
	const FVector C = Cam->GetCameraLocation();
	if (!FxAnchor)
	{
		FActorSpawnParameters P;
		P.ObjectFlags |= RF_Transient;
		FxAnchor = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform(C), P);
		USceneComponent* Root = NewObject<USceneComponent>(FxAnchor, TEXT("Raiz"));
		FxAnchor->SetRootComponent(Root);
		Root->RegisterComponent();
		auto Make = [this, World](const TCHAR* Path, const FVector& Offset) -> UParticleSystemComponent*
		{
			UParticleSystem* Sys = LoadObject<UParticleSystem>(nullptr, Path);
			if (!Sys)
			{
				return nullptr;
			}
			UParticleSystemComponent* Comp = UGameplayStatics::SpawnEmitterAttached(Sys, FxAnchor->GetRootComponent(), NAME_None,
				Offset, FRotator::ZeroRotator, EAttachLocation::KeepRelativeOffset, false, EPSCPoolMethod::None, false);
			if (Comp)
			{
				Comp->bAutoDestroy = false;
				Comp->DeactivateImmediate();
			}
			return Comp;
		};
		// até 4 emissores de chuva em volta da câmera (intensidade = quantos estão ligados)
		const FVector Off[MaxRainEmitters] = {FVector(0, 0, 600), FVector(900, 400, 600), FVector(-600, 900, 600), FVector(300, -900, 600)};
		for (int32 I = 0; I < MaxRainEmitters; ++I)
		{
			if (UParticleSystemComponent* R = Make(RainFx, Off[I]))
			{
				RainComps.Add(R);
			}
		}
		SplashComp = Make(SplashFx, FVector(0, 0, 0));
		SnowComp = Make(SnowFx, FVector(0, 0, 500));
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, RainSound))
		{
			RainAudio = UGameplayStatics::CreateSound2D(World, S, 0.f, 1.f, 0.f, nullptr, true, false);
		}
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, WindSound))
		{
			WindAudio = UGameplayStatics::CreateSound2D(World, S, 0.f, 1.f, 0.f, nullptr, true, false);
		}
	}
	// vento forte (som em loop): começa acima da brisa e sobe até a tempestade/nevasca; abafado em interiores
	if (WindAudio)
	{
		const UEZWindSubsystem* W = World->GetSubsystem<UEZWindSubsystem>();
		const float I = W ? W->GetCurrentIntensity() : Current.Wind;
		const float Vol = FMath::Clamp((I - 1.2f) / 3.8f, 0.f, 1.f) * 0.7f * (bInside ? 0.2f : 1.f);
		if (Vol > 0.01f && !WindAudio->IsPlaying())
		{
			WindAudio->Play();
		}
		WindAudio->SetVolumeMultiplier(FMath::Max(Vol, 0.001f));
		if (Vol <= 0.01f && WindAudio->IsPlaying())
		{
			WindAudio->Stop();
		}
	}
	// segue a câmera; com vento a chuva inclina na direção dele
	const UEZWindSubsystem* Wind = World->GetSubsystem<UEZWindSubsystem>();
	const float Tilt = FMath::Clamp((Wind ? Wind->GetCurrentIntensity() : 1.f) * 6.f, 0.f, 28.f);
	const float Yaw = Wind ? Wind->GetWindDirection().Rotation().Yaw : 0.f;
	FxAnchor->SetActorLocationAndRotation(C, FRotator(0.f, Yaw, Tilt));

	// qualidade: Baixo 1 emissor, Médio 2, Alto 3, Ultra 4 (a chuva fraca usa 1 em todos)
	const int32 MaxOn = FMath::Min(RainComps.Num(), GetQualityLevel() + 1);
	const int32 RainOn = bInside ? 0 : FMath::Clamp(FMath::CeilToInt(Current.Rain * MaxOn - 0.05f), 0, MaxOn);
	for (int32 I = 0; I < RainComps.Num(); ++I)
	{
		UParticleSystemComponent* R = RainComps[I];
		const bool bOn = I < RainOn;
		if (R && bOn != R->IsActive())
		{
			bOn ? R->Activate(true) : R->Deactivate();
		}
	}
	if (SplashComp)
	{
		const bool bOn = !bInside && Current.Rain > 0.3f && GetQualityLevel() >= 1;
		if (bOn != SplashComp->IsActive())
		{
			bOn ? SplashComp->Activate(true) : SplashComp->Deactivate();
		}
		// respingos no chão: põe o emissor no chão debaixo da câmera
		FHitResult Hit;
		if (World->LineTraceSingleByChannel(Hit, C, C - FVector(0, 0, 5000), ECC_Visibility))
		{
			SplashComp->SetWorldLocation(Hit.ImpactPoint);
		}
	}
	if (SnowComp)
	{
		const bool bOn = !bInside && Current.Snow > 0.05f;
		if (bOn != SnowComp->IsActive())
		{
			bOn ? SnowComp->Activate(true) : SnowComp->Deactivate();
		}
	}
	if (RainAudio)
	{
		const float Vol = Current.Rain * (bInside ? 0.25f : 1.f);   // dentro: chuva abafada
		if (Vol > 0.01f && !RainAudio->IsPlaying())
		{
			RainAudio->Play();
		}
		RainAudio->SetVolumeMultiplier(FMath::Max(Vol, 0.001f));
		if (Vol <= 0.01f && RainAudio->IsPlaying())
		{
			RainAudio->Stop();
		}
	}
}

void UEZWeatherSubsystem::UpdateLightning(float DeltaTime)
{
	FlashLeft = FMath::Max(0.f, FlashLeft - DeltaTime);
	if (Current.Lightning < 0.5f || AEZAmbientZone::IsPlayerSheltered(this))
	{
		return;
	}
	const double Now = GetWorld()->GetTimeSeconds();
	if (Now >= NextLightning)
	{
		// intervalos irregulares e nunca seguidos demais (conforto visual); 70 % com raio visível, 30 % só clarão nas nuvens
		NextLightning = Now + FMath::FRandRange(6.f, 18.f) / FMath::Max(0.5f, Current.Lightning);
		TriggerLightning(-1.f, FMath::FRand() < 0.7f);
	}
}

void UEZWeatherSubsystem::TriggerLightning(float DistanceMeters, bool bBolt, float RelativeYaw)
{
	UWorld* World = GetWorld();
	const APlayerCameraManager* Cam = World ? UGameplayStatics::GetPlayerCameraManager(World, 0) : nullptr;
	if (!Cam)
	{
		return;
	}
	++LightningCount;
	// distância: mais raios longe que perto; direção: 65 % dentro de ±70° da câmera (o jogador vê a maioria)
	const float Dist = DistanceMeters > 0.f ? DistanceMeters
		: FMath::Lerp(BoltMinDistance, BoltMaxDistance, FMath::Pow(FMath::FRand(), 0.7f));
	const float Yaw = Cam->GetCameraRotation().Yaw + (FMath::Abs(RelativeYaw) <= 180.f ? RelativeYaw
		: (FMath::FRand() < 0.65f ? FMath::FRandRange(-70.f, 70.f) : FMath::FRandRange(-180.f, 180.f)));
	const FVector C = Cam->GetCameraLocation();
	const FVector Dir = FRotator(0.f, Yaw, 0.f).Vector();
	FVector Ground = C + Dir * Dist * 100.f;
	FHitResult Hit;
	if (World->LineTraceSingleByChannel(Hit, Ground + FVector(0, 0, 300000.f), Ground - FVector(0, 0, 300000.f), ECC_Visibility))
	{
		Ground = Hit.ImpactPoint;
	}
	else
	{
		Ground.Z = C.Z - 500.f;
	}
	FlashStrength = FMath::Lerp(1.2f, 0.5f, FMath::Clamp((Dist - BoltMinDistance) / (BoltMaxDistance - BoltMinDistance), 0.f, 1.f));
	FlashLeft = 0.6f;     // o Apply roda a cada quadro enquanto o clarão dura
	bBoltFlash = false;
	if (bBolt && GetQualityLevel() >= 0)
	{
		// nuvem a 1,6–2,2 km acima do impacto, topo um pouco deslocado; espessura cresce com a distância (visível longe)
		const float H = FMath::FRandRange(160000.f, 220000.f);
		const FVector Top = Ground + FVector(FMath::FRandRange(-0.2f, 0.2f) * H, FMath::FRandRange(-0.2f, 0.2f) * H, H);
		FActorSpawnParameters P;
		P.ObjectFlags |= RF_Transient;
		P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (AEZLightningBolt* B = World->SpawnActor<AEZLightningBolt>(AEZLightningBolt::StaticClass(), FTransform(Ground), P))
		{
			// raio do canal ~0,25 cm por metro de distância (1,75 m a 700 m, 7,5 m a 3 km): fino no teste com 0,12
			B->Strike(Top, Ground, FMath::Clamp(Dist * 0.25f, 120.f, 900.f), Dist < 1200.f, FMath::Rand());
			Bolt = B;
			bBoltFlash = true;
			++BoltCount;
		}
	}
	LastStrikeDistance = Dist;
	LastThunderDelay = Dist / SoundSpeed;
	// o som viaja a 343 m/s: o trovão chega depois do clarão (1,5 s a 500 m, 10 s a 3,5 km)
	FTimerHandle Handle;
	World->GetTimerManager().SetTimer(Handle, FTimerDelegate::CreateWeakLambda(this, [this, Dist]() { PlayThunder(Dist); }),
		LastThunderDelay, false);
	UE_LOG(LogEclipseZero, Log, TEXT("Clima: relâmpago %d %s a %.0f m; trovão em %.1f s."), LightningCount,
		bBolt ? TEXT("com raio") : TEXT("nas nuvens"), Dist, LastThunderDelay);
}

void UEZWeatherSubsystem::PlayThunder(float DistanceMeters)
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	// perto: estalo seco com eco; longe: ribombo grave e longo; volume cai com a distância; abafado em interiores
	const bool bNear = DistanceMeters < 1200.f;
	USoundBase* S = LoadObject<USoundBase>(nullptr, bNear ? ThunderNearSound : ThunderFarSound);
	if (!S)
	{
		return;
	}
	const float Far = FMath::Clamp((DistanceMeters - BoltMinDistance) / (BoltMaxDistance - BoltMinDistance), 0.f, 1.f);
	const float Vol = FMath::Lerp(1.f, 0.45f, Far) * (AEZAmbientZone::IsPlayerSheltered(this) ? 0.35f : 1.f);
	UGameplayStatics::PlaySound2D(World, S, Vol, FMath::FRandRange(0.88f, 1.08f));
	++ThunderCount;
}

void UEZWeatherSubsystem::ChooseNextAutomatic()
{
	UWorld* World = GetWorld();
	NextAutoChange = World->GetTimeSeconds() + FMath::FRandRange(90.f, 240.f);
	if (TransitionTime < TransitionDuration)
	{
		return;
	}
	// transições naturais (limpo → nublado → chuva → tempestade …), filtradas pelo perfil da região
	static const TMap<EEZWeather, TArray<EEZWeather>> Proximos = {
		{EEZWeather::Clear, {EEZWeather::PartlyCloudy, EEZWeather::LightFog, EEZWeather::Duststorm}},
		{EEZWeather::PartlyCloudy, {EEZWeather::Clear, EEZWeather::Cloudy, EEZWeather::Duststorm}},
		{EEZWeather::Cloudy, {EEZWeather::PartlyCloudy, EEZWeather::Overcast, EEZWeather::LightRain}},
		{EEZWeather::Overcast, {EEZWeather::Cloudy, EEZWeather::LightRain, EEZWeather::ModerateRain, EEZWeather::LightSnow}},
		{EEZWeather::LightFog, {EEZWeather::DenseFog, EEZWeather::Clear, EEZWeather::PartlyCloudy}},
		{EEZWeather::DenseFog, {EEZWeather::LightFog, EEZWeather::Overcast}},
		{EEZWeather::LightRain, {EEZWeather::ModerateRain, EEZWeather::Cloudy}},
		{EEZWeather::ModerateRain, {EEZWeather::HeavyRain, EEZWeather::LightRain, EEZWeather::Storm}},
		{EEZWeather::HeavyRain, {EEZWeather::Storm, EEZWeather::ModerateRain}},
		{EEZWeather::Storm, {EEZWeather::Thunderstorm, EEZWeather::ModerateRain}},
		{EEZWeather::Thunderstorm, {EEZWeather::Storm, EEZWeather::HeavyRain}},
		{EEZWeather::LightSnow, {EEZWeather::Blizzard, EEZWeather::Overcast}},
		{EEZWeather::Blizzard, {EEZWeather::LightSnow}},
		{EEZWeather::Duststorm, {EEZWeather::Clear, EEZWeather::PartlyCloudy, EEZWeather::Cloudy}},
	};
	TArray<EEZWeather> Opcoes;
	if (const TArray<EEZWeather>* L = Proximos.Find(Target))
	{
		for (EEZWeather W : *L)
		{
			if (AllowedWeathers.Num() == 0 || AllowedWeathers.Contains(W))
			{
				Opcoes.Add(W);
			}
		}
	}
	if (Opcoes.Num() == 0 && AllowedWeathers.Num() > 0)
	{
		Opcoes = AllowedWeathers;
	}
	if (Opcoes.Num() > 0)
	{
		SetWeather(Opcoes[FMath::RandRange(0, Opcoes.Num() - 1)], FMath::FRandRange(25.f, 45.f));
	}
}

int32 UEZWeatherSubsystem::GetActivePrecipitation() const
{
	int32 N = 0;
	for (const UParticleSystemComponent* R : RainComps)
	{
		N += (R && R->IsActive()) ? 1 : 0;
	}
	N += (SnowComp && SnowComp->IsActive()) ? 10 : 0;
	return N;
}

int32 UEZWeatherSubsystem::GetQualityLevel() const
{
	return QualityOverride >= 0 ? QualityOverride : FMath::Clamp(Scalability::GetQualityLevels().EffectsQuality, 0, 3);
}

FString UEZWeatherSubsystem::GetCurrentRegionName() const
{
	const AEZWeatherRegion* R = CurrentRegion.Get();
	return R ? (R->PlaceName.IsEmpty() ? R->Profile.ToString() : R->PlaceName.ToString()) + TEXT(" (") + R->Profile.ToString() + TEXT(")") : FString();
}

void UEZWeatherSubsystem::UpdateRegion()
{
	UWorld* World = GetWorld();
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(World, 0);
	if (!Cam)
	{
		return;
	}
	// região mais próxima, medida em raios (uma região grande "alcança" mais longe); fora de todas vale a mais próxima
	const FVector2D P(Cam->GetCameraLocation());
	AEZWeatherRegion* Best = nullptr;
	float BestD = TNumericLimits<float>::Max();
	for (TActorIterator<AEZWeatherRegion> It(World); It; ++It)
	{
		const float D = FVector2D::Distance(P, FVector2D(It->GetActorLocation())) / FMath::Max(1000.f, It->Radius);
		if (D < BestD)
		{
			BestD = D;
			Best = *It;
		}
	}
	if (!Best || Best == CurrentRegion.Get())
	{
		return;
	}
	CurrentRegion = Best;
	AllowedWeathers = Best->GetWeathers();
	TArray<EEZWeather> Tmp;
	EEZWeather Preferred = Best->PreferredWeather;
	if (Best->AllowedWeathers.Num() == 0)
	{
		AEZWeatherRegion::GetProfile(Best->Profile, Tmp, Preferred);
	}
	UE_LOG(LogEclipseZero, Log, TEXT("Clima: região %s, %d climas permitidos."), *GetCurrentRegionName(), AllowedWeathers.Num());
	// o clima atual não existe aqui (neve no deserto…): muda devagar para o clima típico da região
	const bool bTipico = AllowedWeathers.Contains(Preferred) && Target != Preferred && FMath::FRand() < 0.6f;
	if (bAutomatic && AllowedWeathers.Num() > 0 && (!AllowedWeathers.Contains(Target) || bTipico))
	{
		SetWeather(AllowedWeathers.Contains(Preferred) ? Preferred : AllowedWeathers[0], 40.f);
		NextAutoChange = World->GetTimeSeconds() + FMath::FRandRange(90.f, 240.f);
	}
}
