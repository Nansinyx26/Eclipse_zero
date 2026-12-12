// Eclipse Zero · Estúdio da criação com MetaHuman: o personagem-base montado (ator filho) num altar escuro com três
// luzes; gira, aproxima (corpo, busto, rosto) e troca de pose. Cada mudança da aparência é aplicada na hora.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MetaHuman/EZMetaHumanTypes.h"
#include "EZMetaHumanStudio.generated.h"

class UCameraComponent;
class UChildActorComponent;
class UPointLightComponent;
class UStaticMesh;
class UStaticMeshComponent;

UCLASS()
class ECLIPSEZERO_API AEZMetaHumanStudio : public AActor
{
	GENERATED_BODY()

public:
	AEZMetaHumanStudio();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Mostra a aparência (troca de base recria o personagem). */
	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	void ShowLook(const FEZMetaHumanLook& Look);

	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	void AddYaw(float Degrees) { TargetYaw += Degrees; }

	/** 0 corpo inteiro, 1 busto, 2 rosto. */
	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	void SetZoom(int32 Level) { Zoom = FMath::Clamp(Level, 0, 2); }

	/** 0 parado, 1 andando, 2 correndo, 3 golpe, 4 golpe carregado. */
	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	void SetPose(int32 Pose);

	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	int32 GetPose() const { return PoseIndex; }

	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	int32 GetZoom() const { return Zoom; }

	/** O MetaHuman montado que está na prévia. */
	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	AActor* GetCharacter() const;

	static FText PoseName(int32 Pose);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<USceneComponent> Turntable;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UChildActorComponent> Character;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UCameraComponent> Camera;

private:
	void AddBlock(const TCHAR* Name, UStaticMesh* Mesh, const FVector& Location, const FVector& Scale, const FLinearColor& Color, float Glow);
	void PlayPose();

	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> KeyLight;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> FillLight;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> RimLight;

	FEZMetaHumanLook Current;
	int32 ShownBase = -1;
	float Yaw = 20.f;
	float TargetYaw = 20.f;
	int32 Zoom = 0;
	int32 PoseIndex = 0;
	FVector CameraNow = FVector::ZeroVector;
};
