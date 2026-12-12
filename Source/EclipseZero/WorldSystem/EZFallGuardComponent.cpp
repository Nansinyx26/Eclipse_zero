#include "WorldSystem/EZFallGuardComponent.h"

#include "Components/CapsuleComponent.h"
#include "EclipseZero.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "WorldPartition/WorldPartitionRuntimeCell.h"
#include "WorldPartition/WorldPartitionStreamingSource.h"
#include "WorldPartition/WorldPartitionSubsystem.h"

UEZFallGuardComponent::UEZFallGuardComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// depois do movimento do personagem, para ver a posição final do quadro
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

ACharacter* UEZFallGuardComponent::GetCharacter() const
{
	return Cast<ACharacter>(GetOwner());
}

void UEZFallGuardComponent::BeginPlay()
{
	Super::BeginPlay();
	if (const AActor* Owner = GetOwner())
	{
		LastLocation = Owner->GetActorLocation();
		LastSafeLocation = LastLocation;
		LastSafeRotation = Owner->GetActorRotation();
	}
	HoldUntilGrounded();
}

bool UEZFallGuardComponent::IsAreaStreamed(const FVector& Location) const
{
	const UWorld* World = GetWorld();
	const UWorldPartitionSubsystem* WP = World ? World->GetSubsystem<UWorldPartitionSubsystem>() : nullptr;
	if (!WP)
	{
		return true;   // mapa sem World Partition: tudo já está carregado
	}
	FWorldPartitionStreamingQuerySource Q(Location);
	Q.Radius = StreamingRadius;
	Q.bUseGridLoadingRange = false;   // só as células em volta, não todo o alcance de carga
	return WP->IsStreamingCompleted(EWorldPartitionRuntimeCellState::Activated, {Q}, false);
}

bool UEZFallGuardComponent::TraceGround(const FVector& From, float Up, float Down, FVector& OutGround) const
{
	const UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}
	FCollisionQueryParams P(SCENE_QUERY_STAT(EZFallGuard), false, GetOwner());
	FHitResult Hit;
	if (World->LineTraceSingleByChannel(Hit, From + FVector(0, 0, Up), From - FVector(0, 0, Down), ECC_Visibility, P))
	{
		OutGround = Hit.ImpactPoint;
		return true;
	}
	return false;
}

void UEZFallGuardComponent::Freeze()
{
	if (ACharacter* C = GetCharacter())
	{
		UCharacterMovementComponent* M = C->GetCharacterMovement();
		M->StopMovementImmediately();
		M->DisableMovement();
	}
}

void UEZFallGuardComponent::HoldUntilGrounded()
{
	if (!bHolding)
	{
		UE_LOG(LogEclipseZero, Log, TEXT("Proteção de queda: segurando %s até o chão carregar."), *GetNameSafe(GetOwner()));
	}
	bHolding = true;
	HoldTime = 0.f;
	FallTime = 0.f;
	Freeze();
}

void UEZFallGuardComponent::Release(const FVector& Ground)
{
	ACharacter* C = GetCharacter();
	if (!C)
	{
		return;
	}
	const float Half = C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	C->SetActorLocation(Ground + FVector(0, 0, Half + 5.f), false, nullptr, ETeleportType::TeleportPhysics);
	C->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	LastLocation = C->GetActorLocation();
	bHolding = false;
	HoldTime = 0.f;
	FallTime = 0.f;
	UE_LOG(LogEclipseZero, Log, TEXT("Proteção de queda: %s pousou no chão (%.0f, %.0f, %.0f)."), *C->GetName(),
		LastLocation.X, LastLocation.Y, LastLocation.Z);
}

void UEZFallGuardComponent::RescueToSafeLocation(const FString& Reason)
{
	ACharacter* C = GetCharacter();
	if (!C)
	{
		return;
	}
	++RescueCount;
	UE_LOG(LogEclipseZero, Warning, TEXT("Proteção de queda: resgate de %s (%s) para (%.0f, %.0f, %.0f)."), *C->GetName(),
		*Reason, LastSafeLocation.X, LastSafeLocation.Y, LastSafeLocation.Z);
	C->SetActorLocationAndRotation(LastSafeLocation, LastSafeRotation, false, nullptr, ETeleportType::TeleportPhysics);
	LastLocation = LastSafeLocation;
	HoldUntilGrounded();
}

void UEZFallGuardComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	ACharacter* C = GetCharacter();
	if (!C)
	{
		return;
	}
	UCharacterMovementComponent* M = C->GetCharacterMovement();
	const FVector Loc = C->GetActorLocation();

	// teleporte (save, porta, renascer, ferramentas): a área nova pode não ter carregado
	if (!bHolding && FVector::Dist(Loc, LastLocation) > TeleportDistance)
	{
		HoldUntilGrounded();
	}
	LastLocation = Loc;

	if (bHolding)
	{
		HoldTime += DeltaTime;
		Freeze();
		FVector Ground;
		if (IsAreaStreamed(Loc) && TraceGround(Loc, 100000.f, 300000.f, Ground))
		{
			// prefere o chão mais perto da altura atual: sobe até 1 km procurando o piso por cima
			FVector Near;
			if (TraceGround(Loc, 300.f, 300000.f, Near))
			{
				Ground = Near;
			}
			Release(Ground);
		}
		else if (HoldTime > MaxHoldSeconds && IsAreaStreamed(Loc) && bHasSafe)
		{
			RescueToSafeLocation(TEXT("sem chão depois de carregar"));
		}
		return;
	}

	const EMovementMode Mode = M->MovementMode;
	if (Mode == MOVE_Walking || Mode == MOVE_NavWalking)
	{
		FallTime = 0.f;
		SafeTimer += DeltaTime;
		if (SafeTimer > 0.5f && M->CurrentFloor.IsWalkableFloor())
		{
			SafeTimer = 0.f;
			LastSafeLocation = Loc;
			LastSafeRotation = C->GetActorRotation();
			bHasSafe = true;
		}
		return;
	}

	if (Mode == MOVE_Swimming)
	{
		if (bHasSafe && Loc.Z < LastSafeLocation.Z - MaxSinkDepth)
		{
			RescueToSafeLocation(TEXT("afundou na água"));
		}
		return;
	}

	if (Mode != MOVE_Falling)
	{
		return;
	}
	FallTime += DeltaTime;
	FVector Below;
	const bool bGroundBelow = TraceGround(Loc, 0.f, 500000.f, Below);
	if (!bGroundBelow)
	{
		FVector Above;
		if (!IsAreaStreamed(Loc))
		{
			HoldUntilGrounded();   // o chão daqui ainda não chegou: espera no ar
		}
		else if (TraceGround(Loc, 500000.f, 0.f, Above) && bHasSafe)
		{
			RescueToSafeLocation(TEXT("atravessou o chão"));
		}
		else if (bHasSafe)
		{
			RescueToSafeLocation(TEXT("nada embaixo"));
		}
		return;
	}
	if (FallTime > MaxFallSeconds && bHasSafe)
	{
		RescueToSafeLocation(TEXT("queda longa demais"));
	}
}
