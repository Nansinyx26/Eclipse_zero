// Eclipse Zero · Inventário de RPG (teclas B / I / Esc; 2026-12-11, pedido "inventário tem que ser inventário de um jogo
// de RPG real"):
// - esquerda: o herói em 3D (SceneCapture só do herói, gira com ◀ ▶) cercado pelos espaços do corpo (cabeça, peitoral,
//   traje, braços, mãos, capa, pernas, pés, costas) e, embaixo, arma, acessório e 3 relíquias;
// - direita: mochila em grade (24 espaços, abas TUDO/ARMADURA/ARMAS/RELÍQUIAS/CONSUMÍVEIS) e o painel do item
//   (nome na cor da raridade, tipo, atributos, descrição e o botão VESTIR/TIRAR/EQUIPAR/USAR);
// - arrastar do corpo para a mochila tira, da mochila para o espaço certo veste/equipa; duplo clique faz o mesmo.
// Ícones: /Game/EclipseZero/UI/Icones/T_Icone_<malha ou Arma_<tipo>> (Tools/ArmorPipeline/icones_inventario.py).

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "EZInventoryWidget.generated.h"

class UBorder;
class UImage;
class UTextBlock;
class UVerticalBox;
class UHorizontalBox;
class UUniformGridPanel;
class UTexture2D;
class UTextureRenderTarget2D;
class USceneCaptureComponent2D;
class UEZItemSlotWidget;
class AEZHeroCharacter;

/** Um item mostrado no inventário (montado a cada Refresh a partir do herói e do UEZInventoryComponent). */
struct FEZInvItem
{
	FString Key;           // armadura:<malha> · elmo · arma:<id> · reliquia:<uid> · capsula
	FName Category;        // armadura · arma · reliquia · consumivel
	FName Slot;            // espaço do corpo onde ele vai (reliquia vale para os 3)
	FText Name;
	FText Type;
	FText Stats;
	FText Desc;
	UTexture2D* Icon = nullptr;
	FLinearColor Color = FLinearColor(0.35f, 0.45f, 0.65f);
	int32 Count = 1;
	bool bEquipped = false;
	bool bCanUnequip = true;
};

UCLASS()
class ECLIPSEZERO_API UEZInventoryWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Reconstrói tudo a partir do herói. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	void Refresh();

	/** Botões e testes: "armadura:<malha>", "armadura_tudo", "elmo", "reliquia_<uid>", "capsula", "<id da arma>",
	 *  "aba:<categoria>", "girar:-1|1", "acao" (botão do painel do item). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	void HandleButton(FName Payload);

	/** Usa/equipa/tira o item (duplo clique ou botão do painel). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Inventory")
	void ActivateItem(const FString& Key);

	// chamados pelos espaços (UEZItemSlotWidget)
	void SelectSlot(UEZItemSlotWidget* Slot);
	void HoverSlot(UEZItemSlotWidget* Slot);
	void HandleDrop(UEZItemSlotWidget* Target, const FString& Key);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

private:
	void BuildItems(const AEZHeroCharacter* Hero);
	const FEZInvItem* FindItem(const FString& Key) const;
	void ShowDetails(const FString& Key);
	UTexture2D* LoadIcon(const FString& Name);
	UEZItemSlotWidget* MakeSlot(const FString& Key, FName SlotType, const FText& Caption, float Size);
	void UpdatePreviewCamera();
	static FName SlotForPiece(const FString& MeshName);
	static FText SlotLabel(FName Slot);
	bool SlotAccepts(FName SlotType, const FEZInvItem& Item) const;

	TArray<FEZInvItem> Items;
	FString SelectedKey;
	FString HoverKey;
	FName Tab = TEXT("tudo");
	float PreviewYaw = 0.f;
	bool bHelmetWasSwapping = false;
	FText Notice;

	UPROPERTY(Transient) TObjectPtr<UTextBlock> HeaderText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CellsText;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> LeftSlots;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> RightSlots;
	UPROPERTY(Transient) TObjectPtr<UHorizontalBox> BottomSlots;
	UPROPERTY(Transient) TObjectPtr<UHorizontalBox> Tabs;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BagText;
	UPROPERTY(Transient) TObjectPtr<UUniformGridPanel> BagGrid;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> Details;
	UPROPERTY(Transient) TObjectPtr<UHorizontalBox> ArmorButtons;
	UPROPERTY(Transient) TObjectPtr<UImage> PreviewImage;
	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> PreviewTarget;
	UPROPERTY(Transient) TObjectPtr<USceneCaptureComponent2D> PreviewCapture;
	UPROPERTY(Transient) TObjectPtr<class UPointLightComponent> PreviewLight;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<UTexture2D>> IconCache;
	/** Espaços da tela atual (para atualizar a seleção sem remontar). */
	UPROPERTY(Transient) TArray<TObjectPtr<UEZItemSlotWidget>> AllSlots;
};
