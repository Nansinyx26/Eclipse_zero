#include "WorldSystem/EZLightColumn.h"

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	const TCHAR* ColumnMat = TEXT("/Game/EclipseZero/VFX/Portais/M_EZ_ColunaLuz.M_EZ_ColunaLuz");
	const TCHAR* RingMat = TEXT("/Game/EclipseZero/VFX/Portais/M_EZ_AnelLuz.M_EZ_AnelLuz");
}

AEZLightColumn::AEZLightColumn()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cyl(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	Column = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Coluna"));
	Column->SetupAttachment(Root);
	Column->SetStaticMesh(Cyl.Object);
	Column->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Column->SetCastShadow(false);
	for (int32 I = 0; I < 3; ++I)
	{
		UStaticMeshComponent* R = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Anel%d"), I));
		R->SetupAttachment(Root);
		R->SetStaticMesh(Plane.Object);
		R->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		R->SetCastShadow(false);
		Rings.Add(R);
	}
	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("Luz"));
	Light->SetupAttachment(Root);
	Light->SetRelativeLocation(FVector(0.f, 0.f, 120.f));
	Light->SetIntensityUnits(ELightUnits::Candelas);
	Light->SetAttenuationRadius(900.f);
	Light->SetCastShadows(false);
	// TUDO Movable: a coluna cresce e os anéis giram a cada quadro; com a mobilidade padrão (Static) do
	// UStaticMeshComponent isso invalidava o cache das sombras virtuais (mesmo problema dos poderes, 2026-11-29)
	Root->SetMobility(EComponentMobility::Movable);
	Column->SetMobility(EComponentMobility::Movable);
	for (UStaticMeshComponent* R : Rings)
	{
		R->SetMobility(EComponentMobility::Movable);
	}
	Light->SetMobility(EComponentMobility::Movable);
}

void AEZLightColumn::BeginPlay()
{
	Super::BeginPlay();
	UMaterialInterface* CM = LoadObject<UMaterialInterface>(nullptr, ColumnMat);
	UMaterialInterface* RM = LoadObject<UMaterialInterface>(nullptr, RingMat);
	if (CM)
	{
		Dynamics.Add(Column->CreateDynamicMaterialInstance(0, CM));
	}
	for (UStaticMeshComponent* R : Rings)
	{
		if (RM)
		{
			Dynamics.Add(R->CreateDynamicMaterialInstance(0, RM));
		}
	}
	Apply(0.f);
}

void AEZLightColumn::Apply(float K)
{
	// coluna: 0,4 → 3 m de altura... até 9 m; 0,25 → 0,9 m de largura (o original: 40+260k de altura, 10+26k de largura)
	const float H = 300.f + 600.f * K;
	const float W = 25.f + 65.f * K;
	Column->SetRelativeScale3D(FVector(W / 100.f, W / 100.f, H / 100.f));
	Column->SetRelativeLocation(FVector(0.f, 0.f, H / 2.f));
	for (int32 I = 0; I < Rings.Num(); ++I)
	{
		const float R = (50.f + I * 45.f) * (0.6f + 0.6f * K);
		Rings[I]->SetRelativeScale3D(FVector(R * 2.f / 100.f, R * 2.f / 100.f, 1.f));
		Rings[I]->SetRelativeLocation(FVector(0.f, 0.f, 4.f + I * 30.f * K));
		Rings[I]->SetRelativeRotation(FRotator(0.f, Spin * (I % 2 ? -1.f : 1.f) * (40.f + 25.f * I), 0.f));
	}
	for (UMaterialInstanceDynamic* D : Dynamics)
	{
		if (D)
		{
			D->SetScalarParameterValue(TEXT("Intensidade"), 0.35f + 1.2f * K);
			D->SetVectorParameterValue(TEXT("CorEnergia"), Color);
		}
	}
	Light->SetLightColor(Color);
	Light->SetIntensity(20.f + 220.f * K);
}

void AEZLightColumn::SetProgress(float K)
{
	Apply(FMath::Clamp(K, 0.f, 1.f));
}

void AEZLightColumn::PlayArrival(float Seconds)
{
	ArrivalTotal = FMath::Max(0.1f, Seconds);
	ArrivalTime = 0.f;
	Apply(1.f);
}

void AEZLightColumn::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Spin += DeltaSeconds;
	if (ArrivalTotal > 0.f)
	{
		ArrivalTime += DeltaSeconds;
		const float K = 1.f - ArrivalTime / ArrivalTotal;
		if (K <= 0.f)
		{
			Destroy();
			return;
		}
		Apply(K);
	}
	else
	{
		// gira os anéis na canalização (o progresso vem do subsistema)
		for (int32 I = 0; I < Rings.Num(); ++I)
		{
			Rings[I]->SetRelativeRotation(FRotator(0.f, Spin * (I % 2 ? -1.f : 1.f) * (40.f + 25.f * I), 0.f));
		}
	}
}
