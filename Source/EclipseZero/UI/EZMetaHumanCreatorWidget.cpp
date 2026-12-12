#include "UI/EZMetaHumanCreatorWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/EditableTextBox.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "MetaHuman/EZMetaHumanSave.h"
#include "MetaHuman/EZMetaHumanStudio.h"
#include "Styling/CoreStyle.h"
#include "UI/EZPayloadButton.h"

namespace
{
	struct FCategoria
	{
		const TCHAR* Nome;
		TArray<FString> Campos;
	};

	// As classes do original (PERS_CLASSES): o herói-base de cada uma vem com o DA_Criacao.
	const TCHAR* ClassIds[] = { TEXT("guerreiro"), TEXT("mago"), TEXT("assassino"), TEXT("patrulheiro"), TEXT("guardiao") };
	const TCHAR* ClassNames[] = { TEXT("Guerreiro"), TEXT("Mago"), TEXT("Assassino"), TEXT("Patrulheiro"), TEXT("Guardião Arcano") };

	TArray<FCategoria> Categorias()
	{
		TArray<FString> Rosto;
		if (const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get())
		{
			for (const FEZMHFeature& F : Cat->Features)
			{
				Rosto.Add(TEXT("f:") + F.Id.ToString());
			}
		}
		return {
			{ TEXT("CORPO"), { TEXT("base"), TEXT("altura"), TEXT("porte") } },
			{ TEXT("ROSTO"), Rosto },
			{ TEXT("OLHOS"), { TEXT("olhos") } },
			{ TEXT("PELE"), { TEXT("pele") } },
			{ TEXT("CABELO"), { TEXT("cabelo"), TEXT("corCabelo") } },
			{ TEXT("SOBRANCELHAS"), { TEXT("sobrancelhas") } },
			{ TEXT("BARBA"), { TEXT("barba"), TEXT("bigode"), TEXT("corBarba") } },
			{ TEXT("ROUPA"), { TEXT("roupa"), TEXT("detalhe") } },
			{ TEXT("CLASSE"), { TEXT("classe") } },
		};
	}

	int32 Wrap(int32 V, int32 N) { return N <= 0 ? 0 : (V % N + N) % N; }

	UTextBlock* Label(UWidgetTree* Tree, const FText& Text, int32 Size, const FLinearColor& Color, bool bBold = false)
	{
		UTextBlock* T = Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		T->SetText(Text);
		T->SetFont(FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size));
		T->SetColorAndOpacity(FSlateColor(Color));
		return T;
	}
}

UEZMetaHumanCreatorWidget* UEZMetaHumanCreatorWidget::Open(APlayerController* PC, UUserWidget* Menu)
{
	if (!PC || !UEZMetaHumanCatalog::Get())
	{
		return nullptr;
	}
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AEZMetaHumanStudio* Studio = PC->GetWorld()->SpawnActor<AEZMetaHumanStudio>(FVector(0.f, 0.f, -30000.f), FRotator::ZeroRotator, Params);
	UEZMetaHumanCreatorWidget* W = CreateWidget<UEZMetaHumanCreatorWidget>(PC, UEZMetaHumanCreatorWidget::StaticClass());
	if (!Studio || !W)
	{
		return nullptr;
	}
	W->Studio = Studio;
	W->MenuWidget = Menu;
	W->PreviousViewTarget = PC->GetViewTarget();
	if (!UEZMetaHumanSave::LoadProfile(W->Profile))
	{
		W->Profile.ClassId = TEXT("guerreiro");
	}
	if (Menu)
	{
		Menu->SetVisibility(ESlateVisibility::Collapsed);
	}
	W->AddToViewport(10);
	PC->SetViewTargetWithBlend(Studio, 0.35f);
	PC->bShowMouseCursor = true;
	Studio->ShowLook(W->Profile.Look);
	W->Refresh();
	return W;
}

TSharedRef<SWidget> UEZMetaHumanCreatorWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		Root->SetVisibility(ESlateVisibility::Visible);   // o fundo recebe o arrastar (girar) e a roda (aproximar)
		WidgetTree->RootWidget = Root;
		auto Panel = [&](const FAnchors& Anchors, const FVector2D& Align, const FVector2D& Pos) -> UVerticalBox*
		{
			UBorder* B = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
			B->SetBrushColor(FLinearColor(0.01f, 0.012f, 0.025f, 0.86f));
			B->SetPadding(FMargin(16.f));
			UCanvasPanelSlot* S = Root->AddChildToCanvas(B);
			S->SetAnchors(Anchors);
			S->SetAlignment(Align);
			S->SetPosition(Pos);
			S->SetAutoSize(true);
			UVerticalBox* V = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
			B->SetContent(V);
			return V;
		};
		// Esquerda: categorias e controles
		UVerticalBox* Left = Panel(FAnchors(0.f, 0.f), FVector2D(0.f, 0.f), FVector2D(24.f, 24.f));
		Left->AddChild(Label(WidgetTree, NSLOCTEXT("EZ", "MHTitle", "CRIAR PERSONAGEM · METAHUMAN"), 20, FLinearColor(1.f, 0.8f, 0.45f), true));
		UHorizontalBox* Cols = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		Left->AddChildToVerticalBox(Cols)->SetPadding(FMargin(0.f, 10.f, 0.f, 0.f));
		Categories = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		Cols->AddChildToHorizontalBox(Categories)->SetPadding(FMargin(0.f, 0.f, 12.f, 0.f));
		Rows = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		Cols->AddChild(Rows);
		// Direita: nome, resumo, salvar
		UVerticalBox* Right = Panel(FAnchors(1.f, 0.f), FVector2D(1.f, 0.f), FVector2D(-24.f, 24.f));
		Right->AddChild(Label(WidgetTree, NSLOCTEXT("EZ", "MHName", "NOME"), 14, FLinearColor::White, true));
		NameBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
		NameBox->SetHintText(NSLOCTEXT("EZ", "MHNameHint", "2 a 16 letras"));
		NameBox->OnTextChanged.AddDynamic(this, &UEZMetaHumanCreatorWidget::OnNameChanged);
		Right->AddChildToVerticalBox(NameBox)->SetPadding(FMargin(0.f, 4.f, 0.f, 10.f));
		Info = Label(WidgetTree, FText::GetEmpty(), 13, FLinearColor(0.82f, 0.86f, 0.95f));
		Right->AddChild(Info);
		auto Btn = [&](UPanelWidget* Parent, const TCHAR* Payload, const FText& Text, const FLinearColor& Color, int32 Size = 14)
		{
			UEZPayloadButton* B = WidgetTree->ConstructWidget<UEZPayloadButton>(UEZPayloadButton::StaticClass());
			B->Setup(Payload, Text, Color, Size);
			B->OnPayloadClicked.AddDynamic(this, &UEZMetaHumanCreatorWidget::HandleButton);
			Parent->AddChild(B);
			return B;
		};
		Btn(Right, TEXT("aleatorio"), NSLOCTEXT("EZ", "MHRandom", "ALEATÓRIO"), FLinearColor(0.35f, 0.3f, 0.6f));
		Btn(Right, TEXT("salvar"), NSLOCTEXT("EZ", "MHSave", "SALVAR PERSONAGEM"), FLinearColor(0.2f, 0.55f, 0.3f));
		Btn(Right, TEXT("voltar"), NSLOCTEXT("EZ", "MHBack", "VOLTAR"), FLinearColor(0.35f, 0.35f, 0.4f));
		Status = Label(WidgetTree, FText::GetEmpty(), 13, FLinearColor(1.f, 0.75f, 0.4f));
		Right->AddChildToVerticalBox(Status)->SetPadding(FMargin(0.f, 8.f, 0.f, 0.f));
		// Embaixo: girar, enquadrar, pose
		UVerticalBox* Bottom = Panel(FAnchors(0.5f, 1.f), FVector2D(0.5f, 1.f), FVector2D(0.f, -20.f));
		UHorizontalBox* Bar = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		Bottom->AddChild(Bar);
		Btn(Bar, TEXT("girar_menos"), NSLOCTEXT("EZ", "MHRotL", "◀ GIRAR"), FLinearColor(0.3f, 0.3f, 0.35f));
		Btn(Bar, TEXT("girar_mais"), NSLOCTEXT("EZ", "MHRotR", "GIRAR ▶"), FLinearColor(0.3f, 0.3f, 0.35f));
		Btn(Bar, TEXT("zoom_0"), NSLOCTEXT("EZ", "MHZBody", "CORPO"), FLinearColor(0.2f, 0.4f, 0.7f));
		Btn(Bar, TEXT("zoom_1"), NSLOCTEXT("EZ", "MHZBust", "BUSTO"), FLinearColor(0.2f, 0.4f, 0.7f));
		Btn(Bar, TEXT("zoom_2"), NSLOCTEXT("EZ", "MHZFace", "ROSTO"), FLinearColor(0.2f, 0.4f, 0.7f));
		Btn(Bar, TEXT("pose"), NSLOCTEXT("EZ", "MHPose", "POSE"), FLinearColor(0.55f, 0.4f, 0.2f));
	}
	return Super::RebuildWidget();
}

FText UEZMetaHumanCreatorWidget::FieldLabel(const FString& Field) const
{
	if (Field.StartsWith(TEXT("f:")))
	{
		if (const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get())
		{
			for (const FEZMHFeature& F : Cat->Features)
			{
				if (F.Id.ToString() == Field.RightChop(2))
				{
					return F.Name;
				}
			}
		}
	}
	static const TMap<FString, FString> Names = { { TEXT("base"), TEXT("Corpo") }, { TEXT("altura"), TEXT("Altura") }, { TEXT("porte"), TEXT("Porte") },
		{ TEXT("olhos"), TEXT("Cor dos olhos") }, { TEXT("pele"), TEXT("Tom de pele") }, { TEXT("cabelo"), TEXT("Penteado") },
		{ TEXT("corCabelo"), TEXT("Cor do cabelo") }, { TEXT("sobrancelhas"), TEXT("Sobrancelhas") }, { TEXT("barba"), TEXT("Barba") },
		{ TEXT("bigode"), TEXT("Bigode") }, { TEXT("corBarba"), TEXT("Cor da barba") }, { TEXT("roupa"), TEXT("Cor da roupa") },
		{ TEXT("detalhe"), TEXT("Cor dos detalhes") }, { TEXT("classe"), TEXT("Classe") } };
	const FString* N = Names.Find(Field);
	return FText::FromString(N ? *N : Field);
}

FText UEZMetaHumanCreatorWidget::FieldValue(const FString& Field) const
{
	const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get();
	const FEZMetaHumanLook& L = Profile.Look;
	auto Num = [](float V) { return FText::FromString(FString::Printf(TEXT("%+.2f"), V)); };
	auto Groom = [](const TArray<FEZMHGroom>& A, int32 I) { return A.IsValidIndex(I) ? A[I].Name : FText::FromString(TEXT("—")); };
	auto Color = [](const TArray<FEZMHColor>& A, int32 I) { return A.IsValidIndex(I) ? A[I].Name : FText::FromString(TEXT("—")); };
	if (!Cat)
	{
		return FText::GetEmpty();
	}
	if (Field == TEXT("base")) return Cat->Bases.IsValidIndex(L.Base) ? Cat->Bases[L.Base].Name : FText::GetEmpty();
	if (Field == TEXT("altura")) return Num(L.Height);
	if (Field == TEXT("porte")) return Num(L.Build);
	if (Field.StartsWith(TEXT("f:"))) return Num(L.Face.FindRef(FName(*Field.RightChop(2))));
	if (Field == TEXT("olhos")) return Color(Cat->EyeColors, L.EyeColor);
	if (Field == TEXT("pele")) return Color(Cat->SkinTones, L.SkinTone);
	if (Field == TEXT("cabelo")) return Groom(Cat->Hairs, L.Hair);
	if (Field == TEXT("corCabelo")) return Color(Cat->HairColors, L.HairColor);
	if (Field == TEXT("sobrancelhas")) return Groom(Cat->Eyebrows, L.Eyebrows);
	if (Field == TEXT("barba")) return Groom(Cat->Beards, L.Beard);
	if (Field == TEXT("bigode")) return Groom(Cat->Mustaches, L.Mustache);
	if (Field == TEXT("corBarba")) return L.BeardColor < 0 ? NSLOCTEXT("EZ", "MHAsHair", "Como o cabelo") : Color(Cat->HairColors, L.BeardColor);
	if (Field == TEXT("roupa")) return Color(Cat->ClothColors, L.ClothColor);
	if (Field == TEXT("detalhe")) return Color(Cat->ClothColors, L.ClothDetail);
	if (Field == TEXT("classe"))
	{
		for (int32 I = 0; I < 5; ++I)
		{
			if (Profile.ClassId == ClassIds[I]) return FText::FromString(ClassNames[I]);
		}
	}
	return FText::GetEmpty();
}

void UEZMetaHumanCreatorWidget::Step(const FString& Field, int32 Dir)
{
	const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get();
	if (!Cat)
	{
		return;
	}
	FEZMetaHumanLook& L = Profile.Look;
	auto Slide = [Dir](float& V) { V = FMath::Clamp(FMath::RoundToFloat((V + 0.25f * Dir) * 4.f) / 4.f, -1.f, 1.f); };
	if (Field == TEXT("base")) L.Base = Wrap(L.Base + Dir, Cat->Bases.Num());
	else if (Field == TEXT("altura")) Slide(L.Height);
	else if (Field == TEXT("porte")) Slide(L.Build);
	else if (Field.StartsWith(TEXT("f:"))) Slide(L.Face.FindOrAdd(FName(*Field.RightChop(2))));
	else if (Field == TEXT("olhos")) L.EyeColor = Wrap(L.EyeColor + Dir, Cat->EyeColors.Num());
	else if (Field == TEXT("pele")) L.SkinTone = Wrap(L.SkinTone + Dir, Cat->SkinTones.Num());
	else if (Field == TEXT("cabelo")) L.Hair = Wrap(L.Hair + Dir, Cat->Hairs.Num());
	else if (Field == TEXT("corCabelo")) L.HairColor = Wrap(L.HairColor + Dir, Cat->HairColors.Num());
	else if (Field == TEXT("sobrancelhas")) L.Eyebrows = Wrap(L.Eyebrows + Dir, Cat->Eyebrows.Num());
	else if (Field == TEXT("barba")) L.Beard = Wrap(L.Beard + Dir, Cat->Beards.Num());
	else if (Field == TEXT("bigode")) L.Mustache = Wrap(L.Mustache + Dir, Cat->Mustaches.Num());
	else if (Field == TEXT("corBarba")) L.BeardColor = Wrap(L.BeardColor + 1 + Dir, Cat->HairColors.Num() + 1) - 1;
	else if (Field == TEXT("roupa")) L.ClothColor = Wrap(L.ClothColor + Dir, Cat->ClothColors.Num());
	else if (Field == TEXT("detalhe")) L.ClothDetail = Wrap(L.ClothDetail + Dir, Cat->ClothColors.Num());
	else if (Field == TEXT("classe"))
	{
		int32 I = 0;
		while (I < 5 && Profile.ClassId != ClassIds[I]) ++I;
		Profile.ClassId = ClassIds[Wrap((I < 5 ? I : 0) + Dir, 5)];
	}
}

void UEZMetaHumanCreatorWidget::Apply()
{
	if (Studio)
	{
		Studio->ShowLook(Profile.Look);
	}
	Refresh();
}

void UEZMetaHumanCreatorWidget::Refresh()
{
	if (!Rows || !Categories)
	{
		return;
	}
	const TArray<FCategoria> Cats = Categorias();
	Category = FMath::Clamp(Category, 0, Cats.Num() - 1);
	Categories->ClearChildren();
	for (int32 I = 0; I < Cats.Num(); ++I)
	{
		UEZPayloadButton* B = WidgetTree->ConstructWidget<UEZPayloadButton>(UEZPayloadButton::StaticClass());
		B->Setup(FName(*FString::Printf(TEXT("cat_%d"), I)), FText::FromString(Cats[I].Nome),
			I == Category ? FLinearColor(0.85f, 0.55f, 0.2f) : FLinearColor(0.25f, 0.27f, 0.33f), 13);
		B->OnPayloadClicked.AddDynamic(this, &UEZMetaHumanCreatorWidget::HandleButton);
		Categories->AddChildToVerticalBox(B)->SetPadding(FMargin(0.f, 2.f));
	}
	Rows->ClearChildren();
	for (const FString& Field : Cats[Category].Campos)
	{
		UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		auto Arrow = [&](const TCHAR* Prefix, const TCHAR* Glyph)
		{
			UEZPayloadButton* B = WidgetTree->ConstructWidget<UEZPayloadButton>(UEZPayloadButton::StaticClass());
			B->Setup(FName(*(FString(Prefix) + Field)), FText::FromString(Glyph), FLinearColor(0.2f, 0.35f, 0.6f), 14);
			B->OnPayloadClicked.AddDynamic(this, &UEZMetaHumanCreatorWidget::HandleButton);
			Row->AddChildToHorizontalBox(B);
		};
		Arrow(TEXT("menos_"), TEXT("◀"));
		UTextBlock* T = Label(WidgetTree, FText::Format(NSLOCTEXT("EZ", "MHRow", "{0}: {1}"), FieldLabel(Field), FieldValue(Field)), 14, FLinearColor::White);
		T->SetMinDesiredWidth(250.f);
		Row->AddChildToHorizontalBox(T)->SetPadding(FMargin(10.f, 4.f));
		Arrow(TEXT("mais_"), TEXT("▶"));
		Rows->AddChildToVerticalBox(Row)->SetPadding(FMargin(0.f, 3.f));
	}
	if (Info)
	{
		Info->SetText(FText::Format(NSLOCTEXT("EZ", "MHInfo", "{0}\nClasse: {1}\nPose: {2}"),
			FText::FromString(Profile.Name.IsEmpty() ? TEXT("(sem nome)") : Profile.Name), FieldValue(TEXT("classe")),
			AEZMetaHumanStudio::PoseName(Studio ? Studio->GetPose() : 0)));
	}
	if (Status)
	{
		Status->SetText(Message);
	}
	if (NameBox && NameBox->GetText().ToString() != Profile.Name)
	{
		NameBox->SetText(FText::FromString(Profile.Name));
	}
}

void UEZMetaHumanCreatorWidget::HandleButton(FName Payload)
{
	const FString Id = Payload.ToString();
	Message = FText::GetEmpty();
	if (Id.StartsWith(TEXT("cat_")))
	{
		Category = FCString::Atoi(*Id.RightChop(4));
		Refresh();
	}
	else if (Id.StartsWith(TEXT("mais_")) || Id.StartsWith(TEXT("menos_")))
	{
		const bool bMais = Id.StartsWith(TEXT("mais_"));
		Step(Id.RightChop(bMais ? 5 : 6), bMais ? 1 : -1);
		Apply();
	}
	else if (Id == TEXT("girar_mais") || Id == TEXT("girar_menos"))
	{
		if (Studio) Studio->AddYaw(Id == TEXT("girar_mais") ? 30.f : -30.f);
	}
	else if (Id.StartsWith(TEXT("zoom_")))
	{
		if (Studio) Studio->SetZoom(FCString::Atoi(*Id.RightChop(5)));
	}
	else if (Id == TEXT("pose"))
	{
		if (Studio) Studio->SetPose(Studio->GetPose() + 1);
		Refresh();
	}
	else if (Id == TEXT("aleatorio"))
	{
		const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get();
		FEZMetaHumanLook& L = Profile.Look;
		auto R = [](int32 N) { return N > 0 ? FMath::RandRange(0, N - 1) : 0; };
		auto S = []() { return FMath::RoundToFloat(FMath::FRandRange(-1.f, 1.f) * 4.f) / 4.f; };
		if (Cat)
		{
			L.Base = R(Cat->Bases.Num());
			L.Height = S(); L.Build = S();
			for (const FEZMHFeature& F : Cat->Features) L.Face.Add(F.Id, S());
			L.EyeColor = R(Cat->EyeColors.Num()); L.SkinTone = R(Cat->SkinTones.Num());
			L.Hair = R(Cat->Hairs.Num()); L.HairColor = R(Cat->HairColors.Num()); L.Eyebrows = R(Cat->Eyebrows.Num());
			L.Beard = L.Base == 0 ? R(Cat->Beards.Num()) : 0; L.Mustache = 0; L.BeardColor = -1;
			L.ClothColor = R(Cat->ClothColors.Num()); L.ClothDetail = R(Cat->ClothColors.Num());
		}
		Apply();
	}
	else if (Id == TEXT("salvar"))
	{
		const int32 N = Profile.Name.TrimStartAndEnd().Len();
		if (N < 2 || N > 16)
		{
			Message = NSLOCTEXT("EZ", "MHNameErr", "O nome precisa ter de 2 a 16 letras.");
		}
		else
		{
			Profile.Name = Profile.Name.TrimStartAndEnd();
			Message = UEZMetaHumanSave::SaveProfile(Profile) ? NSLOCTEXT("EZ", "MHSaved", "PERSONAGEM SALVO")
				: NSLOCTEXT("EZ", "MHSaveFail", "FALHA AO SALVAR");
		}
		Refresh();
	}
	else if (Id == TEXT("voltar"))
	{
		APlayerController* PC = GetOwningPlayer();
		if (PC)
		{
			PC->SetViewTargetWithBlend(PreviousViewTarget, 0.3f);
		}
		if (Studio)
		{
			Studio->Destroy();
		}
		if (MenuWidget)
		{
			MenuWidget->SetVisibility(ESlateVisibility::Visible);
		}
		RemoveFromParent();
	}
}

void UEZMetaHumanCreatorWidget::SetCharacterName(const FString& Name)
{
	Profile.Name = Name.Left(16);
	Refresh();
}

void UEZMetaHumanCreatorWidget::OnNameChanged(const FText& Text)
{
	Profile.Name = Text.ToString().Left(16);
}

FText UEZMetaHumanCreatorWidget::GetMessage() const
{
	return Message;
}

FReply UEZMetaHumanCreatorWidget::NativeOnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event)
{
	if (Event.GetEffectingButton() == EKeys::LeftMouseButton)
	{
		bDragging = true;
		return FReply::Handled();
	}
	return Super::NativeOnMouseButtonDown(Geometry, Event);
}

FReply UEZMetaHumanCreatorWidget::NativeOnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event)
{
	bDragging = false;
	return Super::NativeOnMouseButtonUp(Geometry, Event);
}

FReply UEZMetaHumanCreatorWidget::NativeOnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event)
{
	if (bDragging && Studio)
	{
		Studio->AddYaw(Event.GetCursorDelta().X * 0.4f);
		return FReply::Handled();
	}
	return Super::NativeOnMouseMove(Geometry, Event);
}

FReply UEZMetaHumanCreatorWidget::NativeOnMouseWheel(const FGeometry& Geometry, const FPointerEvent& Event)
{
	if (Studio)
	{
		Studio->SetZoom(Studio->GetZoom() + (Event.GetWheelDelta() > 0.f ? 1 : -1));
	}
	return FReply::Handled();
}
