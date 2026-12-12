#include "UI/EZShopWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Characters/EZHeroCharacter.h"
#include "Characters/EZNpcCharacter.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Inventory/EZInventoryComponent.h"
#include "PlayerController/EZPlayerController.h"
#include "Styling/CoreStyle.h"
#include "UI/EZPayloadButton.h"

TSharedRef<SWidget> UEZShopWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;
		UBorder* Panel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
		Panel->SetBrushColor(FLinearColor(0.01f, 0.012f, 0.025f, 0.95f));
		Panel->SetPadding(FMargin(24.f));
		UCanvasPanelSlot* PSlot = Root->AddChildToCanvas(Panel);
		PSlot->SetAnchors(FAnchors(0.5f, 0.5f));
		PSlot->SetAlignment(FVector2D(0.5f, 0.5f));
		PSlot->SetAutoSize(true);
		UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		Panel->SetContent(Column);
		Header = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		Header->SetFont(FCoreStyle::GetDefaultFontStyle("Bold", 22));
		Header->SetColorAndOpacity(FSlateColor(FLinearColor(1.f, 0.8f, 0.4f)));
		Column->AddChild(Header);
		Info = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		Info->SetFont(FCoreStyle::GetDefaultFontStyle("Regular", 13));
		Column->AddChildToVerticalBox(Info)->SetPadding(FMargin(0.f, 4.f, 0.f, 10.f));
		List = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		Column->AddChild(List);
	}
	return Super::RebuildWidget();
}

void UEZShopWidget::SetMerchant(AEZNpcCharacter* InMerchant)
{
	Merchant = InMerchant;
	TakeWidget();
	Refresh();
}

int32 UEZShopWidget::CapsulePrice() const
{
	return 20 + (Merchant ? Merchant->RegionOrder : 0) * 10;   // precoCapsula() do original (sem a reputação)
}

void UEZShopWidget::Refresh()
{
	const AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwningPlayerPawn());
	const UEZInventoryComponent* Inv = Hero ? Hero->GetInventory() : nullptr;
	if (!Inv || !Merchant || !List)
	{
		return;
	}
	Header->SetText(FText::Format(NSLOCTEXT("EZ", "ShopHeader", "LOJA · {0}"), Merchant->NpcName));
	Info->SetText(FText::Format(NSLOCTEXT("EZ", "ShopInfo", "CÉLULAS: {0}   ·   CÁPSULAS: {1}/{2}   ·   MOCHILA: {3}/{4}"),
		Inv->Cells, Inv->Capsules, UEZInventoryComponent::MaxCapsules, Inv->Relics.Num(), UEZInventoryComponent::MaxItems));
	List->ClearChildren();
	auto Add = [this](FName Payload, const FText& Label, bool bEnabled, const FLinearColor& Color)
	{
		UEZPayloadButton* B = WidgetTree->ConstructWidget<UEZPayloadButton>(UEZPayloadButton::StaticClass());
		B->Setup(Payload, Label, Color, 13);
		B->SetIsEnabled(bEnabled);
		B->OnPayloadClicked.AddDynamic(this, &UEZShopWidget::HandleButton);
		List->AddChildToVerticalBox(B)->SetPadding(FMargin(0.f, 2.f));
	};
	const TArray<FEZRelic> Stock = Inv->GetMerchantStock(Merchant->Region, Merchant->ZoneLevel);
	for (int32 I = 0; I < Stock.Num(); ++I)
	{
		const bool bSold = Stock[I].Uid < 0;
		const int32 Price = EZRelics::Value(Stock[I]);
		Add(FName(*FString::Printf(TEXT("comprar_%d"), I)),
			FText::Format(NSLOCTEXT("EZ", "BuyLine", "COMPRAR  {0}  ·  {1}  ·  {2} células{3}"), EZRelics::DisplayName(Stock[I]),
				EZRelics::StatsText(Stock[I]), Price, bSold ? NSLOCTEXT("EZ", "Sold", "  (vendida)") : FText::GetEmpty()),
			!bSold && Inv->Cells >= Price, FLinearColor(0.2f, 0.45f, 0.8f));
	}
	Add(TEXT("capsula"), FText::Format(NSLOCTEXT("EZ", "BuyCap", "COMPRAR  Cápsula de reparo (cura 40%)  ·  {0} células"), CapsulePrice()),
		Inv->Capsules < UEZInventoryComponent::MaxCapsules && Inv->Cells >= CapsulePrice(), FLinearColor(0.2f, 0.6f, 0.4f));
	for (const FEZRelic& R : Inv->Relics)
	{
		Add(FName(*FString::Printf(TEXT("vender_%d"), R.Uid)),
			FText::Format(NSLOCTEXT("EZ", "SellLine", "VENDER  {0}  ·  +{1} células"), EZRelics::DisplayName(R), EZRelics::SellValue(R)),
			true, FLinearColor(0.6f, 0.4f, 0.2f));
	}
	Add(TEXT("sair"), NSLOCTEXT("EZ", "LeaveShop", "SAIR"), true, FLinearColor(0.35f, 0.35f, 0.4f));
}

void UEZShopWidget::HandleButton(FName Payload)
{
	AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwningPlayerPawn());
	UEZInventoryComponent* Inv = Hero ? Hero->GetInventory() : nullptr;
	const FString Id = Payload.ToString();
	if (Id == TEXT("sair") || !Inv || !Merchant)
	{
		if (AEZPlayerController* PC = Cast<AEZPlayerController>(GetOwningPlayer()))
		{
			PC->CloseShop();
		}
		return;
	}
	if (Id.StartsWith(TEXT("comprar_")))
	{
		Inv->BuyMerchantRelic(Merchant->Region, Merchant->ZoneLevel, FCString::Atoi(*Id.RightChop(8)));
	}
	else if (Id == TEXT("capsula"))
	{
		Inv->BuyCapsule(CapsulePrice());
	}
	else if (Id.StartsWith(TEXT("vender_")))
	{
		Inv->SellRelic(FCString::Atoi(*Id.RightChop(7)));
	}
	Refresh();
}
