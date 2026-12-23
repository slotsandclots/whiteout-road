// Part of WRMoments.cpp: the last bridge, the Narrows. x_narrows, and x_narrows_hold after somebody gave back the pin.
//
// A deck hinged at the near edge, held down by a handle in a hut. Let go of the handle and it rises, and rolls back as it
// does. Everything that moves here is worked out from two things: how far the deck is up at every moment (Up), and how
// fast the car goes (Drive). Wheels, runners and the handle follow from them, so the car really leaves the edge when the
// deck is up and really falls short when it is.
//
// Coordinates are those of the scene "narrows" (tools/scenes/make_bridge.py): x along the road, 0 the near edge, Far the
// far one, y negative on the side of the hut. The places of the hut are repeated from there.
//
// One of the two bloody pictures of the game is here (docs/choices.md, "Blood at the Narrows"): Caught. Nothing else is.

struct FWRBridge
{
	static constexpr float Long = 1400.f, Far = 1426.f, Half = 300.f, Rest = 58.f; // the deck, the far edge, half its width, how far up it stands
	static constexpr float Weight = -164.f, Bar = -524.f; // where whoever holds the handle stands
	static constexpr float CaughtFor = 1.6f; // from your jump until the edge is there
	static constexpr float Low = 40.f; // the handle while it is held, as in the movement winch_hold

	AWRDirector& D;
	FWRSequence& S;
	FWRMoment& M;
	FVector O;
	TArray<FString> Party; // the others, without the player
	TArray<FString> Lost; // who was there a moment ago and is not any more
	float Front = 0.f, Back = 0.f;
	FVector Seat = FVector::ZeroVector;
	bool bTall = false;

	/** One place of the car. */
	struct FPose { FVector At = FVector::ZeroVector; FRotator Rot = FRotator::ZeroRotator; };
	TSharedPtr<TArray<FPose>> Way = MakeShared<TArray<FPose>>();
	static constexpr float Rate = 60.f;
	/** When the front wheels are on the far side, when the whole car is, when it comes down on it. */
	float Touch = 1.e6f, Over = 1.e6f, Down = 1.e6f, Leaves = 1.e6f;

	// the deck: turned down from Begin until TurnEnd, let go at Go
	float Begin = 0.f, TurnEnd = 3.2f, First = 6.f, Go = 1.e6f, Pull = 1.f, Fastest = 7.f, Stop = 58.f;
	bool bCarries = true; // the car is part of this
	bool bClaws = false; // the back wheels do not get there: the tail slides off the rising edge, hangs in the gap, and climbs out
	float Drops = 1.e6f, Climbs = 1.e6f; // when it goes down there, and when it is out of it
	bool bHeldOnCar = false;
	FVector HeldEye = FVector::ZeroVector, HeldLook = FVector::ZeroVector;
	float HeldFOV = 50.f;

	FWRBridge(AWRDirector& InD, FWRSequence& InS) : D(InD), S(InS), M(*InD.Moment)
	{
		O = D.Stages[D.MomentStage].Origin;
		Roll = 60.f;
		Party = D.Game->GetPresentCompanions();
		D.MeasureCar(true, Front, Back, Seat, bTall);
		for (const FString& Id : D.Game->GetAllCompanionIds())
		{
			const USceneComponent* Fig = D.Figures.FindRef(Id);
			if (Fig && Fig->IsVisible() && Fig->GetAttachParent() == D.Root && !Party.Contains(Id)) { Lost.Add(Id); }
		}
	}

	// ---------- the deck

	/** How far the deck is up at T, in degrees. By value: it goes on being asked while the sequence plays. */
	TFunction<float(float)> Up() const
	{
		const float B = Begin, E = TurnEnd, F = First, G = Go, K = Pull, V = Fastest, Top = Stop;
		return [B, E, F, G, K, V, Top](float T)
		{
			const auto Turned = [B, E, F](float At) { return E <= 0.f ? F : F * (1.f - MoEase((At - B) / (E - B))); };
			if (T <= G) { return Turned(T); }
			const float From = Turned(G), U = T - G, Turn = V / (2.f * K); // faster and faster, then at one speed
			return FMath::Min(Top, From + (U < Turn ? K * U * U : K * Turn * Turn + V * (U - Turn)));
		};
	}
	/** How long after it was let go the deck is this far up. */
	float Took(float Deg) const { const float Turn = Fastest / (2.f * Pull), At = Pull * Turn * Turn; return Deg < At ? FMath::Sqrt(Deg / Pull) : Turn + (Deg - At) / Fastest; }
	/** How far the hinge rolls back while the deck goes up. More of it where a car has to come down in the gap, tail and all. Only one of these scenes plays at a time, and it goes on being asked while it does. */
	static inline float Roll = 60.f;
	static float Rolled(float Deg) { const float K = FMath::Min(1.f, Deg / 6.f); return Roll * K * K * K; }
	static float TipX(float Deg) { return -Rolled(Deg) + Long * FMath::Cos(FMath::DegreesToRadians(Deg)); }
	static float TipZ(float Deg) { return Long * FMath::Sin(FMath::DegreesToRadians(Deg)); }
	static float Plane(float X, float Deg) { return (X + Rolled(Deg)) * FMath::Tan(FMath::DegreesToRadians(Deg)); }
	/** What is under somebody at X: the road, the deck, or nothing. */
	static float Under(float X, float Deg)
	{
		if (X >= Far) { return 0.f; }
		if (X >= TipX(Deg)) { return -1.e5f; }
		return FMath::Max(0.f, Plane(X, Deg));
	}

	/** The deck and the handle, and what else of the bridge moves. */
	void Build()
	{
		const FLinearColor Steel(0.05f, 0.052f, 0.056f), Rust(0.1f, 0.045f, 0.025f), White(0.72f, 0.78f, 0.86f), Bright(0.22f, 0.22f, 0.23f);
		USceneComponent* Deck = D.AddGroup(D.Root, O);
		D.SeqNamed.Add(TEXT("deck"), Deck);
		D.Box(Deck, FVector(Long / 2, 0, -9), FVector(Long, 2 * Half + 20, 14), Steel);
		for (const float Y : { -230.f, 0.f, 230.f }) { D.ApplyArtSurface(D.Box(Deck, FVector(Long / 2 - 4, Y, -1.4f), FVector(Long - 26, Y == 0.f ? 74 : 118, 3), White), TEXT("snow_ground"), 3.f); }
		for (const float Y : { -Half, Half })
		{
			D.Box(Deck, FVector(Long / 2, Y, -58), FVector(Long, 18, 92), Rust);
			D.Box(Deck, FVector(Long / 2, Y, 92), FVector(Long, 7, 7), Rust);
			D.Box(Deck, FVector(Long / 2, Y, 50), FVector(Long, 5, 5), Rust);
			for (int32 i = 0; i <= 8; ++i) { D.Box(Deck, FVector(8 + i * (Long - 16) / 8, Y, 46), FVector(8, 8, 92), Rust); }
		}
		for (int32 i = 0; i < 8; ++i) { D.Box(Deck, FVector(60 + 184 * i, 0, -52), FVector(14, 2 * Half, 72), Rust); }
		D.Box(Deck, FVector(Long - 5, 0, -10), FVector(10, 2 * Half + 20, 22), Bright); // the edge: worn bright
		D.Box(Deck, FVector(Long - 14, 0, 0.6f), FVector(16, 2 * Half, 1.4f), White);

		USceneComponent* Crank = D.AddGroup(D.Root, O + FVector(Weight + 47, Bar, 102));
		D.SeqNamed.Add(TEXT("crank"), Crank);
		D.AddShape(Crank, D.Cylinder, FVector(0, 0, 0), FRotator(0, 0, 90), FVector(0.05f, 0.05f, 1.3f), Steel);
		for (const float Y : { -54.f, 54.f }) { D.Box(Crank, FVector(10, Y, 0), FVector(26, 5, 6), Steel); }
		D.AddShape(Crank, D.Cylinder, FVector(21, 0, 0), FRotator(0, 0, 90), FVector(0.035f, 0.035f, 1.1f), Bright);
	}
	/** Where the handle stands at T, in degrees. */
	TFunction<float(float)> Turned() const
	{
		const float B = Begin, E = TurnEnd, G = Go; const TFunction<float(float)> A = Up(); const float At = A(FMath::Min(G, 100.f));
		return [B, E, G, A, At](float T)
		{
			if (T < E) { return Low + 225.f * (FMath::Max(T, B) - E); } // as fast as winch_turn, and it ends where winch_hold holds it
			if (T < G) { return Low; }
			return Low - 260.f * FMath::Sqrt(FMath::Max(0.f, A(T) - At)) * 2.f - 60.f * (A(T) - At);
		};
	}

	// ---------- the car

	float Rear() const { return Front > 400.f ? -170.f : -145.f; }
	float Fore() const { return Front > 400.f ? 330.f : 145.f; }
	/** With its nose just short of the bridge. */
	float Ready() const { return -70.f - Front; }

	/**
	 * Drives the car along the road from X0. Speeds: when, how fast. StickX: how far the front wheels get if the deck takes the
	 * car back with it. Skid: from then on it slides round until it stands at Aside, turned by Yaw.
	 */
	void Drive(float X0, const TArray<FVector2D>& Speeds, float Length, float StickX = 1.e6f, bool bSkid = false, float Aside = 0.f, float Yaw = 0.f)
	{
		Way->Reset();
		Touch = Over = Down = Drops = Climbs = 1.e6f;
		const TFunction<float(float)> A = Up();
		const float Dt = 1.f / Rate, W = Fore() - Rear();
		float X = X0, V = (float)Speeds[0].Y, ZF = Under(X0 + Fore(), A(0.f)), ZR = Under(X0 + Rear(), A(0.f)), VF = 0.f, VR = 0.f, GF0 = ZF, GR0 = ZR, Held = -1.f, High = 0.f, SkidAt = 1.e6f;
		const auto Wheel = [Dt](float& Z, float& VZ, float& G0, float G)
		{
			const float Was = Z;
			VZ -= 980.f * Dt; Z += VZ * Dt;
			if (Z <= G)
			{
				if (G - Was > 14.f) { Z = FMath::Min(G, Was + 260.f * Dt); VZ = 0.f; } // up over an edge, not through it
				else { Z = G; VZ = VZ < -140.f ? -0.2f * VZ : (G0 > -1.e4f ? FMath::Clamp((G - G0) / Dt, 0.f, 400.f) : 0.f); }
			}
			G0 = G;
		};
		for (int32 i = 0; i <= FMath::CeilToInt32(Length * Rate); ++i)
		{
			const float T = i * Dt, Deg = A(T);
			FPose P;
			if (Held >= 0.f)
			{
				// it lies on the deck and goes with it. That it goes back down it is after the last picture
				const float R = FMath::DegreesToRadians(Deg);
				P.At = FVector(-Rolled(Deg) + Held * FMath::Cos(R), 0, Held * FMath::Sin(R)); P.Rot = FRotator(Deg, 0, 0);
				Way->Add(P);
				continue;
			}
			float Want = (float)Speeds.Last().Y;
			for (int32 k = 0; k + 1 < Speeds.Num(); ++k) { if (T < Speeds[k + 1].X) { Want = T <= Speeds[k].X ? (float)Speeds[k].Y : FMath::Lerp((float)Speeds[k].Y, (float)Speeds[k + 1].Y, (T - (float)Speeds[k].X) / FMath::Max(0.01f, (float)(Speeds[k + 1].X - Speeds[k].X))); break; } }
			const bool bAir = ZR > Under(X + Rear(), Deg) + 4.f && ZF > Under(X + Fore(), Deg) + 4.f;
			const bool bBelly = bClaws && X > TipX(Deg); // more than half of it is over: the nose goes down
			if (bBelly && T >= Climbs) { V = 260.f * FMath::Sin(PI * FMath::Clamp((T - Climbs) / 2.f, 0.f, 1.f)); }
			else if (bBelly && T > Drops + 1.2f) { V = 34.f; }
			else if (bBelly) { V = X + Rear() < Far - 14.f ? FMath::Max(170.f, V - 700.f * Dt) : 0.f; } // on its belly over the edge of the deck, until the back wheels are against the road
			else if (!bAir) { V = Want; }
			if (!bClaws && (ZR < -6.f || ZF < -6.f)) { V = FMath::Min(V, 130.f); } // the back wheels climb
			X += V * Dt;
			const float XR = X + Rear(), XF = X + Fore();
			float GF = Under(XF, Deg);
			if (Deg > 0.3f && X < TipX(Deg)) { GF = FMath::Max(GF, Plane(XF, Deg)); } // it still lies on the deck, whatever its front wheels hang over
			Wheel(ZF, VF, GF0, GF);
			if (bBelly && T > Drops + 1.2f && T < Climbs) { ZR = FMath::Min(0.f, ZR + 62.f * Dt); VR = 0.f; GR0 = 0.f; if (ZR >= 0.f) { Climbs = T; } }
			else { Wheel(ZR, VR, GR0, Under(XR, Deg)); }
			if (bBelly && X + Back < TipX(Deg) && ZR < TipZ(Deg) - 30.f) { ZR = TipZ(Deg) - 30.f; VR = 0.f; } // the tail lies on the edge, and slides
			if (bBelly && ZR <= -46.f && Drops > 1.e5f) { Drops = T; }
			ZR = FMath::Max(ZR, -46.f); // it sits on its floor
			High = FMath::Max(High, FMath::Min(ZF, ZR));
			if (XF >= Far + 10.f && Touch > 1.e5f) { Touch = T; }
			if (X + Back >= Far + 30.f && Over > 1.e5f) { Over = T; }
			if (High > 25.f && XF > Far && ZF <= 1.f && Down > 1.e5f) { Down = T; }
			if (bSkid && Down < 1.e5f && SkidAt > 1.e5f) { SkidAt = T; }
			const float K = MoEase((T - SkidAt) / 1.1f);
			P.At = FVector(X, Aside * K, ZR + (ZF - ZR) * (-Rear() / W)); P.Rot = FRotator(FMath::RadiansToDegrees(FMath::Atan2(ZF - ZR, W)), Yaw * K, bSkid ? 3.f * FMath::Sin(9.f * FMath::Clamp(T - SkidAt, 0.f, 0.7f)) + 3.f * K : 0.f);
			Way->Add(P);
			if (XF >= StickX) { Held = (X + Rolled(Deg)) / FMath::Cos(FMath::DegreesToRadians(Deg)); }
		}
	}
	/** Jumps the gap: the deck was let go so long before that it is this far up when the car leaves it. */
	void Leap(float X0, const TArray<FVector2D>& Speeds, float Length, float Deg, bool bSkid = false, float Aside = 0.f, float Yaw = 0.f)
	{
		Go = 1.e6f;
		Drive(X0, Speeds, Length);
		int32 i = 0;
		while (i < Way->Num() - 1 && (*Way)[i].At.X < Long - 60.f) { ++i; }
		Leaves = i / Rate; // the near end of the gap
		Go = FMath::Max(0.05f, Leaves - Took(Deg));
		Drive(X0, Speeds, Length, 1.e6f, bSkid, Aside, Yaw);
	}
	FPose CarAt(float T) const { return Way->Num() ? (*Way)[FMath::Clamp(FMath::RoundToInt32(T * Rate), 0, Way->Num() - 1)] : FPose(); }

	// ---------- people

		FVector2D At(double X, double Y) const { return FVector2D(O.X + X, O.Y + Y); }
	/** Somebody of the party, put into a place. Everybody else sits in the car. */
	FMoPlayer* Put(const FString& Who, float T, double X, double Y, float Yaw, const TCHAR* Act = nullptr, bool bHold = true)
	{
		FMoPlayer* P = Who.IsEmpty() ? nullptr : D.BorrowPlayer(Who);
		if (P) { Set(*P, T, X, Y, Yaw, Act, bHold); }
		return P;
	}
	void Set(FMoPlayer& P, float T, double X, double Y, float Yaw, const TCHAR* Act = nullptr, bool bHold = true)
	{
		P.Z = (float)O.Z;
		if (T <= 0.f) { P.Keys.Reset(); P.bOnCar = false; P.At = At(X, Y); P.Yaw = Yaw; }
		MoPlace(P, T, At(X, Y), Yaw);
		if (Act) { MoAct(M, P, T, Act, bHold, 0.f); }
	}
	/** Whoever drives while the player does not. */
	void Wheel(const FString& Who)
	{
		FMoPlayer* P = Who.IsEmpty() ? nullptr : D.BorrowPlayer(Who);
		if (!P) { return; }
		P->Keys.Reset(); P->bOnCar = true; P->At = MoFlat(Seat); P->Z = (float)Seat.Z - 56.f; P->Yaw = 0.f;
		MoPlace(*P, 0.f, P->At, 0.f); MoAct(M, *P, 0.f, TEXT("wheel"), true, 0.f);
	}
	/**
	 * Out of the picture from From to To: under the ground. Somebody of the party cannot simply be hidden, because whoever is
	 * not in the scene is given back to the car. Call it after anything else that sets Lift.
	 */
	static void Below(FMoPlayer& P, float From, float To = 1.e6f)
	{
		const TFunction<float(float, const FVector2D&)> Was = P.Lift;
		P.Lift = [Was, From, To](float T, const FVector2D& Pos) { return T >= From && T < To ? -3000.f : Was ? Was(T, Pos) : 0.f; };
	}
	FString Other(const FString& But, const FString& Nor = FString()) const { for (const FString& W : Party) { if (W != But && W != Nor) { return W; } } return FString(); }
	/** The one the text is about, as the rules have it. Not by the name in the text: the player is called You. */
	FString Actor() const
	{
		const FString& Of = D.Game->GetScreen().Lead;
		if (!Of.IsEmpty() && Of != TEXT("player") && D.Figures.Contains(Of)) { return Of; }
		return Lost.Num() ? Lost[0] : Party.Num() ? Party[0] : FString();
	}
	/** Whose place in the car is empty afterwards, and is not the one who has the handle. */
	FString Dead(const FString& Nor = FString()) const { for (const FString& Id : Lost) { if (Id != Nor) { return Id; } } return FString(); }
	/** The seat the rules have for them, or the first free one. The driver's is 0. */
	int32 SeatOf(const FString& Who) const { const int32 i = Party.IndexOfByKey(Who); return (i == INDEX_NONE ? Party.Num() : i) + 1; }
	/** In the car until then. After Put, which starts them afresh. */
	FMoPlayer* Rides(const FString& Who, int32 Place, float Until, const TCHAR* Act = TEXT("ride"))
	{
		FMoPlayer* P = Who.IsEmpty() ? nullptr : D.BorrowPlayer(Who);
		if (!P) { return nullptr; }
		P->InCar = Until; P->Sits = D.CarSeat(Place) - FVector(0, 0, 56); // as low as the bench they sit on in the movements
		MoAct(M, *P, 0.f, Act, true, 0.f);
		return P;
	}
	/** Does not get out of it: still in their place, folded over below the window, and no more than that. Of a child there is only the empty place. */
	void Stays(FMoPlayer& P, const FString& Who, float Hit)
	{
		if (D.Game->IsChild(Who)) { Below(P, Hit); return; }
		P.InCar = 1.e6f;
		MoAct(M, P, Hit - 0.7f, TEXT("ride_down"), true, 0.3f);
	}
	/** Has the handle from the start: turns the deck down, holds it, and at Go lets go (How), if ever. */
	void Holds(FMoPlayer& P, const TCHAR* How = nullptr, double Y = Bar, const TCHAR* While = TEXT("winch_hold"))
	{
		Set(P, Begin, Weight, Y, 0.f);
		if (TurnEnd > 0.f) { MoAct(M, P, Begin, TEXT("winch_turn"), true, 0.f); } // once round in 1.6 seconds
		MoAct(M, P, FMath::Max(0.f, TurnEnd), While, true, TurnEnd > 0.f ? 0.25f : 0.f);
		if (How && Go < 1.e5f) { MoAct(M, P, Go, How, true, 0.12f); }
	}
	/** Runs from the hut along the deck, however far up it is by then, and jumps. Where they come down: EndX. When they jump, when they land. */
	void RunAndJump(FMoPlayer& P, float T, const TArray<FVector2D>& Pre, double Y, float Speed, double EndX, float& Off, float& Land)
	{
		TArray<FVector2D> Path = Pre; Path.Add(At(EndX, Y));
		MoGo(P, T, Path, Speed, true);
		const TFunction<float(float)> A = Up();
		const FMoMove Run = M.Find(TEXT("run"));
		const double X0 = O.X;
		const auto Where = [&P, &Run, X0](float When) { FVector2D Pos; float Yaw, Gone; FWRMoveState St; MoStateAt(P, When, Run, Pos, Yaw, Gone, St); return (float)(Pos.X - X0); };
		Off = T;
		while (Off < T + 20.f && Where(Off) < TipX(A(Off)) - 14.f) { Off += 1.f / 60.f; }
		const float Z0 = FMath::Max(0.f, Plane(Where(Off), A(Off))), V0 = 190.f;
		const auto Fall = [Z0, V0](float U) { return Z0 + V0 * U - 490.f * U * U; };
		Land = Off + 0.1f;
		while (Land < Off + 3.f && (Fall(Land - Off) > 0.f || Where(Land) < Far + 8.f)) { Land += 1.f / 60.f; }
		const float Jumps = Off, Lands = Land;
		P.Lift = [A, Jumps, Lands, Fall, X0](float When, const FVector2D& Pos)
		{
			if (When >= Lands) { return 0.f; }
			const float X = (float)(Pos.X - X0);
			return When < Jumps ? FMath::Max(0.f, Under(X, A(When))) : FMath::Max(Fall(When - Jumps), 0.f);
		};
		MoAct(M, P, Off - 0.04f, TEXT("leap"), true, 0.16f);
	}

	// ---------- the camera, and the end

	FWRSeqCam& Still(float T, const FVector& Eye, const FVector& Look, float FOV) { return MoStill(MoCut(S, T, O + Eye, O + Eye, O + Look, O + Look, FOV, 0.f)); }
	/** The last shot is also the picture behind the text. */
	FWRSeqCam& Keep(float T, const FVector& Eye, const FVector& Look, float FOV) { bHeldOnCar = false; DiHold(S.After, Eye, Look, FOV); return Still(T, Eye, Look, FOV); }
	FWRSeqCam& OnCar(float T, const FVector& Eye, const FVector& Look, float FOV, bool bKeep)
	{
		if (bKeep) { bHeldOnCar = true; HeldEye = Eye; HeldLook = Look; HeldFOV = FOV; }
		return MoStill(MoCut(S, T, Eye, Eye, Look, Look, FOV, 0.f, true));
	}
	/** From between the front seats, a shoulder at each side: what is in the windscreen. */
	FWRSeqCam& Ahead(float T, bool bKeep = false) { return OnCar(T, Seat + FVector(bTall ? -40 : -52, bTall ? 30 : 42, 74), Seat + FVector(200, bTall ? 30 : 42, 56), 72.f, bKeep); }
	/** Everybody's faces, from the bonnet. */
	FWRSeqCam& Faces(float T, bool bKeep = false) { return OnCar(T, Seat + FVector(bTall ? 240 : 236, bTall ? 76 : 40, 54), Seat + FVector(-60, bTall ? 60 : 41, 62), bTall ? 46.f : 52.f, bKeep); }
	/** The car about to go, from the side of whoever drives: somebody runs up to that window. */
	FWRSeqCam& Pane(float T, double X) { return Still(T, FVector(X + 350, bTall ? -560 : -470, 128), FVector(X + 30, -90, bTall ? 176 : 116), 52.f); }
	/** From the far bank: the deck comes down towards us, or goes up, over black water, and behind it is the lit window with somebody in it. */
	FWRSeqCam& Falling(float T) { return Still(T, FVector(1790, 470, 84), FVector(560, -210, 176), 60.f); }
	/** Where a car comes down, and what it runs into, from outside the rail. */
	FWRSeqCam& Lands(float T, bool bRail = false) { return Still(T, FVector(bRail ? 1850 : 1720, bTall ? 1330 : 1060, 150), FVector(bRail ? 2040 : 1840, 0, bTall ? 240 : 170), 80.f); }
	/** It slides into the rail: where it will stand, from outside, so that the blow is in the picture. */
	FWRSeqCam& Slides(float T, const FVector& Car) { return Still(T, FVector(Car.X + (bTall ? 700 : 480), bTall ? 900 : 930, 168), FVector(Car.X + (bTall ? 90 : -30), 190, bTall ? 150 : 86), bTall ? 74.f : 58.f); }
	/** The back wheels against the edge of the road, over the water. */
	FWRSeqCam& Claws(float T) { return Still(T, FVector(Far + (bTall ? 330 : 196), bTall ? 374 : 352, 52), FVector(Far - 34, 60, bTall ? 84 : 30), bTall ? 70.f : 66.f); }
	/** The handle is turned and the deck comes down; the car is under way as soon as it lies. */
	void Lowers() { Hut(Begin); Falling(Begin + (TurnEnd - Begin > 4.f ? 2.f : 1.3f)); Side(TurnEnd + 0.5f); }
	TArray<FVector2D> Sets(float V) const { return { FVector2D(0, 0), FVector2D(TurnEnd - 0.3, 0), FVector2D(TurnEnd + 1.1, V), FVector2D(90, V) }; }
	/** The car where it has come to rest, with its near side to the rail. */
	FWRSeqCam& Beside(float T, const FVector& Car) { return bTall ? Keep(T, Car + FVector(Front + 190, 610, 236), Car + FVector(350, 0, 206), 56.f) : Keep(T, Car + FVector(Front + 230, 404, 152), Car + FVector(10, 10, 104), 52.f); }
	/** How far over a car stands that has run into the rail, and how far round. */
	float Aside() const { return bTall ? 112.f : 238.f; }
	float Askew() const { return bTall ? 7.f : 17.f; }
	/** The rail it has run into. */
	void Rail(float T, const FVector& Car)
	{
		USceneComponent* G = D.AddGroup(D.Root, O + FVector(Car.X + Front - 60, 408, 0));
		const FLinearColor Iron(0.16f, 0.165f, 0.175f), Snow(0.72f, 0.78f, 0.86f);
		D.Box(G, FVector(-66, 6, 64), FVector(150, 5, 28), Iron, FRotator(9, 14, 24)); D.Box(G, FVector(74, 10, 50), FVector(150, 5, 28), Iron, FRotator(-16, -13, -30)); D.Box(G, FVector(4, 30, 34), FVector(11, 11, 90), Iron, FRotator(0, 0, 38));
		for (int32 i = 0; i < 7; ++i) { D.Box(G, FVector(-120 + 38 * i, -16 - 13 * (i % 3), 4), FVector(24 + 7 * (i % 3), 18, 9), i % 3 ? Snow : Iron, FRotator(4 * i, 31 * i, 0)); }
		Show(G, 0.f, false); Show(G, T, true);
	}
	/** Two people sitting in the road on the far side, where they have come down, and past them the lights of the car. bCollar: the second still has the first by the collar. */
	FWRSeqCam& SatUp(float T, FMoPlayer& P, FMoPlayer& Q, double Y, bool bCollar = false)
	{
		MoPlace(P, T, At(Far + 200, Y - 25), 156.f); MoAct(M, P, T, TEXT("ground_sit"), true, 0.f);
		MoPlace(Q, T, At(Far + 184, Y + 38), 200.f); MoAct(M, Q, T, bCollar ? TEXT("sit_collar") : TEXT("ground_sit"), true, 0.f); if (!bCollar) { MoAct(M, Q, T + 1.5f, TEXT("ground_turn"), true, 0.6f); }
		return Keep(T, FVector(Far - 78, Y + 52, 116), FVector(Far + 222, Y + 2, 66), 53.f); // clear of the edge, which is still going up
	}
	/** Inside the hut, from behind: the handle, whoever has it, and the bridge in the window. */
	FWRSeqCam& Hut(float T) { return Still(T, FVector(-316, -424, 172), FVector(-96, -520, 120), 58.f); }
	/** In at the window, from over the water: their face. */
	FWRSeqCam& Window(float T, float FOV = 36.f, float High = 146.f) { return Still(T, FVector(62, -478, 156), FVector(-170, -524, High), FOV); }
	/** The whole crossing from the side, from the near bank. */
	FWRSeqCam& Side(float T) { return Still(T, FVector(-210, bTall ? 1090 : 1010, 150), FVector(720, -40, bTall ? 92 : 36), bTall ? 66.f : 62.f); }
	/** The far edge, from beside the road over there. */
	FWRSeqCam& Edge(float T, float FOV = 64.f) { return bTall ? Still(T, FVector(2030, 590, 140), FVector(1240, -40, 215), 70.f) : Still(T, FVector(1860, 420, 110), FVector(1330, -40, 128), FOV); }
	/** The front wheels are over there, and that is all that is. */
	void Joint(float Reach, float From)
	{
		Edge(FMath::Max(From, Reach - 1.1f));
		Still(Reach - 0.1f, FVector(Far + 250, bTall ? 470 : 372, 44), FVector(Far - 40, 40, bTall ? 90 : 62), 50.f);
		Edge(Reach + 1.f);
	}
	/** From the far side back: the deck, and past it the light of the hut. */
	FWRSeqCam& Behind(float T, bool bKeep, float FOV = 40.f)
	{
		const FVector Eye(2120, -560, 152), Look(300, -440, 168);
		return bKeep ? Keep(T, Eye, Look, FOV) : Still(T, Eye, Look, FOV);
	}
	void Sound(float T, const TCHAR* Name, float Vol) { const FName N(Name); AWRDirector* Dir = &D; if (T > S.Length && S.Length > 0.f && T > 1.e5f) { return; } MoCue(S, T, [Dir, N, Vol]() { if (Dir->Audio) { Dir->Audio->PlayOnce(N, Vol); } }, true); }
	void Show(USceneComponent* C, float T, bool bOn) { TWeakObjectPtr<USceneComponent> W = C; MoCue(S, T, [W, bOn]() { if (W.IsValid()) { W->SetVisibility(bOn, true); } }); }

	/** Puts it all on the clock. bDark: it ends in black. */
	void Finish(float Length, float Out = 0.f)
	{
		S.Length = Length;
		TWeakObjectPtr<USceneComponent> Deck = D.SeqNamed.FindRef(TEXT("deck")), Crank = D.SeqNamed.FindRef(TEXT("crank"));
		TWeakObjectPtr<USceneComponent> Car = bCarries && Way->Num() ? D.CarRoot.Get() : nullptr;
		const TFunction<float(float)> A = Up(), H = Turned();
		const TSharedPtr<TArray<FPose>> Path = Way;
		const FVector Zero = O;
		const TFunction<void(float)> Was = S.Tick;
		const TFunction<void(float)> Move = [Deck, Crank, Car, A, H, Path, Zero, Was, Length](float Now)
		{
			const float T = FMath::Min(Now, Length); // while the last words are said it stays as the page behind them has it
			if (Was) { Was(T); }
			const float Deg = A(T);
			if (Deck.IsValid()) { Deck->SetWorldLocationAndRotation(Zero + FVector(-Rolled(Deg), 0, 0), FRotator(Deg, 0, 0)); }
			if (Crank.IsValid()) { Crank->SetWorldRotation(FRotator(-FRotator::NormalizeAxis(H(T)), 0, 0)); }
			if (!Car.IsValid() || !Path->Num()) { return; }
			const float F = FMath::Clamp(T * Rate, 0.f, (float)(Path->Num() - 1));
			const int32 i = FMath::FloorToInt32(F), k = FMath::Min(i + 1, Path->Num() - 1);
			const FPose& P = (*Path)[i]; const FPose& Q = (*Path)[k];
			Car->SetWorldLocationAndRotation(Zero + P.At + (Q.At - P.At) * (F - i), P.Rot + (Q.Rot - P.Rot) * (F - i));
		};
		S.Tick = Move;
		MoCue(S, 0.f, [Move]() { Move(0.f); });
		MoCue(S, Length - 0.001f, [Move, Length]() { Move(Length); });
		if (bCarries && Way->Num())
		{
			const FPose P0 = CarAt(0.f), P1 = CarAt(Length);
			MoAboard(S.During, P0.At); S.During.CarTilt = P0.Rot;
			S.After.bSeated = S.After.bCar = true; S.After.CarAt = P1.At; S.After.CarYaw = (float)P1.Rot.Yaw; S.After.CarTilt = FRotator(P1.Rot.Pitch, 0, P1.Rot.Roll);
			if (bHeldOnCar)
			{
				const FTransform C(P1.Rot, P1.At);
				DiHold(S.After, C.TransformPosition(HeldEye), C.TransformPosition(HeldLook), HeldFOV, 0.05f);
			}
		}
		if (Out > 0.f) { MoFade(S, Length - Out, Length, 0.f, 1.f); } else { MoFade(S, Length - 0.02f, Length, 0.f, 0.f); }
	}

	// WRBridge.inl, below
	FMoPlayer* Waits(const FString& Mark);
	void Opening(const FString& Mark, bool bHold);
	void Ring(float T);
	void Falls(FMoPlayer* Has, bool bSlow);
	float Short(float X0, TArray<FVector2D> Speeds, float V, float Before, float After);
	void Crosses(FMoPlayer* Has, const FString& Who, const FString& Text);
	void Asks(const FString& Who, float Lasts = 3.6f);
	void Halfway(FMoPlayer* Has, const FString& Who, bool bShort, bool bAlone);
	void Jumps(const FString& ChoiceId, const FString& Text, FMoPlayer* Friend, bool bShort);
	void Behind(const FString& Text);
	void Together(const FString& Text, FMoPlayer* Friend);
	void Caught(FMoPlayer* Friend, const FString& Who, bool bChild);
	void Hurt(const FString& ChoiceId, const FString& Text, FMoPlayer* Them);
};

/** Three sounds this place has: steel that starts to move, the ferry a long way off, the teeth of the winch. */
static void BrSounds(UWRAudio* Audio)
{
	if (!Audio || Audio->HasSound(TEXT("br_groan"))) { return; }
	const auto Make = [](float Seconds, TFunctionRef<float(float)> Fn) { TArray<float> B; B.SetNumUninitialized(FMath::RoundToInt32(Seconds * MoRate)); for (int32 i = 0; i < B.Num(); ++i) { B[i] = Fn((float)i / MoRate); } return B; };
	uint32 Seed = 47;
	const auto Noise = [&Seed]() { Seed = Seed * 1664525u + 1013904223u; return ((Seed >> 8) & 0xFFFF) / 32768.f - 1.f; };
	const auto Smooth = [](float& Y, float X, float Hz) { Y += (1.f - FMath::Exp(-2.f * PI * Hz / MoRate)) * (X - Y); return Y; };
	{
		// long, low, and it does not keep its note: something this heavy sticks and gives
		float P = 0.f, N = 0.f, Y = 0.f;
		TArray<float> B = Make(5.f, [&](float T)
		{
			const float Hz = 58.f + 16.f * FMath::Sin(T * 1.3f) + 9.f * FMath::Sin(T * 3.7f + 1.f);
			P += Hz / MoRate;
			const float Stick = 0.55f + 0.45f * FMath::Sin(2.f * PI * (7.f + 3.f * FMath::Sin(T * 0.9f)) * T);
			float V = 0.f;
			for (int32 h = 1; h <= 9; ++h) { V += FMath::Sin(2.f * PI * P * h * (1.f + 0.004f * h)) / (0.5f * h + 0.6f); }
			return Smooth(Y, V * Stick + 0.5f * Smooth(N, Noise(), 400.f), 900.f) * FMath::Min(1.f, T / 0.5f) * FMath::Min(1.f, (5.f - T) / 1.6f);
		});
		Audio->Add(TEXT("br_groan"), B, 0.8f);
	}
	{
		float Y = 0.f;
		const auto Note = [](float T) { if (T < 0.f || T > 3.4f) { return 0.f; } float V = 0.f; for (int32 h = 1; h <= 6; ++h) { V += FMath::Sin(2.f * PI * 92.f * h * T) / h; } return V * FMath::Min(1.f, FMath::Min(T / 0.25f, (3.4f - T) / 0.5f)); };
		TArray<float> B = Make(7.f, [&](float T) { return Smooth(Y, 0.6f * Note(T) + 0.3f * Note(T - 0.7f) + 0.18f * Note(T - 1.9f) + 0.1f * Note(T - 3.2f), 340.f); });
		Audio->Add(TEXT("br_ferry"), B, 0.7f);
	}
	{
		float Y = 0.f;
		TArray<float> B = Make(3.2f, [&](float T) { const float U = FMath::Fmod(T, 0.2f); return Smooth(Y, Noise() * FMath::Exp(-U * 90.f) + 0.7f * FMath::Sin(2.f * PI * 610.f * U) * FMath::Exp(-U * 60.f), 2600.f); });
		Audio->Add(TEXT("br_teeth"), B, 0.5f);
	}
}

// ------------------------------------------------------------------ who waits there

namespace
{
	/** Somebody who can be waiting at the hut: the mark they come from, whose body, whether they have the pin and are against you, what they have with them. */
	struct FBrWait { const TCHAR* Mark; const TCHAR* Who; bool bWoman; bool bAgainst; const TCHAR* Has; float Size; };
	const FBrWait BrWaits[] = {
		{ TEXT("leftFed"), TEXT(""), false, false, TEXT(""), 1.f }, { TEXT("leftShut"), TEXT(""), false, true, TEXT(""), 1.f },
		{ TEXT("flareHelped"), TEXT("flareman"), false, false, TEXT("flare"), 1.f }, { TEXT("flareWronged"), TEXT("flareman"), false, true, TEXT("flare"), 1.f },
		{ TEXT("womanHelped"), TEXT("woman"), true, false, TEXT("boy"), 0.97f }, { TEXT("womanWronged"), TEXT("woman"), true, true, TEXT("coat"), 0.97f },
		{ TEXT("familyHelped"), TEXT("husband"), false, false, TEXT("sled"), 1.f }, { TEXT("familyWronged"), TEXT("husband"), false, true, TEXT("children"), 1.f },
		{ TEXT("hostHelped"), TEXT("cellarwoman"), true, false, TEXT("hatchet"), 0.97f }, { TEXT("hostWronged"), TEXT("cellarwoman"), true, true, TEXT("hatchet"), 0.97f },
		{ TEXT("townHelped"), TEXT("townsman"), false, false, TEXT("bus"), 1.02f }, { TEXT("paramedicHelped"), TEXT("north1"), true, false, TEXT("ambulance"), 0.98f },
		{ TEXT("vetHelped"), TEXT("townswoman"), true, false, TEXT("dogs"), 0.98f }, { TEXT("diggerHelped"), TEXT("roofer"), false, false, TEXT("shovel"), 1.f },
		{ TEXT("hunterHelped"), TEXT("dogman"), false, false, TEXT("snowmobile"), 1.04f }, { TEXT("hamHelped"), TEXT("clerk"), true, false, TEXT("radio"), 0.95f },
		{ TEXT("ringerHelped"), TEXT("cellarman"), false, false, TEXT("hands"), 1.05f } };
	const FBrWait* BrWaiting(const FString& Mark) { for (const FBrWait& W : BrWaits) { if (Mark == W.Mark) { return &W; } } return nullptr; }
}

/** Whoever has got here first, with what they came with. In the doorway, or on the winch if they have taken its pin. */
FMoPlayer* FWRBridge::Waits(const FString& Mark)
{
	const FBrWait* W = BrWaiting(Mark);
	if (!W) { return nullptr; }
	const FString Id = *W->Who ? FString(W->Who) : D.Game->GetMetBehind();
	if (Id.IsEmpty() || !D.WreckPeople[Id].IsObj()) { return nullptr; }
	const FString Has = W->Has;
	if (W->bAgainst) { D.Box(D.Root, O + FVector(-178, -516, 24), FVector(44, 60, 46), FLinearColor(0.05f, 0.052f, 0.056f)); } // the cover of the winch: a seat, now that it is off
	FMoPlayer* P = D.AddPlayer(true, TEXT("friend"), *Id, W->bWoman ? TEXT("stranger_female") : TEXT("stranger_male"), O + (W->bAgainst ? FVector(-168, -512, 0) : FVector(-150, -372, 0)), 90.f, MoDark, W->Size);
	const FLinearColor Dark(0.03f, 0.031f, 0.034f), Red(0.3f, 0.03f, 0.02f), White(0.72f, 0.78f, 0.86f), Wood(0.09f, 0.055f, 0.03f);
	const auto Child = [&](const TCHAR* Name, const TCHAR* Who, const FVector& Where, float Yaw, float Size, const TCHAR* Act)
	{
		if (!D.WreckPeople[Who].IsObj()) { return; }
		FMoPlayer* K = D.AddPlayer(true, Name, Who, TEXT("stranger_female"), O + Where, Yaw, FLinearColor(0.1f, 0.12f, 0.2f), Size);
		MoAct(M, *K, 0.f, Act, true, 0.f);
	};
	if (Has == TEXT("flare")) { D.HoldProp(P, FMoProp::Flare); }
	else if (Has == TEXT("boy")) { Child(TEXT("child0"), TEXT("kiddiner"), FVector(-96, -350, 0), 96.f, 0.62f, TEXT("kid_cold")); }
	else if (Has == TEXT("coat")) { D.Box(D.Root, O + FVector(-118, -560, 100), FVector(34, 26, 7), FLinearColor(0.12f, 0.2f, 0.28f), FRotator(0, 20, 0)); }
	else if (Has == TEXT("children")) { Child(TEXT("child0"), TEXT("kiddiner"), FVector(-272, -548, 4), 62.f, 0.7f, TEXT("kid_cold")); Child(TEXT("child1"), TEXT("roadkid"), FVector(-228, -602, 4), 74.f, 0.6f, TEXT("stand_dead")); D.HoldProp(P, FMoProp::Bar); }
	else if (Has == TEXT("sled"))
	{
		D.Box(D.Root, O + FVector(-276, -384, 62), FVector(52, 8, 124), Red, FRotator(0, 0, 12));
		Child(TEXT("child0"), TEXT("kiddiner"), FVector(-262, -330, 0), 78.f, 0.7f, TEXT("kid_cold")); Child(TEXT("child1"), TEXT("roadkid"), FVector(-306, -322, 0), 66.f, 0.6f, TEXT("stand_dead"));
	}
	else if (Has == TEXT("hatchet")) { D.HoldProp(P, FMoProp::Bar); }
	else if (Has == TEXT("bus")) { if (USceneComponent* V = D.AddSeqVehicle(true, TEXT("bus"), O + FVector(-1020, -640, 0), 4.f, FLinearColor(0.6f, 0.33f, 0.03f), 24.f)) { D.SeqNamed.Add(TEXT("theirs"), V); } }
	else if (Has == TEXT("ambulance")) { D.AddSeqVehicle(true, TEXT("ambulance"), O + FVector(-720, -600, 0), 8.f, FLinearColor(0.62f, 0.62f, 0.6f), 16.f); }
	else if (Has == TEXT("dogs")) { static const float Dogs[5][3] = { { -330, -350, 60 }, { -390, -300, 40 }, { -260, -340, 96 }, { 4, -350, 130 }, { -350, -250, 20 } }; for (int32 i = 0; i < 5; ++i) { D.AddDog(O + FVector(Dogs[i][0], Dogs[i][1], 0), Dogs[i][2], i % 2 == 1); } }
	else if (Has == TEXT("shovel")) { D.Box(D.Root, O + FVector(-66, -388, 70), FVector(4, 4, 130), Wood, FRotator(0, 0, 8)); D.Box(D.Root, O + FVector(-66, -378, 12), FVector(24, 3, 30), Dark, FRotator(0, 0, 8)); }
	else if (Has == TEXT("snowmobile"))
	{
		USceneComponent* G = D.AddGroup(D.Root, O + FVector(-520, -470, 0), FRotator(0, 24, 0));
		D.Box(G, FVector(-30, 0, 34), FVector(170, 46, 34), Dark); D.Box(G, FVector(52, 0, 58), FVector(90, 62, 36), Red, FRotator(-14, 0, 0)); D.Box(G, FVector(-46, 0, 62), FVector(110, 32, 16), Dark); D.Box(G, FVector(30, 0, 94), FVector(4, 50, 34), FLinearColor(0.1f, 0.12f, 0.14f), FRotator(28, 0, 0));
		for (const float Y : { -44.f, 44.f }) { D.Box(G, FVector(70, Y, 8), FVector(130, 13, 6), Dark); }
	}
	else if (Has == TEXT("radio")) { D.Box(P->Fig.Get(), FVector(-24, 0, 124), FVector(16, 34, 42), FLinearColor(0.05f, 0.06f, 0.045f)); D.Box(P->Fig.Get(), FVector(-22, 14, 176), FVector(1.4f, 1.4f, 70), Dark); }
	return P;
}

/** The place of the choice: round the doorway, everybody it concerns, the deck standing over them. */
void FWRBridge::Ring(float T) { Keep(T, FVector(-270, 306, 150), FVector(-136, -300, 140), 62.f); }

void FWRBridge::Opening(const FString& Mark, bool bHold)
{
	S.Name = bHold ? TEXT("the pin is back") : TEXT("the last bridge");
	BrSounds(D.Audio);
	Build();
	bCarries = false;
	TurnEnd = 0.f; First = Rest; // it is up
	FMoPlayer* Friend = Waits(Mark);
	const FBrWait* Wait = BrWaiting(Mark);
	const bool bAgainst = Friend && Wait->bAgainst;
	TArray<FString> All = Party; All.Insert(TEXT("player"), 0);
	static const float Spots[8][3] = { { -96, -196, -118 }, { -252, -226, -52 }, { -92, -306, 188 }, { -338, -150, -14 }, { -392, -214, -28 }, { -118, -62, -95 }, { -404, -126, -46 }, { -330, -52, -62 } };
	if (bHold)
	{
		// the same people a moment later. Whoever gave it back stands by the wall now
		S.Length = 6.4f;
		for (int32 i = 0; i < All.Num(); ++i) { Put(All[i], 0.f, Spots[i % 8][0], Spots[i % 8][1], Spots[i % 8][2]); }
		if (Friend) { Set(*Friend, 0.f, -286, -330, 62.f, TEXT("stand_dead")); }
		if (FMoPlayer* You = M.Player(TEXT("player"))) { Set(*You, 0.f, Weight - 12, Bar, 0.f, TEXT("winch_calm")); MoPlace(*You, 2.6f, At(-146, -384), 82.f); MoGo(*You, 2.62f, { At(-132, -290), At(-96, -196) }, 104.f); MoFace(*You, 5.f, -118.f, 0.9f); } // out to the others
		Hut(0.f);
		Ring(2.6f);
		MoFade(S, 0.f, 0.5f, 1.f, 0.f);
		Finish(6.4f);
		return;
	}

	// they leave the car on the road and walk up to it. It does not get smaller
	S.Length = 15.2f;
	static const float From[8][2] = { { -590, -64 }, { -690, -226 }, { -600, -150 }, { -760, -170 }, { -800, -250 }, { -610, 20 }, { -850, -190 }, { -880, -290 } }; // clear of the car, and of each other on the way
	for (int32 i = 0; i < All.Num(); ++i)
	{
		FMoPlayer* P = Put(All[i], 0.f, From[i % 8][0], From[i % 8][1], -12.f);
		if (!P) { continue; }
		const float T = 0.3f + 0.22f * i;
		MoGo(*P, T, { At(Spots[i % 8][0] - 60, Spots[i % 8][1] + 24), At(Spots[i % 8][0], Spots[i % 8][1]) }, 112.f + 4.f * (i % 3));
		MoPlace(*P, 5.6f, At(Spots[i % 8][0], Spots[i % 8][1]), Spots[i % 8][2]);
	}
	if (Friend)
	{
		if (bAgainst)
		{
			// on the winch, in no hurry; the pin is in their hand
			Set(*Friend, 0.f, -176, -498, 96.f, TEXT("sit_post"));
			USceneComponent* Lap = D.Box(Friend->Fig.Get(), FVector(17, 9, 66), FVector(2.4f, 16, 2.4f), FLinearColor(0.3f, 0.3f, 0.31f));
			// and then in the doorway, with it in their hand: whoever chooses has to see whom it is about
			USceneComponent* Held = D.Box(Friend->Fig.Get(), FVector(12, 23, 88), FVector(2.4f, 2.4f, 16), FLinearColor(0.3f, 0.3f, 0.31f));
			Show(Held, 0.f, false); Show(Lap, 11.6f, false); Show(Held, 11.6f, true);
			MoPlace(*Friend, 11.6f, At(-146, -386), 98.f); MoAct(M, *Friend, 11.6f, TEXT("stand_dead"), true, 0.f);
			if (FMoPlayer* Kid = M.Player(TEXT("child0"))) { MoPlace(*Kid, 11.6f, At(-200, -342), 84.f); MoAct(M, *Kid, 11.6f, TEXT("kid_cold"), true, 0.f); }
			if (FMoPlayer* Kid = M.Player(TEXT("child1"))) { MoPlace(*Kid, 11.6f, At(-238, -318), 70.f); MoAct(M, *Kid, 11.6f, TEXT("stand_dead"), true, 0.f); }
		}
		else if (FString(Wait->Has) == TEXT("snowmobile")) { Set(*Friend, 0.f, -150, -378, 90.f, TEXT("sit_post")); }
		else if (FString(Wait->Has) == TEXT("flare")) { Set(*Friend, 0.f, -148, -376, 118.f, TEXT("flare_wave")); MoAct(M, *Friend, 10.4f, TEXT("flare_low"), true, 0.5f); }
		else if (Mark == TEXT("leftFed") || FString(Wait->Has) == TEXT("bus")) { Set(*Friend, 0.f, -144, -374, 104.f, TEXT("sit_post")); MoAct(M, *Friend, 6.4f, TEXT("stand_up_at"), true, 0.6f); }
		else { Set(*Friend, 0.f, -148, -376, 100.f); MoAct(M, *Friend, 6.4f, TEXT("one_hand"), false, 0.4f); }
	}
	Still(0.f, FVector(-1010, -250, 118), FVector(120, 40, 330), 60.f); // behind them, low: what they are walking up to
	if (bAgainst && FString(Wait->Has) == TEXT("children")) { Still(5.6f, FVector(-78, -424, 164), FVector(-226, -504, 104), 72.f); } else if (bAgainst) { Still(5.6f, FVector(-128, -236, 128), FVector(-172, -500, 84), 44.f); } else { Hut(5.6f); }
	Still(8.6f, FVector(-40, -760, 196), FVector(1560, -13200, 330), 34.f); // across the water, where the horn comes from
	Ring(11.6f);
	Sound(0.4f, TEXT("br_groan"), 0.3f);
	Sound(8.9f, TEXT("br_ferry"), 0.8f);
	MoFade(S, 0.f, 1.f, 1.f, 0.f);
	Finish(15.2f);
}

// ------------------------------------------------------------------ the car does not get over

/**
 * Drives so that the front wheels just touch the far side and no more: it slows down on the last stretch, and by then the
 * handle has been let go. Before: so long before the touch. After: how much there still is to see. Returns when they touch.
 */
float FWRBridge::Short(float X0, TArray<FVector2D> Speeds, float V, float Before, float After)
{
	Go = 1.e6f;
	Drive(X0, Speeds, 20.f);
	int32 i = 0;
	while (i < Way->Num() - 1 && (*Way)[i].At.X + Fore() < Far - 0.75f * (V + 190.f)) { ++i; }
	const float Slows = i / Rate;
	Speeds.Last() = FVector2D(Slows, V); Speeds.Add(FVector2D(Slows + 1.4, 190)); Speeds.Add(FVector2D(90, 190));
	Drive(X0, Speeds, 22.f);
	const float Reach = Touch;
	Go = Reach - Before;
	Drive(X0, Speeds, Reach + After, Far + 44.f);
	return Reach;
}

/** The front wheels touch the far side, and then the deck takes it. */
void FWRBridge::Falls(FMoPlayer* Has, bool bSlow)
{
	if (!Has) { return; }
	TurnEnd = 4.8f; First = 24.f; Pull = 0.42f; Fastest = 7.f; Stop = 46.f;
	const float V = bSlow ? 300.f : 400.f, After = 8.8f;
	const float Reach = Short(Ready(), Sets(V), V, bSlow ? 1.6f : 1.1f, After);
	Holds(*Has, TEXT("winch_torn"));
	Lowers();
	Window(Go - 1.2f, 40.f);
	Joint(Reach, Go + 0.6f);
	Ahead(Reach + 2.4f, true); // the bonnet lifts, very slowly
	Sound(0.2f, TEXT("br_teeth"), 0.5f); Sound(0.4f, TEXT("br_groan"), 0.8f); Sound(Go + 0.1f, TEXT("br_groan"), 0.9f); Sound(Reach + 0.5f, TEXT("mo_spin"), 0.6f);
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	Finish(Reach + After);
}

// ------------------------------------------------------------------ the car gets over, and somebody does not

/** In the car, before anything else: whoever has been told to get out looks from one to the other. Nobody looks back. */
void FWRBridge::Asks(const FString& Who, float Lasts)
{
	Begin = Lasts; TurnEnd += Begin;
	if (Party.Num()) { Rides(Party[0], Party.Num() + 1, 1.e6f); } // the seat in front is theirs for this: it is their face we have to see
	Rides(Who, 1, Begin, TEXT("ride_ask"));
	Faces(0.f);
}

/** They hold it until everybody else is on the other side. */
void FWRBridge::Crosses(FMoPlayer* Has, const FString& Who, const FString& Text)
{
	const bool bRuns = Text.Contains(TEXT("hold of a sleeve")), bKeeps = Text.Contains(TEXT("lose sight of the hut")), bWaves = Text.Contains(TEXT("raises a hand"));
	if (!Has) { return; }
	Pull = 0.16f; Fastest = 5.f; TurnEnd = 4.8f; First = 24.f;
	if (bKeeps) { Asks(Who, 6.8f); } // there is time to say something, and nobody does
	const float V = bRuns || bWaves ? 420.f : 280.f, Under0 = TurnEnd + 1.1f;
	TArray<FVector2D> Speeds = Sets(V);
	Drive(Ready(), Speeds, 24.f);
	const float Out = Over; // the back wheels are over
	if (bRuns)
	{
		// lets go, runs, and the edge is a yard up. Somebody has hold of a sleeve
		Go = Out + 0.2f;
		Speeds.Last() = FVector2D(Out + 0.4, V); Speeds.Add(FVector2D(Out + 1.8, 0));
		Drive(Ready(), Speeds, Out + 16.f);
		const TFunction<float(float)> A = Up();
		const float Lane = -150.f;
		Holds(*Has, TEXT("winch_let_go"));
		// out of the doorway on a cut, already running
		const float Cut = Go + 0.9f;
		MoPlace(*Has, Cut, At(-120, -330), 40.f);
		float Off = 0.f, Land = 0.f;
		RunAndJump(*Has, Cut + 0.02f, { At(-20, -200), At(140, Lane) }, Lane, 430.f, Far + 6, Off, Land);
		// short: over the edge with the arms, the rest of them in the air
		const float Catch = Off + 0.34f, Pulled = Catch + 3.4f;
		const TFunction<float(float, const FVector2D&)> Ran = Has->Lift;
		const float High = TipZ(A(Off));
		Has->Lift = [Ran, Off, Catch, Pulled, High](float T, const FVector2D& Pos)
		{
			if (T < Off) { return Ran(T, Pos); }
			if (T < Catch) { const float K = (T - Off) / (Catch - Off); return FMath::Lerp(High, -100.f, K * K * 0.75f + K * 0.25f); }
			return FMath::Lerp(-100.f, -58.f, MoEase((T - Catch - 1.2f) / (Pulled - Catch - 1.2f))); // a sleeve, then an arm, then the rest
		};
		MoPlace(*Has, Catch, At(Far - 32, Lane), 0.f); MoAct(M, *Has, Catch, TEXT("cling"), true, 0.f);
		// you drove; you are at the edge before they jump: out of the car, back along the road
		if (FMoPlayer* You = Put(TEXT("player"), 0.f, 2600, -900, 180.f)) { Rides(TEXT("player"), 0, Cut, TEXT("wheel")); Below(*You, Cut, Off - 0.9f); MoPlace(*You, Off - 0.9f, At(Far + 56, Lane + 2), 180.f); MoAct(M, *You, Off - 0.9f, TEXT("reach_out"), true, 0.f); MoPlace(*You, Catch, At(Far + 50, Lane + 2), 180.f); MoAct(M, *You, Catch, TEXT("haul"), true, 0.f); }
		Lowers();
		Hut(Go - 0.9f);
		Still(Cut, FVector(150, 170, 116), FVector(-60, -260, 96), 54.f); // out of the door towards us
		Still(Cut + 1.5f, FVector(1720, 250, 118), FVector(940, -140, 104), 48.f); // the edge climbs, and they are still on it
		Keep(Catch, FVector(1668, 132, 96), FVector(Far + 4, Lane, 76), 52.f); // and this is where it stays: a sleeve, and then an arm
		Sound(0.2f, TEXT("br_teeth"), 0.5f); Sound(0.4f, TEXT("br_groan"), 0.8f); Sound(Go + 0.1f, TEXT("br_groan"), 0.9f); Sound(Catch, TEXT("crash"), 0.2f);
		MoFade(S, 0.f, 0.5f, 1.f, 0.f);
		Finish(Pulled + 1.4f);
		return;
	}
	if (!bKeeps) { Go = Out + (bWaves ? 3.8f : 1.f); Pull = 0.5f; Fastest = 9.f; }
	if (!bKeeps) { Speeds.Last() = FVector2D(Out + 0.6, V); Speeds.Add(FVector2D(Out + 2.2, bWaves ? 0 : 170)); }
	const float End = Out + (bKeeps ? 8.f : bWaves ? 14.8f : 11.f);
	Drive(Ready(), Speeds, End);
	Holds(*Has, bKeeps ? nullptr : TEXT("winch_let_go"), Bar);
	if (bKeeps)
	{
		// not a word. The light of the hut in the rear window, and somebody still in it
		Lowers();
		Window(Under0 + 2.f, 34.f);
		Side(Under0 + 4.6f);
		Behind(Out + 1.2f, true, 26.f);
	}
	else if (bWaves)
	{
		// the deck goes up between them, and they come out to the edge
		const float There = Go + 4.4f;
		const float Walks = Go + 0.7f;
		MoPlace(*Has, Walks, At(-160, -470), 70.f); MoGo(*Has, Walks + 0.5f, { At(-146, -380), At(-100, -362) }, 105.f); MoAct(M, *Has, Walks + 2.2f, TEXT("stand_dead"), true, 0.4f);
		MoPlace(*Has, There - 0.4f, At(-34, -424), 2.f);
		MoAct(M, *Has, There + 0.6f, TEXT("one_hand"), false, 0.4f);
		if (FMoPlayer* You = Put(TEXT("player"), 0.f, 2600, -900, 180.f)) { Rides(TEXT("player"), 0, Walks, TEXT("wheel")); MoPlace(*You, Walks, At(Far + 420, -270), 208.f); MoGo(*You, Walks + 0.02f, { At(Far + 190, -424) }, 170.f); MoAct(M, *You, Walks + 1.8f, TEXT("stand_dead"), true, 0.4f); }
		Lowers();
		Window(Out + 2.f, 34.f); // still holding it. And then not
		Still(Walks, FVector(1950, -300, 150), FVector(1180, -420, 200), 56.f); // it comes up in front of you
		Keep(There - 0.4f, FVector(1920, -372, 158), FVector(-34, -376, 168), 27.f);
		Sound(There + 3.f, TEXT("br_ferry"), 0.7f);
	}
	else
	{
		// at walking pace, and nobody in the car looks at anybody
		MoPlace(*Has, Out + 2.2f, At(-40, -424), 0.f); MoAct(M, *Has, Out + 2.2f, TEXT("wave"), true, 0.f);
		Lowers();
		Window(Under0 + 3.6f, 34.f);
		Behind(Out + 2.2f, false, 30.f);
		Faces(Out + 6.f, true);
	}
	Sound(Begin + 0.2f, TEXT("br_teeth"), 0.5f); Sound(Begin + 0.4f, TEXT("br_groan"), 0.8f);
	if (Go < 1.e5f) { Sound(Go + 0.2f, TEXT("br_groan"), 0.8f); }
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	Finish(End);
}

/** They let you get half way. Then they take their hands off it. */
void FWRBridge::Halfway(FMoPlayer* Has, const FString& Who, bool bShort, bool bAlone)
{
	if (!Has) { return; }
	TurnEnd = 4.8f; First = 24.f; Pull = 1.3f; Fastest = 9.f;
	Asks(Who);
	const float V = 300.f;
	TArray<FVector2D> Speeds = Sets(V);
	Drive(Ready(), Speeds, 20.f);
	int32 i = 0; while (i < Way->Num() - 1 && (*Way)[i].At.X < 620.f) { ++i; }
	const float Mid = i / Rate;
	Speeds.Last() = FVector2D(Mid + 0.5, V);
	if (bShort) { Pull = 1.2f; Fastest = 7.f; Stop = 48.f; Speeds.Add(FVector2D(Mid + 1.2, 380)); Speeds.Add(FVector2D(90, 380)); }
	else { Speeds.Add(FVector2D(Mid + 1.2, 760)); Speeds.Add(FVector2D(Mid + 2.0, 760)); Speeds.Add(FVector2D(Mid + 3.4, 0)); }
	Go = Mid;
	const float End = Mid + (bShort ? 10.4f : 9.4f);
	Drive(Ready(), Speeds, End, bShort ? Far + 30.f : 1.e6f, !bShort, Aside(), Askew());
	const float Hit = Down < 1.e5f ? Down : FMath::Min(Touch, Mid + 3.f);
	if (!bShort && !bAlone)
	{
		// with us until it hits. What is left afterwards is an empty place on the side of the rail
		const FString Dies = Dead(Who);
		if (FMoPlayer* P = Put(Dies, 0.f, 0, -2000, 0.f)) { Rides(Dies, Party.Num() + 2, Hit + 0.9f); Stays(*P, Dies, Hit + 0.9f); }
	}
	Holds(*Has, TEXT("winch_let_go"), Bar, TEXT("winch_calm"));
	Lowers();
	Window(Mid - 1.5f, 29.f, 160.f); // quite calm
	Edge(Mid + 1.f);
	if (bShort) { Ahead(FMath::Min(Touch, Mid + 3.f) + 1.4f, true); }
	else
	{
		const FVector Car = CarAt(End).At;
		Lands(FMath::Min(Hit - 0.15f, Mid + 2.2f), true);
		Slides(Hit + 0.35f, Car);
		Rail(Hit + 0.85f, Car);
		Beside(Hit + 2.f, Car);
		Sound(Hit, TEXT("crash"), 0.7f); Sound(Hit + 0.9f, TEXT("crash"), 1.f);
	}
	Sound(Begin + 0.2f, TEXT("br_teeth"), 0.5f); Sound(Begin + 0.4f, TEXT("br_groan"), 0.8f); Sound(Mid + 0.1f, TEXT("br_groan"), 1.f);
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	Finish(End);
}

// ------------------------------------------------------------------ over the gap

/** The handle is wedged, or jammed with the jack, and the car goes for it. bShort: and does not get there. */
void FWRBridge::Jumps(const FString& ChoiceId, const FString& Text, FMoPlayer* Friend, bool bShort)
{
	const bool bJam = ChoiceId == TEXT("jam"), bSlow = !bShort && Text.Contains(TEXT("front wheels make it")), bCrooked = Text.Contains(TEXT("crooked")), bPulled = Text.Contains(TEXT("pulls the jack out"));
	const float Set0 = bJam ? 3.4f : 3.8f, Seated = Set0 + 1.2f; // out of the hut; and in the car, before it moves
	TurnEnd = 0.f; First = 0.f; Pull = 0.9f; Fastest = 7.f;
	const float Waits0 = bJam && Friend && !bPulled ? 1.1f : 0.1f; // there is somebody at the window
	const float V = bShort ? 620.f : bSlow ? 420.f : 900.f, X0 = -1500.f, Deg = bSlow ? 3.2f : 7.5f;
	if (bSlow) { bClaws = true; Pull = 0.55f; Fastest = 4.f; Roll = Rear() - Back + 20.f; }
	TArray<FVector2D> Speeds = { FVector2D(0, 0), FVector2D(Seated + Waits0, 0), FVector2D(Seated + Waits0 + 2.8, V), FVector2D(90, V) };
	float Hit, End;
	if (bShort)
	{
		Pull = 0.42f; Stop = 46.f;
		Hit = Short(X0, Speeds, V, 1.2f, 8.8f);
		End = Hit + 8.8f;
	}
	else
	{
		Leap(X0, Speeds, 18.f, Deg);
		Hit = Down < 1.e5f ? Down : Touch;
		Speeds.Last() = FVector2D(Hit + 0.15, V); Speeds.Add(FVector2D(Hit + (bCrooked ? 1.5 : 2.1), 0));
		End = Hit + 7.8f;
		Leap(X0, Speeds, bSlow ? End + 6.f : End, Deg, bCrooked, Aside(), Askew());
		if (bSlow) { End = Climbs + 6.f; }
	}

	// the wedge: driven in by the player, on their knees at the handle. The jack is red
	USceneComponent* Wedge = D.AddGroup(D.Root, O + FVector(Weight + 66, Bar + 8, 74));
	if (bJam) { D.Box(Wedge, FVector(0, 0, -30), FVector(14, 14, 84), FLinearColor(0.3f, 0.03f, 0.02f)); D.Box(Wedge, FVector(0, 0, -72), FVector(30, 24, 6), FLinearColor(0.03f, 0.03f, 0.034f)); }
	else { D.Box(Wedge, FVector(0, 0, 6), FVector(12, 34, 30), FLinearColor(0.22f, 0.13f, 0.06f), FRotator(24, 0, 0)); }
	if (FMoPlayer* You = Put(TEXT("player"), 0.f, Weight + 4, Bar - 2, 0.f, bJam ? TEXT("winch_hold") : TEXT("kneel_work")))
	{
		if (bJam) { MoAct(M, *You, 1.f, TEXT("kneel_work"), true, 0.4f); }
		// out of the hut; and then they are at the wheel, and the door shuts
		MoPlace(*You, Set0 - 1.4f, At(-168, -372), 150.f);
		MoGo(*You, Set0 - 1.38f, { At(-196, -286), At(-420, -190), At(-1300, -160) }, 440.f, true);
		You->Until = Set0;
	}
	if (bCrooked)
	{
		const FString Dies = Dead(); // with us until it hits
		if (FMoPlayer* P = Put(Dies, 0.f, 0, -2000, 0.f)) { Rides(Dies, Party.Num() + 1, Hit + 0.9f); Stays(*P, Dies, Hit + 0.9f); }
	}
	if (FMoPlayer* Kid = bJam ? M.Player(TEXT("child0")) : nullptr) { MoPlace(*Kid, Set0 - 1.4f, At(-306, -350), 40.f); MoAct(M, *Kid, Set0 - 1.4f, TEXT("kid_cold"), true, 0.f); } // out of your way
	Hut(0.f);
	Still(Set0 - 1.4f, FVector(-560, 60, 126), FVector(-160, -330, 100), 56.f);
	Faces(Set0);
	const float Insert = Go - 0.7f; // the handle
	if (Friend)
	{
		if (bJam)
		{
			Set(*Friend, 0.f, -262, -474, -30.f, TEXT("reel")); Friend->Keys.Last().Rate = 0.8f; // too late at the handle
			MoPlace(*Friend, Set0 - 1.4f, At(-128, -386), 118.f);
			if (bPulled) { MoFace(*Friend, Set0 - 0.9f, 262.f, 0.8f); MoPlace(*Friend, Insert - 0.1f, At(Weight - 6, Bar + 4), 0.f); MoAct(M, *Friend, Insert - 0.1f, TEXT("pick_up"), true, 0.f, 1.5f); } // looks after you, and turns back in
			else
			{
				// after you, and at the window as you drive off
				MoGo(*Friend, Set0 - 0.8f, { At(-190, -290), At(-420, -200) }, 420.f, true);
				const double X = X0 + Seat.X + (bTall ? 125. : 72.), Y = bTall ? -172. : -150.;
				MoPlace(*Friend, Seated, At(X + 74, Y - 84), 228.f); MoGo(*Friend, Seated + 0.02f, { At(X, Y) }, 330.f, true);
				MoFace(*Friend, Seated + 0.32f, 90.f, 0.22f);
				MoAct(M, *Friend, Seated + 0.4f, TEXT("slap_glass"), true, 0.12f);
			}
		}
		else { Set(*Friend, 0.f, -286, -330, 40.f, TEXT("stand_dead")); MoFace(*Friend, Set0 + 1.6f, 14.f, 1.f); }
	}
	if (bJam && Friend && !bPulled) { Pane(Seated, X0 + Seat.X); }
	else { Still(Seated, FVector(X0 + Front + 300, bTall ? 620 : 470, bTall ? 150 : 118), FVector(X0 + Front - 30, 0, bTall ? 170 : 92), 58.f); }
	const auto Handle = [this, bPulled](float T) { Still(T, bPulled ? FVector(-316, -424, 172) : FVector(-250, -440, 128), bPulled ? FVector(-96, -520, 100) : FVector(-104, -524, 78), bPulled ? 58.f : 42.f); };
	if (bShort) { Ahead(FMath::Min(Seated + 1.9f, Insert - 1.5f)); Handle(Insert); Joint(Hit, Go + 0.6f); Ahead(Hit + 2.4f, true); }
	else
	{
		// it is let go while we are still on this side of it: the far end has begun to lift when we see it again
		if (Insert > Seated + 2.9f) { Ahead(Seated + 1.9f); }
		Handle(FMath::Max(Insert, Seated + 1.5f)); Ahead(FMath::Max(Insert, Seated + 1.5f) + 1.3f); Lands(FMath::Max(Leaves - 0.4f, Seated + 4.2f), bCrooked);
	}
	MoSlide(S, Wedge, Go - 0.12f, Go + 0.3f, O + FVector(Weight + 66, Bar + 8, 74), O + FVector(Weight + 20, Bar + 40, bJam ? 78 : 12), FRotator::ZeroRotator, FRotator(60, 40, 0));
	Sound(Set0 + 0.15f, TEXT("door"), 0.9f); Sound(Seated, TEXT("mo_spin"), 0.5f); Sound(Go, TEXT("br_groan"), 0.9f);
	if (bJam && Friend && !bPulled) { Sound(Seated + 0.6f, TEXT("mo_knock"), 0.9f); }
	if (bShort) { Sound(Hit + 0.5f, TEXT("mo_spin"), 0.6f); }
	else
	{
		const FVector Car = CarAt(End).At;
		Sound(Hit, TEXT("crash"), 1.f);
		if (bCrooked) { Slides(Hit + 0.35f, Car); Rail(Hit + 0.85f, Car); Beside(Hit + 2.f, Car); Sound(Hit + 0.9f, TEXT("crash"), 1.f); Sound(Hit + 3.4f, TEXT("br_ferry"), 0.6f); }
		else if (bSlow) { Claws(Drops - 0.55f); Sound(Drops - 0.1f, TEXT("crash"), 0.8f); Sound(Drops + 0.5f, TEXT("mo_spin"), 0.7f); }
		if (bCrooked) {}
		else if (bTall) { Keep(bSlow ? Climbs + 0.5f : Hit + 1.1f, Car + FVector(Front + 360, 340, 270), Car + FVector(390, 0, 236), 46.f); }
		else { Keep(bSlow ? Climbs + 0.5f : Hit + 1.1f, Car + FVector(Front + 420, 170, 142), Car + FVector(-60, -50, 120), 44.f); }
	}
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	Finish(End);
}

// ------------------------------------------------------------------ you have the handle

void FWRBridge::Behind(const FString& Text)
{
	FMoPlayer* You = D.BorrowPlayer(TEXT("player"));
	if (!You) { return; }
	const bool bJump = Text.Contains(TEXT("You both jump")), bWall = Text.Contains(TEXT("wall of the hut")), bWave = Text.Contains(TEXT("wave them on"));
	const FString Back0 = bJump || bWall || bWave ? Actor() : FString();
	const FString Drives = Other(Back0);
	Wheel(Drives);
	Pull = 0.16f; Fastest = 5.f; TurnEnd = 4.8f; First = 24.f;
	TArray<FVector2D> Speeds = Sets(400.f);
	Drive(Ready(), Speeds, 18.f);
	const float Out = Over, Stops = Out + 2.f;
	if (bJump || bWall || bWave) { Speeds.Last() = FVector2D(Out + 0.5, 400); Speeds.Add(FVector2D(Stops, 0)); Drive(Ready(), Speeds, Stops + 2.f); }
	const int32 Sat = Drives.IsEmpty() ? 0 : SeatOf(Back0); // alone with you: then they drove
	const auto Lights = [&](float T) { Still(T, FVector(-150, -300, 156), FVector(1500, -30, 120), 34.f); }; // past the hut, over the deck: two red lights
	Lowers();
	Lights(Out - 0.2f);
	if (bJump || bWall)
	{
		FMoPlayer* Comes = Put(Back0, 0.f, 3600, -900, 180.f);
		if (!Comes) { return; }
		const float Runs = Stops + 0.4f;
		Rides(Back0, Sat, Runs, Sat ? TEXT("ride") : TEXT("wheel"));
		// back over the deck, straight at us
		const float Lane = -120.f, Side0 = bTall ? -236.f : -152.f;
		const float Nose = (float)CarAt(Stops + 0.5f).At.X + Front + 46.f, Tail = Nose - Front + Back - 60.f;
		MoPlace(*Comes, Runs, At(Nose, -30), 180.f); // on the far side of the car, where the door is; we see them come round it
		TArray<FVector2D> Path = { At(Nose - 10, Side0), At(Tail, Side0), At(Far - 60, Lane), At(60, Lane), At(-96, -300), At(-150, -384) };
		if (bWall) { Path.Add(At(-196, -452)); }
		MoGo(*Comes, Runs + 0.02f, Path, 480.f, true);
		Still(Runs, FVector(Tail - 360, -400, 96), FVector(Tail + 130, -80, bTall ? 150 : 104), 54.f); // round the back of it, and past us
		Lights(Runs + (bTall ? 2.1f : 1.5f));
		const float In = MoArrive(Runs + 0.02f, At(Nose, -30), Path, 480.f) - 0.3f;
		if (bWall)
		{
			Go = In + 0.2f; Pull = 1.1f; Fastest = 9.f;
			Drive(Ready(), Speeds, In + 14.f);
			Holds(*You, TEXT("winch_torn"));
			const float Late = In + 2.3f, Sits = Late + 3.2f;
			// the two of them at the edge; it is as high as a house
			MoPlace(*You, Late, At(-64, -208), 8.f); MoAct(M, *You, Late, TEXT("stand_dead"), true, 0.f);
			MoPlace(*Comes, Late, At(-120, -128), 6.f); MoAct(M, *Comes, Late, TEXT("stand_dead"), true, 0.f);
			MoPlace(*You, Sits, At(-128, -336), 168.f); MoAct(M, *You, Sits, TEXT("stand_dead"), true, 0.f);
			MoPlace(*Comes, Sits, At(-216, -346), 84.f); MoAct(M, *Comes, Sits, TEXT("ground_sit"), true, 0.f);
			MoAct(M, *Comes, Sits + 1.2f, TEXT("ground_turn"), true, 0.5f);
			Hut(In - 0.9f);
			Still(Late, FVector(-520, -40, 128), FVector(120, -130, 236), 56.f);
			Keep(Sits, FVector(-330, 6, 124), FVector(-184, -346, 116), 56.f);
			Sound(Go + 0.1f, TEXT("br_groan"), 1.f);
			MoFade(S, 0.f, 0.5f, 1.f, 0.f);
			Finish(Sits + 4.6f);
			return;
		}
		// a fist in the collar, and out, and over
		Go = In + 1.3f; Pull = 0.2f; Fastest = 5.f;
		Holds(*You, TEXT("winch_let_go"));
		MoPlace(*Comes, In, At(Weight - 74, Bar + 8), 0.f); MoAct(M, *Comes, In, TEXT("collar"), true, 0.f);
		const float Cut = Go + 0.7f;
		float Off1 = 0.f, Land1 = 0.f, Off2 = 0.f, Land2 = 0.f;
		MoPlace(*You, Cut, At(-96, -300), 40.f); RunAndJump(*You, Cut + 0.02f, { At(-10, -190), At(150, -170) }, -170, 440.f, Far + 160, Off1, Land1);
		MoPlace(*Comes, Cut, At(-140, -346), 40.f); RunAndJump(*Comes, Cut + 0.02f, { At(-40, -170), At(130, -90) }, -90, 440.f, Far + 128, Off2, Land2);
		MoAct(M, *You, Land1 - 0.02f, TEXT("land_arm"), true, 0.1f); MoAct(M, *Comes, Land2 - 0.02f, TEXT("land_arm"), true, 0.1f, 1.f, true);
		Drive(Ready(), Speeds, Land2 + 5.f);
		Hut(In);
		Still(Cut, FVector(150, 170, 116), FVector(-60, -260, 96), 54.f);
		Still(Cut + 1.4f, FVector(1760, 300, 90), FVector(1180, -140, 110), 56.f);
		Still(FMath::Min(Off1, Off2) + 0.05f, FVector(1860, 300, 92), FVector(Far + 60, -110, 90), 58.f);
		SatUp(FMath::Max(Land1, Land2) + 1.2f, *You, *Comes, -128., true);
		Sound(Go + 0.1f, TEXT("br_groan"), 0.9f); Sound(Land1, TEXT("crash"), 0.25f);
		MoFade(S, 0.f, 0.5f, 1.f, 0.f);
		Finish(FMath::Max(Land1, Land2) + 5.f);
		return;
	}
	if (bWave)
	{
		// somebody in the red light, looking back. It is already too high
		Go = Stops + 1.6f; Pull = 0.7f; Fastest = 6.f;
		const float Goes = Go + 7.4f, End = Goes + 4.f;
		Speeds.Add(FVector2D(Goes, 0)); Speeds.Add(FVector2D(Goes + 2.5, 420));
		Drive(Ready(), Speeds, End);
		Holds(*You, TEXT("winch_let_go"));
		if (FMoPlayer* Looks = Put(Back0, 0.f, 3600, -900, 180.f))
		{
			const float X = (float)CarAt(Stops + 0.5f).At.X + Back - 64.f, Runs = Stops + 0.4f, Side0 = bTall ? -236.f : -152.f;
			Rides(Back0, Sat, Runs, Sat ? TEXT("ride") : TEXT("wheel"));
			const TArray<FVector2D> Path = { At(X + 20, Side0), At(X, -36) };
			MoPlace(*Looks, Runs, At(X + (bTall ? 420 : 210), Side0), 180.f); MoGo(*Looks, Runs + 0.02f, Path, bTall ? 240.f : 190.f);
			const float There = MoArrive(Runs + 0.02f, At(X + (bTall ? 420 : 210), Side0), Path, bTall ? 240.f : 190.f);
			MoFace(*Looks, There, 180.f, 0.5f); MoAct(M, *Looks, There + 0.1f, TEXT("stand_dead"), true, 0.4f);
			Looks->Until = Goes - 0.05f;
			Still(Runs, FVector(1470, -330, 140), FVector(X + 50, -60, 118), 52.f); // round the back of the car, and stops there
		}
		const float Edge0 = Go + 1.6f;
		MoPlace(*You, Edge0, At(-112, -368), 2.f); MoAct(M, *You, Edge0 + 0.02f, TEXT("wave"), true, 0.f);
		Still(Edge0, FVector(-300, -210, 146), FVector(120, -420, 178), 56.f);
		Keep(Goes, FVector(-420, -120, 150), FVector(120, -400, 178), 54.f);
		MoAct(M, *You, Goes - 0.1f, TEXT("stand_dead"), true, 0.5f);
		Sound(Go + 0.1f, TEXT("br_groan"), 0.8f);
		MoFade(S, 0.f, 0.5f, 1.f, 0.f);
		Finish(End);
		return;
	}
	// you had thought they might stop
	Go = Out + 5.4f; Pull = 0.25f; Fastest = 3.4f; Stop = 40.f;
	const float End = Go + 8.6f;
	Drive(Ready(), Speeds, End);
	Holds(*You, TEXT("winch_let_go"));
	Window(Out + 3.4f, 32.f);
	MoPlace(*You, Go + 2.4f, At(-38, -426), 0.f); MoAct(M, *You, Go + 2.4f, TEXT("stand_dead"), true, 0.f);
	Keep(Go + 2.4f, FVector(250, -1290, 40), FVector(70, -400, 176), 54.f); // from down on the water: the wall of the bank, the lit window, one person, and the road standing up
	Sound(Go + 0.1f, TEXT("br_groan"), 0.7f);
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	Finish(End);
}

// ------------------------------------------------------------------ the two of you on the handle

void FWRBridge::Together(const FString& Text, FMoPlayer* Friend)
{
	FMoPlayer* You = D.BorrowPlayer(TEXT("player"));
	if (!You || !Friend) { return; }
	const bool bNeither = Text.Contains(TEXT("Nobody is standing in them")), bCaught = Text.Contains(TEXT("back to the edge")), bLost = !bCaught && !bNeither && D.Game->GetScreen().Cine == TEXT("death");
	const FString Who = bCaught ? Actor() : FString();
	Wheel(Other(Who));
	for (const TCHAR* K : { TEXT("child0"), TEXT("child1") }) { if (FMoPlayer* Kid = M.Player(K)) { Kid->Until = -1.f; } } // over in the car
	TurnEnd = 3.2f; First = 24.f; // two of them, and half as long
	Pull = bNeither ? 0.42f : 0.2f; Fastest = 5.f;
	TArray<FVector2D> Speeds = Sets(480.f);
	Drive(Ready(), Speeds, 16.f);
	const float Out = Over;
	Go = Out + 0.2f;
	Speeds.Last() = FVector2D(Out + 0.5, 480); Speeds.Add(FVector2D(Out + 2.2, 0));
	Holds(*You, TEXT("winch_let_go"), Bar + 26); Holds(*Friend, TEXT("winch_let_go"), Bar - 26);
	const float Cut = Go + 0.7f;
	if (bCaught) { Pull = 3.5f / FMath::Square(Cut + 3.76f + CaughtFor - Go); } // the edge has to be as high as the chest of somebody who bends over it a second and a half after you have jumped (Caught)
	const double YouY = bCaught ? -34 : bLost ? -40 : -70, TheirY = bCaught ? -236 : bLost ? -170 : -180;
	float Off1 = 0.f, Land1 = 0.f, Off2 = 0.f, Land2 = 0.f;
	MoPlace(*You, Cut, At(-84, -300), 40.f); RunAndJump(*You, Cut + 0.02f, { At(-10, -170), At(150, YouY) }, YouY, 450.f, Far + (bCaught ? 14 : 170), Off1, Land1);
	MoPlace(*Friend, Cut, At(-136, -346), 40.f); RunAndJump(*Friend, Cut + 0.02f, { At(-30, -210), At(140, TheirY) }, TheirY, bLost ? 400.f : 446.f, Far + (bLost ? -20 : bCaught ? 236 : 120), Off2, Land2);
	Lowers();
	Still(Cut, FVector(170, 190, 116), FVector(-60, -260, 96), 54.f); // out of the door
	Sound(0.f, TEXT("br_teeth"), 0.5f); Sound(0.3f, TEXT("br_groan"), 0.6f); Sound(Go + 0.1f, TEXT("br_groan"), 1.f);
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	const float Climb = Cut + 1.3f;
	if (bNeither)
	{
		// from the far bank: the edge goes up, two people on it, and then there is only the edge
		const float Gone = FMath::Min(Off1, Off2) - 0.5f;
		You->Until = Friend->Until = 1.e6f;
		Below(*You, Gone); Below(*Friend, Gone);
		const float End = Gone + 7.2f;
		Drive(Ready(), Speeds, End);
		Still(Climb, FVector(-90, 420, 190), FVector(1000, -110, 190), 40.f); // from behind: they run up it, away from us
		const FVector Car = CarAt(End).At;
		Keep(Gone, FVector(FMath::Max(Far + 20.f, Car.X + Back - 480.f), -250, 118), FVector(Car.X + Back - 70, 10, 74), 54.f); // the red of the lights on the road, and nobody standing in it
		Finish(End);
		return;
	}
	Still(Climb, FVector(1730, 330, 118), FVector(990, -120, 108), 48.f);
	if (bCaught) { Drive(Ready(), Speeds, Off1 + 14.f); Caught(Friend, Who, D.Game->IsChild(Who)); return; }
	const float Last = bLost ? Land1 : FMath::Max(Land1, Land2);
	MoAct(M, *You, Land1 - 0.02f, TEXT("land_arm"), true, 0.1f);
	if (bLost)
	{
		// one lands. One was beside you
		Below(*Friend, Off1 + 0.1f); // not one frame of it
		Still(Off1 + 0.1f, FVector(1860, 300, 92), FVector(Far + 196, -60, 58), 42.f); // only the road: you come down in it, and nobody comes down beside you
		Still(Land1 + 1.f, FVector(Far + 300, 40, 84), FVector(Far - 60, -190, 62), 44.f); // where the other one should be: the edge, and it is empty
		const float Looks = Land1 + 2.3f;
		MoPlace(*You, Looks, At(Far + 52, YouY - 40), 180.f); MoAct(M, *You, Looks, TEXT("reach_out"), true, 0.f);
		Drive(Ready(), Speeds, Looks + 5.f);
		Keep(Looks, FVector(Far + 330, -330, 118), FVector(Far - 20, -100, 74), 53.f);
		Finish(Looks + 5.f);
		return;
	}
	MoAct(M, *Friend, Land2 - 0.02f, TEXT("land_arm"), true, 0.1f, 1.f, true);
	Still(FMath::Min(Off1, Off2) + 0.05f, FVector(1860, 300, 92), FVector(Far + 60, -110, 90), 58.f);
	Drive(Ready(), Speeds, Last + 5.4f);
	SatUp(Last + 1.3f, *Friend, *You, -120.); // on its feet it is an arm; for now it is two people who are alive
	Finish(Last + 5.4f);
}

/**
 * Blood, once: agreed with Noble. They have come back to the edge to catch you, and they do; and they are still leaning out over it
 * when the deck comes up. One short shot from the side, in full light, and then the faces of the others for as long as the text
 * lasts. The body is not seen again. A child is not shown at all: the edge goes up, and what you have is a glove.
 * Nothing here asks what they are. Whoever is one over is caught, and bleeds, like anybody.
 */
void FWRBridge::Caught(FMoPlayer* Friend, const FString& Who, bool bChild)
{
	FMoPlayer& You = *D.BorrowPlayer(TEXT("player"));
	FMoPlayer* Comes = Put(Who, 0.f, 3600, -900, 180.f);
	const TFunction<float(float)> A = Up();
	const double Y = -34, Theirs = Y - 92; // your lane, and where they stand, two arms away
	// you jump too short: the last thing under you is their hands
	float Off = 0.f;
	{ const FMoMove Run = M.Find(TEXT("run")); const FVector2D Zero = At(0, 0); for (Off = Go + 1.f; Off < Go + 14.f; Off += 1.f / 60.f) { FVector2D Pos; float Yaw, Gone; FWRMoveState St; MoStateAt(You, Off, Run, Pos, Yaw, Gone, St); if (Pos.X - Zero.X > TipX(A(Off)) - 16.f) { break; } } }
	const float Catch = Off + 0.42f; float Strike = Catch + 1.f;
	while (Strike < Off + 4.f && TipZ(A(Strike)) < 82.f) { Strike += 1.f / 60.f; } // Together() lets go so that this is about CaughtFor after the jump
	const float Away = Strike + 0.42f;
	if (Comes)
	{
		Rides(Who, Other(Who).IsEmpty() ? 0 : SeatOf(Who), Go + 0.7f, Other(Who).IsEmpty() ? TEXT("wheel") : TEXT("ride"));
		Below(*Comes, Go + 0.7f, Off - 1.2f);
		// beside where you come down, leaning out, with both hands
		MoPlace(*Comes, Off - 1.2f, At(Far + 4, Theirs), 160.f); MoAct(M, *Comes, Off - 1.2f, TEXT("reach_out"), true, 0.f);
		MoAct(M, *Comes, Off + 0.1f, TEXT("lean_out"), true, 0.3f); MoFace(*Comes, Off + 0.1f, 176.f, 0.3f); // they have you, and are out over the edge with all their weight
	}
	// short, but not too short: they have you by the arm before you know that you are over
	const float High = TipZ(A(Off));
	const TFunction<float(float, const FVector2D&)> Ran = You.Lift;
	You.Lift = [Ran, Off, Catch, High](float T, const FVector2D& Pos) { return T < Off ? Ran(T, Pos) : FMath::Max(0.f, FMath::Lerp(High, 0.f, FMath::Square(FMath::Clamp((T - Off) / (Catch - Off), 0.f, 1.f)))); };
	MoAct(M, You, Catch - 0.16f, TEXT("pulled_in"), true, 0.2f); // on your knees on the edge, and they have your hand
	MoFace(You, Off + 0.12f, -96.f, 0.3f);
	if (Friend) { MoAct(M, *Friend, Off + 0.5f, TEXT("land_arm"), true, 0.1f, 1.f, true); }

	const FLinearColor Blood(0.045f, 0.001f, 0.001f);
	Still(Off - 1.2f, FVector(1690, 230, 116), FVector(1370, -56, 104), 52.f); // over their shoulder: you come up the deck, and they have you
	if (bChild)
	{
		// the edge goes. You are lying on the road. That is all
		if (Comes) { Below(*Comes, Catch + 0.7f); }
		const float Alone = Catch + 0.7f; // they have you. We do not see what comes
		if (Friend) { MoPlace(*Friend, Alone, At(Far + 236, Y - 96), 158.f); MoAct(M, *Friend, Alone, TEXT("ground_sit"), true, 0.f); }
		MoPlace(You, Alone, At(Far + 92, Y + 40), 178.f); MoAct(M, You, Alone, TEXT("kneel_empty"), true, 0.f);
		USceneComponent* Glove = D.AddGroup(D.Root, O + FVector(Far + 74, Y + 40, 51));
		D.Box(Glove, FVector::ZeroVector, FVector(9, 7, 3), FLinearColor(0.03f, 0.11f, 0.06f)); D.Box(Glove, FVector(-7, 0, -3), FVector(8, 6, 2.4f), FLinearColor(0.03f, 0.11f, 0.06f), FRotator(34, 0, 0)); D.Box(Glove, FVector(0, 5, -1), FVector(5, 3, 2.4f), FLinearColor(0.03f, 0.11f, 0.06f));
		Show(Glove, 0.f, false); Show(Glove, Alone, true);
		Keep(Alone, FVector(Far - 40, Y + 350, 92), FVector(Far + 96, Y + 30, 74), 44.f);
		Finish(Alone + 5.6f);
		return;
	}
	// the one shot. From the road: the two of them hand in hand, and behind them the edge comes up
	Still(Catch + 0.4f, FVector(Far + 292, Y - 290, 114), FVector(Far - 4, Y - 58, 82), 48.f);
	if (Comes)
	{
		MoAct(M, *Comes, Strike, TEXT("caught"), true, 0.04f);
		const float Off0 = Off - 1.2f;
		Comes->Lift = [this, A, Off0, Strike](float T, const FVector2D&) { return T < Off0 ? -3000.f : T < Strike ? 0.f : FMath::Clamp(TipZ(A(T)) - TipZ(A(Strike)), 0.f, 35.f); }; // it takes them up with it
		Below(*Comes, Away);
	}
	USceneComponent* Deck = D.SeqNamed.FindRef(TEXT("deck")).Get();
	TArray<USceneComponent*> Red;
	Red.Add(D.Box(Deck, FVector(Long - 4, Theirs + 12, -5), FVector(13, 40, 15), Blood)); Red.Add(D.Box(Deck, FVector(Long - 18, Theirs + 16, 1.8f), FVector(30, 34, 1.2f), Blood)); Red.Add(D.Box(Deck, FVector(Long + 1, Theirs + 22, -26), FVector(2, 6, 36), Blood));
	for (USceneComponent* C : Red) { Show(C, 0.f, false); Show(C, Strike + 0.08f, true); Show(C, Away, false); }
	FRandomStream Rng(19);
	for (int32 i = 0; i < 14; ++i)
	{
		const float Big = Rng.FRandRange(0.018f, 0.05f);
		const FVector From = O + FVector(Far - 22, Theirs + Rng.FRandRange(-22.f, 22.f), 112), To = O + FVector(Far + Rng.FRandRange(-40.f, 110.f), Theirs + Rng.FRandRange(-90.f, 110.f), i < 9 ? 1.f : Rng.FRandRange(120.f, 190.f));
		USceneComponent* Drop = D.AddShape(D.Root, D.Sphere, From, FRotator::ZeroRotator, FVector(Big, Big, Big), Blood, false, false);
		MoSlide(S, Drop, Strike + 0.05f + 0.01f * i, Strike + 0.4f, From, To, FRotator::ZeroRotator, FRotator::ZeroRotator);
		Show(Drop, 0.f, false); Show(Drop, Strike + 0.05f + 0.01f * i, true); Show(Drop, Away, false); // what comes after this is faces, and stays
	}
	// their hand goes out of yours, and you do not get up
	MoAct(M, You, Strike + 0.05f, TEXT("torn_off"), true, 0.05f);
	if (!Other(Who).IsEmpty()) { Faces(Away, true); }
	else if (Friend)
	{
		// nobody is left in the car: whoever held the handle with you, in its light, turned away
		MoPlace(*Friend, Away, At(Far + 260, Y - 40), 24.f); MoAct(M, *Friend, Away, TEXT("ground_sit"), true, 0.f);
		Keep(Away, FVector(Far + 470, Y + 90, 104), FVector(Far + 250, Y - 36, 66), 44.f);
	}
	Sound(Strike, TEXT("crash"), 0.5f);
	Finish(Away + 6.4f);
}

// ------------------------------------------------------------------ whoever has the pin

/** In the hut, with somebody you wronged. */
void FWRBridge::Hurt(const FString& ChoiceId, const FString& Text, FMoPlayer* Them)
{
	FMoPlayer* You = D.BorrowPlayer(TEXT("player"));
	if (!You || !Them) { return; }
	const TCHAR* Sits = TEXT("sit_post");
	bCarries = false; TurnEnd = 0.f; First = Rest;
	static const float Spots[7][3] = { { -236, -262, -52 }, { -92, -306, -124 }, { -300, -168, -54 }, { -392, -214, -28 }, { -118, -62, -95 }, { -404, -126, -46 }, { -330, -52, -62 } };
	if (ChoiceId == TEXT("stay_with"))
	{
		// you bring it down, they go over, it goes up. They watch you do it. Then they sit down, not close
		bCarries = true; TurnEnd = 4.8f; First = 24.f; Pull = 0.5f; Fastest = 8.f;
		Wheel(Party.Num() ? Party[0] : FString());
		const TArray<FVector2D> Speeds = Sets(380.f);
		Drive(Ready(), Speeds, 16.f);
		Go = Over + 1.f;
		const float Out = Go + 3.6f, End = Out + 7.f;
		Drive(Ready(), Speeds, End);
		Holds(*You, TEXT("winch_let_go"));
		Set(*Them, 0.f, -262, -474, -34.f, TEXT("stand_dead"));
		MoPlace(*You, Out, At(-150, -356), 62.f); MoAct(M, *You, Out, TEXT("ground_sit"), true, 0.f);
		MoPlace(*Them, Out, At(-312, -240), -70.f); MoGo(*Them, Out + 0.02f, { At(-300, -330) }, 70.f); MoFace(*Them, Out + 1.6f, 60.f, 1.2f); MoAct(M, *Them, Out + 3.f, TEXT("ground_sit"), true, 1.2f);
		Lowers();
		Window(Go - 1.8f, 34.f);
		Behind(Go + 0.8f, false, 30.f);
		Keep(Out, FVector(-470, 26, 112), FVector(-196, -330, 84), 54.f);
		Sound(0.2f, TEXT("br_teeth"), 0.5f); Sound(0.6f, TEXT("br_groan"), 0.7f); Sound(Go + 0.1f, TEXT("br_groan"), 0.8f);
		MoFade(S, 0.f, 0.5f, 1.f, 0.f);
		Finish(End);
		return;
	}
	for (int32 i = 0; i < Party.Num(); ++i) { Put(Party[i], 0.f, Spots[i % 7][0], Spots[i % 7][1], Spots[i % 7][2]); }
	if (ChoiceId == TEXT("own"))
	{
		// everything there is, down on the boards. It is looked at
		D.HoldProp(You, FMoProp::Bag, 0.f, 2.3f, O + FVector(-190, -452, 44), 30.f);
		Set(*You, 0.f, -216, -442, -56.f); MoAct(M, *You, 0.9f, TEXT("set_can"), false, 0.3f);
		Set(*Them, 0.f, -176, -498, 96.f, Sits);
		for (int32 i = 0; i < 4; ++i) { D.Box(D.Root, O + FVector(-172 + 23 * (i % 2), -446 + 22 * (i / 2), 14), FVector(18, 14, 20), i % 2 ? FLinearColor(0.12f, 0.09f, 0.04f) : FLinearColor(0.2f, 0.2f, 0.2f), FRotator(0, 14 * i, 0)); }
		const float Says = 4.6f, Pin = 10.4f;
		MoPlace(*You, Pin + 3.f, At(-96, -196), 214.f);
		MoPlace(*You, Says, At(-132, -352), 92.f); // on the step, in the light, and says it to all of them
		MoAct(M, *You, Says, TEXT("stand_dead"), true, 0.f);
		MoPlace(*Them, Pin, At(Weight - 4, Bar), 0.f); MoAct(M, *Them, Pin, TEXT("winch_calm"), true, 0.f);
		MoPlace(*Them, Pin + 3.f, At(-146, -384), 90.f); MoGo(*Them, Pin + 3.02f, { At(-160, -334), At(-286, -330) }, 96.f); MoFace(*Them, Pin + 5.2f, 62.f, 0.8f); // out, and out of the way
		Still(0.f, FVector(-126, -316, 62), FVector(-190, -480, 80), 62.f); // in at the door, from the floor: what you put down, and who looks at it
		Still(Says, FVector(-470, -338, 150), FVector(-140, -246, 128), 60.f);
		for (int32 i = 0; i < Party.Num(); ++i) { if (FMoPlayer* P = M.Player(Party[i])) { MoFace(*P, Says + 2.6f + 0.7f * i, Spots[i % 7][2] + (i % 2 ? 74.f : -62.f), 1.1f); } } // one after the other looks somewhere else
		Hut(Pin);
		Ring(Pin + 3.f);
		MoFade(S, 0.f, 0.5f, 1.f, 0.f);
		Finish(Pin + 7.f);
		return;
	}
	if (Text.Contains(TEXT("blood on the winch")))
	{
		// three people in a hut the size of a cupboard
		const FString Who = Actor();
		FMoPlayer* Helps = M.Player(Who);
		Set(*Them, 0.f, -150, -540, 120.f, TEXT("swing"), false); MoAct(M, *Them, 1.5f, TEXT("reel"), true, 0.3f);
		Set(*You, 0.f, -214, -470, -44.f, TEXT("reel"), false); MoAct(M, *You, 1.7f, TEXT("swing"), false, 0.3f);
		const float Hit = 3.2f, After = 6.4f;
		if (Helps)
		{
			Set(*Helps, 0.f, -150, -300, -92.f); MoGo(*Helps, 0.7f, { At(-150, -400), At(-168, -446) }, 170.f); MoAct(M, *Helps, 2.3f, TEXT("swing"), false, 0.2f);
			MoPlace(*Helps, Hit, At(-176, -322), 82.f); MoAct(M, *Helps, Hit, TEXT("hold_arm"), true, 0.f);
		}
		MoPlace(*You, Hit, At(-100, -190), 236.f); MoAct(M, *You, Hit, TEXT("stand_dead"), true, 0.f);
		MoPlace(*Them, Hit, At(-296, -356), 40.f); MoAct(M, *Them, Hit, TEXT("stand_dead"), true, 0.f);
		// what is left of it on the handle: the fight itself is behind their backs
		USceneComponent* Smear = D.Box(D.SeqNamed.FindRef(TEXT("crank")).Get(), FVector(21, 12, 0), FVector(4.4f, 17, 4.4f), FLinearColor(0.03f, 0.0008f, 0.0008f));
		Show(Smear, 0.f, false); if (!D.Game->IsChild(Who)) { Show(Smear, Hit - 0.1f, true); } // no blood of a child, not even this
		Still(0.f, FVector(-318, -416, 176), FVector(-140, -496, 118), 68.f); // from the corner
		Still(Hit, FVector(-250, -462, 122), FVector(-104, -530, 96), 32.f);
		Keep(Hit + 1.4f, FVector(-270, 110, 144), FVector(-176, -330, 138), 54.f);
		Sound(1.6f, TEXT("crash"), 0.35f); Sound(2.7f, TEXT("crash"), 0.45f);
		MoFade(S, 0.f, 0.5f, 1.f, 0.f);
		Finish(After + 2.6f);
		return;
	}
	// the pin goes down on the boards. The barrel does not
	D.HoldProp(You, FMoProp::Rifle);
	Set(*You, 0.f, -236, -430, -42.f, TEXT("rifle_aim"));
	Set(*Them, 0.f, -128, -500, 140.f); MoAct(M, *Them, 0.8f, TEXT("set_can"), false, 0.4f);
	MoAct(M, *Them, 4.8f, TEXT("hands_up"), true, 0.4f);
	USceneComponent* Pin = D.Box(D.Root, O + FVector(-160, -478, 6), FVector(17, 3, 3), FLinearColor(0.3f, 0.3f, 0.31f), FRotator(0, 30, 0));
	Show(Pin, 0.f, false); Show(Pin, 2.4f, true);
	const float Clear = 6.4f;
	MoPlace(*Them, Clear, At(-190, -340), 104.f); MoGo(*Them, Clear + 0.05f, { At(-386, -318) }, 100.f); MoFace(*Them, Clear + 2.6f, 20.f, 1.f); MoAct(M, *Them, Clear + 3.6f, TEXT("stand_dead"), true, 0.5f);
	MoPlace(*You, Clear, At(-128, -366), 166.f); MoAct(M, *You, Clear, TEXT("rifle_aim"), true, 0.f);
	Hut(0.f);
	Still(2.6f, FVector(-206, -436, 96), FVector(-158, -480, 4), 44.f); // there it lies
	Hut(4.1f);
	Ring(Clear);
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	Finish(Clear + 5.6f);
}

// ------------------------------------------------------------------ what the director calls

void AWRDirector::BridgeIntro(FWRSequence& S, bool bHold)
{
	FWRBridge B(*this, S);
	B.Opening(Game->GetMetMark(), bHold);
}

void AWRDirector::BridgeOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text)
{
	FWRBridge B(*this, S);
	FMoPlayer* Friend = Moment->Player(TEXT("friend"));
	const bool bGap = Text.Contains(TEXT("until there is nothing in")), bSlow = Text.Contains(TEXT("slower than it was"));
	// everybody is in the car, unless they are put somewhere else
	S.During = FWRHold(); S.After = FWRHold();
	S.During.Stage = S.After.Stage = MomentStage;
	for (const TSharedPtr<FMoPlayer>& P : Moment->Players) { if (!P->Who.IsEmpty()) { P->Keys.Reset(); } }
	const auto Aboard = [&](const FString& But) { for (const TSharedPtr<FMoPlayer>& P : Moment->Players) { if (!P->Who.IsEmpty() && P->Who != But) { GiveBack(*P); } } Moment->Players.RemoveAll([](const TSharedPtr<FMoPlayer>& P) { return P->bGivenBack; }); };
	if (ChoiceId == TEXT("own") || ChoiceId == TEXT("force")) { B.Hurt(ChoiceId, Text, Friend); return; }
	const bool bMine = ChoiceId == TEXT("offer") || ChoiceId == TEXT("order");
	const FString Who = bMine ? B.Actor() : FString();
	Aboard(Who);
	if (Friend && bMine) { B.Set(*Friend, 0.f, -286, -330, 40.f, TEXT("stand_dead")); } // by the wall; nobody asks them
	if (ChoiceId == TEXT("stay_with")) { B.Hurt(ChoiceId, Text, Friend); }
	else if (ChoiceId == TEXT("together")) { B.Together(Text, Friend); }
	else if (ChoiceId == TEXT("stay")) { B.Behind(Text); }
	else if (bMine || ChoiceId == TEXT("thank"))
	{
		FMoPlayer* Has = bMine ? BorrowPlayer(Who) : Friend;
		if (Text.Contains(TEXT("lets you get halfway"))) { B.Halfway(Has, Who, bGap, Text.Contains(TEXT("folded in"))); }
		else if (bGap) { B.Falls(Has, bSlow); }
		else { B.Crosses(Has, Who, Text); }
	}
	else { B.Jumps(ChoiceId, Text, Friend, bGap); }
}
