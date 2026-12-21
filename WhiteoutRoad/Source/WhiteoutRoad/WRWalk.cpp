// Hands-on scavenging: the part of the director that lets the player walk a site in first person.
// The rules (what is lying around, how long the light lasts, what being late costs) live in UWRGame
// and data/scavenge.json. This file only builds the place, moves the player and reports what was carried back.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "SWRHud.h"
#include "WRAudio.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace
{
	const FLinearColor WkSnow(0.80f, 0.84f, 0.92f);
	const FLinearColor WkRoad(0.035f, 0.037f, 0.045f);
	const FLinearColor WkDark(0.02f, 0.02f, 0.025f);
	const FLinearColor WkWood(0.16f, 0.09f, 0.05f);
	const FLinearColor WkPine(0.03f, 0.09f, 0.06f);
	const FLinearColor WkMetal(0.22f, 0.23f, 0.25f);
	const FLinearColor WkWarm(1.0f, 0.62f, 0.25f);

	const float WalkHalf = 1900.f;      // the walkable square is 38 m across
	const float PlayerRadius = 35.f;
	const FVector2D WalkStart(-1450.f, -190.f);
	const FVector2D CarSpot(-1700.f, 0.f);
	const FVector2D CarHalf(280.f, 130.f);

	float DistToBox(const FVector2D& P, const FVector2D& C, const FVector2D& Half)
	{
		const float Dx = FMath::Max(FMath::Abs(P.X - C.X) - Half.X, 0.f);
		const float Dy = FMath::Max(FMath::Abs(P.Y - C.Y) - Half.Y, 0.f);
		return FMath::Sqrt(Dx * Dx + Dy * Dy);
	}
}

FVector AWRDirector::SiteOrigin() const
{
	return FVector(60000.f, 90000.f, 0.f);
}

bool AWRDirector::WalkCollides(const FVector2D& P, float Radius) const
{
	if (FMath::Abs(P.X) > WalkHalf - Radius || FMath::Abs(P.Y) > WalkHalf - Radius) { return true; }
	for (const FBox2D& B : WalkBlocks)
	{
		if (P.X > B.Min.X - Radius && P.X < B.Max.X + Radius && P.Y > B.Min.Y - Radius && P.Y < B.Max.Y + Radius) { return true; }
	}
	return false;
}

void AWRDirector::SetDaylight(float Light, bool bWalkLook)
{
	if (!Moon || !Fog) { return; }
	if (!bWalkLook)
	{
		Moon->SetIntensity(0.5f);
		Fog->SetFogInscatteringColor(FLinearColor(0.018f, 0.026f, 0.05f));
		return;
	}
	const float L = FMath::Clamp(Light, 0.f, 1.f);
	Moon->SetIntensity(FMath::Lerp(0.08f, 1.5f, L));
	Fog->SetFogInscatteringColor(FMath::Lerp(FLinearColor(0.006f, 0.009f, 0.02f), FLinearColor(0.07f, 0.085f, 0.13f), L));
}

// ------------------------------------------------------------------ the four kinds of place

void AWRDirector::BuildSite(const FString& SiteId, int32 SiteSeed)
{
	WalkBlocks.Reset();
	WalkPoints.Reset();
	bCaptureParts = true;

	FRandomStream Rng(SiteSeed);
	// Every place comes in two mirror images, so the same kind of stop does not always look the same.
	const float M = (SiteSeed & 1) ? -1.f : 1.f;
	USceneComponent* G = AddGroup(Root, SiteOrigin());

	auto V = [M](float X, float Y, float Z = 0.f) { return FVector(X, Y * M, Z); };
	auto Blk = [&](float X, float Y, float W, float D, float H, const FLinearColor& C)
	{
		Box(G, V(X, Y, H * 0.5f), FVector(W, D, H), C);
		WalkBlocks.Add(FBox2D(FVector2D(X - W * 0.5f, Y * M - D * 0.5f), FVector2D(X + W * 0.5f, Y * M + D * 0.5f)));
	};
	// A room with one doorway. Door: 0 = low X wall, 1 = high X wall, 2 = low Y wall, 3 = high Y wall.
	auto Room = [&](float CX, float CY, float W, float D, float H, int32 Door, const FLinearColor& C, float DoorW = 240.f)
	{
		const float T = 24.f;
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			const float Y = CY + Side * D * 0.5f;
			if (Door != (Side < 0 ? 2 : 3)) { Blk(CX, Y, W, T, H, C); }
			else
			{
				const float Seg = (W - DoorW) * 0.5f;
				Blk(CX - W * 0.5f + Seg * 0.5f, Y, Seg, T, H, C);
				Blk(CX + W * 0.5f - Seg * 0.5f, Y, Seg, T, H, C);
				Box(G, V(CX, Y, H - 25.f), FVector(DoorW, T, 50.f), C);
			}
			const float X = CX + Side * W * 0.5f;
			if (Door != (Side < 0 ? 0 : 1)) { Blk(X, CY, T, D, H, C); }
			else
			{
				const float Seg = (D - DoorW) * 0.5f;
				Blk(X, CY - D * 0.5f + Seg * 0.5f, T, Seg, H, C);
				Blk(X, CY + D * 0.5f - Seg * 0.5f, T, Seg, H, C);
				Box(G, V(X, CY, H - 25.f), FVector(T, DoorW, 50.f), C);
			}
		}
		Box(G, V(CX, CY, H + 10.f), FVector(W + 70.f, D + 70.f, 20.f), WkSnow);
		Box(G, V(CX, CY, 2.f), FVector(W, D, 4.f), FLinearColor(0.07f, 0.05f, 0.04f));
		AddPointLight(G, V(CX, CY, H - 60.f), FLinearColor(0.6f, 0.7f, 1.f), 1.2f, FMath::Max(W, D));
	};
	auto Pt = [&](float X, float Y, int32 Reach) { WalkPoints.Add({ FVector2D(X, Y * M), Reach }); };
	auto Wreck = [&](float X, float Y, bool bAlongX, const FLinearColor& C)
	{
		const float W = bAlongX ? 430.f : 180.f, D = bAlongX ? 180.f : 430.f;
		Blk(X, Y, W, D, 95.f, C);
		Box(G, V(X, Y, 125.f), FVector(W * 0.55f, D * 0.9f, 60.f), C * 0.7f);
		Box(G, V(X, Y, 160.f), FVector(W * 0.6f, D, 10.f), WkSnow);
	};

	// the car you came in, as something solid
	WalkBlocks.Add(FBox2D(CarSpot - CarHalf, CarSpot + CarHalf));

	if (SiteId == TEXT("highway"))
	{
		// a filling station: forecourt, canopy, kiosk, a lorry that never left
		Box(G, V(0, 0, 1.5f), FVector(3800, 3800, 3), FLinearColor(0.30f, 0.32f, 0.36f));
		for (int32 sx = -1; sx <= 1; sx += 2) { for (int32 sy = -1; sy <= 1; sy += 2) { Blk(200 + sx * 420, sy * 320, 30, 30, 430, WkMetal); } }
		Box(G, V(200, 0, 445), FVector(1000, 800, 30), FLinearColor(0.55f, 0.1f, 0.08f));
		Box(G, V(200, 0, 465), FVector(1020, 820, 12), WkSnow);
		Blk(0, 0, 60, 120, 160, FLinearColor(0.6f, 0.6f, 0.62f));
		Blk(400, 0, 60, 120, 160, FLinearColor(0.6f, 0.6f, 0.62f));
		Room(1300, 900, 900, 700, 300, 2, FLinearColor(0.3f, 0.31f, 0.34f));
		Blk(900, -900, 900, 260, 300, FLinearColor(0.35f, 0.36f, 0.38f));
		Blk(1480, -900, 200, 250, 220, FLinearColor(0.1f, 0.18f, 0.35f));
		Wreck(-600, 700, true, FLinearColor(0.2f, 0.2f, 0.22f));
		Wreck(-300, -800, true, FLinearColor(0.3f, 0.08f, 0.06f));
		Wreck(1500, -200, false, FLinearColor(0.08f, 0.16f, 0.12f));
		Blk(500, 1500, 220, 130, 130, FLinearColor(0.05f, 0.2f, 0.1f));
		Box(G, V(-1200, 1500, 300), FVector(14, 14, 600), WkMetal);
		Box(G, V(-1200, 1500, 560), FVector(20, 260, 130), FLinearColor(0.6f, 0.5f, 0.05f));

		Pt(-1000, 300, 0); Pt(-900, -400, 0); Pt(-600, 540, 0); Pt(-300, -650, 0); Pt(-1200, -700, 0); Pt(-400, 150, 0); Pt(-1300, 600, 0); Pt(-700, -100, 0);
		Pt(60, -180, 1); Pt(400, 180, 1); Pt(200, 330, 1); Pt(700, -640, 1); Pt(500, 1370, 1); Pt(-200, 1200, 1); Pt(900, 300, 1);
		Pt(1100, 900, 2); Pt(1500, 1050, 2); Pt(1550, 750, 2); Pt(1500, -1250, 2); Pt(1750, -600, 2); Pt(1700, 1700, 2); Pt(300, 1750, 2);
	}
	else if (SiteId == TEXT("town"))
	{
		// one block of a main street: two shops and a chemist you can get into, an alley between them
		Box(G, V(0, 0, 1.5f), FVector(3800, 700, 3), FLinearColor(0.24f, 0.26f, 0.30f));
		Room(-600, 850, 900, 800, 320, 2, FLinearColor(0.16f, 0.13f, 0.11f));
		Room(700, 850, 1000, 800, 320, 2, FLinearColor(0.12f, 0.13f, 0.16f));
		Blk(1580, 900, 600, 900, 520, FLinearColor(0.1f, 0.1f, 0.11f));
		Blk(-1500, 1000, 700, 700, 420, FLinearColor(0.13f, 0.11f, 0.1f));
		Room(300, -850, 1000, 800, 320, 3, FLinearColor(0.14f, 0.16f, 0.14f));
		Blk(-900, -900, 1000, 900, 450, FLinearColor(0.11f, 0.1f, 0.1f));
		Blk(1450, -900, 880, 900, 600, FLinearColor(0.09f, 0.1f, 0.12f));
		Wreck(900, -120, true, FLinearColor(0.2f, 0.2f, 0.22f));
		Blk(-1300, 520, 200, 120, 130, FLinearColor(0.05f, 0.2f, 0.1f));
		for (int32 i = -1; i <= 1; ++i)
		{
			Box(G, V(i * 1100.f, 400, 230), FVector(12, 12, 460), WkDark);
			AddShape(G, Sphere, V(i * 1100.f, 400, 470), FRotator::ZeroRotator, FVector(0.4f), WkWarm * 4.f, true);
			AddPointLight(G, V(i * 1100.f, 380, 440), WkWarm, i == 0 ? 10.f : 0.f, 1700.f);
		}
		Box(G, V(300, -440, 290), FVector(300, 10, 60), FLinearColor(0.1f, 0.5f, 0.2f) * 3.f, FRotator::ZeroRotator, true);

		Pt(-1200, -200, 0); Pt(-1000, 250, 0); Pt(-700, -280, 0); Pt(-400, 200, 0); Pt(-1350, 380, 0); Pt(-100, -250, 0); Pt(-1500, -300, 0); Pt(-200, 100, 0);
		Pt(500, 250, 1); Pt(900, -280, 1); Pt(1300, 200, 1); Pt(25, 600, 1); Pt(-600, 620, 1); Pt(300, -620, 1); Pt(700, 620, 1);
		Pt(-900, 1100, 2); Pt(-300, 1050, 2); Pt(400, 1100, 2); Pt(1000, 1050, 2); Pt(0, -1100, 2); Pt(600, -1050, 2); Pt(25, 1600, 2); Pt(1800, 0, 2);
	}
	else if (SiteId == TEXT("cabin"))
	{
		// a cabin in a clearing, a woodshed, a well
		Room(900, 200, 900, 700, 300, 0, WkWood);
		Box(G, V(1150, 420, 400), FVector(70, 70, 200), FLinearColor(0.12f, 0.1f, 0.1f));
		Room(300, -1100, 500, 400, 240, 3, WkWood * 0.8f, 200.f);
		Blk(1500, 1100, 150, 150, 240, WkWood * 0.7f);
		Blk(200, 700, 300, 100, 110, WkWood);
		Blk(-300, -300, 140, 140, 90, FLinearColor(0.25f, 0.25f, 0.27f));
		Blk(-800, 600, 500, 60, 60, WkWood * 0.9f);
		for (int32 i = 0; i < 14; ++i)
		{
			// trees inside the clearing are solid, and kept clear of the paths to the doors
			const FVector2D P(Rng.FRandRange(-1700, 1800), Rng.FRandRange(-1800, 1800));
			bool bFree = DistToBox(P, CarSpot, CarHalf) > 500.f && DistToBox(P, FVector2D(900, 200 * M), FVector2D(700, 600)) > 60.f && DistToBox(P, FVector2D(300, -1100 * M), FVector2D(400, 450)) > 60.f;
			for (const FWalkPoint& W : WalkPoints) { bFree = bFree && FVector2D::Distance(W.Pos, P) > 170.f; }
			if (!bFree || FVector2D::Distance(P, WalkStart) < 400.f) { continue; }
			AddTree(G, FVector(P.X, P.Y, 0), Rng.FRandRange(0.8f, 1.3f));
			WalkBlocks.Add(FBox2D(P - FVector2D(30, 30), P + FVector2D(30, 30)));
		}

		Pt(-1100, 300, 0); Pt(-1000, -350, 0); Pt(-700, 150, 0); Pt(-800, 470, 0); Pt(-500, -330, 0); Pt(-1300, -600, 0); Pt(-500, 500, 0); Pt(-1200, 700, 0);
		Pt(200, 600, 1); Pt(0, 0, 1); Pt(300, -750, 1); Pt(-200, -900, 1); Pt(100, 1100, 1); Pt(350, 200, 1); Pt(-100, 400, 1);
		Pt(700, 100, 2); Pt(1200, 350, 2); Pt(1100, 0, 2); Pt(650, 400, 2); Pt(300, -1150, 2); Pt(1500, 950, 2); Pt(1600, -800, 2); Pt(900, 1300, 2);
	}
	else
	{
		// a farm off the back roads: barn, farmhouse, a tractor in the yard
		Room(1000, 700, 1200, 900, 450, 0, FLinearColor(0.3f, 0.07f, 0.05f), 320.f);
		Room(600, -1000, 900, 700, 300, 3, FLinearColor(0.5f, 0.5f, 0.46f));
		Blk(-200, 500, 300, 180, 200, FLinearColor(0.1f, 0.3f, 0.12f));
		Blk(-700, -500, 150, 150, 120, FLinearColor(0.6f, 0.5f, 0.2f));
		Blk(-520, -570, 150, 150, 120, FLinearColor(0.6f, 0.5f, 0.2f));
		Blk(200, -200, 250, 80, 60, WkMetal);
		Wreck(-900, 900, true, FLinearColor(0.12f, 0.2f, 0.3f));
		Blk(1700, -300, 260, 260, 10, WkMetal);
		AddShape(G, Cylinder, V(1700, -300, 350), FRotator::ZeroRotator, FVector(2.6f, 2.6f, 7.f), FLinearColor(0.4f, 0.41f, 0.43f));
		AddShape(G, Cone, V(1700, -300, 760), FRotator::ZeroRotator, FVector(2.8f, 2.8f, 1.2f), WkSnow);

		Pt(-1100, -300, 0); Pt(-900, -700, 0); Pt(-600, -340, 0); Pt(-1000, 400, 0); Pt(-900, 730, 0); Pt(-400, 300, 0); Pt(-1300, 650, 0); Pt(-500, 0, 0);
		Pt(-200, 690, 1); Pt(200, -80, 1); Pt(100, 300, 1); Pt(280, 700, 1); Pt(600, -500, 1); Pt(0, -900, 1); Pt(-300, 1300, 1);
		Pt(800, 500, 2); Pt(1400, 900, 2); Pt(1300, 450, 2); Pt(700, 950, 2); Pt(400, -1100, 2); Pt(850, -1200, 2); Pt(1700, -650, 2); Pt(1500, -1500, 2);
	}

	// a fence round the lot, with a gap where the car came in, and the woods behind it
	const float F = WalkHalf + 40.f;
	for (int32 Side = -1; Side <= 1; Side += 2)
	{
		Box(G, FVector(0, Side * F, 70), FVector(F * 2, 8, 12), WkWood);
		Box(G, FVector(0, Side * F, 120), FVector(F * 2, 8, 12), WkWood);
		if (Side > 0)
		{
			Box(G, FVector(F, 0, 70), FVector(8, F * 2, 12), WkWood);
			Box(G, FVector(F, 0, 120), FVector(8, F * 2, 12), WkWood);
		}
		else
		{
			for (int32 Half = -1; Half <= 1; Half += 2)
			{
				Box(G, FVector(-F, Half * (F + 350) * 0.5f, 70), FVector(8, F - 350, 12), WkWood);
				Box(G, FVector(-F, Half * (F + 350) * 0.5f, 120), FVector(8, F - 350, 12), WkWood);
			}
		}
		for (int32 i = -6; i <= 6; ++i)
		{
			Box(G, FVector(i * 320, Side * F, 70), FVector(14, 14, 140), WkWood);
			if (Side > 0 || FMath::Abs(i) > 1) { Box(G, FVector(Side * F, i * 320, 70), FVector(14, 14, 140), WkWood); }
		}
	}
	Box(G, FVector(-F - 1500, 0, 1), FVector(3000, 520, 2), WkRoad);
	for (int32 i = 0; i < 44; ++i)
	{
		const float A = Rng.FRandRange(0.f, 2.f * PI), R = Rng.FRandRange(2500.f, 3900.f);
		const FVector P(FMath::Cos(A) * R, FMath::Sin(A) * R, 0);
		if (P.X < -1500 && FMath::Abs(P.Y) < 700) { continue; }
		AddTree(G, P, Rng.FRandRange(0.9f, 1.6f));
	}

	// Make sure every spot can be walked to. A spot that cannot is moved next to the car and reported.
	const int32 N = 76;
	const float Cell = WalkHalf * 2.f / N;
	TArray<uint8> Seen; Seen.SetNumZeroed(N * N);
	auto CellOf = [&](const FVector2D& P) { return FIntPoint(FMath::Clamp(FMath::FloorToInt32((P.X + WalkHalf) / Cell), 0, N - 1), FMath::Clamp(FMath::FloorToInt32((P.Y + WalkHalf) / Cell), 0, N - 1)); };
	TArray<FIntPoint> Queue; Queue.Add(CellOf(WalkStart)); Seen[Queue[0].Y * N + Queue[0].X] = 1;
	for (int32 Head = 0; Head < Queue.Num(); ++Head)
	{
		const FIntPoint C = Queue[Head];
		const FIntPoint Next[] = { FIntPoint(C.X + 1, C.Y), FIntPoint(C.X - 1, C.Y), FIntPoint(C.X, C.Y + 1), FIntPoint(C.X, C.Y - 1) };
		for (const FIntPoint& Q : Next)
		{
			if (Q.X < 0 || Q.Y < 0 || Q.X >= N || Q.Y >= N || Seen[Q.Y * N + Q.X]) { continue; }
			if (WalkCollides(FVector2D(-WalkHalf + (Q.X + 0.5f) * Cell, -WalkHalf + (Q.Y + 0.5f) * Cell), PlayerRadius)) { continue; }
			Seen[Q.Y * N + Q.X] = 1; Queue.Add(Q);
		}
	}
	int32 Bad = 0;
	for (FWalkPoint& W : WalkPoints)
	{
		const FIntPoint C = CellOf(W.Pos);
		if (!Seen[C.Y * N + C.X] || WalkCollides(W.Pos, 20.f))
		{
			UE_LOG(LogWhiteout, Warning, TEXT("Site '%s': the spot at %.0f, %.0f cannot be reached; moved next to the car."), *SiteId, W.Pos.X, W.Pos.Y);
			W.Pos = WalkStart + FVector2D(120.f + 70.f * Bad, -260.f);
			++Bad;
		}
	}
	UE_LOG(LogWhiteout, Display, TEXT("Site '%s' built (seed %d): %d spots, %d could not be reached, %d solid things."), *SiteId, SiteSeed, WalkPoints.Num(), Bad, WalkBlocks.Num());

	// Lay the pickups out: each one goes to a free spot of its own distance band, the better finds further in.
	const FWRScreen& S = Game->GetScreen();
	const FWRJ& Visuals = Data->Scavenge[TEXT("visuals")];
	TArray<int32> Free;
	for (int32 i = 0; i < WalkPoints.Num(); ++i) { Free.Add(i); }
	for (int32 i = Free.Num() - 1; i > 0; --i) { Free.Swap(i, Rng.RandRange(0, i)); }
	WalkPickups.Reset();
	for (int32 i = 0; i < S.Pickups.Num(); ++i)
	{
		const FWRPickup& Pk = S.Pickups[i];
		int32 Best = INDEX_NONE;
		for (int32 k = 0; k < Free.Num(); ++k)
		{
			if (Best == INDEX_NONE || FMath::Abs(WalkPoints[Free[k]].Reach - Pk.Reach) < FMath::Abs(WalkPoints[Free[Best]].Reach - Pk.Reach)) { Best = k; }
		}
		FVector2D At = WalkStart + FVector2D(150.f + 60.f * i, 260.f);
		if (Best != INDEX_NONE) { At = WalkPoints[Free[Best]].Pos; Free.RemoveAt(Best); }

		const FWRJ& Vis = Visuals[Pk.Kind];
		const FLinearColor Col(Vis[TEXT("color")][0].N(), Vis[TEXT("color")][1].N(), Vis[TEXT("color")][2].N());
		const FVector Size = FVector(Vis[TEXT("size")][0].N(), Vis[TEXT("size")][1].N(), Vis[TEXT("size")][2].N()) * 1.6;
		const FString& Shape = Vis[TEXT("shape")].S();
		UStaticMesh* Mesh = Shape == TEXT("cylinder") ? Cylinder.Get() : (Shape == TEXT("cone") ? Cone.Get() : (Shape == TEXT("sphere") ? Sphere.Get() : Cube.Get()));
		const bool bSpecial = Pk.Kind == TEXT("item");
		const bool bLit = S.bGlow || bSpecial;

		FWalkPickup W;
		W.Index = i;
		W.Pos = FVector(At.X, At.Y, 0);
		USceneComponent* Grp = AddGroup(G, W.Pos, FRotator(0, Rng.FRandRange(0.f, 360.f), 0));
		// a real prop if art.json has one for this kind of thing; the glow for a scout still goes on top
		const FString ArtSlot = Pk.Kind == TEXT("fuel") ? TEXT("fuel_can") : (Pk.Kind == TEXT("food") ? TEXT("tin") : (Pk.Kind == TEXT("water") ? TEXT("bottle") : (Pk.Kind == TEXT("med") ? TEXT("medkit") : (Pk.Kind == TEXT("scrap") ? TEXT("scrap") : TEXT("crate")))));
		const bool bReal = PlaceArtMesh(Grp, ArtSlot, FVector::ZeroVector, FRotator::ZeroRotator, FMath::Max3(Size.X, Size.Y, Size.Z), false) != nullptr;
		if (!bReal) { AddShape(Grp, Mesh, FVector(0, 0, Size.Z * 0.5f + 2.f), FRotator::ZeroRotator, Size / 100.0, bLit ? Col * 3.f : Col, bLit, false); }
		if (!bReal && Vis.Has(TEXT("cross")))
		{
			const FLinearColor Cross(Vis[TEXT("cross")][0].N(), Vis[TEXT("cross")][1].N(), Vis[TEXT("cross")][2].N());
			Box(Grp, FVector(0, 0, Size.Z + 3.f), FVector(Size.X * 0.7f, Size.Y * 0.22f, 2.f), Cross);
			Box(Grp, FVector(0, 0, Size.Z + 3.f), FVector(Size.X * 0.22f, Size.Y * 0.7f, 2.f), Cross);
		}
		if (bLit)
		{
			// what a scout's eye picks out from across the lot
			AddShape(Grp, Cylinder, FVector(0, 0, 140.f), FRotator::ZeroRotator, FVector(0.03f, 0.03f, 2.2f), Col * 2.f, true, false);
			AddPointLight(Grp, FVector(0, 0, 50.f), Col, 0.8f, 350.f);
		}
		W.Group = Grp;
		WalkPickups.Add(W);
	}

	WalkLantern = AddPointLight(G, FVector(WalkStart.X, WalkStart.Y, 150.f), FLinearColor(1.f, 0.85f, 0.65f), 2.f, 1300.f);
	bCaptureParts = false;
}

// ------------------------------------------------------------------ out of the car and back

void AWRDirector::BeginWalk()
{
	if (!Game || bWalking || Game->GetScreen().Type != EWRScreenType::Scavenge) { return; }
	FWRScreen S = Game->GetScreen();
	FString TestSite; // -WRSite=cabin shows a chosen kind of place, for checking each one
	if (FParse::Value(FCommandLine::Get(), TEXT("WRSite="), TestSite) && Data->Scavenge[TEXT("sites")].Has(*TestSite)) { S.Site = TestSite; }
	BuildSite(S.Site, S.SiteSeed);

	bWalking = true;
	WalkCarried.Reset();
	WalkTrail.Reset();
	WalkPos = WalkStart;
	WalkYaw = 12.f; WalkPitch = -4.f;
	WalkTimeTotal = WalkTimeLeft = FMath::Max(10.f, (float)S.TimeLimit);
	WalkClock = 0.f; WalkBob = 0.f; WalkTarget = -1; bWalkAtCar = false;
	WalkFollowers = S.Scavengers;
	WalkFollowers.Remove(TEXT("player")); // going alone: nobody trails behind you
	WalkHud = FWRWalkHud();
	WalkHud.SiteLabel = Data->Scavenge[TEXT("sites")][S.Site][TEXT("label")].S();
	WalkHud.Hint = Data->Scavenge[TEXT("text")][TEXT("hint")].S();
	WalkHud.CarryLimit = S.CarryLimit;

	// the car at the way in, the people who stayed behind sitting in it, the scavengers on foot
	const bool bHasCar = Game->HasCar() && CarSeats.Num() > 0 && CarRoot;
	if (CarRoot)
	{
		CarRoot->SetWorldLocationAndRotation(SiteOrigin() + FVector(CarSpot.X, CarSpot.Y, 0), FRotator::ZeroRotator);
		CarRoot->SetVisibility(Game->HasCar(), true);
	}
	const TArray<FString> Party = Game->GetPartyIds();
	for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures)
	{
		if (!Fig.Value) { continue; }
		const int32 PartyIndex = Party.IndexOfByKey(Fig.Key);
		if (WalkFollowers.Contains(Fig.Key))
		{
			Fig.Value->AttachToComponent(Root, FAttachmentTransformRules::KeepRelativeTransform);
			Fig.Value->SetRelativeScale3D(FVector(1.0));
			Fig.Value->SetRelativeLocation(SiteOrigin() + FVector(WalkStart.X - 120.f, WalkStart.Y - 90.f * (1 + WalkFollowers.IndexOfByKey(Fig.Key)), 0));
			Fig.Value->SetVisibility(true, true);
		}
		else if (bHasCar && PartyIndex != INDEX_NONE && PartyIndex + 1 < CarSeats.Num())
		{
			Fig.Value->AttachToComponent(CarRoot, FAttachmentTransformRules::KeepRelativeTransform);
			Fig.Value->SetRelativeLocationAndRotation(CarSeats[PartyIndex + 1] + FVector(8, 0, -30), FRotator::ZeroRotator);
			Fig.Value->SetRelativeScale3D(FVector(0.9, 0.9, 0.5));
			Fig.Value->SetVisibility(true, true);
		}
		else { Fig.Value->SetVisibility(false, true); }
	}

	UseLook(); // out of a realistic scene into a low-poly site: people and car change with it

	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetInputMode(FInputModeGameOnly());
		PC->bShowMouseCursor = false;
	}
	FadeState = 2; CutFade = 1.f; bDeath = false; DeathFade = 0.f;
	SetDaylight(1.f, true);
	FocusId.Reset();
	UpdateAudio();
	if (Audio) { Audio->PlayOnce(TEXT("door"), 0.8f); }
	if (Hud.IsValid()) { Hud->OnNewScreen(); }
	UE_LOG(LogWhiteout, Display, TEXT("Walk started at '%s' (%s): %d things lying around, %d seconds of light, carry limit %d, %d on foot with you."),
		*S.Title, *S.Site, S.Pickups.Num(), S.TimeLimit, S.CarryLimit, WalkFollowers.Num());
}

void AWRDirector::EndWalk(bool bLate)
{
	if (!bWalking) { return; }
	bWalking = false;
	for (int32 i = WalkParts.Num() - 1; i >= 0; --i) { if (WalkParts[i]) { WalkParts[i]->DestroyComponent(); } }
	WalkParts.Reset();
	WalkPickups.Reset(); WalkBlocks.Reset(); WalkPoints.Reset(); WalkTrail.Reset(); WalkFollowers.Reset();
	WalkLantern = nullptr;
	WalkHud = FWRWalkHud();
	SetDaylight(1.f, false);

	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		FInputModeGameAndUI Mode;
		Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		Mode.SetHideCursorDuringCapture(false);
		PC->SetInputMode(Mode);
		PC->bShowMouseCursor = true;
	}
	const int32 Carried = WalkCarried.Num();
	if (Audio) { Audio->PlayOnce(TEXT("door"), 0.8f); }
	Game->ActScavenge(WalkCarried, bLate);
	WalkCarried.Reset();
	OnScreenChanged(true);
	UE_LOG(LogWhiteout, Display, TEXT("Walk ended: carried %d, %s. Next screen: '%s'. Notes: %s"), Carried, bLate ? TEXT("caught by the dark") : TEXT("back in time"),
		*Game->GetScreen().Title, *FString::Join(Game->GetScreen().Notes, TEXT("; ")));
}

bool AWRDirector::TryPickup()
{
	if (!WalkPickups.IsValidIndex(WalkTarget) || WalkPickups[WalkTarget].bTaken) { return false; }
	if (WalkCarried.Num() >= WalkHud.CarryLimit) { return false; }
	FWalkPickup& W = WalkPickups[WalkTarget];
	W.bTaken = true;
	if (USceneComponent* Grp = W.Group.Get()) { Grp->SetVisibility(false, true); }
	WalkCarried.Add(W.Index);
	WalkTarget = -1;
	if (Audio) { Audio->PlayOnce(TEXT("tick"), 0.9f); }
	return true;
}

void AWRDirector::TickWalk(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	WalkClock += Dt;
	if (!AutoWalkMode.IsEmpty())
	{
		AutoWalk(Dt);
		if (!bWalking) { return; }
	}

	// look
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	WalkYaw = FRotator::NormalizeAxis(WalkYaw + MX * 2.2f);
	WalkPitch = FMath::Clamp(WalkPitch + MY * 2.2f, -70.f, 70.f);

	// walk, sliding along whatever is in the way
	const float Fwd = ((PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up)) ? 1.f : 0.f) - ((PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down)) ? 1.f : 0.f);
	const float Side = ((PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right)) ? 1.f : 0.f) - ((PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left)) ? 1.f : 0.f);
	const float YawRad = FMath::DegreesToRadians(WalkYaw);
	const FVector2D Ahead(FMath::Cos(YawRad), FMath::Sin(YawRad));
	const FVector2D Rightward(-Ahead.Y, Ahead.X);
	FVector2D Move = Ahead * Fwd + Rightward * Side;
	if (!Move.IsNearlyZero())
	{
		Move = Move.GetSafeNormal() * (PC->IsInputKeyDown(EKeys::LeftShift) ? 600.f : 430.f) * Dt;
		if (!WalkCollides(FVector2D(WalkPos.X + Move.X, WalkPos.Y), PlayerRadius)) { WalkPos.X += Move.X; }
		if (!WalkCollides(FVector2D(WalkPos.X, WalkPos.Y + Move.Y), PlayerRadius)) { WalkPos.Y += Move.Y; }
		WalkBob += Dt * 11.f;
	}

	// whoever came along follows in your footsteps
	if (!WalkTrail.Num() || FVector2D::Distance(WalkTrail.Last(), WalkPos) > 45.f)
	{
		WalkTrail.Add(WalkPos);
		if (WalkTrail.Num() > 40) { WalkTrail.RemoveAt(0); }
	}
	for (int32 k = 0; k < WalkFollowers.Num(); ++k)
	{
		USceneComponent* Fig = Figures.FindRef(WalkFollowers[k]);
		const int32 At = WalkTrail.Num() - 1 - 4 * (k + 1);
		if (!Fig || At < 0) { continue; }
		// they walk at the pace of a person, two steps off, and make room when you come back towards them
		const FVector2D Was = FVector2D(Fig->GetRelativeLocation() - SiteOrigin());
		FVector2D Now = Was;
		const FVector2D Way = WalkTrail[At] - Was;
		if (Way.Size() > 12.f && FVector2D::Distance(WalkTrail[At], WalkPos) > 170.f) { Now += Way.GetSafeNormal() * FMath::Min((float)Way.Size(), (Way.Size() > 500.f ? 620.f : 440.f) * Dt); }
		const FVector2D Off = Now - WalkPos;
		if (Off.Size() < 130.f)
		{
			// out of the way to the side, not backwards along the path
			const FVector2D Aside = Off.Size() > 1.f ? Off.GetSafeNormal() : Rightward;
			const FVector2D Step = Now + Aside * FMath::Min(130.f - (float)Off.Size(), 460.f * Dt);
			if (!WalkCollides(Step, 25.f)) { Now = Step; }
		}
		const float Gone = (float)FVector2D::Distance(Now, Was);
		float& Steps = WalkSteps.FindOrAdd(WalkFollowers[k]);
		Steps += Gone;
		const float Pace = Gone > 0.5f * Dt * 100.f ? 1.f : 0.f;
		const FVector2D Facing = Pace > 0.f ? Now - Was : WalkPos - Now;
		const float Yaw = FMath::FixedTurn((float)Fig->GetRelativeRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2((float)Facing.Y, (float)Facing.X)), 260.f * Dt);
		// a stride is about 75 cm: they rise and lean with every step
		const float Stride = Steps / 75.f * PI;
		Fig->SetRelativeLocationAndRotation(SiteOrigin() + FVector(Now.X, Now.Y, Pace * 4.f * FMath::Abs(FMath::Sin(Stride))), FRotator(-3.f * Pace, Yaw, 2.5f * Pace * FMath::Sin(Stride)));
	}

	// the light goes
	WalkTimeLeft -= Dt * WalkTimeScale;
	const float Light = FMath::Clamp(WalkTimeLeft / WalkTimeTotal, 0.f, 1.f);
	SetDaylight(Light, true);
	if (WalkLantern)
	{
		WalkLantern->SetWorldLocation(SiteOrigin() + FVector(WalkPos.X, WalkPos.Y, 150.f));
		WalkLantern->SetIntensity(4.f + 8.f * (1.f - Light));
	}

	// what is in reach
	WalkTarget = -1;
	float BestDist = 290.f;
	WalkHud.Labels.Reset();
	for (int32 i = 0; i < WalkPickups.Num(); ++i)
	{
		const FWalkPickup& W = WalkPickups[i];
		if (W.bTaken) { continue; }
		const FVector2D To(W.Pos.X - WalkPos.X, W.Pos.Y - WalkPos.Y);
		const float Dist = To.Size();
		const float Facing = Dist > 1.f ? FVector2D::DotProduct(To / Dist, Ahead) : 1.f;
		if (Dist < BestDist && (Facing > 0.55f || Dist < 110.f)) { BestDist = Dist; WalkTarget = i; }
		if (Dist < 750.f)
		{
			FVector2D Screen;
			if (PC->ProjectWorldLocationToScreen(SiteOrigin() + W.Pos + FVector(0, 0, 70), Screen))
			{
				WalkHud.Labels.Add({ Screen, Game->GetScreen().Pickups[W.Index].Label, FMath::Clamp((750.f - Dist) / 250.f, 0.f, 1.f) });
			}
		}
	}
	const float CarDist = DistToBox(WalkPos, CarSpot, CarHalf);
	bWalkAtCar = CarDist < 170.f;
	if (CarDist > 500.f)
	{
		FVector2D Screen;
		if (PC->ProjectWorldLocationToScreen(SiteOrigin() + FVector(CarSpot.X, CarSpot.Y, 230), Screen)) { WalkHud.Labels.Add({ Screen, TEXT("The car"), 0.75f }); }
	}

	const bool bUse = PC->WasInputKeyJustPressed(EKeys::E);
	const bool bClick = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
	const bool bFull = WalkCarried.Num() >= WalkHud.CarryLimit;
	if ((bUse || bClick) && WalkTarget >= 0 && !bFull) { TryPickup(); }
	else if (bUse && bWalkAtCar) { EndWalk(false); return; }
	if (WalkTimeLeft <= 0.f) { EndWalk(true); return; }

	// what the HUD says
	WalkHud.TimeLeft = FMath::Max(0.f, WalkTimeLeft);
	WalkHud.TimeTotal = WalkTimeTotal;
	WalkHud.Carried = WalkCarried.Num();
	TArray<FString> Order; TMap<FString, int32> Counts;
	for (int32 Index : WalkCarried)
	{
		const FString& Label = Game->GetScreen().Pickups[Index].Label;
		if (!Counts.Contains(Label)) { Order.Add(Label); }
		Counts.FindOrAdd(Label) += 1;
	}
	TArray<FString> Bits;
	for (const FString& Label : Order) { Bits.Add(FString::Printf(TEXT("%s x%d"), *Label, Counts[Label])); }
	WalkHud.CarriedText = FString::Printf(TEXT("Carrying %d of %d"), WalkCarried.Num(), WalkHud.CarryLimit) + (Bits.Num() ? TEXT(":   ") + FString::Join(Bits, TEXT(",  ")) : FString());
	if (WalkTarget >= 0) { WalkHud.Prompt = bFull ? FString(TEXT("Your hands are full. Take it back to the car.")) : TEXT("E   Pick up: ") + Game->GetScreen().Pickups[WalkPickups[WalkTarget].Index].Label; }
	else if (bWalkAtCar) { WalkHud.Prompt = TEXT("E   Load up and drive on"); }
	else { WalkHud.Prompt.Reset(); }
}

// ------------------------------------------------------------------ automation for the launch check
// -WRAutoWalk=back : press W and move the mouse for a second (checks the controls reach the walk), stand still
//                    for a screenshot, pick things up, go back to the car.
// -WRAutoWalk=late : the same, but stay out until the light is gone. Use with -WRWalkTimeScale=20.

void AWRDirector::AutoWalk(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FInputDeviceId Device = IPlatformInputDeviceMapper::Get().GetDefaultInputDevice();
	AutoWalkClock += Dt;
	if (AutoWalkStage == 1)
	{
		AutoWalkStage = 2; AutoWalkClock = 0.f;
		AutoWalkFrom = WalkPos; AutoWalkYawFrom = WalkYaw;
		PC->InputKey(FInputKeyEventArgs(nullptr, Device, EKeys::W, IE_Pressed, (uint64)0));
	}
	else if (AutoWalkStage == 2)
	{
		PC->InputKey(FInputKeyEventArgs(nullptr, Device, EKeys::MouseX, 3.f, Dt, 1, (uint64)0));
		if (AutoWalkClock > 1.2f)
		{
			PC->InputKey(FInputKeyEventArgs(nullptr, Device, EKeys::W, IE_Released, (uint64)0));
			UE_LOG(LogWhiteout, Display, TEXT("Walk controls check: holding W moved %.0f cm, moving the mouse turned %.0f degrees."),
				FVector2D::Distance(AutoWalkFrom, WalkPos), FMath::Abs(FRotator::NormalizeAxis(WalkYaw - AutoWalkYawFrom)));
			WalkPos = WalkStart; WalkYaw = 12.f; WalkPitch = -4.f;
			WalkTrail.Reset();
			for (int32 k = 0; k < WalkFollowers.Num(); ++k)
			{
				if (USceneComponent* Fig = Figures.FindRef(WalkFollowers[k])) { Fig->SetRelativeLocation(SiteOrigin() + FVector(WalkStart.X + 260.f + 110.f * k, WalkStart.Y - 240.f - 60.f * k, 0)); }
			}
			AutoWalkStage = 3; AutoWalkClock = 0.f;
		}
	}
	else if (AutoWalkStage == 3)
	{
		if (AutoWalkClock > 6.f) { AutoWalkStage = 4; AutoWalkClock = 0.f; }
	}
	else if (AutoWalkStage == 4 && AutoWalkClock > 0.3f)
	{
		AutoWalkClock = 0.f;
		const int32 Want = AutoWalkMode == TEXT("late") ? FMath::Min(3, WalkHud.CarryLimit) : WalkHud.CarryLimit;
		int32 Next = INDEX_NONE;
		for (int32 i = 0; i < WalkPickups.Num(); ++i) { if (!WalkPickups[i].bTaken) { Next = i; break; } }
		if (Next == INDEX_NONE || WalkCarried.Num() >= Want)
		{
			AutoWalkStage = 5;
			if (AutoWalkMode != TEXT("late")) { WalkPos = WalkStart; EndWalk(false); }
			return;
		}
		WalkPos = FVector2D(WalkPickups[Next].Pos.X, WalkPickups[Next].Pos.Y);
		WalkTarget = Next;
		TryPickup();
	}
}
