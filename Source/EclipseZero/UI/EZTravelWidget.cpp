#include "UI/EZTravelWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "PlayerController/EZPlayerController.h"
#include "Styling/CoreStyle.h"
#include "UI/EZPayloadButton.h"
#include "WorldSystem/EZPortal.h"
#include "WorldSystem/EZTravelSubsystem.h"

TSharedRef<SWidget> UEZTravelWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;
		UBorder* Panel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
		Panel->SetBrushColor(FLinearColor(0.008f, 0.014f, 0.04f, 0.94f));
		Panel->SetPadding(FMargin(26.f));
		UCanvasPanelSlot* PSlot = Root->AddChildToCanvas(Panel);
		PSlot->SetAnchors(FAnchors(0.5f, 0.5f));
		PSlot->SetAlignment(FVector2D(0.5f, 0.5f));
		PSlot->SetAutoSize(true);
		UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		Panel->SetContent(Column);
		Header = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		Header->SetFont(FCoreStyle::GetDefaultFontStyle("Bold", 22));
		Header->SetColorAndOpacity(FSlateColor(FLinearColor(0.55f, 0.78f, 1.f)));
		Column->AddChild(Header);
		Info = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		Info->SetFont(FCoreStyle::GetDefaultFontStyle("Regular", 13));
		Column->AddChildToVerticalBox(Info)->SetPadding(FMargin(0.f, 4.f, 0.f, 12.f));
		List = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		Column->AddChild(List);
	}
	return Super::RebuildWidget();
}

void UEZTravelWidget::SetOrigin(AEZPortal* InOrigin)
{
	Origin = InOrigin;
	Pending = NAME_None;
	TakeWidget();
	Refresh();
}

void UEZTravelWidget::Refresh()
{
	UEZTravelSubsystem* Travel = GetWorld() ? GetWorld()->GetSubsystem<UEZTravelSubsystem>() : nullptr;
	if (!Travel || !Origin || !List)
	{
		return;
	}
	Header->SetText(NSLOCTEXT("EZ", "TravelHeader", "VIAGEM RÁPIDA"));
	List->ClearChildren();
	Listed.Reset();
	auto Add = [this](FName Payload, const FText& Label, const FLinearColor& Color, bool bFilled = false)
	{
		UEZPayloadButton* B = WidgetTree->ConstructWidget<UEZPayloadButton>(UEZPayloadButton::StaticClass());
		B->Setup(Payload, Label, Color, 14, bFilled);
		B->OnPayloadClicked.AddDynamic(this, &UEZTravelWidget::HandleButton);
		List->AddChildToVerticalBox(B)->SetPadding(FMargin(0.f, 3.f));
	};
	if (!Pending.IsNone())
	{
		const AEZPortal* D = Travel->FindPortal(Pending);
		Info->SetText(FText::Format(NSLOCTEXT("EZ", "TravelConfirm", "Viajar para {0} ({1})?"),
			D ? D->DisplayName : FText::FromName(Pending), D ? D->RegionName : FText::GetEmpty()));
		Add(TEXT("confirmar"), NSLOCTEXT("EZ", "TravelGo", "CONFIRMAR VIAGEM"), FLinearColor(0.2f, 0.5f, 1.f), true);
		Add(TEXT("voltar"), NSLOCTEXT("EZ", "TravelBack", "VOLTAR"), FLinearColor(0.35f, 0.35f, 0.4f));
		return;
	}
	Info->SetText(FText::Format(NSLOCTEXT("EZ", "TravelFrom", "Portal · {0}  ·  escolha o destino"), Origin->DisplayName));
	const TArray<AEZPortal*> Dest = Travel->GetDestinations(Origin);
	for (const AEZPortal* D : Dest)
	{
		Listed.Add(D->ZoneId);
		Add(FName(*(TEXT("dest_") + D->ZoneId.ToString())),
			FText::Format(NSLOCTEXT("EZ", "TravelLine", "{0}{1}  ·  {2}  ·  nível {3}"), D->bMainCity ? NSLOCTEXT("EZ", "Home", "CIDADE PRINCIPAL · ") : FText::GetEmpty(),
				D->DisplayName, D->RegionName, D->ZoneLevel),
			D->bMainCity ? FLinearColor(0.85f, 0.6f, 0.25f) : FLinearColor(0.2f, 0.42f, 0.85f));
	}
	if (Dest.Num() == 0)
	{
		Info->SetText(NSLOCTEXT("EZ", "TravelNone", "Nenhum outro portal ativado ainda. Visite outras cidades seguras."));
	}
	Add(TEXT("sair"), NSLOCTEXT("EZ", "TravelLeave", "SAIR"), FLinearColor(0.35f, 0.35f, 0.4f));
}

void UEZTravelWidget::HandleButton(FName Payload)
{
	const FString Id = Payload.ToString();
	AEZPlayerController* PC = Cast<AEZPlayerController>(GetOwningPlayer());
	UEZTravelSubsystem* Travel = GetWorld() ? GetWorld()->GetSubsystem<UEZTravelSubsystem>() : nullptr;
	if (Id.StartsWith(TEXT("dest_")))
	{
		Pending = FName(*Id.RightChop(5));
		Refresh();
		return;
	}
	if (Id == TEXT("voltar"))
	{
		Pending = NAME_None;
		Refresh();
		return;
	}
	if (Id == TEXT("confirmar") && Travel && PC && !Pending.IsNone())
	{
		const FName Dest = Pending;
		Pending = NAME_None;
		PC->CloseTravel();
		Travel->TravelTo(PC->GetPawn(), Dest);
		return;
	}
	if (PC)
	{
		PC->CloseTravel();
	}
}
