#include "UI/EZDialogueWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Characters/EZNpcCharacter.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "PlayerController/EZPlayerController.h"
#include "Styling/CoreStyle.h"
#include "UI/EZPayloadButton.h"

TSharedRef<SWidget> UEZDialogueWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;
		UBorder* Panel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Painel"));
		Panel->SetBrushColor(FLinearColor(0.01f, 0.012f, 0.025f, 0.93f));
		Panel->SetPadding(FMargin(28.f, 18.f));
		UCanvasPanelSlot* PSlot = Root->AddChildToCanvas(Panel);
		PSlot->SetAnchors(FAnchors(0.15f, 0.62f, 0.85f, 0.96f));
		PSlot->SetOffsets(FMargin(0.f));

		UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		Panel->SetContent(Column);
		NameText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Nome"));
		NameText->SetFont(FCoreStyle::GetDefaultFontStyle("Bold", 20));
		NameText->SetColorAndOpacity(FSlateColor(FLinearColor(1.f, 0.8f, 0.45f)));
		Column->AddChild(NameText);
		BodyText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Fala"));
		BodyText->SetFont(FCoreStyle::GetDefaultFontStyle("Regular", 16));
		BodyText->SetAutoWrapText(true);
		Column->AddChildToVerticalBox(BodyText)->SetPadding(FMargin(0.f, 8.f, 0.f, 12.f));
		Options = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Opcoes"));
		Column->AddChild(Options);
	}
	return Super::RebuildWidget();
}

void UEZDialogueWidget::SetNpc(AEZNpcCharacter* InNpc)
{
	Npc = InNpc;
	TakeWidget();   // garante a árvore montada
	if (!Npc)
	{
		return;
	}
	const FText Role = Npc->NpcRole.IsEmpty() ? FText::GetEmpty() : FText::Format(NSLOCTEXT("EZ", "RoleSep", "  ·  {0}"), Npc->NpcRole);
	NameText->SetText(FText::Format(NSLOCTEXT("EZ", "NpcTitle", "{0}{1}"), Npc->NpcName, Role));
	const FText Ola = Npc->PickGreeting();
	BodyText->SetText(Ola);
	Npc->SpeakLine(Ola);   // voz dublada + lip sync, se o NPC tiver (Etapa 2 dos NPCs MetaHuman)
	RebuildOptions();
}

void UEZDialogueWidget::RebuildOptions()
{
	Options->ClearChildren();
	auto Add = [this](FName Payload, const FText& Label)
	{
		UEZPayloadButton* Button = WidgetTree->ConstructWidget<UEZPayloadButton>(UEZPayloadButton::StaticClass());
		Button->Setup(Payload, Label, FLinearColor(0.35f, 0.45f, 0.6f), 14);
		Button->OnPayloadClicked.AddDynamic(this, &UEZDialogueWidget::HandleButton);
		Options->AddChildToVerticalBox(Button)->SetPadding(FMargin(0.f, 3.f));
	};
	for (int32 I = 0; I < Npc->Topics.Num(); ++I)
	{
		Add(FName(*FString::Printf(TEXT("tema_%d"), I)), Npc->Topics[I].Question);
	}
	for (int32 I = 0; I < Npc->Rumors.Num(); ++I)
	{
		Add(FName(*FString::Printf(TEXT("rumor_%d"), I)), NSLOCTEXT("EZ", "Rumor", "Ouviu algum rumor?"));
	}
	if (Npc->bMerchant)
	{
		Add(TEXT("loja"), NSLOCTEXT("EZ", "SeeWares", "Ver mercadorias"));
	}
	Add(TEXT("sair"), NSLOCTEXT("EZ", "Bye", "Até mais."));
}

void UEZDialogueWidget::HandleButton(FName Payload)
{
	const FString Id = Payload.ToString();
	if (!Npc || Id == TEXT("sair"))
	{
		if (AEZPlayerController* PC = Cast<AEZPlayerController>(GetOwningPlayer()))
		{
			PC->CloseDialogue();
		}
		return;
	}
	if (Id == TEXT("loja"))
	{
		if (AEZPlayerController* PC = Cast<AEZPlayerController>(GetOwningPlayer()))
		{
			PC->OpenShop(Npc);
		}
		return;
	}
	if (Id.StartsWith(TEXT("tema_")))
	{
		const int32 I = FCString::Atoi(*Id.RightChop(5));
		if (Npc->Topics.IsValidIndex(I))
		{
			BodyText->SetText(Npc->Topics[I].Answer);
			Npc->SpeakLine(Npc->Topics[I].Answer);
		}
	}
	else if (Id.StartsWith(TEXT("rumor_")))
	{
		const int32 I = FCString::Atoi(*Id.RightChop(6));
		if (Npc->Rumors.IsValidIndex(I))
		{
			BodyText->SetText(Npc->Rumors[I]);
			Npc->SpeakLine(Npc->Rumors[I]);
		}
	}
}

FText UEZDialogueWidget::GetCurrentText() const
{
	return BodyText ? BodyText->GetText() : FText::GetEmpty();
}
