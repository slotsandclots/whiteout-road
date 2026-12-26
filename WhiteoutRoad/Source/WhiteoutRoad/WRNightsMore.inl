// The nights n_cell, n_ringing, n_ellen, n_awake, n_birthday and n_otherfire around a fire, and n_exhaust in the car.
// Included by WRNights.inl, whose places and shots it uses.

/** Lies in the snow or on the hood: a rounded sack. */
USceneComponent* FWRNight::Sack(const FVector& Where)
{
	USceneComponent* G = D.AddGroup(D.Root, Where);
	const FLinearColor Cloth(0.13f, 0.1f, 0.055f);
	D.AddShape(G, D.Sphere, FVector(0, 0, 15), FRotator(0, 20, 0), FVector(0.56f, 0.42f, 0.38f), Cloth); D.AddShape(G, D.Sphere, FVector(14, 6, 30), FRotator(20, 0, 0), FVector(0.24f, 0.2f, 0.2f), Cloth * 0.8f);
	return G;
}
USceneComponent* FWRNight::Tin(USceneComponent* On, const FVector& Where, int32 i, bool bUp)
{
	static const FLinearColor Label[4] = { FLinearColor(0.35f, 0.04f, 0.03f), FLinearColor(0.05f, 0.14f, 0.3f), FLinearColor(0.32f, 0.22f, 0.04f), FLinearColor(0.09f, 0.2f, 0.07f) };
	return D.AddShape(On, D.Cylinder, Where, bUp ? FRotator::ZeroRotator : FRotator(90, 40.f * i, 0), FVector(0.085f, 0.085f, 0.11f), Label[i % 4]);
}
/** Somebody who is not of the party. */
FMoPlayer* FWRNight::Guest(const TCHAR* Id, bool bWoman, const FVector& Where, float Yaw, float Scale)
{
	if (FMoPlayer* P = M.Player(Id)) { return P; }
	return D.AddPlayer(bReal, Id, Id, bWoman ? TEXT("stranger_female") : TEXT("stranger_male"), Where, Yaw, MoDark, Scale);
}
/** Whoever has just been hurt. */
FString FWRNight::Hurt() const
{
	FString Old;
	for (const FWRPersonStatus& P : D.Game->GetPeopleStatus())
	{
		if (!P.Condition.Contains(TEXT("hurt")) || !(Party.Contains(P.Id) || P.Id == TEXT("player"))) { continue; }
		if (!M.WasHurt.Contains(P.Id)) { return P.Id; } // not somebody with an older wound
		if (!Old.Len()) { Old = P.Id; }
	}
	return Old.Len() ? Old : FString(TEXT("player"));
}
/** Whoever sat here with the others and is not of the party any more. */
FString FWRNight::Fell() const
{
	const TArray<FString> Ids = D.Game->GetAllCompanionIds();
	for (const TSharedPtr<FMoPlayer>& P : M.Players) { if (Ids.Contains(P->Who) && !Party.Contains(P->Who)) { return P->Who; } }
	return D.WhoFell();
}
/** Moonlight on the snow where the fire does not reach. */
void FWRNight::Moon(const FVector& Where, float Cd) { D.AddPointLight(D.Root, Where, FLinearColor(0.55f, 0.68f, 1.f), Cd, 1400.f, true); }

void FWRNight::MoreIntro(const FString& Id)
{
	const FString You = TEXT("player");
	const auto Look = [&](float T, const TCHAR* Act) { TArray<FString> All = Party; All.Insert(You, 0); for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, T + 0.3f * i, Act, true, 0.5f, 0.9f + 0.07f * (i % 3), i % 2 == 0); } } };
	if (Id == TEXT("n_cell"))
	{
		// he is there before anybody has seen him
		S.Name = TEXT("the man from the cell");
		Ring(0.f, TEXT("ground_sit"));
		const FVector Where = Woods(340, -46);
		FMoPlayer* Man = Guest(TEXT("cellman"), false, Where, In(180));
		MoAct(M, *Man, 0.f, TEXT("stand_dead"), true, 0.f); MoStop(*Man, 7.6f);
		D.HoldProp(Man, FMoProp::Bag, 0.f);
		// and a sack over the shoulder
		USceneComponent* Over = D.AddGroup(Man->Fig.Get(), FVector(-15, 17, 126));
		D.AddShape(Over, D.Sphere, FVector::ZeroVector, FRotator(14, 0, 8), FVector(0.4f, 0.42f, 0.56f), FLinearColor(0.16f, 0.12f, 0.065f)); D.AddShape(Over, D.Sphere, FVector(10, -4, 25), FRotator(30, 0, 0), FVector(0.2f, 0.16f, 0.16f), FLinearColor(0.13f, 0.1f, 0.055f));
		D.SeqNamed.Add(TEXT("over"), Over);
		Moon(Woods(520, -260, 260), 9.f);
		Beyond(0.f, false);
		Still(4.4f, Woods(130, 60, 116), Where + FVector(0, 0, 134), 52.f);
		Look(6.6f, TEXT("ground_turn"));
		Beyond(8.4f, true);
		return;
	}
	if (Id == TEXT("n_ringing"))
	{
		// heads come up one after the other. There is nothing to see out there, and it does not stop
		S.Name = TEXT("it is for you");
		Ring(0.f, TEXT("ground_sit"));
		Across(0.f, false);
		Look(2.6f, TEXT("ground_turn"));
		Face(5.f, Party.Num() ? 150.f : 178.f, false, 82.f, 32.f, -26.f);
		Moon(Woods(700, 200, 420), 14.f);
		Keep(8.2f, At(10, 220, 140), Woods(900, -30, 60), 46.f);
		return;
	}
	if (Id == TEXT("n_ellen"))
	{
		// she faces the fire. He does not
		S.Name = TEXT("two at the edge of the light");
		Ring(0.f, TEXT("ground_sit"));
		
		FMoPlayer* She = Guest(TEXT("cellarwoman"), true, Hers(), In(180), 0.94f);
		FMoPlayer* He = Guest(TEXT("cellarman"), false, His(), In(0), 1.07f);
		MoAct(M, *He, 0.f, TEXT("stand_dead"), true, 0.f);
		MoAct(M, *She, 0.f, TEXT("hall_welcome"), true, 0.f, 0.6f);
		Moon(Woods(560, 220, 280), 10.f);
		Beyond(0.f, false);
		Still(4.4f, Woods(120, -20, 134), Woods(340, -22, 146), 48.f);
		Look(5.4f, TEXT("ground_turn"));
		Beyond(8.4f, true);
		return;
	}
	if (Id == TEXT("n_awake"))
	{
		// everybody lies. One head comes up, then the one beside it
		S.Name = TEXT("you awake");
		Lying(0.f);
		Still(0.f, At(-16, 420, 190), At(176, 80, 20), 46.f);
		if (FMoPlayer* P = D.BorrowPlayer(Lead())) { MoAct(M, *P, 3.4f, TEXT("lie_wake"), true, 0.4f); }
		if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 6.4f, TEXT("lie_wake"), true, 0.4f, 1.f, true); }
		Heads(4.8f, true);
		return;
	}
	if (Id == TEXT("n_birthday"))
	{
		S.Name = TEXT("what day is it");
		Ring(0.f, TEXT("ground_sit"));
		Across(0.f, false);
		if (FMoPlayer* P = D.BorrowPlayer(Lead())) { MoAct(M, *P, 4.8f, TEXT("ground_turn"), true, 0.5f); MoAct(M, *P, 7.6f, TEXT("ground_away"), true, 0.4f, 0.8f); }
		if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 5.6f, TEXT("ground_turn"), true, 0.5f, 1.f, true); }
		Face(4.2f, 194, false);
		Across(8.8f, true, 34.f);
		return;
	}
	if (Id == TEXT("n_exhaust"))
	{
		// the snow has come up over the pipe. In there it is warm, and nobody minds
		Measure();
		S.During.bSeated = S.After.bSeated = true;
		S.Name = TEXT("headache");
		Drift();
		TArray<FString> All = Party; All.Insert(You, 0);
		for (int32 i = 0; i < All.Num(); ++i) { Sit(All[i], 0.f, i ? TEXT("kid_sleep") : TEXT("hall_sit")); }
		if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 6.2f, TEXT("kid_sleep"), true, 2.6f); }
		D.AddPointLight(D.Root, W(Seat.X + 30, 0, Seat.Z + 70), MoWarm, 4.f, 420.f, false);
		Still(0.f, W(Back - 330, -260, 150), W(Back + 10, 0, 62), 46.f);
		Glass(4.2f, false, 48.f);
		Inside(8.2f, true, 76.f);
		return;
	}
	// the other fire: as many as you are, on the next ridge
	S.Name = TEXT("the other fire");
	Ring(0.f, TEXT("ground_sit"));
	Ridge(true);
	const FVector Top = Up(0, 0, 60);
	Still(0.f, At(2, 420, 118), At(180, 1000, 118), 50.f);
	Look(3.2f, TEXT("ground_away"));
	// one of them waves
	Show(TEXT("arm"), 6.4f, true);
	Still(4.6f, At(170, 220, 160), Top + FVector(0, 0, 26), 12.f + 1.7f * (Party.Num() + 1));
	Keep(8.8f, At(2, 420, 118), At(180, 1000, 118), 46.f);
}

/** All of them into the car, unseen: whoever sat by the fire a moment ago does not any more. */
void FWRNight::Board() { TArray<FString> All = Party; All.Insert(TEXT("player"), 0); for (const FString& Who : All) { if (FMoPlayer* P = D.BorrowPlayer(Who)) { P->Until = 0.f; } } }
/** All of them lying round the fire, the player and the one it is about head to head on the far side. */
void FWRNight::Lying(float T)
{
	Ring(T, TEXT("lie"), TEXT("lie"), TEXT("lie"));
	if (FMoPlayer* P = Put(TEXT("player"), T, At(150, 182), In(150), TEXT("lie"))) { P->Keys.Last().bMirror = true; }
	if (Lead() != TEXT("player")) { Put(Lead(), T, At(204, 182), In(204), TEXT("lie")); }
}
/** Over the fire, low, at the two who lie there. */
void FWRNight::Heads(float T, bool bKeep)
{
	const FVector Eye = At(0, 52, 138), To = At(178, 178, 22);
	if (bKeep) { Keep(T, Eye, To, 66.f); } else { Still(T, Eye, To, 66.f); }
}

/** A hill on the other side of the clearing, with a fire on it and as many as you are. Only ever seen from far away, so they are plain shapes. */
FVector FWRNight::Up(double X, double Y, double Z) const { const FVector F = FRotator(0, Base + 180.f, 0).RotateVector(FVector(1, 0, 0)), R(-F.Y, F.X, 0); return Fire + F * (2350. + X) + R * (Y - 40.) + FVector(0, 0, 330. + Z); }
void FWRNight::Ridge(bool bLit)
{
	const FLinearColor Dark(0.01f, 0.01f, 0.012f);
	D.AddShape(D.Root, D.Sphere, Up(60, 0, -330), FRotator(0, Base, 0), FVector(15.f, 36.f, 6.62f), FLinearColor(0.4f, 0.47f, 0.58f));
	USceneComponent* Lit = D.AddGroup(D.Root, Up(0, 0, 0), FRotator(0, Base, 0));
	D.AddPointLight(Lit, FVector(0, 0, 60), FLinearColor(1.f, 0.42f, 0.14f), 60.f, 900.f, true);
	D.AddShape(Lit, D.Cone, FVector(0, 0, 34), FRotator::ZeroRotator, FVector(0.4f, 0.4f, 0.8f), FLinearColor(1.f, 0.4f, 0.1f) * 6.f, true, false);
	D.Box(Lit, FVector(0, 0, 8), FVector(18, 96, 14), FLinearColor(0.05f, 0.03f, 0.02f));
	D.SeqNamed.Add(TEXT("ridge"), Lit);
	if (!bLit) { Lit->SetVisibility(false, true); }
	const int32 Many = Party.Num() + 1;
	USceneComponent* Low = D.AddGroup(D.Root, Up(0, 0, 0), FRotator(0, Base, 0));
	USceneComponent* High = D.AddGroup(D.Root, Up(0, 0, 0), FRotator(0, Base, 0));
	for (int32 i = 0; i < Many; ++i)
	{
		const FVector P(i % 2 ? 26 : -40, (i - (Many - 1) * 0.5f) * 96.f + (i * 2 >= Many ? 60 : -60), 0);
		D.AddShape(Low, D.Sphere, P + FVector(0, 0, 34), FRotator::ZeroRotator, FVector(0.52f, 0.5f, 0.78f), Dark); D.AddShape(Low, D.Sphere, P + FVector(0, 0, 84), FRotator::ZeroRotator, FVector(0.24f, 0.24f, 0.28f), Dark);
		D.AddShape(High, D.Cylinder, P + FVector(0, 0, 44), FRotator::ZeroRotator, FVector(0.3f, 0.34f, 0.9f), Dark); D.AddShape(High, D.Sphere, P + FVector(0, 0, 112), FRotator::ZeroRotator, FVector(0.38f, 0.5f, 0.72f), Dark); D.AddShape(High, D.Sphere, P + FVector(0, 0, 162), FRotator::ZeroRotator, FVector(0.24f, 0.24f, 0.28f), Dark);
		if (i == Many - 1)
		{
			USceneComponent* Arm = D.AddGroup(D.Root, Up(0, 0, 0), FRotator(0, Base, 0));
			D.AddShape(Arm, D.Cylinder, P + FVector(0, 26, 92), FRotator(0, 0, 12), FVector(0.1f, 0.1f, 0.74f), Dark); D.AddShape(Arm, D.Sphere, P + FVector(0, 34, 130), FRotator::ZeroRotator, FVector(0.13f), Dark);
			Arm->SetVisibility(false, true);
			D.SeqNamed.Add(TEXT("arm"), Arm);
		}
	}
	High->SetVisibility(false, true);
	D.SeqNamed.Add(TEXT("low"), Low); D.SeqNamed.Add(TEXT("high"), High);
}

/** Snow blown up over the back of the car. */
void FWRNight::Drift()
{
	const FLinearColor Snow(0.62f, 0.7f, 0.8f);
	USceneComponent* G = D.AddGroup(D.Root, W(Back, 0), FRotator(0, D.Stages[Stage].CarYaw, 0));
	D.AddShape(G, D.Sphere, FVector(-40, 10, 0), FRotator::ZeroRotator, FVector(2.f, 3.2f, 1.24f), Snow); D.AddShape(G, D.Sphere, FVector(-70, -96, 0), FRotator(0, 24, 0), FVector(1.7f, 1.9f, 1.f), Snow);
	D.SeqNamed.Add(TEXT("drift"), G);
	const FVector Eye = W(Back - 330, -260, 150);
	USceneComponent* Fumes = D.AddGroup(D.Root, O);
	for (int32 i = 0; i < 6; ++i) { const FVector P0 = W(Back + 6 + 22 * i, 30 + 18 * (i % 2), 86 + 14 * (i % 3)); if (USceneComponent* Puff = D.AddPuff(Fumes, P0 - O, 90.f + 16 * i, 60.f, FLinearColor(0.3f, 0.32f, 0.36f), 0.2f)) { Puff->SetWorldRotation((Eye - P0).Rotation()); } }
	D.SeqNamed.Add(TEXT("fumes"), Fumes);
	D.AddPointLight(D.Root, W(Back - 260, -200, 260), FLinearColor(0.55f, 0.68f, 1.f), 18.f, 1100.f, true);
}

void FWRNight::Cell(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	const FVector Where = Woods(340, -46);
	FMoPlayer* Man = Guest(TEXT("cellman"), false, Where, In(180));
	if (!Man) { return; }
	MoStop(*Man, 0.f);
	Moon(Woods(560, 200, 280), 8.f);
	const auto Drop = [&](float T) { for (FMoProp& Q : Man->Props) { Show(Q.G.Get(), T, false); } Show(TEXT("over"), T, false); };
	if (ChoiceId == TEXT("listen"))
	{
		if (Text.Contains(TEXT("draws a road")))
		{
			// a road in the snow, a bridge, and a way round
			S.Length = 13.f;
			Ring(0.f, TEXT("ground_turn"));
			const FVector Map = Woods(236, 0);
			Drop(0.f);
			MoPlace(*Man, 0.f, MoFlat(Woods(292, 14)), In(180)); MoAct(M, *Man, 0.01f, TEXT("kneel_work"), true, 0.f);
			Put(You, 0.f, Woods(214, 96), In(0) - 74.f, TEXT("kneel_by"), true);
			if (Lead() != You) { Put(Lead(), 0.f, Woods(140, 40), In(0) - 24.f, TEXT("look_down"), true); }
			const FLinearColor Cut(0.05f, 0.07f, 0.1f);
			const FVector F = (Woods(1, 0) - Woods(0, 0)).GetSafeNormal2D(), R(-F.Y, F.X, 0);
			const auto Line = [&](float T, double X0, double Y0, double X1, double Y1, float Wide) { const FVector A = Map + F * X0 + R * Y0, B = Map + F * X1 + R * Y1; Later(D.Box(D.Root, (A + B) * 0.5 + FVector(0, 0, 0.9f), FVector((B - A).Size2D() + Wide, Wide, 1.f), Cut, FRotator(0, (float)(B - A).Rotation().Yaw, 0)), T); };
			Line(0.f, -20, -56, -14, -24, 3.4f); Line(1.2f, -14, -24, -20, 6, 3.4f); Line(1.9f, -20, 6, -12, 40, 3.4f); // the road
			for (int32 i = 0; i < 3; ++i) { Line(2.7f + 0.2f * i, -26 + 5 * i, 14 + 5 * i, -14 + 5 * i, 8 + 5 * i, 2.f); } // the men on it
			Line(3.6f, -14, -24, 6, -14, 2.4f); Line(4.1f, 6, -14, 10, 16, 2.4f); Line(4.6f, 10, 16, -12, 40, 2.4f); // and the way round
			Still(0.f, Woods(264, -236, 130), Woods(236, 20, 78), 62.f);
			Still(3.f, Woods(150, 4, 112), Map, 48.f);
			// he has gone. The bag has not
			Man->Until = 7.4f;
			Later(Sack(Woods(292, 14)), 7.4f);
			Prints(7.4f, { Woods(330, 20), Woods(900, 180) });
			Ring(7.4f, TEXT("ground_turn"), TEXT("ground_turn"), TEXT("ground_turn"));
			Keep(7.4f, Woods(70, -110, 128), Woods(330, 34, 34), 46.f);
			return;
		}
		// he takes his half, and takes his time
		S.Length = 13.f;
		Ring(0.f, TEXT("ground_turn"), TEXT("ground_turn"), TEXT("ground_turn"));
		const FVector Pile = Woods(250, 10);
		USceneComponent* Box = D.Box(D.Root, Pile + FVector(0, 0, 15), FVector(52, 40, 30), FLinearColor(0.2f, 0.14f, 0.08f), FRotator(0, Base + 14.f, 0));
		(void)Box;
		for (int32 i = 0; i < 10; ++i) { USceneComponent* T1 = Tin(D.Root, Pile + FVector(12.f * (i % 4) - 18, 11.f * (i / 4) - 10, 35), i, true); if (i % 2) { Show(T1, 1.4f + 0.8f * (i / 2), false); } }
		Drop(0.f);
		USceneComponent* Bag = Sack(Woods(262, 66)); Show(Bag, 7.4f, false);
		MoPlace(*Man, 0.f, MoFlat(Woods(308, 16)), In(180)); MoAct(M, *Man, 0.01f, TEXT("kneel_work"), true, 0.f);
		Still(0.f, Woods(410, 150, 150), Woods(190, -10, 56), 52.f); // over his shoulder, at all of them
		Still(4.2f, Woods(176, -70, 122), Woods(262, 24, 34), 54.f);
		if (Man->Props.Num()) { Show(Man->Props.Last().G.Get(), 7.4f, true); } Show(TEXT("over"), 7.4f, true);
		MoPlace(*Man, 7.4f, MoFlat(Woods(330, 20)), In(0)); MoStop(*Man, 7.41f); MoGo(*Man, 7.6f, { MoFlat(Gone(1000, 190)) }, 84.f);
		Keep(7.4f, Woods(92, -70, 126), Woods(420, 50, 78), 54.f); // what he has left of it, and his back
		return;
	}
	if (ChoiceId == TEXT("fire"))
	{
		const bool bWood = Text.Contains(TEXT("woodpile"));
		S.Length = 13.f;
		Lying(0.f);
		Drop(0.f);
		{ int32 n = 0; for (const FString& Else : Party) { if (Else != Lead() && ++n == 2) { Put(Else, 0.f, At(346, 190), In(346), TEXT("lie")); } } } // his place is where the second of them would lie
		const FVector Sits = At(100, 150);
		MoPlace(*Man, 0.f, MoFlat(Sits), In(100)); MoAct(M, *Man, 0.01f, TEXT("ground_sit"), true, 0.f);
		Across(0.f, false, 52.f);
		Face(3.4f, 100, false, 84.f, 36.f, -30.f);
		const float T = 7.4f;
		Man->Until = T; Dark(T); Morning(T, bWood ? Fire : D.CarPlace(Stage).GetLocation());
		if (bWood)
		{
			// what he did instead of sleeping
			USceneComponent* Pile = D.AddGroup(D.Root, At(120, 190), FRotator(0, Base + 40.f, 0));
			for (int32 Row = 0; Row < 6; ++Row) { for (int32 i = 0; i < 9 - Row; ++i) { D.AddShape(Pile, D.Cylinder, FVector(0, 15.f * i - 60 + 7.5f * Row, 8 + 13.f * Row), FRotator(90, 2.f * ((i * 7 + Row) % 5) - 4, 0), FVector(0.14f, 0.14f, 0.72f + 0.04f * (i % 3)), FLinearColor(0.12f + 0.02f * (i % 3), 0.075f, 0.04f)); } }
			Later(Pile, T);
			Prints(T, { At(112, 240), At(108, 900) });
			Keep(T, At(-30, 330, 128), At(136, 130, 30), 50.f);
			return;
		}
		// two square holes in the snow, where the cans stood
		const FTransform Car1 = D.CarPlace(Stage); const FVector P0 = Car1.GetLocation(), To = (Fire - P0).GetSafeNormal2D(), R(-To.Y, To.X, 0), Spot = P0 + To * (Measured() + 40.);
		for (const float Y : { -24.f, 24.f }) { Later(D.Box(D.Root, Spot + R * Y + FVector(0, 0, 1), FVector(34, 20, 1.2f), FLinearColor(0.16f, 0.19f, 0.25f), FRotator(0, (float)To.Rotation().Yaw + 90.f, 0)), T); }
		Aside(T, Spot);
		Prints(T, { Spot + R * 60, Spot + R * 360 - To * 160, Spot + R * 1500 - To * 900 });
		Put(You, T, Spot + To * 30 - R * 96, (float)R.Rotation().Yaw, TEXT("kneel_by"), true);
		Keep(T, Spot + To * 340 + R * 110 + FVector(0, 0, 160), Spot - R * 34 + FVector(0, 0, 74), 60.f);
		return;
	}
	if (ChoiceId == TEXT("gun"))
	{
		// over the barrel
		const bool bStays = Text.Contains(TEXT("stands for a long time"));
		S.Length = bStays ? 13.f : 10.f;
		Ring(0.f, TEXT("ground_turn"));
		FMoPlayer* P = Put(You, 0.f, Woods(214, 34), In(0), TEXT("rifle_aim"));
		if (!P) { return; }
		D.HoldProp(P, FMoProp::Rifle, 0.f);
		MoAct(M, *Man, 0.3f, TEXT("open_hands"), true, 0.5f); MoAct(M, *Man, 2.f, TEXT("step_back"), true, 0.3f); 
		Still(0.f, Woods(150, -64, 150), Woods(330, 4, 132), 62.f);
		if (!bStays)
		{
			// further out on the cut, and backwards all the way: he does not turn his back on it
			MoPlace(*Man, 3.8f, MoFlat(Woods(410, -52)), In(180)); MoAct(M, *Man, 3.8f, TEXT("step_back"), true, 0.f, 0.8f);
			Beyond(3.8f, false);
			MoFade(S, 6.5f, 7.2f, 0.f, 1.f); MoFade(S, 7.3f, 7.9f, 1.f, 0.f);
			// where he stood
			S.Length = 11.f;
			Man->Until = 7.2f;
			Prints(7.2f, { Woods(330, -40), Woods(420, -52), Woods(1200, -190) });
			Keep(7.2f, Woods(196, -120, 118), Woods(400, -56, 22), 50.f);
			return;
		}
		// where the light ends, and he does not go
		MoPlace(*Man, 4.2f, MoFlat(Woods(560, -30)), In(180)); MoAct(M, *Man, 4.21f, TEXT("stand_dead"), true, 0.f);
		Still(4.2f, Woods(330, 60, 140), Woods(560, -30, 132), 40.f);
		// from behind him, and he is still there
		Dark(8.2f, 1.4f);
		Ring(8.2f, TEXT("ground_turn"), TEXT("ground_turn"), TEXT("ground_turn"));
		Keep(8.2f, Woods(830, 84, 164), Woods(380, -50, 112), 44.f);
		return;
	}
	// rushed
	const FVector Down = Woods(352, -30);
	Ring(0.f, TEXT("ground_turn"));
	FMoPlayer* P = Put(You, 0.f, Woods(196, 26), In(0));
	if (!P) { return; }
	MoGo(*P, 0.2f, { MoFlat(Woods(296, -34)) }, 300.f, true);
	Still(0.f, Woods(20, 130, 128), Woods(320, -40, 118), 50.f);
	MoFade(S, 0.95f, 1.f, 0.f, 1.f); MoFade(S, 1.25f, 1.4f, 1.f, 0.f); // the blow itself is only heard
	Sound(0.95f, TEXT("mo_pat"), 1.f);
	if (Text.Contains(TEXT("Tins roll")))
	{
		S.Length = 11.f;
		Drop(1.f);
		Sack(Woods(318, 30))->SetWorldRotation(FRotator(0, 70, 60));
		MoPlace(*Man, 1.f, MoFlat(Down), In(180)); MoAct(M, *Man, 1.01f, TEXT("fall"), true, 0.f, 1.2f);
		for (int32 i = 0; i < 7; ++i)
		{
			const FVector A = Woods(310, 24, 5), B = Woods(256 - 11 * (i % 4), -30 + 17 * i, 5);
			USceneComponent* Prop = Tin(D.Root, A, i, false); const FRotator R0 = Prop->GetComponentRotation();
			MoSlide(S, Prop, 1.2f + 0.1f * i, 3.f + 0.24f * i, A, B, R0, FRotator(R0.Pitch, R0.Yaw + 30, R0.Roll));
			Later(Prop, 1.2f);
		}
		Still(1.f, Woods(186, 60, 24), Woods(320, 4, 24), 60.f); // low, and they come towards you
		MoPlace(*P, 5.2f, MoFlat(Woods(286, -112)), In(0) + 50.f); MoAct(M, *P, 5.2f, TEXT("kneel_by"), true, 0.f);
		Keep(5.2f, Woods(60, 116, 146), Woods(310, -36, 60), 54.f);
		return;
	}
	// two shapes, and then one of them runs
	S.Length = 11.f;
	const FString H = Hurt();
	FMoPlayer* Q = H == You ? P : D.BorrowPlayer(H);
	if (!Q) { return; }
	if (H != You) { MoPlace(*P, 1.f, MoFlat(Woods(246, -118)), In(0) - 30.f); MoAct(M, *P, 1.01f, TEXT("reel"), false, 0.f); }
	MoPlace(*Q, 1.f, MoFlat(Woods(296, -20)), In(0)); MoAct(M, *Q, 1.01f, TEXT("swing"), false, 0.f, 1.1f);
	MoPlace(*Man, 1.f, MoFlat(Woods(384, -24)), In(180)); MoAct(M, *Man, 1.02f, TEXT("swing"), false, 0.f, 1.2f, true);
	MoAct(M, *Q, 2.4f, TEXT("reel"), false, 0.1f);
	Still(1.f, Woods(150, 200, 96), Woods(326, -20, 110), 44.f);
	Sound(2.35f, TEXT("mo_pat"), 0.9f);
	// for a moment there is a blade
	USceneComponent* Knife = D.AddGroup(D.Root, Woods(340, -2, 120), FRotator(-12, In(150), 0));
	D.Box(Knife, FVector(9, 0, 0), FVector(17, 0.5f, 3.f), FLinearColor(1.5f, 1.6f, 1.75f)); D.Box(Knife, FVector(-4, 0, 0), FVector(11, 2.4f, 3), FLinearColor(0.05f, 0.03f, 0.02f)); D.AddShape(Knife, D.Sphere, FVector(-5, 0, 0), FRotator::ZeroRotator, FVector(0.1f, 0.085f, 0.1f), FLinearColor(0.02f, 0.02f, 0.022f)); D.AddShape(Knife, D.Cylinder, FVector(-26, 0, -5), FRotator(76, 0, 0), FVector(0.11f, 0.11f, 0.4f), FLinearColor(0.07f, 0.07f, 0.08f));
	Later(Knife, 1.9f); Show(Knife, 2.7f, false);
	Still(1.9f, Woods(352, 74, 124), Woods(338, -6, 119), 32.f); Still(2.7f, Woods(150, 200, 96), Woods(326, -20, 110), 44.f);
	Drop(3.f); Later(Sack(Woods(330, 40)), 3.f);
	MoFace(*Man, 3.2f, In(0), 0.4f); MoGo(*Man, 3.7f, { MoFlat(Gone(1200, 120)) }, 300.f, true);
	MoPlace(*Q, 5.2f, MoFlat(Woods(250, 0)), In(180)); MoAct(M, *Q, 5.21f, TEXT("hold_arm"), false, 0.f);
	if (H != You) { MoPlace(*P, 5.2f, MoFlat(Woods(268, -76)), In(180) - 60.f); }
	const FLinearColor Blood(0.16f, 0.004f, 0.003f);
	for (int32 i = 0; i < 9; ++i) { Later(D.AddShape(D.Root, D.Sphere, Woods(214 + 11 * (i % 3), 8 + 9 * (i / 3) + 5 * (i % 2), 1.3f), FRotator(0, 50.f * i, 0), FVector(0.05f + 0.02f * (i % 3), 0.05f, 0.012f), Blood, false, false), 5.2f); }
	Later(D.AddShape(Q->Fig.Get(), D.Sphere, FVector(15, -13, 112), FRotator::ZeroRotator, FVector(0.13f, 0.13f, 0.2f), Blood * 0.5f, false, false), 5.2f); // through the sleeve, under the other hand
	Keep(5.2f, Woods(-50, 110, 156), Woods(248, -20, 116), 52.f);
}

void FWRNight::Ringing(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	if (ChoiceId != TEXT("drive")) { Ring(0.f, TEXT("ground_turn")); }
	if (ChoiceId == TEXT("drive"))
	{
		// the pot stays
		S.Length = 11.f;
		Board();
		Leave(0.8f, 1.);
		const FVector P0 = At(24, 82);
		USceneComponent* Pot = D.AddGroup(D.Root, P0, FRotator(0, Base + 60.f, 0));
		if (!D.DinerModel(Pot, TEXT("Coffee"), FVector::ZeroVector)) { D.AddShape(Pot, D.Cylinder, FVector(0, 0, 10), FRotator::ZeroRotator, FVector(0.18f, 0.18f, 0.2f), FLinearColor(0.1f, 0.1f, 0.11f)); D.Box(Pot, FVector(-13, 0, 11), FVector(8, 2.4f, 13), FLinearColor(0.03f, 0.03f, 0.03f)); }
		for (int32 i = 0; i < FMath::Min(Party.Num() + 1, 5); ++i) { D.AddShape(D.Root, D.Cylinder, At(44 + 26 * i, 100 + 8 * (i % 2), 5), FRotator(i == 1 ? 90 : 0, 0, 0), FVector(0.09f, 0.09f, 0.1f), FLinearColor(0.35f, 0.34f, 0.3f)); }
		Keep(6.2f, At(-14, 210, 62), At(60, 40, 22), 48.f);
		return;
	}
	if (ChoiceId == TEXT("quiet"))
	{
		// it rings, and they lie there with their eyes open. Then it stops
		S.Length = 11.f;
		Lying(0.f);
		TArray<FString> All = Party; All.Insert(You, 0);
		for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 5.4f + 0.2f * i, TEXT("lie_wake"), true, 0.3f, 1.1f, i == 0); } }
		Still(0.f, At(-16, 420, 190), At(176, 80, 20), 46.f);
		Heads(4.f, false);
		Moon(Woods(700, 200, 420), 14.f);
		Keep(7.6f, At(10, 270, 170), Woods(900, -30, 10), 50.f);
		return;
	}
	// a stump, and a telephone on it
	const FVector St = Woods(780, 30);
	USceneComponent* Stump = D.AddGroup(D.Root, St, FRotator(0, Base + 200.f, 0));
	D.AddShape(Stump, D.Cylinder, FVector(0, 0, 34), FRotator::ZeroRotator, FVector(0.52f, 0.5f, 0.68f), FLinearColor(0.09f, 0.06f, 0.04f)); D.AddShape(Stump, D.Cylinder, FVector(0, 0, 68.6f), FRotator::ZeroRotator, FVector(0.48f, 0.46f, 0.012f), FLinearColor(0.3f, 0.21f, 0.12f));
	const FLinearColor Black(0.012f, 0.012f, 0.014f);
	D.Box(Stump, FVector(0, 0, 74), FVector(20, 22, 10), Black, FRotator(8, 0, 0)); D.AddShape(Stump, D.Cylinder, FVector(8, 0, 80), FRotator(20, 0, 0), FVector(0.13f, 0.13f, 0.02f), FLinearColor(0.35f, 0.34f, 0.3f));
	for (const float Y : { -6.f, 6.f }) { D.Box(Stump, FVector(-5, Y, 82), FVector(4, 3, 7), Black); }
	USceneComponent* Rest = D.AddGroup(Stump, FVector(-5, 0, 87));
	D.Box(Rest, FVector::ZeroVector, FVector(4, 24, 3.6f), Black); for (const float Y : { -11.f, 11.f }) { D.AddShape(Rest, D.Sphere, FVector(0, Y, -2), FRotator::ZeroRotator, FVector(0.065f), Black); }
	const bool bQuiet = Text.Contains(TEXT("woods are quiet"));
	S.Length = bQuiet ? 23.6f : 16.f;
	Moon(Woods(640, 260, 380), 20.f);
	FMoPlayer* P = Put(You, 0.f, Woods(330, -40), In(0));
	if (!P) { return; }
	D.AddSpotLight(D.Root, Woods(560, -40, 128), FRotator(-9, Base + 180.f + 16.f, 0), FLinearColor(1.f, 0.93f, 0.8f), 50.f, 1300.f, 26.f, true); // the flashlight
	MoGo(*P, 0.1f, { MoFlat(Woods(708, 6)) }, 104.f);
	Still(0.f, Woods(250, 60, 150), Woods(800, 20, 92), 44.f);
	Still(3.4f, Woods(700, 128, 116), St + FVector(0, 0, 78), 40.f);
	const float T = 5.8f;
	const float To = MoYaw(MoFlat(Woods(708, 6)), MoFlat(St));
	Show(Rest, T, false);
	MoPlace(*P, T, MoFlat(Woods(708, 6)), To); MoAct(M, *P, T + 0.01f, TEXT("stand_phone"), true, 0.f);
	USceneComponent* Ear = D.AddGroup(P->Fig.Get(), FVector(12, 15, 162), FRotator(0, 0, 0)); // at the ear, in the hand
	D.Box(Ear, FVector::ZeroVector, FVector(3.6f, 4, 23), Black, FRotator(-14, 0, 0));
	TWeakObjectPtr<USceneComponent> E = Ear; Ear->SetRelativeScale3D(FVector(0.001));
	MoCue(S, T, [E]() { if (E.IsValid()) { E->SetRelativeScale3D(FVector(1.0)); } });
	Still(T, Woods(560, 170, 156), Woods(716, 10, 150), 38.f);
	if (!bQuiet)
	{
		// from a long way off, between two trees
		for (const float Y : { -62.f, 74.f }) { D.AddShape(D.Root, D.Cylinder, Woods(1500, 40 + Y, 300), FRotator::ZeroRotator, FVector(0.6f, 0.6f, 6.4f), FLinearColor(0.02f, 0.016f, 0.012f)); }
		Keep(12.2f, Woods(1800, 60, 150), Woods(720, 10, 118), 22.f);
		return;
	}
	const float Off = 19.2f; // after "I'll see that he gets it"
	MoAct(M, *P, Off, TEXT("phone_down"), true, 0.3f);
	MoCue(S, Off + 1.3f, [E]() { if (E.IsValid()) { E->SetRelativeScale3D(FVector(0.001)); } }); Show(Rest, Off + 1.3f, true);
	Sound(Off + 1.3f, TEXT("click"), 0.8f);
	Still(Off, Woods(640, 170, 132), Woods(750, 18, 96), 46.f);
	MoFace(*P, Off + 2.3f, In(180), 0.4f);
	MoPlace(*P, Off + 2.4f, MoFlat(Woods(560, -10)), In(180)); MoGo(*P, Off + 2.42f, { MoFlat(Woods(250, -30)) }, 90.f);
	Keep(Off + 2.4f, Gone(884, 74, 112), Woods(620, 8, 86), 74.f);
}

void FWRNight::Ellen(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	
	FMoPlayer* She = Guest(TEXT("cellarwoman"), true, Hers(), In(180), 0.94f);
	FMoPlayer* He = Guest(TEXT("cellarman"), false, His(), In(0), 1.07f);
	if (!She || !He) { return; }
	Moon(Woods(560, 220, 280), 10.f);
	const auto Off = [&](float T, float Fast = 66.f)
	{
		MoStop(*She, T); MoStop(*He, T);
		MoGo(*He, T + 0.2f, { MoFlat(Gone(1100, Stage == TEXT("town_street") ? 100. : 150.)) }, Fast); MoFace(*She, T, In(0), 0.7f); MoGo(*She, T + 0.75f, { MoFlat(Gone(1090, Stage == TEXT("town_street") ? 164. : 86.)) }, Fast + 3.f);
	};
	if (ChoiceId == TEXT("drive"))
	{
		// they wave. He does it with his back to you
		S.Length = 10.5f;
		const FTransform C1 = D.CarPlace(Stage);
		const FVector To = (Fire - C1.GetLocation()).GetSafeNormal2D(), Him = His() - C1.GetLocation();
		Board();
		Leave(0.6f, Him.Y * To.X - Him.X * To.Y > 0. ? -1. : 1., false); // from the side where he does not stand
		D.Box(D.CarRoot, FVector(Seat.X + 64, (C1.InverseTransformPosition(Fire).Y > 0 ? 1. : -1.) * (bTall ? 140. : 126.), bTall ? 200. : 92.), FVector(84, 6, 84), FLinearColor(0.08f, 0.09f, 0.12f), FRotator(0, C1.InverseTransformPosition(Fire).Y > 0 ? 58 : -58, 0)); // one door still open
		MoAct(M, *She, 0.f, TEXT("wave"), true, 0.f, 0.7f); MoAct(M, *He, 0.2f, TEXT("wave"), true, 0.f, 0.7f);
		MoPlace(*She, 4.6f, MoFlat(Hers()), In(180)); MoAct(M, *She, 4.61f, TEXT("wave"), false, 0.f, 0.7f); MoPlace(*He, 4.6f, MoFlat(His()), In(0)); MoAct(M, *He, 4.61f, TEXT("wave"), false, 0.f, 0.72f);
		MoAct(M, *She, 7.4f, TEXT("wave"), true, 0.2f, 0.7f); MoAct(M, *He, 7.4f, TEXT("wave"), true, 0.2f, 0.7f);
		// from the side of the fire that is further from the car, which is still rolling
		FVector Way; bool bBack = false; const TArray<FVector> Road = Lane(Way, bBack);
		float Deg = 4.f; double Most = 0.;
		for (const float A : { 4.f, -32.f, 40.f, -60.f, 66.f }) { double Gap = 1e6; for (int32 k = 0; k <= 40; ++k) { Gap = FMath::Min(Gap, FVector::Dist2D(At(A, 300), MoBend(Road, k / 40.))); } if (Gap > Most + (A == 4.f ? 0. : 60.)) { Most = Gap; Deg = A; } }
		Keep(4.6f, At(Deg, 300, 132), Woods(342, -24, 112), 42.f);
		return;
	}
	if (ChoiceId == TEXT("away"))
	{
		S.Length = 10.f;
		Ring(0.f, TEXT("ground_turn"));
		MoAct(M, *She, 0.2f, TEXT("hall_beam"), true, 0.4f);
		Still(0.f, Woods(150, -20, 130), Woods(340, -22, 138), 44.f);
		Off(3.4f);
		Keep(3.2f, Woods(60, 170, 140), Woods(560, 30, 112), 40.f);
		return;
	}
	if (ChoiceId == TEXT("ask"))
	{
		// past his shoulder: what he is looking at
		S.Length = 13.f;
		Ring(0.f, TEXT("ground_turn"));
		if (FMoPlayer* P = Put(You, 0.f, Woods(470, 74), In(180) + 20.f)) { MoAct(M, *P, 0.4f, TEXT("look_past"), true, 0.5f); }
		Still(0.f, Woods(130, 110, 142), Woods(346, -12, 134), 46.f);
		// from the same side, closer. His head goes round a little, towards the car, and stops
		const float ToCar = FRotator::NormalizeAxis(MoYaw(MoFlat(His()), MoFlat(D.CarPlace(Stage).GetLocation())) - In(0));
		MoFace(*He, 5.6f, In(0) + FMath::Clamp(ToCar, -24.f, 24.f), 1.6f);
		MoAct(M, *She, 4.f, TEXT("hall_pat"), true, 0.f);
		Still(4.f, Woods(196, 66, 156), Woods(352, -8, 152), 36.f);
		MoPlace(*He, 8.4f, MoFlat(His()), In(0)); MoPlace(*She, 8.4f, MoFlat(Hers()), In(0));
		Off(8.4f, 66.f);
		Ring(8.4f, TEXT("ground_turn"), TEXT("ground_turn"), TEXT("ground_turn"));
		Keep(8.4f, Woods(40, -150, 128), Woods(520, 20, 116), 42.f);
		return;
	}
	const bool bCups = Text.Contains(TEXT("Two cups"));
	S.Length = 13.f;
	Ring(0.f, TEXT("ground_turn"));
	FMoPlayer* P = Put(You, 0.f, Woods(262, -20), In(0));
	if (!P) { return; }
	const FLinearColor Enamel(0.35f, 0.34f, 0.3f);
	const auto Cup = [&](USceneComponent* On, const FVector& Where, bool bFull) { USceneComponent* G = D.AddGroup(On, Where); D.AddShape(G, D.Cylinder, FVector(0, 0, 5), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.1f), Enamel); D.AddShape(G, D.Cylinder, FVector(0, 0, 10.05f), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.002f), bFull ? FLinearColor(0.09f, 0.05f, 0.03f) : FLinearColor(0.02f, 0.02f, 0.02f)); D.Box(G, FVector(0, 6.6f, 5.4f), FVector(1.4f, 3.4f, 6), Enamel); return G; };
	if (bCups)
	{
		MoPlace(*He, 0.f, MoFlat(His()), In(0) + 40.f); // turned further away: his face is never seen
		MoAct(M, *P, 0.3f, TEXT("hall_give"), true, 0.5f);
		USceneComponent* C1 = Cup(P->Fig.Get(), FVector(46, 5, 100), true); TWeakObjectPtr<USceneComponent> K = C1; MoCue(S, 3.8f, [K]() { if (K.IsValid()) { K->SetRelativeScale3D(FVector(0.001)); } });
		MoAct(M, *She, 0.2f, TEXT("hall_welcome"), true, 0.4f, 0.8f);
		Still(0.f, Woods(296, -262, 140), Woods(312, -10, 122), 50.f);
		// he holds it, and does not drink
		MoAct(M, *He, 3.8f, TEXT("hall_give"), true, 0.f); MoAct(M, *She, 3.8f, TEXT("hall_beam"), true, 0.f);
		USceneComponent* C2 = Cup(He->Fig.Get(), FVector(46, 5, 100), true); TWeakObjectPtr<USceneComponent> K2 = C2; C2->SetRelativeScale3D(FVector(0.001)); MoCue(S, 3.8f, [K2]() { if (K2.IsValid()) { K2->SetRelativeScale3D(FVector(1.0)); } });
		MoPlace(*P, 3.8f, MoFlat(Woods(240, 80)), In(0) + 20.f);
		Still(3.8f, Woods(270, 196, 152), Woods(376, 0, 128), 44.f);
		// two cups in the snow, one of them full to the brim, and frozen
		const float T = 8.2f;
		She->Until = T; He->Until = T; 
		Later(Cup(D.Root, Woods(322, -34), false), T); USceneComponent* Full = Cup(D.Root, Woods(318, 8), true); D.AddShape(Full, D.Sphere, FVector(0, 0, 9.6f), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.03f), FLinearColor(0.5f, 0.56f, 0.62f)); Later(Full, T);
		Prints(T, { Woods(392, -40), Woods(1100, 60) });
		MoPlace(*P, T, MoFlat(Woods(170, 90)), In(0));
		Keep(T, Woods(226, -44, 56), Woods(330, -10, 8), 44.f);
		return;
	}
	// blankets, held out from as far away as an arm is long
	MoPlace(*He, 0.f, MoFlat(Woods(350, 16)), In(180) + 74.f); MoAct(M, *He, 0.02f, TEXT("coats"), true, 0.f); D.HoldProp(He, FMoProp::Coats, 0.f, 4.f);
	MoPlace(*P, 0.f, MoFlat(Woods(250, 84)), In(0) - 40.f); MoAct(M, *P, 0.8f, TEXT("hall_give"), true, 0.6f);
	MoAct(M, *She, 0.2f, TEXT("hall_beam"), true, 0.4f);
	Still(0.f, Woods(110, -30, 144), Woods(340, 10, 122), 46.f);
	Off(4.f, 62.f);
	Ring(4.f, TEXT("ground_turn"));
	MoPlace(*P, 4.f, MoFlat(Woods(230, -70)), In(0) + 10.f); MoAct(M, *P, 4.01f, TEXT("coats"), true, 0.f); D.HoldProp(P, FMoProp::Coats, 4.f);
	Beyond(4.f, false);
	MoFace(*P, 7.8f, In(180), 1.f);
	Keep(8.6f, Woods(20, 40, 140), Woods(236, -64, 136), 54.f);
}

void FWRNight::Awake(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player"), L = Lead();
	const auto Act = [&](const FString& Who, float T, const TCHAR* Name, float In0 = 0.4f) { if (FMoPlayer* P = D.BorrowPlayer(Who)) { MoAct(M, *P, T, Name, true, In0, 1.f, Who == You); } };
	Lying(0.f);
	if (ChoiceId == TEXT("listen"))
	{
		// up again, side by side, until there is not much left to look at
		S.Length = 12.f;
		Put(You, 0.f, At(158, 142), In(158), TEXT("ground_turn")); if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().bMirror = true; }
		Put(L, 0.f, At(196, 142), In(196), TEXT("ground_turn"));
		Across(0.f, false, 38.f);
		const float T = 5.2f;
		Act(You, T, TEXT("ground_sit"), 0.f); Act(L, T, TEXT("ground_sit"), 0.f);
		Dark(T, 1.4f);
		AWRDirector* Dir = &D;
		TWeakObjectPtr<UPointLightComponent> Ember = D.AddPointLight(D.Root, Fire + FVector(0, 0, 22), FLinearColor(1.f, 0.3f, 0.07f), 0.f, 700.f, true);
		MoCue(S, T, [Dir, Ember]() { Dir->DouseFire(true); if (Ember.IsValid()) { Ember->SetIntensity(9.f); } });
		for (int32 i = 0; i < 7; ++i) { Later(D.AddShape(D.Root, D.Sphere, Fire + FVector(9.f * (i % 3) - 10, 8.f * (i / 3) - 8, 9), FRotator::ZeroRotator, FVector(0.09f, 0.07f, 0.05f), FLinearColor(1.f, 0.16f, 0.02f) * 3.f, true, false), T); }
		Keep(T, At(178, 390, 112), At(172, -40, 52), 40.f);
		return;
	}
	Act(You, 0.01f, TEXT("lie_wake"), 0.f); Act(L, 0.01f, TEXT("lie_wake"), 0.f);
	if (ChoiceId == TEXT("quiet"))
	{
		if (Text.Contains(TEXT("short laugh")))
		{
			S.Length = 9.f;
			Heads(0.f, false);
			Act(You, 2.4f, TEXT("lie"), 0.9f);
			if (FMoPlayer* P = D.BorrowPlayer(L)) { MoAct(M, *P, 3.6f, TEXT("lie_wake"), true, 0.2f, 2.4f); MoAct(M, *P, 5.6f, TEXT("lie"), true, 0.8f); }
			Keep(3.4f, At(-16, 420, 190), At(176, 80, 20), 46.f);
			return;
		}
		// one sleeps, one does not
		S.Length = 10.f;
		Heads(0.f, false);
		Act(You, 2.f, TEXT("lie"), 0.9f);
		Put(L, 4.4f, At(194, 142), In(194), TEXT("ground_sit"));
		Dark(4.4f);
		Face(4.4f, 194, false);
		Keep(7.f, At(-16, 420, 150), At(180, 80, 40), 44.f);
		return;
	}
	// the back to you
	const bool bSleeps = Text.Contains(TEXT("and sleeps"));
	S.Length = bSleeps ? 9.f : 11.f;
	Heads(0.f, false);
	if (FMoPlayer* P = Put(L, 3.4f, At(216, 196), In(216) + 180.f, bSleeps ? TEXT("lie") : TEXT("lie_wake"))) { P->Keys.Last().bMirror = true; }
	if (bSleeps) { Act(You, 5.4f, TEXT("lie"), 1.1f); Heads(3.4f, true); return; }
	Heads(3.4f, false);
	// and from the other side: wide awake
	const FVector Turned = At(216, 196), F = FRotator(0, In(216) + 180.f, 0).RotateVector(FVector(1, 0, 0)), Head = Turned - FVector(-F.Y, F.X, 0) * 62;
	Moon(Turned + F * 200 + FVector(0, 0, 200), 7.f);
	Measure();
	FVector Eye = Head + F * 220;
	for (const float Deg : { 0.f, -30.f, 30.f, -55.f, 55.f, -75.f }) { Eye = Head + FRotator(0, Deg, 0).RotateVector(F) * 200; if (!InCar(Eye, 40.)) { break; } }
	Keep(6.4f, Eye + FVector(0, 0, 54), Head + FVector(0, 0, 30), 46.f);
}

void FWRNight::Birthday(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player"), L = Lead();
	const auto Act = [&](const FString& Who, float T, const TCHAR* Name, bool bMirror = false, float In0 = 0.4f) { if (FMoPlayer* P = D.BorrowPlayer(Who)) { MoAct(M, *P, T, Name, true, In0, 1.f, bMirror); } };
	Ring(0.f, TEXT("ground_turn"), TEXT("ground_sit"), TEXT("ground_sit"));
	if (ChoiceId == TEXT("share"))
	{
		// a cracker with a match in it, held in two hands
		S.Length = 12.f;
		const FVector Sits = At(194, 142), To = At(180, 84);
		Put(You, 0.f, To, MoYaw(MoFlat(To), MoFlat(Sits)), TEXT("kneel_by"), true);
		const FVector Hand = FMath::Lerp(To, Sits, 0.52f) + FVector(0, 0, 62);
		USceneComponent* Cake = D.AddGroup(D.Root, Hand);
		D.Box(Cake, FVector::ZeroVector, FVector(9, 9, 1.4f), FLinearColor(0.4f, 0.26f, 0.1f)); D.AddShape(Cake, D.Sphere, FVector(0, 0, 0.8f), FRotator::ZeroRotator, FVector(0.06f, 0.06f, 0.02f), FLinearColor(0.2f, 0.01f, 0.02f)); D.AddShape(Cake, D.Cylinder, FVector(0, 0, 4), FRotator(4, 0, 0), FVector(0.006f, 0.006f, 0.06f), FLinearColor(0.5f, 0.38f, 0.2f));
		UStaticMeshComponent* Flame = D.AddShape(Cake, D.Sphere, FVector(0, 0, 8.4f), FRotator::ZeroRotator, FVector(0.014f, 0.014f, 0.034f), FLinearColor(1.f, 0.6f, 0.2f) * 14.f, true, false);
		TWeakObjectPtr<UPointLightComponent> Light = D.AddPointLight(Cake, FVector(0, 0, 11), FLinearColor(1.f, 0.62f, 0.28f), 3.f, 260.f, true); TWeakObjectPtr<USceneComponent> Fl = Flame;
		S.Tick = [Light, Fl](float T) { const bool bOn = T > 1.2f; if (Light.IsValid()) { Light->SetIntensity(bOn ? 3.f * (0.85f + 0.15f * FMath::Sin(T * 19.f)) : 0.f); } if (Fl.IsValid()) { Fl->SetVisibility(bOn); } };
		Sound(1.f, TEXT("mo_match"), 0.5f);
		Still(0.f, At(232, 250, 112), At(187, 112, 66), 42.f);
		const FVector Lap = At(196, 100, 58);
		MoSlide(S, Cake, 3.6f, 3.61f, Lap, Lap, FRotator::ZeroRotator, FRotator::ZeroRotator);
		if (FMoPlayer* P = Put(You, 3.6f, At(150, 142), In(150), TEXT("ground_turn"))) { P->Keys.Last().bMirror = true; }
		Still(3.6f, At(238, 74, 78), Lap + FVector(0, 0, 4), 36.f);
		// it burns, and nobody blows it out yet
		Act(L, 6.4f, TEXT("ground_nod"));
		Keep(6.2f, At(262, 62, 88), FMath::Lerp(Sits + FVector(0, 0, 88), Lap, 0.35f), 52.f);
		return;
	}
	if (ChoiceId == TEXT("sing"))
	{
		TArray<FString> All = Party; All.Insert(You, 0);
		for (int32 i = 0; i < All.Num(); ++i) { if (All[i] != L) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 0.02f, TEXT("ground_sing"), true, 0.f, 0.92f + 0.05f * (i % 4)); } } }
		TArray<TWeakObjectPtr<USceneComponent>> Sparks;
		for (int32 i = 0; i < 16; ++i) { Sparks.Add(D.AddShape(D.Root, D.Sphere, Fire, FRotator::ZeroRotator, FVector(0.018f), FLinearColor(1.f, 0.36f, 0.06f) * 9.f, true, false)); }
		MoCue(S, 11.f, [Sparks]() { for (const TWeakObjectPtr<USceneComponent>& X : Sparks) { if (X.IsValid()) { X->SetVisibility(false); } } });
		const FVector F0 = Fire; const float End = Text.Contains(TEXT("one more line")) ? 4.4f : 8.4f;
		S.Tick = [Sparks, F0, End](float T) { for (int32 i = 0; i < Sparks.Num(); ++i) { const float U = FMath::Fmod(T * 0.4f + i * 0.21f, 1.f); if (Sparks[i].IsValid()) { Sparks[i]->SetWorldLocation(F0 + FVector(14 * FMath::Sin(i * 2.1f + U * 5), 14 * FMath::Cos(i * 1.7f + U * 4), 40 + 240 * U)); Sparks[i]->SetVisibility(T + (1.f - U) * 2.5f < End + 2.f); } } };
		Across(0.f, false);
		if (Text.Contains(TEXT("one more line")))
		{
			// all of them stop in the middle of a line. One head turns to the trees
			S.Length = 12.f;
			TArray<FString> Others; for (const FString& X : Party) { if (X != L) { Others.Add(X); } }
			const FString One = Others.Num() > 1 ? Others[1] : Others.Num() ? Others[0] : You;
			const float Deg = One == You ? 150.f : 58.f; // across the fire from the trees
			if (Others.Num() > 3) { Put(Others[3], 4.f, At(96, 146), In(96), TEXT("ground_sing")); } // they change places on the cut
			if (One != You) { Put(One, 4.f, At(Deg, 146), In(Deg), TEXT("ground_sing")); }
			for (int32 i = 0; i < All.Num(); ++i) { if (All[i] == One) { Act(One, 4.9f, TEXT("ground_turn"), One != You, 0.25f); } else if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 4.4f, All[i] == L ? TEXT("ground_sit") : TEXT("ground_sing"), true, 0.12f, 0.001f); } }
			Face(4.f, 194, false);
			Moon(Woods(700, 200, 420), 12.f);
			// from the trees, at the one face that looks this way
			const FVector Turned = At(Deg, 146);
			Keep(6.4f, Turned + (Woods(560, 0) - Turned).GetSafeNormal2D() * 330 + FVector(0, 0, 122), Turned + FVector(0, 0, 66), 46.f);
			return;
		}
		S.Length = 11.5f;
		Act(L, 6.6f, TEXT("ground_nod"));
		// round the backs of those who sing, and then the one it is for
		Still(3.2f, At(250, 330, 128), At(130, 60, 62), 50.f);
		Face(6.2f, 194, true, 82.f, 30.f);
		return;
	}
	// the fire is pushed together, and nobody says anything
	S.Length = 9.f;
	const FVector Kneels = At(152, 78);
	Put(You, 0.f, Kneels, In(152), TEXT("kneel_work"));
	Act(L, 1.4f, TEXT("ground_away"));
	Across(0.f, false, 42.f);
	Act(L, 4.f, TEXT("ground_sit"), false, 0.f); Face(4.f, 194, false, 80.f, 32.f, -30.f);
	// the others have gone to sleep. One has not
	S.Length = 12.f;
	Dark(7.4f);
	Ring(7.4f, TEXT("lie"), TEXT("lie"), TEXT("ground_away"));
	Keep(7.4f, At(118, 340, 84), At(190, 118, 52), 46.f);
}

void FWRNight::Fumes(const FString& ChoiceId, const FString& Text)
{
	Measure();
	const FString You = TEXT("player");
	const float Yaw = D.Stages[Stage].CarYaw;
	TArray<FString> All = Party; All.Insert(You, 0);
	const double Side = Seat.Y < 0. ? -1. : 1.;
	S.During.bSeated = S.After.bSeated = true;
	D.AddPointLight(D.Root, W(Seat.X + 30, 0, Seat.Z + 70), MoWarm, 4.f, 420.f, false);
	if (ChoiceId == TEXT("dig"))
	{
		S.During.bSeated = S.After.bSeated = false; S.During.bOut = S.After.bOut = true; MoGetOut(S.During); MoGetOut(S.After);
		const auto Doors = [&]() { for (const double Y : { -1., 1. }) { D.Box(D.CarRoot, FVector(Seat.X + 64, Y * 128, 90), FVector(6, 82, 86), FLinearColor(0.08f, 0.09f, 0.12f), FRotator(0, Y * -14.f, 0)); } };
		Doors();
		if (Text.Contains(TEXT("falls out")))
		{
			// the legs have gone. The air has to do it
			S.Length = 10.f;
			FMoPlayer* P = Stand(You, 0.f, W(Seat.X - 6, Side * (bTall ? 172 : 150)), Yaw + Side * 90.f, TEXT("fall_face"));
			if (!P) { return; }
			int32 n = 0;
			for (const FString& Who : Party) { const FVector P0 = n ? W(Seat.X - 110 - 80 * n, Side * (170 + 20 * n)) : W(Seat.X - 74, Side * 214); if (FMoPlayer* Q = Stand(Who, 0.f, P0, MoYaw(MoFlat(P0), MoFlat(W(Seat.X - 6, Side * 230))))) { MoAct(M, *Q, n ? 2.8f : 1.8f, TEXT("kneel_by"), true, 0.5f); } ++n; }
			Still(0.f, W(Seat.X + 260, Side * 420, 120), W(Seat.X - 10, Side * 170, 70), 46.f);
			MoPlace(*P, 4.4f, MoFlat(W(Seat.X - 6, Side * 206)), Yaw + Side * 90.f); MoAct(M, *P, 4.41f, TEXT("lie_wake"), true, 0.f); // up on one elbow, and breathing
			Keep(4.4f, W(Seat.X + 80, Side * 450, 112), W(Seat.X - 24, Side * 206, 62), 54.f);
			return;
		}
		// on hands and knees at the back of it
		S.Length = 11.f;
		int32 n = 0;
		for (const FString& Who : All)
		{
			const FVector P0 = n == 0 ? W(Back - 96, 34) : n == 1 ? W(Back - 60, -118) : W(Back + 40 + 110 * (n - 2), (n % 2 ? -1 : 1) * 190);
			Stand(Who, 0.f, P0, MoYaw(MoFlat(P0), MoFlat(n < 2 ? W(Back, 20) : P0 + (P0 - W(0, 0)))), n < 2 ? TEXT("kneel_work") : TEXT("kneel_warm")); ++n;
		}
		Show(TEXT("drift"), 5.f, false); Show(TEXT("fumes"), 5.f, false);
		USceneComponent* Dug = D.AddGroup(D.Root, W(Back, 0), FRotator(0, Yaw, 0));
		D.AddShape(Dug, D.Sphere, FVector(-50, -120, 0), FRotator(0, 20, 0), FVector(1.6f, 1.5f, 1.1f), FLinearColor(0.62f, 0.7f, 0.8f)); D.AddShape(Dug, D.Sphere, FVector(-60, 150, 0), FRotator(0, -20, 0), FVector(1.8f, 1.3f, 1.f), FLinearColor(0.62f, 0.7f, 0.8f));
		D.AddShape(Dug, D.Cylinder, FVector(-6, 46, 28), FRotator(90, 0, 0), FVector(0.07f, 0.07f, 0.24f), FLinearColor(0.03f, 0.03f, 0.03f));
		Later(Dug, 5.f);
		Still(0.f, W(Back - 330, -260, 150), W(Back + 40, 0, 62), 52.f);
		Keep(5.f, W(Back - 270, -190, 126), W(Back + 10, 30, 56), 50.f);
		return;
	}
	for (int32 i = 0; i < All.Num(); ++i) { Sit(All[i], 0.f, i ? TEXT("kid_sleep") : TEXT("hall_sit")); }
	if (ChoiceId == TEXT("medic"))
	{
		S.Length = 9.5f;
		// the key, the window, and then everybody breathing
		Sit(You, 0.f, TEXT("seat_feel")); if (FMoPlayer* P = D.BorrowPlayer(Lead())) { MoAct(M, *P, 0.4f, TEXT("hall_turn"), true, 0.3f, 1.4f, CarY(Party.IndexOfByKey(Lead()) + 1) > 0.); }
		Sound(1.9f, TEXT("click"), 0.8f);
		Inside(0.f, false, 66.f);
		for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 4.4f + 0.3f * i, TEXT("hall_back"), true, 0.6f, 1.f, CarY(i) > 0.); } }
		Keep(4.2f, W(Seat.X + 170, Side * 330, Seat.Z + 74), W(Seat.X - 20, 0, Seat.Z + 52), 40.f);
		return;
	}
	if (ChoiceId == TEXT("off"))
	{
		// all in the back, in one heap, with their breath on the glass
		S.Length = 10.f;
		Glass(0.f, false, 48.f);
		Sound(1.f, TEXT("click"), 0.7f);
		const float T = 3.8f;
		Dark(T); Show(TEXT("fumes"), T, false);
		const FVector Rear = D.CarSeat(FMath::Min(2, FMath::Max(1, D.RealSeats.Num() - 1)));
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const FVector P0 = W(Rear.X - 6 * (i % 2), 30. * (i - (All.Num() - 1) * 0.5));
			if (FMoPlayer* P = Put(All[i], T, P0, Yaw + (i * 2 < All.Num() ? 14.f : -14.f), TEXT("kid_sleep"))) { P->Keys.Last().Rate = 0.9f + 0.05f * i; }
		}
		for (int32 i = 0; i < 7; ++i) { if (USceneComponent* Prop = D.AddPuff(D.Root, W(Front - 60 + 4 * i, 26 * i - 78, Seat.Z + 50 + 7 * (i % 3)), 46.f, 34.f, FLinearColor(0.5f, 0.56f, 0.64f), 0.22f)) { Prop->SetWorldRotation(FRotator(0, Yaw, 0)); Later(Prop, T); } }
		Keep(T, W(Front + 40, 0, Seat.Z + 84), W(Rear.X, 0, Seat.Z + 40), 44.f);
		return;
	}
	const FString Asleep = Text.Contains(TEXT("does not wake")) ? Fell() : FString();
	const FString Dead = Asleep.Len() || !Text.Contains(TEXT("does not wake")) ? Asleep : FString(TEXT("player"));
	if (!Dead.Len())
	{
		// a hand's width of window
		S.Length = 8.5f;
		D.Box(D.CarRoot, FVector(Seat.X + 8, Side * 95, Seat.Z + D.SeatsDown + 40), FVector(70, 1.2f, 26), FLinearColor(0.16f, 0.2f, 0.25f)); D.Box(D.CarRoot, FVector(Seat.X + 8, Side * 95, Seat.Z + D.SeatsDown + 53), FVector(70, 2.f, 1.f), FLinearColor(0.6f, 0.68f, 0.76f));
		TArray<TWeakObjectPtr<USceneComponent>> Flakes;
		for (int32 i = 0; i < 14; ++i) { Flakes.Add(D.AddShape(D.Root, D.Sphere, W(Seat.X, Side * 100, Seat.Z + 80), FRotator::ZeroRotator, FVector(0.018f), FLinearColor(0.7f, 0.77f, 0.86f), false, false)); }
		const FVector A = W(Seat.X + 10, Side * 128, Seat.Z + 104), B = W(Seat.X + 4, Side * 46, Seat.Z + 52), Along = (W(1, 0) - W(0, 0)).GetSafeNormal2D();
		S.Tick = [Flakes, A, B, Along](float T) { for (int32 i = 0; i < Flakes.Num(); ++i) { const float U = FMath::Fmod(T * 0.6f + i * 0.17f, 1.f); if (Flakes[i].IsValid()) { Flakes[i]->SetWorldLocation(FMath::Lerp(A, B, U) + Along * (7.f * (i % 8) - 26)); Flakes[i]->SetVisibility(T + (1.f - U) / 0.6f < 8.4f); } } };
		MoCue(S, S.Length - 0.001f, [Flakes]() { for (const TWeakObjectPtr<USceneComponent>& X : Flakes) { if (X.IsValid()) { X->SetVisibility(false); } } });
		if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 2.6f, TEXT("kid_sleep"), true, 1.4f); }
		Keep(0.f, W(Seat.X + 190, Side * 300, Seat.Z + 96), W(Seat.X - 6, Side * 30, Seat.Z + 54), 40.f);
		return;
	}
	// in the morning all of them wake, but one
	S.Length = 12.f;
	const int32 k = Dead == You ? 0 : Party.Num() + 1; // CarSeat() finds a place for one more than there are seats
	if (Dead != You)
	{
		// where they sat. The ones who are left have closed up, so there is a seat free
		if (FMoPlayer* P = Put(Dead, 0.f, Car.TransformPosition(D.CarSeat(k)), Yaw, TEXT("kid_sleep"))) { P->Z = (float)Car.TransformPosition(D.CarSeat(k)).Z - 56.f; }
	}
	Glass(0.f, false, 48.f);
	const float T = 3.8f;
	Dark(T);
	TWeakObjectPtr<UPointLightComponent> Sun = D.AddPointLight(D.Root, W(Front + 420, 260, 420), FLinearColor(0.72f, 0.82f, 1.f), 0.f, 2400.f, true);
	MoCue(S, T, [Sun]() { if (Sun.IsValid()) { Sun->SetIntensity(80.f); } });
	const double Dy = D.CarSeat(k).Y;
	for (int32 i = 0; i < All.Num(); ++i) { if (All[i] == Dead) { continue; } if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, T + 0.8f + 0.6f * i, TEXT("hall_back"), true, 0.8f, 1.f, CarY(i) > Dy); } }
	// the head against the side, one hand open
	if (FMoPlayer* P = D.BorrowPlayer(Dead)) { MoAct(M, *P, T, TEXT("seat_gone"), true, 0.f, 1.f, Dy < 0.); }
	Inside(T, false);
	if (FMoPlayer* P = D.BorrowPlayer(Dead); P && Dead != You)
	{
		// somebody's hand on their shoulder
		const float To = Dy < 0. ? 1.f : -1.f;
		const FLinearColor Coat(0.05f, 0.06f, 0.08f), Glove(0.1f, 0.05f, 0.025f);
		USceneComponent* Hand0 = D.AddGroup(P->Fig.Get(), FVector(23, To * 17, 101));
		D.AddShape(Hand0, D.Sphere, FVector::ZeroVector, FRotator(20, 0, 0), FVector(0.13f, 0.1f, 0.06f), Glove, false, false);
		const FVector Arm(26, To * 30, -9);
		D.AddShape(Hand0, D.Cylinder, Arm * 0.5 + FVector(2, 0, 0), FRotationMatrix::MakeFromZ(Arm).Rotator(), FVector(0.1f, 0.1f, 0.42f), Coat, false, false);
		Later(Hand0, T + 4.f);
	}
	Keep(T + 4.f, W(D.CarSeat(k).X + 64, Dy * 0.5 + (Dy < 0. ? 30. : -30.), D.CarSeat(k).Z + 66), W(D.CarSeat(k).X + 4, Dy, D.CarSeat(k).Z + 46), 90.f);
}

void FWRNight::OtherFire(const FString& ChoiceId, const FString& Text)
{
	const FString You = TEXT("player");
	TArray<FString> All = Party; All.Insert(You, 0);
	const FVector Top = Up(0, 0, 60);
	if (!D.SeqNamed.FindRef(TEXT("ridge")).IsValid()) { Ridge(true); }
	Show(TEXT("arm"), 0.f, false);
	const float Lens = 12.f + 1.7f * All.Num(); // all of them, with air round the one at the end
	/** One picture with both fires in it. */
	const auto Wide = [&](float T, bool bKeep) { const FVector Eye = At(2, 560, 152), To = At(180, 1000, 14); if (bKeep) { Keep(T, Eye, To, 54.f); } else { Still(T, Eye, To, 54.f); } };
	const auto Long = [&](float T, bool bKeep) { if (bKeep) { Keep(T, At(170, 220, 160), Top + FVector(0, 0, 26), Lens); } else { Still(T, At(170, 220, 160), Top + FVector(0, 0, 26), Lens); } };
	if (ChoiceId == TEXT("signal"))
	{
		const bool bSame = !Text.Contains(TEXT("answers"));
		S.Length = bSame ? 10.f : 11.f;
		Ring(0.f, TEXT("ground_away"));
		FMoPlayer* P = Put(You, 0.f, Woods(190, -110), In(0), TEXT("flare_low"));
		if (!P) { return; }
		const auto Lamp = [&](const FVector& Where, float Size) { USceneComponent* G = D.AddGroup(D.Root, Where); D.AddShape(G, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(Size), FLinearColor(1.f, 0.94f, 0.8f) * 20.f, true, false); D.AddPointLight(G, FVector::ZeroVector, FLinearColor(1.f, 0.94f, 0.8f), Size > 0.1f ? 40.f : 14.f, 500.f, false); return G; };
		TWeakObjectPtr<USceneComponent> Mine = Lamp(Woods(238, -64, 130), 0.07f), Theirs = Lamp(Up(-60, 30, 118), 0.15f);
		const float Late = bSame ? 0.f : 3.4f;
		const auto Lamps = [Mine, Theirs, bSame, Late](float T)
		{
			// three short, and in the last picture it stays on: theirs alone, or both at once
			const auto On = [](float U) { return (U > 1.2f && U < 1.5f) || (U > 1.8f && U < 2.1f) || (U > 2.4f && U < 2.7f); };
			if (Mine.IsValid()) { Mine->SetVisibility(On(T) || (bSame && (On(T - 4.6f) || T > 8.4f)), true); }
			if (Theirs.IsValid()) { Theirs->SetVisibility(On(T - Late) || (bSame ? On(T - 4.6f) || T > 8.4f : T > 8.8f), true); }
		};
		S.Tick = Lamps;
		const float End = S.Length;
		MoCue(S, End - 0.001f, [Lamps, End]() { Lamps(End); });
		Still(0.f, Woods(-60, -20, 156), FMath::Lerp(Woods(200, -70, 130), Top, 0.5f), 40.f);
		if (bSame) { Still(4.8f, Woods(20, -30, 140), Woods(600, -100, 166), 38.f); Keep(7.6f, Woods(40, -20, 150), Woods(440, -105, 172), 46.f); }
		else { Long(4.2f, false); Keep(7.8f, Woods(60, -36, 150), FMath::Lerp(Woods(200, -80, 130), Top, 0.5f), 34.f); }
		return;
	}
	if (ChoiceId == TEXT("out"))
	{
		const bool bBoth = Text.Contains(TEXT("both hills"));
		S.Length = 11.5f;
		Ring(0.f, TEXT("ground_away"));
		Put(You, 0.f, At(152, 78), In(152), TEXT("kneel_work"));
		const float T = 2.8f;
		AWRDirector* Dir = &D;
		MoCue(S, T, [Dir]() { Dir->DouseFire(true); });
		Moon(At(40, 380, 420), 14.f);
		for (int32 i = 0; i < 5; ++i) { const FVector P0 = Fire + FVector(0, 0, 40 + 34 * i); if (USceneComponent* Puff = D.AddPuff(D.Root, P0, 70.f + 22 * i, 60.f, FLinearColor(0.4f, 0.45f, 0.52f), 0.26f)) { Puff->SetWorldRotation((At(4, 560, 118) - P0).Rotation()); Later(Puff, T); Show(Puff, 4.6f, false); } }
		if (bBoth)
		{
			// one picture that does not move: yours goes out, and then theirs
			Show(TEXT("ridge"), 5.8f, false); Show(TEXT("low"), 5.8f, false);
			S.Length = 10.f;
			Wide(0.f, true);
			return;
		}
		Wide(0.f, false);
		Ring(4.6f, TEXT("ground_away"), TEXT("ground_away"), TEXT("ground_away"));
		// on the cut they are on their feet
		Show(TEXT("low"), 4.6f, false); Show(TEXT("high"), 4.6f, true); Show(TEXT("low"), 8.6f, true); Show(TEXT("high"), 8.6f, false);
		Long(4.6f, false);
		Keep(8.6f, Woods(-70, 40, 150), FMath::Lerp(Woods(150, 0, 70), Top, 0.4f), 40.f);
		return;
	}
	if (ChoiceId == TEXT("watch"))
	{
		// hours. Nothing in the picture has changed but the light
		S.Length = 11.5f;
		Ring(0.f, TEXT("ground_away"));
		Show(TEXT("arm"), 0.f, true);
		Long(0.f, false);
		Dark(4.f, 1.f);
		Lying(4.f);
		Put(Lead(), 4.f, At(176, 142), In(176), TEXT("ground_away"));
		Wide(4.f, false);
		Dark(7.6f, 1.6f);
		TWeakObjectPtr<UPointLightComponent> Sky = D.AddPointLight(D.Root, Up(-700, -500, 700), FLinearColor(0.68f, 0.8f, 1.f), 0.f, 4200.f, true);
		MoCue(S, 7.6f, [Sky]() { if (Sky.IsValid()) { Sky->SetIntensity(260.f); } });
		Show(TEXT("ridge"), 7.6f, false);
		Long(7.6f, true);
		return;
	}
	// over there
	S.During.bCar = false;
	const float High = (float)Up(0, 0, 0).Z;
	const auto There = [&](const FString& Who, float T, double X, double Y, float Yaw, const TCHAR* Act) { FMoPlayer* P = Put(Who, T, Up(X, Y), Yaw, Act); if (P) { P->Z = High; } return P; };
	Show(TEXT("low"), 0.f, false);
	const float Back0 = Base; // towards the camp
	if (Text.Contains(TEXT("the camp below")))
	{
		S.Length = 12.f;
		// a fire with nobody at it
		for (int32 i = 0; i < All.Num(); ++i) { const float Yaw = MoYaw(MoFlat(Up(-150 - 30 * (i % 2), -110 + 74 * i)), MoFlat(Up(0, 0))); There(All[i], 0.f, -150 - 30 * (i % 2), -110 + 74 * i, Yaw, TEXT("look_down")); if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoFace(*P, 3.8f + 0.3f * i, Back0, 0.8f); MoStop(*P, 3.6f + 0.3f * i); } }
		for (const double Y : { -120., 120. }) { D.AddShape(D.Root, D.Cylinder, Up(20, Y, 12), FRotator(90, Base + 20.f, 0), FVector(0.24f, 0.24f, 1.2f), FLinearColor(0.07f, 0.045f, 0.03f)); }
		Still(0.f, Up(230, 60, 124), Up(-90, 0, 96), 62.f);
		// and at yours, as many as you are
		const FLinearColor Shape(0.01f, 0.01f, 0.012f);
		for (int32 i = 0; i < All.Num(); ++i) { const FVector P0 = At(150.f + 44.f * i - 22.f * All.Num() + 180.f * (i % 2), 146); USceneComponent* G = D.AddGroup(D.Root, P0); D.AddShape(G, D.Sphere, FVector(0, 0, 34), FRotator::ZeroRotator, FVector(0.52f, 0.5f, 0.78f), Shape); D.AddShape(G, D.Sphere, FVector(0, 0, 84), FRotator::ZeroRotator, FVector(0.24f, 0.24f, 0.28f), Shape); Later(G, 4.8f); }
		Still(4.8f, Up(-250, 60, 190), Fire + FVector(0, 0, 50), 34.f);
		Keep(8.4f, Up(-260, 50, 184), Fire + FVector(0, 0, 56), 24.f);
		return;
	}
	// people, going the other way
	S.Length = 9.f;
	static const TCHAR* Ids[2] = { TEXT("north1"), TEXT("north2") };
	for (int32 i = 0; i < 2; ++i) { const FVector P0 = Up(120 + 20 * i, i ? 86 : -50); FMoPlayer* P = Guest(Ids[i], i == 1, P0, MoYaw(MoFlat(P0), MoFlat(Up(0, 0)))); P->Z = High; MoAct(M, *P, 0.f, i ? TEXT("ground_nod") : TEXT("ground_sit"), true, 0.f, 0.9f); }
	static const double Seat0[7][2] = { { -20, 150 }, { -30, -146 }, { 70, 176 }, { 66, -170 }, { -110, 130 }, { -116, -120 }, { 130, 180 } };
	for (int32 i = 0; i < All.Num(); ++i) { const double* Q = Seat0[i % 7]; There(All[i], 0.f, Q[0], Q[1], MoYaw(MoFlat(Up(Q[0], Q[1])), MoFlat(Up(0, 0))), i % 2 ? TEXT("ground_turn") : TEXT("ground_sit")); }
	USceneComponent* Pot = D.AddGroup(D.Root, Up(-60, 26));
	D.AddShape(Pot, D.Cylinder, FVector(0, 0, 12), FRotator::ZeroRotator, FVector(0.26f, 0.26f, 0.22f), FLinearColor(0.1f, 0.1f, 0.11f));
	Still(0.f, Up(-330, 60, 150), Up(20, 0, 64), 52.f);
	Keep(4.4f, Up(-250, -110, 108), Up(80, 20, 66), 46.f);
}
