#include "WorldSystem/EZChest.h"

#include "Abilities/EZProgressionComponent.h"
#include "Combat/EZAttributeComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EclipseZero.h"
#include "Inventory/EZInventoryComponent.h"
#include "Kismet/GameplayStatics.h"
#include "PlayerController/EZPlayerController.h"

AEZChest::AEZChest()
{
	PrimaryActorTick.bCanEverTick = false;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;
}

void AEZChest::BeginPlay()
{
	Super::BeginPlay();
	// Já aberto neste personagem? (estado vem do inventário restaurado do salvamento)
	if (const APawn* Hero = UGameplayStatics::GetPlayerPawn(this, 0))
	{
		if (const UEZInventoryComponent* Inv = Hero->FindComponentByClass<UEZInventoryComponent>())
		{
			SetOpenedVisual(Inv->OpenedChests.Contains(ChestId));
		}
	}
}

void AEZChest::SetOpenedVisual(bool bInOpened)
{
	bOpened = bInOpened;
	// Aberto: o baú perde o brilho de "ainda não aberto" (escurece)
	Mesh->SetScalarParameterValueOnMaterials(TEXT("EZ_Aberto"), bOpened ? 1.f : 0.f);
	Mesh->SetRenderCustomDepth(!bOpened);
}

void AEZChest::Interact_Implementation(APawn* InstigatorPawn)
{
	UEZInventoryComponent* Inv = InstigatorPawn ? InstigatorPawn->FindComponentByClass<UEZInventoryComponent>() : nullptr;
	if (!Inv || bOpened || Inv->OpenedChests.Contains(ChestId))
	{
		return;
	}
	Inv->AddCells(Cells);
	Inv->OpenedChests.Add(ChestId);
	if (UEZProgressionComponent* Prog = InstigatorPawn->FindComponentByClass<UEZProgressionComponent>())
	{
		Prog->AddXP(XP);
	}
	if (bHeal)
	{
		if (UEZAttributeComponent* Attr = InstigatorPawn->FindComponentByClass<UEZAttributeComponent>())
		{
			Attr->Heal(Attr->MaxHealth);
		}
	}
	SetOpenedVisual(true);
	if (AEZPlayerController* PC = Cast<AEZPlayerController>(InstigatorPawn->GetController()))
	{
		PC->ShowMessage(FText::Format(NSLOCTEXT("EZ", "ChestOpened", "BAÚ: +{0} CÉLULAS  ·  +{1} XP{2}"), Cells, XP,
			bHeal ? NSLOCTEXT("EZ", "Healed", "  ·  VIDA RESTAURADA") : FText::GetEmpty()), FLinearColor(1.f, 0.85f, 0.4f), 3.f);
	}
	UE_LOG(LogEclipseZero, Log, TEXT("Baú %s aberto: +%d células, +%d XP."), *ChestId.ToString(), Cells, XP);
}

FText AEZChest::GetInteractPrompt_Implementation() const
{
	return bOpened ? FText::GetEmpty() : NSLOCTEXT("EZ", "OpenChest", "[E] Abrir o baú");
}
