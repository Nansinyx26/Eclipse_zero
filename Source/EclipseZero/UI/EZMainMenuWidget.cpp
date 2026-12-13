#include "UI/EZMainMenuWidget.h"
#include "UI/EZMetaHumanCreatorWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Characters/EZHeroDefinition.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/Border.h"
#include "Components/Image.h"
#include "Components/ScaleBox.h"
#include "Engine/Texture2D.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "EclipseZero.h"
#include "GameFramework/GameUserSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "SaveSystem/EZSaveGame.h"
#include "SaveSystem/EZSaveSubsystem.h"
#include "Styling/CoreStyle.h"
#include "UI/EZPayloadButton.h"
#include "WorldExpansion/EZWorldExpansionSettings.h"

// mapa clássico de 2 km; o mapa que o jogo abre de fato vem de UEZWorldExpansionSettings::GetGameMapPackage (Fase 1)
const TCHAR* UEZMainMenuWidget::GameMapPath = TEXT("/Game/EclipseZero/Maps/L_Eclipse_Mundo");

namespace
{
	const TCHAR* HeroFolders[] = { TEXT("Kael"), TEXT("Lyra"), TEXT("Drakos"), TEXT("Sera"), TEXT("Orion") };

	UTextBlock* MakeLabel(UWidgetTree* Tree, const FText& Text, int32 Size, const FLinearColor& Color)
	{
		UTextBlock* Label = Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		Label->SetText(Text);
		Label->SetFont(FCoreStyle::GetDefaultFontStyle("Bold", Size));
		Label->SetColorAndOpacity(FSlateColor(Color));
		Label->SetJustification(ETextJustify::Center);
		return Label;
	}
}

UEZPayloadButton* UEZMainMenuWidget::AddButton(UPanelWidget* Parent, FName Payload, const FText& Label, const FLinearColor& Color, int32 FontSize, bool bFilled)
{
	UEZPayloadButton* Button = WidgetTree->ConstructWidget<UEZPayloadButton>(UEZPayloadButton::StaticClass());
	Button->Setup(Payload, Label, Color, FontSize, bFilled);
	Button->OnPayloadClicked.AddDynamic(this, &UEZMainMenuWidget::HandleButton);
	UPanelSlot* PSlot = Parent->AddChild(Button);
	if (UVerticalBoxSlot* VSlot = Cast<UVerticalBoxSlot>(PSlot))
	{
		VSlot->SetPadding(FMargin(0.f, 6.f));
	}
	else if (UHorizontalBoxSlot* HSlot = Cast<UHorizontalBoxSlot>(PSlot))
	{
		HSlot->SetPadding(FMargin(6.f, 0.f));
	}
	return Button;
}

TSharedRef<SWidget> UEZMainMenuWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		// Identidade do original (index.html): fundo #05080e, arte de capa (assets/images/capa.jpg), carmesim
		// #ff3d5a no botão principal, ciano #5fe1ff nos secundários, dourado #ffcf6a nos destaques.
		const FLinearColor Fundo = FLinearColor::FromSRGBColor(FColor(5, 8, 14));
		const FLinearColor Rubro = FLinearColor::FromSRGBColor(FColor(255, 61, 90));
		const FLinearColor Ciano = FLinearColor::FromSRGBColor(FColor(95, 225, 255));
		const FLinearColor Ouro = FLinearColor::FromSRGBColor(FColor(255, 207, 106));
		const FLinearColor Suave = FLinearColor::FromSRGBColor(FColor(159, 176, 196));

		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;
		auto Fill = [Root](UWidget* W, const FAnchors& A)
		{
			UCanvasPanelSlot* S = Root->AddChildToCanvas(W);
			S->SetAnchors(A);
			S->SetOffsets(FMargin(0.f));
			return S;
		};

		UBorder* Background = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Fundo"));
		Background->SetBrushColor(Fundo);
		Fill(Background, FAnchors(0.f, 0.f, 1.f, 1.f));

		// Arte de capa à esquerda, preenchendo a altura (corta as sobras, mantém o logo da arte)
		if (UTexture2D* Capa = LoadObject<UTexture2D>(nullptr, TEXT("/Game/EclipseZero/UI/Menu/T_Capa.T_Capa")))
		{
			UScaleBox* Box = WidgetTree->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(), TEXT("CapaCaixa"));
			Box->SetStretch(EStretch::ScaleToFill);
			UImage* Art = WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Capa"));
			Art->SetBrushFromTexture(Capa, true);
			Box->AddChild(Art);
			Fill(Box, FAnchors(0.f, 0.f, 0.62f, 1.f));
		}
		// Transição da arte para o painel (degradê em faixas, como o radial-gradient do original)
		const int32 Faixas = 14;
		for (int32 F = 0; F < Faixas; ++F)
		{
			UBorder* Band = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
			const float T = (F + 1.f) / Faixas;
			Band->SetBrushColor(FLinearColor(Fundo.R, Fundo.G, Fundo.B, T * T));
			Fill(Band, FAnchors(0.40f + 0.016f * F, 0.f, 0.40f + 0.016f * (F + 1), 1.f));
		}
		UBorder* Panel = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Painel"));
		Panel->SetBrushColor(Fundo);
		Fill(Panel, FAnchors(0.624f, 0.f, 1.f, 1.f));

		UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Coluna"));
		UCanvasPanelSlot* ColSlot = Root->AddChildToCanvas(Column);
		ColSlot->SetAnchors(FAnchors(0.79f, 0.5f));
		ColSlot->SetAlignment(FVector2D(0.5f, 0.5f));
		ColSlot->SetAutoSize(true);

		// Selo (pílula com contorno carmesim)
		UBorder* Selo = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Selo"));
		Selo->SetBrush(FSlateRoundedBoxBrush(FLinearColor(Rubro.R, Rubro.G, Rubro.B, 0.08f), 999.f, FLinearColor(Rubro.R, Rubro.G, Rubro.B, 0.5f), 1.f));
		Selo->SetPadding(FMargin(14.f, 5.f));
		UTextBlock* SeloTexto = MakeLabel(WidgetTree, NSLOCTEXT("EZ", "Seal", "ACTION RPG  ·  MUNDO ABERTO"), 11, FMath::Lerp(Rubro, FLinearColor::White, 0.55f));
		FSlateFontInfo SeloFonte = SeloTexto->GetFont();
		SeloFonte.LetterSpacing = 200;
		SeloTexto->SetFont(SeloFonte);
		Selo->SetContent(SeloTexto);
		Column->AddChildToVerticalBox(Selo)->SetHorizontalAlignment(HAlign_Center);

		UTextBlock* Title = MakeLabel(WidgetTree, NSLOCTEXT("EZ", "Title", "ECLIPSE ZERO"), 58, FLinearColor(0.92f, 0.95f, 1.f));
		FSlateFontInfo TitleFont = Title->GetFont();
		TitleFont.LetterSpacing = 180;
		Title->SetFont(TitleFont);
		Title->SetShadowOffset(FVector2D(0.f, 3.f));
		Title->SetShadowColorAndOpacity(FLinearColor(Ciano.R, Ciano.G, Ciano.B, 0.45f));
		Column->AddChildToVerticalBox(Title)->SetPadding(FMargin(0.f, 14.f, 0.f, 0.f));
		// Frase da arte de capa do original
		UTextBlock* Lema = MakeLabel(WidgetTree, NSLOCTEXT("EZ", "Tagline", "UM NOVO AMANHECER SURGE NAS SOMBRAS"), 13, Ouro);
		FSlateFontInfo LemaFont = Lema->GetFont();
		LemaFont.LetterSpacing = 300;
		Lema->SetFont(LemaFont);
		Column->AddChildToVerticalBox(Lema)->SetPadding(FMargin(0.f, 2.f, 0.f, 8.f));
		// Epígrafe do README do original
		Column->AddChildToVerticalBox(MakeLabel(WidgetTree, NSLOCTEXT("EZ", "Epigraph",
			"“Quando o último céu artificial se apagar, os mortos se lembrarão de como viver…\ne os vivos desejarão nunca ter nascido.”"),
			12, Suave))->SetPadding(FMargin(0.f, 6.f, 0.f, 30.f));

		UVerticalBox* Main = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Principal"));
		MainBox = Main;
		Column->AddChild(Main);
		AddButton(Main, TEXT("novo"), NSLOCTEXT("EZ", "New", "NOVO JOGO"), Rubro, 22, true);
		UEZPayloadButton* Continue = AddButton(Main, TEXT("continuar"), NSLOCTEXT("EZ", "Continue", "CONTINUAR"), Ciano);
		const UEZSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEZSaveSubsystem>() : nullptr;
		Continue->SetIsEnabled(Saves && Saves->HasSave(0));
		AddButton(Main, TEXT("metahuman"), NSLOCTEXT("EZ", "MetaHumanBtn", "PERSONAGEM METAHUMAN"), Ouro);
		AddButton(Main, TEXT("graficos"), NSLOCTEXT("EZ", "GraphicsBtn", "GRÁFICOS"), Ciano);
		AddButton(Main, TEXT("sair"), NSLOCTEXT("EZ", "Quit", "SAIR"), Suave);

		UVerticalBox* Heroes = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Herois"));
		HeroBox = Heroes;
		Heroes->SetVisibility(ESlateVisibility::Collapsed);
		Column->AddChild(Heroes);
		Heroes->AddChild(MakeLabel(WidgetTree, NSLOCTEXT("EZ", "Choose", "ESCOLHA O HERÓI"), 20, Ouro));
		UVerticalBox* Row = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Elenco"));
		Heroes->AddChildToVerticalBox(Row)->SetPadding(FMargin(0.f, 10.f));
		for (const TCHAR* Folder : HeroFolders)
		{
			const FString Path = FString::Printf(TEXT("/Game/EclipseZero/Data/Heroes/DA_Hero_%s.DA_Hero_%s"), Folder, Folder);
			const UEZHeroDefinition* Def = LoadObject<UEZHeroDefinition>(nullptr, *Path);
			if (!Def)
			{
				continue;
			}
			const bool bUnlocked = Def->UnlockType == TEXT("always");
			const FText Label = bUnlocked
				? FText::Format(NSLOCTEXT("EZ", "HeroBtnLine", "{0}  ·  {1}"), Def->DisplayName, Def->Title)
				: FText::Format(NSLOCTEXT("EZ", "HeroLockedLine", "{0}  ·  BLOQUEADO (CAPÍTULO {1})"), Def->DisplayName, Def->UnlockValue);
			UEZPayloadButton* Button = AddButton(Row, FName(*(TEXT("heroi_") + Def->HeroId.ToString())), Label, Def->ThemeColor, 15);
			Button->SetIsEnabled(bUnlocked);
		}
		AddButton(Heroes, TEXT("voltar"), NSLOCTEXT("EZ", "Back", "VOLTAR"), Suave, 15);

		InfoText = MakeLabel(WidgetTree, FText::GetEmpty(), 14, FLinearColor(1.f, 0.7f, 0.4f));
		Column->AddChild(InfoText);
	}
	return Super::RebuildWidget();
}

void UEZMainMenuWidget::NativeConstruct()
{
	Super::NativeConstruct();
	FString AutoHero;
	if (FParse::Param(FCommandLine::Get(), TEXT("EZContinue")))
	{
		UE_LOG(LogEclipseZero, Log, TEXT("EZ_AUTOTESTE menu: continuar"));
		HandleButton(TEXT("continuar"));
	}
	else if (FParse::Value(FCommandLine::Get(), TEXT("EZHero="), AutoHero))
	{
		UE_LOG(LogEclipseZero, Log, TEXT("EZ_AUTOTESTE menu: novo jogo com %s"), *AutoHero);
		HandleButton(FName(*(TEXT("heroi_") + AutoHero)));
	}
}

void UEZMainMenuWidget::HandleButton(FName Payload)
{
	const FString Id = Payload.ToString();
	UEZSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEZSaveSubsystem>() : nullptr;
	if (Id == TEXT("novo") || Id == TEXT("voltar"))
	{
		const bool bHeroes = Id == TEXT("novo");
		MainBox->SetVisibility(bHeroes ? ESlateVisibility::Collapsed : ESlateVisibility::Visible);
		HeroBox->SetVisibility(bHeroes ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
	}
	else if (Id == TEXT("continuar"))
	{
		const UEZSaveGame* Save = Saves ? Saves->ReadSlot(0) : nullptr;
		if (Save)
		{
			StartGame(Save->HeroId.IsNone() ? FName(TEXT("kael")) : Save->HeroId, 0);
		}
		else if (InfoText)
		{
			InfoText->SetText(NSLOCTEXT("EZ", "NoSaveMenu", "Nenhum salvamento encontrado."));
		}
	}
	else if (Id == TEXT("metahuman"))
	{
		// Criador com MetaHuman (personalização em runtime dos personagens montados no editor)
		if (!UEZMetaHumanCreatorWidget::Open(GetOwningPlayer(), this) && InfoText)
		{
			InfoText->SetText(NSLOCTEXT("EZ", "NoMetaHuman", "Catálogo MetaHuman ausente (Tools/MetaHuman/mh_catalogo.py)."));
		}
	}
	else if (Id == TEXT("graficos"))
	{
		// Perfis gráficos (Config/DefaultScalability.ini, Docs/sistemas/GRAFICOS_UNREAL.md): alterna e aplica na hora
		if (UGameUserSettings* Settings = UGameUserSettings::GetGameUserSettings())
		{
#if PLATFORM_ANDROID || PLATFORM_IOS
			static const TCHAR* Names[] = { TEXT("MOBILE LOW"), TEXT("MOBILE MEDIUM"), TEXT("MOBILE HIGH") };
			const int32 Count = 3;
#else
			static const TCHAR* Names[] = { TEXT("LOW"), TEXT("MEDIUM"), TEXT("HIGH"), TEXT("EPIC"), TEXT("ULTRA") };
			const int32 Count = 5;
#endif
			const int32 Current = Settings->GetOverallScalabilityLevel();
			const int32 Next = (Current < 0 ? 0 : Current + 1) % Count;
			Settings->SetOverallScalabilityLevel(Next);
			Settings->ApplySettings(false);
			Settings->SaveSettings();
			UE_LOG(LogEclipseZero, Log, TEXT("Gráficos: %s"), Names[Next]);
			if (InfoText)
			{
				InfoText->SetText(FText::Format(NSLOCTEXT("EZ", "GraphicsNow", "Gráficos: {0}"), FText::FromString(Names[Next])));
			}
		}
	}
	else if (Id == TEXT("sair"))
	{
		UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false);
	}
	else if (Id.StartsWith(TEXT("heroi_")))
	{
		StartGame(FName(*Id.RightChop(6)), -1);
	}
}

void UEZMainMenuWidget::StartGame(FName HeroId, int32 LoadSlot)
{
	if (UEZSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEZSaveSubsystem>() : nullptr)
	{
		Saves->PendingLoadSlot = LoadSlot;
	}
	UE_LOG(LogEclipseZero, Log, TEXT("Menu: entrando no mundo com %s%s."), *HeroId.ToString(), LoadSlot >= 0 ? TEXT(" (continuar)") : TEXT(""));
	// expansão do mundo (Fase 1): mapa expandido (~30 km) com bEnableWorldExpansion, senão o clássico de 2 km
	UGameplayStatics::OpenLevel(this, FName(*UEZWorldExpansionSettings::GetGameMapPackage()), true,
		FString::Printf(TEXT("Hero=%s"), *HeroId.ToString()));
}
