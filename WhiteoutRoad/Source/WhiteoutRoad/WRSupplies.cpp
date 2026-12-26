// Whiteout Road: the supplies, seen on the car. Part of AWRDirector.
// One object for each tin, bottle, can, dose and part the car carries, up to a cap of each kind: fuel cans and scrap
// on the roof rack (the load bed for a truck), water, food and medicine in the boot. They thin out as the stock runs
// down and come back after a good stop. The layout is data/supplies.json; tools/supplies/layout.js is the same
// arithmetic, tested by tools/supplies/check.js. The rules are not touched: this only reads the stock.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRGame.h"
#include "Components/StaticMeshComponent.h"
#include "Misc/Paths.h"

void AWRDirector::ClearSupplies()
{
	for (USceneComponent* C : SupplyParts)
	{
		if (!C || !IsValid(C)) { continue; }
		// a group does not take its children with it when it goes
		TArray<USceneComponent*> Load; C->GetChildrenComponents(true, Load);
		for (USceneComponent* L : Load) { if (L) { L->DestroyComponent(); } }
		C->DestroyComponent();
	}
	SupplyParts.Reset();
	SupplyKey.Reset();
}

void AWRDirector::UpdateSupplies()
{
	if (!Game || !CarRoot) { return; }
	// off until each car has been looked at with its load (the debug menu, F8)
	if (Tune(TEXT("supplies.show"), 0.f) < 0.5f) { if (SupplyParts.Num()) { ClearSupplies(); } return; }
	if (!bSuppliesLoaded)
	{
		bSuppliesLoaded = true;
		if (!FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("supplies.json")), SuppliesData) || !SuppliesData.IsObj())
		{
			UE_LOG(LogWhiteout, Warning, TEXT("Supplies: data/supplies.json is missing or broken; the car shows no supplies."));
			SuppliesData = FWRJ();
		}
	}
	if (!SuppliesData.IsObj() || !Game->HasCar()) { ClearSupplies(); return; }

	// rebuilt only when the car or a count changes
	const FString CarId = Game->GetCarId();
	FString Key = CarId + (RealCar ? TEXT("|real") : TEXT("|low"));
	for (const FWRJ& Kind : SuppliesData[TEXT("order")].Arr) { Key += FString::Printf(TEXT("|%d"), Game->GetRes(Kind.S())); }
	if (Key == SupplyKey) { return; }
	ClearSupplies();
	SupplyKey = Key;

	// parts made here belong to the car, not to a moment or a walk that happens to be recording what it builds
	const bool bWasParts = bCaptureParts, bWasSeq = bCaptureSeq;
	bCaptureParts = false; bCaptureSeq = false;

	const FWRJ& Like = SuppliesData[TEXT("like")][CarId];
	const FString Shape = SuppliesData[TEXT("cars")][CarId].IsObj() ? CarId : (Like.S().IsEmpty() ? FString(TEXT("minivan")) : Like.S());
	const FWRJ& Car = SuppliesData[TEXT("cars")][Shape];
	// the block car and the realistic one take turns on screen (ShowRealScene): each gets its own copy, on its own parent
	BuildSupplyArea(CarRoot, Car[TEXT("low")]);
	if (RealCar)
	{
		// a vehicle of our own has its own measured place for the load; while it is not on this machine a ready-made one stands in for it and has lost its "else" (InitRealWreck)
		const FWRJ& Own = SuppliesData[TEXT("own")][CarId];
		const bool bOurs = Own.IsObj() && WreckArt[TEXT("vehicles")][CarId].Has(TEXT("else"));
		BuildSupplyArea(RealCar, bOurs ? Own : Car[TEXT("real")]);
	}

	bCaptureParts = bWasParts; bCaptureSeq = bWasSeq;
}

void AWRDirector::BuildSupplyArea(USceneComponent* Parent, const FWRJ& Areas)
{
	if (!Parent || !Areas.IsObj()) { return; }
	// a group of its own, so that ShowRealScene hides and shows it with its car
	USceneComponent* G = AddGroup(Parent, FVector::ZeroVector, FRotator::ZeroRotator);
	SupplyParts.Add(G);
	const float Gap = (float)SuppliesData[TEXT("gap")].N();
	const FWRJ& RailCol = SuppliesData[TEXT("rails")];
	TMap<FString, float> Cursor;
	for (const FWRJ& KindId : SuppliesData[TEXT("order")].Arr)
	{
		const FString Kind = KindId.S();
		const FWRJ& K = SuppliesData[TEXT("kinds")][Kind];
		if (!K.IsObj()) { continue; }
		const FString AreaId = K[TEXT("area")].S();
		const FWRJ& A = Areas[AreaId];
		if (!A.IsObj()) { continue; }
		const float SX = (float)K[TEXT("size")][0].N(), SY = (float)K[TEXT("size")][1].N(), SZ = (float)K[TEXT("size")][2].N();
		if (SX <= 0.f || SY <= 0.f || SZ <= 0.f) { continue; }
		const int32 High = FMath::Max(1, K[TEXT("layers")].I());
		const int32 Max = FMath::Max(0, K[TEXT("max")].I());
		const float AreaY = (float)A[TEXT("y")].N(), AreaZ = (float)A[TEXT("z")].N();
		const int32 Cols = FMath::Max(1, FMath::FloorToInt((AreaY + Gap) / (SY + Gap)));
		const int32 PerLayer = FMath::DivideAndRoundUp(FMath::Max(1, Max), High);
		const int32 Rows = FMath::DivideAndRoundUp(PerLayer, Cols);
		const float* Was = Cursor.Find(AreaId);
		const float X0 = Was ? *Was : (float)A[TEXT("x")][0].N();
		Cursor.Add(AreaId, X0 + Rows * (SX + Gap));

		// rails under the roof load, once for each area that asks for them
		if (A[TEXT("rails")].B() && !Was)
		{
			const float X1 = (float)A[TEXT("x")][1].N(), Len = X1 - (float)A[TEXT("x")][0].N();
			const FLinearColor Rc(RailCol[0].N(), RailCol[1].N(), RailCol[2].N());
			for (int32 sy = -1; sy <= 1; sy += 2) { Box(G, FVector(X1 - Len * 0.5f, sy * AreaY * 0.5f, AreaZ - 2.f), FVector(Len, 4.f, 4.f), Rc); }
		}

		const int32 N = FMath::Clamp(Game->GetRes(Kind), 0, Max);
		const FLinearColor Col(K[TEXT("color")][0].N(), K[TEXT("color")][1].N(), K[TEXT("color")][2].N());
		const bool bRound = K[TEXT("shape")].S() == TEXT("cylinder");
		// real cans, bottles and boxes where they are on this machine; several kinds of tin take turns
		TArray<FString> Models;
		for (const FWRJ& M : K[TEXT("models")].Arr) { if (IsOwnProp(M.S())) { Models.Add(M.S()); } }
		const float Width = Cols * SY + (Cols - 1) * Gap;
		for (int32 i = 0; i < N; ++i)
		{
			// bottom layer first, then across, then forwards: the top and the front empty first
			const int32 Layer = i / (Cols * Rows), j = i % (Cols * Rows);
			const int32 Col_ = j % Cols, Row = j / Cols;
			const FVector At(X0 + Row * (SX + Gap) + SX * 0.5f, -Width * 0.5f + Col_ * (SY + Gap) + SY * 0.5f, AreaZ + Layer * SZ + SZ * 0.5f);
			// a little colour from one to the next, so that a row reads as separate things; never random, so nothing moves between screens
			const float Shade = 0.88f + 0.12f * (float)((i * 7) % 5) / 4.f;
			if (Models.Num())
			{
				// the block car keeps its shapes: the two looks are never mixed
				if (Parent == RealCar)
				{
					const float Turn = bRound ? (float)((i * 67) % 50) - 25.f : (float)((i * 37) % 7) - 3.f;
					PlaceArtMesh(G, Models[(i * 5 + i / 3) % Models.Num()], At - FVector(0, 0, SZ * 0.5f), FRotator(0, Turn, 0), 0.f, false);
					continue;
				}
			}
			if (bRound) { AddShape(G, Cylinder, At, FRotator::ZeroRotator, FVector(SX, SY, SZ) / 100.0, Col * Shade); }
			else { Box(G, At, FVector(SX, SY, SZ), Col * Shade); }
		}
	}
	// made between two switches of the look, it starts out the way its car is now: new components are not hidden by their parent
	G->SetHiddenInGame(RealCar && (Parent == RealCar ? !bLookReal : bLookReal), true);
	G->SetVisibility(Parent->IsVisible(), true);
}
