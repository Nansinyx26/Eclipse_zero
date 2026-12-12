#include "WorldSystem/EZMenuGameMode.h"

#include "UI/EZMainMenuWidget.h"

void AEZMenuPlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (!IsLocalController())
	{
		return;
	}
	MenuWidget = CreateWidget<UEZMainMenuWidget>(this, UEZMainMenuWidget::StaticClass());
	if (MenuWidget)
	{
		MenuWidget->AddToViewport(10);
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(MenuWidget->TakeWidget());
		SetInputMode(Mode);
	}
	bShowMouseCursor = true;
}

AEZMenuGameMode::AEZMenuGameMode()
{
	DefaultPawnClass = nullptr;
	PlayerControllerClass = AEZMenuPlayerController::StaticClass();
}
