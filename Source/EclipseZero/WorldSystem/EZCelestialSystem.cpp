#include "WorldSystem/EZCelestialSystem.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EclipseZero.h"
#include "Engine/CollisionProfile.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "WorldSystem/EZOrbitalConfig.h"
#include "WorldSystem/EZWeatherSubsystem.h"
#include "WorldSystem/EZWorldClock.h"
#if WITH_EDITOR
#include "Editor.h"
#include "LevelEditorViewport.h"
#endif

namespace
{
	constexpr double KmToCm = 100000.0;
	const TCHAR* ComponentPrefix = TEXT("Celeste_");

	double Smooth(double A, double B, double X)
	{
		if (FMath::IsNearlyEqual(A, B))
		{
			return X < A ? 0.0 : 1.0;
		}
		const double T = FMath::Clamp((X - A) / (B - A), 0.0, 1.0);
		return T * T * (3.0 - 2.0 * T);
	}

	/** Ponto da elipse de Kepler no plano orbital (foco na origem) no instante Hours. A = semieixo maior. */
	FVector OrbitPlanePoint(const FEZCelestialBodyDef& D, double Hours, double A)
	{
		const double Ecc = FMath::Clamp(static_cast<double>(D.Eccentricity), 0.0, 0.9);
		double M = FMath::DegreesToRadians(static_cast<double>(D.StartAnomalyDeg));
		if (!FMath::IsNearlyZero(D.OrbitPeriodHours))
		{
			M += UE_DOUBLE_TWO_PI * FMath::Fmod(Hours / D.OrbitPeriodHours, 1.0);
		}
		M = FMath::UnwindRadians(M);
		double E = M + Ecc * FMath::Sin(M);   // equação de Kepler (Newton)
		for (int32 I = 0; I < 8; ++I)
		{
			E -= (E - Ecc * FMath::Sin(E) - M) / (1.0 - Ecc * FMath::Cos(E));
		}
		const double Nu = 2.0 * FMath::Atan2(FMath::Sqrt(1.0 + Ecc) * FMath::Sin(E * 0.5), FMath::Sqrt(1.0 - Ecc) * FMath::Cos(E * 0.5));
		const double R = A * (1.0 - Ecc * FMath::Cos(E));
		return FVector(R * FMath::Cos(Nu), R * FMath::Sin(Nu), 0.0);
	}

	/** Plano orbital: Rz(nó) · Rx(inclinação) · Rz(periastro). */
	FQuat OrbitFrame(const FEZCelestialBodyDef& D)
	{
		return FQuat(FVector::UpVector, FMath::DegreesToRadians(static_cast<double>(D.AscendingNodeDeg)))
			* FQuat(FVector::ForwardVector, FMath::DegreesToRadians(static_cast<double>(D.InclinationDeg)))
			* FQuat(FVector::UpVector, FMath::DegreesToRadians(static_cast<double>(D.PeriapsisDeg)));
	}

	/** Eixo de rotação: tomba AxialTiltDeg em volta da linha dos nós. O equador (anéis, luas) segue este eixo. */
	FQuat TiltFrame(const FEZCelestialBodyDef& D)
	{
		return FQuat(FVector::UpVector, FMath::DegreesToRadians(static_cast<double>(D.AscendingNodeDeg)))
			* FQuat(FVector::ForwardVector, FMath::DegreesToRadians(static_cast<double>(D.AxialTiltDeg)));
	}

	double ElevationDeg(const FVector& Dir)
	{
		return FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(Dir.Z, -1.0, 1.0)));
	}

#if !UE_BUILD_SHIPPING
	// Comandos de teste: ez.celeste.velocidade <x>, ez.celeste.horas <h>, ez.celeste.info, ez.celeste.teste [h] [passo]
	template <typename F>
	void ForEachSky(UWorld* World, F&& Fn)
	{
		if (!World)
		{
			return;
		}
		int32 N = 0;
		for (TActorIterator<AEZCelestialSystem> It(World); It; ++It)
		{
			Fn(**It);
			++N;
		}
		if (N == 0)
		{
			UE_LOG(LogEclipseZero, Warning, TEXT("ez.celeste: nenhum AEZCelestialSystem neste mundo (%s)."), *World->GetName());
		}
	}

	FAutoConsoleCommandWithWorldAndArgs GEZCelesteVelocidade(TEXT("ez.celeste.velocidade"),
		TEXT("ez.celeste.velocidade <x>: multiplica a passagem do tempo do céu (1 = normal; -1 volta ao DA)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
		{
			const float X = A.Num() > 0 ? FCString::Atof(*A[0]) : 1.f;
			ForEachSky(W, [X](AEZCelestialSystem& S)
			{
				S.SetTimeScale(X);
				UE_LOG(LogEclipseZero, Display, TEXT("Céu orbital: velocidade %.2fx"), S.GetTimeScale());
			});
		}));
	FAutoConsoleCommandWithWorldAndArgs GEZCelesteHoras(TEXT("ez.celeste.horas"),
		TEXT("ez.celeste.horas <h>: põe o céu no instante h (horas de jogo)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
		{
			const float H = A.Num() > 0 ? FCString::Atof(*A[0]) : 0.f;
			ForEachSky(W, [H](AEZCelestialSystem& S) { S.SetSkyHours(H); });
		}));
	FAutoConsoleCommandWithWorldAndArgs GEZCelesteInfo(TEXT("ez.celeste.info"),
		TEXT("ez.celeste.info: direção, elevação e tamanho de cada corpo agora"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
		{
			ForEachSky(W, [](AEZCelestialSystem& S) { S.DescribeSky(); });
		}));
	FAutoConsoleCommandWithWorldAndArgs GEZCelesteTeste(TEXT("ez.celeste.teste"),
		TEXT("ez.celeste.teste [horas=240] [passo=0.05]: varre as órbitas (elevação mínima, saltos, encontros)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
		{
			const float H = A.Num() > 0 ? FCString::Atof(*A[0]) : 240.f;
			const float P = A.Num() > 1 ? FCString::Atof(*A[1]) : 0.05f;
			ForEachSky(W, [H, P](AEZCelestialSystem& S) { S.RunOrbitCheck(H, P); });
		}));
#endif
}

AEZCelestialSystem::AEZCelestialSystem()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;   // depois da câmera: o céu não treme
	SetActorEnableCollision(false);

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Raiz"));

	// Espaço celeste local: acompanha a câmera e não gira com o ator (azimute 0 = +X do mundo)
	SkyRoot = CreateDefaultSubobject<USceneComponent>(TEXT("EspacoCeleste"));
	SkyRoot->SetupAttachment(RootComponent);
	SkyRoot->SetMobility(EComponentMobility::Movable);
	SkyRoot->SetUsingAbsoluteLocation(true);
	SkyRoot->SetUsingAbsoluteRotation(true);
	SkyRoot->SetUsingAbsoluteScale(true);

	// Luz noturna do planeta principal: segunda luz direcional (índice 1 da atmosfera, sem disco solar)
	NightLight = CreateDefaultSubobject<UDirectionalLightComponent>(TEXT("LuzNoturna"));
	NightLight->SetupAttachment(RootComponent);
	NightLight->SetMobility(EComponentMobility::Movable);
	NightLight->SetUsingAbsoluteRotation(true);
	NightLight->Intensity = 0.f;
	NightLight->bAtmosphereSunLight = false;
	NightLight->AtmosphereSunLightIndex = 1;
	NightLight->AtmosphereSunDiskColorScale = FLinearColor::Black;
	NightLight->SetVisibility(false);

#if WITH_EDITORONLY_DATA
	bIsSpatiallyLoaded = false;   // o céu é do mundo inteiro
#endif
}

float AEZCelestialSystem::GetTimeScale() const
{
	if (TimeScaleOverride >= 0.f)
	{
		return TimeScaleOverride;
	}
	return Config ? Config->TimeScale : 1.f;
}

void AEZCelestialSystem::SetSkyHours(float Hours)
{
	SkyHours = Hours;
	if (UWorld* W = GetWorld(); W && !W->IsGameWorld())
	{
		EditorAccum = Hours - (Config ? Config->StartSkyHours : 0.f) - EditorSkyHours;
	}
	AppliedHours = -1.0e9;
	ApplyTransforms();
	UpdateLighting(0.f, false);
	UE_LOG(LogEclipseZero, Display, TEXT("Céu orbital: instante %.2f h"), SkyHours);
}

float AEZCelestialSystem::GetNightLightIntensity() const
{
	return NightLightNow;
}

void AEZCelestialSystem::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	UWorld* W = GetWorld();
	if (!W || W->IsGameWorld() || IsTemplate())
	{
		return;   // no jogo o céu é montado no BeginPlay
	}
	Rebuild();
}

void AEZCelestialSystem::Rebuild()
{
	UWorld* W = GetWorld();
	if (!W)
	{
		return;
	}
	if (!W->IsGameWorld())
	{
		if (!bPreviewInEditor || !Config)
		{
			Clear();
			return;
		}
		SkyHours = Config->StartSkyHours + EditorSkyHours + EditorAccum;
	}
	Build();
	FollowCamera();
}

void AEZCelestialSystem::BeginPlay()
{
	Super::BeginPlay();
	if (!Config)
	{
		UE_LOG(LogEclipseZero, Warning, TEXT("Céu orbital %s: sem DA_EZ_OrbitalConfiguration."), *GetName());
		Clear();
		return;
	}
	SkyHours = Config->StartSkyHours;
	LastClockHour = -1.f;
	if (const UEZWorldClockSubsystem* Clock = GetWorld()->GetSubsystem<UEZWorldClockSubsystem>())
	{
		LastClockHour = Clock->GetHour();
		SkyHours += LastClockHour;
	}
	Build();
	FollowCamera();
	UE_LOG(LogEclipseZero, Display, TEXT("Céu orbital: %d corpos de %s, instante %.2f h."), Runtime.Num(), *Config->GetName(), SkyHours);
}

void AEZCelestialSystem::EndPlay(const EEndPlayReason::Type Reason)
{
	Super::EndPlay(Reason);
}

void AEZCelestialSystem::Clear()
{
	TInlineComponentArray<UStaticMeshComponent*> Comps(this);
	for (UStaticMeshComponent* C : Comps)
	{
		if (IsValid(C) && C->GetName().StartsWith(ComponentPrefix))
		{
			C->DestroyComponent();
		}
	}
	Runtime.Reset();
	NightLightBody = INDEX_NONE;
	AppliedHours = -1.0e9;
}

UStaticMeshComponent* AEZCelestialSystem::MakeMesh(const FString& Name, UStaticMesh* Mesh, UMaterialInterface* Material, FEZCelestialRuntime& R)
{
	const FName Unique = MakeUniqueObjectName(this, UStaticMeshComponent::StaticClass(), FName(*(FString(ComponentPrefix) + Name)));
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this, Unique, RF_Transient | RF_TextExportTransient | RF_DuplicateTransient);
	C->CreationMethod = EComponentCreationMethod::UserConstructionScript;
	C->SetupAttachment(SkyRoot);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(Mesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	C->SetGenerateOverlapEvents(false);
	C->SetCanEverAffectNavigation(false);
	// Corpos do céu: sem sombra, sem GI, sem campo de distância e fora do ray tracing (estão a 60–300 km)
	C->CastShadow = false;
	C->bCastDynamicShadow = false;
	C->bAffectDynamicIndirectLighting = false;
	C->bAffectDistanceFieldLighting = false;
	C->bVisibleInRayTracing = false;
	C->bReceivesDecals = false;
	C->bUseAsOccluder = false;
	C->bNeverDistanceCull = true;
	if (Material)
	{
		UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(Material, this);
		C->SetMaterial(0, Mid);
		R.Mids.Add(Mid);
	}
	C->RegisterComponent();
	return C;
}

void AEZCelestialSystem::Build()
{
	Clear();
	if (!Config || !Config->SphereMesh)
	{
		if (Config)
		{
			UE_LOG(LogEclipseZero, Warning, TEXT("Céu orbital: %s sem SphereMesh."), *Config->GetName());
		}
		return;
	}
	const TArray<FEZCelestialBodyDef>& Defs = Config->Bodies;

	// Ordem: pais antes dos filhos (luas depois do planeta)
	TMap<FName, int32> RuntimeOf;
	TArray<bool> Added;
	Added.Init(false, Defs.Num());
	for (bool bProgress = true; bProgress;)
	{
		bProgress = false;
		for (int32 I = 0; I < Defs.Num(); ++I)
		{
			const FEZCelestialBodyDef& D = Defs[I];
			if (Added[I] || !D.bEnabled || D.Id.IsNone() || RuntimeOf.Contains(D.Id))
			{
				continue;
			}
			int32 ParentRt = INDEX_NONE;
			if (!D.Parent.IsNone())
			{
				const int32* P = RuntimeOf.Find(D.Parent);
				if (!P)
				{
					continue;
				}
				ParentRt = *P;
			}
			FEZCelestialRuntime& R = Runtime.AddDefaulted_GetRef();
			R.DefIndex = I;
			R.ParentRuntime = ParentRt;
			RuntimeOf.Add(D.Id, Runtime.Num() - 1);
			Added[I] = true;
			bProgress = true;
		}
	}
	for (int32 I = 0; I < Defs.Num(); ++I)
	{
		if (Defs[I].bEnabled && !Added[I])
		{
			UE_LOG(LogEclipseZero, Warning, TEXT("Céu orbital: corpo '%s' ignorado (Id vazio/repetido ou pai '%s' inexistente)."),
				*Defs[I].Id.ToString(), *Defs[I].Parent.ToString());
		}
	}

	for (int32 I = 0; I < Runtime.Num(); ++I)
	{
		FEZCelestialRuntime& R = Runtime[I];
		const FEZCelestialBodyDef& D = Defs[R.DefIndex];
		const FString Id = D.Id.ToString();
		UStaticMesh* Sphere = (D.bHighDetailMesh && Config->SphereMeshHigh) ? Config->SphereMeshHigh.Get() : Config->SphereMesh.Get();
		R.Surface = MakeMesh(Id, Sphere, D.SurfaceMaterial, R);
		if (D.AtmosphereMaterial)
		{
			R.Atmosphere = MakeMesh(Id + TEXT("_Atmosfera"), Config->SphereMesh, D.AtmosphereMaterial, R);
			R.Atmosphere->SetTranslucentSortPriority(0);
		}
		if (D.RingMaterial && Config->RingMesh)
		{
			R.Ring = MakeMesh(Id + TEXT("_Anel"), Config->RingMesh, D.RingMaterial, R);
			R.Ring->SetTranslucentSortPriority(1);   // o anel por cima do halo
		}
		if (D.bLightsTheNight && NightLightBody == INDEX_NONE)
		{
			NightLightBody = I;
		}
	}

	NightLight->SetCastShadows(Config->bNightLightShadows);
	NightLight->SetAtmosphereSunLight(Config->bNightLightInAtmosphere);
	NightLight->SetLightColor(Config->NightLightColor);

	ApplyTransforms();
	UpdateLighting(0.f, true);
}

void AEZCelestialSystem::ComputePositions(double Hours, TArray<FVector>& Out) const
{
	Out.SetNum(Runtime.Num());
	if (!Config)
	{
		return;
	}
	const double Az = FMath::DegreesToRadians(static_cast<double>(Config->CenterAzimuthDeg));
	const double El = FMath::DegreesToRadians(static_cast<double>(Config->CenterElevationDeg));
	const FVector Center = FVector(FMath::Cos(El) * FMath::Cos(Az), FMath::Cos(El) * FMath::Sin(Az), FMath::Sin(El))
		* (static_cast<double>(Config->CenterDistanceKm) * KmToCm);
	for (int32 I = 0; I < Runtime.Num(); ++I)
	{
		const FEZCelestialRuntime& R = Runtime[I];
		const FEZCelestialBodyDef& D = Config->Bodies[R.DefIndex];
		if (R.ParentRuntime == INDEX_NONE)
		{
			// planeta: elipse em volta do centro orbital, em km
			Out[I] = Center + OrbitFrame(D).RotateVector(OrbitPlanePoint(D, Hours, D.SemiMajorAxis * KmToCm));
		}
		else
		{
			// lua: elipse no equador do pai, em raios do pai
			const FEZCelestialBodyDef& P = Config->Bodies[Runtime[R.ParentRuntime].DefIndex];
			const double A = static_cast<double>(D.SemiMajorAxis) * P.RadiusKm * KmToCm;
			Out[I] = Out[R.ParentRuntime] + (TiltFrame(P) * OrbitFrame(D)).RotateVector(OrbitPlanePoint(D, Hours, A));
		}
	}
}

void AEZCelestialSystem::ApplyTransforms()
{
	if (!Config || Runtime.Num() == 0 || SkyHours == AppliedHours)
	{
		return;
	}
	AppliedHours = SkyHours;
	TArray<FVector> Pos;
	ComputePositions(SkyHours, Pos);
	const double SphereR = FMath::Max(1.0, static_cast<double>(Config->SphereMeshRadiusCm));
	const double RingR = FMath::Max(1.0, static_cast<double>(Config->RingMeshOuterRadiusCm));
	for (int32 I = 0; I < Runtime.Num(); ++I)
	{
		FEZCelestialRuntime& R = Runtime[I];
		const FEZCelestialBodyDef& D = Config->Bodies[R.DefIndex];
		R.LocalPos = Pos[I];
		const double RadiusCm = D.RadiusKm * KmToCm;
		const FQuat Tilt = TiltFrame(D);
		double Spin = 0.0;
		if (!FMath::IsNearlyZero(D.RotationPeriodHours))
		{
			Spin = UE_DOUBLE_TWO_PI * FMath::Fmod(SkyHours / D.RotationPeriodHours, 1.0);
		}
		const double S = RadiusCm / SphereR;
		if (R.Surface)
		{
			R.Surface->SetRelativeTransform(FTransform(Tilt * FQuat(FVector::UpVector, Spin), Pos[I], FVector(S)));
		}
		if (R.Atmosphere)
		{
			R.Atmosphere->SetRelativeTransform(FTransform(Tilt, Pos[I], FVector(S * D.AtmosphereScale)));
		}
		if (R.Ring)
		{
			const double RS = D.RingOuter * RadiusCm / RingR;
			R.Ring->SetRelativeTransform(FTransform(Tilt, Pos[I], FVector(RS)));
		}
	}
}

ADirectionalLight* AEZCelestialSystem::FindSun()
{
	if (Sun.IsValid())
	{
		return Sun.Get();
	}
	// o mesmo critério do clima: a luz direcional móvel mais forte (a que o relógio do mundo gira)
	ADirectionalLight* Best = nullptr;
	float BestIntensity = -1.f;
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
	{
		const UDirectionalLightComponent* L = Cast<UDirectionalLightComponent>(It->GetLightComponent());
		if (L && L->Mobility == EComponentMobility::Movable && L->Intensity > BestIntensity)
		{
			Best = *It;
			BestIntensity = L->Intensity;
		}
	}
	Sun = Best;
	return Best;
}

void AEZCelestialSystem::UpdateLighting(float DeltaSeconds, bool bSnap)
{
	if (!Config)
	{
		return;
	}
	// Sol: direção para o sol e noite pela elevação (crepúsculo entre -6° e 4°)
	FVector SunDir = FVector::UpVector;
	if (const ADirectionalLight* SunActor = FindSun())
	{
		SunDir = -SunActor->GetActorForwardVector();
	}
	Night = 1.f - static_cast<float>(Smooth(-6.0, 4.0, ElevationDeg(SunDir)));

	// Clima: some com o céu fechado, devagar
	float Target = 1.f;
	UWorld* W = GetWorld();
	if (W && W->IsGameWorld())
	{
		if (const UEZWeatherSubsystem* Weather = W->GetSubsystem<UEZWeatherSubsystem>())
		{
			const FEZWeatherState St = Weather->GetCurrentState();
			const float Cover = FMath::Max(St.CloudCoverage, St.StormClouds);
			Target = FMath::Lerp(1.f, Config->MinVisibility, static_cast<float>(Smooth(Config->WeatherHideStart, Config->WeatherHideFull, Cover)));
		}
	}
	Visibility = bSnap ? Target
		: Visibility + (Target - Visibility) * (1.f - FMath::Exp(-DeltaSeconds / FMath::Max(0.1f, Config->VisibilityBlendSeconds)));

	const FLinearColor SunParam(SunDir.X, SunDir.Y, SunDir.Z, 0.f);
	for (const FEZCelestialRuntime& R : Runtime)
	{
		const FEZCelestialBodyDef& D = Config->Bodies[R.DefIndex];
		for (UMaterialInstanceDynamic* M : R.Mids)
		{
			if (!M)
			{
				continue;
			}
			M->SetScalarParameterValue(TEXT("Noite"), Night);
			M->SetScalarParameterValue(TEXT("Visibilidade"), Visibility);
			M->SetScalarParameterValue(TEXT("BrilhoNoturno"), D.NightGlow);
			M->SetVectorParameterValue(TEXT("DirecaoSol"), SunParam);
			M->SetScalarParameterValue(TEXT("Escala"), D.AtmosphereScale);   // perfil do halo (casca da atmosfera)
			if (D.RingOuter > KINDA_SMALL_NUMBER)
			{
				M->SetScalarParameterValue(TEXT("RaioInterno"), D.RingInner / D.RingOuter);
			}
		}
	}

	// Luz noturna: vem do planeta principal, cresce com a fase (fração iluminada) e apaga perto do horizonte
	float Intensity = 0.f;
	if (Runtime.IsValidIndex(NightLightBody))
	{
		const FVector P = Runtime[NightLightBody].LocalPos.GetSafeNormal();
		if (!P.IsNearlyZero())
		{
			const float ElevF = static_cast<float>(Smooth(0.0, FMath::Max(0.1f, Config->NightLightFadeElevationDeg), ElevationDeg(P)));
			const float Lit = 0.5f * (1.f - static_cast<float>(FVector::DotProduct(SunDir, P)));
			Intensity = Config->NightLightIntensity * Night * Visibility * ElevF * (0.35f + 0.65f * Lit);
			NightLight->SetWorldRotation((-P).Rotation());
		}
	}
	NightLightNow = Intensity;
	const bool bOn = Intensity > 0.002f;
	if (bOn)
	{
		NightLight->SetIntensity(Intensity);
	}
	if (NightLight->IsVisible() != bOn)
	{
		NightLight->SetVisibility(bOn);
	}
}

void AEZCelestialSystem::FollowCamera()
{
	UWorld* W = GetWorld();
	if (!W || !SkyRoot)
	{
		return;
	}
	FVector Cam;
	bool bHas = false;
	if (W->IsGameWorld())
	{
		if (const APlayerCameraManager* Pcm = UGameplayStatics::GetPlayerCameraManager(this, 0))
		{
			Cam = Pcm->GetCameraLocation();
			bHas = true;
		}
	}
#if WITH_EDITOR
	else if (GCurrentLevelEditingViewportClient && GCurrentLevelEditingViewportClient->GetWorld() == W)
	{
		Cam = GCurrentLevelEditingViewportClient->GetViewLocation();
		bHas = true;
	}
#endif
	if (bHas && FVector::DistSquared(Cam, SkyRoot->GetComponentLocation()) > 10000.0)   // 1 m
	{
		SkyRoot->SetWorldLocation(Cam);
	}
}

void AEZCelestialSystem::AdvanceTime(float DeltaSeconds)
{
	UWorld* W = GetWorld();
	if (!W)
	{
		return;
	}
	if (!W->IsGameWorld())
	{
		EditorAccum += static_cast<double>(DeltaSeconds) * EditorHoursPerSecond;
		SkyHours = (Config ? Config->StartSkyHours : 0.f) + EditorSkyHours + EditorAccum;
		return;
	}
	// Jogo: o céu anda com o relógio do mundo (a hora volta a 0 todo dia), vezes a velocidade do céu
	double Delta = 0.0;
	if (const UEZWorldClockSubsystem* Clock = W->GetSubsystem<UEZWorldClockSubsystem>())
	{
		const float H = Clock->GetHour();
		if (LastClockHour >= 0.f)
		{
			Delta = FMath::Fmod(static_cast<double>(H) - LastClockHour + 24.0, 24.0);
		}
		LastClockHour = H;
	}
	else if (!W->IsPaused())
	{
		Delta = DeltaSeconds * 24.0 / 600.0;
	}
	SkyHours += Delta * GetTimeScale();
}

void AEZCelestialSystem::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UWorld* W = GetWorld();
	if (!Config || !W || Runtime.Num() == 0 || (!W->IsGameWorld() && !bPreviewInEditor))
	{
		return;
	}
	FollowCamera();
	AdvanceTime(DeltaSeconds);

	OrbitTimer += DeltaSeconds;
	if (Config->OrbitUpdateHz <= 0.f || OrbitTimer >= 1.f / Config->OrbitUpdateHz)
	{
		OrbitTimer = 0.f;
		ApplyTransforms();
	}
	MaterialTimer += DeltaSeconds;
	if (MaterialTimer >= 1.f / FMath::Max(0.5f, Config->MaterialUpdateHz))
	{
		UpdateLighting(MaterialTimer, false);
		MaterialTimer = 0.f;
	}
}

int32 AEZCelestialSystem::FindRuntime(FName Id) const
{
	if (!Config)
	{
		return INDEX_NONE;
	}
	for (int32 I = 0; I < Runtime.Num(); ++I)
	{
		if (Config->Bodies[Runtime[I].DefIndex].Id == Id)
		{
			return I;
		}
	}
	return INDEX_NONE;
}

bool AEZCelestialSystem::GetBodyView(FName Id, FVector& Direction, float& ElevationDegOut, float& AngularDiameterDeg) const
{
	const int32 I = FindRuntime(Id);
	if (I == INDEX_NONE)
	{
		return false;
	}
	const double Dist = Runtime[I].LocalPos.Size();
	Direction = Runtime[I].LocalPos.GetSafeNormal();
	ElevationDegOut = static_cast<float>(ElevationDeg(Direction));
	AngularDiameterDeg = Dist > 1.0
		? static_cast<float>(FMath::RadiansToDegrees(2.0 * FMath::Atan(Config->Bodies[Runtime[I].DefIndex].RadiusKm * KmToCm / Dist)))
		: 0.f;
	return true;
}

FString AEZCelestialSystem::DescribeSky() const
{
	FString Out = FString::Printf(TEXT("Céu orbital: instante %.2f h, velocidade %.2fx, noite %.2f, visibilidade %.2f, luz noturna %.3f lx\n"),
		SkyHours, GetTimeScale(), Night, Visibility, NightLightNow);
	if (Config)
	{
		for (const FEZCelestialRuntime& R : Runtime)
		{
			const FEZCelestialBodyDef& D = Config->Bodies[R.DefIndex];
			FVector Dir;
			float El = 0.f, Diam = 0.f;
			GetBodyView(D.Id, Dir, El, Diam);
			const float Az = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X));
			Out += FString::Printf(TEXT("  %-14s azimute %6.1f°  elevação %5.1f°  diâmetro %5.2f°  distância %6.1f km%s\n"),
				*D.Id.ToString(), Az, El, Diam, R.LocalPos.Size() / KmToCm, R.ParentRuntime != INDEX_NONE ? TEXT("  (lua)") : TEXT(""));
		}
	}
	TArray<FString> Lines;
	Out.ParseIntoArrayLines(Lines);
	for (const FString& L : Lines)
	{
		UE_LOG(LogEclipseZero, Display, TEXT("%s"), *L);
	}
	return Out;
}

FString AEZCelestialSystem::RunOrbitCheck(float Hours, float StepHours) const
{
	if (!Config || Runtime.Num() == 0)
	{
		UE_LOG(LogEclipseZero, Warning, TEXT("Teste orbital: sem corpos."));
		return TEXT("sem corpos");
	}
	StepHours = FMath::Max(0.001f, StepHours);
	const int32 N = Runtime.Num();
	const int32 Steps = FMath::Clamp(FMath::CeilToInt(Hours / StepHours), 1, 2000000);
	TArray<float> MinEl, MaxJump, MinDiam, MaxDiam;
	MinEl.Init(90.f, N);
	MaxJump.Init(0.f, N);
	MinDiam.Init(180.f, N);
	MaxDiam.Init(0.f, N);
	int32 Hits = 0;
	FString FirstHit;
	bool bNaN = false;
	TArray<FVector> Prev, Cur;
	for (int32 S = 0; S <= Steps; ++S)
	{
		const double T = SkyHours + S * static_cast<double>(StepHours);
		ComputePositions(T, Cur);
		for (int32 I = 0; I < N; ++I)
		{
			const FVector& P = Cur[I];
			if (P.ContainsNaN())
			{
				bNaN = true;
				continue;
			}
			const double Dist = FMath::Max(1.0, P.Size());
			const FVector Dir = P / Dist;
			const double RI = Config->Bodies[Runtime[I].DefIndex].RadiusKm * KmToCm;
			MinEl[I] = FMath::Min(MinEl[I], static_cast<float>(ElevationDeg(Dir)));
			const float Diam = static_cast<float>(FMath::RadiansToDegrees(2.0 * FMath::Atan(RI / Dist)));
			MinDiam[I] = FMath::Min(MinDiam[I], Diam);
			MaxDiam[I] = FMath::Max(MaxDiam[I], Diam);
			if (S > 0)
			{
				const double Cos = FMath::Clamp(FVector::DotProduct(Dir, Prev[I].GetSafeNormal()), -1.0, 1.0);
				MaxJump[I] = FMath::Max(MaxJump[I], static_cast<float>(FMath::RadiansToDegrees(FMath::Acos(Cos))));
			}
			for (int32 J = I + 1; J < N; ++J)
			{
				const double RJ = Config->Bodies[Runtime[J].DefIndex].RadiusKm * KmToCm;
				if (FVector::Dist(P, Cur[J]) < RI + RJ)
				{
					++Hits;
					if (FirstHit.IsEmpty())
					{
						FirstHit = FString::Printf(TEXT("(primeiro: %s x %s em %.2f h)"), *Config->Bodies[Runtime[I].DefIndex].Id.ToString(),
							*Config->Bodies[Runtime[J].DefIndex].Id.ToString(), T);
					}
				}
			}
		}
		Swap(Prev, Cur);
	}

	bool bOk = !bNaN && Hits == 0;
	FString Out = FString::Printf(TEXT("Teste orbital: %.1f h a partir de %.2f h, passo %.3f h (%d amostras)\n"), Hours, SkyHours, StepHours, Steps + 1);
	for (int32 I = 0; I < N; ++I)
	{
		const bool bHigh = MinEl[I] >= Config->MinElevationDeg;
		bOk &= bHigh;
		Out += FString::Printf(TEXT("  %-14s elevação mín %5.1f° (limite %.1f°) %s | maior passo %.3f° (%.2f°/h) | diâmetro %.2f–%.2f°\n"),
			*Config->Bodies[Runtime[I].DefIndex].Id.ToString(), MinEl[I], Config->MinElevationDeg, bHigh ? TEXT("OK") : TEXT("ABAIXO"),
			MaxJump[I], MaxJump[I] / StepHours, MinDiam[I], MaxDiam[I]);
	}
	Out += FString::Printf(TEXT("  encontros entre corpos: %d %s\n  NaN: %s\n  RESULTADO: %s\n"), Hits, *FirstHit,
		bNaN ? TEXT("SIM") : TEXT("não"), bOk ? TEXT("OK") : TEXT("FALHOU"));
	TArray<FString> Lines;
	Out.ParseIntoArrayLines(Lines);
	for (const FString& L : Lines)
	{
		UE_LOG(LogEclipseZero, Display, TEXT("%s"), *L);
	}
	return Out;
}
