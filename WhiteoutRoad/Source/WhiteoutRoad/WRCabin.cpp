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
	/** Up in Rise, down in Fall, 1 in between. */
	float CabArc(float Age, float Length, float Rise, float Fall) { const float S = FMath::Min(1.f, Length / (Rise + Fall)); return FMath::SmoothStep(0.f, Rise * S, Age) * (1.f - FMath::SmoothStep(Length - Fall * S, Length, Age)); }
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
	return R;
}

void FWRCabin::LookTo(FMind& M, const FWRSeated& P, const TArray<FWRSeated>& People, const FWRSpoken& Said, ELook What, const FString& At, float For)
{
	M.Look = What; M.At = At; M.LookLeft = For;
	const float Off = M.Rng.FRandRange(-1.f, 1.f);
	switch (What)
	{
	case ELook::Road: M.YawTo = 3.f * Off - P.Window * 2.f; M.PitchTo = -2.f + Off; break;
	case ELook::Window: M.YawTo = P.Window * (58.f + 14.f * Off); M.PitchTo = -3.f + 2.f * Off; break;
	case ELook::Lap: M.YawTo = 8.f * Off; M.PitchTo = -30.f + 5.f * Off; break;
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
		if (R < 0.85f && P.Window != 0.f) { LookTo(M, P, People, Nobody, ELook::Window, FString(), M.Rng.FRandRange(0.4f, 0.7f)); M.YawTo = P.Window * 46.f; M.PitchTo = -9.f; return; } // the mirror outside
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
	M.Hands = What; M.HandsAge = 0.f; M.HandsLength = Length;
	M.HandsVary = M.Rng.FRandRange(-1.f, 1.f);
	// a driver keeps the outer hand on the wheel; the others use the hand on the inside, where there is room, and now and then the other
	M.bLeft = P.bDrives ? P.Window > 0.f : P.Window != 0.f ? (P.Window > 0.f) != (M.Rng.FRand() < 0.2f) : M.Rng.FRand() < 0.5f;
	if (What == EHands::Wipe) { M.bLeft = P.Window < 0.f; }
	M.HandsBig = FMath::Clamp(0.8f + 0.3f * N.Energy + M.Rng.FRandRange(-0.12f, 0.12f), 0.7f, 1.25f);
}

/** Turns what the hands are doing into places for them. Never nearer to the shoulder than 30 cm: a sleeve folds up when the elbow closes past 115 degrees. */
void FWRCabin::PoseHands(FMind& M, const FWRSeated& P, const FWRSeatNature& N, float Loud, float Clock, float Much)
{
	FWRSeatAct& A = M.Act;
	for (int32 h = 0; h < 2; ++h) { A.HandWeight[h] = 0.f; A.Curl[h] = P.bDrives ? 0.85f : 0.35f; }
	if (M.Hands == EHands::None) { return; }
	const float Age = M.HandsAge, L = M.HandsLength, V = M.HandsVary, Big = M.HandsBig * Much, Quick = 1.f / FMath::Clamp(N.Energy, 0.6f, 1.4f);
	const int32 One = M.bLeft ? 0 : 1;
	const auto Put = [&](int32 h, const FVector& At, const FVector& Palm, float Weight, float Curl)
	{
		FVector To = At;
		if (N.bBroad) { To.X = FMath::Min(To.X, -2.0); To.Z = FMath::Min(To.Z, -6.0); } // the upper arm stays by the body
		const double Far = To.Size();
		if (Far < 30.0) { To = To * (30.0 / FMath::Max(1.0, Far)); }
		A.Hand[h] = To; A.Palm[h] = Palm; A.HandWeight[h] = FMath::Clamp(Weight, 0.f, 1.f); A.Curl[h] = FMath::Lerp(A.Curl[h], Curl, A.HandWeight[h]);
	};
	const float Beat = 3.2f * Loud; // the hand goes along with the voice
	switch (M.Hands)
	{
	case EHands::Open:
		{
			const float W = CabArc(Age, L, 0.5f * Quick, 0.75f * Quick) * FMath::Min(1.f, Big);
			Put(One, FVector(-5.f + 5.f * V, 33.f + 3.f * V, -11.f + 4.f * Big + Beat), FVector(-0.75f, 0.f, 0.65f), W, 0.15f);
		}
		break;
	case EHands::Point:
		{
			const float W = CabArc(Age, L, 0.42f * Quick, 0.7f * Quick) * FMath::Min(1.f, Big);
			Put(One, FVector(-6.f, 36.f + 3.f * V, -7.f + 1.6f * Beat), FVector(-0.95f, 0.f, -0.25f), W, 0.3f);
		}
		break;
	case EHands::Both:
		{
			const float W = CabArc(Age, L, 0.55f * Quick, 0.8f * Quick) * FMath::Min(1.f, Big);
			for (int32 h = 0; h < 2; ++h)
			{
				if (P.bDrives && h != One) { continue; }
				Put(h, FVector(1.f + 2.f * V, 31.f, -13.f + (h == One ? 3.f : 0.f) + Beat), FVector(-0.7f, 0.f, 0.7f), h == One ? W : W * 0.9f, 0.12f);
			}
		}
		break;
	case EHands::Chest:
		Put(One, FVector(-16.f, 24.f, -11.f + 0.4f * Beat), FVector(-0.25f, -0.95f, 0.1f), CabArc(Age, L, 0.6f * Quick, 0.8f * Quick), 0.3f);
		break;
	case EHands::Rub:
		{
			// cold hands: one round the other, in short bursts
			const float W = CabArc(Age, L, 0.7f, 0.9f), Burst = FMath::SmoothStep(-0.2f, 0.4f, FMath::Sin(Age * 2.1f)), S = 2.2f * Burst * FMath::Sin(Age * 11.f);
			Put(0, FVector(-16.f, 27.f + S, -22.f), FVector(-1.f, 0.f, -0.1f), W, 0.25f);
			Put(1, FVector(-16.f, 27.f - S, -22.f), FVector(-1.f, 0.f, 0.1f), W, 0.25f);
		}
		break;
	case EHands::Wipe:
		{
			// the breath on the glass, with the side of the fist
			const float Round = Age * 6.5f;
			Put(One, FVector(15.f + 1.5f * FMath::Sin(Round), 33.f + 5.f * FMath::Cos(Round), 1.f + 5.f * FMath::Sin(Round)), FVector(0.35f, 0.1f, -1.f), CabArc(Age, L, 0.8f, 0.9f), 0.8f);
		}
		break;
	case EHands::Brace:
		Put(One, FVector(2.f, 43.f, -20.f), FVector(0.f, 0.75f, -0.6f), CabArc(Age, L, 0.28f, 0.8f), 0.35f);
		break;
	default: break;
	}
}

void FWRCabin::Tick(float Dt, float Clock, const TArray<FWRSeated>& People, const FWRSpoken& Said, bool bMoving, bool bTense, const FWRCabinDial& Dial)
{
	if (Dt <= 0.f) { return; }
	const bool bNewLine = !Said.Who.IsEmpty() && Said.Line != LastLine;
	const bool bOver = bSaid && Said.Who.IsEmpty();
	bSaid = !Said.Who.IsEmpty();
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
			M.FoldTo = M.Fold.X = M.Rng.FRand() < 0.45f ? 1.f : 0.f;
			M.IdleIn = M.Rng.FRandRange(1.5f, 9.f); M.BlinkIn = M.Rng.FRandRange(0.3f, 4.f);
			Choose(M, P, People, N, bMoving, bTense);
			M.GazeYaw.X = M.Yaw.X = M.YawTo; M.GazePitch.X = M.Pitch.X = M.PitchTo;
			M.LookLeft *= M.Rng.FRand();
		}
		FWRSeatAct& A = M.Act;
		A.bOn = true;
		const bool bSpeaks = bSaid && P.Who == Speaker, bTold = bSaid && P.Who == To;
		const float Loud = bSpeaks ? Said.Loud : 0.f, Left = Said.Length - Said.Age;

		// ----- where they look
		M.LookLeft -= Dt;
		if (P.bAsleep) { M.YawTo = M.PitchTo = 0.f; M.Notice = -1.f; M.Hands = EHands::None; M.LookLeft = 1.f; M.Look = ELook::Road; }
		else if (bSpeaks)
		{
			if (bNewLine)
			{
				M.Notice = -1.f; M.NodIn = -1.f;
				// at the one they answer; now and then they begin with their eyes elsewhere, and turn on the second word
				if (M.Rng.FRand() < (P.bDrives ? 0.45f : 0.25f)) { M.LookLeft = M.Rng.FRandRange(0.3f, 0.6f); }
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
				else { LookTo(M, P, People, Said, M.Rng.FRand() < 0.6f ? ELook::Road : ELook::Lap, FString(), M.Rng.FRandRange(0.4f, 0.9f)); M.PitchTo *= 0.5f; } // a thought: away for a moment
			}
		}
		else
		{
			if (bNewLine)
			{
				// one after the other, and not everybody: the one who is spoken to always
				const bool bLook = bTold || M.Rng.FRand() < (P.bDrives ? 0.45f : 0.82f);
				M.Notice = bLook ? M.Rng.FRandRange(0.14f, 0.32f) + (bTold ? 0.f : M.Rng.FRandRange(0.1f, 0.7f)) : -1.f;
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
			// whoever has stopped talking lets the hand sink
			if (bOver && M.Hands <= EHands::Chest) { M.HandsLength = FMath::Min(M.HandsLength, FMath::Max(M.HandsAge, 0.6f) + 0.9f); }
			if (M.HandsAge >= M.HandsLength) { M.Hands = EHands::None; M.HandsRest = M.Rng.FRandRange(0.5f, 1.8f) / FMath::Max(0.3f, N.Energy); }
		}
		else if (bSpeaks && !P.bAsleep && !bTense && M.HandsRest <= 0.f && Loud > 0.5f && Left > 0.7f)
		{
			if (M.Rng.FRand() < (0.2f + N.TalkHands) * Dial.Hands * (P.bDrives ? 0.7f : 1.f))
			{
				const float R = M.Rng.FRand();
				Begin(M, P, N, Said.bAsks ? (R < 0.6f ? EHands::Open : EHands::Both) : Said.bHot ? (R < 0.6f ? EHands::Point : EHands::Both) : R < 0.5f ? EHands::Open : R < 0.72f ? EHands::Point : R < 0.88f ? EHands::Both : EHands::Chest,
					FMath::Clamp(M.Rng.FRandRange(1.5f, 2.6f), 1.4f, FMath::Max(1.4f, Left + 0.5f)));
			}
			else { M.HandsRest = M.Rng.FRandRange(0.6f, 1.6f); }
		}
		// ----- what people do when they have sat for a while
		const FWRRide Felt = bMoving ? RideAt(Clock - 0.1f - 0.035f * (Index % 4)) : FWRRide();
		M.IdleIn -= Dt * Dial.Idle * (0.5f + N.Fidget) * (bTense || bSpeaks || P.bAsleep ? 0.f : 1.f);
		if (M.IdleIn <= 0.f)
		{
			M.IdleIn = M.Rng.FRandRange(5.f, 13.f);
			const float R = M.Rng.FRand();
			M.SideTo = M.Rng.FRandRange(-3.f, 3.f) - P.Window * -1.2f; // shifts on the seat, rather towards the door
			if (!P.bDrives && M.Hands == EHands::None && !bSaid)
			{
				if (R < 0.4f) { Begin(M, P, N, EHands::Rub, M.Rng.FRandRange(2.6f, 4.6f)); }
				else if (R < 0.6f && P.Window != 0.f && !N.bBroad) { Begin(M, P, N, EHands::Wipe, M.Rng.FRandRange(2.f, 2.8f)); LookTo(M, P, People, Said, ELook::Window, FString(), M.HandsLength + M.Rng.FRandRange(1.f, 3.f)); }
				else if (R < 0.8f) { M.FoldTo = 1.f - M.FoldTo; }
			}
		}
		if (Felt.Hole > 0.62f && !bTense && !P.bDrives && !P.bAsleep && M.Hands == EHands::None && M.HandsRest <= 0.f)
		{
			if (M.Rng.FRand() < 0.5f) { Begin(M, P, N, EHands::Brace, M.Rng.FRandRange(1.3f, 2.f)); } else { M.HandsRest = 2.5f; }
		}
		PoseHands(M, P, N, Loud, Clock, FMath::Clamp(Dial.Hands, 0.f, 1.3f) * FMath::Min(1.f, Dial.Life));

		// ----- eyes, then the head, then the shoulders
		const float Much = FMath::Clamp(Dial.Look, 0.f, 1.5f) * FMath::Min(1.f, Dial.Life), Quick = 1.f / FMath::Clamp(N.Energy, 0.6f, 1.4f);
		const float Was = M.GazeYaw.X;
		M.GazeYaw.To(M.YawTo * Much, 0.09f, Dt); M.GazePitch.To(M.PitchTo * Much, 0.09f, Dt);
		// a small turn is done with the eyes; from about fifteen degrees on the head comes along and stops a little short
		const float Way = FMath::Abs(M.GazeYaw.X), Head = Way < 8.f ? 0.35f * Way : FMath::Min(2.8f + (Way - 8.f) * 0.92f, 76.f);
		const float HeadTo = M.GazeYaw.X < 0.f ? -Head : Head;
		M.Yaw.To(HeadTo, (P.bDrives ? 0.24f : 0.32f) * Quick, Dt);
		M.Pitch.To(M.GazePitch.X * 0.7f, 0.34f * Quick, Dt);
		M.Chest.To(FMath::Clamp(M.Yaw.X * 0.3f, -24.f, 24.f) * (P.bDrives ? 0.35f : 1.f), 0.6f * Quick, Dt);
		M.Tilt.To(M.TiltTo, 0.5f, Dt); M.Side.To(M.SideTo, 0.8f, Dt); M.Forward.To(M.ForwardTo, 0.55f * Quick, Dt); M.Fold.To(M.FoldTo, 0.7f, Dt);
		A.EyeYaw = FMath::Clamp(M.GazeYaw.X - M.Yaw.X, -24.f, 24.f);
		A.EyePitch = FMath::Clamp(M.GazePitch.X - M.Pitch.X, -14.f, 14.f);

		M.BlinkAge += Dt; M.BlinkIn -= Dt;
		if (M.BlinkIn <= 0.f || (FMath::Abs(M.GazeYaw.X - Was) > 130.f * Dt && M.BlinkAge > 1.2f)) { M.BlinkAge = 0.f; M.BlinkIn = bTense ? M.Rng.FRandRange(3.5f, 8.f) : M.Rng.FRandRange(1.6f, 5.5f); }
		A.Blink = P.bAsleep ? 0.f : FMath::SmoothStep(0.f, 0.07f, M.BlinkAge) * (1.f - FMath::SmoothStep(0.1f, 0.24f, M.BlinkAge));

		if (M.NodIn >= 0.f) { M.NodIn -= Dt; if (M.NodIn < 0.f && bSaid) { M.NodAge = 0.f; M.NodDeep = M.Rng.FRandRange(4.f, 8.f); } }
		M.NodAge += Dt;
		const float Nod = M.NodAge < 1.f ? M.NodDeep * FMath::Square(FMath::Sin(M.NodAge * 2.f * PI)) * (1.f - 0.5f * M.NodAge) : 0.f;

		// ----- the road, felt from the hips up; the head tries to stay level
		const float Ride = Dial.Road * FMath::Min(1.f, Dial.Life);
		A.Chest = M.Chest.X;
		A.HeadYaw = M.Yaw.X;
		A.HeadPitch = M.Pitch.X - Nod - Loud * 3.2f * N.Energy - Ride * (3.4f * Felt.Hole + 0.9f * FMath::Clamp(Felt.Up, -2.f, 2.f));
		A.HeadTilt = M.Tilt.X * Much - Ride * 1.1f * Felt.Roll;
		A.Forward = M.Forward.X * FMath::Min(1.f, Dial.Life) - Ride * 1.2f * Felt.Pitch;
		A.Side = M.Side.X * FMath::Min(1.f, Dial.Life) + Ride * 1.9f * Felt.Roll;
		A.Folded = FMath::Clamp(M.Fold.X, 0.f, 1.f);
	}
	for (auto It = Minds.CreateIterator(); It; ++It) { if (!It.Value().bSeen) { It.RemoveCurrent(); } }
}
