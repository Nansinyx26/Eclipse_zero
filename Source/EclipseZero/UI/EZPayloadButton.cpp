#include "UI/EZPayloadButton.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/TextBlock.h"
#include "Styling/CoreStyle.h"

UEZPayloadButton::UEZPayloadButton()
{
	OnClicked.AddDynamic(this, &UEZPayloadButton::HandleClicked);
}

void UEZPayloadButton::Setup(FName InPayload, const FText& Label, const FLinearColor& Color, int32 FontSize, bool bFilled)
{
	Payload = InPayload;
	const FLinearColor C(Color.R, Color.G, Color.B, 1.f);
	auto Rounded = [](const FLinearColor& Fill, const FLinearColor& Line) { return FSlateRoundedBoxBrush(Fill, 10.f, Line, 1.5f); };
	FButtonStyle Style = GetStyle();
	Style.SetNormal(Rounded(bFilled ? C * 0.82f : FLinearColor(C.R, C.G, C.B, 0.10f), FLinearColor(C.R, C.G, C.B, bFilled ? 0.95f : 0.55f)));
	Style.SetHovered(Rounded(bFilled ? C : FLinearColor(C.R, C.G, C.B, 0.24f), C));
	Style.SetPressed(Rounded(FLinearColor(C.R * 0.55f, C.G * 0.55f, C.B * 0.55f, 1.f), C));
	Style.SetDisabled(Rounded(FLinearColor(0.08f, 0.09f, 0.11f, 0.6f), FLinearColor(0.3f, 0.32f, 0.36f, 0.35f)));
	Style.SetNormalPadding(FMargin(28.f, 12.f));
	Style.SetPressedPadding(FMargin(28.f, 13.f, 28.f, 11.f));
	SetStyle(Style);
	SetBackgroundColor(FLinearColor::White);

	UTextBlock* Text = NewObject<UTextBlock>(this);
	Text->SetText(Label.ToUpper());   // FText::ToUpper entende acentos (FString::ToUpper só ASCII: "REFúGIO")
	FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", FontSize);
	Font.LetterSpacing = 160;   // letter-spacing 0.16em do original
	Text->SetFont(Font);
	Text->SetColorAndOpacity(FSlateColor(bFilled ? FLinearColor::White : FMath::Lerp(C, FLinearColor::White, 0.35f)));
	Text->SetJustification(ETextJustify::Center);
	SetContent(Text);
}

void UEZPayloadButton::HandleClicked()
{
	OnPayloadClicked.Broadcast(Payload);
}
