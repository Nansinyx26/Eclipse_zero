#include "WorldSystem/EZAmbientZone.h"

#include "Components/BoxComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "EngineUtils.h"
#include "Engine/ExponentialHeightFog.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"

AEZAmbientZone::AEZAmbientZone()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.2f;      // 5×/s basta para entrar/sair
	Zone = CreateDefaultSubobject<UBoxComponent>(TEXT("Zone"));
	Zone->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Zone->SetBoxExtent(FVector(5000.f, 5000.f, 2000.f));
	RootComponent = Zone;
}

void AEZAmbientZone::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Cam)
	{
		return;
	}
	const FVector P = Zone->GetComponentTransform().InverseTransformPosition(Cam->GetCameraLocation());
	const bool bNow = FMath::Abs(P.X) <= Zone->GetUnscaledBoxExtent().X && FMath::Abs(P.Y) <= Zone->GetUnscaledBoxExtent().Y
		&& FMath::Abs(P.Z) <= Zone->GetUnscaledBoxExtent().Z;
	if (bNow != bInside)
	{
		bInside = bNow;
		Apply(bInside);
	}
}

void AEZAmbientZone::Apply(bool bEnter)
{
	if (!bDisableHeightFog)
	{
		return;
	}
	if (bEnter)
	{
		for (TActorIterator<AExponentialHeightFog> It(GetWorld()); It; ++It)
		{
			if (UExponentialHeightFogComponent* F = It->GetComponent())
			{
				if (F->IsVisible())
				{
					F->SetVisibility(false);
					HiddenFogs.Add(F);
				}
			}
		}
	}
	else
	{
		for (const TWeakObjectPtr<UExponentialHeightFogComponent>& F : HiddenFogs)
		{
			if (F.IsValid())
			{
				F->SetVisibility(true);
			}
		}
		HiddenFogs.Reset();
	}
}

void AEZAmbientZone::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (bInside)
	{
		Apply(false);
		bInside = false;
	}
	Super::EndPlay(EndPlayReason);
}

bool AEZAmbientZone::IsPlayerSheltered(const UObject* WorldContextObject)
{
	const UWorld* World = WorldContextObject ? WorldContextObject->GetWorld() : nullptr;
	if (!World)
	{
		return false;
	}
	for (TActorIterator<AEZAmbientZone> It(World); It; ++It)
	{
		if (It->IsPlayerInside())
		{
			return true;
		}
	}
	return false;
}
