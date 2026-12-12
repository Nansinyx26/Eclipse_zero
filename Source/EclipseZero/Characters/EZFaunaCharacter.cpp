#include "Characters/EZFaunaCharacter.h"

#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Components/SkeletalMeshComponent.h"
#include "TimerManager.h"

AEZFaunaCharacter::AEZFaunaCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.05f;     // fauna ambiente: 20 Hz basta
	AutoPossessAI = EAutoPossessAI::Disabled;   // anda por AddMovementInput, sem controlador de IA
	bUseControllerRotationYaw = false;
	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->bOrientRotationToMovement = true;
	Move->RotationRate = FRotator(0.f, 240.f, 0.f);
	Move->BrakingDecelerationWalking = 600.f;
	Move->bRunPhysicsWithNoController = true;
	GetCapsuleComponent()->InitCapsuleSize(35.f, 45.f);
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	GetMesh()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	GetMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
}

void AEZFaunaCharacter::BeginPlay()
{
	Super::BeginPlay();
	Home = GetActorLocation();
	GetMesh()->SetRelativeRotation(FRotator(0.f, MeshYawOffset, 0.f));
	// pés da malha na base da cápsula
	GetMesh()->SetRelativeLocation(FVector(0.f, 0.f, -GetCapsuleComponent()->GetScaledCapsuleHalfHeight()));
	StateTime = FMath::FRandRange(0.f, 4.f);
	ChooseNext();
	// nível de simulação por distância, revisto 1×/s com fase sorteada (os 400+ animais não recalculam juntos)
	UpdateSimulationLevel();
	GetWorldTimerManager().SetTimer(SimLevelTimer, this, &AEZFaunaCharacter::UpdateSimulationLevel, 1.f, true,
		FMath::FRandRange(0.1f, 1.f));
}

void AEZFaunaCharacter::UpdateSimulationLevel()
{
	const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
	const float D = Player ? FVector::Dist2D(Player->GetActorLocation(), GetActorLocation()) : 0.f;
	const int32 Level = D < FullSimDistance ? 0 : (D < SleepDistance ? 1 : 2);
	if (Level == SimLevel)
	{
		return;
	}
	SimLevel = Level;
	UCharacterMovementComponent* Move = GetCharacterMovement();
	USkeletalMeshComponent* Malha = GetMesh();
	switch (Level)
	{
	case 0:      // perto: tudo a cada quadro
		SetActorTickInterval(0.f);
		Move->SetComponentTickEnabled(true);
		Move->SetComponentTickInterval(0.f);
		Malha->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPose;
		Malha->SetComponentTickInterval(0.f);
		break;
	case 1:      // longe: IA e movimento a 5 Hz, animação só quando aparece na tela
		SetActorTickInterval(0.2f);
		Move->SetComponentTickEnabled(true);
		Move->SetComponentTickInterval(0.2f);
		Malha->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
		Malha->SetComponentTickInterval(0.1f);
		break;
	default:     // muito longe: dorme parado (a 500 m+ não dá para ver o passo)
		SetActorTickInterval(1.f);
		Move->StopMovementImmediately();
		Move->SetComponentTickEnabled(false);
		Malha->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
		Malha->SetComponentTickInterval(1.f);
		break;
	}
}

void AEZFaunaCharacter::ChooseNext()
{
	bFleeing = false;
	if (FMath::FRand() < 0.55f)
	{
		bMoving = true;
		const float Ang = FMath::FRandRange(0.f, 2.f * PI);
		const float Dist = FMath::FRandRange(0.25f, 1.f) * HomeRadius;
		Target = Home + FVector(FMath::Cos(Ang) * Dist, FMath::Sin(Ang) * Dist, 0.f);
		StateTime = FMath::FRandRange(6.f, 14.f);
	}
	else
	{
		bMoving = false;
		IdleAnim = TEXT("idle");
		if (IdleVariants.Num() > 0 && FMath::FRand() < 0.6f)
		{
			const FName V = IdleVariants[FMath::RandRange(0, IdleVariants.Num() - 1)];
			if (Animations.Contains(V))
			{
				IdleAnim = V;
			}
		}
		StateTime = FMath::FRandRange(3.f, 9.f);
	}
}

void AEZFaunaCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	StateTime -= DeltaSeconds;
	const FVector Pos = GetActorLocation();

	// presa: foge do jogador que se aproxima
	if (FleeRadius > 0.f)
	{
		if (const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0))
		{
			const FVector Away = Pos - Player->GetActorLocation();
			if (Away.Size2D() < FleeRadius)
			{
				bFleeing = true;
				bMoving = true;
				Target = Pos + Away.GetSafeNormal2D() * 1500.f;
				StateTime = 3.f;
			}
		}
	}
	if (StateTime <= 0.f)
	{
		ChooseNext();
	}

	UCharacterMovementComponent* Move = GetCharacterMovement();
	if (bMoving)
	{
		Move->MaxWalkSpeed = bFleeing ? RunSpeed : WalkSpeed;
		const FVector To = Target - Pos;
		if (To.Size2D() < 120.f)
		{
			bMoving = false;
			StateTime = FMath::Min(StateTime, 2.f);
		}
		else
		{
			AddMovementInput(To.GetSafeNormal2D(), 1.f);
		}
	}

	const float Speed = GetVelocity().Size2D();
	if (Speed < 15.f)
	{
		PlayAnim(IdleAnim, true);
	}
	else if (Speed < WalkSpeed * 1.5f || !Animations.Contains(TEXT("correr")))
	{
		PlayAnim(TEXT("andar"), true);
	}
	else if (Speed < RunSpeed * 0.75f && Animations.Contains(TEXT("trotar")))
	{
		PlayAnim(TEXT("trotar"), true);
	}
	else
	{
		PlayAnim(TEXT("correr"), true);
	}
}

void AEZFaunaCharacter::PlayAnim(FName Name, bool bLoop)
{
	if (CurrentAnim == Name)
	{
		return;
	}
	if (const TObjectPtr<UAnimSequence>* Seq = Animations.Find(Name))
	{
		if (UAnimSequence* Anim = Seq->Get())
		{
			GetMesh()->PlayAnimation(Anim, bLoop);
			CurrentAnim = Name;
		}
	}
}
