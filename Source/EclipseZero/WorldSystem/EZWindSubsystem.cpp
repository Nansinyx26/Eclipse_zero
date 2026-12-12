#include "WorldSystem/EZWindSubsystem.h"

#include "DynamicWindParameters.h"
#include "EclipseZero.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"

namespace
{
	// ez.Vento <intensidade> [velocidade] [direção°] [rajadas]
	FAutoConsoleCommandWithWorldAndArgs GEZWindCommand(
		TEXT("ez.Vento"),
		TEXT("Vento do jogo: ez.Vento <intensidade 0-5> [velocidade] [direção em graus] [rajadas 0-1]"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UEZWindSubsystem* Wind = World ? World->GetSubsystem<UEZWindSubsystem>() : nullptr;
			if (!Wind || Args.Num() < 1)
			{
				return;
			}
			const float I = FCString::Atof(*Args[0]);
			const float S = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 15.f;
			const float Y = Args.Num() > 2 ? FCString::Atof(*Args[2]) : 35.f;
			Wind->SetBaseWind(I, S, Y, 2.f);
			if (Args.Num() > 3)
			{
				Wind->SetGusts(FCString::Atof(*Args[3]));
			}
		}));

	// ez.IrPara <x_cm> <y_cm> [yaw]: leva o jogador a um ponto do mapa (testes e benchmarks); a proteção de queda
	// (UEZFallGuardComponent) segura o herói até o chão carregar e pousa.
	FAutoConsoleCommandWithWorldAndArgs GEZGotoCommand(
		TEXT("ez.IrPara"),
		TEXT("Leva o jogador a um ponto do mapa: ez.IrPara <x_cm> <y_cm> [yaw]"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
			APawn* Pawn = PC ? PC->GetPawn() : nullptr;
			if (!Pawn || Args.Num() < 2)
			{
				return;
			}
			const float Yaw = Args.Num() > 2 ? FCString::Atof(*Args[2]) : Pawn->GetActorRotation().Yaw;
			Pawn->SetActorLocationAndRotation(FVector(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]), 0.f),
				FRotator(0.f, Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
			PC->SetControlRotation(FRotator(-10.f, Yaw, 0.f));
			UE_LOG(LogEclipseZero, Log, TEXT("ez.IrPara %s %s"), *Args[0], *Args[1]);
		}));
}

bool UEZWindSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

void UEZWindSubsystem::SetBaseWind(float Intensity, float InSpeed, float InDirectionYaw, float BlendSeconds)
{
	StartIntensity = BaseIntensity;
	TargetIntensity = FMath::Max(0.f, Intensity);
	BlendDuration = FMath::Max(0.f, BlendSeconds);
	BlendTime = 0.f;
	Speed = FMath::Max(0.f, InSpeed);
	DirectionYaw = InDirectionYaw;
	UE_LOG(LogEclipseZero, Log, TEXT("Vento: intensidade %.2f, velocidade %.1f, direção %.0f°."), TargetIntensity, Speed,
		DirectionYaw);
}

void UEZWindSubsystem::SetGusts(float Strength, float PeriodSeconds)
{
	GustStrength = FMath::Clamp(Strength, 0.f, 1.f);
	GustPeriod = FMath::Max(1.f, PeriodSeconds);
}

FVector UEZWindSubsystem::GetWindDirection() const
{
	return FRotator(0.f, DirectionYaw, 0.f).Vector();
}

void UEZWindSubsystem::Tick(float DeltaTime)
{
	Clock += DeltaTime;
	if (BlendDuration > 0.f && BlendTime < BlendDuration)
	{
		BlendTime += DeltaTime;
		BaseIntensity = FMath::InterpEaseInOut(StartIntensity, TargetIntensity, FMath::Clamp(BlendTime / BlendDuration, 0.f, 1.f), 2.f);
	}
	else
	{
		BaseIntensity = TargetIntensity;
	}
	// rajadas: duas senoides fora de fase + ruído, sempre >= 0 (não sincroniza com nada fixo)
	const float W = 2.f * PI / GustPeriod;
	const float G = 0.5f + 0.5f * (0.6f * FMath::Sin(Clock * W) + 0.4f * FMath::Sin(Clock * W * 2.37f + 1.3f));
	const float Noise = FMath::PerlinNoise1D(Clock * 0.37f) * 0.5f + 0.5f;
	CurrentIntensity = BaseIntensity * (1.f + GustStrength * FMath::Clamp(G * 0.7f + Noise * 0.3f, 0.f, 1.f));

	// o plugin suaviza do lado dele; não precisa mandar todo quadro
	PushTimer -= DeltaTime;
	if (PushTimer <= 0.f)
	{
		PushTimer = 0.1f;
		PushToDynamicWind();
	}
}

void UEZWindSubsystem::PushToDynamicWind()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	// O subsistema do plugin é procurado por reflexão: o header dele depende de arquivos internos do plugin.
	static UClass* WindClass = FindObject<UClass>(nullptr, TEXT("/Script/DynamicWind.DynamicWindSubsystem"));
	UWorldSubsystem* Plugin = WindClass ? Cast<UWorldSubsystem>(World->GetSubsystemBase(WindClass)) : nullptr;
	UFunction* Fn = Plugin ? Plugin->FindFunction(TEXT("UpdateWindParameters")) : nullptr;
	if (!Fn)
	{
		return;
	}
	struct FArgs
	{
		FDynamicWindParameters Parameters;
	} Args;
	Args.Parameters.WindDirection = GetWindDirection();
	Args.Parameters.WindSpeed = Speed;
	Args.Parameters.WindAmplitude = CurrentIntensity;
	Plugin->ProcessEvent(Fn, &Args);
}
