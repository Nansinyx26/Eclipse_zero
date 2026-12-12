#include "UI/EZAbilityBarWidget.h"

#include "Abilities/EZAbilityComponent.h"
#include "Blueprint/WidgetTree.h"
#include "Combat/EZAttributeComponent.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/Texture2D.h"
#include "Styling/CoreStyle.h"
#include "WorldSystem/EZTravelSubsystem.h"

namespace
{
	constexpr int32 NumSlots = 5;   // 4 poderes + Retorno à Aurora
	const FLinearColor FrameReady(0.2f, 0.52f, 1.f);
	const FLinearColor FrameDim(0.06f, 0.13f, 0.28f);
	const TCHAR* ReturnIcon = TEXT("/Game/EclipseZero/UI/Poderes/T_Poder_RetornoAurora.T_Poder_RetornoAurora");

	UTextBlock* MakeText(UWidgetTree* Tree, int32 Size, const char* Weight)
	{
		UTextBlock* T = Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		T->SetFont(FCoreStyle::GetDefaultFontStyle(Weight, Size));
		T->SetJustification(ETextJustify::Center);
		T->SetShadowOffset(FVector2D(1.f, 1.f));
		T->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.85f));
		return T;
	}

	UOverlaySlot* AddTo(UOverlay* O, UWidget* W, EHorizontalAlignment H, EVerticalAlignment V, const FMargin& Pad = FMargin(0.f))
	{
		UOverlaySlot* S = O->AddChildToOverlay(W);
		S->SetHorizontalAlignment(H);
		S->SetVerticalAlignment(V);
		S->SetPadding(Pad);
		return S;
	}
}

int32 UEZAbilityBarWidget::GetIconCount() const
{
	int32 N = 0;
	for (const FSlotUI& S : Slots)
	{
		N += S.bIcon ? 1 : 0;
	}
	return N;
}

TSharedRef<SWidget> UEZAbilityBarWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;
		UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		UCanvasPanelSlot* RS = Root->AddChildToCanvas(Row);
		RS->SetAnchors(FAnchors(0.5f, 1.f));
		RS->SetAlignment(FVector2D(0.5f, 1.f));
		RS->SetPosition(FVector2D(0.f, -24.f));
		RS->SetAutoSize(true);
		Slots.Reset();
		for (int32 I = 0; I < NumSlots; ++I)
		{
			FSlotUI S;
			USizeBox* Box = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
			Box->SetWidthOverride(112.f);
			Box->SetHeightOverride(120.f);
			UHorizontalBoxSlot* HS = Row->AddChildToHorizontalBox(Box);
			HS->SetPadding(FMargin(I == NumSlots - 1 ? 20.f : 5.f, 0.f, 5.f, 0.f));   // o Retorno fica separado
			S.Frame = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
			S.Frame->SetPadding(FMargin(2.f));
			Box->SetContent(S.Frame);
			UOverlay* Stack = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass());
			S.Frame->SetContent(Stack);

			// fundo escuro (aparece se o ícone faltar) e o ícone por cima, ocupando o quadrinho
			UBorder* Back = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
			Back->SetBrushColor(FLinearColor(0.012f, 0.02f, 0.05f, 0.92f));
			AddTo(Stack, Back, HAlign_Fill, VAlign_Fill);
			S.Icon = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass());
			S.Icon->SetVisibility(ESlateVisibility::Collapsed);
			AddTo(Stack, S.Icon, HAlign_Fill, VAlign_Fill);
			S.Shade = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
			S.Shade->SetBrushColor(FLinearColor::Transparent);
			AddTo(Stack, S.Shade, HAlign_Fill, VAlign_Fill);

			// faixa de baixo: sigla e nome (como na referência)
			UBorder* Band = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
			Band->SetBrushColor(FLinearColor(0.f, 0.01f, 0.04f, 0.6f));
			Band->SetPadding(FMargin(2.f, 1.f, 2.f, 3.f));
			AddTo(Stack, Band, HAlign_Fill, VAlign_Bottom);
			UVerticalBox* Col = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
			Band->SetContent(Col);
			S.Emblem = MakeText(WidgetTree, 15, "Bold");
			Col->AddChildToVerticalBox(S.Emblem)->SetHorizontalAlignment(HAlign_Center);
			S.Name = MakeText(WidgetTree, 8, "Bold");
			Col->AddChildToVerticalBox(S.Name)->SetHorizontalAlignment(HAlign_Center);

			// tecla (canto de cima à esquerda) e custo (canto de cima à direita)
			S.Key = MakeText(WidgetTree, 11, "Bold");
			AddTo(Stack, S.Key, HAlign_Left, VAlign_Top, FMargin(5.f, 2.f, 0.f, 0.f));
			S.Cost = MakeText(WidgetTree, 8, "Bold");
			AddTo(Stack, S.Cost, HAlign_Right, VAlign_Top, FMargin(0.f, 4.f, 5.f, 0.f));

			// segundos de recarga / % da canalização no meio
			S.Center = MakeText(WidgetTree, 22, "Bold");
			AddTo(Stack, S.Center, HAlign_Center, VAlign_Center, FMargin(0.f, 0.f, 0.f, 22.f));
			Slots.Add(S);
		}
	}
	return Super::RebuildWidget();
}

void UEZAbilityBarWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Accum += InDeltaTime;
	if (Accum < 0.1f || Slots.Num() < NumSlots)
	{
		return;
	}
	Accum = 0.f;
	APawn* Pawn = GetOwningPlayerPawn();
	const UEZAbilityComponent* Ab = Pawn ? Pawn->FindComponentByClass<UEZAbilityComponent>() : nullptr;
	const UEZAttributeComponent* Attr = Pawn ? Pawn->FindComponentByClass<UEZAttributeComponent>() : nullptr;
	const UEZTravelSubsystem* Travel = GetWorld() ? GetWorld()->GetSubsystem<UEZTravelSubsystem>() : nullptr;
	SetVisibility(Ab ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	if (!Ab || !Attr)
	{
		return;
	}
	States.SetNum(NumSlots);
	for (int32 I = 0; I < NumSlots; ++I)
	{
		FSlotUI& S = Slots[I];
		const bool bReturn = I == NumSlots - 1;
		FText Key, Emblem, Name;
		float Cost, Left;
		bool bLocked = false;
		TSoftObjectPtr<UTexture2D> IconRef;
		if (bReturn)
		{
			Key = FText::FromString(TEXT("T"));
			Emblem = NSLOCTEXT("EZ", "EmAurora", "AU");
			Name = NSLOCTEXT("EZ", "NmAurora", "Retorno à Aurora");
			Cost = Travel ? Travel->ReturnEnergyCost : 25.f;
			Left = Travel ? Travel->GetReturnCooldownRemaining() : 0.f;
			IconRef = TSoftObjectPtr<UTexture2D>(FSoftObjectPath(ReturnIcon));
		}
		else
		{
			const FEZAbilityDef A = Ab->GetAbility(I);
			Key = A.KeyLabel;
			Emblem = A.Emblem;
			Name = A.DisplayName;
			Cost = A.EnergyCost;
			Left = Ab->GetCooldownRemaining(I);
			bLocked = !Ab->IsUnlocked(I);
			IconRef = A.Icon;
		}
		if (!S.bIcon && !IconRef.IsNull())
		{
			if (UTexture2D* Tex = IconRef.LoadSynchronous())
			{
				S.Icon->SetBrushFromTexture(Tex, false);
				S.Icon->SetVisibility(ESlateVisibility::HitTestInvisible);
				S.bIcon = true;
			}
		}
		const bool bChannel = bReturn && Travel && Travel->GetReturnChannelFraction() >= 0.f;
		const bool bNoEnergy = Attr->Energy < Cost;
		FString State;
		FText Center;
		FLinearColor Frame = FrameReady, Shade = FLinearColor::Transparent, IconTint = FLinearColor::White;
		FLinearColor CostCol(0.75f, 0.88f, 1.f);
		if (bLocked)
		{
			State = TEXT("bloqueado");
			Center = NSLOCTEXT("EZ", "AbInfoLocked", "BLOQ.");
			Frame = FLinearColor(0.14f, 0.14f, 0.16f);
			Shade = FLinearColor(0.02f, 0.02f, 0.025f, 0.72f);
			IconTint = FLinearColor(0.35f, 0.35f, 0.38f);
		}
		else if (bChannel)
		{
			State = TEXT("canalizando");
			Center = FText::Format(NSLOCTEXT("EZ", "AbInfoCh", "{0}%"), FMath::RoundToInt(100.f * Travel->GetReturnChannelFraction()));
			Frame = FLinearColor(0.6f, 0.9f, 1.f);
			Shade = FLinearColor(0.f, 0.02f, 0.06f, 0.35f);
		}
		else if (Left > 0.f)
		{
			State = FString::Printf(TEXT("recarga %d"), FMath::CeilToInt(Left));
			FNumberFormattingOptions O;
			O.MinimumFractionalDigits = O.MaximumFractionalDigits = Left < 10.f ? 1 : 0;
			Center = FText::AsNumber(Left, &O);
			Frame = FrameDim;
			Shade = FLinearColor(0.f, 0.005f, 0.02f, 0.66f);
			IconTint = FLinearColor(0.6f, 0.6f, 0.65f);
		}
		else if (bNoEnergy)
		{
			State = TEXT("sem energia");
			Frame = FLinearColor(0.1f, 0.18f, 0.36f);
			Shade = FLinearColor(0.f, 0.03f, 0.12f, 0.5f);
			IconTint = FLinearColor(0.55f, 0.6f, 0.75f);
			CostCol = FLinearColor(1.f, 0.38f, 0.35f);
		}
		else
		{
			State = TEXT("pronto");
		}
		States[I] = State;
		S.Key->SetText(Key);
		S.Key->SetColorAndOpacity(FSlateColor(FLinearColor(0.92f, 0.96f, 1.f)));
		S.Cost->SetText(FText::Format(NSLOCTEXT("EZ", "AbCost", "{0} EN"), FMath::RoundToInt(Cost)));
		S.Cost->SetColorAndOpacity(FSlateColor(CostCol));
		S.Center->SetText(Center);
		S.Center->SetVisibility(Center.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
		S.Emblem->SetText(Emblem);
		S.Emblem->SetColorAndOpacity(FSlateColor(bLocked ? FLinearColor(0.5f, 0.5f, 0.55f) : FLinearColor::White));
		S.Name->SetText(Name);
		S.Name->SetColorAndOpacity(FSlateColor(bLocked ? FLinearColor(0.45f, 0.45f, 0.5f) : FLinearColor(0.82f, 0.9f, 1.f)));
		S.Icon->SetColorAndOpacity(IconTint);
		S.Shade->SetBrushColor(Shade);
		S.Frame->SetBrushColor(FLinearColor(Frame.R, Frame.G, Frame.B, 0.95f));
	}
}
