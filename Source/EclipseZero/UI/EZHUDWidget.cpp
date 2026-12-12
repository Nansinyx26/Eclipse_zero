#include "UI/EZHUDWidget.h"

#include "Abilities/EZProgressionComponent.h"
#include "Blueprint/WidgetTree.h"
#include "Camera/PlayerCameraManager.h"
#include "Characters/EZEnemyCharacter.h"
#include "Characters/EZHeroCharacter.h"
#include "Characters/EZHeroDefinition.h"
#include "Characters/EZNpcCharacter.h"
#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatComponent.h"
#include "Combat/EZCombatStatics.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Slate/WidgetRenderer.h"
#include "EngineUtils.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "WorldSystem/EZInteractable.h"
#include "WorldSystem/EZWorldClock.h"

// ---------------------------------------------------------------------------------------------------------------
// Medidas e cores do original (js/hud.js: HUDV, PAL de js/config.js). Unidades do canvas do original; a escala S
// converte para a tela (altura / 720).
namespace EZHud
{
	constexpr float px = 60, py = 64, pr = 40, x = 112, tab = 64, hpY = 28, hpH = 20, hpW = 304, hpTip = 12;
	constexpr float enY = 54, enH = 13, enW = 236, enTip = 8, right = 446, bottom = 124;
	constexpr float RadarR = 62.f;
	constexpr float RadarRange = 4000.f;     // cm do centro à borda
	constexpr float ComboWindow = 2.0f;

	inline FLinearColor Rgb(int32 R, int32 G, int32 B, float A = 1.f) { return FLinearColor(FColor(R, G, B)).CopyWithNewOpacity(A); }
	inline FLinearColor Hex(uint32 H, float A = 1.f) { return Rgb((H >> 16) & 255, (H >> 8) & 255, H & 255, A); }
}

// Desenho em unidades do original, relativo a uma origem O (local do widget)
struct FEZHudPainter
{
	FSlateWindowElementList& Out;
	const FGeometry& G;
	int32 Layer;
	FSlateResourceHandle White;
	float S = 1.f;
	FVector2f O = FVector2f::ZeroVector;

	FVector2f L(float X, float Y) const { return O + FVector2f(X, Y) * S; }
	FVector2f L(const FVector2f& P) const { return L(P.X, P.Y); }

	void Mesh(const TArray<FVector2f>& Pts, const TArray<FLinearColor>& Cols, const TArray<SlateIndex>& Idx,
		const FSlateResourceHandle* Res = nullptr, const TArray<FVector2f>* UVs = nullptr)
	{
		if (Pts.Num() < 3 || Idx.Num() < 3)
		{
			return;
		}
		const FSlateRenderTransform& RT = G.GetAccumulatedRenderTransform();
		TArray<FSlateVertex> V;
		V.Reserve(Pts.Num());
		for (int32 i = 0; i < Pts.Num(); ++i)
		{
			const FVector2f UV = UVs ? (*UVs)[i] : FVector2f(0.5f, 0.5f);
			V.Add(FSlateVertex::Make(RT, L(Pts[i]), UV, Cols[FMath::Min(i, Cols.Num() - 1)].ToFColor(true)));
		}
		FSlateDrawElement::MakeCustomVerts(Out, ++Layer, Res ? *Res : White, V, Idx, nullptr, 0, 0);
	}
	// Polígono convexo (leque a partir do 1º ponto)
	void Poly(const TArray<FVector2f>& Pts, const TArray<FLinearColor>& Cols)
	{
		TArray<SlateIndex> I;
		for (int32 i = 1; i + 1 < Pts.Num(); ++i)
		{
			I.Append({0, static_cast<SlateIndex>(i), static_cast<SlateIndex>(i + 1)});
		}
		Mesh(Pts, Cols, I);
	}
	void Rect(float X, float Y, float W, float H, const FLinearColor& C)
	{
		if (W > 0.f && H > 0.f)
		{
			Poly({{X, Y}, {X + W, Y}, {X + W, Y + H}, {X, Y + H}}, {C});
		}
	}
	// Recorte de polígono convexo pelo semiplano N·P <= D (Sutherland–Hodgman)
	static TArray<FVector2f> Clip(const TArray<FVector2f>& In, const FVector2f& N, float D)
	{
		TArray<FVector2f> R;
		for (int32 i = 0; i < In.Num(); ++i)
		{
			const FVector2f A = In[i], B = In[(i + 1) % In.Num()];
			const float da = FVector2f::DotProduct(N, A) - D, db = FVector2f::DotProduct(N, B) - D;
			if (da <= 0.f)
			{
				R.Add(A);
			}
			if ((da < 0.f) != (db < 0.f) && !FMath::IsNearlyEqual(da, db))
			{
				R.Add(A + (B - A) * (da / (da - db)));
			}
		}
		return R;
	}
	// Polígono preenchido com gradiente horizontal C0 (em X0) -> C1 (em X1)
	void PolyH(const TArray<FVector2f>& Pts, float X0, float X1, const FLinearColor& C0, const FLinearColor& C1)
	{
		TArray<FLinearColor> C;
		for (const FVector2f& P : Pts)
		{
			C.Add(FMath::Lerp(C0, C1, FMath::Clamp((P.X - X0) / FMath::Max(1.f, X1 - X0), 0.f, 1.f)));
		}
		Poly(Pts, C);
	}
	void Lines(const TArray<FVector2f>& Pts, const FLinearColor& C, float Thick = 1.f, bool bClosed = false)
	{
		TArray<FVector2f> P;
		for (const FVector2f& Q : Pts)
		{
			P.Add(L(Q));
		}
		if (bClosed && P.Num() > 0)
		{
			const FVector2f First = P[0];   // cópia: Add(P[0]) referencia o próprio array, que pode realocar (crash)
			P.Add(First);
		}
		++Layer;
		FSlateDrawElement::MakeLines(Out, Layer, G.ToPaintGeometry(), P, ESlateDrawEffect::None, C, true, Thick * S);
	}
	void LinesGrad(const FVector2f& A, const FVector2f& B, const FLinearColor& CA, const FLinearColor& CB, float Thick = 1.f)
	{
		++Layer;
		FSlateDrawElement::MakeLines(Out, Layer, G.ToPaintGeometry(), TArray<FVector2f>{L(A), L(B)}, TArray<FLinearColor>{CA, CB},
			ESlateDrawEffect::None, FLinearColor::White, true, Thick * S);
	}
	static TArray<FVector2f> CirclePts(float Cx, float Cy, float R, int32 N = 40, float A0 = 0.f, float A1 = 2.f * PI)
	{
		TArray<FVector2f> P;
		for (int32 i = 0; i <= N; ++i)
		{
			const float A = FMath::Lerp(A0, A1, static_cast<float>(i) / N);
			P.Add(FVector2f(Cx + FMath::Cos(A) * R, Cy + FMath::Sin(A) * R));
		}
		return P;
	}
	void Disc(float Cx, float Cy, float R, const FLinearColor& Center, const FLinearColor& Edge, int32 N = 40)
	{
		TArray<FVector2f> P = {FVector2f(Cx, Cy)};
		P.Append(CirclePts(Cx, Cy, R, N));
		TArray<FLinearColor> C = {Center};
		for (int32 i = 1; i < P.Num(); ++i)
		{
			C.Add(Edge);
		}
		Poly(P, C);
	}
	// Coroa entre R0 e R1 (gradiente de dentro para fora)
	void Ring(float Cx, float Cy, float R0, float R1, const FLinearColor& C0, const FLinearColor& C1, int32 N = 40)
	{
		TArray<FVector2f> P;
		TArray<FLinearColor> C;
		TArray<SlateIndex> I;
		for (int32 i = 0; i <= N; ++i)
		{
			const float A = 2.f * PI * i / N;
			const FVector2f D(FMath::Cos(A), FMath::Sin(A));
			P.Add(FVector2f(Cx, Cy) + D * R0);
			P.Add(FVector2f(Cx, Cy) + D * R1);
			C.Append({C0, C1});
			if (i < N)
			{
				const SlateIndex a = i * 2, b = a + 2;
				I.Append({a, static_cast<SlateIndex>(a + 1), static_cast<SlateIndex>(b + 1), a, static_cast<SlateIndex>(b + 1), b});
			}
		}
		Mesh(P, C, I);
	}
	void Circle(float Cx, float Cy, float R, const FLinearColor& C, float Thick = 1.f) { Lines(CirclePts(Cx, Cy, R, 48), C, Thick); }
	void Arc(float Cx, float Cy, float R, float A0, float A1, const FLinearColor& C, float Thick = 1.f) { Lines(CirclePts(Cx, Cy, R, 16, A0, A1), C, Thick); }
	void Diamond(float Cx, float Cy, float D, const FLinearColor& C) { Poly({{Cx, Cy - D}, {Cx + D, Cy}, {Cx, Cy + D}, {Cx - D, Cy}}, {C}); }
	static TArray<FVector2f> TechPanel(float X, float Y, float W, float H, float Ch)
	{
		return {{X + Ch, Y}, {X + W, Y}, {X + W, Y + H - Ch}, {X + W - Ch, Y + H}, {X, Y + H}, {X, Y + Ch}};
	}
	static TArray<FVector2f> BarShape(float X, float Y, float W, float H, float Tip, bool bArrow)
	{
		if (bArrow)
		{
			return {{X, Y}, {X + W - Tip, Y}, {X + W, Y + H * 0.5f}, {X + W - Tip, Y + H}, {X, Y + H}};
		}
		return {{X, Y}, {X + W, Y}, {X + W - Tip, Y + H}, {X, Y + H}};
	}
	FSlateFontInfo Font(float Size, bool bBold, int32 Spacing = 0, bool bOutline = false) const
	{
		FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", FMath::Max(6, FMath::RoundToInt(Size * S * 0.8f)));
		F.LetterSpacing = Spacing;
		if (bOutline)
		{
			F.OutlineSettings.OutlineSize = FMath::Max(1, FMath::RoundToInt(S));
			F.OutlineSettings.OutlineColor = FLinearColor(0.f, 0.f, 0.f, 0.7f);
		}
		return F;
	}
	float TextWidth(const FString& T, const FSlateFontInfo& F) const
	{
		return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F).X / S;
	}
	// Texto com a linha de base no meio em (X, Y); Align 0 = esquerda, 1 = centro
	void Text(const FString& T, float X, float Y, const FSlateFontInfo& F, const FLinearColor& C, int32 Align = 0)
	{
		const FVector2D Sz = FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F);
		const FVector2f Pos = L(X, Y) - FVector2f(Align == 1 ? Sz.X * 0.5f : 0.f, Sz.Y * 0.5f);
		++Layer;
		FSlateDrawElement::MakeText(Out, Layer, G.ToPaintGeometry(FVector2f(Sz), FSlateLayoutTransform(Pos)), T, F, ESlateDrawEffect::None, C);
	}
};

// ---------------------------------------------------------------------------------------------------------------

UTextBlock* UEZHUDWidget::MakeText(const FName& Name, int32 Size, const FLinearColor& Color, int32 LetterSpacing)
{
	UTextBlock* Text = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), Name);
	FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("Bold", Size);
	F.LetterSpacing = LetterSpacing;
	F.OutlineSettings.OutlineSize = 1;
	F.OutlineSettings.OutlineColor = FLinearColor(0.f, 0.02f, 0.06f, 0.85f);
	Text->SetFont(F);
	Text->SetColorAndOpacity(FSlateColor(Color));
	Text->SetShadowOffset(FVector2D(0.f, 2.f));
	Text->SetShadowColorAndOpacity(FLinearColor(0.05f, 0.25f, 0.8f, 0.45f));
	Text->SetJustification(ETextJustify::Center);
	return Text;
}

TSharedRef<SWidget> UEZHUDWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
		WidgetTree->RootWidget = Root;
		auto AddCentered = [Root](UTextBlock* Text, float AnchorY)
		{
			UCanvasPanelSlot* CSlot = Root->AddChildToCanvas(Text);
			CSlot->SetAnchors(FAnchors(0.5f, AnchorY));
			CSlot->SetAlignment(FVector2D(0.5f, 0.5f));
			CSlot->SetAutoSize(true);
		};
		// Nome da técnica (letreiro no alto, azul-claro do original: PAL.accentHi)
		AttackText = MakeText(TEXT("AttackText"), 26, EZHud::Hex(0xa8d8ff), 260);
		AddCentered(AttackText, 0.17f);
		MessageText = MakeText(TEXT("MessageText"), 20, FLinearColor::White, 80);
		AddCentered(MessageText, 0.8f);
		DeathText = MakeText(TEXT("DeathText"), 44, EZHud::Hex(0xff2e55), 400);
		DeathText->SetText(NSLOCTEXT("EZ", "Fallen", "VOCÊ CAIU"));
		DeathText->SetVisibility(ESlateVisibility::Collapsed);
		AddCentered(DeathText, 0.45f);
		PromptText = MakeText(TEXT("PromptText"), 17, EZHud::Hex(0xffd47a), 60);
		AddCentered(PromptText, 0.68f);
	}
	return Super::RebuildWidget();
}

void UEZHUDWidget::ShowMessage(const FText& Text, FLinearColor Color, float Seconds)
{
	if (MessageText)
	{
		MessageText->SetText(Text);
		MessageText->SetColorAndOpacity(FSlateColor(Color));
		MessageText->SetRenderOpacity(1.f);
		MessageTimer = Seconds;
	}
}

void UEZHUDWidget::ShowAttackName(const FText& Name)
{
	if (AttackText && !Name.IsEmpty())
	{
		AttackText->SetText(Name.ToUpper());
		AttackText->SetRenderOpacity(1.f);
		AttackTimer = 1.1f;
	}
}

UTextureRenderTarget2D* UEZHUDWidget::RenderToTarget(int32 Width, int32 Height)
{
	UTextureRenderTarget2D* RT = NewObject<UTextureRenderTarget2D>(this);
	RT->RenderTargetFormat = RTF_RGBA8_SRGB;
	RT->ClearColor = FLinearColor::Transparent;
	RT->InitAutoFormat(Width, Height);
	RT->UpdateResourceImmediate(true);
	// Desenha uma CÓPIA com o mesmo estado: pôr o widget do viewport em outro renderizador o tiraria da tela
	UEZHUDWidget* Copy = CreateWidget<UEZHUDWidget>(GetOwningPlayer(), GetClass());
	if (!Copy)
	{
		return nullptr;
	}
	TSharedRef<SWidget> Slate = Copy->TakeWidget();
	Copy->PortraitTexture = PortraitTexture;
	Copy->PortraitBrush = PortraitBrush;
	Copy->Blips = Blips;
	Copy->HeroLine = HeroLine;
	Copy->ClockLine = ClockLine;
	Copy->Theme = Theme;
	Copy->Health = Health; Copy->MaxHealth = MaxHealth; Copy->GhostHealth = GhostHealth;
	Copy->Energy = Energy; Copy->MaxEnergy = MaxEnergy; Copy->DodgeReady = DodgeReady;
	Copy->XPFrac = XPFrac; Copy->HurtT = HurtT; Copy->XPFlash = XPFlash;
	Copy->Level = Level; Copy->XP = XP; Copy->XPNext = XPNext; Copy->SkillPoints = SkillPoints;
	Copy->HeroYawOnRadar = HeroYawOnRadar; Copy->CameraYawRad = CameraYawRad;
	Copy->ComboCount = ComboCount; Copy->ComboTimer = ComboTimer; Copy->Time = Time;
	if (AttackText && Copy->AttackText)
	{
		Copy->AttackText->SetText(AttackText->GetText());
		Copy->AttackText->SetRenderOpacity(AttackText->GetRenderOpacity());
	}
	FWidgetRenderer Renderer(true, false);
	Renderer.DrawWidget(RT, Slate, FVector2D(Width, Height), 0.f);   // a exportação do alvo já espera a GPU
	return RT;
}

void UEZHUDWidget::HandleHitLanded(const FEZHitResult& Hit)
{
	++ComboCount;
	ComboTimer = EZHud::ComboWindow;
	ComboPop = 1.f;
}

void UEZHUDWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Time += InDeltaTime;
	MessageTimer -= InDeltaTime;
	AttackTimer -= InDeltaTime;
	if (MessageText) MessageText->SetRenderOpacity(FMath::Clamp(MessageTimer / 0.5f, 0.f, 1.f));
	if (AttackText) AttackText->SetRenderOpacity(FMath::Clamp(AttackTimer / 0.4f, 0.f, 1.f));
	HurtT = FMath::Max(0.f, HurtT - InDeltaTime);
	XPFlash = FMath::Max(0.f, XPFlash - InDeltaTime);
	ComboPop = FMath::Max(0.f, ComboPop - InDeltaTime * 4.f);
	ComboTimer -= InDeltaTime;
	if (ComboTimer <= 0.f)
	{
		ComboCount = 0;
	}

	AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwningPlayerPawn());
	if (!Hero)
	{
		return;
	}
	// Combo: conta os acertos do combate do herói (refaz a ligação se o herói mudou)
	if (UEZCombatComponent* Combat = Hero->GetCombat(); Combat && BoundCombat.Get() != Combat)
	{
		if (UEZCombatComponent* Old = BoundCombat.Get())
		{
			Old->OnHitLanded.RemoveDynamic(this, &UEZHUDWidget::HandleHitLanded);
		}
		Combat->OnHitLanded.AddDynamic(this, &UEZHUDWidget::HandleHitLanded);
		BoundCombat = Combat;
	}
	if (const UEZHeroDefinition* Def = Hero->GetHeroDefinition())
	{
		HeroLine = FText::FromString(FString::Printf(TEXT("%s · %s"), *Def->DisplayName.ToString(), *Def->Title.ToString())).ToUpper();
		Theme = Def->ThemeColor;
		UTexture2D* Tex = Def->HudPortrait.LoadSynchronous();
		if (Tex != PortraitTexture)
		{
			PortraitTexture = Tex;
			PortraitBrush.SetResourceObject(Tex);
			PortraitBrush.ImageSize = FVector2f(256.f, 256.f);
		}
	}
	if (const UEZAttributeComponent* Attr = Hero->GetAttributes())
	{
		if (Attr->Health < Health - 0.5f)
		{
			HurtT = 0.35f;
		}
		Health = Attr->Health;
		MaxHealth = FMath::Max(1.f, Attr->MaxHealth);
		Energy = Attr->Energy;
		MaxEnergy = FMath::Max(1.f, Attr->MaxEnergy);
		bDead = Attr->IsDead();
		// Barra fantasma: fica parada um instante e desce até a vida atual
		GhostHealth = GhostHealth > Health ? FMath::Max(Health, GhostHealth - MaxHealth * 0.45f * InDeltaTime) : Health;
		DeathText->SetVisibility(bDead ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	}
	DodgeReady = Hero->GetDodgeReadyFraction();
	if (const UEZProgressionComponent* Prog = Hero->GetProgression())
	{
		if (Prog->XP > XP && Prog->Level == Level)
		{
			XPFlash = 0.5f;
		}
		Level = Prog->Level;
		XP = Prog->XP;
		XPNext = UEZProgressionComponent::XpToNext(Prog->Level);
		XPFrac = Prog->GetXPFraction();
		SkillPoints = Prog->SkillPoints;
	}
	if (const UEZWorldClockSubsystem* Clock = GetWorld() ? GetWorld()->GetSubsystem<UEZWorldClockSubsystem>() : nullptr)
	{
		ClockLine = Clock->GetClockText().ToUpper();   // já traz a fase ("10:00 · DIA")
	}
	if (PromptText)
	{
		const AActor* Target = Hero->FindBestInteractable();
		PromptText->SetText(Target ? IEZInteractable::Execute_GetInteractPrompt(Target) : FText::GetEmpty());
	}

	// Radar: "para cima" = para onde a câmera olha
	const APlayerController* PC = GetOwningPlayer();
	const float CamYaw = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraRotation().Yaw : Hero->GetActorRotation().Yaw;
	CameraYawRad = FMath::DegreesToRadians(CamYaw);
	const FVector2f Fwd(FMath::Cos(CameraYawRad), FMath::Sin(CameraYawRad));
	const FVector2f Right(-Fwd.Y, Fwd.X);
	auto ToRadar = [&](const FVector2f& D) { return FVector2f(FVector2f::DotProduct(D, Right), -FVector2f::DotProduct(D, Fwd)); };
	const FVector HF = Hero->GetActorForwardVector();
	const FVector2f HR = ToRadar(FVector2f(HF.X, HF.Y));
	HeroYawOnRadar = FMath::Atan2(HR.Y, HR.X);

	BlipTimer -= InDeltaTime;
	if (BlipTimer <= 0.f && GetWorld())
	{
		BlipTimer = 0.1f;
		Blips.Reset();
		const FVector HP = Hero->GetActorLocation();
		const float Scale = (EZHud::RadarR - 6.f) / EZHud::RadarRange;
		auto Add = [&](const FVector& W, int32 Kind)
		{
			FVector2f V = ToRadar(FVector2f(W.X - HP.X, W.Y - HP.Y)) * Scale;
			const float Len = V.Size(), Max = EZHud::RadarR - 6.f;
			const bool bOut = Len > Max;
			if (bOut && Kind != 0)
			{
				return;          // moradores só por perto
			}
			if (bOut)
			{
				V *= Max / Len;
			}
			Blips.Add({V, bOut, FMath::Atan2(V.Y, V.X), Kind});
		};
		for (TActorIterator<AEZEnemyCharacter> It(GetWorld()); It; ++It)
		{
			const UEZAttributeComponent* A = UEZCombatStatics::GetAttributes(*It);
			if (A && !A->IsDead() && FVector::Dist2D(It->GetActorLocation(), HP) < EZHud::RadarRange * 3.f)
			{
				Add(It->GetActorLocation(), 0);
			}
		}
		for (TActorIterator<AEZNpcCharacter> It(GetWorld()); It; ++It)
		{
			Add(It->GetActorLocation(), 1);
		}
	}
}

int32 UEZHUDWidget::NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
	FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const
{
	if (!GetOwningPlayerPawn())
	{
		return Super::NativePaint(Args, AllottedGeometry, MyCullingRect, OutDrawElements, LayerId, InWidgetStyle, bParentEnabled);
	}
	const FVector2f Size = FVector2f(AllottedGeometry.GetLocalSize());
	FEZHudPainter P{OutDrawElements, AllottedGeometry, LayerId,
		FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"))};
	P.S = FMath::Clamp(Size.Y / 720.f, 0.6f, 2.5f) * 0.95f;

	P.O = FVector2f(8.f, 8.f) * P.S;
	PaintVitals(P);
	P.O = FVector2f(Size.X - (2.f * EZHud::RadarR + 70.f) * P.S, 6.f * P.S);
	PaintRadar(P);
	P.O = FVector2f(Size.X - 220.f * P.S, Size.Y * 0.38f);
	PaintCombo(P);

	return Super::NativePaint(Args, AllottedGeometry, MyCullingRect, OutDrawElements, P.Layer + 1, InWidgetStyle, bParentEnabled);
}

// ------------------------------------------------------------------------------- retrato, vida, energia
void UEZHUDWidget::PaintVitals(FEZHudPainter& P) const
{
	using namespace EZHud;
	const float Tm = static_cast<float>(Time);
	const FLinearColor Ink = Rgb(3, 6, 14, 0.86f);
	// Placa escura que some à direita
	P.Poly({{px, 4}, {right, 4}, {right - 32, bottom - 2}, {px, bottom - 2}},
		{Rgb(3, 7, 16, 0.72f), Rgb(3, 7, 16, 0.f), Rgb(3, 7, 16, 0.05f), Rgb(3, 7, 16, 0.72f)});
	P.LinesGrad({x - 10, 4}, {right, 4}, Rgb(120, 180, 255, 0.6f), Rgb(120, 180, 255, 0.f));

	auto Frame = [&](float Y, float W, float H, float Tip, bool bArrow, const TCHAR* Label, const FLinearColor& C, const FLinearColor& TabFill, const FLinearColor& LabelC)
	{
		P.Poly(FEZHudPainter::BarShape(x, Y, W, H, Tip, bArrow), {Ink});
		P.Rect(x, Y, tab, H, TabFill);
		P.Rect(x + tab, Y, 1, H, C.CopyWithNewOpacity(0.7f));
		P.Lines(FEZHudPainter::BarShape(x, Y, W, H, Tip, bArrow), C.CopyWithNewOpacity(0.85f), 1.2f, true);
		P.PolyH({{x - 12, Y + H + 3}, {x + W - 16, Y + H + 3}, {x + W - 20, Y + H + 4.5f}, {x - 12, Y + H + 4.5f}}, x - 12, x + W,
			C.CopyWithNewOpacity(0.7f), C.CopyWithNewOpacity(0.f));
		P.Text(Label, x + 7, Y + H * 0.5f + 0.5f, P.Font(H > 15 ? 11.f : 9.5f, true, 150), LabelC);
	};
	// Preenchimento: gradiente, faixa clara em cima e marcações a cada 10%
	auto Fill = [&](float Y, float W, float H, float Tip, bool bArrow, float K, const FLinearColor& C0, const FLinearColor& C1, bool bTicks)
	{
		const float Fx = x + tab, Fw = W - tab, Cut = Fx + Fw * FMath::Clamp(K, 0.f, 1.f);
		if (K <= 0.f)
		{
			return;
		}
		const TArray<FVector2f> Shape = FEZHudPainter::Clip(FEZHudPainter::BarShape(Fx, Y, Fw, H, Tip, bArrow), FVector2f(1, 0), Cut);
		P.PolyH(Shape, Fx, Fx + Fw, C0, C1);
		if (bTicks)
		{
			P.Poly(FEZHudPainter::Clip(Shape, FVector2f(0, 1), Y + H * 0.4f), {FLinearColor(1, 1, 1, 0.13f)});
			for (int32 k = 1; k < 10; ++k)
			{
				const float Tx = FMath::RoundToFloat(Fx + Fw * k / 10.f);
				if (Tx < Cut && Tx < Fx + Fw - Tip)
				{
					P.Rect(Tx, Y, 1, H, FLinearColor(0, 0, 0, 0.32f));
				}
			}
		}
	};

	Frame(hpY, hpW, hpH, hpTip, true, TEXT("VIDA"), Rgb(255, 92, 122), Rgb(58, 8, 22, 0.92f), Hex(0xff9cb0));
	Frame(enY, enW, enH, enTip, false, TEXT("ENERGIA"), Rgb(61, 139, 255), Rgb(8, 24, 58, 0.92f), Hex(0x9fcbff));
	const FLinearColor LabelDim = Rgb(168, 216, 255, 0.72f);
	P.Text(TEXT("ESQUIVA"), x + 3, 77, P.Font(9, true, 100), LabelDim);
	P.Text(TEXT("EXP"), x + 3, 111, P.Font(9, true, 100), LabelDim);
	P.Rect(x + tab, 108, 150, 6, Rgb(3, 6, 14, 0.85f));
	P.Lines({{x + tab - 0.5f, 107.5f}, {x + tab + 150.5f, 107.5f}, {x + tab + 150.5f, 114.5f}, {x + tab - 0.5f, 114.5f}}, Rgb(185, 168, 255, 0.5f), 1.f, true);

	// Retrato
	const FLinearColor T = Theme;
	P.Ring(px, py, pr * 0.75f, pr + 12, T.CopyWithNewOpacity(0.45f), T.CopyWithNewOpacity(0.f));
	if (PortraitTexture)
	{
		const FSlateResourceHandle Res = FSlateApplication::Get().GetRenderer()->GetResourceHandle(PortraitBrush);
		TArray<FVector2f> Pts = {FVector2f(px, py)}, UV = {FVector2f(0.5f, 0.5f)};
		TArray<FLinearColor> Col = {FLinearColor::White};
		TArray<SlateIndex> Idx;
		constexpr int32 N = 48;
		for (int32 i = 0; i <= N; ++i)
		{
			const float A = 2.f * PI * i / N;
			Pts.Add(FVector2f(px + FMath::Cos(A) * pr, py + FMath::Sin(A) * pr));
			UV.Add(FVector2f(0.5f + 0.5f * FMath::Cos(A), 0.5f + 0.5f * FMath::Sin(A)));
			Col.Add(FLinearColor::White);
			if (i < N)
			{
				Idx.Append({0, static_cast<SlateIndex>(i + 1), static_cast<SlateIndex>(i + 2)});
			}
		}
		P.Mesh(Pts, Col, Idx, &Res, &UV);
	}
	else
	{
		P.Disc(px, py, pr, T.CopyWithNewOpacity(0.38f), Rgb(4, 7, 15));
	}
	P.Ring(px, py, pr * 0.5f, pr, Rgb(2, 4, 10, 0.f), Rgb(2, 4, 10, 0.5f));
	const bool bLow = Health / MaxHealth < 0.3f;
	const float Red = FMath::Max(bLow ? 0.16f + 0.12f * FMath::Sin(Tm * 9.f) : 0.f, HurtT * 1.1f);
	if (Red > 0.01f)
	{
		P.Disc(px, py, pr - 1, Rgb(255, 40, 80, FMath::Min(Red, 0.6f)), Rgb(255, 40, 80, FMath::Min(Red, 0.6f)));
	}
	P.Circle(px, py, pr, T.CopyWithNewOpacity(0.95f), 2.5f);
	P.Circle(px, py, pr - 2.5f, FLinearColor(1, 1, 1, 0.16f), 1.f);
	for (int32 k = 0; k < 4; ++k)
	{
		const float A0 = k * PI * 0.5f + 0.36f;
		P.Arc(px, py, pr + 6, A0, A0 + PI * 0.5f - 0.72f, T.CopyWithNewOpacity(0.55f), 1.2f);
	}
	for (const float A : {-PI * 0.25f, PI * 1.25f})
	{
		P.Disc(px + FMath::Cos(A) * (pr + 6), py + FMath::Sin(A) * (pr + 6), 1.8f, T.CopyWithNewOpacity(0.95f), T.CopyWithNewOpacity(0.95f), 10);
	}
	// Emblema do nível sob o retrato
	{
		const FString Lv = FString::Printf(TEXT("NV %d"), Level);
		const FSlateFontInfo F = P.Font(11, true);
		const float Lw = P.TextWidth(Lv, F) + 18, Ly = py + pr - 5;
		P.Poly(FEZHudPainter::TechPanel(px - Lw / 2, Ly, Lw, 17, 5), {Rgb(16, 8, 34, 0.96f)});
		P.Lines(FEZHudPainter::TechPanel(px - Lw / 2, Ly, Lw, 17, 5), XPFlash > 0.f ? Hex(0xefe8ff) : Rgb(185, 150, 255, 0.9f), 1.f, true);
		P.Text(Lv, px, Ly + 9, F, Hex(0xefe8ff), 1);
	}
	// Nome e título
	P.Diamond(x + 4, 14, 3.5f, T);
	P.Text(HeroLine.ToString(), x + 13, 14.5f, P.Font(10, true, 200), Rgb(214, 230, 250, 0.9f));

	// Vida: fantasma + gradiente
	const float HpK = Health / MaxHealth;
	if (GhostHealth > Health)
	{
		Fill(hpY, hpW, hpH, hpTip, true, GhostHealth / MaxHealth, Rgb(225, 236, 255, 0.72f), Rgb(225, 236, 255, 0.72f), false);
	}
	Fill(hpY, hpW, hpH, hpTip, true, HpK, Hex(0x5a0a1e), Hex(0xff2e55), true);
	if (bLow)
	{
		const float K = 0.5f + 0.5f * FMath::Sin(Tm * 10.f);
		P.Lines(FEZHudPainter::BarShape(x, hpY, hpW, hpH, hpTip, true), Rgb(255, 80, 110, 0.4f + 0.5f * K), 1.6f, true);
	}
	P.Text(FString::Printf(TEXT("%d / %d"), FMath::CeilToInt(Health), FMath::RoundToInt(MaxHealth)), x + tab + 8, hpY + hpH * 0.5f + 0.5f,
		P.Font(13, true, 0, true), FLinearColor::White);

	// Energia
	const bool bFull = Energy >= MaxEnergy - 0.01f;
	if (bFull)
	{
		const float G = 0.5f + 0.35f * FMath::Sin(Tm * 8.f);
		P.Poly(FEZHudPainter::BarShape(x + tab - 3, enY - 3, enW - tab + 6, enH + 6, enTip, false), {Rgb(80, 160, 255, 0.35f * G)});
	}
	Fill(enY, enW, enH, enTip, false, Energy / MaxEnergy, bFull ? Hex(0x1a4fae) : Hex(0x0c2a66), bFull ? Hex(0xd6ecff) : Hex(0x3d8bff), true);
	{
		const float Tx = x + enW + 8;
		if (bFull)
		{
			P.Text(FMath::FloorToInt(Tm * 3.f) % 2 ? TEXT("PRONTO") : TEXT("ENERGIA CHEIA"), Tx, enY + enH * 0.5f + 0.5f, P.Font(12, true), Hex(0xa8d8ff));
		}
		else
		{
			const FString N = FString::FromInt(FMath::FloorToInt(Energy));
			const FSlateFontInfo F = P.Font(12, true);
			P.Text(N, Tx, enY + enH * 0.5f + 0.5f, F, Hex(0x3d8bff));
			P.Text(FString::Printf(TEXT("/ %d"), FMath::RoundToInt(MaxEnergy)), Tx + P.TextWidth(N, F) + 4, enY + enH * 0.5f + 1, P.Font(10, false), Rgb(150, 180, 225, 0.65f));
		}
	}
	// Esquiva (recarga)
	const float Fx = x + tab;
	P.Rect(Fx, 74.5f, 90, 5, Rgb(3, 6, 14, 0.85f));
	P.Rect(Fx, 74.5f, 90 * DodgeReady, 5, DodgeReady >= 1.f ? Hex(0xdfe6f0) : Hex(0x5a6474));
	// Pontos de habilidade para gastar
	if (SkillPoints > 0)
	{
		const float A = 0.65f + 0.35f * FMath::Sin(Tm * 5.f);
		P.Diamond(x + 7, 94, 4.5f, Hex(0xffd47a, A));
		P.Text(FString::Printf(TEXT("%d %s"), SkillPoints, SkillPoints == 1 ? TEXT("PONTO DE HABILIDADE") : TEXT("PONTOS DE HABILIDADE")),
			x + 16, 94.5f, P.Font(10, true, 100), Hex(0xffd47a, A));
	}
	// Experiência
	P.Rect(Fx, 108, 150 * FMath::Clamp(XPFrac, 0.f, 1.f), 6, XPFlash > 0.f ? Hex(0xe6dcff) : Hex(0x9b7dff));
	P.Text(FString::Printf(TEXT("%d / %d"), XP, XPNext), Fx + 158, 111.5f, P.Font(10, false), Rgb(214, 210, 240, 0.8f));
}

// ------------------------------------------------------------------------------------------------ radar
void UEZHUDWidget::PaintRadar(FEZHudPainter& P) const
{
	using namespace EZHud;
	const float Tm = static_cast<float>(Time);
	const float R = RadarR, Cx = R + 35, Cy = R + 30;
	P.Disc(Cx, Cy, R, Rgb(14, 34, 70, 0.8f), Rgb(3, 7, 16, 0.88f), 56);
	for (const float K : {0.36f, 0.7f})
	{
		P.Circle(Cx, Cy, R * K, Rgb(120, 170, 255, 0.13f));
	}
	// Direções do mundo no radar (norte = -Y no mundo); o radar gira com a câmera
	const FVector2f Fwd(FMath::Cos(CameraYawRad), FMath::Sin(CameraYawRad));
	const FVector2f Right(-Fwd.Y, Fwd.X);
	auto Ang = [&](const FVector2f& D) { return FMath::Atan2(-FVector2f::DotProduct(D, Fwd), FVector2f::DotProduct(D, Right)); };
	struct FDir { const TCHAR* Ch; float A; };
	const FDir Dirs[4] = {{TEXT("N"), Ang({0, -1})}, {TEXT("L"), Ang({1, 0})}, {TEXT("S"), Ang({0, 1})}, {TEXT("O"), Ang({-1, 0})}};
	for (const FDir& D : Dirs)
	{
		P.Lines({{Cx, Cy}, {Cx + FMath::Cos(D.A) * R, Cy + FMath::Sin(D.A) * R}}, Rgb(120, 170, 255, 0.13f));
	}
	for (int32 k = 0; k < 24; ++k)
	{
		const float A = Dirs[0].A + k * 2.f * PI / 24.f, Len = k % 6 == 0 ? 5.f : 2.5f;
		P.Lines({{Cx + FMath::Cos(A) * (R - Len), Cy + FMath::Sin(A) * (R - Len)}, {Cx + FMath::Cos(A) * R, Cy + FMath::Sin(A) * R}}, Rgb(140, 190, 255, 0.5f));
	}
	// Varredura girando
	{
		const float Lead = FMath::Fmod(Tm * 1.5f, 2.f * PI);
		constexpr int32 N = 20;
		constexpr float Span = 1.1f;
		for (int32 i = 0; i < N; ++i)
		{
			const float A1 = Lead - Span * i / N, A0 = Lead - Span * (i + 1) / N;
			P.Poly({{Cx, Cy}, {Cx + FMath::Cos(A0) * R, Cy + FMath::Sin(A0) * R}, {Cx + FMath::Cos(A1) * R, Cy + FMath::Sin(A1) * R}},
				{Rgb(90, 170, 255, 0.15f * (1.f - static_cast<float>(i) / N))});
		}
		P.Lines({{Cx, Cy}, {Cx + FMath::Cos(Lead) * R, Cy + FMath::Sin(Lead) * R}}, Rgb(150, 210, 255, 0.5f));
	}
	P.Circle(Cx, Cy, R, Rgb(120, 180, 255, 0.8f), 1.5f);
	for (const FDir& D : Dirs)
	{
		P.Arc(Cx, Cy, R + 5, D.A + 0.32f, D.A + PI * 0.5f - 0.32f, Rgb(120, 180, 255, 0.3f));
	}
	// Moradores (dourado) e inimigos (vermelho; longe = seta na borda)
	for (const FBlip& B : Blips)
	{
		const float Bx = Cx + B.Radar.X, By = Cy + B.Radar.Y;
		if (B.Kind == 1)
		{
			P.Disc(Bx, By, 2.2f, Rgb(255, 212, 122, 0.9f), Rgb(255, 212, 122, 0.9f), 10);
			continue;
		}
		if (B.bOut)
		{
			const FVector2f D(FMath::Cos(B.Angle), FMath::Sin(B.Angle)), N(-D.Y, D.X);
			const FVector2f C(Bx, By);
			P.Poly({C + D * 4.5f, C - D * 3.2f + N * 3.4f, C - D * 3.2f - N * 3.4f}, {Hex(0xff2e55, 0.9f)});
			continue;
		}
		P.Disc(Bx, By, 6.f, Rgb(255, 46, 85, 0.25f), Rgb(255, 46, 85, 0.f), 12);
		P.Disc(Bx, By, 2.6f, Hex(0xff5c7a), Hex(0xff2e55), 10);
	}
	// Herói no centro, apontando para onde olha
	{
		const FVector2f D(FMath::Cos(HeroYawOnRadar), FMath::Sin(HeroYawOnRadar)), N(-D.Y, D.X), C(Cx, Cy);
		P.Poly({C + D * 7.f, C - D * 4.f + N * 4.5f, C - D * 1.5f, C - D * 4.f - N * 4.5f}, {Hex(0xdfe6f2)});
	}
	// Letras das direções
	for (const FDir& D : Dirs)
	{
		const bool bN = FCString::Strcmp(D.Ch, TEXT("N")) == 0;
		const float Lx = Cx + FMath::Cos(D.A) * (R + 5), Ly = Cy + FMath::Sin(D.A) * (R + 5);
		P.Disc(Lx, Ly, 8.5f, Rgb(3, 7, 16, 0.96f), Rgb(3, 7, 16, 0.96f), 16);
		P.Circle(Lx, Ly, 8.5f, bN ? Rgb(168, 216, 255, 0.95f) : Rgb(120, 180, 255, 0.45f));
		P.Text(D.Ch, Lx, Ly + 0.5f, P.Font(bN ? 11.f : 10.f, true), bN ? Hex(0xe2f1ff) : Hex(0xa3afc2), 1);
	}
	// Hora do mundo
	const float Py = Cy + R + 20, Pw = 2 * R + 40;
	P.Poly(FEZHudPainter::TechPanel(Cx - Pw / 2, Py, Pw, 22, 6), {Rgb(3, 7, 16, 0.82f)});
	P.Lines(FEZHudPainter::TechPanel(Cx - Pw / 2, Py, Pw, 22, 6), Rgb(120, 180, 255, 0.5f), 1.f, true);
	P.Text(ClockLine.ToString(), Cx, Py + 11.5f, P.Font(10, true, 120), Rgb(214, 230, 250, 0.9f), 1);
}

// ------------------------------------------------------------------------------------------------ combo
void UEZHUDWidget::PaintCombo(FEZHudPainter& P) const
{
	using namespace EZHud;
	if (ComboCount < 2)
	{
		return;
	}
	const float A = FMath::Clamp(ComboTimer / 0.35f, 0.f, 1.f);
	const FString N = FString::FromInt(ComboCount);
	const float Big = 40.f * (1.f + 0.25f * ComboPop);
	P.Text(N, 70, 20, P.Font(Big, true, 0, true), Hex(0xa8d8ff, A), 1);
	P.Text(TEXT("GOLPES"), 70, 50, P.Font(11, true, 300), Hex(0x3d8bff, A), 1);
	P.Rect(10, 60, 120, 3, Rgb(3, 6, 14, 0.7f * A));
	P.Rect(10, 60, 120 * FMath::Clamp(ComboTimer / ComboWindow, 0.f, 1.f), 3, Hex(0x3d8bff, A));
}
