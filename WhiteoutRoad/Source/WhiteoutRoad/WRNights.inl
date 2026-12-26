// The nights n_who, n_tooth, n_trees, n_dog and n_midwife around a fire (six more in WRNightsMore.inl), n_above, n_chimney and n_chair in the room with the stove, n_buried and
// n_keys in the car. Included by WRMoments.cpp, whose helpers it uses. One opening shot, the choice, a short outcome for each answer: docs/moments.md.

namespace
{
	/** Where one of these nights is acted: 1 at a fire, 2 in the room, 3 in the car. 0: none of them. */
	int32 MoNight(const FString& Id)
	{
		static const TCHAR* AtFire[] = { TEXT("n_who"), TEXT("n_tooth"), TEXT("n_trees"), TEXT("n_dog"), TEXT("n_midwife"), TEXT("n_cell"), TEXT("n_ringing"), TEXT("n_ellen"), TEXT("n_awake"), TEXT("n_birthday"), TEXT("n_otherfire"), TEXT("h_walk"), TEXT("n_left") };
		static const TCHAR* InRoom[] = { TEXT("n_above"), TEXT("n_chimney"), TEXT("n_chair") };
		static const TCHAR* InCar[] = { TEXT("n_buried"), TEXT("n_keys"), TEXT("n_exhaust") };
		for (const TCHAR* X : AtFire) { if (Id == X) { return 1; } }
		for (const TCHAR* X : InRoom) { if (Id == X) { return 2; } }
		for (const TCHAR* X : InCar) { if (Id == X) { return 3; } }
		return Id == TEXT("h_seat") || Id == TEXT("x_found") ? 4 : 0; // beside the car
	}
}

/** What all of them need: cuts, the picture that stays behind the text, and people put into their places. */
struct FWRNight
{
	AWRDirector& D;
	FWRSequence& S;
	FWRMoment& M;
	FString Stage;
	/** The stage, the player's place on it, and the fire. */
	FVector O, C, Fire;
	bool bReal;
	/** The way the camera is from the fire. Behind the fire there are trees, not the car. */
	float Base = -70.f;
	TArray<FString> Party;
	/** They sit round the fire, not in the car or a room. */
	bool bFireside = false;

	FWRNight(AWRDirector& InD, FWRSequence& InS, const FVector& InC, const FString& EventId) : D(InD), S(InS), M(*InD.Moment), Stage(InD.MomentStage), C(InC)
	{
		O = D.Stages[Stage].Origin; Fire = M.Middle; bReal = D.IsRealStage(Stage);
		if (Stage == TEXT("campfire")) { Base = EventId == TEXT("n_otherfire") ? 143.4f : -88.f; } // the other fire is where there are no trees in between
		else if (Stage == TEXT("cabin") || Stage == TEXT("town_street")) { Base = (float)MoWayIn(Stage).Rotation().Yaw - 180.f; } // away from the house: strangers come and go where there is no wall
		Party = D.Game->GetPresentCompanions();
		Measure();
		bFireside = MoNight(EventId) == 1;
		if (Stage == TEXT("night_car") && bFireside) { Clear(EventId == TEXT("n_ellen")); }
	}
	/** Is this place in the car, or closer to it than that? */
	bool InCar(const FVector& P, double Far) const { const FVector Q = Car.InverseTransformPosition(P); return Q.X > Back - Far && Q.X < Front + Far && FMath::Abs(Q.Y) < (bTall ? (Q.X > Front - 140. ? 190. : 125.) : 98.) + Far; }
	/** A camera beside the fire is never inside the car or the blade of a plow: it comes closer until it is out of it. */
	FVector Out(FVector Eye, const FVector& Look) const { for (int32 i = 0; bFireside && i < 24 && InCar(Eye, 45.); ++i) { Eye += (Look - Eye).GetSafeNormal() * 15.; } return Eye; }
	/** Here the car stands beside the fire, and a snowplow is as long as three of the others. What happens at the edge of the light, and where the cameras are, goes round the fire until it is not in the way. */
	void Clear(bool bLane)
	{
		FVector Way; bool bBack = false;
		const TArray<FVector> Road = Lane(Way, bBack);
		const float From = Base;
		for (int32 i = 0; i < 24; ++i)
		{
			Base = From + (i % 2 ? 1.f : -1.f) * 15.f * ((i + 1) / 2);
			bool bFree = true;
			for (int32 k = 0; k < 15; ++k) { if (InCar(Woods(200 + 130 * (k / 3), -100 + 100 * (k % 3)), 45.)) { bFree = false; } }
			for (const float Deg : { -28.f, 0.f, 28.f }) { if (InCar(At(Deg, 460), 40.)) { bFree = false; } }
			if (bLane) { for (const FVector& P : { Hers(), His() }) { for (int32 k = 0; k < 40; ++k) { if (FVector::Dist2D(P, MoBend(Road, k / 40.)) < 98. + 200.) { bFree = false; } } } }
			if (bFree) { return; }
		}
		Base = From;
	}

	void Sound(float T, const TCHAR* Name, float Vol)
	{
		AWRDirector* Dir = &D; const FName N(Name);
		MoCue(S, T, [Dir, N, Vol]() { if (Dir->Audio) { Dir->Audio->PlayOnce(N, Vol); } }, true);
	}
	void Still(float T, const FVector& Eye, const FVector& Look, float FOV) { const FVector From = Out(Eye, Look); MoStill(MoCut(S, T, From, From, Look, Look, FOV, 0.f)); }
	/** The last shot, and the picture behind the text. It stays exactly as it was: the 0.12 is what GetShotView() turns down for the text, and that cuts heads off. */
	void Keep(float T, const FVector& Eye, const FVector& Look, float FOV) { DiHold(S.After, Out(Eye, Look) - O, Look - O, FOV, 0.12f); Still(T, Eye, Look, FOV); }
	void Show(USceneComponent* P, float T, bool bShow) { TWeakObjectPtr<USceneComponent> W = P; MoCue(S, T, [W, bShow]() { if (W.IsValid()) { W->SetVisibility(bShow, true); } }); }
	void Show(const TCHAR* Name, float T, bool bShow) { Show(D.SeqNamed.FindRef(Name).Get(), T, bShow); }
	/** Something that is there from T on. */
	void Later(USceneComponent* P, float T) { P->SetVisibility(false, true); Show(P, T, true); }
	/** Out before the cut at T and in again after it: time has gone by. */
	void Dark(float T, float Slow = 1.f) { MoFade(S, T - 0.9f, T, 0.f, 1.f); MoFade(S, T + 0.5f, T + 0.5f + Slow, 1.f, 0.f); }
	/** The fire is out and it is getting light. */
	void Morning(float T, const FVector& At)
	{
		AWRDirector* Dir = &D;
		const FVector Way = FRotator(0, Base, 0).RotateVector(FVector(1, 0, 0)), Side(-Way.Y, Way.X, 0);
		TWeakObjectPtr<UPointLightComponent> Dawn = D.AddPointLight(D.Root, At + Way * 260 - Side * 260 + FVector(0, 0, 430), FLinearColor(0.68f, 0.8f, 1.f), 0.f, 3200.f, true);
		MoCue(S, T, [Dir, Dawn]() { Dir->DouseFire(true); if (Dawn.IsValid()) { Dawn->SetIntensity(75.f); } });
	}

	/** Footprints that are there from T on. */
	void Prints(float T, const TArray<FVector>& Line, float Small = 1.f)
	{
		TArray<TWeakObjectPtr<USceneComponent>> All;
		D.AddTracks(Line, Small, &All);
		for (const TWeakObjectPtr<USceneComponent>& P : All) { if (P.IsValid()) { Later(P.Get(), T); } }
	}

	// ---------- round the fire: degrees from the side the camera is on, and how far out

	FVector At(float Deg, float Far, float Z = 0.f) const { return Fire + FRotator(0, Base + Deg, 0).RotateVector(FVector(Far, 0, 0)) + FVector(0, 0, Z); }
	float In(float Deg) const { return Base + Deg + 180.f; }
	/** Somebody of the party, put into a place on a cut. */
	FMoPlayer* Put(const FString& Who, float T, const FVector& Place, float Yaw, const TCHAR* Act = nullptr, bool bHold = true)
	{
		FMoPlayer* P = D.BorrowPlayer(Who);
		if (!P) { return nullptr; }
		MoPlace(*P, T, MoFlat(Place), Yaw);
		if (Act) { MoAct(M, *P, T, Act, bHold, 0.f); }
		return P;
	}
	FString Lead() const
	{
		const FString& L = D.Game->GetScreen().Lead;
		return Party.Contains(L) ? L : Party.Num() ? Party[0] : FString(TEXT("player"));
	}
	/** Somebody else than the one it is about. */
	FString Mate(const FString& L) const { for (const FString& W : Party) { if (W != L) { return W; } } return FString(TEXT("player")); }
	/** The player and the one it is about side by side across the fire from the camera, the others round it, lying down or sitting. */
	void Ring(float T, const TCHAR* Others, const TCHAR* You = TEXT("ground_sit"), const TCHAR* Theirs = TEXT("ground_sit"))
	{
		static const float Free[7] = { 238, 96, 276, 62, 304, 38, 330 };
		const FString L = Lead();
		if (L != TEXT("player")) { Put(L, T, At(194, 142), In(194), Theirs); }
		Put(TEXT("player"), T, At(L == TEXT("player") ? 178 : 150, 142), In(L == TEXT("player") ? 178 : 150), You);
		const bool bLie = FString(Others).StartsWith(TEXT("lie"));
		int32 n = 0;
		for (const FString& W : Party)
		{
			if (W == L) { continue; }
			const float Deg = Free[n % 7];
			// whoever lies has the fire in front of them: the body goes along it
			if (FMoPlayer* P = Put(W, T, At(Deg, bLie ? 178 : 146), In(Deg), Others)) { P->Keys.Last().Rate = 0.9f + 0.07f * (n % 4); }
			++n;
		}
	}
	/** The picture from across the fire. */
	void Across(float T, bool bKeep, float FOV = 46.f)
	{
		const FWRShot V = D.PickView(Stage, S.After.bOut, { { At(4, 460, 118), At(172, 60, 60) }, { At(-24, 460, 118), At(172, 60, 60) }, { At(28, 460, 118), At(172, 60, 60) } }, FOV);
		if (bKeep) { Keep(T, V.Pos, V.Look, FOV); } else { Still(T, V.Pos, V.Look, FOV); }
	}
	/** The same, with whoever stands behind them. */
	void Beyond(float T, bool bKeep) { const FVector Eye = At(4, 440, 132), Look = At(176, 160, 102); if (bKeep) { Keep(T, Eye, Look, 50.f); } else { Still(T, Eye, Look, 50.f); } }
	/** The face of somebody who sits by the fire, over the flames. */
	void Face(float T, float Deg, bool bKeep, float High = 82.f, float FOV = 34.f, float Aside = 26.f)
	{
		const FVector Eye = At(Deg - 180.f + Aside, 128, High + 22.f), Look = At(Deg, 128, High);
		if (bKeep) { Keep(T, Eye, Look, FOV); } else { Still(T, Eye, Look, FOV); }
	}

	/** The others lie on the far side of the fire from T on: a camp can have its car so close that they would lie in the picture. */
	void Aside(float T, const FVector& From)
	{
		const FVector Out = (Fire - From).GetSafeNormal2D(), R(-Out.Y, Out.X, 0);
		for (int32 i = 0; i < Party.Num(); ++i) { const FVector P0 = Fire + Out * (190. + 60. * (i / 3)) + R * (170. * ((i % 3) - 1)); Put(Party[i], T, P0, MoYaw(MoFlat(P0), MoFlat(Fire)), TEXT("lie")); }
	}

	void Who(const FString& ChoiceId, const FString& Text);
	void Tooth(const FString& ChoiceId, const FString& Text);
	void Trees(const FString& ChoiceId, const FString& Text);
	void Dog(const FString& ChoiceId, const FString& Text);
	void Birth(const FString& ChoiceId, const FString& Text);
	// the room with the stove; the places are those of tools/scenes/make_back_room.py
	FVector Ro(double X, double Y, double Z = 0.) const { return O + FVector(X, Y, Z); }
	void Crowd(float T, const TArray<FVector>& Places, const TCHAR* Act, const FVector& Look, const FString& But = FString());
	void Room(const FString& Id);
	void Above(const FString& ChoiceId, const FString& Text);
	void Chimney(const FString& ChoiceId, const FString& Text);
	void Chair(const FString& ChoiceId, const FString& Text);
	void Smoke();
	void Dust(float T, const FVector& Where);
	// the car they sleep in
	FTransform Car;
	float Front = 0.f, Back = 0.f;
	FVector Seat;
	bool bTall = false;
	void Measure() { Car = D.CarPlace(Stage); D.MeasureCar(bReal, Front, Back, Seat, bTall); }
	double Measured() { Measure(); return Front; }
	FVector W(double X, double Y, double Z = 0.) const { return Car.TransformPosition(FVector(X, Y, Z)); }
	FMoPlayer* Sit(const FString& Who, float T, const TCHAR* Act);
	FMoPlayer* Stand(const FString& Who, float T, const FVector& Place, float Yaw, const TCHAR* Act = nullptr);
	double CarY(int32 i) const { return D.CarSeat(i).Y; }
	void Snowed(bool bOpen);
	void Glass(float T, bool bKeep, float FOV = 58.f);
	void Inside(float T, bool bKeep, float FOV = 84.f);
	USceneComponent* Keys(USceneComponent* On, const FVector& Where);
	void InCar(const FString& Id);
	void Buried(const FString& ChoiceId, const FString& Text);
	void Lost(const FString& ChoiceId, const FString& Text);
	/** The husband and the woman from the cellar, at the edge of the light. */
	FVector Hers() const { return Woods(330, -58); }
	FVector His() const { return Woods(352, 6); }
	/** Where the car leaves by: a good way straight out along its own length, and only then slowly round into a lane without trees ("clear" in data/scenes.json). */
	TArray<FVector> Lane(FVector& Way, bool& bBack) const;
	/** The car drives off. bAfter: beside the parked car, also seen from behind; not when another shot follows soon. */
	void Leave(float T, double Side, bool bAfter = true);
	// WRNightsMore.inl
	USceneComponent* Sack(const FVector& Where);
	USceneComponent* Tin(USceneComponent* On, const FVector& Where, int32 i, bool bUp);
	FMoPlayer* Guest(const TCHAR* Id, bool bWoman, const FVector& Where, float Yaw, float Scale = 1.f);
	FString Hurt() const;
	FString Fell() const;
	void Moon(const FVector& Where, float Cd);
	void MoreIntro(const FString& Id);
	void Board();
	void Lying(float T);
	void Heads(float T, bool bKeep);
	FVector Up(double X, double Y, double Z = 0.) const;
	void Ridge(bool bLit);
	void Drift();
	void Cell(const FString& ChoiceId, const FString& Text);
	void Ringing(const FString& ChoiceId, const FString& Text);
	void Ellen(const FString& ChoiceId, const FString& Text);
	void Awake(const FString& ChoiceId, const FString& Text);
	void Birthday(const FString& ChoiceId, const FString& Text);
	void Fumes(const FString& ChoiceId, const FString& Text);
	void OtherFire(const FString& ChoiceId, const FString& Text);
	// WRSleeper.inl
	FVector Path(double Far, double Aside, double Z = 0.) const;
	FVector Watch0() const { return At(146, 150); }
	USceneComponent* Boots(const FVector& Where, float Yaw);
	void Sleepers(float T, const FString& Walker);
	void Others(float T);
	FMoPlayer* Called(const FString& Id);
	void Choice(float T, bool bKeep);
	void WalkIntro();
	void WalkOutcome(const FString& How);
	/** Beside the car, on the side where the others are: X ahead, Y out from the middle of the car. */
	double SeatSide = 1.;
	FVector G(double X, double Y, double Z = 0.) const { return W(X, SeatSide * Y, Z); }
	FVector Waits(const FString& Id) const;
	float GYaw(const FVector& A, const FVector& B) const { return (float)MoYaw(MoFlat(A), MoFlat(B)); }
	FMoPlayer* InSeat(const FString& Id, int32 Place, float T);
	/** Put(), for somebody who sat in the car until then. */
	FMoPlayer* OnFoot(const FString& Id, float T, const FVector& Place, float Yaw, const TCHAR* Act = nullptr);
	static const TCHAR* Rests(const FString& Id);
	void Outside(float T, const FString& But = FString());
	void SeatPicture(float T, bool bKeep);
	void SeatFace(const FString& Id, float T, const FVector& At_, float FOV);
	void SeatPage(const FString& How);
	void SeatGone();
	/** Whoever was in this scene before the choice and has left the party by it. */
	FString Lost0(const FString& But) const;
	FVector Edge() const { return Woods(262, -6); }
	void Circle(float T, const FString& But = FString());
	FMoPlayer* Comes(float T, const FVector& Where, float Yaw, const TCHAR* Act = nullptr);
	void BackPicture(float T, bool bKeep);
	void BackFace(float T);
	void BackIntro();
	void BackOutcome(const FString& ChoiceId, const FString& Text);
	/** The one in the field: how far along the road from the front of the car, and how far out from its middle. */
	FVector F(double X, double Y, double Z = 0.) const { return W(Front + X, SeatSide * Y, Z); }
	void FoundPicture(float T, bool bKeep);
	void FoundIntro();
	void FoundOutcome(const FString& ChoiceId, const FString& Text);
	/** Away from the fire on the far side, where the trees are. */
	FVector Woods(double Far, double Aside, double Z = 0.) const { const FVector W = FRotator(0, Base + 180.f, 0).RotateVector(FVector(1, 0, 0)), R(-W.Y, W.X, 0); return Fire + W * Far + R * Aside + FVector(0, 0, Z); }
	/** The young couple's truck, where strangers come from. */
	FVector Truck(double Along, double Aside, double Z = 0.) const { const FVector F = MoWayIn(Stage), R(-F.Y, F.X, 0); return C + F * (1080. + Along) + R * (Aside - (Stage == TEXT("town_street") ? 60. : 0.)) + FVector(0, 0, Z); } // in town a car is parked beside it
	/** Where somebody walks off to. In town not through the parked cars. */
	FVector Gone(double Far, double Aside, double Z = 0.) const { return Woods(Far, Stage == TEXT("town_street") ? -FMath::Abs(Aside) : Aside, Z); }
};

/** Bigger than a dog should be. It is only ever seen at the edge of the light. */
USceneComponent* AWRDirector::AddDog(const FVector& Loc, float Yaw, bool bLies)
{
	USceneComponent* G = AddGroup(Root, Loc, FRotator(0, Yaw, 0));
	const FLinearColor Fur(0.13f, 0.13f, 0.14f), Dark(0.06f, 0.06f, 0.065f);
	const float H = bLies ? 26.f : 86.f; // the middle of the body
	AddShape(G, Sphere, FVector(0, 0, H), FRotator(bLies ? 0 : 3, 0, 0), FVector(1.35f, 0.46f, 0.52f), Fur);
	AddShape(G, Sphere, FVector(44, 0, H + 6), FRotator::ZeroRotator, FVector(0.62f, 0.5f, 0.62f), Fur);
	AddShape(G, Cylinder, FVector(72, 0, H + 22), FRotator(-48, 0, 0), FVector(0.26f, 0.24f, 0.5f), Fur);
	const FVector Head(94, 0, bLies ? H - 6 : H + 36);
	AddShape(G, Sphere, Head, FRotator::ZeroRotator, FVector(0.34f, 0.27f, 0.27f), Fur);
	AddShape(G, Sphere, Head + FVector(18, 0, -5), FRotator(-8, 0, 0), FVector(0.28f, 0.15f, 0.14f), Dark);
	for (const float Y : { -9.f, 9.f }) { AddShape(G, Cone, Head + FVector(-8, Y, 15), FRotator(-12, 0, 0), FVector(0.07f, 0.09f, 0.14f), Dark); }
	if (bLies) { for (const float Y : { -17.f, 17.f }) { AddShape(G, Sphere, FVector(70, Y, 8), FRotator::ZeroRotator, FVector(0.6f, 0.12f, 0.12f), Fur); AddShape(G, Sphere, FVector(-40, Y * 1.4f, 15), FRotator::ZeroRotator, FVector(0.5f, 0.2f, 0.3f), Fur); } }
	else { for (const float X : { -48.f, 48.f }) { for (const float Y : { -14.f, 14.f }) { AddShape(G, Cylinder, FVector(X + (Y > 0 ? 6 : -5), Y, 37), FRotator(X < 0 ? 6 : -2, 0, 0), FVector(0.12f, 0.12f, 0.78f), Fur); } } }
	AddShape(G, Sphere, FVector(-74, 0, bLies ? 12 : H - 14), FRotator(bLies ? 0 : 58, 0, 0), FVector(0.6f, 0.13f, 0.14f), Dark);
	return G;
}

// ------------------------------------------------------------------ how they begin

void AWRDirector::NightIntro(FWRSequence& S, const FString& EventId, const FVector& C)
{
	FWRNight N(*this, S, C, EventId);
	FWRMoment& M = *Moment;
	S.Length = 12.f;
	MoFade(S, 0.f, 0.9f, 1.f, 0.f);
	if (EventId == TEXT("h_seat")) { N.SeatPage(ActHow()); }
	else if (EventId == TEXT("n_left")) { N.BackIntro(); }
	else if (EventId == TEXT("x_found")) { N.FoundIntro(); }
	else if (EventId == TEXT("h_walk")) { if (ActHow() == TEXT("missed")) { N.WalkOutcome(ActHow()); } else { N.WalkIntro(); } }
	else if (EventId == TEXT("n_who"))
	{
		// everybody has lain down. Two of them have not
		S.Name = TEXT("who would you leave");
		N.Ring(0.f, TEXT("lie"));
		N.Across(0.f, false);
		if (FMoPlayer* L = BorrowPlayer(N.Lead())) { MoAct(M, *L, 5.6f, TEXT("ground_turn"), true, 0.5f); }
		if (FMoPlayer* You = BorrowPlayer(TEXT("player"))) { MoAct(M, *You, 7.4f, TEXT("ground_turn"), true, 0.5f, 1.f, true); }
		N.Face(4.8f, 194, false);
		N.Across(8.8f, true, 36.f);
	}
	else if (EventId == TEXT("n_tooth"))
	{
		S.Name = TEXT("the tooth");
		N.Ring(0.f, TEXT("ground_sit"), TEXT("ground_sit"), TEXT("ground_jaw"));
		N.Across(0.f, false);
		N.Face(4.4f, 194, false, 84.f, 28.f);
		if (FMoPlayer* You = BorrowPlayer(TEXT("player"))) { MoAct(M, *You, 6.f, TEXT("ground_turn"), true, 0.5f, 1.f, true); }
		N.Across(8.4f, true, 36.f);
	}
	else if (EventId == TEXT("n_trees"))
	{
		// a crack, and snow comes down from a branch; heads come up
		S.Name = TEXT("only the trees");
		N.Ring(0.f, TEXT("ground_sit"));
		if (USceneComponent* Fall = AddGroup(Root, N.Woods(640, 60, 330)))
		{
			for (int32 i = 0; i < 7; ++i) { AddShape(Fall, Sphere, FVector(12 * (i % 3) - 10, 26 * i - 80, 22 * (i % 4)), FRotator::ZeroRotator, FVector(0.22f + 0.05f * (i % 3)), FLinearColor(0.7f, 0.76f, 0.84f)); }
			MoSlide(S, Fall, 1.7f, 2.7f, N.Woods(640, 60, 330), N.Woods(640, 60, -90), FRotator::ZeroRotator, FRotator::ZeroRotator);
		}
		N.Still(0.f, N.At(-6, 330, 150), N.Woods(900, 40, 190), 50.f);
		N.Sound(1.5f, TEXT("shot"), 0.35f); N.Sound(6.f, TEXT("shot"), 0.4f); N.Sound(6.9f, TEXT("shot"), 0.32f);
		TArray<FString> All = N.Party; All.Insert(TEXT("player"), 0);
		for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = BorrowPlayer(All[i])) { MoAct(M, *P, 6.1f + 0.12f * i, TEXT("ground_turn"), true, 0.3f, 1.3f, i % 2 == 0); } }
		N.Across(4.2f, false);
		N.Still(8.4f, N.At(12, 300, 132), N.Woods(700, -20, 110), 48.f);
		DiHold(S.After, N.At(12, 300, 132) - N.O, N.Woods(700, -20, 110) - N.O, 48.f, 0.12f);
	}
	else if (EventId == TEXT("n_dog"))
	{
		// just outside the light: a man with a leash, and a collar on the end of it with nothing in it
		S.Name = TEXT("have you seen a dog");
		N.Ring(0.f, TEXT("ground_sit"));
		const FVector Where = N.Woods(385, -54);
		FMoPlayer* Man = AddPlayer(N.bReal, TEXT("dogman"), TEXT("dogman"), TEXT("stranger_male"), Where, N.In(180), MoDark, 1.03f);
		MoAct(M, *Man, 0.f, TEXT("open_hands"), true, 0.f);
		MoPlace(*Man, 0.f, MoFlat(N.Woods(700, 20)), N.In(180));
		MoStop(*Man, 0.f);
		MoGo(*Man, 0.3f, { MoFlat(Where) }, 88.f);
		USceneComponent* Leash = AddGroup(Man->Fig.Get(), FVector(16, 27, 86));
		AddShape(Leash, Cylinder, FVector(0, 0, -18), FRotator::ZeroRotator, FVector(0.018f, 0.018f, 0.38f), FLinearColor(0.09f, 0.03f, 0.02f));
		for (int32 i = 0; i < 12; ++i) { const float A = 30.f * i; Box(Leash, FVector(0, 15.f * FMath::Sin(FMath::DegreesToRadians(A)), -52 + 15.f * FMath::Cos(FMath::DegreesToRadians(A))), FVector(5, 8.6f, 1.6f), FLinearColor(0.09f, 0.03f, 0.02f), FRotator(0, 0, -A)); }
		SeqNamed.Add(TEXT("leash"), Leash);
		N.Beyond(0.f, false);
		N.Still(4.6f, N.Woods(120, 70, 122), Where + FVector(0, 0, 134), 56.f);
		if (FMoPlayer* You = BorrowPlayer(TEXT("player"))) { MoAct(M, *You, 6.8f, TEXT("ground_turn"), true, 0.4f, 1.f, true); }
		N.Beyond(8.4f, true);
	}
	else if (EventId == TEXT("n_midwife"))
	{
		// a truck with both doors open, and a man running from it without a coat
		S.Name = TEXT("is anybody a doctor");
		const FVector Way = MoWayIn(MomentStage);
		const float Yaw = (float)Way.Rotation().Yaw;
		USceneComponent* Truck = AddSeqVehicle(N.bReal, TEXT("pickup"), N.Truck(0, 0), Yaw + 205.f, FLinearColor(0.14f, 0.16f, 0.2f), 30.f);
		SeqNamed.Add(TEXT("truck"), Truck);
		USceneComponent* Lamp = AddGroup(Truck, FVector(38, 10, 150));
		AddPointLight(Lamp, FVector::ZeroVector, MoWarm, 14.f, 900.f, true);
		AddShape(Lamp, Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.07f), MoWarm * 10.f, true, false);
		SeqNamed.Add(TEXT("lamp"), Lamp);
		USceneComponent* Doors = AddGroup(Truck, FVector::ZeroVector);
		for (const float Side : { -1.f, 1.f }) { Box(Doors, FVector(74, Side * 128, 92), FVector(6, 78, 84), FLinearColor(0.14f, 0.16f, 0.2f)); }
		SeqNamed.Add(TEXT("doors"), Doors);
		const FVector2D Stop = MoFlat(C + Way * 250), Start = MoFlat(Truck->GetComponentLocation() + FRotator(0, Yaw + 205.f, 0).RotateVector(FVector(40, 226, 0)));
		FMoPlayer* Man = AddPlayer(N.bReal, TEXT("husband"), TEXT("husband"), TEXT("stranger_male"), FVector(Start.X, Start.Y, N.O.Z), Yaw + 180.f, FLinearColor(0.3f, 0.29f, 0.26f), 1.f);
		const FVector2D Round = MoFlat(Truck->GetComponentLocation() + FRotator(0, Yaw + 205.f, 0).RotateVector(FVector(310, 220, 0))); // round the fender
		MoGo(*Man, 0.2f, { Round, Stop }, 235.f, true);
		MoAct(M, *Man, MoArrive(0.2f, Start, { Round, Stop }, 235.f) + 0.2f, TEXT("open_hands"), true, 0.4f);
		TArray<FString> All = N.Party; All.Insert(TEXT("player"), 0);
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const FVector2D P0 = MoFlat(C - Way * 40 + FVector(-Way.Y, Way.X, 0) * (i ? (i % 2 ? 150. : -150.) * ((i + 1) / 2) : 0.));
			N.Put(All[i], 0.f, FVector(P0.X, P0.Y, 0), MoYaw(P0, Start));
		}
		const FVector R(-Way.Y, Way.X, 0);
		N.Still(0.f, C + Way * 420 + R * 170 + FVector(0, 0, 138), N.Truck(-60, -10, 104), 44.f);
		const FWRShot V = PickView(MomentStage, S.After.bOut, { { C - Way * 220 + R * 75 + FVector(0, 0, 156), C + Way * 420 + FVector(0, 0, 108) }, { C - Way * 220 - R * 75 + FVector(0, 0, 156), C + Way * 420 + FVector(0, 0, 108) } }, 50.f);
		N.Keep(4.6f, V.Pos, V.Look, 50.f);
		S.Length = 10.5f;
	}
	else if (EventId == TEXT("n_buried") || EventId == TEXT("n_keys")) { N.InCar(EventId); }
	else if (MoNight(EventId) == 2) { N.Room(EventId); }
	else { N.MoreIntro(EventId); }
}

// ------------------------------------------------------------------ what came of it

void AWRDirector::NightOutcome(FWRSequence& S, const FString& EventId, const FVector& C, const FString& ChoiceId, const FString& Text)
{
	FWRNight N(*this, S, C, EventId);
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	S.Length = 9.f;
	if (EventId == TEXT("h_walk")) { N.WalkOutcome(ChoiceId); }
	else if (EventId == TEXT("n_left")) { N.BackOutcome(ChoiceId, Text); }
	else if (EventId == TEXT("x_found")) { N.FoundOutcome(ChoiceId, Text); }
	else if (EventId == TEXT("n_who")) { N.Who(ChoiceId, Text); }
	else if (EventId == TEXT("n_tooth")) { N.Tooth(ChoiceId, Text); }
	else if (EventId == TEXT("n_trees")) { N.Trees(ChoiceId, Text); }
	else if (EventId == TEXT("n_dog")) { N.Dog(ChoiceId, Text); }
	else if (EventId == TEXT("n_midwife")) { N.Birth(ChoiceId, Text); }
	else if (EventId == TEXT("n_above")) { N.Above(ChoiceId, Text); }
	else if (EventId == TEXT("n_chimney")) { N.Chimney(ChoiceId, Text); }
	else if (EventId == TEXT("n_chair")) { N.Chair(ChoiceId, Text); }
	else if (EventId == TEXT("n_buried")) { N.Buried(ChoiceId, Text); }
	else if (EventId == TEXT("n_keys")) { N.Lost(ChoiceId, Text); }
	else if (EventId == TEXT("n_cell")) { N.Cell(ChoiceId, Text); }
	else if (EventId == TEXT("n_ringing")) { N.Ringing(ChoiceId, Text); }
	else if (EventId == TEXT("n_ellen")) { N.Ellen(ChoiceId, Text); }
	else if (EventId == TEXT("n_awake")) { N.Awake(ChoiceId, Text); }
	else if (EventId == TEXT("n_birthday")) { N.Birthday(ChoiceId, Text); }
	else if (EventId == TEXT("n_exhaust")) { N.Fumes(ChoiceId, Text); }
	else if (EventId == TEXT("n_otherfire")) { N.OtherFire(ChoiceId, Text); }
}

void FWRNight::Who(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	const auto Act = [&](const FString& W, float T, const TCHAR* Name, bool bHold, bool bMirror = false, float In0 = 0.4f) { if (FMoPlayer* P = D.BorrowPlayer(W)) { MoAct(M, *P, T, Name, bHold, In0, 1.f, bMirror); } };
	Ring(0.f, TEXT("lie"));
	Act(TEXT("player"), 0.01f, TEXT("ground_turn"), true, true, 0.f); Act(L, 0.01f, TEXT("ground_turn"), true, false, 0.f);
	if (ChoiceId == TEXT("truth"))
	{
		// two backs, and the fire between them and everybody else
		Face(0.f, 194, false);
		if (Text.Contains(TEXT("Heads come up")))
		{
			S.Length = 10.f;
			for (int32 i = 0; i < Party.Num(); ++i) { if (Party[i] != L) { Act(Party[i], 4.6f + 0.5f * i, TEXT("lie_wake"), true); } }
			// over your shoulder: every face in the light is turned to you
			Keep(3.6f, At(146, 320, 150), At(-14, 40, 30), 66.f);
			return;
		}
		Act(TEXT("player"), 3.2f, TEXT("ground_away"), true, true); Act(L, 3.9f, TEXT("ground_away"), true);
		Keep(4.6f, At(172, 372, 118), At(150, -60, 46), 46.f);
		return;
	}
	if (ChoiceId == TEXT("me"))
	{
		Face(0.f, 150, false, 82.f, 34.f, -26.f);
		Act(L, 3.2f, Text.Contains(TEXT("nods")) ? TEXT("ground_nod") : TEXT("ground_away"), true);
		Face(3.f, 194, true);
		return;
	}
	if (Text.Contains(TEXT("Somebody laughs")))
	{
		// one of those who were asleep
		const FString W = Mate(L);
		Face(0.f, 194, false);
		Act(W, 3.8f, TEXT("lie_wake"), true);
		const FVector Head = At(238, 178) + FRotator(0, In(238), 0).RotateVector(FVector(0, 74, 34));
		Still(3.4f, FMath::Lerp(Head, Fire, 0.7f) + FVector(0, 0, 56), Head + FVector(0, 0, 6), 50.f);
		// and the picture stays on that face
		Keep(6.2f, FMath::Lerp(Head, Fire, 0.55f) + FVector(0, 0, 44), Head + FVector(0, 0, 14), 40.f);
		return;
	}
	// down, and the back to everybody
	Face(0.f, 150, false, 82.f, 34.f, -26.f);
	if (FMoPlayer* P = Put(L, 3.4f, At(172, 196), In(172) + 180.f, TEXT("lie"))) { P->Keys.Last().In = 0.f; }
	Act(TEXT("player"), 5.2f, TEXT("ground_away"), true, true);
	Keep(3.4f, At(186, 370, 72), At(164, 150, 60), 50.f); // from the dark, over whoever lies there, at the one who still sits
}

void FWRNight::Tooth(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	const FLinearColor Red(0.16f, 0.004f, 0.003f);
	const auto Close = [&](float T, bool bKeep) { Face(T, 194, bKeep, 84.f, 32.f, 40.f); };
	if (ChoiceId == TEXT("pull"))
	{
		// from behind the one it hurts, at the hands of the other. The mouth is never seen
		const bool bBroke = !Text.Contains(TEXT("drops into the snow"));
		Ring(0.f, TEXT("ground_sit"), TEXT("ground_sit"), TEXT("ground_open"));
		static const float Clear[6] = { 112, 88, 318, 344, 12, 292 }; // nobody sits where the cameras are
		int32 n = 0;
		for (const FString& Else : Party) { if (Else != L) { const float Deg = Clear[n++ % 6]; Put(Else, 0.f, At(Deg, 146), In(Deg), TEXT("ground_turn")); } }
		const FVector Sits = At(194, 142), To = At(188, 74);
		Put(TEXT("player"), 0.f, To, MoYaw(MoFlat(To), MoFlat(Sits)), TEXT("kneel_work"));
		Still(0.f, At(209, 258, 128), At(188, 96, 80), 40.f);
		Sound(2.5f, TEXT("click"), 0.5f);
		// the snow between their boots
		const FVector Spot = At(219, 110);
		const auto Red0 = [&](int32 Many, float T, float Big) { for (int32 i = 0; i < Many; ++i) { Later(D.AddShape(D.Root, D.Sphere, Spot + FRotator(0, 137.f * i, 0).RotateVector(FVector(3.2f * FMath::Sqrt((float)i), 0, 1.2f)), FRotator(0, 40.f * i, 0), FVector(0.035f + 0.02f * (i % 3), 0.035f, 0.012f) * Big, Red, false, false), T); } };
		if (bBroke)
		{
			S.Length = 10.f;
			if (FMoPlayer* P = D.BorrowPlayer(L)) { MoAct(M, *P, 3.1f, TEXT("ground_jaw"), false, 0.3f, 1.6f); }
			if (FMoPlayer* P = D.BorrowPlayer(TEXT("player"))) { MoAct(M, *P, 3.f, TEXT("kneel_by"), true, 0.5f, 2.f); }
			Red0(9, 3.2f, 1.f);
			// the pliers lie where they were dropped
			const FLinearColor Steel(0.09f, 0.095f, 0.1f);
			USceneComponent* Tool = D.AddGroup(D.Root, Spot + FVector(0, 0, 1.6f), FRotator(0, Base + 60.f, 0));
			for (const float Side : { -1.f, 1.f }) { D.Box(Tool, FVector(-5, Side * 1.7f, 0), FVector(11, 1.3f, 1.2f), FLinearColor(0.2f, 0.02f, 0.012f), FRotator(0, Side * 9.f, 0)); D.Box(Tool, FVector(3.4f, Side * 0.7f, 0), FVector(5.5f, 1.2f, 1.f), Steel, FRotator(0, -Side * 5.f, 0)); }
			Later(Tool, 4.8f);
			Still(4.8f, At(240, 136, 46), Spot, 38.f);
			if (FMoPlayer* P = Put(TEXT("player"), 7.f, At(150, 142), In(150), TEXT("ground_turn"), true)) { P->Keys.Last().bMirror = true; }
			Close(7.f, true);
			return;
		}
		S.Length = 11.f;
		// something small falls into it
		UStaticMeshComponent* Bit = D.AddShape(D.Root, D.Sphere, Spot + FVector(0, 0, 46), FRotator::ZeroRotator, FVector(0.022f, 0.015f, 0.028f), FLinearColor(0.7f, 0.66f, 0.55f));
		MoSlide(S, Bit, 4.7f, 5.f, Spot + FVector(0, 0, 46), Spot + FVector(0, 0, 1.6f), FRotator::ZeroRotator, FRotator(200, 0, 90));
		Red0(4, 5.02f, 0.8f);
		Later(Bit, 4.7f);
		Still(4.4f, At(240, 134, 40), Spot, 30.f);
		if (FMoPlayer* P = Put(TEXT("player"), 6.6f, At(150, 142), In(150), TEXT("ground_turn"), true)) { P->Keys.Last().bMirror = true; }
		Put(L, 6.6f, At(194, 142), In(194), TEXT("ground_nod"), true);
		Close(6.6f, true);
		return;
	}
	Ring(0.f, TEXT("ground_sit"), TEXT("ground_sit"), TEXT("ground_jaw"));
	if (ChoiceId == TEXT("med"))
	{
		S.Length = 10.5f;
		const FVector Sits = At(194, 142), To = At(176, 104);
		Put(TEXT("player"), 0.f, To, MoYaw(MoFlat(To), MoFlat(Sits)), TEXT("kneel_by"), true);
		D.AddShape(D.Root, D.Cylinder, FMath::Lerp(To, Sits, 0.5f) + FVector(0, 0, 40), FRotator(20, 0, 0), FVector(0.045f, 0.045f, 0.08f), FLinearColor(0.5f, 0.17f, 0.02f));
		Still(0.f, At(232, 250, 108), At(186, 116, 66), 44.f);
		Dark(5.2f);
		Put(TEXT("player"), 5.2f, At(150, 142), In(150), TEXT("ground_sit"));
		Put(L, 5.2f, At(200, 172), In(200), TEXT("lie"));
		// asleep, and the glove of snow beside them
		const FVector Head = At(200, 172) + FRotator(0, In(200), 0).RotateVector(FVector(0, 74, 14)), By = Head + (Fire - Head).GetSafeNormal2D() * 42;
		USceneComponent* Glove = D.AddGroup(D.Root, FVector(By.X, By.Y, O.Z + 2), FRotator(0, In(200) + 40.f, 0));
		D.Box(Glove, FVector(0, 0, 2), FVector(17, 11, 5), FLinearColor(0.05f, 0.025f, 0.015f)); D.Box(Glove, FVector(2, 8, 2), FVector(8, 4, 4), FLinearColor(0.05f, 0.025f, 0.015f)); D.AddShape(Glove, D.Sphere, FVector(-11, 0, 3), FRotator::ZeroRotator, FVector(0.13f, 0.12f, 0.09f), FLinearColor(0.8f, 0.85f, 0.9f));
		Later(Glove, 5.2f);
		Keep(5.2f, FMath::Lerp(Head, Fire, 0.62f) + FVector(0, 0, 78), Head + FVector(0, 0, 12), 48.f);
		return;
	}
	{ static const float Clear0[6] = { 112, 88, 318, 344, 12, 292 }; int32 n = 0; for (const FString& Else : Party) { if (Else != L) { const float Deg = Clear0[n++ % 6]; Put(Else, 0.f, At(Deg, 146), In(Deg), TEXT("ground_sit")); } } }
	Close(0.f, false);
	if (Text.Contains(TEXT("walks up and down")))
	{
		S.Length = 12.f;
		for (const FString& W : Party) { if (W != L) { Put(W, 3.6f, At(238.f - 142.f * (Party.IndexOfByKey(W) % 2) + 20.f * (Party.IndexOfByKey(W) / 2), 178), In(238.f - 142.f * (Party.IndexOfByKey(W) % 2)), TEXT("lie")); } }
		Put(TEXT("player"), 3.6f, At(140, 178), In(140), TEXT("lie"));
		if (FMoPlayer* P = Put(L, 3.6f, Woods(255, -210), In(90)))
		{
			MoGo(*P, 3.62f, { MoFlat(Woods(255, 170)) }, 96.f);
			MoGo(*P, 8.4f, { MoFlat(Woods(250, -150)) }, 96.f);
		}
		Morning(8.2f, Fire);
		MoFade(S, 7.4f, 8.1f, 0.f, 1.f); MoFade(S, 8.5f, 9.3f, 1.f, 0.f);
		Still(3.6f, At(4, 470, 134), Woods(180, 0, 96), 52.f); Keep(8.2f, Woods(-30, -190, 124), Woods(250, -90, 112), 60.f);
		return;
	}
	S.Length = 9.5f;
	Dark(4.f); Morning(4.f, Fire);
	Close(4.f, true);
}

/** The car drives off with everybody in it, and what is left is the place. Side: from which side of it, seen from the fire. */
TArray<FVector> FWRNight::Lane(FVector& Way, bool& bBack) const
{
	FVector Start(-250, 520, 0); // where the lane begins
	Way = FVector(-0.888, 0.46, 0); bBack = true;
	if (Stage == TEXT("cabin")) { Start = FVector(-470, -190, 0); Way = FVector(-0.964, -0.267, 0); }
	else if (Stage == TEXT("town_street")) { Start = FVector(-420, -290, 0); Way = FVector(-1, 0, 0); } // past the minibus
	else if (Stage == TEXT("night_car"))
	{
		// round the fire to the road; what is too long for that backs out between the trees
		bBack = bTall;
		Start = bTall ? FVector::ZeroVector : FVector(230, 328, 0); Way = bTall ? FVector(-0.79, -0.614, 0) : FVector(0.82, -0.572, 0);
	}
	const FVector From = Car.GetLocation(), Nose = FRotator(0, D.Stages[Stage].CarYaw, 0).RotateVector(FVector(bBack ? -1 : 1, 0, 0)), Gap = From - O - Start;
	const FVector Beside = O + Start + Way * (Gap.X * Way.X + Gap.Y * Way.Y);
	return { From, From + Nose * 420., Beside + Way * 1150., Beside + Way * 2200., Beside + Way * 3600. };
}

void FWRNight::Leave(float T, double Side, bool bAfter)
{
	Measure();
	FVector Way; bool bBack = false;
	const TArray<FVector> Road = Lane(Way, bBack);
	S.During.bSeated = true; S.During.bOut = false;
	S.After.bOut = false; S.After.bSeated = true; S.After.bCar = true; S.After.CarAt = Car.GetLocation() + Way * 9000 - O; S.After.CarYaw = D.Stages[Stage].CarYaw;
	const FVector From = Road[0], Nose = (Road[1] - Road[0]).GetSafeNormal2D();
	// from beside the fire, clear of the blade of a plow, at the people in it
	const FVector Mid = W((Front + Back) * 0.5, 0), To = (Fire - Mid).GetSafeNormal2D(), R(-To.Y, To.X, 0);
	const double Reach = FMath::Abs(To.X * Nose.X + To.Y * Nose.Y) * (Front - Back) * 0.5 + FMath::Abs(To.Y * Nose.X - To.X * Nose.Y) * (bTall ? 190. : 98.);
	const FVector Eye = bBack ? Mid + To * (Reach + 330.) + R * Side * 240. + FVector(0, 0, 150) : Mid + To * 120. - R * 420. + FVector(0, 0, 150);
	const FVector Look = !bBack ? Mid + To * 60. + FVector(0, 0, 96) : bTall ? W(Seat.X - 40, 0, Seat.Z - 40) : Mid + FVector(0, 0, 96);
	const float FOV = bBack ? 52.f : 60.f;
	if (!bAfter) { MoDrive(S, D.CarRoot, T, S.Length - 0.05f, Road, bBack); Keep(0.f, Eye, Look, FOV); return; }
	// and then from behind, down the lane it leaves by. What had to back out has turned round by then
	const float Cut = T + (bBack ? 0.28f : 0.33f) * (S.Length - T);
	const FVector Aside(-Way.Y, Way.X, 0), Begin = Road[2] - Way * 1150.;
	if (bBack)
	{
		MoDrive(S, D.CarRoot, T, Cut, { From, From + Nose * 200., From + Nose * 420., FMath::Lerp(From + Nose * 420., Road[2], 0.35) }, true);
		TWeakObjectPtr<USceneComponent> Goes = D.CarRoot.Get(); const FVector There = Begin + Way * 900.; const FRotator Round(0, (float)Way.Rotation().Yaw, 0);
		MoCue(S, Cut, [Goes, There, Round]() { if (Goes.IsValid()) { Goes->SetWorldLocationAndRotation(There, Round); } }); // on the cut, not a frame after it
		MoDrive(S, D.CarRoot, Cut, S.Length - 0.05f, { Begin + Way * 900., Begin + Way * 1400., Begin + Way * 2000., Begin + Way * 3000. });
	}
	else { MoDrive(S, D.CarRoot, T, S.Length - 0.05f, Road); }
	Still(0.f, Eye, Look, FOV);
	bFireside = false; // the car is gone, so its place is free for a camera
	Keep(Cut, Begin + Way * (bBack ? 60. : 120.) + Aside * 90. + FVector(0, 0, 165), Begin + Way * 2600. + FVector(0, 0, 60), 46.f);
}

void FWRNight::Trees(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	if (ChoiceId == TEXT("low"))
	{
		// flat in the snow
		TArray<FString> All = Party; All.Insert(You, 0);
		static const float Deg[8] = { 158, 200, 120, 236, 84, 268, 52, 300 };
		const auto Flat = [&](float T) { for (int32 i = 0; i < All.Num(); ++i) { Put(All[i], T, At(Deg[i % 8], 170), In(Deg[i % 8]) + 180.f, TEXT("flat")); } };
		Flat(0.f);
		{ AWRDirector* Dir = &D; MoCue(S, 0.f, [Dir]() { Dir->DouseFire(true); }); } // no light to be seen by
		D.AddPointLight(D.Root, At(120, 300, 380), FLinearColor(0.55f, 0.68f, 1.f), 40.f, 1500.f, true);
		Sound(2.f, TEXT("shot"), 0.36f); Sound(4.4f, TEXT("shot"), 0.26f); Sound(7.2f, TEXT("shot"), 0.16f);
		Still(0.f, At(176, 440, 34), At(176, 200, 26), 50.f);
		if (!Text.Contains(TEXT("birch")))
		{
			S.Length = 10.f;
			Across(4.f, true, 48.f);
			return;
		}
		// one of the trees has come open from top to bottom
		S.Length = 11.f;
		const FVector B = Woods(330, 40);
		USceneComponent* Birch = D.AddGroup(D.Root, B, FRotator(0, Base, 0));
		const FLinearColor Bark(0.55f, 0.54f, 0.5f), Raw(0.5f, 0.3f, 0.12f);
		for (const float Side : { -1.f, 1.f })
		{
			D.AddShape(Birch, D.Cylinder, FVector(0, Side * 34, 230), FRotator(0, 0, Side * 7.f), FVector(0.17f, 0.17f, 4.7f), Bark);
			D.AddShape(Birch, D.Cylinder, FVector(3, Side * 27, 230), FRotator(0, 0, Side * 7.f), FVector(0.13f, 0.1f, 4.68f), Raw);
			for (int32 i = 0; i < 6; ++i) { D.Box(Birch, FVector(8.4f, Side * (14 + 9.f * i), 60 + 68 * i), FVector(1, 9, 3), MoDark, FRotator(0, 0, Side * 7.f)); }
		}
		Later(Birch, 4.8f);
		Put(You, 4.8f, Woods(200, -40), In(0), Party.Num() ? TEXT("flat") : nullptr);
		if (Party.Num()) { if (FMoPlayer* P = Put(Lead(), 4.8f, Woods(238, 96), In(0))) { MoFace(*P, 5.6f, MoYaw(MoFlat(Woods(238, 96)), MoFlat(B)), 0.8f); } }
		Keep(4.8f, Woods(-150, -120, 128), Woods(330, 30, 132), 48.f);
		return;
	}
	if (ChoiceId == TEXT("drive"))
	{
		S.Length = 9.f;
		Board();
		Leave(0.8f, 1.);
		Sound(2.6f, TEXT("shot"), 0.3f); Sound(5.2f, TEXT("shot"), 0.24f); Sound(7.8f, TEXT("shot"), 0.18f);
		return;
	}
	// somebody goes and looks. If the car stands there, they go another way
	Measure();
	for (int32 i = 0; i < 6; ++i)
	{
		bool bFree = true;
		for (const FVector& Place : { Woods(620, 60), Woods(596, 36), Woods(505, -60), Woods(280, 60) }) { const FVector In0 = Car.InverseTransformPosition(Place); if (In0.X > Back - 90. && In0.X < Front + 90. && FMath::Abs(In0.Y) < 200.) { bFree = false; } }
		if (bFree) { break; }
		Base += 25.f;
	}
	const FVector Pine = Woods(620, 60);
	const FVector2D From = MoFlat(Woods(180, -30)), To = MoFlat(Woods(505, -60));
	Ring(0.f, TEXT("ground_turn"));
	FMoPlayer* P = Put(You, 0.f, FVector(From.X, From.Y, 0), In(0));
	if (!P) { return; }
	D.AddShape(D.Root, D.Cylinder, Pine + FVector(0, 0, 300), FRotator::ZeroRotator, FVector(0.38f, 0.38f, 6.f), FLinearColor(0.045f, 0.028f, 0.018f));
	D.AddPointLight(D.Root, Woods(470, -140, 250), FLinearColor(0.55f, 0.68f, 1.f), 16.f, 1300.f, true);
	MoGo(*P, 0.1f, { To }, 100.f);
	Still(0.f, At(10, 190, 142), Woods(520, 20, 104), 46.f);
	if (Text.Contains(TEXT("rifle stands")))
	{
		S.Length = 10.5f;
		USceneComponent* Gun = D.AddGroup(D.Root, Woods(596, 36, 4), FRotator(0, Base, 0));
		D.Box(Gun, FVector(0, 0, 24), FVector(3.6f, 10, 48), FLinearColor(0.055f, 0.026f, 0.012f), FRotator(8, 0, 0)); D.Box(Gun, FVector(6, 0, 62), FVector(3.4f, 5, 34), FLinearColor(0.03f, 0.03f, 0.034f), FRotator(8, 0, 0)); D.AddShape(Gun, D.Cylinder, FVector(11, 0, 98), FRotator(8, 0, 0), FVector(0.022f, 0.022f, 0.44f), FLinearColor(0.03f, 0.03f, 0.034f));
		TArray<FVector> Round;
		for (int32 i = 0; i <= 12; ++i) { const float A = 2.f * PI * i / 12.f; Round.Add(Woods(560 + 34 * FMath::Cos(A), 40 + 42 * FMath::Sin(A))); }
		Prints(4.6f, Round);
		Prints(4.6f, { Woods(600, 110), Woods(1500, 380) });
		MoAct(M, *P, 5.2f, TEXT("look_down"), true, 0.6f);
		Keep(4.6f, Woods(170, 90, 150), Woods(585, 0, 92), 50.f);
		return;
	}
	// one more, much closer
	S.Length = 9.5f;
	USceneComponent* Burst = D.AddGroup(D.Root, Woods(515, -8, 206));
	for (int32 i = 0; i < 9; ++i) { D.AddShape(Burst, D.Sphere, FVector(9 * (i % 3) - 9, 8 * (i / 3) - 8, 7 * (i % 4)), FRotator::ZeroRotator, FVector(0.06f + 0.02f * (i % 3)), FLinearColor(0.75f, 0.8f, 0.88f)); }
	D.AddShape(D.Root, D.Cylinder, Woods(560, 0, 216), FRotator(0, Base, 84), FVector(0.05f, 0.05f, 1.5f), FLinearColor(0.045f, 0.028f, 0.018f));
	MoSlide(S, Burst, 3.86f, 4.7f, Woods(515, -8, 206), Woods(470, -20, 6), FRotator::ZeroRotator, FRotator(60, 30, 0));
	Sound(3.8f, TEXT("shot"), 1.f);
	MoStop(*P, 3.7f); MoPlace(*P, 3.6f, To, In(0));
	MoAct(M, *P, 3.85f, TEXT("flinch"), false, 0.05f);
	MoPlace(*P, 6.4f, MoFlat(Woods(430, 0)), In(180) );
	MoAct(M, *P, 6.41f, TEXT("hold_shoulder"), false, 0.f);
	Still(3.4f, Woods(280, 90, 140), Woods(505, -40, 124), 46.f);
	Keep(6.4f, Woods(90, -70, 136), Woods(430, 0, 134), 50.f);
}

void FWRNight::Dog(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	FMoPlayer* Man = M.Player(TEXT("dogman"));
	if (!Man) { return; }
	USceneComponent* Leash = D.SeqNamed.FindRef(TEXT("leash")).Get();
	const FVector Edge = Woods(385, -54);
	if (ChoiceId == TEXT("help"))
	{
		const bool bFound = Text.Contains(TEXT("puts its head"));
		const FVector Deep = Woods(660, 30);
		Ring(0.f, TEXT("ground_sit"));
		FMoPlayer* P = Put(You, 0.f, Woods(300, -60), In(0));
		if (!P) { return; }
		MoGo(*P, 0.1f, { MoFlat(Woods(560, -70)) }, 86.f);
		MoPlace(*Man, 0.f, MoFlat(Woods(380, 50)), In(0)); MoGo(*Man, 0.1f, { MoFlat(Deep) }, 86.f);
		Still(0.f, At(8, 120, 150), Woods(600, 0, 100), 46.f);
		if (bFound)
		{
			S.Length = 12.f;
			USceneComponent* Dog = D.AddDog(Woods(1050, 170), 0.f);
			const float Yaw = (float)(Woods(720, 90) - Woods(1050, 170)).Rotation().Yaw;
			Dog->SetWorldRotation(FRotator(0, Yaw, 0));
			Later(Dog, 3.5f);
			MoSlide(S, Dog, 3.6f, 7.4f, Woods(1050, 170), Woods(752, 98), FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
			D.AddPointLight(D.Root, Woods(560, -150, 220), FLinearColor(0.55f, 0.68f, 1.f), 20.f, 1300.f, true);
			MoPlace(*P, 3.5f, MoFlat(Woods(690, -110)), In(0) + 50.f); MoPlace(*Man, 3.5f, MoFlat(Deep), In(0) + 20.f);
			MoAct(M, *Man, 6.8f, TEXT("open_hands"), true, 0.6f);
			MoAct(M, *P, 5.f, TEXT("step_back"), true, 0.3f);
			// only a flank and the head under his hand
			Still(3.5f, Woods(560, -96, 122), Woods(706, 62, 96), 34.f);
			// and what he leaves beside the fire
			USceneComponent* Sack = D.AddShape(D.Root, D.Sphere, Woods(262, 14, 16), FRotator(0, 20, 0), FVector(0.5f, 0.42f, 0.4f), FLinearColor(0.2f, 0.16f, 0.1f));
			Later(Sack, 8.8f);
			MoPlace(*P, 8.8f, MoFlat(At(150, 142)), In(150)); MoAct(M, *P, 8.81f, TEXT("ground_sit"), false, 0.f);
			Man->Until = 8.8f; Show(Dog, 8.8f, false);
			// seen from where he went
			Prints(8.8f, { Woods(292, 20), Woods(1200, 120) });
			Keep(8.8f, Woods(455, -66, 96), Woods(180, 14, 44), 48.f);
			return;
		}
		// back to the light, and he stays where he is
		S.Length = 11.f;
		MoPlace(*Man, 3.8f, MoFlat(Woods(640, 60)), In(0)); 
		MoPlace(*P, 3.8f, MoFlat(Woods(540, -40)), In(180)); MoGo(*P, 3.82f, { MoFlat(Woods(330, -64)) }, 60.f);
		MoFace(*P, 8.f, In(0), 1.1f);
		if (Party.Num())
		{
			const FString L = Mate(FString());
			if (FMoPlayer* Q = Put(L, 3.8f, Woods(520, 60), In(180))) { MoGo(*Q, 3.86f, { MoFlat(Woods(390, 66)) }, 64.f); MoFace(*Q, 6.f, In(0), 1.f); MoGo(*Q, 7.1f, { MoFlat(Woods(320, 74)) }, 60.f); MoFace(*Q, 8.6f, In(0), 1.f); }
		}
		Keep(3.8f, At(12, 120, 142), Woods(520, 10, 112), 48.f);
		return;
	}
	if (ChoiceId == TEXT("fire"))
	{
		Ring(0.f, TEXT("ground_sit"));
		if (Text.Contains(TEXT("goes on along")))
		{
			MoAct(M, *Man, 0.4f, TEXT("look_down"), false, 0.4f);
			MoGo(*Man, 3.2f, { MoFlat(Woods(490, -200)), MoFlat(Woods(600, -900)) }, 92.f);
			Still(0.f, Woods(120, 70, 122), Edge + FVector(0, 0, 134), 56.f);
			Beyond(3.4f, true);
			return;
		}
		// he sits down with them. Behind him the snow creaks
		S.Length = 11.f;
		const FVector Sits = At(222, 158);
		MoPlace(*Man, 0.f, MoFlat(Sits), In(222)); MoAct(M, *Man, 0.01f, TEXT("eat_box"), false, 0.f);
		MoPlace(*Man, 0.f, MoFlat(Sits), In(222)); MoAct(M, *Man, 0.02f, TEXT("ground_sit"), false, 0.f);
		if (Leash) { Show(Leash, 0.f, false); }
		if (Party.Num() > 1) { const FString W = Mate(Lead()); Put(W, 0.f, At(258, 160), In(258), TEXT("ground_sit")); }
		Face(0.f, 222, false, 84.f, 36.f, -30.f);
		USceneComponent* Dog = D.AddDog(At(214, 318), In(214) + 78.f, true);
		D.AddPointLight(D.Root, At(180, 480, 230), FLinearColor(0.55f, 0.68f, 1.f), 12.f, 700.f, true);
		Later(Dog, 4.f);
		if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 5.f, TEXT("ground_turn"), true, 0.4f, 1.f, true); MoAct(M, *P, 7.2f, TEXT("ground_away"), true, 0.3f, 1.f, true); }
		// over its back, from the dark
		Keep(4.f, At(196, 520, 104), At(216, 150, 62), 44.f);
		return;
	}
	// good night
	Ring(0.f, TEXT("ground_turn"));
	if (Text.Contains(TEXT("lifts the leash")))
	{
		MoAct(M, *Man, 0.6f, TEXT("wave"), false, 0.5f, 0.8f);
		Man->Until = 4.6f;
		if (Leash)
		{
			// it goes up with the hand it is wound round
			AWRDirector* Dir = &D; TWeakObjectPtr<USceneComponent> Hang = Leash; const FVector Low = Leash->GetRelativeLocation();
			S.Tick = [Dir, Hang, Low](float T)
			{
				const FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("dogman")) : nullptr;
				if (Q && Q->Fig.IsValid() && Hang.IsValid()) { const FVector To = Q->Fig->GetComponentTransform().InverseTransformPosition(MoHand(*Q, false, true)); Hang->SetRelativeLocation(FMath::Lerp(Low, To, MoEase((T - 0.6f) / 0.6f))); }
			};
		}
		Still(0.f, Woods(120, 70, 122), Edge + FVector(0, 0, 138), 58.f);
		// the fire, and all of you round it, from out there
		Keep(4.6f, Woods(520, -90, 158), At(176, 90, 52), 40.f);
		return;
	}
	// in the morning, beside the car
	S.Length = 11.f;
	MoFace(*Man, 0.5f, In(0), 1.f); MoGo(*Man, 1.5f, { MoFlat(Woods(900, 160)) }, 92.f);
	Beyond(0.f, false);
	const FTransform Ours = D.CarPlace(Stage);
	const FVector Side = Ours.TransformPosition(FVector(0, 1, 0)) - Ours.GetLocation(), Lie = Ours.GetLocation() + Side * ((Fire - Ours.GetLocation() - Side * 100).Size2D() > (Fire - Ours.GetLocation() + Side * 100).Size2D() ? -215. : 215.);
	const FVector Out = (Lie - Ours.GetLocation()).GetSafeNormal2D(), Along(-Out.Y, Out.X, 0);
	Man->Until = 4.6f;
	Dark(4.6f); Morning(4.6f, Lie);
	USceneComponent* Bed = D.AddGroup(D.Root, Lie, FRotator(0, (float)Along.Rotation().Yaw, 0));
	D.AddShape(Bed, D.Sphere, FVector(0, 0, 0.5f), FRotator::ZeroRotator, FVector(2.6f, 1.5f, 0.03f), FLinearColor(0.34f, 0.4f, 0.48f));
	for (int32 i = 0; i < 12; ++i) { const float A = 30.f * i; D.AddShape(Bed, D.Sphere, FVector(138.f * FMath::Cos(FMath::DegreesToRadians(A)), 82.f * FMath::Sin(FMath::DegreesToRadians(A)), 2), FRotator(0, A + 90.f, 0), FVector(0.8f, 0.24f, 0.13f), FLinearColor(0.7f, 0.76f, 0.84f)); }
	for (int32 i = 0; i < 16; ++i) { D.Box(D.Root, Ours.GetLocation() + Out * 99 + Along * (-86 + 11 * i) + FVector(0, 0, 66 + 9 * ((i * 5) % 4)), FVector(0.5f, 0.6f, 11), FLinearColor(0.3f, 0.3f, 0.32f), FRotator(12.f * (i % 3) - 12.f, 0, 20.f * (i % 5) - 40.f)); }
	Later(Bed, 4.6f);
	Aside(4.6f, Lie);
	Put(You, 4.6f, Lie + Along * 165 + Out * 20, (float)(-Along).Rotation().Yaw, TEXT("kneel_by"), true);
	Keep(4.6f, Lie + Out * 330 - Along * 170 + FVector(0, 0, 150), Lie + Along * 20 + FVector(0, 0, 42), 48.f);
}

void FWRNight::Birth(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	FMoPlayer* Man = M.Player(TEXT("husband"));
	USceneComponent* Cab = D.SeqNamed.FindRef(TEXT("truck")).Get();
	USceneComponent* Lamp = D.SeqNamed.FindRef(TEXT("lamp")).Get();
	if (!Man || !Cab || !Lamp) { return; }
	const FVector Way = MoWayIn(Stage), R(-Way.Y, Way.X, 0);
	const float Yaw = (float)Cab->GetComponentRotation().Yaw;
	const auto By = [&](double X, double Y, double Z = 0.) { return Cab->GetComponentLocation() + FRotator(0, Yaw, 0).RotateVector(FVector(X, Y, Z)); };
	/** The side of it that the camera can see. */
	const double Near = Stage == TEXT("town_street") || (By(0, 100) - C).Size2D() < (By(0, -100) - C).Size2D() ? 1. : -1.;
	const FVector There = Cab->GetComponentLocation();
	/** On a cut it has turned round and shut its doors, and pulls out: only its tail is seen, with the hazard lights on. It never drives longer than the scene, or it would vanish. */
	USceneComponent* Tail = D.AddGroup(Cab, FVector(-286, 0, 92));
	for (const float Side : { -1.f, 1.f }) { D.AddShape(Tail, D.Sphere, FVector(0, Side * 76, 0), FRotator::ZeroRotator, FVector(0.09f, 0.12f, 0.2f), FLinearColor(1.f, 0.05f, 0.02f) * 9.f, true, false); }
	TWeakObjectPtr<UPointLightComponent> Glow = D.AddPointLight(Tail, FVector(-60, 0, 20), FLinearColor(1.f, 0.2f, 0.05f), 0.f, 900.f, true);
	Tail->SetVisibility(false, true);
	const auto Off = [&](float T, float Far)
	{
		Show(TEXT("doors"), T, false); Show(Tail, T, true);
		const TFunction<void(float)> Before = S.Tick;
		S.Tick = [Before, Glow, T](float X) { if (Before) { Before(X); } if (Glow.IsValid()) { Glow->SetIntensity(X < T ? 0.f : FMath::Fmod(X - T, 0.9f) < 0.5f ? 26.f : 7.f); } };
		MoCue(S, S.Length - 0.001f, [Glow]() { if (Glow.IsValid()) { Glow->SetIntensity(26.f); } });
		const bool bTown = Stage == TEXT("town_street"); // between the parked cars, and not into the one that lies across the street
		const FVector Out = bTown ? FVector(0.9995, 0.03, 0) : Way; const double Long = bTown ? FMath::Min(Far, 1050.f) : Far;
		MoDrive(S, Cab, T, S.Length - 0.02f, { There, There + Out * Long * 0.33, There + Out * Long * 0.66, There + Out * Long }, false, true);
	};
	TArray<FString> All = Party; All.Insert(You, 0);
	const auto Watch = [&](float T, const FString& But) { for (int32 i = 0; i < All.Num(); ++i) { if (All[i] == But) { continue; } const FVector P0 = C - Way * 40 + R * (i ? (i % 2 ? 150. : -150.) * ((i + 1) / 2) : 0.); Put(All[i], T, P0, MoYaw(MoFlat(P0), MoFlat(Cab->GetComponentLocation()))); } };
	if (ChoiceId == TEXT("medic") || ChoiceId == TEXT("help"))
	{
		const FString W = ChoiceId == TEXT("medic") ? Lead() : You;
		const bool bQuiet = Text.Contains(TEXT("nothing moves"));
		Watch(0.f, W);
		// at the open door, from behind. What happens in there is only heard
		FMoPlayer* P = Put(W, 0.f, By(30, Near * 128), Yaw - Near * 90.f, TEXT("look_in"), true);
		if (!P) { return; }
		MoPlace(*Man, 0.f, MoFlat(By(-120, Near * 158)), Yaw - Near * 60.f); MoAct(M, *Man, 0.01f, TEXT("hall_ears"), false, 0.f); MoStop(*Man, 0.02f);
		for (const float X : { -34.f, 34.f }) { D.Box(Cab, FVector(20 + X, 0, 142), FVector(3, 150, 44), FLinearColor(0.55f, 0.57f, 0.6f)); } // breath on the windows
		TWeakObjectPtr<USceneComponent> Sway = Lamp;
		S.Tick = [Sway, bQuiet](float T) { const float A = bQuiet ? FMath::Max(0.f, 1.f - T / 6.f) : 1.f; if (Sway.IsValid()) { Sway->SetRelativeLocation(FVector(38 + 7 * A * FMath::Sin(T * 2.6f), 10 + 9 * A * FMath::Sin(T * 2.1f), 150)); } };
		Still(0.f, By(-250, Near * 430, 140), By(20, Near * 90, 112), 44.f);
		Still(4.2f, By(-40, Near * 340, 142), By(20, Near * 90, 116), 42.f);
		// she does not cry at first: the lamp hangs still, and nobody moves
		const float Go = bQuiet ? 10.4f : 8.6f;
		MoAct(M, *P, Go - 2.4f, TEXT("look_up"), true, 0.8f);
		if (bQuiet)
		{
			// a sound so small that he stops breathing to hear it
			Still(7.4f, By(-250, Near * 430, 140), By(20, Near * 90, 112), 34.f);
			S.Length = Go + 4.4f;
			const FVector He = By(-150, Near * 262), Ahead = FRotator(0, Yaw - Near * 60.f, 0).RotateVector(FVector(1, 0, 0)), Beside(-Ahead.Y, Ahead.X, 0);
			MoPlace(*Man, Go, MoFlat(He), Yaw - Near * 60.f); MoAct(M, *Man, Go, TEXT("stand_dead"), true, 0.f);
			Keep(Go, FVector(He.X, He.Y, O.Z + 160) + Ahead * 130 + Beside * Near * 74, FVector(He.X, He.Y, O.Z + 162), 42.f);
			return;
		}
		// in somebody's arms, and hers already reaching for it
		S.Length = Go + (ChoiceId == TEXT("help") ? 9.6f : 5.2f);
		MoPlace(*P, Go, MoFlat(By(8, Near * 166)), Yaw - Near * 60.f); MoAct(M, *P, Go + 0.01f, TEXT("cradle"), false, 0.f);
		const float Take = ChoiceId == TEXT("help") ? Go + 4.4f : 1.e6f;
		D.HoldProp(P, FMoProp::Bundle, Go, Take, FVector(0, 0, -4000));
		MoPlace(*Man, Go, MoFlat(By(-84, Near * 176)), Yaw - Near * 20.f); MoAct(M, *Man, Go + 0.01f, TEXT("open_hands"), true, 0.f);
		USceneComponent* Reach = D.AddGroup(Cab, FVector(30, Near * 58, 124), FRotator(0, Near * 90.f, 0));
		for (const float Side : { -1.f, 1.f }) { D.AddShape(Reach, D.Cylinder, FVector(16, Side * 13, 0), FRotator(84, 0, 0), FVector(0.095f, 0.095f, 0.5f), FLinearColor(0.12f, 0.04f, 0.05f)); D.AddShape(Reach, D.Sphere, FVector(44, Side * 11, 3), FRotator::ZeroRotator, FVector(0.13f, 0.09f, 0.06f), FLinearColor(0.42f, 0.25f, 0.18f)); }
		Later(Reach, Go); if (Take < S.Length) { Show(Reach, Take, false); }
		const FVector Eye = By(150, Near * 390, 150), Look = By(0, Near * 128, 130);
		if (ChoiceId == TEXT("medic")) { Keep(Go, Eye, Look, 46.f); return; }
		Still(Go, Eye, Look, 46.f);
		// ten miles an hour, with its hazard lights on
		Man->Until = Take;
		MoPlace(*P, Take, MoFlat(There - Way * 120 - R * 160), (float)Way.Rotation().Yaw); MoStop(*P, Take);
		Off(Take, 1000.f);
		Keep(Take, There - Way * 430 + R * 60 + FVector(0, 0, 150), There + Way * 500 + FVector(0, 0, 92), 48.f);
		return;
	}
	Watch(0.f, FString());
	if (ChoiceId == TEXT("blankets"))
	{
		S.Length = 11.f;
		FMoPlayer* P = Put(You, 0.f, By(40, Near * 250), Yaw - Near * 90.f);
		if (!P) { return; }
		MoGo(*P, 0.1f, { MoFlat(By(40, Near * 150)) }, 80.f); MoAct(M, *P, 1.6f, TEXT("look_in"), true, 0.5f);
		D.HoldProp(P, FMoProp::Coats, -1.e6f, 2.8f, FVector(0, 0, -4000));
		MoPlace(*Man, 0.f, MoFlat(By(-40, Near * 175)), Yaw - Near * 40.f);
		Man->Until = 5.f;
		Still(0.f, By(-150, Near * 400, 138), By(20, Near * 120, 108), 44.f);
		// gone, and one of them left lying in its tracks
		MoPlace(*P, 5.f, MoFlat(There - Way * 60 + R * 165), (float)Way.Rotation().Yaw); MoStop(*P, 5.f);
		USceneComponent* One = D.AddGroup(D.Root, FVector((There - Way * 190 - R * 30).X, (There - Way * 190 - R * 30).Y, O.Z), FRotator(0, Yaw + 30.f, 0));
		D.Box(One, FVector(0, 0, 5), FVector(74, 48, 9), FLinearColor(0.2f, 0.05f, 0.03f)); D.Box(One, FVector(18, 14, 12), FVector(44, 34, 8), FLinearColor(0.17f, 0.045f, 0.028f), FRotator(6, 24, 0));
		Later(One, 5.f);
		Off(5.f, 3000.f); Sound(5.f, TEXT("engines"), 0.5f); Sound(5.2f, TEXT("door"), 0.6f);
		Keep(5.f, There - Way * 560 - R * 60 + FVector(0, 0, 146), There + R * 30 + FVector(0, 0, 58), 60.f);
		return;
	}
	// back the way he came, falling twice
	S.Length = 15.f;
	const FVector2D A = MoFlat(C + Way * 250), B = MoFlat(C + Way * 470), E = MoFlat(C + Way * 640 + R * 30), Door = MoFlat(By(-20, Near * 130));
	MoPlace(*Man, 0.f, A, (float)Way.Rotation().Yaw + 180.f); MoAct(M, *Man, 0.01f, TEXT("open_hands"), true, 0.f); MoStop(*Man, 0.8f);
	MoGo(*Man, 1.4f, { B }, 220.f, true);
	MoAct(M, *Man, 2.5f, TEXT("fall_face"), true, 0.1f); MoStop(*Man, 4.6f);
	MoGo(*Man, 5.2f, { E }, 220.f, true);
	MoAct(M, *Man, 6.1f, TEXT("fall_face"), true, 0.1f); MoStop(*Man, 8.f);
	MoGo(*Man, 8.5f, { MoFlat(By(330, Near * 200)), MoFlat(By(120, Near * 170)), Door }, 230.f, true);
	Still(0.f, C - Way * 240 + R * 75 + FVector(0, 0, 158), C + Way * 520 + FVector(0, 0, 100), 46.f);
	// he is gone, on the cut. What stays is where he fell, and the lights getting smaller
	const float T = 10.4f;
	Man->Until = T;
	const FVector F0(E.X, E.Y, O.Z);
	USceneComponent* Dent = D.AddGroup(D.Root, F0, FRotator(0, (float)Way.Rotation().Yaw, 0));
	const FLinearColor Deep(0.2f, 0.25f, 0.33f);
	D.AddShape(Dent, D.Sphere, FVector(0, 0, 0.4f), FRotator::ZeroRotator, FVector(1.f, 0.5f, 0.02f), Deep); D.AddShape(Dent, D.Sphere, FVector(-66, 0, 0.4f), FRotator::ZeroRotator, FVector(0.8f, 0.34f, 0.018f), Deep);
	for (const float Side : { -1.f, 1.f }) { D.AddShape(Dent, D.Sphere, FVector(44, Side * 34, 0.5f), FRotator(0, Side * 24.f, 0), FVector(0.5f, 0.15f, 0.02f), Deep); D.AddShape(Dent, D.Sphere, FVector(-10, Side * 30, 2), FRotator(0, 0, 0), FVector(0.9f, 0.16f, 0.07f), FLinearColor(0.7f, 0.76f, 0.84f)); }
	Later(Dent, T);
	Prints(T, { F0 + Way * 70, FVector(Door.X, Door.Y, O.Z) });
	Sound(T, TEXT("door"), 0.6f);
	Off(T, 2600.f);
	Keep(T, F0 - Way * 230 + R * 60 + FVector(0, 0, 112), F0 + Way * 260 + FVector(0, 0, 30), 52.f);
}

// ------------------------------------------------------------------ the room with the stove

/** Everybody into a place on a cut, the player first. */
void FWRNight::Crowd(float T, const TArray<FVector>& Places, const TCHAR* Act, const FVector& Look, const FString& But)
{
	TArray<FString> All = Party; All.Insert(TEXT("player"), 0);
	int32 n = 0;
	for (const FString& Who : All)
	{
		if (Who == But) { continue; }
		const FVector P0 = Places[n % Places.Num()] + FVector(9, 7, 0) * (n / Places.Num());
		if (FMoPlayer* P = Put(Who, T, P0, MoYaw(MoFlat(P0), MoFlat(Look)), Act)) { P->Z = (float)O.Z; if (Act) { P->Keys.Last().Rate = 0.92f + 0.06f * (n % 4); } }
		++n;
	}
}

/** A handful of plaster comes down from the ceiling. */
void FWRNight::Dust(float T, const FVector& Where)
{
	USceneComponent* G = D.AddGroup(D.Root, Where + FVector(0, 0, 252));
	for (int32 i = 0; i < 7; ++i) { D.AddShape(G, D.Sphere, FVector(5.f * (i % 3) - 5, 4.f * (i % 4) - 6, 7.f * i - 20), FRotator::ZeroRotator, FVector(0.026f + 0.01f * (i % 3)), FLinearColor(0.5f, 0.48f, 0.42f), false, false); }
	// it stays where it fell
	USceneComponent* Lain = D.AddGroup(D.Root, Where + FVector(0, 0, 0.6f), FRotator(0, (float)FMath::Fmod(Where.X * 7., 360.), 0));
	D.AddShape(Lain, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.3f, 0.22f, 0.012f), FLinearColor(0.32f, 0.3f, 0.26f), false, false);
	for (int32 i = 0; i < 6; ++i) { const float A = 61.f * i, Far = 13.f + 4.f * (i % 3); D.AddShape(Lain, D.Sphere, FVector(Far * FMath::Cos(FMath::DegreesToRadians(A)), Far * FMath::Sin(FMath::DegreesToRadians(A)), 0.6f), FRotator(0, 40.f * i, 0), FVector(0.05f, 0.035f, 0.02f), FLinearColor(0.36f, 0.34f, 0.3f), false, false); }
	Later(Lain, T + 0.6f);
	MoSlide(S, G, T, T + 0.75f, Where + FVector(0, 0, 252), Where + FVector(0, 0, 14), FRotator::ZeroRotator, FRotator(0, 40, 0));
	Later(G, T); Show(G, T + 0.8f, false);
	Sound(T, TEXT("mo_pat"), 0.55f);
}

/** Brown smoke out of the stove and along the ceiling. */
void FWRNight::Smoke()
{
	const FVector Eye = Ro(60, -170, 130);
	USceneComponent* All = D.AddGroup(D.Root, O);
	D.SeqNamed.Add(TEXT("smoke"), All);
	for (int32 i = 0; i < 14; ++i)
	{
		const FVector P0 = i < 4 ? Ro(462 - 16 * i, 148 - 12 * i, 76 + 42 * i) : Ro(440 - 74 * (i % 6), 130 - 100 * (i % 3), 232 - 5 * (i % 4));
		if (USceneComponent* Puff = D.AddPuff(All, P0 - O, i < 4 ? 60.f + 18 * i : 190.f, i < 4 ? 60.f : 58.f, FLinearColor(0.13f, 0.095f, 0.06f), 0.32f)) { Puff->SetWorldRotation((Eye - P0).Rotation()); }
	}
}

void FWRNight::Room(const FString& Id)
{
	const FLinearColor Wood(0.09f, 0.055f, 0.035f);
	// both doors, shut. Their hinges are on the left
	USceneComponent* Front0 = D.AddGroup(D.Root, Ro(-6, -160, 0));
	D.Box(Front0, FVector(0, 45, 102), FVector(5, 88, 202), Wood); D.Box(Front0, FVector(6, 80, 100), FVector(8, 3, 12), FLinearColor(0.2f, 0.17f, 0.1f));
	D.SeqNamed.Add(TEXT("front"), Front0);
	USceneComponent* Inner = D.AddGroup(D.Root, Ro(105, 233, 0));
	D.Box(Inner, FVector(45, 0, 103), FVector(88, 5, 200), Wood); D.Box(Inner, FVector(80, -5, 98), FVector(4, 8, 4), FLinearColor(0.3f, 0.26f, 0.14f));
	D.SeqNamed.Add(TEXT("inner"), Inner);
	const TArray<FVector> Round = { Ro(352, 20), Ro(330, 118), Ro(404, -44), Ro(268, 62), Ro(300, -60), Ro(240, 0) };
	if (Id == TEXT("n_above"))
	{
		// somebody walks, from one wall to the other, over a ceiling with nothing above it
		S.Name = TEXT("upstairs");
		S.Length = 13.f;
		Crowd(0.f, Round, TEXT("ground_sit"), Ro(500, 150));
		for (int32 i = 0; i < 9; ++i) { Dust(1.4f + 0.8f * i, FMath::Lerp(Ro(120, -190), Ro(458, 128), i / 8.f)); }
		TArray<FString> All = Party; All.Insert(TEXT("player"), 0);
		for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 2.2f + 0.4f * i, TEXT("ground_up"), true, 0.4f, 0.8f + 0.1f * (i % 3), i % 2 == 1); } }
		Still(0.f, Ro(30, 170, 126), Ro(330, -30, 118), 76.f);
		Still(4.6f, Ro(560, -60, 60), Ro(330, 40, 74), 60.f);
		Keep(8.2f, Ro(70, -186, 92), Ro(430, 96, 128), 58.f);
		return;
	}
	if (Id == TEXT("n_chimney"))
	{
		S.Name = TEXT("something in the chimney");
		S.Length = 12.f;
		Smoke();
		FMoPlayer* You = nullptr;
		Crowd(0.f, { Ro(424, 148), Ro(300, 84), Ro(510, -110), Ro(226, 44), Ro(262, 130), Ro(330, -104) }, nullptr, Ro(500, 150));
		You = Put(TEXT("player"), 0.f, Ro(424, 148), 0.f, TEXT("kneel_work"));
		// the window is up, and the snow comes in
		D.Box(D.Root, Ro(330, -227, 124), FVector(104, 3, 44), FLinearColor(0.1f, 0.14f, 0.22f)); D.Box(D.Root, Ro(330, -223, 150), FVector(112, 5, 5), Wood);
		TArray<TWeakObjectPtr<USceneComponent>> Flakes;
		for (int32 i = 0; i < 26; ++i) { Flakes.Add(D.AddShape(D.Root, D.Sphere, Ro(330, -200, 120), FRotator::ZeroRotator, FVector(0.022f + 0.008f * (i % 3)), FLinearColor(0.7f, 0.77f, 0.86f), false, false)); }
		const FVector In0 = Ro(330, -224, 124);
		S.Tick = [Flakes, In0](float T) { for (int32 i = 0; i < Flakes.Num(); ++i) { const float X = T * 0.55f + i * 0.137f, U = FMath::Fmod(X, 1.f); if (Flakes[i].IsValid()) { Flakes[i]->SetVisibility((1.f - U) / 0.55f + T < 11.9f); /* the last of them is down before the picture stands still */ Flakes[i]->SetWorldLocation(In0 + FVector(9.f * (i % 11) - 45 + 60 * U * FMath::Sin(i * 1.3f), 190 * U, 12.f * (i % 4) - 18 - 105 * U * U)); } } };
		MoCue(S, S.Length - 0.001f, [Flakes]() { for (const TWeakObjectPtr<USceneComponent>& F : Flakes) { if (F.IsValid()) { F->SetVisibility(false); } } }); // none hangs in the air when it is skipped
		Still(0.f, Ro(60, -186, 128), Ro(450, 90, 116), 60.f);
		Still(4.4f, Ro(500, -10, 88), Ro(456, 150, 84), 54.f);
		Keep(8.f, Ro(486, 70, 128), Ro(320, -227, 118), 60.f);
		(void)You;
		return;
	}
	// a chair wedged under a handle, a line of light, and something that moves across it
	S.Name = TEXT("the chair under the door");
	S.Length = 13.5f;
	USceneComponent* Prop = D.AddChair(FVector::ZeroVector, false);
	Prop->SetWorldLocationAndRotation(Ro(178, 190, 6), FRotator(12, -90, 0));
	D.SeqNamed.Add(TEXT("chair"), Prop);
	USceneComponent* Line = D.AddGroup(D.Root, Ro(150, 228, 0));
	D.Box(Line, FVector(0, 0, 1.4f), FVector(86, 4, 2.4f), FLinearColor(1.f, 0.66f, 0.3f) * 5.f, FRotator::ZeroRotator, true);
	D.AddPointLight(Line, FVector(0, -9, 5), FLinearColor(1.f, 0.62f, 0.3f), 1.2f, 160.f, false);
	D.SeqNamed.Add(TEXT("line"), Line);
	USceneComponent* Feet = D.AddGroup(D.Root, Ro(60, 226, 2));
	for (const float X : { -11.f, 11.f }) { D.Box(Feet, FVector(X, -1, 0), FVector(10, 4, 5), FLinearColor(0.004f, 0.003f, 0.003f)); }
	MoSlide(S, Feet, 5.4f, 7.2f, Ro(60, 226, 2), Ro(152, 226, 2), FRotator::ZeroRotator, FRotator::ZeroRotator);
	D.SeqNamed.Add(TEXT("feet"), Feet);
	Crowd(0.f, { Ro(118, 30), Ro(320, 44), Ro(88, -50), Ro(384, -6), Ro(42, 66), Ro(436, 60) }, nullptr, Ro(150, 230));
	const FVector Eye = Ro(300, -190, 146), Door = Ro(158, 200, 88);
	Still(0.f, Eye, Door, 56.f);
	Still(4.6f, Ro(236, 90, 30), Ro(152, 232, 18), 46.f);
	Still(7.8f, Ro(206, 210, 122), Ro(216, 0, 142), 80.f); // their faces, from the door
	Keep(10.4f, Eye, Door + FVector(0, 0, 14), 66.f);
}

void FWRNight::Above(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	const TArray<FVector> Round = { Ro(352, 20), Ro(330, 118), Ro(404, -44), Ro(268, 62), Ro(300, -60), Ro(240, 0) };
	const FVector Over = Ro(420, 70);
	if (ChoiceId == TEXT("knock"))
	{
		const bool bMan = Text.Contains(TEXT("hole in the ceiling"));
		S.Length = 11.f;
		const TArray<FVector> Off = { Ro(0, 0), Ro(300, 114), Ro(450, -90), Ro(226, 76), Ro(500, -20), Ro(376, -160) };
		Crowd(0.f, Off, TEXT("stand_up_at"), Over);
		D.Box(D.Root, Over + FVector(0, 0, 21), FVector(62, 46, 42), FLinearColor(0.11f, 0.068f, 0.04f));
		FMoPlayer* P = Put(You, 0.f, Over, 200.f, TEXT("knock_up"));
		if (!P) { return; }
		P->Z = (float)O.Z + 42.f;
		for (const float T : { 1.1f, 1.42f, 1.74f }) { Sound(T, TEXT("mo_knock"), 0.6f); }
		Still(0.f, Ro(120, -160, 96), Over + FVector(0, 0, 150), 52.f);
		AWRDirector* Dir = &D; const float Floor = (float)O.Z;
		const auto Down = [&](float T) { MoCue(S, T, [Dir, Floor]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("player")) : nullptr) { Q->Z = Floor; } }); };
		if (bMan)
		{
			// a hole, what came down with it, and a man who will not put his bag down
			const float T = 5.2f;
			const FVector Hole = Ro(300, -20);
			USceneComponent* G = D.AddGroup(D.Root, Hole);
			D.Box(G, FVector(0, 0, 261), FVector(92, 84, 3), FLinearColor(0.004f, 0.005f, 0.008f), FRotator(0, 12, 0));
			for (int32 i = 0; i < 8; ++i) { D.Box(G, FVector(52.f * FMath::Cos(i * 0.8f), 46.f * FMath::Sin(i * 0.8f), 257 - 5 * (i % 3)), FVector(30, 17, 3), FLinearColor(0.27f, 0.25f, 0.2f), FRotator(20 + 9 * (i % 3), i * 46.f, 0)); }
			for (int32 i = 0; i < 9; ++i) { D.Box(G, FVector(22.f * (i % 4) - 40, 26.f * (i % 3) - 30, 2 + 2 * (i % 3)), FVector(34, 24, 3), FLinearColor(0.27f, 0.25f, 0.2f), FRotator(6 * (i % 3) - 5, i * 37.f, 0)); }
			D.AddShape(G, D.Sphere, FVector(-6, 4, 0), FRotator::ZeroRotator, FVector(1.f, 0.86f, 0.16f), FLinearColor(0.7f, 0.77f, 0.86f));
			D.AddPointLight(G, FVector(0, 0, 238), FLinearColor(0.5f, 0.65f, 1.f), 6.f, 420.f, true);
			Later(G, T);
			FMoPlayer* Man = D.AddPlayer(bReal, TEXT("roofer"), TEXT("roofer"), TEXT("stranger_male"), Hole + FVector(-4, 10, 8), -160.f, FLinearColor(0.3f, 0.13f, 0.03f), 1.f);
			// his boots first, then the rest of him, and he lets go
			Man->From = T;
			const float Low = (float)O.Z + 8.f;
			const auto Drop = [Dir, T, Low](float X) { if (X < T) { return; } if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("roofer")) : nullptr) { const float U = FMath::Clamp((X - T - 2.2f) / 0.5f, 0.f, 1.f); Q->Z = Low + 205.f - 75.f * MoEase((X - T - 0.3f) / 1.5f) - 130.f * U * U; } };
			S.Tick = Drop;
			S.Length = 12.5f;
			const float End = S.Length;
			MoCue(S, End - 0.001f, [Drop, End]() { Drop(End); }); // also when it is skipped
			Drop(T);
			MoAct(M, *Man, T + 0.01f, TEXT("hands_up"), true, 0.f);
			D.HoldProp(Man, FMoProp::Bag, T + 2.6f);
			Sound(T + 2.5f, TEXT("crash"), 0.3f);
			MoAct(M, *Man, T + 2.6f, TEXT("kid_cold"), false, 0.4f);
			Crowd(T, { Ro(210, 74), Ro(436, -20), Ro(396, -118), Ro(190, 130), Ro(490, -64), Ro(340, 120) }, nullptr, Hole); Down(T);
			Sound(4.6f, TEXT("crash"), 0.4f); MoFade(S, 4.7f, T, 0.f, 1.f); MoFade(S, T + 0.1f, T + 0.6f, 1.f, 0.f);
			Still(T, Ro(168, -128, 66), Ro(300, -16, 178), 62.f);
			Keep(T + 3.5f, Ro(40, -184, 120), Ro(330, 0, 142), 62.f);
			return;
		}
		// the same three knocks, from under the floor
		for (const float T : { 3.8f, 4.12f, 4.44f }) { Sound(T, TEXT("mo_knock"), 0.5f); }
		for (const float T : { 7.f, 7.32f, 7.64f }) { Sound(T, TEXT("mo_knock"), 0.9f); }
		Crowd(5.6f, { Ro(396, 26), Ro(322, 112), Ro(410, -66), Ro(236, 96), Ro(450, 90), Ro(290, 160) }, TEXT("stand_up_at"), Ro(320, 20)); Down(5.6f);
		TArray<FString> All = Party; All.Insert(You, 0);
		for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* Q = D.BorrowPlayer(All[i])) { MoAct(M, *Q, 7.4f + 0.2f * i, TEXT("look_down"), true, 0.4f); } }
		TArray<TWeakObjectPtr<USceneComponent>> Grit;
		for (int32 i = 0; i < 16; ++i) { Grit.Add(D.AddShape(D.Root, D.Sphere, Ro(300 + 11 * (i % 5) - 22, 10 + 12 * (i / 5), 1), FRotator::ZeroRotator, FVector(0.018f), FLinearColor(0.42f, 0.4f, 0.35f), false, false)); }
		const FVector Spot = Ro(300, 10, 1);
		S.Tick = [Grit, Spot](float T)
		{
			float Up = 0.f;
			for (const float K : { 7.f, 7.32f, 7.64f }) { const float U = (T - K) / 0.28f; if (U > 0.f && U < 1.f) { Up = 4.f * U * (1.f - U); } }
			for (int32 i = 0; i < Grit.Num(); ++i) { if (Grit[i].IsValid()) { Grit[i]->SetWorldLocation(Spot + FVector(11 * (i % 5) - 22, 12 * (i / 5), (6 + 3 * (i % 4)) * Up)); } }
		};
		Still(5.6f, Ro(180, -110, 40), Ro(306, 26, 20), 52.f);
		Keep(8.4f, Ro(40, -188, 128), Ro(330, 30, 92), 62.f);
		S.Length = 12.f;
		return;
	}
	if (ChoiceId == TEXT("out"))
	{
		S.Length = 11.f;
		Crowd(0.f, Round, TEXT("ground_up"), Ro(500, 150), You);
		FMoPlayer* P = Put(You, 0.f, Ro(-190, -130), 8.f, TEXT("look_up"));
		if (!P) { return; }
		D.AddPointLight(D.Root, Ro(-330, -330, 300), FLinearColor(0.55f, 0.68f, 1.f), 22.f, 1200.f, true);
		Still(0.f, Ro(-560, -330, 132), Ro(-90, -90, 186), 50.f);
		// a roof with nobody on it
		const double Up0 = 289.;
		AWRDirector* Dir = &D; const float High = (float)O.Z + 176.f;
		MoCue(S, 4.f, [Dir, High]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("player")) : nullptr) { Q->Z = High; } });
		MoPlace(*P, 4.f, MoFlat(Ro(190, 1552)), 78.f);
		D.AddSpotLight(D.Root, Ro(196, 1580, 344), FRotator(-9, 66, 0), FLinearColor(1.f, 0.93f, 0.8f), 60.f, 1300.f, 24.f, true);
		if (Text.Contains(TEXT("from nothing to nothing")))
		{
			D.AddTracks({ Ro(230, 1812, Up0), Ro(420, 1868, Up0) }); // with clean snow at both ends
			Keep(4.f, Ro(690, 2060, 500), Ro(296, 1812, 306), 54.f);
			return;
		}
		USceneComponent* Tin = D.AddGroup(D.Root, Ro(330, 1850, Up0));
		for (int32 i = 0; i < 6; ++i) { D.Box(Tin, FVector(58, 17.f * i - 42, 2 + (i % 2) * 2.f), FVector(120, 17, 1.4f), FLinearColor(0.3f, 0.32f, 0.36f)); }
		TWeakObjectPtr<USceneComponent> Edge = Tin; const FVector T0 = Ro(330, 1850, Up0);
		S.Tick = [Edge, T0](float T)
		{
			// it lifts, steps, and lifts again
			const float N = (float)FMath::FloorToInt32(T / 1.1f), U = T / 1.1f - N, Lift = FMath::Sin(FMath::Min(U / 0.7f, 1.f) * PI);
			if (Edge.IsValid()) { Edge->SetWorldLocationAndRotation(T0 + FVector(9.f * (FMath::Min(N, 9.f) + (N < 9.f ? U : 0.f)), 0, 3 + 7 * Lift), FRotator(24.f * Lift, 14, 0)); }
		};
		MoCue(S, S.Length - 0.001f, [Edge, T0]() { if (Edge.IsValid()) { Edge->SetWorldLocationAndRotation(T0 + FVector(81, 0, 3), FRotator(0, 14, 0)); } }); // also when it is skipped
		for (int32 i = 4; i < 10; ++i) { Sound(1.1f * i + 0.8f, TEXT("mo_pat"), 0.5f); }
		Keep(4.f, Ro(690, 2110, 412), Ro(300, 1790, 306), 50.f);
		return;
	}
	// into the corner, away from the fire. The dust goes from one blanket to the next
	const bool bFalls = Text.Contains(TEXT("ton of snow"));
	S.Length = bFalls ? 11.f : 11.5f;
	const TArray<FVector> Corner = { Ro(120, -120), Ro(64, -60), Ro(196, -176), Ro(58, -176), Ro(130, -190), Ro(40, -10) };
	Crowd(0.f, Corner, nullptr, Ro(380, 120));
	Still(0.f, Ro(480, 46, 124), Ro(110, -120, 118), 54.f);
	const FVector Beds[3] = { Ro(330, 128, 7), Ro(372, 58, 7), Ro(392, 196, 7) };
	for (int32 i = 0; i < 3; ++i) { if (!bFalls || i < 2) { Dust((bFalls ? 3.2f : 4.4f) + 1.6f * i, Beds[i]); if (!bFalls) { Dust(4.8f + 1.6f * i, Beds[i] + FVector(14, 8, 0)); } } }
	if (!bFalls) { Keep(3.8f, Ro(262, -116, 158), Ro(362, 126, 36), 64.f); return; }
	const float T = 6.4f;
	Still(3.f, Ro(262, -116, 158), Ro(362, 126, 36), 64.f);
	USceneComponent* G = D.AddGroup(D.Root, Ro(410, 110));
	D.AddShape(G, D.Sphere, FVector(0, 0, 0), FRotator::ZeroRotator, FVector(3.3f, 2.6f, 1.7f), FLinearColor(0.7f, 0.77f, 0.86f));
	D.AddShape(G, D.Sphere, FVector(-90, -50, 0), FRotator::ZeroRotator, FVector(1.9f, 1.7f, 0.7f), FLinearColor(0.7f, 0.77f, 0.86f));
	for (int32 i = 0; i < 9; ++i) { D.Box(G, FVector(44.f * (i % 4) - 80, 50.f * (i % 3) - 60, 62 + 12 * (i % 3)), FVector(96, 40, 5), FLinearColor(0.27f, 0.25f, 0.2f), FRotator(24 * (i % 3) - 20, 41.f * i, 15 * (i % 2))); }
	for (int32 i = 0; i < 3; ++i) { D.Box(G, FVector(40 * i - 60, 20 * i - 30, 150), FVector(14, 14, 260), FLinearColor(0.06f, 0.036f, 0.022f), FRotator(38 + 9 * i, 60.f * i + 20, 0)); }
	D.Box(G, FVector(-10, 0, 260.6f), FVector(290, 220, 3), FLinearColor(0.006f, 0.009f, 0.016f), FRotator(0, 8, 0)); // open to the sky
	D.AddPointLight(G, FVector(-20, -20, 232), FLinearColor(0.55f, 0.68f, 1.f), 34.f, 900.f, true);
	Later(G, T);
	AWRDirector* Dir = &D; const FString St0 = Stage;
	MoCue(S, T, [Dir, St0]() { Dir->DouseLamps(St0, true); });
	Sound(T - 0.15f, TEXT("crash"), 1.f);
	TArray<FString> All = Party; All.Insert(You, 0);
	for (const FString& Who : All) { if (FMoPlayer* P = D.BorrowPlayer(Who)) { MoAct(M, *P, T + 0.02f, TEXT("flinch"), false, 0.f); } }
	MoFade(S, T - 0.05f, T, 0.f, 1.f); MoFade(S, T + 0.15f, T + 0.5f, 1.f, 0.f);
	Keep(T, Ro(230, -204, 150), Ro(400, 100, 92), 74.f);
}

void FWRNight::Chimney(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	const FVector Stove = Ro(505, 150);
	const TArray<FVector> Off = { Ro(0, 0), Ro(300, 60), Ro(348, -40), Ro(230, 10), Ro(210, 90), Ro(270, -90) };
	if (ChoiceId == TEXT("hook"))
	{
		Crowd(0.f, Off, nullptr, Stove, You);
		FMoPlayer* P = Put(You, 0.f, Ro(449, 174), -14.f, TEXT("pull_down"));
		if (!P) { return; }
		// the pipe has been taken off above the stove
		const FLinearColor Soot(0.006f, 0.006f, 0.007f);
		// at the bend: a short piece that points down into the room
		const FVector Out(-0.7, -0.12, -0.7), Mouth = Ro(478, 146, 138);
		const FRotator Down = FRotationMatrix::MakeFromZ(Out).Rotator();
		D.AddShape(D.Root, D.Cylinder, Mouth - Out * 17, Down, FVector(0.18f, 0.18f, 0.36f), FLinearColor(0.02f, 0.02f, 0.022f)); D.AddShape(D.Root, D.Cylinder, Mouth + Out * 1.2, Down, FVector(0.155f, 0.155f, 0.012f), FLinearColor(0.002f, 0.002f, 0.002f));
		if (Text.Contains(TEXT("black coat")))
		{
			S.Length = 11.f;
			USceneComponent* Sleeve = D.AddGroup(D.Root, Mouth, Down);
			D.AddShape(Sleeve, D.Cylinder, FVector(0, 0, 26), FRotator(4, 0, 0), FVector(0.11f, 0.11f, 0.62f), Soot); D.AddShape(Sleeve, D.Sphere, FVector(1, 0, 58), FRotator::ZeroRotator, FVector(0.13f, 0.13f, 0.1f), Soot); D.Box(Sleeve, FVector(0, 2, -26), FVector(15, 13, 56), Soot);
			MoSlide(S, Sleeve, 0.3f, 4.6f, Mouth - Out * 52, Mouth - Out * 6, Down, Down);
			Show(Sleeve, 5.f, false);
			Still(0.f, Ro(330, 40, 116), Ro(496, 158, 128), 46.f);
			// held up by its shoulders, stiff, with nobody in it
			MoPlace(*P, 5.f, MoFlat(Ro(420, 96)), -150.f); MoAct(M, *P, 5.01f, TEXT("coat_hang"), true, 0.f, 0.001f);
			D.HoldProp(P, FMoProp::SootCoat, 5.f);
			Crowd(5.f, { Ro(236, 74), Ro(344, -134), Ro(300, 116), Ro(440, -60), Ro(484, 26) }, nullptr, Ro(420, 96), You);
			Show(TEXT("smoke"), 5.f, false);
			Keep(5.f, Ro(80, -160, 142), Ro(390, 70, 118), 54.f);
			return;
		}
		S.Length = 10.f;
		USceneComponent* Fall = D.AddGroup(D.Root, Ro(505, 158, 150));
		for (int32 i = 0; i < 18; ++i) { D.AddShape(Fall, D.Sphere, FVector(7.f * (i % 4) - 11, 6.f * (i % 5) - 12, 9.f * i - 60), FRotator::ZeroRotator, FVector(0.03f + 0.012f * (i % 3)), i % 3 ? FLinearColor(1.f, 0.24f, 0.04f) * 5.f : Soot, i % 3 != 0, false); }
		MoSlide(S, Fall, 2.6f, 3.5f, Mouth + FVector(0, 0, 40), Mouth + FVector(-14, 0, -112), FRotator::ZeroRotator, FRotator(0, 30, 0));
		Later(Fall, 2.6f); Show(Fall, 4.6f, false);
		TWeakObjectPtr<UPointLightComponent> Roar = D.AddPointLight(D.Root, Ro(470, 150, 120), FLinearColor(1.f, 0.4f, 0.12f), 0.f, 900.f, true);
		S.Tick = [Roar](float T) { if (Roar.IsValid()) { Roar->SetIntensity(T > 2.6f && T < 5.4f ? 70.f * (0.8f + 0.2f * FMath::Sin(T * 23.f)) * FMath::Min(1.f, (5.4f - T) / 1.6f) : 0.f); } };
		MoCue(S, S.Length - 0.001f, [Roar]() { if (Roar.IsValid()) { Roar->SetIntensity(0.f); } });
		MoAct(M, *P, 2.8f, TEXT("flinch"), false, 0.08f);
		MoPlace(*P, 5.f, MoFlat(Ro(330, 30)), 200.f); MoAct(M, *P, 5.01f, TEXT("hold_arm"), false, 0.f);
		Crowd(5.f, { Ro(226, 84), Ro(400, -64), Ro(440, 36), Ro(322, 134), Ro(300, -134) }, nullptr, Ro(330, 30), You);
		Still(0.f, Ro(330, 40, 116), Ro(496, 158, 118), 46.f);
		Keep(5.f, Ro(110, -150, 138), Ro(330, 30, 124), 46.f);
		return;
	}
	if (ChoiceId == TEXT("roof"))
	{
		const FString L = Lead();
		const bool bNest = Text.Contains(TEXT("bundle"));
		S.Length = bNest ? 8.5f : 10.5f;
		TArray<FVector> In0 = Off;
		Crowd(0.f, In0, TEXT("stand_up_at"), Stove, L);
		FMoPlayer* P = Put(L, 0.f, Ro(512, 2028), 34.f, TEXT("kneel_work"));
		if (!P) { return; }
		P->Z = (float)O.Z + 289.f;
		D.AddSpotLight(D.Root, Ro(400, 1900, 400), FRotator(-12, 45, 0), FLinearColor(1.f, 0.93f, 0.8f), 40.f, 900.f, 30.f, true);
		const FVector Pipe = Ro(560, 2060, 380);
		if (bNest)
		{
			USceneComponent* Nest = D.AddGroup(D.Root, Pipe);
			for (int32 i = 0; i < 14; ++i) { const float A = 26.f * i; D.AddShape(Nest, D.Sphere, FVector(17.f * FMath::Cos(FMath::DegreesToRadians(A)), 17.f * FMath::Sin(FMath::DegreesToRadians(A)), 4.f * (i % 3)), FRotator(14 * (i % 3) - 14, A + 90, 0), FVector(0.3f, 0.09f, 0.08f), FLinearColor(0.24f, 0.24f, 0.25f)); }
			MoSlide(S, Nest, 3.f, 3.7f, Pipe, Ro(600, 2000, 300), FRotator::ZeroRotator, FRotator(0, 60, 90));
			MoSlide(S, Nest, 3.7f, 6.4f, Ro(600, 2000, 300), Ro(690, 1760, 300), FRotator(0, 60, 90), FRotator(0, 60, 1000));
			MoAct(M, *P, 4.4f, TEXT("ground_turn"), true, 0.8f);
			Keep(0.f, Ro(250, 1700, 412), Ro(570, 1980, 338), 48.f);
			return;
		}
		USceneComponent* Ice = D.AddShape(D.Root, D.Sphere, Pipe, FRotator::ZeroRotator, FVector(0.4f, 0.4f, 0.3f), FLinearColor(0.5f, 0.62f, 0.75f));
		MoSlide(S, Ice, 2.8f, 3.4f, Pipe, Ro(520, 1990, 292), FRotator::ZeroRotator, FRotator(60, 40, 0));
		Still(0.f, Ro(250, 1700, 412), Ro(570, 2010, 338), 48.f);
		// and it goes back where it came from
		Show(TEXT("smoke"), 6.6f, false);
		AWRDirector* Dir = &D; const FString Id = L; const float Floor = (float)O.Z;
		MoCue(S, 4.6f, [Dir, Id, Floor]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Id) : nullptr) { Q->Z = Floor; } });
		MoPlace(*P, 4.6f, MoFlat(Ro(250, -190)), 30.f);
		MoGo(*P, 6.2f, { MoFlat(Ro(470, -104)) }, 80.f);
		Crowd(4.6f, { Ro(352, 30), Ro(330, 118), Ro(404, -44), Ro(268, 62), Ro(300, -60) }, TEXT("ground_up"), Stove, L);
		Keep(4.6f, Ro(70, 190, 128), Ro(420, 30, 104), 58.f);
		return;
	}
	// water on it, and one blanket
	S.Length = 11.f;
	Crowd(0.f, Off, nullptr, Stove, You);
	Show(TEXT("smoke"), 4.6f, false);
	Put(You, 0.f, Ro(432, 146), 0.f, TEXT("set_can"));
	Still(0.f, Ro(330, 40, 104), Ro(486, 150, 78), 46.f);
	AWRDirector* Dir = &D; const FString St0 = Stage;
	const float T = 4.6f;
	MoCue(S, T, [Dir, St0]() { Dir->DouseLamps(St0, true); });
	MoFade(S, T - 0.9f, T, 0.f, 1.f); MoFade(S, T + 0.3f, T + 1.3f, 1.f, 0.f);
	TWeakObjectPtr<UPointLightComponent> Moon = D.AddPointLight(D.Root, Ro(330, -150, 210), FLinearColor(0.55f, 0.68f, 1.f), 0.f, 900.f, true);
	MoCue(S, T, [Moon]() { if (Moon.IsValid()) { Moon->SetIntensity(34.f); } });
	const int32 Many = FMath::Min(Party.Num() + 1, 6);
	TArray<FVector> Row; for (int32 i = 0; i < 6; ++i) { Row.Add(Ro(300 + 48 * (i % 2 ? -(i + 1) / 2 : i / 2), 190)); }
	Crowd(T, Row, TEXT("ground_sit"), Ro(300, -4000));
	const double Mid = 300. + (Many % 2 ? 0. : -24.), Wide = 48. * Many + 70.;
	USceneComponent* Cover = D.AddGroup(D.Root, Ro(Mid, 158, 0));
	D.AddShape(Cover, D.Sphere, FVector(0, 6, 30), FRotator::ZeroRotator, FVector(Wide / 100., 0.8f, 0.72f), FLinearColor(0.13f, 0.05f, 0.04f)); D.Box(Cover, FVector(0, -34, 9), FVector(Wide - 14, 40, 14), FLinearColor(0.13f, 0.05f, 0.04f));
	Later(Cover, T);
	if (Text.Contains(TEXT("frost on the pipe")))
	{
		TWeakObjectPtr<USceneComponent> Edge = Cover;
		S.Tick = [Edge](float X) { if (Edge.IsValid()) { Edge->SetRelativeScale3D(FVector(1.f, 1.f, 1.f + 0.022f * FMath::Sin(X * 41.f) * FMath::Sin(X * 5.f))); } };
		for (int32 i = 0; i < 40; ++i) { Later(D.AddShape(D.Root, D.Sphere, Ro(505 + 8.5 * FMath::Cos(i * 2.1f), 150 + 8.5 * FMath::Sin(i * 2.1f), 118 + 2.6 * i), FRotator(0, 30.f * i, 0), FVector(0.045f, 0.045f, 0.05f + 0.03f * (i % 3)), FLinearColor(0.7f, 0.78f, 0.88f)), T); }
	}
	Sound(T + 2.f, TEXT("click"), 0.5f); Sound(T + 3.6f, TEXT("click"), 0.4f); Sound(T + 5.f, TEXT("mo_scratch"), 0.6f);
	if (Text.Contains(TEXT("frost on the pipe")))
	{
		// the frost, and then how close they lie
		Still(T, Ro(400, 60, 146), Ro(512, 150, 156), 34.f);
		Keep(T + 3.f, Ro(Mid - 50, -30, 126), Ro(Mid, 190, 62), 56.f);
		return;
	}
	Keep(T, Ro(170, -190, 120), Ro(370, 160, 88), 56.f);
}

void FWRNight::Chair(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	USceneComponent* Prop = D.SeqNamed.FindRef(TEXT("chair")).Get();
	USceneComponent* Inner = D.SeqNamed.FindRef(TEXT("inner")).Get();
	USceneComponent* Front0 = D.SeqNamed.FindRef(TEXT("front")).Get();
	USceneComponent* Line = D.SeqNamed.FindRef(TEXT("line")).Get();
	if (!Prop || !Inner || !Front0 || !Line) { return; }
	const TArray<FVector> Back0 = { Ro(118, 30), Ro(320, 44), Ro(88, -50), Ro(384, -6), Ro(42, 66), Ro(436, 60) };
	const FVector Under = Ro(178, 190, 6);
	Crowd(0.f, Back0, nullptr, Ro(150, 230));
	FMoPlayer* P = D.BorrowPlayer(You);
	if (!P) { return; }
	const auto Set = [&](float T, const FVector& At0, float Yaw) { MoSlide(S, Prop, T, T + 0.01f, At0, At0, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0)); };
	const auto Man = [&](const FVector& At0, float Yaw) { return D.AddPlayer(bReal, TEXT("sleeper"), TEXT("sleeper"), TEXT("stranger_male"), At0, Yaw, FLinearColor(0.16f, 0.18f, 0.24f), 0.97f); };
	/** It is getting light behind the window. */
	const auto Dawn = [&](float T) { TWeakObjectPtr<UPointLightComponent> L = D.AddPointLight(D.Root, Ro(330, -205, 176), FLinearColor(0.7f, 0.82f, 1.f), 0.f, 1300.f, true); MoCue(S, T, [L]() { if (L.IsValid()) { L->SetIntensity(20.f); } }); };
	if (ChoiceId == TEXT("open"))
	{
		S.Length = 13.f;
		const float T = 6.6f;
		MoPlace(*P, 0.f, MoFlat(Ro(186, 118)), 92.f); MoAct(M, *P, 0.1f, TEXT("pick_up"), false, 0.4f);
		MoSlide(S, Prop, 1.3f, 2.6f, Under, Ro(290, 168, 0), FRotator(12, -90, 0), FRotator(0, -60, 0)); Sound(1.3f, TEXT("chair"), 0.7f);
		MoGo(*P, 2.2f, { MoFlat(Ro(236, 60)) }, 70.f); MoFace(*P, 3.2f, 118.f, 0.5f);
		MoSlide(S, Inner, 3.f, 4.4f, Ro(105, 233, 0), Ro(105, 233, 0), FRotator::ZeroRotator, FRotator(0, 104, 0)); Sound(3.f, TEXT("door"), 0.5f);
		Show(Line, 3.f, false); Show(TEXT("feet"), 3.f, false);
		D.AddPointLight(D.Root, Ro(120, 330, 170), FLinearColor(1.f, 0.62f, 0.3f), 12.f, 500.f, true);
		FMoPlayer* Old = Man(Ro(152, 330), -90.f);
		MoGo(*Old, 4.f, { MoFlat(Ro(152, 236)) }, 46.f);
		Still(0.f, Ro(300, -190, 146), Ro(170, 200, 92), 48.f);
		if (Text.Contains(TEXT("good jars")))
		{
			// he knows where everything is
			MoPlace(*Old, T, MoFlat(Ro(566, -22)), 0.f); MoAct(M, *Old, T + 0.01f, TEXT("pull_down"), false, 0.f, 0.7f);
			for (int32 i = 0; i < 8; ++i) { D.AddShape(D.Root, D.Cylinder, Ro(546 + 17 * (i % 3), -132 + 15 * (i / 3), 85), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.16f), i % 3 == 0 ? FLinearColor(0.3f, 0.05f, 0.03f) : i % 3 == 1 ? FLinearColor(0.32f, 0.2f, 0.04f) : FLinearColor(0.1f, 0.14f, 0.05f)); }
			Crowd(T, { Ro(468, -172), Ro(384, -124), Ro(430, 66), Ro(300, -94), Ro(400, 134), Ro(530, -212) }, nullptr, Ro(560, -60));
			Keep(T, Ro(170, 96, 144), Ro(540, -76, 126), 54.f);
			return;
		}
		// he sits down across from you, and stays there
		Set(T, Ro(170, 130, 0), -60.f);
		MoPlace(*Old, T, MoFlat(Ro(170, 130)), -60.f); MoAct(M, *Old, T + 0.01f, TEXT("hall_sit"), false, 0.f);
		Crowd(T, { Ro(322, -34), Ro(372, 58), Ro(392, 190), Ro(330, 128), Ro(440, -60), Ro(420, 20) }, TEXT("lie"), Ro(500, 150));
		MoPlace(*P, T, MoFlat(Ro(322, -34)), 118.f); MoAct(M, *P, T + 0.01f, TEXT("ground_sit"), false, 0.f);
		Keep(T, Ro(340, -170, 116), Ro(180, 116, 88), 40.f);
		return;
	}
	if (ChoiceId == TEXT("talk"))
	{
		// two people, back to back, with a door between them
		S.Length = 13.f;
		const float T = 7.f;
		MoAct(M, *P, 3.4f, TEXT("ground_turn"), true, 0.6f);
		Still(0.f, Ro(250, 20, 72), Ro(140, 216, 56), 52.f);
		Crowd(0.f, { Ro(0, 0), Ro(372, 58), Ro(392, 190), Ro(330, 128), Ro(440, -60), Ro(420, 20) }, TEXT("lie"), Ro(500, 150));
		MoPlace(*P, 0.f, MoFlat(Ro(124, 204)), -90.f); MoAct(M, *P, 0.f, TEXT("ground_sit"), false, 0.f);
		Dark(T); Dawn(T);
		Set(T, Ro(490, -140, 0), 0.f);
		Show(Line, T, false); Show(TEXT("feet"), T, false);
		MoSlide(S, Inner, T, T + 0.01f, Ro(105, 233, 0), Ro(105, 233, 0), FRotator(0, 104, 0), FRotator(0, 104, 0));
		FMoPlayer* Old = Man(Ro(560, -40), -90.f);
		Old->From = T;
		D.HoldProp(Old, FMoProp::Pot, T);
		MoPlace(*Old, T, MoFlat(Ro(556, -46)), -90.f); MoAct(M, *Old, T + 0.01f, TEXT("pot_stand"), false, 0.f); MoAct(M, *Old, T + 1.8f, TEXT("pot_pour"), false, 0.4f);
		Crowd(T, { Ro(490, -140), Ro(400, -146), Ro(470, 24), Ro(336, -112), Ro(410, 84), Ro(300, -170) }, nullptr, Ro(560, -100));
		MoPlace(*P, T, MoFlat(Ro(490, -140)), 0.f); MoAct(M, *P, T + 0.01f, TEXT("hall_sit"), false, 0.f);
		Keep(T, Ro(214, 80, 136), Ro(520, -112, 118), 60.f);
		return;
	}
	const bool bWent = Text.Contains(TEXT("pushed in"));
	S.Length = 13.f;
	Still(0.f, Ro(236, 90, 30), Ro(152, 232, 18), 46.f);
	const float T = bWent ? 4.6f : 5.4f;
	Dark(T); Dawn(T);
	if (!bWent)
	{
		Show(Line, 2.8f, false); Show(TEXT("feet"), 2.8f, false); Sound(2.8f, TEXT("click"), 0.5f);
		// everybody walks past it
		TArray<FString> All = Party; All.Insert(You, 0);
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const FVector From = Ro(330 + 84 * i, 84 - 12 * (i % 2));
			if (FMoPlayer* Q = D.BorrowPlayer(All[i])) { MoPlace(*Q, T, MoFlat(From), 200.f); MoGo(*Q, T + 0.3f + 0.25f * i, { MoFlat(Ro(120 + 60 * i, 30 - 20 * (i % 2))), MoFlat(Ro(40 + 30 * i, -80 - 36 * (i % 3))) }, 62.f + 3.f * i); }
		}
		Keep(T, Ro(420, -176, 138), Ro(176, 170, 92), 54.f);
		return;
	}
	// back at the table, pushed in; and the front door open
	Show(Line, T, false); Show(TEXT("feet"), T, false);
	MoSlide(S, Prop, T, T + 0.01f, Ro(506, -140, 0), Ro(506, -140, 0), FRotator::ZeroRotator, FRotator::ZeroRotator);
	MoSlide(S, Inner, T, T + 0.01f, Ro(105, 233, 0), Ro(105, 233, 0), FRotator(0, 60, 0), FRotator(0, 60, 0));
	MoSlide(S, Front0, T, T + 0.01f, Ro(-6, -160, 0), Ro(-6, -160, 0), FRotator(0, -98, 0), FRotator(0, -98, 0));
	Crowd(T, { Ro(260, -60), Ro(424, 74), Ro(196, -20), Ro(480, 46), Ro(330, -104), Ro(180, 60) }, nullptr, Ro(500, -140));
	Still(T, Ro(250, 130, 132), Ro(500, -140, 62), 48.f);
	TArray<FString> All = Party; All.Insert(You, 0);
	for (const FString& Who : All) { if (FMoPlayer* Q = D.BorrowPlayer(Who)) { MoFace(*Q, T + 2.4f, 200.f, 0.8f); } }
	Prints(T, { Ro(-40, -115), Ro(-420, -150), Ro(-1500, -420) }, 0.82f);
	TWeakObjectPtr<UPointLightComponent> Sky = D.AddPointLight(D.Root, Ro(-330, -240, 330), FLinearColor(0.7f, 0.82f, 1.f), 0.f, 1800.f, true);
	MoCue(S, T, [Sky]() { if (Sky.IsValid()) { Sky->SetIntensity(90.f); } });
	Keep(T + 3.8f, Ro(250, -96, 128), Ro(-160, -122, 66), 48.f);
}

// ------------------------------------------------------------------ in the car

/** Into their own seat, on a cut. The player has the first. */
FMoPlayer* FWRNight::Sit(const FString& Who, float T, const TCHAR* Act)
{
	const FVector At0 = Car.TransformPosition(D.CarSeat(Party.IndexOfByKey(Who) + 1));
	FMoPlayer* P = Put(Who, T, At0, D.Stages[Stage].CarYaw, Act);
	if (!P) { return nullptr; }
	AWRDirector* Dir = &D; const float High = (float)At0.Z - 56.f;
	if (T <= 0.f) { P->Z = High; }
	else { MoCue(S, T, [Dir, Who, High]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr) { Q->Z = High; } }); }
	return P;
}
/** Out of the car, on their feet. */
FMoPlayer* FWRNight::Stand(const FString& Who, float T, const FVector& Place, float Yaw, const TCHAR* Act)
{
	FMoPlayer* P = Put(Who, T, Place, Yaw, Act);
	if (!P) { return nullptr; }
	AWRDirector* Dir = &D; const float Floor = (float)O.Z;
	if (T <= 0.f) { P->Z = Floor; }
	else { MoCue(S, T, [Dir, Who, Floor]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr) { Q->Z = Floor; } }); }
	return P;
}
/** Their faces, through the windshield. */
void FWRNight::Glass(float T, bool bKeep, float FOV)
{
	const FVector Eye = W(Front + 62, 0, Seat.Z + 78), Look = W(Seat.X - 20, 0, Seat.Z + 58);
	if (bKeep) { Keep(T, Eye, Look, FOV); } else { Still(T, Eye, Look, FOV); }
}
/** Their faces from down on the dashboard: the roof over them, and white glass behind them. */
void FWRNight::Inside(float T, bool bKeep, float FOV)
{
	const FVector Eye = W(Seat.X + 98, 5, Seat.Z + D.SeatsDown + 46), Look = W(Seat.X - 30, 0, Seat.Z + 60);
	if (bKeep) { Keep(T, Eye, Look, FOV); } else { Still(T, Eye, Look, FOV); }
}
/** Snow against every window, and from outside a white hill where the car was. The two are never seen in one shot. */
void FWRNight::Snowed(bool bOpen)
{
	const FLinearColor Snow(0.55f, 0.64f, 0.76f);
	const double Roof = bTall ? 330. : 205., Long = Front - Back + 300., Mid = (Front + Back) * 0.5;
	const FRotator Yaw(0, D.Stages[Stage].CarYaw, 0);
	USceneComponent* In0 = D.AddGroup(D.Root, W(0, 0), Yaw);
	for (const double Y : { -1., 1. }) { D.Box(In0, FVector(Mid, Y * (bTall ? 158. : 122.), Roof * 0.5), FVector(Long, 26, Roof), Snow); }
	const double Ahead = FMath::Min(Front + 150., Seat.X + 175.); // it lies on the hood, right up against the glass
	D.Box(In0, FVector(Ahead, 0, Roof * 0.5), FVector(20, 340, Roof), Snow); D.Box(In0, FVector(Back - 60, 0, Roof * 0.5), FVector(60, 340, Roof), Snow);
	if (!bOpen) { D.Box(In0, FVector(Mid, 0, Roof + 12), FVector(Long, 340, 24), Snow); }
	D.AddPointLight(In0, FVector(Ahead - 34, 0, Roof - 24), FLinearColor(0.45f, 0.62f, 1.f), 5.f, 500.f, false);
	D.AddPointLight(In0, FVector(Seat.X - 30, 0, Seat.Z + 66), FLinearColor(0.7f, 0.78f, 1.f), 2.6f, 360.f, false);
	D.SeqNamed.Add(TEXT("in"), In0);
	USceneComponent* Out = D.AddGroup(D.Root, W(0, 0), Yaw);
	D.AddShape(Out, D.Sphere, FVector(Mid, 0, -10), FRotator::ZeroRotator, FVector(Long / 72., bTall ? 5.6f : 4.8f, Roof / 40.), FLinearColor(0.72f, 0.78f, 0.86f));
	D.AddShape(Out, D.Sphere, FVector(Mid - 260, 130, -10), FRotator(0, 30, 0), FVector(6.f, 4.f, 2.f), FLinearColor(0.72f, 0.78f, 0.86f));
	Out->SetVisibility(false, true);
	D.SeqNamed.Add(TEXT("out"), Out);
}
USceneComponent* FWRNight::Keys(USceneComponent* On, const FVector& Where)
{
	USceneComponent* G = D.AddGroup(On, Where);
	const FLinearColor Bright(0.5f, 0.45f, 0.3f), Steel(0.5f, 0.52f, 0.55f);
	for (int32 i = 0; i < 8; ++i) { const float A = 45.f * i; D.Box(G, FVector(2.2f * FMath::Cos(FMath::DegreesToRadians(A)), 2.2f * FMath::Sin(FMath::DegreesToRadians(A)), 0.4f), FVector(1.8f, 0.4f, 0.4f), Steel, FRotator(0, A + 90, 0)); }
	for (int32 i = 0; i < 3; ++i) { const FRotator R(0, 35.f * i - 30, 0); D.Box(G, R.RotateVector(FVector(5.5f, 0, 0.3f + 0.3f * i)), FVector(6.5f, i == 1 ? 3.4f : 1.4f, 0.5f), i == 1 ? FLinearColor(0.02f, 0.02f, 0.022f) : Bright, R); }
	return G;
}

void FWRNight::InCar(const FString& Id)
{
	Measure();
	S.During.bSeated = S.After.bSeated = true;
	S.Length = 12.f;
	TArray<FString> All = Party; All.Insert(TEXT("player"), 0);
	if (Id == TEXT("n_buried"))
	{
		S.Name = TEXT("no doors");
		Snowed(false);
		for (int32 i = 0; i < All.Num(); ++i) { Sit(All[i], 0.f, i ? TEXT("sit_stare") : TEXT("hall_sit")); if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 5.2f + 0.5f * i, i % 2 ? TEXT("hall_turn") : TEXT("hall_back"), true, 0.5f, 1.f, CarY(i) > 0.); } }
		// white on every side
		Still(0.f, bTall ? W(Seat.X - 4, Seat.Y * 0.5, Seat.Z + 74) : W(Seat.X - 46, 0, Seat.Z + 64), W(Front + 120, 0, Seat.Z + 52), 70.f);
		Inside(4.4f, false);
		Sound(1.6f, TEXT("mo_pat"), 0.5f); Sound(2.4f, TEXT("mo_pat"), 0.7f);
		Inside(8.4f, true, 72.f);
		return;
	}
	// a hand along the column, and nothing there
	S.Name = TEXT("where are the keys");
	for (int32 i = 0; i < All.Num(); ++i) { Sit(All[i], 0.f, i ? TEXT("kid_sleep") : TEXT("seat_feel")); if (i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 5.6f + 0.6f * i, i % 2 ? TEXT("hall_turn") : TEXT("hall_sit"), i % 2 == 1, 0.8f, 1.f, CarY(i) > 0.); } } }
	D.AddPointLight(D.Root, W(Seat.X + 30, 0, Seat.Z + 70), MoWarm, 4.f, 420.f, false);
	Glass(0.f, false, 44.f);
	Still(4.4f, W(Seat.X + 250, Seat.Y < 0. ? -250 : 250, Seat.Z + 66), W(Seat.X + 10, Seat.Y * 0.6, Seat.Z + 50), 40.f);
	Glass(8.f, true);
}

void FWRNight::Buried(const FString& ChoiceId, const FString& Text)
{
	Measure();
	const FString You = TEXT("player");
	TArray<FString> All = Party; All.Insert(You, 0);
	const double Roof = bTall ? 330. : 205.;
	const FLinearColor Snow(0.62f, 0.7f, 0.8f);
	for (int32 i = 0; i < All.Num(); ++i) { Sit(All[i], 0.f, i ? TEXT("sit_stare") : TEXT("hall_sit")); }
	/** From outside, on the cut. */
	const auto Hill = [&](float T) { Show(TEXT("in"), T, false); Show(TEXT("out"), T, true); };
	/** How high the hill of Snowed() is over a place in the car. */
	const double Mid = (Front + Back) * 0.5;
	const auto Surf = [&](double X, double Y) { const double A = (X - Mid) * 72. / ((Front - Back + 300.) * 50.), B = Y / (bTall ? 280. : 240.); return -10. + Roof * 1.25 * FMath::Sqrt((float)FMath::Max(0.05, 1. - A * A - B * B)); };
	const double PipeX = Seat.X + 34, PipeY = Seat.Y + (Seat.Y < 0. ? -22. : 22.), Aside = Seat.Y < 0. ? -1. : 1.;
	const FVector Far = bTall ? W(Seat.X + 90, -590, Roof + 80) : W(Front + 430, -330, Roof + 70), Top = W(Seat.X, 0, Surf(Seat.X, 0) + 6);
	const FRotator Along(0, D.Stages[Stage].CarYaw, 0);
	/** From between the two in front to the window on the driver's side. */
	const FVector DigEye = bTall ? W(Seat.X + 90, Seat.Y * 0.05, Seat.Z + 66) : W(Seat.X + 66, -Seat.Y * 0.55, Seat.Z + 44), DigLook = W(Seat.X - 6, Seat.Y * 1.5, Seat.Z + 60);
	/** From the back seat, between the two in front, to the windshield. */
	const FVector BackEye = bTall ? W(Seat.X - 4, Seat.Y * 0.5, Seat.Z + 72) : W(Seat.X - 52, 0, Seat.Z + 40), BackLook = W(Seat.X + 130, 0, Seat.Z + 66);
	D.AddPointLight(D.Root, W(Front + 200, -500, 520), FLinearColor(0.55f, 0.68f, 1.f), 40.f, 1800.f, true);
	if (ChoiceId == TEXT("window"))
	{
		Sit(You, 0.f, TEXT("seat_dig"));
		const bool bOut = Text.Contains(TEXT("arm goes through"));
		USceneComponent* Heap = D.AddGroup(D.Root, W(Seat.X + 6, Seat.Y < 0. ? -84 : 84, Seat.Z), Along);
		D.AddShape(Heap, D.Sphere, FVector(0, 0, 0), FRotator::ZeroRotator, FVector(1.1f, 0.5f, 1.f), Snow); D.AddShape(Heap, D.Sphere, FVector(-20, 0, 40), FRotator::ZeroRotator, FVector(0.7f, 0.36f, 0.7f), Snow);
		// what has come in through the window so far lies over the lap and the seat
		USceneComponent* In1 = D.AddGroup(D.Root, W(Seat.X + 4, Seat.Y * 1.2, Seat.Z - 70), Along);
		D.AddShape(In1, D.Sphere, FVector(6, Seat.Y * 0.9, 8), FRotator::ZeroRotator, FVector(1.f, 1.f, 0.9f), Snow); D.AddShape(In1, D.Sphere, FVector(6, 0, -6), FRotator::ZeroRotator, FVector(0.8f, 1.5f, 0.56f), Snow);
		Still(0.f, DigEye, DigLook, 70.f);
		S.Length = 11.f;
		if (bOut)
		{
			// a hand, and then the rest of somebody
			const float T = 5.f;
			MoSlide(S, In1, 0.6f, 4.8f, W(Seat.X + 4, Seat.Y * 1.2, Seat.Z - 70), W(Seat.X + 4, Seat.Y * 0.8, Seat.Z - 24), Along, Along);
			// the snow over the window gets lighter
			TWeakObjectPtr<UPointLightComponent> Pale = D.AddPointLight(D.Root, W(Seat.X + 6, Seat.Y * 2.1, Seat.Z + 84), FLinearColor(0.75f, 0.86f, 1.f), 0.f, 300.f, false);
			Hill(T);
			const FVector Hole = W(Seat.X + 10, Seat.Y, 0);
			const float Under = (float)O.Z + (float)Surf(Seat.X + 10, Seat.Y);
			FMoPlayer* P = Put(You, T, Hole, D.Stages[Stage].CarYaw - 40.f, TEXT("hands_up"));
			AWRDirector* Dir = &D;
			for (int32 i = 1; i < All.Num(); ++i) { if (FMoPlayer* Q = D.BorrowPlayer(All[i])) { Q->Until = T; } }
			const auto Rise = [Dir, T, Under, Pale](float X)
			{
				if (Pale.IsValid()) { Pale->SetIntensity(X < T ? 9.f * MoEase((X - 2.4f) / 2.4f) : 0.f); }
				if (X < T) { return; }
				if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("player")) : nullptr) { Q->Z = Under - 232.f + 60.f * MoEase((X - T - 0.7f) / 0.5f) + 36.f * MoEase((X - T - 2.4f) / 1.6f); }
			};
			if (P) { S.Tick = Rise; const float End = S.Length; MoCue(S, End - 0.001f, [Rise, End]() { Rise(End); }); } // also when it is skipped
			Keep(T, Far, Top, 44.f);
			return;
		}
		// it does not stop
		MoSlide(S, In1, 2.4f, 4.6f, W(Seat.X + 4, Seat.Y * 1.2, Seat.Z - 70), W(Seat.X - 8, 0, Seat.Z - 6), Along, Along);
		if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 2.6f, TEXT("hall_back"), true, 0.3f, 1.6f, Seat.Y > 0.); }
		Inside(5.f, true);
		return;
	}
	if (ChoiceId == TEXT("pole"))
	{
		S.Length = 11.5f;
		// from in front of the mouth, at a slant, out at the top of the window
		USceneComponent* Pipe = D.AddGroup(D.Root, W(Seat.X + 27, Seat.Y - 3. * Aside, Seat.Z + 66), Along);
		D.AddShape(Pipe, D.Cylinder, FVector(0, Aside * 52, 36), FRotationMatrix::MakeFromZ(FVector(0, Aside * 0.82, 0.57)).Rotator(), FVector(0.05f, 0.05f, 1.27f), FLinearColor(0.3f, 0.31f, 0.33f));
		Sit(You, 0.f, TEXT("seat_breathe"));
		Still(0.f, DigEye, DigLook, 70.f);
		// the only thing that sticks out
		Hill(4.2f); Show(TEXT("out"), 7.f, false); Show(TEXT("in"), 7.f, true);
		D.AddShape(D.Root, D.Cylinder, W(PipeX, PipeY, Surf(PipeX, PipeY) + 20), FRotator::ZeroRotator, FVector(0.05f, 0.05f, 1.2f), FLinearColor(0.3f, 0.31f, 0.33f));
		Still(4.2f, Far, Top, 42.f);
		// and then the next one has changed places with you
		if (Party.Num())
		{
			const FVector Mine = W(D.CarSeat(0).X, D.CarSeat(0).Y), Theirs = W(D.CarSeat(1).X, D.CarSeat(1).Y);
			if (FMoPlayer* P = Sit(Party[0], 7.f, TEXT("seat_breathe"))) { P->Keys.Last().Rate = 0.9f; MoPlace(*P, 7.f, MoFlat(Mine), D.Stages[Stage].CarYaw); MoAct(M, *P, 7.001f, TEXT("seat_breathe"), true, 0.f); }
			if (FMoPlayer* P = Sit(You, 7.f, nullptr)) { MoPlace(*P, 7.f, MoFlat(Theirs), D.Stages[Stage].CarYaw); MoAct(M, *P, 7.001f, TEXT("kid_sleep"), false, 0.f); }
			for (int32 i = 1; i < Party.Num(); ++i) { if (FMoPlayer* P = D.BorrowPlayer(Party[i])) { MoAct(M, *P, 7.f, TEXT("hall_back"), true, 0.f, 1.f, CarY(i + 1) > 0.); } }
		}
		Inside(7.f, true);
		return;
	}
	// nobody talks
	const bool bKick = Text.Contains(TEXT("both boots"));
	for (int32 i = 0; i < All.Num(); ++i) { Sit(All[i], 0.f, TEXT("kid_sleep")); }
	Inside(0.f, false, 72.f);
	if (!bKick)
	{
		// a clean square of morning over the windshield, seen from in here, and nobody there who could have made it
		S.Length = 11.5f;
		const float T = 5.f;
		Dark(T);
		const double Ahead = FMath::Min(Front + 150., Seat.X + 175.) - 12.;
		USceneComponent* Square = D.AddGroup(D.Root, W(Ahead, 0, Seat.Z + 84), Along);
		D.Box(Square, FVector(0, 0, 0), FVector(3, 74, 56), FLinearColor(0.9f, 0.78f, 0.62f) * 2.2f, FRotator::ZeroRotator, true);
		for (const float Side : { -1.f, 1.f }) { D.Box(Square, FVector(-3, Side * 40, 0), FVector(8, 6, 68), Snow * 0.55f); D.Box(Square, FVector(-3, 0, Side * 31), FVector(8, 86, 6), Snow * 0.55f); } // how deep it is cut
		Later(Square, T);
		TWeakObjectPtr<UPointLightComponent> Sun = D.AddPointLight(D.Root, W(Ahead - 30, 0, Seat.Z + 80), FLinearColor(1.f, 0.86f, 0.7f), 0.f, 420.f, true);
		MoCue(S, T, [Sun]() { if (Sun.IsValid()) { Sun->SetIntensity(16.f); } });
		for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 6.6f + 0.5f * i, TEXT("hall_sit"), false, 1.f); } }
		Keep(T, BackEye, BackLook, 66.f);
		return;
	}
	// both boots against the glass
	S.Length = 11.f;
	Sit(You, 3.6f, TEXT("seat_kick"));
	if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 5.6f, TEXT("seat_kick"), true, 0.1f); }
	const FVector KickEye = bTall ? W(Seat.X + 24, Seat.Y * -0.1, Seat.Z + 80) : W(Seat.X - 34, -Seat.Y * 0.3, Seat.Z + 78), KickLook = W(Seat.X + 80, Seat.Y * 1.1, Seat.Z + 32);
	Still(3.6f, KickEye, KickLook, 72.f);
	Sound(4.26f, TEXT("mo_pat"), 0.9f); Sound(5.2f, TEXT("mo_pat"), 1.f); Sound(6.26f, TEXT("crash"), 0.6f);
	// it cracks from where the heels hit, more with every kick
	const FVector Hit = W(Seat.X + 80, Seat.Y, Seat.Z + 46);
	for (int32 k = 0; k < 2; ++k)
	{
		USceneComponent* Star = D.AddGroup(D.Root, Hit, Along);
		for (int32 i = 0; i < 9; ++i)
		{
			const float A = 40.f * i + 14.f * k + 9.f * (i % 2), Long = (k ? 40.f : 20.f) + 6.f * (i % 3);
			D.Box(Star, FVector(0, 0.5f * Long * FMath::Cos(FMath::DegreesToRadians(A)), 0.5f * Long * FMath::Sin(FMath::DegreesToRadians(A))), FVector(0.4f, Long, 0.5f), FLinearColor(0.8f, 0.88f, 0.95f), FRotator(0, 0, -A));
		}
		Later(Star, k ? 5.24f : 4.28f); Show(Star, 6.26f, false);
	}
	for (int32 i = 0; i < 16; ++i)
	{
		USceneComponent* Bit = D.Box(D.Root, W(Seat.X + 90, 0, Seat.Z + 60), FVector(9 + 3 * (i % 3), 6, 0.5f), FLinearColor(0.5f, 0.62f, 0.7f), FRotator(30 * (i % 3), 47.f * i, 0));
		const FVector A = W(Seat.X + 88 - 2 * (i % 5), Seat.Y + 9 * (i % 6) - 24, Seat.Z + 40 + 7 * (i % 5)), B = W(Seat.X + 44 + 7 * (i % 7), Seat.Y * 0.6 + 14 * (i % 8) - 50, Seat.Z + 12 + 2 * (i % 4));
		MoSlide(S, Bit, 6.26f, 6.8f, A, B, FRotator(60, 47.f * i, 0), FRotator(4, 80.f * i, 0));
		Later(Bit, 6.26f);
	}
	// and the snow that lay on it comes in over the dashboard
	USceneComponent* Burst = D.AddGroup(D.Root, W(Seat.X + 140, Seat.Y, Seat.Z + 40), Along);
	D.AddShape(Burst, D.Sphere, FVector(0, 0, 0), FRotator::ZeroRotator, FVector(1.f, 1.3f, 0.66f), Snow); D.AddShape(Burst, D.Sphere, FVector(-34, -Seat.Y * 0.5, -14), FRotator::ZeroRotator, FVector(0.8f, 0.9f, 0.4f), Snow); D.AddShape(Burst, D.Sphere, FVector(-30, Seat.Y * 0.3, -18), FRotator::ZeroRotator, FVector(0.7f, 0.6f, 0.36f), Snow);
	MoSlide(S, Burst, 6.26f, 7.1f, W(Seat.X + 146, Seat.Y, Seat.Z + 60), W(Seat.X + 86, Seat.Y * 0.8, Seat.Z + 12), Along, Along);
	Later(Burst, 6.26f);
	TWeakObjectPtr<UPointLightComponent> Sky = D.AddPointLight(D.Root, W(Seat.X + 110, Seat.Y * 0.4, Seat.Z + 92), FLinearColor(0.7f, 0.82f, 1.f), 0.f, 320.f, false);
	MoCue(S, 6.3f, [Sky]() { if (Sky.IsValid()) { Sky->SetIntensity(7.f); } });
	for (int32 i = 1; i < All.Num(); ++i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 6.7f + 0.3f * i, TEXT("hall_back"), true, 0.4f, 1.f, CarY(i) < 0.); } }
	Keep(7.8f, W(Seat.X + 70, -Seat.Y * 1.3, Seat.Z + 62), W(Seat.X + 14, Seat.Y * 0.7, Seat.Z + 38), 84.f);
}

void FWRNight::Lost(const FString& ChoiceId, const FString& Text)
{
	Measure();
	const FString You = TEXT("player"), L = Lead();
	// They stand in front of the hood. A plow has its blade there: they stand beside it, on the side of the road
	const float Yaw = D.Stages[Stage].CarYaw - (bTall ? 90.f : 0.f);
	double Hood = Seat.Z + 16.;
	if (bTall) { const FWRJ& V = D.WreckArt[TEXT("vehicles")][D.RealCarId]; Hood = V.Has(TEXT("bonnet")) ? V[TEXT("bonnet")][2].N() : Seat.Z + 7.; }
	const FTransform Edge(FRotator(0, Yaw, 0), bTall ? W(560, -100) : W(Front, 0));
	const auto H = [&](double A, double B, double Z = 0.) { return Edge.TransformPosition(FVector(A, B, Z)); };
	/** Where somebody stands. Beside a plow, "to the side" is along the truck: not into the blade, and not into the cab. */
	const auto Spot = [&](double A, double B) { return bTall ? H(FMath::Max(A, 52.), FMath::Min(B, 38.)) : H(A, B); };
	S.During.bSeated = S.After.bSeated = false;
	S.During.bOut = S.After.bOut = true; MoGetOut(S.During); MoGetOut(S.After);
	D.AddPointLight(D.Root, H(160, -220, 260), FLinearColor(0.6f, 0.72f, 1.f), 20.f, 1100.f, true);
	D.AddPointLight(D.Root, W(Seat.X + 30, 0, Seat.Z + 70), MoWarm, 5.f, 500.f, false);
	const FVector Glove = H(-52, -34, Hood);
	/** The keys in somebody's hand, from close by. */
	const auto Hand = [&](float T, const FVector& Place, float Y) { const FRotator R(0, Y, 0); const FVector K = FVector(Place.X, Place.Y, O.Z + 104.) + R.RotateVector(FVector(46, 6, 0)); Keep(T, K + R.RotateVector(FVector(74, 58, 44)), K - R.RotateVector(FVector(8, 0, -6)), 44.f); };
	/** The same hand from below, and the face that goes with it. */
	const auto Both = [&](float T, const FVector& Place, float Y, float Aside, float High, float FOV) { const FRotator R(0, Y, 0); const FVector P0(Place.X, Place.Y, O.Z); Keep(T, P0 + R.RotateVector(FVector(Aside > 0.f ? 92 : 150, Aside, High)), P0 + R.RotateVector(FVector(6, 0, 138)), FOV); };
	/** Everybody else, on the far side of the hood. */
	const auto Others = [&](float T, const FVector& Look)
	{
		int32 n = 0;
		for (const FString& Who : Party) { if (Who == L) { continue; } const FVector P0 = bTall ? H(56 + 14 * (n % 2), -182 - 84 * n) : H(-40 - 96 * (n / 2), n % 2 ? -150 - 30 * (n / 2) : 150 + 30 * (n / 2)); Stand(Who, T, P0, MoYaw(MoFlat(P0), MoFlat(Look))); ++n; }
	};
	if (ChoiceId == TEXT("ask"))
	{
		S.Length = 11.f;
		const FVector Mine = H(190, -20);
		Stand(You, 0.f, Mine, Yaw);
		Others(0.f, Mine);
		FMoPlayer* P = Stand(L, 0.f, bTall ? H(60, -78) : H(20, 126), Yaw - 60.f);
		if (!P) { return; }
		// your back to all of them
		Still(0.f, H(420, -110, 146), H(60, 10, 122), 46.f);
		if (Text.Contains(TEXT("folded glove")))
		{
			MoGo(*P, 2.4f, { MoFlat(Spot(44, 40)) }, 60.f);
			USceneComponent* G = D.AddGroup(D.Root, Glove, FRotator(0, Yaw + 25.f, 0));
			D.Box(G, FVector(0, 0, 1.6f), FVector(19, 11, 3), FLinearColor(0.05f, 0.025f, 0.015f)); D.Box(G, FVector(3, 2, 4), FVector(12, 9, 2), FLinearColor(0.06f, 0.03f, 0.018f));
			Keys(G, FVector(0, 0, 5.4f));
			Later(G, 5.2f);
			MoFace(*D.BorrowPlayer(You), 5.2f, Yaw + 180.f, 0.6f);
			MoPlace(*P, 5.2f, MoFlat(Spot(10, 150)), Yaw - 90.f);
			Still(5.2f, H(40, -112, Hood + 62), Glove, 40.f);
			Stand(You, 7.6f, H(76, -66), Yaw + 160.f, TEXT("look_down"));
			Keep(7.6f, H(330, -240, 146), H(-10, 20, 112), 46.f);
			return;
		}
		// a hand opens, and there they are
		const FVector Theirs = Spot(96, 30);
		MoFace(*D.BorrowPlayer(You), 4.6f, Yaw + 170.f, 0.7f);
		MoPlace(*P, 4.6f, MoFlat(Theirs), MoYaw(MoFlat(Theirs), MoFlat(Mine))); MoAct(M, *P, 4.8f, TEXT("hall_give"), true, 0.8f);
		USceneComponent* G = Keys(P->Fig.Get(), FVector(46, 6, 104));
		G->SetRelativeScale3D(FVector(0.001)); TWeakObjectPtr<USceneComponent> K = G; MoCue(S, 5.4f, [K]() { if (K.IsValid()) { K->SetRelativeScale3D(FVector(1.0)); } });
		Still(4.6f, H(300, 190, 142), H(130, 10, 118), 44.f);
		Both(7.8f, Theirs, MoYaw(MoFlat(Theirs), MoFlat(Mine)), 118.f, 98.f, 60.f);
		return;
	}
	if (ChoiceId == TEXT("search"))
	{
		// their coats, inside out, on the hood
		S.Length = 11.f;
		const bool bOwn = Text.Contains(TEXT("own coat"));
		const FLinearColor Cloth[5] = { FLinearColor(0.1f, 0.12f, 0.07f), FLinearColor(0.2f, 0.05f, 0.03f), FLinearColor(0.05f, 0.07f, 0.12f), FLinearColor(0.16f, 0.13f, 0.08f), FLinearColor(0.09f, 0.06f, 0.1f) };
		for (int32 i = 0; i < FMath::Min(Party.Num(), 5); ++i) { D.Box(D.Root, H(-74 + 24 * (i % 2), -56 + 32 * i, Hood + 3 + 3 * (i % 2)), FVector(66, 48, 7), Cloth[i], FRotator(4 * (i % 3) - 4, Yaw + 24 * i - 40, 0)); D.Box(D.Root, H(-34, -60 + 32 * i, Hood - 8), FVector(24, 13, 6), Cloth[i], FRotator(-50, Yaw + 9 * i, 0)); }
		const FVector Mine = bTall ? H(66, -94) : H(70, -40), Theirs = Spot(60, 90);
		FMoPlayer* Me = Stand(You, 0.f, Mine, Yaw + 180.f, TEXT("lay_place"));
		FMoPlayer* P = Stand(L, 0.f, Theirs, MoYaw(MoFlat(Theirs), MoFlat(Mine)));
		Others(0.f, Mine);
		if (!Me || !P) { return; }
		Still(0.f, H(300, -210, 148), H(-40, 20, 104), 48.f);
		FMoPlayer* Has = bOwn ? Me : P;
		MoFace(*Me, 4.6f, MoYaw(MoFlat(Mine), MoFlat(bOwn ? H(400, 60) : Theirs)), 0.6f);
		MoAct(M, *Has, 5.f, TEXT("hall_give"), true, 0.8f);
		if (!bOwn) { MoAct(M, *Me, 5.f, TEXT("stand_dead"), true, 0.6f); }
		USceneComponent* G = Keys(Has->Fig.Get(), FVector(46, 6, 104));
		G->SetRelativeScale3D(FVector(0.001)); TWeakObjectPtr<USceneComponent> K = G; MoCue(S, 5.6f, [K]() { if (K.IsValid()) { K->SetRelativeScale3D(FVector(1.0)); } });
		Still(4.8f, H(330, bOwn ? 40 : 200, 144), H(40, bTall ? -26 : 20, 116), 46.f);
		// your own, with all of them behind you; or one hand, close
		if (bOwn) { Both(7.8f, Mine, MoYaw(MoFlat(Mine), MoFlat(H(400, 60))), -70.f, 150.f, 66.f); }
		else { Hand(7.8f, Theirs, MoYaw(MoFlat(Theirs), MoFlat(Mine))); }
		return;
	}
	// red to red; and in the morning, the coffee
	S.Length = 11.f;
	S.During.bOut = false; S.During.bSeated = true;
	for (const FString& Who : Party) { if (Who != L) { Sit(Who, 0.f, TEXT("hall_turn")); } }
	const FVector Wheel = W(Seat.X + 40, Seat.Y, Seat.Z + 24);
	FMoPlayer* P = D.BorrowPlayer(L);
	if (!P) { return; }
	const FVector At0 = Car.TransformPosition(D.CarSeat(0));
	Sit(L, 0.f, TEXT("seat_feel")); MoPlace(*P, 0.f, MoFlat(At0), D.Stages[Stage].CarYaw); MoAct(M, *P, 0.f, TEXT("seat_feel"), false, 0.f); P->Z = (float)At0.Z - 56.f;
	if (L != You) { if (FMoPlayer* Me = Stand(You, 0.f, W(Seat.X + 30, Seat.Y < 0. ? -146 : 146), D.Stages[Stage].CarYaw + (Seat.Y < 0. ? 90.f : -90.f), TEXT("look_in"))) { (void)Me; } }
	TWeakObjectPtr<UPointLightComponent> Spark = D.AddPointLight(D.Root, Wheel, FLinearColor(0.6f, 0.75f, 1.f), 0.f, 500.f, true);
	S.Tick = [Spark](float T) { if (Spark.IsValid()) { float A = 0.f; for (const float K : { 2.f, 2.5f, 3.4f }) { if (T > K && T < K + 0.12f) { A = 40.f; } } Spark->SetIntensity(A); } };
	Sound(2.f, TEXT("click"), 0.7f); Sound(2.5f, TEXT("click"), 0.8f); Sound(3.4f, TEXT("click"), 0.9f); Sound(3.7f, TEXT("engines"), 0.35f);
	Glass(0.f, false, 40.f);
	const float T = 5.f;
	Dark(T); Morning(T, H(0, 0));
	Others(T, Glove);
	Stand(L, T, Spot(44, 158), Yaw + 230.f, TEXT("look_down"));
	if (L != You) { Stand(You, T, H(64, -120), Yaw + 140.f, TEXT("look_down")); }
	USceneComponent* Pot = D.AddGroup(D.Root, Glove, FRotator(0, Yaw + 160.f, 0));
	if (!D.DinerModel(Pot, TEXT("Coffee"), FVector::ZeroVector)) { D.AddShape(Pot, D.Cylinder, FVector(0, 0, 10), FRotator::ZeroRotator, FVector(0.16f, 0.16f, 0.2f), FLinearColor(0.1f, 0.12f, 0.2f)); D.Box(Pot, FVector(-11, 0, 11), FVector(6, 2.4f, 13), FLinearColor(0.03f, 0.03f, 0.03f)); D.AddShape(Pot, D.Cone, FVector(11, 0, 13), FRotator(-60, 0, 0), FVector(0.05f, 0.05f, 0.1f), FLinearColor(0.1f, 0.12f, 0.2f)); }
	Keys(Pot, FVector(-3, -7, 20.6f))->SetRelativeRotation(FRotator(-24, -100, 0)); // over the rim, half in the coffee
	for (int32 i = 0; i < 3; ++i) { D.AddShape(Pot, D.Cylinder, FVector(-6 + 15 * i, 22, 5), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.1f), FLinearColor(0.35f, 0.34f, 0.3f)); }
	Later(Pot, T);
	Keep(T, H(58, 34, Hood + 72), Glove + FVector(0, 0, 13), 44.f);
}

#include "WRNightsMore.inl"
