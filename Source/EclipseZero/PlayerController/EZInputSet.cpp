#include "PlayerController/EZInputSet.h"

#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"

namespace
{
	UInputAction* MakeAction(UObject* Outer, const TCHAR* Name, EInputActionValueType Type)
	{
		UInputAction* Action = NewObject<UInputAction>(Outer, Name);
		Action->ValueType = Type;
		return Action;
	}

	/** Mapeia uma tecla em um eixo 2D: Swizzle passa o valor para Y, Negate inverte o sinal. */
	void MapAxisKey(UInputMappingContext* Context, UInputAction* Action, const FKey& Key, bool bSwizzle, bool bNegate)
	{
		FEnhancedActionKeyMapping& Mapping = Context->MapKey(Action, Key);
		if (bSwizzle)
		{
			UInputModifierSwizzleAxis* Swizzle = NewObject<UInputModifierSwizzleAxis>(Context);
			Swizzle->Order = EInputAxisSwizzle::YXZ;
			Mapping.Modifiers.Add(Swizzle);
		}
		if (bNegate)
		{
			Mapping.Modifiers.Add(NewObject<UInputModifierNegate>(Context));
		}
	}

	void MapDeadZoneStick(UInputMappingContext* Context, UInputAction* Action, const FKey& Key)
	{
		FEnhancedActionKeyMapping& Mapping = Context->MapKey(Action, Key);
		Mapping.Modifiers.Add(NewObject<UInputModifierDeadZone>(Context));
	}
}

void UEZInputSet::Build()
{
	if (DefaultContext)
	{
		return;
	}

	Move         = MakeAction(this, TEXT("IA_Move"), EInputActionValueType::Axis2D);
	LookMouse    = MakeAction(this, TEXT("IA_LookMouse"), EInputActionValueType::Axis2D);
	LookGamepad  = MakeAction(this, TEXT("IA_LookGamepad"), EInputActionValueType::Axis2D);
	Jump         = MakeAction(this, TEXT("IA_Jump"), EInputActionValueType::Boolean);
	Dodge        = MakeAction(this, TEXT("IA_Dodge"), EInputActionValueType::Boolean);
	Dash         = MakeAction(this, TEXT("IA_Dash"), EInputActionValueType::Boolean);
	Walk         = MakeAction(this, TEXT("IA_Walk"), EInputActionValueType::Boolean);
	ToggleCamera = MakeAction(this, TEXT("IA_ToggleCamera"), EInputActionValueType::Boolean);
	RotateCamera = MakeAction(this, TEXT("IA_RotateCamera"), EInputActionValueType::Axis1D);
	Zoom         = MakeAction(this, TEXT("IA_Zoom"), EInputActionValueType::Axis1D);
	LightAttack  = MakeAction(this, TEXT("IA_LightAttack"), EInputActionValueType::Boolean);
	HeavyAttack  = MakeAction(this, TEXT("IA_HeavyAttack"), EInputActionValueType::Boolean);
	QuickSave    = MakeAction(this, TEXT("IA_QuickSave"), EInputActionValueType::Boolean);
	QuickLoad    = MakeAction(this, TEXT("IA_QuickLoad"), EInputActionValueType::Boolean);
	Inventory    = MakeAction(this, TEXT("IA_Inventory"), EInputActionValueType::Boolean);
	Interact     = MakeAction(this, TEXT("IA_Interact"), EInputActionValueType::Boolean);
	ReturnHome   = MakeAction(this, TEXT("IA_ReturnHome"), EInputActionValueType::Boolean);
	ToggleHelmet = MakeAction(this, TEXT("IA_ToggleHelmet"), EInputActionValueType::Boolean);
	ToggleSword  = MakeAction(this, TEXT("IA_ToggleSword"), EInputActionValueType::Boolean);
	Ability1     = MakeAction(this, TEXT("IA_Ability1"), EInputActionValueType::Boolean);
	Ability2     = MakeAction(this, TEXT("IA_Ability2"), EInputActionValueType::Boolean);
	Ability3     = MakeAction(this, TEXT("IA_Ability3"), EInputActionValueType::Boolean);
	Ability4     = MakeAction(this, TEXT("IA_Ability4"), EInputActionValueType::Boolean);

	DefaultContext = NewObject<UInputMappingContext>(this, TEXT("IMC_EclipseZero_Default"));
	UInputMappingContext* C = DefaultContext;

	// Mover: W/S no eixo Y, A/D no eixo X (mesmo arranjo das setas)
	MapAxisKey(C, Move, EKeys::W, true, false);
	MapAxisKey(C, Move, EKeys::S, true, true);
	MapAxisKey(C, Move, EKeys::D, false, false);
	MapAxisKey(C, Move, EKeys::A, false, true);
	MapAxisKey(C, Move, EKeys::Up, true, false);
	MapAxisKey(C, Move, EKeys::Down, true, true);
	MapAxisKey(C, Move, EKeys::Right, false, false);
	MapAxisKey(C, Move, EKeys::Left, false, true);
	MapDeadZoneStick(C, Move, EKeys::Gamepad_Left2D);

	C->MapKey(LookMouse, EKeys::Mouse2D);
	MapDeadZoneStick(C, LookGamepad, EKeys::Gamepad_Right2D);

	// Pulo: N no teclado, A/✕ no controle (como no jogo web)
	C->MapKey(Jump, EKeys::N);
	C->MapKey(Jump, EKeys::Gamepad_FaceButton_Bottom);

	// Esquiva: L / Espaço, B/○ no controle
	C->MapKey(Dodge, EKeys::L);
	C->MapKey(Dodge, EKeys::SpaceBar);
	C->MapKey(Dodge, EKeys::Gamepad_FaceButton_Right);

	// Dash (novo na versão nativa)
	C->MapKey(Dash, EKeys::LeftAlt);

	// Caminhar segurando Ctrl; no controle o analógico pela metade já caminha
	C->MapKey(Walk, EKeys::LeftControl);

	// Câmera: V alterna isométrica / 3ª pessoa. No controle o botão View é a árvore de habilidades
	// no jogo web, então a troca de câmera no controle fica para a Fase 13 (menu/atalho próprio).
	C->MapKey(ToggleCamera, EKeys::V);

	// Girar a câmera: Z (esquerda) e C (direita); D-pad no controle
	C->MapKey(RotateCamera, EKeys::C);
	MapAxisKey(C, RotateCamera, EKeys::Z, false, true);
	C->MapKey(RotateCamera, EKeys::Gamepad_DPad_Right);
	MapAxisKey(C, RotateCamera, EKeys::Gamepad_DPad_Left, false, true);

	// Aproximar/afastar
	C->MapKey(Zoom, EKeys::MouseWheelAxis);

	// Ataques (README do original: J leve, K pesado; controle RT ou X leve, Y pesado)
	C->MapKey(LightAttack, EKeys::J);
	C->MapKey(LightAttack, EKeys::LeftMouseButton);
	C->MapKey(LightAttack, EKeys::Gamepad_FaceButton_Left);
	C->MapKey(LightAttack, EKeys::Gamepad_RightTrigger);
	C->MapKey(HeavyAttack, EKeys::K);
	C->MapKey(HeavyAttack, EKeys::Gamepad_FaceButton_Top);

	C->MapKey(QuickSave, EKeys::F5);
	C->MapKey(QuickLoad, EKeys::F9);
	C->MapKey(Inventory, EKeys::B);
	C->MapKey(Inventory, EKeys::I);   // inventário: I também (convenção de PC)
	C->MapKey(Interact, EKeys::E);
	C->MapKey(Interact, EKeys::F);
	C->MapKey(ReturnHome, EKeys::T);
	C->MapKey(ToggleHelmet, EKeys::H);
	C->MapKey(ToggleHelmet, EKeys::Gamepad_DPad_Down);
	// Sacar/guardar a espada: R no teclado, direcional ↑ no controle (o golpe com a arma guardada também saca)
	C->MapKey(ToggleSword, EKeys::R);
	C->MapKey(ToggleSword, EKeys::Gamepad_DPad_Up);
	C->MapKey(Ability1, EKeys::One);
	C->MapKey(Ability2, EKeys::Two);
	C->MapKey(Ability3, EKeys::Three);
	C->MapKey(Ability4, EKeys::Four);
}
