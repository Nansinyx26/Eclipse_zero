#include "WorldSystem/EZWorldClock.h"

#include "Characters/EZHeroCharacter.h"
#include "Components/LightComponent.h"
#include "Engine/DirectionalLight.h"
#include "EngineUtils.h"
#include "Inventory/EZInventoryComponent.h"
#include "Kismet/GameplayStatics.h"

bool UEZWorldClockSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

void UEZWorldClockSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const UWorld* World = GetWorld();
	if (!World || World->IsPaused() || DaySeconds <= 0.f)
	{
		return;
	}
	Elapsed += DeltaTime;
	Hour += DeltaTime * TimeScale * 24.f / DaySeconds;
	if (Hour >= 24.f)
	{
		Hour = FMath::Fmod(Hour, 24.f);
		// Virou o dia: o mercador renova o estoque (S.dia do original)
		if (AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(UGameplayStatics::GetPlayerPawn(World, 0)))
		{
			Hero->GetInventory()->WorldDay += 1;
		}
	}
	SunTimer -= DeltaTime;
	if (SunTimer <= 0.f)
	{
		SunTimer = 0.25f;
		UpdateSun();
	}
}

void UEZWorldClockSubsystem::SetHour(float NewHour)
{
	Hour = FMath::Fmod(FMath::Max(0.f, NewHour), 24.f);
	UpdateSun();
}

FText UEZWorldClockSubsystem::GetPhaseText() const
{
	const float H = Hour;
	return H < 5.f ? NSLOCTEXT("EZ", "Dawn0", "MADRUGADA") : H < 8.f ? NSLOCTEXT("EZ", "Dawn", "AMANHECER")
		: H < 17.5f ? NSLOCTEXT("EZ", "Day", "DIA") : H < 19.5f ? NSLOCTEXT("EZ", "Dusk", "ENTARDECER") : NSLOCTEXT("EZ", "Night", "NOITE");
}

FText UEZWorldClockSubsystem::GetClockText() const
{
	const int32 HH = FMath::FloorToInt(Hour);
	const int32 MM = FMath::FloorToInt((Hour - HH) * 6.f) * 10;   // de 10 em 10 minutos, como o original
	return FText::FromString(FString::Printf(TEXT("%02d:%02d · %s"), HH, MM, *GetPhaseText().ToString()));
}

void UEZWorldClockSubsystem::UpdateSun()
{
	if (!bSunSearched)
	{
		bSunSearched = true;
		for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
		{
			if (It->GetLightComponent() && It->GetLightComponent()->Mobility == EComponentMobility::Movable)
			{
				Sun = *It;
				SunYaw = It->GetActorRotation().Yaw;
				break;
			}
		}
	}
	if (ADirectionalLight* Light = Sun.Get())
	{
		// 6 h nasce e 19 h se põe (o ENTARDECER do original vai até 19h30); à noite a luz fica abaixo do horizonte
		const float Angle = (Hour >= 6.f && Hour < 19.f) ? (Hour - 6.f) / 13.f * 180.f
			: 180.f + FMath::Fmod(Hour - 19.f + 24.f, 24.f) / 11.f * 180.f;
		Light->SetActorRotation(FRotator(-Angle, SunYaw, 0.f));
	}
}
