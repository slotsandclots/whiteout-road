// Plays the night watch (WRWatchSim.h) without Unreal, with players from careful to asleep, and says how it goes for them.
// bash tools/watch/run.sh [nights] [key=value ...]   the keys are those of hold.watch.play in data/config.json
#include "Stub.h"
#include "WRWatchSim.h"
#include <cstdio>
#include <string>

bool gLog = false;

struct FBot
{
	const char* Name;
	/** Looks after the fire below this. How long until they see that a blanket is empty, at the camp. */
	float Tend, SeeFrom, SeeTo;
	/** How far off the way they go in the dark, in degrees, and whether they have the light on out there. */
	float Stray; bool bTorch;
	bool bWalks, bSits;
};

static float Turned(float A, float B) { return FRotator::NormalizeAxis(A - B); }

struct FResult { int Back = 0, Late = 0, Lost = 0, Froze = 0, Low = 0, Good = 0, Sat = 0, Stuck = 0, Nights = 0; float Time = 0, Cold = 0, Fire = 0; };

static void Play(const FBot& Bot, const FWRWatchNumbers& N, EWRWatchMode Mode, bool bCar, bool bRoom, bool bLong, bool bUp, bool bStray, bool bHelper, int32 Wind, int32 Seed, FResult& R)
{
	FWRWatchSim S;
	TArray<FString> Beds, Low;
	Beds.Add(TEXT("a")); Beds.Add(TEXT("b")); Beds.Add(TEXT("c")); Beds.Add(TEXT("d"));
	Low.Add(TEXT("b")); Low.Add(TEXT("c"));
	FRandomStream Rng(Seed * 7 + 3);
	const int Up = FMath::Min(3, (int)(Rng.FRand() * 4.f));
	FWRWatchSim::FCar Its;
	if (bLong) { Its.Front = 782.f; Its.Back = -318.f; Its.Half = 130.f; for (int k = 0; k < 4; ++k) { Its.Seats.Add(FVector2D(k ? 325.f : 393.f, k % 2 ? -40.f : 40.f)); } } // the snowplow
	S.Setup(N, Mode, bCar, Its, bRoom, Beds, Low, bUp ? Beds[Up] : FString(), bStray, bHelper, Wind, Seed);
	const float See = Rng.FRandRange(Bot.SeeFrom, Bot.SeeTo);
	const float Dt = 1.f / 30.f;
	float Look = 0.f, Wrong = 0.f, Turn = 0.f, Block = 0.f, Side = 1.f, Coldest = 1.f;
	FVector2D Last = S.Pos;
	for (int i = 0; i < 30 * 400 && !S.bOver; ++i)
	{
		FWRWatchInput In;
		FVector2D To = S.Pos;
		float Stop = 120.f;
		bool bGo = false, bChase = false;
		if (Bot.bWalks)
		{
			if (S.IsOut() && S.StateTime > See && (S.Warmth > 0.12f)) { To = S.UpPos; Stop = 150.f; bGo = bChase = true; }
			else if (Mode == EWRWatchMode::Fire && (S.bWood || S.Fire < Bot.Tend)) { To = S.bWood ? FVector2D(0, 0) : S.Pile; Stop = S.bWood ? 185.f : 150.f; bGo = true; }
			else if (Mode == EWRWatchMode::Pipe && S.Fire < FMath::Min(0.75f, Bot.Tend)) { To = S.Pipe; Stop = 150.f; bGo = true; }
			else if (Bot.bSits && S.Sat.IsEmpty() && S.Time > 8.f) { To = S.Beds[1].At; Stop = 130.f; bGo = true; if (S.UpBed == 1 && S.State != EWRWatchUp::Asleep) { bGo = false; } }
			else { To = S.Car; Stop = bCar ? 330.f : 0.f; if (!bCar) { To = bRoom ? FVector2D(-120, -110) : FVector2D(-40, -395); Stop = 60.f; } bGo = !S.IsWarm(); }
		}
		// through the door, not at the wall
		if (S.bRoom && S.Indoors(S.Pos) != S.Indoors(To)) { const bool bIn = S.Indoors(S.Pos); if (FMath::Abs(S.Pos.Y) > 45.f) { To = FVector2D(bIn ? 330 : 520, 0); } else { To = FVector2D(bIn ? 520 : 330, 0); } Stop = 0.f; }
		const FVector2D D = To - S.Pos;
		Look = FWRWatchSim::YawOf(D);
		In.bTorch = Bot.bTorch ? bChase || S.Time < 20.f : false;
		if (bGo && D.Size() > Stop)
		{
			// they don't walk straight at somebody they can't see
			if (bChase && D.Size() > 700.f) { if ((Turn -= Dt) <= 0.f) { Turn = Rng.FRandRange(2.f, 5.f); Wrong = Rng.FRandRange(-Bot.Stray, Bot.Stray); } } else { Wrong = 0.f; }
			if (i % 15 == 0) { if ((S.Pos - Last).Size() < 40.f) { Block = 0.9f; Side = Rng.FRand() < 0.5f ? 1.f : -1.f; } Last = S.Pos; }
			Block -= Dt;
			In.Move = FWRWatchSim::Dir2(Look + Wrong + (Block > 0.f ? 75.f * Side : 0.f));
			In.bRun = bChase;
		}
		else if (bGo) { In.bUse = !S.bHeld; if (bChase) { In.Move = D; } }
		else if (S.UpBed != INDEX_NONE) { Look += 90.f; }
		In.Ahead = FWRWatchSim::Dir2(Look);
		S.Step(Dt, In);
		Coldest = FMath::Min(Coldest, S.Warmth);
	}
	++R.Nights; R.Time += S.Time; R.Cold += Coldest; R.Fire += S.FireResult();
	R.Stuck += !S.bOver; R.Froze += S.bFroze; R.Low += S.FireResult() < 35; R.Good += S.FireResult() >= 75; R.Sat += !S.Sat.IsEmpty();
	if (bUp) { const FString F = S.Found(); R.Back += F == TEXT("back"); R.Late += F == TEXT("late"); R.Lost += F == TEXT("lost") || F.IsEmpty(); }
	// nobody may walk through the car, the fire or a tree
	for (const FVector2D& P : S.Path) { if (P.Size() < 60.f && !bCar) { printf("PROBLEM: the way goes through the fire, seed %d\n", Seed); } }
	for (int32 k = 0; bUp && k + 1 < S.Path.Num(); ++k) for (int q = 0; q <= 20; ++q)
	{
		const FVector2D P = S.Path[k] + (S.Path[k + 1] - S.Path[k]) * (q / 20.0);
		for (const auto& W : S.Walls) { if (P.X > W.Min.X - 15.f && P.X < W.Max.X + 15.f && P.Y > W.Min.Y - 15.f && P.Y < W.Max.Y + 15.f) { printf("PROBLEM: the way goes through a wall, seed %d\n", Seed); q = 99; } }
		if (S.AtCar(P, 15.f)) { printf("PROBLEM: the way goes through the car, seed %d\n", Seed); q = 99; }
	}
}

int main(int Argc, char** Argv)
{
	FWRWatchNumbers N;
	int Nights = 400;
	for (int i = 1; i < Argc; ++i)
	{
		const std::string A = Argv[i];
		const size_t E = A.find('=');
		if (E == std::string::npos) { Nights = atoi(A.c_str()); continue; }
		const std::string K = A.substr(0, E); const float V = (float)atof(A.c_str() + E + 1);
		struct { const char* Key; float* To; } Keys[] = { { "seconds", &N.Seconds }, { "upFrom", &N.UpFrom }, { "upTo", &N.UpTo }, { "walk", &N.Walk }, { "run", &N.Run }, { "far", &N.Far }, { "pace", &N.Pace }, { "strayPace", &N.StrayPace }, { "burn", &N.Burn }, { "wood", &N.Wood }, { "cold", &N.Cold }, { "torch", &N.Torch }, { "prints", &N.Prints }, { "near", &N.Near } };
		for (auto& X : Keys) { if (K == X.Key) { *X.To = V; } }
	}
	const FBot Bots[] = {
		{ "watchful",  0.55f, 2.f,  9.f,  20.f, true,  true,  true },
		{ "ordinary",  0.40f, 6.f,  32.f, 45.f, true,  true,  true },
		{ "clumsy",    0.15f, 14.f, 60.f, 70.f, false, true,  false },
		{ "asleep",    0.00f, 0.f,  0.f,  0.f,  false, false, false } };
	struct { const char* Name; EWRWatchMode Mode; bool bCar, bRoom, bUp, bStray, bHelper; } Camps[] = {
		{ "fire, somebody walks", EWRWatchMode::Fire, false, false, true, false, false }, { "fire, half asleep", EWRWatchMode::Fire, false, false, true, true, false }, { "fire, quiet", EWRWatchMode::Fire, false, false, false, false, false },
		{ "fire, two on watch", EWRWatchMode::Fire, false, false, true, false, true }, { "room, somebody walks", EWRWatchMode::Fire, false, true, true, false, false }, { "room, half asleep", EWRWatchMode::Fire, false, true, true, true, true }, { "car, somebody walks", EWRWatchMode::Pipe, true, false, true, false, false }, { "cold car, walks", EWRWatchMode::None, true, false, true, false, false } };
	printf("%-22s %-9s %5s %5s %5s | %5s %5s %5s %5s | %5s %6s %6s %5s\n", "camp", "player", "back", "late", "lost", "froze", "low", "good", "sat", "secs", "coldst", "fire", "stuck");
	for (auto& C : Camps) for (const FBot& B : Bots)
	{
		FResult R;
		for (int i = 0; i < Nights; ++i) { Play(B, N, C.Mode, C.bCar, C.bRoom, i % 4 == 3, C.bUp, C.bStray, C.bHelper, i % 3, 1000 + i, R); }
		const float P = 100.f / R.Nights;
		printf("%-22s %-9s %5.0f %5.0f %5.0f | %5.0f %5.0f %5.0f %5.0f | %5.0f %6.2f %6.0f %5d\n", C.Name, B.Name, R.Back * P, R.Late * P, R.Lost * P, R.Froze * P, R.Low * P, R.Good * P, R.Sat * P, R.Time / R.Nights, R.Cold / R.Nights, R.Fire / R.Nights, R.Stuck);
	}
}
