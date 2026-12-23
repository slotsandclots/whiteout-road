// More of the stops of events_more.json: s_cashier, s_buses, s_phone, s_dryers. Included by WRStops.inl, whose FWRStop has the places, the light and the onlookers. docs/moments.md, "The stops".

namespace
{
	const FLinearColor StSnowy(0.7f, 0.75f, 0.82f), StSteel(0.42f, 0.44f, 0.46f), StBlack(0.006f, 0.006f, 0.007f), StNeon(0.86f, 0.95f, 1.f), StGreen(0.1f, 1.f, 0.35f), StKhaki(0.24f, 0.15f, 0.075f);
}

struct FWRStopA : FWRStop
{
	using FWRStop::FWRStop;
	/** Which of them have scenes of their own. */
	static bool Has(const FString& Id)
	{
		for (const TCHAR* X : { TEXT("s_cashier"), TEXT("s_buses"), TEXT("s_phone"), TEXT("s_dryers") }) { if (Id == X) { return true; } }
		return false;
	}
	void Intro(const FString& Id);
	void Outcome(const FString& Id, const FString& ChoiceId, const FString& Text);

	/** From T on somebody stands this high above the ground: on the floor of a shop, in a bus. */
	void Level(const FString& Who, float T, double High)
	{
		const float To = (float)(O.Z + High);
		if (T <= 0.f) { if (FMoPlayer* P = D.BorrowPlayer(Who)) { P->Z = To; } }
		MoCue(S, T, [Dir = &D, Who, To]() { if (FMoPlayer* P = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr) { P->Z = To; } });
	}
	/** Put(), at the height of the place as well. */
	FMoPlayer* Set(const FString& Who, float T, const FVector& Place, float Yaw, const TCHAR* Act = nullptr, float Rate = 1.f)
	{
		FMoPlayer* P = Put(Who, T, Place, Yaw, Act);
		if (!P) { return nullptr; }
		if (Act) { P->Keys.Last().Rate = Rate; } else { MoStop(*P, T); }
		Level(Who, T, Place.Z - O.Z);
		return P;
	}
	/** Reach(), from a floor this high. */
	FMoPlayer* Hand(const FString& Who, float T, const FVector& To, float Yaw, const TCHAR* Act, double Ahead, double Right, double High, float Rate = 1.f)
	{
		FMoPlayer* P = Reach(Who, T, To, Yaw, Act, Ahead, Right, Rate);
		if (P) { Level(Who, T, High); }
		return P;
	}
	/** Onlookers(), each at the height of their place. */
	void Watch(float T, const TArray<FVector>& Places, const FVector& Look, const TArray<FString>& But = {})
	{
		Onlookers(T, Places, Look, But);
		TArray<FString> All = Party; All.Insert(You, 0);
		int32 n = 0;
		for (const FString& One : All) { if (!But.Contains(One) && n < Places.Num()) { Level(One, T, Places[n++].Z - O.Z); } }
	}
	/** Figures out of seven strokes, the way a till or a gas pump shows them. They face -X, and run to the right. */
	USceneComponent* Digits(USceneComponent* On, const FVector& Where, const FString& What, float Tall, const FLinearColor& Colour, bool bGlow, const FRotator& Turn = FRotator::ZeroRotator)
	{
		static const uint8 Stroke[10] = { 0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F };
		USceneComponent* G = D.AddGroup(On, Where, Turn);
		const float Hi = Tall * 0.5f, Wide = Tall * 0.5f, Fat = Tall * 0.13f;
		float Y = 0.f;
		for (int32 i = 0; i < What.Len(); ++i)
		{
			const TCHAR X = What[i];
			if (X == TEXT('.')) { D.Box(G, FVector(0, Y - Wide * 0.28f, Fat * 0.5f), FVector(0.5f, Fat, Fat), Colour, FRotator::ZeroRotator, bGlow); continue; }
			if (X >= TEXT('0') && X <= TEXT('9'))
			{
				const uint8 On7 = Stroke[X - TEXT('0')];
				const float Mid = Y + Wide * 0.5f;
				const auto Bar = [&](int32 Bit, float AtY, float AtZ, bool bUp) { if (On7 & (1 << Bit)) { D.Box(G, FVector(0, AtY, AtZ), bUp ? FVector(0.5f, Fat, Hi * 0.92f) : FVector(0.5f, Wide, Fat), Colour, FRotator::ZeroRotator, bGlow); } };
				Bar(0, Mid, Tall, false); Bar(1, Y + Wide, Hi * 1.5f, true); Bar(2, Y + Wide, Hi * 0.5f, true); Bar(3, Mid, 0.f, false); Bar(4, Y, Hi * 0.5f, true); Bar(5, Y, Hi * 1.5f, true); Bar(6, Mid, Hi, false);
			}
			Y += Wide * 1.62f;
		}
		return G;
	}

	/** The few capitals that something here is written in. They face -X, and run to the right. */
	void Capitals(USceneComponent* On, const FVector& Where, const FString& What, float Cell, float Step, const FLinearColor& Colour, bool bGlow)
	{
		static const TCHAR* Known = TEXT("LAUNDRY");
		static const uint8 Rows[7][5] = { { 16, 16, 16, 16, 31 }, { 14, 17, 31, 17, 17 }, { 17, 17, 17, 17, 14 }, { 17, 25, 21, 19, 17 }, { 30, 17, 17, 17, 30 }, { 30, 17, 30, 18, 17 }, { 17, 10, 4, 4, 4 } };
		for (int32 i = 0; i < What.Len(); ++i)
		{
			int32 k = 0; while (k < 7 && Known[k] != What[i]) { ++k; }
			if (k > 6) { continue; }
			for (int32 r = 0; r < 5; ++r)
			{
				for (int32 c = 0; c < 5; ++c)
				{
					int32 Run = 0; while (c + Run < 5 && (Rows[k][r] & (16 >> (c + Run)))) { ++Run; }
					if (Run) { D.Box(On, Where + FVector(0, Step * i + Cell * (c + 0.5f * Run), Cell * (4.5f - r)), FVector(0.6f, Cell * Run, Cell * 1.02f), Colour, FRotator::ZeroRotator, bGlow); c += Run; }
				}
			}
		}
	}

	void ShopSet();
	void Cashier(const FString& ChoiceId, const FString& Text);
	FVector Bu(int32 i, double X, double Y, double Z = 0.) const { return O + FVector(1000. + 1120. * i + X, -250. + Y, Z); }
	void BusSet();
	void Doors(int32 i, float T, bool bLoud = true);
	void Buses(const FString& ChoiceId, const FString& Text);
	FVector Ph(double Near, double Right, double High = 0.) const { return O + FVector(900. - Near, 372. + Right, High); }
	void PhoneSet();
	void Receiver(USceneComponent* On);
	void Cord(USceneComponent* First, USceneComponent* Then, float T);
	static void Hang(const TArray<USceneComponent*>& Pieces, const FVector& A, const FVector& B);
	void Ring(float From, float Till, bool bFar);
	void Phone(const FString& ChoiceId, const FString& Text);
	FVector Rm(double Near, double Right, double High = 0.) const { return O + FVector(1290. + Right, -900. + Near, High); }
	void WashSet();
	void AidBox(USceneComponent* On);
	void Spin(float Till);
	void Dryers(const FString& ChoiceId, const FString& Text);
	USceneComponent* Blanket(USceneComponent* On, const FVector& Where, int32 i, bool bLoose);
};

// ------------------------------------------------------------------ the cashier: a small shop with its front to the car. Its floor is 16 above the snow

void FWRStopA::ShopSet()
{
	const FLinearColor Wall(0.42f, 0.42f, 0.38f), Red(0.4f, 0.03f, 0.02f);
	USceneComponent* G = Part(TEXT("shop"), Site);
	D.Box(G, FVector(86, 95, 8), FVector(436, 480, 16), FLinearColor(0.3f, 0.31f, 0.31f));
	D.Box(G, FVector(306, 95, 145), FVector(8, 480, 270), Wall); D.Box(G, FVector(86, -143, 145), FVector(436, 8, 270), Wall); D.Box(G, FVector(86, 334, 145), FVector(436, 8, 270), Wall);
	D.Box(G, FVector(86, 95, 284), FVector(450, 500, 10), FLinearColor(0.5f, 0.5f, 0.48f)); D.Box(G, FVector(86, 95, 298), FVector(440, 490, 18), StSnowy);
	// the front: glass with a low wall under it, and the door on the right
	D.Box(G, FVector(-130, 2, 38), FVector(8, 292, 44), Red); D.Box(G, FVector(-130, 294, 38), FVector(8, 80, 44), Red);
	for (const float Y : { -143.f, 4.f, 150.f, 254.f, 334.f }) { D.Box(G, FVector(-130, Y, 150), FVector(7, 6, 268), StSteel * 0.5f); }
	D.Box(G, FVector(-138, 95, 262), FVector(14, 494, 46), Red); D.Box(G, FVector(-146, 95, 262), FVector(2, 430, 26), FLinearColor(1.f, 0.9f, 0.74f) * 0.9f, FRotator::ZeroRotator, true);
	for (int32 i = 0; i < 6; ++i) { D.Box(G, FVector(-148, 95 - 130 + 52 * i, 262), FVector(1.5f, 30 - 6 * (i % 3), 13), Red); } // a name nobody has to read
	USceneComponent* Door = D.AddGroup(G, FVector(-130, 252, 16), FRotator(0, -72, 0)); // it stands open: its hinge is on the right
	for (const float Y : { -4.f, -96.f }) { D.Box(Door, FVector(0, Y, 106), FVector(5, 7, 212), StSteel); } for (const float Z : { 6.f, 100.f, 208.f }) { D.Box(Door, FVector(0, -50, Z), FVector(5, 92, 8), StSteel); }
	// the counter, open at the back
	D.Box(G, FVector(116, 55, 98), FVector(56, 236, 5), FLinearColor(0.2f, 0.12f, 0.06f)); D.Box(G, FVector(92, 55, 56), FVector(4, 230, 80), Red * 0.8f); for (const float Y : { -60.f, 170.f }) { D.Box(G, FVector(116, Y, 56), FVector(50, 4, 80), Red * 0.6f); } D.Box(G, FVector(112, 55, 56), FVector(40, 226, 3), StPlank);
	for (int32 i = 0; i < 4; ++i) { D.Box(G, FVector(108, -40 + 22 * i, 62), FVector(22, 15, 9), i % 2 ? StPaper * 0.6f : StKhaki); }
	// the till, at his left hand. What it says is on the back of it too
	USceneComponent* Till = D.AddGroup(G, FVector(118, 122, 100)); D.SeqNamed.Add(TEXT("till"), Till);
	D.Box(Till, FVector(0, 0, 9), FVector(38, 40, 18), FLinearColor(0.12f, 0.12f, 0.125f)); D.Box(Till, FVector(8, 0, 21), FVector(18, 34, 7), FLinearColor(0.2f, 0.2f, 0.2f), FRotator(-22, 0, 0));
	D.Box(Till, FVector(-10, 0, 25), FVector(7, 46, 15), FLinearColor(0.02f, 0.03f, 0.025f));
	// shelves with their backs open, so that one sees through as they empty; two rows to a board
	for (const float X : { -14.f, 84.f }) { for (const float Y : { 236.f, 264.f }) { D.Box(G, FVector(X, Y, 86), FVector(4, 4, 140), StSteel); } }
	for (int32 r = 0; r < 3; ++r)
	{
		D.Box(G, FVector(35, 250, 50 + 42 * r), FVector(100, 30, 3), StSteel);
		for (int32 i = 0; i < 9; ++i)
		{
			USceneComponent* Item = D.AddGroup(G, FVector(-7 + 10.4f * i, 246 + 5 * (i % 2), 51.5f + 42 * r)); D.SeqNamed.Add(FString::Printf(TEXT("goods%d"), r * 9 + i), Item);
			if (r == 2) { D.AddShape(Item, D.Cylinder, FVector(0, 0, 10), FRotator::ZeroRotator, FVector(0.085f, 0.085f, 0.2f), FLinearColor(0.25f, 0.42f, 0.55f)); D.AddShape(Item, D.Cylinder, FVector(0, 0, 21.5f), FRotator::ZeroRotator, FVector(0.035f, 0.035f, 0.03f), FLinearColor(0.05f, 0.12f, 0.3f)); }
			else { Tin(Item, FVector(0, 0, 5.5f), i + r, true); if (i % 3) { Tin(Item, FVector(0, 0, 16.6f), i + r, true); } }
		}
	}
	// what is behind him: a clock, a rack of small things, and a sheet with the days of a week, one of them ringed
	D.Box(G, FVector(296, 60, 122), FVector(14, 250, 4), StPlank); D.Box(G, FVector(296, 60, 166), FVector(14, 250, 4), StPlank);
	for (int32 i = 0; i < 13; ++i) { D.Box(G, FVector(294, -54 + 19 * i, i % 2 ? 133 : 178), FVector(9, 11, 18 + 3 * (i % 3)), i % 3 ? StPaper * 0.7f : FLinearColor(0.1f, 0.16f, 0.28f)); }
	D.AddShape(G, D.Cylinder, FVector(300, 60, 224), FRotator(90, 0, 0), FVector(0.36f, 0.36f, 0.03f), FLinearColor(0.7f, 0.7f, 0.66f)); D.Box(G, FVector(297.5f, 60, 230), FVector(1, 2, 14), MoDark); D.Box(G, FVector(297.5f, 66, 224), FVector(1, 13, 2), MoDark);
	// two tubes; the one by the door is going
	for (int32 i = 0; i < 2; ++i) { D.Box(G, FVector(-20 + 170 * i, 80, 276), FVector(12, 150, 5), StNeon * (i ? 2.4f : 1.4f), FRotator::ZeroRotator, true); D.AddPointLight(G, FVector(-20 + 170 * i, 80, 240), StNeon, i ? 15.f : 11.f, 760.f, i == 1); }
	D.AddPointLight(G, FVector(-190, 60, 190), FLinearColor(1.f, 0.86f, 0.66f), 7.f, 700.f, false);
	// out front: one pump, and the price of Monday on a pole
	USceneComponent* Pump = Part(TEXT("pump"), Here(330, 260));
	D.Box(Pump, FVector(0, 0, 8), FVector(80, 90, 16), FLinearColor(0.25f, 0.25f, 0.25f)); D.Box(Pump, FVector(0, 0, 92), FVector(44, 62, 152), Red); D.Box(Pump, FVector(-23, 0, 132), FVector(2, 50, 40), MoDark); D.Box(Pump, FVector(0, 0, 176), FVector(48, 66, 12), StSnowy);
	Digits(Pump, FVector(-24.6f, -17, 124), TEXT("3.19"), 14.f, StGreen * 1.4f, true);
	D.Box(Pump, FVector(-24, 20, 92), FVector(6, 8, 22), MoDark);
	USceneComponent* Price = Part(TEXT("price"), Here(270, 440), 12.f);
	D.Box(Price, FVector(0, 0, 70), FVector(14, 120, 140), StSteel * 0.6f); D.Box(Price, FVector(0, 0, 190), FVector(22, 190, 110), Red); D.Box(Price, FVector(-12, 0, 190), FVector(3, 170, 90), FLinearColor(1.f, 0.92f, 0.8f) * 0.55f, FRotator::ZeroRotator, true); D.Box(Price, FVector(0, 0, 250), FVector(30, 196, 10), StSnowy);
	Digits(Price, FVector(-14.5f, -60, 162), TEXT("3.19"), 52.f, MoDark, false);
	Light(9.);
	// the boy. His apron is over the coat, and comes off once
	const FVector His1 = Here(-188, 62, 16);
	FMoPlayer* Boy = D.AddPlayer(bReal, TEXT("cashier"), TEXT("cashier"), TEXT("stranger_male"), His1, 180.f, FLinearColor(0.055f, 0.06f, 0.075f), 0.97f);
	if (!Boy) { return; }
	MoAct(M, *Boy, 0.f, TEXT("cashier_stand"), true, 0.f);
	USceneComponent* Apron = D.AddGroup(Boy->Fig.Get(), FVector::ZeroVector); D.SeqNamed.Add(TEXT("apron"), Apron);
	D.Box(Apron, FVector(20, 0, 121), FVector(2.5f, 25, 32), Red * 1.2f, FRotator(-7, 0, 0)); D.Box(Apron, FVector(17, 0, 86), FVector(3, 37, 40), Red * 1.2f, FRotator(-3, 0, 0)); D.Box(Apron, FVector(22.4f, -7, 128), FVector(1, 8, 4), StPaper);
}

void FWRStopA::Cashier(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	FMoPlayer* Boy = M.Player(TEXT("cashier"));
	USceneComponent* Shop = Part(TEXT("shop")); USceneComponent* Till = Part(TEXT("till")); USceneComponent* Apron = Part(TEXT("apron"));
	if (!Boy || !Shop || !Till || !Apron) { return; }
	const FVector2D Post = MoFlat(Here(-188, 62));
	const double F = 16.;
	Boy->Keys.Reset(); MoPlace(*Boy, 0.f, Post, 180.f);
	const auto Shows = [&](float T, const TCHAR* Sum, float Until1)
	{
		USceneComponent* N = Digits(Till, FVector(-13.8f, -17, 21), Sum, 8.f, StGreen * 2.2f, true);
		if (T > 0.f) { Small(N, T, true); }
		if (Until1 < S.Length) { Small(N, Until1, false); }
	};
	if (ChoiceId == TEXT("pay"))
	{
		S.Length = 14.f;
		// from the pile to the bag, one at a time, and the sum with it
		const float Pace = 1.25f, Beat = 2.4f / Pace;
		MoAct(M, *Boy, 0.f, TEXT("cashier_ring"), true, 0.f, Pace);
		const FVector Pile = Here(-136, 60, F + 84.5), Sack1 = Here(-132, 14, F + 84.5);
		USceneComponent* Paper = D.AddGroup(D.Root, Sack1 + FVector(-6, 0, 0));
		D.Box(Paper, FVector(0, 0, 0.6f), FVector(30, 40, 1), StKhaki); for (const float X : { -15.f, 15.f }) { D.Box(Paper, FVector(X, 0, 9), FVector(0.8f, 40, 18), StKhaki * 1.4f); } for (const float Y : { -20.f, 20.f }) { D.Box(Paper, FVector(0, Y, 9), FVector(30, 0.8f, 18), StKhaki * 1.2f); }
		static const TCHAR* Sum[5] = { TEXT("0.00"), TEXT("2.79"), TEXT("5.58"), TEXT("8.37"), TEXT("9.86") };
		for (int32 i = 0; i < 4; ++i)
		{
			USceneComponent* Item = D.AddGroup(D.Root, Pile);
			if (i == 3) { D.AddShape(Item, D.Cylinder, FVector(0, 0, 12), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.24f), FLinearColor(0.25f, 0.42f, 0.55f)); D.AddShape(Item, D.Cylinder, FVector(0, 0, 26), FRotator::ZeroRotator, FVector(0.04f, 0.04f, 0.04f), FLinearColor(0.05f, 0.12f, 0.3f)); } else { Tin(Item, FVector(0, 0, 7), i, true)->SetRelativeScale3D(FVector(0.1f, 0.1f, 0.14f)); }
			const FVector From = Pile + FVector(-13 * (i % 2), 13 * (i / 2) + 2, 0), In1 = Paper->GetComponentLocation() + FVector(i % 2 ? -7 : 7, i / 2 ? 9 : -9, 4);
			Item->SetWorldLocation(From);
			const float T = i * Beat;
			MoSlide(S, Item, T + 0.5f / Pace, T + 0.95f / Pace, From, (From + In1) * 0.5f + FVector(0, 0, 24), FRotator::ZeroRotator, FRotator::ZeroRotator);
			MoSlide(S, Item, T + 0.951f / Pace, T + 1.45f / Pace, (From + In1) * 0.5f + FVector(0, 0, 24), In1, FRotator::ZeroRotator, FRotator::ZeroRotator);
			Sound(T + 1.95f / Pace, TEXT("click"), 0.6f);
		}
		for (int32 i = 0; i < 5; ++i) { Shows(i ? (i - 1) * Beat + 1.95f / Pace : 0.f, Sum[i], i < 4 ? i * Beat + 1.95f / Pace : 99.f); }
		Set(You, 0.f, Here(-30, 186, F), -36.f);
		Watch(0.f, { Here(-52, -96, F), Here(20, 212, F), Here(-6, -116, F), Here(104, 180, F), Here(108, -110, F) }, Here(-188, 62), { You });
		Still(0.f, Here(60, 70, F + 150), Here(-160, 60, F + 116), 56.f);
		// all of it is written down, back to Monday
		const float T = 7.7f;
		const FVector Page = Here(-122, 74, F + 85);
		USceneComponent* Book = D.AddGroup(D.Root, Page, FRotator(0, 8, 0));
		for (const float Y : { -13.f, 13.f }) { D.Box(Book, FVector(0, Y, 1), FVector(34, 25, 1.4f), StPaper * 1.2f, FRotator(0, 0, Y > 0 ? 3.f : -3.f)); for (int32 i = 0; i < 9; ++i) { D.Box(Book, FVector(-13 + 3.2f * i, Y - 3, 2.2f), FVector(0.9f, 12 - (i * 5) % 4, 0.2f), MoDark); D.Box(Book, FVector(-13 + 3.2f * i, Y + 8, 2.2f), FVector(0.9f, 4, 0.2f), MoDark); } }
		Later(Book, T);
		MoPlace(*Boy, T, MoFlat(Page + FVector(38, -5, 0)), 180.f); MoAct(M, *Boy, T, TEXT("write_on"), true, 0.f, 0.6f);
		Set(You, T, Here(-120, 208, F), -100.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, T, TEXT("tie_bag"), true, 0.f, 0.5f); }
		if (L != You) { Set(L, T, Here(-36, 156, F), 22.f); if (FMoPlayer* P = D.BorrowPlayer(L)) { MoFace(*P, T + 1.6f, 44.f, 0.9f); } }
		Watch(T, { Here(96, 190, F), Here(110, 120, F), Here(112, -20, F), Here(116, 50, F) }, Here(-188, 62), { You, L });
		Keep(T, Here(36, -122, F + 148), Here(-142, 96, F + 116), 58.f);
		return;
	}
	if (ChoiceId == TEXT("talk") && Text.Contains(TEXT("apron")))
	{
		S.Length = 13.5f;
		MoAct(M, *Boy, 0.f, TEXT("cashier_stand"), true, 0.f); MoAct(M, *Boy, 0.7f, TEXT("cashier_apron"), true, 0.3f);
		Small(Apron, 2.9f, false);
		// off over his head, folded, laid down
		const FLinearColor Red(0.48f, 0.036f, 0.024f);
		const FVector Laid = Here(-134, 62, F + 86);
		USceneComponent* Cloth = D.AddGroup(D.Root, Here(-172, 62, F + 146));
		D.Box(Cloth, FVector(0, 0, -6), FVector(3, 34, 58), Red); D.Box(Cloth, FVector(-2, 0, 12), FVector(1, 8, 4), StPaper); Small(Cloth, 2.9f, true);
		MoSlide(S, Cloth, 2.9f, 3.7f, Here(-172, 62, F + 158), Here(-150, 62, F + 112), FRotator::ZeroRotator, FRotator::ZeroRotator); Small(Cloth, 4.0f, false);
		USceneComponent* Neat = D.AddGroup(D.Root, Laid);
		D.Box(Neat, FVector(0, 0, 1.6f), FVector(26, 34, 3), Red); D.Box(Neat, FVector(1, 0, 4.4f), FVector(24, 32, 2.4f), Red * 1.15f, FRotator(0, 2, 0)); Small(Neat, 4.0f, true);
		MoSlide(S, Neat, 4.0f, 4.9f, Here(-150, 62, F + 108), Laid, FRotator::ZeroRotator, FRotator::ZeroRotator);
		Set(You, 0.f, Here(-18, 124, F), 24.f);
		Watch(0.f, { Here(60, 190, F), Here(84, -80, F), Here(100, 130, F), Here(108, -20, F), Here(112, 214, F) }, Here(-188, 62), { You });
		Still(0.f, Here(72, -30, F + 142), Here(-180, 78, F + 124), 54.f);
		// the keys on top of it, and he goes home. Nobody is at the till
		const float T = 6.4f;
		USceneComponent* Keys1 = D.AddGroup(Neat, FVector(-2, 2, 6));
		for (int32 i = 0; i < 10; ++i) { const float A = 36.f * i; D.Box(Keys1, FVector(4.4f * FMath::Cos(FMath::DegreesToRadians(A)), 4.4f * FMath::Sin(FMath::DegreesToRadians(A)), 0.6f), FVector(1, 3, 0.9f), StSteel * 1.6f, FRotator(0, A, 0)); }
		for (int32 i = 0; i < 3; ++i) { D.Box(Keys1, FVector(8 + 2 * i, -7 + 6 * i, 0.8f), FVector(11, 3, 0.9f), i == 1 ? FLinearColor(0.7f, 0.45f, 0.1f) : StSteel * 1.6f, FRotator(0, -28 + 26 * i, 0)); }
		Small(Keys1, T, true); Sound(T - 0.3f, TEXT("click"), 0.7f);
		MoPlace(*Boy, T, MoFlat(Here(10, 196)), 180.f); MoGo(*Boy, T + 0.05f, { MoFlat(Here(140, 200)), MoFlat(Here(380, 172)), MoFlat(Here(1500, 508)) }, 82.f);
		MoCue(S, T, [Dir = &D, To = (float)(O.Z + F)]() { if (FMoPlayer* P = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("cashier")) : nullptr) { P->Z = To; } });
		MoCue(S, T + 1.75f, [Dir = &D, To = (float)O.Z]() { if (FMoPlayer* P = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("cashier")) : nullptr) { P->Z = To; } });
		Set(You, T, Here(-34, -44, F), 24.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoFace(*P, T + 0.8f, 128.f, 1.4f); }
		Watch(T, { Here(20, -8, F), Here(60, -80, F), Here(84, 26, F), Here(-60, 196, F), Here(-6, -104, F) }, Here(140, 200), { You });
		Sound(T + 1.8f, TEXT("door"), 0.35f);
		Keep(T, Here(-286, -24, F + 144), Here(-40, 74, F + 110), 66.f);
		return;
	}
	if (ChoiceId == TEXT("talk"))
	{
		S.Length = 11.5f;
		MoAct(M, *Boy, 0.f, TEXT("cashier_stand"), true, 0.f); MoAct(M, *Boy, 2.2f, TEXT("cashier_under"), true, 0.35f);
		// the apron bends over with him
		TWeakObjectPtr<USceneComponent> Bib = Apron;
		const auto Bent = [Bib](float T1)
		{
			if (!Bib.IsValid()) { return; }
			const float U = FMath::Clamp((T1 - 2.3f) / 1.05f, 0.f, 1.f), K = U * U * (3.f - 2.f * U);
			const FRotator Turned(-33.f * K, 0, 13.f * K);
			Bib->SetRelativeLocationAndRotation(FVector(1.f * K, 0, 94.f - 17.f * K) - Turned.RotateVector(FVector(0, 0, 94)), Turned);
		};
		S.Tick = Bent; Bent(0.f);
		MoCue(S, S.Length - 0.001f, [Bent, Long = S.Length]() { Bent(Long); });
		// somebody has come right up to the counter, a hand out on it
		Hand(You, 0.f, Here(-104, 0), 14.f, TEXT("lay_place"), 50., 12., F, 0.35f);
		if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 2.9f, TEXT("open_hands"), true, 0.5f); }
		Watch(0.f, { Here(30, 160, F), Here(60, -96, F), Here(88, 70, F), Here(100, -20, F), Here(108, 200, F) }, Here(-188, 62), { You });
		Still(0.f, Here(84, 128, F + 146), Here(-180, 34, F + 120), 54.f);
		// his side of it. Whatever is on that board, his hand is on it
		const float T = 5.4f;
		MoPlace(*Boy, T, Post, 180.f); MoAct(M, *Boy, T, TEXT("cashier_under"), true, 0.f, 9.f);
		Set(You, T, Here(-10, 26, F), 6.f, TEXT("open_hands")); if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().Rate = 0.8f; }
		if (L != You) { Set(L, T, Here(14, 118, F), -20.f); if (FMoPlayer* P = D.BorrowPlayer(L)) { MoAct(M, *P, T + 1.f, TEXT("open_hands"), true, 0.8f, 0.7f); } }
		Watch(T, { Here(66, -40, F), Here(92, 80, F), Here(104, 190, F), Here(104, 14, F) }, Here(-188, 62), { You, L });
		D.AddPointLight(D.Root, Here(-214, -60, F + 96), StNeon, 1.6f, 260.f, false);
		Keep(T, Here(-236, -132, F + 80), Here(-120, 60, F + 94), 84.f);
		return;
	}
	if (ChoiceId == TEXT("trade"))
	{
		S.Length = 12.5f;
		// something out of a pocket, on the counter, and a tin of beans comes back over it
		const FVector Deal = Here(-112, 44, F + 85);
		MoAct(M, *Boy, 0.f, TEXT("cashier_stand"), true, 0.f); MoPlace(*Boy, 0.f, MoFlat(Deal + FVector(68, -2, 0)), 180.f); MoAct(M, *Boy, 2.6f, TEXT("hall_give"), true, 0.4f, 0.7f);
		Hand(L, 0.f, Deal + FVector(-5, 0, 0), 0.f, TEXT("lay_place"), 52., 12., F, 0.75f);
		USceneComponent* Part1 = D.AddGroup(D.Root, Deal + FVector(-3, 0, 0));
		D.AddShape(Part1, D.Cylinder, FVector(0, 0, 4), FRotator(90, 20, 0), FVector(0.09f, 0.09f, 0.14f), StSteel); D.AddShape(Part1, D.Cylinder, FVector(4, 12, 1.4f), FRotator::ZeroRotator, FVector(0.13f, 0.13f, 0.03f), StTin); D.AddShape(Part1, D.Cylinder, FVector(4, 12, 3.4f), FRotator::ZeroRotator, FVector(0.07f, 0.07f, 0.03f), StSteel);
		Small(Part1, 1.45f, true); Sound(1.45f, TEXT("click"), 0.7f);
		USceneComponent* Beans = D.AddGroup(D.Root, Deal); Tin(Beans, FVector(0, 0, 7), 0, true)->SetRelativeScale3D(FVector(0.1f, 0.1f, 0.14f)); Small(Beans, 3.2f, true);
		MoSlide(S, Beans, 3.2f, 4.1f, Deal + FVector(32, -4, 18), Deal + FVector(16, 22, 0), FRotator::ZeroRotator, FRotator::ZeroRotator);
		Shows(0.f, TEXT("3.19"), 99.f);
		if (L != You) { Set(You, 0.f, Here(-26, -46, F), 26.f); }
		Watch(0.f, { Here(70, 40, F), Here(80, 130, F), Here(96, -90, F), Here(104, 200, F) }, Deal, { L, You });
		Still(0.f, Here(-128, -136, F + 142), Here(-108, 60, F + 116), 74.f);
		// two cans at the pump, at the price on the pole, and he is back at his place
		const float T = 5.6f;
		MoPlace(*Boy, T, Post, 180.f); MoAct(M, *Boy, T, TEXT("cashier_stand"), true, 0.f);
		const FVector Tap = Here(330, 260), Fills = Tap + FVector(-92, 8, 0);
		const auto Can1 = [&](const FVector& Where, float Yaw, float From) { USceneComponent* G = D.AddGroup(D.Root, Where, FRotator(0, Yaw, 0)); const FLinearColor Paint(0.36f, 0.025f, 0.014f); D.Box(G, FVector(0, 0, 17), FVector(33, 15, 34), Paint); D.Box(G, FVector(0, 0, 39), FVector(22, 2.4f, 2.4f), Paint); for (const float X : { -10.f, 10.f }) { D.Box(G, FVector(X, 0, 36), FVector(2.4f, 2.4f, 6), Paint); } D.AddShape(G, D.Cylinder, FVector(14, 0, 36), FRotator(-35, 0, 0), FVector(0.05f, 0.05f, 0.05f), MoDark); if (From > 0.f) { Later(G, From); } return G; };
		Can1(Fills, 96.f, T); Can1(Fills + FVector(-6, -52, 0), 70.f, T);
		TArray<FVector> Hose = { Tap + FVector(-26, 22, 96), Tap + FVector(-44, 34, 60), Tap + FVector(-64, 32, 36), Tap + FVector(-88, 24, 44) };
		USceneComponent* Pipe = D.AddGroup(D.Root, FVector::ZeroVector);
		for (int32 i = 0; i + 1 < Hose.Num(); ++i) { const FVector Leg = Hose[i + 1] - Hose[i]; D.AddShape(Pipe, D.Cylinder, (Hose[i] + Hose[i + 1]) * 0.5f, FRotationMatrix::MakeFromZ(Leg).Rotator(), FVector(0.035f, 0.035f, Leg.Size() / 100.0), MoDark); }
		Later(Pipe, T);
		Set(L, T, Fills + FVector(-16, 54, 0), -72.f, TEXT("kneel_work"), 0.5f);
		if (L != You) { Set(You, T, Tap + FVector(24, -158, 0), 150.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, T + 0.8f, TEXT("look_up"), true, 0.8f, 0.7f); } }
		Watch(T, { Here(236, 192), Here(196, 164), Here(206, 236), Here(400, 500) }, Fills, { L, You });
		Keep(T, Here(850, 64, 126), Here(290, 264, 98), 60.f);
		return;
	}
	// what was full is empty, and through the gap one sees him. He has not moved
	S.Length = 13.f;
	MoAct(M, *Boy, 0.f, TEXT("cashier_stand"), true, 0.f);
	const float Pace = 0.8f, T = 6.6f;
	Hand(L, 0.f, Here(-42, 243), 90.f, TEXT("take_out"), 58., 8., F, Pace);
	const FString H = Other();
	if (H != L) { Hand(H, 0.f, Here(8, 243), 90.f, TEXT("take_out"), 58., 8., F, Pace * 0.9f); }
	for (int32 i = 0; i < 27; ++i)
	{
		USceneComponent* Item = Part(*FString::Printf(TEXT("goods%d"), i)); if (!Item) { continue; }
		// the middle board goes under their hands, three at a time; the others go by the armful
		const int32 Row = i / 9, Col = i % 9;
		static const int32 Turn[9] = { 2, 1, 0, 0, 0, 1, 1, 2, 2 };
		const float Gone1 = 0.68f / Pace + Turn[Col] * 2.2f / Pace;
		const float When = Row == 1 ? Gone1 : Gone1 + (Row ? 0.16f : 0.3f);
		if (!(Row == 0 && Col == 7)) { Show(Item, FMath::Min(When, T), false); }
	}
	Watch(0.f, { Here(30, 150, F), Here(74, 90, F), Here(94, 180, F), Here(98, 20, F) }, Here(-20, 250), { L, H });
	Still(0.f, Here(-14, 325, F + 136), Here(-66, 120, F + 122), 82.f);
	// out they go with it. He writes it down
	Shows(T, TEXT("41.60"), 99.f);
	MoPlace(*Boy, T, MoFlat(Here(-160, 52)), 180.f); MoAct(M, *Boy, T, TEXT("write_on"), true, 0.f, 1.25f);
	USceneComponent* Pad = D.AddGroup(D.Root, Here(-124, 60, F + 85)); D.Box(Pad, FVector(0, 0, 0.8f), FVector(28, 22, 1.4f), StPaper * 1.2f); for (int32 i = 0; i < 6; ++i) { D.Box(Pad, FVector(-9 + 3.4f * i, 0, 1.6f), FVector(0.8f, 14, 0.2f), MoDark); } Later(Pad, T);
	TArray<FString> All = Party; All.Insert(You, 0);
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FVector From = i < 3 ? Here(-116 + 66 * i, 206 - 3 * (i % 2), F) : Here(210 + 70 * (i - 3), 200, 0);
		FMoPlayer* P = Set(All[i], T, From, 180.f); if (!P) { continue; }
		D.HoldProp(P, i % 2 ? FMoProp::Jar : FMoProp::Bag, T);
		MoGo(*P, T + 0.06f + 0.09f * (5 - i), { MoFlat(Here(FMath::Max(130., i * 70.), 204)), MoFlat(Here(380 + 84 * i, 170 + 12 * i)) }, 82.f);
		if (i < 3) { Level(All[i], T + 0.06f + 0.09f * (5 - i) + 0.3f + (float)(140. + 116. - 66. * i) / 84.f, 0.); }
	}
	Keep(T, Here(84, -128, F + 148), Here(-112, 110, F + 106), 66.f);
}

// ------------------------------------------------------------------ five buses on the road, one behind the other, their doors to the shoulder. Inside, the floor is 45 up

void FWRStopA::BusSet()
{
	const FLinearColor Side(0.5f, 0.52f, 0.5f), Stripe(0.03f, 0.12f, 0.09f), Cloth(0.045f, 0.06f, 0.1f);
	static const FLinearColor Packs[6] = { FLinearColor(0.3f, 0.05f, 0.03f), FLinearColor(0.07f, 0.1f, 0.05f), FLinearColor(0.24f, 0.15f, 0.075f), FLinearColor(0.05f, 0.08f, 0.2f), FLinearColor(0.35f, 0.22f, 0.04f), FLinearColor(0.12f, 0.12f, 0.13f) };
	for (int32 i = 0; i < 5; ++i)
	{
		USceneComponent* G = Part(*FString::Printf(TEXT("bus%d"), i), Bu(i, 0, 0));
		D.Box(G, FVector(0, 0, 40), FVector(996, 238, 10), FLinearColor(0.06f, 0.06f, 0.065f));
		D.Box(G, FVector(0, -121, 80), FVector(1000, 5, 100), Side); D.Box(G, FVector(-100, 121, 80), FVector(800, 5, 100), Side); D.Box(G, FVector(445, 121, 80), FVector(110, 5, 100), Side);
		D.Box(G, FVector(0, -124, 96), FVector(1000, 2, 20), Stripe); D.Box(G, FVector(-100, 124, 96), FVector(800, 2, 20), Stripe); D.Box(G, FVector(445, 124, 96), FVector(110, 2, 20), Stripe);
		for (const float Y : { -121.f, 121.f }) { D.Box(G, FVector(0, Y, 254), FVector(1000, 5, 66), Side); for (int32 k = 0; k < 9; ++k) { const float X = -498.f + 124.5f * k; if (Y < 0.f || X < 292.f || X > 392.f) { D.Box(G, FVector(X, Y, 176), FVector(9, 5, 92), Side * 0.6f); } } }
		for (const float X : { 298.f, 392.f }) { D.Box(G, FVector(X, 121, 140), FVector(6, 6, 210), Side * 0.5f); }
		D.Box(G, FVector(0, 0, 289), FVector(1000, 244, 7), Side); D.Box(G, FVector(-10, 0, 298), FVector(970, 230, 14), StSnowy);
		D.Box(G, FVector(-500, 0, 156), FVector(6, 244, 260), Side); D.Box(G, FVector(-504, 0, 196), FVector(2, 170, 60), MoDark); D.Box(G, FVector(-504, 0, 96), FVector(2, 244, 20), Stripe); for (const float Y : { -100.f, 100.f }) { D.Box(G, FVector(-505, Y, 70), FVector(3, 20, 12), StRed); }
		D.Box(G, FVector(500, 0, 78), FVector(6, 244, 96), Side); D.Box(G, FVector(500, 0, 256), FVector(6, 244, 62), Side); D.Box(G, FVector(504, 0, 256), FVector(2, 150, 26), FLinearColor(1.f, 0.5f, 0.08f) * 1.1f, FRotator::ZeroRotator, true);
		D.Box(G, FVector(180, 125, 254), FVector(110, 2, 22), FLinearColor(1.f, 0.5f, 0.08f) * 1.1f, FRotator::ZeroRotator, true); // where to: the same on all five
		for (const float X : { -290.f, 215.f }) { for (const float Y : { -112.f, 112.f }) { D.AddShape(G, D.Cylinder, FVector(X, Y, 44), FRotator(0, 0, 90), FVector(0.92f, 0.92f, 0.28f), FLinearColor(0.02f, 0.02f, 0.02f)); } }
		// the light inside, and what it falls on
		USceneComponent* Lit = D.AddGroup(G, FVector::ZeroVector); D.SeqNamed.Add(FString::Printf(TEXT("lit%d"), i), Lit);
		D.Box(Lit, FVector(-60, 0, 283), FVector(800, 12, 4), FLinearColor(1.f, 0.9f, 0.68f) * 1.6f, FRotator::ZeroRotator, true);
		for (int32 k = 0; k < (i ? 1 : 3); ++k) { D.AddPointLight(Lit, i ? FVector(200, 0, 236) : FVector(330 - 300 * k, 0, 240), FLinearColor(1.f, 0.86f, 0.62f), i ? 42.f : 20.f, i ? 900.f : 700.f, i == 0 && k == 0); }
		for (int32 r = 0; r < 9; ++r)
		{
			for (int32 h = 0; h < 2; ++h)
			{
				const float X = 215.f - 82.f * r, Y = h ? 75.f : -75.f;
				D.Box(G, FVector(X, Y, 85), FVector(46, 82, 11), Cloth); D.Box(G, FVector(X - 27, Y, 107), FVector(9, 82, 44), Cloth * 1.3f); D.Box(G, FVector(X - 27, Y, 131), FVector(8, 60, 4), StSteel * 0.5f); D.Box(G, FVector(X, Y, 62), FVector(8, 60, 34), StSteel * 0.3f);
				for (int32 k = 0; k < (i ? 1 : 2); ++k)
				{
					const int32 Kind = (r * 5 + h * 3 + k * 2 + i) % 6;
					USceneComponent* Pack = D.AddGroup(G, FVector(X + 2, Y + (i ? 0 : k ? 21 : -21), 91), FRotator(0, (Kind * 17) % 30 - 15, 0)); D.SeqNamed.Add(FString::Printf(TEXT("pack%d_%d"), i, r * 4 + h * 2 + k), Pack);
					D.Box(Pack, FVector(0, 0, 17 + Kind), FVector(18 + Kind, 25 + 2 * Kind, 34 + 2 * Kind), Packs[Kind]); D.Box(Pack, FVector(0, 0, 36 + 2 * Kind), FVector(5, 13, 4), Packs[Kind] * 0.6f);
				}
			}
		}
		// where the driver sits
		D.Box(G, FVector(396, -66, 92), FVector(46, 52, 10), Cloth); D.Box(G, FVector(368, -66, 126), FVector(9, 50, 74), Cloth * 1.3f); D.Box(G, FVector(396, -66, 66), FVector(26, 30, 44), StTin * 0.5f); D.Box(G, FVector(345, -76, 110), FVector(4, 86, 130), Side * 0.5f);
		D.Box(G, FVector(476, 0, 116), FVector(44, 236, 22), MoDark); for (int32 k = 0; k < 12; ++k) { const float A = 30.f * k; D.Box(G, FVector(441 + 7 * FMath::Cos(FMath::DegreesToRadians(A)), -66 + 21 * FMath::Sin(FMath::DegreesToRadians(A)), 134 + 19 * FMath::Cos(FMath::DegreesToRadians(A))), FVector(3, 12, 3), MoDark, FRotator(0, 0, -A)); }
		D.Box(G, FVector(345, 100, 34), FVector(84, 40, 8), StTin); // the step
		// two leaves that fold out to the shoulder
		for (int32 h = 0; h < 2; ++h)
		{
			USceneComponent* Leaf = D.AddGroup(G, FVector(h ? 389 : 301, 123, 0), FRotator(0, h ? -84 : 84, 0)); D.SeqNamed.Add(FString::Printf(TEXT("leaf%d_%d"), i, h), Leaf);
			const float X = h ? -22.f : 22.f;
			D.Box(Leaf, FVector(X, 0, 76), FVector(43, 4, 76), Side * 0.8f); D.Box(Leaf, FVector(X, 0, 230), FVector(43, 4, 16), Side * 0.8f); for (const float Q : { -19.f, 19.f }) { D.Box(Leaf, FVector(X + Q, 0, 168), FVector(5, 4, 112), Side * 0.8f); }
		}
	}
	// breath of the last engine
	D.AddPuff(D.Root, Bu(0, -540, -60, 46), 60.f, 40.f, FLinearColor(0.5f, 0.5f, 0.52f), 0.16f); D.AddPuff(D.Root, Bu(1, -545, -60, 50), 60.f, 44.f, FLinearColor(0.5f, 0.5f, 0.52f), 0.16f);
	D.AddPointLight(D.Root, Bu(0, 100, 640, 330), FLinearColor(0.58f, 0.7f, 1.f), 10.f, 1700.f, true); D.AddPointLight(D.Root, Bu(2, 0, 640, 330), FLinearColor(0.58f, 0.7f, 1.f), 10.f, 2000.f, false);
}

/** The doors of one of them fold shut from T on. */
void FWRStopA::Doors(int32 i, float T, bool bLoud)
{
	for (int32 h = 0; h < 2; ++h)
	{
		if (USceneComponent* Leaf = Part(*FString::Printf(TEXT("leaf%d_%d"), i, h)))
		{
			const FVector A = Leaf->GetComponentLocation();
			if (T <= 0.f) { Leaf->SetWorldRotation(FRotator::ZeroRotator); } else { MoSlide(S, Leaf, T + 0.12f * h, T + 0.9f + 0.12f * h, A, A, FRotator(0, h ? -84 : 84, 0), FRotator::ZeroRotator); }
		}
	}
	if (bLoud && T > 0.f) { Sound(T + 0.8f, TEXT("door"), i ? 0.35f : 0.6f); }
}

void FWRStopA::Buses(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead(), H = Other();
	if (!Part(TEXT("bus0"))) { return; }
	const double F = 45.;
	const auto Away = [&](int32 i, float T, bool bThere = false) { Show(*FString::Printf(TEXT("pack0_%d"), i), T, bThere); };
	const auto Outside = [&](double X, double Y) { return Bu(0, 345 + X, 200 + Y); };
	const TArray<FVector> Wait1 = { Outside(-60, 40), Outside(70, 90), Outside(-140, 130), Outside(10, 170), Outside(150, 190), Outside(-90, 230) };
	if (ChoiceId == TEXT("bags") && Text.Contains(TEXT("aisle")))
	{
		S.Length = 13.f;
		// row by row. What has been opened lies open behind them
		const auto Open = [&](int32 r, int32 h, int32 k, float T)
		{
			Away(r * 4 + h * 2 + k, T);
			USceneComponent* G = D.AddGroup(D.Root, Bu(0, 217 - 82 * r, (h ? 75 : -75) + (k ? 21 : -21), 91), FRotator(0, 13 * k - 8, 0));
			const FLinearColor Skin1 = (r + k) % 2 ? FLinearColor(0.05f, 0.08f, 0.2f) : FLinearColor(0.3f, 0.05f, 0.03f);
			D.Box(G, FVector(-7, 0, 13), FVector(3, 28, 26), Skin1); D.Box(G, FVector(7, 0, 10), FVector(3, 28, 20), Skin1); for (const float Y : { -13.f, 13.f }) { D.Box(G, FVector(0, Y, 11), FVector(14, 3, 22), Skin1); } D.Box(G, FVector(-15, 0, 30), FVector(20, 28, 2.5f), Skin1 * 1.4f, FRotator(28, 0, 0));
			D.Box(G, FVector(16, 6, 1), FVector(14, 18, 2), StPaper, FRotator(0, 30, 4)); D.Box(G, FVector(0, 0, 21), FVector(12, 20, 10), StPaper * 0.8f, FRotator(8, 14, 10));
			if (T > 0.f) { Later(G, T); }
		};
		for (int32 k = 0; k < 2; ++k) { Open(1, 0, k, 0.f); Open(1, 1, k, k ? 0.f : 4.f); Open(2, 0, k, 1.f + 2.4f * k); }
		Open(2, 1, 0, 2.2f); Open(3, 1, 0, 3.2f);
		Set(L, 0.f, Bu(0, 217 - 164 + 4, -13, F), -90.f, TEXT("take_out"), 0.92f);
		if (H != L) { Set(H, 0.f, Bu(0, 217 - 240, 12, F), 90.f, TEXT("take_out"), 0.78f); }
		Watch(0.f, { Bu(0, 262, 6, F), Bu(0, 345, 30, F), Outside(-20, 30), Outside(70, 90) }, Bu(0, 60, 0), { L, H });
		Still(0.f, Bu(0, -430, 6, F + 176), Bu(0, 60, -4, F + 100), 50.f);
		// one of them. The crusts have been cut off, and there is a name in it
		const float T = 5.4f;
		USceneComponent* Lunch = D.AddGroup(D.Root, Bu(0, 217 - 82 * 3, -48, 93), FRotator(0, 0, 0));
		Away(12, T); Away(13, T);
		D.Box(Lunch, FVector(0, 0, 1), FVector(42, 54, 1.f), FLinearColor(0.05f, 0.08f, 0.2f)); D.Box(Lunch, FVector(4, 4, 2), FVector(30, 32, 0.8f), StPaper * 1.1f, FRotator(0, 12, 0));
		for (int32 k = 0; k < 2; ++k) { D.Box(Lunch, FVector(3 + 3 * k, -3 + 15 * k, 4.6f), FVector(12, 12, 1.6f), FLinearColor(0.72f, 0.62f, 0.44f), FRotator(0, 12, 0)); D.Box(Lunch, FVector(3 + 3 * k, -3 + 15 * k, 6.2f), FVector(11, 11, 1.4f), FLinearColor(0.4f, 0.12f, 0.06f), FRotator(0, 12, 0)); D.Box(Lunch, FVector(3 + 3 * k, -3 + 15 * k, 7.8f), FVector(12, 12, 1.6f), FLinearColor(0.78f, 0.7f, 0.54f), FRotator(0, 12, 0)); }
		D.Box(Lunch, FVector(-14, -17, 6), FVector(7, 7, 12), FLinearColor(0.5f, 0.24f, 0.03f), FRotator(0, 20, 0)); D.Box(Lunch, FVector(10, -20, 2.4f), FVector(9, 17, 0.6f), FLinearColor(0.75f, 0.72f, 0.62f), FRotator(0, -14, 0)); for (int32 k = 0; k < 4; ++k) { D.Box(Lunch, FVector(10 + (k % 2), -26 + 4 * k, 3), FVector(5 - k % 2 * 2, 1.4f, 0.4f), FLinearColor(0.35f, 0.02f, 0.02f), FRotator(0, -14 + 20 * (k % 2), 0)); }
		// whose it was
		USceneComponent* Name = D.AddGroup(Lunch, FVector(-23, 0, -6), FRotator(24, 0, 0));
		D.Box(Name, FVector(1, 0, 0), FVector(1, 36, 12), StPaper * 1.25f); Capitals(Name, FVector(0, -12.5f, -3.5f), TEXT("ANDY"), 1.3f, 6.6f, FLinearColor(0.02f, 0.05f, 0.25f), false);
		Small(Lunch, T, true);
		FMoPlayer* Finder = Set(L, T, Bu(0, -40, 0, F), 0.f, TEXT("tie_bag"), 0.3f); if (Finder) { Lunch->AttachToComponent(Finder->Fig.Get(), FAttachmentTransformRules::KeepRelativeTransform); Lunch->SetRelativeLocationAndRotation(FVector(43, 0, 101), FRotator(-24, 180, 0)); }
		if (H != L) { Set(H, T, Bu(0, -150, 8, F), 6.f, TEXT("hold_arm")); }
		Watch(T, { Bu(0, -232, -4, F), Bu(0, 262, 6, F), Outside(-20, 30), Outside(70, 90) }, Bu(0, 60, 0), { L, H });
		Keep(T, Bu(0, 126, 14, F + 168), Bu(0, -28, 0, F + 122), 82.f);
		return;
	}
	if (ChoiceId == TEXT("bags"))
	{
		S.Length = 13.f;
		// the cold has got in, and lies white on every seat. There was no bag on that one
		const int32 Row = 4; const double X0 = 215. - 82. * Row;
		for (int32 r = 0; r < 9; ++r) { for (int32 h = 0; h < 2; ++h) { const bool bBare = r == Row && h == 0; for (int32 k = 0; k < 2; ++k) { if (!bBare || k) { D.Box(D.Root, Bu(0, 215 - 82 * r + 1, (h ? 75 : -75) + (k == (bBare ? 1 : 0) ? -20.5 : 20.5), 91.1), FVector(44, 40, 1), StSnowy * 0.62f); } } } }
		Away(Row * 4, 0.f); Away(Row * 4 + 1, 0.f);
		if (FMoPlayer* P = Set(L, 0.f, Bu(0, X0 - 4, -54, 35), 0.f, TEXT("kid_sleep"), 0.6f)) { (void)P; }
		if (L != You) { Set(You, 0.f, Bu(0, 300, 4, F), 184.f); }
		Watch(0.f, { Bu(0, 352, 44, F), Outside(-60, 40), Outside(70, 90), Outside(-140, 130) }, Bu(0, 60, 0), { L, You });
		Still(0.f, Bu(0, X0 + 176, 44, F + 134), Bu(0, X0 - 10, -44, F + 84), 50.f);
		// up again. A palm on the seat: the frost has gone from there, and only from there
		const float T = 5.6f;
		const FString K = L != You ? You : L;
		Set(K, T, Bu(0, X0 + 6, 3, F), -90.f, TEXT("buses_palm"));
		if (L != You) { Set(L, T, Bu(0, X0 + 200, 6, F), 188.f, TEXT("hold_arm")); }
		Watch(T, { Bu(0, 262, 6, F), Bu(0, 345, 36, F), Outside(-60, 40), Outside(70, 90), Outside(-140, 130) }, Bu(0, 60, 0), { K, L });
		if (USceneComponent* Air = D.AddPuff(D.Root, Bu(0, X0, -56, F + 62), 30.f, 30.f, FLinearColor(0.6f, 0.6f, 0.62f), 0.16f)) { Later(Air, T); }
		Keep(T, Bu(0, X0 + 112, -112, F + 198), Bu(0, X0 - 20, -34, F + 84), 76.f);
		return;
	}
	if (ChoiceId == TEXT("read"))
	{
		S.Length = 13.f;
		// it lies where he sat. The figures are big enough to read from the aisle
		USceneComponent* Board = D.AddGroup(D.Root, Bu(0, 398, -62, 98), FRotator(0, 0, 0));
		const auto Sheet = [&](USceneComponent* On)
		{
			D.Box(On, FVector(1, 0, 0), FVector(1.4f, 42, 58), FLinearColor(0.16f, 0.09f, 0.04f)); D.Box(On, FVector(0, 0, -2), FVector(0.8f, 37, 50), StPaper * 1.25f); D.Box(On, FVector(-0.8f, 0, 26), FVector(1.6f, 14, 5), StSteel * 1.4f);
			static const TCHAR* Row1[5] = { TEXT("50"), TEXT("50"), TEXT("50"), TEXT("50"), TEXT("51") };
			for (int32 r = 0; r < 5; ++r) { const float Z = 13.5f - 8.8f * r; D.Box(On, FVector(-0.6f, -9, Z + 2.6f), FVector(0.4f, 12 - (r * 3) % 5, 0.9f), MoDark); D.Box(On, FVector(-0.6f, 0, Z - 1.8f), FVector(0.3f, 34, 0.3f), FLinearColor(0.2f, 0.25f, 0.4f)); Digits(On, FVector(-0.7f, 3, Z), Row1[r], 5.6f, r == 4 ? FLinearColor(0.4f, 0.01f, 0.01f) : MoDark, false); }
		};
		USceneComponent* Flat1 = D.AddGroup(Board, FVector::ZeroVector, FRotator(-84, 90, 0)); Sheet(Flat1);
		Set(L, 0.f, Bu(0, 392, -4, F), -90.f, TEXT("buses_palm"), 0.8f);
		Small(Board, 2.6f, false);
		if (FMoPlayer* P = D.BorrowPlayer(L)) { MoAct(M, *P, 2.9f, TEXT("tie_bag"), true, 0.6f, 0.4f); USceneComponent* Held = D.AddGroup(P->Fig.Get(), FVector(40, 0, 104), FRotator(-58, 0, 0)); Sheet(Held); Small(Held, 2.6f, true); if (L != You) { Small(Held, 5.8f, false); } else { Small(Held, 5.8f, false); } }
		if (L != You) { Set(You, 0.f, Bu(0, 300, 6, F), -28.f); }
		Watch(0.f, { Outside(-14, 10), Outside(80, 70), Outside(-110, 60), Outside(20, 130) }, Bu(0, 390, 0), { L, You });
		D.AddPointLight(D.Root, Bu(0, 410, -92, 176), FLinearColor(1.f, 0.88f, 0.66f), 3.f, 220.f, false);
		Still(0.f, Bu(0, 436, -275, 218), Bu(0, 388, -30, 157), 74.f);
		// propped on the wheel, for everybody to see
		const float T = 5.8f;
		USceneComponent* Up1 = D.AddGroup(D.Root, Bu(0, 430, -58, F + 98), FRotator(-14, 14, 0)); Sheet(Up1); Later(Up1, T); D.AddPointLight(D.Root, Bu(0, 372, -10, F + 160), FLinearColor(1.f, 0.88f, 0.66f), 1.6f, 170.f, false);
		Set(L, T, Bu(0, 436, 38, F), 222.f, TEXT("kneel_work"), 0.25f);
		if (L != You) { Set(You, T, Outside(104, 6), -112.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoFace(*P, T + 1.8f, -140.f, 1.f); } }
		Watch(T, { Outside(40, 60), Outside(150, 70), Outside(20, 130), Outside(110, 170) }, Bu(0, 390, 0), { L, You });
		Keep(T, Bu(0, 312, 14, F + 138), Bu(0, 430, -20, F + 104), 72.f);
		return;
	}
	const auto Jug = [&](const FVector& Where, float Yaw, float From) { USceneComponent* G = D.AddGroup(D.Root, Where, FRotator(0, Yaw, 0)); const FLinearColor Paint(0.36f, 0.025f, 0.014f); D.Box(G, FVector(0, 0, 17), FVector(33, 15, 34), Paint); D.Box(G, FVector(0, 0, 39), FVector(22, 2.4f, 2.4f), Paint); for (const float X : { -10.f, 10.f }) { D.Box(G, FVector(X, 0, 36), FVector(2.4f, 2.4f, 6), Paint); } if (From > 0.f) { Later(G, From); } return G; };
	const auto Tube = [&](int32 i, float T0, float T1)
	{
		USceneComponent* Pipe = D.AddGroup(D.Root, FVector::ZeroVector);
		const TArray<FVector> Hose = { Bu(i, -120, 124, 74), Bu(i, -124, 150, 80), Bu(i, -132, 172, 58), Bu(i, -136, 184, 34) };
		for (int32 k = 0; k + 1 < Hose.Num(); ++k) { const FVector Leg = Hose[k + 1] - Hose[k]; D.AddShape(Pipe, D.Cylinder, (Hose[k] + Hose[k + 1]) * 0.5f, FRotationMatrix::MakeFromZ(Leg).Rotator(), FVector(0.035f, 0.035f, Leg.Size() / 100.0), FLinearColor(0.35f, 0.3f, 0.12f)); }
		// what it goes into: a round hole, and its lid hanging open
		D.AddShape(D.Root, D.Cylinder, Bu(i, -120, 124.4, 74), FRotator(0, 0, 90), FVector(0.2f, 0.2f, 0.02f), StSteel); D.AddShape(D.Root, D.Cylinder, Bu(i, -120, 125.4, 74), FRotator(0, 0, 90), FVector(0.15f, 0.15f, 0.02f), StBlack);
		D.Box(D.Root, Bu(i, -135, 133, 74), FVector(20, 1.4f, 20), FLinearColor(0.3f, 0.32f, 0.3f), FRotator(0, -62, 0));
		if (T0 > 0.f) { Later(Pipe, T0); }
		if (T1 < S.Length) { Show(Pipe, T1, false); }
	};
	if (ChoiceId == TEXT("tanks"))
	{
		S.Length = 14.f;
		// the first tank
		const float T1 = 4.6f, T2 = 8.4f;
		Tube(0, 0.f, T1); Jug(Bu(0, -136, 188), 20.f, 0.f);
		Set(L, 0.f, Bu(0, -186, 186), -8.f, TEXT("kneel_work"), 0.7f);
		if (L != You) { Set(You, 0.f, Bu(0, -390, 262), 4.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoFace(*P, 1.6f, -40.f, 1.3f); } }
		Watch(0.f, { Bu(0, -480, 340), Bu(0, -330, 360), Bu(0, -540, 210), Bu(0, -440, 440) }, Bu(1, 0, 0), { L, You });
		Still(0.f, Bu(0, 50, 236, 122), Bu(0, -180, 160, 76), 58.f);
		// the third. The full cans stay where they were filled
		Tube(2, T1, T2); Jug(Bu(1, -136, 188), 60.f, T1); Jug(Bu(2, -136, 188), 20.f, T1);
		Set(L, T1, Bu(2, -186, 186), -8.f, TEXT("kneel_work"), 0.7f);
		if (L != You) { Set(You, T1, Bu(2, 96, 262), -70.f); }
		Watch(T1, { Bu(2, -70, 350), Bu(2, 10, 320), Bu(2, -130, 330), Bu(2, 60, 390) }, Bu(2, 0, 0), { L, You });
		Still(T1, Bu(2, 430, 300, 150), Bu(2, -110, 210, 104), 46.f);
		// the last one, and somebody who has eyes for nothing but the doors. In the fourth bus the light goes
		Tube(4, T2, 99.f); Jug(Bu(3, -136, 188), 60.f, T2); Jug(Bu(4, -136, 188), 20.f, T2);
		if (L != You) { Set(L, T2, Bu(4, -186, 186), -8.f, TEXT("kneel_work"), 0.7f); Set(You, T2, Bu(4, -500, 400), -60.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoFace(*P, T2 + 3.f, -134.f, 0.6f); } }
		else { Set(You, T2, Bu(4, -186, 186), 176.f, nullptr); }
		Watch(T2, { Bu(4, -620, 470), Bu(4, -700, 360), Bu(4, -590, 330), Bu(4, -760, 440) }, Bu(4, 345, 100), { L, You });
		Show(TEXT("lit3"), T2 + 2.4f, false); Sound(T2 + 2.4f, TEXT("click"), 0.5f);
		Keep(T2, Bu(4, 90, 530, 152), Bu(4, -545, 124, 128), 62.f);
		return;
	}
	// shut, one after the other. The first by hand
	S.Length = 14.f;
	const float T1 = 4.4f, T2 = 8.6f;
	Doors(0, 1.5f);
	Set(You, 0.f, Bu(0, 296, 222), -96.f, TEXT("hand_on"), 0.8f);
	if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().T = 0.f; }
	Watch(0.f, { Outside(-190, 60), Outside(-250, 150), Outside(-140, 170), Outside(-320, 80), Outside(-210, 240) }, Bu(0, 345, 120), { You });
	Still(0.f, Bu(0, 560, 300, 150), Bu(0, 290, 140, 128), 52.f);
	// the third, from in there
	const FString K = L != You ? L : You;
	Doors(1, T1 - 0.9f, false); Doors(2, T1 + 1.7f);
	Set(K, T1, Bu(2, 345, 206), -90.f); if (FMoPlayer* P = D.BorrowPlayer(K)) { MoAct(M, *P, T1 + 1.3f, TEXT("hand_on"), true, 0.4f); }
	Watch(T1, { Bu(2, 250, 330), Bu(2, 440, 300), Bu(2, 360, 390), Bu(2, 200, 420), Bu(2, 480, 420) }, Bu(2, 345, 120), { K });
	Still(T1, Bu(2, 262, -98, 176), Bu(2, 352, 150, 146), 64.f);
	// the last one. Then there is nothing to see in any of them
	Doors(3, T2 - 1.f, false); Doors(4, T2 + 1.6f);
	Set(K, T2, Bu(4, 345, 212), -90.f, TEXT("hand_on"), 0.8f);
	Watch(T2, { Bu(4, 189, 290), Bu(4, 115, 330), Bu(4, 40, 370), Bu(4, 238, 240), Bu(4, -30, 420) }, Bu(4, 345, 120), { K });
	Keep(T2, Bu(4, 660, 620, 160), Bu(4, 60, 120, 132), 56.f);
}

// ------------------------------------------------------------------ the pay phone, on the end of a wall that sticks out into the sidewalk. A second one like it stands across the street

void FWRStopA::PhoneSet()
{
	for (int32 k = 0; k < 2; ++k)
	{
		const FString N = k ? TEXT("2") : TEXT("");
		USceneComponent* G = Part(*(TEXT("booth") + N), k ? O + FVector(1120, -880, 0) : Ph(0, 0), k ? 90.f : 0.f);
		D.Box(G, FVector(7, k ? 0 : 26, 108), FVector(14, k ? 78 : 122, 216), FLinearColor(0.16f, 0.06f, 0.045f)); D.Box(G, FVector(7, k ? 0 : 26, 221), FVector(24, k ? 90 : 132, 12), StSnowy);
		D.Box(G, FVector(-1, 0, 136), FVector(2, 52, 96), StSteel * 0.45f);
		// a hood with a tube under it
		D.Box(G, FVector(-22, 0, 197), FVector(44, 66, 5), FLinearColor(0.05f, 0.1f, 0.2f)); D.Box(G, FVector(-22, 0, 203), FVector(40, 60, 8), StSnowy); D.Box(G, FVector(-43, 0, 189), FVector(2, 66, 14), FLinearColor(0.05f, 0.1f, 0.2f));
		USceneComponent* Lamp = D.AddGroup(G, FVector(-24, 0, 192)); D.SeqNamed.Add(TEXT("lamp") + N, Lamp);
		D.Box(Lamp, FVector::ZeroVector, FVector(8, 48, 3), StNeon * 2.6f, FRotator::ZeroRotator, true); D.AddPointLight(Lamp, FVector(-12, 0, -8), StNeon, k ? 14.f : 11.f, k ? 900.f : 620.f, k == 0);
		// the phone. All of it can come off
		USceneComponent* Set1 = D.AddGroup(G, FVector(-2, 0, 132)); D.SeqNamed.Add(TEXT("phone") + N, Set1);
		D.Box(Set1, FVector(-7, 2, 2), FVector(14, 34, 56), StSteel * 0.7f); D.Box(Set1, FVector(-14.6f, 2, -20), FVector(2, 28, 11), StSteel); D.Box(Set1, FVector(-14.6f, 9, 22), FVector(1.4f, 14, 7), MoDark);
		for (int32 i = 0; i < 12; ++i) { D.Box(Set1, FVector(-14.6f, 5 + 5 * (i % 3), 11 - 5.4f * (i / 3)), FVector(1.6f, 3.6f, 3.6f), StSteel * 1.4f); }
		D.Box(Set1, FVector(-15, -8, 6), FVector(3, 9, 4), StBlack); D.Box(Set1, FVector(-15, -8, -14), FVector(3, 9, 4), StBlack);
		USceneComponent* Ear = D.AddGroup(G, FVector(-22, -8, 128)); D.SeqNamed.Add(TEXT("receiver") + N, Ear); Receiver(Ear);
		// the cord, down and up again
		USceneComponent* Loop = D.AddGroup(G, FVector::ZeroVector); D.SeqNamed.Add(TEXT("cord") + N, Loop);
		TArray<USceneComponent*> Pieces; for (int32 i = 0; i < 6; ++i) { Pieces.Add(D.AddShape(Loop, D.Cylinder, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.018f, 0.018f, 0.1f), StBlack)); }
		Hang(Pieces, Ear->GetComponentTransform().TransformPosition(FVector(0, 0, -11)), Set1->GetComponentTransform().TransformPosition(FVector(-13, -13, -24)));
		// what it was connected to: a cable out of the bottom, a hand long, and then nothing
		D.AddShape(G, D.Cylinder, FVector(-6, 12, 94), FRotator(4, 0, 6), FVector(0.03f, 0.03f, 0.24f), StBlack); for (int32 i = 0; i < 3; ++i) { D.AddShape(G, D.Cylinder, FVector(-7, 10 + 2 * i, 80), FRotator(8, 0, 22 - 22 * i), FVector(0.008f, 0.008f, 0.07f), FLinearColor(0.7f, 0.3f, 0.08f)); }
	}
	// a newspaper box, long empty
	USceneComponent* Rack = Part(TEXT("rack"), Ph(16, -106));
	D.Box(Rack, FVector(0, 0, 48), FVector(44, 50, 92), FLinearColor(0.05f, 0.12f, 0.28f)); D.Box(Rack, FVector(-22.6f, 0, 64), FVector(1, 38, 40), MoDark);
	D.AddPointLight(D.Root, Ph(330, -480, 380), FLinearColor(0.58f, 0.7f, 1.f), 9.f, 1500.f, true);
}

/** What is held to the ear. Its length is along Z, and it is hollow towards +X. */
void FWRStopA::Receiver(USceneComponent* On)
{
	D.AddShape(On, D.Cylinder, FVector(-2, 0, 0), FRotator::ZeroRotator, FVector(0.032f, 0.036f, 0.17f), StBlack);
	for (const float Z : { -9.f, 9.f }) { D.AddShape(On, D.Cylinder, FVector(0, 0, Z), FRotator(90, 0, 0), FVector(0.06f, 0.06f, 0.05f), StBlack); }
}

/** Six pieces of cord between two points, as deep as its length lets it sag. */
void FWRStopA::Hang(const TArray<USceneComponent*>& Pieces, const FVector& A, const FVector& B)
{
	const double Far = FVector::Dist(A, B), Long = FMath::Max(92., Far + 4.), Deep = FMath::Max(FMath::Sqrt(0.375 * Far * (Long - Far)), 0.42 * (Long - Far));
	const auto At = [&](double U) { return A + (B - A) * U - FVector(0, 0, 4. * Deep * U * (1. - U)) + FVector(-5, -7, 0) * FMath::Sin(PI * U); };
	const int32 Num = Pieces.Num();
	for (int32 i = 0; i < Num; ++i)
	{
		const FVector P0 = At((double)i / Num), P1 = At((double)(i + 1) / Num), Leg = P1 - P0;
		if (Pieces[i]) { Pieces[i]->SetWorldLocationAndRotation((P0 + P1) * 0.5, FRotationMatrix::MakeFromZ(Leg).Rotator()); Pieces[i]->SetRelativeScale3D(FVector(0.018, 0.018, (Leg.Size() + 1.) / 100.)); }
	}
}

/** The cord goes along with the receiver: with the one in the hand or on the hook, and from T on with the other. */
void FWRStopA::Cord(USceneComponent* First, USceneComponent* Then, float T)
{
	USceneComponent* Loop = Part(TEXT("cord")); USceneComponent* Set1 = Part(TEXT("phone"));
	if (!First || !Then || !Loop || !Set1) { return; }
	Show(Loop, 0.f, false);
	USceneComponent* G = D.AddGroup(D.Root, FVector::ZeroVector);
	TArray<TWeakObjectPtr<USceneComponent>> Weak;
	for (int32 i = 0; i < 6; ++i) { Weak.Add(D.AddShape(G, D.Cylinder, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.018f, 0.018f, 0.1f), StBlack)); }
	const FVector End1 = Set1->GetComponentTransform().TransformPosition(FVector(-13, -13, -24));
	TWeakObjectPtr<USceneComponent> One = First, Two = Then;
	const auto Pull = [Weak, One, Two, End1, T](float Now)
	{
		const USceneComponent* Ear = Now < T ? One.Get() : Two.Get(); if (!Ear) { return; }
		TArray<USceneComponent*> Pieces; for (const TWeakObjectPtr<USceneComponent>& X : Weak) { Pieces.Add(X.Get()); }
		Hang(Pieces, Ear->GetComponentLocation() + Ear->GetComponentRotation().RotateVector(FVector(0, 0, -11)), End1);
	};
	const TFunction<void(float)> Before = S.Tick;
	S.Tick = [Before, Pull](float Now) { if (Before) { Before(Now); } Pull(Now); };
	Pull(0.f);
	MoCue(S, S.Length - 0.001f, [Pull, Long = S.Length]() { Pull(Long); });
}

/** It rings: the receiver trembles on its hook, and the tube flickers with it. */
void FWRStopA::Ring(float From, float Till, bool bFar)
{
	const FString N = bFar ? TEXT("2") : TEXT("");
	TWeakObjectPtr<USceneComponent> Ear = Part(*(TEXT("receiver") + N)), Lamp = Part(*(TEXT("lamp") + N));
	if (!Ear.IsValid() || !Lamp.IsValid()) { return; }
	const FVector A = Ear->GetComponentLocation(); const float Yaw = (float)Ear->GetComponentRotation().Yaw;
	const TFunction<void(float)> Before = S.Tick;
	const auto Shake = [Ear, Lamp, A, Yaw, From, Till, bFar](float T)
	{
		if (!Ear.IsValid() || !Lamp.IsValid()) { return; }
		const float U = T - From; const bool bOn = U >= 0.f && T < Till && FMath::Fmod(U, 3.2f) < 1.7f;
		if (T <= Till + 0.1f) { Ear->SetWorldLocationAndRotation(A + (bOn ? FVector(0.35f * FMath::Sin(T * 71.f), 0.5f * FMath::Sin(T * 93.f), 0.4f * FMath::Abs(FMath::Sin(T * 88.f))) : FVector::ZeroVector), FRotator(0, Yaw, bOn ? 2.2f * FMath::Sin(T * 93.f) : 0.f)); }
		const bool bLit = bFar ? U >= 0.f && !(bOn && FMath::Fmod(U, 0.34f) < 0.07f) : !(bOn && FMath::Fmod(U, 0.42f) < 0.05f);
		if (Lamp->IsVisible() != bLit) { Lamp->SetVisibility(bLit, true); }
	};
	S.Tick = [Before, Shake](float T) { if (Before) { Before(T); } Shake(T); };
	Shake(0.f);
	MoCue(S, S.Length - 0.001f, [Shake, From, Till]() { Shake(FMath::Max(Till + 0.05f, From + 2.5f)); });
}

void FWRStopA::Phone(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	USceneComponent* Ear = Part(TEXT("receiver")); USceneComponent* Box1 = Part(TEXT("phone")); USceneComponent* Lamp = Part(TEXT("lamp"));
	if (!Ear || !Box1 || !Lamp) { return; }
	const FVector Hook = Ear->GetComponentLocation();
	const FVector2D Feet = MoFlat(Hook + FVector(-52, 14, 0));
	const FVector AtEar = FVector(Feet.X, Feet.Y, O.Z) + FVector(9, -14, 160);
	const FRotator Tilt(18, -64, 0);
	// from the hook to the ear in somebody's hand, and the one they hold from then on
	const auto Ear1 = [&](FMoPlayer* P) { USceneComponent* G = D.AddGroup(P->Fig.Get(), FVector(9, -14, 160), Tilt); Receiver(G); return G; };
	const TArray<FVector> Behind1 = { Ph(230, -40), Ph(300, 40), Ph(340, -110), Ph(390, -20), Ph(420, 60), Ph(450, -90) };
	Ring(-10.f, 0.05f, false);
	if (ChoiceId == TEXT("answer"))
	{
		S.Length = 13.f;
		FMoPlayer* P = Set(You, 0.f, FVector(Feet.X, Feet.Y, O.Z), 0.f, TEXT("phone_lift"), 0.8f);
		if (P)
		{
			P->Keys.Last().bMirror = true; // in the left hand: that is the side one sees
			MoSlide(S, Ear, 1.f, 1.88f, Hook, AtEar, FRotator::ZeroRotator, Tilt); Small(Ear, 1.9f, false); USceneComponent* Mine = Ear1(P); Small(Mine, 1.9f, true); Cord(Ear, Mine, 1.9f);
			MoAct(M, *P, 2.25f, TEXT("stand_phone"), true, 0.2f, 0.8f, true);
		}
		Watch(0.f, Behind1, Hook, { You });
		Still(0.f, Ph(26, -262, 152), Ph(42, 0, 142), 50.f);
		// a long time of nobody saying anything
		const float T = 5.4f;
		if (P) { MoPlace(*P, T, Feet, 0.f); MoAct(M, *P, T, TEXT("stand_phone"), true, 0.f, 0.6f, true); }
		Watch(T, { Ph(175, 48), Ph(197, 8), Ph(229, -22), Ph(234, -62), Ph(240, 60) }, Hook, { You });
		Keep(T, Ph(-60, -232, 152), Ph(120, 0, 136), 54.f);
		return;
	}
	if (ChoiceId == TEXT("refuse"))
	{
		S.Length = 13.f;
		FMoPlayer* P = Set(You, 0.f, FVector(Feet.X, Feet.Y, O.Z), 0.f, TEXT("phone_hang"));
		if (P)
		{
			P->Keys.Last().bMirror = true;
			USceneComponent* Mine = Ear1(P); Small(Mine, 1.f, false); Small(Ear, 0.f, false);
			Small(Ear, 1.f, true); MoSlide(S, Ear, 1.f, 1.8f, AtEar, Hook, Tilt, FRotator::ZeroRotator); Cord(Mine, Ear, 1.f); Sound(1.8f, TEXT("click"), 0.9f);
		}
		Watch(0.f, { Ph(230, 30), Ph(290, -70), Ph(330, 50), Ph(370, -20), Ph(400, -130) }, Hook, { You });
		Still(0.f, Ph(146, -262, 152), Ph(36, 6, 142), 48.f);
		// it hangs there. They have gone out into the road, and are still listening
		const float T = 5.6f;
		if (P) { MoPlace(*P, T, MoFlat(Ph(10, -190)), -84.f); MoStop(*P, T); MoGo(*P, T + 0.05f, { MoFlat(Ph(20, -350)) }, 72.f); MoFace(*P, T + 3.f, 96.f, 1.3f); }
		Watch(T, { Ph(-50, -342), Ph(84, -420), Ph(-44, -470), Ph(-100, -590), Ph(130, -480) }, Hook, { You });
		Keep(T, Ph(92, 74, 150), Ph(-6, -120, 124), 72.f);
		return;
	}
	if (ChoiceId == TEXT("coins"))
	{
		S.Length = 13.f;
		Ear->AttachToComponent(Box1, FAttachmentTransformRules::KeepWorldTransform); if (USceneComponent* Loop = Part(TEXT("cord"))) { Loop->AttachToComponent(Box1, FAttachmentTransformRules::KeepWorldTransform); }
		S.Tick = nullptr;
		// three pulls, and it comes
		if (FMoPlayer* P = Set(L, 0.f, Ph(74, 12), 0.f, TEXT("phone_pry"), 0.95f)) { D.HoldProp(P, FMoProp::Bar, -1.f, 5.2f, O - FVector(0, 0, 600)); }
		const FVector A = Box1->GetComponentLocation();
		MoSlide(S, Box1, 0.85f, 1.15f, A, A + FVector(-1.5f, 0, 0), FRotator::ZeroRotator, FRotator(0, 0, 3)); MoSlide(S, Box1, 1.6f, 1.9f, A + FVector(-1.5f, 0, 0), A + FVector(-4, 0, -1), FRotator(0, 0, 3), FRotator(6, 0, 9));
		MoSlide(S, Box1, 2.35f, 2.8f, A + FVector(-4, 0, -1), FVector(A.X - 26, A.Y - 16, O.Z + 12), FRotator(6, 0, 9), FRotator(78, 0, 26));
		for (const float T : { 1.05f, 1.8f, 2.75f }) { Sound(T, T > 2.f ? TEXT("crash") : TEXT("mo_knock"), T > 2.f ? 0.35f : 0.6f); }
		Watch(0.f, { Ph(200, -100), Ph(250, 40), Ph(290, -160), Ph(330, -40), Ph(350, 60) }, Hook, { L });
		Still(0.f, Ph(60, -262, 146), Ph(40, 4, 124), 52.f);
		// two holes and two wires, and what was in it, counted out by the quarter
		const float T = 5.2f;
		const FVector Top = Ph(16, -106, 94);
		Show(Box1, T, false);
		USceneComponent* Bare = D.AddGroup(D.Root, Ph(3, 0, 132)); D.Box(Bare, FVector(0.6f, 2, 2), FVector(1, 34, 56), FLinearColor(0.025f, 0.02f, 0.02f)); for (int32 i = 0; i < 2; ++i) { D.AddShape(Bare, D.Cylinder, FVector(-7, -3 + 9 * i, 4 - 8 * i), FRotator(60, 20 - 50 * i, 0), FVector(0.012f, 0.012f, 0.18f), i ? FLinearColor(0.5f, 0.05f, 0.03f) : FLinearColor(0.7f, 0.3f, 0.08f)); } Small(Bare, 2.35f, true);
		USceneComponent* Loot = D.AddGroup(D.Root, Top);
		for (int32 i = 0; i < 9; ++i) { const int32 High = 2 + (i * 5) % 4; D.AddShape(Loot, D.Cylinder, FVector(-14 + 7 * (i / 3), -16 + 7 * (i % 3), 0.5f * High), FRotator::ZeroRotator, FVector(0.05f, 0.05f, 0.01f * High), StSteel * 1.8f); }
		for (int32 i = 0; i < 14; ++i) { const float X = 26.f * i; D.Box(Loot, FVector(8 + 8.5f * FMath::Cos(FMath::DegreesToRadians(X)), 13 + 8.5f * FMath::Sin(FMath::DegreesToRadians(X)), 1.4f + 0.35f * i), FVector(1.8f, 5, 1.8f), i % 5 ? FLinearColor(0.6f, 0.25f, 0.07f) : StBlack, FRotator(0, X, 0)); }
		Later(Loot, T); D.AddPointLight(D.Root, Top + FVector(-60, -40, 90), StNeon, 2.2f, 240.f, false);
		Hand(L, T, Top + FVector(4, 4, 0), 180.f, TEXT("write_on"), 38., 7., 0., 0.5f);
		if (L != You) { Set(You, T, Ph(-40, -186), 128.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoFace(*P, T + 2.2f, 158.f, 1.f); } }
		Watch(T, { Ph(-150, -120), Ph(-170, -210), Ph(-220, -60), Ph(-240, -170) }, Hook, { L, You });
		Keep(T, Ph(158, -204, 158), Ph(-4, -72, 130), 64.f);
		return;
	}
	// they turn their backs on it. It stops. Then it is the other one
	S.Length = 13.f;
	const float T = 5.6f;
	S.Tick = nullptr;
	Ring(-0.3f, 2.4f, false); Ring(T + 1.6f, 99.f, true);
	TArray<FString> All = Party; All.Insert(You, 0);
	const FVector From[6] = { Ph(150, -60), Ph(190, 20), Ph(210, -130), Ph(260, -50), Ph(280, 40), Ph(300, -150) }, To1[6] = { Ph(40, -250), Ph(120, -210), Ph(-40, -300), Ph(180, -300), Ph(90, -330), Ph(-120, -240) };
	for (int32 i = 0; i < All.Num() && i < 6; ++i)
	{
		FMoPlayer* P = Set(All[i], 0.f, From[i], MoYaw(MoFlat(From[i]), MoFlat(Hook))); if (!P) { continue; }
		MoGo(*P, 0.7f + 0.22f * i, { MoFlat(From[i] + FVector(-330, -90 + 20 * i, 0)) }, 80.f + 4.f * (i % 3));
		// the heads come round one after the other
		MoPlace(*P, T, MoFlat(To1[i]), 176.f + 14.f * (i % 3)); MoStop(*P, T); MoFace(*P, T + 2.f + 0.35f * ((i * 2) % 5), MoYaw(MoFlat(To1[i]), MoFlat(O + FVector(1120, -880, 0))) + 5.f * (i % 3) - 5.f, 0.8f);
	}
	Still(0.f, Ph(-86, -220, 146), Ph(100, 0, 134), 60.f);
	Keep(T, O + FVector(1330, -1230, 160), O + FVector(1024, -384, 142), 48.f);
}

// ------------------------------------------------------------------ the laundromat, on the empty lot across the street, its front to the road. Its own places: how far out of the door, how far to the right. Its floor is 14 up

USceneComponent* FWRStopA::Blanket(USceneComponent* On, const FVector& Where, int32 i, bool bLoose)
{
	static const FLinearColor Wool[4] = { FLinearColor(0.36f, 0.07f, 0.04f), FLinearColor(0.09f, 0.15f, 0.26f), FLinearColor(0.4f, 0.32f, 0.16f), FLinearColor(0.1f, 0.2f, 0.12f) };
	USceneComponent* G = D.AddGroup(On, Where);
	const FLinearColor Cloth = Wool[i % 4], Band = Wool[(i + 2) % 4] * 1.2f;
	if (bLoose) // tumbled together in a drum
	{
		for (int32 k = 0; k < 5; ++k) { const float A = 40.f + 48.f * k; D.AddShape(G, D.Sphere, FVector(-6 + 5 * (k % 3), 17 * FMath::Cos(FMath::DegreesToRadians(A)), -17 * FMath::Sin(FMath::DegreesToRadians(A))), FRotator(20 * k, 30 * k, A), FVector(0.4f, 0.36f, 0.2f + 0.04f * (k % 2)), k % 3 == 1 ? Band : Cloth); }
		return G;
	}
	// over both arms, more than one can see over
	for (int32 k = 0; k < 3; ++k) { D.AddShape(G, D.Sphere, FVector(-2 + 3 * k, 3 * k - 3, 6 + 11 * k), FRotator(4 * k, 9 * k, 5 - 5 * k), FVector(0.4f - 0.04f * k, 0.62f - 0.08f * k, 0.2f), k == 1 ? Band : Cloth); }
	D.Box(G, FVector(15, -6, -12), FVector(4, 40, 40), Cloth, FRotator(6, 3, 0)); D.Box(G, FVector(18, -6, -26), FVector(3, 40, 5), Band, FRotator(6, 3, 0));
	return G;
}

void FWRStopA::WashSet()
{
	const FLinearColor Wall(0.4f, 0.45f, 0.42f), Enamel(0.62f, 0.64f, 0.63f), Glow(1.f, 0.56f, 0.24f);
	USceneComponent* G = Part(TEXT("wash"), Rm(0, 0), -90.f); // +X goes in, +Y to the right
	D.Box(G, FVector(217, 0, 7), FVector(440, 612, 14), FLinearColor(0.26f, 0.27f, 0.25f)); D.Box(G, FVector(600, 180, 7), FVector(330, 256, 14), FLinearColor(0.12f, 0.115f, 0.1f));
	for (const float Y : { -306.f, 306.f }) { D.Box(G, FVector(217, Y, 142), FVector(442, 8, 260), Wall); }
	D.Box(G, FVector(438, -50, 142), FVector(8, 512, 260), Wall); D.Box(G, FVector(438, 300, 142), FVector(8, 12, 260), Wall); D.Box(G, FVector(438, 250, 250), FVector(8, 96, 44), Wall);
	D.Box(G, FVector(217, 0, 276), FVector(460, 630, 10), Wall * 0.8f); D.Box(G, FVector(217, 0, 289), FVector(450, 620, 16), StSnowy);
	// the front: glass from the knee up, the door on the right
	D.Box(G, FVector(0, -92, 34), FVector(8, 424, 40), Wall * 0.6f); D.Box(G, FVector(0, 262, 34), FVector(8, 84, 40), Wall * 0.6f); for (const float Y : { -304.f, -92.f, 120.f, 222.f, 304.f }) { D.Box(G, FVector(0, Y, 142), FVector(7, 6, 260), StSteel * 0.5f); }
	D.Box(G, FVector(-8, 0, 256), FVector(14, 620, 44), FLinearColor(0.05f, 0.16f, 0.24f)); Capitals(G, FVector(-16, -184, 241), TEXT("LAUNDRY"), 6.4f, 56.f, FLinearColor(0.6f, 0.9f, 1.f) * 0.9f, true);
	// four dryers against the back wall, hollow, each with a round door on hinges and somebody's wash in it
	for (int32 i = 0; i < 4; ++i)
	{
		const float Y = -165.f + 100.f * i;
		USceneComponent* Dry = D.AddGroup(G, FVector(350, Y, 80));
		D.Box(Dry, FVector(40, 0, -51), FVector(80, 96, 30), Enamel); D.Box(Dry, FVector(40, 0, 46), FVector(80, 96, 20), Enamel); for (const float Q : { -42.f, 42.f }) { D.Box(Dry, FVector(40, Q, 0), FVector(80, 12, 74), Enamel); } D.Box(Dry, FVector(81, 0, 0), FVector(3, 80, 80), FLinearColor(0.2f, 0.2f, 0.2f));
		for (int32 k = 0; k < 4; ++k) { D.Box(Dry, FVector(1, k % 2 ? 30.f : -30.f, k / 2 ? 30.f : -30.f), FVector(3, 24, 24), Enamel, FRotator(0, 0, 45)); }
		D.Box(Dry, FVector(-1, 0, 47), FVector(2, 88, 13), FLinearColor(0.08f, 0.09f, 0.1f)); D.AddShape(Dry, D.Cylinder, FVector(-3, 30, 47), FRotator(90, 0, 0), FVector(0.08f, 0.08f, 0.04f), StSteel);
		USceneComponent* Warm = D.AddGroup(Dry, FVector::ZeroVector); D.SeqNamed.Add(FString::Printf(TEXT("warm%d"), i), Warm);
		D.AddShape(Warm, D.Sphere, FVector(-3, -34, 47), FRotator::ZeroRotator, FVector(0.04f), FLinearColor(1.f, 0.3f, 0.05f) * 6.f, true, false); D.AddPointLight(Warm, FVector(30, 0, 24), Glow, 1.5f, 170.f, false);
		USceneComponent* Load = Blanket(Dry, FVector(40, 0, 0), i, true); D.SeqNamed.Add(FString::Printf(TEXT("load%d"), i), Load);
		if (i == 1) { for (int32 k = 0; k < 3; ++k) { USceneComponent* Sock = D.AddGroup(Load, FVector(-26, 14 * k - 12, -12 - 5 * (k % 2)), FRotator(0, 0, 50 * k)); D.Box(Sock, FVector(0, 0, 3), FVector(2, 4, 9), k % 2 ? FLinearColor(0.75f, 0.6f, 0.1f) : FLinearColor(0.7f, 0.25f, 0.3f)); D.Box(Sock, FVector(0, 3, -2), FVector(2, 8, 4), FLinearColor(0.75f, 0.74f, 0.7f)); } }
		USceneComponent* Lid = D.AddGroup(Dry, FVector(-4, -38, 0)); D.SeqNamed.Add(FString::Printf(TEXT("round%d"), i), Lid);
		for (int32 k = 0; k < 16; ++k) { const float A = 22.5f * k; D.Box(Lid, FVector(0, 38 + 34 * FMath::Cos(FMath::DegreesToRadians(A)), 34 * FMath::Sin(FMath::DegreesToRadians(A))), FVector(5, 7, 14.5f), StSteel, FRotator(0, 0, -A)); } D.Box(Lid, FVector(-4, 71, 0), FVector(5, 4, 14), StTin);
	}
	// washers down the left side, a table down the right, a long bench in the middle, and a soap machine
	for (int32 i = 0; i < 3; ++i) { D.Box(G, FVector(80 + 72 * i, -270, 60), FVector(68, 66, 92), Enamel); D.Box(G, FVector(80 + 72 * i, -264, 107), FVector(56, 48, 3), Enamel * 0.7f); D.Box(G, FVector(80 + 72 * i, -296, 116), FVector(66, 10, 20), Enamel * 0.8f); }
	D.Box(G, FVector(170, 272, 96), FVector(170, 58, 5), FLinearColor(0.5f, 0.42f, 0.3f)); for (const float X : { 92.f, 248.f }) { D.Box(G, FVector(X, 272, 54), FVector(5, 50, 80), StSteel * 0.6f); }
	D.Box(G, FVector(186, -30, 57), FVector(38, 330, 5), FLinearColor(0.55f, 0.25f, 0.05f)); for (const float Y : { -170.f, -30.f, 110.f }) { D.Box(G, FVector(186, Y, 34), FVector(30, 6, 40), StSteel * 0.6f); }
	D.Box(G, FVector(16, -190, 200), FVector(4, 90, 50), StPaper); for (int32 i = 0; i < 4; ++i) { D.Box(G, FVector(18.4f, -194 + 4 * (i % 2), 216 - 10 * i), FVector(0.6f, 66 - 9 * (i % 3), 4), MoDark); }
	for (int32 i = 0; i < 2; ++i) { D.Box(G, FVector(220, -150 + 300 * i, 269), FVector(170, 12, 5), StNeon * 2.4f, FRotator::ZeroRotator, true); D.AddPointLight(G, FVector(200, -150 + 300 * i, 236), FLinearColor(1.f, 0.96f, 0.86f), 15.f, 820.f, i == 1); }
	D.AddPointLight(G, FVector(-90, 0, 190), FLinearColor(1.f, 0.93f, 0.8f), 9.f, 760.f, false);
	// the back room: a cot, a shelf, a water heater. No light until somebody pulls the cord
	for (const float Y : { 54.f, 308.f }) { D.Box(G, FVector(600, Y, 142), FVector(330, 8, 260), Wall * 0.35f); } D.Box(G, FVector(766, 181, 142), FVector(8, 262, 260), Wall * 0.35f); D.Box(G, FVector(600, 181, 276), FVector(330, 262, 10), Wall * 0.3f);
	D.Box(G, FVector(716, 214, 50), FVector(66, 176, 7), FLinearColor(0.16f, 0.18f, 0.12f)); for (const float Y : { 136.f, 292.f }) { for (const float X : { 690.f, 742.f }) { D.Box(G, FVector(X, Y, 32), FVector(4, 4, 36), StSteel * 0.6f); } }
	D.AddShape(G, D.Sphere, FVector(718, 276, 58), FRotator(0, 6, 0), FVector(0.44f, 0.34f, 0.16f), StPaper); D.AddShape(G, D.Sphere, FVector(714, 196, 56), FRotator(0, 9, 0), FVector(0.6f, 1.2f, 0.18f), FLinearColor(0.2f, 0.07f, 0.05f)); // thrown back, as somebody gets up
	for (int32 r = 0; r < 3; ++r) { D.Box(G, FVector(560, 288, 60 + 48 * r), FVector(130, 30, 3), StPlank * 1.6f); for (int32 i = 0; i < 6; ++i) { if (r == 1 && i >= 4) { continue; } D.Box(G, FVector(506 + 21 * i, 286, 71 + 48 * r + (i % 3)), FVector(14, 18, 19 + 2 * (i % 3)), i % 2 ? FLinearColor(0.08f, 0.2f, 0.4f) : FLinearColor(0.6f, 0.35f, 0.06f)); } } for (const float X : { 498.f, 622.f }) { D.Box(G, FVector(X, 288, 100), FVector(4, 28, 172), StPlank); }
	USceneComponent* Aid = D.AddGroup(G, FVector(600, 280, 119)); D.SeqNamed.Add(TEXT("aid"), Aid); AidBox(Aid);
	D.AddShape(G, D.Cylinder, FVector(566, 92, 100), FRotator::ZeroRotator, FVector(0.56f, 0.56f, 1.5f), Enamel * 0.6f); D.AddShape(G, D.Sphere, FVector(566, 92, 176), FRotator::ZeroRotator, FVector(0.56f, 0.56f, 0.16f), Enamel * 0.6f);
	D.AddShape(G, D.Cylinder, FVector(552, 126, 150), FRotator::ZeroRotator, FVector(0.055f, 0.055f, 2.3f), FLinearColor(0.55f, 0.22f, 0.07f)); D.AddShape(G, D.Cylinder, FVector(584, 124, 150), FRotator::ZeroRotator, FVector(0.055f, 0.055f, 2.3f), FLinearColor(0.12f, 0.2f, 0.3f)); D.AddShape(G, D.Cylinder, FVector(552, 112, 170), FRotator(0, 0, 90), FVector(0.05f, 0.05f, 0.3f), FLinearColor(0.55f, 0.22f, 0.07f));
	USceneComponent* Bulb = D.AddGroup(G, FVector(600, 176, 226)); D.SeqNamed.Add(TEXT("bulb"), Bulb);
	D.AddShape(Bulb, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.08f, 0.08f, 0.11f), MoWarm * 12.f, true, false); D.AddPointLight(Bulb, FVector(0, 0, -10), MoWarm, 11.f, 560.f, true);
	Bulb->SetVisibility(false, true); D.AddShape(G, D.Cylinder, FVector(600, 176, 250), FRotator::ZeroRotator, FVector(0.01f, 0.01f, 0.4f), MoDark);
	D.AddPointLight(D.Root, Rm(420, -300, 380), FLinearColor(0.58f, 0.7f, 1.f), 9.f, 1500.f, true);
}

void FWRStopA::AidBox(USceneComponent* On) { D.Box(On, FVector::ZeroVector, FVector(30, 24, 20), FLinearColor(0.66f, 0.66f, 0.62f)); for (const float X : { -15.4f, 15.4f }) { D.Box(On, FVector(X, 0, 0), FVector(0.6f, 12, 4), StRed); D.Box(On, FVector(X, 0, 0), FVector(0.6f, 4, 12), StRed); } for (const float Y : { -12.4f, 12.4f }) { D.Box(On, FVector(0, Y, 0), FVector(13, 0.6f, 4), StRed); D.Box(On, FVector(0, Y, 0), FVector(4, 0.6f, 13), StRed); } }

/** The drums turn until this second, all four, and the lamps on them go out with it. */
void FWRStopA::Spin(float Till)
{
	TArray<TWeakObjectPtr<USceneComponent>> Loads, Lamps;
	for (int32 i = 0; i < 4; ++i) { Loads.Add(Part(*FString::Printf(TEXT("load%d"), i))); Lamps.Add(Part(*FString::Printf(TEXT("warm%d"), i))); }
	const auto Turn = [Loads, Lamps, Till](float T)
	{
		const float U = FMath::Min(T, Till);
		for (int32 i = 0; i < 4; ++i)
		{
			if (Loads[i].IsValid()) { Loads[i]->SetRelativeRotation(FRotator(0, 0, FMath::Fmod(U * (150.f + 9.f * i) + 70.f * i, 360.f))); }
			const bool bLit = T < Till; if (Lamps[i].IsValid() && Lamps[i]->IsVisible() != bLit) { Lamps[i]->SetVisibility(bLit, true); }
		}
	};
	S.Tick = Turn; Turn(0.f);
	MoCue(S, S.Length - 0.001f, [Turn, Long = S.Length]() { Turn(Long); });
}

void FWRStopA::Dryers(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead(), H = Other();
	if (!Part(TEXT("wash"))) { return; }
	const double F = 14.;
	const auto OpenLid = [&](int32 i, float T0, float T1) { if (USceneComponent* Lid = Part(*FString::Printf(TEXT("round%d"), i))) { const FVector A = Lid->GetComponentLocation(); if (T1 <= 0.f) { Lid->SetWorldRotation(FRotator(0, 30, 0)); } else { MoSlide(S, Lid, T0, T1, A, A, FRotator(0, -90, 0), FRotator(0, 30, 0)); Sound(T0, TEXT("click"), 0.6f); } } };
	const auto Empty = [&](int32 i, float T) { if (USceneComponent* Load = Part(*FString::Printf(TEXT("load%d"), i))) { Show(Load, T, false); } };
	/** An armful, from T on, with a little steam. */
	const auto Armful = [&](FMoPlayer* P, int32 i, float T) { if (!P) { return; } USceneComponent* B = Blanket(P->Fig.Get(), FVector(33, 0, 104), i, false); Small(B, T, true); if (USceneComponent* Air = D.AddPuff(B, FVector(4, 0, 58), 30.f, 34.f, FLinearColor(0.6f, 0.6f, 0.6f), 0.14f)) { (void)Air; } };
	const auto Drum = [&](int32 i, double Out1 = 0.) { return Rm(-352 + Out1, -165 + 100 * i); };
	if (ChoiceId == TEXT("take") && Text.Contains(TEXT("Armfuls")))
	{
		S.Length = 13.f;
		Spin(0.02f);
		// a door, both arms in, and out with it
		const auto Hauls = [&](const FString& Who, int32 i, float T)
		{
			OpenLid(i, T + 0.2f, T + 0.9f); Empty(i, T + 2.f);
			FMoPlayer* P = Hand(Who, 0.f, Drum(i), -90.f, TEXT("take_out"), 60., 8., F, 0.7f); if (!P) { return; }
			P->Keys.Last().T = 0.f; MoAct(M, *P, T + 2.f, TEXT("coats"), true, 0.45f); Armful(P, i, T + 2.f);
		};
		Hauls(L, 1, 0.f); if (H != L) { Hauls(H, 3, 0.9f); }
		Watch(0.f, { Rm(-90, 60, F), Rm(-60, 160, F), Rm(-110, -90, F), Rm(-50, -40, F) }, Drum(2), { L, H });
		Still(0.f, Rm(-186, -286, F + 148), Rm(-316, 60, F + 110), 58.f);
		// at the car, and nobody wants to put theirs down
		const float T = 5.8f;
		TArray<FString> All = Party; All.Insert(You, 0);
		static const float Stands[6][3] = { { -40, 214, 74 }, { 40, 246, 164 }, { -136, 262, 40 }, { 136, 224, 122 }, { 232, 226, 150 }, { -186, 238, 40 } };
		for (int32 i = 0; i < All.Num() && i < 6; ++i) { FMoPlayer* P = Set(All[i], T, W(Stands[i][0], Stands[i][1]), Stands[i][2], i == 1 ? TEXT("cradle") : i < 4 ? TEXT("coats") : TEXT("warm_hands")); if (i < 4) { Armful(P, i, T); if (P) { MoFace(*P, T + 1.4f + 0.5f * i, Stands[i][2] + (i % 2 ? -16.f : 14.f), 1.2f); } } }
		D.AddPointLight(D.Root, W(-60, 420, 260), FLinearColor(1.f, 0.86f, 0.66f), 17.f, 760.f, true);
		Keep(T, W(-90, 610, 150), W(14, 180, 124), 64.f);
		return;
	}
	if (ChoiceId == TEXT("take"))
	{
		S.Length = 13.f;
		Spin(0.02f);
		OpenLid(1, 0.f, 0.f); Empty(1, 0.f);
		if (H != L) { FMoPlayer* P = Set(H, 0.f, Rm(-240, 60, F), 118.f, TEXT("coats")); Armful(P, 1, 0.f); }
		// what comes out last is small
		const auto Little = [&](USceneComponent* On, const FVector& Where, const FRotator& Rot)
		{
			USceneComponent* G = D.AddGroup(On, Where, Rot);
			for (int32 k = 0; k < 4; ++k) { USceneComponent* Sock = D.AddGroup(G, FVector(1.5f * k, -11 + 7.5f * k, 0), FRotator(0, 0, 14 * k - 20)); D.Box(Sock, FVector(0, 0, 5), FVector(2, 5.5f, 11), k % 2 ? FLinearColor(0.75f, 0.6f, 0.1f) : FLinearColor(0.7f, 0.2f, 0.26f)); D.Box(Sock, FVector(0, 4, -2), FVector(2.2f, 11, 5), FLinearColor(0.75f, 0.74f, 0.7f)); }
			return G;
		};
		FMoPlayer* P = Hand(L, 0.f, Drum(1), -90.f, TEXT("take_out"), 60., 8., F, 0.7f);
		if (P) { MoAct(M, *P, 1.4f, TEXT("tie_bag"), true, 0.5f, 0.3f); USceneComponent* G = Little(P->Fig.Get(), FVector(42, 0, 104), FRotator(-20, 0, 0)); Small(G, 5.4f, false); Small(G, 1.3f, true); }
		Watch(0.f, { Rm(-120, -20, F), Rm(-90, 110, F), Rm(-60, 10, F), Rm(-50, 190, F) }, Drum(1), { L, H });
		Still(0.f, Rm(-330, -288, F + 132), Rm(-290, -40, F + 116), 62.f);
		// from in there: they go back
		const float T = 5.4f;
		FMoPlayer* Q = Set(L, T, Rm(-290, -65, F), -90.f, TEXT("kneel_work"), 0.4f); (void)Q;
		USceneComponent* Back1 = Little(D.Root, Rm(-346, -65, 76), FRotator(0, 90, 0)); Small(Back1, T, true);
		MoSlide(S, Back1, T + 1.f, T + 2.2f, Rm(-346, -65, 76), Rm(-372, -62, 62), FRotator(0, 90, 0), FRotator(24, 90, 0));
		D.AddPointLight(D.Root, Rm(-404, -65, 104), FLinearColor(1.f, 0.8f, 0.56f), 0.9f, 170.f, false);
		if (H != L) { FMoPlayer* K = Set(H, T, Rm(-190, -150, F), -70.f, TEXT("coats")); (void)K; }
		Watch(T, { Rm(-90, 0, F), Rm(-60, 60, F), Rm(-50, -80, F), Rm(-40, 130, F) }, Drum(1), { L, H });
		Keep(T, Rm(-427, -65, 70), Rm(-300, -65, 99), 88.f);
		return;
	}
	if (ChoiceId == TEXT("wait"))
	{
		S.Length = 13.5f;
		const float Halt1 = 3.6f, T = 6.4f;
		Spin(Halt1); Sound(Halt1, TEXT("click"), 0.9f);
		TArray<FString> All = Party; All.Insert(You, 0);
		static const TCHAR* Sits[6] = { TEXT("hall_sit"), TEXT("sit_stare"), TEXT("kid_sleep"), TEXT("sit_look"), TEXT("hall_sit"), TEXT("sit_stare") };
		static const int32 Place[6] = { 2, 3, 1, 4, 0, 5 };
		for (int32 i = 0; i < All.Num() && i < 6; ++i)
		{
			const double R = -165. + 54. * Place[i];
			for (int32 k = 0; k < 2; ++k)
			{
				const float From = k ? T : 0.f;
				FMoPlayer* P = Set(All[i], From, Rm(-184, R, F), -90.f + 4.f * (i % 3) - 4.f, Sits[i], 0.7f + 0.06f * i); if (!P) { continue; }
				if (!k && i != 2) { MoAct(M, *P, Halt1 + 0.4f + 0.3f * ((i * 2) % 3), TEXT("sit_up_at"), true, 0.4f); }
			}
			// boots, side by side, as near to the warm air as they go
			for (const float Q : { -8.f, 8.f }) { D.Box(D.Root, Rm(-312, R + Q, F + 5), FVector(11, 26, 10), FLinearColor(0.07f, 0.045f, 0.03f) * (1.f + 0.4f * (i % 2))); D.Box(D.Root, Rm(-304, R + Q, F + 15), FVector(11, 12, 16), FLinearColor(0.07f, 0.045f, 0.03f) * (1.f + 0.4f * (i % 2))); }
		}
		Still(0.f, Rm(-118, 262, F + 142), Rm(-286, -50, F + 82), 60.f);
		// the door, the road, and nobody on it
		Keep(T, Rm(-340, 176, F + 128), Rm(-150, -20, F + 100), 76.f);
		return;
	}
	if (ChoiceId == TEXT("swap"))
	{
		S.Length = 12.5f;
		Spin(0.02f);
		for (int32 i = 0; i < 4; ++i) { if (i != 2) { OpenLid(i, 0.f, 0.f); } Empty(i, 0.f); }
		// where they will see it
		const FVector Spot1 = Rm(-366, 35, F + 122.5);
		USceneComponent* Food = D.AddGroup(D.Root, Spot1); Tin(Food, FVector(0, 0, 7), 0, true)->SetRelativeScale3D(FVector(0.1f, 0.1f, 0.14f)); D.AddShape(Food, D.Cylinder, FVector(0, 0, 14.4f), FRotator::ZeroRotator, FVector(0.098f, 0.098f, 0.01f), StSteel * 1.4f);
		Hand(You, 0.f, Spot1, -90.f, TEXT("hand_on"), 50., 14., F, 0.5f);
		MoSlide(S, Food, 0.f, 1.f, Rm(-324, 10, F + 98), Rm(-346, 22, F + 116), FRotator::ZeroRotator, FRotator::ZeroRotator); MoSlide(S, Food, 1.001f, 1.8f, Rm(-346, 22, F + 116), Spot1, FRotator::ZeroRotator, FRotator::ZeroRotator); Sound(1.8f, TEXT("click"), 0.6f);
		const TArray<FVector> Off = { Rm(-190, 150, F), Rm(-120, 60, F), Rm(-90, 190, F), Rm(-60, 110, F), Rm(-240, 210, F) };
		for (int32 i = 0; i < Party.Num() && i < 5; ++i) { FMoPlayer* P = Set(Party[i], 0.f, Off[i], MoYaw(MoFlat(Off[i]), MoFlat(Spot1)) + 8.f * (i % 3) - 8.f, i < 3 ? TEXT("coats") : nullptr); if (i < 3) { Armful(P, i, 0.f); } }
		Still(0.f, Rm(-418, -176, F + 176), Rm(-326, 40, F + 138), 58.f);
		// it stands there by itself
		const float T = 5.4f;
		TArray<FString> All = Party; All.Insert(You, 0);
		static const float Leave1[6][3] = { { -96, 168, 60 }, { -36, 150, 82 }, { 54, 190, 100 }, { 70, 96, 70 }, { 130, 160, 110 }, { 150, 60, 80 } };
		for (int32 i = 0; i < All.Num() && i < 6; ++i)
		{
			const FVector P0 = Rm(Leave1[i][0], Leave1[i][1], Leave1[i][0] < 0.f ? F : 0.);
			const bool bLoad = i ? i < 4 : !Party.Num();
			FMoPlayer* P = Set(All[i], T, P0, Leave1[i][2], bLoad ? TEXT("coats") : nullptr); if (!P) { continue; }
			if (bLoad && !i) { Armful(P, 1, T); }
			if (!i) { MoFace(*P, T + 1.8f, -52.f, 1.2f); }
		}
		Keep(T, Rm(-431, 52, F + 151), Rm(-130, 94, F + 117), 71.f);
		return;
	}
	USceneComponent* Bulb = Part(TEXT("bulb")); USceneComponent* Aid = Part(TEXT("aid"));
	if (!Bulb || !Aid) { return; }
	Spin(99.f);
	if (Text.Contains(TEXT("cot")))
	{
		S.Length = 13.f;
		// dark, somebody in the door, a cord. And then a bed
		if (FMoPlayer* P = Set(L, 0.f, Rm(-404, 254, F), -90.f)) { MoGo(*P, 0.3f, { MoFlat(Rm(-540, 214)) }, 62.f); }
		Show(Bulb, 3.f, true); Sound(3.f, TEXT("click"), 0.9f);
		if (L != You) { Set(You, 0.f, Rm(-330, 262, F), -86.f); }
		Watch(0.f, { Rm(-120, 120, F), Rm(-150, -100, F), Rm(-80, 20, F), Rm(-60, 190, F) }, Drum(3), { L, You });
		Still(0.f, Rm(-750, 78, F + 146), Rm(-520, 226, F + 106), 66.f);
		const float T = 5.8f;
		// it has been slept in. The box comes off the shelf, the rest stays
		FMoPlayer* P = Hand(L, T, Rm(-600, 276), 0.f, TEXT("take_out"), 58., 8., F, 0.55f);
		if (P) { USceneComponent* G = D.AddGroup(P->Fig.Get(), FVector(40, 0, 100), FRotator(0, 90, 0)); AidBox(G); Small(G, T + 1.5f, true); MoAct(M, *P, T + 1.5f, TEXT("coats"), true, 0.5f); }
		Show(Aid, T + 1.5f, false);
		if (L != You) { Set(You, T, Rm(-398, 254, F), -90.f); }
		Watch(T, { Rm(-120, 120, F), Rm(-150, -100, F), Rm(-80, 20, F), Rm(-60, 190, F) }, Drum(3), { L, You });
		Keep(T, Rm(-452, 142, F + 152), Rm(-650, 226, F + 118), 85.f);
		return;
	}
	S.Length = 13.f;
	// one of the two pipes is cold
	Bulb->SetVisibility(true, true);
	FMoPlayer* P = Hand(L, 0.f, Rm(-552, 130), 180.f, TEXT("hand_on"), 50., 14., F, 0.75f);
	if (P) { MoAct(M, *P, 1.75f, TEXT("flinch"), false, 0.12f, 1.f, true); MoAct(M, *P, 3.3f, TEXT("hold_arm"), true, 0.35f, 1.3f); }
	Sound(1.75f, TEXT("mo_pat"), 0.7f);
	if (USceneComponent* Air = D.AddPuff(D.Root, Rm(-552, 134, F + 132), 26.f, 40.f, FLinearColor(0.7f, 0.7f, 0.7f), 0.3f)) { Later(Air, 1.75f); }
	if (L != You) { Set(You, 0.f, Rm(-650, 226, F), 126.f); }
	Watch(0.f, { Rm(-120, 120, F), Rm(-150, -100, F), Rm(-80, 20, F), Rm(-60, 190, F) }, Drum(3), { L, You });
	Still(0.f, Rm(-446, 70, F + 148), Rm(-566, 176, F + 126), 76.f);
	// in the snow, as deep as it goes
	const float T = 5.2f;
	const FVector Heap = Rm(108, -64);
	for (int32 i = 0; i < 5; ++i) { D.AddShape(D.Root, D.Sphere, Heap + FVector(-54 + 26 * i, 5 * (i % 2) - 6, 6), FRotator(0, 20 * i, 0), FVector(0.8f, 0.6f, i == 2 ? 0.76f : 0.5f - 0.08f * (i % 3)), StSnowy); }
	Set(L, T, Heap + FVector(-2, -52, 0), 90.f, TEXT("dryers_snow"));
	// up to the wrist, and red as far as one sees it
	if (FMoPlayer* Q = D.BorrowPlayer(L)) { USceneComponent* Burn = D.AddGroup(Q->Fig.Get(), FVector(49, 5, 41)); D.AddShape(Burn, D.Sphere, FVector::ZeroVector, FRotator(-20, 0, 0), FVector(0.17f, 0.125f, 0.12f), FLinearColor(0.62f, 0.05f, 0.03f)); Small(Burn, T, true); }
	for (int32 i = 0; i < 5; ++i) { const float A = 72.f * i; D.AddShape(D.Root, D.Sphere, Heap + FVector(3 + 15 * FMath::Cos(FMath::DegreesToRadians(A)), 1 + 13 * FMath::Sin(FMath::DegreesToRadians(A)), 34 + 2 * (i % 2)), FRotator(0, A, 0), FVector(0.2f, 0.17f, 0.15f), StSnowy); }
	if (L != You) { Set(You, T, Heap + FVector(66, -70, 0), 140.f, TEXT("kneel_work"), 0.35f); }
	if (USceneComponent* Air = D.AddPuff(D.Root, Heap + FVector(4, 0, 64), 24.f, 36.f, FLinearColor(0.7f, 0.7f, 0.7f), 0.16f)) { Later(Air, T); }
	Watch(T, { Rm(60, -390), Rm(120, -440), Rm(40, -470), Rm(180, -400) }, Heap, { L, You });
	D.AddPointLight(D.Root, Heap + FVector(-120, 110, 150), FLinearColor(0.62f, 0.74f, 1.f), 3.5f, 420.f, false);
	Keep(T, Heap + FVector(-176, 120, 122), Heap + FVector(20, -26, 73), 54.f);
}

// ------------------------------------------------------------------ how they begin

void FWRStopA::Intro(const FString& Id)
{
	const FString L = Lead();
	S.Length = 11.5f;
	if (Id == TEXT("s_cashier"))
	{
		S.Name = TEXT("exact change");
		ShopSet();
		const double F = 16.;
		Onlookers(0.f, { Here(196, 170), Here(214, 240), Here(256, 150), Here(240, 330), Here(300, 190), Here(200, 300) }, Here(-188, 62));
		Still(0.f, Here(650, 50, 150), Here(-60, 180, 142), 58.f);
		Still(4.f, Here(44, 20, F + 148), Here(-188, 66, F + 134), 44.f);
		Watch(7.2f, { Here(-34, 96, F), Here(20, 36, F), Here(12, 146, F), Here(24, 96, F), Here(-52, 176, F), Here(0, 186, F) }, Here(-188, 62));
		Keep(7.2f, Here(-74, -134, F + 144), Here(-92, 90, F + 130), 76.f);
	}
	else if (Id == TEXT("s_buses"))
	{
		S.Name = TEXT("nobody got off");
		BusSet();
		const auto Outside = [&](double X, double Y) { return Bu(0, 345 + X, 200 + Y); };
		Watch(0.f, { Here(230, 70), Here(270, 160), Here(300, 90), Here(340, 190), Here(350, 60), Here(390, 130) }, Bu(0, 345, 0, 0));
		Watch(7.8f, { Outside(10, 50), Outside(110, 80), Outside(200, 40), Outside(170, 150), Outside(60, 170), Outside(270, 110) }, Bu(0, 345, 0, 0));
		Still(0.f, Bu(0, -540, 700, 190), Bu(1, 200, 60, 130), 54.f);
		Still(4.2f, Bu(0, 440, 4, 238), Bu(0, -100, 0, 104), 70.f);
		Keep(7.8f, Bu(0, -90, 580, 160), Bu(1, 40, 110, 132), 62.f);
	}
	else if (Id == TEXT("s_phone"))
	{
		S.Name = TEXT("the pay phone");
		PhoneSet(); Small(Part(TEXT("lamp2")), 0.f, false);
		Ring(0.6f, 99.f, false);
		Watch(0.f, { O + FVector(60, 60, 0), O + FVector(10, 150, 0), O + FVector(120, 130, 0), O + FVector(-40, 80, 0), O + FVector(80, 210, 0), O + FVector(-60, 190, 0) }, Ph(0, 0));
		Still(0.f, O + FVector(300, 40, 152), O + FVector(1000, 190, 150), 54.f);
		Still(4.2f, Ph(120, -96, 128), Ph(4, 2, 124), 44.f);
		Watch(7.6f, { Ph(66, 38), Ph(157, 20), Ph(112, 44), Ph(200, 10), Ph(130, 74), Ph(84, 74) }, Ph(0, 0));
		Keep(7.6f, Ph(210, -230, 152), Ph(82, 0, 134), 58.f);
	}
	else
	{
		S.Name = TEXT("warm clothes");
		WashSet();
		Spin(99.f);
		const double F = 14.;
		Watch(0.f, { O + FVector(60, 60, 0), O + FVector(10, 150, 0), O + FVector(120, 130, 0), O + FVector(-40, 80, 0), O + FVector(80, 210, 0), O + FVector(-60, 190, 0) }, Rm(0, 0));
		Still(0.f, Rm(540, -110, 160), Rm(-200, 6, 160), 62.f);
		Still(4.2f, Rm(-226, -20, F + 92), Rm(-352, -68, F + 68), 50.f);
		Watch(7.6f, { Rm(-250, -15, F), Rm(-256, 65, F), Rm(-250, -95, F), Rm(-256, 145, F), Rm(-244, -176, F), Rm(-240, 200, F) }, Rm(-350, -20, 0));
		Keep(7.6f, Rm(110, -15, F + 162), Rm(-350, -15, F + 98), 60.f);
	}
}

void FWRStopA::Outcome(const FString& Id, const FString& ChoiceId, const FString& Text)
{
	if (Id == TEXT("s_cashier")) { Cashier(ChoiceId, Text); }
	else if (Id == TEXT("s_buses")) { Buses(ChoiceId, Text); }
	else if (Id == TEXT("s_phone")) { Phone(ChoiceId, Text); }
	else { Dryers(ChoiceId, Text); }
}
