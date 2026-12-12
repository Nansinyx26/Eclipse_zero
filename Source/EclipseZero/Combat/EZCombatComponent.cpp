#include "Combat/EZCombatComponent.h"

#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatStatics.h"
#include "Components/CapsuleComponent.h"
#include "DrawDebugHelpers.h"
#include "EclipseZero.h"
#include "HAL/IConsoleManager.h"
#include "Engine/DataTable.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace EZCombat
{
	constexpr double BufferMaxAge = 0.38;   // ComboSystem.takeBuffer(380 ms)
	constexpr float ComboGrace = 0.4f;      // onAttackEnd
	constexpr float DodgeWindow = 0.32f;    // combo.dashWindow depois da esquiva
	constexpr float ChargeLevel1 = 0.4f;    // enterCharge / updateCharge
	constexpr float ChargeLevel2 = 0.95f;
	constexpr int32 BladeSamples = 6;      // pontos ao longo da lâmina (base -> ponta)

	static TAutoConsoleVariable<int32> CVarShowBlade(TEXT("ez.Combate.MostrarLamina"), 0,
		TEXT("1 = desenha o traço da lâmina na fase ativa dos golpes e os acertos (esfera vermelha)."));
}

UEZCombatComponent::UEZCombatComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	AttackTable = TSoftObjectPtr<UDataTable>(FSoftObjectPath(TEXT("/Game/EclipseZero/Data/Combat/DT_Attacks.DT_Attacks")));
	ComboTable = TSoftObjectPtr<UDataTable>(FSoftObjectPath(TEXT("/Game/EclipseZero/Data/Combat/DT_Combos.DT_Combos")));
}

void UEZCombatComponent::BeginPlay()
{
	Super::BeginPlay();
	LoadedAttacks = AttackTable.LoadSynchronous();
	if (UDataTable* Table = ComboTable.LoadSynchronous())
	{
		for (const TPair<FName, uint8*>& Pair : Table->GetRowMap())
		{
			const FEZComboRow* Row = reinterpret_cast<const FEZComboRow*>(Pair.Value);
			const FString Key = Row->Style.ToString() + TEXT("|") + Row->Sequence;
			(Row->bTechUpgrade ? TechCombos : Combos).Add(Key, *Row);
		}
	}
	UE_LOG(LogEclipseZero, Log, TEXT("Combate: %d golpes, %d combos, %d técnicas (estilo %s)."),
		LoadedAttacks ? LoadedAttacks->GetRowMap().Num() : 0, Combos.Num(), TechCombos.Num(), *CombatStyle.ToString());
}

const FEZAttackDef* UEZCombatComponent::FindAttack(FName AttackId) const
{
	return LoadedAttacks ? LoadedAttacks->FindRow<FEZAttackDef>(AttackId, TEXT("EZCombat"), false) : nullptr;
}

const FEZComboRow* UEZCombatComponent::FindCombo(const FString& Seq, bool bTech) const
{
	const TMap<FString, FEZComboRow>& Map = bTech ? TechCombos : Combos;
	return Map.Find(CombatStyle.ToString() + TEXT("|") + Seq);
}

bool UEZCombatComponent::IsUnlocked(const FEZComboRow& Row) const
{
	return Row.RequiredUnlock.IsNone() || Unlocked.Contains(Row.RequiredUnlock);
}

FName UEZCombatComponent::ResolveInput(TCHAR Type)
{
	const FString TypeStr(1, &Type);
	if (DashWindow > 0.f)
	{
		DashWindow = 0.f;
		const FString DashSeq = TEXT("D") + TypeStr;
		const FEZComboRow* Tech = FindCombo(DashSeq, true);
		const FEZComboRow* Row = Tech && IsUnlocked(*Tech) ? Tech : FindCombo(DashSeq, false);
		if (Row && IsUnlocked(*Row))
		{
			Sequence = TEXT("D");
			return Row->AttackId;
		}
	}
	const FString Seq = Sequence + TypeStr;
	const FEZComboRow* Tech = FindCombo(Seq, true);
	const FEZComboRow* Row = Tech && IsUnlocked(*Tech) ? Tech : FindCombo(Seq, false);
	if (Row && IsUnlocked(*Row))
	{
		Sequence = Seq;
		return Row->AttackId;
	}
	// Sem correspondência: recomeça a cadeia a partir deste input
	Sequence = TypeStr;
	const FEZComboRow* First = FindCombo(TypeStr, false);
	return First ? First->AttackId : NAME_None;
}

void UEZCombatComponent::InputLight()
{
	HandleInput(TEXT('L'));
}

void UEZCombatComponent::InputHeavyPressed()
{
	bHeavyHeld = true;
	HandleInput(TEXT('H'));
}

void UEZCombatComponent::InputHeavyReleased()
{
	bHeavyHeld = false;
	if (bCharging)
	{
		bCharging = false;
		const float Factor = ChargeLevel * 0.5f;
		EndAttack();
		StartAttack(ChargedAttackId(), Factor);
	}
}

void UEZCombatComponent::HandleInput(TCHAR Type)
{
	const UEZAttributeComponent* Attr = UEZCombatStatics::GetAttributes(GetOwner());
	if (Attr && Attr->IsDead())
	{
		return;
	}
	if (IsAttacking() || bCharging)
	{
		BufferedInput = Type;
		BufferTime = FPlatformTime::Seconds();
		return;
	}
	StartAttack(ResolveInput(Type), 0.f);
}

FName UEZCombatComponent::ChargedAttackId() const
{
	if (CombatStyle == TEXT("kael"))
	{
		return TEXT("charged");
	}
	return FName(*(CombatStyle.ToString() + TEXT("_charged")));
}

bool UEZCombatComponent::StartAttackById(FName AttackId)
{
	return StartAttack(AttackId, 0.f);
}

bool UEZCombatComponent::StartAttack(FName AttackId, float InChargeFactor)
{
	const FEZAttackDef* Def = FindAttack(AttackId);
	ACharacter* Owner = Cast<ACharacter>(GetOwner());
	if (!Def || !Owner)
	{
		if (!AttackId.IsNone())
		{
			UE_LOG(LogEclipseZero, Warning, TEXT("Golpe %s não encontrado na DT_Attacks."), *AttackId.ToString());
		}
		return false;
	}
	CurrentId = AttackId;
	Current = *Def;
	T = 0.f;
	ChargeFactor = InChargeFactor;
	bActiveStarted = false;
	LastHitTime.Reset();
	HitCount.Reset();
	PrevBlade.Reset();   // a arma pode ter acabado de ir das costas para a mão: não varrer esse caminho
	CurBlade.Reset();
	bHavePrevSpace = false;

	// Direção: a do comando de movimento, ou para onde o herói olha
	const FVector Input = Owner->GetLastMovementInputVector().GetSafeNormal2D();
	AttackDir = Input.IsNearlyZero() ? Owner->GetActorForwardVector().GetSafeNormal2D() : Input;
	Owner->SetActorRotation(FRotator(0.f, AttackDir.Rotation().Yaw, 0.f));
	SetLungeFriction(true);

	OnAttackStarted.Broadcast(CurrentId, Current.DisplayName);
	return true;
}

void UEZCombatComponent::EndAttack()
{
	if (IsAttacking())
	{
		Grace = EZCombat::ComboGrace;
	}
	CurrentId = NAME_None;
	SetLungeFriction(false);
}

void UEZCombatComponent::CancelAttack()
{
	bCharging = false;
	EndAttack();
}

bool UEZCombatComponent::CanDodgeNow() const
{
	if (!IsAttacking())
	{
		return true;
	}
	return T < Current.Windup || T >= Current.Windup + Current.Active;
}

void UEZCombatComponent::NotifyDodge()
{
	CancelAttack();
	DashWindow = EZCombat::DodgeWindow;
}

bool UEZCombatComponent::CanExitByMoving() const
{
	if (!IsAttacking() || BufferedInput != 0)
	{
		return false;
	}
	return T >= Current.Windup + Current.Active + Current.Recovery * FMath::Max(0.6f, Current.ChainFrac);
}

void UEZCombatComponent::SetLungeFriction(bool bLunging)
{
	ACharacter* Owner = Cast<ACharacter>(GetOwner());
	UCharacterMovementComponent* Move = Owner ? Owner->GetCharacterMovement() : nullptr;
	if (!Move)
	{
		return;
	}
	if (bLunging && !bFrictionSaved)
	{
		SavedGroundFriction = Move->GroundFriction;
		SavedBrakingDecel = Move->BrakingDecelerationWalking;
		Move->GroundFriction = 0.f;
		Move->BrakingDecelerationWalking = 0.f;
		bFrictionSaved = true;
	}
	else if (!bLunging && bFrictionSaved)
	{
		Move->GroundFriction = SavedGroundFriction;
		Move->BrakingDecelerationWalking = SavedBrakingDecel;
		bFrictionSaved = false;
	}
}

void UEZCombatComponent::ApplyLunge(float DeltaTime)
{
	ACharacter* Owner = Cast<ACharacter>(GetOwner());
	UCharacterMovementComponent* Move = Owner ? Owner->GetCharacterMovement() : nullptr;
	if (!Move)
	{
		return;
	}
	const float TW = Current.Windup;
	const float TA = TW + Current.Active;
	FVector Velocity = Move->Velocity;
	if (T < TA)
	{
		// Mesmo perfil de player.js: estocadas aceleram na fase ativa, os outros golpes perdem força
		const float K = Current.bThrust ? (T >= TW ? 1.f - (T - TW) / FMath::Max(Current.Active, 0.01f) * 0.5f : 0.15f) : 1.f - T / FMath::Max(TA, 0.01f);
		const FVector Lunge = AttackDir * Current.Lunge * K;
		Velocity.X = Lunge.X;
		Velocity.Y = Lunge.Y;
	}
	else
	{
		const float Decay = FMath::Exp(-16.f * DeltaTime);
		Velocity.X *= Decay;
		Velocity.Y *= Decay;
	}
	Move->Velocity = Velocity;
}

void UEZCombatComponent::SetBladeSampler(TFunction<bool(float, TArray<FVector>&)> InSampler, USceneComponent* InSpace)
{
	BladeSampler = MoveTemp(InSampler);
	BladeSpace = InSpace;
	bHavePrevSpace = false;
}

TArray<FVector> UEZCombatComponent::SampleBladeAt(float AttackTime) const
{
	TArray<FVector> Local, Out;
	const USceneComponent* Space = BladeSpace.Get();
	if (BladeSampler && Space && BladeSampler(AttackTime, Local))
	{
		for (const FVector& P : Local)
		{
			Out.Add(Space->GetComponentTransform().TransformPosition(P));
		}
	}
	return Out;
}

void UEZCombatComponent::BuildBladeSweep(float FromT, float ToT)
{
	BladeSweep.Reset();
	USceneComponent* Space = BladeSpace.Get();
	const float TW = Current.Windup;
	const float TA = TW + Current.Active;
	const float A0 = FMath::Max(FromT, TW);
	const float A1 = FMath::Min(ToT, TA);
	if (BladeSampler && Space && A1 >= A0)
	{
		const FTransform CurTM = Space->GetComponentTransform();
		const FTransform PrevTM = bHavePrevSpace ? PrevSpaceTM : CurTM;
		const int32 N = FMath::Clamp(FMath::CeilToInt((A1 - A0) * 120.f), 1, 48);
		TArray<FVector> Local;
		for (int32 i = 0; i <= N; ++i)
		{
			const float Tt = FMath::Lerp(A0, A1, static_cast<float>(i) / N);
			if (!BladeSampler(Tt, Local) || Local.Num() != EZCombat::BladeSamples)
			{
				BladeSweep.Reset();
				break;
			}
			// a malha anda (avanço do golpe): posição dela no instante Tt, entre o quadro anterior e este
			const float Alpha = ToT > FromT ? FMath::Clamp((Tt - FromT) / (ToT - FromT), 0.f, 1.f) : 1.f;
			FTransform TM;
			TM.Blend(PrevTM, CurTM, Alpha);
			TArray<FVector>& W = BladeSweep.AddDefaulted_GetRef();
			for (const FVector& P : Local)
			{
				W.Add(TM.TransformPosition(P));
			}
		}
		if (BladeSweep.Num() > 0)
		{
			return;
		}
	}
	// Sem amostrador: posições da lâmina neste quadro e no anterior
	if (CurBlade.Num() == EZCombat::BladeSamples)
	{
		BladeSweep.Add(PrevBlade.Num() == CurBlade.Num() ? PrevBlade : CurBlade);
		BladeSweep.Add(CurBlade);
	}
}

void UEZCombatComponent::SetBlade(USceneComponent* InComponent, const FVector& InBaseLocal, const FVector& InTipLocal)
{
	BladeComponent = InComponent;
	BladeBaseLocal = InBaseLocal;
	BladeTipLocal = InTipLocal;
	PrevBlade.Reset();
	CurBlade.Reset();
}

TArray<FVector> UEZCombatComponent::GetBladePoints() const
{
	TArray<FVector> Out;
	const USceneComponent* C = BladeComponent.Get();
	if (!C)
	{
		return Out;
	}
	const FTransform& W = C->GetComponentTransform();
	for (int32 i = 0; i < EZCombat::BladeSamples; ++i)
	{
		const float A = static_cast<float>(i) / (EZCombat::BladeSamples - 1);
		Out.Add(W.TransformPosition(FMath::Lerp(BladeBaseLocal, BladeTipLocal, A)));
	}
	return Out;
}

bool UEZCombatComponent::IsUsingBlade() const
{
	return bBladeHits && BladeComponent.IsValid() && BladeComponent->IsVisible()
		&& (Current.Shape == EEZHitShape::Arc || Current.Shape == EEZHitShape::Capsule);
}

bool UEZCombatComponent::BladeTouches(const AActor* Target) const
{
	if (BladeSweep.Num() == 0)
	{
		return false;
	}
	// Corpo do alvo: segmento vertical da cápsula (ou a esfera dos limites, para atores sem cápsula)
	FVector Bottom, Top;
	float Radius;
	if (const UCapsuleComponent* Cap = Target->FindComponentByClass<UCapsuleComponent>())
	{
		const float Half = Cap->GetScaledCapsuleHalfHeight();
		Radius = Cap->GetScaledCapsuleRadius();
		const FVector C = Cap->GetComponentLocation();
		Bottom = C - FVector(0.f, 0.f, Half - Radius);
		Top = C + FVector(0.f, 0.f, Half - Radius);
	}
	else
	{
		FVector Origin, Extent;
		Target->GetActorBounds(true, Origin, Extent);
		Radius = FMath::Max(Extent.X, Extent.Y);
		Bottom = Top = Origin;
	}
	// No plano: a lâmina tem de passar por cima do corpo do alvo (direção e alcance reais do golpe).
	// Na altura: folga para cima (BladeVerticalReach): um corte horizontal na altura do peito do herói passa acima de
	// um lobo de 94 cm; exigir contato exato faria os golpes horizontais nunca acertarem inimigos baixos.
	const float MaxDist2DSq = FMath::Square(Radius + BladeHitRadius);
	const float MinZ = Bottom.Z - Radius - BladeHitRadius;
	const float MaxZ = Top.Z + Radius + BladeVerticalReach;
	// Entre amostras vizinhas da varredura: subpassos de até 20 cm na ponta
	for (int32 k = 0; k < BladeSweep.Num(); ++k)
	{
		const TArray<FVector>& From = BladeSweep[k > 0 ? k - 1 : 0];
		const TArray<FVector>& To = BladeSweep[k];
		const int32 Steps = k == 0 ? 0 : FMath::Clamp(FMath::CeilToInt(FVector::Dist(From.Last(), To.Last()) / 20.f), 1, 32);
		for (int32 s = (k == 0 ? 0 : 1); s <= Steps; ++s)
		{
			const float A = Steps > 0 ? static_cast<float>(s) / Steps : 1.f;
			for (int32 i = 0; i < To.Num(); ++i)
			{
				const FVector P = FMath::Lerp(From[i], To[i], A);
				if (P.Z >= MinZ && P.Z <= MaxZ && FVector::DistSquared2D(P, Bottom) <= MaxDist2DSq)
				{
					return true;
				}
			}
		}
	}
	return false;
}

void UEZCombatComponent::ProcessHits()
{
	if (Current.bNoHit || !Current.Projectile.IsNone())
	{
		return;   // projéteis (flechas, tiros) entram com o sistema de projéteis
	}
	AActor* Owner = GetOwner();
	const bool bBlade = IsUsingBlade();
	TArray<AActor*> Candidates;
	UEZCombatStatics::FindHostilesInRadius(Owner, FMath::Max(UEZCombatStatics::ShapeReach(Current), bBlade ? 350.f : 0.f) + 50.f, Candidates);
	const FVector Origin = Owner->GetActorLocation();
	UEZAttributeComponent* MyAttr = UEZCombatStatics::GetAttributes(Owner);
	const bool bShow = EZCombat::CVarShowBlade.GetValueOnGameThread() != 0;
	if (bShow && bBlade)
	{
		for (int32 k = 0; k < BladeSweep.Num(); ++k)
		{
			DrawDebugLine(GetWorld(), BladeSweep[k][0], BladeSweep[k].Last(), FColor::Green, false, 1.5f, 0, 1.f);
		}
	}

	for (AActor* Target : Candidates)
	{
		// Golpes de arco/estocada com a espada na mão: acerta só se a lâmina passar pelo corpo do alvo
		const bool bInFront = !bBlade || FVector::DotProduct((Target->GetActorLocation() - Origin).GetSafeNormal2D(), AttackDir)
			>= FMath::Cos(FMath::DegreesToRadians(BladeMaxAngle));
		const bool bTouch = bBlade ? (bInFront && BladeTouches(Target)) : UEZCombatStatics::TestAttackShape(Current, Origin, AttackDir, Target);
		if (!bTouch)
		{
			continue;
		}
		if (bShow)
		{
			DrawDebugSphere(GetWorld(), Target->GetActorLocation(), 40.f, 8, FColor::Red, false, 1.5f);
		}
		const int32 Count = HitCount.FindRef(Target);
		if (Count >= FMath::Max(1, Current.MultiHit))
		{
			continue;
		}
		if (Count > 0 && T - LastHitTime.FindRef(Target) < Current.Rehit)
		{
			continue;
		}
		LastHitTime.Add(Target, T);
		HitCount.Add(Target, Count + 1);

		// hitEnemy de player.js
		float Damage = Current.Damage * (Current.bAbility ? PowerMult : DamageMult) * (Current.bHeavyType ? HeavyMult : 1.f) * FMath::FRandRange(0.9f, 1.1f);
		if (Current.bLight)
		{
			Damage *= LightMult;
		}
		const bool bCrit = FMath::FRand() < CritChance || Current.bAlwaysCrit || Current.bCounter;
		if (bCrit)
		{
			Damage *= 2.f;
		}
		const bool bCharged = CurrentId == ChargedAttackId();
		const float Knockback = Current.Knockback * (bCharged ? 1.f + ChargeFactor * 0.5f : 1.f);
		const float Launch = Current.Launch * (bCharged ? 0.6f + ChargeFactor * 0.6f : 1.f);
		const FVector Radial = (Target->GetActorLocation() - Origin).GetSafeNormal2D();
		FVector KnockDir = AttackDir;
		if (Current.bRadialKnockback || Current.Shape == EEZHitShape::Circle)
		{
			KnockDir = Radial;
		}
		else if (Current.Shape == EEZHitShape::Arc)
		{
			KnockDir = (AttackDir * 0.6f + Radial * 0.4f).GetSafeNormal2D();
		}

		const FEZHitResult Hit = UEZCombatStatics::ApplyHit(Owner, Target, FMath::RoundToFloat(Damage), bCrit, KnockDir,
			Knockback, Launch, Current.Stun, Current.bHeavy, CurrentId);
		if (Hit.Damage > 0.f)
		{
			if (MyAttr && !Current.bAbility)
			{
				// game.js: addFury((def.fury || 3) + dmg * 0.06)
				MyAttr->AddEnergy(((Current.Fury > 0.f ? Current.Fury : 3.f) + Hit.Damage * 0.06f) * FuryMult);
			}
			OnHitLanded.Broadcast(Hit);
		}
	}
}

void UEZCombatComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (DashWindow > 0.f)
	{
		DashWindow -= DeltaTime;
	}

	if (bCharging)
	{
		ChargeTime += DeltaTime;
		ChargeLevel = ChargeTime >= EZCombat::ChargeLevel2 ? 2 : (ChargeTime >= EZCombat::ChargeLevel1 ? 1 : 0);
		if (ACharacter* Owner = Cast<ACharacter>(GetOwner()))
		{
			Owner->GetCharacterMovement()->Velocity *= FVector(0.f, 0.f, 1.f);
		}
		return;
	}

	if (!IsAttacking())
	{
		if (!Sequence.IsEmpty())
		{
			Grace -= DeltaTime;
			if (Grace <= 0.f)
			{
				Sequence.Reset();
			}
		}
		return;
	}

	const float PrevT = T;
	T += DeltaTime;
	const float TW = Current.Windup;
	const float TA = TW + Current.Active;
	const float TEnd = TA + Current.Recovery;

	// Pesado segurado: ao fim da preparação entra na carga
	if (Current.bChargeable && PrevT < TW && T >= TW && bHeavyHeld)
	{
		bCharging = true;
		ChargeTime = 0.f;
		ChargeLevel = 0;
		return;
	}

	ApplyLunge(DeltaTime);

	// Traço da lâmina: pontos deste quadro e do anterior (o 1º quadro ativo varre desde o último da preparação)
	PrevBlade = MoveTemp(CurBlade);
	CurBlade = GetBladePoints();

	if (T >= TW && PrevT < TA)
	{
		BuildBladeSweep(PrevT, T);
		ProcessHits();
	}
	if (const USceneComponent* Space = BladeSpace.Get())
	{
		PrevSpaceTM = Space->GetComponentTransform();
		bHavePrevSpace = true;
	}

	// Encadeamento a partir de ativo + recuperação × chainFrac
	if (T >= TA + Current.Recovery * Current.ChainFrac && BufferedInput != 0)
	{
		const TCHAR Buffered = BufferedInput;
		BufferedInput = 0;
		if (FPlatformTime::Seconds() - BufferTime <= EZCombat::BufferMaxAge)
		{
			EndAttack();
			StartAttack(ResolveInput(Buffered), 0.f);
			return;
		}
	}
	if (T >= TEnd)
	{
		EndAttack();
	}
}
