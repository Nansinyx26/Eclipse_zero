#include "Characters/EZHeroCharacter.h"

#include "Abilities/EZProgressionComponent.h"
#include "Animation/AnimSequence.h"
#include "ProceduralMeshComponent.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "Components/SplineComponent.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/BlendSpace.h"
#include "Animation/BlendSpace1D.h"
#include "Camera/CameraComponent.h"
#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatComponent.h"
#include "GameFramework/InputSettings.h"
#include "GameFramework/PlayerStart.h"
#include "Inventory/EZInventoryComponent.h"
#include "EngineUtils.h"
#include "WorldSystem/EZInteractable.h"
#include "WorldSystem/EZTravelSubsystem.h"
#include "Abilities/EZAbilityComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Characters/EZHeroDefinition.h"
#include "AnimationRuntime.h"
#include "Components/CapsuleComponent.h"
#include "Components/ChildActorComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EclipseZero.h"
#include "EnhancedInputComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputActionValue.h"
#include "PlayerController/EZInputSet.h"
#include "PlayerController/EZPlayerController.h"
#include "TimerManager.h"
#include "WorldSystem/EZFallGuardComponent.h"
#include "Characters/EZEnemyCharacter.h"
#include "GroomComponent.h"
#include "ChaosCloth/ChaosClothingSimulationInteractor.h"
#include "ClothingAssetBase.h"
#include "GroomAsset.h"
#include "WorldSystem/EZWindSubsystem.h"

namespace
{
	/** Posição no blend space de locomoção. 1D: X = velocidade. 2D (Idle_Walk_Run do manequim): X = direção relativa
	 *  à frente do personagem (−180…180), Y = velocidade. Passar a velocidade no X de um blend space 2D deixava o
	 *  personagem deslizando na pose parada (BUGS_E_SOLUCOES). Acima da velocidade máxima do eixo, acelera o passo. */
	FVector EZ_PosicaoLocomocao(const UBlendSpace* BS, FVector Velocity, const FRotator& Facing, UAnimSingleNodeInstance* Instance)
	{
		Velocity.Z = 0.f;
		const float Speed = Velocity.Size();
		if (!BS || Cast<UBlendSpace1D>(BS))
		{
			return FVector(Speed, 0.f, 0.f);
		}
		const float Dir = Speed > 1.f ? FMath::FindDeltaAngleDegrees(Facing.Yaw, Velocity.Rotation().Yaw) : 0.f;
		const float MaxSpeed = BS->GetBlendParameter(1).Max;
		if (Instance && MaxSpeed > 1.f)
		{
			Instance->SetPlayRate(Speed > MaxSpeed ? Speed / MaxSpeed : 1.f);
		}
		return FVector(Dir, Speed, 0.f);
	}
}

AEZHeroCharacter::AEZHeroCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	// Heróis do jogo web medem ~1,90 m (GLB do Meshy em metros, convertido para cm na importação)
	GetCapsuleComponent()->InitCapsuleSize(34.f, 95.f);

	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->bOrientRotationToMovement = true;
	Move->RotationRate = FRotator(0.f, 720.f, 0.f);
	Move->MaxWalkSpeed = RunSpeed;
	Move->MinAnalogWalkSpeed = 20.f;
	Move->JumpZVelocity = 620.f;
	Move->AirControl = 0.35f;
	Move->BrakingDecelerationWalking = 2000.f;

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = IsoArmLength;
	CameraBoom->bEnableCameraLag = true;
	CameraBoom->CameraLagSpeed = 12.f;
	CameraBoom->CameraRotationLagSpeed = 14.f;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;

	UnriggedVisual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("UnriggedVisual"));
	UnriggedVisual->SetupAttachment(RootComponent);
	UnriggedVisual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	UnriggedVisual->SetCanEverAffectNavigation(false);

	MetaHumanVisual = CreateDefaultSubobject<UChildActorComponent>(TEXT("MetaHumanVisual"));
	MetaHumanVisual->SetupAttachment(RootComponent);

	FallGuard = CreateDefaultSubobject<UEZFallGuardComponent>(TEXT("FallGuard"));

	BladeTrail = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("BladeTrail"));
	BladeTrail->SetupAttachment(RootComponent);
	BladeTrail->SetUsingAbsoluteLocation(true);      // vértices no mundo: o rastro fica onde a lâmina passou
	BladeTrail->SetUsingAbsoluteRotation(true);
	BladeTrail->SetUsingAbsoluteScale(true);
	BladeTrail->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BladeTrail->SetCanEverAffectNavigation(false);
	BladeTrail->SetCastShadow(false);
	BladeTrail->bUseAsyncCooking = false;
	AreaFx = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("AreaFx"));
	AreaFx->SetupAttachment(RootComponent);
	AreaFx->SetUsingAbsoluteLocation(true);
	AreaFx->SetUsingAbsoluteRotation(true);
	AreaFx->SetUsingAbsoluteScale(true);
	AreaFx->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	AreaFx->SetCanEverAffectNavigation(false);
	AreaFx->SetCastShadow(false);
	AreaFx->bUseAsyncCooking = false;
	BladeTrailMaterial = TSoftObjectPtr<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/EclipseZero/VFX/M_RastroLamina.M_RastroLamina")));

	WeaponVisual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("WeaponVisual"));
	WeaponVisual->SetupAttachment(RootComponent);
	WeaponVisual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	WeaponVisual->SetCanEverAffectNavigation(false);
	WeaponVisual->SetVisibility(false);

	ArmorVisual = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("ArmorVisual"));
	ArmorVisual->SetupAttachment(RootComponent);
	ArmorVisual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	ArmorVisual->SetCanEverAffectNavigation(false);
	ArmorVisual->SetVisibility(false);

	Attributes =CreateDefaultSubobject<UEZAttributeComponent>(TEXT("Attributes"));
	Attributes->Team = EEZTeam::Heroes;
	Combat = CreateDefaultSubobject<UEZCombatComponent>(TEXT("Combat"));
	Progression = CreateDefaultSubobject<UEZProgressionComponent>(TEXT("Progression"));
	Abilities = CreateDefaultSubobject<UEZAbilityComponent>(TEXT("Abilities"));
	Inventory = CreateDefaultSubobject<UEZInventoryComponent>(TEXT("Inventory"));
}

void AEZHeroCharacter::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	if (HeroDefinition)
	{
		ApplyHeroDefinition(HeroDefinition);
	}
}

void AEZHeroCharacter::BeginPlay()
{
	Super::BeginPlay();

	if (HeroDefinition)
	{
		ApplyHeroDefinition(HeroDefinition);
	}
	Attributes->OnDeath.AddDynamic(this, &AEZHeroCharacter::HandleDeath);
	Progression->OnLevelUp.AddDynamic(this, &AEZHeroCharacter::HandleLevelUp);
	Progression->OnXPGained.AddDynamic(this, &AEZHeroCharacter::HandleXPGained);
	Combat->OnAttackStarted.AddDynamic(this, &AEZHeroCharacter::HandleAttackStarted);
	Combat->OnHitLanded.AddDynamic(this, &AEZHeroCharacter::HandleHitFx);

	CameraMode = StartCameraMode;
	DesiredIsoArm = FMath::Clamp(IsoArmLength, IsoArmRange.X, IsoArmRange.Y);
	DesiredTpsArm = FMath::Clamp(TpsArmLength, TpsArmRange.X, TpsArmRange.Y);
	ApplyCameraModeInstant();
	UpdateMoveSpeed();

	UE_LOG(LogEclipseZero, Log, TEXT("Herói %s pronto (câmera %s, corrida %.0f cm/s)."),
		HeroDefinition ? *HeroDefinition->HeroId.ToString() : TEXT("sem definição"),
		CameraMode == EEZCameraMode::Isometric ? TEXT("isométrica") : TEXT("3ª pessoa"), RunSpeed);
}

void AEZHeroCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (bBursting)
	{
		AddMovementInput(BurstDirection, 1.f);
	}
	UpdateGamepadLook(DeltaSeconds);
	UpdateCamera(DeltaSeconds);
	UpdateAnimation(DeltaSeconds);
	UpdateWeapon();
	UpdateBladeTrail(DeltaSeconds);
	UpdatePowerFx();
	UpdateWeaponAura();
	UpdateHairWind(DeltaSeconds);
	UpdateHelmet(DeltaSeconds);
	UpdateClothWind(DeltaSeconds);
}

void AEZHeroCharacter::UpdateHairWind(float DeltaSeconds)
{
	HairWindTimer -= DeltaSeconds;
	if (HairWindTimer > 0.f || HairWindSpeed <= 0.f)
	{
		return;
	}
	HairWindTimer = 0.1f;
	AActor* MH = GetMetaHumanActor();
	if (!MH)
	{
		return;
	}
	const UEZWindSubsystem* Wind = GetWorld()->GetSubsystem<UEZWindSubsystem>();
	const FVector Dir = Wind ? Wind->GetWindDirection().GetSafeNormal() : FVector::ForwardVector;
	const float Intensity = Wind ? Wind->GetCurrentIntensity() : 1.f;
	const float T = GetWorld()->GetTimeSeconds();
	const float Gust = 1.f + 0.35f * FMath::Sin(T * 1.7f) + 0.2f * FMath::Sin(T * 4.3f + 1.3f);   // rajadas suaves
	const FVector Air = Dir * Intensity * HairWindSpeed * Gust;
	TArray<UGroomComponent*> Grooms;
	MH->GetComponents(Grooms);
	for (UGroomComponent* G : Grooms)
	{
		const UGroomAsset* Asset = G ? G->GroomAsset.Get() : nullptr;
		const FString Nome = Asset ? Asset->GetName() : FString();
		// só o cabelo (Hair_*): barba, bigode, sobrancelhas, cílios e penugem ficam presos ao rosto
		if (!Nome.StartsWith(TEXT("Hair_")))
		{
			continue;
		}
		FHairSimulationSettings& S = G->SimulationSettings;
		if (!S.bOverrideSettings || !S.SolverSettings.bEnableSimulation)
		{
			S.bOverrideSettings = true;
			S.SolverSettings.bEnableSimulation = true;
			G->SetEnableSimulation(true);
		}
		S.ExternalForces.AirVelocity = Air;
		S.ExternalForces.AirDrag = 0.2f;
	}
}

void AEZHeroCharacter::SetSplineFxPoints(AActor* Fx, const TArray<FVector>& Points, bool bLoop)
{
	if (USplineComponent* Spline = Fx ? Fx->FindComponentByClass<USplineComponent>() : nullptr)
	{
		Spline->SetSplinePoints(Points, ESplineCoordinateSpace::World, false);
		Spline->SetClosedLoop(bLoop, false);
		Spline->UpdateSpline();
	}
}

AActor* AEZHeroCharacter::SpawnSplineFx(const TSoftClassPtr<AActor>& Class, const TArray<FVector>& Points, bool bLoop)
{
	UClass* Cls = Class.LoadSynchronous();
	if (!Cls || Points.Num() < 2)
	{
		return nullptr;
	}
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AActor* Fx = GetWorld()->SpawnActor<AActor>(Cls, FTransform(Points[0]), P);
	if (!Fx)
	{
		return nullptr;
	}
	Fx->SetActorEnableCollision(false);
	Fx->SetOwner(this);
	SetSplineFxPoints(Fx, Points, bLoop);
	if (UNiagaraComponent* N = Fx->FindComponentByClass<UNiagaraComponent>())
	{
		for (const TPair<FName, float>& KV : HeroDefinition->PowerFxParams)
		{
			N->SetVariableFloat(KV.Key, KV.Value);
		}
		N->ReinitializeSystem();     // relê a spline já com os pontos novos
	}
	return Fx;
}

TArray<int32> AEZHeroCharacter::GetPowerFxCounts() const
{
	const UNiagaraComponent* N = BladeLightning ? BladeLightning->FindComponentByClass<UNiagaraComponent>() : nullptr;
	return {N && N->IsActive() ? 1 : 0, TempFx.Num()};
}

void AEZHeroCharacter::HandleHitFx(const FEZHitResult& Hit)
{
	// Arco elétrico do fio da espada até o alvo atingido
	if (!HeroDefinition || HeroDefinition->PowerLightningFx.IsNull() || !Hit.Target)
	{
		return;
	}
	const TArray<FVector> Blade = Combat->GetBladePoints();
	const FVector From = Blade.Num() ? Blade.Last() : GetActorLocation() + FVector(0, 0, 60);
	const FVector To = Hit.Target->GetActorLocation() + FVector(0, 0, 30);
	const FVector Jit = FMath::VRand() * 35.f;
	if (AActor* Fx = SpawnSplineFx(HeroDefinition->PowerLightningFx, {From, FMath::Lerp(From, To, 0.5f) + Jit, To}, false))
	{
		Fx->SetLifeSpan(1.f);      // segurança: some mesmo se o herói parar de atualizar
		TempFx.Add({Fx, GetWorld()->GetTimeSeconds() + 0.35, Hit.Target, Jit});
	}
}

void AEZHeroCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (BladeLightning)
	{
		BladeLightning->Destroy();
		BladeLightning = nullptr;
	}
	if (WeaponAura)
	{
		WeaponAura->Destroy();
		WeaponAura = nullptr;
	}
	for (const FTempFx& F : TempFx)
	{
		if (AActor* A = F.Actor.Get())
		{
			A->Destroy();
		}
	}
	TempFx.Reset();
	Super::EndPlay(EndPlayReason);
}

void AEZHeroCharacter::UpdatePowerFx()
{
	if (!HeroDefinition)
	{
		return;
	}
	const double Now = GetWorld()->GetTimeSeconds();
	// Raio na lâmina: durante o golpe, da base à ponta, seguindo a espada
	if (!HeroDefinition->PowerLightningFx.IsNull())
	{
		const bool bOn = Combat->IsAttacking() && bWeaponDrawn;
		const TArray<FVector> Blade = Combat->GetBladePoints();
		if (bOn && Blade.Num() >= 2)
		{
			const TArray<FVector> Pts = {Blade[0], Blade[Blade.Num() / 2], Blade.Last()};
			if (!BladeLightning)
			{
				BladeLightning = SpawnSplineFx(HeroDefinition->PowerLightningFx, Pts, false);
			}
			else
			{
				SetSplineFxPoints(BladeLightning, Pts, false);
				UNiagaraComponent* N = BladeLightning->FindComponentByClass<UNiagaraComponent>();
				if (N && !N->IsActive())
				{
					N->Activate(true);
				}
			}
		}
		else if (BladeLightning)
		{
			UNiagaraComponent* N = BladeLightning->FindComponentByClass<UNiagaraComponent>();
			if (N && N->IsActive())
			{
				N->Deactivate();
			}
		}
	}
	// Anel de energia no chão: golpes de área e poderes, uma vez por golpe, no começo da fase ativa
	if (Combat->IsAttacking() && !HeroDefinition->PowerRingFx.IsNull())
	{
		const FName Id = Combat->GetCurrentAttackId();
		const float T = Combat->GetAttackTime();
		if (Id != PowerFxAttack || T < PowerFxLastT)
		{
			PowerFxAttack = Id;
			PowerFxLastT = -1.f;
		}
		const FEZAttackDef* Def = Combat->FindAttack(Id);
		if (Def && (Def->Shape == EEZHitShape::Circle || Def->bAbility) && PowerFxLastT < Def->Windup && T >= Def->Windup)
		{
			const float R = FMath::Max(140.f, (Def->Shape == EEZHitShape::Circle ? Def->Radius : 220.f) * 0.75f);
			const FVector C = GetActorLocation() - FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() - 8.f);
			TArray<FVector> Ring;
			for (int32 i = 0; i < 12; ++i)
			{
				const float A = 2.f * PI * i / 12.f;
				Ring.Add(C + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0.f));
			}
			if (AActor* Fx = SpawnSplineFx(HeroDefinition->PowerRingFx, Ring, true))
			{
				Fx->SetLifeSpan(Def->Active + 1.5f);
				TempFx.Add({Fx, Now + Def->Active + 0.7f, nullptr, FVector::ZeroVector});
			}
		}
		PowerFxLastT = T;
	}
	else
	{
		PowerFxAttack = NAME_None;
		PowerFxLastT = -1.f;
	}
	// Temporários: arcos seguem o alvo; somem no fim
	for (int32 i = TempFx.Num() - 1; i >= 0; --i)
	{
		FTempFx& F = TempFx[i];
		AActor* A = F.Actor.Get();
		if (!A || Now >= F.End)
		{
			if (A)
			{
				A->Destroy();
			}
			TempFx.RemoveAt(i);
			continue;
		}
		if (AActor* Tg = F.Target.Get())
		{
			const TArray<FVector> Blade = Combat->GetBladePoints();
			const FVector From = Blade.Num() ? Blade.Last() : GetActorLocation();
			const FVector To = Tg->GetActorLocation() + FVector(0, 0, 30);
			SetSplineFxPoints(A, {From, FMath::Lerp(From, To, 0.5f) + F.Jitter, To}, false);
		}
	}
}

float AEZHeroCharacter::GetDodgeReadyFraction() const
{
	const double Now = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	return DodgeCooldown > 0.f ? FMath::Clamp(1.f - static_cast<float>((NextDodgeTime - Now) / DodgeCooldown), 0.f, 1.f) : 1.f;
}

void AEZHeroCharacter::UpdateAreaFx()
{
	const double Now = GetWorld()->GetTimeSeconds();
	AreaRings.RemoveAll([Now](const FAreaRing& A) { return Now - A.Start > A.Life; });
	if (AreaRings.Num() == 0)
	{
		if (AreaFx->GetNumSections() > 0)
		{
			AreaFx->ClearAllMeshSections();
		}
		return;
	}
	TArray<FVector> V;
	TArray<int32> Tri;
	TArray<FVector2D> UV;
	TArray<FLinearColor> Col;
	constexpr int32 Seg = 48;
	auto Quad = [&Tri](int32 A, int32 B, int32 C, int32 D) { Tri.Append({A, B, C, A, C, D}); };
	for (const FAreaRing& A : AreaRings)
	{
		const float Age = static_cast<float>(Now - A.Start);
		const float G = FMath::Clamp(Age / A.Grow, 0.f, 1.f);
		const float Outer = A.Radius * (1.f - FMath::Square(1.f - G));          // sai rápido e desacelera
		const float Band = FMath::Max(35.f, A.Radius * 0.28f);
		const float Inner = FMath::Max(0.f, Outer - Band);
		const float Fade = FMath::Clamp(1.f - (Age - A.Grow) / (A.Life - A.Grow), 0.f, 1.f);
		const float AgeUV = 1.f - Fade;                                          // material: borda nova brilha mais
		FLinearColor C = FMath::Lerp(A.Core, A.Edge, G);
		C.A = Fade;
		const float Wall = FMath::Lerp(90.f, 25.f, G);                          // parede de choque baixa na borda
		const int32 Base = V.Num();
		for (int32 i = 0; i <= Seg; ++i)
		{
			const float Ang = 2.f * PI * i / Seg;
			const FVector Dir(FMath::Cos(Ang), FMath::Sin(Ang), 0.f);
			V.Add(A.Center + Dir * Inner);                                       // anel no chão: dentro -> fora
			V.Add(A.Center + Dir * Outer);
			V.Add(A.Center + Dir * Outer + FVector(0.f, 0.f, Wall));             // parede: chão -> alto
			UV.Append({FVector2D(AgeUV, 0.f), FVector2D(AgeUV, 1.f), FVector2D(AgeUV, 0.f)});
			Col.Append({C, C, C});
		}
		for (int32 i = 0; i < Seg; ++i)
		{
			const int32 a = Base + i * 3, b = Base + (i + 1) * 3;
			Quad(a, a + 1, b + 1, b);              // chão
			Quad(a + 1, a + 2, b + 2, b + 1);      // parede
		}
	}
	AreaFx->CreateMeshSection_LinearColor(0, V, Tri, TArray<FVector>(), UV, Col, TArray<FProcMeshTangent>(), false);
	if (UMaterialInterface* Mat = BladeTrailMaterial.LoadSynchronous())
	{
		AreaFx->SetMaterial(0, Mat);
	}
}

void AEZHeroCharacter::UpdateBladeTrail(float DeltaSeconds)
{
	const double Now = GetWorld()->GetTimeSeconds();
	if (Combat->IsAttacking() && bWeaponDrawn)
	{
		const FName Id = Combat->GetCurrentAttackId();
		const float T = Combat->GetAttackTime();
		if (Id != TrailAttack || T < TrailLastT)
		{
			TrailAttack = Id;      // golpe novo (ou o mesmo de novo): outra faixa, sem ligar à anterior
			TrailLastT = -1.f;
			++TrailSwing;
			bAreaSpawned = false;
		}
		const FEZAttackDef* AreaDef = Combat->FindAttack(Id);
		if (AreaDef && AreaDef->Shape == EEZHitShape::Circle && !bAreaSpawned && T >= AreaDef->Windup)
		{
			// anel de área quando a fase ativa começa, no chão, deslocado Offset para a frente
			bAreaSpawned = true;
			const float Feet = GetActorLocation().Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4.f;
			FVector C = GetActorLocation() + GetActorForwardVector().GetSafeNormal2D() * AreaDef->Offset;
			C.Z = Feet;
			AreaRings.Add({C, FMath::Max(AreaDef->Radius, 50.f), Now, FMath::Max(AreaDef->Active, 0.12f),
				FMath::Max(AreaDef->Active, 0.12f) + 0.4f, AreaDef->CoreColor, AreaDef->Color});
		}
		if (const FEZAttackDef* Def = AreaDef)
		{
			// do fim da preparação até logo depois da fase ativa (a janela do corte está alinhada a ela)
			const float A = FMath::Max(0.f, Def->Windup - 0.03f);
			const float B = Def->Windup + Def->Active + 0.06f;
			const float From = FMath::Max(TrailLastT < 0.f ? A : TrailLastT, A);
			const float To = FMath::Min(T, B);
			if (To > From)
			{
				const int32 N = FMath::Clamp(FMath::CeilToInt((To - From) * 120.f), 1, 48);
				for (int32 i = (TrailLastT < 0.f ? 0 : 1); i <= N; ++i)
				{
					const float Tt = FMath::Lerp(From, To, static_cast<float>(i) / N);
					TArray<FVector> P = Combat->SampleBladeAt(Tt);
					if (P.Num() < 2)
					{
						P = Combat->GetBladePoints();   // sem amostrador: um pedaço por quadro
						if (P.Num() < 2)
						{
							break;
						}
						i = N;
					}
					TrailSamples.Add({P[0], P.Last(), Now - (T - Tt), Def->CoreColor, Def->Color, TrailSwing});
				}
			}
		}
		TrailLastT = T;
	}
	else
	{
		TrailAttack = NAME_None;
		TrailLastT = -1.f;
	}

	UpdateAreaFx();
	TrailSamples.RemoveAll([Now, this](const FTrailSample& S) { return Now - S.Time > BladeTrailLife; });
	if (TrailSamples.Num() < 2)
	{
		if (BladeTrail->GetNumSections() > 0)
		{
			BladeTrail->ClearAllMeshSections();
		}
		return;
	}
	TArray<FVector> V;
	TArray<int32> Tri;
	TArray<FVector2D> UV;
	TArray<FLinearColor> Col;
	V.Reserve(TrailSamples.Num() * 2);
	for (int32 i = 0; i < TrailSamples.Num(); ++i)
	{
		const FTrailSample& S = TrailSamples[i];
		const float Age = FMath::Clamp(static_cast<float>((Now - S.Time) / BladeTrailLife), 0.f, 1.f);
		FLinearColor C = FMath::Lerp(S.Core, S.Edge, FMath::Min(1.f, Age * 2.f));
		C.A = 1.f - Age;
		V.Add(S.Base);
		V.Add(S.Tip);
		UV.Add(FVector2D(Age, 0.f));
		UV.Add(FVector2D(Age, 1.f));
		Col.Add(C);
		Col.Add(C);
		if (i > 0 && TrailSamples[i - 1].Swing == S.Swing)
		{
			const int32 B0 = (i - 1) * 2, T0 = B0 + 1, B1 = i * 2, T1 = B1 + 1;
			Tri.Append({B0, T0, T1, B0, T1, B1});
		}
	}
	BladeTrail->CreateMeshSection_LinearColor(0, V, Tri, TArray<FVector>(), UV, Col, TArray<FProcMeshTangent>(), false);
	if (UMaterialInterface* Mat = BladeTrailMaterial.LoadSynchronous())
	{
		BladeTrail->SetMaterial(0, Mat);
	}
}

// ---- MetaHuman e arma ----------------------------------------------------------------------------

AActor* AEZHeroCharacter::GetMetaHumanActor() const
{
	return MetaHumanVisual ? MetaHumanVisual->GetChildActor() : nullptr;
}

USkeletalMeshComponent* AEZHeroCharacter::GetAnimMesh() const
{
	if (bMetaHumanHeadOnly)   // só a cabeça é do MetaHuman: o corpo original continua animando
	{
		return GetMesh();
	}
	if (MetaHumanBody.IsValid())
	{
		return MetaHumanBody.Get();
	}
	if (AActor* MH = GetMetaHumanActor())
	{
		TArray<USkeletalMeshComponent*> Meshes;
		MH->GetComponents(Meshes);
		for (USkeletalMeshComponent* M : Meshes)
		{
			if (M->GetFName() == TEXT("Body"))
			{
				MetaHumanBody = M;
				return M;
			}
		}
	}
	return GetMesh();
}

FString AEZHeroCharacter::GetCurrentAnimName() const
{
	return CurrentAnimAsset ? CurrentAnimAsset->GetName() : FString();
}

void AEZHeroCharacter::SetupMetaHuman()
{
	AActor* MH = GetMetaHumanActor();
	if (!MH)
	{
		return;
	}
	MetaHumanBody = nullptr;
	// O MetaHuman é só visual: a cápsula do herói cuida da colisão e a câmera não deve bater nele
	TArray<UPrimitiveComponent*> Prims;
	MH->GetComponents(Prims);
	for (UPrimitiveComponent* P : Prims)
	{
		P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		P->SetCanEverAffectNavigation(false);
	}
	if (bMetaHumanHeadOnly)
	{
		ClearArmorPieces();
		SetupMetaHumanHead(MH);
		CurrentAnimAsset = nullptr;
		AttachWeapon(bWeaponDrawn);
		return;
	}
	USkeletalMeshComponent* Body = GetAnimMesh();
	if (Body && Body != GetMesh())
	{
		Body->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
		USkeletalMesh* Armor = HeroDefinition ? HeroDefinition->ArmorMesh.LoadSynchronous() : nullptr;
		ArmorVisual->SetSkeletalMeshAsset(Armor);
		if (Armor)
		{
			ArmorVisual->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
			ArmorVisual->SetLeaderPoseComponent(Body);
			ArmorVisual->bUseBoundsFromLeaderPoseComponent = !Armor->HasActiveClothingAssets();   // ver SetupArmorPieces
			ArmorVisual->SetBoundsScale(ArmorVisual->bUseBoundsFromLeaderPoseComponent ? 1.15f : 1.f);
		}
		ArmorVisual->SetVisibility(Armor != nullptr);
		SetupArmorPieces(Body);   // Kael v2: várias peças (camisa, peitoral, calça, botas, manoplas, Tassete, manto) + elmo
		const bool bHasArmor = Armor || ArmorPieceVisuals.Num() > 0;

		// Roupa padrão do Creator e corpo por baixo da armadura: escondidos (sem propagar para rosto/armadura/arma).
		// O corpo aparece de novo se uma peça sobre a pele foi tirada no inventário (UpdateBodyUnderArmor).
		UpdateBodyUnderArmor();
		TArray<USkeletalMeshComponent*> Parts;
		MH->GetComponents(Parts);
		for (USkeletalMeshComponent* Part : Parts)
		{
			if (Part == Body)
			{
				continue;
			}
			else if (Part->GetFName() != TEXT("Face") && !ArmorPieceVisuals.Contains(Part) && Part != HelmetVisual)
			{
				Part->SetVisibility(!bHasArmor, false);
			}
		}
	}
	CurrentAnimAsset = nullptr;
	AttachWeapon(bWeaponDrawn);
}

void AEZHeroCharacter::SetupMetaHumanHead(AActor* MH)
{
	// Só o rosto (com cabelo, sobrancelhas, cílios — grooms presos ao rosto) aparece; corpo e roupa do MetaHuman não
	USkeletalMeshComponent* Face = nullptr;
	TArray<USkeletalMeshComponent*> Parts;
	MH->GetComponents(Parts);
	for (USkeletalMeshComponent* P : Parts)
	{
		if (P->GetFName() == TEXT("Face"))
		{
			Face = P;
		}
	}
	for (USkeletalMeshComponent* P : Parts)
	{
		if (P != Face)
		{
			P->SetVisibility(false, false);
		}
	}
	// Colo/peito do rosto do MetaHuman recolhido para dentro da gola (morph gravado por Tools/MetaHuman/mh_colo.py)
	if (Face)
	{
		Face->SetMorphTarget(TEXT("EZ_esconder_colo"), 1.f, false);
	}
	ArmorVisual->SetSkeletalMeshAsset(nullptr);
	ArmorVisual->SetVisibility(false);

	USkeletalMeshComponent* BodyMesh = GetMesh();
	USkeletalMesh* BodyAsset = BodyMesh->GetSkeletalMeshAsset();
	USkeletalMesh* FaceAsset = Face ? Face->GetSkeletalMeshAsset() : nullptr;
	const FName HeadBone = HeroDefinition->MetaHumanHeadBone;
	if (!BodyAsset || !FaceAsset)
	{
		return;
	}
	const FReferenceSkeleton& BodyRef = BodyAsset->GetRefSkeleton();
	const FReferenceSkeleton& FaceRef = FaceAsset->GetRefSkeleton();
	const int32 BodyHead = BodyRef.FindBoneIndex(HeadBone);
	const int32 FaceHead = FaceRef.FindBoneIndex(TEXT("head"));
	const int32 Foot = BodyRef.FindBoneIndex(TEXT("foot_l"));
	const int32 Ball = BodyRef.FindBoneIndex(TEXT("ball_l"));
	if (BodyHead == INDEX_NONE || FaceHead == INDEX_NONE)
	{
		UE_LOG(LogEclipseZero, Warning, TEXT("Cabeça MetaHuman: osso '%s' não encontrado."), *HeadBone.ToString());
		return;
	}

	// A cabeça original some (os vértices presos ao osso da cabeça)
	BodyMesh->HideBoneByName(HeadBone, EPhysBodyOp::PBO_None);
	HiddenHeadBone = HeadBone;

	// Tudo na pose de referência (não depende da animação do momento), no espaço da malha do corpo
	const FTransform BodyHeadCS = FAnimationRuntime::GetComponentSpaceTransformRefPose(BodyRef, BodyHead);
	const FTransform FaceHeadCS = FAnimationRuntime::GetComponentSpaceTransformRefPose(FaceRef, FaceHead);
	const FTransform FaceToActor = Face->GetComponentTransform().GetRelativeTransform(MH->GetActorTransform());
	const FVector MHHead = (FaceHeadCS * FaceToActor).GetLocation();   // cabeça no espaço do ator MetaHuman

	float Scale = HeroDefinition->MetaHumanHeadScale;
	if (Scale <= 0.f)
	{
		const float BodyZ = BodyHeadCS.GetLocation().Z;
		Scale = (MHHead.Z > 1.f && BodyZ > 1.f) ? BodyZ / MHHead.Z : 1.f;
	}
	// Frente do corpo: do pé para a bola do pé. O MetaHuman olha para +Y no próprio espaço.
	FVector Forward = FVector::ForwardVector;
	if (Foot != INDEX_NONE && Ball != INDEX_NONE)
	{
		Forward = FAnimationRuntime::GetComponentSpaceTransformRefPose(BodyRef, Ball).GetLocation()
			- FAnimationRuntime::GetComponentSpaceTransformRefPose(BodyRef, Foot).GetLocation();
		Forward.Z = 0.f;
		Forward = Forward.GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector);
	}
	const FQuat Rot = FRotator(0.f, FMath::RadiansToDegrees(FMath::Atan2(Forward.Y, Forward.X)) - 90.f, 0.f).Quaternion();
	const FVector Offset = BodyMesh->GetRelativeRotation().UnrotateVector(HeroDefinition->MetaHumanHeadOffset);
	const FVector Pos = BodyHeadCS.GetLocation() + Offset - Rot.RotateVector(MHHead * Scale);
	const FTransform MHInBody(Rot, Pos, FVector(Scale));

	// Preso a um osso VISÍVEL (pescoço): o osso da cabeça está escondido e não passa a animação ao que está preso nele
	FName AttachBone = HeroDefinition->MetaHumanAttachBone;
	int32 AttachIndex = AttachBone.IsNone() ? INDEX_NONE : BodyRef.FindBoneIndex(AttachBone);
	if (AttachIndex == INDEX_NONE || AttachBone == HeadBone)
	{
		AttachIndex = BodyRef.GetParentIndex(BodyHead);
		AttachBone = AttachIndex != INDEX_NONE ? BodyRef.GetBoneName(AttachIndex) : HeadBone;
	}
	const FTransform AttachCS = AttachIndex != INDEX_NONE ? FAnimationRuntime::GetComponentSpaceTransformRefPose(BodyRef, AttachIndex) : BodyHeadCS;
	MetaHumanVisual->AttachToComponent(BodyMesh, FAttachmentTransformRules::SnapToTargetIncludingScale, AttachBone);
	MetaHumanVisual->SetRelativeTransform(MHInBody.GetRelativeTransform(AttachCS));
	UE_LOG(LogEclipseZero, Log, TEXT("Cabeça MetaHuman no lugar de '%s', presa em '%s' (escala %.3f)."), *HeadBone.ToString(), *AttachBone.ToString(), Scale);
}

void AEZHeroCharacter::AttachWeapon(bool bInHand)
{
	bWeaponDrawn = bInHand;
	UStaticMesh* WeaponMesh = HeroDefinition ? HeroDefinition->WeaponMesh.LoadSynchronous() : nullptr;
	USkeletalMeshComponent* Target = GetAnimMesh();
	const bool bShow = WeaponMesh && Target && Target->GetSkeletalMeshAsset() && !Attributes->IsDead();
	WeaponVisual->SetStaticMesh(WeaponMesh);
	WeaponVisual->SetVisibility(bShow);
	if (!bShow)
	{
		return;
	}
	const FName Bone = bInHand ? HeroDefinition->WeaponHandBone : HeroDefinition->WeaponBackBone;
	WeaponVisual->AttachToComponent(Target, FAttachmentTransformRules::SnapToTargetNotIncludingScale, Bone);
	WeaponVisual->SetRelativeTransform(bInHand ? HeroDefinition->WeaponHandTransform : HeroDefinition->WeaponBackTransform);
	// M_Frostmourne_Master: DrawnBlend 0 = embainhada (brilho reduzido), 1 = empunhada. Sem efeito em materiais sem o parâmetro.
	WeaponVisual->SetScalarParameterValueOnMaterials(TEXT("DrawnBlend"), bInHand ? 1.f : 0.f);

	// Lâmina para o acerto do combate: eixo mais longo da malha; a ponta é a extremidade mais longe da mão
	const FBox Box = WeaponMesh->GetBoundingBox();
	const FVector Ext = Box.GetExtent();
	const int32 Axis = Ext.X >= Ext.Y && Ext.X >= Ext.Z ? 0 : (Ext.Y >= Ext.Z ? 1 : 2);
	FVector EndA = Box.GetCenter(), EndB = Box.GetCenter();
	EndA[Axis] = Box.Min[Axis];
	EndB[Axis] = Box.Max[Axis];
	const FVector HandInWeapon = HeroDefinition->WeaponHandTransform.InverseTransformPosition(FVector::ZeroVector);
	const bool bTipIsA = FVector::DistSquared(EndA, HandInWeapon) > FVector::DistSquared(EndB, HandInWeapon);
	const FVector Tip = bTipIsA ? EndA : EndB;
	// base da lâmina: a empunhadura (posição da mão projetada no eixo da arma) um pouco na direção da ponta, para
	// passar da guarda. Vale para cabos curtos (espada antiga) e longos (Azure Nightblade, cabo de 70 cm).
	FVector Grip = Box.GetCenter();
	Grip[Axis] = FMath::Clamp(HandInWeapon[Axis], Box.Min[Axis], Box.Max[Axis]);
	BladeBaseLocal = FMath::Lerp(Grip, Tip, 0.12f);
	BladeTipLocal = Tip;
	// a aura segue a lâmina nas duas posições (mão e costas): pontos no espaço da malha da arma
	AuraBaseLocal = BladeBaseLocal;
	AuraTipLocal = Tip;
	if (!bInHand)
	{
		Combat->SetBlade(nullptr, FVector::ZeroVector, FVector::ZeroVector);
		return;
	}
	Combat->SetBlade(WeaponVisual, BladeBaseLocal, BladeTipLocal);
}

bool AEZHeroCharacter::HasWeaponAura() const
{
	const UNiagaraComponent* N = WeaponAura ? WeaponAura->FindComponentByClass<UNiagaraComponent>() : nullptr;
	return N && N->IsActive();
}

void AEZHeroCharacter::UpdateWeaponAura()
{
	if (!HeroDefinition || HeroDefinition->WeaponAuraFx.IsNull())
	{
		return;
	}
	const bool bVisible = WeaponVisual && WeaponVisual->IsVisible() && WeaponVisual->GetStaticMesh() && !AuraTipLocal.IsZero();
	UNiagaraComponent* N = WeaponAura ? WeaponAura->FindComponentByClass<UNiagaraComponent>() : nullptr;
	if (!bVisible)
	{
		if (N && N->IsActive())
		{
			N->Deactivate();
		}
		return;
	}
	const FTransform W = WeaponVisual->GetComponentTransform();
	const FVector A = W.TransformPosition(AuraBaseLocal);
	const FVector B = W.TransformPosition(AuraTipLocal);
	const TArray<FVector> Pts = {A, FMath::Lerp(A, B, 0.5f), B};
	if (!WeaponAura)
	{
		// SpawnSplineFx aplica os PowerFxParams; a aura usa os seus próprios logo depois
		WeaponAura = SpawnSplineFx(HeroDefinition->WeaponAuraFx, Pts, false);
		N = WeaponAura ? WeaponAura->FindComponentByClass<UNiagaraComponent>() : nullptr;
		if (N)
		{
			for (const TPair<FName, float>& KV : HeroDefinition->WeaponAuraParams)
			{
				N->SetVariableFloat(KV.Key, KV.Value);
			}
			N->ReinitializeSystem();
		}
		WeaponAuraBrightness = -1.f;
	}
	else
	{
		SetSplineFxPoints(WeaponAura, Pts, false);
		if (N && !N->IsActive())
		{
			N->Activate(true);
		}
	}
	// mais forte com a arma na mão (combate)
	if (N)
	{
		const float* Base = HeroDefinition->WeaponAuraParams.Find(TEXT("_Brightness"));
		const float Want = (Base ? *Base : 1.f) * (bWeaponDrawn ? HeroDefinition->WeaponAuraCombatBoost : 1.f);
		if (!FMath::IsNearlyEqual(Want, WeaponAuraBrightness))
		{
			N->SetVariableFloat(TEXT("_Brightness"), Want);
			WeaponAuraBrightness = Want;
		}
	}
}

void AEZHeroCharacter::UpdateWeapon()
{
	if (!HeroDefinition || HeroDefinition->WeaponMesh.IsNull())
	{
		return;
	}
	const double Now = GetWorld()->GetTimeSeconds();
	// Inimigo vivo perto mantém a arma na mão (checa 2×/s; não precisa a cada quadro)
	if (Now >= NextEnemyCheck)
	{
		NextEnemyCheck = Now + 0.5;
		bEnemyNear = false;
		const float R2 = FMath::Square(HeroDefinition->WeaponKeepDrawnEnemyRadius);
		for (TActorIterator<AEZEnemyCharacter> It(GetWorld()); It && R2 > 0.f; ++It)
		{
			const UEZAttributeComponent* A = It->FindComponentByClass<UEZAttributeComponent>();
			if (A && !A->IsDead() && FVector::DistSquared(It->GetActorLocation(), GetActorLocation()) < R2)
			{
				bEnemyNear = true;
				break;
			}
		}
	}
	// Combate ativo: golpe, carga, esquiva/dash, tempo depois do último golpe/dano, ou inimigo perto
	const bool bWant = !bForceSheathe && (bManualDrawn || Combat->IsCharging() || Combat->IsAttacking() || bBursting || bEnemyNear
		|| (Now - LastCombatTime) < HeroDefinition->WeaponDrawnSeconds);
	if (bDrawing)
	{
		// sacando: a arma passa para a mão na pega; o golpe pedido sai logo depois
		LastCombatTime = Now;
		if (Now >= DrawAttachAt && !bWeaponDrawn)
		{
			AttachWeapon(true);
		}
		if (Now >= DrawReleaseAt)
		{
			bDrawing = false;
			const uint8 P = PendingAttack;
			PendingAttack = 0;
			if (!bWeaponDrawn)
			{
				AttachWeapon(true);
			}
			if (P == 1)
			{
				Combat->InputLight();
			}
			else if (P >= 2)
			{
				Combat->InputHeavyPressed();
				if (P == 3)
				{
					Combat->InputHeavyReleased();
				}
			}
		}
		return;
	}
	if (bWant)
	{
		if (bSheathing)
		{
			// voltou a lutar durante o guardar: cancela (a arma ainda está na mão)
			bSheathing = false;
		}
		if (!bWeaponDrawn || WeaponVisual->GetAttachParent() != GetAnimMesh())
		{
			// inimigo chegando com a arma nas costas: saca com a animação (golpe já em andamento: direto na mão)
			if (!bWeaponDrawn && !Combat->IsAttacking() && !Combat->IsCharging() && StartDraw())
			{
				return;
			}
			AttachWeapon(true);
		}
		return;
	}
	if (bSheathing)
	{
		if (Now >= SheatheAttachAt)
		{
			bSheathing = false;
			AttachWeapon(false);
		}
		return;
	}
	if (bWeaponDrawn || WeaponVisual->GetAttachParent() != GetAnimMesh())
	{
		if (bIdleVariation)
		{
			// variação de combate (segurando a espada) não pode continuar com a arma indo para as costas
			OneShotTimeLeft = 0.f;
			bIdleVariation = false;
			StillTime = 0.f;
			NextVariationAt = 0.f;
		}
		UAnimSequence* Sheathe = bWeaponDrawn ? HeroDefinition->SheatheAnim.LoadSynchronous() : nullptr;
		if (Sheathe && UsesSkeletalMesh() && !GetCharacterMovement()->IsFalling())
		{
			// gesto de guardar: a arma passa para as costas no instante marcado
			PlayOneShot(Sheathe, 0.f);
			bIdleVariation = false;
			bSheathing = true;
			SheatheAttachAt = Now + FMath::Min(HeroDefinition->SheatheAttachTime, Sheathe->GetPlayLength());
			return;
		}
		AttachWeapon(false);
	}
}

bool AEZHeroCharacter::TryPlayIdleVariation(bool bCombatIdle)
{
	if (!HeroDefinition)
	{
		return false;
	}
	const TArray<TSoftObjectPtr<UAnimSequence>>& List = bCombatIdle ? HeroDefinition->CombatIdleVariations : HeroDefinition->IdleVariations;
	if (List.Num() == 0)
	{
		return false;
	}
	int32 Pick = FMath::RandRange(0, List.Num() - 1);
	if (List.Num() > 1 && Pick == LastVariation)
	{
		Pick = (Pick + 1) % List.Num();      // nunca repete a mesma em seguida
	}
	UAnimSequence* Seq = List[Pick].LoadSynchronous();
	if (!Seq)
	{
		return false;
	}
	LastVariation = Pick;
	PlayOneShot(Seq, 0.f);
	bIdleVariation = true;
	return true;
}

int32 AEZHeroCharacter::GetIdleState() const
{
	if (bSheathing)
	{
		return 4;
	}
	if (bIdleVariation && OneShotTimeLeft > 0.f)
	{
		return bWeaponDrawn ? 3 : 1;
	}
	if (OneShotTimeLeft > 0.f || GetVelocity().Size2D() > 15.f || GetCharacterMovement()->IsFalling())
	{
		return 5;
	}
	return bWeaponDrawn ? 2 : 0;
}

// ---- Animação ------------------------------------------------------------------------------------

bool AEZHeroCharacter::UsesSkeletalMesh() const
{
	USkeletalMeshComponent* M = GetAnimMesh();
	return HeroDefinition && M && M->GetSkeletalMeshAsset() && !UnriggedVisual->IsVisible();
}

bool AEZHeroCharacter::IsAnimCompatible(const UAnimationAsset* Anim) const
{
	// Animação de outro esqueleto desmonta o corpo (ex.: animações do kael_rig no corpo do MetaHuman do Kael v2): ignorada
	const USkeletalMeshComponent* M = GetAnimMesh();
	const USkeleton* Alvo = M && M->GetSkeletalMeshAsset() ? M->GetSkeletalMeshAsset()->GetSkeleton() : nullptr;
	const USkeleton* Dela = Anim ? Anim->GetSkeleton() : nullptr;
	if (!Alvo || !Dela)
	{
		return false;
	}
#if WITH_EDITOR
	return Alvo == Dela || Alvo->IsCompatibleForEditor(Dela);
#else
	return Alvo == Dela;
#endif
}

void AEZHeroCharacter::PlayOneShot(UAnimSequence* Sequence, float Duration)
{
	if (!Sequence || !UsesSkeletalMesh() || !IsAnimCompatible(Sequence))
	{
		return;
	}
	const float Length = Sequence->GetPlayLength();
	// A animação dura o mesmo que a ação do jogo original (ex.: preparação + ativo + recuperação do golpe)
	// Até 1,8×: as animações de captura (Paragon) são mais longas que os tempos do combate original; acelerar mais
	// que isso deforma o golpe. O golpe seguinte do combo interrompe o anterior (PlayOneShot de novo).
	const float Rate = Duration > 0.f ? FMath::Clamp(Length / Duration, 0.4f, 1.8f) : 1.f;
	GetAnimMesh()->PlayAnimation(Sequence, false);
	GetAnimMesh()->SetPlayRate(Rate);
	CurrentAnimAsset = Sequence;
	OneShotTimeLeft = Length / Rate;
}

void AEZHeroCharacter::PlayAttackAnim(FName AttackId, const FEZAttackDef& Def)
{
	UAnimSequence* Sequence = PickAttackAnim(AttackId);
	const float Duration = Def.Windup + Def.Active + Def.Recovery;
	const FVector2D* Window = HeroDefinition ? HeroDefinition->AttackHitWindows.Find(AttackId) : nullptr;
	if (!Sequence || !Window || !UsesSkeletalMesh() || !IsAnimCompatible(Sequence) || Def.Active <= 0.f || Window->Y <= Window->X)
	{
		PlayOneShot(Sequence, Duration);
		const float Rate0 = Sequence && Duration > 0.f ? FMath::Clamp(Sequence->GetPlayLength() / Duration, 0.4f, 1.8f) : 1.f;
		SetupBladeSampler(Sequence, 0.f, Rate0);
		return;
	}
	// Tempo da animação a = Início + Rate * t (t = tempo do golpe). Queremos a(Windup) = X e a(Windup + Active) = Y:
	// o corte da animação acontece exatamente na fase ativa (quando o combate testa o acerto).
	float Rate = FMath::Clamp((Window->Y - Window->X) / Def.Active, 0.6f, 2.f);
	float Start = Window->X - Rate * Def.Windup;
	if (Start < 0.f)
	{
		// preparação da animação mais curta que a do golpe: começa do início, mais devagar, chegando ao corte a tempo
		Start = 0.f;
		Rate = Def.Windup > 0.f ? FMath::Clamp(Window->X / Def.Windup, 0.6f, 2.f) : Rate;
	}
	const float Length = Sequence->GetPlayLength();
	GetAnimMesh()->PlayAnimation(Sequence, false);
	GetAnimMesh()->SetPlayRate(Rate);
	GetAnimMesh()->SetPosition(Start, false);
	CurrentAnimAsset = Sequence;
	// Depois do golpe a continuação da animação segue no máximo 0,35 s (o próximo golpe ou o movimento corta antes)
	OneShotTimeLeft = FMath::Min((Length - Start) / Rate, Duration + 0.35f);
	SetupBladeSampler(Sequence, Start, Rate);
}

void AEZHeroCharacter::SetupBladeSampler(UAnimSequence* Sequence, float Start, float Rate)
{
	USkeletalMeshComponent* M = GetAnimMesh();
	const USkeleton* Skel = Sequence ? Sequence->GetSkeleton() : nullptr;
	if (!Sequence || !Skel || !M || !M->GetSkeletalMeshAsset() || !HeroDefinition || !bWeaponDrawn || BladeTipLocal.IsNearlyZero())
	{
		Combat->SetBladeSampler(nullptr, nullptr);
		return;
	}
	// Cadeia raiz -> mão: índice no esqueleto da animação + pose de referência da malha (ossos sem trilha)
	const FReferenceSkeleton& Ref = M->GetSkeletalMeshAsset()->GetRefSkeleton();
	const FReferenceSkeleton& SkelRef = Skel->GetReferenceSkeleton();
	TArray<TPair<int32, FTransform>> Chain;
	for (int32 i = Ref.FindBoneIndex(HeroDefinition->WeaponHandBone); i != INDEX_NONE; i = Ref.GetParentIndex(i))
	{
		Chain.Insert(TPair<int32, FTransform>(SkelRef.FindBoneIndex(Ref.GetBoneName(i)), Ref.GetRefBonePose()[i]), 0);
	}
	if (Chain.Num() == 0)
	{
		Combat->SetBladeSampler(nullptr, nullptr);
		return;
	}
	const FTransform Grip = HeroDefinition->WeaponHandTransform;
	const FVector Base = BladeBaseLocal;
	const FVector Tip = BladeTipLocal;
	const float Length = Sequence->GetPlayLength();
	TWeakObjectPtr<UAnimSequence> WeakSeq(Sequence);
	Combat->SetBladeSampler([WeakSeq, Chain, Grip, Base, Tip, Start, Rate, Length](float AttackTime, TArray<FVector>& Out) -> bool
	{
		const UAnimSequence* Seq = WeakSeq.Get();
		if (!Seq)
		{
			return false;
		}
		const FAnimExtractContext Ctx(static_cast<double>(FMath::Clamp(Start + Rate * AttackTime, 0.f, Length)));
		FTransform CS = FTransform::Identity;
		for (const TPair<int32, FTransform>& B : Chain)
		{
			FTransform Local = B.Value;
			if (B.Key != INDEX_NONE)
			{
				Seq->GetBoneTransform(Local, FSkeletonPoseBoneIndex(B.Key), Ctx, false);
			}
			CS = Local * CS;
		}
		const FTransform W = Grip * CS;   // espada presa na mão (WeaponHandTransform relativo ao osso)
		Out.Reset();
		for (int32 i = 0; i < 6; ++i)
		{
			Out.Add(W.TransformPosition(FMath::Lerp(Base, Tip, i / 5.f)));
		}
		return true;
	}, M);
}

UAnimSequence* AEZHeroCharacter::PickAttackAnim(FName AttackId) const
{
	if (!HeroDefinition)
	{
		return nullptr;
	}
	if (const TSoftObjectPtr<UAnimSequence>* Own = HeroDefinition->AttackAnims.Find(AttackId))
	{
		if (UAnimSequence* Seq = Own->LoadSynchronous())
		{
			return Seq;
		}
	}
	if (AttackId.ToString().Contains(TEXT("charged")))
	{
		return HeroDefinition->ChargedAttackAnim.LoadSynchronous();
	}
	const FEZAttackDef* Def = Combat->FindAttack(AttackId);
	if (Def && (Def->bHeavy || Def->bHeavyType) && !Def->bLight)
	{
		return HeroDefinition->HeavyAttackAnim.LoadSynchronous();
	}
	const TArray<TSoftObjectPtr<UAnimSequence>>& Light = HeroDefinition->LightAttackAnims;
	if (Light.Num() == 0)
	{
		return nullptr;
	}
	const int32 Step = FMath::Clamp(Combat->GetComboSequence().Len() - 1, 0, Light.Num() - 1);
	return Light[Step].LoadSynchronous();
}

void AEZHeroCharacter::UpdateAnimation(float DeltaSeconds)
{
	if (!UsesSkeletalMesh() || Attributes->IsDead())
	{
		return;
	}
	const float Speed2D = GetVelocity().Size2D();
	const bool bFalling = GetCharacterMovement()->IsFalling();
	// Variação de idle: qualquer movimento, golpe ou queda corta na hora (o jogador manda)
	if (bIdleVariation && (OneShotTimeLeft <= 0.f || Speed2D > 15.f || bFalling || Combat->IsAttacking() || Combat->IsCharging()))
	{
		if (OneShotTimeLeft > 0.f)
		{
			OneShotTimeLeft = 0.f;
		}
		bIdleVariation = false;
	}
	// Fim de golpe andando: a continuação da animação não pode deixar o herói deslizando
	if (OneShotTimeLeft > 0.f && !Combat->IsAttacking() && !Combat->IsCharging() && Speed2D > 150.f
		&& !bFalling && !bBursting && !bPowerCasting)
	{
		OneShotTimeLeft = 0.f;
	}
	// Tempo parado no chão (base do sorteio das variações de idle)
	const bool bStill = Speed2D < 15.f && !bFalling && !Combat->IsAttacking() && !Combat->IsCharging() && !bBursting && !bSheathing;
	if (!bStill || (OneShotTimeLeft > 0.f && !bIdleVariation))
	{
		StillTime = 0.f;
		NextVariationAt = 0.f;
	}
	else if (OneShotTimeLeft <= 0.f && HeroDefinition)
	{
		if (NextVariationAt <= 0.f)
		{
			NextVariationAt = FMath::FRandRange(HeroDefinition->IdleVariationInterval.X, HeroDefinition->IdleVariationInterval.Y);
		}
		StillTime += DeltaSeconds;
		if (StillTime >= NextVariationAt)
		{
			StillTime = 0.f;
			NextVariationAt = 0.f;
			if (TryPlayIdleVariation(bWeaponDrawn))
			{
				return;
			}
		}
	}
	if (OneShotTimeLeft > 0.f)
	{
		OneShotTimeLeft -= DeltaSeconds;
		if (OneShotTimeLeft > 0.f || Combat->IsCharging())
		{
			return;
		}
	}
	UAnimationAsset* Wanted = nullptr;
	bool bLoop = true;
	if (GetCharacterMovement()->IsFalling())
	{
		const bool bRising = GetVelocity().Z > 50.f;
		Wanted = bRising ? static_cast<UAnimationAsset*>(HeroDefinition->JumpAnim.LoadSynchronous())
			: static_cast<UAnimationAsset*>(HeroDefinition->FallAnim.LoadSynchronous());
		bLoop = !bRising;
	}
	else if (IsWeaponDrawn() && GetVelocity().Size2D() < 15.f && !HeroDefinition->CombatIdleAnim.IsNull())
	{
		Wanted = HeroDefinition->CombatIdleAnim.LoadSynchronous();     // guarda de combate com a espada na mão
	}
	else if (!IsWeaponDrawn() && !HeroDefinition->StowedLocomotionBlendSpace.IsNull())
	{
		Wanted = HeroDefinition->StowedLocomotionBlendSpace.LoadSynchronous();   // espada nas costas: braços livres
	}
	else
	{
		Wanted = HeroDefinition->LocomotionBlendSpace.LoadSynchronous();
	}
	if (Wanted && Wanted != CurrentAnimAsset && IsAnimCompatible(Wanted))
	{
		GetAnimMesh()->PlayAnimation(Wanted, bLoop);
		GetAnimMesh()->SetPlayRate(1.f);
		CurrentAnimAsset = Wanted;
	}
	if (UAnimSingleNodeInstance* Instance = GetAnimMesh()->GetSingleNodeInstance())
	{
		if (Cast<UBlendSpace>(CurrentAnimAsset))
		{
			Instance->SetBlendSpacePosition(EZ_PosicaoLocomocao(Cast<UBlendSpace>(CurrentAnimAsset), GetVelocity(), GetActorRotation(), Instance));
		}
	}
}

void AEZHeroCharacter::ApplyHeroDefinition(UEZHeroDefinition* Definition)
{
	HeroDefinition = Definition;
	if (!Definition)
	{
		return;
	}

	Progression->SetBaseStats(Definition->MaxHealth, Definition->MaxEnergy);
	Progression->ApplyLevelStats(true);
	Combat->CombatStyle = Definition->HeroId;
	if (HasActorBegunPlay() || GetWorld()->IsGameWorld())
	{
		Inventory->InitForHero(Definition);   // pode trocar o estilo (ex.: pistola do Orion)
	}
	RunSpeed = Definition->WebMoveSpeed * WebToUnrealSpeed;
	UpdateMoveSpeed();

	// Cabeça original escondida por uma ficha anterior: volta a aparecer
	if (!HiddenHeadBone.IsNone())
	{
		GetMesh()->UnHideBoneByName(HiddenHeadBone);
		HiddenHeadBone = NAME_None;
	}
	UClass* MHClass = Definition->MetaHumanBlueprint.LoadSynchronous();
	USkeletalMesh* OriginalBody = Definition->SkeletalMesh.LoadSynchronous();
	bMetaHumanHeadOnly = MHClass && Definition->bMetaHumanHeadOnly && OriginalBody;

	// MetaHuman: o Blueprint montado pelo Creator é o visual. Inteiro: a malha do personagem fica vazia.
	// Só a cabeça: o corpo original (malha + animações da ficha) continua e recebe a cabeça do MetaHuman.
	if (MHClass)
	{
		UnriggedVisual->SetStaticMesh(nullptr);
		UnriggedVisual->SetVisibility(false);
		if (bMetaHumanHeadOnly)
		{
			GetMesh()->SetSkeletalMeshAsset(OriginalBody);
			GetMesh()->SetRelativeTransform(Definition->SkeletalMeshTransform);
			GetMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
			GetMesh()->SetVisibility(true);
		}
		else
		{
			GetMesh()->SetSkeletalMeshAsset(nullptr);
			GetMesh()->SetVisibility(false);
			MetaHumanVisual->AttachToComponent(GetRootComponent(), FAttachmentTransformRules::SnapToTargetNotIncludingScale);
			MetaHumanVisual->SetRelativeTransform(Definition->MetaHumanTransform);
		}
		if (MetaHumanVisual->GetChildActorClass() != MHClass)
		{
			MetaHumanVisual->SetChildActorClass(MHClass);
		}
		else if (!MetaHumanVisual->GetChildActor())
		{
			MetaHumanVisual->CreateChildActor();
		}
		SetupMetaHuman();
		return;
	}
	if (MetaHumanVisual->GetChildActorClass())
	{
		MetaHumanVisual->SetChildActorClass(nullptr);
		MetaHumanBody = nullptr;
		ArmorVisual->SetSkeletalMeshAsset(nullptr);
		ArmorVisual->SetVisibility(false);
		ClearArmorPieces();
	}

	if (USkeletalMesh* Skeletal = Definition->SkeletalMesh.LoadSynchronous())
	{
		GetMesh()->SetSkeletalMeshAsset(Skeletal);
		GetMesh()->SetRelativeTransform(Definition->SkeletalMeshTransform);
		GetMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		GetMesh()->SetVisibility(true);
		UnriggedVisual->SetStaticMesh(nullptr);
		UnriggedVisual->SetVisibility(false);
		CurrentAnimAsset = nullptr;
		AttachWeapon(bWeaponDrawn);
		return;
	}

	UStaticMesh* Unrigged = Definition->UnriggedMesh.LoadSynchronous();
	UnriggedVisual->SetStaticMesh(Unrigged);
	UnriggedVisual->SetRelativeTransform(Definition->UnriggedMeshTransform);
	UnriggedVisual->SetVisibility(Unrigged != nullptr);
}

// ---- Câmera --------------------------------------------------------------------------------------

void AEZHeroCharacter::ApplyCameraModeInstant()
{
	const bool bIso = CameraMode == EEZCameraMode::Isometric;
	CameraBoom->bUsePawnControlRotation = !bIso;
	CameraBoom->SetUsingAbsoluteRotation(bIso);
	CameraBoom->bDoCollisionTest = !bIso;   // a isométrica fica acima dos prédios, sem encolher
	if (bIso)
	{
		CameraBoom->SetWorldRotation(FRotator(IsoPitch, IsoYaw, 0.f));
		CameraBoom->TargetArmLength = DesiredIsoArm;
		CameraBoom->SocketOffset = FVector::ZeroVector;
	}
	else
	{
		CameraBoom->TargetArmLength = DesiredTpsArm;
		CameraBoom->SocketOffset = TpsSocketOffset;
	}
}

void AEZHeroCharacter::SetCameraMode(EEZCameraMode NewMode)
{
	if (NewMode == CameraMode)
	{
		return;
	}

	// Parte da vista atual para a troca não saltar; o Tick leva a câmera até a pose do modo novo
	const FRotator CurrentView = CameraBoom->GetComponentRotation();
	CameraMode = NewMode;

	const bool bIso = NewMode == EEZCameraMode::Isometric;
	CameraBoom->bUsePawnControlRotation = !bIso;
	CameraBoom->SetUsingAbsoluteRotation(bIso);
	CameraBoom->bDoCollisionTest = !bIso;

	if (bIso)
	{
		CameraBoom->SetWorldRotation(CurrentView);
	}
	else if (AController* PlayerController = GetController())
	{
		PlayerController->SetControlRotation(FRotator(FMath::Max(CurrentView.Pitch, -15.f), CurrentView.Yaw, 0.f));
	}

	UE_LOG(LogEclipseZero, Log, TEXT("Câmera: %s"), bIso ? TEXT("isométrica") : TEXT("3ª pessoa"));
}

void AEZHeroCharacter::ToggleCameraMode()
{
	SetCameraMode(CameraMode == EEZCameraMode::Isometric ? EEZCameraMode::ThirdPerson : EEZCameraMode::Isometric);
}

void AEZHeroCharacter::UpdateCamera(float DeltaSeconds)
{
	const bool bIso = CameraMode == EEZCameraMode::Isometric;
	// 3ª pessoa em combate (espada na mão): mais perto e um pouco mais alta, para ver o golpe e o alvo
	const bool bCombat = !bIso && bWeaponDrawn;
	const float TpsArm = bCombat ? FMath::Min(DesiredTpsArm, TpsCombatArmLength) : DesiredTpsArm;
	const FVector TpsOffset = bCombat ? TpsCombatSocketOffset : TpsSocketOffset;
	CameraBoom->TargetArmLength = FMath::FInterpTo(CameraBoom->TargetArmLength, bIso ? DesiredIsoArm : TpsArm, DeltaSeconds, CameraBlendSpeed);
	CameraBoom->SocketOffset = FMath::VInterpTo(CameraBoom->SocketOffset, bIso ? FVector::ZeroVector : TpsOffset, DeltaSeconds, CameraBlendSpeed);
	CameraBoom->bEnableCameraRotationLag = !bIso;   // giro suave na 3ª pessoa
	if (bIso)
	{
		const FRotator Target(IsoPitch, IsoYaw, 0.f);
		CameraBoom->SetWorldRotation(FMath::RInterpTo(CameraBoom->GetComponentRotation(), Target, DeltaSeconds, CameraBlendSpeed));
	}
}

// ---- Movimento -----------------------------------------------------------------------------------

FRotator AEZHeroCharacter::GetMovementBasis() const
{
	const float Yaw = CameraMode == EEZCameraMode::Isometric ? IsoYaw : GetControlRotation().Yaw;
	return FRotator(0.f, Yaw, 0.f);
}

FVector AEZHeroCharacter::GetDesiredMoveDirection() const
{
	if (LastMoveInput.SizeSquared() > 0.01f)
	{
		const FRotationMatrix Basis(GetMovementBasis());
		const FVector Direction = Basis.GetUnitAxis(EAxis::X) * LastMoveInput.Y + Basis.GetUnitAxis(EAxis::Y) * LastMoveInput.X;
		return Direction.GetSafeNormal2D();
	}
	return GetActorForwardVector().GetSafeNormal2D();
}

void AEZHeroCharacter::UpdateMoveSpeed()
{
	if (!bBursting)
	{
		GetCharacterMovement()->MaxWalkSpeed = (bWalkHeld ? WalkSpeed : RunSpeed) * (bPowerCasting ? PowerMoveScale : 1.f);
	}
}

void AEZHeroCharacter::PlayPowerAnim(UAnimSequence* Sequence)
{
	if (!Sequence || !UsesSkeletalMesh() || !IsAnimCompatible(Sequence))
	{
		return;
	}
	bIdleVariation = false;
	GetAnimMesh()->PlayAnimation(Sequence, false);
	GetAnimMesh()->SetPlayRate(1.f);
	CurrentAnimAsset = Sequence;
	OneShotTimeLeft = Sequence->GetPlayLength();
}

void AEZHeroCharacter::StopPowerAnim()
{
	OneShotTimeLeft = 0.f;   // o próximo quadro volta para guarda/locomoção
}

void AEZHeroCharacter::SetPowerCasting(bool bCasting, float MoveScale)
{
	bPowerCasting = bCasting;
	PowerMoveScale = FMath::Clamp(MoveScale, 0.f, 1.f);
	UpdateMoveSpeed();
}

void AEZHeroCharacter::EnsureWeaponInHand()
{
	if (bWeaponDrawn && !bSheathing)
	{
		return;
	}
	bSheathing = false;
	bDrawing = false;
	bWeaponDrawn = true;
	AttachWeapon(true);
	LastCombatTime = GetWorld()->GetTimeSeconds();
}

void AEZHeroCharacter::StartBurst(const FVector& Direction, float Speed, float Duration)
{
	UCharacterMovementComponent* Move = GetCharacterMovement();
	if (!bBursting)
	{
		SavedMaxAcceleration = Move->MaxAcceleration;
	}
	bBursting = true;
	BurstDirection = Direction;
	SetActorRotation(FRotator(0.f, Direction.Rotation().Yaw, 0.f));
	Move->MaxWalkSpeed = Speed;
	Move->MaxAcceleration = 100000.f;
	Move->Velocity = FVector(Direction.X * Speed, Direction.Y * Speed, Move->Velocity.Z);
	GetWorldTimerManager().SetTimer(BurstTimer, this, &AEZHeroCharacter::EndBurst, Duration, false);
}

void AEZHeroCharacter::EndBurst()
{
	UCharacterMovementComponent* Move = GetCharacterMovement();
	bBursting = false;
	Move->MaxAcceleration = SavedMaxAcceleration;
	UpdateMoveSpeed();
	const FVector Horizontal = FVector(Move->Velocity.X, Move->Velocity.Y, 0.f).GetClampedToMaxSize(Move->MaxWalkSpeed);
	Move->Velocity = FVector(Horizontal.X, Horizontal.Y, Move->Velocity.Z);
}

bool AEZHeroCharacter::TryDodge()
{
	const double Now = GetWorld()->GetTimeSeconds();
	if (Now < NextDodgeTime || bBursting || Attributes->IsDead() || !Combat->CanDodgeNow())
	{
		return false;
	}
	if (Abilities && Abilities->GetCastPhase() == EEZCastPhase::Release)
	{
		return false;   // no lançamento o poder já saiu: termina o movimento
	}
	if (Abilities)
	{
		Abilities->CancelCast();   // esquiva na preparação/carga cancela o poder (devolve metade da energia)
	}
	Combat->NotifyDodge();   // cancela o golpe e abre a janela da estocada (esquiva + leve/pesado)
	StartBurst(GetDesiredMoveDirection(), DodgeSpeed, DodgeDuration);
	Attributes->SetInvulnerableFor(DodgeInvulnerability);
	NextDodgeTime = Now + DodgeCooldown;
	if (HeroDefinition)
	{
		PlayOneShot(HeroDefinition->DodgeAnim.LoadSynchronous(), DodgeDuration + 0.15f);
	}
	return true;
}

bool AEZHeroCharacter::TryDash()
{
	const double Now = GetWorld()->GetTimeSeconds();
	if (Now < NextDashTime || bBursting || Attributes->IsDead() || !Combat->CanDodgeNow())
	{
		return false;
	}
	if (Abilities && Abilities->GetCastPhase() == EEZCastPhase::Release)
	{
		return false;
	}
	if (Abilities)
	{
		Abilities->CancelCast();
	}
	Combat->CancelAttack();
	StartBurst(GetDesiredMoveDirection(), DashSpeed, DashDuration);
	NextDashTime = Now + DashCooldown;
	if (HeroDefinition)
	{
		PlayOneShot(HeroDefinition->DashAnim.LoadSynchronous(), DashDuration + 0.12f);
	}
	return true;
}

bool AEZHeroCharacter::IsInvulnerable() const
{
	return Attributes && Attributes->IsInvulnerable();
}

float AEZHeroCharacter::TakeDamage(float DamageAmount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	const float Amount = Super::TakeDamage(DamageAmount, DamageEvent, EventInstigator, DamageCauser);
	return Attributes->ApplyDamage(Amount, DamageCauser, false);
}

void AEZHeroCharacter::ReceiveCombatHit_Implementation(const FEZHitReaction& Reaction)
{
	// O golpe interrompe o ataque; o empurrão é horizontal (o Exoesqueleto segura parte na Fase 12)
	Combat->CancelAttack();
	LastCombatTime = GetWorld()->GetTimeSeconds();
	if (HeroDefinition && !Attributes->IsDead())
	{
		PlayOneShot(HeroDefinition->HitAnim.LoadSynchronous(), 0.45f);
	}
	LaunchCharacter(Reaction.KnockDirection * Reaction.Knockback * 0.5f + FVector(0.f, 0.f, Reaction.Launch), true, Reaction.Launch > 0.f);
}

void AEZHeroCharacter::HandleDeath(UEZAttributeComponent* InAttributes, AActor* Killer)
{
	Combat->CancelAttack();
	GetCharacterMovement()->StopMovementImmediately();
	if (HeroDefinition && UsesSkeletalMesh())
	{
		UAnimSequence* Death = HeroDefinition->DeathAnim.LoadSynchronous();
		if (Death && IsAnimCompatible(Death))
		{
			GetAnimMesh()->PlayAnimation(Death, false);
			GetAnimMesh()->SetPlayRate(1.f);
			CurrentAnimAsset = Death;
		}
	}
	UE_LOG(LogEclipseZero, Log, TEXT("O herói caiu (derrotado por %s)."), Killer ? *Killer->GetName() : TEXT("?"));
	GetWorldTimerManager().SetTimer(RespawnTimer, this, &AEZHeroCharacter::Respawn, RespawnDelay, false);
}

void AEZHeroCharacter::Respawn()
{
	// Volta ao início da área (PlayerStart) com a vida cheia; a experiência continua
	if (AActor* Start = UGameplayStatics::GetActorOfClass(this, APlayerStart::StaticClass()))
	{
		TeleportTo(Start->GetActorLocation(), Start->GetActorRotation());
	}
	Attributes->Revive(1.f);
	Attributes->Energy = Attributes->MaxEnergy;
	CurrentAnimAsset = nullptr;
	OneShotTimeLeft = 0.f;
	AttachWeapon(false);
}

void AEZHeroCharacter::HandleLevelUp(int32 NewLevel, int32 PointsGained)
{
	if (AEZPlayerController* PC = Cast<AEZPlayerController>(GetController()))
	{
		PC->ShowMessage(FText::Format(NSLOCTEXT("EZ", "LevelUp", "NÍVEL {0}  ·  +{1} PONTO(S) DE HABILIDADE"), NewLevel, PointsGained),
			FLinearColor(1.f, 0.8f, 0.3f), 3.f);
	}
}

void AEZHeroCharacter::HandleXPGained(int32 Amount, int32 TotalXP)
{
	if (AEZPlayerController* PC = Cast<AEZPlayerController>(GetController()))
	{
		PC->ShowMessage(FText::Format(NSLOCTEXT("EZ", "XPGain", "+{0} XP"), Amount), FLinearColor(1.f, 0.85f, 0.45f), 1.5f);
	}
}

void AEZHeroCharacter::HandleAttackStarted(FName AttackId, FText DisplayName)
{
	if (AEZPlayerController* PC = Cast<AEZPlayerController>(GetController()))
	{
		PC->ShowAttackName(DisplayName);
	}
	LastCombatTime = GetWorld()->GetTimeSeconds();   // a arma vai para a mão
	UpdateWeapon();                                    // já neste quadro: o traço da lâmina começa com ela na mão
	if (const FEZAttackDef* Def = Combat->FindAttack(AttackId))
	{
		PlayAttackAnim(AttackId, *Def);
	}
}

void AEZHeroCharacter::Input_LightAttack(const FInputActionValue& Value)
{
	if (Abilities && Abilities->IsCastBlocking())
	{
		return;   // conjurando um poder: o golpe não interrompe
	}
	// arma nas costas: saca primeiro; o golpe sai logo depois da pega
	if (bDrawing || StartDraw())
	{
		PendingAttack = PendingAttack ? PendingAttack : 1;
		return;
	}
	Combat->InputLight();
}

void AEZHeroCharacter::Input_HeavyStart(const FInputActionValue& Value)
{
	if (bDrawing || StartDraw())
	{
		PendingAttack = 2;
		return;
	}
	Combat->InputHeavyPressed();
}

void AEZHeroCharacter::Input_HeavyStop(const FInputActionValue& Value)
{
	if (bDrawing && PendingAttack == 2)
	{
		PendingAttack = 3;
		return;
	}
	Combat->InputHeavyReleased();
}

bool AEZHeroCharacter::StartDraw()
{
	bForceSheathe = false;   // golpe (ou R) depois de guardar pela tecla: volta o saque automático
	if (!HeroDefinition || !UsesSkeletalMesh() || GetCharacterMovement()->IsFalling() || Attributes->IsDead())
	{
		return false;
	}
	if (bSheathing)
	{
		// golpe no meio do guardar: se a arma ainda está na mão, só cancela (o golpe sai normal)
		bSheathing = false;
		if (bWeaponDrawn)
		{
			OneShotTimeLeft = 0.f;
			return false;
		}
	}
	if (bWeaponDrawn)
	{
		return false;
	}
	UAnimSequence* Draw = HeroDefinition->DrawAnim.LoadSynchronous();
	if (!Draw)
	{
		return false;
	}
	const double Now = GetWorld()->GetTimeSeconds();
	OneShotTimeLeft = 0.f;
	bIdleVariation = false;
	PlayOneShot(Draw, 0.f);
	bDrawing = true;
	DrawAttachAt = Now + FMath::Min(HeroDefinition->DrawAttachTime, Draw->GetPlayLength());
	DrawReleaseAt = DrawAttachAt + 0.12;
	LastCombatTime = Now;
	return true;
}

// ---- Entrada -------------------------------------------------------------------------------------

void AEZHeroCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	AEZPlayerController* EZController = Cast<AEZPlayerController>(GetController());
	if (!Input || !EZController)
	{
		UE_LOG(LogEclipseZero, Warning, TEXT("Entrada não configurada: é preciso EnhancedInputComponent e AEZPlayerController."));
		return;
	}

	const UEZInputSet* Set = EZController->GetInputSet();
	Input->BindAction(Set->Move, ETriggerEvent::Triggered, this, &AEZHeroCharacter::Input_Move);
	Input->BindAction(Set->Move, ETriggerEvent::Completed, this, &AEZHeroCharacter::Input_MoveStop);
	Input->BindAction(Set->LookMouse, ETriggerEvent::Triggered, this, &AEZHeroCharacter::Input_LookMouse);
	Input->BindAction(Set->LookGamepad, ETriggerEvent::Triggered, this, &AEZHeroCharacter::Input_LookGamepad);
	Input->BindAction(Set->LookGamepad, ETriggerEvent::Completed, this, &AEZHeroCharacter::Input_LookGamepadStop);
	Input->BindAction(Set->Jump, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_JumpStart);
	Input->BindAction(Set->Jump, ETriggerEvent::Completed, this, &AEZHeroCharacter::Input_JumpStop);
	Input->BindAction(Set->Dodge, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_Dodge);
	Input->BindAction(Set->Dash, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_Dash);
	Input->BindAction(Set->Walk, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_WalkStart);
	Input->BindAction(Set->Walk, ETriggerEvent::Completed, this, &AEZHeroCharacter::Input_WalkStop);
	Input->BindAction(Set->ToggleCamera, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_ToggleCamera);
	Input->BindAction(Set->RotateCamera, ETriggerEvent::Triggered, this, &AEZHeroCharacter::Input_RotateCamera);
	Input->BindAction(Set->Zoom, ETriggerEvent::Triggered, this, &AEZHeroCharacter::Input_Zoom);
	Input->BindAction(Set->LightAttack, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_LightAttack);
	Input->BindAction(Set->HeavyAttack, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_HeavyStart);
	Input->BindAction(Set->HeavyAttack, ETriggerEvent::Completed, this, &AEZHeroCharacter::Input_HeavyStop);
	Input->BindAction(Set->Interact, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_Interact);
	Input->BindAction(Set->ReturnHome, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_ReturnHome);
	Input->BindAction(Set->ToggleHelmet, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_ToggleHelmet);
	Input->BindAction(Set->ToggleSword, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_ToggleSword);
	Input->BindAction(Set->Ability1, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_Ability, 0);
	Input->BindAction(Set->Ability2, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_Ability, 1);
	Input->BindAction(Set->Ability3, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_Ability, 2);
	Input->BindAction(Set->Ability4, ETriggerEvent::Started, this, &AEZHeroCharacter::Input_Ability, 3);
}

AActor* AEZHeroCharacter::FindBestInteractable() const
{
	AActor* Best = nullptr;
	float BestDist = InteractRange;
	const FVector Me = GetActorLocation();
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor* A = *It;
		if (A == this || !A->GetClass()->ImplementsInterface(UEZInteractable::StaticClass()))
		{
			continue;
		}
		const float D = FVector::Dist(Me, A->GetActorLocation());
		if (D < BestDist && !IEZInteractable::Execute_GetInteractPrompt(A).IsEmpty())
		{
			Best = A;
			BestDist = D;
		}
	}
	return Best;
}

bool AEZHeroCharacter::InteractWithBest()
{
	if (Attributes->IsDead())
	{
		return false;
	}
	if (AActor* Target = FindBestInteractable())
	{
		IEZInteractable::Execute_Interact(Target, this);
		return true;
	}
	return false;
}

void AEZHeroCharacter::Input_Ability(int32 Index)
{
	if (Abilities && !Attributes->IsDead())
	{
		Abilities->TryActivate(Index);
	}
}

void AEZHeroCharacter::Input_ReturnHome(const FInputActionValue& Value)
{
	if (UEZTravelSubsystem* Travel = GetWorld()->GetSubsystem<UEZTravelSubsystem>())
	{
		Travel->StartReturnToAurora(this);
	}
}

void AEZHeroCharacter::Input_Interact(const FInputActionValue& Value)
{
	InteractWithBest();
}

void AEZHeroCharacter::Input_Move(const FInputActionValue& Value)
{
	LastMoveInput = Value.Get<FVector2D>();
	if (bBursting || Attributes->IsDead())
	{
		return;
	}
	if (Combat->BlocksMovement())
	{
		// No fim da recuperação andar já sai do golpe (andandoSai de js/player.js)
		if (!(Combat->CanExitByMoving() && LastMoveInput.Size() > 0.3f))
		{
			return;
		}
		Combat->CancelAttack();
	}
	const FRotationMatrix Basis(GetMovementBasis());
	AddMovementInput(Basis.GetUnitAxis(EAxis::X), LastMoveInput.Y);
	AddMovementInput(Basis.GetUnitAxis(EAxis::Y), LastMoveInput.X);
}

void AEZHeroCharacter::Input_MoveStop(const FInputActionValue& Value)
{
	LastMoveInput = FVector2D::ZeroVector;
}

void AEZHeroCharacter::Input_LookMouse(const FInputActionValue& Value)
{
	if (CameraMode != EEZCameraMode::ThirdPerson)
	{
		return;   // na isométrica o mouse fica livre; a câmera gira com Z / C
	}
	const FVector2D Delta = Value.Get<FVector2D>() * MouseSensitivity;
	AddControllerYawInput(Delta.X);
	AddControllerPitchInput(-Delta.Y);
}

void AEZHeroCharacter::Input_LookGamepad(const FInputActionValue& Value)
{
	// só guarda o analógico: o giro é feito no Tick (UpdateGamepadLook), com curva e suavização
	GamepadLookStick = Value.Get<FVector2D>();
	GamepadLookStickTime = FPlatformTime::Seconds();
}

void AEZHeroCharacter::Input_LookGamepadStop(const FInputActionValue& Value)
{
	GamepadLookStick = FVector2D::ZeroVector;
}

namespace
{
	/** Escala antiga do controle (bEnableLegacyInputScales: InputYawScale 2,5 / InputPitchScale -2,5 do BaseGame.ini),
	 *  lida por reflexão para o giro do analógico sair em graus reais. */
	float LegacyLookScale(const APlayerController* PC, const TCHAR* Prop)
	{
		if (!PC || !GetDefault<UInputSettings>()->bEnableLegacyInputScales)
		{
			return 1.f;
		}
		if (const FFloatProperty* P = FindFProperty<FFloatProperty>(APlayerController::StaticClass(), Prop))
		{
			const float S = FMath::Abs(P->GetPropertyValue_InContainer(PC));
			return S > KINDA_SMALL_NUMBER ? S : 1.f;
		}
		return 1.f;
	}
}

void AEZHeroCharacter::UpdateGamepadLook(float DeltaSeconds)
{
	UWorld* World = GetWorld();
	const float Dt = World ? World->DeltaRealTimeSeconds : DeltaSeconds;   // a câmera não fica lenta na câmera lenta
	if (FPlatformTime::Seconds() - GamepadLookStickTime > 0.15)
	{
		GamepadLookStick = FVector2D::ZeroVector;   // soltou o analógico (sem evento de fim)
	}
	// curva de resposta: desvio^expoente, mantendo a direção do analógico
	FVector2D Target = FVector2D::ZeroVector;
	const float Mag = FMath::Min(1.f, static_cast<float>(GamepadLookStick.Size()));
	if (Mag > KINDA_SMALL_NUMBER)
	{
		Target = GamepadLookStick / Mag * FMath::Pow(Mag, FMath::Max(1.f, GamepadLookExponent));
	}
	GamepadLookVelocity = GamepadLookSmoothing > 0.f
		? FMath::Vector2DInterpTo(GamepadLookVelocity, Target, Dt, GamepadLookSmoothing) : Target;
	if (Target.IsNearlyZero(0.001) && GamepadLookVelocity.IsNearlyZero(0.001))
	{
		GamepadLookVelocity = FVector2D::ZeroVector;
		return;
	}
	if (CameraMode == EEZCameraMode::Isometric)
	{
		IsoYaw = FRotator::NormalizeAxis(IsoYaw + GamepadLookVelocity.X * CameraRotateSpeed * Dt);
		return;
	}
	const APlayerController* PC = Cast<APlayerController>(GetController());
	AddControllerYawInput(GamepadLookVelocity.X * GamepadLookRate * Dt / LegacyLookScale(PC, TEXT("InputYawScale_DEPRECATED")));
	AddControllerPitchInput(-GamepadLookVelocity.Y * GamepadPitchRate * Dt / LegacyLookScale(PC, TEXT("InputPitchScale_DEPRECATED")));
}

void AEZHeroCharacter::Input_JumpStart(const FInputActionValue& Value)
{
	Jump();
}

void AEZHeroCharacter::Input_JumpStop(const FInputActionValue& Value)
{
	StopJumping();
}

void AEZHeroCharacter::Input_Dodge(const FInputActionValue& Value)
{
	TryDodge();
}

void AEZHeroCharacter::Input_Dash(const FInputActionValue& Value)
{
	TryDash();
}

void AEZHeroCharacter::Input_WalkStart(const FInputActionValue& Value)
{
	bWalkHeld = true;
	UpdateMoveSpeed();
}

void AEZHeroCharacter::Input_WalkStop(const FInputActionValue& Value)
{
	bWalkHeld = false;
	UpdateMoveSpeed();
}

void AEZHeroCharacter::Input_ToggleCamera(const FInputActionValue& Value)
{
	ToggleCameraMode();
}

void AEZHeroCharacter::Input_RotateCamera(const FInputActionValue& Value)
{
	const float Amount = Value.Get<float>() * CameraRotateSpeed * GetWorld()->GetDeltaSeconds();
	if (CameraMode == EEZCameraMode::Isometric)
	{
		IsoYaw = FRotator::NormalizeAxis(IsoYaw + Amount);
	}
	else
	{
		AddControllerYawInput(Amount);
	}
}

void AEZHeroCharacter::Input_Zoom(const FInputActionValue& Value)
{
	const float Delta = -Value.Get<float>() * ZoomStep;   // roda para frente aproxima
	if (CameraMode == EEZCameraMode::Isometric)
	{
		DesiredIsoArm = FMath::Clamp(DesiredIsoArm + Delta * 2.f, IsoArmRange.X, IsoArmRange.Y);
	}
	else
	{
		DesiredTpsArm = FMath::Clamp(DesiredTpsArm + Delta, TpsArmRange.X, TpsArmRange.Y);
	}
}

// ---- Kael v2: peças de armadura e elmo (Docs/sistemas/KAEL_METAHUMAN.md, seção Kael v2) ------------------------------

void AEZHeroCharacter::ClearArmorPieces()
{
	for (USkeletalMeshComponent* C : ArmorPieceVisuals)
	{
		if (C)
		{
			C->DestroyComponent();
		}
	}
	ArmorPieceVisuals.Reset();
	ArmorPieceIds.Reset();
	if (HelmetVisual)
	{
		HelmetVisual->DestroyComponent();
		HelmetVisual = nullptr;
	}
	HelmetSwapTimeLeft = 0.f;
	HelmetAnimTimeLeft = 0.f;
	HelmetFormDir = 0;
	HelmetForm = 1.f;
}

void AEZHeroCharacter::SetupArmorPieces(USkeletalMeshComponent* Body)
{
	ClearArmorPieces();
	if (!Body || !HeroDefinition)
	{
		return;
	}
	auto Criar = [this, Body](USkeletalMesh* PecaMalha, const TCHAR* Prefixo) -> USkeletalMeshComponent*
	{
		USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(this, MakeUniqueObjectName(this, USkeletalMeshComponent::StaticClass(),
			*FString::Printf(TEXT("%s_%s"), Prefixo, *PecaMalha->GetName())));
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCanEverAffectNavigation(false);
		C->SetSkeletalMeshAsset(PecaMalha);
		C->SetupAttachment(Body);
		C->RegisterComponent();
		C->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		C->SetLeaderPoseComponent(Body);   // segue o corpo; o tecido (manto) simula por cima do skinning
		// Limites de culling: a peça seguidora não tem physics asset e os ossos dela não são atualizados (copia a pose
		// do líder), então os limites ficavam presos na pose de referência; com a câmera perto e o corpo animado, o
		// Nanite cortava metade da peça. Usa os limites do corpo (seguem a animação) com folga para pontas/ombreiras.
		// O manto (tecido simulado) mantém os próprios limites: a simulação pode sair dos limites do corpo.
		if (!PecaMalha->HasActiveClothingAssets())
		{
			C->bUseBoundsFromLeaderPoseComponent = true;
			C->SetBoundsScale(1.15f);
		}
		AddInstanceComponent(C);
		return C;
	};
	for (const TSoftObjectPtr<USkeletalMesh>& Soft : HeroDefinition->ArmorPieces)
	{
		if (USkeletalMesh* PecaMalha = Soft.LoadSynchronous())
		{
			USkeletalMeshComponent* C = Criar(PecaMalha, TEXT("EZ_Peca"));
			ArmorPieceVisuals.Add(C);
			ArmorPieceIds.Add(PecaMalha->GetFName());
			if (RemovedArmorPieces.Contains(PecaMalha->GetFName()))   // tirada no inventário (ou no save)
			{
				C->SetVisibility(false);
				C->SuspendClothingSimulation();
			}
		}
	}
	if (USkeletalMesh* Elmo = HeroDefinition->HelmetMesh.LoadSynchronous())
	{
		HelmetVisual = Criar(Elmo, TEXT("EZ_Elmo"));
	}
	SetHelmetOn(HeroDefinition->bHelmetStartsOn);
}

void AEZHeroCharacter::UpdateBodyUnderArmor()
{
	USkeletalMeshComponent* Body = GetAnimMesh();
	if (!Body || Body == GetMesh() || !HeroDefinition || bMetaHumanHeadOnly)
	{
		return;
	}
	const bool bHasArmor = (ArmorVisual && ArmorVisual->GetSkeletalMeshAsset()) || ArmorPieceVisuals.Num() > 0;
	bool bSkinExposed = false;
	for (const FName& Id : RemovedArmorPieces)
	{
		if (!ArmorPieceIds.Contains(Id))
		{
			continue;
		}
		if (HeroDefinition->SkinLayerArmorPieces.Num() == 0)
		{
			bSkinExposed = true;
			break;
		}
		// compara sem o sufixo _fix: a cópia corrigida de uma peça continua sendo a mesma camada
		FString Peca = Id.ToString();
		Peca.RemoveFromEnd(TEXT("_fix"));
		for (const TSoftObjectPtr<USkeletalMesh>& Soft : HeroDefinition->SkinLayerArmorPieces)
		{
			FString Pele = Soft.ToSoftObjectPath().GetAssetName();
			Pele.RemoveFromEnd(TEXT("_fix"));
			bSkinExposed |= Pele == Peca;
		}
	}
	Body->SetVisibility(!(bHasArmor && HeroDefinition->bHideBodyUnderArmor && !bSkinExposed), false);
}

bool AEZHeroCharacter::SetArmorPieceWorn(FName PieceId, bool bWorn)
{
	const int32 Index = ArmorPieceIds.IndexOfByKey(PieceId);
	if (Index == INDEX_NONE || !ArmorPieceVisuals.IsValidIndex(Index) || IsArmorPieceWorn(PieceId) == bWorn)
	{
		return false;
	}
	if (bWorn)
	{
		RemovedArmorPieces.Remove(PieceId);
	}
	else
	{
		RemovedArmorPieces.AddUnique(PieceId);
	}
	if (USkeletalMeshComponent* C = ArmorPieceVisuals[Index])
	{
		C->SetVisibility(bWorn);
		if (C->GetSkeletalMeshAsset() && C->GetSkeletalMeshAsset()->HasActiveClothingAssets())
		{
			if (bWorn)
			{
				// tecido volta do ponto atual do corpo (não do lugar em que pausou)
				C->ResumeClothingSimulation();
				C->ForceClothNextUpdateTeleportAndReset();
			}
			else
			{
				C->SuspendClothingSimulation();
			}
		}
	}
	UpdateBodyUnderArmor();
	return true;
}

void AEZHeroCharacter::RestoreRemovedArmorPieces(const TArray<FName>& Ids)
{
	// Veste tudo e tira de novo as do save (as peças podem ainda não existir: SetupArmorPieces usa a lista depois)
	for (const FName& Id : TArray<FName>(RemovedArmorPieces))
	{
		SetArmorPieceWorn(Id, true);
	}
	RemovedArmorPieces.Reset();
	for (const FName& Id : Ids)
	{
		if (!SetArmorPieceWorn(Id, false))
		{
			RemovedArmorPieces.AddUnique(Id);
		}
	}
}

FText AEZHeroCharacter::GetArmorPieceDisplayName(FName PieceId)
{
	FString S = PieceId.ToString();
	S.RemoveFromStart(TEXT("SKM_"));
	int32 Sep = INDEX_NONE;
	if (S.FindChar(TEXT('_'), Sep))   // prefixo do herói (Kael_)
	{
		S.RightChopInline(Sep + 1);
	}
	S.RemoveFromEnd(TEXT("_fix"));
	S.ReplaceInline(TEXT("_"), TEXT(" "));
	if (S.Len() > 0)
	{
		S[0] = FChar::ToUpper(S[0]);
	}
	return FText::FromString(S);
}

void AEZHeroCharacter::SetHelmetOn(bool bOn)
{
	HelmetFormDir = 0;
	HelmetForm = 1.f;
	bHelmetOn = bOn && HelmetVisual != nullptr;
	if (HelmetVisual)
	{
		SetHelmetFormParam(1.f);
		HelmetVisual->SetVisibility(bHelmetOn);
	}
	HideHelmetGrooms(bHelmetOn);
}

void AEZHeroCharacter::SetHelmetFormParam(float Form)
{
	if (HelmetVisual)
	{
		HelmetVisual->SetScalarParameterValueOnMaterials(TEXT("Formacao"), Form);
	}
}

void AEZHeroCharacter::BeginHelmetForm(bool bOn)
{
	const float Dur = HeroDefinition ? HeroDefinition->HelmetFormSeconds : 0.f;
	if (!HelmetVisual || Dur <= 0.f)
	{
		SetHelmetOn(bOn);
		return;
	}
	if (bOn)
	{
		// aparece vazio e se forma do pescoço para cima; o cabelo some quando o elmo fecha (SetHelmetOn no fim)
		HelmetForm = 0.f;
		SetHelmetFormParam(0.f);
		bHelmetOn = true;
		HelmetVisual->SetVisibility(true);
		HelmetFormDir = 1;
	}
	else
	{
		// evapora de cima para baixo; o cabelo volta já (o topo é o primeiro a sumir)
		HelmetForm = 1.f;
		HideHelmetGrooms(false);
		HelmetFormDir = -1;
	}
	UNiagaraSystem* Fx = HeroDefinition ? (bOn ? HeroDefinition->HelmetFormFx : HeroDefinition->HelmetEvaporateFx).LoadSynchronous() : nullptr;
	USkeletalMeshComponent* Body = GetAnimMesh();
	if (Fx && Body)
	{
		const FName Head = HeroDefinition->MetaHumanHeadBone;
		// Nasce no centro do elmo, EM PÉ (yaw do herói; o eixo do osso da cabeça do MetaHuman não é Z para cima) e fica preso
		// à cabeça. O efeito usa um elipsoide do tamanho do elmo com Z para cima (amostrar a malha de 1,5 mi de triângulos
		// com Nanite não é confiável no Niagara).
		const FVector Centro = HelmetVisual ? HelmetVisual->Bounds.Origin : Body->GetSocketLocation(Head);
		if (UNiagaraComponent* N = UNiagaraFunctionLibrary::SpawnSystemAttached(Fx, Body, Head, Centro, FRotator(0.f, GetActorRotation().Yaw, 0.f),
			EAttachLocation::KeepWorldPosition, true, true, ENCPoolMethod::None, true))
		{
			N->SetVariableFloat(TEXT("Duracao"), Dur);
		}
	}
}

void AEZHeroCharacter::HideHelmetGrooms(bool bHide)
{
	// Cabelo (e penugem) por baixo do elmo atravessaria a malha: some com o elmo
	if (AActor* MH = GetMetaHumanActor())
	{
		TArray<UGroomComponent*> Grooms;
		MH->GetComponents(Grooms);
		for (UGroomComponent* G : Grooms)
		{
			if (HeroDefinition && HeroDefinition->HelmetHidesGrooms.Contains(G->GetFName()))
			{
				G->SetVisibility(!bHide);
			}
		}
	}
}

void AEZHeroCharacter::ToggleHelmet()
{
	if (!HelmetVisual || IsHelmetSwapping() || !HeroDefinition)
	{
		return;
	}
	UAnimSequence* Anim = HeroDefinition->HelmetAnim.LoadSynchronous();
	if (!Anim || !UsesSkeletalMesh() || bPowerCasting)
	{
		BeginHelmetForm(!bHelmetOn);
		return;
	}
	PlayOneShot(Anim, 0.f);
	HelmetAnimTimeLeft = Anim->GetPlayLength();
	HelmetSwapTimeLeft = FMath::Max(KINDA_SMALL_NUMBER, Anim->GetPlayLength() * HeroDefinition->HelmetSwapFraction);
}

void AEZHeroCharacter::UpdateHelmet(float DeltaSeconds)
{
	if (HelmetAnimTimeLeft > 0.f)
	{
		HelmetAnimTimeLeft -= DeltaSeconds;
	}
	if (HelmetSwapTimeLeft > 0.f)
	{
		HelmetSwapTimeLeft -= DeltaSeconds;
		if (HelmetSwapTimeLeft <= 0.f)
		{
			HelmetSwapTimeLeft = 0.f;
			BeginHelmetForm(!bHelmetOn);   // mãos na cabeça: o elmo se forma ou evapora
		}
	}
	if (HelmetFormDir != 0)
	{
		const float Dur = HeroDefinition ? HeroDefinition->HelmetFormSeconds : 0.f;
		HelmetForm = Dur > 0.f ? FMath::Clamp(HelmetForm + HelmetFormDir * DeltaSeconds / Dur, 0.f, 1.f) : (HelmetFormDir > 0 ? 1.f : 0.f);
		SetHelmetFormParam(HelmetForm);
		if (HelmetFormDir > 0 && HelmetForm >= 1.f)
		{
			SetHelmetOn(true);    // fechou: cabelo escondido
		}
		else if (HelmetFormDir < 0 && HelmetForm <= 0.f)
		{
			SetHelmetOn(false);   // evaporou
		}
	}
}

void AEZHeroCharacter::Input_ToggleHelmet(const FInputActionValue& Value)
{
	ToggleHelmet();
}

void AEZHeroCharacter::Input_ToggleSword(const FInputActionValue& Value)
{
	ToggleSword();
}

void AEZHeroCharacter::ToggleSword()
{
	if (!HeroDefinition || HeroDefinition->WeaponMesh.IsNull() || !Attributes || Attributes->IsDead() || bDrawing)
	{
		return;
	}
	if (Combat->IsAttacking() || Combat->IsCharging() || (Abilities && Abilities->IsCastBlocking()))
	{
		return;   // no meio do golpe, da carga ou do poder a tecla não faz nada
	}
	if (bWeaponDrawn && !bSheathing)
	{
		// guardar: UpdateWeapon toca a animação e passa a arma para o coldre no instante da ficha
		bManualDrawn = false;
		bForceSheathe = true;
		return;
	}
	// sacar (ou desistir de guardar): fica na mão até apertar de novo
	bManualDrawn = true;
	if (!StartDraw() && !bWeaponDrawn)
	{
		AttachWeapon(true);   // sem animação de sacar na ficha: direto na mão
	}
	LastCombatTime = GetWorld()->GetTimeSeconds();
}

void AEZHeroCharacter::UpdateClothWind(float DeltaSeconds)
{
	// Tecido (Chaos Cloth) das peças: velocidade do ar pelo interactor do Chaos (não pelo WindDirectionalSource, que é do
	// SpeedTree). 4 vezes por segundo: o clima muda devagar e o Chaos segura o valor entre as atualizações.
	ClothWindTimer -= DeltaSeconds;
	if (ClothWindTimer > 0.f || ArmorPieceVisuals.Num() == 0)
	{
		return;
	}
	ClothWindTimer = 0.25f;
	const UEZWindSubsystem* Wind = GetWorld()->GetSubsystem<UEZWindSubsystem>();
	const FVector Dir = Wind ? Wind->GetWindDirection().GetSafeNormal() : FVector::ForwardVector;
	const float Intensity = Wind ? Wind->GetCurrentIntensity() : 1.f;
	const float T = GetWorld()->GetTimeSeconds();
	const float Var = 1.f + 0.2f * FMath::Sin(T * 0.9f) + 0.1f * FMath::Sin(T * 2.3f + 0.7f);   // variação lenta além das rajadas
	LastClothWind = Dir * Intensity * ClothWindSpeed * Var;
	for (USkeletalMeshComponent* C : ArmorPieceVisuals)
	{
		USkeletalMesh* M = C ? C->GetSkeletalMeshAsset() : nullptr;
		UChaosClothingSimulationInteractor* Sim = C ? Cast<UChaosClothingSimulationInteractor>(C->GetClothingSimulationInteractor()) : nullptr;
		if (!M || !Sim)
		{
			continue;
		}
		for (const UClothingAssetBase* Tecido : M->GetMeshClothingAssets())
		{
			if (UChaosClothingInteractor* CI = Tecido ? Cast<UChaosClothingInteractor>(Sim->GetClothingInteractor(Tecido->GetFName())) : nullptr)
			{
				CI->SetAerodynamics(ClothWindDrag, ClothWindLift, LastClothWind);
			}
		}
	}
}

FName AEZHeroCharacter::GetHelmetPieceId() const
{
	const USkeletalMesh* HelmMesh = HelmetVisual ? HelmetVisual->GetSkeletalMeshAsset() : nullptr;
	return HelmMesh ? HelmMesh->GetFName() : FName(TEXT("Elmo"));
}
