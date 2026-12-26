// The night watch as it is played: where everything is, who gets up, how the fire burns down, how cold you are.
// No engine parts in here, only numbers and places, so that tools/watch can play it thousands of times without Unreal.
// WRWatch.cpp shows it and hands in what the player does. All places are centimetres from the camp fire (or from the car, if they sleep in it).
#pragma once

#include "CoreMinimal.h"

/** config.json, hold.watch.play */
struct FWRWatchNumbers
{
	float Seconds = 85.f, UpFrom = 26.f, UpTo = 46.f;
	/** Centimetres a second, and how far the way into the dark is. */
	float Walk = 250.f, Run = 430.f, Far = 6500.f, Pace = 92.f, StrayPace = 64.f;
	/** Seconds until: a full fire is out, you are frozen away from it, the flashlight is empty, prints are snowed over. Wood: what an armful gives. */
	float Burn = 48.f, Wood = 0.45f, Cold = 62.f, Torch = 100.f, Prints = 45.f;
	/** The part of the way (0 to 1) up to which they still come back with you easily. */
	float Near = 0.45f;
};

/** What the player does this frame. Ahead has length 1. */
struct FWRWatchInput
{
	FVector2D Move = FVector2D(0, 0), Ahead = FVector2D(1, 0);
	bool bRun = false, bUse = false, bTorch = false;
};

enum class EWRWatchMode : uint8 { Fire, Pipe, None };
enum class EWRWatchUp : uint8 { Asleep, Out, Reached, Back, Gone };
enum class EWRWatchDo : uint8 { Nothing, Reach, Sit, TakeWood, Feed, Relight, Dig };
/** Things that happen once, for the sounds. */
enum class EWRWatchCue : uint8 { GotUp, FireOut, FireLit, TookWood, Reached, Sat, TorchOut, Gone, Froze };

struct FWRWatchSim
{
	struct FTree { FVector2D At; float Size; };
	struct FBed { FString Id; FVector2D At; float Yaw = 0.f; bool bLow = false; };
	struct FPrint { FVector2D At; float Yaw = 0.f, Time = 0.f; bool bLeft = false; };
	/** Somebody else the Sleeper has, a long way off, going the same way. */
	struct FOther { FVector2D From, Way; };
	/** The car as it stands in the middle: from its back (below 0) to its front, half its width, and where each sleeper sits in it. */
	struct FCar { float Front = 255.f, Back = -255.f, Half = 105.f; TArray<FVector2D> Seats; };
	struct FWall { FVector2D Min, Max; };

	FWRWatchNumbers N;
	EWRWatchMode Mode = EWRWatchMode::Fire;
	/** They sleep in the car, which is then the middle of the camp, or in one room with a door and the fire in the middle. */
	bool bInCar = false, bRoom = false, bStray = false, bHelper = false;
	int32 Wind = 0;

	// the place
	TArray<FTree> Trees;
	TArray<FBed> Beds;
	TArray<FVector2D> Path;
	TArray<FOther> Others;
	TArray<FWall> Walls;
	FVector2D Car = FVector2D(0, 0), Pile = FVector2D(0, 0), Pipe = FVector2D(0, 0);
	FCar Is;
	/** Where whoever is awake with you stands. */
	FVector2D Helper = FVector2D(1.e6, 0);

	// how it stands
	float Time = 0.f, Fire = 0.8f, Kept = 0.f, Warmth = 1.f, Battery = 1.f;
	FVector2D Pos = FVector2D(0, 0);
	bool bWood = false, bLit = false, bFroze = false, bOver = false;
	EWRWatchUp State = EWRWatchUp::Asleep;
	int32 UpBed = INDEX_NONE;
	float UpAt = 0.f, UpWait = 0.f, Gone = 0.f, UpYaw = 0.f, StateTime = 0.f;
	FVector2D UpPos = FVector2D(0, 0);
	bool bMoving = false;
	FString Sat;
	/** You have been out there after whoever got up, whether you caught them or not. */
	bool bFollowed = false;
	EWRWatchDo Do = EWRWatchDo::Nothing;
	int32 DoBed = INDEX_NONE;
	float DoTime = 0.f, DoNeeds = 1.f;
	/** The button has to be let go before it does the next thing. */
	bool bHeld = false;
	TArray<FPrint> Prints;
	TArray<EWRWatchCue> Cues;
	float ReachedAt = 0.f;

	static constexpr float Body = 32.f;
	static constexpr float Edge = 8600.f;
	/** Half the room, and half its door, which is in the wall towards +X. */
	static constexpr float RoomX = 430.f, RoomY = 400.f, Door = 95.f;

	void Setup(const FWRWatchNumbers& Numbers, EWRWatchMode InMode, bool bCar, const FCar& Its, bool bInRoom, const TArray<FString>& Sleepers, const TArray<FString>& Low, const FString& Up, bool bInStray, bool bInHelper, int32 InWind, int32 Seed)
	{
		N = Numbers; Mode = InMode; bInCar = bCar; bRoom = bInRoom && !bCar; bStray = bInStray; bHelper = bInHelper; Wind = InWind; Is = Its;
		FRandomStream Rng(Seed);
		// whoever is called goes away from the car and the road
		const float Way = Rng.FRandRange(-62.f, 62.f) * (bRoom ? 0.6f : 1.f), Bend = Rng.FRandRange(180.f, 420.f) * (Rng.FRand() < 0.5f ? -1.f : 1.f), Turn = Rng.FRandRange(0.f, 6.f);
		const FVector2D Dir = Dir2(Way), Side(-Dir.Y, Dir.X);
		if (bInCar) { Car = FVector2D(0, 0); Pipe = FVector2D(Is.Back - 20.f, 55.f); }
		else { Car = bRoom ? FVector2D(405.f - Is.Front, 790) : FVector2D(-305.f - Is.Front, 330); }
		Pile = bRoom ? FVector2D(590, -330) : FVector2D(-430, -720);
		if (bInHelper && !bInCar) { Helper = bRoom ? FVector2D(-330, 0) : Dir2(212.f) * 270.f; }
		if (bRoom)
		{
			const float T = 12.f;
			Walls.Add({ FVector2D(-RoomX - T, -RoomY - T), FVector2D(-RoomX + T, RoomY + T) });
			for (float Y : { -RoomY, RoomY }) { Walls.Add({ FVector2D(-RoomX - T, Y - T), FVector2D(RoomX + T, Y + T) }); }
			Walls.Add({ FVector2D(RoomX - T, -RoomY - T), FVector2D(RoomX + T, -Door) });
			Walls.Add({ FVector2D(RoomX - T, Door), FVector2D(RoomX + T, RoomY + T) });
		}

		for (int32 i = 0; i < Sleepers.Num(); ++i)
		{
			FBed B;
			B.Id = Sleepers[i];
			B.bLow = Low.Contains(B.Id);
			if (bInCar)
			{
				// the front seat beside the driver's, then the back ones: you look in through the window
				static const float Seats[6][2] = { { 45, 1 }, { -55, -1 }, { -55, 1 }, { -140, -1 }, { -140, 1 }, { 45, -1 } };
				const FVector2D Seat = Is.Seats.IsValidIndex(i) ? Is.Seats[i] : FVector2D(Seats[i % 6][0], Seats[i % 6][1]);
				B.At = FVector2D(Seat.X, (Seat.Y < 0.0 ? -1.f : 1.f) * (Is.Half + 50.f));
				B.Yaw = 0.f;
			}
			else if (bRoom)
			{
				// in two rows along the walls
				static const float Rows[6][2] = { { 60, 290 }, { 60, -290 }, { -170, 290 }, { -170, -290 }, { 290, 290 }, { 290, -290 } };
				B.At = FVector2D(Rows[i % 6][0], Rows[i % 6][1]);
				B.Yaw = 0.f;
			}
			else
			{
				static const float Round[6] = { 58, 122, 8, 180, 302, 240 };
				B.At = Dir2(Round[i % 6]) * 255.f;
				B.Yaw = Round[i % 6] + 90.f;
			}
			if (B.Id == Up) { UpBed = i; }
			Beds.Add(B);
		}
		if (UpBed != INDEX_NONE)
		{
			UpAt = Rng.FRandRange(N.UpFrom, FMath::Max(N.UpFrom, N.UpTo));
			UpPos = Beds[UpBed].At;
			// round the car or the others if they are in the way, out of the light, and then nearly straight
			Path.Add(UpPos);
			if (bInCar) { Path.Add(FVector2D(Is.Front + 130.f, UpPos.Y * 1.25f)); }
			else if (bRoom)
			{
				if (UpPos.X < 0.f) { Path.Add(FVector2D(60, UpPos.Y > 0.f ? 175 : -175)); }
				Path.Add(FVector2D(330, 0)); Path.Add(FVector2D(520, 0));
			}
			else
			{
				// never the side the car stands on
				float A = YawOf(UpPos);
				if (A > 150.f) { A -= 360.f; }
				for (int32 i = 0; i < 12 && FMath::Abs(A - Way) > 30.f; ++i) { Path.Add(Dir2(A) * 430.f); A += A < Way ? 30.f : -30.f; }
				Path.Add(Dir2(A) * 430.f);
			}
			const float Far = bStray ? N.Far * 0.42f : N.Far;
			for (float S = bRoom ? 1000.f : bInCar ? FMath::Max(620.f, Is.Front + 380.f) : 620.f; S < Far + 1200.f; S += 380.f) { Path.Add(Dir * S + Side * (Bend * FMath::Sin(S / 1350.f + Turn) * FMath::Min(1.f, S / 2500.f))); }
			if (!bStray)
			{
				for (int32 i = 0; i < 2; ++i) { Others.Add({ Dir * Rng.FRandRange(1500.f, 2300.f) + Side * ((i ? 1.f : -1.f) * Rng.FRandRange(1300.f, 1900.f)), Dir }); }
			}
		}
		Pos = bInCar ? FVector2D(Is.Front + 60.f, -Is.Half - 90.f) : bRoom ? FVector2D(-120, -110) : FVector2D(-40, -395);

		for (int32 i = 0; i < 600 && Trees.Num() < 110; ++i)
		{
			// dense enough to lose somebody in, and never on the camp, the car's road, or the way they go
			const float R = FMath::Sqrt(Rng.FRandRange(0.02f, 1.f)) * 7600.f;
			const FVector2D P = Dir2(Rng.FRandRange(0.f, 360.f)) * R;
			if (R < (bRoom ? 1250.f : FMath::Max(980.f, bInCar ? Is.Front + 420.f : 0.f)) || (P.X < -200.f && FMath::Abs(P.Y - Car.Y) < 420.f)) { continue; }
			bool bFree = (P - Pile).Size() > 420.f;
			for (int32 k = 0; k < Trees.Num() && bFree; ++k) { bFree = (Trees[k].At - P).Size() > 330.f; }
			for (int32 k = 0; k + 1 < Path.Num() && bFree; ++k) { bFree = ToLine(P, Path[k], Path[k + 1]) > 130.f; }
			if (bFree) { Trees.Add({ P, (float)Rng.FRandRange(0.42f, 0.9f) }); }
		}
	}

	bool AtCar(const FVector2D& P, float Reach) const { return P.X - Car.X < Is.Front + Reach && P.X - Car.X > Is.Back - Reach && FMath::Abs(P.Y - Car.Y) < Is.Half + Reach; }
	bool Blocked(const FVector2D& P) const
	{
		if (P.Size() > Edge) { return true; }
		if (AtCar(P, Body)) { return true; }
		for (const FWall& W : Walls) { if (P.X > W.Min.X - Body && P.X < W.Max.X + Body && P.Y > W.Min.Y - Body && P.Y < W.Max.Y + Body) { return true; } }
		if ((P - Helper).Size() < 24.f + Body) { return true; }
		if (!bInCar)
		{
			if (P.Size() < 62.f + Body) { return true; }
			for (int32 i = 0; i < Beds.Num(); ++i)
			{
				if (i == UpBed && State != EWRWatchUp::Asleep) { continue; }
				const FVector2D Long = Dir2(Beds[i].Yaw) * 55.f;
				if (ToLine(P, Beds[i].At - Long, Beds[i].At + Long) < 24.f + Body) { return true; }
			}
		}
		for (const FTree& T : Trees) { if ((T.At - P).Size() < 30.f + Body) { return true; } }
		return false;
	}

	/** The next place to walk to on the way to To: To itself, or a corner of the car if it stands between. For the script that plays the watch by itself. */
	FVector2D Around(const FVector2D& To) const
	{
		// the last bit does not count: the tailpipe is closer to the car than anybody can stand
		const auto Free = [&](const FVector2D& A, const FVector2D& B) { for (int32 q = 1; q < 40; ++q) { const FVector2D P = A + (B - A) * (q / 40.0); if (AtCar(P, Body + 4.f) && (P - To).Size() > 120.0) { return false; } } return true; };
		if (Free(Pos, To)) { return To; }
		const float R = Body + 30.f;
		const FVector2D Corners[4] = { Car + FVector2D(Is.Front + R, Is.Half + R), Car + FVector2D(Is.Front + R, -Is.Half - R), Car + FVector2D(Is.Back - R, -Is.Half - R), Car + FVector2D(Is.Back - R, Is.Half + R) };
		FVector2D Best = To;
		float Short = 1.e9f;
		for (int32 i = 0; i < 4; ++i)
		{
			if ((Corners[i] - Pos).Size() < 25.f || !Free(Pos, Corners[i])) { continue; }
			// straight on from there, or by one more corner
			for (int32 k : { i, (i + 1) % 4, (i + 3) % 4 })
			{
				if (!Free(Corners[i], Corners[k]) || !Free(Corners[k], To)) { continue; }
				const float Long = (float)((Corners[i] - Pos).Size() + (Corners[k] - Corners[i]).Size() + (To - Corners[k]).Size());
				if (Long < Short) { Short = Long; Best = Corners[i]; }
			}
		}
		return Best;
	}

	/** Where it is warm: round the fire, or at the car as long as its heater runs. Without either the car still keeps the wind off. */
	bool IsWarm() const
	{
		if (bRoom) { return Fire > 0.f && Indoors(Pos); }
		if (Mode == EWRWatchMode::Fire) { return Fire > 0.f && Pos.Size() < 300.f + 220.f * Fire; }
		if (Mode == EWRWatchMode::None && !bInCar && Pos.Size() < 420.f) { return true; } // no fire and no car: close to the others
		return AtCar(Pos, 170.f) && (Mode == EWRWatchMode::None || Fire > 0.f);
	}
	bool Indoors(const FVector2D& P) const { return bRoom && FMath::Abs(P.X) < RoomX && FMath::Abs(P.Y) < RoomY; }
	/** How loud whoever is called hums, 0 to 1. It begins before they get up: whoever listens knows whom to watch. */
	float Hum() const
	{
		if (UpBed == INDEX_NONE) { return 0.f; }
		if (State == EWRWatchUp::Asleep) { return 0.4f * FMath::Clamp((Time - UpAt + 14.f) / 6.f, 0.f, 1.f); }
		return State == EWRWatchUp::Out || State == EWRWatchUp::Gone ? (bStray ? 0.6f : 1.f) : 0.f;
	}
	bool IsOut() const { return State == EWRWatchUp::Out; }
	/** How strong a print still is, 1 to 0. */
	float PrintLeft(const FPrint& P) const { return FMath::Clamp(1.f - (Time - P.Time) * (0.6f + 0.4f * Wind) / FMath::Max(1.f, N.Prints), 0.f, 1.f); }
	FVector2D OtherAt(int32 i) const { return Others[i].From + Others[i].Way * (FMath::Max(0.f, Time - UpAt) * N.Pace * 0.72f); }

	void Step(float Dt, const FWRWatchInput& In)
	{
		Cues.Reset();
		if (bOver) { return; }
		Time += Dt; StateTime += Dt;
		StepBody(Dt, In);
		StepCamp(Dt);
		StepUp(Dt, In);
		StepHands(Dt, In);
		if (bFroze || State == EWRWatchUp::Reached || (State == EWRWatchUp::Gone && StateTime > 2.5f)) { bOver = true; }
		// the night is only over once nobody is out there; somebody half asleep comes back by themselves
		// and never in the middle of something
		const bool bBusy = DoTime > 0.f || (IsOut() && bStray && (UpPos - Pos).Size() < 1500.0);
		if (Time >= N.Seconds && (State != EWRWatchUp::Out || bStray) && State != EWRWatchUp::Gone && (!bBusy || Time > N.Seconds + 25.f)) { bOver = true; }
	}

	// ----- what the rules want to know
	int32 FireResult() const { return Mode == EWRWatchMode::None ? 100 : FMath::Clamp(FMath::RoundToInt32(100.f * Kept / FMath::Max(1.f, Time)), 0, 100); }
	FString Found() const
	{
		if (UpBed == INDEX_NONE) { return FString(); }
		if (bStray) { return State == EWRWatchUp::Back ? TEXT("back") : TEXT(""); }
		if (State != EWRWatchUp::Reached) { return bFollowed ? TEXT("lost") : TEXT(""); }
		return ReachedAt <= N.Near ? TEXT("back") : TEXT("late");
	}

	static FVector2D Dir2(float Deg) { const float R = FMath::DegreesToRadians(Deg); return FVector2D(FMath::Cos(R), FMath::Sin(R)); }
	static float YawOf(const FVector2D& D) { return FMath::RadiansToDegrees(FMath::Atan2((float)D.Y, (float)D.X)); }

private:
	static float ToLine(const FVector2D& P, const FVector2D& A, const FVector2D& B)
	{
		const FVector2D D = B - A, Q = P - A;
		const float L = FMath::Max(1.f, (float)(D.X * D.X + D.Y * D.Y)), T = FMath::Clamp((float)(Q.X * D.X + Q.Y * D.Y) / L, 0.f, 1.f);
		return (float)(Q - D * T).Size();
	}

	void StepBody(float Dt, const FWRWatchInput& In)
	{
		bMoving = In.Move.Size() > 0.01f;
		if (bMoving)
		{
			// stiff with cold you are slower, and an armful of wood is not carried at a run
			const float Speed = (In.bRun && !bWood ? N.Run : N.Walk) * FMath::Lerp(0.62f, 1.f, FMath::Clamp(Warmth / 0.3f, 0.f, 1.f));
			const FVector2D Way = In.Move.GetSafeNormal() * (Speed * Dt);
			// round whatever is in the way: a tree never holds you up for long
			static const float Off[7] = { 0, 25, -25, 50, -50, 75, -75 };
			bool bFree = false;
			for (float A : Off)
			{
				const FVector2D To = Pos + Way * Dir2(A).X + FVector2D(-Way.Y, Way.X) * Dir2(A).Y;
				if (!Blocked(To)) { Pos = To; bFree = true; break; }
			}
			// nearly head-on into the side of the car or a wall: slowly along it, never stuck
			const FVector2D Along[2] = { FVector2D(Way.X, 0), FVector2D(0, Way.Y) };
			for (int32 i = 0; i < 2 && !bFree; ++i) { if (!Blocked(Pos + Along[i])) { Pos = Pos + Along[i]; bFree = true; } }
		}
		static const float Bite[3] = { 0.75f, 1.f, 1.25f };
		Warmth = FMath::Clamp(Warmth + (IsWarm() ? Dt / 9.f : -Dt * Bite[FMath::Clamp(Wind, 0, 2)] / FMath::Max(5.f, N.Cold)), 0.f, 1.f);
		if (Warmth <= 0.f) { bFroze = true; Cues.Add(EWRWatchCue::Froze); }
		const bool bWas = bLit;
		bLit = In.bTorch && Battery > 0.f;
		if (bLit) { Battery = FMath::Max(0.f, Battery - Dt / FMath::Max(5.f, N.Torch)); }
		if (bWas && In.bTorch && !bLit) { Cues.Add(EWRWatchCue::TorchOut); }
	}

	void StepCamp(float Dt)
	{
		if (Mode == EWRWatchMode::None) { return; }
		static const float Blow[3] = { 0.85f, 1.f, 1.2f };
		const float Was = Fire;
		Fire = FMath::Max(0.f, Fire - Dt * Blow[FMath::Clamp(Wind, 0, 2)] / FMath::Max(5.f, N.Burn));
		// whoever is on watch with you looks after it, but does not make it roar
		if (bHelper && Fire < 0.4f) { Fire = 0.7f; }
		if (Was > 0.f && Fire <= 0.f) { Cues.Add(EWRWatchCue::FireOut); }
		if (Fire > 0.f) { Kept += Dt; }
	}

	void StepUp(float Dt, const FWRWatchInput& In)
	{
		if (UpBed == INDEX_NONE) { return; }
		if (State == EWRWatchUp::Asleep)
		{
			if (Time < UpAt) { return; }
			// never while you look at them from close by; but nobody can be kept there by being stared at for ever
			const FVector2D To = Beds[UpBed].At - Pos;
			const float Dist = (float)To.Size();
			UpWait += Dt;
			if (UpWait < 9.f && Dist < 1300.f && Indoors(Pos) == Indoors(Beds[UpBed].At) && (Dist < 170.f || (To.X * In.Ahead.X + To.Y * In.Ahead.Y) / FMath::Max(1.f, Dist) > 0.55f)) { return; }
			State = EWRWatchUp::Out; StateTime = 0.f; UpAt = Time;
			Cues.Add(EWRWatchCue::GotUp);
		}
		if (State == EWRWatchUp::Out)
		{
			if (Pos.Size() > 1100.0 && (UpPos - Pos).Size() < 3500.0) { bFollowed = true; }
			const float Far = (bStray ? N.Far * 0.42f : N.Far);
			// half asleep they come to a stop among the trees and stand there
			if (bStray && Gone >= Far) { return; }
			Go(Dt * (bStray ? N.StrayPace : N.Pace) * FMath::Min(1.f, StateTime / 1.2f));
			if (!bStray && Gone >= Far) { State = EWRWatchUp::Gone; StateTime = 0.f; Cues.Add(EWRWatchCue::Gone); }
		}
		else if (State == EWRWatchUp::Back && Gone > 0.f)
		{
			Go(-Dt * 135.f);
		}
		else if (State == EWRWatchUp::Gone) { Go(Dt * N.Pace); }
	}

	void Go(float By)
	{
		const float Was = Gone;
		Gone = FMath::Max(0.f, Gone + By);
		float Left = Gone;
		int32 i = 0;
		while (i + 2 < Path.Num() && Left > (Path[i + 1] - Path[i]).Size()) { Left -= (float)(Path[i + 1] - Path[i]).Size(); ++i; }
		const FVector2D D = (Path[i + 1] - Path[i]).GetSafeNormal();
		UpPos = Path[i] + D * Left;
		UpYaw = YawOf(D) + (By < 0.f ? 180.f : 0.f);
		const int32 Foot = FMath::FloorToInt32(Gone / 56.f);
		if (Foot != FMath::FloorToInt32(Was / 56.f))
		{
			const bool bLeft = Foot % 2 != 0;
			Prints.Add({ UpPos + FVector2D(-D.Y, D.X) * (bLeft ? -11.f : 11.f), UpYaw, Time, bLeft });
		}
	}

	void StepHands(float Dt, const FWRWatchInput& In)
	{
		// what is in reach, the most urgent first
		EWRWatchDo Can = EWRWatchDo::Nothing;
		int32 Bed = INDEX_NONE;
		float Needs = 1.f;
		const auto Near = [&](const FVector2D& P, float Reach, float Facing)
		{
			const FVector2D To = P - Pos;
			const float Dist = (float)To.Size();
			return Dist < Reach && (Dist < 60.f || (To.X * In.Ahead.X + To.Y * In.Ahead.Y) / Dist > Facing);
		};
		if (IsOut() && Near(UpPos, 200.f, 0.2f)) { Can = EWRWatchDo::Reach; Needs = 0.f; }
		if (Can == EWRWatchDo::Nothing && Mode == EWRWatchMode::Fire)
		{
			if (bWood && Near(FVector2D(0, 0), 215.f, 0.5f)) { Can = Fire > 0.f ? EWRWatchDo::Feed : EWRWatchDo::Relight; Needs = Fire > 0.f ? 0.6f : 3.5f; }
			else if (!bWood && Near(Pile, 190.f, 0.3f)) { Can = EWRWatchDo::TakeWood; Needs = 0.5f; }
		}
		if (Can == EWRWatchDo::Nothing && Mode == EWRWatchMode::Pipe && Fire < 0.8f && Near(Pipe, 230.f, 0.4f)) { Can = EWRWatchDo::Dig; Needs = 2.6f; }
		if (Can == EWRWatchDo::Nothing && Sat.IsEmpty() && !bWood)
		{
			float Best = 175.f;
			for (int32 i = 0; i < Beds.Num(); ++i)
			{
				if (!Beds[i].bLow || (i == UpBed && State != EWRWatchUp::Asleep)) { continue; } // only with those it does something for
				const float Dist = (float)(Beds[i].At - Pos).Size();
				if (Dist < Best && Near(Beds[i].At, 175.f, 0.55f)) { Best = Dist; Bed = i; }
			}
			if (Bed != INDEX_NONE) { Can = EWRWatchDo::Sit; Needs = 4.f; }
		}
		if (Can != Do || Bed != DoBed) { Do = Can; DoBed = Bed; DoTime = 0.f; }
		DoNeeds = Needs;
		if (!In.bUse) { bHeld = false; DoTime = 0.f; return; }
		if (Do == EWRWatchDo::Nothing || (bHeld && Do != EWRWatchDo::Reach)) { return; }
		DoTime += Dt;
		if (DoTime < DoNeeds) { return; }
		DoTime = 0.f; bHeld = true;
		switch (Do)
		{
		case EWRWatchDo::Reach:
			ReachedAt = Gone / FMath::Max(1.f, N.Far);
			State = bStray ? EWRWatchUp::Back : EWRWatchUp::Reached; StateTime = 0.f;
			Cues.Add(EWRWatchCue::Reached);
			break;
		case EWRWatchDo::Sit: Sat = Beds[DoBed].Id; Cues.Add(EWRWatchCue::Sat); break;
		case EWRWatchDo::TakeWood: bWood = true; Cues.Add(EWRWatchCue::TookWood); break;
		case EWRWatchDo::Feed: case EWRWatchDo::Relight: Fire = FMath::Min(1.f, Fire + N.Wood); bWood = false; Cues.Add(EWRWatchCue::FireLit); break;
		case EWRWatchDo::Dig: Fire = 1.f; Cues.Add(EWRWatchCue::FireLit); break;
		default: break;
		}
	}
};
