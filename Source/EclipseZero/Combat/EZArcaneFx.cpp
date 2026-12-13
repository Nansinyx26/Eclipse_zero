#include "Combat/EZArcaneFx.h"

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// nomes próprios: EZPowerFx.cpp e EZLightColumn.cpp têm RunesMat/RingMat no mesmo bloco unity (BUGS 2026-12-12)
	const TCHAR* ArcaneRunesMat = TEXT("/Game/EclipseZero/VFX/Portais/M_EZ_PortalRunas.M_EZ_PortalRunas");
	const TCHAR* ArcaneRingMat = TEXT("/Game/EclipseZero/VFX/Portais/M_EZ_AnelLuz.M_EZ_AnelLuz");
	const TCHAR* SphereMat = TEXT("/Game/EclipseZero/VFX/Poderes/M_EZ_EsferaArcana.M_EZ_EsferaArcana");
}

AEZArcaneFx::AEZArcaneFx()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Malha"));
	Mesh->SetupAttachment(Root);
	// TUDO Movable (o efeito cresce e gira a cada quadro): Static invalidava o cache das sombras virtuais da área
	// inteira a cada quadro (ver EZArcaneWave)
	Root->SetMobility(EComponentMobility::Movable);
	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("Luz"));
	Light->SetupAttachment(Root);
	Light->SetRelativeLocation(FVector(0.f, 0.f, 80.f));
	Light->SetIntensityUnits(ELightUnits::Candelas);
	Light->SetCastShadows(false);
	Light->SetMobility(EComponentMobility::Movable);
}

AEZArcaneFx* AEZArcaneFx::Spawn(UWorld* World, const FVector& Where, EEZArcaneFxKind Kind, float Radius, float Duration,
	const FLinearColor& Color, float Charge)
{
	if (!World)
	{
		return nullptr;
	}
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AEZArcaneFx* Fx = World->SpawnActor<AEZArcaneFx>(AEZArcaneFx::StaticClass(), Where, FRotator::ZeroRotator, SP);
	if (Fx)
	{
		Fx->Init(Kind, Radius, Duration, Color, Charge);
	}
	return Fx;
}

void AEZArcaneFx::Init(EEZArcaneFxKind InKind, float InRadius, float InDuration, const FLinearColor& InColor, float InCharge)
{
	Kind = InKind;
	Radius = InRadius;
	Duration = FMath::Max(0.05f, InDuration);
	Color = InColor;
	Charge = InCharge;
	const bool bSphere = Kind == EEZArcaneFxKind::Implode || Kind == EEZArcaneFxKind::Explode;
	Mesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, bSphere ? TEXT("/Engine/BasicShapes/Sphere.Sphere") : TEXT("/Engine/BasicShapes/Plane.Plane")));
	const TCHAR* MatPath = Kind == EEZArcaneFxKind::Circle ? ArcaneRunesMat : (Kind == EEZArcaneFxKind::Shock ? ArcaneRingMat : SphereMat);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, MatPath))
	{
		Dyn = Mesh->CreateDynamicMaterialInstance(0, M);
	}
	if (!bSphere)
	{
		Mesh->SetRelativeLocation(FVector(0.f, 0.f, 6.f));
	}
	else
	{
		Mesh->SetRelativeLocation(FVector(0.f, 0.f, 90.f));
	}
	Light->SetLightColor(Color);
	// alcance da luz perto do efeito (com Radius*3+300 o choque de 7 m acendia 24 m de floresta)
	Light->SetAttenuationRadius(FMath::Min(Radius * 1.5f + 200.f, 1400.f));
	Apply(0.f);
}

void AEZArcaneFx::Apply(float K)
{
	float Scale = 1.f, Intensity = 1.f, LightCd = 0.f;
	switch (Kind)
	{
	case EEZArcaneFxKind::Circle:
	{
		// cresce até o raio durante a carga, pulsa e some
		const float Grow = Charge > 0.f ? FMath::Clamp(Age / Charge, 0.f, 1.f) : 1.f;
		const float Fade = Age > Charge ? 1.f - FMath::Clamp((Age - Charge) / FMath::Max(0.05f, Duration - Charge), 0.f, 1.f) : 1.f;
		Scale = Radius * 2.f / 100.f * (0.55f + 0.45f * Grow);
		if (Dyn)
		{
			Dyn->SetScalarParameterValue(TEXT("Ativacao"), Grow * Fade);
			// pulso da liberação: 1,5 multiplicava o brilho das runas por ~9 e a cor estourava para branco-azulado
			Dyn->SetScalarParameterValue(TEXT("Pulso"), Age > Charge ? 0.45f * Fade : 0.f);
			Dyn->SetVectorParameterValue(TEXT("CorEnergia"), Color);
		}
		LightCd = 12.f * Grow * Fade + (Age > Charge ? 30.f * Fade : 0.f);
		Mesh->SetRelativeScale3D(FVector(Scale, Scale, 1.f));
		Mesh->SetRelativeRotation(FRotator(0.f, Age * 40.f, 0.f));
		break;
	}
	case EEZArcaneFxKind::Shock:
		Scale = Radius * 2.f / 100.f * (0.15f + 0.85f * FMath::Sqrt(K));
		Intensity = 1.3f * (1.f - K);   // 2,5 estourava para branco e perdia a cor do poder
		Mesh->SetRelativeScale3D(FVector(Scale, Scale, 1.f));
		if (Dyn)
		{
			Dyn->SetScalarParameterValue(TEXT("Intensidade"), Intensity);
			Dyn->SetVectorParameterValue(TEXT("CorEnergia"), Color);
		}
		LightCd = 30.f * (1.f - K);
		break;
	case EEZArcaneFxKind::Implode:
	case EEZArcaneFxKind::Explode:
	{
		const bool bIn = Kind == EEZArcaneFxKind::Implode;
		Scale = Radius * 2.f / 100.f * (bIn ? (1.f - K * 0.9f) : (0.3f + 0.9f * FMath::Sqrt(K)));
		Intensity = bIn ? 1.2f + 1.5f * K : 1.8f * (1.f - K);   // clarão, não bolha opaca
		Mesh->SetRelativeScale3D(FVector(Scale));
		if (Dyn)
		{
			Dyn->SetScalarParameterValue(TEXT("Intensidade"), Intensity);
			Dyn->SetVectorParameterValue(TEXT("CorEnergia"), Color);
		}
		LightCd = (Radius > 100.f ? 20.f : 0.f) * (1.f - K);   // faísca de acerto: sem luz
		break;
	}
	}
	Light->SetIntensity(LightCd);
}

void AEZArcaneFx::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Age += DeltaSeconds;
	const float Total = Kind == EEZArcaneFxKind::Circle ? FMath::Max(Duration, Charge + 0.05f) : Duration;
	if (Age >= Total)
	{
		Destroy();
		return;
	}
	Apply(FMath::Clamp(Age / Total, 0.f, 1.f));
}
