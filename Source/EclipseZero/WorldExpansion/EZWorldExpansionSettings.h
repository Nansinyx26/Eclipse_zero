// Eclipse Zero · Expansão do mundo (prompt mestre v2.5, Fase 1; docs/eclipse-zero/FASE_1_RELATORIO.md).
// Decide qual mapa o jogo abre: o mundo expandido de ~20 km (L_Eclipse_Mundo_20k) ou o mapa clássico de 2 km
// (L_Eclipse_Mundo). Tudo novo é desligável (regra 15): bEnableWorldExpansion = false volta ao mapa clássico sem apagar
// nada. Editável em Project Settings → Game → "Eclipse Zero · Expansão do mundo" (grava no DefaultGame.ini).

#pragma once

#include "CoreMinimal.h"
#include "Engine/DeveloperSettings.h"
#include "EZWorldExpansionSettings.generated.h"

UCLASS(Config = Game, DefaultConfig, meta = (DisplayName = "Eclipse Zero · Expansão do mundo"))
class ECLIPSEZERO_API UEZWorldExpansionSettings : public UDeveloperSettings
{
	GENERATED_BODY()

public:
	UEZWorldExpansionSettings();

	/** Liga a expansão: um jogo novo (e o "Continuar") abre o mundo expandido em vez do mapa clássico. */
	UPROPERTY(Config, EditAnywhere, Category = "Mundo")
	bool bEnableWorldExpansion = true;

	/** Mapa do mundo expandido (Fase 1: ~30 km de lado, Tools/Mundo/fase1_mundo.sh com MUNDO=30k; o 20k fica de reserva). */
	UPROPERTY(Config, EditAnywhere, Category = "Mundo", meta = (AllowedClasses = "/Script/Engine.World"))
	FSoftObjectPath ExpandedWorldMap;

	/** Mapa clássico de 2 km (Aurora, Velmora): usado com a expansão desligada ou se o mapa expandido não existir. */
	UPROPERTY(Config, EditAnywhere, Category = "Mundo", meta = (AllowedClasses = "/Script/Engine.World"))
	FSoftObjectPath ClassicWorldMap;

	/** Pacote do mapa que o jogo deve abrir, ex. "/Game/EclipseZero/Maps/L_Eclipse_Mundo_20k". */
	static FString GetGameMapPackage();

	virtual FName GetCategoryName() const override { return TEXT("Game"); }
};
