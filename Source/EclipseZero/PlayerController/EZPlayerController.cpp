#include "PlayerController/EZPlayerController.h"

#include "Abilities/EZProgressionComponent.h"
#include "Characters/EZHeroCharacter.h"
#include "Characters/EZHeroDefinition.h"
#include "EclipseZero.h"
#include "Inventory/EZInventoryComponent.h"
#include "UnrealClient.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "InputActionValue.h"
#include "PlayerController/EZInputSet.h"
#include "SaveSystem/EZSaveSubsystem.h"
#include "UI/EZHUDWidget.h"
#include "UI/EZInventoryWidget.h"
#include "UI/EZDialogueWidget.h"
#include "UI/EZShopWidget.h"
#include "UI/EZTravelWidget.h"
#include "UI/EZAbilityBarWidget.h"
#include "Characters/EZNpcCharacter.h"
#include "EngineUtils.h"
#include "WorldSystem/EZWorldClock.h"

UEZInputSet* AEZPlayerController::GetInputSet()
{
	if (!InputSet)
	{
		InputSet = NewObject<UEZInputSet>(this, TEXT("EZInputSet"));
		InputSet->Build();
	}
	return InputSet;
}

void AEZPlayerController::BeginPlay()
{
	Super::BeginPlay();

	if (!IsLocalController())
	{
		return;
	}

	if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
	{
		Subsystem->AddMappingContext(GetInputSet()->DefaultContext, 0);
		UE_LOG(LogEclipseZero, Log, TEXT("Contexto de entrada padrão registrado."));
	}
	else
	{
		UE_LOG(LogEclipseZero, Warning, TEXT("EnhancedInputLocalPlayerSubsystem indisponível: entrada não registrada."));
	}

	HUDWidget = CreateWidget<UEZHUDWidget>(this, UEZHUDWidget::StaticClass());
	if (HUDWidget)
	{
		HUDWidget->AddToViewport(0);
	}
	// barra dos poderes do Kael (1–4 e T); some sozinha se o peão não tiver poderes
	AbilityBar = CreateWidget<UEZAbilityBarWidget>(this, UEZAbilityBarWidget::StaticClass());
	if (AbilityBar)
	{
		AbilityBar->AddToViewport(1);
	}

	// Teste automático da build (-EZAutoTest): registra o estado, salva, tira uma captura e fecha o jogo
	if (FParse::Param(FCommandLine::Get(), TEXT("EZAutoTest")))
	{
		FTimerHandle Timer;
		GetWorldTimerManager().SetTimer(Timer, [this]()
		{
			const AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetPawn());
			UE_LOG(LogEclipseZero, Log, TEXT("EZ_AUTOTESTE mundo=%s heroi=%s nivel=%d xp=%d almas=%d arma=%s"),
				*GetWorld()->GetMapName(),
				Hero && Hero->GetHeroDefinition() ? *Hero->GetHeroDefinition()->HeroId.ToString() : TEXT("-"),
				Hero ? Hero->GetProgression()->Level : -1, Hero ? Hero->GetProgression()->XP : -1,
				Hero ? Hero->GetInventory()->Souls : -1, Hero ? *Hero->GetInventory()->EquippedWeapon.ToString() : TEXT("-"));
			if (Hero && !FParse::Param(FCommandLine::Get(), TEXT("EZContinue")))
			{
				Hero->GetProgression()->AddXP(150);
				Hero->GetInventory()->AddSouls(5);
			}
			UE_LOG(LogEclipseZero, Log, TEXT("EZ_AUTOTESTE salvar=%s"), QuickSave() ? TEXT("ok") : TEXT("falhou"));
			FScreenshotRequest::RequestScreenshot(TEXT("EZ_AutoTeste"), false, false);
		}, 4.f, false);
		FTimerHandle QuitTimer;
		GetWorldTimerManager().SetTimer(QuitTimer, [this]()
		{
			UE_LOG(LogEclipseZero, Log, TEXT("EZ_AUTOTESTE fim"));
			ConsoleCommand(TEXT("quit"));
		}, 7.f, false);
	}
}

void AEZPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	if (UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(InputComponent))
	{
		Input->BindAction(GetInputSet()->QuickSave, ETriggerEvent::Started, this, &AEZPlayerController::Input_QuickSave);
		Input->BindAction(GetInputSet()->QuickLoad, ETriggerEvent::Started, this, &AEZPlayerController::Input_QuickLoad);
		Input->BindAction(GetInputSet()->Inventory, ETriggerEvent::Started, this, &AEZPlayerController::Input_Inventory);
	}
}

void AEZPlayerController::ShowMessage(const FText& Text, FLinearColor Color, float Seconds)
{
	if (HUDWidget)
	{
		HUDWidget->ShowMessage(Text, Color, Seconds);
	}
}

void AEZPlayerController::ShowAttackName(const FText& Name)
{
	if (HUDWidget)
	{
		HUDWidget->ShowAttackName(Name);
	}
}

bool AEZPlayerController::QuickSave()
{
	UEZSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEZSaveSubsystem>() : nullptr;
	const bool bOk = Saves && Saves->SaveHero(Cast<AEZHeroCharacter>(GetPawn()), 0);
	ShowMessage(bOk ? NSLOCTEXT("EZ", "Saved", "JOGO SALVO") : NSLOCTEXT("EZ", "SaveFailed", "FALHA AO SALVAR"),
		bOk ? FLinearColor(0.6f, 1.f, 0.7f) : FLinearColor(1.f, 0.3f, 0.3f));
	return bOk;
}

bool AEZPlayerController::QuickLoad()
{
	UEZSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEZSaveSubsystem>() : nullptr;
	const bool bOk = Saves && Saves->LoadIntoHero(Cast<AEZHeroCharacter>(GetPawn()), 0);
	ShowMessage(bOk ? NSLOCTEXT("EZ", "Loaded", "JOGO CARREGADO") : NSLOCTEXT("EZ", "NoSave", "NENHUM SALVAMENTO"),
		bOk ? FLinearColor(0.6f, 0.85f, 1.f) : FLinearColor(1.f, 0.6f, 0.3f));
	return bOk;
}

void AEZPlayerController::Input_QuickSave(const FInputActionValue& Value)
{
	QuickSave();
}

void AEZPlayerController::Input_QuickLoad(const FInputActionValue& Value)
{
	QuickLoad();
}

void AEZPlayerController::Input_Inventory(const FInputActionValue& Value)
{
	ToggleInventory();
}

void AEZPlayerController::OpenDialogue(AEZNpcCharacter* Npc)
{
	if (!Npc)
	{
		return;
	}
	if (!DialogueWidget)
	{
		DialogueWidget = CreateWidget<UEZDialogueWidget>(this, UEZDialogueWidget::StaticClass());
	}
	if (!DialogueWidget->IsInViewport())
	{
		DialogueWidget->AddToViewport(6);
	}
	DialogueNpc = Npc;
	Npc->SetTalking(true, GetPawn());
	DialogueWidget->SetNpc(Npc);
	FInputModeGameAndUI Mode;
	Mode.SetHideCursorDuringCapture(false);
	SetInputMode(Mode);
	bShowMouseCursor = true;
}

void AEZPlayerController::CloseDialogue()
{
	if (DialogueNpc)
	{
		DialogueNpc->SetTalking(false);
		DialogueNpc = nullptr;
	}
	if (DialogueWidget)
	{
		DialogueWidget->RemoveFromParent();
	}
	SetInputMode(FInputModeGameOnly());
	bShowMouseCursor = false;
}

void AEZPlayerController::OpenShop(AEZNpcCharacter* Merchant)
{
	if (!Merchant || !Merchant->bMerchant)
	{
		return;
	}
	if (DialogueWidget)
	{
		DialogueWidget->RemoveFromParent();   // a conversa fica aberta (o morador continua parado) até sair da loja
	}
	if (!ShopWidget)
	{
		ShopWidget = CreateWidget<UEZShopWidget>(this, UEZShopWidget::StaticClass());
	}
	if (!ShopWidget->IsInViewport())
	{
		ShopWidget->AddToViewport(7);
	}
	ShopWidget->SetMerchant(Merchant);
}

void AEZPlayerController::CloseShop()
{
	if (ShopWidget)
	{
		ShopWidget->RemoveFromParent();
	}
	CloseDialogue();
}

void AEZPlayerController::OpenTravel(AEZPortal* From)
{
	if (!From)
	{
		return;
	}
	if (!TravelWidget)
	{
		TravelWidget = CreateWidget<UEZTravelWidget>(this, UEZTravelWidget::StaticClass());
	}
	if (!TravelWidget)
	{
		return;
	}
	if (!TravelWidget->IsInViewport())
	{
		TravelWidget->AddToViewport(7);
	}
	TravelWidget->SetOrigin(From);
	FInputModeGameAndUI Mode;
	Mode.SetHideCursorDuringCapture(false);
	SetInputMode(Mode);
	bShowMouseCursor = true;
}

void AEZPlayerController::CloseTravel()
{
	if (TravelWidget)
	{
		TravelWidget->RemoveFromParent();
	}
	SetInputMode(FInputModeGameOnly());
	bShowMouseCursor = false;
}

void AEZPlayerController::ToggleInventory()
{
	if (!InventoryWidget)
	{
		InventoryWidget = CreateWidget<UEZInventoryWidget>(this, UEZInventoryWidget::StaticClass());
	}
	if (!InventoryWidget)
	{
		return;
	}
	if (InventoryWidget->IsInViewport())
	{
		InventoryWidget->RemoveFromParent();
		SetInputMode(FInputModeGameOnly());
		bShowMouseCursor = false;
	}
	else
	{
		InventoryWidget->AddToViewport(5);
		InventoryWidget->Refresh();
		// só interface: clique não vira ataque; B/I/Esc fecham pelo NativeOnKeyDown do inventário
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(InventoryWidget->TakeWidget());
		SetInputMode(Mode);
		bShowMouseCursor = true;
	}
}

void AEZPlayerController::SetWorldHour(float Hour)
{
	if (UEZWorldClockSubsystem* Clock = GetWorld()->GetSubsystem<UEZWorldClockSubsystem>())
	{
		Clock->SetHour(Hour);
	}
}

float AEZPlayerController::GetWorldHour() const
{
	const UEZWorldClockSubsystem* Clock = GetWorld()->GetSubsystem<UEZWorldClockSubsystem>();
	return Clock ? Clock->GetHour() : -1.f;
}
