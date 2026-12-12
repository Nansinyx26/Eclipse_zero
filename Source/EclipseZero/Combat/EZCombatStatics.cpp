#include "Combat/EZCombatStatics.h"

#include "Combat/EZAttributeComponent.h"
#include "Combat/EZHittable.h"
#include "Components/CapsuleComponent.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"

namespace
{
	float PointSegmentDistance2D(const FVector& P, const FVector& A, const FVector& B)
	{
		const FVector2D P2(P), A2(A), B2(B);
		const FVector2D AB = B2 - A2;
		const float LenSq = AB.SizeSquared();
		const float T = LenSq > KINDA_SMALL_NUMBER ? FMath::Clamp(FVector2D::DotProduct(P2 - A2, AB) / LenSq, 0.f, 1.f) : 0.f;
		return FVector2D::Distance(P2, A2 + AB * T);
	}
}

bool UEZCombatStatics::TestShape(EEZHitShape Shape, float Range, float ArcHalfAngle, float Radius, float Offset, float Length, float Width,
	const FVector& Origin, const FVector& Direction2D, const FVector& TargetLocation, float TargetRadius)
{
	const FVector Dir = Direction2D.GetSafeNormal2D();
	switch (Shape)
	{
	case EEZHitShape::Arc:
	{
		const FVector Delta = (TargetLocation - Origin) * FVector(1, 1, 0);
		const float D = Delta.Size();
		if (D - TargetRadius > Range) return false;
		if (D <= TargetRadius + 6.f * 100.f / 34.f) return true;   // colado no atacante
		const float Tolerance = FMath::Asin(FMath::Min(1.f, TargetRadius / D));
		const float Angle = FMath::Acos(FMath::Clamp(FVector::DotProduct(Dir, Delta / D), -1.f, 1.f));
		return Angle <= ArcHalfAngle + Tolerance;
	}
	case EEZHitShape::Circle:
	{
		const FVector Center = Origin + Dir * Offset;
		return FVector::Dist2D(Center, TargetLocation) <= Radius + TargetRadius;
	}
	case EEZHitShape::Capsule:
		return PointSegmentDistance2D(TargetLocation, Origin, Origin + Dir * Length) <= Width + TargetRadius;
	}
	return false;
}

bool UEZCombatStatics::TestAttackShape(const FEZAttackDef& Def, const FVector& Origin, const FVector& Direction2D, const AActor* Target)
{
	return Target && TestShape(Def.Shape, Def.Range, Def.ArcHalfAngle, Def.Radius, Def.Offset, Def.Length, Def.Width,
		Origin, Direction2D, Target->GetActorLocation(), GetActorRadius(Target));
}

float UEZCombatStatics::ShapeReach(const FEZAttackDef& Def)
{
	switch (Def.Shape)
	{
	case EEZHitShape::Arc: return Def.Range;
	case EEZHitShape::Circle: return Def.Offset + Def.Radius;
	case EEZHitShape::Capsule: return Def.Length + Def.Width;
	}
	return 0.f;
}

UEZAttributeComponent* UEZCombatStatics::GetAttributes(const AActor* Actor)
{
	return Actor ? Actor->FindComponentByClass<UEZAttributeComponent>() : nullptr;
}

bool UEZCombatStatics::AreHostile(const AActor* A, const AActor* B)
{
	const UEZAttributeComponent* AttrA = GetAttributes(A);
	const UEZAttributeComponent* AttrB = GetAttributes(B);
	if (!AttrA || !AttrB || A == B)
	{
		return false;
	}
	return AttrA->Team != AttrB->Team && AttrA->Team != EEZTeam::Neutral && AttrB->Team != EEZTeam::Neutral;
}

float UEZCombatStatics::GetActorRadius(const AActor* Actor)
{
	if (const ACharacter* Character = Cast<ACharacter>(Actor))
	{
		return Character->GetCapsuleComponent()->GetScaledCapsuleRadius();
	}
	return Actor ? Actor->GetSimpleCollisionRadius() : 0.f;
}

void UEZCombatStatics::FindHostilesInRadius(const AActor* Source, float Radius, TArray<AActor*>& OutActors)
{
	OutActors.Reset();
	if (!Source || !Source->GetWorld())
	{
		return;
	}
	const FVector Origin = Source->GetActorLocation();
	for (TActorIterator<APawn> It(Source->GetWorld()); It; ++It)
	{
		APawn* Pawn = *It;
		const UEZAttributeComponent* Attr = GetAttributes(Pawn);
		if (!Attr || Attr->IsDead() || !AreHostile(Source, Pawn))
		{
			continue;
		}
		const FVector Loc = Pawn->GetActorLocation();
		if (FMath::Abs(Loc.Z - Origin.Z) > 250.f)
		{
			continue;   // golpe baixo/alto demais (o pulo passa por cima)
		}
		if (FVector::Dist2D(Origin, Loc) <= Radius + GetActorRadius(Pawn))
		{
			OutActors.Add(Pawn);
		}
	}
}

FEZHitResult UEZCombatStatics::ApplyHit(AActor* Attacker, AActor* Target, float Damage, bool bCritical, const FVector& KnockDirection,
	float Knockback, float Launch, float Stun, bool bHeavy, FName AttackId)
{
	FEZHitResult Result;
	Result.Target = Target;
	Result.AttackId = AttackId;
	Result.bCritical = bCritical;

	UEZAttributeComponent* Attr = GetAttributes(Target);
	if (!Attr || Attr->IsDead())
	{
		return Result;
	}
	Result.Damage = Attr->ApplyDamage(Damage, Attacker, bCritical);
	if (Result.Damage <= 0.f)
	{
		return Result;
	}
	Result.bKilled = Attr->IsDead();

	if (Target->GetClass()->ImplementsInterface(UEZHittable::StaticClass()))
	{
		FEZHitReaction Reaction;
		Reaction.Instigator = Attacker;
		Reaction.Damage = Result.Damage;
		Reaction.bCritical = bCritical;
		Reaction.bHeavy = bHeavy;
		Reaction.KnockDirection = KnockDirection.GetSafeNormal2D();
		Reaction.Knockback = Knockback;
		Reaction.Launch = Launch;
		Reaction.Stun = Stun;
		IEZHittable::Execute_ReceiveCombatHit(Target, Reaction);
	}
	return Result;
}
