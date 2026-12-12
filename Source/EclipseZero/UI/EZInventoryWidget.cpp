#include "UI/EZInventoryWidget.h"

#include "Abilities/EZProgressionComponent.h"
#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Characters/EZHeroCharacter.h"
#include "Characters/EZHeroDefinition.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/PointLightComponent.h"
#include "Components/OverlaySlot.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SizeBox.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/UniformGridPanel.h"
#include "Components/UniformGridSlot.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Inventory/EZInventoryComponent.h"
#include "PlayerController/EZPlayerController.h"
#include "Styling/CoreStyle.h"
#include "UI/EZItemSlotWidget.h"
#include "UI/EZPayloadButton.h"

namespace
{
	constexpr float SlotBig = 78.f;
	constexpr float SlotBag = 76.f;
	constexpr int32 BagCols = 6;
	constexpr int32 BagRows = 4;
	const FLinearColor Azul(0.3f, 0.55f, 1.f);
	const FLinearColor Texto(0.85f, 0.9f, 1.f);
	const FLinearColor TextoFraco(0.55f, 0.6f, 0.72f);

	FSlateFontInfo Fonte(int32 Size, bool bBold = true, int32 Spacing = 0)
	{
		FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size);
		F.LetterSpacing = Spacing;
		return F;
	}

	/** Raridades das relíquias (Comum, Incomum, Rara, Épica, Lendária, Mítica). */
	FLinearColor CorRaridade(int32 R)
	{
		static const FLinearColor C[] = {FLinearColor(0.55f, 0.58f, 0.62f), FLinearColor(0.3f, 0.8f, 0.4f), FLinearColor(0.25f, 0.55f, 1.f),
			FLinearColor(0.7f, 0.35f, 1.f), FLinearColor(1.f, 0.6f, 0.15f), FLinearColor(1.f, 0.25f, 0.3f)};
		return C[FMath::Clamp(R, 0, 5)];
	}

	UBorder* Painel(UWidgetTree* T, const FLinearColor& Fill, float Raio, const FMargin& Pad)
	{
		UBorder* B = T->ConstructWidget<UBorder>();
		B->SetBrush(FSlateRoundedBoxBrush(Fill, Raio, FLinearColor(0.25f, 0.4f, 0.75f, 0.45f), 1.f));
		B->SetPadding(Pad);
		return B;
	}

	UTextBlock* Rotulo(UWidgetTree* T, const FText& Txt, int32 Size, const FLinearColor& C, bool bBold = true, int32 Spacing = 0)
	{
		UTextBlock* L = T->ConstructWidget<UTextBlock>();
		L->SetText(Txt);
		L->SetFont(Fonte(Size, bBold, Spacing));
		L->SetColorAndOpacity(FSlateColor(C));
		return L;
	}
}

// ---------------------------------------------------------------------------------------------------------------------
// Montagem

TSharedRef<SWidget> UEZInventoryWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UWidgetTree* T = WidgetTree;
		UCanvasPanel* Root = T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		T->RootWidget = Root;
		// escurece o jogo por trás
		UBorder* Dim = T->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Escurecer"));
		Dim->SetBrushColor(FLinearColor(0.f, 0.f, 0.01f, 0.55f));
		UCanvasPanelSlot* DS = Root->AddChildToCanvas(Dim);
		DS->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
		DS->SetOffsets(FMargin(0.f));

		UBorder* Main = Painel(T, FLinearColor(0.012f, 0.016f, 0.03f, 0.96f), 14.f, FMargin(26.f, 20.f));
		UCanvasPanelSlot* MS = Root->AddChildToCanvas(Main);
		MS->SetAnchors(FAnchors(0.5f, 0.5f));
		MS->SetAlignment(FVector2D(0.5f, 0.5f));
		MS->SetAutoSize(true);
		UVerticalBox* Col = T->ConstructWidget<UVerticalBox>();
		Main->SetContent(Col);

		// Cabeçalho: título, herói/nível, células e dica de controles
		UHorizontalBox* Head = T->ConstructWidget<UHorizontalBox>();
		Col->AddChildToVerticalBox(Head)->SetPadding(FMargin(0.f, 0.f, 0.f, 14.f));
		Head->AddChildToHorizontalBox(Rotulo(T, NSLOCTEXT("EZ", "InvTitle", "INVENTÁRIO"), 30, Texto, true, 200))->SetVerticalAlignment(VAlign_Center);
		HeaderText = Rotulo(T, FText::GetEmpty(), 14, TextoFraco, true, 120);
		Head->AddChildToHorizontalBox(HeaderText)->SetPadding(FMargin(22.f, 0.f));
		Cast<UHorizontalBoxSlot>(HeaderText->Slot)->SetVerticalAlignment(VAlign_Center);
		UHorizontalBoxSlot* Fill = Head->AddChildToHorizontalBox(T->ConstructWidget<USpacer>());
		Fill->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
		CellsText = Rotulo(T, FText::GetEmpty(), 16, FLinearColor(0.75f, 0.6f, 1.f), true, 100);
		Head->AddChildToHorizontalBox(CellsText)->SetVerticalAlignment(VAlign_Center);

		UHorizontalBox* Body = T->ConstructWidget<UHorizontalBox>();
		Col->AddChild(Body);

		// ---- Esquerda: equipamento em volta do herói 3D
		UBorder* EquipPanel = Painel(T, FLinearColor(0.02f, 0.027f, 0.05f, 0.9f), 10.f, FMargin(16.f));
		Body->AddChildToHorizontalBox(EquipPanel)->SetPadding(FMargin(0.f, 0.f, 18.f, 0.f));
		UVerticalBox* EqCol = T->ConstructWidget<UVerticalBox>();
		EquipPanel->SetContent(EqCol);
		EqCol->AddChildToVerticalBox(Rotulo(T, NSLOCTEXT("EZ", "InvEquip", "EQUIPAMENTO"), 13, Azul, true, 180))->SetPadding(FMargin(0.f, 0.f, 0.f, 8.f));
		UHorizontalBox* Doll = T->ConstructWidget<UHorizontalBox>();
		EqCol->AddChild(Doll);
		LeftSlots = T->ConstructWidget<UVerticalBox>();
		Doll->AddChildToHorizontalBox(LeftSlots)->SetVerticalAlignment(VAlign_Center);
		// herói: imagem da captura + botões de girar
		UOverlay* Stage = T->ConstructWidget<UOverlay>();
		Doll->AddChildToHorizontalBox(Stage)->SetPadding(FMargin(12.f, 0.f));
		USizeBox* StageBox = T->ConstructWidget<USizeBox>();
		StageBox->SetWidthOverride(300.f);
		StageBox->SetHeightOverride(520.f);
		Stage->AddChildToOverlay(StageBox);
		UBorder* StageBg = T->ConstructWidget<UBorder>();
		StageBg->SetBrush(FSlateRoundedBoxBrush(FLinearColor(0.03f, 0.045f, 0.08f, 1.f), 10.f, FLinearColor(0.2f, 0.35f, 0.7f, 0.35f), 1.f));
		StageBg->SetPadding(FMargin(0.f));
		StageBox->SetContent(StageBg);
		PreviewImage = T->ConstructWidget<UImage>(UImage::StaticClass(), TEXT("Heroi3D"));
		StageBg->SetContent(PreviewImage);
		UHorizontalBox* Rot = T->ConstructWidget<UHorizontalBox>();
		UOverlaySlot* RS = Stage->AddChildToOverlay(Rot);
		RS->SetHorizontalAlignment(HAlign_Center);
		RS->SetVerticalAlignment(VAlign_Bottom);
		RS->SetPadding(FMargin(0.f, 0.f, 0.f, 8.f));
		for (int32 Dir : {-1, 1})
		{
			UEZPayloadButton* B = T->ConstructWidget<UEZPayloadButton>();
			B->Setup(FName(*FString::Printf(TEXT("girar:%d"), Dir)), FText::FromString(FString(Dir < 0 ? TEXT("◀") : TEXT("▶"))), Azul, 14);
			B->OnPayloadClicked.AddDynamic(this, &UEZInventoryWidget::HandleButton);
			Rot->AddChildToHorizontalBox(B)->SetPadding(FMargin(4.f, 0.f));
		}
		RightSlots = T->ConstructWidget<UVerticalBox>();
		Doll->AddChildToHorizontalBox(RightSlots)->SetVerticalAlignment(VAlign_Center);
		BottomSlots = T->ConstructWidget<UHorizontalBox>();
		EqCol->AddChildToVerticalBox(BottomSlots)->SetPadding(FMargin(0.f, 12.f, 0.f, 0.f));
		Cast<UVerticalBoxSlot>(BottomSlots->Slot)->SetHorizontalAlignment(HAlign_Center);
		ArmorButtons = T->ConstructWidget<UHorizontalBox>();
		EqCol->AddChildToVerticalBox(ArmorButtons)->SetPadding(FMargin(0.f, 10.f, 0.f, 0.f));
		Cast<UVerticalBoxSlot>(ArmorButtons->Slot)->SetHorizontalAlignment(HAlign_Center);

		// ---- Direita: mochila + painel do item
		UVerticalBox* RightCol = T->ConstructWidget<UVerticalBox>();
		Body->AddChild(RightCol);
		UBorder* BagPanel = Painel(T, FLinearColor(0.02f, 0.027f, 0.05f, 0.9f), 10.f, FMargin(16.f));
		RightCol->AddChild(BagPanel);
		UVerticalBox* BagCol = T->ConstructWidget<UVerticalBox>();
		BagPanel->SetContent(BagCol);
		UHorizontalBox* BagHead = T->ConstructWidget<UHorizontalBox>();
		BagCol->AddChildToVerticalBox(BagHead)->SetPadding(FMargin(0.f, 0.f, 0.f, 8.f));
		BagText = Rotulo(T, FText::GetEmpty(), 13, Azul, true, 180);
		BagHead->AddChildToHorizontalBox(BagText)->SetVerticalAlignment(VAlign_Center);
		Tabs = T->ConstructWidget<UHorizontalBox>();
		BagCol->AddChildToVerticalBox(Tabs)->SetPadding(FMargin(0.f, 0.f, 0.f, 10.f));
		BagGrid = T->ConstructWidget<UUniformGridPanel>(UUniformGridPanel::StaticClass(), TEXT("Mochila"));
		BagGrid->SetSlotPadding(FMargin(3.f));
		BagCol->AddChild(BagGrid);
		UBorder* DetailPanel = Painel(T, FLinearColor(0.025f, 0.03f, 0.055f, 0.95f), 10.f, FMargin(18.f, 14.f));
		RightCol->AddChildToVerticalBox(DetailPanel)->SetPadding(FMargin(0.f, 14.f, 0.f, 0.f));
		USizeBox* DetailBox = T->ConstructWidget<USizeBox>();
		DetailBox->SetMinDesiredHeight(190.f);
		DetailBox->SetWidthOverride(BagCols * (SlotBag + 6.f));
		DetailPanel->SetContent(DetailBox);
		Details = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Detalhes"));
		DetailBox->SetContent(Details);

		Col->AddChildToVerticalBox(Rotulo(T, NSLOCTEXT("EZ", "InvHint",
			"Arraste para equipar ou tirar  ·  duplo clique usa/equipa  ·  B, I ou Esc fecha"), 12, TextoFraco, false))->SetPadding(FMargin(0.f, 12.f, 0.f, 0.f));
	}
	TSharedRef<SWidget> Result = Super::RebuildWidget();
	Refresh();
	return Result;
}

// ---------------------------------------------------------------------------------------------------------------------
// Herói em 3D (captura só do herói, enquanto o inventário está aberto)

void UEZInventoryWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
	AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwningPlayerPawn());
	if (!Hero || PreviewCapture)
	{
		return;
	}
	if (!PreviewTarget)
	{
		PreviewTarget = NewObject<UTextureRenderTarget2D>(this);
		PreviewTarget->RenderTargetFormat = RTF_RGBA8_SRGB;
		PreviewTarget->ClearColor = FLinearColor(0.03f, 0.045f, 0.08f, 1.f);
		PreviewTarget->InitAutoFormat(600, 1040);
	}
	PreviewCapture = NewObject<USceneCaptureComponent2D>(Hero);   // nome automático: abrir/fechar várias vezes não colide
	PreviewCapture->SetupAttachment(Hero->GetRootComponent());
	PreviewCapture->TextureTarget = PreviewTarget;
	PreviewCapture->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR;
	PreviewCapture->FOVAngle = 28.f;
	PreviewCapture->bCaptureEveryFrame = true;
	PreviewCapture->bCaptureOnMovement = false;
	PreviewCapture->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
	PreviewCapture->ShowOnlyActors.Add(Hero);
	TArray<AActor*> Children;
	Hero->GetAllChildActors(Children, true);   // MetaHuman (ator filho) e o que estiver preso nele
	TArray<AActor*> Attached;
	Hero->GetAttachedActors(Attached, true, true);   // arma e o que mais estiver preso ao herói
	Children.Append(Attached);
	for (AActor* C : Children)
	{
		PreviewCapture->ShowOnlyActors.Add(C);
	}
	PreviewCapture->ShowFlags.SetAtmosphere(false);
	PreviewCapture->ShowFlags.SetFog(false);
	PreviewCapture->ShowFlags.SetVolumetricFog(false);
	PreviewCapture->ShowFlags.SetCloud(false);
	PreviewCapture->RegisterComponent();
	// luz de vitrine presa à câmera: o herói fica legível de noite (sem sombra, alcance curto, só com o inventário aberto)
	PreviewLight = NewObject<UPointLightComponent>(Hero);
	PreviewLight->SetupAttachment(PreviewCapture);
	PreviewLight->SetRelativeLocation(FVector(0.f, -90.f, 70.f));
	PreviewLight->SetIntensityUnits(ELightUnits::Candelas);
	PreviewLight->SetIntensity(400.f);
	PreviewLight->SetAttenuationRadius(420.f);
	PreviewLight->SetLightColor(FLinearColor(0.85f, 0.9f, 1.f));
	PreviewLight->SetCastShadows(false);
	PreviewLight->RegisterComponent();
	UpdatePreviewCamera();
	if (PreviewImage)
	{
		PreviewImage->SetBrushResourceObject(PreviewTarget);
	}
}

void UEZInventoryWidget::NativeDestruct()
{
	if (PreviewCapture)
	{
		PreviewCapture->DestroyComponent();
		PreviewCapture = nullptr;
	}
	if (PreviewLight)
	{
		PreviewLight->DestroyComponent();
		PreviewLight = nullptr;
	}
	Super::NativeDestruct();
}

void UEZInventoryWidget::UpdatePreviewCamera()
{
	if (!PreviewCapture)
	{
		return;
	}
	// de frente para o herói (eixo X do ator), girando em volta dele; o centro fica na altura do peito
	const float Yaw = FMath::DegreesToRadians(PreviewYaw);
	const float Dist = 300.f;
	const FVector Alvo(0.f, 0.f, 6.f);
	const FVector Pos(FMath::Cos(Yaw) * Dist, FMath::Sin(Yaw) * Dist, 22.f);
	PreviewCapture->SetRelativeLocation(Pos);
	PreviewCapture->SetRelativeRotation((Alvo - Pos).Rotation());
}

void UEZInventoryWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	const AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwningPlayerPawn());
	const bool bSwapping = Hero && Hero->IsHelmetSwapping();
	if (bHelmetWasSwapping && !bSwapping)
	{
		Refresh();   // o elmo terminou de formar/evaporar
	}
	bHelmetWasSwapping = bSwapping;
}

FReply UEZInventoryWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey K = InKeyEvent.GetKey();
	if (K == EKeys::B || K == EKeys::I || K == EKeys::Escape || K == EKeys::Gamepad_Special_Right)
	{
		if (AEZPlayerController* PC = Cast<AEZPlayerController>(GetOwningPlayer()))
		{
			PC->ToggleInventory();
		}
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

// ---------------------------------------------------------------------------------------------------------------------
// Itens

FName UEZInventoryWidget::SlotForPiece(const FString& M)
{
	if (M.Contains(TEXT("Elmo")) || M.Contains(TEXT("Capacete")))  return TEXT("cabeca");
	if (M.Contains(TEXT("Subarmadura")))                            return TEXT("traje");
	if (M.Contains(TEXT("Fantasy_Armor")) || M.Contains(TEXT("Peitoral"))) return TEXT("peito");
	if (M.Contains(TEXT("Tassete")) || M.Contains(TEXT("Ombreira"))) return TEXT("bracos");
	if (M.Contains(TEXT("Luvas")) || M.Contains(TEXT("Gauntlet")))   return TEXT("maos");
	if (M.Contains(TEXT("Manto")) || M.Contains(TEXT("Capa")))       return TEXT("capa");
	if (M.Contains(TEXT("pants")) || M.Contains(TEXT("Calca")) || M.Contains(TEXT("calca"))) return TEXT("pernas");
	if (M.Contains(TEXT("Botas")) || M.Contains(TEXT("Bota")))       return TEXT("pes");
	if (M.Contains(TEXT("Coldre")) || M.Contains(TEXT("coldre")))    return TEXT("costas");
	return TEXT("extra");
}

FText UEZInventoryWidget::SlotLabel(FName S)
{
	static const TMap<FName, FText> L = {
		{TEXT("cabeca"), NSLOCTEXT("EZ", "SlHead", "CABEÇA")}, {TEXT("peito"), NSLOCTEXT("EZ", "SlChest", "PEITORAL")},
		{TEXT("traje"), NSLOCTEXT("EZ", "SlSuit", "TRAJE")}, {TEXT("bracos"), NSLOCTEXT("EZ", "SlArms", "BRAÇOS")},
		{TEXT("maos"), NSLOCTEXT("EZ", "SlHands", "MÃOS")}, {TEXT("capa"), NSLOCTEXT("EZ", "SlCape", "CAPA")},
		{TEXT("pernas"), NSLOCTEXT("EZ", "SlLegs", "PERNAS")}, {TEXT("pes"), NSLOCTEXT("EZ", "SlFeet", "PÉS")},
		{TEXT("costas"), NSLOCTEXT("EZ", "SlBack", "COSTAS")}, {TEXT("arma"), NSLOCTEXT("EZ", "SlWeapon", "ARMA")},
		{TEXT("acessorio"), NSLOCTEXT("EZ", "SlGadget", "ACESSÓRIO")}, {TEXT("reliquia"), NSLOCTEXT("EZ", "SlRelic", "RELÍQUIA")},
		{TEXT("extra"), NSLOCTEXT("EZ", "SlExtra", "EXTRA")}};
	const FText* T = L.Find(S);
	return T ? *T : FText::FromName(S);
}

UTexture2D* UEZInventoryWidget::LoadIcon(const FString& Name)
{
	if (const TObjectPtr<UTexture2D>* Hit = IconCache.Find(Name))
	{
		return *Hit;
	}
	FString Try = Name;
	UTexture2D* Tex = nullptr;
	for (int32 Attempt = 0; Attempt < 2 && !Tex; ++Attempt)
	{
		const FString Path = FString::Printf(TEXT("/Game/EclipseZero/UI/Icones/T_Icone_%s.T_Icone_%s"), *Try, *Try);
		Tex = LoadObject<UTexture2D>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		Try.RemoveFromEnd(TEXT("_fix"));   // a cópia corrigida usa o ícone da peça original
	}
	IconCache.Add(Name, Tex);
	return Tex;
}

void UEZInventoryWidget::BuildItems(const AEZHeroCharacter* Hero)
{
	Items.Reset();
	const UEZInventoryComponent* Inv = Hero->GetInventory();
	const FText Vestida = NSLOCTEXT("EZ", "ItWorn", "Vestida");
	// Armadura (peças da ficha)
	for (const FName& Id : Hero->GetArmorPieceIds())
	{
		FEZInvItem It;
		It.Key = TEXT("armadura:") + Id.ToString();
		It.Category = TEXT("armadura");
		It.Slot = SlotForPiece(Id.ToString());
		It.Name = AEZHeroCharacter::GetArmorPieceDisplayName(Id);
		It.Type = FText::Format(NSLOCTEXT("EZ", "ItArmorType", "Armadura  ·  {0}"), SlotLabel(It.Slot));
		It.Desc = NSLOCTEXT("EZ", "ItArmorDesc", "Peça da armadura do herói. Arraste para o espaço do corpo para vestir ou para a mochila para tirar.");
		It.Icon = LoadIcon(Id.ToString());
		It.Color = Azul;
		It.bEquipped = Hero->IsArmorPieceWorn(Id);
		Items.Add(It);
	}
	// Elmo (tecla H também)
	if (Hero->HasHelmet())
	{
		FEZInvItem It;
		It.Key = TEXT("elmo");
		It.Category = TEXT("armadura");
		It.Slot = TEXT("cabeca");
		const FName HelmId = Hero->GetHelmetPieceId();
		It.Name = AEZHeroCharacter::GetArmorPieceDisplayName(HelmId);
		It.Type = NSLOCTEXT("EZ", "ItHelmType", "Armadura  ·  CABEÇA  (tecla H)");
		It.Desc = NSLOCTEXT("EZ", "ItHelmDesc", "O elmo se forma e evapora na cabeça do herói.");
		It.Icon = LoadIcon(HelmId.ToString());
		It.Color = Azul;
		It.bEquipped = Hero->IsHelmetOn();
		Items.Add(It);
	}
	if (!Inv)
	{
		return;
	}
	// Armas
	for (const FName& Id : Inv->OwnedWeapons)
	{
		FEZWeaponDef Def;
		if (!Inv->GetWeaponDef(Id, Def))
		{
			continue;
		}
		FEZInvItem It;
		It.Key = TEXT("arma:") + Id.ToString();
		It.Category = TEXT("arma");
		It.Slot = Def.bGadget ? TEXT("acessorio") : TEXT("arma");
		It.Name = Def.DisplayName;
		It.Type = FText::Format(NSLOCTEXT("EZ", "ItWeaponType", "Arma  ·  {0}"), FText::FromName(Def.Kind));
		FNumberFormattingOptions One;
		One.SetMaximumFractionalDigits(1);
		It.Stats = FText::Format(NSLOCTEXT("EZ", "ItWeaponStats", "Dano {0}   ·   Alcance {1}   ·   Velocidade {2}   ·   Crítico {3}%"),
			FText::AsNumber(FMath::RoundToInt(Def.Damage)), FText::AsNumber(FMath::RoundToInt(Def.Range)), FText::AsNumber(Def.Speed, &One),
			FText::AsNumber(FMath::RoundToInt(Def.Crit * (Def.Crit <= 1.f ? 100.f : 1.f))));
		It.Desc = Def.Description;
		It.Icon = LoadIcon(TEXT("Arma_") + Def.Kind.ToString());
		It.Color = FLinearColor(0.95f, 0.75f, 0.3f);
		It.bEquipped = Def.bGadget || Inv->EquippedWeapon == Id;
		It.bCanUnequip = false;   // sempre há uma arma na mão; trocar = equipar outra
		Items.Add(It);
	}
	// Relíquias
	for (const FEZRelic& R : Inv->Relics)
	{
		FEZInvItem It;
		It.Key = FString::Printf(TEXT("reliquia:%d"), R.Uid);
		It.Category = TEXT("reliquia");
		It.Slot = TEXT("reliquia");
		It.Name = EZRelics::DisplayName(R);
		const TArray<EZRelics::FRarity>& Rar = EZRelics::Rarities();
		It.Type = FText::Format(NSLOCTEXT("EZ", "ItRelicType", "Relíquia  ·  {0}  ·  nível {1}"),
			Rar.IsValidIndex(R.Rarity) ? FText::FromString(FString(Rar[R.Rarity].Name)) : FText::GetEmpty(), R.Level);
		It.Stats = EZRelics::StatsText(R);
		It.Desc = FText::Format(NSLOCTEXT("EZ", "ItRelicDesc", "Valor de venda: {0} células."), EZRelics::SellValue(R));
		It.Icon = LoadIcon(TEXT("Reliquia_") + R.Base.ToString());
		It.Color = CorRaridade(R.Rarity);
		It.bEquipped = Inv->EquippedRelics.Contains(R.Uid);
		Items.Add(It);
	}
	// Consumíveis
	if (Inv->Capsules > 0)
	{
		FEZInvItem It;
		It.Key = TEXT("capsula");
		It.Category = TEXT("consumivel");
		It.Name = NSLOCTEXT("EZ", "ItCapsule", "Cápsula de reparo");
		It.Type = NSLOCTEXT("EZ", "ItCapsuleType", "Consumível  ·  tecla 5");
		It.Stats = NSLOCTEXT("EZ", "ItCapsuleStats", "Cura 40% da vida");
		It.Desc = FText::Format(NSLOCTEXT("EZ", "ItCapsuleDesc", "Carrega até {0}."), UEZInventoryComponent::MaxCapsules);
		It.Icon = LoadIcon(TEXT("Capsula"));
		It.Color = FLinearColor(0.25f, 0.8f, 0.5f);
		It.Count = Inv->Capsules;
		Items.Add(It);
	}
}

const FEZInvItem* UEZInventoryWidget::FindItem(const FString& Key) const
{
	return Items.FindByPredicate([&Key](const FEZInvItem& I) { return I.Key == Key; });
}

bool UEZInventoryWidget::SlotAccepts(FName SlotType, const FEZInvItem& Item) const
{
	if (SlotType.IsNone())
	{
		return true;
	}
	return Item.Slot == SlotType || (Item.Slot == TEXT("reliquia") && SlotType.ToString().StartsWith(TEXT("reliquia")));
}

UEZItemSlotWidget* UEZInventoryWidget::MakeSlot(const FString& Key, FName SlotType, const FText& Caption, float Size)
{
	const FEZInvItem* It = Key.IsEmpty() ? nullptr : FindItem(Key);
	UEZItemSlotWidget* S = CreateWidget<UEZItemSlotWidget>(this, UEZItemSlotWidget::StaticClass());
	S->Setup(this, It ? Key : FString(), SlotType, It ? It->Icon : nullptr,
		It ? (It->Icon ? FText::GetEmpty() : It->Name) : Caption, It ? It->Count : 0,
		It ? It->Color : FLinearColor(0.25f, 0.35f, 0.6f), It && Key == SelectedKey, Size);
	if (It)
	{
		S->SetToolTipText(It->Name);
	}
	AllSlots.Add(S);
	return S;
}

// ---------------------------------------------------------------------------------------------------------------------
// Tela

void UEZInventoryWidget::Refresh()
{
	const AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwningPlayerPawn());
	if (!Hero || !BagGrid)
	{
		return;
	}
	BuildItems(Hero);
	AllSlots.Reset();
	const UEZInventoryComponent* Inv = Hero->GetInventory();
	const UEZProgressionComponent* Prog = Hero->FindComponentByClass<UEZProgressionComponent>();
	const UEZHeroDefinition* Def = Hero->GetHeroDefinition();
	HeaderText->SetText(FText::Format(NSLOCTEXT("EZ", "InvHeader", "{0}   ·   NÍVEL {1}"),
		Def ? Def->DisplayName.ToUpper() : FText::GetEmpty(), Prog ? Prog->Level : 1));
	CellsText->SetText(FText::Format(NSLOCTEXT("EZ", "InvCells", "◆ {0} CÉLULAS"), Inv ? Inv->Cells : 0));

	// equipado em cada espaço do corpo
	auto Equipped = [this](FName SlotName) -> FString
	{
		const FEZInvItem* It = Items.FindByPredicate([SlotName](const FEZInvItem& I) { return I.bEquipped && I.Slot == SlotName; });
		return It ? It->Key : FString();
	};
	LeftSlots->ClearChildren();
	RightSlots->ClearChildren();
	BottomSlots->ClearChildren();
	TArray<FName> Esq = {TEXT("cabeca"), TEXT("peito"), TEXT("traje"), TEXT("bracos"), TEXT("maos")};
	TArray<FName> Dir = {TEXT("capa"), TEXT("costas"), TEXT("pernas"), TEXT("pes")};
	if (Items.ContainsByPredicate([](const FEZInvItem& I) { return I.Slot == TEXT("extra"); }))
	{
		Dir.Add(TEXT("extra"));
	}
	for (const FName& S : Esq)
	{
		LeftSlots->AddChildToVerticalBox(MakeSlot(Equipped(S), S, SlotLabel(S), SlotBig))->SetPadding(FMargin(0.f, 4.f));
	}
	for (const FName& S : Dir)
	{
		RightSlots->AddChildToVerticalBox(MakeSlot(Equipped(S), S, SlotLabel(S), SlotBig))->SetPadding(FMargin(0.f, 4.f));
	}
	BottomSlots->AddChildToHorizontalBox(MakeSlot(Equipped(TEXT("arma")), TEXT("arma"), SlotLabel(TEXT("arma")), SlotBig))->SetPadding(FMargin(4.f, 0.f));
	BottomSlots->AddChildToHorizontalBox(MakeSlot(Equipped(TEXT("acessorio")), TEXT("acessorio"), SlotLabel(TEXT("acessorio")), SlotBig))->SetPadding(FMargin(4.f, 0.f, 14.f, 0.f));
	TArray<FString> Rel;
	for (const FEZInvItem& I : Items)
	{
		if (I.bEquipped && I.Category == TEXT("reliquia"))
		{
			Rel.Add(I.Key);
		}
	}
	for (int32 i = 0; i < UEZInventoryComponent::RelicSlots; ++i)
	{
		const FName S(*FString::Printf(TEXT("reliquia%d"), i + 1));
		BottomSlots->AddChildToHorizontalBox(MakeSlot(Rel.IsValidIndex(i) ? Rel[i] : FString(), S, SlotLabel(TEXT("reliquia")), SlotBig))->SetPadding(FMargin(4.f, 0.f));
	}
	// tirar/vestir tudo
	ArmorButtons->ClearChildren();
	const bool bAnyOff = Items.ContainsByPredicate([](const FEZInvItem& I) { return I.Key.StartsWith(TEXT("armadura:")) && !I.bEquipped; });
	UEZPayloadButton* All = WidgetTree->ConstructWidget<UEZPayloadButton>();
	All->Setup(TEXT("armadura_tudo"), bAnyOff ? NSLOCTEXT("EZ", "WearAll", "VESTIR TUDO") : NSLOCTEXT("EZ", "RemoveAll", "TIRAR TUDO"), Azul, 12);
	All->OnPayloadClicked.AddDynamic(this, &UEZInventoryWidget::HandleButton);
	ArmorButtons->AddChildToHorizontalBox(All);

	// abas e mochila
	Tabs->ClearChildren();
	static const TArray<TPair<FName, FText>> TabList = {
		{TEXT("tudo"), NSLOCTEXT("EZ", "TabAll", "TUDO")}, {TEXT("armadura"), NSLOCTEXT("EZ", "TabArmor", "ARMADURA")},
		{TEXT("arma"), NSLOCTEXT("EZ", "TabWeapons", "ARMAS")}, {TEXT("reliquia"), NSLOCTEXT("EZ", "TabRelics", "RELÍQUIAS")},
		{TEXT("consumivel"), NSLOCTEXT("EZ", "TabUse", "CONSUMÍVEIS")}};
	for (const TPair<FName, FText>& P : TabList)
	{
		UEZPayloadButton* B = WidgetTree->ConstructWidget<UEZPayloadButton>();
		B->Setup(FName(*(TEXT("aba:") + P.Key.ToString())), P.Value, Tab == P.Key ? Azul : FLinearColor(0.35f, 0.4f, 0.5f), 10, Tab == P.Key);
		B->OnPayloadClicked.AddDynamic(this, &UEZInventoryWidget::HandleButton);
		Tabs->AddChildToHorizontalBox(B)->SetPadding(FMargin(0.f, 0.f, 6.f, 0.f));
	}
	TArray<FString> Bag;
	for (const FEZInvItem& I : Items)
	{
		if (!I.bEquipped && (Tab == TEXT("tudo") || I.Category == Tab))
		{
			Bag.Add(I.Key);
		}
	}
	BagText->SetText(FText::Format(NSLOCTEXT("EZ", "InvBag", "MOCHILA   {0} / {1}"), Bag.Num(), BagCols * BagRows));
	BagGrid->ClearChildren();
	for (int32 i = 0; i < BagCols * BagRows; ++i)
	{
		UEZItemSlotWidget* S = MakeSlot(Bag.IsValidIndex(i) ? Bag[i] : FString(), NAME_None, FText::GetEmpty(), SlotBag);
		BagGrid->AddChildToUniformGrid(S, i / BagCols, i % BagCols);
	}
	ShowDetails(!HoverKey.IsEmpty() ? HoverKey : SelectedKey);
}

void UEZInventoryWidget::ShowDetails(const FString& Key)
{
	if (!Details)
	{
		return;
	}
	Details->ClearChildren();
	UWidgetTree* T = WidgetTree;
	const FEZInvItem* It = Key.IsEmpty() ? nullptr : FindItem(Key);
	if (!It)
	{
		Details->AddChild(Rotulo(T, NSLOCTEXT("EZ", "InvPick", "Selecione um item para ver os detalhes."), 14, TextoFraco, false));
		if (!Notice.IsEmpty())
		{
			Details->AddChildToVerticalBox(Rotulo(T, Notice, 13, FLinearColor(1.f, 0.6f, 0.3f)))->SetPadding(FMargin(0.f, 8.f, 0.f, 0.f));
		}
		return;
	}
	Details->AddChild(Rotulo(T, It->Name, 22, FMath::Lerp(It->Color, FLinearColor::White, 0.25f)));
	Details->AddChildToVerticalBox(Rotulo(T, It->Type, 12, TextoFraco, true, 80))->SetPadding(FMargin(0.f, 2.f, 0.f, 8.f));
	if (!It->Stats.IsEmpty())
	{
		Details->AddChildToVerticalBox(Rotulo(T, It->Stats, 14, FLinearColor(0.6f, 0.8f, 1.f)))->SetPadding(FMargin(0.f, 0.f, 0.f, 6.f));
	}
	UTextBlock* Desc = Rotulo(T, It->Desc, 13, Texto, false);
	Desc->SetAutoWrapText(true);
	Details->AddChild(Desc);
	const bool bIsWeaponOn = It->Category == TEXT("arma") && It->bEquipped;
	FText Acao;
	if (It->Category == TEXT("consumivel"))
	{
		Acao = NSLOCTEXT("EZ", "ActUse", "USAR");
	}
	else if (It->Category == TEXT("armadura"))
	{
		Acao = It->bEquipped ? NSLOCTEXT("EZ", "ActRemove", "TIRAR") : NSLOCTEXT("EZ", "ActWear", "VESTIR");
	}
	else if (!bIsWeaponOn)
	{
		Acao = It->bEquipped ? NSLOCTEXT("EZ", "ActUnequip", "DESEQUIPAR") : NSLOCTEXT("EZ", "ActEquip", "EQUIPAR");
	}
	UHorizontalBox* Row = T->ConstructWidget<UHorizontalBox>();
	Details->AddChildToVerticalBox(Row)->SetPadding(FMargin(0.f, 12.f, 0.f, 0.f));
	Row->AddChildToHorizontalBox(Rotulo(T, It->bEquipped ? NSLOCTEXT("EZ", "StOn", "● EQUIPADO") : NSLOCTEXT("EZ", "StBag", "○ NA MOCHILA"), 12,
		It->bEquipped ? Azul : TextoFraco))->SetVerticalAlignment(VAlign_Center);
	UHorizontalBoxSlot* Gap = Row->AddChildToHorizontalBox(T->ConstructWidget<USpacer>());
	Gap->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
	if (!Acao.IsEmpty() && Key == SelectedKey)
	{
		UEZPayloadButton* B = T->ConstructWidget<UEZPayloadButton>();
		B->Setup(TEXT("acao"), Acao, Azul, 13, true);
		B->OnPayloadClicked.AddDynamic(this, &UEZInventoryWidget::HandleButton);
		Row->AddChildToHorizontalBox(B);
	}
	if (!Notice.IsEmpty())
	{
		Details->AddChildToVerticalBox(Rotulo(T, Notice, 13, FLinearColor(1.f, 0.6f, 0.3f)))->SetPadding(FMargin(0.f, 8.f, 0.f, 0.f));
	}
}

// ---------------------------------------------------------------------------------------------------------------------
// Ações

void UEZInventoryWidget::SelectSlot(UEZItemSlotWidget* S)
{
	SelectedKey = S ? S->GetKey() : FString();
	Notice = FText::GetEmpty();
	for (UEZItemSlotWidget* W : AllSlots)
	{
		if (W)
		{
			W->SetSelected(!SelectedKey.IsEmpty() && W->GetKey() == SelectedKey);
		}
	}
	ShowDetails(SelectedKey);
}

void UEZInventoryWidget::HoverSlot(UEZItemSlotWidget* S)
{
	const FString K = S ? S->GetKey() : FString();
	if (K != HoverKey)
	{
		HoverKey = K;
		ShowDetails(!HoverKey.IsEmpty() ? HoverKey : SelectedKey);
	}
}

void UEZInventoryWidget::HandleDrop(UEZItemSlotWidget* Target, const FString& Key)
{
	const FEZInvItem* It = FindItem(Key);
	if (!It || !Target)
	{
		return;
	}
	Notice = FText::GetEmpty();
	const FName SlotType = Target->GetSlotType();
	if (SlotType.IsNone())
	{
		// largou na mochila: tira o que está equipado
		if (It->bEquipped && It->bCanUnequip)
		{
			ActivateItem(Key);
			return;
		}
		if (It->bEquipped)
		{
			Notice = NSLOCTEXT("EZ", "NoUnequip", "A arma não sai da mão: equipe outra no lugar.");
		}
	}
	else if (!SlotAccepts(SlotType, *It))
	{
		Notice = FText::Format(NSLOCTEXT("EZ", "WrongSlot", "Este item não vai no espaço {0}."), SlotLabel(SlotType.ToString().StartsWith(TEXT("reliquia")) ? FName(TEXT("reliquia")) : SlotType));
	}
	else if (!It->bEquipped)
	{
		ActivateItem(Key);
		return;
	}
	SelectedKey = Key;
	Refresh();
}

void UEZInventoryWidget::ActivateItem(const FString& Key)
{
	AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwningPlayerPawn());
	UEZInventoryComponent* Inv = Hero ? Hero->GetInventory() : nullptr;
	if (!Hero || !Inv)
	{
		return;
	}
	Notice = FText::GetEmpty();
	if (Key.StartsWith(TEXT("armadura:")))
	{
		const FName Piece(*Key.RightChop(9));
		Hero->SetArmorPieceWorn(Piece, !Hero->IsArmorPieceWorn(Piece));
	}
	else if (Key == TEXT("elmo"))
	{
		Hero->ToggleHelmet();
	}
	else if (Key.StartsWith(TEXT("arma:")))
	{
		Inv->EquipWeapon(FName(*Key.RightChop(5)));
	}
	else if (Key.StartsWith(TEXT("reliquia:")))
	{
		const int32 Uid = FCString::Atoi(*Key.RightChop(9));
		if (!Inv->UnequipRelic(Uid) && !Inv->EquipRelic(Uid))
		{
			Notice = NSLOCTEXT("EZ", "RelicFull", "Os 3 espaços de relíquia estão ocupados.");
		}
	}
	else if (Key == TEXT("capsula"))
	{
		Inv->UseCapsule();
	}
	SelectedKey = Key;
	Refresh();
}

void UEZInventoryWidget::HandleButton(FName Payload)
{
	AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwningPlayerPawn());
	if (!Hero)
	{
		return;
	}
	const FString Id = Payload.ToString();
	if (Id.StartsWith(TEXT("aba:")))
	{
		Tab = FName(*Id.RightChop(4));
		Refresh();
	}
	else if (Id.StartsWith(TEXT("girar:")))
	{
		PreviewYaw += 35.f * FCString::Atoi(*Id.RightChop(6));
		UpdatePreviewCamera();
	}
	else if (Id == TEXT("acao"))
	{
		if (!SelectedKey.IsEmpty())
		{
			ActivateItem(SelectedKey);
		}
	}
	else if (Id == TEXT("armadura_tudo"))
	{
		const TArray<FName> Ids = Hero->GetArmorPieceIds();
		const bool bWearAll = Ids.ContainsByPredicate([Hero](FName P) { return !Hero->IsArmorPieceWorn(P); });
		for (const FName& P : Ids)
		{
			Hero->SetArmorPieceWorn(P, bWearAll);
		}
		Refresh();
	}
	else if (Id.StartsWith(TEXT("reliquia_")))   // formato antigo dos testes
	{
		ActivateItem(TEXT("reliquia:") + Id.RightChop(9));
	}
	else if (Id.StartsWith(TEXT("armadura:")) || Id == TEXT("elmo") || Id == TEXT("capsula"))
	{
		ActivateItem(Id);
	}
	else
	{
		ActivateItem(TEXT("arma:") + Id);
	}
}
