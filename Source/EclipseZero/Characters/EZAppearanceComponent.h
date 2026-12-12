// Eclipse Zero · Aparência do personagem criado (Criacao3D de js/criacao/montagem.js do original): o corpo escolhido
// é a malha líder; rosto, cabelo, barba, bigode e o conjunto do Iniciado são malhas que seguem a pose do corpo
// (Leader Pose), já encaixadas pelo conversor do original. Cores (pele, cabelo, barba, olhos) e os fios da barba
// vão por parâmetros do M_EZPersonagem; os 7 controles do rosto por morph targets; altura e porte pela escala.
// O que fica dentro da roupa some (pés nas botas, mãos nas luvas, pernas nas calças, cabelo no capuz).

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Characters/EZCreatorData.h"
#include "EZAppearanceComponent.generated.h"

class USkeletalMeshComponent;
class USkeletalMesh;

UCLASS(ClassGroup = (EZ), meta = (BlueprintSpawnableComponent))
class ECLIPSEZERO_API UEZAppearanceComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	/** Monta o personagem no corpo líder. bWearStarter veste o conjunto do Iniciado. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Appearance")
	void Apply(const FEZCharacterProfile& InProfile, USkeletalMeshComponent* Leader, bool bWearStarter = true);

	UFUNCTION(BlueprintPure, Category = "EZ|Appearance")
	FName GetBodyId() const { return BodyId; }

	/** "vaga:peça" de cada malha visível (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Appearance")
	TArray<FString> DescribePieces() const;

	/** Peso atual de um morph target numa vaga (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Appearance")
	float GetMorphWeight(FName Slot, FName Morph) const;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Appearance")
	FEZCharacterProfile Profile;

	/** Índice do corpo (corpoG) e o id dele. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Appearance")
	int32 BodyIndex = 0;

	static const FName FormFields[7];

private:
	USkeletalMeshComponent* SlotFor(FName Slot, USkeletalMeshComponent* Leader);
	USkeletalMesh* LoadPiece(FName Piece) const;
	class UMaterialInstanceDynamic* Tint(USkeletalMeshComponent* Comp, FName Piece);
	void SetPiece(FName Slot, FName Piece, USkeletalMeshComponent* Leader);
	void HideBodyRegions(USkeletalMeshComponent* Leader, const TSet<FString>& Regions);
	int32 Field(FName Key, int32 Fallback = 0) const;
	FLinearColor FieldColor(FName Key, int32 Index) const;

	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<USkeletalMeshComponent>> Slots;

	UPROPERTY(Transient)
	TMap<FName, FName> SlotPieces;

	FName BodyId;
};
