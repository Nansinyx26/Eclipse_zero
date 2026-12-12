#include "Combat/EZPowerFx.h"

#include "Characters/EZHeroCharacter.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Character.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "UObject/ConstructorHelpers.h"

const TCHAR* AEZPowerFx::EstouroPath = TEXT("/Game/EclipseZero/VFX/Poderes/Niagara/NS_EZ_Poder_Estouro.NS_EZ_Poder_Estouro");
const TCHAR* AEZPowerFx::FluxoPath = TEXT("/Game/EclipseZero/VFX/Poderes/Niagara/NS_EZ_Poder_Fluxo.NS_EZ_Poder_Fluxo");
const TCHAR* AEZPowerFx::FitaPath = TEXT("/Game/EclipseZero/VFX/Poderes/Niagara/NS_EZ_Poder_Fita.NS_EZ_Poder_Fita");
const TCHAR* AEZPowerFx::CristaisPath = TEXT("/Game/EclipseZero/VFX/Poderes/Niagara/NS_EZ_Poder_Cristais.NS_EZ_Poder_Cristais");

namespace
{
	const TCHAR* RunesMat = TEXT("/Game/EclipseZero/VFX/Portais/M_EZ_PortalRunas.M_EZ_PortalRunas");
	const TCHAR* CrystalMat = TEXT("/Game/EclipseZero/VFX/Portais/M_EZ_PortalCristal.M_EZ_PortalCristal");

	/** Centro e ponta da lâmina no espaço do componente da espada (eixo mais longo da malha). */
	void BladePoints(const UStaticMeshComponent* Weapon, FVector& Mid, FVector& Tip)
	{
		Mid = FVector::ZeroVector;
		Tip = FVector(0.f, 0.f, 80.f);
		const UStaticMesh* M = Weapon ? Weapon->GetStaticMesh() : nullptr;
		if (!M)
		{
			return;
		}
		const FBoxSphereBounds B = M->GetBounds();
		int32 K = 0;
		for (int32 I = 1; I < 3; ++I)
		{
			if (B.BoxExtent[I] > B.BoxExtent[K])
			{
				K = I;
			}
		}
		const float Sign = B.Origin[K] >= 0.f ? 1.f : -1.f;
		Mid = B.Origin;
		Tip = B.Origin;
		Tip[K] = B.Origin[K] + Sign * B.BoxExtent[K] * 0.85f;
	}
}

AEZPowerFx::AEZPowerFx()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Root->SetMobility(EComponentMobility::Movable);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Crystal(TEXT("/Game/EclipseZero/VFX/Portais/Cristal/SM_PortalCristal.SM_PortalCristal"));
	Runes = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Runas"));
	Runes->SetupAttachment(Root);
	Runes->SetStaticMesh(Plane.Object);
	Crystals = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Cristais"));
	Crystals->SetupAttachment(Root);
	Crystals->SetStaticMesh(Crystal.Object);
	for (UStaticMeshComponent* C : {Runes.Get(), static_cast<UStaticMeshComponent*>(Crystals.Get())})
	{
		// Movable: tudo aqui se mexe a cada quadro (Static invalidava o cache de sombras; ver BUGS 2026-11-29)
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
	}
	Runes->SetVisibility(false);
	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("Luz"));
	Light->SetupAttachment(Root);
	Light->SetMobility(EComponentMobility::Movable);
	Light->SetRelativeLocation(FVector(0.f, 0.f, 110.f));
	Light->SetIntensityUnits(ELightUnits::Candelas);
	Light->SetAttenuationRadius(650.f);
	Light->SetCastShadows(false);
	Light->SetIntensity(0.f);
}

UNiagaraComponent* AEZPowerFx::SpawnNiagara(UObject* Ctx, const TCHAR* SystemPath, const FVector& Where, const FRotator& Rot,
	const FLinearColor& Color, int32 Count, float Speed, float Radius)
{
	UNiagaraSystem* Sys = LoadObject<UNiagaraSystem>(nullptr, SystemPath);
	if (!Sys || !Ctx)
	{
		return nullptr;
	}
	UNiagaraComponent* N = UNiagaraFunctionLibrary::SpawnSystemAtLocation(Ctx, Sys, Where, Rot, FVector::OneVector, true, false);
	if (N)
	{
		N->SetVariableLinearColor(TEXT("Cor"), Color);
		N->SetVariableInt(TEXT("Quantidade"), Count);
		N->SetVariableFloat(TEXT("Velocidade"), Speed);
		N->SetVariableFloat(TEXT("Raio"), Radius);
		N->Activate(true);
	}
	return N;
}

AEZPowerFx* AEZPowerFx::SpawnFor(ACharacter* Hero, const FEZPowerFxStyle& Style, float AfterTime)
{
	if (!Hero || !Hero->GetWorld())
	{
		return nullptr;
	}
	const float Half = Hero->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AEZPowerFx* Fx = Hero->GetWorld()->SpawnActor<AEZPowerFx>(AEZPowerFx::StaticClass(),
		Hero->GetActorLocation() - FVector(0.f, 0.f, Half - 4.f), FRotator(0.f, Hero->GetActorRotation().Yaw, 0.f), SP);
	if (Fx)
	{
		Fx->Init(Hero, Style, AfterTime);
	}
	return Fx;
}

void AEZPowerFx::Init(ACharacter* Hero, const FEZPowerFxStyle& InStyle, float InAfterTime)
{
	Style = InStyle;
	AfterTime = FMath::Max(0.2f, InAfterTime);
	AttachToComponent(Hero->GetRootComponent(), FAttachmentTransformRules::KeepWorldTransform);
	const float Half = Hero->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	if (Style.RuneRadius > 0.f)
	{
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, RunesMat))
		{
			RunesMid = Runes->CreateDynamicMaterialInstance(0, M);
			RunesMid->SetVectorParameterValue(TEXT("CorEnergia"), Style.Color);
			RunesMid->SetScalarParameterValue(TEXT("Intensidade"), 1.6f);
			RunesMid->SetScalarParameterValue(TEXT("Ativacao"), 0.f);
			RunesMid->SetScalarParameterValue(TEXT("Pulso"), 0.f);
		}
		const float S = Style.RuneRadius * 2.f / 100.f;
		Runes->SetRelativeScale3D(FVector(S, S, 1.f));
		Runes->SetRelativeLocation(FVector(0.f, 0.f, 3.f));
		Runes->SetVisibility(true);
	}
	if (Style.OrbitCrystals > 0)
	{
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, CrystalMat))
		{
			CrystalMid = Crystals->CreateDynamicMaterialInstance(0, M);
			CrystalMid->SetVectorParameterValue(TEXT("CorCristal"), Style.Color);
			CrystalMid->SetScalarParameterValue(TEXT("Ativacao"), 1.f);
		}
		for (int32 I = 0; I < Style.OrbitCrystals; ++I)
		{
			Crystals->AddInstance(FTransform(FRotator::ZeroRotator, FVector::ZeroVector, FVector(0.001f)));
		}
	}
	Light->SetLightColor(Style.Color);
	// energia atraída: para a lâmina (centro da espada) ou para o peito
	AEZHeroCharacter* EH = Cast<AEZHeroCharacter>(Hero);
	UStaticMeshComponent* Weapon = EH ? EH->GetWeaponVisual() : nullptr;
	FVector Mid, Tip;
	BladePoints(Weapon, Mid, Tip);
	if (UNiagaraSystem* Fluxo = LoadObject<UNiagaraSystem>(nullptr, FluxoPath))
	{
		USceneComponent* Alvo = (Style.bGatherOnSword && Weapon) ? static_cast<USceneComponent*>(Weapon) : Root.Get();
		const FVector Off = (Style.bGatherOnSword && Weapon) ? Mid : FVector(0.f, 0.f, Half + 20.f);
		Gather = UNiagaraFunctionLibrary::SpawnSystemAttached(Fluxo, Alvo, NAME_None, Off, FRotator::ZeroRotator,
			EAttachLocation::KeepRelativeOffset, false, false);
		if (Gather)
		{
			Gather->SetVariableLinearColor(TEXT("Cor"), Style.Color);
			Gather->SetVariableFloat(TEXT("Raio"), Style.GatherRadius);
			Gather->SetVariableFloat(TEXT("Velocidade"), -Style.GatherRadius / 0.34f);
			Gather->SetVariableFloat(TEXT("VidaMin"), 0.28f);
			Gather->SetVariableFloat(TEXT("VidaMax"), 0.36f);
			Gather->SetVariableFloat(TEXT("Intervalo"), 0.06f);
			Gather->SetVariableInt(TEXT("Quantidade"), 1);
			Gather->SetVariableVec3(TEXT("Gravidade"), FVector::ZeroVector);
			Gather->Activate(true);
		}
	}
	if (Style.bSwordRibbon && Weapon)
	{
		if (UNiagaraSystem* Fita = LoadObject<UNiagaraSystem>(nullptr, FitaPath))
		{
			Ribbon = UNiagaraFunctionLibrary::SpawnSystemAttached(Fita, Weapon, NAME_None, Tip, FRotator::ZeroRotator,
				EAttachLocation::KeepRelativeOffset, false, false);
			if (Ribbon)
			{
				Ribbon->SetVariableLinearColor(TEXT("Cor"), Style.Color * 0.8f);
				Ribbon->SetVariableFloat(TEXT("Largura"), 4.f);
				Ribbon->SetVariableFloat(TEXT("Vida"), 0.28f);
				Ribbon->Activate(true);
			}
		}
	}
}

void AEZPowerFx::UpdateCrystals(float Spread, float Scale)
{
	const int32 N = Crystals->GetInstanceCount();
	for (int32 I = 0; I < N; ++I)
	{
		const float A = FMath::DegreesToRadians(Spin + 360.f * I / FMath::Max(1, N));
		const float R = Style.OrbitRadius * (1.f + Spread * 3.f);
		const FVector P(FMath::Cos(A) * R, FMath::Sin(A) * R, 95.f + FMath::Sin(A * 2.f + Spin * 0.02f) * 22.f + Spread * 90.f);
		const float S = FMath::Max(0.001f, Scale * (0.16f + 0.05f * (I % 3)));
		Crystals->UpdateInstanceTransform(I, FTransform(FRotator(15.f * (I % 4), Spin * 2.f + I * 40.f, 0.f), P, FVector(S * 0.6f, S * 0.6f, S)),
			false, I == N - 1, true);
	}
}

void AEZPowerFx::SetPhase(EEZCastPhase InPhase, float Alpha)
{
	if (FadeTime >= 0.f)
	{
		return;
	}
	Phase = InPhase;
	PhaseAlpha = FMath::Clamp(Alpha, 0.f, 1.f);
	float GatherK = 0.f;
	switch (Phase)
	{
	case EEZCastPhase::Prep:
		RuneLevel = 0.35f * PhaseAlpha;
		LightLevel = 0.3f * PhaseAlpha;
		GatherK = 0.35f + 0.25f * PhaseAlpha;
		CrystalSpread = 0.f;
		break;
	case EEZCastPhase::Charge:
		RuneLevel = 0.35f + 0.65f * PhaseAlpha;
		LightLevel = 0.3f + 0.6f * PhaseAlpha;
		GatherK = 0.6f + 0.4f * PhaseAlpha;
		CrystalSpread = 0.f;
		break;
	case EEZCastPhase::Release:
		RuneLevel = 1.f;
		LightLevel = 1.f - 0.3f * PhaseAlpha;
		GatherK = 0.f;
		CrystalSpread = PhaseAlpha;
		break;
	default:
		break;
	}
	if (Gather)
	{
		if (GatherK > 0.f)
		{
			Gather->SetVariableInt(TEXT("Quantidade"), FMath::Max(1, FMath::RoundToInt(Style.GatherCount * GatherK)));
		}
		else if (Gather->IsActive())
		{
			Gather->Deactivate();   // as que já estão no caminho terminam de chegar
		}
	}
	if (Ribbon)
	{
		// a fita engrossa com a carga e fica larga no lançamento (rastro do golpe)
		const float W = Phase == EEZCastPhase::Release ? 22.f : 4.f + 10.f * (Phase == EEZCastPhase::Charge ? PhaseAlpha : 0.f);
		Ribbon->SetVariableFloat(TEXT("Largura"), W);
		Ribbon->SetVariableFloat(TEXT("Vida"), Phase == EEZCastPhase::Release ? 0.45f : 0.28f);
	}
	if (RunesMid)
	{
		RunesMid->SetScalarParameterValue(TEXT("Ativacao"), RuneLevel);
		RunesMid->SetScalarParameterValue(TEXT("Pulso"), Phase == EEZCastPhase::Release ? 0.45f * (1.f - PhaseAlpha) : 0.f);
		const float Grow = Phase == EEZCastPhase::Prep ? 0.55f + 0.25f * PhaseAlpha : (Phase == EEZCastPhase::Charge ? 0.8f + 0.2f * PhaseAlpha : 1.f);
		const float S = Style.RuneRadius * 2.f / 100.f * Grow;
		Runes->SetRelativeScale3D(FVector(S, S, 1.f));
	}
}

void AEZPowerFx::Finish(bool bCancelled)
{
	if (FadeTime >= 0.f)
	{
		return;
	}
	FadeTime = 0.f;
	FadeDuration = bCancelled ? 0.3f : AfterTime;
	if (Gather)
	{
		Gather->Deactivate();
	}
	if (Ribbon)
	{
		Ribbon->Deactivate();
	}
	// o pós-efeito fica no lugar (o herói já pode andar): solta do herói
	DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
	if (!bCancelled && Style.LingerCount > 0)
	{
		if (UNiagaraSystem* Fluxo = LoadObject<UNiagaraSystem>(nullptr, FluxoPath))
		{
			Linger = UNiagaraFunctionLibrary::SpawnSystemAttached(Fluxo, Root, NAME_None, FVector(0.f, 0.f, 70.f), FRotator::ZeroRotator,
				EAttachLocation::KeepRelativeOffset, false, false);
			if (Linger)
			{
				Linger->SetVariableLinearColor(TEXT("Cor"), Style.Color * 0.7f);
				Linger->SetVariableFloat(TEXT("Raio"), FMath::Max(60.f, Style.OrbitRadius * 0.8f));
				Linger->SetVariableFloat(TEXT("Velocidade"), 35.f);
				Linger->SetVariableFloat(TEXT("VidaMin"), 0.9f);
				Linger->SetVariableFloat(TEXT("VidaMax"), 1.8f);
				Linger->SetVariableFloat(TEXT("Intervalo"), 0.08f);
				Linger->SetVariableInt(TEXT("Quantidade"), Style.LingerCount);
				Linger->SetVariableVec3(TEXT("Gravidade"), FVector(0.f, 0.f, 55.f));
				Linger->Activate(true);
			}
		}
	}
}

void AEZPowerFx::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	float Fade = 1.f;
	if (FadeTime >= 0.f)
	{
		FadeTime += DeltaSeconds;
		const float K = FMath::Clamp(FadeTime / FMath::Max(0.05f, FadeDuration), 0.f, 1.f);
		Fade = 1.f - K;
		if (Linger && Linger->IsActive() && K > 0.55f)
		{
			Linger->Deactivate();   // as últimas partículas terminam a vida e somem sozinhas
		}
		if (K >= 1.f)
		{
			Destroy();
			return;
		}
		CrystalSpread = FMath::Min(1.f, CrystalSpread + DeltaSeconds * 1.5f);
		if (RunesMid)
		{
			RunesMid->SetScalarParameterValue(TEXT("Ativacao"), RuneLevel * Fade);
			RunesMid->SetScalarParameterValue(TEXT("Pulso"), 0.f);
		}
	}
	const float Speed = Phase == EEZCastPhase::Charge ? 160.f + 260.f * PhaseAlpha : 120.f;
	Spin += DeltaSeconds * Speed;
	if (Crystals->GetInstanceCount() > 0)
	{
		const float Appear = Phase == EEZCastPhase::Prep ? 0.f : (Phase == EEZCastPhase::Charge ? FMath::Min(1.f, PhaseAlpha * 2.f) : 1.f);
		UpdateCrystals(CrystalSpread, Appear * (1.f - CrystalSpread * 0.85f) * Fade);
	}
	Runes->SetRelativeRotation(FRotator(0.f, Spin * 0.25f, 0.f));
	// luz sutil: acompanha a carga e volta ao normal no pós-efeito
	Light->SetIntensity(Style.LightCandelas * LightLevel * Fade);
}
