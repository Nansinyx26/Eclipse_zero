#include "WorldSystem/EZGameMode.h"

#include "Characters/EZHeroCharacter.h"
#include "Characters/EZHeroDefinition.h"
#include "EclipseZero.h"
#include "Engine/GameInstance.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
#include "PlayerController/EZPlayerController.h"
#include "SaveSystem/EZSaveSubsystem.h"
#include "TimerManager.h"

AEZGameMode::AEZGameMode()
{
	DefaultPawnClass = AEZHeroCharacter::StaticClass();
	PlayerControllerClass = AEZPlayerController::StaticClass();
}

void AEZGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);
	HeroOption = UGameplayStatics::ParseOption(Options, TEXT("Hero"));
}

APawn* AEZGameMode::SpawnDefaultPawnFor_Implementation(AController* NewPlayer, AActor* StartSpot)
{
	APawn* Pawn = Super::SpawnDefaultPawnFor_Implementation(NewPlayer, StartSpot);
	AEZHeroCharacter* Hero = Cast<AEZHeroCharacter>(Pawn);
	if (!Hero)
	{
		return Pawn;
	}

	if (!HeroOption.IsEmpty())
	{
		// Ficha do herói: a versão v2 (DA_Hero_<Nome>_V2) e depois a MetaHuman (DA_Hero_<Nome>_MH) têm prioridade; a ficha anterior
		// continua de backup: ?Hero=Kael_Classico -> DA_Hero_Kael. Nomes exatos (?Hero=Kael_MH) também valem.
		auto Ficha = [](const FString& Name) { return FString::Printf(TEXT("/Game/EclipseZero/Data/Heroes/DA_Hero_%s.DA_Hero_%s"), *Name, *Name); };
		auto Existe = [](const FString& P) { return FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(P)); };
		FString Nome = HeroOption;
		const bool bClassico = Nome.EndsWith(TEXT("_Classico"), ESearchCase::IgnoreCase);
		Nome.RemoveFromEnd(TEXT("_Classico"), ESearchCase::IgnoreCase);
		FString Folder = Nome.ToLower();
		Folder[0] = FChar::ToUpper(Folder[0]);
		TArray<FString> Candidatas;
		if (!bClassico)
		{
			Candidatas.Add(Ficha(Folder + TEXT("_V2")));   // Kael v2: corpo inteiro MetaHuman + armadura modular + elmo
			Candidatas.Add(Ficha(Folder + TEXT("_MH")));
		}
		Candidatas.Add(Ficha(Nome));
		Candidatas.Add(Ficha(Folder));
		FString Path;
		UEZHeroDefinition* Def = nullptr;
		for (const FString& C : Candidatas)
		{
			Path = C;
			if (Existe(C) && (Def = LoadObject<UEZHeroDefinition>(nullptr, *C)) != nullptr)
			{
				break;
			}
		}
		if (Def)
		{
			if (Def != Hero->GetHeroDefinition())
			{
				Hero->ApplyHeroDefinition(Def);
			}
			UE_LOG(LogEclipseZero, Log, TEXT("Herói escolhido no menu: %s."), *Def->HeroId.ToString());
		}
		else
		{
			UE_LOG(LogEclipseZero, Warning, TEXT("Herói %s sem ficha (%s)."), *HeroOption, *Path);
		}
	}

	// "Continuar": aplica o salvamento depois que o herói terminou de nascer
	UEZSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEZSaveSubsystem>() : nullptr;
	if (Saves && Saves->PendingLoadSlot >= 0)
	{
		const int32 Slot = Saves->PendingLoadSlot;
		Saves->PendingLoadSlot = -1;
		TWeakObjectPtr<AEZHeroCharacter> WeakHero(Hero);
		GetWorldTimerManager().SetTimerForNextTick([Saves, WeakHero, Slot]()
		{
			if (WeakHero.IsValid())
			{
				Saves->LoadIntoHero(WeakHero.Get(), Slot);
			}
		});
	}
	return Pawn;
}
