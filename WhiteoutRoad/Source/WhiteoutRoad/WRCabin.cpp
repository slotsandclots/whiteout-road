#include "WRCabin.h"

// What makes a car full of people look alive, in the order in which it is noticed:
//  - eyes go first, the head follows, the shoulders last; and they blink when they look somewhere else
//  - whoever speaks looks at the one they answer, away while they think, and back at the end of the line
//  - the others do not turn all at once: each notices a little later, and not everybody looks for as long
//  - one hand goes along with a line, on a loud word, and goes back to rest before the line is over
//  - the driver only steals glances; the road has them back within a second
//  - everybody gives with the same bump, each a little later

namespace
{
	/** The right end of a random number: 0 to 1 from a number that stays the same. */
	float CabHash(float N) { const float S = FMath::Sin(N * 12.9898f + 4.1f) * 43758.5f; return S - FMath::FloorToFloat(S); }
}

void FWRCabin::FEase::To(float Want, float Time, float Dt)
{
	// critically damped, and stable whatever the frame rate
	const float W = 2.f / FMath::Max(0.02f, Time), K = W * Dt, E = 1.f / (1.f + K + 0.48f * K * K + 0.235f * K * K * K);
	const float Off = X - Want, T = (V + W * Off) * Dt;
	V = (V - W * T) * E;
	X = Want + (Off + T) * E;
}

FWRRide FWRCabin::RideAt(float Clock)
{
	FWRRide R;
	const float Rough = 0.65f + 0.35f * FMath::Sin(Clock * 0.37f) * FMath::Sin(Clock * 0.23f + 1.f); // the same stretches of bad road as RideShake
	R.Up = Rough * (0.45f * FMath::Sin(Clock * 6.1f) + 0.3f * FMath::Sin(Clock * 9.7f + 1.f) * FMath::Sin(Clock * 0.9f));
	R.Pitch = Rough * (0.22f * FMath::Sin(Clock * 3.3f + 0.7f) + 0.1f * FMath::Sin(Clock * 7.1f));
	R.Roll = Rough * (0.55f * FMath::Sin(Clock * 1.45f) + 0.3f * FMath::Sin(Clock * 2.7f + 2.f)) + 0.5f * FMath::Sin(Clock * 0.31f); // the last: the crown of the road
	// a hole every ten seconds or so
	const float Every = 7.f;
	const int32 Now = FMath::FloorToInt32(Clock / Every);
	for (int32 i = Now - 1; i <= Now; ++i)
	{
		if (CabHash((float)i) < 0.35f) { continue; }
		const float Age = Clock - (i + 0.15f + 0.7f * CabHash(i + 0.5f)) * Every;
		if (Age < 0.f || Age > 2.5f) { continue; }
		const float Hard = 0.5f + 0.5f * CabHash(i + 0.25f), Side = CabHash(i + 0.75f) < 0.5f ? -1.f : 1.f, Die = FMath::Exp(-3.6f * Age), Swing = FMath::Sin(Age * 13.f);
		R.Up -= Hard * 2.2f * Die * Swing;
		R.Roll += Hard * Side * 1.3f * Die * FMath::Sin(Age * 9.f);
		R.Pitch -= Hard * 0.7f * Die * Swing;
		R.Hole = FMath::Max(R.Hole, Hard * FMath::Min(1.f, Age * 12.f) * FMath::Exp(-2.2f * Age));
	}
	// now and then the tail lets go on the ice: it comes round, is caught, swings a little to the other side and is straight again
	const float Often = 19.f;
	for (int32 i = FMath::FloorToInt32(Clock / Often) - 1; i <= FMath::FloorToInt32(Clock / Often); ++i)
	{
		if (CabHash(i + 0.61f) < 0.4f) { continue; }
		const float Age = Clock - (i + 0.1f + 0.6f * CabHash(i + 0.13f)) * Often;
		if (Age < 0.f || Age > 5.f) { continue; }
		const float Way = CabHash(i + 0.87f) < 0.5f ? -1.f : 1.f, Hard = 0.55f + 0.45f * CabHash(i + 0.37f), Goes = FMath::SmoothStep(0.f, 0.5f, Age) * FMath::Exp(-1.05f * Age);
		R.Slip += Way * Hard * 6.f * Goes * FMath::Cos(Age * 2.3f - 0.9f);
		R.Right += Way * Hard * 0.22f * Goes * FMath::Cos(Age * 2.3f - 0.3f);
	}
	R.Forward = 0.05f * FMath::Sin(Clock * 0.43f) * FMath::Sin(Clock * 0.17f + 2.f); // off the pedal and on again
	return R;
}

void FWRCabin::LookTo(FMind& M, const FWRSeated& P, const TArray<FWRSeated>& People, const FWRSpoken& Said, ELook What, const FString& At, float For)
{
	const float Was = M.YawTo;
	if (P.bDrives)
	{
		// never from one side to the other, and never away again before the road has been looked at
		if (What != ELook::Road && (M.Look != ELook::Road || M.RoadFor < 1.5f)) { What = ELook::Road; For = FMath::Max(0.3f, 1.6f - (M.Look == ELook::Road ? M.RoadFor : 0.f)); }
		if (What == ELook::Road) { For = FMath::Max(For, 0.3f); } else { For = FMath::Min(For, 0.6f); }
	}
	M.Look = What; M.At = At; M.LookLeft = For; M.AwayLeft = 0.f;
	const float Off = M.Rng.FRandRange(-1.f, 1.f);
	switch (What)
	{
	case ELook::Road: M.YawTo = 3.f * Off - P.Window * 2.f; M.PitchTo = -2.f + Off; break;
	case ELook::Window: M.YawTo = P.Window * (58.f + 14.f * Off); M.PitchTo = -3.f + 2.f * Off; break;
	case ELook::Lap: M.YawTo = 8.f * Off; M.PitchTo = -20.f + 4.f * Off; break;
	case ELook::Mirror: M.YawTo = P.Window < 0.f ? 27.f : -27.f; M.PitchTo = 7.f; break;
	case ELook::Person:
		{
			FVector To = Said.Voice;
			bool bThere = Said.bVoiceSeen && At == Said.Who;
			for (const FWRSeated& O : People) { if (O.Who == At) { To = O.Eyes; bThere = true; } }
			if (!bThere) { M.YawTo = 6.f * Off; M.PitchTo = -4.f; break; }
			const FVector D = To - P.Eyes;
			const float Yaw = FMath::RadiansToDegrees(FMath::Atan2((float)D.Y, (float)D.X));
			// somebody behind them: the driver uses the mirror, the others turn as far as a belt and a coat let them
			if (P.bDrives && FMath::Abs(Yaw) > 100.f) { M.Look = ELook::Mirror; M.YawTo = P.Window < 0.f ? 27.f : -27.f; M.PitchTo = 7.f; break; }
			M.YawTo = FMath::Clamp(Yaw, -98.f, 98.f);
			M.PitchTo = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2((float)D.Z, FMath::Max(20.f, (float)FVector(D.X, D.Y, 0).Size()))), -16.f, 16.f);
		}
		break;
	}
	if (P.bDrives) { M.YawTo = FMath::Clamp(M.YawTo, -46.f, 46.f); }
	// no two turns alike: quick or slow, a small one now and then with the eyes alone, a long one with a stop half way
	const float Way = FMath::Abs(M.YawTo - Was);
	if (Way > 8.f) { M.HeldFor = 0.f; } // the same face again is still the same stare
	M.bEyesOnly = !P.bDrives && Way < 26.f && Way > 4.f && M.Rng.FRand() < 0.4f;
	M.TurnTime = (P.bDrives ? 0.2f : FMath::Lerp(0.22f, 0.62f, FMath::Clamp((Way - 15.f) / 70.f, 0.f, 1.f))) * M.Rng.FRandRange(0.75f, 1.3f);
	M.ViaLeft = 0.f;
	if (Way > 90.f) { M.Via = FMath::Lerp(Was, M.YawTo, M.Rng.FRandRange(0.42f, 0.55f)); M.ViaLeft = M.Rng.FRandRange(0.6f, 0.8f); }
}

/** Nobody speaks, or they have looked at the speaker for long enough: where the eyes wander. */
void FWRCabin::Choose(FMind& M, const FWRSeated& P, const TArray<FWRSeated>& People, const FWRSeatNature& N, bool bMoving, bool bTense)
{
	const FWRSpoken Nobody;
	const float R = M.Rng.FRand();
	const auto Somebody = [&]() -> FString
	{
		TArray<FString> Others;
		for (const FWRSeated& O : People) { if (O.Who != P.Who && !(P.bDrives && O.Eyes.X < P.Eyes.X - 40.f)) { Others.Add(O.Who); } }
		return Others.Num() ? Others[FMath::Min(Others.Num() - 1, FMath::FloorToInt32(M.Rng.FRand() * Others.Num()))] : FString();
	};
	if (P.bDrives)
	{
		// away from the road only for a moment, and then straight back to it
		if (M.Look != ELook::Road) { LookTo(M, P, People, Nobody, ELook::Road, FString(), bTense ? M.Rng.FRandRange(4.f, 8.f) : M.Rng.FRandRange(2.2f, 5.5f)); return; }
		if (R < 0.5f) { LookTo(M, P, People, Nobody, ELook::Mirror, FString(), M.Rng.FRandRange(0.45f, 0.8f)); return; }
		if (R < 0.7f && !bTense) { const FString O = Somebody(); if (!O.IsEmpty()) { LookTo(M, P, People, Nobody, ELook::Person, O, M.Rng.FRandRange(0.5f, 0.8f)); return; } }
		if (R < 0.85f && P.Window != 0.f) { LookTo(M, P, People, Nobody, ELook::Window, FString(), M.Rng.FRandRange(0.4f, 0.7f)); if (M.Look == ELook::Window) { M.YawTo = P.Window * 46.f; M.PitchTo = -9.f; } return; } // the mirror outside
		LookTo(M, P, People, Nobody, ELook::Road, FString(), M.Rng.FRandRange(1.5f, 4.f));
		return;
	}
	const float Out = P.Window != 0.f ? N.Window * (bTense ? 1.4f : 1.f) : 0.f, Down = bTense ? 0.f : N.Lap, Them = bTense ? 0.2f : 0.3f, Ahead = (bMoving || bTense ? 0.5f : 0.25f) * (P.Eyes.X > -20.f ? 2.f : 1.f), Sum = Out + Down + Them + Ahead;
	const float Long = bTense ? M.Rng.FRandRange(1.6f, 4.f) : M.Rng.FRandRange(2.5f, 7.f);
	if (R * Sum < Out) { LookTo(M, P, People, Nobody, ELook::Window, FString(), Long * 1.2f); }
	else if (R * Sum < Out + Down) { LookTo(M, P, People, Nobody, ELook::Lap, FString(), Long * 0.7f); }
	else if (R * Sum < Out + Down + Them) { const FString O = Somebody(); LookTo(M, P, People, Nobody, O.IsEmpty() ? ELook::Road : ELook::Person, O, M.Rng.FRandRange(0.9f, 2.4f)); }
	else { LookTo(M, P, People, Nobody, ELook::Road, FString(), Long); }
}

void FWRCabin::Begin(FMind& M, const FWRSeated& P, const FWRSeatNature& N, EHands What, float Length)
{
	M.Hands = What; M.HandsAge = 0.f; M.HandsLength = Length; M.bSinks = false;
	M.Beats = M.Rng.FRand() < 0.5f ? 1 : 2;
	M.HandsVary = M.Rng.FRandRange(-1.f, 1.f);
	// a driver keeps the outer hand on the wheel; the others use the hand on the inside, where there is room, and now and then the other
	M.bLeft = P.bDrives ? P.Window > 0.f : P.Window != 0.f ? (P.Window > 0.f) != (M.Rng.FRand() < 0.35f) : M.Rng.FRand() < 0.5f;
	if (What == EHands::Wipe || What == EHands::Brace) { M.bLeft = P.Window < 0.f; }
	M.HandsBig = FMath::Clamp(0.8f + 0.3f * N.Energy + M.Rng.FRandRange(-0.12f, 0.12f), 0.7f, 1.25f);
}

/** Turns what the hands are doing into places for them. Never nearer to the shoulder than 30 cm: a sleeve folds up when the elbow closes past 115 degrees. */
void FWRCabin::PoseHands(FMind& M, const FWRSeated& P, const FWRSeatNature& N, float Dt, float Much)
{
	FWRSeatAct& A = M.Act;
	const float Age = M.HandsAge, L = M.HandsLength, V = M.HandsVary, Big = M.HandsBig * Much, Pace = N.Habit == EWRHabit::Heavy ? 1.25f : N.Habit == EWRHabit::Exact ? 0.85f : 1.f;
	const float Up = 0.2f * Pace / FMath::Clamp(N.Energy, 0.7f, 1.3f), Down = Up * 1.5f;
	const int32 One = M.bLeft ? 0 : 1;
	float Want[2] = { 0.f, 0.f }, Close[2] = { P.bDrives ? 0.85f : 0.35f, P.bDrives ? 0.85f : 0.35f };
	// Late: the second hand comes after the first and does less
	const auto Put = [&](int32 h, const FVector& At, const FVector& Palm, float Weight, float Curl, float Late)
	{
		if (Age < Late || Age > L - 2.f * Down + Late) { return; }
		FVector To = At;
		if (N.bBroad) { To.X = FMath::Min(To.X, -2.0); To.Z = FMath::Min(To.Z, -6.0); } // the upper arm stays by the body
		if (P.bBeside[h]) { To.X = FMath::Min(To.X, -8.0); } // there sits somebody
		const double Far = To.Size();
		if (Far < 30.0) { To = To * (30.0 / FMath::Max(1.0, Far)); }
		const bool bFresh = M.HandUp[h].X < 0.03f;
		for (int32 i = 0; i < 3; ++i)
		{
			if (bFresh) { M.HandAt[h][i] = FEase(); M.HandAt[h][i].X = (float)To[i]; M.PalmAt[h][i] = FEase(); M.PalmAt[h][i].X = (float)Palm[i]; }
			M.HandAt[h][i].To((float)To[i], 0.1f, Dt); M.PalmAt[h][i].To((float)Palm[i], 0.18f, Dt);
		}
		Want[h] = FMath::Clamp(Weight, 0.f, 1.f); Close[h] = Curl;
	};
	// one or two strokes while the hand is up, with the words but not with every word
	float Beat = 0.f;
	for (int32 i = 0; i < M.Beats; ++i) { const float T = (Age - 0.55f - 0.42f * Pace * i) / (0.34f * Pace); if (T > 0.f && T < 1.f) { Beat -= FMath::Square(FMath::Sin(PI * T)); } }
	const float Whole = FMath::Min(1.f, Big);
	if (M.Hands != EHands::None && P.bDrives)
	{
		// the hand comes off the rim a little and goes back
		Put(One, FVector(-4.f, 36.f, -5.f), FVector(-0.6f, 0.3f, -0.4f), 0.4f * Whole, 0.3f, 0.f);
	}
	else if (M.Hands != EHands::None && M.Hands <= EHands::Chest && N.Habit == EWRHabit::Fingers)
	{
		// hardly off the lap; the fingers do it
		Put(One, FVector(-8.f, 30.f, -16.f), FVector(-0.75f, 0.f, 0.3f), 0.42f * Whole, 0.35f + 0.3f * Beat, 0.f);
	}
	else
	{
		switch (M.Hands)
		{
		case EHands::Open:
			if (N.Habit == EWRHabit::Small) { Put(One, FVector(-10.f + 3.f * V, 28.f, -14.f + 2.f * Beat), FVector(-0.8f, 0.f, 0.45f), 0.75f * Whole, 0.3f, 0.f); }
			else { Put(One, FVector(-5.f + 5.f * V, 33.f + 3.f * V, -11.f + 4.f * Big + 2.6f * Beat), FVector(-0.75f, 0.f, 0.65f), Whole, 0.15f, 0.f); }
			break;
		case EHands::Point:
			if (N.Habit == EWRHabit::Heavy) { Put(One, FVector(-4.f, 34.f + 2.f * V, -10.f + 4.f * Beat), FVector(-0.35f, 0.1f, -0.9f), Whole, 0.35f, 0.f); }
			else if (N.Habit == EWRHabit::Exact) { Put(One, FVector(-7.f, 34.f + 2.f * V, -6.f + 2.4f * Beat), FVector(-0.95f, 0.f, -0.1f), Whole, 0.55f, 0.f); }
			else { Put(One, FVector(-6.f, 36.f + 3.f * V, -7.f + 3.2f * Beat), FVector(-0.95f, 0.f, -0.25f), Whole, 0.3f, 0.f); }
			break;
		case EHands::Both:
			Put(One, FVector(1.f + 2.f * V, 31.f, -10.f + 2.4f * Beat), FVector(-0.7f, 0.f, 0.7f), Whole, 0.12f, 0.f);
			Put(1 - One, FVector(-3.f, 30.f - 2.f * V, -14.f + 1.6f * Beat), FVector(-0.8f, 0.f, 0.55f), 0.7f * Whole, 0.25f, 0.18f + 0.05f * V);
			break;
		case EHands::Chest:
			Put(One, FVector(-16.f, 24.f, -11.f + 0.6f * Beat), FVector(-0.25f, -0.95f, 0.1f), 1.f, 0.3f, 0.f);
			break;
		case EHands::Rub:
			{
				// cold hands: one round the other, in short bursts
				const float Burst = FMath::SmoothStep(-0.2f, 0.4f, FMath::Sin(Age * 2.1f)), S = 3.f * Burst * FMath::Sin(Age * 11.f);
				Put(0, FVector(-16.f, 27.f + S, -22.f), FVector(-1.f, 0.f, -0.1f), 1.f, 0.25f, 0.f);
				Put(1, FVector(-16.f, 27.f - S, -22.f), FVector(-1.f, 0.f, 0.1f), 1.f, 0.25f, 0.f);
			}
			break;
		case EHands::Wipe:
			{
				// the breath on the glass, with the side of the fist
				const float Round = Age * 6.5f;
				Put(One, FVector(15.f + 1.5f * FMath::Sin(Round), 33.f + 5.f * FMath::Cos(Round), 1.f + 5.f * FMath::Sin(Round)), FVector(0.35f, 0.1f, -1.f), 1.f, 0.8f, 0.f);
			}
			break;
		case EHands::Brace:
			Put(One, FVector(2.f, 43.f, -20.f), FVector(0.f, 0.75f, -0.6f), 0.9f, 0.35f, 0.f);
			break;
		default: break;
		}
	}
	// eased and not timed: whatever cuts a movement short, the hand goes home from where it is
	for (int32 h = 0; h < 2; ++h)
	{
		const bool bRises = Want[h] > M.HandUp[h].X;
		M.HandUp[h].To(Want[h], bRises ? (M.Hands == EHands::Brace ? 0.13f : Up) * 1.35f : Down * 1.35f, Dt);
		// fingers that do not lie still for ever
		M.Grip[h].To(Close[h] + (M.FingersLeft > 0.f && !P.bDrives ? 0.22f * FMath::Sin(M.FingersLeft * 9.f + 2.f * h) : 0.f), 0.14f, Dt);
		A.HandWeight[h] = FMath::Clamp(M.HandUp[h].X, 0.f, 1.f); A.Curl[h] = FMath::Clamp(M.Grip[h].X, 0.f, 1.f);
		A.Hand[h] = FVector(M.HandAt[h][0].X, M.HandAt[h][1].X, M.HandAt[h][2].X); A.Palm[h] = FVector(M.PalmAt[h][0].X, M.PalmAt[h][1].X, M.PalmAt[h][2].X);
	}
}

void FWRCabin::Tick(float Dt, float Clock, const TArray<FWRSeated>& People, const FWRSpoken& Said, bool bMoving, bool bTense, const FWRCabinDial& Dial)
{
	if (Dt <= 0.f) { return; }
	const bool bNewLine = !Said.Who.IsEmpty() && Said.Line != LastLine;
	const bool bOver = bSaid && Said.Who.IsEmpty();
	bSaid = !Said.Who.IsEmpty();
	SmallAgo += Dt; BraceAgo += Dt;
	if (bNewLine)
	{
		LastLine = Said.Line;
		if (Speaker != Said.Who) { Before = Speaker; Speaker = Said.Who; }
	}
	// whom they are talking to: whoever spoke before them, else the driver, else whoever is there
	FString To;
	if (bSaid)
	{
		for (const FWRSeated& P : People) { if (P.Who == Before && P.Who != Speaker) { To = P.Who; } }
		if (To.IsEmpty()) { for (const FWRSeated& P : People) { if (P.Who != Speaker) { To = P.Who; break; } } }
	}
	for (TPair<FString, FMind>& M : Minds) { M.Value.bSeen = false; }

	int32 Index = 0;
	for (const FWRSeated& P : People)
	{
		++Index;
		FMind& M = Minds.FindOrAdd(P.Who);
		const FWRSeatNature* Known = Natures.Find(P.Who);
		const FWRSeatNature N = Known ? *Known : FWRSeatNature();
		M.bSeen = true;
		if (M.bNew)
		{
			M.bNew = false;
			M.Rng = FRandomStream((int32)(GetTypeHash(P.Who) % 9973) + FMath::FloorToInt32(Clock * 10.f));
			M.FoldTo = M.Fold.X = !N.bBroad && M.Rng.FRand() < 0.45f ? 1.f : 0.f; // under a wide coat they would vanish between the legs
			M.IdleIn = M.Rng.FRandRange(1.5f, 9.f); M.BlinkIn = M.Rng.FRandRange(0.3f, 4.f); M.SmallIn = M.Rng.FRandRange(0.4f, 2.6f);
			M.Shut.X = P.bAsleep ? 1.f : 0.f; M.Grip[0].X = M.Grip[1].X = P.bDrives ? 0.85f : 0.35f;
			Choose(M, P, People, N, bMoving, bTense);
			M.GazeYaw.X = M.Yaw.X = M.YawTo; M.GazePitch.X = M.Pitch.X = M.PitchTo;
			M.LookLeft *= M.Rng.FRand(); M.ViaLeft = 0.f;
		}
		FWRSeatAct& A = M.Act;
		A.bOn = true;
		const bool bSpeaks = bSaid && P.Who == Speaker, bTold = bSaid && P.Who == To;
		const float Loud = bSpeaks ? Said.Loud : 0.f, Left = Said.Length - Said.Age;

		// ----- where they look
		M.LookLeft -= Dt;
		if (P.bDrives && !P.bAsleep && M.LookLeft <= 0.f && M.Look != ELook::Road) { LookTo(M, P, People, Said, ELook::Road, FString(), M.Rng.FRandRange(1.5f, 4.5f)); } // whatever else goes on, the road first
		if (P.bAsleep) { M.YawTo = M.PitchTo = 0.f; M.Notice = -1.f; M.Hands = EHands::None; M.LookLeft = 1.f; M.Look = ELook::Road; }
		else if (bSpeaks)
		{
			if (bNewLine)
			{
				M.Notice = -1.f; M.NodIn = -1.f; ++M.LinesSinceBig;
				// at the one they answer; now and then they begin with their eyes elsewhere, and turn on the second word
				if (M.Rng.FRand() < (P.bDrives ? 0.45f : 0.25f)) { const float Wait = M.Rng.FRandRange(0.3f, 0.6f); M.LookLeft = P.bDrives ? FMath::Min(M.LookLeft, Wait) : Wait; }
				else { LookTo(M, P, People, Said, ELook::Person, To, P.bDrives ? M.Rng.FRandRange(0.55f, 0.85f) : M.Rng.FRandRange(1.f, 2.2f)); }
				M.TiltTo = Said.bAsks ? M.Rng.FRandRange(3.f, 6.f) * (M.Rng.FRand() < 0.5f ? -1.f : 1.f) : M.Rng.FRandRange(-2.f, 2.f);
				M.ForwardTo = (P.bDrives ? 1.f : 3.f) + (Said.bHot ? 4.f : 0.f) + (!P.bDrives && P.Eyes.X < 0.f ? 2.f : 0.f); // from the back seat one leans in to be heard
				M.HandsRest = FMath::Max(M.HandsRest, 0.f) * 0.3f + M.Rng.FRandRange(0.05f, 0.3f);
			}
			else if (M.LookLeft <= 0.f)
			{
				const bool bBack = M.Look != ELook::Person && M.Look != ELook::Mirror;
				if (P.bDrives) { if (bBack && Left > 0.5f) { LookTo(M, P, People, Said, ELook::Person, To, M.Rng.FRandRange(0.5f, 0.8f)); } else { LookTo(M, P, People, Said, ELook::Road, FString(), M.Rng.FRandRange(1.2f, 2.6f)); } }
				else if (bBack || Left < 0.8f) { LookTo(M, P, People, Said, ELook::Person, To, M.Rng.FRandRange(1.2f, 2.8f)); }
				else
				{
					// a thought: the eyes go off for a moment, the head hardly
					const float Kept = M.YawTo;
					LookTo(M, P, People, Said, ELook::Lap, FString(), M.Rng.FRandRange(0.4f, 0.9f));
					M.YawTo = Kept * 0.8f + M.Rng.FRandRange(-6.f, 6.f); M.PitchTo = M.Rng.FRandRange(-14.f, 5.f); M.ViaLeft = 0.f; M.bEyesOnly = true;
				}
			}
		}
		else
		{
			if (bNewLine)
			{
				// one after the other, and not everybody: the one who is spoken to always
				const bool bLook = bTold || M.Rng.FRand() < (P.bDrives ? 0.45f : 0.82f);
				M.Notice = bLook ? (bTold ? M.Rng.FRandRange(0.2f, 0.45f) : M.Rng.FRandRange(0.35f, 1.1f)) : -1.f;
				M.NodIn = M.Rng.FRand() < (bTold ? 0.55f : 0.2f) ? FMath::Min(Said.Length * M.Rng.FRandRange(0.5f, 0.95f), 6.f) : -1.f;
				M.TiltTo = bTold ? M.Rng.FRandRange(-4.f, 4.f) : 0.f;
				M.ForwardTo = 0.f;
			}
			if (M.Notice >= 0.f)
			{
				M.Notice -= Dt;
				if (M.Notice < 0.f && bSaid) { LookTo(M, P, People, Said, ELook::Person, Speaker, P.bDrives ? M.Rng.FRandRange(0.45f, 0.75f) : M.Rng.FRandRange(1.8f, 4.2f) * (bTold ? 1.4f : 1.f)); }
			}
			else if (bOver && M.Look == ELook::Person && !P.bDrives) { M.LookLeft = FMath::Min(M.LookLeft, M.Rng.FRandRange(0.4f, 1.6f)); M.ForwardTo = 0.f; } // it hangs in the air for a moment
			else if (M.LookLeft <= 0.f)
			{
				// while somebody talks the eyes keep coming back to them
				if (bSaid && !P.bDrives && M.Look != ELook::Person && M.Rng.FRand() < 0.75f) { LookTo(M, P, People, Said, ELook::Person, Speaker, M.Rng.FRandRange(1.5f, 3.5f)); }
				else if (bSaid && bTold && P.bDrives && M.Look == ELook::Road) { LookTo(M, P, People, Said, ELook::Person, Speaker, M.Rng.FRandRange(0.45f, 0.75f)); }
				else { Choose(M, P, People, N, bMoving, bTense); if (bSaid && !P.bDrives) { M.LookLeft = FMath::Min(M.LookLeft, M.Rng.FRandRange(0.6f, 1.6f)); } }
			}
		}
		if (bOver && P.Who == Speaker) { M.ForwardTo = 0.f; M.TiltTo = 0.f; M.LookLeft = FMath::Min(M.LookLeft, P.bDrives ? 0.2f : M.Rng.FRandRange(0.5f, 1.2f)); }

		// ----- the hands
		M.HandsRest -= Dt;
		if (M.Hands != EHands::None)
		{
			M.HandsAge += Dt;
			// whoever has stopped talking lets the hand sink, also when the next one is already speaking
			if (!bSpeaks && !M.bSinks && M.Hands <= EHands::Chest) { M.bSinks = true; M.HandsLength = FMath::Min(M.HandsLength, M.HandsAge + 0.35f); }
			if (bTense && M.Hands > EHands::Chest && M.Hands != EHands::Brace) { M.HandsLength = FMath::Min(M.HandsLength, M.HandsAge + 0.1f); }
			if (M.HandsAge >= M.HandsLength) { M.Hands = EHands::None; M.HandsRest = M.Rng.FRandRange(0.5f, 1.8f) / FMath::Max(0.3f, N.Energy); }
		}
		else if (bSpeaks && !P.bAsleep && !bTense && M.HandsRest <= 0.f && Loud > 0.5f && Left > 0.7f)
		{
			if (M.Rng.FRand() < (0.15f + N.TalkHands) * Dial.Hands * (P.bDrives ? 0.7f : 1.f))
			{
				// something large at most every third line
				const float R = M.Rng.FRand(), Long = P.bDrives ? M.Rng.FRandRange(0.9f, 1.3f) : FMath::Clamp(M.Rng.FRandRange(1.5f, 2.6f), 1.4f, FMath::Max(1.4f, Left + 0.5f));
				const bool bBig = N.Habit != EWRHabit::Heavy && N.Habit != EWRHabit::Fingers && M.LinesSinceBig >= 3 && R < (N.Habit == EWRHabit::Open ? 0.5f : 0.25f);
				if (bBig) { M.LinesSinceBig = 0; }
				const EHands Own = N.Habit == EWRHabit::Heavy ? (R < 0.8f ? EHands::Point : EHands::Open) : N.Habit == EWRHabit::Exact ? (R < 0.75f ? EHands::Point : EHands::Open) : N.Habit == EWRHabit::Small ? (R < 0.8f ? EHands::Open : EHands::Chest) : Said.bHot || R > 0.75f ? EHands::Point : R < 0.12f ? EHands::Chest : EHands::Open;
				Begin(M, P, N, bBig ? EHands::Both : Own, Long);
			}
			else { M.HandsRest = M.Rng.FRandRange(0.6f, 1.6f); }
		}
		// ----- what people do when they have sat for a while
		const FWRRide Felt = bMoving ? RideAt(Clock - 0.1f - 0.035f * (Index % 4)) : FWRRide();
		M.IdleIn -= Dt * Dial.Idle * (0.5f + N.Fidget) * (bTense || bSpeaks || P.bAsleep || M.Jolt > 0.f ? 0.f : 1.f);
		if (M.IdleIn <= 0.f)
		{
			M.IdleIn = M.Rng.FRandRange(5.f, 13.f);
			const float R = M.Rng.FRand();
			M.SideTo = M.Rng.FRandRange(-3.f, 3.f) - P.Window * -1.2f; // shifts on the seat, rather towards the door
			if (!P.bDrives && M.Hands == EHands::None && !bSaid)
			{
				if (R < 0.4f) { Begin(M, P, N, EHands::Rub, M.Rng.FRandRange(2.6f, 4.6f)); }
				else if (R < 0.6f && P.Window != 0.f && !N.bBroad) { Begin(M, P, N, EHands::Wipe, M.Rng.FRandRange(2.f, 2.8f)); LookTo(M, P, People, Said, ELook::Window, FString(), M.HandsLength + M.Rng.FRandRange(1.f, 3.f)); }
				else if (R < 0.8f && !N.bBroad) { M.FoldTo = 1.f - M.FoldTo; }
			}
		}
		if (Felt.Hole > 0.62f && !bTense && !P.bDrives && !P.bAsleep && P.Window != 0.f && BraceAgo > 3.f && M.Hands == EHands::None && M.HandsRest <= 0.f)
		{
			// one of them holds on, on the side of the door
			if (M.Rng.FRand() < 0.4f) { BraceAgo = 0.f; Begin(M, P, N, EHands::Brace, M.Rng.FRandRange(1.3f, 2.f)); } else { M.HandsRest = 2.5f; }
		}
		// a jolt stays in the bones for a while: shoulders up, a look at what is out there, hands still
		M.Jolt -= Dt;
		if (Felt.Hole > 0.62f && M.Jolt < 1.5f && !P.bAsleep)
		{
			if (M.Jolt <= 0.f && !P.bDrives && !bSpeaks && M.Rng.FRand() < 0.6f) { LookTo(M, P, People, Said, P.Window != 0.f && M.Rng.FRand() < 0.6f ? ELook::Window : ELook::Road, FString(), M.Rng.FRandRange(0.8f, 1.6f)); }
			M.Jolt = M.Rng.FRandRange(2.f, 3.f);
		}
		M.Shrug.To(M.Jolt > 0.f && Dial.Road > 0.f ? 5.f * FMath::Min(1.f, M.Jolt) : 0.f, M.Jolt > 1.5f ? 0.15f : 0.6f, Dt);
		// ----- nobody only listens: a nod, a look away, the head over to the other side, never two of them at once
		if (!P.bAsleep && !bSpeaks && !P.bDrives) { M.SmallIn -= Dt; }
		if (M.SmallIn <= 0.f && SmallAgo > 0.3f)
		{
			SmallAgo = 0.f; M.SmallIn = M.Rng.FRandRange(1.f, 2.4f);
			const float R = M.Rng.FRand(), Way = M.Rng.FRand() < 0.5f ? -1.f : 1.f;
			if (R < 0.3f && bSaid && !bTense) { M.NodAge = 0.f; M.NodDeep = M.Rng.FRandRange(5.f, 9.f); }
			else if (R < 0.55f) { M.TiltTo = (M.TiltTo > 0.f ? -1.f : 1.f) * M.Rng.FRandRange(3.f, 6.f); }
			else if (R < 0.85f) { M.AwayLeft = M.Rng.FRandRange(0.3f, 0.6f); M.AwayYaw = Way * M.Rng.FRandRange(12.f, 24.f); M.AwayPitch = M.Rng.FRandRange(-12.f, 4.f); }
			else { M.SideTo = FMath::Clamp(M.SideTo + Way * M.Rng.FRandRange(1.5f, 3.f), -3.5f, 3.5f); M.ForwardTo = M.Rng.FRandRange(-2.f, 4.f); }
			if (M.Rng.FRand() < 0.5f) { M.FingersLeft = M.Rng.FRandRange(0.5f, 1.1f); }
		}
		// nobody stares: after two seconds at most the eyes go somewhere else for a moment, whoever it is
		M.HeldFor = M.AwayLeft > 0.f ? 0.f : M.HeldFor + Dt;
		if (!P.bDrives && !P.bAsleep && M.HeldFor > M.HeldMax)
		{
			M.HeldMax = M.Rng.FRandRange(1.4f, 2.f); M.HeldFor = 0.f;
			M.AwayLeft = M.Rng.FRandRange(0.3f, 0.6f); M.AwayYaw = (M.Rng.FRand() < 0.5f ? -1.f : 1.f) * M.Rng.FRandRange(12.f, 22.f); M.AwayPitch = M.Rng.FRandRange(-10.f, 5.f);
		}
		M.FingersLeft -= Dt;
		M.AwayLeft -= Dt;
		if (P.bDrives)
		{
			M.RoadFor = M.Look == ELook::Road ? M.RoadFor + Dt : 0.f;
			M.WheelIn -= Dt;
			if (M.WheelIn <= 0.f) { M.WheelIn = M.Rng.FRandRange(0.8f, 2.f); M.WheelTo = (M.WheelTo > 0.f ? -1.f : 1.f) * M.Rng.FRandRange(3.f, 6.f) * (1.f + Felt.Hole); }
		}
		M.Wheel.To(P.bDrives && bMoving ? M.WheelTo : 0.f, 0.3f, Dt);
		PoseHands(M, P, N, Dt, FMath::Clamp(Dial.Hands, 0.f, 1.3f) * FMath::Min(1.f, Dial.Life));

		// ----- eyes, then the head, then the shoulders
		const float Much = FMath::Clamp(Dial.Look, 0.f, 1.5f) * FMath::Min(1.f, Dial.Life), Quick = 1.f / FMath::Clamp(N.Energy, 0.6f, 1.4f);
		const float Was = M.GazeYaw.X;
		M.ViaLeft -= Dt;
		const bool bAway = M.AwayLeft > 0.f && M.ViaLeft <= 0.f;
		M.GazeYaw.To(((M.ViaLeft > 0.f ? M.Via : M.YawTo) + (bAway ? M.AwayYaw : 0.f)) * Much, 0.09f, Dt); M.GazePitch.To((M.PitchTo + (bAway ? M.AwayPitch : 0.f)) * Much, 0.09f, Dt);
		// a small turn is done with the eyes; from about fifteen degrees on the head comes along and stops a little short
		const float Way = FMath::Abs(M.GazeYaw.X), Head = Way < 8.f ? 0.35f * Way : FMath::Min(2.8f + (Way - 8.f) * 0.92f, P.bDrives ? 35.f : 80.f);
		const float HeadTo = M.GazeYaw.X < 0.f ? -Head : Head;
		if (!(bAway || M.bEyesOnly) || FMath::Abs(HeadTo - M.Yaw.X) > 22.f) { M.Yaw.To(HeadTo, M.TurnTime * Quick, Dt); } else { M.Yaw.To(M.Yaw.X + (HeadTo - M.Yaw.X) * 0.5f, M.TurnTime * Quick, Dt); }
		M.Pitch.To(M.GazePitch.X * 0.7f, 0.34f * Quick, Dt);
		M.Chest.To(FMath::Clamp(M.Yaw.X * 0.32f, -25.f, 25.f) * (P.bDrives ? 0.35f : 1.f), 0.42f * Quick, Dt);
		M.Tilt.To(M.TiltTo, 0.5f, Dt); M.Side.To(M.SideTo, 0.8f, Dt); M.Forward.To(M.ForwardTo, 0.55f * Quick, Dt); M.Fold.To(M.FoldTo, 0.7f, Dt);
		A.EyeYaw = FMath::Clamp(M.GazeYaw.X - M.Yaw.X, -24.f, 24.f);
		A.EyePitch = FMath::Clamp(M.GazePitch.X - M.Pitch.X, -14.f, 14.f);

		M.BlinkAge += Dt; M.BlinkIn -= Dt;
		if (M.BlinkIn <= 0.f || (FMath::Abs(M.GazeYaw.X - Was) > 130.f * Dt && M.BlinkAge > 1.2f)) { M.BlinkAge = 0.f; M.BlinkIn = bTense ? M.Rng.FRandRange(3.5f, 8.f) : M.Rng.FRandRange(1.6f, 5.5f); }
		M.Shut.To(P.bAsleep ? 1.f : 0.f, 0.35f, Dt);
		A.Blink = P.bAsleep || M.Shut.X > 0.5f ? FMath::Clamp(M.Shut.X, 0.f, 1.f) : FMath::SmoothStep(0.f, 0.07f, M.BlinkAge) * (1.f - FMath::SmoothStep(0.1f, 0.24f, M.BlinkAge));

		if (M.NodIn >= 0.f) { M.NodIn -= Dt; if (M.NodIn < 0.f && bSaid) { M.NodAge = 0.f; M.NodDeep = M.Rng.FRandRange(4.f, 8.f); } }
		M.NodAge += Dt;
		const float Nod = M.NodAge < 1.f ? M.NodDeep * FMath::Square(FMath::Sin(M.NodAge * 2.f * PI)) * (1.f - 0.5f * M.NodAge) : 0.f;

		M.Stress.To(Loud, 0.1f, Dt);
		// ----- the road, felt from the hips up; the head tries to stay level
		const float Ride = Dial.Road * FMath::Min(1.f, Dial.Life);
		A.Wheel = M.Wheel.X;
		A.Shrug = M.Shrug.X * FMath::Min(1.f, Dial.Life);
		A.Chest = M.Chest.X + 0.3f * M.Wheel.X;
		A.HeadYaw = A.Chest + FMath::Clamp(M.Yaw.X - A.Chest, -62.f, 62.f); // no neck turns further
		A.HeadPitch = M.Pitch.X - Nod - M.Stress.X * 3.2f * N.Energy - Ride * (3.4f * Felt.Hole + 0.9f * FMath::Clamp(Felt.Up, -2.f, 2.f));
		A.HeadTilt = M.Tilt.X * Much - Ride * 1.1f * Felt.Roll;
		A.Forward = M.Forward.X * FMath::Min(1.f, Dial.Life) - Ride * 1.2f * Felt.Pitch;
		A.Side = M.Side.X * FMath::Min(1.f, Dial.Life) + Ride * 1.9f * Felt.Roll;
		// braking throws them into the belt and back when it stands, a bend throws them out of it. Whoever drives holds on to the wheel, sees it coming and
		// leans the head into the bend; the others go with it, and somebody asleep goes further and later
		const float Loose = P.bDrives ? 0.45f : P.bAsleep ? 1.35f : 1.f, Quickly = P.bAsleep ? 5.f : 6.4f + 0.5f * (Index % 3), Push[2] = { Dial.Road * (PushForward + Drift * Felt.Forward), Dial.Road * (PushRight + Drift * Felt.Right) };
		for (int32 k = 0; k < 2; ++k)
		{
			const float ThrowTo = FMath::Clamp(Push[k], -0.45f, 0.45f) * (k ? 15.f : 17.f) * Loose;
			for (int32 n = FMath::Clamp(FMath::CeilToInt32(Dt / 0.0167f), 1, 6), i = 0; i < n; ++i) { const float D = FMath::Min(Dt, 0.1f) / n; M.ThrownV[k] += (Quickly * Quickly * (ThrowTo - M.Thrown[k]) - 2.f * 0.42f * Quickly * M.ThrownV[k]) * D; M.Thrown[k] += M.ThrownV[k] * D; }
		}
		const float Goes = FMath::Min(1.f, Dial.Life);
		A.Forward += Goes * M.Thrown[0]; A.HeadPitch -= Goes * 0.7f * M.Thrown[0];
		A.Side += Goes * M.Thrown[1]; A.HeadTilt += Goes * (P.bDrives ? -1.3f : 0.55f) * M.Thrown[1];
		if (P.bDrives) { A.Wheel -= FMath::Clamp(1.5f * Steered, -28.f, 28.f); } // the way the front wheels go; further round they would have to change hands
		A.Folded = FMath::Clamp(M.Fold.X, 0.f, 1.f);
	}
	for (auto It = Minds.CreateIterator(); It; ++It) { if (!It.Value().bSeen) { It.RemoveCurrent(); } }
}
