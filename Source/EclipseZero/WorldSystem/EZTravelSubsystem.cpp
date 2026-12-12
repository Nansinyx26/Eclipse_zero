#include "WorldSystem/EZTravelSubsystem.h"

#include "Camera/PlayerCameraManager.h"
#include "Characters/EZEnemyCharacter.h"
#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatComponent.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "PlayerController/EZPlayerController.h"
#include "TimerManager.h"
#include "WorldSystem/EZFallGuardComponent.h"
#include "WorldSystem/EZLightColumn.h"
#include "Animation/AnimSequence.h"
#include "Characters/EZHeroCharacter.h"
#include "Combat/EZPowerFx.h"
#include "WorldSystem/EZPortal.h"

namespace
{
	// gravações do jogo original (assets/sfx/gerados, Tools/Poderes/importar_sons.py)
	void Som(const UObject* Ctx, const TCHAR* Path, const FVector& Where, float Vol = 1.f)
	{
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, Path))
		{
			UGameplayStatics::PlaySoundAtLocation(Ctx, S, Where, Vol);
		}
	}
	const TCHAR* SomCarga = TEXT("/Game/EclipseZero/Audio/Poderes/SW_Retorno_Carga.SW_Retorno_Carga");
	const TCHAR* SomPartida = TEXT("/Game/EclipseZero/Audio/Poderes/SW_Retorno_Partida.SW_Retorno_Partida");
	const TCHAR* SomPortal = TEXT("/Game/EclipseZero/Audio/Poderes/SW_Portal_Viagem.SW_Portal_Viagem");
	const FLinearColor PortalBlue(0.45f, 0.7f, 1.f);
	const FLinearColor AuroraGold(1.f, 0.78f, 0.47f);
	const FLinearColor RetornoAzul(0.3f, 0.65f, 1.f);   // magia do Kael é azul (refinamento AAA, 2026-11-29)
	const TCHAR* AnimRetorno = TEXT("/Game/EclipseZero/Animations/Kael/Espada/A_Kael_poder_retorno.A_Kael_poder_retorno");
	const TCHAR* AnimChegada = TEXT("/Game/EclipseZero/Animations/Kael/Espada/A_Kael_poder_chegada.A_Kael_poder_chegada");
	constexpr float RetornoPrep = 0.8f;
	constexpr float RetornoCarga = 1.6f;
	const FLinearColor DenyRed(1.f, 0.55f, 0.55f);
}

TStatId UEZTravelSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UEZTravelSubsystem, STATGROUP_Tickables);
}

void UEZTravelSubsystem::Message(APawn* Pawn, const FText& Text, const FLinearColor& Color, float Seconds) const
{
	if (AEZPlayerController* PC = Pawn ? Cast<AEZPlayerController>(Pawn->GetController()) : nullptr)
	{
		PC->ShowMessage(Text, Color, Seconds);
	}
}

// ------------------------------------------------------------------------------------------------ portais
TArray<AEZPortal*> UEZTravelSubsystem::GetPortals() const
{
	TArray<AEZPortal*> Out;
	for (TActorIterator<AEZPortal> It(GetWorld()); It; ++It)
	{
		Out.Add(*It);
	}
	return Out;
}

AEZPortal* UEZTravelSubsystem::FindPortal(FName ZoneId) const
{
	for (TActorIterator<AEZPortal> It(GetWorld()); It; ++It)
	{
		if (It->ZoneId == ZoneId)
		{
			return *It;
		}
	}
	return nullptr;
}

AEZPortal* UEZTravelSubsystem::GetMainCityPortal() const
{
	for (TActorIterator<AEZPortal> It(GetWorld()); It; ++It)
	{
		if (It->bMainCity)
		{
			return *It;
		}
	}
	return nullptr;
}

bool UEZTravelSubsystem::ActivatePortal(AEZPortal* Portal, bool bAnnounce)
{
	if (!Portal || Portal->ZoneId.IsNone() || ActivatedPortals.Contains(Portal->ZoneId))
	{
		return false;
	}
	ActivatedPortals.Add(Portal->ZoneId);
	Portal->PlayBurst(1.f);
	if (bAnnounce)
	{
		Message(UGameplayStatics::GetPlayerPawn(GetWorld(), 0), FText::Format(NSLOCTEXT("EZ", "PortalOn", "Portal ativado · {0}"), Portal->DisplayName),
			FLinearColor(0.67f, 0.47f, 1.f), 3.f);
	}
	return true;
}

TArray<AEZPortal*> UEZTravelSubsystem::GetDestinations(const AEZPortal* From) const
{
	TArray<AEZPortal*> Out;
	for (AEZPortal* P : GetPortals())
	{
		if (P != From && (P->bMainCity || ActivatedPortals.Contains(P->ZoneId)))
		{
			Out.Add(P);
		}
	}
	Out.Sort([](const AEZPortal& A, const AEZPortal& B)
	{
		return A.bMainCity != B.bMainCity ? A.bMainCity : A.ZoneLevel < B.ZoneLevel;
	});
	return Out;
}

bool UEZTravelSubsystem::TravelTo(APawn* Pawn, FName DestinationId, bool bInstant)
{
	AEZPortal* Dest = FindPortal(DestinationId);
	if (!Pawn || !Dest || bTraveling)
	{
		return false;
	}
	AEZPlayerController* PC = Cast<AEZPlayerController>(Pawn->GetController());
	TWeakObjectPtr<APawn> WeakPawn(Pawn);
	TWeakObjectPtr<AEZPortal> WeakDest(Dest);
	auto Go = [this, WeakPawn, WeakDest]()
	{
		APawn* P = WeakPawn.Get();
		AEZPortal* D = WeakDest.Get();
		bTraveling = false;
		if (!P || !D)
		{
			return;
		}
		const FTransform T = D->GetArrivalTransform();
		P->TeleportTo(T.GetLocation(), T.Rotator(), false, true);
		if (ACharacter* C = Cast<ACharacter>(P))
		{
			C->GetCharacterMovement()->StopMovementImmediately();
		}
		if (AController* Ctrl = P->GetController())
		{
			Ctrl->SetControlRotation(T.Rotator());
		}
		if (UEZFallGuardComponent* Guard = P->FindComponentByClass<UEZFallGuardComponent>())
		{
			Guard->HoldUntilGrounded();
		}
		D->PlayBurst(1.f);
		if (AEZPlayerController* C = Cast<AEZPlayerController>(P->GetController()))
		{
			if (C->PlayerCameraManager)
			{
				C->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.7f, FLinearColor(0.15f, 0.35f, 0.8f), false, false);
			}
			C->ShowMessage(FText::Format(NSLOCTEXT("EZ", "TravelArrive", "{0} · {1}"), D->DisplayName, D->RegionName), PortalBlue, 3.f);
		}
	};
	if (bInstant)
	{
		Go();
		return true;
	}
	bTraveling = true;
	Som(this, SomPortal, Pawn->GetActorLocation(), 0.9f);
	for (AEZPortal* P : GetPortals())
	{
		if (FVector::Dist(P->GetActorLocation(), Pawn->GetActorLocation()) < 2000.f)
		{
			P->PlayBurst(1.5f);   // o portal de origem pulsa na partida
		}
	}
	if (PC && PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.45f, FLinearColor(0.15f, 0.35f, 0.8f), false, true);
	}
	FTimerHandle H;
	GetWorld()->GetTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, Go), 0.5f, false);
	return true;
}

// ------------------------------------------------------------------------------------------------ Retorno à Aurora
bool UEZTravelSubsystem::EnemiesNear(const APawn* Pawn) const
{
	for (TActorIterator<AEZEnemyCharacter> It(GetWorld()); It; ++It)
	{
		if (It->GetEnemyState() != EEZEnemyState::Dead &&
			FVector::Dist(It->GetActorLocation(), Pawn->GetActorLocation()) < CombatRadius)
		{
			return true;
		}
	}
	return false;
}

FText UEZTravelSubsystem::CanReturnToAurora(APawn* Pawn) const
{
	const AEZPortal* Home = GetMainCityPortal();
	const UEZAttributeComponent* Attr = Pawn ? Pawn->FindComponentByClass<UEZAttributeComponent>() : nullptr;
	if (!Pawn || !Attr || Attr->IsDead() || bTraveling)
	{
		return NSLOCTEXT("EZ", "ReturnNow", "Agora não.");
	}
	if (!Home)
	{
		return NSLOCTEXT("EZ", "ReturnNoHome", "O portal da Aurora não está neste mundo.");
	}
	if (FVector::Dist(Home->GetActorLocation(), Pawn->GetActorLocation()) < 6000.f)
	{
		return NSLOCTEXT("EZ", "ReturnHere", "Você já está no Refúgio da Aurora.");
	}
	if (const float Left = GetReturnCooldownRemaining(); Left > 0.f)
	{
		return FText::Format(NSLOCTEXT("EZ", "ReturnCd", "Retorno à Aurora em recarga · {0} s"), FMath::CeilToInt(Left));
	}
	if (Attr->Energy < ReturnEnergyCost)
	{
		return FText::Format(NSLOCTEXT("EZ", "ReturnEnergy", "Energia insuficiente ({0})"), FMath::RoundToInt(ReturnEnergyCost));
	}
	if (EnemiesNear(Pawn))
	{
		return NSLOCTEXT("EZ", "ReturnCombat", "Não dá para se concentrar com inimigos por perto.");
	}
	return FText::GetEmpty();
}

bool UEZTravelSubsystem::StartReturnToAurora(APawn* Pawn)
{
	if (ChannelTime >= 0.f)
	{
		return false;
	}
	const FText Why = CanReturnToAurora(Pawn);
	if (!Why.IsEmpty())
	{
		Message(Pawn, Why, DenyRed);
		return false;
	}
	ChannelPawn = Pawn;
	ChannelTime = 0.f;
	ChannelHealth = Pawn->FindComponentByClass<UEZAttributeComponent>()->Health;
	ChannelStart = Pawn->GetActorLocation();
	if (ACharacter* C = Cast<ACharacter>(Pawn))
	{
		C->GetCharacterMovement()->StopMovementImmediately();
	}
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	const FVector Feet = ChannelStart - FVector(0.f, 0.f, 90.f);
	ChannelFx = GetWorld()->SpawnActor<AEZLightColumn>(AEZLightColumn::StaticClass(), Feet, FRotator::ZeroRotator, SP);
	// cinematográfico: concentração com a espada cravada, runas, cristais e energia azul em fases
	if (AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(Pawn))
	{
		Hero->EnsureWeaponInHand();
		Hero->PlayPowerAnim(LoadObject<UAnimSequence>(nullptr, AnimRetorno));
		FEZPowerFxStyle St;
		St.Color = RetornoAzul;
		St.RuneRadius = 240.f;
		St.OrbitCrystals = 6;
		St.OrbitRadius = 110.f;
		St.GatherRadius = 220.f;
		St.GatherCount = 8;
		St.bGatherOnSword = false;
		St.bSwordRibbon = false;
		St.LightCandelas = 12.f;
		St.LingerCount = 0;
		ChannelPowerFx = AEZPowerFx::SpawnFor(Hero, St, 0.6f);
	}
	Message(Pawn, NSLOCTEXT("EZ", "ReturnStart", "Retorno à Aurora"), AuroraGold);
	Som(this, SomCarga, ChannelStart, 0.8f);
	return true;
}

void UEZTravelSubsystem::CancelReturn(const FText& Reason)
{
	if (ChannelTime < 0.f)
	{
		return;
	}
	ChannelTime = -1.f;
	if (ChannelFx)
	{
		ChannelFx->Destroy();
		ChannelFx = nullptr;
	}
	if (ChannelPowerFx)
	{
		ChannelPowerFx->Finish(true);
		ChannelPowerFx = nullptr;
	}
	if (AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(ChannelPawn.Get()))
	{
		Hero->StopPowerAnim();
	}
	Message(ChannelPawn.Get(), Reason, DenyRed);
	ChannelPawn = nullptr;
}

float UEZTravelSubsystem::GetReturnChannelFraction() const
{
	return ChannelTime < 0.f ? -1.f : FMath::Clamp(ChannelTime / ReturnChannelTime, 0.f, 1.f);
}

float UEZTravelSubsystem::GetReturnCooldownRemaining() const
{
	return FMath::Max(0.f, static_cast<float>(NextReturnTime - GetWorld()->GetTimeSeconds()));
}

void UEZTravelSubsystem::Tick(float DeltaTime)
{
	if (ChannelTime < 0.f)
	{
		return;
	}
	APawn* P = ChannelPawn.Get();
	const UEZAttributeComponent* Attr = P ? P->FindComponentByClass<UEZAttributeComponent>() : nullptr;
	if (!P || !Attr || Attr->IsDead())
	{
		CancelReturn(NSLOCTEXT("EZ", "ReturnBroken", "Teletransporte interrompido"));
		return;
	}
	const UEZCombatComponent* Combat = P->FindComponentByClass<UEZCombatComponent>();
	const bool bMoved = FVector::Dist2D(P->GetActorLocation(), ChannelStart) > 30.f || P->GetVelocity().Size2D() > 80.f;
	if (bMoved || Attr->Health < ChannelHealth || (Combat && Combat->IsAttacking()) || EnemiesNear(P))
	{
		CancelReturn(NSLOCTEXT("EZ", "ReturnBroken", "Teletransporte interrompido"));
		return;
	}
	ChannelTime += DeltaTime;
	if (ChannelFx)
	{
		ChannelFx->SetProgress(GetReturnChannelFraction());
	}
	if (ChannelPowerFx)
	{
		const float Lanc = FMath::Max(0.1f, ReturnChannelTime - RetornoPrep - RetornoCarga);
		if (ChannelTime < RetornoPrep)
		{
			ChannelPowerFx->SetPhase(EEZCastPhase::Prep, ChannelTime / RetornoPrep);
		}
		else if (ChannelTime < RetornoPrep + RetornoCarga)
		{
			ChannelPowerFx->SetPhase(EEZCastPhase::Charge, (ChannelTime - RetornoPrep) / RetornoCarga);
		}
		else
		{
			ChannelPowerFx->SetPhase(EEZCastPhase::Release, (ChannelTime - RetornoPrep - RetornoCarga) / Lanc);
		}
	}
	if (ChannelTime >= ReturnChannelTime)
	{
		FinishReturn();
	}
}

void UEZTravelSubsystem::FinishReturn()
{
	APawn* P = ChannelPawn.Get();
	ChannelTime = -1.f;
	ChannelPawn = nullptr;
	if (ChannelFx)
	{
		ChannelFx->Destroy();
		ChannelFx = nullptr;
	}
	if (ChannelPowerFx)
	{
		ChannelPowerFx->Finish(false);   // as runas e os cristais se dissipam onde ele estava
		ChannelPowerFx = nullptr;
	}
	AEZPortal* Home = GetMainCityPortal();
	UEZAttributeComponent* Attr = P ? P->FindComponentByClass<UEZAttributeComponent>() : nullptr;
	if (!P || !Home || !Attr || !Attr->SpendEnergy(ReturnEnergyCost))
	{
		Message(P, NSLOCTEXT("EZ", "ReturnBroken", "Teletransporte interrompido"), DenyRed);
		return;
	}
	NextReturnTime = GetWorld()->GetTimeSeconds() + ReturnCooldown;
	Som(this, SomPartida, P->GetActorLocation());
	// clarão, muda de lugar, a coluna desce na praça
	AEZPlayerController* PC = Cast<AEZPlayerController>(P->GetController());
	if (PC && PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.12f, FLinearColor(0.7f, 0.85f, 1.f), false, true);
	}
	bTraveling = true;
	TWeakObjectPtr<APawn> WeakPawn(P);
	TWeakObjectPtr<AEZPortal> WeakHome(Home);
	FTimerHandle H;
	GetWorld()->GetTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, [this, WeakPawn, WeakHome]()
	{
		bTraveling = false;
		APawn* Pw = WeakPawn.Get();
		AEZPortal* Hm = WeakHome.Get();
		if (!Pw || !Hm)
		{
			return;
		}
		// chega na praça, ao lado do portal (não dentro do arco)
		const FTransform T = Hm->GetArrivalTransform();
		const FVector Loc = T.GetLocation() + T.GetRotation().GetRightVector() * 250.f;
		Pw->TeleportTo(Loc, T.Rotator(), false, true);
		if (ACharacter* C = Cast<ACharacter>(Pw))
		{
			C->GetCharacterMovement()->StopMovementImmediately();
		}
		if (AController* Ctrl = Pw->GetController())
		{
			Ctrl->SetControlRotation(T.Rotator());
		}
		if (UEZFallGuardComponent* Guard = Pw->FindComponentByClass<UEZFallGuardComponent>())
		{
			Guard->HoldUntilGrounded();
		}
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (AEZLightColumn* Col = GetWorld()->SpawnActor<AEZLightColumn>(AEZLightColumn::StaticClass(), Loc - FVector(0.f, 0.f, 90.f), FRotator::ZeroRotator, SP))
		{
			Col->PlayArrival(1.1f);
		}
		// chegada: aparece ajoelhado com a espada cravada e se levanta; estouro azul de faíscas e cristais
		if (AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(Pw))
		{
			Hero->PlayPowerAnim(LoadObject<UAnimSequence>(nullptr, AnimChegada));
		}
		AEZPowerFx::SpawnNiagara(Pw, AEZPowerFx::EstouroPath, Loc, FRotator::ZeroRotator, RetornoAzul, 90, 520.f, 50.f);
		AEZPowerFx::SpawnNiagara(Pw, AEZPowerFx::CristaisPath, Loc - FVector(0.f, 0.f, 85.f), FRotator::ZeroRotator, RetornoAzul, 14, 480.f, 40.f);
		if (AEZPlayerController* C = Cast<AEZPlayerController>(Pw->GetController()))
		{
			if (C->PlayerCameraManager)
			{
				C->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.6f, FLinearColor(0.7f, 0.85f, 1.f), false, false);
			}
			C->ShowMessage(NSLOCTEXT("EZ", "ReturnArrive", "Teletransporte · Refúgio da Aurora"), AuroraGold, 3.f);
		}
	}), 0.15f, false);
}
