// What the dawn is made of: the Sleeper, and the people on the ice who are too many and too far away to have faces.
// The scenes themselves are WRDawn.inl, a part of WRMoments.cpp. See docs/big-scenes.md, "The dawn".
#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRGame.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/Paths.h"

/** How it lies and stands: data/sleeper.json. Another model needs only another file. */
const FWRJ& AWRDirector::ReadSleeper()
{
	if (SleeperData.IsNull() && !FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("sleeper.json")), SleeperData))
	{
		UE_LOG(LogWhiteout, Warning, TEXT("data/sleeper.json could not be read: nothing gets up at the dawn."));
		FWRJ::Parse(TEXT("{\"meshes\":{}}"), SleeperData);
	}
	return SleeperData;
}

/** One part of it. Until the model has been brought into Unreal it is a round shape of about that size: a hill in the haze. */
USceneComponent* AWRDirector::SleeperPart(USceneComponent* Parent, const FString& Part, const FVector& Where)
{
	const FString Path = ReadSleeper()[TEXT("folder")].S() / (TEXT("SM_Sleeper_") + Part);
	UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *(Path + TEXT(".SM_Sleeper_") + Part), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Mesh)
	{
		const FLinearColor Stone(0.2f, 0.23f, 0.28f);
		if (Part == TEXT("Body")) { return AddShape(Parent, Sphere, Where + FVector(0, 0, 30000), FRotator::ZeroRotator, FVector(300, 520, 800), Stone, false, false); }
		if (Part == TEXT("Head")) { return AddShape(Parent, Sphere, Where + FVector(0, 0, 77000), FRotator::ZeroRotator, FVector(200, 230, 250), Stone, false, false); }
		if (Part == TEXT("Arm")) { return AddShape(Parent, Sphere, Where, FRotator::ZeroRotator, FVector(700, 90, 60), Stone, false, false); }
		return nullptr;
	}
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(Mesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetupAttachment(Parent);
	C->SetRelativeLocation(Where);
	C->RegisterComponent();
	if (bCaptureSeq) { SeqParts.Add(C); }
	return C;
}

/** People who stand on the ice and look out to sea, from Near to Far in front of On, Wide across. In five groups, so that they can set off one after the other. Nobody stands in the lane in the middle. */
TArray<USceneComponent*> AWRDirector::AddCrowd(const FVector& On, int32 Many, float Near, float Far, float Wide, float Lane)
{
	TArray<USceneComponent*> Out;
	FRandomStream Dice(1911);
	static const FLinearColor Dress[5] = { { 0.03f, 0.034f, 0.045f }, { 0.06f, 0.04f, 0.032f }, { 0.08f, 0.022f, 0.02f }, { 0.045f, 0.055f, 0.045f }, { 0.07f, 0.062f, 0.05f } };
	for (int32 g = 0; g < 5; ++g)
	{
		USceneComponent* G = AddGroup(Root, On);
		UInstancedStaticMeshComponent* Parts[2];
		for (int32 k = 0; k < 2; ++k)
		{
			UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
			C->SetMobility(EComponentMobility::Movable);
			C->SetStaticMesh(Sphere);
			C->bDisallowNanite = true;
			C->SetMaterial(0, GetMid(k ? FLinearColor(0.05f, 0.036f, 0.03f) : Dress[g], false));
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetupAttachment(G);
			C->RegisterComponent();
			if (bCaptureSeq) { SeqParts.Add(C); }
			Parts[k] = C;
		}
		for (int32 i = 0; i < Many / 5; ++i)
		{
			const double X = Near + (Far - Near) * FMath::Pow(Dice.FRand(), 1.3f), Y = (Dice.FRand() - 0.5f) * Wide * (0.35 + X / Far), S = Dice.FRandRange(0.9f, 1.05f), Yaw = Dice.FRandRange(-9.f, 9.f);
			if (FMath::Abs(Y) < Lane * X) { continue; }
			// a long coat, and a head
			Parts[0]->AddInstance(FTransform(FRotator(0, Yaw, 0), FVector(X, Y, 74. * S), FVector(0.4, 0.52, 1.56) * S));
			Parts[1]->AddInstance(FTransform(FRotator(0, Yaw, 0), FVector(X + 3., Y, 161. * S), FVector(0.2, 0.18, 0.25) * S));
		}
		Out.Add(G);
	}
	return Out;
}
