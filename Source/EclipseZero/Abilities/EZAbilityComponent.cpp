#include "Abilities/EZAbilityComponent.h"

#include "Abilities/EZProgressionComponent.h"
#include "Animation/AnimSequence.h"
#include "Characters/EZHeroCharacter.h"
#include "Combat/EZArcaneFx.h"
#include "Combat/EZArcaneWave.h"
#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatComponent.h"
#include "Combat/EZCombatStatics.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "PlayerController/EZPlayerController.h"
#include "Sound/SoundBase.h"
#include "WorldSystem/EZTravelSubsystem.h"

namespace
{
	const TCHAR* SomCarga = TEXT("/Game/EclipseZero/Audio/Poderes/SW_Retorno_Carga.SW_Retorno_Carga");

	FEZAbilityDef Def(FName Id, const FText& Name, const TCHAR* Key, const FText& Emblem, EEZAbilityKind Kind, FName Skill,
		float Energy, float Cd, float Damage, const FLinearColor& Color, const TCHAR* Sound)
	{
		FEZAbilityDef D;
		D.Id = Id;
		D.DisplayName = Name;
		D.KeyLabel = FText::FromString(Key);
		D.Emblem = Emblem;
		D.Kind = Kind;
		D.SkillId = Skill;
		D.EnergyCost = Energy;
		D.Cooldown = Cd;
		D.Damage = Damage;
		D.Color = Color;
		D.CastSound = TSoftObjectPtr<USoundBase>(FSoftObjectPath(Sound));
		return D;
	}

	void Fases(FEZAbilityDef& D, float Prep, float Charge, float Release, float After, float MoveScale, const TCHAR* Anim)
	{
		D.PrepTime = Prep;
		D.ChargeTime = Charge;
		D.ReleaseTime = Release;
		D.AfterTime = After;
		D.CastMoveScale = MoveScale;
		D.CastAnim = TSoftObjectPtr<UAnimSequence>(FSoftObjectPath(FString::Printf(
			TEXT("/Game/EclipseZero/Animations/Kael/Espada/A_Kael_%s.A_Kael_%s"), Anim, Anim)));
	}
}

UEZAbilityComponent::UEZAbilityComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = true;
	// energia e recarga = as do original (js/progression.js); cores: a magia do Kael é AZUL (pedido do usuário,
	// refinamento AAA 2026-11-29): azul elétrico, ciano, azul profundo e branco-azulado, um tom por poder
	Abilities = {
		Def(TEXT("corte_arcano"), NSLOCTEXT("EZ", "AbCorte", "Corte Arcano"), TEXT("1"), NSLOCTEXT("EZ", "EmCorte", "CA"),
			EEZAbilityKind::ArcaneSlash, TEXT("arco_voltaico"), 18.f, 3.2f, 35.f, FLinearColor(0.2f, 0.55f, 1.f),
			TEXT("/Game/EclipseZero/Audio/Poderes/SW_Poder_ArcoVoltaico.SW_Poder_ArcoVoltaico")),
		Def(TEXT("lamina_dimensional"), NSLOCTEXT("EZ", "AbLamina", "Lâmina Dimensional"), TEXT("2"), NSLOCTEXT("EZ", "EmLamina", "LD"),
			EEZAbilityKind::DimensionalBlade, TEXT("tempestade_laminas"), 28.f, 9.f, 40.f, FLinearColor(0.12f, 0.8f, 1.f),
			TEXT("/Game/EclipseZero/Audio/Poderes/SW_Poder_TempestadeLaminas.SW_Poder_TempestadeLaminas")),
		Def(TEXT("explosao_arcana"), NSLOCTEXT("EZ", "AbExplosao", "Explosão Arcana"), TEXT("3"), NSLOCTEXT("EZ", "EmExplosao", "EA"),
			EEZAbilityKind::ArcaneBurst, TEXT("ruptura_plasma"), 42.f, 11.f, 100.f, FLinearColor(0.18f, 0.4f, 1.f),
			TEXT("/Game/EclipseZero/Audio/Poderes/SW_Poder_RupturaPlasma.SW_Poder_RupturaPlasma")),
		Def(TEXT("avanco_dimensional"), NSLOCTEXT("EZ", "AbAvanco", "Avanço Dimensional"), TEXT("4"), NSLOCTEXT("EZ", "EmAvanco", "AD"),
			EEZAbilityKind::DimensionalStep, TEXT("salto_dimensional"), 20.f, 6.f, 0.f, FLinearColor(0.45f, 0.68f, 1.f),
			TEXT("/Game/EclipseZero/Audio/Poderes/SW_Poder_SaltoDimensional.SW_Poder_SaltoDimensional")),
	};
	// fases (preparação, carga, lançamento, pós-efeito): rápido · carregado · carregado forte · rápido
	Fases(Abilities[0], 0.25f, 0.35f, 0.25f, 0.9f, 0.35f, TEXT("poder_corte"));
	Fases(Abilities[1], 0.45f, 0.7f, 0.35f, 1.2f, 0.2f, TEXT("poder_lamina"));
	Fases(Abilities[2], 0.6f, 1.0f, 0.5f, 1.6f, 0.f, TEXT("poder_explosao"));
	Fases(Abilities[3], 0.2f, 0.1f, 0.15f, 0.8f, 0.5f, TEXT("poder_avanco"));
	// camadas de efeito de cada poder (AEZPowerFx)
	for (FEZAbilityDef& D : Abilities)
	{
		D.Fx.Color = D.Color;
	}
	Abilities[0].Fx.GatherRadius = 110.f;  Abilities[0].Fx.GatherCount = 5;  Abilities[0].Fx.LightCandelas = 8.f;  Abilities[0].Fx.LingerCount = 3;
	Abilities[1].Fx.GatherRadius = 150.f;  Abilities[1].Fx.GatherCount = 7;  Abilities[1].Fx.LightCandelas = 10.f; Abilities[1].Fx.LingerCount = 4;
	Abilities[1].Fx.RuneRadius = 170.f;    Abilities[1].Fx.OrbitCrystals = 3; Abilities[1].Fx.OrbitRadius = 90.f;
	Abilities[2].Fx.GatherRadius = 260.f;  Abilities[2].Fx.GatherCount = 10; Abilities[2].Fx.LightCandelas = 14.f; Abilities[2].Fx.LingerCount = 6;
	Abilities[2].Fx.RuneRadius = 520.f;    Abilities[2].Fx.OrbitCrystals = 8; Abilities[2].Fx.OrbitRadius = 150.f;
	Abilities[2].Fx.bGatherOnSword = false;
	Abilities[3].Fx.GatherRadius = 90.f;   Abilities[3].Fx.GatherCount = 5;  Abilities[3].Fx.LightCandelas = 6.f;  Abilities[3].Fx.LingerCount = 3;
	Abilities[3].Fx.bGatherOnSword = false;
	// ícones azuis da barra (direção de arte do usuário, 2026-11-29)
	const TCHAR* Icons[] = {
		TEXT("/Game/EclipseZero/UI/Poderes/T_Poder_CorteArcano.T_Poder_CorteArcano"),
		TEXT("/Game/EclipseZero/UI/Poderes/T_Poder_LaminaDimensional.T_Poder_LaminaDimensional"),
		TEXT("/Game/EclipseZero/UI/Poderes/T_Poder_ExplosaoArcana.T_Poder_ExplosaoArcana"),
		TEXT("/Game/EclipseZero/UI/Poderes/T_Poder_AvancoDimensional.T_Poder_AvancoDimensional"),
	};
	for (int32 I = 0; I < Abilities.Num() && I < UE_ARRAY_COUNT(Icons); ++I)
	{
		Abilities[I].Icon = TSoftObjectPtr<UTexture2D>(FSoftObjectPath(Icons[I]));
	}
}

void UEZAbilityComponent::BeginPlay()
{
	Super::BeginPlay();
	ReadyAt.Init(0.0, Abilities.Num());
}

void UEZAbilityComponent::ResetCooldowns()
{
	ReadyAt.Init(0.0, Abilities.Num());
}

bool UEZAbilityComponent::IsUnlocked(int32 Index) const
{
	if (!Abilities.IsValidIndex(Index))
	{
		return false;
	}
	if (bUnlockAll)
	{
		return true;
	}
	const UEZProgressionComponent* Prog = GetOwner() ? GetOwner()->FindComponentByClass<UEZProgressionComponent>() : nullptr;
	const int32* Lv = Prog ? Prog->SkillLevels.Find(Abilities[Index].SkillId) : nullptr;
	return Lv && *Lv > 0;
}

float UEZAbilityComponent::GetCooldownRemaining(int32 Index) const
{
	if (!ReadyAt.IsValidIndex(Index) || !GetWorld())
	{
		return 0.f;
	}
	return FMath::Max(0.f, static_cast<float>(ReadyAt[Index] - GetWorld()->GetTimeSeconds()));
}

FText UEZAbilityComponent::GetBlockReason(int32 Index) const
{
	if (!Abilities.IsValidIndex(Index))
	{
		return NSLOCTEXT("EZ", "AbNone", "Sem poder neste espaço.");
	}
	const UEZAttributeComponent* Attr = GetOwner() ? GetOwner()->FindComponentByClass<UEZAttributeComponent>() : nullptr;
	if (!Attr || Attr->IsDead() || IsCastBlocking())
	{
		return NSLOCTEXT("EZ", "AbDead", "Agora não.");
	}
	if (!IsUnlocked(Index))
	{
		return FText::Format(NSLOCTEXT("EZ", "AbLocked", "{0}: ainda não aprendido"), Abilities[Index].DisplayName);
	}
	if (const float Left = GetCooldownRemaining(Index); Left > 0.f)
	{
		return FText::Format(NSLOCTEXT("EZ", "AbCd", "{0} em recarga · {1} s"), Abilities[Index].DisplayName, FText::AsNumber(FMath::CeilToInt(Left)));
	}
	if (Attr->Energy < Abilities[Index].EnergyCost)
	{
		return FText::Format(NSLOCTEXT("EZ", "AbEnergy", "Energia insuficiente ({0})"), FMath::RoundToInt(Abilities[Index].EnergyCost));
	}
	const UEZTravelSubsystem* Travel = GetWorld() ? GetWorld()->GetSubsystem<UEZTravelSubsystem>() : nullptr;
	if (Travel && Travel->IsTraveling())
	{
		return NSLOCTEXT("EZ", "AbTravel", "Agora não.");
	}
	return FText::GetEmpty();
}

void UEZAbilityComponent::PlaySoundAt(const TSoftObjectPtr<USoundBase>& Sound, const FVector& Where, float Volume) const
{
	if (USoundBase* S = Sound.LoadSynchronous())
	{
		UGameplayStatics::PlaySoundAtLocation(this, S, Where, Volume);
	}
}

float UEZAbilityComponent::PhaseDuration(EEZCastPhase P) const
{
	if (!Abilities.IsValidIndex(CastIndex))
	{
		return 1.f;
	}
	const FEZAbilityDef& A = Abilities[CastIndex];
	switch (P)
	{
	case EEZCastPhase::Prep: return FMath::Max(0.01f, A.PrepTime);
	case EEZCastPhase::Charge: return FMath::Max(0.01f, A.ChargeTime);
	case EEZCastPhase::Release: return FMath::Max(0.01f, A.ReleaseTime);
	case EEZCastPhase::After: return FMath::Max(0.01f, A.AfterTime);
	default: return 1.f;
	}
}

float UEZAbilityComponent::GetCastPhaseAlpha() const
{
	return Phase == EEZCastPhase::None ? 0.f : FMath::Clamp(PhaseT / PhaseDuration(Phase), 0.f, 1.f);
}

bool UEZAbilityComponent::TryActivate(int32 Index)
{
	const FText Why = GetBlockReason(Index);
	APawn* Pawn = Cast<APawn>(GetOwner());
	AEZPlayerController* PC = Pawn ? Cast<AEZPlayerController>(Pawn->GetController()) : nullptr;
	if (!Why.IsEmpty())
	{
		if (PC)
		{
			PC->ShowMessage(Why, FLinearColor(1.f, 0.55f, 0.55f), 1.6f);
		}
		return false;
	}
	const FEZAbilityDef& A = Abilities[Index];
	UEZAttributeComponent* Attr = GetOwner()->FindComponentByClass<UEZAttributeComponent>();
	if (!Attr->SpendEnergy(A.EnergyCost))
	{
		return false;
	}
	// um poder cancela a canalização do Retorno à Aurora (como andar ou atacar)
	if (UEZTravelSubsystem* Travel = GetWorld()->GetSubsystem<UEZTravelSubsystem>(); Travel && Travel->GetReturnChannelFraction() >= 0.f)
	{
		Travel->CancelReturn(NSLOCTEXT("EZ", "ReturnBroken", "Teletransporte interrompido"));
	}
	if (Phase == EEZCastPhase::After)
	{
		EndCast();   // o pós-efeito do poder anterior pode ser interrompido por outro poder
	}
	if (UEZCombatComponent* Combat = GetOwner()->FindComponentByClass<UEZCombatComponent>(); Combat && Combat->IsAttacking())
	{
		Combat->CancelAttack();   // espada -> magia sem esperar a recuperação do golpe
	}
	AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwner());
	CastIndex = Index;
	if (Hero)
	{
		Hero->EnsureWeaponInHand();
		if (PC && A.Kind != EEZAbilityKind::DimensionalStep)
		{
			Hero->SetActorRotation(FRotator(0.f, PC->GetControlRotation().Yaw, 0.f));   // o poder sai para onde a câmera olha
		}
		Hero->PlayPowerAnim(A.CastAnim.LoadSynchronous());
		Hero->SetPowerCasting(true, A.CastMoveScale);
	}
	CastFx = AEZPowerFx::SpawnFor(Cast<ACharacter>(GetOwner()), A.Fx, A.AfterTime);
	if (A.ChargeTime >= 0.5f)
	{
		PlaySoundAt(TSoftObjectPtr<USoundBase>(FSoftObjectPath(SomCarga)), GetOwner()->GetActorLocation(), 0.4f);
	}
	PhaseT = 0.f;
	EnterPhase(EEZCastPhase::Prep);
	if (PC)
	{
		PC->ShowAttackName(A.DisplayName);
	}
	return true;
}

void UEZAbilityComponent::EnterPhase(EEZCastPhase P)
{
	Phase = P;
	AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwner());
	switch (P)
	{
	case EEZCastPhase::Release:
		ExecuteRelease();
		if (ReadyAt.IsValidIndex(CastIndex))
		{
			ReadyAt[CastIndex] = GetWorld()->GetTimeSeconds() + Abilities[CastIndex].Cooldown;
		}
		break;
	case EEZCastPhase::After:
		if (Abilities.IsValidIndex(CastIndex) && Abilities[CastIndex].Kind == EEZAbilityKind::DimensionalStep)
		{
			FinishStep();
		}
		if (CastFx)
		{
			CastFx->Finish(false);
			CastFx = nullptr;
		}
		if (Hero)
		{
			Hero->SetPowerCasting(false, 1.f);   // pós-efeito: o jogador já manda (andar corta o fim da animação)
		}
		break;
	default:
		break;
	}
	if (CastFx && P != EEZCastPhase::After)
	{
		CastFx->SetPhase(P, 0.f);
	}
}

void UEZAbilityComponent::EndCast()
{
	if (CastFx)
	{
		CastFx->Finish(true);
		CastFx = nullptr;
	}
	if (StepTrail)
	{
		StepTrail->Deactivate();
		StepTrail = nullptr;
	}
	if (AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwner()))
	{
		Hero->SetPowerCasting(false, 1.f);
	}
	Phase = EEZCastPhase::None;
	CastIndex = INDEX_NONE;
	PhaseT = 0.f;
}

bool UEZAbilityComponent::CancelCast()
{
	if (Phase != EEZCastPhase::Prep && Phase != EEZCastPhase::Charge)
	{
		return false;
	}
	if (UEZAttributeComponent* Attr = GetOwner()->FindComponentByClass<UEZAttributeComponent>(); Attr && Abilities.IsValidIndex(CastIndex))
	{
		Attr->AddEnergy(Abilities[CastIndex].EnergyCost * 0.5f);
	}
	if (AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(GetOwner()))
	{
		Hero->StopPowerAnim();
	}
	EndCast();
	return true;
}

void UEZAbilityComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (Phase == EEZCastPhase::None)
	{
		return;
	}
	const UEZAttributeComponent* Attr = GetOwner()->FindComponentByClass<UEZAttributeComponent>();
	if (!Attr || Attr->IsDead())
	{
		EndCast();
		return;
	}
	PhaseT += DeltaTime;
	float Dur = PhaseDuration(Phase);
	while (Phase != EEZCastPhase::None && PhaseT >= Dur)
	{
		PhaseT -= Dur;
		switch (Phase)
		{
		case EEZCastPhase::Prep: EnterPhase(EEZCastPhase::Charge); break;
		case EEZCastPhase::Charge: EnterPhase(EEZCastPhase::Release); break;
		case EEZCastPhase::Release: EnterPhase(EEZCastPhase::After); break;
		default: EndCast(); break;
		}
		Dur = PhaseDuration(Phase);
	}
	if (Phase == EEZCastPhase::None)
	{
		return;
	}
	const float K = GetCastPhaseAlpha();
	if (CastFx && Phase != EEZCastPhase::After)
	{
		CastFx->SetPhase(Phase, K);
	}
	if (StepTrail && Phase == EEZCastPhase::Release)
	{
		// o rastro viaja da partida à chegada enquanto o Kael está "fora" (desenha o caminho do avanço)
		const float E = 1.f - FMath::Square(1.f - K);
		StepTrail->SetWorldLocation(FMath::Lerp(StepFrom, StepTo, E));
	}
}

void UEZAbilityComponent::ExecuteRelease()
{
	if (!Abilities.IsValidIndex(CastIndex))
	{
		return;
	}
	const FEZAbilityDef& A = Abilities[CastIndex];
	PlaySoundAt(A.CastSound, GetOwner()->GetActorLocation());
	switch (A.Kind)
	{
	case EEZAbilityKind::ArcaneSlash: DoSlash(A); break;
	case EEZAbilityKind::DimensionalBlade: DoBlade(A); break;
	case EEZAbilityKind::ArcaneBurst: DoBurst(A); break;
	case EEZAbilityKind::DimensionalStep: BeginStep(A); break;
	}
}

void UEZAbilityComponent::SpawnWave(const FEZAbilityDef& A, const FVector& Dir, float Range, float Speed, float Width)
{
	AActor* Owner = GetOwner();
	const FVector Fwd = Dir.GetSafeNormal2D();
	const FVector Start = Owner->GetActorLocation() + Fwd * 90.f + FVector(0.f, 0.f, 10.f);
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	SP.Instigator = Cast<APawn>(Owner);
	if (AEZArcaneWave* W = Owner->GetWorld()->SpawnActor<AEZArcaneWave>(AEZArcaneWave::StaticClass(), Start, Fwd.Rotation(), SP))
	{
		W->Init(Owner, Fwd, Speed, Range, Width, A.Damage, 450.f, A.Color, A.Id,
			LoadObject<USoundBase>(nullptr, TEXT("/Game/EclipseZero/Audio/Poderes/SW_Poder_Impacto.SW_Poder_Impacto")));
	}
}

void UEZAbilityComponent::DoSlash(const FEZAbilityDef& A)
{
	// Corte Arcano: o corte diagonal libera uma onda crescente curta (9 m) com faíscas e estilhaços na saída
	AActor* O = GetOwner();
	const FVector F = O->GetActorForwardVector().GetSafeNormal2D();
	SpawnWave(A, F, 900.f, 2600.f, 320.f);
	const FVector Front = O->GetActorLocation() + F * 120.f + FVector(0.f, 0.f, 30.f);
	AEZPowerFx::SpawnNiagara(O, AEZPowerFx::EstouroPath, Front, F.Rotation(), A.Color, 45, 520.f, 30.f);
	AEZPowerFx::SpawnNiagara(O, AEZPowerFx::CristaisPath, Front, F.Rotation(), A.Color, 6, 380.f, 20.f);
}

void UEZAbilityComponent::DoBlade(const FEZAbilityDef& A)
{
	// Lâmina Dimensional: a varredura lança 3 lâminas em leque (±14°) que voam 22 m e atravessam inimigos
	AActor* O = GetOwner();
	const FVector F = O->GetActorForwardVector().GetSafeNormal2D();
	for (const float Ang : {-14.f, 0.f, 14.f})
	{
		SpawnWave(A, F.RotateAngleAxis(Ang, FVector::UpVector), 2200.f, 3000.f, 260.f);
	}
	const FVector Front = O->GetActorLocation() + F * 110.f + FVector(0.f, 0.f, 20.f);
	AEZPowerFx::SpawnNiagara(O, AEZPowerFx::EstouroPath, Front, F.Rotation(), A.Color, 60, 700.f, 40.f);
}

void UEZAbilityComponent::DoBurst(const FEZAbilityDef& A)
{
	// Explosão Arcana: a espada cravada libera a onda de choque (7 m), cristais e faíscas lançados para fora; dano em
	// área de 5 m com empurrão e lançamento (os da Ruptura de Plasma do original: 520 / 380, atordoa 0,9 s)
	AActor* O = GetOwner();
	const ACharacter* C = Cast<ACharacter>(O);
	const float Half = C ? C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 90.f;
	const FVector Feet = O->GetActorLocation() - FVector(0.f, 0.f, Half - 4.f);
	AEZArcaneFx::Spawn(GetWorld(), Feet, EEZArcaneFxKind::Shock, 700.f, 0.6f, A.Color);
	AEZArcaneFx::Spawn(GetWorld(), Feet, EEZArcaneFxKind::Explode, 120.f, 0.3f, A.Color);
	AEZPowerFx::SpawnNiagara(O, AEZPowerFx::EstouroPath, Feet + FVector(0.f, 0.f, 60.f), FRotator::ZeroRotator, A.Color, 140, 950.f, 60.f);
	AEZPowerFx::SpawnNiagara(O, AEZPowerFx::CristaisPath, Feet + FVector(0.f, 0.f, 10.f), FRotator::ZeroRotator, A.Color, 26, 720.f, 40.f);
	TArray<AActor*> Alvos;
	UEZCombatStatics::FindHostilesInRadius(O, 500.f, Alvos);
	for (AActor* T : Alvos)
	{
		const FVector Dir = (T->GetActorLocation() - O->GetActorLocation()).GetSafeNormal2D();
		UEZCombatStatics::ApplyHit(O, T, A.Damage, false, Dir, 520.f, 380.f, 0.9f, true, A.Id);
	}
}

void UEZAbilityComponent::BeginStep(const FEZAbilityDef& A)
{
	// Avanço Dimensional (o Salto Dimensional do original): no lançamento o Kael se desfaz numa distorção, um rastro de
	// luz percorre o caminho e ele reaparece até 7,5 m adiante. Não atravessa paredes (cápsula varrida) e só pousa onde
	// há chão.
	ACharacter* C = Cast<ACharacter>(GetOwner());
	if (!C)
	{
		return;
	}
	FVector Dir = C->GetLastMovementInputVector().GetSafeNormal2D();
	if (Dir.IsNearlyZero())
	{
		Dir = C->GetActorForwardVector().GetSafeNormal2D();
	}
	const FVector From = C->GetActorLocation();
	const UCapsuleComponent* Cap = C->GetCapsuleComponent();
	const float R = Cap->GetScaledCapsuleRadius();
	const float H = Cap->GetScaledCapsuleHalfHeight();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(EZStep), false, C);
	FHitResult Hit;
	float Dist = StepDistance;
	if (GetWorld()->SweepSingleByChannel(Hit, From, From + Dir * StepDistance, FQuat::Identity, ECC_Pawn,
		FCollisionShape::MakeCapsule(R * 0.9f, H * 0.9f), Q))
	{
		Dist = FMath::Max(0.f, Hit.Distance - 30.f);
	}
	FVector To = From;
	for (float D = Dist; D >= 0.f; D -= 75.f)
	{
		const FVector Try = From + Dir * D;
		FHitResult Ground;
		if (GetWorld()->LineTraceSingleByChannel(Ground, Try + FVector(0.f, 0.f, 50.f), Try - FVector(0.f, 0.f, H + 250.f), ECC_Visibility, Q))
		{
			To = Ground.ImpactPoint + FVector(0.f, 0.f, H + 2.f);
			break;
		}
	}
	LastStepFrom = StepFrom = From;
	LastStepTo = StepTo = To;
	StepDir = Dir;
	if (UEZAttributeComponent* Attr = C->FindComponentByClass<UEZAttributeComponent>())
	{
		Attr->SetInvulnerableFor(A.ReleaseTime + StepInvulnerability);
	}
	AEZArcaneFx::Spawn(GetWorld(), From - FVector(0.f, 0.f, H - 10.f), EEZArcaneFxKind::Implode, 110.f, 0.28f, A.Color);
	AEZPowerFx::SpawnNiagara(C, AEZPowerFx::EstouroPath, From, Dir.Rotation(), A.Color, 35, 260.f, 50.f);
	if (UNiagaraSystem* Fita = LoadObject<UNiagaraSystem>(nullptr, AEZPowerFx::FitaPath))
	{
		StepTrail = UNiagaraFunctionLibrary::SpawnSystemAtLocation(C, Fita, From, Dir.Rotation(), FVector::OneVector, true, false);
		if (StepTrail)
		{
			StepTrail->SetVariableLinearColor(TEXT("Cor"), A.Color);
			StepTrail->SetVariableFloat(TEXT("Largura"), 34.f);
			StepTrail->SetVariableFloat(TEXT("Vida"), 0.55f);
			StepTrail->Activate(true);
		}
	}
	// some durante o lançamento (esconde o ATOR: a espada da mão e a das costas mantêm o estado)
	C->SetActorHiddenInGame(true);
	C->GetCharacterMovement()->StopMovementImmediately();
	C->GetCharacterMovement()->DisableMovement();
}

void UEZAbilityComponent::FinishStep()
{
	ACharacter* C = Cast<ACharacter>(GetOwner());
	if (!C)
	{
		return;
	}
	const float H = C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	C->SetActorLocation(StepTo, false, nullptr, ETeleportType::TeleportPhysics);
	C->SetActorRotation(StepDir.Rotation());
	C->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	C->SetActorHiddenInGame(false);
	const FLinearColor Col = Abilities.IsValidIndex(CastIndex) ? Abilities[CastIndex].Color : FLinearColor(0.45f, 0.68f, 1.f);
	AEZArcaneFx::Spawn(GetWorld(), StepTo - FVector(0.f, 0.f, H - 10.f), EEZArcaneFxKind::Explode, 110.f, 0.3f, Col);
	AEZPowerFx::SpawnNiagara(C, AEZPowerFx::EstouroPath, StepTo, StepDir.Rotation(), Col, 60, 480.f, 40.f);
	AEZPowerFx::SpawnNiagara(C, AEZPowerFx::CristaisPath, StepTo - FVector(0.f, 0.f, H - 10.f), FRotator::ZeroRotator, Col, 10, 420.f, 30.f);
	if (StepTrail)
	{
		StepTrail->SetWorldLocation(StepTo);
		StepTrail->Deactivate();
		StepTrail = nullptr;
	}
}
