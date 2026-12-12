#include "Combat/EZCombatDirector.h"

#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatStatics.h"

bool UEZCombatDirector::RequestToken(AActor* Enemy)
{
	if (!Enemy)
	{
		return false;
	}
	if (Tokens.Contains(Enemy))
	{
		return true;
	}
	for (auto It = Tokens.CreateIterator(); It; ++It)
	{
		const UEZAttributeComponent* Attr = UEZCombatStatics::GetAttributes(It->Get());
		if (!It->IsValid() || !Attr || Attr->IsDead())
		{
			It.RemoveCurrent();
		}
	}
	if (Tokens.Num() < MaxTokens)
	{
		Tokens.Add(Enemy);
		return true;
	}
	return false;
}

void UEZCombatDirector::ReleaseToken(AActor* Enemy)
{
	Tokens.Remove(Enemy);
}

bool UEZCombatDirector::HasToken(const AActor* Enemy) const
{
	return Tokens.Contains(const_cast<AActor*>(Enemy));
}

float UEZCombatDirector::GetSlotAngle(const AActor* Enemy, const AActor* Hero)
{
	Encirclers.RemoveAll([](const TWeakObjectPtr<AActor>& E)
	{
		const UEZAttributeComponent* Attr = UEZCombatStatics::GetAttributes(E.Get());
		return !E.IsValid() || !Attr || Attr->IsDead();
	});
	if (!Enemy || !Hero || Encirclers.Num() == 0)
	{
		return 0.f;
	}
	const FVector HeroLoc = Hero->GetActorLocation();
	TArray<TPair<float, const AActor*>> Sorted;
	for (const TWeakObjectPtr<AActor>& E : Encirclers)
	{
		const FVector D = E->GetActorLocation() - HeroLoc;
		Sorted.Emplace(FMath::Atan2(D.Y, D.X), E.Get());
	}
	Sorted.Sort([](const TPair<float, const AActor*>& A, const TPair<float, const AActor*>& B) { return A.Key < B.Key; });

	// Ângulos igualmente espaçados, alinhados à posição média atual (estável), como no original
	const int32 N = Sorted.Num();
	const float Step = 2.f * PI / N;
	float OffsetSum = 0.f;
	for (int32 I = 0; I < N; ++I)
	{
		OffsetSum += FMath::FindDeltaAngleRadians(Sorted[0].Key + I * Step, Sorted[I].Key);
	}
	const float Base = Sorted[0].Key + OffsetSum / N;
	for (int32 I = 0; I < N; ++I)
	{
		if (Sorted[I].Value == Enemy)
		{
			return Base + I * Step;
		}
	}
	return 0.f;
}
