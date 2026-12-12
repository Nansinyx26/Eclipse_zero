#include "Characters/EZCreatorData.h"

UEZCreatorData* UEZCreatorData::Get()
{
	static TWeakObjectPtr<UEZCreatorData> Cached;
	if (!Cached.IsValid())
	{
		Cached = LoadObject<UEZCreatorData>(nullptr, TEXT("/Game/EclipseZero/Data/Creator/DA_Criacao.DA_Criacao"));
	}
	return Cached.Get();
}

const FEZCreatorField* UEZCreatorData::FindField(FName Key) const
{
	return Fields.FindByPredicate([Key](const FEZCreatorField& F) { return F.Key == Key; });
}

const FEZCreatorClass* UEZCreatorData::FindClass(FName Id) const
{
	return Classes.FindByPredicate([Id](const FEZCreatorClass& C) { return C.Id == Id; });
}

TMap<FName, int32> UEZCreatorData::DefaultAppearance(FName ClassId) const
{
	TMap<FName, int32> A;
	for (const FEZCreatorField& F : Fields)
	{
		A.Add(F.Key, F.Default);
	}
	if (const FEZCreatorClass* C = FindClass(ClassId))
	{
		A.Append(C->DefaultAppearance);
	}
	return A;
}
