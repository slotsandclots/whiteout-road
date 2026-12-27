// Hands-on scavenging: the part of the director that lets the player walk a site in first person.
// The rules (what is lying around, how long the light lasts, what being late costs) live in UWRGame
// and data/scavenge.json. This file only builds the place, moves the player and reports what was carried back.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "SWRHud.h"
#include "WRAudio.h"
#include "WRPoseAnim.h"
#include "Components/SkeletalMeshComponent.h"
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

/** Is there a clear line from the player's eyes to that spot, or a wall in between? */
bool AWRDirector::WalkSees(const FVector2D& To) const { return WalkSees(WalkPos, To); }

bool AWRDirector::WalkSees(const FVector2D& From, const FVector2D& To) const
{
	const FVector2D D = To - From;
	for (int32 i = 0; i < WalkBlocks.Num() && i < WalkTops.Num(); ++i)
	{
		if (WalkTops[i] < 165.f) { continue; }
		const FBox2D& B = WalkBlocks[i];
		double In = 0.0, Out = 1.0;
		for (int32 k = 0; k < 2 && In <= Out; ++k)
		{
			if (FMath::Abs(D[k]) < 0.01) { if (From[k] < B.Min[k] || From[k] > B.Max[k]) { In = 2.0; } continue; }
			const double A = (B.Min[k] - From[k]) / D[k], Z = (B.Max[k] - From[k]) / D[k];
			In = FMath::Max(In, FMath::Min(A, Z)); Out = FMath::Min(Out, FMath::Max(A, Z));
		}
		if (In <= Out) { return false; }
	}
	return true;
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
	Moon->SetIntensity(FMath::Lerp(0.08f, 1.5f, L) * (bSiteReal ? 0.57f : 1.f)); // the realistic look is filmed with a wider lens opening
	WalkHaze = FMath::Lerp(FLinearColor(0.006f, 0.009f, 0.02f), FLinearColor(0.07f, 0.085f, 0.13f), L);
	Fog->SetFogInscatteringColor(WalkHaze);
}

// ------------------------------------------------------------------ the four kinds of place

void AWRDirector::BuildSite(const FString& SiteId, int32 SiteSeed)
{
	WalkBlocks.Reset();
	WalkTops.Reset();
	WalkDry.Reset();
	WalkPoints.Reset();
	bCaptureParts = true;

	FRandomStream Rng(SiteSeed);
	// Every place comes in two mirror images, so the same kind of stop does not always look the same.
	const float M = (SiteSeed & 1) ? -1.f : 1.f;
	USceneComponent* G = AddGroup(Root, SiteOrigin());

	auto V = [M](float X, float Y, float Z = 0.f) { return FVector(X, Y * M, Z); };

	// the same place in the realistic look: other walls, trees and cars where the plain ones would be
	const bool bNew = bSiteReal = bRealWreck && RealSets.Num() > 0 && ScenesData[TEXT("sites")][TEXT("on")].B();
	if (bNew) { MakeWalls(); }
	FWallLook Skin;
	Skin.Kind = SiteId == TEXT("cabin") ? 0.f : SiteId == TEXT("town") ? 2.f : SiteId == TEXT("highway") ? 3.f : 1.f;
	Skin.Seed = 1.f + (SiteSeed % 17);
	auto Snow = [&](const FVector& At, const FVector& Size) { if (bNew) { AddSnowed(G, At, Size); } else { Box(G, At, Size, WkSnow); } };
	TArray<FVector2D> Trunks;
	auto Tree = [&](const FVector& At, float Scale) { Trunks.Add(FVector2D(At.X, At.Y)); if (bNew) { AddRealTree(G, At - FVector(0, 0, 6), Scale * 217.f, Scale * 0.5f); } else { AddTree(G, At, Scale); } };
	auto Road = [&](float From, float To, float Y) { for (float X = From; X <= To; X += 1540.f) { AddRealRoadTile(G, X, Y); } };
	auto Solid = [&](float X, float Y, float W, float D, float H)
	{
		WalkBlocks.Add(FBox2D(FVector2D(X - W * 0.5f, Y * M - D * 0.5f), FVector2D(X + W * 0.5f, Y * M + D * 0.5f)));
		WalkTops.SetNumZeroed(WalkBlocks.Num());
		WalkTops.Last() = H;
	};
	struct FRoomAt { float X, Y, W, D; int32 Door; };
	TArray<FRoomAt> Rooms;
	auto Blk = [&](float X, float Y, float W, float D, float H, const FLinearColor& C)
	{
		if (bNew)
		{
			FWallLook L = Skin;
			const bool bThin = FMath::Min(W, D) <= 30.f, bSmall = !bThin && H <= 230.f && FMath::Max(W, D) <= 330.f;
			if (bThin) { L.Drift = 0.35f; } // a wall of a room is seen from inside too
			if (bSmall && SiteId != TEXT("cabin")) { L.Kind = 3.3f; }
			if (C.R == WkWood.R || C.B < C.R * 0.4f) { L.Kind = SiteId == TEXT("cabin") && H > 200.f ? 0.f : 1.f; }
			if (H >= 280.f && FMath::Max(W, D) >= 420.f) { L.Cols = 1; L.Rows = FMath::Max(1, FMath::RoundToInt32(H / 300.f)); }
			L.Seed += WalkBlocks.Num() * 0.37f;
			L.Tint = C * (L.Kind > 1.5f && L.Kind < 3.1f ? 1.7f : 1.2f);
			AddBlock(G, V(X, Y, 0), FVector(W, D, H), L, bThin ? 0.f : 14.f);
		}
		else { Box(G, V(X, Y, H * 0.5f), FVector(W, D, H), C); }
		Solid(X, Y, W, D, H);
	};
	auto Lintel = [&](const FVector& Foot, const FVector& Size, const FLinearColor& C)
	{
		if (!bNew) { Box(G, Foot + FVector(0, 0, Size.Z * 0.5f), Size, C); return; }
		FWallLook L = Skin;
		L.Drift = 0.f; L.Tint = C * (L.Kind > 1.5f ? 1.7f : 1.2f);
		AddBlock(G, Foot, Size, L, 0.f);
	};
	// A room with one doorway. Door: 0 = low X wall, 1 = high X wall, 2 = low Y wall, 3 = high Y wall.
	auto Room = [&](float CX, float CY, float W, float D, float H, int32 Door, const FLinearColor& C, float DoorW = 240.f)
	{
		const float T = 24.f;
		Rooms.Add({ CX, CY, W, D, Door });
		WalkDry.Add(FBox::BuildAABB(SiteOrigin() + V(CX, CY, H * 0.5f), FVector(W * 0.5f, D * 0.5f, H * 0.5f)));
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			const float Y = CY + Side * D * 0.5f;
			if (Door != (Side < 0 ? 2 : 3)) { Blk(CX, Y, W, T, H, C); }
			else
			{
				const float Seg = (W - DoorW) * 0.5f;
				Blk(CX - W * 0.5f + Seg * 0.5f, Y, Seg, T, H, C);
				Blk(CX + W * 0.5f - Seg * 0.5f, Y, Seg, T, H, C);
				Lintel(V(CX, Y, H - 50.f), FVector(DoorW, T, 50.f), C);
			}
			const float X = CX + Side * W * 0.5f;
			if (Door != (Side < 0 ? 0 : 1)) { Blk(X, CY, T, D, H, C); }
			else
			{
				const float Seg = (D - DoorW) * 0.5f;
				Blk(X, CY - D * 0.5f + Seg * 0.5f, T, Seg, H, C);
				Blk(X, CY + D * 0.5f - Seg * 0.5f, T, Seg, H, C);
				Lintel(V(X, CY, H - 50.f), FVector(T, DoorW, 50.f), C);
			}
		}
		if (bNew)
		{
			// a ceiling, boards on the floor, and a pitched roof out in the country
			Box(G, V(CX, CY, H + 6.f), FVector(W + 60.f, D + 60.f, 12.f), FLinearColor(0.09f, 0.08f, 0.07f));
			FWallLook Floor;
			Floor.Tint = FLinearColor(0.12f, 0.085f, 0.055f); Floor.Drift = 0.f; Floor.Seed = Skin.Seed;
			AddWall(G, V(CX, CY, 3.f) + FVector(W * 0.5f, 0, 0), FRotator(90, 0, 0), D, W, Floor);
			if (SiteId == TEXT("cabin") || SiteId == TEXT("backroads"))
			{
				FWallLook End = Skin;
				End.Tint = C * 1.2f;
				AddGable(AddGroup(G, V(CX, CY), FRotator(0, W > D ? 90 : 0, 0)), FMath::Max(W, D), FMath::Min(W, D), H + 12.f, FMath::Min(W, D) * 0.36f, End);
			}
			else { AddSnowed(G, V(CX, CY, H + 24.f), FVector(W + 60.f, D + 60.f, 24.f)); }
		}
		else
		{
			Box(G, V(CX, CY, H + 10.f), FVector(W + 70.f, D + 70.f, 20.f), WkSnow);
			Box(G, V(CX, CY, 2.f), FVector(W, D, 4.f), FLinearColor(0.07f, 0.05f, 0.04f));
		}
		AddPointLight(G, V(CX, CY, H - 60.f), FLinearColor(0.6f, 0.7f, 1.f), 1.2f, FMath::Max(W, D));
	};
	auto Pt = [&](float X, float Y, int32 Reach) { WalkPoints.Add({ FVector2D(X, Y * M), Reach }); };
	auto Wreck = [&](float X, float Y, bool bAlongX, const FLinearColor& C)
	{
		const float W = bAlongX ? 430.f : 180.f, D = bAlongX ? 180.f : 430.f;
		if (bNew)
		{
			static const TCHAR* Left[] = { TEXT("left"), TEXT("suv"), TEXT("estate"), TEXT("sedan") };
			if (USceneComponent* Car = AddRealVehicle(G, Left[WalkBlocks.Num() % 4], V(X, Y), FRotator(0, (bAlongX ? 2.f : 91.f) + (WalkBlocks.Num() % 2 ? 180.f : 0.f), 0)))
			{
				AddSnowed(Car, FVector(-45, 0, 172), FVector(230, 142, 16));
				Solid(X, Y, W, D, 170.f);
				return;
			}
		}
		Blk(X, Y, W, D, 95.f, C);
		Box(G, V(X, Y, 125.f), FVector(W * 0.55f, D * 0.9f, 60.f), C * 0.7f);
		Box(G, V(X, Y, 160.f), FVector(W * 0.6f, D, 10.f), WkSnow);
	};

	// a big vehicle that was left here: true if there is a real one
	auto Big = [&](const TCHAR* Id, float X, float Y, float W, float D, float H, float Yaw)
	{
		if (!bNew || !AddRealVehicle(G, Id, V(X, Y), FRotator(0, Yaw * M, 0))) { return false; }
		Solid(X, Y, W, D, H);
		return true;
	};
	// a petrol pump, dead since the power went
	auto Pump = [&](float X, float Y)
	{
		if (!bNew) { Blk(X, Y, 60, 120, 160, FLinearColor(0.6f, 0.6f, 0.62f)); return; }
		const FLinearColor Black(0.012f, 0.012f, 0.014f), Pale(0.3f, 0.3f, 0.29f), Red(0.2f, 0.02f, 0.015f);
		USceneComponent* P = AddGroup(G, V(X, Y));
		Box(P, FVector(0, 0, 9), FVector(96, 170, 18), FLinearColor(0.16f, 0.16f, 0.16f));
		Box(P, FVector(0, 0, 78), FVector(46, 88, 122), Pale);
		Box(P, FVector(0, 0, 150), FVector(50, 92, 24), Red);
		Box(P, FVector(0, 0, 166), FVector(56, 98, 9), WkSnow);
		for (int32 s = -1; s <= 1; s += 2)
		{
			Box(P, FVector(s * 23.5f, 0, 116), FVector(2, 56, 26), Black);
			Box(P, FVector(s * 23.5f, 0, 62), FVector(1.4f, 74, 58), Pale * 0.6f);
			Box(P, FVector(0, s * 47.f, 96), FVector(16, 8, 34), Black);
			Box(P, FVector(0, s * 52.f, 104), FVector(7, 7, 22), s < 0 ? FLinearColor(0.03f, 0.12f, 0.04f) : Black, FRotator(0, 0, s * 14.f));
			// the hose hangs down and comes back up
			AddShape(P, Cylinder, FVector(9, s * 55.f, 62), FRotator(0, 0, s * 5.f), FVector(0.032f, 0.032f, 0.82f), Black);
			AddShape(P, Cylinder, FVector(-9, s * 55.f, 70), FRotator(0, 0, s * -4.f), FVector(0.032f, 0.032f, 0.98f), Black);
			AddShape(P, Cylinder, FVector(0, s * 57.f, 22), FRotator(90, 0, 0), FVector(0.032f, 0.032f, 0.2f), Black);
		}
		Solid(X, Y, 96, 170, 150);
	};

	// the car you came in, as something solid
	WalkBlocks.Add(FBox2D(CarSpot - CarHalf, CarSpot + CarHalf));

	if (SiteId == TEXT("highway"))
	{
		// a filling station: forecourt, canopy, kiosk, a lorry that never left
		if (!bNew) { Box(G, V(0, 0, 1.5f), FVector(3800, 3800, 3), FLinearColor(0.30f, 0.32f, 0.36f)); }
		for (int32 sx = -1; sx <= 1; sx += 2) { for (int32 sy = -1; sy <= 1; sy += 2) { Blk(200 + sx * 420, sy * 320, 30, 30, 430, WkMetal); } }
		Box(G, V(200, 0, 445), FVector(1000, 800, 30), FLinearColor(0.55f, 0.1f, 0.08f));
		Snow(V(200, 0, 471), FVector(1020, 820, 24));
		Pump(0, 0);
		Pump(400, 0);
		Room(1300, 900, 900, 700, 300, 2, FLinearColor(0.3f, 0.31f, 0.34f));
		if (!Big(TEXT("lorry"), 1010, -900, 1080, 250, 300, 0.f))
		{
			Blk(900, -900, 900, 260, 300, FLinearColor(0.35f, 0.36f, 0.38f));
			Blk(1480, -900, 200, 250, 220, FLinearColor(0.1f, 0.18f, 0.35f));
		}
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
		if (bNew) { Road(-3080.f, 3080.f, 0.f); } else { Box(G, V(0, 0, 1.5f), FVector(3800, 700, 3), FLinearColor(0.24f, 0.26f, 0.30f)); }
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
			Tree(FVector(P.X, P.Y, 0), Rng.FRandRange(0.8f, 1.3f));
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
		if (!Big(TEXT("snowcat"), -160, 500, 600, 330, 240, 180.f)) { Blk(-200, 500, 300, 180, 200, FLinearColor(0.1f, 0.3f, 0.12f)); }
		Blk(-700, -500, 150, 150, 120, FLinearColor(0.6f, 0.5f, 0.2f));
		Blk(-520, -570, 150, 150, 120, FLinearColor(0.6f, 0.5f, 0.2f));
		Blk(200, -200, 250, 80, 60, WkMetal);
		Wreck(-900, 900, true, FLinearColor(0.12f, 0.2f, 0.3f));
		Blk(1700, -300, 260, 260, 10, WkMetal);
		WalkTops.Last() = 700.f; // the silo on it
		AddShape(G, Cylinder, V(1700, -300, 350), FRotator::ZeroRotator, FVector(2.6f, 2.6f, 7.f), FLinearColor(0.4f, 0.41f, 0.43f));
		AddShape(G, Cone, V(1700, -300, 760), FRotator::ZeroRotator, FVector(2.8f, 2.8f, 1.2f), WkSnow);

		Pt(-1100, -300, 0); Pt(-900, -700, 0); Pt(-600, -340, 0); Pt(-1000, 400, 0); Pt(-900, 730, 0); Pt(-400, 300, 0); Pt(-1300, 650, 0); Pt(-500, 0, 0);
		Pt(-200, 690, 1); Pt(200, -80, 1); Pt(100, 300, 1); Pt(280, 700, 1); Pt(600, -500, 1); Pt(0, -900, 1); Pt(-300, 1300, 1);
		Pt(800, 500, 2); Pt(1400, 900, 2); Pt(1300, 450, 2); Pt(700, 950, 2); Pt(400, -1100, 2); Pt(850, -1200, 2); Pt(1700, -650, 2); Pt(1500, -1500, 2);
	}

	// shelves along the back wall of every room, most of what stood on them gone, some of it on the floor
	if (bNew)
	{
		FRandomStream Loose(SiteSeed * 7 + 3);
		const FLinearColor Dark(0.045f, 0.04f, 0.036f), Board = SiteId == TEXT("cabin") || SiteId == TEXT("backroads") ? WkWood * 0.7f : FLinearColor(0.13f, 0.13f, 0.125f);
		const FLinearColor Goods[] = { FLinearColor(0.16f, 0.11f, 0.06f), FLinearColor(0.2f, 0.17f, 0.12f), FLinearColor(0.14f, 0.03f, 0.02f), FLinearColor(0.03f, 0.06f, 0.1f), FLinearColor(0.17f, 0.17f, 0.16f) };
		for (const FRoomAt& R : Rooms)
		{
			const bool bRunX = R.Door >= 2; // the back wall runs along X
			const float Back = (R.Door == 0 || R.Door == 2) ? 1.f : -1.f, Run = bRunX ? R.W : R.D, Deep = (bRunX ? R.D : R.W) * 0.5f - 36.f;
			const int32 Racks = FMath::FloorToInt32((Run - 60.f) / 190.f);
			for (int32 k = 0; k < Racks; ++k)
			{
				const float Along = (k - (Racks - 1) * 0.5f) * 190.f;
				const FVector2D C = FVector2D(R.X, R.Y) + (bRunX ? FVector2D(Along, Back * Deep) : FVector2D(Back * Deep, Along));
				bool bFree = Loose.FRand() > 0.2f;
				for (const FWalkPoint& W : WalkPoints) { bFree = bFree && DistToBox(W.Pos, FVector2D(C.X, C.Y * M), bRunX ? FVector2D(88, 22) : FVector2D(22, 88)) > 85.f; }
				if (!bFree) { continue; }
				// X of the rack runs along the wall
				USceneComponent* Rack = AddGroup(G, V(C.X, C.Y), FRotator(0, bRunX ? 0.f : 90.f, 0));
				for (int32 s = -1; s <= 1; s += 2) { Box(Rack, FVector(s * 86.f, 0, 92), FVector(4, 40, 184), Dark); }
				for (int32 h = 0; h < 4; ++h)
				{
					const float Z = 14.f + h * 52.f;
					Box(Rack, FVector(0, 0, Z), FVector(170, 40, 3), Board);
					for (int32 q = -2; q <= 2; ++q)
					{
						if (Loose.FRand() > 0.22f) { continue; }
						const FVector Size(Loose.FRandRange(14.f, 28.f), Loose.FRandRange(14.f, 26.f), Loose.FRandRange(12.f, 30.f));
						Box(Rack, FVector(q * 32.f, Loose.FRandRange(-6.f, 6.f), Z + 1.5f + Size.Z * 0.5f), Size, Goods[Loose.RandRange(0, 4)], FRotator(0, Loose.FRandRange(-24.f, 24.f), 0));
					}
				}
				Solid(C.X, C.Y, bRunX ? 176.f : 44.f, bRunX ? 44.f : 176.f, 0.f); // open shelves do not hide what is behind them
			}
			// thrown about; flat enough to step over
			for (int32 k = 0; k < 7; ++k)
			{
				const FVector Size(Loose.FRandRange(18.f, 46.f), Loose.FRandRange(14.f, 34.f), Loose.FRandRange(1.f, 7.f));
				Box(G, V(R.X + Loose.FRandRange(-0.4f, 0.4f) * R.W, R.Y + Loose.FRandRange(-0.4f, 0.4f) * R.D, 4.f + Size.Z * 0.5f), Size, Goods[Loose.RandRange(0, 4)], FRotator(0, Loose.FRandRange(0.f, 180.f), 0));
			}
		}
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
	if (bNew) { if (SiteId != TEXT("town")) { Road(-F - 3080.f, -F, 0.f); } }
	else { Box(G, FVector(-F - 1500, 0, 1), FVector(3000, 520, 2), WkRoad); }
	for (int32 i = 0; i < 44; ++i)
	{
		const float A = Rng.FRandRange(0.f, 2.f * PI), R = Rng.FRandRange(2500.f, 3900.f);
		const FVector P(FMath::Cos(A) * R, FMath::Sin(A) * R, 0);
		if (P.X < -1500 && FMath::Abs(P.Y) < 700) { continue; }
		Tree(P, Rng.FRandRange(0.9f, 1.6f));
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
		FString ArtSlot = Pk.Kind == TEXT("fuel") ? TEXT("fuel_can") : (Pk.Kind == TEXT("food") ? TEXT("tin") : (Pk.Kind == TEXT("water") ? TEXT("bottle") : (Pk.Kind == TEXT("med") ? TEXT("medkit") : (Pk.Kind == TEXT("scrap") ? TEXT("scrap") : TEXT("crate")))));
		if (bSpecial && IsOwnProp(TEXT("item_") + Pk.Item)) { ArtSlot = TEXT("item_") + Pk.Item; }
		const bool bReal = (bNew || !IsOwnProp(ArtSlot)) // never one of ours in a place of basic shapes
			&& PlaceArtMesh(Grp, ArtSlot, FVector::ZeroVector, FRotator::ZeroRotator, FMath::Max3(Size.X, Size.Y, Size.Z), false) != nullptr;
		if (!bReal && bNew) { AddRealPickup(Grp, Pk.Kind, Col); }
		else if (!bReal) { AddShape(Grp, Mesh, FVector(0, 0, Size.Z * 0.5f + 2.f), FRotator::ZeroRotator, Size / 100.0, bLit ? Col * 3.f : Col, bLit, false); }
		if (!bReal && !bNew && Vis.Has(TEXT("cross")))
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

	WalkLantern = AddPointLight(G, FVector(WalkStart.X, WalkStart.Y, 150.f), FLinearColor(1.f, 0.85f, 0.65f), 2.f, 1300.f, bNew);
	if (bNew) { PlaceWatcher(G, Trunks, SiteSeed); }
	bCaptureParts = false;
}

// ------------------------------------------------------------------ out of the car and back

/** Something worth carrying, put together from a few solid shapes at its real size. */
void AWRDirector::AddRealPickup(USceneComponent* Grp, const FString& Kind, const FLinearColor& Col)
{
	const FLinearColor Steel(0.32f, 0.33f, 0.35f), Black(0.015f, 0.015f, 0.017f);
	const auto Can = [&](const FVector& At, float R, float H, const FLinearColor& C, const FRotator& Rot = FRotator::ZeroRotator) { AddShape(Grp, Cylinder, At, Rot, FVector(R / 50.f, R / 50.f, H / 100.f), C); };
	if (Kind == TEXT("fuel"))
	{
		Box(Grp, FVector(0, 0, 22), FVector(17, 34, 42), Col * 0.45f);
		for (int32 s = -1; s <= 1; s += 2) { Box(Grp, FVector(s * 9.f, 0, 22), FVector(1.6f, 25, 31), Col * 0.33f); }
		for (int32 k = -1; k <= 1; ++k) { Box(Grp, FVector(k * 5.f, -3, 48), FVector(2, 19, 2), Col * 0.4f); }
		Box(Grp, FVector(0, -12, 45), FVector(13, 2, 6), Col * 0.4f); Box(Grp, FVector(0, 6, 45), FVector(13, 2, 6), Col * 0.4f);
		Can(FVector(0, 14, 46), 3.6f, 7.f, Black, FRotator(0, 0, 24));
	}
	else if (Kind == TEXT("food"))
	{
		const FVector At[] = { FVector(0, 0, 0), FVector(9, 5, 0), FVector(3, 11, 0), FVector(4, 5, 11.4f) };
		for (int32 k = 0; k < 4; ++k) { Can(At[k] + FVector(0, 0, 5.6f), 3.9f, 11.f, Steel); Can(At[k] + FVector(0, 0, 5.6f), 4.f, 8.6f, k % 2 ? Col * 0.5f : FLinearColor(0.35f, 0.05f, 0.03f)); }
	}
	else if (Kind == TEXT("water"))
	{
		for (int32 k = 0; k < 3; ++k)
		{
			const FVector At(k * 10.f, (k % 2) * 5.f, 0);
			Can(At + FVector(0, 0, 12), 4.4f, 24.f, FLinearColor(0.16f, 0.22f, 0.27f)); Can(At + FVector(0, 0, 13), 4.5f, 8.f, Col * 0.4f);
			Can(At + FVector(0, 0, 26), 1.8f, 5.f, FLinearColor(0.16f, 0.22f, 0.27f)); Can(At + FVector(0, 0, 29), 2.f, 2.4f, FLinearColor(0.02f, 0.08f, 0.25f));
		}
	}
	else if (Kind == TEXT("med"))
	{
		Box(Grp, FVector(0, 0, 9), FVector(20, 32, 17), FLinearColor(0.32f, 0.03f, 0.025f));
		Box(Grp, FVector(0, 0, 9), FVector(20.6f, 32.6f, 1.2f), Black);
		Box(Grp, FVector(0, 0, 17.8f), FVector(3.6f, 11, 0.8f), FLinearColor(0.7f, 0.7f, 0.68f)); Box(Grp, FVector(0, 0, 17.8f), FVector(11, 3.6f, 0.8f), FLinearColor(0.7f, 0.7f, 0.68f));
		Box(Grp, FVector(11.5f, 0, 12), FVector(2.4f, 11, 2.4f), Black);
	}
	else if (Kind == TEXT("scrap"))
	{
		Can(FVector(0, 0, 3), 2.6f, 74.f, Steel * 0.6f, FRotator(90, 12, 0)); Can(FVector(8, 6, 3), 1.8f, 58.f, FLinearColor(0.16f, 0.07f, 0.03f), FRotator(90, -20, 0));
		Box(Grp, FVector(-4, 10, 7), FVector(22, 15, 13), Steel * 0.4f, FRotator(0, 31, 6)); Can(FVector(12, -9, 4), 8.f, 5.f, Black, FRotator(6, 0, 0));
	}
	else
	{
		FWallLook Crate;
		Crate.Tint = FLinearColor(0.20f, 0.135f, 0.075f); Crate.Drift = 0.f;
		AddBlock(Grp, FVector(0, 0, 1), FVector(34, 48, 27), Crate, 0.f);
		for (int32 s = -1; s <= 1; s += 2) { Box(Grp, FVector(0, s * 17.f, 29), FVector(36, 6, 2), FLinearColor(0.13f, 0.085f, 0.05f)); }
	}
}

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
			if (USkeletalMeshComponent* Base = bSiteReal ? RealBase.FindRef(Fig.Key).Get() : nullptr) { RealSitting.Remove(Fig.Key); Base->bPauseAnims = false; SetupMoveAnim(Base, Fig.Key); }
		}
		else if (bHasCar && PartyIndex != INDEX_NONE && PartyIndex + 1 < CarSeats.Num())
		{
			Fig.Value->AttachToComponent(CarRoot, FAttachmentTransformRules::KeepRelativeTransform);
			Fig.Value->SetRelativeLocationAndRotation(CarSeats[PartyIndex + 1] + FVector(8, 0, -30), FRotator::ZeroRotator);
			Fig.Value->SetRelativeScale3D(FVector(0.9, 0.9, 0.5));
			Fig.Value->SetVisibility(true, true);
			if (bSiteReal) { PlaceReal(Fig.Key, Fig.Value, PartyIndex + 1); }
		}
		else { Fig.Value->SetVisibility(false, true); }
	}

	UseLook(); // people and car take the look the site is built in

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

void AWRDirector::CloseSite()
{
	// it has got later while they were searching: the rest of the day is no lighter than the end of the walk
	if (bWalking && !IsVigil() && Game)
	{
		const float Left = FMath::Clamp(WalkTimeLeft / WalkTimeTotal, 0.25f, 1.f);
		DuskLeft = DuskDay == Game->GetDay() ? FMath::Min(DuskLeft, Left) : Left; // a second search does not turn the day back
		DuskDay = Game->GetDay();
	}
	bWalking = false;
	Watcher.Reset(); WatcherBody.Reset(); WatchSpots.Reset();
	// the parts of a vehicle or a person hang under their group and go with it
	for (int32 i = WalkParts.Num() - 1; i >= 0; --i)
	{
		if (!WalkParts[i]) { continue; }
		TArray<USceneComponent*> Under; WalkParts[i]->GetChildrenComponents(true, Under);
		for (USceneComponent* C : Under) { WalkParts.AddUnique(C); }
	}
	for (int32 i = WalkParts.Num() - 1; i >= 0; --i) { if (WalkParts[i]) { WalkParts[i]->DestroyComponent(); } }
	WalkParts.Reset();
	CloseVigil();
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
}

void AWRDirector::EndWalk(bool bLate)
{
	if (!bWalking) { return; }
	CloseSite();
	const int32 Carried = WalkCarried.Num();
	if (Audio) { Audio->PlayOnce(TEXT("door"), 0.8f); }
	Game->ActScavenge(WalkCarried, bLate);
	WalkCarried.Reset();
	OnScreenChanged(true);
	UE_LOG(LogWhiteout, Display, TEXT("Walk ended: carried %d, %s. Next screen: '%s'. Notes: %s"), Carried, bLate ? TEXT("caught by the dark") : TEXT("back in time"),
		*Game->GetScreen().Title, *FString::Join(Game->GetScreen().Notes, TEXT("; ")));
}

/** Finds three places beside a trunk from which much of the lot can be seen, and puts somebody at the first. */
void AWRDirector::PlaceWatcher(USceneComponent* G, const TArray<FVector2D>& Trunks, int32 SiteSeed)
{
	Watcher.Reset(); WatcherBody.Reset(); WatchSpots.Reset(); WatchAt = 0; WatchState = EWatch::Stands;
	WatchTime = WatchGaze = WatchPace = WatchSteps = 0.f;
	const FString Stranger = ScenesData[TEXT("sites")][TEXT("watcher")].S();
	// about half the places; the seed is mixed first, because its low bits already choose the mirror image
	if (Stranger.IsEmpty() || (((uint32)SiteSeed * 2654435761u) >> 16) % 2 != 0) { return; }

	struct FTry { FWatchSpot Spot; float Seen; };
	TArray<FTry> Tries;
	for (const FVector2D& T : Trunks)
	{
		const FVector2D Out = T.GetSafeNormal(), Side(-Out.Y, Out.X);
		// outside the fence, not on the road they came by, and not so deep that nobody could make them out
		if (FMath::Max(FMath::Abs(T.X), FMath::Abs(T.Y)) < 2350.0 || T.Size() > 3050.0 || (T.X < -1300.0 && FMath::Abs(T.Y) < 1000.0)) { continue; }
		FTry Try;
		Try.Spot.At = T + Side * 62.0 - Out * 20.0;
		// the way off into the snow: the first direction with no trunk in it
		bool bWay = false;
		for (const float Turn : { 0.f, 18.f, -18.f, 36.f, -36.f })
		{
			const FVector2D Way = Out.GetRotated(Turn);
			bWay = true;
			for (const FVector2D& Other : Trunks)
			{
				const FVector2D To = Other - Try.Spot.At;
				const double Along = FVector2D::DotProduct(To, Way);
				if (Along > -10.0 && Along < 1700.0 && (To - Way * Along).Size() < 58.0) { bWay = false; break; }
			}
			if (bWay) { Try.Spot.Away = Way; break; }
		}
		if (!bWay) { continue; }
		int32 Seen = 0, Asked = 0;
		for (int32 X = -4; X <= 4; ++X)
		{
			for (int32 Y = -4; Y <= 4; ++Y)
			{
				const FVector2D From(X * 420.0, Y * 420.0);
				if (WalkCollides(From, PlayerRadius)) { continue; }
				++Asked; Seen += WalkSees(From, Try.Spot.At) ? 1 : 0;
			}
		}
		Try.Seen = Asked ? (float)Seen / Asked : 0.f;
		// the first one is where somebody getting out of the car is looking anyway
		if (Try.Seen >= 0.45f) { Tries.Add(Try); }
	}
	while (WatchSpots.Num() < 3)
	{
		int32 Best = INDEX_NONE; float BestSeen = -1.f;
		for (int32 i = 0; i < Tries.Num(); ++i)
		{
			bool bFar = true;
			for (const FWatchSpot& W : WatchSpots) { bFar = bFar && FVector2D::Distance(W.At, Tries[i].Spot.At) > 2400.0; }
			const float Score = Tries[i].Seen + (WatchSpots.Num() == 0 && Tries[i].Spot.At.X > 1200.0 ? 1.f : 0.f);
			if (bFar && Score > BestSeen) { Best = i; BestSeen = Score; }
		}
		if (Best == INDEX_NONE) { break; }
		WatchSpots.Add(Tries[Best].Spot);
	}
	if (!WatchSpots.Num()) { return; }
	const FVector2D At = WatchSpots[0].At, To = WalkStart - At;
	WatchYaw = FMath::RadiansToDegrees(FMath::Atan2((float)To.Y, (float)To.X)) + 20.f;
	USceneComponent* Who = AddGroup(G, FVector(At.X, At.Y, 0), FRotator(0, WatchYaw, 0));
	USkeletalMeshComponent* Body = AddRealPerson(Who, Stranger, 3.f);
	if (!Body) { return; }
	SetupMoveAnim(Body, Stranger);
	AddPointLight(Who, FVector(-75, 25, 195), FLinearColor(0.5f, 0.66f, 1.f), 0.7f, 300.f); // a cold edge on the shoulders, so that it is a person and not one more trunk
	Watcher = Who; WatcherBody = Body;
	UE_LOG(LogWhiteout, Display, TEXT("Somebody watches this place, from %d spots; the first is at %.0f, %.0f."), WatchSpots.Num(), At.X, At.Y);
}

void AWRDirector::TickWatcher(const FVector2D& Ahead, float Dt)
{
	USceneComponent* Who = Watcher.Get();
	if (!Who || !WatchSpots.IsValidIndex(WatchAt)) { return; }
	const auto Facing = [&](const FVector2D& P) { return (float)FVector2D::DotProduct((P - WalkPos).GetSafeNormal(), Ahead); };
	WatchTime += Dt;
	if (WatchState == EWatch::Gone)
	{
		// somewhere else, a while later; put there only while the player looks another way (0.3 is far outside the picture, also on a wide screen)
		const FWatchSpot& Next = WatchSpots[WatchAt];
		if (WatchTime < 9.f || Facing(Next.At) >= 0.3f || FVector2D::Distance(Next.At, WalkPos) < 1600.0) { return; }
		const FVector2D To = WalkPos - Next.At;
		WatchYaw = FMath::RadiansToDegrees(FMath::Atan2((float)To.Y, (float)To.X)) + (WatchAt % 2 ? -25.f : 25.f);
		Who->SetRelativeLocationAndRotation(FVector(Next.At.X, Next.At.Y, 0), FRotator(0, WatchYaw, 0));
		Who->SetVisibility(true, true);
		WatchState = EWatch::Stands; WatchTime = WatchGaze = WatchPace = 0.f;
	}
	FVector2D At = FVector2D(Who->GetRelativeLocation());
	const FVector2D To = WalkPos - At;
	const float Dist = (float)To.Size(), ToMe = FMath::RadiansToDegrees(FMath::Atan2((float)To.Y, (float)To.X));
	float Gaze = 0.f;
	if (WatchState == EWatch::Stands)
	{
		// the head follows the player, slowly; the body stays as it is
		Gaze = FMath::Clamp(FRotator::NormalizeAxis(ToMe - WatchYaw), -62.f, 62.f);
		const bool bLookedAt = Facing(At) > 0.95f && Dist < 3600.f && WalkSees(At);
		if (!bLookedAt) { WatchTime = FMath::Max(0.f, WatchTime - 2.f * Dt); } // the clock above only runs while somebody looks at them
		if (WatchTime > 1.8f || Dist < 1500.f) { WatchState = EWatch::Leaves; WatchTime = 0.f; }
	}
	else
	{
		// caught looking: they turn round and walk off
		const FVector2D Way = WatchSpots[WatchAt].Away;
		const float Goal = FMath::RadiansToDegrees(FMath::Atan2((float)Way.Y, (float)Way.X));
		const float Turned = FMath::Abs(FRotator::NormalizeAxis(Goal - WatchYaw));
		const bool bFarOff = At.Size() > 4600.0;
		WatchPace = FMath::FInterpTo(WatchPace, bFarOff ? 0.f : 1.f, Dt, 3.f);
		WatchYaw = FMath::FixedTurn(WatchYaw, Goal, 105.f * WatchPace * Dt);
		if (Turned < 70.f)
		{
			const float Step = (Dist < 900.f ? 210.f : 125.f) * WatchPace * Dt;
			At += FVector2D(FMath::Cos(FMath::DegreesToRadians(WatchYaw)), FMath::Sin(FMath::DegreesToRadians(WatchYaw))) * Step;
			const float Before = WatchSteps; WatchSteps += Step;
			if (Audio && FMath::FloorToInt32(Before / 75.f) != FMath::FloorToInt32(WatchSteps / 75.f)) { Audio->PlayOnce(FMath::FloorToInt32(WatchSteps / 75.f) % 2 ? TEXT("step1") : TEXT("step2"), 0.3f * FMath::Clamp(1.f - Dist / 2600.f, 0.f, 1.f)); }
		}
		if (WatchTime > 3.f && Facing(At) < 0.3f)
		{
			Who->SetVisibility(false, true);
			WatchState = EWatch::Gone; WatchTime = 0.f; ++WatchAt;
			return;
		}
	}
	WatchGaze = FMath::FInterpTo(WatchGaze, Gaze, Dt, 1.6f);
	Who->SetRelativeLocationAndRotation(FVector(At.X, At.Y, 0), FRotator(0, WatchYaw, 0));
	if (UWRMoveAnim* Anim = WatcherBody.IsValid() ? Cast<UWRMoveAnim>(WatcherBody->GetAnimInstance()) : nullptr)
	{
		FWRMoveState St;
		St.WalkTime = WatchSteps / 130.f;
		St.WalkWeight = WatchPace;
		St.Clock = Clock + 17.f;
		St.IdleTime = St.Clock * 0.8f;
		St.Look = WatchGaze;
		Anim->Set(St);
	}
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
	if (IsVigil()) { TickVigil(Dt); return; }
	if (!AutoWalkMode.IsEmpty())
	{
		AutoWalk(Dt);
		if (!bWalking) { return; }
	}

	// look
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	const float Mouse = 2.2f * Tune(TEXT("pace.mouse"), 1.f);
	WalkYaw = FRotator::NormalizeAxis(WalkYaw + MX * Mouse);
	WalkPitch = FMath::Clamp(WalkPitch + MY * Mouse, -70.f, 70.f);

	// walk, sliding along whatever is in the way
	const float Fwd = ((PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up)) ? 1.f : 0.f) - ((PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down)) ? 1.f : 0.f);
	const float Side = ((PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right)) ? 1.f : 0.f) - ((PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left)) ? 1.f : 0.f);
	const float YawRad = FMath::DegreesToRadians(WalkYaw);
	const FVector2D Ahead(FMath::Cos(YawRad), FMath::Sin(YawRad));
	const FVector2D Rightward(-Ahead.Y, Ahead.X);
	FVector2D Move = Ahead * Fwd + Rightward * Side;
	if (!Move.IsNearlyZero())
	{
		Move = Move.GetSafeNormal() * (PC->IsInputKeyDown(EKeys::LeftShift) ? 600.f : 430.f) * Tune(TEXT("pace.walk"), 1.f) * Dt;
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
		USkeletalMeshComponent* Base = bSiteReal ? RealBase.FindRef(WalkFollowers[k]).Get() : nullptr;
		if (UWRMoveAnim* Anim = Base ? Cast<UWRMoveAnim>(Base->GetAnimInstance()) : nullptr)
		{
			// a real person: the steps follow the ground they cover
			float& Weight = WalkWeights.FindOrAdd(WalkFollowers[k]);
			Weight = FMath::FInterpTo(Weight, Pace, Dt, 7.f);
			FWRMoveState St;
			St.WalkTime = Steps / 130.f;
			St.WalkWeight = Weight;
			St.Clock = Clock + k * 2.3f;
			St.IdleTime = St.Clock * 0.9f;
			Anim->Set(St);
			Fig->SetRelativeLocationAndRotation(SiteOrigin() + FVector(Now.X, Now.Y, 0), FRotator(0, Yaw, 0));
			continue;
		}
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
		// carried low in the right hand: from there everything throws a shadow. At the eyes it would throw none that you see
		// Close to a wall the arm comes in, so that the lamp never ends up inside it
		FVector2D Hand = WalkPos;
		for (float Reach = bSiteReal ? 1.f : 0.f; Reach > 0.1f; Reach -= 0.25f)
		{
			const FVector2D Try = WalkPos + (Ahead * 30.f + Rightward * 34.f) * Reach;
			if (!WalkCollides(Try, 9.f)) { Hand = Try; break; }
		}
		WalkLantern->SetWorldLocation(SiteOrigin() + FVector(Hand.X, Hand.Y, bSiteReal ? 92.f + 2.5f * FMath::Sin(WalkBob * 0.5f) : 150.f));
		WalkLantern->SetIntensity(4.f + 8.f * (1.f - Light));
	}

	TickWatcher(Ahead, Dt);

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
		const bool bSeen = Dist < 750.f && WalkSees(FVector2D(W.Pos.X, W.Pos.Y));
		if (bSeen && Dist < BestDist && (Facing > 0.55f || Dist < 110.f)) { BestDist = Dist; WalkTarget = i; }
		if (bSeen)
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
