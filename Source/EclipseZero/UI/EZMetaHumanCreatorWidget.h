// Eclipse Zero · Criador de personagem com MetaHuman (personalização em runtime, não o editor do Creator):
// CORPO (base, altura, porte), ROSTO (7 traços), OLHOS, PELE, CABELO (estilo e cor), SOBRANCELHAS, BARBA (barba,
// bigode, cor), ROUPA (cor e detalhe) e CLASSE. Cada mudança aparece na hora no estúdio; SALVAR grava o perfil.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "MetaHuman/EZMetaHumanTypes.h"
#include "EZMetaHumanCreatorWidget.generated.h"

class AEZMetaHumanStudio;
class UEditableTextBox;
class UTextBlock;
class UVerticalBox;

UCLASS()
class ECLIPSEZERO_API UEZMetaHumanCreatorWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Abre o criador: cria o estúdio, a tela e passa a câmera para o estúdio. Menu = widget a esconder e devolver. */
	static UEZMetaHumanCreatorWidget* Open(APlayerController* PC, UUserWidget* Menu);

	/** Botões (também usados pelos testes): cat_<n>, mais_<campo>, menos_<campo>, girar_mais, girar_menos,
	 *  zoom_<n>, pose, aleatorio, salvar, voltar. */
	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	void HandleButton(FName Payload);

	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	void SetCharacterName(const FString& Name);

	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	FEZMetaHumanProfile GetProfile() const { return Profile; }

	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	AEZMetaHumanStudio* GetStudio() const { return Studio; }

	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	FText GetMessage() const;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override;
	virtual FReply NativeOnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event) override;
	virtual FReply NativeOnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event) override;
	virtual FReply NativeOnMouseWheel(const FGeometry& Geometry, const FPointerEvent& Event) override;

private:
	void Refresh();
	void Apply();
	void Step(const FString& Field, int32 Dir);
	FText FieldValue(const FString& Field) const;
	FText FieldLabel(const FString& Field) const;
	UFUNCTION() void OnNameChanged(const FText& Text);

	UPROPERTY(Transient) TObjectPtr<AEZMetaHumanStudio> Studio;
	UPROPERTY(Transient) TObjectPtr<UUserWidget> MenuWidget;
	UPROPERTY(Transient) TObjectPtr<AActor> PreviousViewTarget;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> Rows;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> Categories;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Info;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Status;
	UPROPERTY(Transient) TObjectPtr<UEditableTextBox> NameBox;

	FEZMetaHumanProfile Profile;
	int32 Category = 0;
	bool bDragging = false;
	FText Message;
};
