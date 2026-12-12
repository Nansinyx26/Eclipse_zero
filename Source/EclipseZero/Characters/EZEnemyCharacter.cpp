#include "Characters/EZEnemyCharacter.h"

#include "Abilities/EZProgressionComponent.h"
#include "AIController.h"
#include "Animation/AnimSequence.h"
#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatDirector.h"
#include "Combat/EZCombatStatics.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EclipseZero.h"
#include "Engine/DataTable.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Inventory/EZInventoryComponent.h"
#include "Kismet/GameplayStatics.h"

namespace EZEnemy
{
	constexpr float U = 100.f / 34.f;   // unidade do jogo web → cm
}

AEZEnemyCharacter::AEZEnemyCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
	AIControllerClass = AAIController::StaticClass();
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = false;
	GetCharacterMovement()->BrakingDecelerationWalking = 1200.f;

	Attributes = CreateDefaultSubobject<UEZAttributeComponent>(TEXT("Attributes"));
	Attributes->Team = EEZTeam::Enemies;
	Attributes->EnergyRegen = 0.f;

	EnemyTable = TSoftObjectPtr<UDataTable>(FSoftObjectPath(TEXT("/Game/EclipseZero/Data/Combat/DT_Enemies.DT_Enemies")));
	GetMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	// Inimigos não encolhem o braço da câmera da 3ª pessoa (os lobos cercam o herói)
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	GetMesh()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
}

void AEZEnemyCharacter::BeginPlay()
{
	Super::BeginPlay();

	if (UDataTable* Table = EnemyTable.LoadSynchronous())
	{
		if (const FEZEnemyDef* Row = Table->FindRow<FEZEnemyDef>(EnemyId, TEXT("EZEnemy"), false))
		{
			Def = *Row;
		}
		else
		{
			UE_LOG(LogEclipseZero, Warning, TEXT("Inimigo %s não está na DT_Enemies."), *EnemyId.ToString());
		}
	}

	// Escala por nível (construtor de Enemy em js/enemies.js)
	const float L = static_cast<float>(EnemyLevel);
	Attributes->SetMaxValues(FMath::RoundToFloat(Def.MaxHealth * (1.f + L * 0.16f)), 0.f, true);
	ScaledDamage = Def.Damage * (1.f + L * 0.1f);
	ScaledSpeed = Def.Speed * (1.f + L * 0.03f);
	Aggro = 1.f + L * 0.06f;
	AttackCooldown = FMath::FRandRange(0.7f, 1.5f);
	Ring = FMath::FRandRange(70.f, 105.f) * EZEnemy::U;
	GetCharacterMovement()->MaxWalkSpeed = ScaledSpeed * 1.15f;

	Attributes->OnDeath.AddDynamic(this, &AEZEnemyCharacter::HandleDeath);
	if (UEZCombatDirector* Director = GetWorld()->GetSubsystem<UEZCombatDirector>())
	{
		Director->RegisterEncircler(this);
	}
	SetState(EEZEnemyState::Spawn);
}

void AEZEnemyCharacter::SetState(EEZEnemyState NewState)
{
	State = NewState;
	StateTime = 0.f;
}

void AEZEnemyCharacter::MoveTowardPoint(const FVector& Point, float Speed)
{
	FVector Dir = Point - GetActorLocation();
	Dir.Z = 0.f;
	if (Dir.SizeSquared() < 400.f)
	{
		return;
	}
	GetCharacterMovement()->MaxWalkSpeed = Speed;
	AddMovementInput(Dir.GetSafeNormal(), 1.f);
}

void AEZEnemyCharacter::FaceToward(const FVector& Point, float DeltaSeconds, float Rate)
{
	const FVector Dir = (Point - GetActorLocation()).GetSafeNormal2D();
	if (!Dir.IsNearlyZero())
	{
		const FRotator Target(0.f, Dir.Rotation().Yaw, 0.f);
		SetActorRotation(FMath::RInterpTo(GetActorRotation(), Target, DeltaSeconds, Rate));
	}
}

void AEZEnemyCharacter::Brake(float DeltaSeconds, float Rate)
{
	UCharacterMovementComponent* Move = GetCharacterMovement();
	const float K = FMath::Exp(-Rate * DeltaSeconds);
	Move->Velocity.X *= K;
	Move->Velocity.Y *= K;
}

void AEZEnemyCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	StateTime += DeltaSeconds;
	if (State == EEZEnemyState::Dead)
	{
		return;
	}
	if (AttackCooldown > 0.f)
	{
		AttackCooldown -= DeltaSeconds * Aggro;
	}

	APawn* Hero = UGameplayStatics::GetPlayerPawn(this, 0);
	const UEZAttributeComponent* HeroAttr = UEZCombatStatics::GetAttributes(Hero);
	const bool bHeroValid = Hero && HeroAttr && !HeroAttr->IsDead()
		&& FVector::Dist2D(Hero->GetActorLocation(), GetActorLocation()) <= AggroRange;

	if (State == EEZEnemyState::Spawn)
	{
		if (StateTime >= 0.75f)
		{
			SetState(EEZEnemyState::Idle);
		}
	}
	else if (State == EEZEnemyState::Stunned)
	{
		Brake(DeltaSeconds, 6.f);
		if (StateTime >= StunTime)
		{
			SetState(EEZEnemyState::Idle);
		}
	}
	else if (bHeroValid)
	{
		ThinkCrawler(DeltaSeconds, Hero);
	}
	else
	{
		if (UEZCombatDirector* Director = GetWorld()->GetSubsystem<UEZCombatDirector>())
		{
			Director->ReleaseToken(this);
		}
		if (State != EEZEnemyState::Idle)
		{
			SetState(EEZEnemyState::Idle);
		}
		Brake(DeltaSeconds, 6.f);
	}
	UpdateAnimation();
}

void AEZEnemyCharacter::ThinkCrawler(float DeltaSeconds, APawn* Hero)
{
	UEZCombatDirector* Director = GetWorld()->GetSubsystem<UEZCombatDirector>();
	const FVector HeroLoc = Hero->GetActorLocation();
	const float D = FVector::Dist2D(HeroLoc, GetActorLocation());
	const bool bHasToken = Director && Director->HasToken(this);

	switch (State)
	{
	case EEZEnemyState::Idle:
	{
		// Vai para o ângulo de cerco; com a ficha de ataque avança até o herói
		const float R = bHasToken ? 0.f : Ring;
		const float Angle = Director ? Director->GetSlotAngle(this, Hero) : 0.f;
		const FVector Target = HeroLoc + FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0.f) * R;
		MoveTowardPoint(Target, ScaledSpeed * (bHasToken ? 1.15f : 1.f));
		FaceToward(HeroLoc, DeltaSeconds, 8.f);
		if (AttackCooldown <= 0.f && D < 150.f * EZEnemy::U && !bHasToken && Director)
		{
			Director->RequestToken(this);
		}
		if (bHasToken && D < 62.f * EZEnemy::U + UEZCombatStatics::GetActorRadius(Hero))
		{
			AttackDir = (HeroLoc - GetActorLocation()).GetSafeNormal2D();
			SetActorRotation(FRotator(0.f, AttackDir.Rotation().Yaw, 0.f));
			SetState(EEZEnemyState::Windup);
		}
		else if (bHasToken && StateTime > 3.f)
		{
			Director->ReleaseToken(this);
			AttackCooldown = 0.8f;
			StateTime = 0.f;
		}
		break;
	}
	case EEZEnemyState::Windup:
	{
		Brake(DeltaSeconds, 10.f);
		const float Dur = 0.42f / FMath::Min(1.3f, Aggro);
		// O herói saiu do alcance (esquiva, recuo): desiste do bote
		if (StateTime > Dur * 0.5f && D > 115.f * EZEnemy::U)
		{
			if (Director) Director->ReleaseToken(this);
			AttackCooldown = 0.3f;
			SetState(EEZEnemyState::Idle);
			break;
		}
		if (StateTime >= Dur)
		{
			bHitThisAttack = false;
			SetState(EEZEnemyState::Attack);
		}
		break;
	}
	case EEZEnemyState::Attack:
	{
		UCharacterMovementComponent* Move = GetCharacterMovement();
		const FVector Lunge = AttackDir * 300.f * EZEnemy::U;
		Move->Velocity.X = Lunge.X;
		Move->Velocity.Y = Lunge.Y;
		StrikeHero(Hero);
		if (StateTime >= 0.12f)
		{
			SetState(EEZEnemyState::Recover);
		}
		break;
	}
	case EEZEnemyState::Recover:
		Brake(DeltaSeconds, 12.f);
		if (StateTime >= 0.42f)
		{
			if (Director) Director->ReleaseToken(this);
			AttackCooldown = FMath::FRandRange(1.1f, 1.9f);
			SetState(FMath::FRand() < 0.35f ? EEZEnemyState::Retreat : EEZEnemyState::Idle);
		}
		break;
	case EEZEnemyState::Retreat:
	{
		const FVector Away = (GetActorLocation() - HeroLoc).GetSafeNormal2D();
		MoveTowardPoint(GetActorLocation() + Away * 80.f * EZEnemy::U, ScaledSpeed * 0.9f);
		FaceToward(HeroLoc, DeltaSeconds, 8.f);
		if (StateTime >= 0.5f)
		{
			SetState(EEZEnemyState::Idle);
		}
		break;
	}
	default:
		break;
	}
}

void AEZEnemyCharacter::StrikeHero(APawn* Hero)
{
	if (bHitThisAttack || !Hero)
	{
		return;
	}
	// atkShape do rastejador: arco de alcance 50 e meio-ângulo 0,95
	if (!UEZCombatStatics::TestShape(EEZHitShape::Arc, 50.f * EZEnemy::U, 0.95f, 0.f, 0.f, 0.f, 0.f,
		GetActorLocation(), AttackDir, Hero->GetActorLocation(), UEZCombatStatics::GetActorRadius(Hero)))
	{
		return;
	}
	bHitThisAttack = true;
	const FEZHitResult Hit = UEZCombatStatics::ApplyHit(this, Hero, FMath::RoundToFloat(ScaledDamage), false, AttackDir,
		230.f * EZEnemy::U, 0.f, 0.f, false, TEXT("rastejador_bote"));
	if (Hit.Damage <= 0.f)
	{
		UE_LOG(LogEclipseZero, Verbose, TEXT("%s: golpe evitado (herói invencível)."), *GetName());
	}
}

void AEZEnemyCharacter::ReceiveCombatHit_Implementation(const FEZHitReaction& Reaction)
{
	if (State == EEZEnemyState::Dead)
	{
		return;
	}
	if (UEZCombatDirector* Director = GetWorld()->GetSubsystem<UEZCombatDirector>())
	{
		Director->ReleaseToken(this);
	}
	const float Mass = FMath::Max(0.1f, Def.Mass);
	const FVector Launch = Reaction.KnockDirection * (Reaction.Knockback / Mass) + FVector(0.f, 0.f, Reaction.Launch);
	LaunchCharacter(Launch, true, Reaction.Launch > 0.f);

	if (!Attributes->IsDead())
	{
		StunTime = FMath::Max(0.12f, Reaction.Stun * Def.StunMult);
		SetState(EEZEnemyState::Stunned);
		CurrentAnim = NAME_None;   // cada golpe recomeça a reação
		PlayAnim(StunTime >= 0.5f ? FName(TEXT("atordoado")) : FName(TEXT("dano")), false);
		if (FMath::FRand() < 0.25f)
		{
			AttackCooldown = FMath::Max(AttackCooldown, 0.5f);
		}
	}
}

void AEZEnemyCharacter::HandleDeath(UEZAttributeComponent* InAttributes, AActor* Killer)
{
	SetState(EEZEnemyState::Dead);
	if (UEZCombatDirector* Director = GetWorld()->GetSubsystem<UEZCombatDirector>())
	{
		Director->UnregisterEncircler(this);
	}
	if (UEZProgressionComponent* Progression = Killer ? Killer->FindComponentByClass<UEZProgressionComponent>() : nullptr)
	{
		Progression->AddXP(Def.XP);
	}
	// Almas (souls [mín, máx] de ENEMY_TYPES)
	if (UEZInventoryComponent* Inventory = Killer ? Killer->FindComponentByClass<UEZInventoryComponent>() : nullptr)
	{
		Inventory->AddSouls(FMath::RandRange(Def.SoulsMin, FMath::Max(Def.SoulsMin, Def.SoulsMax)));
	}
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	GetCharacterMovement()->StopMovementImmediately();
	PlayAnim(TEXT("morte"), false);
	SetLifeSpan(6.f);
	UE_LOG(LogEclipseZero, Log, TEXT("%s derrotado (+%d XP)."), *Def.DisplayName.ToString(), Def.XP);
}

void AEZEnemyCharacter::UpdateAnimation()
{
	switch (State)
	{
	case EEZEnemyState::Windup:
	case EEZEnemyState::Attack:
		PlayAnim(TEXT("atacar"), false);
		break;
	case EEZEnemyState::Stunned:
	case EEZEnemyState::Dead:
		break;   // escolhidas no evento (dano/atordoado/morte)
	default:
	{
		const float Speed = GetVelocity().Size2D();
		PlayAnim(Speed > 420.f ? FName(TEXT("correr")) : Speed > 150.f ? FName(TEXT("trotar")) : Speed > 20.f ? FName(TEXT("andar")) : FName(TEXT("idle")), true);
		break;
	}
	}
}

void AEZEnemyCharacter::PlayAnim(FName Name, bool bLoop)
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
