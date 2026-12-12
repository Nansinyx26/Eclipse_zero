#include "WorldSystem/EZPortal.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "PlayerController/EZPlayerController.h"
#include "WorldSystem/EZTravelSubsystem.h"

AEZPortal::AEZPortal()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Arch = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Arco"));
	Arch->SetupAttachment(Root);
	Surface = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Superficie"));
	Surface->SetupAttachment(Root);
	Surface->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Surface->SetCastShadow(false);
	RuneRing = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Runas"));
	RuneRing->SetupAttachment(Root);
	RuneRing->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	RuneRing->SetCastShadow(false);
	Crystals = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Cristais"));
	Crystals->SetupAttachment(Root);
	Crystals->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Motes = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Particulas"));
	Motes->SetupAttachment(Root);
	Motes->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Motes->SetCastShadow(false);
	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("Luz"));
	Light->SetupAttachment(Root);
	Light->SetRelativeLocation(FVector(0.f, 0.f, 250.f));
	Light->SetIntensityUnits(ELightUnits::Candelas);
	Light->SetAttenuationRadius(1600.f);
	Light->SetCastShadows(false);
	Arrival = CreateDefaultSubobject<USceneComponent>(TEXT("Chegada"));
	Arrival->SetupAttachment(Root);
	Arrival->SetRelativeLocation(FVector(350.f, 0.f, 100.f));
}

void AEZPortal::BeginPlay()
{
	Super::BeginPlay();
	Dynamics.Reset();
	for (UMeshComponent* M : TArray<UMeshComponent*>{Surface, RuneRing, Crystals, Motes, Arch})
	{
		if (!M)
		{
			continue;
		}
		for (int32 I = 0; I < M->GetNumMaterials(); ++I)
		{
			UMaterialInterface* Mat = M->GetMaterial(I);
			// só os materiais do portal (têm o parâmetro Ativacao); o arco do original fica como está
			float Dummy = 0.f;
			if (Mat && Mat->GetScalarParameterValue(FHashedMaterialParameterInfo(TEXT("Ativacao")), Dummy))
			{
				Dynamics.Add(M->CreateDynamicMaterialInstance(I, Mat));
			}
		}
	}
	if (UEZTravelSubsystem* Travel = GetWorld()->GetSubsystem<UEZTravelSubsystem>())
	{
		Activation = Travel->IsPortalActivated(ZoneId) ? 1.f : 0.f;
	}
	SetMaterialParams();
}

bool AEZPortal::IsActivated() const
{
	const UEZTravelSubsystem* Travel = GetWorld() ? GetWorld()->GetSubsystem<UEZTravelSubsystem>() : nullptr;
	return Travel && Travel->IsPortalActivated(ZoneId);
}

FTransform AEZPortal::GetArrivalTransform() const
{
	const FVector Loc = Arrival->GetComponentLocation();
	const FVector Out = (Loc - GetActorLocation()).GetSafeNormal2D();
	return FTransform(Out.IsNearlyZero() ? GetActorRotation() : Out.Rotation(), Loc);
}

void AEZPortal::PlayBurst(float Strength)
{
	Burst = FMath::Max(Burst, Strength);
}

void AEZPortal::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	// ativação na primeira visita (o original ativa ao entrar na zona)
	CheckTimer -= DeltaSeconds;
	const bool bOn = IsActivated();
	if (!bOn && CheckTimer <= 0.f)
	{
		CheckTimer = 0.25f;
		const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0);
		if (P && FVector::Dist(P->GetActorLocation(), GetActorLocation()) < ActivationRadius)
		{
			if (UEZTravelSubsystem* Travel = GetWorld()->GetSubsystem<UEZTravelSubsystem>())
			{
				Travel->ActivatePortal(this, true);
			}
		}
	}
	Activation = FMath::FInterpTo(Activation, bOn ? 1.f : 0.f, DeltaSeconds, 1.2f);
	Burst = FMath::Max(0.f, Burst - DeltaSeconds * 0.8f);
	SetMaterialParams();
}

void AEZPortal::SetMaterialParams()
{
	const float A = Activation;
	for (UMaterialInstanceDynamic* D : Dynamics)
	{
		if (D)
		{
			D->SetScalarParameterValue(TEXT("Ativacao"), A);
			D->SetScalarParameterValue(TEXT("Pulso"), Burst);
			D->SetVectorParameterValue(TEXT("CorEnergia"), EnergyColor);
		}
	}
	if (Light)
	{
		Light->SetLightColor(EnergyColor);
		Light->SetIntensity(LightCandelas * (0.2f + 0.8f * A + 2.5f * Burst));
	}
}

FText AEZPortal::GetInteractPrompt_Implementation() const
{
	return FText::Format(NSLOCTEXT("EZ", "PortalPrompt", "[E] Viajar · PORTAL · {0}"), DisplayName);
}

void AEZPortal::Interact_Implementation(APawn* InstigatorPawn)
{
	UEZTravelSubsystem* Travel = GetWorld()->GetSubsystem<UEZTravelSubsystem>();
	AEZPlayerController* PC = InstigatorPawn ? Cast<AEZPlayerController>(InstigatorPawn->GetController()) : nullptr;
	if (!Travel || !PC)
	{
		return;
	}
	if (!IsActivated())
	{
		Travel->ActivatePortal(this, true);
	}
	PC->OpenTravel(this);
}
