#include "WorldSystem/EZDoor.h"

#include "Camera/PlayerCameraManager.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "PlayerController/EZPlayerController.h"
#include "TimerManager.h"

AEZDoor::AEZDoor()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Verb = NSLOCTEXT("EZ", "DoorEnter", "Entrar");
}

FText AEZDoor::GetInteractPrompt_Implementation() const
{
	if (!LockedLine.IsEmpty())
	{
		return FText::Format(NSLOCTEXT("EZ", "DoorKnock", "[E] Bater · {0}"), Label);
	}
	return FText::Format(NSLOCTEXT("EZ", "DoorPrompt", "[E] {0} · {1}"), Verb, Label);
}

void AEZDoor::TravelNow(APawn* Pawn) const
{
	if (!Pawn)
	{
		return;
	}
	const FRotator Rot(0.f, DestinationYaw, 0.f);
	Pawn->TeleportTo(Destination, Rot, false, true);
	if (const ACharacter* Char = Cast<ACharacter>(Pawn))
	{
		Char->GetCharacterMovement()->StopMovementImmediately();
	}
	if (AController* C = Pawn->GetController())
	{
		C->SetControlRotation(Rot);
	}
}

void AEZDoor::Interact_Implementation(APawn* InstigatorPawn)
{
	AEZPlayerController* PC = InstigatorPawn ? Cast<AEZPlayerController>(InstigatorPawn->GetController()) : nullptr;
	if (!PC)
	{
		return;
	}
	if (!LockedLine.IsEmpty())
	{
		PC->ShowMessage(LockedLine, FLinearColor(1.f, 0.85f, 0.6f), 4.f);
		return;
	}
	// Escurece, muda de lugar e clareia (o original faz o mesmo ao trocar de zona)
	if (PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.25f, FLinearColor::Black, false, true);
	}
	TWeakObjectPtr<APawn> Weak(InstigatorPawn);
	TWeakObjectPtr<AEZPlayerController> WeakPC(PC);
	FTimerHandle Timer;
	GetWorldTimerManager().SetTimer(Timer, FTimerDelegate::CreateWeakLambda(this, [this, Weak, WeakPC]()
	{
		TravelNow(Weak.Get());
		if (AEZPlayerController* P = WeakPC.Get())
		{
			if (P->PlayerCameraManager)
			{
				P->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.4f, FLinearColor::Black, false, false);
			}
			P->ShowMessage(Label, FLinearColor(1.f, 0.82f, 0.55f), 2.5f);
		}
	}), 0.27f, false);
}
