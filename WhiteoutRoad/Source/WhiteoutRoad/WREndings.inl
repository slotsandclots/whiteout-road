// The cutscenes of the endings you earn (data/ending.json): save_a_seat, everyone_but_you, all_home, mr_pell, the_lamplight,
// the_names and everybody_answers. Included by WRMoments.cpp, whose helpers it uses.
//
// Each ending is one function of FWREnding and one line in Acted(). Take the line out and that ending is only read again.
// Everything is said during the scene, so the page behind it does not say it twice. The last picture stays behind the page:
// its right half belongs to the text, so whoever it is about is in the left half. Nobody here is ever shown to be the one over
// before the last page says so. See docs/moments.md, "Endings".

/** Somebody or something on a boat that is under way: moved every frame, as evenly as the camera beside it. */
struct FWRRide { TWeakObjectPtr<USceneComponent> Comp; FVector At = FVector::ZeroVector; FMoPlayer* P = nullptr; TArray<FMoKey> Keys; FVector2D From = FVector2D::ZeroVector; };

struct FWREnding
{
	AWRDirector& D;
	FWRSequence& S;
	FWRMoment& M;
	FString Id;
	/** The harbor. */
	FVector O;
	TArray<FString> Party;
	/** Everything that is said, in order, and how much of it is on the clock already. */
	TArray<FWRLine> Lines;
	int32 Next = 0;
	/** Where nobody sees them: whoever is of the party and has no part in a shot waits here. Given back, they would sit in the car. */
	const FVector Aside = FVector(-9000, 12000, 0);
	TArray<FMoPlayer*> Aways;
	/** The car: the driver's seat, and how long it is. */
	FVector Seat, CarAt = FVector::ZeroVector;
	float Front = 0.f, Back = 0.f;
	bool bTall = false;
	/** Worked out every frame, see Run(). */
	TArray<TFunction<void(float)>> Every;

	FWREnding(AWRDirector& InD, FWRSequence& InS, const FString& InId) : D(InD), S(InS), M(*InD.Moment), Id(InId)
	{
		O = D.Stages[TEXT("coast")].Origin;
		Party = D.Game->GetPresentCompanions();
		D.MeasureCar(true, Front, Back, Seat, bTall);
		const FWRScreen& Now = D.Game->GetScreen();
		for (const TArray<FString>* Part : { &Now.Paras, &Now.BadParas })
		{
			for (const FString& Para : *Part) { Lines.Append(WRLines::Split(Para, D.Game->FindTemplate(Para), D.NameToId)); }
		}
		S.bKeepProps = true;
		S.bTextShown = true;
	}

	// ---------- what is said

	/** The next line, at this second. Returns when it has been said. */
	float Say(float T)
	{
		if (!Lines.IsValidIndex(Next)) { return T; }
		FWRSeqSub Sub; Sub.Line = Lines[Next++]; Sub.Who = Sub.Line.Speaker; Sub.T0 = T; Sub.T1 = T + 1.4f + 0.055f * Sub.Line.Text.Len();
		S.Subs.Add(Sub);
		return Sub.T1;
	}
	int32 Find(const TCHAR* Key) const { for (int32 i = Next; i < Lines.Num(); ++i) { if (Lines[i].Text.Contains(Key)) { return i; } } return INDEX_NONE; }
	/** Everything before the line with these words. Without such a line nothing is said: the words may change, the scene must not break. */
	float Until(const TCHAR* Key, float T, float Gap = 0.2f) { const int32 To = Find(Key); while (To != INDEX_NONE && Next < To) { T = Say(T) + Gap; } return T; }
	/** All that is left. */
	float Rest(float T, float Gap = 0.2f) { while (Lines.IsValidIndex(Next)) { T = Say(T) + Gap; } return T; }

	// ---------- pictures and sounds

	FVector W(double X, double Y, double Z = 0.) const { return O + FVector(X, Y, Z); }
	FVector2D At(double X, double Y) const { return FVector2D(O.X + X, O.Y + Y); }
	/** A place on the car, which stands straight in all of these. */
	FVector OnCar(double X, double Y, double Z) const { return O + CarAt + FVector(X, Y, Z); }
	void Still(float T, const FVector& Eye, const FVector& Look, float FOV) { MoStill(MoCut(S, T, Eye, Eye, Look, Look, FOV, 0.f)); }
	/** The picture that stays behind the last page. The page turns the view to the right by a fifth of the picture to make room; this turns it back, so that nothing jumps. */
	void Hold(const FVector& Eye, const FVector& Look, float FOV, const FVector& From)
	{
		S.After.bShot = true;
		S.After.Shot.Pos = Eye - From;
		S.After.Shot.Look = Eye + FRotator(0, -FOV * 0.2f, 0).RotateVector(Look - Eye) - From;
		S.After.Shot.FOV = FOV;
	}
	void Keep(float T, const FVector& Eye, const FVector& Look, float FOV, const FVector& From) { Still(T, Eye, Look, FOV); Hold(Eye, Look, FOV, From); }
	void Keep(float T, const FVector& Eye, const FVector& Look, float FOV) { Keep(T, Eye, Look, FOV, O); }
	/** Out before the cut and in again after it. */
	void Dark(float T, float Out = 0.7f, float In = 1.f) { MoFade(S, T - Out, T, 0.f, 1.f); MoFade(S, T + 0.35f, T + 0.35f + In, 1.f, 0.f); }
	void Sound(float T, const TCHAR* Name, float Vol)
	{
		AWRDirector* Dir = &D; const FName N(Name);
		MoCue(S, T, [Dir, N, Vol]() { if (Dir->Audio) { Dir->Audio->PlayOnce(N, Vol); } }, true);
	}
	/** The storm, and what else goes on, from T. */
	void Air(float T, const TCHAR* Wind, float Vol, const TCHAR* Bed = nullptr, float BedVol = 0.f)
	{
		AWRDirector* Dir = &D; const FName N(Wind), B = Bed ? FName(Bed) : FName(NAME_None);
		MoCue(S, T, [Dir, N, Vol, B, BedVol]() { if (Dir->Audio) { Dir->Audio->SetLoop(UWRAudio::Wind, N, Vol); Dir->Audio->SetLoop(UWRAudio::Bed, B, BedVol); } });
	}
	/** What data/sound.json has for this moment of the ending ("endings", its id, `Mark`), from T. */
	void Cues(float T, const TCHAR* Mark)
	{
		static const TCHAR* Loops[] = { TEXT("wind"), TEXT("bed"), TEXT("extra"), TEXT("music") };
		AWRDirector* Dir = &D;
		for (const FWRJ& C : D.SoundData[TEXT("endings")][Id][Mark].Arr)
		{
			const float When = T + (float)C[TEXT("at")].N(), Vol = C.Has(TEXT("vol")) ? (float)C[TEXT("vol")].N() : 1.f, Side = (float)C[TEXT("side")].N();
			const FName N = C[TEXT("sound")].S().IsEmpty() ? FName(NAME_None) : FName(*C[TEXT("sound")].S());
			const FString Loop = C[TEXT("loop")].S();
			if (Loop.IsEmpty()) { MoCue(S, When, [Dir, N, Vol, Side]() { if (Dir->Audio) { Dir->Audio->PlayOnce(N, Vol, Side); } }, true); continue; }
			for (int32 i = 0; i < 4; ++i) { if (Loop == Loops[i]) { MoCue(S, When, [Dir, i, N, Vol]() { if (Dir->Audio) { Dir->Audio->SetLoop(i, N, Vol); } }); } }
		}
	}
	/** Only there from T on, or no longer. By its size: whoever shows the set again shows everything in it. */
	void Show(USceneComponent* C, float T, bool bShow)
	{
		if (!C) { return; }
		const FVector Full = C->GetRelativeScale3D(); TWeakObjectPtr<USceneComponent> Weak = C;
		if (bShow) { C->SetRelativeScale3D(FVector(0.0001)); }
		MoCue(S, T, [Weak, Full, bShow]() { if (Weak.IsValid()) { Weak->SetRelativeScale3D(bShow ? Full : FVector(0.0001)); } });
	}
	/** Something that is worked out from the time, every frame. */
	void Run(TFunction<void(float)> Fn) { Every.Add(MoveTemp(Fn)); }
	/** Once the scene is written: whatever is worked out every frame is also worked out at the very end, for whoever skips. */
	void Finish()
	{
		for (FMoPlayer* P : Aways) { P->At = MoFlat(O + Aside); }
		if (!Every.Num()) { return; }
		const TArray<TFunction<void(float)>> All = Every; const float End = S.Length;
		S.Tick = [All](float T) { for (const TFunction<void(float)>& Fn : All) { Fn(T); } };
		MoCue(S, End - 0.001f, [All, End]() { for (const TFunction<void(float)>& Fn : All) { Fn(End); } });
	}

	// ---------- people

	FMoPlayer* Stranger(const TCHAR* Name, const TCHAR* Look, const FVector& Where, float Yaw, const TCHAR* Act = nullptr, float Scale = 1.f)
	{
		FMoPlayer* P = D.AddPlayer(true, Name, Look, TEXT("stranger_male"), Where, Yaw, MoDark, Scale);
		if (Act) { MoAct(M, *P, -1.3f * M.Players.Num(), Act, true, 0.f); }
		return P;
	}
	/** Whoever sits in the car until T, and stands somewhere else from then on. */
	void GetOut(const FString& Who, float T, TFunction<void(FMoPlayer&, FWRMoment&)> Do) // this object is gone by then: Do must not use it
	{
		AWRDirector* Dir = &D;
		MoCue(S, T, [Dir, Who, Do]() { if (FMoPlayer* P = Dir->BorrowPlayer(Who)) { Do(*P, *Dir->Moment); MoSettle(*P); Dir->TickMoment(0.f); } });
	}
	/** The car has gone aboard, with whoever is in it. */
	void CarAboard(float T)
	{
		AWRDirector* Dir = &D; const FVector Away(-3000, -30000, 0), To = O + Away;
		MoCue(S, T, [Dir, To]() { if (Dir->CarRoot) { Dir->CarRoot->SetWorldLocation(To); } });
		S.After.bCar = true; S.After.CarAt = Away;
	}
	/** You, through your own window. Behind you a coat, and no face. */
	void Driver(float T) { Still(T, OnCar(Seat.X + 92, Seat.Y - 196, Seat.Z + 70), OnCar(Seat.X - 4, Seat.Y + 14, Seat.Z + 60), 40.f); }
	/** They sit in the car, which stands straight across the quay with its nose to the boat. */
	void InCar(const FVector& Where) { CarAt = Where; MoAboard(S.During, Where); MoAboard(S.After, Where); }

	// ---------- the harbor

	/** How high the ground is on the way to the boat: the quay, the slope, the pier, the ramp. */
	static float Pier(double X) { return X < 1200. ? 0.f : X < 1600. ? (float)(X - 1200.) * 0.15f : X < 2680. ? 60.f : FMath::Min(192.f, 67.f + (float)(X - 2680.) * 0.249f); }
	/** The hill over the road, bare and white, where the names stand. */
	static float Hill(double X)
	{
		static const float P[5][2] = { { -500, 0 }, { -1700, 230 }, { -3200, 640 }, { -4700, 850 }, { -7500, 780 } };
		if (X >= P[0][0]) { return 0.f; }
		for (int32 i = 1; i < 5; ++i) { if (X >= P[i][0]) { return FMath::Lerp(P[i][1], P[i - 1][1], (float)(X - P[i][0]) / (P[i - 1][0] - P[i][0])); } }
		return P[4][1];
	}
	/** From T0 to T1 everybody goes up and down with the ground. */
	void Ground(float (*High)(double), float T0, float T1)
	{
		FWRMoment* Now = &M; const double X0 = O.X; const float Z0 = (float)O.Z;
		Run([Now, X0, Z0, High, T0, T1](float T)
		{
			if (T < T0 || T >= T1) { return; }
			const FMoMove Stride = Now->Find(TEXT("run"));
			for (const TSharedPtr<FMoPlayer>& P : Now->Players) { FVector2D Pos; float Yaw, Gone; FWRMoveState St; MoStateAt(*P, T, Stride, Pos, Yaw, Gone, St); P->Z = Z0 + High(Pos.X - X0); }
		});
	}
	/** The boat itself, a part of the set. It is put back when the moment is over (EndEnding). */
	USceneComponent* Ferry() const { const AWRDirector::FSceneLook* L = D.SceneLooks.Find(TEXT("coast")); return L ? L->Named.FindRef(TEXT("ferry")).Get() : nullptr; }
	void Sail(float T0, float T1, const FVector& By) { if (USceneComponent* F = Ferry()) { MoSlide(S, F, T0, T1, O, O + By, FRotator::ZeroRotator, FRotator::ZeroRotator); } }

	/** The open deck at the stern: boards, a rail, the lit wall of the cabin behind. The rail is at x 0, whoever stands at it at x 45, and it faces back to land. */
	USceneComponent* Deck(const FVector& Where, bool bWall)
	{
		USceneComponent* G = D.AddGroup(D.Root, Where);
		const FLinearColor Steel(0.3f, 0.31f, 0.32f), Boards(0.09f, 0.1f, 0.1f);
		D.Box(G, FVector(170, 0, -6), FVector(380, 1500, 12), Boards);
		for (const float Z : { 34.f, 68.f, 104.f }) { D.Box(G, FVector(0, 0, Z), FVector(Z > 100.f ? 9 : 4, 1500, Z > 100.f ? 5 : 4), Steel); }
		for (int32 i = -5; i <= 5; ++i) { D.Box(G, FVector(0, i * 145, 52), FVector(6, 6, 104), Steel); }
		if (bWall)
		{
			D.Box(G, FVector(350, 0, 130), FVector(12, 1500, 270), FLinearColor(0.5f, 0.51f, 0.5f));
			for (int32 i = -4; i <= 4; ++i) { D.Box(G, FVector(343, i * 160 + 60, 168), FVector(4, 82, 54), FLinearColor(1.f, 0.72f, 0.42f) * 2.2f, FRotator::ZeroRotator, true); }
			D.AddPointLight(G, FVector(-150, -120, 250), FLinearColor(1.f, 0.8f, 0.58f), 26.f, 900.f, true);
		}
		return G;
	}
	void OnBoard(TArray<FWRRide>& Rides, USceneComponent* C) const { FWRRide R; R.Comp = C; R.At = C->GetComponentLocation(); Rides.Add(R); }
	void OnBoard(TArray<FWRRide>& Rides, FMoPlayer* P) const { FWRRide R; R.P = P; R.Keys = P->Keys; R.From = P->At; Rides.Add(R); }
	/** All of them move by this much from T0 to the end. */
	void Voyage(const TArray<FWRRide>& Rides, float T0, const FVector& By)
	{
		const float End = S.Length; const TArray<FWRRide> All = Rides;
		Run([All, T0, End, By](float T)
		{
			const FVector Off = By * (double)FMath::Clamp((T - T0) / (End - T0), 0.f, 1.f);
			for (const FWRRide& R : All)
			{
				if (USceneComponent* C = R.Comp.Get()) { C->SetWorldLocation(R.At + Off); }
				if (!R.P) { continue; }
				R.P->At = R.From + MoFlat(Off); R.P->Keys = R.Keys;
				for (FMoKey& K : R.P->Keys) { for (FVector2D& Pt : K.Path) { Pt = Pt + MoFlat(Off); } }
			}
		});
	}

	/** Snow that has settled on somebody who stands quite still. */
	void Snowed(const FVector2D& Where, float Z, float Yaw, float T)
	{
		USceneComponent* G = D.AddGroup(D.Root, FVector(Where.X, Where.Y, Z), FRotator(0, Yaw, 0));
		for (const float Y : { -17.f, 17.f }) { D.AddShape(G, D.Sphere, FVector(-3, Y, 147), FRotator(0, 0, Y > 0 ? 10 : -10), FVector(0.17f, 0.16f, 0.05f), FLinearColor(0.75f, 0.8f, 0.88f)); }
		D.AddShape(G, D.Sphere, FVector(1, 0, 177), FRotator::ZeroRotator, FVector(0.18f, 0.16f, 0.06f), FLinearColor(0.75f, 0.8f, 0.88f));
		Show(G, T, true);
	}
	/** A sheet of paper, typed on, face up. Rows: how many lines there are on it. */
	USceneComponent* Sheet(USceneComponent* On, const FVector& Where, const FRotator& Lie, int32 Rows)
	{
		USceneComponent* G = D.AddGroup(On, Where, Lie);
		D.Box(G, FVector::ZeroVector, FVector(28, 21, 0.25f), FLinearColor(0.55f, 0.52f, 0.43f));
		for (int32 i = 0; i < Rows; ++i) { D.Box(G, FVector(10.5f - 1.55f * i, i % 3 == 1 ? 1.2f : 0.f, 0.2f), FVector(0.45f, 15.f - 2.6f * (i % 3), 0.1f), FLinearColor(0.03f, 0.03f, 0.035f)); }
		return G;
	}

	// ------------------------------------------------------------------ save me a seat

	/** The ramp. One of them stops a step short of it. Whoever it is, the scene is the same up to the boat: then either they come and stand beside you, or they are down there beside your car. */
	void Glove()
	{
		const int32 First = Find(TEXT("glove"));
		const FString Who = First != INDEX_NONE && Party.Contains(Lines[First].Speaker) ? Lines[First].Speaker : FString();
		if (Who.IsEmpty()) { return; }
		const bool bCatchUp = Id == TEXT("arrived");
		InCar(FVector(860, -170, 0));
		S.Name = TEXT("save me a seat");
		// from behind the car: the boat, all its windows lit. What is said before anybody has opened a door is said here
		float T = 1.6f;
		Still(0.f, W(330, -250, 150), W(2400, 60, 235), 50.f);
		T = FMath::Max(3.6f, Until(TEXT("glove"), T) + 0.4f);
		const float Ramp = T;

		// up the ramp, one behind the other. You, and somebody who is not coming
		TArray<FMoPlayer*> Mates;
		int32 n = 0;
		for (const FString& P : Party)
		{
			if (P == Who) { continue; }
			const FVector2D From = At(2770 + 76 * (n / 2), n % 2 ? 48 : -52);
			FMoPlayer* X = D.BorrowPlayer(P);
			if (!X) { continue; }
			MoPlace(*X, Ramp, From, 0.f);
			MoGo(*X, Ramp + 0.05f, { FVector2D(O.X + 3160, From.Y * 0.4 + O.Y * 0.6) }, 88.f); // in at the door in her side
			Mates.Add(X); Aways.Add(X);
			++n;
		}
		FMoPlayer* You = D.BorrowPlayer(TEXT("player"));
		FMoPlayer* Them = D.BorrowPlayer(Who);
		if (!You || !Them) { return; }
		Aways.Add(You); Aways.Add(Them);
		MoPlace(*You, Ramp, At(2560, 34), 0.f); MoPlace(*Them, Ramp, At(2330, -12), 0.f);
		MoGo(*You, Ramp + 0.05f, { At(2842, 32) }, 92.f);
		MoGo(*Them, Ramp + 0.05f, { At(2636, -6) }, 92.f); // the ramp begins at 2680
		const float Turn = MoArrive(Ramp, At(2560, 34), { At(2842, 32) }, 92.f) - 0.3f;
		MoFace(*You, Turn, 188.f, 0.8f);
		D.HoldProp(Them, FMoProp::Glove);
		Still(Ramp, W(2600, 740, 200), W(2760, 0, 192), 46.f);
		T = Say(Turn + 0.2f) + 0.3f;
		D.AddPointLight(D.Root, W(2810, 210, 330), FLinearColor(1.f, 0.78f, 0.52f), 34.f, 800.f, true); // the lamp at the ramp

		// "It's in your hand." It is
		Still(T, W(2966, 142, Pier(2966) + 168), W(2650, -12, 60 + 138), 34.f);
		const float Hand = T + 0.4f;
		T = Say(Hand);
		MoAct(M, *Them, Hand + 0.9f, TEXT("glove_look"), true, 0.5f);
		Still(T + 0.1f, W(2852, -84, 60 + 166), W(2636, 2, 60 + 154), 34.f);
		T = Say(T + 1.5f) + 1.1f;

		// from the stern. The boat is behind you now, so the one at the quay is put away
		const float Sea = T;
		Dark(Sea, 0.5f, 1.2f);
		S.Length = Sea + 15.f;
		if (USceneComponent* F = Ferry()) { TWeakObjectPtr<USceneComponent> Boat = F; const FVector Off = O + FVector(0, 60000, 0); MoCue(S, Sea, [Boat, Off]() { if (Boat.IsValid()) { Boat->SetWorldLocation(Off); } }); }
		const FVector Stern(3300, 0, 300), By(2100, 0, 0), Eye = Stern + FVector(215, 16, 172), Look(1000, 640, 118);
		for (FMoPlayer* P : Mates) { MoPlace(*P, Sea, MoFlat(O + Aside), 0.f); }
		TArray<FWRRide> Rides;
		OnBoard(Rides, Deck(O + Stern, false));
		MoPlace(*You, Sea, At(Stern.X + 48, 92), 180.f);
		MoAct(M, *You, Sea + 0.01f, TEXT("rail"), true, 0.f);
		const FVector2D Beside(1010, 40);
		if (bCatchUp)
		{
			MoPlace(*Them, Sea, At(Stern.X + 330, -330), 150.f);
			MoGo(*Them, Sea + 2.6f, { At(Stern.X + 120, -60), At(Stern.X + 52, 22) }, 96.f);
			const float There = MoArrive(Sea + 2.6f, At(Stern.X + 330, -330), { At(Stern.X + 120, -60), At(Stern.X + 52, 22) }, 96.f);
			MoFace(*Them, There, 180.f, 0.6f);
			MoAct(M, *Them, There + 0.7f, TEXT("glove_look"), true, 0.6f);
			Say(There + 0.5f);
			OnBoard(Rides, Them);
		}
		else
		{
			MoPlace(*Them, Sea, MoFlat(O) + Beside, 0.f);
			MoAct(M, *Them, Sea + 4.4f, TEXT("wave_glove"), true, 0.8f);
			Snowed(MoFlat(O) + Beside, (float)O.Z, 0.f, Sea);
		}
		OnBoard(Rides, You);
		D.AddPointLight(D.Root, W(1240, -20, 330), FLinearColor(1.f, 0.78f, 0.52f), 60.f, 1300.f, true); // the lamp over the quay, where your car is
		FWRSeqCam& Cam = MoCut(S, Sea, O + Eye, O + Eye + By, O + Look, O + Look, 40.f, 0.f);
		Cam.Stop = 11.f;
		Hold(O + Eye + By, O + Look, 40.f, O);
		Ground(&FWREnding::Pier, Ramp, bCatchUp ? Sea : S.Length + 1.f);
		// whoever is on the boat stands on its deck, not on the water
		{
			const float Z = (float)O.Z; const bool bBoth = bCatchUp;
			Run([You, Them, Sea, Z, Stern, bBoth](float Now) { if (Now >= Sea) { You->Z = Z + (float)Stern.Z; if (bBoth) { Them->Z = Z + (float)Stern.Z; } } });
		}
		Voyage(Rides, Sea, By);
		Air(0.f, TEXT("wind1"), 0.6f, TEXT("idle"), 0.4f); Air(Ramp, TEXT("wind1"), 0.7f); Air(Sea, TEXT("wind1"), 0.8f); Cues(Sea, TEXT("deck"));
		Sound(Ramp - 0.3f, TEXT("door"), 0.5f);
		Rest(T + 3.f);
	}

	// ------------------------------------------------------------------ everyone but you

	/** He asks at the back window. Nobody looks at the front seat. */
	void Everyone()
	{
		S.Name = TEXT("everyone but you");
		InCar(FVector(700, -40, 0));
		const FVector Rear = D.CarSeat(FMath::Min(3, FMath::Max(1, Party.Num()))); // the window they sit at
		const float Step = bTall ? 112.f : 0.f; // he has to climb up to a plow
		FMoPlayer* Marshal = Stranger(TEXT("marshal"), TEXT("marshal"), OnCar(Rear.X + 6, 134, Step), -90.f);
		MoAct(M, *Marshal, 0.f, TEXT("window_ask"), true, 0.f);
		D.AddPointLight(D.Root, OnCar(Rear.X + 4, 92, Seat.Z + 52), FLinearColor(1.f, 0.86f, 0.66f), 5.f, 420.f, true); // his flashlight
		Still(0.f, OnCar(Front + 205, -104, Seat.Z + 62), OnCar(Seat.X - 44, 6, Seat.Z + 42), 36.f);
		float T = Until(TEXT("right here"), 1.6f, 0.5f);
		const float You = T + 0.3f;
		Driver(You);
		T = Rest(You + 0.5f, 0.4f) + 1.f;

		// the pier. The boat has gone without you, and it is snowing into your own footprints
		const float Dock = T;
		Dark(Dock, 0.8f, 1.6f);
		S.Length = Dock + 16.f;
		CarAboard(Dock);
		Sail(Dock - 0.02f, S.Length, FVector(9200, 1500, 0));
		const FVector2D Mark = At(2260, 4);
		GetOut(TEXT("player"), Dock, [Dock, Mark, Z = (float)O.Z + 60.f](FMoPlayer& P, FWRMoment& Now)
		{
			MoPlace(P, Dock, Mark, 0.f); P.Z = Z;
			MoAct(Now, P, Dock + 0.01f, TEXT("stand_dead"), true, 0.f);
			MoAct(Now, P, Dock + 9.f, TEXT("look_down"), true, 1.2f, 0.7f);
		});
		TArray<TWeakObjectPtr<USceneComponent>> Prints;
		D.AddTracks({ W(1700, 74, 61), W(1960, 34, 61), W(2246, 4, 61) }, 1.f, &Prints);
		for (const TWeakObjectPtr<USceneComponent>& P : Prints) { Show(P.Get(), Dock, true); }
		Run([Prints, Dock](float Now)
		{
			// the oldest first
			for (int32 i = 0; i < Prints.Num(); ++i)
			{
				USceneComponent* P = Prints[i].Get();
				if (!P || Now < Dock) { continue; }
				const float Left = 1.f - MoEase((Now - Dock - 3.f - 0.55f * i) / 4.5f);
				P->SetRelativeScale3D(FVector(FMath::Max(0.0001f, 0.3f * Left), FMath::Max(0.0001f, 0.13f * Left), 0.016f));
			}
		});
		USceneComponent* White = D.AddShape(D.Root, D.Cube, W(2150, 0, 60.5f), FRotator::ZeroRotator, FVector(11, 4.6f, 0.02f), FLinearColor(0.75f, 0.8f, 0.9f));
		D.ApplyArtSurface(Cast<UStaticMeshComponent>(White), TEXT("snow_ground"), 4.f);
		Show(White, Dock, true);
		Keep(Dock, W(1190, 44, 60 + 196), W(2690, 330, 118), 40.f);
		Marshal->Until = Dock;
		Air(0.f, TEXT("wind1"), 0.5f, TEXT("idle"), 0.5f); Air(Dock, TEXT("wind2"), 0.9f); Cues(Dock, TEXT("pier"));
		Sound(Dock - 0.7f, TEXT("engines"), 0.5f);
	}

	// ------------------------------------------------------------------ all home

	/** He has you down already. The boat takes everybody else, and you are where that name is read. */
	void Home()
	{
		S.Name = TEXT("all home, at the harbor");
		const FString Hall = TEXT("church_hall");
		const FVector H = D.Stages[Hall].Origin;
		const auto In = [H](double X, double Y, double Z) { return H + FVector(X, Y, Z); };
		InCar(FVector(700, -40, 0));
		const float Step = bTall ? 112.f : 0.f;
		FMoPlayer* Marshal = Stranger(TEXT("marshal"), TEXT("marshal"), OnCar(Seat.X + 4, 134, Step), -90.f);
		D.HoldProp(Marshal, FMoProp::Page);
		MoAct(M, *Marshal, 0.f, TEXT("page_tick"), true, 0.f);
		D.AddPointLight(D.Root, OnCar(Seat.X + 60, 104, Seat.Z + 62), FLinearColor(1.f, 0.86f, 0.66f), 3.5f, 480.f, true);
		Still(0.f, OnCar(Front + 215, -92, Seat.Z + 66), OnCar(Seat.X - 24, 26, Seat.Z + 44), 38.f);
		float T = Say(2.2f) + 0.3f; // "You're all set."
		Sound(1.5f, TEXT("mo_scratch"), 0.6f);
		const float You = T;
		Driver(You);
		T = Say(You + 0.3f) + 0.3f; // "You missed one."
		// his finger goes from one to the next, and past you without stopping
		const float Count = T;
		Still(Count, OnCar(Front + 215, -92, Seat.Z + 66), OnCar(Seat.X - 24, 26, Seat.Z + 44), 38.f);
		MoAct(M, *Marshal, Count + 0.2f, TEXT("page_count"), true, 0.4f);
		T = Until(TEXT("Thomas Ware"), Count + 2.6f, 0.4f) + 1.2f;

		const float Dim = T;
		Dark(Dim, 1.f, 1.6f);
		// a chair for each name, and no chair is empty
		for (int32 i = 0; i < 8; ++i) { D.AddChair(H + HaSeat(i)); }
		D.AddCandle(H + HaCandle);
		static const TCHAR* Others[7] = { TEXT("husband"), TEXT("mourner_woman"), TEXT("queue_man"), TEXT("wife"), TEXT("roofer"), TEXT("hall1"), TEXT("mourner_man2") };
		const auto Sit = [&](const TCHAR* Name, const TCHAR* Look, const FVector& Place) { FMoPlayer* P = Stranger(Name, Look, H + Place, 0.f, TEXT("hall_sit")); P->From = Dim; return P; };
		for (int32 i = 2; i < 8; ++i) { Sit(*FString::Printf(TEXT("home%d"), i), Others[i - 1], HaSeat(i)); }
		for (int32 i = 2; i < 6; ++i) { Sit(HaLocals[i], HaLocals[i], FVector(HaPlaces[i].X, HaPlaces[i].Y, 0)); }
		FMoPlayer* Woman = Sit(TEXT("townswoman"), TEXT("townswoman"), HaSeat(1));
		FMoPlayer* Clerk = Stranger(TEXT("clerk"), TEXT("clerk"), In(945, 0, 0), 180.f, TEXT("hall_write"), 0.97f);
		Clerk->From = Dim;
		Marshal->Until = Dim;
		GetOut(TEXT("player"), Dim, [Dim, H](FMoPlayer& P, FWRMoment& Now)
		{
			P.Z = (float)H.Z;
			MoPlace(P, Dim, MoFlat(H + HaSeat(0)), 0.f);
			MoAct(Now, P, Dim + 0.01f, TEXT("hall_sit"), true, 0.f);
		});
		GoTo(Dim, Hall);
		{ AWRDirector* Dir = &D; MoCue(S, Dim + 0.001f, [Dir, Hall]() { Dir->DouseLamps(Hall, true); }); }
		// the clerk over her page, and the front of the room; then you, who sit up when the name is read; then everybody, from behind
		Still(Dim, In(1010, 100, 142), In(560, -10, 102), 62.f);
		T = Say(Dim + 2.4f) + 0.5f;
		Still(T, In(716, 62, 128), In(588, 114, 121), 44.f);
		{ const float Up = T; FWRMoment* Now = &M; MoCue(S, Up, [Now, Up]() { if (FMoPlayer* P = Now->Player(TEXT("player"))) { MoAct(*Now, *P, Up + 0.3f, TEXT("hall_sit_up"), true, 0.5f); } }); }
		T = Say(T + 1.9f) + 0.5f;
		const float End = T;
		Keep(End, In(398, -34, 142), In(700, 190, 84), 58.f, H);
		MoAct(M, *Woman, End + 0.5f, TEXT("hall_turn"), true, 0.5f, 0.7f, true);
		T = Rest(End + 1.1f);
		S.Length = FMath::Max(End + 7.f, T + 3.5f);
		Air(0.f, TEXT("wind1"), 0.5f, TEXT("idle"), 0.5f); Air(Dim, TEXT("wind1"), 0.2f, TEXT("hall"), 0.7f);
		Sound(End + 1.1f, TEXT("all_home"), 0.7f);
	}
	/** The rest of it is somewhere else: in the black before a cut. */
	void GoTo(float T, const FString& Stage)
	{
		AWRDirector* Dir = &D;
		MoCue(S, T, [Dir, Stage]() { Dir->CurStage = Dir->MomentStage = Stage; Dir->UseLook(); if (Dir->CarRoot) { Dir->CarRoot->SetVisibility(false, true); } });
		S.After.Stage = Stage; S.After.bSeated = false; S.After.bCar = false; S.After.bEmpty = true;
	}

	// ------------------------------------------------------------------ Mr. Pell

	/** A warm room, a page, and somebody who believes you is on the way down. */
	void Pell()
	{
		S.Name = TEXT("Mr. Pell");
		// over the harbor sheds, looking back up the mountain
		const FVector R(1480, -2700, 620);
		const auto In = [this, R](double X, double Y, double Z) { return O + R + FVector(X, Y, Z); };
		USceneComponent* G = D.AddGroup(D.Root, O + R);
		const FLinearColor Wall(0.17f, 0.13f, 0.085f), Wood(0.09f, 0.05f, 0.028f), Steel(0.06f, 0.06f, 0.065f);
		D.Box(G, FVector(30, 0, -6), FVector(460, 400, 12), Wood * 0.7f); D.Box(G, FVector(30, 0, 256), FVector(460, 400, 12), Wall);
		D.Box(G, FVector(30, -206, 125), FVector(460, 12, 262), Wall); D.Box(G, FVector(30, 206, 125), FVector(460, 12, 262), Wall); D.Box(G, FVector(266, 0, 125), FVector(12, 400, 262), Wall);
		// the window behind the chair takes most of the wall
		D.Box(G, FVector(-206, 0, 46), FVector(12, 400, 92), Wall); D.Box(G, FVector(-206, 0, 237), FVector(12, 400, 38), Wall);
		for (const float Y : { -186.f, 186.f }) { D.Box(G, FVector(-206, Y, 155), FVector(12, 28, 128), Wall); }
		for (const float Y : { -58.f, 58.f }) { D.Box(G, FVector(-206, Y, 155), FVector(6, 5, 128), Wood); }
		D.Box(G, FVector(62, 0, 72), FVector(76, 168, 5), Wood); D.Box(G, FVector(62, -78, 35), FVector(66, 6, 70), Wood); D.Box(G, FVector(62, 78, 35), FVector(66, 6, 70), Wood);
		// the chair, and the four bolts that hold it to the floor
		USceneComponent* Chair = D.AddChair(O + R + FVector(-16, 0, 0), false);
		for (const float X : { -18.f, 18.f }) { for (const float Y : { -19.f, 19.f }) { D.Box(Chair, FVector(X, Y, 1), FVector(13, 13, 2), Steel); D.AddShape(Chair, D.Cylinder, FVector(X + 4.4f, Y + (Y > 0 ? 4.4f : -4.4f), 2.8f), FRotator::ZeroRotator, FVector(0.032f, 0.032f, 0.022f), FLinearColor(0.42f, 0.4f, 0.36f)); } }
		// the microphone, the lamp, the page
		D.AddShape(G, D.Cylinder, FVector(66, -30, 75.5f), FRotator::ZeroRotator, FVector(0.13f, 0.13f, 0.02f), Steel); D.AddShape(G, D.Cylinder, FVector(62, -30, 88), FRotator(14, 0, 0), FVector(0.018f, 0.018f, 0.26f), Steel);
		D.AddShape(G, D.Cylinder, FVector(56, -30, 103), FRotator(62, 0, 0), FVector(0.05f, 0.05f, 0.11f), FLinearColor(0.35f, 0.35f, 0.36f));
		D.AddShape(G, D.Cylinder, FVector(76, 52, 92), FRotator::ZeroRotator, FVector(0.02f, 0.02f, 0.36f), Steel); D.AddShape(G, D.Cone, FVector(76, 52, 114), FRotator::ZeroRotator, FVector(0.26f, 0.26f, 0.15f), FLinearColor(0.05f, 0.16f, 0.09f));
		D.AddShape(G, D.Sphere, FVector(76, 52, 106), FRotator::ZeroRotator, FVector(0.06f), FLinearColor(1.f, 0.7f, 0.38f) * 7.f, true, false);
		D.AddPointLight(G, FVector(76, 50, 101), FLinearColor(1.f, 0.7f, 0.4f), 20.f, 560.f, true);
		D.AddPointLight(G, FVector(60, 60, 226), FLinearColor(1.f, 0.68f, 0.4f), 9.f, 520.f, false);
		Sheet(G, FVector(38, 2, 75), FRotator(0, 180, 0), 9);

		// the mountain, black, and the road that comes down it. A light for each lamp of each car
		for (int32 i = 0; i < 4; ++i) { static const FVector Peak[4] = { { -11500, -5200, -1500 }, { -12500, -1200, -1500 }, { -11000, 2600, -1600 }, { -12000, 7000, -1500 } }; D.AddShape(D.Root, D.Cone, O + Peak[i], FRotator::ZeroRotator, FVector(95 + 8 * i, 110 - 6 * i, 72 - 7 * (i % 3)), FLinearColor(0.004f, 0.005f, 0.008f), false, false); }
		TArray<FVector> Road = { W(-8100, 300, 1960), W(-7700, 1900, 1730), W(-7100, 500, 1420), W(-6500, 1700, 1130), W(-5900, 700, 860) };
		float Long = 0.f; for (int32 i = 1; i < Road.Num(); ++i) { Long += (float)FVector::Dist(Road[i - 1], Road[i]); }
		TArray<TWeakObjectPtr<USceneComponent>> Cars;
		for (int32 i = 0; i < 11; ++i)
		{
			USceneComponent* C = D.AddGroup(D.Root, Road[0]);
			for (const float Y : { -34.f, 34.f }) { D.AddShape(C, D.Sphere, FVector(0, Y, 0), FRotator::ZeroRotator, FVector(0.5f), FLinearColor(1.f, 0.9f, 0.7f) * 16.f, true, false); }
			Cars.Add(C);
		}

		FMoPlayer* Grey = Stranger(TEXT("grey"), TEXT("greyman"), In(120, 128, 0), -138.f, TEXT("stand_dead"));
		FMoPlayer* You = D.BorrowPlayer(TEXT("player"));
		if (!You) { return; }
		You->At = MoFlat(In(-16, 0, 0)); You->Z = (float)(O.Z + R.Z) - 13.f; You->Yaw = 0.f;
		MoAct(M, *You, 0.f, TEXT("desk_read"), true, 0.f);

		// low, at the bolts and your boots; you, reading; him, by the door; and then the window behind you
		Still(0.f, In(-118, -128, 26), In(-8, 4, 20), 40.f);
		float T = 3.6f;
		Still(T, In(118, -66, 122), In(-10, 4, 112), 38.f);
		T = Until(TEXT("Once more"), T + 0.8f) + 0.5f;
		Still(T, In(-72, -96, 132), In(128, 132, 150), 40.f);
		T = Say(T + 0.7f) + 0.8f;
		const float End = T;
		Keep(End, In(246, -96, 142), In(-206, 96, 118), 54.f);
		T = Rest(End + 1.8f);
		S.Length = FMath::Max(End + 13.f, T + 5.f);
		const float Sec = S.Length;
		Run([Cars, Road, Long, Sec](float Now)
		{
			for (int32 i = 0; i < Cars.Num(); ++i)
			{
				USceneComponent* C = Cars[i].Get();
				if (!C) { continue; }
				float Far = FMath::Clamp(Long * 0.86f - 760.f * i + 26.f * (Now - Sec), 1.f, Long - 1.f);
				int32 k = 1; while (k < Road.Num() - 1 && Far > FVector::Dist(Road[k - 1], Road[k])) { Far -= (float)FVector::Dist(Road[k - 1], Road[k]); ++k; }
				C->SetWorldLocation(Road[k - 1] + (Road[k] - Road[k - 1]).GetSafeNormal() * (double)Far);
			}
		});
		CarAboard(0.001f); S.During.bCar = true; S.During.CarAt = S.After.CarAt;
		MoAct(M, *Grey, 0.f, TEXT("stand_dead"), true, 0.f);
		Air(0.f, TEXT("wind1"), 0.15f);
		MoOpen();
	}
	void MoOpen(float In = 1.2f) { MoFade(S, 0.f, In, 1.f, 0.f); }

	// ------------------------------------------------------------------ the Lamplight

	/** Exactly the right number of places. */
	void Lamplight()
	{
		S.Name = TEXT("the Lamplight, and it is ten past");
		const FVector Di = D.Stages[TEXT("diner")].Origin;
		const auto In = [Di](double X, double Y, double Z) { return Di + FVector(X, Y, Z); };
		D.DinerDoor();
		TArray<FString> All = Party; All.Insert(TEXT("player"), 0);
		const int32 Many = FMath::Min(All.Num(), 9);
		for (int32 i = 0; i < Many; ++i)
		{
			USceneComponent* Place = D.LayPlace(i);
			FMoPlayer* P = D.BorrowPlayer(All[i]);
			if (!P) { continue; }
			const FVector At1 = DiSeat(i);
			P->At = MoFlat(Di + At1); P->Yaw = (float)At1.Z; P->Z = (float)Di.Z;
			MoAct(M, *P, -3.1f * (i + 1), TEXT("sit_cup"), true, 0.f);
			if (i == 0) { MoAct(M, *P, 4.6f, TEXT("sit_look"), true, 0.7f, 1.f, false); Show(Place, 2.2f, true); } // the last one is yours
		}
		FMoPlayer* Waitress = Stranger(TEXT("waitress"), TEXT("waitress"), In(622, 176, 0), -104.f, nullptr, 0.97f);
		MoAct(M, *Waitress, 0.f, TEXT("lay_place"), false, 0.f);
		MoAct(M, *Waitress, 4.4f, TEXT("stand_dead"), true, 0.8f);
		Stranger(TEXT("regular"), TEXT("regular"), In(DiStool[0], 350, 0), 90.f, TEXT("stool_eat")); Stranger(TEXT("local2"), TEXT("local2"), In(DiStool[1], 350, 0), 90.f, TEXT("stool_eat"));

		// the table; then the clock over the hatch, as it was when you came in; then the road
		Still(0.f, In(884, 226, 154), In(606, 100, 116), 54.f);
		float T = Say(4.7f) + 0.4f;
		T = Say(T) + 0.3f;
		Still(T, In(600, 306, 140), In(596, 609, 228), 46.f);
		T = Rest(T + 0.6f) + 1.2f;

		const float Road = T;
		Dark(Road, 0.5f, 1.4f);
		S.Length = Road + 14.f;
		// your car, as white as everything else out here
		const FVector Car = Di + D.Stages[TEXT("diner")].CarPos;
		USceneComponent* Snow = D.AddGroup(D.Root, FVector(Car.X, Car.Y, Di.Z), FRotator(0, D.Stages[TEXT("diner")].CarYaw, 0));
		const auto Heap = [&](const FVector& Where, const FVector& Size) { D.ApplyArtSurface(D.AddShape(Snow, D.Sphere, Where, FRotator::ZeroRotator, Size, FLinearColor(0.8f, 0.84f, 0.92f)), TEXT("snow_ground"), 2.f); };
		const float Top = bTall ? 300.f : Seat.Z + 84.f, Mid = Seat.X - 60.f;
		Heap(FVector(Mid, 0, Top), FVector(2.7f, 1.8f, 0.42f)); Heap(FVector(Front - 58, 0, bTall ? 130 : 96), FVector(1.5f, 1.8f, 0.34f)); Heap(FVector(Back + 30, 0, bTall ? 130 : 104), FVector(0.9f, 1.8f, 0.4f));
		for (const float Y : { -118.f, 118.f }) { Heap(FVector((Front + Back) * 0.5f, Y, 4), FVector((Front - Back) / 100.f, 0.9f, 0.6f)); }
		// somebody else sees the light. They are not going fast, and then they are going slower
		const FVector From = In(-3600, -1130, 0), To = In(330, -1130, 0);
		USceneComponent* Other = D.AddSeqVehicle(true, TEXT("estate"), From, 0.f, FLinearColor(0.1f, 0.1f, 0.12f), 60.f);
		{
			TWeakObjectPtr<USceneComponent> C = Other; const float T0 = Road + 2.2f, T1 = Road + 12.6f;
			Run([C, From, To, T0, T1](float Now) { const float A = FMath::Clamp((Now - T0) / (T1 - T0), 0.f, 1.f); if (C.IsValid()) { C->SetWorldLocation(FMath::Lerp(From, To, (double)(1.f - (1.f - A) * (1.f - A)))); } });
		}
		Keep(Road, In(1450, -1890, 168), In(60, 0, 176), 52.f, Di);
		{
			AWRDirector* Dir = &D;
			const auto Room = [Dir](float Wind, float Bed, float Tune) { if (Dir->Audio) { Dir->Audio->SetLoop(UWRAudio::Wind, Wind > 0.5f ? TEXT("wind2") : TEXT("wind_car"), Wind); Dir->Audio->SetLoop(UWRAudio::Bed, TEXT("diner"), Bed); Dir->Audio->SetLoop(UWRAudio::Extra, TEXT("diner_tune"), Tune); } };
			MoCue(S, 0.f, [Room]() { Room(0.35f, 1.f, 1.f); });
			MoCue(S, Road, [Room]() { Room(0.9f, 0.f, 0.2f); });
		}
		MoOpen();
	}

	// ------------------------------------------------------------------ the names

	/** You read, and they go. */
	void Names()
	{
		S.Name = TEXT("the names");
		CarAboard(0.001f); S.During.bCar = true; S.During.CarAt = S.After.CarAt;
		const FVector2D Mark = At(1120, -30);
		FMoPlayer* You = D.BorrowPlayer(TEXT("player"));
		if (!You) { return; }
		You->At = Mark; You->Yaw = 180.f; You->Z = (float)O.Z;
		MoAct(M, *You, 0.f, TEXT("page_read"), true, 0.f);
		D.HoldProp(You, FMoProp::Page);
		FMoPlayer* Marshal = Stranger(TEXT("marshal"), TEXT("marshal"), W(1236, 124), 206.f, TEXT("stand_dead"));

		// the hill: four slopes of snow over the road, between the trees
		static const float Edge[5] = { -500, -1700, -3200, -4700, -7500 };
		for (int32 i = 1; i < 5; ++i)
		{
			const FVector A = W(Edge[i - 1], 0, Hill(Edge[i - 1])), B = W(Edge[i], 0, Hill(Edge[i])), Way = B - A;
			const FRotator Turn(FMath::RadiansToDegrees(FMath::Atan2((float)Way.Z, (float)Way.Size2D())), 180, 0);
			D.ApplyArtSurface(D.Box(D.Root, (A + B) * 0.5 - Turn.RotateVector(FVector(0, 0, 40)), FVector(Way.Size() + 30., 11000, 80), FLinearColor(0.75f, 0.8f, 0.9f), Turn), TEXT("snow_ground"), 30.f);
		}
		// as far from each other as graves are. The rows go on past both sides of the picture
		static const TCHAR* Who[9] = { TEXT("mourner_man2"), TEXT("wife"), TEXT("roofer"), TEXT("mourner_woman"), TEXT("husband"), TEXT("hall3"), TEXT("queue_man"), TEXT("hall1"), TEXT("cellarman") };
		TArray<FMoPlayer*> There;
		for (int32 Row = 0; Row < 4; ++Row)
		{
			for (int32 k = 0; k < (Row % 2 ? 4 : 5); ++k)
			{
				const double X = -760 - 520 * Row, Y = (Row % 2 ? -465 : -620) + 310 * k;
				FMoPlayer* P = Stranger(*FString::Printf(TEXT("name%d"), There.Num()), Who[(There.Num() * 4) % 9], W(X, Y, Hill(X) - 4), 0.f, TEXT("stand_dead"));
				There.Add(P);
			}
		}

		D.AddPointLight(D.Root, W(930, 40, 260), FLinearColor(1.f, 0.76f, 0.68f), 16.f, 700.f, true); // what the first light does to two faces
		Sail(1.f, 34.f, FVector(12000, 2600, 0));
		// from the hill: you, him, and the boat going out behind you both
		Still(0.f, W(690, 160, 158), W(1230, -8, 148), 40.f);
		float T = Until(TEXT("Thomas Ware"), 2.4f, 0.4f) + 0.3f;
		// over your shoulder. Nobody up there has a face at this distance
		const FVector Eye = W(1330, -96, 172), Look = W(-1300, 420, 250);
		const float Read = T;
		Still(Read, Eye, Look, 40.f);
		T = Say(Read + 1.f) + 0.3f;
		const float Leave = Say(T) + 0.1f; // the first name is enough for the first of them; then one after the other
		T = Until(TEXT("That's all of them"), Leave, 0.25f);
		// not in rows and not in order
		const float Each = FMath::Max(0.55f, (T - Read - 6.f) / There.Num());
		for (int32 i = 0; i < There.Num(); ++i)
		{
			FMoPlayer& P = *There[(i * 7 + 2) % There.Num()];
			const float Go = Read + 3.f + Each * i;
			MoFace(P, Go, i % 2 ? 176.f : -176.f, 1.3f);
			MoGo(P, Go + 1.1f, { FVector2D(P.At.X - 3300, P.At.Y * 0.95 + O.Y * 0.05) }, 98.f + 7.f * (i % 3));
		}
		const float Ask = T + 0.6f;
		Still(Ask, W(842, 196, 160), W(1216, 60, 152), 36.f);
		T = Until(TEXT("Pinegate"), Ask + 0.5f) + 0.3f;
		for (FMoPlayer* P : There) { P->Until = T; }

		// the page itself, and a line through what it says last
		const float Paper = T;
		const FVector Held = W(1120 - 34, -30, 117);
		USceneComponent* Close = Sheet(D.Root, Held + FVector(0, 0, 900), FRotator(0, 180, 0), 12); // the same page, where nothing is in the way of the lens
		D.Box(Close, FVector(-9.6f, 2.f, 0.2f), FVector(0.8f, 11, 0.1f), FLinearColor(0.02f, 0.02f, 0.03f)); D.Box(Close, FVector(-12.2f, 5.5f, 0.2f), FVector(0.5f, 6, 0.1f), FLinearColor(0.02f, 0.03f, 0.08f));
		D.Box(Close, FVector(-4, 0, -12), FVector(90, 120, 6), FLinearColor(0.03f, 0.026f, 0.024f)); // your coat under it
		D.AddPointLight(Close, FVector(-30, -34, 60), FLinearColor(1.f, 0.82f, 0.72f), 1.6f, 240.f, true);
		USceneComponent* Stroke = D.AddGroup(Close, FVector(-9.4f, -4.4f, 0.4f), FRotator(0, -2, 0));
		D.Box(Stroke, FVector(0, 6.5f, 0), FVector(0.5f, 13, 0.12f), FLinearColor(0.01f, 0.015f, 0.05f));
		Still(Paper, Held + FVector(25, 0, 949), Held + FVector(3.f, 0, 900), 58.f);
		T = Rest(Paper + 0.6f);
		const float Cross = FMath::Max(Paper + 3.2f, T);
		S.Length = Cross + 12.f;
		{ TWeakObjectPtr<USceneComponent> L = Stroke; Run([L, Cross](float Now) { if (L.IsValid()) { L->SetRelativeScale3D(FVector(1, FMath::Max(0.001f, MoEase((Now - Cross) / 0.7f)), 1)); } }); }
		Cues(Cross, TEXT("line"));
		// and nobody
		const float Empty = Cross + 2.f;
		MoAct(M, *You, Empty, TEXT("stand_dead"), true, 0.f);
		for (FMoProp& H : You->Props) { H.From = -1.e6f; }
		Keep(Empty, Eye, W(-1300, 240, 250), 40.f);
		Marshal->Until = Empty;
		Ground(&FWREnding::Hill, 0.f, S.Length + 1.f);
		Air(0.f, TEXT("wind1"), 0.6f); Air(Read, TEXT("wind1"), 0.35f); Air(Empty, TEXT("wind1"), 0.15f); Cues(Empty, TEXT("empty"));
		Sound(0.5f, TEXT("engines"), 0.4f);
		MoOpen(2.f);
	}

	// ------------------------------------------------------------------ everybody answers

	/** Whoever you helped comes down the hill and says who they are. One picture each, and behind them there are more every time. */
	void Answers()
	{
		S.Name = TEXT("everybody answers");
		InCar(FVector(980, 330, 0));
		struct FFace { const TCHAR* Voice; const TCHAR* Look; float Size; };
		static const FFace Faces[] = {
			{ TEXT("townsman"), TEXT("townsman"), 1.02f }, { TEXT("flare"), TEXT("flareman"), 1.f }, { TEXT("market_father"), TEXT("husband"), 1.f }, { TEXT("mother"), TEXT("woman"), 0.97f }, { TEXT("boy"), TEXT("kiddiner"), 0.74f },
			{ TEXT("hatchet"), TEXT("cellarwoman"), 0.97f }, { TEXT("redbag"), TEXT("sleeper"), 1.f }, { TEXT("paramedic"), TEXT("wife"), 0.98f }, { TEXT("cashier"), TEXT("north1"), 1.f }, { TEXT("vet"), TEXT("mourner_woman"), 0.98f },
			{ TEXT("digger"), TEXT("roofer"), 1.02f }, { TEXT("hunter"), TEXT("cellarman"), 1.f }, { TEXT("ham"), TEXT("hall3"), 0.97f }, { TEXT("ringer"), TEXT("regular"), 1.f }, { TEXT("tractor"), TEXT("hall1"), 0.98f } };

		FMoPlayer* Marshal = Stranger(TEXT("marshal"), TEXT("marshal"), W(1160, -30), 180.f, TEXT("page_read"));
		D.HoldProp(Marshal, FMoProp::Page);
		FMoPlayer* You = D.BorrowPlayer(TEXT("player"));
		if (!You) { return; }
		You->At = At(1092, 142); You->Yaw = 188.f; You->Z = (float)O.Z;

		// what comes down the hill stops where its lamps are behind whoever walks up
		const bool bBus = Find(TEXT("school bus")) != INDEX_NONE;
		const TCHAR* Kind = bBus ? TEXT("bus") : TEXT("pickup");
		USceneComponent* Come = D.AddSeqVehicle(true, Kind, W(-5200, -60, 0), 0.f, bBus ? FLinearColor(0.5f, 0.3f, 0.02f) : FLinearColor(0.1f, 0.1f, 0.12f), 46.f);
		const float There = 7.4f, StopX = bBus ? -430.f : -130.f;
		{
			TWeakObjectPtr<USceneComponent> C = Come; const FVector From = W(-5200, -60, 0), To = W(StopX, -60, 0);
			Run([C, From, To, There](float Now) { const float A = FMath::Clamp(Now / There, 0.f, 1.f); if (C.IsValid()) { C->SetWorldLocation(FMath::Lerp(From, To, (double)(1.f - (1.f - A) * (1.f - A)))); } });
		}
		Still(0.f, W(1420, -190, 168), W(200, 90, 150), 46.f);
		// "Ask them."
		const int32 Voices = Lines.Num();
		float T = 1.6f;
		while (Next < Voices && Lines[Next].Speaker != TEXT("player")) { bool bGuest = false; for (const FFace& F : Faces) { bGuest = bGuest || Lines[Next].Speaker == F.Voice; } if (bGuest) { break; } T = Say(T) + 0.2f; }
		if (Next < Voices && Lines[Next].Speaker == TEXT("player")) { T = Say(T) + 0.2f; }
		T = FMath::Max(T, There + 0.6f);

		D.AddPointLight(D.Root, W(985, -190, 310), FLinearColor(1.f, 0.78f, 0.52f), 60.f, 1100.f, true); // the lamp at the gate: they walk into it
		TArray<FMoPlayer*> All; int32 n = 0;
		const FVector2D Up = At(792, -34);
		while (Next < Voices)
		{
			const FString Who = Lines[Next].Speaker;
			const bool bOurs = Party.Contains(Who);
			const FFace* Face = nullptr;
			for (const FFace& F : Faces) { if (Who == F.Voice) { Face = &F; } }
			if (!bOurs && !Face) { T = Say(T) + 0.2f; continue; }
			// out of the dark between the lamps; whoever has answered stands behind them, a little further back each time
			const float On = T; const FVector2D Start = At(560, n % 2 ? 60 : -140), Behind = At(610 - 78 * (n / 6), (n % 2 ? 128 : -196) + (n % 2 ? 66 : -66) * ((n % 6) / 2) + 20 * (n / 6));
			const auto Do = [On, Start, Up, Behind](FMoPlayer& P)
			{
				MoPlace(P, On, Start, MoYaw(Start, Up));
				MoGo(P, On + 0.02f, { Up }, 104.f);
				MoFace(P, MoArrive(On, Start, { Up }, 104.f) - 0.4f, 0.f, 0.5f);
			};
			FMoPlayer* P = bOurs ? D.BorrowPlayer(Who) : Stranger(*FString::Printf(TEXT("answer%d"), n), Face->Look, FVector(Start.X, Start.Y, O.Z), 0.f, nullptr, Face->Size);
			if (P)
			{
				P->Z = (float)O.Z;
				if (bOurs) { Aways.Add(P); } else { P->From = On; }
				Do(*P);
				All.Add(P);
			}
			const float Size = Face ? Face->Size : 1.f;
			// two places for the camera, one after the other
			if (n % 2) { Still(On, W(1010, 96, 150), W(792, -40, 148 * (0.6 + 0.4 * Size)), 40.f); } else { Still(On, W(1040, -120, 152), W(792, -30, 148 * (0.6 + 0.4 * Size)), 40.f); }
			T = Say(On + 1.f) + 0.25f;
			if (P) { MoPlace(*P, T, Behind, MoYaw(Behind, At(1160, -30))); }
			++n;
		}
		// he has nobody left to look at but you
		const float Look = T;
		Still(Look, W(946, 214, 166), W(1160, -26, 154), 36.f);
		MoFace(*Marshal, Look + 0.6f, 112.f, 1.f);
		MoAct(M, *Marshal, Look + 0.5f, TEXT("stand_dead"), true, 0.8f);
		MoFace(*You, Look - 0.01f, MoYaw(You->At, At(1160, -30)), 0.f);

		// the deck. Everybody looks back, and it has stopped snowing
		const float Sea = Look + 4.2f;
		Dark(Sea, 0.8f, 1.6f);
		S.Length = Sea + 14.f;
		const FVector Stern(16000, 0, 300);
		Deck(O + Stern, true);
		static const float Places[16][2] = { { 46, 10 }, { 48, -58 }, { 44, 82 }, { 104, -22 }, { 106, 48 }, { 46, 150 }, { 100, 116 }, { 50, -126 }, { 104, -92 }, { 160, 14 }, { 158, 84 }, { 102, 184 }, { 162, -56 }, { 158, 152 }, { 48, 218 }, { 106, -160 } };
		TArray<FMoPlayer*> Crowd = All; Crowd.Insert(You, 0);
		for (int32 i = 0; i < Crowd.Num(); ++i)
		{
			FMoPlayer& P = *Crowd[i];
			if (i >= 16) { P.Until = P.Who.IsEmpty() ? Sea : 1.e6f; MoPlace(P, Sea, At(Stern.X + 230, 300 + 60 * (i - 16)), 180.f); continue; }
			MoPlace(P, Sea, At(Stern.X + Places[i][0], Places[i][1]), 180.f + (Places[i][1] > 90 ? 9.f : Places[i][1] < -60 ? -9.f : 0.f));
			MoAct(M, P, Sea + 0.01f, Places[i][0] < 60 ? TEXT("rail") : TEXT("stand_dead"), true, 0.f);
		}
		{
			const TArray<FMoPlayer*> Aboard = Crowd; const float Z = (float)O.Z;
			Run([Aboard, Sea, Z, Stern](float Now) { for (FMoPlayer* P : Aboard) { P->Z = Z + (Now >= Sea ? (float)Stern.Z : 0.f); } });
		}
		CarAboard(Sea);
		Marshal->Until = Sea;
		{ AWRDirector* Dir = &D; MoCue(S, Sea - 0.4f, [Dir]() { Dir->SnowTarget = 0.f; }); }
		Keep(Sea, O + Stern + FVector(-440, 40, 142), O + Stern + FVector(40, 116, 128), 48.f);
		Air(0.f, TEXT("wind2"), 0.7f); Air(There, TEXT("wind1"), 0.6f, TEXT("idle"), 0.5f); Air(Look, TEXT("wind1"), 0.25f); Cues(Look, TEXT("look")); Air(Sea, TEXT("wind1"), 0.f); Cues(Sea, TEXT("deck"));
		MoOpen();
	}

	/** The endings that are acted. To drop one, take its line out: it is read then, like the others. */
	static void (FWREnding::*Acted(const FString& Result))()
	{
		if (Result == TEXT("save_a_seat")) { return &FWREnding::Glove; }
		if (Result == TEXT("arrived")) { return &FWREnding::Glove; } // the same scene when they do catch up
		if (Result == TEXT("everyone_but_you")) { return &FWREnding::Everyone; }
		if (Result == TEXT("all_home")) { return &FWREnding::Home; }
		if (Result == TEXT("mr_pell")) { return &FWREnding::Pell; }
		if (Result == TEXT("the_lamplight")) { return &FWREnding::Lamplight; }
		if (Result == TEXT("the_names")) { return &FWREnding::Names; }
		if (Result == TEXT("everybody_answers")) { return &FWREnding::Answers; }
		return nullptr;
	}
};

TSharedPtr<FWRSequence> AWRDirector::BuildEnding()
{
	const FWRScreen& Now = Game->GetScreen();
	const auto Scene = FWREnding::Acted(Now.Result);
	if (!Scene || !bRealWreck || !IsRealStage(TEXT("coast"))) { return nullptr; } // there is no version with basic shapes
	if (Now.Result == TEXT("all_home") && !IsRealStage(TEXT("church_hall"))) { return nullptr; }
	if (Now.Result == TEXT("the_lamplight") && (!IsRealStage(TEXT("diner")) || StageFor(Now.Stage) != TEXT("diner"))) { return nullptr; }
	if (Now.Result != TEXT("mr_pell") && Now.Result != TEXT("the_names") && Now.Result != TEXT("the_lamplight") && !(CarRoot && Game->HasCar())) { return nullptr; }
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	StartMoment(TEXT("ending:") + Now.Result, StageFor(Now.Stage));
	bCaptureSeq = true;
	FWREnding E(*this, *Out, Now.Result);
	(E.*Scene)();
	E.Finish();
	bCaptureSeq = false;
	if (!Out->Cams.Num()) { ClearSeqProps(); return nullptr; } // an ordinary arrival: nobody forgot a glove
	for (const TSharedPtr<FMoPlayer>& P : Moment->Players) { MoSettle(*P); }
	return Out;
}

bool AWRDirector::ShowsEnding() const { return PropsEvent.StartsWith(TEXT("ending:")) && Game && Game->GetScreen().Type == EWRScreenType::Ending; }

bool AWRDirector::PropsAreOld() const
{
	if (PropsEvent.IsEmpty() || ShowsEnding()) { return false; }
	return !Game->GetSeenEvents().Num() || Game->GetSeenEvents().Last() != PropsEvent;
}

/** What comes next on the page has pictures of its own, at the harbor. */
void AWRDirector::LeaveEnding()
{
	if (!ShowsEnding()) { return; }
	ClearSeqProps();
	NextHold = FWRHold();
	ApplyStage();
	CutFade = 1.f;
}

/** The boat is back at the pier. */
void AWRDirector::EndEnding()
{
	const FSceneLook* Harbor = SceneLooks.Find(TEXT("coast"));
	if (USceneComponent* Boat = Harbor ? Harbor->Named.FindRef(TEXT("ferry")).Get() : nullptr) { Boat->SetRelativeLocation(FVector::ZeroVector); }
}
