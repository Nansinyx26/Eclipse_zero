// Eclipse Zero · Espaço de item do inventário (2026-12-11): quadrado com ícone, moldura na cor da raridade, quantidade e
// legenda do espaço vazio (CABEÇA, MÃOS...). Clique seleciona, duplo clique usa/equipa/tira e arrastar leva o item
// para outro espaço (equipamento <-> mochila). Montado em C++, sem Blueprint.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "EZItemSlotWidget.generated.h"

class UBorder;
class UImage;
class UTextBlock;
class UTexture2D;
class UEZInventoryWidget;

UCLASS()
class ECLIPSEZERO_API UEZItemSlotWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Key: item no espaço ("armadura:<malha>", "elmo", "arma:<id>", "reliquia:<uid>", "capsula") ou vazio.
	 *  SlotType: espaço do corpo (cabeca, peito...) ou NAME_None na mochila. */
	void Setup(UEZInventoryWidget* InOwner, const FString& InKey, FName InSlotType, UTexture2D* Icon, const FText& Caption,
		int32 Count, const FLinearColor& Frame, bool bInSelected, float Size);

	const FString& GetKey() const { return Key; }
	FName GetSlotType() const { return SlotType; }
	bool IsEmpty() const { return Key.IsEmpty(); }
	/** Só muda o destaque (sem remontar: o espaço pode estar no meio de um clique/arrasto). */
	void SetSelected(bool bInSelected) { bSelected = bInSelected; ApplyLook(false); }

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseButtonDoubleClick(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual void NativeOnDragDetected(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent, UDragDropOperation*& OutOperation) override;
	virtual bool NativeOnDrop(const FGeometry& InGeometry, const FDragDropEvent& InDragDropEvent, UDragDropOperation* InOperation) override;
	virtual void NativeOnDragEnter(const FGeometry& InGeometry, const FDragDropEvent& InDragDropEvent, UDragDropOperation* InOperation) override;
	virtual void NativeOnDragLeave(const FDragDropEvent& InDragDropEvent, UDragDropOperation* InOperation) override;
	virtual void NativeOnMouseEnter(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual void NativeOnMouseLeave(const FPointerEvent& InMouseEvent) override;

private:
	void ApplyLook(bool bHot);

	TWeakObjectPtr<UEZInventoryWidget> Owner;
	FString Key;
	FName SlotType;
	FLinearColor FrameColor = FLinearColor::Gray;
	bool bSelected = false;
	float SlotSize = 84.f;
	UPROPERTY(Transient) TObjectPtr<UBorder> Frame;
	UPROPERTY(Transient) TObjectPtr<UImage> IconImage;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CaptionText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CountText;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> IconTexture;
	FText CaptionValue;
	int32 CountValue = 0;
};
