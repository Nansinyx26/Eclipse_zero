// Eclipse Zero · Conjunto padrão de ações do Enhanced Input.
// As teclas seguem os controles do jogo web original (README, seção Controles):
//   WASD/setas mover · N pulo · L/Espaço esquiva · V câmera isométrica/3ª pessoa ·
//   Z/C girar a câmera · roda aproximar/afastar.
// Ações novas da versão nativa: Ctrl (segurar) caminhar · Alt dash · mouse olhar na 3ª pessoa.
// As ações são criadas em tempo de execução; quando houver a tela de remapeamento (Fase 13)
// elas passam a vir de assets InputAction/InputMappingContext com estes mesmos nomes.

#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "EZInputSet.generated.h"

class UInputAction;
class UInputMappingContext;

UCLASS()
class ECLIPSEZERO_API UEZInputSet : public UObject
{
	GENERATED_BODY()

public:
	/** Cria as ações e o contexto padrão. Chamado uma vez pelo controlador. */
	void Build();

	UPROPERTY(Transient) TObjectPtr<UInputMappingContext> DefaultContext;

	UPROPERTY(Transient) TObjectPtr<UInputAction> Move;          // Axis2D
	UPROPERTY(Transient) TObjectPtr<UInputAction> LookMouse;     // Axis2D (só 3ª pessoa)
	UPROPERTY(Transient) TObjectPtr<UInputAction> LookGamepad;   // Axis2D (3ª pessoa; na isométrica gira a câmera)
	UPROPERTY(Transient) TObjectPtr<UInputAction> Jump;          // Bool
	UPROPERTY(Transient) TObjectPtr<UInputAction> Dodge;         // Bool
	UPROPERTY(Transient) TObjectPtr<UInputAction> Dash;          // Bool
	UPROPERTY(Transient) TObjectPtr<UInputAction> Walk;          // Bool (segurar)
	UPROPERTY(Transient) TObjectPtr<UInputAction> ToggleCamera;  // Bool
	UPROPERTY(Transient) TObjectPtr<UInputAction> RotateCamera;  // Axis1D (Z = -1, C = +1)
	UPROPERTY(Transient) TObjectPtr<UInputAction> Zoom;          // Axis1D (roda do mouse)
	UPROPERTY(Transient) TObjectPtr<UInputAction> LightAttack;   // Bool: J / botão esquerdo / X·□ / RT·R2
	UPROPERTY(Transient) TObjectPtr<UInputAction> HeavyAttack;   // Bool: K / Y·△ (segurar = carregado)
	UPROPERTY(Transient) TObjectPtr<UInputAction> QuickSave;     // Bool: F5 (novo na versão nativa)
	UPROPERTY(Transient) TObjectPtr<UInputAction> QuickLoad;     // Bool: F9 (novo na versão nativa)
	UPROPERTY(Transient) TObjectPtr<UInputAction> Inventory;     // Bool: B (mochila, como no mundo aberto do original)
	UPROPERTY(Transient) TObjectPtr<UInputAction> Interact;      // Bool: E / F (conversar, abrir baú)
	UPROPERTY(Transient) TObjectPtr<UInputAction> ReturnHome;    // Bool: T (Retorno à Aurora, botão AURORA do original)
	UPROPERTY(Transient) TObjectPtr<UInputAction> ToggleSword;   // Bool: R / direcional ↑ (sacar/guardar a espada)
	UPROPERTY(Transient) TObjectPtr<UInputAction> ToggleHelmet;  // Bool: H (colocar/tirar o elmo, Kael v2)
	UPROPERTY(Transient) TObjectPtr<UInputAction> Ability1;      // Bool: 1 Corte Arcano
	UPROPERTY(Transient) TObjectPtr<UInputAction> Ability2;      // Bool: 2 Lâmina Dimensional
	UPROPERTY(Transient) TObjectPtr<UInputAction> Ability3;      // Bool: 3 Explosão Arcana
	UPROPERTY(Transient) TObjectPtr<UInputAction> Ability4;      // Bool: 4 Avanço Dimensional
};
