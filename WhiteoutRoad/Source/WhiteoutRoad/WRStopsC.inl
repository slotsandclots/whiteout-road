// More of the stops of events_more.json: s_hunter, s_ham, s_keys, s_pins. Included by WRStops.inl, whose FWRStop has the places, the light and the onlookers. docs/moments.md, "The stops".
// The hunter and the woman at the radio are at home: both are acted in the room with the stove (the stage back_room), each with other things in it.

namespace
{
	const FLinearColor ScBrass(0.4f, 0.27f, 0.07f), ScBear(0.05f, 0.028f, 0.014f), ScLog(0.15f, 0.085f, 0.04f), ScMeat(0.2f, 0.035f, 0.022f), ScAmber(1.f, 0.5f, 0.13f), ScIron(0.03f, 0.031f, 0.034f), ScCold(0.55f, 0.68f, 1.f);
}

struct FWRStopC : FWRStop
{
	using FWRStop::FWRStop;
	/** Which of them have scenes of their own. */
	static bool Has(const FString& Id)
	{
		for (const TCHAR* X : { TEXT("s_hunter"), TEXT("s_ham"), TEXT("s_keys"), TEXT("s_pins") }) { if (Id == X) { return true; } }
		return false;
	}
	void Intro(const FString& Id);
	void Outcome(const FString& Id, const FString& ChoiceId, const FString& Text);

	bool Indoors();
	void HouseDoor(bool bOpen);
	void Lamps(float T, bool bOut) { MoCue(S, T, [Dir = &D, bOut]() { Dir->DouseLamps(TEXT("back_room"), bOut); }); }
	/** Out of sight, in front of the house: whoever is not in the room yet, or not any more. */
	void Outside(float T, const TArray<FString>& But = {})
	{
		TArray<FString> All = Party; All.Insert(You, 0);
		int32 n = 0;
		for (const FString& Who : All) { if (!But.Contains(Who)) { if (FMoPlayer* P = Put(Who, T, Ro(-330 - 70 * (n % 2), 90 + 62 * n), 200.f)) { MoStop(*P, T); } ++n; } }
	}
	USceneComponent* Gun(const FVector& Where, float Yaw);
	void Log(USceneComponent* On, const FVector& Where, float Yaw) { D.AddShape(On, D.Cylinder, Where, FRotator(90, Yaw, 0), FVector(0.12f, 0.12f, 0.44f), ScLog); D.AddShape(On, D.Cylinder, Where, FRotator(90, Yaw, 0), FVector(0.1f, 0.1f, 0.445f), ScLog * 2.6f); }
	USceneComponent* Meat(USceneComponent* On, const FVector& Where);
	void HunterSet();
	void Hunter(const FString& ChoiceId, const FString& Text);
	void Books(const FVector& Where, int32 Many, int32 Seed, float Yaw = 0.f);
	USceneComponent* Radio(USceneComponent* On, const FVector& Where, float Wide, float High, int32 i, USceneComponent* Lit);
	void HamSet();
	void Ham(const FString& ChoiceId, const FString& Text);
	USceneComponent* Parked(const TCHAR* Id, double Near, double Right, float Yaw);
	void KeysSet();
	void KeyBoard(const FString& ChoiceId, const FString& Text);
	USceneComponent* Scrap(USceneComponent* On, const FVector& Where, float Roll, float Wide, float High, int32 Lines);
	void PinsSet();
	void Pins(const FString& ChoiceId, const FString& Text);
	FVector HunterAt() const { return Ro(488, 60); }
	FVector HamAt() const { return Ro(118, 85); }
};

/** They have gone in: the rest is acted in the room with the stove. */
bool FWRStopC::Indoors()
{
	const FString Room0 = TEXT("back_room");
	if (!D.Stages.Contains(Room0) || !D.IsRealStage(Room0)) { return false; }
	D.MomentStage = Stage = Room0;
	D.FitToCar(Room0);
	O = D.Stages[Room0].Origin; C = O + D.Stages[Room0].PlayerSpot; Fire = M.Middle; bReal = true;
	Measure();
	S.During.Stage = S.After.Stage = Room0;
	return true;
}

/** The front door. Its hinges are on the left, and it opens outwards. */
void FWRStopC::HouseDoor(bool bOpen)
{
	USceneComponent* G = Part(TEXT("front"), Ro(-6, -160, 0), bOpen ? 104.f : 0.f);
	D.Box(G, FVector(0, 45, 102), FVector(5, 88, 202), FLinearColor(0.09f, 0.055f, 0.035f));
	D.AddPointLight(D.Root, Ro(-150, -150, 190), ScCold, 26.f, 1100.f, true); // the snow out there is brighter than the room
}

// ------------------------------------------------------------------ the hunter: he sits where he has dragged himself to, against the box with the wood

USceneComponent* FWRStopC::Gun(const FVector& Where, float Yaw)
{
	USceneComponent* G = D.AddGroup(D.Root, Where, FRotator(0, Yaw, 0));
	const FLinearColor Steel(0.05f, 0.052f, 0.06f), Stock(0.16f, 0.075f, 0.03f);
	D.Box(G, FVector(-14, 0, 0), FVector(30, 5, 4), Steel); D.Box(G, FVector(10, 0, 0), FVector(26, 5, 5), Stock); D.AddShape(G, D.Cylinder, FVector(38, 1, 0), FRotator(90, 0, 0), FVector(0.024f, 0.024f, 0.5f), Steel);
	D.Box(G, FVector(-42, -3, 0), FVector(34, 10, 4), Stock, FRotator(0, 10, 0)); D.AddShape(G, D.Cylinder, FVector(-12, 5, 1), FRotator(90, 0, 0), FVector(0.035f, 0.035f, 0.2f), Steel);
	return G;
}

USceneComponent* FWRStopC::Meat(USceneComponent* On, const FVector& Where)
{
	USceneComponent* G = D.AddGroup(On, Where);
	D.AddShape(G, D.Sphere, FVector(0, 0, -18), FRotator::ZeroRotator, FVector(0.2f, 0.26f, 0.5f), ScMeat); D.AddShape(G, D.Sphere, FVector(1, 2, -30), FRotator::ZeroRotator, FVector(0.21f, 0.25f, 0.26f), FLinearColor(0.34f, 0.24f, 0.17f));
	D.AddShape(G, D.Cylinder, FVector(0, 0, 10), FRotator::ZeroRotator, FVector(0.045f, 0.045f, 0.2f), FLinearColor(0.5f, 0.45f, 0.36f));
	return G;
}

void FWRStopC::HunterSet()
{
	// forty years of bears: one of them lies in front of the stove, over what else is there
	USceneComponent* Rug = D.AddGroup(D.Root, Ro(345, 92, 5));
	D.Box(Rug, FVector(8, 0, 0), FVector(214, 158, 9), ScBear); D.AddShape(Rug, D.Sphere, FVector(-92, 34, 6), FRotator(0, -14, 0), FVector(0.72f, 0.56f, 0.4f), ScBear * 1.2f); D.AddShape(Rug, D.Sphere, FVector(-124, 42, 6), FRotator(0, -14, 0), FVector(0.36f, 0.26f, 0.2f), ScBear * 0.6f);
	for (const float Y : { 12.f, 58.f }) { D.AddShape(Rug, D.Sphere, FVector(-78, Y, 19), FRotator::ZeroRotator, FVector(0.14f, 0.14f, 0.14f), ScBear); }
	D.AddShape(Rug, D.Sphere, FVector(-46, -34, 6), FRotator(0, 20, 0), FVector(0.7f, 0.62f, 0.34f), ScBear * 1.1f);
	for (const float Y : { -1.f, 1.f }) { D.Box(Rug, FVector(-74, Y * 92, -1), FVector(40, 56, 6), ScBear, FRotator(0, Y * 24.f, 0)); D.Box(Rug, FVector(88, Y * 88, -1), FVector(40, 44, 6), ScBear, FRotator(0, Y * -20.f, 0)); }
	// a boot by itself. He never got as far as the other one
	USceneComponent* Boot = D.AddGroup(D.Root, Ro(330, -96, 0), FRotator(0, 30, 0)); D.Box(Boot, FVector(6, 0, 5), FVector(29, 11, 9), FLinearColor(0.07f, 0.035f, 0.016f)); D.AddShape(Boot, D.Cylinder, FVector(-3, 0, 17), FRotator::ZeroRotator, FVector(0.12f, 0.11f, 0.24f), FLinearColor(0.07f, 0.035f, 0.016f));
	// the chair that becomes a splint
	USceneComponent* Seat0 = D.AddChair(FVector::ZeroVector, false); Seat0->SetWorldLocationAndRotation(Ro(286, -150), FRotator(0, 64, 0)); D.SeqNamed.Add(TEXT("chair"), Seat0);
	D.SeqNamed.Add(TEXT("rifle"), Gun(Ro(470, -83, 5), -60.f));
	D.AddPointLight(D.Root, Ro(330, -190, 200), ScCold, 15.f, 900.f, true); // the window
	D.AddPointLight(D.Root, Ro(560, -60, 220), ScCold, 3.f, 600.f, false);
}

void FWRStopC::Hunter(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	FMoPlayer* He = M.Player(TEXT("hunter"));
	USceneComponent* Rifle = Part(TEXT("rifle")); USceneComponent* Seat0 = Part(TEXT("chair")); USceneComponent* Front0 = Part(TEXT("front"));
	if (!He || !Rifle || !Seat0 || !Front0) { return; }
	const FVector H = HunterAt();
	He->Keys.Reset();
	const auto Does = [&](float T, const TCHAR* Act, float Rate = 1.f) { MoPlace(*He, T, MoFlat(H), 180.f); MoAct(M, *He, T, Act, true, 0.f, Rate); };
	const auto Armed = [&](const FString& Who, float T, const FVector& P0, float Yaw) { if (FMoPlayer* P = Put(Who, T, P0, Yaw, TEXT("rifle_down"))) { P->Keys.Last().T = T; D.HoldProp(P, FMoProp::Rifle, T); } };
	/** A lantern of theirs. */
	const auto Lantern = [&](const FVector& Where, float T) { USceneComponent* G = D.AddGroup(D.Root, Where); D.AddShape(G, D.Cylinder, FVector(0, 0, 4), FRotator::ZeroRotator, FVector(0.13f, 0.13f, 0.08f), StTin); D.AddShape(G, D.Sphere, FVector(0, 0, 15), FRotator::ZeroRotator, FVector(0.08f, 0.08f, 0.13f), MoWarm * 8.f, true, false); D.AddShape(G, D.Cylinder, FVector(0, 0, 25), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.04f), StTin); D.AddPointLight(G, FVector(0, 0, 40), MoWarm, 9.f, 700.f, true); if (T > 0.f) { Later(G, T); } };
	const auto Haunch = [&](const FString& Who, float T, const FVector& P0, float Yaw) { if (FMoPlayer* P = Put(Who, T, P0, Yaw, TEXT("tie_bag"))) { P->Keys.Last().Rate = 0.3f; USceneComponent* G = Meat(P->Fig.Get(), FVector(36, 0, 112)); Small(G, T, true); } };
	if (ChoiceId == TEXT("medic"))
	{
		S.Length = 12.5f;
		// at 2.4 s it is over. Nobody shows more of it than that
		Does(0.f, TEXT("hunter_set"), 0.84f);
		if (FMoPlayer* P = Put(L, 0.f, Ro(379, 30), 0.f)) { MoAct(M, *P, 0.f, TEXT("hunter_pull"), true, 0.f, 0.84f, true); } // the knee that is up is the far one, so that the leg is seen
		if (L != You) { Put(You, 0.f, Ro(438, 126), -48.f, TEXT("kneel_by")); if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().T = 0.f; P->Keys.Last().Rate = 3.f; } }
		Lantern(Ro(352, -72, 0), 0.f); // on their side of him
		Sound(2.36f, TEXT("chair"), 0.5f);
		Onlookers(0.f, { Ro(210, 40), Ro(250, -60), Ro(160, -40), Ro(220, 150), Ro(130, 80) }, H, { L, You });
		Still(0.f, Ro(388, -216, 100), Ro(430, 34, 62), 67.f);
		// two legs of the chair, and two belts
		Does(5.2f, TEXT("hunter_rest"));
		USceneComponent* Splint = D.AddGroup(D.Root, Ro(446, 48, 15), FRotator(0, 5, 0));
		for (const float Y : { -9.f, 9.f }) { D.Box(Splint, FVector(0, Y, 0), FVector(62, 4.5f, 5), FLinearColor(0.2f, 0.12f, 0.06f)); } for (const float X : { -19.f, 2.f, 22.f }) { D.Box(Splint, FVector(X, 0, 5), FVector(6, 24, 3), StPaper * 0.8f); D.Box(Splint, FVector(X, -11.8f, 0), FVector(6, 1.6f, 9), StPaper * 0.8f); }
		Later(Splint, 5.2f);
		Show(Seat0, 5.2f, false);
		USceneComponent* Rest = D.AddGroup(D.Root, Ro(326, 10, 9), FRotator(0, 24, 0)); // what is left of it
		D.Box(Rest, FVector(0, 0, 23), FVector(4, 44, 42), FLinearColor(0.09f, 0.055f, 0.035f)); for (const float Z : { 5.f, 41.f }) { D.Box(Rest, FVector(-20, Z > 20 ? 19 : -19, Z), FVector(36, 4, 4), FLinearColor(0.09f, 0.055f, 0.035f)); } D.Box(Rest, FVector(16, 0, 44), FVector(28, 44, 4), FLinearColor(0.09f, 0.055f, 0.035f));
		Later(Rest, 5.2f);
		Small(Rifle, 5.2f, false);
		if (L != You) { if (FMoPlayer* P = Put(L, 5.2f, Ro(478, -18), 112.f, TEXT("hunter_pull"))) { P->Keys.Last().T = 5.2f; P->Keys.Last().Rate = 0.35f; } Armed(You, 5.2f, Ro(396, -108), 56.f); }
		else { Armed(You, 5.2f, Ro(424, -48), 62.f); }
		Onlookers(5.2f, { Ro(500, -76), Ro(350, -172), Ro(566, -36), Ro(230, -150), Ro(450, -176) }, H, { L, You });
		Keep(5.2f, Ro(196, 192, 150), Ro(428, 10, 91), 77.f);
		return;
	}
	if (ChoiceId == TEXT("med"))
	{
		S.Length = 12.f;
		Does(0.f, TEXT("hunter_down"));
		Put(You, 0.f, Ro(438, 184), -44.f, TEXT("kneel_work"));
		Onlookers(0.f, { Ro(560, -80), Ro(400, -100), Ro(470, -90), Ro(330, -140), Ro(260, -60) }, Ro(480, 120), { You });
		Sound(1.4f, TEXT("mo_match"), 0.8f);
		Lamps(2.4f, false);
		Still(0.f, Ro(236, -30, 112), Ro(462, 112, 62), 60.f);
		// a cup of water and a bottle of pills on the wood box, and his hand out to the stove
		Does(5.f, TEXT("hunter_warm"));
		USceneComponent* Cure = D.AddGroup(D.Root, Ro(540, 34, 32));
		D.AddShape(Cure, D.Cylinder, FVector(0, 0, 6), FRotator::ZeroRotator, FVector(0.075f, 0.075f, 0.12f), FLinearColor(0.55f, 0.2f, 0.03f)); D.AddShape(Cure, D.Cylinder, FVector(0, 0, 13), FRotator::ZeroRotator, FVector(0.07f, 0.07f, 0.03f), FLinearColor(0.7f, 0.7f, 0.66f)); D.AddShape(Cure, D.Cylinder, FVector(4, -14, 5), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.1f), FLinearColor(0.4f, 0.42f, 0.45f));
		Later(Cure, 5.f); Small(Rifle, 5.f, false);
		Armed(You, 5.f, Ro(596, 14), 150.f);
		if (L != You) { Haunch(L, 5.f, Ro(498, -84), 104.f); }
		Onlookers(5.f, { Ro(578, -62), Ro(130, -80), Ro(110, 60), Ro(90, -10), Ro(120, 150) }, H, { You, L });
		Keep(5.f, Ro(262, -16, 112), Ro(480, 44, 96), 84.f);
		return;
	}
	if (ChoiceId == TEXT("fire"))
	{
		S.Length = 13.f;
		Lamps(0.f, false);
		Does(0.f, TEXT("hunter_warm"));
		// five piles on a bow round him. They grow with every log that is put down
		USceneComponent* Pile[5]; TArray<USceneComponent*> Laid[5];
		for (int32 i = 0; i < 5; ++i)
		{
			const float A = -167.f + 25.f * i;
			Pile[i] = D.AddGroup(D.Root, H + FRotator(0, A, 0).RotateVector(FVector(108, 0, 0)), FRotator(0, A, 0));
			for (int32 k = 0; k < 8; ++k)
			{
				USceneComponent* G = D.AddGroup(Pile[i], FVector::ZeroVector); Laid[i].Add(G);
				const int32 Row = k < 3 ? 0 : k < 6 ? 1 : 2, In0 = k - Row * 3;
				Log(G, Row == 1 ? FVector(-13 + 13 * In0, 0, 17.5f) : FVector(-13 + 13 * In0 + (Row == 2 ? 6 : 0), 1, Row ? 29.f : 6.f), 90.f + 3.f * (k % 3));
			}
		}
		USceneComponent* Heap[2] = { D.AddGroup(D.Root, Ro(362, -26), FRotator(0, 16, 0)), D.AddGroup(D.Root, Ro(540, -82), FRotator(0, 80, 0)) };
		for (USceneComponent* G : Heap) { for (int32 k = 0; k < 4; ++k) { Log(G, FVector(k == 3 ? 0 : 13 * k - 13, 0, k == 3 ? 17 : 6), 90.f); } }
		const auto Grow = [&](int32 i, const TArray<float>& When, int32 Had) { for (int32 k = 0; k < 8; ++k) { if (k < Had) { continue; } const float T = When.IsValidIndex(k - Had) ? When[k - Had] : 6.2f; Later(Laid[i][k], T); } };
		const float Rate1 = 1.25f, Rate2 = 1.05f;
		Grow(0, { 1.5f / Rate1, 4.1f / Rate1, 6.7f / Rate1 }, 2); Grow(1, {}, 6); Grow(2, {}, 3); Grow(3, { 1.5f / Rate2, 4.1f / Rate2 }, 2); Grow(4, {}, 0);
		for (const float T : { 1.5f / Rate1, 4.1f / Rate1, 1.5f / Rate2, 4.1f / Rate2 }) { Sound(T, TEXT("mo_pat"), 0.5f); }
		const FVector P1 = Pile[0]->GetComponentLocation(), P3 = Pile[3]->GetComponentLocation();
		if (FMoPlayer* P = Put(L, 0.f, FVector(P1.X - 43, P1.Y - 10, O.Z), 13.f, TEXT("hunter_stack"))) { P->Keys.Last().Rate = Rate1; }
		if (L != You) { if (FMoPlayer* P = Put(You, 0.f, FVector(P3.X, P3.Y - 44, O.Z), 88.f, TEXT("hunter_stack"))) { P->Keys.Last().Rate = Rate2; } }
		Onlookers(0.f, { Ro(170, -110), Ro(180, -20), Ro(120, -60), Ro(236, -150), Ro(110, 40) }, H, { L, You });
		Still(0.f, Ro(250, 214, 118), Ro(446, -6, 52), 66.f);
		for (USceneComponent* G : Heap) { Show(G, 6.2f, false); }
		// all of it, and him in the middle. They stand on the other side of it
		Does(6.2f, TEXT("hunter_warm"));
		if (FMoPlayer* P = Put(L, 6.2f, Ro(592, -44), 140.f, TEXT("ground_sit"))) { P->Keys.Last().T = 6.2f; }
		if (L != You) { Put(You, 6.2f, Ro(438, 186), -44.f, TEXT("kneel_work")); }
		Onlookers(6.2f, { Ro(90, 40), Ro(80, 130), Ro(60, -40), Ro(130, 190), Ro(40, 80) }, H, { L, You });
		Keep(6.2f, Ro(196, -70, 216), Ro(446, 34, 62), 70.f);
		return;
	}
	// the rifle, the shed, the open door
	S.Length = 13.5f;
	Does(0.f, TEXT("hunter_down"));
	// right in front of him, up with it, and across the body in both hands. He looks at it, not at them
	if (FMoPlayer* P = Put(L, 0.f, Ro(449, -118), 60.f, TEXT("rifle_up"))) { P->Keys.Last().Rate = 0.72f; D.HoldProp(P, FMoProp::Rifle, 1.5f, 4.6f, O - FVector(0, 0, 600)); }
	Small(Rifle, 1.5f, false);
	Onlookers(0.f, { Ro(268, -196), Ro(150, -120), Ro(210, -140), Ro(120, -20), Ro(100, 60) }, H, { L });
	Still(0.f, Ro(300, 196, 124), Ro(434, -70, 93), 74.f);
	// four hang there. Then three, then two
	USceneComponent* Shed = D.AddGroup(D.Root, Ro(420, -640, 0)); // Y towards the back wall
	D.Box(Shed, FVector(0, 96, 120), FVector(300, 6, 240), StPlank); for (int32 i = 0; i < 5; ++i) { D.Box(Shed, FVector(-120 + 60 * i, 92, 120), FVector(2, 3, 240), StPlank * 0.4f); }
	for (const float X : { -1.f, 1.f }) { D.Box(Shed, FVector(X * 150, 0, 120), FVector(6, 200, 240), StPlank * 0.8f); } D.Box(Shed, FVector(0, 0, 242), FVector(310, 220, 8), StPlank * 0.7f); D.Box(Shed, FVector(0, 0, 3), FVector(300, 200, 6), StPlank * 0.7f);
	D.Box(Shed, FVector(0, 34, 212), FVector(300, 9, 9), StPlank * 1.5f);
	D.AddPointLight(Shed, FVector(-96, -70, 190), MoWarm, 12.f, 600.f, true);
	Later(Shed, 4.6f);
	USceneComponent* Hung[4];
	for (int32 i = 0; i < 4; ++i) { Hung[i] = Meat(Shed, FVector(-84 + 56 * i, 34, 168)); D.AddShape(Hung[i], D.Cylinder, FVector(0, 0, 30), FRotator::ZeroRotator, FVector(0.012f, 0.012f, 0.24f), StPaper); Hung[i]->SetRelativeRotation(FRotator(0, 31.f * i, 0)); }
	const FVector Hook = Shed->GetComponentLocation() + FVector(28, 34, 0);
	const FString Takes = Party.Num() ? Other() : You;
	if (FMoPlayer* P = Put(Takes, 4.6f, Hook + FVector(-34, 8, 6), -10.f, TEXT("pull_down"))) { P->Z = (float)O.Z; P->Keys.Last().Rate = 0.8f; }
	Small(Hung[2], 5.9f, false);
	if (Takes != L) { Haunch(L, 4.6f, Shed->GetComponentLocation() + FVector(-96, 6, 0), 20.f); Small(Hung[0], 4.6f, false); }
	{ TArray<FString> Two = { L, Takes }; Outside(4.6f, Two); }
	Still(4.6f, Shed->GetComponentLocation() + FVector(40, -250, 142), Shed->GetComponentLocation() + FVector(-4, 40, 126), 56.f);
	// what they leave behind. He can see out
	Outside(8.2f);
	if (FMoPlayer* P = D.BorrowPlayer(L)) { MoStop(*P, 8.2f); }
	Does(8.2f, TEXT("hunter_down"));
	D.AddTracks({ Ro(-20, -112), Ro(-120, -128), Ro(-420, -40) }); D.AddTracks({ Ro(-20, -124), Ro(-190, -90), Ro(-440, 60) });
	Later(D.AddSpotLight(D.Root, Ro(-150, -178, 206), (H + FVector(0, 0, 40) - Ro(-150, -178, 206)).Rotation(), ScCold, 90.f, 1500.f, 15.f, true), 8.2f); // as far as the light from out there gets
	Sound(9.2f, TEXT("engines"), 0.35f);
	Keep(8.2f, Ro(-196, -200, 124), Ro(480, 66, 64), 36.f);
}

// ------------------------------------------------------------------ the woman at the radio: she sits with her back to the room, and writes everybody down

/** Notebooks, one on the other. Many is counted in handfuls of three. */
void FWRStopC::Books(const FVector& Where, int32 Many, int32 Seed, float Yaw)
{
	static const FLinearColor Cover[5] = { FLinearColor(0.03f, 0.05f, 0.09f), FLinearColor(0.16f, 0.03f, 0.022f), FLinearColor(0.2f, 0.17f, 0.11f), FLinearColor(0.035f, 0.07f, 0.04f), FLinearColor(0.02f, 0.02f, 0.024f) };
	USceneComponent* G = D.AddGroup(D.Root, Where, FRotator(0, Yaw, 0));
	for (int32 i = 0; i < Many; ++i)
	{
		const int32 k = Seed * 7 + i * 3; const float Off = (k % 5) - 2.f;
		D.Box(G, FVector(Off, ((k * 3) % 5) - 2.f, 3.f + 6.5f * i), FVector(23, 31, 5.8f), Cover[(k + i / 2) % 5], FRotator(0, ((k * 11) % 13) - 6.f, 0));
		D.Box(G, FVector(Off, ((k * 3) % 5) - 2.f, 3.f + 6.5f * i), FVector(23.6f, 29.6f, 3.4f), StPaper * 0.8f, FRotator(0, ((k * 11) % 13) - 6.f, 0));
	}
}

/** Its front is towards her. What glows on it hangs on Lit. */
USceneComponent* FWRStopC::Radio(USceneComponent* On, const FVector& Where, float Wide, float High, int32 i, USceneComponent* Lit)
{
	USceneComponent* G = D.AddGroup(On, Where);
	const FLinearColor Case[3] = { FLinearColor(0.045f, 0.05f, 0.045f), FLinearColor(0.1f, 0.1f, 0.095f), FLinearColor(0.075f, 0.045f, 0.025f) };
	D.Box(G, FVector(0, 0, High * 0.5f), FVector(34, Wide, High), Case[i % 3]); D.Box(G, FVector(17.4f, 0, High * 0.5f), FVector(1, Wide - 4, High - 4), Case[i % 3] * 0.5f);
	for (int32 k = 0; k < 3; ++k) { D.AddShape(G, D.Cylinder, FVector(19, -Wide * 0.3f + Wide * 0.22f * k, High * 0.26f), FRotator(90, 0, 0), FVector(0.05f + 0.02f * (k == 1), 0.05f + 0.02f * (k == 1), 0.03f), FLinearColor(0.25f, 0.25f, 0.24f)); }
	USceneComponent* Glow = D.AddGroup(Lit, Where);
	D.Box(Glow, FVector(18.4f, -Wide * 0.12f, High * 0.68f), FVector(1, Wide * 0.52f, High * 0.26f), ScAmber * 2.6f, FRotator::ZeroRotator, true);
	for (int32 k = 0; k < 2; ++k) { D.AddShape(Glow, D.Sphere, FVector(18.6f, Wide * (0.28f + 0.1f * k), High * 0.7f), FRotator::ZeroRotator, FVector(0.024f), (k + i) % 3 ? FLinearColor(0.2f, 1.f, 0.25f) * 5.f : FLinearColor(1.f, 0.08f, 0.04f) * 6.f, true, false); }
	return G;
}

void FWRStopC::HamSet()
{
	// a desk along the wall beside the door
	USceneComponent* Desk = Part(TEXT("desk"), Ro(0, 0, 0));
	D.Box(Desk, FVector(46, 82, 75), FVector(76, 268, 5), FLinearColor(0.13f, 0.08f, 0.045f)); for (const float Y : { -46.f, 210.f }) { D.Box(Desk, FVector(46, Y, 36), FVector(70, 5, 72), FLinearColor(0.1f, 0.06f, 0.035f)); }
	USceneComponent* Lit = Part(TEXT("lights"), Ro(0, 0, 0)); USceneComponent* Lit2 = Part(TEXT("second"), Ro(0, 0, 0));
	Radio(Desk, FVector(28, -14, 78), 46, 25, 0, Lit); Radio(Desk, FVector(26, 40, 78), 52, 33, 1, Lit); Radio(Desk, FVector(28, 96, 78), 50, 27, 2, Lit); Radio(Desk, FVector(27, 176, 78), 74, 39, 0, Lit2); // the big one is dark
	USceneComponent* Tiny = Part(TEXT("small"), Ro(27, 38, 111.5f)); Radio(Tiny, FVector::ZeroVector, 26, 15, 1, Tiny); // on top of the others: one that can be carried
	D.SeqNamed.Add(TEXT("glow"), D.AddPointLight(Lit, FVector(74, 62, 112), ScAmber, 6.f, 420.f, true)); D.AddPointLight(Lit2, FVector(80, 176, 112), ScAmber, 13.f, 620.f, true);
	Lit2->SetVisibility(false, true);
	// how loud the third one is: a needle in a box of its own on top of it
	USceneComponent* Dial = Part(TEXT("dial"), Ro(46, 96, 106)); D.Box(Dial, FVector(-10, 0, 13), FVector(20, 46, 26), FLinearColor(0.075f, 0.045f, 0.025f)); D.Box(Dial, FVector(0.4f, 0, 13), FVector(1, 40, 21), FLinearColor(0.4f, 0.2f, 0.06f)); D.Box(Lit, FVector(47, 96, 119), FVector(1, 37, 18), ScAmber * 1.1f, FRotator::ZeroRotator, true);
	for (int32 i = 0; i < 9; ++i) { const float A = FMath::DegreesToRadians(-52.f + 13.f * i); D.Box(Dial, FVector(1.8f, 15 * FMath::Sin(A), 5 + 14 * FMath::Cos(A)), FVector(0.4f, 0.8f, i % 4 ? 2.f : 4.f), i > 6 ? StRed : MoDark, FRotator(0, 0, -52.f + 13.f * i)); }
	USceneComponent* Hand0 = Part(TEXT("needle"), Ro(48.2, 96, 111)); D.Box(Hand0, FVector(0, 0, 7), FVector(0.4f, 0.9f, 15), StRed * 0.4f); Hand0->SetWorldRotation(FRotator(0, 0, -44));
	// her lamp, on the wall over the desk: it runs off the same wire
	D.Box(Desk, FVector(12, 84, 176), FVector(20, 26, 7), StTin); D.Box(Lit, FVector(13, 84, 171.6f), FVector(14, 20, 1.6f), FLinearColor(1.f, 0.85f, 0.6f) * 6.f, FRotator::ZeroRotator, true); D.AddPointLight(Lit, FVector(40, 84, 164), FLinearColor(1.f, 0.82f, 0.58f), 5.f, 560.f, true);
	// the book that is open, and a pencil
	USceneComponent* Page = Part(TEXT("page"), Ro(72, 84, 78.4f));
	D.Box(Page, FVector(0, 0, 0), FVector(27, 38, 1.6f), StPaper); D.Box(Page, FVector(0, 0, 0.2f), FVector(27.4f, 0.8f, 1.8f), MoDark); for (int32 i = 0; i < 9; ++i) { D.Box(Page, FVector(11 - 2.6f * i, 9.5f, 0.9f), FVector(0.7f, 13 - (i * 5) % 4, 0.2f), MoDark); }
	// the notebooks: along the walls to the ceiling, and on every other thing in the room
	for (int32 i = 0; i < 4; ++i) { Books(Ro(114 + 25 * i, 214, 0), 34 + (i * 5) % 6, i, 90.f); } // where there is another door, or was
	Books(Ro(22, 222, 78), 25, 21, 90.f); Books(Ro(50, 222, 78), 21, 22, 90.f); Books(Ro(228, 214, 0), 29, 5, 84.f); Books(Ro(258, 212, 0), 22, 6, 95.f);
	for (int32 i = 0; i < 6; ++i) { Books(Ro(14, -38 + 44 * i, 196), 8 + (i * 3) % 3, 30 + i); } D.Box(D.Root, Ro(15, 80, 194), FVector(28, 268, 3), StPlank);
	const auto Pallet = [&](double X, double Y, float Yaw) { D.Box(D.Root, Ro(X - 6, Y, 13), FVector(208, 74, 26), StPlank * 1.2f, FRotator(0, Yaw, 0)); };
	Pallet(372, 60, 12.f); Pallet(392, 194, -8.f); Pallet(330, 128, 4.f);
	for (int32 i = 0; i < 9; ++i) { const int32 r = i / 3; Books(r == 0 ? Ro(312 + 56 * (i % 3), 47 + 12 * (i % 3), 26) : r == 1 ? Ro(266 + 60 * (i % 3), 124 + 4 * (i % 3), 26) : Ro(330 + 60 * (i % 3), 202 - 8 * (i % 3), 26), r == 2 ? 26 + (i * 2) % 5 : 4 + (i * 5) % 9, 40 + i, 20.f * (i % 3)); }
	D.Box(D.Root, Ro(564, -169, 107), FVector(58, 56, 62), FLinearColor(0.2f, 0.14f, 0.08f)); for (int32 i = 0; i < 2; ++i) { Books(Ro(564, -183 + 32 * i, 138), 15 + 3 * i, 60 + i); } Books(Ro(564, -108, 77), 11, 63);
	// her chair, and the crate for whoever comes
	USceneComponent* Seat0 = D.AddChair(FVector::ZeroVector, false); Seat0->SetWorldLocationAndRotation(HamAt(), FRotator(0, 180, 0)); D.SeqNamed.Add(TEXT("chair"), Seat0);
	USceneComponent* Stool = Part(TEXT("stool"), Ro(118, 26, 0)); D.Box(Stool, FVector(0, 0, 22), FVector(40, 38, 44), StPlank * 1.6f); D.Box(Stool, FVector(0, 0, 45), FVector(43, 41, 3), StPlank * 1.2f);
}

void FWRStopC::Ham(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	FMoPlayer* She = M.Player(TEXT("ham"));
	USceneComponent* Lit = Part(TEXT("lights")); USceneComponent* Lit2 = Part(TEXT("second")); USceneComponent* Page = Part(TEXT("page")); USceneComponent* Seat0 = Part(TEXT("chair")); USceneComponent* Ears = Part(TEXT("ears")); USceneComponent* Little = Part(TEXT("small"));
	if (!She || !Lit || !Lit2 || !Page || !Seat0 || !Ears || !Little) { return; }
	const FVector H = HamAt();
	She->Keys.Reset();
	const auto Does = [&](float T, const TCHAR* Act, float Yaw = 180.f, bool bMirror = false) { MoPlace(*She, T, MoFlat(H), Yaw); MoAct(M, *She, T, Act, true, 0.f, 1.f, bMirror); };
	const TArray<FVector> Behind0 = { Ro(236, -40), Ro(262, 24), Ro(300, -110), Ro(196, -130), Ro(330, -50), Ro(390, -70) };
	const auto Set = [&](FMoPlayer* P, const FVector& Where) { USceneComponent* G = D.AddGroup(P->Fig.Get(), Where); D.Box(G, FVector(0, 0, 0), FVector(18, 8, 13), FLinearColor(0.1f, 0.1f, 0.095f)); for (const float Y : { -4.3f, 4.3f }) { D.Box(G, FVector(1, Y, 1.5f), FVector(12, 0.6f, 6), ScAmber * 3.f, FRotator::ZeroRotator, true); } D.AddShape(G, D.Cylinder, FVector(7, 1, 16), FRotator::ZeroRotator, FVector(0.008f, 0.008f, 0.22f), StTin); return G; };
	if (ChoiceId == TEXT("share"))
	{
		S.Length = 13.f;
		// one line for each of them
		Does(0.f, TEXT("hall_write"));
		const int32 Many = FMath::Min(Party.Num() + 1, 6);
		for (int32 i = 0; i < Many; ++i) { USceneComponent* Name = D.AddGroup(Page, FVector(10.5f - 3.6f * i, -9.5f, 0.95f)); for (int32 k = 0; k < 2; ++k) { D.Box(Name, FVector(0, 4.5f - 8.f * k, 0), FVector(1.1f, 6.5f - (i + k) % 3, 0.3f), MoDark); } Later(Name, 1.f + (i + 1) * 3.6f / Many); }
		USceneComponent* Food = D.AddGroup(D.Root, Ro(66, 12, 78)); for (int32 i = 0; i < 3; ++i) { Tin(Food, FVector(i == 2 ? -2 : 0, i == 2 ? 6 : 12 * i, i == 2 ? 17 : 6), i, true); }
		Small(Food, 1.3f, true); Sound(1.3f, TEXT("mo_pat"), 0.4f);
		Reach(You, 0.f, Ro(66, 14), 180.f, TEXT("hall_give"), 40., 4., 0.8f);
		Onlookers(0.f, Behind0, H, { You });
		Still(0.f, Ro(84, 198, 132), Ro(92, 70, 102), 70.f);
		// she has turned round on her chair. The small one changes hands
		Does(5.4f, TEXT("ham_give"), -14.f); She->Keys.Last().Rate = 0.8f;
		Seat0->SetWorldRotation(FRotator(0, 180, 0)); MoCue(S, 5.4f, [X = TWeakObjectPtr<USceneComponent>(Seat0)]() { if (X.IsValid()) { X->SetWorldRotation(FRotator(0, -14, 0)); } });
		Small(Little, 5.4f, false);
		USceneComponent* Hers = Set(She, FVector(50, 5, 106)); Small(Hers, 5.4f, true); Small(Hers, 8.f, false);
		const FVector Hand = H + FRotator(0, -14, 0).RotateVector(FVector(54, 4, 0));
		if (FMoPlayer* P = Reach(You, 5.4f, Hand, 166.f, TEXT("hall_give"), 41., 6., 0.6f)) { USceneComponent* Mine = Set(P, FVector(43, 4, 107)); Small(Mine, 8.f, true); }
		Onlookers(5.4f, { Ro(290, -10), Ro(336, -76), Ro(276, 44), Ro(380, -30), Ro(352, 16) }, H, { You });
		Keep(5.4f, Ro(140, -214, 134), Ro(184, 60, 114), 66.f);
		return;
	}
	if (ChoiceId == TEXT("listen"))
	{
		S.Length = 13.f;
		// the needle goes up a little with every word
		Does(0.f, TEXT("ham_listen"));
		TWeakObjectPtr<USceneComponent> N = Part(TEXT("needle"));
		// closer: every time it falls back less far
		const auto Swing = [N](float T) { if (N.IsValid()) { const float U = FMath::Clamp(T / 13.f, 0.f, 1.f); N->SetWorldRotation(FRotator(0, 0, -44.f + 62.f * U + (12.f + 10.f * U) * FMath::Max(0.f, FMath::Sin(T * 5.2f)) * (FMath::Sin(T * 1.3f) > -0.3f ? 1.f : 0.1f))); } };
		S.Tick = Swing; MoCue(S, S.Length - 0.001f, [Swing]() { Swing(13.f); });
		const auto Close = [&](float T) { if (FMoPlayer* P = Put(You, T, Ro(118, 30), 180.f, TEXT("hall_sit"))) { P->Keys.Last().T = T; } };
		Close(0.f);
		Onlookers(0.f, Behind0, H, { You });
		Sound(0.4f, TEXT("static"), 0.5f);
		Still(0.f, Ro(112, 168, 122), Ro(40, 82, 106), 50.f);
		// the pair of them parted, one half each: the two cups are between their heads, and that is what holds them
		Small(Ears, 4.6f, false);
		Does(4.6f, TEXT("ham_share"), 180.f, true);
		if (FMoPlayer* P = Put(You, 4.6f, Ro(118, 31), 180.f)) { MoAct(M, *P, 4.6f, TEXT("ham_share"), true, 0.f); }
		USceneComponent* Half = D.AddGroup(D.Root, Ro(100, 58, 122), FRotator(0, 0, 9)); // she is the smaller one
		for (const float Y : { -3.4f, 3.4f }) { D.AddShape(Half, D.Cylinder, FVector(0, Y, 0), FRotator(0, 0, 90), FVector(0.095f, 0.095f, 0.05f), MoDark); D.AddShape(Half, D.Cylinder, FVector(0, Y * 0.3f, 0), FRotator(0, 0, 90), FVector(0.07f, 0.07f, 0.03f), StTin); }
		for (int32 i = 0; i < 9; ++i) { const float A = FMath::DegreesToRadians(-100.f + 25.f * i); D.Box(Half, FVector(0, 6.f * FMath::Sin(A), 10 + 7 * FMath::Cos(A)), FVector(2.4f, 4.2f, 1.4f), StTin, FRotator(0, 0, 25.f * i - 100.f)); }
		Later(Half, 4.6f); Show(TEXT("glow"), 4.6f, false); // so close to the two of them it takes their faces away
		MoCue(S, 4.7f, [X = TWeakObjectPtr<USceneComponent>(Half), Dir = &D]()
		{
			FMoPlayer* A = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("ham")) : nullptr; FMoPlayer* B = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("player")) : nullptr;
			if (X.IsValid() && A && B && A->Base.IsValid() && B->Base.IsValid()) { X->SetWorldLocation((A->Base->GetBoneLocation(TEXT("head")) + B->Base->GetBoneLocation(TEXT("head"))) * 0.5f + FVector(-8, 1, 3)); }
		});
		// somebody by the door has turned round to it
		Onlookers(4.6f, { Ro(310, -20), Ro(350, -84), Ro(300, -100), Ro(400, -60), Ro(390, -124) }, H, { You });
		if (L != You) { if (FMoPlayer* P = Put(L, 4.6f, Ro(314, -24), 160.f)) { MoStop(*P, 4.6f); MoFace(*P, 7.6f, 204.f, 1.1f); } }
		Sound(7.f, TEXT("static"), 0.7f);
		Keep(4.6f, Ro(24, 61, 136), Ro(112, 57, 122), 80.f);
		return;
	}
	if (ChoiceId == TEXT("fix"))
	{
		S.Length = 12.5f;
		Does(0.f, TEXT("ham_listen"));
		// one glass fuse, into its two clips on the front of the dead set
		USceneComponent* Clip = D.AddGroup(D.Root, Ro(47, 178, 90)); D.Box(Clip, FVector(-1, 0, 0), FVector(2.4f, 26, 14), FLinearColor(0.3f, 0.29f, 0.26f)); for (const float Y : { -7.f, 7.f }) { D.Box(Clip, FVector(2.4f, Y, 0), FVector(5, 2, 5), ScBrass); }
		USceneComponent* Fuse = D.AddGroup(D.Root, Ro(51, 178, 90)); D.AddShape(Fuse, D.Cylinder, FVector::ZeroVector, FRotator(0, 0, 90), FVector(0.034f, 0.034f, 0.13f), FLinearColor(0.75f, 0.8f, 0.8f)); for (const float Y : { -7.f, 7.f }) { D.AddShape(Fuse, D.Cylinder, FVector(0, Y, 0), FRotator(0, 0, 90), FVector(0.042f, 0.042f, 0.04f), ScBrass); }
		Small(Fuse, 1.9f, true); Sound(1.9f, TEXT("click"), 0.9f);
		Lit2->SetVisibility(false, true); Show(Lit2, 3.1f, true); Sound(3.1f, TEXT("static"), 0.8f);
		if (FMoPlayer* P = Reach(L, 0.f, Ro(54, 180), 180.f, TEXT("hall_give"), 41., 4., 0.55f)) { P->Z = (float)O.Z - 9.f; MoCue(S, 5.2f, [Dir = &D, L, Floor = (float)O.Z]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(L) : nullptr) { Q->Z = Floor; } }); }
		Onlookers(0.f, Behind0, Ro(40, 178), { L });
		Still(0.f, Ro(150, 104, 150), Ro(54, 178, 104), 68.f);
		// she has taken the thing off her ears. It is loud enough for everybody
		Small(Ears, 5.2f, false);
		USceneComponent* Off = D.AddGroup(D.Root, Ro(66, 128, 80)); for (const float Y : { -8.f, 8.f }) { D.AddShape(Off, D.Cylinder, FVector(0, Y, 2), FRotator(0, 0, 90), FVector(0.085f, 0.085f, 0.04f), MoDark); } D.Box(Off, FVector(-11, 0, 1), FVector(2, 16, 2), StTin);
		Later(Off, 5.2f);
		Does(5.2f, TEXT("ham_still"), 142.f); MoCue(S, 5.2f, [X = TWeakObjectPtr<USceneComponent>(Seat0)]() { if (X.IsValid()) { X->SetWorldRotation(FRotator(0, 142, 0)); } });
		if (FMoPlayer* P = Put(L, 5.2f, Ro(112, 22), 118.f)) { MoStop(*P, 5.2f); MoFace(*P, 7.4f, 100.f, 1.2f); }
		Onlookers(5.2f, { Ro(150, -56), Ro(66, -92), Ro(176, -110), Ro(110, -140), Ro(230, -120) }, Ro(40, 178), { L });
		Keep(5.2f, Ro(206, 176, 144), Ro(70, 101, 122), 86.f); // the big one is lit now, and all of them have turned to it
		return;
	}
	// outside, under her window: that is what keeps it on
	S.Length = 13.5f;
	const FVector Gen = Ro(322, -336, 0);
	USceneComponent* Motor = D.AddGroup(D.Root, Gen);
	D.Box(Motor, FVector(0, 0, 30), FVector(74, 40, 34), ScIron * 1.6f); D.Box(Motor, FVector(-4, 0, 53), FVector(58, 34, 12), StRed * 0.8f); D.AddShape(Motor, D.Cylinder, FVector(12, 0, 61), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.04f), MoDark); for (const float X : { -34.f, 34.f }) { D.Box(Motor, FVector(X, 0, 32), FVector(4, 46, 60), StTin); D.Box(Motor, FVector(X, 0, 4), FVector(6, 50, 8), StTin); } D.AddShape(Motor, D.Cylinder, FVector(48, 8, 40), FRotator(90, 0, 0), FVector(0.09f, 0.09f, 0.26f), StTin * 0.6f);
	D.AddShape(Motor, D.Sphere, FVector(-26, -21, 36), FRotator::ZeroRotator, FVector(0.05f), FLinearColor(0.2f, 1.f, 0.25f) * 6.f, true, false);
	USceneComponent* Glass0 = D.AddGroup(D.Root, Ro(330, -243.5, 145)); D.Box(Glass0, FVector::ZeroVector, FVector(116, 2, 92), FLinearColor(1.f, 0.7f, 0.38f) * 0.8f, FRotator::ZeroRotator, true); for (const float X : { -58.f, 0.f, 58.f }) { D.Box(Glass0, FVector(X, -1, 0), FVector(5, 5, 98), FLinearColor(0.06f, 0.036f, 0.022f)); } for (const float Z : { -48.f, 0.f, 48.f }) { D.Box(Glass0, FVector(0, -1, Z), FVector(122, 5, 5), FLinearColor(0.06f, 0.036f, 0.022f)); }
	D.AddPointLight(Glass0, FVector(0, -40, 10), FLinearColor(1.f, 0.7f, 0.38f), 12.f, 700.f, true); D.AddPointLight(D.Root, Gen + FVector(240, -260, 240), ScCold, 12.f, 900.f, true);
	USceneComponent* Hose = D.AddGroup(D.Root, Gen + FVector(12, 0, 62)); D.AddShape(Hose, D.Cylinder, FVector(-20, -12, 7), FRotator(76, 32, 0), FVector(0.03f, 0.03f, 0.5f), MoDark); D.AddShape(Hose, D.Cylinder, FVector(-46, -26, -14), FRotator(14, 32, 0), FVector(0.03f, 0.03f, 0.44f), MoDark);
	USceneComponent* Fuel = D.AddGroup(D.Root, Gen + FVector(-40, -30, 0)); D.Box(Fuel, FVector(0, 0, 17), FVector(33, 15, 34), StRed); D.Box(Fuel, FVector(0, 0, 38), FVector(22, 2.4f, 2.4f), StRed); for (const float X : { -10.f, 10.f }) { D.Box(Fuel, FVector(X, 0, 36), FVector(2.4f, 2.4f, 5), StRed); }
	Small(Hose, 1.5f, true);
	const FString Takes = Party.Num() ? L : You;
	Put(Takes, 0.f, Gen + FVector(4, 43, 0), -90.f, TEXT("kneel_work"));
	Does(0.f, TEXT("ham_listen"));
	Onlookers(0.f, Behind0, H, { Takes });
	Sound(0.2f, TEXT("engines"), 0.3f);
	Still(0.f, Gen + FVector(-150, -210, 112), Gen + FVector(2, 30, 74), 50.f);
	// and what it was for. One click, and she goes on sitting there
	Does(4.2f, TEXT("ham_listen")); MoAct(M, *She, 6.7f, TEXT("ham_still"), true, 0.5f);
	Small(Little, 4.2f, false); 
	TArray<FString> But = { Takes };
	if (Takes != You)
	{
		But.Add(You);
		if (FMoPlayer* P = Put(You, 4.2f, Ro(198, 128), 208.f, TEXT("tie_bag"))) { P->Keys.Last().Rate = 0.4f; USceneComponent* Mine = Set(P, FVector(40, 0, 104)); Small(Mine, 4.2f, true); }
	}
	Show(Lit, 6.6f, false); Sound(6.55f, TEXT("click"), 1.f);
	Onlookers(4.2f, { Ro(238, 98), Ro(266, 10), Ro(300, -50), Ro(320, 30) }, H, But);
	D.AddPointLight(D.Root, Ro(110, -60, 210), ScCold, 3.2f, 420.f, false);
	Keep(4.2f, Ro(132, -136, 132), Ro(108, 90, 119), 78.f);
}

// ------------------------------------------------------------------ the lobby: the board hangs on the inside of the front wall, by the door. The cars stand along the lot beside it

/** One that has stood there for a while. */
USceneComponent* FWRStopC::Parked(const TCHAR* Id, double Near, double Right, float Yaw)
{
	USceneComponent* G = D.AddSeqVehicle(bReal, Id, Here(Near, Right), Yaw, FLinearColor(0.2f, 0.2f, 0.19f), 0.f);
	if (!G) { return nullptr; }
	const FLinearColor White(0.7f, 0.76f, 0.84f);
	D.AddShape(G, D.Sphere, FVector(-48, 0, 172), FRotator(0, 3, 0), FVector(3.3f, 1.66f, 0.42f), White); D.AddShape(G, D.Sphere, FVector(178, 0, 108), FRotator(6, 0, 0), FVector(1.3f, 1.6f, 0.3f), White); D.AddShape(G, D.Sphere, FVector(0, 0, 4), FRotator::ZeroRotator, FVector(5.4f, 2.5f, 0.6f), White);
	return G;
}

void FWRStopC::KeysSet()
{
	const FLinearColor Wall(0.24f, 0.2f, 0.15f), Trim(0.07f, 0.05f, 0.035f), White(0.7f, 0.76f, 0.84f), Tile(0.13f, 0.13f, 0.125f);
	USceneComponent* G = Part(TEXT("lobby"), Site);
	// X: away from whoever comes; the front wall stands at -140
	const auto B = [&](double Near, double Right, double High, const FVector& Size, const FLinearColor& Col) { D.Box(G, FVector(-Near, Right, High), Size, Col); };
	B(-60, 70, 3, FVector(400, 510, 6), Tile); B(-60, 70, 272, FVector(440, 560, 10), Wall * 0.8f); B(-60, 70, 290, FVector(450, 570, 26), White);
	B(140, -52, 135, FVector(12, 254, 270), Wall); B(140, 120, 239, FVector(12, 90, 62), Wall); B(140, 173, 135, FVector(12, 16, 270), Wall); B(140, 252, 45, FVector(12, 142, 90), Wall); B(140, 252, 240, FVector(12, 142, 60), Wall);
	B(-262, 70, 135, FVector(12, 510, 270), Wall); B(-60, -186, 135, FVector(400, 12, 270), Wall); B(-60, 326, 135, FVector(400, 12, 270), Wall);
	for (const double R : { 183., 252., 320. }) { B(140, R, 150, FVector(9, 5, 120), Trim); } for (const double Z : { 91., 209. }) { B(140, 252, Z, FVector(15, 142, 5), Trim); }
	for (const double R : { 73., 167. }) { B(140, R, 104, FVector(16, 5, 208), Trim); }
	// two machines at the back, dark, and a row of chairs screwed to each other
	for (int32 i = 0; i < 2; ++i) { B(-222, 60 + 96 * i, 96, FVector(66, 84, 184), i ? FLinearColor(0.02f, 0.04f, 0.1f) : FLinearColor(0.13f, 0.014f, 0.012f)); B(-187, 50 + 96 * i, 112, FVector(2, 54, 120), FLinearColor(0.012f, 0.014f, 0.018f)); }
	for (int32 i = 0; i < 4; ++i) { B(-150 + 52 * i, 300, 44, FVector(44, 42, 4), FLinearColor(0.2f, 0.07f, 0.02f)); B(-150 + 52 * i, 317, 66, FVector(44, 4, 38), FLinearColor(0.2f, 0.07f, 0.02f)); } B(-72, 300, 22, FVector(206, 6, 40), StTin);
	// the board. Forty hooks, and on every one of them a set of keys and a tag
	USceneComponent* Plate = D.AddGroup(G, FVector(-132, -50, 142)); D.SeqNamed.Add(TEXT("plate"), Plate);
	D.Box(Plate, FVector(0, 0, 0), FVector(3, 186, 118), FLinearColor(0.3f, 0.2f, 0.1f)); D.Box(Plate, FVector(2, 0, 64), FVector(3, 186, 4), Trim); D.Box(Plate, FVector(2, 0, -64), FVector(3, 186, 4), Trim);
	USceneComponent* All = D.AddGroup(Plate, FVector::ZeroVector); D.SeqNamed.Add(TEXT("keys"), All);
	for (int32 r = 0; r < 4; ++r)
	{
		for (int32 k = 0; k < 10; ++k)
		{
			const FVector P(2.2, -81 + 18 * k, 46 - 28 * r);
			D.AddShape(Plate, D.Cylinder, P + FVector(2, 0, 3), FRotator(80, 0, 0), FVector(0.012f, 0.012f, 0.05f), StTin);
			USceneComponent* Key = D.AddGroup(All, P + FVector(3, 0, 0));
			D.AddShape(Key, D.Cylinder, FVector(0, -2.4f, -4), FRotator(90, 0, 0), FVector(0.034f, 0.034f, 0.008f), (r + k) % 3 ? MoDark : ScBrass); D.Box(Key, FVector(0, -2.6f, -9), FVector(0.5f, 1.4f, 7), k % 2 ? ScBrass : FLinearColor(0.4f, 0.4f, 0.4f));
			// the tag turns about its string
			USceneComponent* Tag = D.AddGroup(Key, FVector(1, 2.6f, -1), FRotator(0, ((r * 7 + k * 5) % 9) * 2.f - 8.f, 0)); D.SeqNamed.Add(FString::Printf(TEXT("tag%d"), r * 10 + k), Tag);
			D.Box(Tag, FVector(0, 0, -9), FVector(0.4f, 7.4f, 12), StPaper); for (int32 i = 0; i < 2; ++i) { D.Box(Tag, FVector(0.4f, 0, -7.f - 3.f * i), FVector(0.2f, 5.f - i, 0.9f), MoDark); }
			for (int32 i = 0; i < 4; ++i) { D.Box(Tag, FVector(-0.4f, 0, -5.f - 2.4f * i), FVector(0.2f, 5.8f - (i * 2 + k) % 3, 0.9f), FLinearColor(0.02f, 0.03f, 0.16f)); }
		}
	}
	// the door: glass in a frame. Its hinges are on the side of the board
	USceneComponent* Way = D.AddGroup(G, FVector(-140, 76, 0)); D.SeqNamed.Add(TEXT("door"), Way);
	for (const float Y : { 3.f, 85.f }) { D.Box(Way, FVector(0, Y, 104), FVector(5, 7, 204), StTin); } for (const float Z : { 12.f, 100.f, 202.f }) { D.Box(Way, FVector(0, 44, Z), FVector(5, 84, Z > 50 && Z < 150 ? 5 : 14), StTin); } for (const float X : { -6.f, 6.f }) { D.Box(Way, FVector(X, 78, 106), FVector(3, 3, 34), StTin * 1.8f); }
	// one tube is still on
	D.Box(G, FVector(20, 60, 262), FVector(14, 120, 5), FLinearColor(0.72f, 0.86f, 1.f) * 5.f, FRotator::ZeroRotator, true); D.AddPointLight(G, FVector(-10, 40, 236), FLinearColor(0.72f, 0.86f, 1.f), 17.f, 900.f, true); D.AddPointLight(G, FVector(-60, -110, 200), FLinearColor(0.9f, 0.92f, 1.f), 5.f, 420.f, false);
	// the lot
	D.SeqNamed.Add(TEXT("van"), Parked(TEXT("hatchback"), 474, 330, 0.f));
	static const TCHAR* Kind[5] = { TEXT("left"), TEXT("estate"), TEXT("sedan"), TEXT("minibus"), TEXT("suv") };
	for (int32 i = 0; i < 4; ++i) { USceneComponent* A = Parked(Kind[(i + 1) % 5], 900 - 570 * i, 650, i == 3 ? 180.f : 0.f); D.SeqNamed.Add(FString::Printf(TEXT("car%d"), i), A); }
	for (int32 i = 0; i < 3; ++i) { Parked(Kind[(i * 2) % 5], 260 - 615 * i, -716, i % 2 ? 180.f : 0.f); }
	D.AddPointLight(D.Root, Here(640, 470, 330), ScCold, 42.f, 1500.f, true); D.AddPointLight(D.Root, Here(-420, 450, 330), ScCold, 16.f, 1200.f, false);
	Light(8.);
}

void FWRStopC::KeyBoard(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	USceneComponent* Keys0 = Part(TEXT("keys")); USceneComponent* Way = Part(TEXT("door")); USceneComponent* Plate = Part(TEXT("plate"));
	if (!Keys0 || !Way || !Plate) { return; }
	const auto Flap = [&](double Near, double Right, bool bFar) { USceneComponent* F = D.AddGroup(D.Root, Here(Near, Right, 0)); D.Box(F, FVector(-46, bFar ? 2 : -2, 74), FVector(92, 5, 66), FLinearColor(0.16f, 0.15f, 0.14f)); D.Box(F, FVector(-60, bFar ? 2 : -2, 128), FVector(62, 4, 5), FLinearColor(0.16f, 0.15f, 0.14f)); D.Box(F, FVector(-91, bFar ? 2 : -2, 118), FVector(4, 4, 24), FLinearColor(0.16f, 0.15f, 0.14f)); return F; };
	/** A car door that is open until T, and then is not. */
	const auto Shuts = [&](USceneComponent* F, float T, float Open) { const FVector A = F->GetComponentLocation(); MoSlide(S, F, T, T + 0.4f, A, A, FRotator(0, Open, 0), FRotator::ZeroRotator); F->SetWorldRotation(FRotator(0, Open, 0)); Sound(T + 0.36f, TEXT("door"), 0.6f); };
	const auto CanAt = [&](USceneComponent* On, const FVector& Where, float Yaw) { USceneComponent* F = D.AddGroup(On, Where, FRotator(0, Yaw, 0)); D.Box(F, FVector(0, 0, 17), FVector(33, 15, 34), StRed); D.Box(F, FVector(0, 0, 40), FVector(22, 2.4f, 2.4f), StRed); for (const float X : { -10.f, 10.f }) { D.Box(F, FVector(X, 0, 37), FVector(2.4f, 2.4f, 6), StRed); } return F; };
	if (ChoiceId == TEXT("search"))
	{
		Show(Keys0, 0.f, false);
		if (Text.Contains(TEXT("empty")))
		{
			S.Length = 12.5f;
			// the last car of the last row. Whoever is at this one has not even looked up yet
			const FVector Last = Here(900, 650);
			USceneComponent* Lamps0 = D.AddGroup(D.Root, Last);
			for (const float Y : { -74.f, 74.f }) { D.AddShape(Lamps0, D.Sphere, FVector(246, Y, 80), FRotator::ZeroRotator, FVector(0.22f), FLinearColor(1.f, 0.93f, 0.8f) * 12.f, true, false); D.AddSpotLight(Lamps0, FVector(256, Y, 80), FRotator(-4, Y > 0 ? 2 : -2, 0), FLinearColor(1.f, 0.93f, 0.8f), 60.f, 2600.f, 32.f, Y > 0); }
			D.AddPointLight(Lamps0, FVector(30, 0, 146), FLinearColor(1.f, 0.76f, 0.5f), 22.f, 300.f, false);
			Later(Lamps0, 2.6f); Sound(2.5f, TEXT("engines"), 0.5f);
			USceneComponent* F = Flap(300, 552, false); Shuts(F, 1.5f, 60.f);
			if (FMoPlayer* P = Put(L, 0.f, Here(418, 484), 50.f, TEXT("hand_on"))) { MoStop(*P, 2.f); MoFace(*P, 4.1f, 160.f, 0.9f); }
			Onlookers(0.f, { Here(590, 456), Here(720, 492), Here(840, 460), Here(900, 510), Here(990, 470) }, Here(340, 560), { L });
			Still(0.f, Here(70, 470, 142), Here(560, 566, 116), 50.f);
			// nobody in it
			if (FMoPlayer* P = Put(L, 5.4f, Here(940, 506), 82.f)) { MoStop(*P, 5.4f); }
			Onlookers(5.4f, { Here(1100, 470), Here(1180, 520), Here(1150, 420), Here(1250, 470), Here(1290, 540) }, Last, { L });
			Keep(5.4f, Here(455, 466, 172), Here(830, 600, 104), 60.f);
			return;
		}
		S.Length = 13.f;
		// one, and the next one
		USceneComponent* F0 = Flap(860, 552, false); Shuts(F0, 1.9f, 62.f);
		Put(L, 0.f, Here(978, 484), 50.f, TEXT("hand_on"));
		Onlookers(0.f, { Here(1090, 470), Here(1170, 530), Here(1190, 440), Here(1280, 490), Here(1330, 550) }, Here(900, 640), { L });
		Still(0.f, Here(640, 474, 144), Here(960, 540, 116), 58.f);
		const FString H = Other();
		USceneComponent* F1 = Flap(300, 552, false); Shuts(F1, 5.1f, 62.f);
		Put(H, 3.3f, Here(418, 484), 50.f, TEXT("hand_on"));
		if (L != H) { Put(L, 3.3f, Here(900, 484), 90.f, TEXT("look_in")); }
		Onlookers(3.3f, { Here(640, 456), Here(740, 500), Here(1060, 480), Here(1190, 500) }, Here(340, 640), { L, H });
		Still(3.3f, Here(92, 520, 138), Here(520, 520, 114), 54.f);
		// what thirty-one cars come to, under the empty hooks
		USceneComponent* Table = D.AddGroup(D.Root, Here(66, -40, 6)); D.Box(Table, FVector(0, 0, 72), FVector(62, 150, 4), FLinearColor(0.3f, 0.29f, 0.27f)); for (const float X : { -26.f, 26.f }) { for (const float Y : { -68.f, 68.f }) { D.Box(Table, FVector(X, Y, 35), FVector(4, 4, 70), StTin); } }
		CanAt(Table, FVector(2, -52, 74), 78.f); CanAt(Table, FVector(-4, -26, 74), 98.f);
		D.Box(Table, FVector(6, 8, 88), FVector(9, 22, 28), FLinearColor(0.75f, 0.36f, 0.02f), FRotator(8, 12, 4)); D.Box(Table, FVector(10.8f, 8.6f, 89), FVector(1, 14, 12), FLinearColor(0.6f, 0.03f, 0.02f), FRotator(8, 12, 4));
		for (int32 i = 0; i < 24; ++i) { D.Box(Table, FVector(4 + 9 * FMath::Sin(i * 2.4f), 46 + 13 * FMath::Cos(i * 1.7f), 75 + 0.35f * i), FVector(7, 1.6f, 0.7f), i % 3 ? FLinearColor(0.4f, 0.4f, 0.4f) : ScBrass, FRotator(9 * (i % 3) - 9, 47.f * i, 0)); if (i % 4 == 0) { D.Box(Table, FVector(9 + 7 * FMath::Cos(i * 1.f), 46 + 14 * FMath::Sin(i * 1.4f), 77 + 0.3f * i), FVector(11, 7, 0.5f), StPaper, FRotator(8, 33.f * i, 6)); } }
		Later(Table, 6.6f);
		if (FMoPlayer* P = Put(L, 6.6f, Here(20, 74), 236.f, TEXT("warm_hands"))) { (void)P; }
		Onlookers(6.6f, { Here(100, 100), Here(-30, 150), Here(40, 190), Here(85, 202), Here(41, 241) }, Here(66, -20), { L });
		Keep(6.6f, Here(-170, -156, 152), Here(80, 24, 116), 64.f);
		return;
	}
	if (ChoiceId == TEXT("tags"))
	{
		S.Length = 12.5f;
		const auto Turns = [&](int32 i, float T) { USceneComponent* A = Part(*FString::Printf(TEXT("tag%d"), i)); if (A) { const FVector P = A->GetComponentLocation(); const float Y = (float)A->GetComponentRotation().Yaw; MoSlide(S, A, T, T + 0.45f, P, P, FRotator(0, Y, 0), FRotator(0, Y + 180.f, 0)); } };
		// a corner between two fingers, and over with it; then the one beside it
		const FVector T24 = Part(TEXT("tag24")) ? Part(TEXT("tag24"))->GetComponentLocation() : Here(127, -56);
		Reach(L, 0.f, FVector(T24.X, T24.Y, O.Z), 180.f, TEXT("keys_turn"), 39., 9.);
		Turns(24, 0.9f); Turns(23, 3.2f);
		Onlookers(0.f, { Here(40, 170), Here(-30, 120), Here(90, 210), Here(-70, 200), Here(-90, 90) }, Here(130, -40), { L });
		Still(0.f, Here(92, 8, 140), Here(126, -62, 117), 42.f);
		// the red van, with its back open: what somebody did not want to go to waste
		USceneComponent* Tail = D.AddGroup(D.Root, Here(728, 330, 0)); // the back of it, seen from outside
		D.Box(Tail, FVector(-6, 0, 186), FVector(96, 150, 5), FLinearColor(0.2f, 0.03f, 0.025f), FRotator(12, 0, 0)); D.Box(Tail, FVector(4, 0, 118), FVector(2, 140, 104), FLinearColor(0.07f, 0.045f, 0.03f)); D.Box(Tail, FVector(-16, 73, 118), FVector(44, 4, 116), FLinearColor(0.2f, 0.03f, 0.025f)); D.Box(Tail, FVector(-16, 0, 175), FVector(44, 150, 5), FLinearColor(0.2f, 0.03f, 0.025f)); D.Box(Tail, FVector(-12, 20, 171), FVector(6, 30, 2), MoWarm * 6.f, FRotator::ZeroRotator, true); // its own lamp still works
		D.Box(Tail, FVector(-16, 0, 60), FVector(46, 150, 6), StTin * 0.6f); D.AddPointLight(Tail, FVector(-20, 20, 158), MoWarm, 12.f, 420.f, false);
		USceneComponent* Box0 = D.AddGroup(Tail, FVector(-16, 42, 63)); D.Box(Box0, FVector(0, 0, 13), FVector(36, 46, 26), FLinearColor(0.24f, 0.15f, 0.075f)); for (int32 i = 0; i < 6; ++i) { Tin(Box0, FVector(-9 + 18 * (i % 2), -14 + 14 * (i / 2), 29), i, true); }
		TArray<USceneComponent*> Cans; for (int32 i = 0; i < 3; ++i) { USceneComponent* A = D.AddGroup(Tail, FVector(-22, -8 - 15 * i, 63)); Tin(A, FVector(0, 0, 6), i, true); Tin(A, FVector(0, 0, 17), i + 1, true); Cans.Add(A); }
		Later(Tail, 5.2f);
		for (int32 i = 0; i < 2; ++i) { Small(Cans[2 - i], 6.1f + 2.75f * i, false); }
		Reach(L, 5.2f, Here(752, 306), 90.f, TEXT("take_out"), 56., 8., 0.8f);
		if (L != You) { if (FMoPlayer* P = Put(You, 5.2f, Here(850, 306), 48.f, TEXT("coats"))) { D.HoldProp(P, FMoProp::Crate, 5.2f); } }
		Onlookers(5.2f, { Here(800, 218), Here(880, 240), Here(690, 190), Here(760, 180) }, Here(716, 330), { L, You });
		Keep(5.2f, Here(1010, 494, 146), Here(748, 296, 124), 64.f);
		return;
	}
	if (ChoiceId == TEXT("siphon"))
	{
		S.Length = 11.5f;
		// behind the building: two trucks side by side, and a gap between them
		const FVector Gap = Here(-1500, 145);
		D.AddSeqVehicle(bReal, TEXT("lorry"), Gap + FVector(0, 190, 0), 0.f, FLinearColor(0.1f, 0.14f, 0.22f), 0.f); D.AddSeqVehicle(bReal, TEXT("armytruck"), Gap + FVector(60, -200, 0), 0.f, FLinearColor(0.05f, 0.06f, 0.035f), 0.f);
		D.AddPointLight(D.Root, Gap + FVector(-420, 0, 260), ScCold, 24.f, 1300.f, true); D.AddPointLight(D.Root, Gap + FVector(-60, -30, 150), MoWarm, 5.f, 420.f, false);
		const FVector Tank = Gap + FVector(0, 66, 74);
		D.AddShape(D.Root, D.Cylinder, Tank + FVector(0, 26, -14), FRotator(90, 0, 0), FVector(0.56f, 0.56f, 1.1f), StTin); D.AddShape(D.Root, D.Cylinder, Tank + FVector(0, -2, 0), FRotator(0, 0, 90), FVector(0.12f, 0.12f, 0.06f), MoDark);
		USceneComponent* Can1 = CanAt(D.Root, Gap + FVector(-52, 40, 0), 70.f); USceneComponent* Can2 = CanAt(D.Root, Gap + FVector(50, 44, 0), 100.f); (void)Can1;
		// the hose: out of the tank and down, first into this one, then into that one
		const auto Hose = [&](double To) { USceneComponent* G = D.AddGroup(D.Root, Tank); const FVector A(0, -8, 2), B(To * 0.5, -22, 12), E(To, -26, -34); for (int32 i = 0; i < 24; ++i) { const double U = i / 23.; const FVector P = A * ((1 - U) * (1 - U)) + B * (2 * U * (1 - U)) * 1.6 + E * (U * U); D.AddShape(G, D.Sphere, P, FRotator::ZeroRotator, FVector(0.05f, 0.05f, 0.07f), FLinearColor(0.35f, 0.3f, 0.12f), false, false); } return G; };
		USceneComponent* H1 = Hose(-46.); USceneComponent* H2 = Hose(44.);
		Show(H1, 2.8f, false); Later(H2, 2.8f); Show(H2, 5.2f, false); Sound(2.8f, TEXT("mo_pat"), 0.4f);
		Put(L, 0.f, Gap + FVector(2, 18, 0), 90.f, TEXT("kneel_work"));
		Onlookers(0.f, { Gap + FVector(-350, 0, 0), Gap + FVector(-420, -40, 0), Gap + FVector(-430, 40, 0), Gap + FVector(-500, 0, 0), Gap + FVector(-570, -20, 0) }, Gap, { L });
		Still(0.f, Gap + FVector(-216, -62, 112), Gap + FVector(4, 34, 66), 54.f);
		// both full, and the hose rolled up
		Show(Can2, 5.2f, false);
		USceneComponent* Full = CanAt(D.Root, Gap + FVector(-70, -14, 0), 20.f); Later(Full, 5.2f);
		USceneComponent* Coil = D.AddGroup(D.Root, Gap + FVector(-34, -40, 20), FRotator(0, 20, 0)); // it leans against the can
		for (int32 i = 0; i < 48; ++i) { const float A = FMath::DegreesToRadians(15.f * i), Wide = 17.f + 1.6f * (i / 24); D.AddShape(Coil, D.Cylinder, FVector(1.5f * (i / 24) - 0.18f * Wide * FMath::Cos(A), Wide * FMath::Sin(A), Wide * FMath::Cos(A)), FRotator(0, 0, 90 - 15.f * i), FVector(0.026f, 0.026f, 0.055f), FLinearColor(0.35f, 0.3f, 0.12f), false, false); }
		Later(Coil, 5.2f); Show(Can1, 5.2f, false);
		if (FMoPlayer* P = Put(L, 5.2f, Gap + FVector(26, 24, 0), -62.f)) { MoStop(*P, 5.2f); D.HoldProp(P, FMoProp::Can, 5.2f); MoFace(*P, 6.8f, -96.f, 1.2f); }
		Onlookers(5.2f, { Gap + FVector(-150, 0, 0), Gap + FVector(-240, -30, 0), Gap + FVector(-210, 34, 0), Gap + FVector(-330, 10, 0), Gap + FVector(-400, -20, 0) }, Gap + FVector(-90, 130, 0), { L });
		Later(D.AddPointLight(D.Root, Gap + FVector(190, -70, 190), MoWarm, 8.f, 520.f, true), 5.2f);
		Keep(5.2f, Gap + FVector(320, -40, 130), Gap + FVector(-20, 8, 102), 70.f);
		return;
	}
	// it stays as it is, and the door is pulled shut
	S.Length = 11.5f;
	const FVector Hinge = Way->GetComponentLocation();
	MoSlide(S, Way, 1.7f, 2.7f, Hinge, Hinge, FRotator(0, 74, 0), FRotator(0, 10, 0)); Way->SetWorldRotation(FRotator(0, 74, 0));
	if (FMoPlayer* P = Put(You, 0.f, Here(222, 176), -32.f, TEXT("hand_on"))) { (void)P; }
	Onlookers(0.f, { Here(270, 90), Here(330, 140), Here(300, 40), Here(380, 80), Here(420, 150) }, Here(140, 60), { You });
	Still(0.f, Here(30, 24, 148), Here(200, 124, 128), 70.f);
	// from in there: every hook full, and them on the other side of the glass
	MoSlide(S, Way, 5.6f, 6.4f, Hinge, Hinge, FRotator(0, 34, 0), FRotator::ZeroRotator); Sound(6.36f, TEXT("door"), 0.8f);
	if (FMoPlayer* P = Put(You, 5.2f, Here(222, 128), 0.f)) { MoStop(*P, 5.2f); MoGo(*P, 7.6f, { MoFlat(Here(330, 110)), MoFlat(Here(860, 60)) }, 86.f); }
	{ TArray<FString> All = Party; for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = Put(All[i], 5.2f, Here(300 + 60 * i, 60 + 40 * (i % 3)), 180.f)) { MoGo(*P, 5.3f + 0.3f * i, { MoFlat(Here(900 + 80 * i, 60 + 40 * (i % 3))) }, 82.f + 5.f * (i % 3)); } } }
	Keep(5.2f, Here(-136, 16, 150), Here(140, 26, 130), 68.f);
}

// ------------------------------------------------------------------ the map: a wall of planks by the road with a roof over it, and what a hundred people have put on it

/** A scrap of paper on the map, with so many lines on it. */
USceneComponent* FWRStopC::Scrap(USceneComponent* On, const FVector& Where, float Roll, float Wide, float High, int32 Lines)
{
	USceneComponent* G = D.AddGroup(On, Where, FRotator(0, 0, Roll));
	D.Box(G, FVector::ZeroVector, FVector(0.4f, Wide, High), StPaper);
	for (int32 i = 0; i < Lines; ++i) { D.Box(G, FVector(-0.35f, Wide * 0.05f * ((i * 3) % 3 - 1), High * 0.5f - High * (i + 0.8f) / (Lines + 0.6f)), FVector(0.3f, Wide * (0.8f - 0.12f * (i % 3)), FMath::Min(1.f, High * 0.09f)), MoDark); }
	return G;
}

void FWRStopC::PinsSet()
{
	USceneComponent* G = Part(TEXT("wall"), Site);
	D.Box(G, FVector(6, 0, 132), FVector(8, 330, 232), StPlank * 1.3f); for (int32 i = 0; i < 8; ++i) { D.Box(G, FVector(1.6f, 0, 32 + 29 * i), FVector(1, 330, 1.6f), StPlank * 0.35f); }
	for (const float Y : { -168.f, 168.f }) { D.Box(G, FVector(6, Y, 128), FVector(16, 14, 256), StPlank); }
	D.Box(G, FVector(-14, 0, 262), FVector(150, 380, 6), StPlank, FRotator(9, 0, 0)); D.Box(G, FVector(-14, 0, 273), FVector(146, 374, 17), FLinearColor(0.7f, 0.76f, 0.84f), FRotator(9, 0, 0));
	D.Box(G, FVector(-9, 0, 74), FVector(24, 250, 4), StPlank * 1.6f); // the ledge
	D.Box(G, FVector(1.2f, 0, 148), FVector(1, 238, 134), StPlank * 2.6f); // the planks behind it have never seen the weather
	USceneComponent* Tin0 = D.AddGroup(G, FVector(-11, 78, 76)); D.Box(Tin0, FVector(0, 0, 2.5f), FVector(14, 20, 5), StTin); for (int32 i = 0; i < 12; ++i) { D.AddShape(Tin0, D.Sphere, FVector(-4 + 4 * (i % 3), -7 + 4.4f * (i / 3), 6), FRotator::ZeroRotator, FVector(0.028f), i % 3 ? StRed * 1.6f : FLinearColor(0.7f, 0.6f, 0.05f), false, false); }
	// the map in its frame, with everything that is stuck to it
	USceneComponent* Map0 = D.AddGroup(G, FVector(-2, 0, 148)); D.SeqNamed.Add(TEXT("map"), Map0);
	D.Box(Map0, FVector::ZeroVector, FVector(2, 232, 128), FLinearColor(0.36f, 0.4f, 0.34f)); D.Box(Map0, FVector(-1.1f, 84, 26), FVector(0.4f, 64, 76), FLinearColor(0.16f, 0.28f, 0.36f), FRotator(0, 0, 8)); // the sea
	for (const float Y : { -118.f, 118.f }) { D.Box(Map0, FVector(-1, Y, 0), FVector(6, 5, 137), StTin * 1.3f); } for (const float Z : { -66.f, 66.f }) { D.Box(Map0, FVector(-1, 0, Z), FVector(6, 241, 5), StTin * 1.3f); }
	const auto Line = [&](double Y0, double Z0, double Y1, double Z1, float Wide, const FLinearColor& Col) { const double Dy = Y1 - Y0, Dz = Z1 - Z0; D.Box(Map0, FVector(-1.3, (Y0 + Y1) * 0.5, (Z0 + Z1) * 0.5), FVector(0.4, FMath::Sqrt(Dy * Dy + Dz * Dz) + Wide, Wide), Col, FRotator(0, 0, -FMath::RadiansToDegrees(FMath::Atan2((float)Dz, (float)Dy)))); };
	const FLinearColor Road(0.5f, 0.09f, 0.03f), River(0.08f, 0.2f, 0.4f);
	Line(-114, -44, -66, -30, 2.4f, Road); Line(-66, -30, -14, -34, 2.4f, Road); Line(-14, -34, 22, -6, 2.4f, Road); Line(22, -6, 58, 26, 2.4f, Road); Line(-66, -30, -40, 40, 1.4f, Road); Line(-40, 40, 22, 54, 1.4f, Road); Line(-14, -34, 30, -58, 1.4f, Road); Line(-114, 30, -40, 40, 1.4f, Road);
	Line(-30, 62, -4, 10, 2.f, River); Line(-4, 10, -12, -60, 2.f, River);
	// cracks in the plastic
	for (int32 i = 0; i < 5; ++i) { D.Box(Map0, FVector(-2.6f, -78 + 9 * (i % 3), 30 - 8 * i), FVector(0.3f, 0.6f, 42 - 5 * i), FLinearColor(0.75f, 0.8f, 0.85f), FRotator(0, 0, 38.f * i - 70)); }
	// thin along the way, and thicker the nearer it gets to the coast
	const auto Pin = [&](USceneComponent* On, const FVector& P, int32 i) { static const FLinearColor Head[4] = { FLinearColor(0.7f, 0.03f, 0.02f), FLinearColor(0.75f, 0.6f, 0.05f), FLinearColor(0.05f, 0.18f, 0.55f), FLinearColor(0.75f, 0.75f, 0.72f) }; D.AddShape(On, D.Sphere, P, FRotator::ZeroRotator, FVector(0.032f), Head[i % 4], false, false); };
	for (int32 i = 0; i < 34; ++i)
	{
		const bool bPort = i > 11; const float A = i * 2.4f, R = 3.4f * FMath::Sqrt((float)(i - 11));
		const FVector P = bPort ? FVector(-3.4, 58 + R * 1.5f * FMath::Cos(A), 26 + R * 1.2f * FMath::Sin(A)) : FVector(-3.4, -100 + 14 * i + 6 * FMath::Sin(A), -36 + 5 * FMath::Cos(A * 1.7f) + (i > 7 ? 9 * (i - 7) : 0));
		if (i % 2 || !bPort) { Scrap(Map0, P + FVector(1.2f - 0.02f * i, 1, -6), 17.f * FMath::Sin(A * 3), 10.f + i % 4, 7.f + i % 3, 2); }
		Pin(Map0, P, i);
	}
	for (int32 i = 0; i < 6; ++i) { Pin(Map0, FVector(-3.4, -11 + 3.6 * (i % 3), -32 + 4.4 * (i / 3)), 0); } // six of them where the road crosses the river
	// three in one handwriting, beside each other
	for (int32 i = 0; i < 3; ++i) { USceneComponent* A = D.AddGroup(Map0, FVector(-3.2f, -94 + 23 * i, 34)); D.SeqNamed.Add(FString::Printf(TEXT("ruth%d"), i), A); Scrap(A, FVector(0, 0, -13), 3.f * i - 3, 19, 26, 5); D.AddShape(A, D.Sphere, FVector(-1, 0, -2), FRotator::ZeroRotator, FVector(0.032f), FLinearColor(0.75f, 0.75f, 0.72f), false, false); }
	// behind the wall: water, for somebody who has not come for it
	USceneComponent* Hid = Part(TEXT("hid"), Here(-68, 6, 0)); D.Box(Hid, FVector(0, 0, 21), FVector(48, 112, 42), StPlank * 1.5f); for (const float Y : { -56.f, 56.f }) { D.Box(Hid, FVector(0, Y, 48), FVector(48, 3, 22), StPlank * 1.8f); } for (const float X : { -24.f, 24.f }) { D.Box(Hid, FVector(X, 0, 46), FVector(3, 112, 12), StPlank * 1.8f); }
	// a lamp under the roof, on a panel of its own
	D.AddShape(G, D.Sphere, FVector(-62, -30, 250), FRotator::ZeroRotator, FVector(0.1f), FLinearColor(1.f, 0.82f, 0.56f) * 8.f, true, false); D.AddPointLight(G, FVector(-92, -20, 236), FLinearColor(1.f, 0.82f, 0.56f), 15.f, 900.f, true);
	D.AddPointLight(D.Root, Here(-260, -120, 240), ScCold, 9.f, 800.f, true);
	Light(8.);
}

void FWRStopC::Pins(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	USceneComponent* Map0 = Part(TEXT("map")); USceneComponent* Hid = Part(TEXT("hid"));
	if (!Map0 || !Hid) { return; }
	const auto Jug = [&](USceneComponent* On, const FVector& Where) { USceneComponent* G = D.AddGroup(On, Where); D.AddShape(G, D.Cylinder, FVector(0, 0, 13), FRotator::ZeroRotator, FVector(0.18f, 0.18f, 0.26f), FLinearColor(0.22f, 0.36f, 0.46f)); D.AddShape(G, D.Sphere, FVector(0, 0, 26), FRotator::ZeroRotator, FVector(0.17f, 0.17f, 0.1f), FLinearColor(0.22f, 0.36f, 0.46f)); D.AddShape(G, D.Cylinder, FVector(0, 0, 32), FRotator::ZeroRotator, FVector(0.055f, 0.055f, 0.05f), FLinearColor(0.06f, 0.14f, 0.4f)); return G; };
	const TArray<FVector> Round = { Here(116, 118), Here(150, 40), Here(180, 170), Here(200, 90), Here(120, 220) };
	if (ChoiceId == TEXT("sign_in"))
	{
		S.Length = 12.f;
		// the paper first, then the pin
		const int32 Many = FMath::Min(Party.Num() + 1, 6);
		USceneComponent* Ours = D.AddGroup(D.Root, Here(6.4, 4, 156)); Scrap(Ours, FVector::ZeroVector, -3.f, 20, 26, Many);
		USceneComponent* Head = D.AddGroup(D.Root, Here(8, 4, 167)); D.AddShape(Head, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.045f), FLinearColor(0.85f, 0.03f, 0.02f), false, false);
		Small(Ours, 1.f, true); Small(Head, 2.7f, true); Sound(2.7f, TEXT("click"), 0.7f);
		Reach(You, 0.f, Here(9, 9), 0.f, TEXT("palm_high"), 46., 16.);
		Onlookers(0.f, Round, Here(0, 0), { You });
		Still(0.f, Here(74, 104, 166), Here(12, 0, 157), 50.f);
		// they stand and look at it for a while
		Put(You, 5.f, Here(98, 104), -46.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoStop(*P, 5.f); }
		Onlookers(5.f, { Here(64, 158), Here(150, 146), Here(112, 206), Here(186, 190), Here(60, 230) }, Here(6, 4), { You });
		Keep(5.f, Here(66, -92, 158), Here(46, 20, 150), 66.f);
		return;
	}
	if (ChoiceId == TEXT("trail"))
	{
		S.Length = 13.f;
		// a ring in pencil round six pins
		USceneComponent* Ring0[2]; for (int32 h = 0; h < 2; ++h) { Ring0[h] = D.AddGroup(D.Root, Here(6.6, -7.4, 118)); for (int32 i = 0; i < 9; ++i) { const float A = FMath::DegreesToRadians(180.f * h + 20.f * i); D.Box(Ring0[h], FVector(0, 11 * FMath::Sin(A), 9 * FMath::Cos(A)), FVector(0.4f, 4.4f, 1.1f), MoDark, FRotator(0, 0, FMath::RadiansToDegrees(A) * 1.f)); } Small(Ring0[h], h ? 2.9f : 1.5f, true); }
		Reach(L, 0.f, Here(9, 0), 0.f, TEXT("write_on"), 38., 7., 0.8f);
		Onlookers(0.f, { Here(70, 96), Here(130, 60), Here(120, 150), Here(180, 110), Here(170, 190) }, Here(0, 0), { L });
		Still(0.f, Here(38, -84, 134), Here(8, -2, 119), 44.f);
		// the bridge itself
		const FVector Br = Here(-1500, 210);
		USceneComponent* Span = D.AddGroup(D.Root, Br); const FLinearColor Stone(0.2f, 0.2f, 0.19f);
		D.Box(Span, FVector(60, 0, 240), FVector(420, 1100, 44), Stone); D.Box(Span, FVector(-148, 0, 284), FVector(12, 1100, 50), Stone * 1.2f); D.Box(Span, FVector(-150, 0, 314), FVector(34, 1100, 14), FLinearColor(0.7f, 0.76f, 0.84f));
		for (const float Y : { -1.f, 1.f }) { D.Box(Span, FVector(60, Y * 330, 120), FVector(400, 90, 250), Stone * 0.8f); D.AddShape(Span, D.Sphere, FVector(-190, Y * 330, 0), FRotator::ZeroRotator, FVector(3.f, 2.6f, 1.4f), FLinearColor(0.7f, 0.76f, 0.84f)); } D.Box(Span, FVector(260, 0, 120), FVector(20, 600, 250), Stone * 0.35f);
		D.Box(Span, FVector(60, 0, 1), FVector(380, 560, 3), StEarth * 2.f); // no snow has ever come in here
		for (int32 i = 0; i < 4; ++i) { D.Box(Span, FVector(-110 + 100 * i, 0, 204), FVector(9, 1100, 28), ScIron * 2.f); D.Box(Span, FVector(-110 + 100 * i, 0, 191), FVector(26, 1100, 4), ScIron * 2.6f); } // what holds it up
		D.Box(Span, FVector(-60, -640, 2), FVector(1700, 380, 4), FLinearColor(0.05f, 0.075f, 0.1f)); // the river
		static const FLinearColor Hide[5] = { FLinearColor(0.16f, 0.07f, 0.03f), FLinearColor(0.03f, 0.05f, 0.1f), FLinearColor(0.13f, 0.12f, 0.1f), FLinearColor(0.22f, 0.03f, 0.03f), FLinearColor(0.04f, 0.08f, 0.05f) };
		const auto Case0 = [&](double X, double Y, double Z, float Yaw, int32 i, float High = 26.f) { USceneComponent* A = D.AddGroup(Span, FVector(X, Y, Z), FRotator(0, Yaw, 0)); D.Box(A, FVector(0, 0, High * 0.5f), FVector(46, 72, High), Hide[i % 5]); D.Box(A, FVector(-24, 0, High * 0.5f), FVector(3, 16, 4), MoDark); for (const float Y0 : { -22.f, 22.f }) { D.Box(A, FVector(0, Y0, High * 0.5f), FVector(47, 5, High + 1), Hide[i % 5] * 0.5f); } return A; };
		Case0(0, 0, 0, 4, 0); Case0(2, 2, 27, -5, 1, 22); Case0(26, 92, 0, 8, 2); Case0(24, 90, 27, -3, 3); Case0(26, 92, 54, 5, 4); Case0(22, 94, 81, 12, 0, 20); Case0(30, -96, 0, -6, 4); Case0(28, -94, 27, 9, 2); Case0(60, 176, 0, 14, 1); Case0(60, 174, 27, 4, 3);
		// the top one, with its lid
		USceneComponent* Top = D.AddGroup(Span, FVector(2, 2, 49.5f)); D.Box(Top, FVector(0, 0, 1), FVector(44, 70, 2), StPaper * 0.6f); for (int32 i = 0; i < 6; ++i) { Tin(Top, FVector(-12 + 12 * (i % 3), -24 + 15 * (i / 3), 7), i, true); } D.Box(Top, FVector(4, 20, 6), FVector(20, 26, 10), FLinearColor(0.7f, 0.7f, 0.68f)); D.Box(Top, FVector(4, 20, 11.2f), FVector(5, 14, 0.6f), StRed); D.Box(Top, FVector(4, 20, 11.3f), FVector(14, 5, 0.6f), StRed);
		USceneComponent* Lid = D.AddGroup(Span, FVector(25, 2, 50)); D.Box(Lid, FVector(-23, 0, 8), FVector(46, 72, 14), Hide[1]);
		Later(Span, 5.f);
		const FVector LidAt = Lid->GetComponentLocation(); MoSlide(S, Lid, 6.6f, 7.5f, LidAt, LidAt, FRotator::ZeroRotator, FRotator(-104, 0, 0)); Sound(6.6f, TEXT("click"), 0.6f);
		D.AddPointLight(Span, FVector(-60, -60, 196), MoWarm, 22.f, 800.f, true); D.AddPointLight(Span, FVector(-420, -120, 260), ScCold, 15.f, 1200.f, true);
		D.AddTracks({ Br + FVector(-900, -200, 0), Br + FVector(-420, -110, 0), Br + FVector(-120, -46, 0) });
		Put(L, 5.f, Br + FVector(6, -47, 0), 84.f, TEXT("kneel_work"));
		Onlookers(5.f, { Br + FVector(-60, 180, 0), Br + FVector(-40, -190, 0), Br + FVector(80, -190, 0), Br + FVector(-130, 236, 0), Br + FVector(120, -130, 0) }, Br, { L });
		Keep(5.f, Br + FVector(-520, 130, 112), Br + FVector(20, -20, 146), 74.f);
		return;
	}
	if (ChoiceId == TEXT("notes"))
	{
		S.Length = 12.5f;
		// the last of the three is folded up. There is more on the back of it
		USceneComponent* Third = Part(TEXT("ruth2"));
		if (Third) { const FVector A = Third->GetComponentLocation(); MoSlide(S, Third, 2.2f, 3.f, A, A, FRotator::ZeroRotator, FRotator(-128, 0, 0)); USceneComponent* Under = D.AddGroup(D.Root, A + FVector(-0.2, 0, -14)); Scrap(Under, FVector(0.8f, 0, 0), 2, 18, 24, 2); D.Box(Under, FVector(0.2f, 0, -6), FVector(0.4f, 12, 1.6f), StRed); D.Box(Under, FVector(0.2f, 5, -6), FVector(0.4f, 6, 1.6f), StRed, FRotator(0, 0, 42)); Small(Under, 2.2f, true); }
		Reach(L, 0.f, Here(8, -40), 0.f, TEXT("palm_high"), 46., 16.);
		Onlookers(0.f, { Here(120, -110), Here(160, -20), Here(130, -190), Here(200, -90), Here(190, 60) }, Here(0, -60), { L });
		Still(0.f, Here(70, 52, 168), Here(12, -66, 158), 54.f);
		// round the back of it. One after the other comes out
		TArray<USceneComponent*> Full; for (int32 i = 0; i < 4; ++i) { Full.Add(Jug(Hid, FVector(0, -39 + 26 * i, 42))); }
		const FVector Row = Here(-70, -92, 0); D.Box(D.Root, Row + FVector(0, 0, 14), FVector(40, 58, 28), StPlank * 1.3f);
		for (int32 i = 0; i < 2; ++i) { USceneComponent* A = Jug(D.Root, Row + FVector(0, -14 + 28 * i, 28)); Small(Full[i], 6.6f + 2.5f * i, false); Small(A, 6.9f + 2.5f * i, true); Sound(6.9f + 2.5f * i, TEXT("mo_pat"), 0.4f); }
		Put(You, 4.8f, Here(-22, -14), 0.f, TEXT("kneel_work"));
		if (L != You) { if (FMoPlayer* P = Put(L, 4.8f, Here(-40, 118), 24.f)) { MoStop(*P, 4.8f); MoFace(*P, 6.f, -20.f, 0.9f); } }
		Onlookers(4.8f, { Here(-10, 206), Here(-60, 236), Here(20, -216), Here(-36, -232) }, Here(-68, 0), { You, L });
		D.AddPointLight(Hid, FVector(120, -90, 190), MoWarm, 13.f, 600.f, true);
		Keep(4.8f, Here(-320, -84, 140), Here(-40, 6, 104), 68.f);
		return;
	}
	// it is good metal. They were people's names
	S.Length = 12.f;
	const FVector A0 = Map0->GetComponentLocation();
	const FVector Down0 = Here(38, 0, 66);
	MoSlide(S, Map0, 2.2f, 2.9f, A0, Down0, FRotator::ZeroRotator, FRotator(-22, 0, 0)); Sound(2.1f, TEXT("crash"), 0.4f);
	const auto Loose = [&](float T, int32 Many, bool bFall) { for (int32 i = 0; i < Many; ++i) { const float A = i * 2.4f; USceneComponent* P = Scrap(D.Root, FVector::ZeroVector, 0.f, 13.f + i % 4, 10.f + i % 5, 3); const FVector To = Here(74 + 14 * FMath::Sqrt((float)i) * (0.75f + 0.45f * FMath::Cos(A)), 30 * FMath::Sqrt((float)i) * FMath::Sin(A), 2.5f + 0.1f * i), From = Here(20 + i % 9, -96 + 8.f * ((i * 7) % 25), 110 + 5.f * ((i * 5) % 16)); const FRotator Flat(-90 + 8 * (i % 3) - 8, 41.f * i, 0), Up0(0, 0, 20.f * (i % 5)); if (bFall) { P->SetWorldLocationAndRotation(From, Up0); Small(P, T, true); MoSlide(S, P, T, T + 0.9f + 0.09f * (i % 8), From, To, Up0, Flat); } else { P->SetWorldLocationAndRotation(To, Flat); Small(P, T, true); } } };
	Loose(2.3f, 34, true);
	const FString H = Other();
	Put(You, 0.f, Here(38, -140), 8.f, TEXT("pull_down"));
	if (H != You) { if (FMoPlayer* P = Put(H, 0.f, Here(38, 142), -8.f, TEXT("pull_down"))) { P->Keys.Last().Rate = 0.92f; } } else if (L != You) { Put(L, 0.f, Here(38, 142), -8.f, TEXT("pull_down")); }
	const FString Two = H != You ? H : L;
	Onlookers(0.f, { Here(170, 130), Here(200, 50), Here(220, 190), Here(300, 160), Here(250, 110) }, Here(0, 0), { You, Two });
	Still(0.f, Here(268, -196, 168), Here(20, 4, 124), 66.f);
	// what is left on the floor, and one who has picked one of them up
	Small(Map0, 5.f, false);
	USceneComponent* Metal = D.AddGroup(D.Root, Here(16, -112, 0), FRotator(0, 0, 0)); for (int32 i = 0; i < 4; ++i) { D.Box(Metal, FVector(-4 * i, -22 + 9 * i, i < 2 ? 116 : 66), FVector(5, 5, i < 2 ? 232 : 132), StTin * 1.4f, FRotator(-7, 0, 5 * i - 8)); }
	Later(Metal, 5.f);
	Put(You, 5.f, Here(66, -132), 18.f, TEXT("look_down"));
	if (Two != You) { if (FMoPlayer* P = Put(Two, 5.f, Here(48, 84), 206.f, TEXT("tie_bag"))) { P->Keys.Last().Rate = 0.25f; USceneComponent* One = Scrap(P->Fig.Get(), FVector(41, 0, 104), 0.f, 14, 18, 4); One->SetRelativeRotation(FRotator(-48, 0, 0)); Small(One, 5.f, true); } }
	Onlookers(5.f, { Here(70, 170), Here(20, 200), Here(110, 214), Here(60, 252) }, Here(80, 0), { You, Two });
	Keep(5.f, Here(400, 20, 232), Here(40, 10, 75), 74.f);
}

// ------------------------------------------------------------------ how they begin

void FWRStopC::Intro(const FString& Id)
{
	if (Id == TEXT("s_hunter") || Id == TEXT("s_ham"))
	{
		if (!Indoors()) { S.Length = 1.f; Keep(0.f, O + FVector(300, -640, 142), O + FVector(170, 60, 142), 62.f); return; } // without the room there is only the house, and the text
	}
	if (Id == TEXT("s_hunter"))
	{
		S.Name = TEXT("one boot on");
		S.Length = 12.5f;
		HouseDoor(false); HunterSet(); Lamps(0.f, true);
		const FVector H = HunterAt();
		FMoPlayer* He = D.AddPlayer(bReal, TEXT("hunter"), TEXT("hunter"), TEXT("stranger_male"), H, 180.f, FLinearColor(0.19f, 0.035f, 0.022f), 1.02f);
		MoAct(M, *He, 0.f, TEXT("hunter_reach"), true, 0.f, 0.9f);
		Outside(0.f);
		Still(0.f, Ro(140, 176, 112), Ro(446, -6, 50), 58.f);
		// once more. It has not come any nearer. Then somebody is at the door
		MoPlace(*He, 4.4f, MoFlat(H), 180.f); MoAct(M, *He, 4.4f, TEXT("hunter_reach"), true, 0.f, 1.1f);
		Still(4.4f, Ro(396, -208, 46), Ro(452, 30, 26), 70.f);
		USceneComponent* Front0 = Part(TEXT("front")); const FVector A = Front0->GetComponentLocation();
		MoSlide(S, Front0, 7.f, 7.8f, A, A, FRotator::ZeroRotator, FRotator(0, 104, 0)); Sound(6.9f, TEXT("door"), 0.8f);
		MoPlace(*He, 8.2f, MoFlat(H), 180.f); MoAct(M, *He, 8.2f, TEXT("hunter_down"), true, 0.f);
		Onlookers(8.2f, { Ro(296, -4), Ro(226, -70), Ro(232, 74), Ro(150, -10), Ro(170, 130), Ro(110, -90) }, H);
		Keep(8.2f, Ro(566, -216, 150), Ro(330, 10, 78), 82.f);
		return;
	}
	if (Id == TEXT("s_ham"))
	{
		S.Name = TEXT("the woman at the radio");
		S.Length = 12.f;
		HouseDoor(false); HamSet();
		const FVector H = HamAt();
		FMoPlayer* She = D.AddPlayer(bReal, TEXT("ham"), TEXT("ham"), TEXT("stranger_female"), H, 180.f, FLinearColor(0.16f, 0.14f, 0.2f), 0.96f);
		MoAct(M, *She, 0.f, TEXT("ham_listen"), true, 0.f);
		// what she has on her ears sits on the bone of the head, once she is in her pose
		USceneComponent* Ears = Part(TEXT("ears"), H + FVector(-14, 0, 122), 180.f);
		for (const float Y : { -8.6f, 8.6f }) { D.AddShape(Ears, D.Cylinder, FVector(2, Y, 6), FRotator(0, 0, 90), FVector(0.085f, 0.085f, 0.035f), MoDark); } for (int32 i = 0; i < 7; ++i) { const float A = FMath::DegreesToRadians(-78.f + 26.f * i); D.Box(Ears, FVector(1, 9.6f * FMath::Sin(A), 8 + 11.6f * FMath::Cos(A)), FVector(2.6f, 5.4f, 1.4f), StTin, FRotator(0, 0, 26.f * i - 78.f)); }
		MoCue(S, 0.15f, [E = TWeakObjectPtr<USceneComponent>(Ears), P = TWeakObjectPtr<USkeletalMeshComponent>(She->Base)]()
		{
			if (!E.IsValid() || !P.IsValid()) { return; }
			const float Pitch = (float)E->GetComponentRotation().Pitch - 26.f;
			E->SetWorldLocationAndRotation(P->GetBoneLocation(TEXT("head")), FRotator(Pitch, 180, 0));
			E->AttachToComponent(P.Get(), FAttachmentTransformRules::KeepWorldTransform, TEXT("head"));
		});
		Sound(0.6f, TEXT("static"), 0.4f);
		Outside(0.f);
		Still(0.f, Ro(372, -172, 146), Ro(60, 96, 118), 54.f);
		// she writes it down
		MoPlace(*She, 4.2f, MoFlat(H), 180.f); MoAct(M, *She, 4.2f, TEXT("hall_write"), true, 0.f);
		Outside(4.2f);
		Still(4.2f, Ro(150, -8, 118), Ro(66, 92, 92), 48.f);
		MoPlace(*She, 7.8f, MoFlat(H), 180.f); MoAct(M, *She, 7.8f, TEXT("ham_listen"), true, 0.f, 1.f, true);
		Onlookers(7.8f, { Ro(236, 26), Ro(262, -60), Ro(322, -112), Ro(326, 12), Ro(396, -14), Ro(410, -164) }, H);
		Keep(7.8f, Ro(9, -24, 144), Ro(170, 44, 114), 84.f);
		return;
	}
	if (Id == TEXT("s_keys"))
	{
		S.Name = TEXT("forty sets of keys");
		S.Length = 12.f;
		KeysSet();
		const TArray<FVector> Stood = { Here(70, 74), Here(42, 113), Here(2, 137), Here(-35, 153), Here(104, 153), Here(69, 202) };
		Onlookers(0.f, Stood, Here(130, -40));
		Still(0.f, Here(1060, 130, 214), Here(150, 380, 96), 62.f);
		// they still move a little, from the door
		for (int32 i = 0; i < 40; i += 3) { if (USceneComponent* A = Part(*FString::Printf(TEXT("tag%d"), i))) { const FVector P = A->GetComponentLocation(); const float Y = (float)A->GetComponentRotation().Yaw; MoSlide(S, A, 4.2f + 0.05f * (i % 7), 6.4f, P, P, FRotator(0, Y + 34.f, 0), FRotator(0, Y, 0)); } }
		Still(4.f, Here(30, -122, 148), Here(128, -36, 142), 48.f);
		Keep(7.8f, Here(-150, -156, 154), Here(96, 51, 130), 71.f);
		return;
	}
	S.Name = TEXT("you are here");
	S.Length = 12.f;
	PinsSet();
	Onlookers(0.f, { Here(92, 64), Here(140, 124), Here(96, 176), Here(194, 84), Here(150, 230), Here(220, 170) }, Here(0, 10));
	Still(0.f, Here(560, -440, 142), Here(-40, 40, 132), 46.f);
	Still(4.2f, Here(92, 10, 172), Here(4, 56, 164), 46.f);
	Onlookers(7.8f, { Here(54, 64), Here(92, 90), Here(132, 104), Here(176, 110), Here(200, 60), Here(250, 84) }, Here(0, 10));
	Keep(7.8f, Here(96, -212, 156), Here(76, 50, 134), 68.f);
}

void FWRStopC::Outcome(const FString& Id, const FString& ChoiceId, const FString& Text)
{
	if (Id == TEXT("s_hunter")) { Hunter(ChoiceId, Text); }
	else if (Id == TEXT("s_ham")) { Ham(ChoiceId, Text); }
	else if (Id == TEXT("s_keys")) { KeyBoard(ChoiceId, Text); }
	else { Pins(ChoiceId, Text); }
}
