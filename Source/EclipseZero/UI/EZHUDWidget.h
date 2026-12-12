// Eclipse Zero · HUD (porta de js/hud.js do jogo original, quadro "HUD EM JOGO" da folha de referência).
//   superior esquerdo  retrato circular do herói (anéis na cor-tema, emblema de nível), VIDA (barra em seta) e
//                      ENERGIA (corte diagonal) com aba, gradiente e marcações, barra fantasma da vida, pulso de
//                      vida baixa, ESQUIVA (recarga), pontos de habilidade e EXP
//   superior direito   radar (N/L/S/O) que gira com a câmera, varredura, inimigos (vermelho, presos à borda quando
//                      longe), moradores (dourado); abaixo, painel com a hora do mundo
//   direita            contador de combo (acertos seguidos)
//   centro             nome da técnica, mensagens, aviso de interação e a tela de queda (textos UMG)
// Painéis e barras são desenhados em NativePaint (primitivas do Slate), como o canvas do original. Ainda não há:
// losangos das habilidades (o sistema de poderes não foi portado), memórias e painel de missão (sem sistema no Unreal).

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Combat/EZCombatTypes.h"
#include "EZHUDWidget.generated.h"

class UTextBlock;
class UTexture2D;
class UEZCombatComponent;

UCLASS()
class ECLIPSEZERO_API UEZHUDWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintCallable, Category = "EZ|HUD")
	void ShowMessage(const FText& Text, FLinearColor Color, float Seconds = 2.5f);

	UFUNCTION(BlueprintCallable, Category = "EZ|HUD")
	void ShowAttackName(const FText& Name);

	/** Acertos seguidos agora (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|HUD")
	int32 GetComboCount() const { return ComboCount; }

	/** Desenha a HUD num render target (fundo transparente) para testes: funciona com a janela do editor minimizada,
	 *  quando o viewport não desenha e o 'Shot' não grava nada. Tools/Testes/foto_hud.py. */
	UFUNCTION(BlueprintCallable, Category = "EZ|HUD")
	class UTextureRenderTarget2D* RenderToTarget(int32 Width = 1920, int32 Height = 1080);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
		FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	UTextBlock* MakeText(const FName& Name, int32 Size, const FLinearColor& Color, int32 LetterSpacing = 0);

	UFUNCTION()
	void HandleHitLanded(const FEZHitResult& Hit);

	void PaintVitals(struct FEZHudPainter& P) const;
	void PaintRadar(struct FEZHudPainter& P) const;
	void PaintCombo(struct FEZHudPainter& P) const;

	UPROPERTY(Transient) TObjectPtr<UTextBlock> AttackText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MessageText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DeathText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PromptText;

	/** Retrato do herói na HUD (UEZHeroDefinition::HudPortrait). */
	UPROPERTY(Transient) TObjectPtr<UTexture2D> PortraitTexture;
	FSlateBrush PortraitBrush;

	TWeakObjectPtr<UEZCombatComponent> BoundCombat;

	// Estado lido no NativeTick (o NativePaint é const)
	struct FBlip { FVector2f Radar; bool bOut; float Angle; int32 Kind; };   // Kind 0 inimigo, 1 morador
	TArray<FBlip> Blips;
	float BlipTimer = 0.f;
	FText HeroLine;
	FText ClockLine;
	FLinearColor Theme = FLinearColor(0.18f, 0.55f, 1.f);
	float Health = 1.f, MaxHealth = 1.f, GhostHealth = 1.f, Energy = 0.f, MaxEnergy = 100.f;
	float DodgeReady = 1.f, XPFrac = 0.f, HurtT = 0.f, XPFlash = 0.f;
	int32 Level = 1, XP = 0, XPNext = 1, SkillPoints = 0;
	bool bDead = false;
	float HeroYawOnRadar = 0.f;     // seta do herói no centro do radar (rad, 0 = para cima)
	float CameraYawRad = 0.f;
	int32 ComboCount = 0;
	float ComboTimer = 0.f;
	float ComboPop = 0.f;
	double Time = 0.0;

	float MessageTimer = 0.f;
	float AttackTimer = 0.f;
};
