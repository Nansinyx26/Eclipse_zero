#include "UI/EZItemSlotWidget.h"

#include "Blueprint/DragDropOperation.h"
#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/Border.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Engine/Texture2D.h"
#include "Styling/CoreStyle.h"
#include "UI/EZInventoryWidget.h"

void UEZItemSlotWidget::Setup(UEZInventoryWidget* InOwner, const FString& InKey, FName InSlotType, UTexture2D* Icon,
	const FText& Caption, int32 Count, const FLinearColor& InFrame, bool bInSelected, float Size)
{
	Owner = InOwner;
	Key = InKey;
	SlotType = InSlotType;
	IconTexture = Icon;
	CaptionValue = Caption;
	CountValue = Count;
	FrameColor = InFrame;
	bSelected = bInSelected;
	SlotSize = Size;
	if (Frame)   // já montado: atualiza
	{
		ApplyLook(false);
	}
}

TSharedRef<SWidget> UEZItemSlotWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		USizeBox* Box = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("Tamanho"));
		Box->SetWidthOverride(SlotSize);
		Box->SetHeightOverride(SlotSize);
		WidgetTree->RootWidget = Box;
		Frame = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Moldura"));
		Frame->SetPadding(FMargin(5.f));
		Box->SetContent(Frame);
		UOverlay* Layers = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass(), TEXT("Camadas"));
		Frame->SetContent(Layers);
		CaptionText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Legenda"));
		FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("Bold", 9);
		F.LetterSpacing = 120;
		CaptionText->SetFont(F);
		CaptionText->SetJustification(ETextJustify::Center);
		CaptionText->SetAutoWrapText(true);
		UOverlaySlot* CS = Layers->AddChildToOverlay(CaptionText);
		CS->SetHorizontalAlignment(HAlign_Center);
		CS->SetVerticalAlignment(VAlign_Center);
		IconImage = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Icone"));
		UOverlaySlot* IS = Layers->AddChildToOverlay(IconImage);
		IS->SetHorizontalAlignment(HAlign_Fill);
		IS->SetVerticalAlignment(VAlign_Fill);
		CountText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Quantidade"));
		CountText->SetFont(FCoreStyle::GetDefaultFontStyle("Bold", 12));
		UOverlaySlot* QS = Layers->AddChildToOverlay(CountText);
		QS->SetHorizontalAlignment(HAlign_Right);
		QS->SetVerticalAlignment(VAlign_Bottom);
	}
	TSharedRef<SWidget> Result = Super::RebuildWidget();
	ApplyLook(false);
	return Result;
}

void UEZItemSlotWidget::ApplyLook(bool bHot)
{
	if (!Frame)
	{
		return;
	}
	const bool bEmpty = Key.IsEmpty();
	const FLinearColor Line = bSelected ? FLinearColor(0.55f, 0.8f, 1.f, 1.f)
		: (bHot ? FMath::Lerp(FrameColor, FLinearColor::White, 0.35f) : FrameColor * FLinearColor(1.f, 1.f, 1.f, bEmpty ? 0.35f : 0.85f));
	// fundo com um leve degradê da cor da raridade (vazio: quase preto)
	const FLinearColor Fill = bEmpty ? FLinearColor(0.02f, 0.025f, 0.04f, 0.85f)
		: FLinearColor(0.03f + FrameColor.R * 0.08f, 0.035f + FrameColor.G * 0.08f, 0.055f + FrameColor.B * 0.1f, 0.95f);
	Frame->SetBrush(FSlateRoundedBoxBrush(Fill, 7.f, Line, bSelected ? 2.5f : 1.5f));
	if (IconTexture)
	{
		IconImage->SetBrushFromTexture(IconTexture, false);
		IconImage->SetVisibility(ESlateVisibility::HitTestInvisible);
	}
	else
	{
		IconImage->SetVisibility(ESlateVisibility::Collapsed);
	}
	CaptionText->SetText(CaptionValue);
	CaptionText->SetColorAndOpacity(FSlateColor(bEmpty ? FLinearColor(0.45f, 0.5f, 0.6f, 0.7f) : FLinearColor(0.85f, 0.9f, 1.f)));
	CaptionText->SetVisibility(IconTexture ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	CountText->SetText(CountValue > 1 ? FText::AsNumber(CountValue) : FText::GetEmpty());
	CountText->SetVisibility(ESlateVisibility::HitTestInvisible);
}

FReply UEZItemSlotWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (InMouseEvent.GetEffectingButton() != EKeys::LeftMouseButton)
	{
		return FReply::Unhandled();
	}
	if (Owner.IsValid())
	{
		Owner->SelectSlot(this);
	}
	if (Key.IsEmpty())
	{
		return FReply::Handled();
	}
	return FReply::Handled().DetectDrag(TakeWidget(), EKeys::LeftMouseButton);
}

FReply UEZItemSlotWidget::NativeOnMouseButtonDoubleClick(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (Owner.IsValid() && !Key.IsEmpty())
	{
		Owner->ActivateItem(Key);
	}
	return FReply::Handled();
}

void UEZItemSlotWidget::NativeOnDragDetected(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent, UDragDropOperation*& OutOperation)
{
	if (Key.IsEmpty() || !Owner.IsValid())
	{
		return;
	}
	UDragDropOperation* Op = NewObject<UDragDropOperation>(this);
	Op->Tag = Key;
	// o que segue o mouse: cópia do espaço (mesmo ícone e moldura)
	UEZItemSlotWidget* Visual = CreateWidget<UEZItemSlotWidget>(GetOwningPlayer(), UEZItemSlotWidget::StaticClass());
	Visual->Setup(nullptr, Key, NAME_None, IconTexture, CaptionValue, CountValue, FrameColor, true, SlotSize);
	Op->DefaultDragVisual = Visual;
	Op->Pivot = EDragPivot::CenterCenter;
	OutOperation = Op;
}

bool UEZItemSlotWidget::NativeOnDrop(const FGeometry& InGeometry, const FDragDropEvent& InDragDropEvent, UDragDropOperation* InOperation)
{
	ApplyLook(false);
	if (InOperation && Owner.IsValid())
	{
		Owner->HandleDrop(this, InOperation->Tag);
		return true;
	}
	return false;
}

void UEZItemSlotWidget::NativeOnDragEnter(const FGeometry& InGeometry, const FDragDropEvent& InDragDropEvent, UDragDropOperation* InOperation)
{
	ApplyLook(true);
}

void UEZItemSlotWidget::NativeOnDragLeave(const FDragDropEvent& InDragDropEvent, UDragDropOperation* InOperation)
{
	ApplyLook(false);
}

void UEZItemSlotWidget::NativeOnMouseEnter(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	Super::NativeOnMouseEnter(InGeometry, InMouseEvent);
	ApplyLook(true);
	if (Owner.IsValid())
	{
		Owner->HoverSlot(this);
	}
}

void UEZItemSlotWidget::NativeOnMouseLeave(const FPointerEvent& InMouseEvent)
{
	Super::NativeOnMouseLeave(InMouseEvent);
	ApplyLook(false);
	if (Owner.IsValid())
	{
		Owner->HoverSlot(nullptr);
	}
}
