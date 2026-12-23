// Our own snow-covered things (tools/vehicles/snow_trees.py and snow_shapes.py): conifers that sway with the storm, ploughed banks,
// drifts, snow on roofs. What is not on this machine is left out, or its old stand-in is used: nothing here makes a scene go low-poly.
// Every model has its snow on the -X side, so it is turned until +X is the way the wind blows. How to place more: docs/snow.md.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

/** The yaw, seen from the parent, at which a model's +X points down the wind. */
float AWRDirector::WindYaw(const USceneComponent* Parent) const
{
	return (float)(StormWind().Rotation().Yaw - (Parent ? Parent->GetComponentRotation().Yaw : 0.0));
}

/** A tree turned at random would have its snow on any side: only a little of the chance is kept. */
float AWRDirector::PineYaw(const USceneComponent* Parent, float Chance) const
{
	return WindYaw(Parent) + 30.f * (FMath::Frac(FMath::Abs(Chance) / 360.f) - 0.5f);
}

UStaticMeshComponent* AWRDirector::AddSnowPiece(USceneComponent* Parent, const FString& Slot, const FVector& Loc, float Yaw, const FVector& Scale)
{
	UStaticMesh* Mesh = Cast<UStaticMesh>(ArtAsset(Slot));
	if (!Mesh || !Parent) { return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Parent);
	C->SetStaticMesh(Mesh);
	C->SetRelativeLocationAndRotation(Loc, FRotator(0, Yaw, 0));
	C->SetRelativeScale3D(Scale);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->RegisterComponent();
	if (bCaptureSeq) { SeqParts.Add(C); }
	if (bCaptureParts) { WalkParts.Add(C); }
	return C;
}

UStaticMeshComponent* AWRDirector::AddOwnTree(USceneComponent* Parent, const FVector& Loc, float Yaw, float Scale)
{
	if (!Parent) { return nullptr; }
	// which of the five: from where it stands, so that a place looks the same every time. The small ones are mostly young trees
	const uint32 Pick = HashCombine(GetTypeHash(FMath::RoundToInt32(Loc.X)), GetTypeHash(FMath::RoundToInt32(Loc.Y)));
	const uint32 Of = Pick % 20, Young = Scale < 0.55f ? 9 : 3;
	const TCHAR* Slot = Of < Young ? TEXT("snow_pine_young") : Of < Young + 1 ? TEXT("snow_pine_dead") : Of < Young + 4 ? TEXT("snow_pine_slim") : (Of % 2) ? TEXT("snow_pine_a") : TEXT("snow_pine_b");
	const float Size = Scale * 1.3f; // the sizes in the data were chosen for the tree we used before
	const float Side = (Pick / 20) % 2 ? 1.f : -1.f; // half of them mirrored: ten shapes instead of five
	UStaticMeshComponent* C = AddSnowPiece(Parent, Slot, Loc, PineYaw(Parent, Yaw), FVector(Size, Size * Side, Size));
	if (!C) { return nullptr; }
	C->ComponentTags.Add(TEXT("Pine")); // the crash film and the close-up cameras look for trees by this
	C->WorldPositionOffsetDisableDistance = 6000; // nobody sees twigs move further off
	C->SetCastShadow(!bCaptureSeq); // as with every tree that rushes past
	for (int32 i = 0; i < C->GetNumMaterials(); ++i)
	{
		UMaterialInterface* M = C->GetMaterial(i);
		if (!M) { continue; }
		TObjectPtr<UMaterialInstanceDynamic>& Mid = PineMids.FindOrAdd(M);
		if (!Mid) { Mid = UMaterialInstanceDynamic::Create(M, this); }
		C->SetMaterial(i, Mid);
	}
	return C;
}

/** How hard the trees are blown about: 0 they stand still. */
void AWRDirector::SwayPines(float Strength)
{
	for (const auto& P : PineMids) { if (P.Value) { P.Value->SetScalarParameterValue(TEXT("Sway"), Strength); } }
}

/** What the wind lays down behind a vehicle that has stood there for hours. */
void AWRDirector::AddLeeSnow(USceneComponent* Vehicle, const UStaticMesh* Body)
{
	if (!Vehicle || !Body) { return; }
	const FBox Box = Body->GetBoundingBox();
	const FVector2D Half(Box.GetExtent().X, Box.GetExtent().Y), Mid(Box.GetCenter().X, Box.GetCenter().Y);
	const float Yaw = WindYaw(Vehicle), Rad = FMath::DegreesToRadians(Yaw);
	const FVector2D Way(FMath::Cos(Rad), FMath::Sin(Rad));
	const double AX = FMath::Abs(Way.X), AY = FMath::Abs(Way.Y);
	const double Reach = FMath::Min(Half.X / FMath::Max(AX, 0.01), Half.Y / FMath::Max(AY, 0.01)); // from its middle to where the wind leaves it
	const float Wide = FMath::Clamp((float)(2.0 * (Half.X * AY + Half.Y * AX)) / 190.f, 0.7f, 2.6f);
	const FVector2D At = Mid + Way * (Reach * 0.9);
	AddSnowPiece(Vehicle, TEXT("snow_tail"), FVector(At.X, At.Y, 0), Yaw, FVector(FMath::Clamp(Wide, 0.8f, 1.4f), Wide, FMath::Clamp(Wide, 0.85f, 1.3f)));
}

/** Snow on a roof. Cap: where its middle is, half its length, half its width, and if wanted how thick it is, 1 to 3. False: we have none. */
bool AWRDirector::AddRoofCap(USceneComponent* Vehicle, const FWRJ& Cap, float Top)
{
	const int32 Thick = Cap.Arr.Num() > 3 ? FMath::Clamp(Cap[3].I(), 1, 3) : Cap[1].N() > 200.0 ? 3 : 2;
	return AddSnowPiece(Vehicle, FString::Printf(TEXT("snow_cap_%d"), Thick), FVector(Cap[0].N(), 0, Top - 3.f), 0.f, FVector(Cap[1].N() / 100.0, Cap[2].N() / 100.0, 1.0)) != nullptr;
}

/** "snowy" in a scene: {"slot", "at": [x, y, z], "yaw" (left out: down the wind), "size": 1 or [x, y, z], "to": [x, y] for a row of pieces end to end} */
void AWRDirector::AddSnowy(USceneComponent* Parent, const FWRJ& List)
{
	for (const FWRJ& E : List.Arr)
	{
		const FVector At(E[TEXT("at")][0].N(), E[TEXT("at")][1].N(), E[TEXT("at")].Arr.Num() > 2 ? E[TEXT("at")][2].N() : 0.0);
		const FWRJ& Of = E[TEXT("size")];
		const FVector Size = Of.Arr.Num() > 2 ? FVector(Of[0].N(), Of[1].N(), Of[2].N()) : FVector(E.Has(TEXT("size")) ? Of.N() : 1.0);
		if (!E.Has(TEXT("to"))) { AddSnowPiece(Parent, E[TEXT("slot")].S(), At, E.Has(TEXT("yaw")) ? (float)E[TEXT("yaw")].N() : WindYaw(Parent), Size); continue; }
		// a bank on the right hand of whoever goes from "at" to "to": its steep side is towards them
		const FVector2D From(At.X, At.Y), Way = FVector2D(E[TEXT("to")][0].N(), E[TEXT("to")][1].N()) - From;
		const double One = 770.0 * Size.X;
		const int32 Many = FMath::CeilToInt32(Way.Size() / One - 0.01);
		const double Each = Way.Size() / FMath::Max(1, Many); // a little shorter than they are, so that the row ends where it should
		const FVector2D Go = Way.GetSafeNormal();
		const float Yaw = (float)FMath::RadiansToDegrees(FMath::Atan2(Go.Y, Go.X));
		for (int32 i = 0; i < Many; ++i)
		{
			const FVector2D P = From + Go * (Each * (i + 0.5));
			AddSnowPiece(Parent, (i % 2) ? TEXT("snow_bank_b") : TEXT("snow_bank_a"), FVector(P.X, P.Y, At.Z), Yaw, FVector(Size.X * Each / One, Size.Y, Size.Z));
		}
	}
}
