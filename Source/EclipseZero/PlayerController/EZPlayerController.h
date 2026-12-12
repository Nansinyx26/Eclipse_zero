// Eclipse Zero · Controlador do jogador: contexto de entrada, HUD e salvamento rápido.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "EZPlayerController.generated.h"

class UEZHUDWidget;
class UEZInputSet;
struct FInputActionValue;

UCLASS()
class ECLIPSEZERO_API AEZPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	/** Ações de entrada do jogo (criadas na primeira chamada). */
	UEZInputSet* GetInputSet();

	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void ShowMessage(const FText& Text, FLinearColor Color, float Seconds = 2.5f);

	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void ShowAttackName(const FText& Name);

	UFUNCTION(BlueprintCallable, Category = "EZ|Save")
	bool QuickSave();

	UFUNCTION(BlueprintCallable, Category = "EZ|Save")
	bool QuickLoad();

	UFUNCTION(BlueprintPure, Category = "EZ|UI")
	UEZHUDWidget* GetHUDWidget() const { return HUDWidget; }

	/** Conversa com um morador (interface de diálogo, cursor, morador parado olhando o herói). */
	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void OpenDialogue(class AEZNpcCharacter* Npc);

	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void CloseDialogue();

	UFUNCTION(BlueprintPure, Category = "EZ|UI")
	class UEZDialogueWidget* GetDialogueWidget() const { return DialogueWidget; }

	/** Loja do mercador (aberta pela conversa). */
	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void OpenShop(class AEZNpcCharacter* Merchant);

	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void CloseShop();

	UFUNCTION(BlueprintPure, Category = "EZ|UI")
	class UEZShopWidget* GetShopWidget() const { return ShopWidget; }

	/** Painel de viagem rápida (aberto pelo portal). */
	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void OpenTravel(class AEZPortal* From);

	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void CloseTravel();

	UFUNCTION(BlueprintPure, Category = "EZ|UI")
	class UEZTravelWidget* GetTravelWidget() const { return TravelWidget; }

	/** Relógio do mundo (testes e menus): define/lê a hora (0–24). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Time")
	void SetWorldHour(float Hour);

	UFUNCTION(BlueprintPure, Category = "EZ|Time")
	float GetWorldHour() const;

	/** Abre/fecha a mochila (tecla B). */
	UFUNCTION(BlueprintCallable, Category = "EZ|UI")
	void ToggleInventory();

	UFUNCTION(BlueprintPure, Category = "EZ|UI")
	class UEZInventoryWidget* GetInventoryWidget() const { return InventoryWidget; }

protected:
	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;

private:
	void Input_QuickSave(const FInputActionValue& Value);
	void Input_QuickLoad(const FInputActionValue& Value);
	void Input_Inventory(const FInputActionValue& Value);

	UPROPERTY(Transient)
	TObjectPtr<class UEZInventoryWidget> InventoryWidget;

	UPROPERTY(Transient)
	TObjectPtr<class UEZDialogueWidget> DialogueWidget;

	UPROPERTY(Transient)
	TObjectPtr<class AEZNpcCharacter> DialogueNpc;

	UPROPERTY(Transient)
	TObjectPtr<class UEZShopWidget> ShopWidget;

	UPROPERTY(Transient)
	TObjectPtr<class UEZTravelWidget> TravelWidget;

	UPROPERTY(Transient)
	TObjectPtr<UEZInputSet> InputSet;

	UPROPERTY(Transient)
	TObjectPtr<UEZHUDWidget> HUDWidget;

	UPROPERTY(Transient)
	TObjectPtr<class UEZAbilityBarWidget> AbilityBar;
};
