// More of the stops of events_more.json: s_loft, s_ring, s_under, s_sled, s_wood. Included by WRStops.inl, whose FWRStop has the places, the light and the onlookers. docs/moments.md, "The stops".

namespace
{
	const FLinearColor StSnow(0.68f, 0.73f, 0.81f), StStraw(0.4f, 0.27f, 0.08f), StSack(0.27f, 0.2f, 0.115f), StGlow(1.f, 0.56f, 0.22f), StIron(0.05f, 0.052f, 0.058f);
}

struct FWRStopE : FWRStop
{
	using FWRStop::FWRStop;
	/** Which of them have scenes of their own. */
	static bool Has(const FString& Id)
	{
		for (const TCHAR* X : { TEXT("s_loft"), TEXT("s_ring"), TEXT("s_under"), TEXT("s_sled"), TEXT("s_wood") }) { if (Id == X) { return true; } }
		return false;
	}
	void Intro(const FString& Id);
	void Outcome(const FString& Id, const FString& ChoiceId, const FString& Text);

	/** Done on every frame, and once more at the end, also when it is skipped. After the length is known. */
	void Each(TFunction<void(float)> Fn)
	{
		const TFunction<void(float)> Before = S.Tick;
		S.Tick = [Before, Fn](float T) { if (Before) { Before(T); } Fn(T); };
		const float End = S.Length;
		MoCue(S, End - 0.001f, [Fn, End]() { Fn(End); });
	}
	/** How high somebody stands: on boards, in the water. From T on, or from the start. */
	void High(const FString& Who, double Z0, float T = -1.f)
	{
		if (T < 0.f) { if (FMoPlayer* P = D.BorrowPlayer(Who)) { P->Z = (float)(O.Z + Z0); } return; }
		MoCue(S, T, [Dir = &D, Who, Level = (float)(O.Z + Z0)]() { if (FMoPlayer* P = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr) { P->Z = Level; } });
	}
	/** Something in the right hand that turns with what the hand does: from one angle to another between T0 and T1. */
	void InHand(const FString& Who, USceneComponent* Thing, float T0, float T1, const FRotator& A, const FRotator& B)
	{
		TWeakObjectPtr<USceneComponent> X = Thing;
		Each([Dir = &D, Who, X, T0, T1, A, B](float T)
		{
			const FMoPlayer* P = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr;
			if (!P || !P->Fig.IsValid() || !X.IsValid()) { return; }
			const float K = MoEase((T - T0) / FMath::Max(0.05f, T1 - T0));
			X->SetWorldLocationAndRotation(MoHand(*P, false, false), FRotator(A.Pitch + (B.Pitch - A.Pitch) * K, P->Fig->GetComponentRotation().Yaw + A.Yaw + (B.Yaw - A.Yaw) * K, A.Roll + (B.Roll - A.Roll) * K));
		});
	}
	/** A line from one place to another, hanging through a little. Taut: Sag 0. */
	USceneComponent* Rope(USceneComponent* On, const FVector& A, const FVector& B, double Sag, float Thick = 0.022f, const FLinearColor& Hemp = FLinearColor(0.3f, 0.23f, 0.13f))
	{
		USceneComponent* G = D.AddGroup(On, FVector::ZeroVector);
		const int32 N = Sag > 0. ? 8 : 1;
		const auto P = [&](int32 i) { const double K = (double)i / N; return A + (B - A) * K - FVector(0, 0, 4. * Sag * K * (1. - K)); };
		for (int32 i = 0; i < N; ++i) { const FVector U = P(i), V = P(i + 1), W0 = V - U; D.AddShape(G, D.Cylinder, (U + V) * 0.5, FRotationMatrix::MakeFromZ(W0).Rotator(), FVector(Thick, Thick, W0.Size() / 100.), Hemp); }
		return G;
	}
	/** A line between two things that move, from T0 to T1 (or until nobody looks any more). It is as long as it has to be. */
	void Cord(float T0, float T1, TFunction<FVector()> From, TFunction<FVector()> To, float Thick = 0.026f, const FLinearColor& Hemp = FLinearColor(0.42f, 0.32f, 0.16f))
	{
		USceneComponent* G = D.AddGroup(D.Root, FVector::ZeroVector); D.AddShape(G, D.Cylinder, FVector::ZeroVector, FRotator::ZeroRotator, FVector(Thick, Thick, 1.f), Hemp);
		G->SetRelativeScale3D(FVector(0.001));
		Each([X = TWeakObjectPtr<USceneComponent>(G), T0, T1, From, To](float T)
		{
			if (!X.IsValid()) { return; }
			if (T < T0 || T >= T1) { X->SetRelativeScale3D(FVector(0.001)); return; }
			const FVector U = From(), Way = To() - U;
			X->SetWorldLocationAndRotation(U + Way * 0.5, FRotationMatrix::MakeFromZ(Way).Rotator()); X->SetRelativeScale3D(FVector(1., 1., FMath::Max(0.01, Way.Size() / 100.)));
		});
	}
	/** Where somebody has a hand right now. */
	TFunction<FVector()> HandOf(const FString& Who, bool bLeft = false) const { return [Dir = &D, Who, bLeft]() { const FMoPlayer* P = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr; return P && P->Fig.IsValid() ? MoHand(*P, bLeft, false) : FVector(0, 0, -500); }; }
	/** A place on something. */
	TFunction<FVector()> On(USceneComponent* Thing, const FVector& Where) const { return [X = TWeakObjectPtr<USceneComponent>(Thing), Where]() { return X.IsValid() ? X->GetComponentTransform().TransformPosition(Where) : FVector(0, 0, -500); }; }
	/** One place after the other, at these times. World space. */
	void Along(USceneComponent* Thing, const TArray<float>& T, const TArray<FVector>& P, const FRotator& R0 = FRotator::ZeroRotator, const FRotator& R1 = FRotator::ZeroRotator)
	{
		for (int32 i = 1; i < P.Num(); ++i) { MoSlide(S, Thing, T[i - 1], T[i], P[i - 1], P[i], i == 1 ? R0 : R1, R1); }
	}
	/** Everybody of the party, the player first. */
	TArray<FString> All() const { TArray<FString> A = Party; A.Insert(You, 0); return A; }
	/** Whoever stands there and does nothing looks up. */
	void LookUp(float T, const TArray<FString>& But, const FVector& At0)
	{
		int32 n = 0;
		for (const FString& Who : All())
		{
			if (But.Contains(Who) || ++n % 3 == 0) { continue; }
			FMoPlayer* P = D.BorrowPlayer(Who); if (!P) { continue; }
			FVector2D Spot(0, 0); bool bOn = false;
			for (const FMoKey& K : P->Keys) { if (K.Kind == FMoKey::Place && K.T == T) { Spot = K.Path[0]; bOn = true; } }
			if (!bOn) { continue; }
			MoPlace(*P, T, Spot, MoYaw(Spot, MoFlat(At0)) + (n % 2 ? 8.f : -6.f));
			MoAct(M, *P, T, TEXT("loft_look"), true, 0.f, 0.85f + 0.09f * n);
		}
	}
	USceneComponent* Sack0(USceneComponent* On, const FVector& Where, int32 i = 0, float Size = 1.f)
	{
		USceneComponent* G = D.AddGroup(On, Where);
		D.AddShape(G, D.Sphere, FVector(0, 0, 15) * Size, FRotator(6, 30 * i, 4), FVector(0.4f, 0.46f, 0.36f) * Size, StSack * (1.f + 0.12f * (i % 3))); D.AddShape(G, D.Sphere, FVector(0, 21, 21) * Size, FRotator(0, 0, 40), FVector(0.14f, 0.14f, 0.12f) * Size, StSack * 0.8f);
		return G;
	}
	/** A window with a light behind it. */
	void Pane0(USceneComponent* On, const FVector& Where, const FVector& Size, const FLinearColor& Glow) { D.Box(On, Where, Size, Glow, FRotator::ZeroRotator, true); D.Box(On, Where, Size.X < Size.Y ? FVector(Size.X + 2, 3, Size.Z) : FVector(3, Size.Y + 2, Size.Z), StPlank); D.Box(On, Where, Size.X < Size.Y ? FVector(Size.X + 2, Size.Y, 3) : FVector(Size.X, Size.Y + 2, 3), StPlank); }

	void BarnSet();
	void Loft(const FString& ChoiceId, const FString& Text);
	USceneComponent* Ham(USceneComponent* On, const FVector& Where, float Yaw);
	/** On the ring: degrees, and how far outside the middle of the bare ground. */
	FVector Round(double Deg, double Outside, double High0 = 0.) const { return Here(-330, 330, High0) + FRotator(0, Deg, 0).RotateVector(FVector(340. + Outside, 0, 0)); }
	FMoPlayer* Tractor(float A0, float Pace, bool bGoes);
	void Rides(const TCHAR* Move, float T);
	void RingSet();
	/** In the room of s_under. */
	FVector Rm(double In0, double Right, double High0 = 0.) const { return O + FVector(740, 130, 24) + FVector(In0, Right, High0); }
	void CabinSet();
	void Boards();
	void Reels(float Stops = 1000.f);
	void Under(const FString& ChoiceId, const FString& Text);
	/** The lake of s_sled lies along the lane without trees of the stage: how far out from the player's place, how far to the right. The near shore is at 1400, the sled at 3880. */
	const float LakeYaw = -34.8f;
	FVector Ic(double Out0, double Right, double High0 = 0.) const { return O + FVector(92, -104, High0) + FRotator(0, LakeYaw, 0).RotateVector(FVector(Out0, Right, 0)); }
	USceneComponent* Cargo(USceneComponent* On, const FVector& Where, float Yaw, bool bHalf);
	USceneComponent* Hole(double Out0, double Aside0, float Size);
	void LakeSet();
	void Lake(const FString& ChoiceId, const FString& Text);
	USceneComponent* Log(USceneComponent* On, const FVector& Where, int32 i, bool bAlongY);
	USceneComponent* Axe(USceneComponent* On);
	/** Where the handle of the axe is, in the block. */
	FVector AxeAt() const { return Here(80 + 38, -262, 50 + 34); }
	void WoodSet();
	void Wood(const FString& ChoiceId, const FString& Text);
	void RingTalk(const FString& ChoiceId, const FString& Text);
};

// ------------------------------------------------------------------ the loft: the barn is open towards us, and the floor of the loft lets the daylight through

USceneComponent* FWRStopE::Ham(USceneComponent* On, const FVector& Where, float Yaw)
{
	USceneComponent* G = D.AddGroup(On, Where, FRotator(0, Yaw, 0));
	const FLinearColor Meat(0.2f, 0.055f, 0.03f);
	D.AddShape(G, D.Sphere, FVector(0, 0, -44), FRotator(0, 0, 6), FVector(0.2f, 0.28f, 0.42f), Meat); D.AddShape(G, D.Sphere, FVector(0, 5, -24), FRotator(0, 0, 14), FVector(0.13f, 0.15f, 0.3f), Meat * 0.8f);
	D.AddShape(G, D.Cylinder, FVector(0, 3, -8), FRotator(0, 0, 8), FVector(0.045f, 0.045f, 0.14f), FLinearColor(0.5f, 0.42f, 0.3f)); D.AddShape(G, D.Cylinder, FVector(0, 1, 6), FRotator::ZeroRotator, FVector(0.015f, 0.015f, 0.18f), StSack);
	return G;
}

void FWRStopE::BarnSet()
{
	USceneComponent* G = Part(TEXT("barn"), Here(0, 50));
	const FLinearColor Wall(0.075f, 0.05f, 0.034f), Red(0.13f, 0.024f, 0.016f), Board(0.17f, 0.115f, 0.068f);
	// x: into the barn, 20 to 500. y: 250 to either side. The loft begins at 190, 290 high
	D.Box(G, FVector(260, 0, 1), FVector(480, 500, 2.4f), StEarth);
	for (const float Y : { -1.f, 1.f })
	{
		D.Box(G, FVector(260, Y * 253, 235), FVector(480, 6, 470), Wall); D.Box(G, FVector(18, Y * 238, 235), FVector(16, 26, 470), StPlank); D.Box(G, FVector(190, Y * 120, 140), FVector(16, 16, 280), StPlank);
		D.Box(G, FVector(262, Y * 138, 560), FVector(560, 330, 8), FLinearColor(0.05f, 0.04f, 0.035f), FRotator(0, 0, Y * -36.f)); D.Box(G, FVector(262, Y * 140, 570), FVector(566, 334, 12), StSnow, FRotator(0, 0, Y * -36.f));
		for (const float X : { 24.f, 500.f }) { for (int32 i = 0; i < 5; ++i) { D.Box(G, FVector(X, Y * (25 + 50 * i), 470 + (168 - 35 * i) * 0.5f - 6), FVector(5, 50, 168 - 35 * i), X < 100 ? Red : Wall); } }
	}
	D.Box(G, FVector(500, 0, 235), FVector(6, 500, 470), Wall); D.Box(G, FVector(18, 0, 462), FVector(18, 500, 20), StPlank);
	for (const float Y : { -1.f, 1.f }) { D.Box(G, FVector(4, Y * 326, 226), FVector(7, 150, 440), Red); D.Box(G, FVector(-1, Y * 326, 226), FVector(4, 12, 450), StPlank * 1.6f, FRotator(0, 0, 18 * Y)); } // the two doors, pushed aside
	// the door for the hay, high up in the back wall: that is where the daylight comes in
	D.Box(G, FVector(495, 20, 400), FVector(4, 120, 110), FLinearColor(0.62f, 0.76f, 1.f) * 1.6f, FRotator::ZeroRotator, true);
	D.AddPointLight(G, FVector(400, 20, 430), FLinearColor(0.66f, 0.8f, 1.f), 34.f, 1300.f, true);
	// the boards, with gaps, and some of them black. Each hangs on its far end
	for (int32 i = 0; i < 19; ++i)
	{
		const bool bRot = i == 8 || i == 9 || i == 4 || i == 13 || i == 14;
		USceneComponent* B = D.AddGroup(G, FVector(496, -237 + 26.3 * i, 287)); D.SeqNamed.Add(FString::Printf(TEXT("board%d"), i), B);
		D.Box(B, FVector(-153, 0, 0), FVector(306 - (i * 7) % 5 * 3, bRot ? 19 : 22.5f, 4), bRot ? FLinearColor(0.012f, 0.01f, 0.009f) : Board * (0.8f + 0.1f * ((i * 3) % 4)), FRotator(0, 0, (i * 5) % 7 - 3));
	}
	D.Box(G, FVector(190, 0, 273), FVector(14, 500, 20), StPlank * 1.4f); D.Box(G, FVector(350, 0, 274), FVector(12, 500, 18), StPlank * 1.4f);
	for (const float Y : { 178.f, 222.f }) { D.Box(G, FVector(146, Y, 158), FVector(6, 6, 330), StPlank * 2.f, FRotator(-15, 0, 0)); } for (int32 i = 0; i < 9; ++i) { D.Box(G, FVector(107 + 9 * i, 200, 26 + 33 * i), FVector(5, 44, 5), StPlank * 2.f); } // the ladder
	// what hangs there
	D.Box(G, FVector(330, 0, 494), FVector(12, 500, 14), StPlank); D.Box(G, FVector(196, 0, 494), FVector(12, 500, 14), StPlank);
	for (int32 i = 0; i < 8; ++i) { D.SeqNamed.Add(FString::Printf(TEXT("ham%d"), i), Ham(G, FVector(330, -214 + 58 * i, 478 - (i * 5) % 3 * 6), 40 * i)); }
	for (int32 i = 0; i < 8; ++i)
	{
		USceneComponent* String = D.AddGroup(G, FVector(178, -196 + 46 * i, 264)); D.SeqNamed.Add(FString::Printf(TEXT("onion%d"), i), String);
		for (int32 k = 0; k < 6; ++k) { D.AddShape(String, D.Sphere, FVector(k % 2 ? 4 : -4, k % 3 * 4 - 4, -8 - 9 * k), FRotator::ZeroRotator, FVector(0.088f, 0.088f, 0.08f), k % 3 ? FLinearColor(0.42f, 0.2f, 0.05f) : FLinearColor(0.34f, 0.1f, 0.08f)); }
	}
	for (int32 i = 0; i < 3; ++i) { Sack0(G, FVector(420 - 30 * (i % 2), 90 + 44 * i, 289), i, 1.1f); }
	// not enough straw
	USceneComponent* Straw = D.AddGroup(G, FVector(104, 14, 0));
	D.AddShape(Straw, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(1.7f, 2.3f, 0.56f), StStraw); D.AddShape(Straw, D.Sphere, FVector(-20, 60, 0), FRotator(0, 20, 0), FVector(1.3f, 1.3f, 0.36f), StStraw * 0.8f);
	for (int32 i = 0; i < 26; ++i) { const float A = i * 2.4f; const float Q = 30 + 4.2f * i; D.Box(Straw, FVector(Q * 0.85f * FMath::Cos(A), Q * FMath::Sin(A), FMath::Max(3.f, 29 - 0.27f * Q)), FVector(34, 1.6f, 1.2f), StStraw * (1.f + 0.2f * (i % 3)), FRotator(8 - 5 * (i % 4), 53 * i, 0)); }
	Light(10.);
	D.AddPointLight(D.Root, Here(150, 260, 230), FLinearColor(0.58f, 0.7f, 1.f), 7.f, 900.f, false);
}

void FWRStopE::Loft(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	const double Up0 = 290.;
	if (!Part(TEXT("board9"))) { return; }
	for (const FString& Who : All()) { High(Who, 0.); }
	if (ChoiceId == TEXT("cross") && !Text.Contains(TEXT("board goes")))
	{
		S.Length = 13.f;
		// up with one, out over the edge, down into the straw. And the next
		High(L, Up0); High(L, 0., 7.f);
		Put(L, 0.f, Here(-242, 62), 180.f, TEXT("loft_drop"));
		for (int32 i = 0; i < 2; ++i)
		{
			const float T = 3.4f * i; const double R0 = 58. + 6 * i;
			USceneComponent* Bag = Sack0(D.Root, Here(-202, R0, 291), i, 1.15f); D.AddShape(Bag, D.Sphere, FVector(0, 0, 17), FRotator(6, 30 * i, 4), FVector(0.475f, 0.54f, 0.42f), StSack * 2.2f);
			if (i) { Small(Bag, 2.6f, true); }
			Along(Bag, { T + 0.9f, T + 1.7f, T + 2.2f, T + 2.95f }, { Here(-202, R0, 291), Here(-210, R0, 384), Here(-186, R0, 378), Here(-96 + 22 * i, R0 + 26 * i, 22) }, FRotator::ZeroRotator, FRotator(0, 40 - 70 * i, 0)); Sound(T + 2.9f, TEXT("mo_pat"), 0.7f);
		}
		Onlookers(0.f, { Here(30, 176), Here(64, -66), Here(120, 100), Here(140, -130), Here(170, 210) }, Here(-150, 60), { L }); LookUp(0.f, { L }, Here(-240, 62));
		Still(0.f, Here(400, 190, 104), Here(-150, 62, 252), 74.f);
		// what it is worth, from the dark end of the barn
		const auto Lies = [&](double N, double R, int32 i) { USceneComponent* B = Sack0(D.Root, Here(N, R, 16), i); Later(B, 7.f); return B; };
		Lies(-150, 96, 2); Lies(-120, 26, 3);
		Put(You, 7.f, Here(-22, 92), 0.f, TEXT("pick_up"));
		if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().Rate = 0.8f; }
		if (L != You) { if (FMoPlayer* P = Put(L, 7.f, Here(-96, 176), 212.f, TEXT("coats"))) { USceneComponent* B = Sack0(P->Fig.Get(), FVector(38, 0, 96), 1); B->SetRelativeRotation(FRotator(0, 0, 0)); Small(B, 7.f, true); } }
		USceneComponent* Own = Part(TEXT("own"), Here(-62, 92, 18)); Sack0(Own, FVector::ZeroVector, 4); Later(Own, 7.f);
		Along(Own, { 8.9f, 9.8f, 10.5f }, { Here(-62, 92, 18), Here(-54, 92, 58), Here(-52, 92, 88) });
		Onlookers(7.f, { Here(90, 26), Here(70, 190), Here(120, 60), Here(150, 150) }, Here(-90, 60), { You, L });
		Keep(7.f, Here(-462, -120, 138), Here(-40, 104, 100), 54.f);
		return;
	}
	if (ChoiceId == TEXT("cross"))
	{
		S.Length = 12.5f;
		// along the boards to the far one. The black ones are in between
		const FString X = Text.Contains(TEXT("board goes")) ? Hurt() : L;
		High(X, Up0);
		const float Goes = 2.55f;
		FMoPlayer* P = Put(X, 0.f, Here(-266, 226), -90.f);
		if (P) { MoGo(*P, 0.2f, { MoFlat(Here(-266, 47)) }, 84.f); MoAct(M, *P, Goes, TEXT("loft_fall"), true, 0.1f); }
		Each([Dir = &D, X, Goes, Floor = (float)O.Z, High0 = (float)(O.Z + Up0)](float T) { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(X) : nullptr) { if (T < 4.8f) { Q->Z = FMath::Max(Floor - 30.f, High0 - 400.f * FMath::Max(0.f, T - Goes) * FMath::Max(0.f, T - Goes)); } else { Q->Z = Floor + 20.f; } } });
		const auto Breaks = [&](int32 i, float T, float Far) { if (USceneComponent* B = Part(*FString::Printf(TEXT("board%d"), i))) { const FVector A = B->GetComponentLocation(); MoSlide(S, B, T, T + 0.3f, A, A - FVector(0, 0, 10), FRotator::ZeroRotator, FRotator(Far, 3 * i - 26, 0)); } };
		Breaks(9, Goes, 62.f); Breaks(8, Goes + 0.22f, 48.f); Breaks(10, Goes + 0.1f, 40.f);
		Sound(1.5f, TEXT("mo_scratch"), 0.5f); Sound(Goes, TEXT("crash"), 0.7f); Sound(Goes + 0.75f, TEXT("mo_pat"), 0.9f);
		Onlookers(0.f, { Here(40, 170), Here(60, -90), Here(110, 60), Here(130, 220), Here(150, -150) }, Here(-150, 60), { X });
		Still(0.f, Here(-206, -190, 430), Here(-274, 130, 352), 86.f);
		// on the edge of the straw, not in it. Two pieces of board lie beside them, and the hole is over them
		for (int32 i = 0; i < 3; ++i) { USceneComponent* B = D.AddGroup(D.Root, Here(-196 + 50 * i, 96 - 62 * i, 6)); D.Box(B, FVector::ZeroVector, FVector(118 - 22 * i, 19, 4), FLinearColor(0.012f, 0.01f, 0.009f), FRotator(4 * i, 24 + 64 * i, 3)); Later(B, 4.8f); }
		Put(X, 4.8f, Here(-176, 46), 90.f, TEXT("lie"));
		const FString H = X == You ? (Party.Num() ? L : You) : You;
		if (H != X) { Put(H, 4.8f, Here(-226, 128), 206.f, TEXT("kneel_by")); }
		Onlookers(4.8f, { Here(-150, -76), Here(-226, -100), Here(-96, -132), Here(-262, -30) }, Here(-170, 70), { X, H }); 
		D.AddPointLight(D.Root, Here(-240, 40, 262), FLinearColor(0.66f, 0.8f, 1.f), 12.f, 520.f, false);
		Keep(4.8f, Here(212, 84, 168), Here(-180, 44, 116), 76.f);
		return;
	}
	if (ChoiceId == TEXT("rope"))
	{
		S.Length = 13.f;
		// round the waist, and pulled tight
		const FVector Mid = Here(40, 100);
		FMoPlayer* P = Put(L, 0.f, Mid, 214.f, TEXT("open_hands"));
		const auto Belt = [&](FMoPlayer* Q) { USceneComponent* B = D.AddGroup(Q->Fig.Get(), FVector(1, 0, 104)); for (int32 i = 0; i < 14; ++i) { const float A = i * 360.f / 14; const FVector Round = FRotator(0, A, 0).RotateVector(FVector(16.5, 0, 0)); D.Box(B, FVector(Round.X * 0.92, Round.Y * 1.12, 0), FVector(3.4f, 9.4f, 3.6f), FLinearColor(0.46f, 0.36f, 0.2f), FRotator(0, A, 0)); } D.AddShape(B, D.Sphere, FVector(18, 3, 0), FRotator::ZeroRotator, FVector(0.075f), FLinearColor(0.46f, 0.36f, 0.2f)); return B; };
		if (P)
		{
			USceneComponent* B = Belt(P); USceneComponent* Tail = Rope(B, FVector(18, 3, 0), FVector(46, 6, -2), 5., 0.03f, FLinearColor(0.46f, 0.36f, 0.2f)); Show(Tail, 5.6f, false);
			if (L != You) { Small(B, 1.4f, true); }
			const FVector Beam = Here(-330, 48, 494); // twice round the beam, and a knot
			USceneComponent* Tie = D.AddGroup(D.Root, Beam); for (int32 i = 0; i < 3; ++i) { D.Box(Tie, FVector(0, -5 + 5 * i, 0), FVector(16, 4, 18), FLinearColor(0.46f, 0.36f, 0.2f)); } D.AddShape(Tie, D.Sphere, FVector(-9, 0, -8), FRotator::ZeroRotator, FVector(0.1f), FLinearColor(0.46f, 0.36f, 0.2f)); Later(Tie, 5.6f);
			Cord(5.6f, 1000.f, On(Tie, FVector(-9, 0, -10)), On(P->Fig.Get(), FVector(-16, 0, 105)), 0.032f, FLinearColor(0.46f, 0.36f, 0.2f));
		}
		if (L != You) { Put(You, 0.f, Mid + FRotator(0, 214, 0).RotateVector(FVector(62, 2, 0)), 34.f, TEXT("tie_bag")); }
		Onlookers(0.f, { Here(-40, -30), Here(110, -40), Here(-90, 40), Here(30, -120) }, Mid, { L, You });
		Still(0.f, Mid + FVector(-120, 226, 134), Mid + FVector(-24, -6, 124), 50.f);
		// an hour later: the beam is bare on one side, and they still have the last one to do
		Dark(5.6f, 0.8f);
		High(L, Up0, 5.6f);
		if (P) { MoPlace(*P, 5.6f, MoFlat(Here(-250, 70)), 180.f); MoAct(M, *P, 5.6f, TEXT("loft_drop"), true, 0.f, 0.72f); }
		for (int32 i = 0; i < 5; ++i) { Show(*FString::Printf(TEXT("ham%d"), i), 5.6f, false); }
		const float T0 = 5.6f, Q0 = 1.f / 0.72f;
		USceneComponent* Bag = Sack0(D.Root, Here(-210, 66, 291), 1); Later(Bag, T0);
		Along(Bag, { T0 + 0.9f * Q0, T0 + 1.7f * Q0, T0 + 2.2f * Q0, T0 + 2.2f * Q0 + 0.55f }, { Here(-210, 66, 291), Here(-218, 66, 384), Here(-194, 66, 378), Here(-100, 40, 24) }); Sound(T0 + 3.6f, TEXT("mo_pat"), 0.7f);
		for (int32 i = 0; i < 3; ++i) { USceneComponent* H = Ham(D.Root, Here(-60 - 34 * i, -24 + 74 * i, 40), 70 * i); H->SetWorldRotation(FRotator(80, 70 * i, 0)); Later(H, T0); }
		// whoever is on the ground has the other end
		if (L != You) { if (FMoPlayer* Y = Put(You, T0, Here(-40, 214), 24.f, TEXT("sled_haul"))) { Y->Keys.Last().Rate = 0.35f; } USceneComponent* End = Rope(D.Root, Here(-84, 192, 104), Here(-196, 86, 488), 0.); Later(End, T0); }
		Onlookers(T0, { Here(-10, -80), Here(6, 236), Here(40, -14), Here(30, 140) }, Here(-140, 60), { L, You }); LookUp(T0, { L, You }, Here(-240, 70));
		Keep(T0, Here(440, 40, 226), Here(-190, 84, 248), 82.f);
		return;
	}
	if (ChoiceId == TEXT("cook"))
	{
		S.Length = 12.5f;
		// a low door in a little house of its own, behind the barn. Cool, and dark
		const FVector At0 = Here(-20, 620); USceneComponent* G = Part(TEXT("pump"), At0);
		const FLinearColor Stone(0.13f, 0.13f, 0.135f);
		for (const float Y : { -1.f, 1.f }) { D.Box(G, FVector(120, Y * 128, 110), FVector(240, 14, 220), Stone); D.Box(G, FVector(0, Y * 90, 110), FVector(14, 80, 220), Stone); D.Box(G, FVector(112, Y * 74, 262), FVector(290, 176, 8), StSnow, FRotator(0, 0, Y * -26.f)); }
		D.Box(G, FVector(240, 0, 110), FVector(14, 270, 220), Stone); D.Box(G, FVector(0, 0, 208), FVector(14, 108, 30), Stone); D.Box(G, FVector(120, 0, 221), FVector(240, 260, 5), StPlank); D.Box(G, FVector(0, 0, 250), FVector(12, 150, 56), Stone); D.Box(G, FVector(120, 0, 2), FVector(240, 250, 4), Stone * 0.5f);
		USceneComponent* Door = D.AddGroup(G, FVector(-4, 51, 98));
		D.Box(Door, FVector(-3, -50, 0), FVector(6, 100, 190), StPlank * 1.5f); D.Box(Door, FVector(-7, -50, 40), FVector(3, 98, 9), StPlank); D.Box(Door, FVector(-7, -50, -50), FVector(3, 98, 9), StPlank); D.Box(Door, FVector(-9, -90, 14), FVector(4, 4, 22), StIron);
		for (int32 r = 0; r < 4; ++r)
		{
			D.Box(G, FVector(214, 0, 40 + 42 * r), FVector(38, 236, 3), StPlank); D.Box(G, FVector(130, 112, 40 + 42 * r), FVector(120, 26, 3), StPlank);
			for (int32 i = 0; i < 9; ++i) { if (r == 2 && i == 4) { continue; } Jar(G, FVector(208 + 5 * (i % 2), -102 + 25 * i, 42 + 42 * r), i + r + (i > 5 ? 1 : 0)); } for (int32 i = 0; i < 4; ++i) { Jar(G, FVector(90 + 24 * i, 112, 42 + 42 * r), 1); }
		}
		USceneComponent* One = Jar(G, FVector(202, -2, 126), 1); Show(One, 7.0f, false);
		D.AddShape(G, D.Cylinder, FVector(150, -92, 40), FRotator::ZeroRotator, FVector(0.2f, 0.2f, 0.8f), StIron * 3.f); D.AddShape(G, D.Cylinder, FVector(128, -92, 74), FRotator(80, 0, 0), FVector(0.05f, 0.05f, 0.4f), StIron * 3.f); // the pump
		D.AddPointLight(G, FVector(192, 66, 206), MoWarm, 8.f, 560.f, true); D.AddPointLight(G, FVector(150, -100, 190), MoWarm, 2.f, 260.f, false);
		D.AddPointLight(G, FVector(-240, -130, 230), FLinearColor(0.58f, 0.7f, 1.f), 9.f, 900.f, true);
		const FVector Hinge = Door->GetComponentLocation();
		Reach(L, 0.f, At0 + FVector(-10, -40, 0), 0.f, TEXT("hand_on"), 50., 14.);
		MoSlide(S, Door, 2.2f, 3.6f, Hinge, Hinge, FRotator::ZeroRotator, FRotator(0, 104, 0)); Sound(2.2f, TEXT("door"), 0.7f);
		if (FMoPlayer* P = D.BorrowPlayer(L)) { MoFace(*P, 2.3f, -14.f, 1.f); }
		Onlookers(0.f, { At0 + FVector(-104, -150, 0), At0 + FVector(-176, -120, 0), At0 + FVector(-150, -220, 0), At0 + FVector(-220, -190, 0), At0 + FVector(-70, -240, 0) }, At0, { L });
		Still(0.f, At0 + FVector(-264, 186, 138), At0 + FVector(-24, -34, 128), 62.f);
		// peaches
		if (FMoPlayer* P = Reach(L, 5.2f, At0 + FVector(196, -2, 0), 0.f, TEXT("hand_on"), 50., 14.)) { P->Keys.Last().Rate = 0.6f; MoAct(M, *P, 7.1f, TEXT("tie_bag"), true, 0.7f, 0.4f); MoFace(*P, 7.2f, -52.f, 0.8f); USceneComponent* J = Jar(P->Fig.Get(), FVector(39, 0, 96), 1); Small(J, 7.5f, true); }
		if (L != You) { Put(You, 5.2f, At0 + FVector(54, -56, 0), 6.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoStop(*P, 5.2f); MoFace(*P, 7.6f, -34.f, 0.8f); } }
		Onlookers(5.2f, { At0 + FVector(-60, 8, 0), At0 + FVector(-130, -70, 0), At0 + FVector(-140, 60, 0), At0 + FVector(-210, 0, 0) }, At0 + FVector(200, 0, 0), { L, You });
		Keep(5.2f, At0 + FVector(198, -114, 150), At0 + FVector(112, 34, 118), 96.f);
		return;
	}
	// a pole, and whatever comes down
	S.Length = 12.f;
	const FVector Feet = Here(-128, 40);
	FMoPlayer* P = Put(You, 0.f, Feet, 14.f, TEXT("loft_pole"));
	USceneComponent* Pole = D.AddGroup(D.Root, Feet); D.AddShape(Pole, D.Cylinder, FVector(0, 0, 58), FRotator::ZeroRotator, FVector(0.04f, 0.04f, 2.1f), StPlank * 2.4f);
	if (P) { P->Keys.Last().Rate = 0.8f; }
	Each([Dir = &D, Who = You, X = TWeakObjectPtr<USceneComponent>(Pole)](float T) { const FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr; if (!Q || !X.IsValid() || T > 5.f) { return; } const FVector A = MoHand(*Q, false, false), B = MoHand(*Q, true, false); X->SetWorldLocationAndRotation(A, FRotationMatrix::MakeFromZ(B - A).Rotator()); });
	for (int32 i = 0; i < 4; ++i)
	{
		USceneComponent* String = Part(*FString::Printf(TEXT("onion%d"), i + 3)); if (!String) { continue; }
		const float T = 0.65f + 1.06f * i; Show(String, T, false); Sound(T + 0.4f, TEXT("mo_pat"), 0.5f);
		const FVector From = String->GetComponentLocation();
		for (int32 k = 0; k < 6; ++k) { USceneComponent* B = D.AddGroup(D.Root, From + FVector(0, 0, -8 - 9 * k)); D.AddShape(B, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.088f, 0.088f, 0.08f), k % 3 ? FLinearColor(0.42f, 0.2f, 0.05f) : FLinearColor(0.34f, 0.1f, 0.08f)); Small(B, T, true); FVector Lies(From.X - 90 + 27 * ((k * 5 + i) % 6), From.Y - 50 + 24 * ((k * 3 + i) % 5), 0.); const FVector2D In0((Lies.X - Here(-104, 0).X) / 86., (Lies.Y - Here(0, 64).Y) / 116.); Lies.Z = O.Z + 6. + 27. * FMath::Sqrt((float)FMath::Max(0., 1. - In0.X * In0.X - In0.Y * In0.Y)); MoSlide(S, B, T + 0.02f * k, T + 0.5f + 0.04f * k, From + FVector(0, 0, -8 - 9 * k), Lies, FRotator::ZeroRotator, FRotator(0, 90 * k, 0)); }
		// and forty years of dust
		for (int32 k = 0; k < 3; ++k) { USceneComponent* Dust0 = D.AddGroup(D.Root, From); if (USceneComponent* Puff = D.AddPuff(Dust0, FVector::ZeroVector, 90.f + 30 * k, 80.f, FLinearColor(0.3f, 0.27f, 0.22f), 0.26f)) { Puff->SetWorldRotation(FRotator(0, 0, 0)); } Small(Dust0, T + 0.05f * k, true); MoSlide(S, Dust0, T, T + 3.f, From + FVector(-10, 20 * k - 20, -20), From + FVector(-24, 34 * k - 34, -170 - 20 * k), FRotator::ZeroRotator, FRotator::ZeroRotator); Small(Dust0, T + 3.2f, false); }
	}
	Onlookers(0.f, { Here(-90, -90), Here(-20, -60), Here(-150, 214), Here(-60, -150), Here(30, -130) }, Here(-170, 50), { You }); LookUp(0.f, { You }, Here(-190, 70));
	Still(0.f, Here(170, 190, 110), Here(-140, 46, 170), 62.f);
	// it is in their hair
	Put(You, 5.2f, Here(-40, -40), 8.f, TEXT("pick_up")); if (P) { P->Keys.Last().Rate = 0.7f; }
	Pole->SetWorldRotation(FRotator::ZeroRotator); MoSlide(S, Pole, 5.2f, 5.22f, Here(-178, -96, 60), Here(-178, -96, 60), FRotator(8, 0, 10), FRotator(8, 0, 10));
	if (L != You) { Put(L, 5.2f, Here(-86, 96), 22.f, TEXT("hold_shoulder")); }
	Onlookers(5.2f, { Here(-20, 176), Here(24, 44), Here(40, -120), Here(70, 130) }, Here(-150, 40), { You, L });
	for (const FString& Who : All())
	{
		FMoPlayer* Q = D.BorrowPlayer(Who); if (!Q || (Who == You)) { continue; }
		USceneComponent* Grey = D.AddGroup(Q->Fig.Get(), FVector(0, 0, 150)); const FLinearColor Dust1(0.24f, 0.21f, 0.16f);
		for (const float Y : { -17.f, 17.f }) { D.AddShape(Grey, D.Sphere, FVector(2, Y, -1), FRotator::ZeroRotator, FVector(0.17f, 0.15f, 0.05f), Dust1); } D.AddShape(Grey, D.Sphere, FVector(5, 0, 23), FRotator::ZeroRotator, FVector(0.2f, 0.19f, 0.07f), Dust1);
		D.AddShape(Grey, D.Sphere, FVector(7, 16, 5), FRotator(0, 40, 20), FVector(0.05f, 0.09f, 0.012f), FLinearColor(0.42f, 0.2f, 0.05f)); // a skin of an onion
		Small(Grey, 5.2f, true);
	}
	for (int32 k = 0; k < 4; ++k) { USceneComponent* Dust0 = D.AddGroup(D.Root, Here(-130 + 40 * k, -60 + 70 * k, 190)); D.AddPuff(Dust0, FVector::ZeroVector, 110.f, 90.f, FLinearColor(0.3f, 0.27f, 0.22f), 0.2f); Later(Dust0, 5.2f); }
	D.AddPointLight(D.Root, Here(-300, -40, 210), FLinearColor(0.8f, 0.8f, 0.85f), 7.f, 520.f, false);
	Keep(5.2f, Here(-462, -70, 150), Here(-60, 44, 94), 60.f);
}

// ------------------------------------------------------------------ the ring: a line of bare ground round a house, and somebody who keeps it bare

/** It goes round for as long as anybody looks, also behind the text: it walks its circle like a person. A0: where it is at T, in degrees; B0: how fast. */
FMoPlayer* FWRStopE::Tractor(float A0, float Pace, bool bGoes)
{
	FMoPlayer* P = M.Player(TEXT("ring_tractor"));
	if (!P)
	{
		TSharedPtr<FMoPlayer> New = MakeShared<FMoPlayer>();
		New->Name = TEXT("ring_tractor"); New->Z = (float)O.Z + 11.f;
		USceneComponent* G = D.AddGroup(D.Root, Round(A0, 0)); New->Fig = G; M.Players.Add(New); P = New.Get(); D.SeqNamed.Add(TEXT("tractor"), G);
		const FLinearColor Paint(0.2f, 0.03f, 0.015f), Rubber(0.012f, 0.012f, 0.013f);
		D.Box(G, FVector(56, 0, 92), FVector(130, 44, 44), Paint); D.Box(G, FVector(122, 0, 88), FVector(5, 40, 46), StIron); D.Box(G, FVector(20, 0, 58), FVector(180, 26, 26), StIron); D.Box(G, FVector(-66, 0, 72), FVector(70, 60, 40), StIron * 0.8f);
		for (const float Y : { -1.f, 1.f })
		{
			D.AddShape(G, D.Cylinder, FVector(-74, Y * 74, 66), FRotator(0, 0, 90), FVector(1.34f, 1.34f, 0.34f), Rubber); D.AddShape(G, D.Cylinder, FVector(-74, Y * 82, 66), FRotator(0, 0, 90), FVector(0.72f, 0.72f, 0.24f), Paint * 1.3f);
			D.AddShape(G, D.Cylinder, FVector(100, Y * 56, 34), FRotator(0, 0, 90), FVector(0.68f, 0.68f, 0.2f), Rubber); D.AddShape(G, D.Cylinder, FVector(100, Y * 60, 34), FRotator(0, 0, 90), FVector(0.36f, 0.36f, 0.17f), Paint * 1.3f);
			D.Box(G, FVector(-78, Y * 66, 136), FVector(116, 40, 5), Paint); D.AddShape(G, D.Sphere, FVector(128, Y * 26, 118), FRotator::ZeroRotator, FVector(0.15f, 0.17f, 0.17f), Y > 0 ? FLinearColor(1.f, 0.86f, 0.6f) * 9.f : StIron, Y > 0, false);
			D.Box(G, FVector(150, Y * 34, 46), FVector(90, 6, 8), StIron);
		}
		D.Box(G, FVector(204, 0, 30), FVector(9, 168, 52), FLinearColor(0.11f, 0.085f, 0.03f), FRotator(-14, 14, 0)); D.AddShape(G, D.Sphere, FVector(222, 26, 6), FRotator(0, 14, 0), FVector(0.6f, 1.5f, 0.3f), StSnow * 0.7f); // the blade, and what it pushes
		D.AddShape(G, D.Cylinder, FVector(84, 14, 138), FRotator::ZeroRotator, FVector(0.06f, 0.06f, 0.56f), StIron); // the pipe
		D.Box(G, FVector(-62, 0, 92), FVector(42, 46, 7), Rubber); D.Box(G, FVector(-86, 0, 110), FVector(6, 44, 32), Rubber); // the seat
		D.AddShape(G, D.Cylinder, FVector(-6, 0, 128), FRotator(-52, 0, 0), FVector(0.04f, 0.04f, 0.5f), StIron); D.AddShape(G, D.Cylinder, FVector(-19, 0, 142), FRotator(-52, 0, 0), FVector(0.4f, 0.4f, 0.025f), Rubber);
		D.AddShape(G, D.Cylinder, FVector(34, 0, 116), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.05f), StIron * 2.f); // where the gas goes in
		D.AddPointLight(G, FVector(262, 26, 116), FLinearColor(1.f, 0.84f, 0.58f), 22.f, 900.f, true);
	}
	P->Keys.Reset(); MoPlace(*P, 0.f, MoFlat(Round(A0, 0)), A0 + 90.f);
	if (bGoes) { TArray<FVector2D> Way; for (int32 i = 1; i < 220; ++i) { Way.Add(MoFlat(Round(A0 + 8. * i, 0))); } MoGo(*P, 0.f, Way, Pace); }
	return P;
}

/** Somebody on its seat who is only looked at: a body that belongs to the tractor. Turn: how far round she looks, 0 to 1. */
void FWRStopE::Rides(const TCHAR* Move, float T)
{
	USceneComponent* G = Part(TEXT("tractor")); if (!G) { return; }
	USceneComponent* Seat0 = Part(TEXT("rider"));
	if (!Seat0)
	{
		Seat0 = D.AddGroup(G, FVector(-60, 0, 46)); D.SeqNamed.Add(TEXT("rider"), Seat0);
		if (bReal)
		{
			FMoPlayer Her; Her.Base = D.AddRealPerson(Seat0, TEXT("ringwoman"), 2.4f);
			if (Her.Base.IsValid()) { D.ReadyPlayer(Her, TEXT("ringwoman")); D.SeqNamed.Add(TEXT("rider_base"), Her.Base.Get()); }
		}
		else { D.DressFigure(D.AddFigure(Seat0, FVector(0, 0, -20), FLinearColor(0.2f, 0.05f, 0.035f), 1.f), TEXT("stranger_female")); }
	}
	if (USkeletalMeshComponent* Rider0 = Cast<USkeletalMeshComponent>(Part(TEXT("rider_base"))))
	{
		FWRMoveState St; St.Move = M.Find(Move); St.MoveTime = T; St.MoveWeight = 1.f;
		if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Rider0->GetAnimInstance())) { A->Set(St); }
	}
}

void FWRStopE::RingSet()
{
	// the bare ground, and what the blade has thrown to both sides of it
	for (int32 i = 0; i < 60; ++i)
	{
		const float A = 6.f * i;
		D.Box(D.Root, Round(A, 0, 5.5), FVector(132, 42, 11), StEarth * (0.7f + 0.12f * ((i * 7) % 5)), FRotator(0, A, 0));
		for (const double Q : { -80., 80. }) { D.AddShape(D.Root, D.Sphere, Round(A + 1.5f * (i % 3), Q, 6), FRotator(0, A, 0), FVector(0.34f + 0.05f * (i % 3), 0.62f, 0.3f + 0.05f * ((i * 3) % 4)), StSnow); }
	}
	USceneComponent* G = Part(TEXT("house"), Round(0, -340));
	const FLinearColor White(0.3f, 0.3f, 0.29f);
	D.Box(G, FVector(16, 0, 150), FVector(230, 280, 220), White); D.Box(G, FVector(16, 0, 20), FVector(236, 286, 44), FLinearColor(0.08f, 0.08f, 0.085f));
	for (int32 i = 0; i < 9; ++i) { D.Box(G, FVector(-100, 0, 58 + 24 * i), FVector(2, 282, 1.6f), White * 0.55f); }
	for (const float Y : { -1.f, 1.f }) { D.Box(G, FVector(4, Y * 82, 316), FVector(290, 200, 8), FLinearColor(0.05f, 0.05f, 0.055f), FRotator(0, 0, Y * -34.f)); D.Box(G, FVector(4, Y * 83, 325), FVector(296, 200, 12), StSnow, FRotator(0, 0, Y * -34.f)); }
	for (int32 i = 0; i < 5; ++i) { D.Box(G, FVector(-96, 0, 270 + 20 * i), FVector(6, 250 - 58 * i, 20), White); }
	// the porch: 44 high, three steps down towards the road
	D.Box(G, FVector(-142, 0, 22), FVector(92, 280, 44), StPlank * 1.4f); for (int32 i = 0; i < 2; ++i) { D.Box(G, FVector(-202 - 28 * i, 40, 14 - 7 * i + 1), FVector(30, 110, 30 - 14 * i), StPlank * 1.7f); }
	D.Box(G, FVector(-140, 0, 252), FVector(104, 292, 8), StPlank); D.Box(G, FVector(-140, 0, 262), FVector(104, 292, 12), StSnow);
	for (const float Y : { -132.f, -26.f, 106.f, 134.f }) { D.Box(G, FVector(-182, Y, 148), FVector(8, 8, 208), White); } D.Box(G, FVector(-182, -79, 96), FVector(5, 106, 5), White);
	for (int32 i = 0; i < 5; ++i) { D.Box(G, FVector(-182, -114 + 18 * i, 70), FVector(3, 3, 50), White); }
	Pane0(G, FVector(-100, -74, 150), FVector(4, 62, 74), MoWarm * 0.8f);
	D.Box(G, FVector(-100.5f, 40, 144), FVector(3, 84, 196), StBlack); // the dark behind the door
	USceneComponent* Door = D.AddGroup(G, FVector(-103, 81, 144)); D.SeqNamed.Add(TEXT("housedoor"), Door); D.Box(Door, FVector(0, -41, 0), FVector(4, 82, 194), FLinearColor(0.05f, 0.11f, 0.08f)); D.AddShape(Door, D.Sphere, FVector(-5, -74, -4), FRotator::ZeroRotator, FVector(0.06f), StTin * 1.5f);
	D.AddPointLight(G, FVector(-150, -60, 196), MoWarm, 9.f, 700.f, true);
	// the shed outside the line, with the drum behind it
	USceneComponent* Shed = Part(TEXT("shed"), Here(150, 480)); 
	D.Box(Shed, FVector(0, 0, 100), FVector(170, 150, 200), FLinearColor(0.13f, 0.024f, 0.016f)); D.Box(Shed, FVector(0, 0, 208), FVector(196, 176, 9), StPlank, FRotator(6, 0, 0)); D.Box(Shed, FVector(0, 0, 218), FVector(196, 176, 12), StSnow, FRotator(6, 0, 0));
	USceneComponent* Drum = Part(TEXT("drum"), Here(150, 372, 0)); D.AddShape(Drum, D.Cylinder, FVector(0, 0, 44), FRotator::ZeroRotator, FVector(0.58f, 0.58f, 0.88f), FLinearColor(0.035f, 0.09f, 0.14f)); for (const float Z0 : { 30.f, 58.f, 87.f }) { D.AddShape(Drum, D.Cylinder, FVector(0, 0, Z0), FRotator::ZeroRotator, FVector(0.61f, 0.61f, 0.03f), FLinearColor(0.03f, 0.07f, 0.11f)); } D.AddShape(Drum, D.Cylinder, FVector(-14, 0, 90), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.05f), StTin);
	Light(10.);
}

void FWRStopE::RingTalk(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	const float Deg = 57.2958f * 75.f / 340.f; // how far it gets in a second
	USceneComponent* House = Part(TEXT("house")); USceneComponent* Drum = Part(TEXT("drum")); USceneComponent* Door = Part(TEXT("housedoor"));
	if (!House || !Drum || !Door || !Part(TEXT("tractor"))) { return; }
	const FVector Porch = House->GetComponentLocation();
	for (const FString& Who : All()) { High(Who, 0.); }
	if (ChoiceId == TEXT("fuel_her"))
	{
		S.Length = 13.f;
		// the only time it stands still. She does not take her eyes off the line
		Tractor(226.f, 75.f, false); Rides(TEXT("ring_back"), 1.6f);
		const FVector T0 = Round(226, 0), Fwd = FRotator(0, 316, 0).RotateVector(FVector(1, 0, 0)), Outer = FRotator(0, 226, 0).RotateVector(FVector(1, 0, 0));
		const FVector Cap = T0 + Fwd * 34;
		FMoPlayer* P = Reach(L, 0.f, Cap + Outer * 7, 46.f, TEXT("pot_pour"), 54., 13., 0.62f);
		High(L, 38.); { USceneComponent* Step0 = D.AddGroup(D.Root, Cap + Outer * 62 - Fwd * 12, FRotator(0, 46, 0)); D.Box(Step0, FVector(0, 0, 19), FVector(52, 58, 38), StPlank * 2.2f); for (const float Z0 : { 9.f, 28.f }) { D.Box(Step0, FVector(-27, 0, Z0), FVector(2, 58, 3), StPlank); } Show(Step0, 5.8f, false); }
		if (P)
		{
			USceneComponent* Can = D.AddGroup(D.Root, Cap); const FLinearColor Red(0.32f, 0.022f, 0.012f);
			D.Box(Can, FVector(0, 0, -21), FVector(33, 15, 32), Red); D.Box(Can, FVector(0, 0, -1), FVector(24, 2.4f, 2.4f), Red); D.AddShape(Can, D.Cylinder, FVector(21, 0, -5), FRotator(-52, 0, 0), FVector(0.04f, 0.04f, 0.2f), StIron); Show(Can, 5.8f, false);
			InHand(L, Can, 0.9f, 2.f, FRotator(-14, 0, 0), FRotator(-58, 0, 0));
		}
		Onlookers(0.f, { T0 + Outer * 150 - Fwd * 150, T0 + Outer * 220 - Fwd * 90, T0 + Outer * 120 - Fwd * 240, T0 + Outer * 210 - Fwd * 220, T0 + Outer * 290 - Fwd * 160 }, T0, { L });
		Still(0.f, T0 + Fwd * 300 + Outer * 25 + FVector(0, 0, 212), T0 + Outer * 26 + FVector(0, 0, 150), 52.f);
		// a whole ham in a flour sack, on the rail of the porch. She has gone on
		MoCue(S, 5.8f, [Dir = &D]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("ring_tractor")) : nullptr) { Q->Keys.StableSort([](const FMoKey& X, const FMoKey& Y) { return X.T < Y.T; }); } });
		FMoPlayer* Goes = M.Player(TEXT("ring_tractor")); { TArray<FVector2D> Way; for (int32 i = 1; i < 220; ++i) { Way.Add(MoFlat(Round(196 + 8. * i, 0))); } MoPlace(*Goes, 5.8f, MoFlat(Round(196, 0)), 286.f); MoGo(*Goes, 5.8f, Way, 75.f); }
		MoCue(S, 5.8f, [this0 = Part(TEXT("rider_base")), Mv = M.Find(TEXT("ring_drive"))]() { if (USkeletalMeshComponent* Rider0 = Cast<USkeletalMeshComponent>(this0)) { FWRMoveState St; St.Move = Mv; St.MoveTime = 1.f; St.MoveWeight = 1.f; if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Rider0->GetAnimInstance())) { A->Set(St); } } });
		const FVector Rail = Porch + FVector(-120, -22, 44);
		USceneComponent* Bench = D.AddGroup(D.Root, Rail); D.Box(Bench, FVector(0, 0, 44), FVector(40, 92, 5), StPlank * 1.8f); for (const float Y : { -38.f, 38.f }) { D.Box(Bench, FVector(0, Y, 21), FVector(34, 5, 42), StPlank * 1.8f); }
		const auto Wrapped = [&](USceneComponent* On, const FVector& At0, const FRotator& R0) { USceneComponent* H = D.AddGroup(On, At0, R0); const FLinearColor Flour(0.55f, 0.52f, 0.45f); D.AddShape(H, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.3f, 0.56f, 0.28f), Flour); D.AddShape(H, D.Sphere, FVector(0, 26, 3), FRotator(0, 0, 14), FVector(0.17f, 0.26f, 0.15f), Flour * 0.9f); D.AddShape(H, D.Cylinder, FVector(0, 33, 5), FRotator(0, 0, 90), FVector(0.12f, 0.12f, 0.03f), StSack); D.Box(H, FVector(-14, -3, 2), FVector(2, 22, 12), FLinearColor(0.05f, 0.09f, 0.2f), FRotator(12, 0, 0)); return H; };
		USceneComponent* Ham0 = Wrapped(D.Root, Rail + FVector(-4, 0, 60), FRotator::ZeroRotator); Show(Ham0, 8.1f, false);
		High(L, 44., 5.8f);
		if (FMoPlayer* Q = Reach(L, 5.8f, Rail + FVector(-4, 0, -44), 0.f, TEXT("lay_place"), 48., 0.)) { Q->Keys.Last().Rate = 0.5f; MoAct(M, *Q, 7.6f, TEXT("coats"), true, 0.8f); MoFace(*Q, 8.6f, 64.f, 1.2f); USceneComponent* Held = Wrapped(Q->Fig.Get(), FVector(37, 0, 108), FRotator::ZeroRotator); Small(Held, 8.1f, true); }
		TArray<FVector> Yard = { Here(150, 220), Here(196, 316), Here(166, 136), Here(236, 226), Here(220, 110) };
		Onlookers(5.8f, Yard, Rail, { L });
		Keep(5.8f, Porch + FVector(-160, 262, 176), Porch + FVector(-164, 0, 172), 62.f); D.AddPointLight(D.Root, Porch + FVector(-236, 150, 196), FLinearColor(0.7f, 0.78f, 1.f), 5.f, 420.f, false);
		return;
	}
	if (ChoiceId == TEXT("talk"))
	{
		S.Length = 13.f;
		// beside the wheel, on the snow, at its pace. The way out is a little longer than hers
		const float A0 = 172.f;
		Tractor(A0, 75.f, true); Rides(TEXT("ring_drive"), 0.6f);
		if (FMoPlayer* P = Put(You, 0.f, Round(A0 - 4, 128), A0 + 86.f)) { TArray<FVector2D> Way; for (int32 i = 1; i < 220; ++i) { Way.Add(MoFlat(Round(A0 - 4 + 8. * i, 128))); } MoGo(*P, 0.f, Way, 75.f * 468.f / 340.f); }
		Onlookers(0.f, { Here(130, 70), Here(190, 150), Here(170, -10), Here(240, 90), Here(250, 210) }, Round(210, 0), { You });
		Still(0.f, Round(276, 170, 136), Round(206, 50, 108), 50.f);
		// supper. The door was shut before
		const FVector H0 = Door->GetComponentLocation(); MoSlide(S, Door, 8.6f, 11.6f, H0, H0, FRotator::ZeroRotator, FRotator(0, 84, 0));
		const float A1 = 146.f; const auto Again = [&](FMoPlayer* P, float Deg0, double Outside, float Pace) { if (!P) { return; } TArray<FVector2D> Way; for (int32 i = 1; i < 220; ++i) { Way.Add(MoFlat(Round(Deg0 + 8. * i, Outside))); } MoPlace(*P, 6.3f, MoFlat(Round(Deg0, Outside)), Deg0 + 90.f); MoGo(*P, 6.3f, Way, Pace); };
		Again(M.Player(TEXT("ring_tractor")), A1, 0., 75.f); Again(D.BorrowPlayer(You), A1 - 4.f, 128., 75.f * 468.f / 340.f);
		Onlookers(6.3f, { Here(196, 6), Here(260, 84), Here(300, 20), Here(330, 130), Here(370, 60) }, Round(230, 0), { You });
		Keep(6.3f, Here(424, 262, 150), Porch + FVector(-130, -16, 132), 50.f);
		return;
	}
	if (ChoiceId == TEXT("drive"))
	{
		S.Length = 13.f;
		const float A0 = 146.f;
		Tractor(A0, 75.f, true); if (USceneComponent* R0 = Part(TEXT("rider"))) { R0->SetVisibility(false, true); }
		// the seat is 60 behind the middle: ten degrees behind it on a circle of their own, which goes on behind the text like that of the tractor
		const auto Seated0 = [&](float T, float From, float Pace)
		{
			FMoPlayer* P = D.BorrowPlayer(L); if (!P) { return; }
			if (T <= 0.f) { P->Keys.Reset(); } P->Z = (float)O.Z + 57.f;
			TArray<FVector2D> Way; for (int32 i = 1; i < 220; ++i) { Way.Add(MoFlat(Round(From - 10. + 8. * i, 5.25))); }
			MoPlace(*P, T, MoFlat(Round(From - 10., 5.25)), From + 80.f); MoGo(*P, T, Way, Pace * 345.25f / 340.f); MoAct(M, *P, T, TEXT("ring_drive"), true, 0.f);
		};
		Seated0(0.f, A0, 75.f); Seated0(7.4f, 94.f, 42.f);
		FMoPlayer* Her = Guest(TEXT("ringwoman"), true, Porch + FVector(-164, 40, 0), 180.f); Her->Keys.Reset();
		const FVector Seat1 = Porch + FVector(-176, 36, 0);
		Her->Z = (float)O.Z - 3.f; MoPlace(*Her, 0.f, MoFlat(Seat1), 180.f); MoAct(M, *Her, 0.f, TEXT("hall_sit"), true, 0.f); MoAct(M, *Her, 7.4f, TEXT("kid_sleep"), true, 0.f, 0.7f);
		Onlookers(0.f, { Here(110, 40), Here(150, 130), Here(200, 20), Here(210, 210), Here(260, 110) }, Round(210, 0), { L });
		Still(0.f, Round(252, 160, 138), Round(188, 0, 116), 46.f);
		// she was asleep before she had sat down. Somebody has put a blanket over her. The tractor comes round behind her
		USceneComponent* Wool = D.AddGroup(D.Root, Seat1); const FLinearColor Cloth(0.05f, 0.1f, 0.16f), Hem(0.3f, 0.27f, 0.2f);
		D.Box(Wool, FVector(-20, 0, 60), FVector(62, 54, 5), Cloth, FRotator(5, 0, 0)); D.AddShape(Wool, D.Cylinder, FVector(-50, 0, 54), FRotator(0, 0, 90), FVector(0.13f, 0.13f, 0.54f), Cloth); D.Box(Wool, FVector(-56, 0, 34), FVector(5, 56, 44), Cloth, FRotator(-3, 0, 0)); D.Box(Wool, FVector(-57.5f, 0, 14), FVector(5, 57, 4), Hem, FRotator(-3, 0, 0));
		for (const float Y : { -28.f, 28.f }) { D.Box(Wool, FVector(-26, Y, 46), FVector(58, 4, 32), Cloth, FRotator(4, 0, Y > 0 ? 6 : -6)); } Later(Wool, 7.4f);
		{ FMoPlayer* P = M.Player(TEXT("ring_tractor")); TArray<FVector2D> Way; for (int32 i = 1; i < 220; ++i) { Way.Add(MoFlat(Round(94. + 8. * i, 0))); } MoPlace(*P, 7.4f, MoFlat(Round(94, 0)), 184.f); MoGo(*P, 7.4f, Way, 42.f); }
		Onlookers(7.4f, { Here(170, 190), Here(150, 60), Here(190, 130), Here(220, 10), Here(260, 90) }, Round(240, 0), { L });
		D.AddPointLight(D.Root, Porch + FVector(-330, -90, 190), FLinearColor(0.7f, 0.78f, 1.f), 4.f, 420.f, false);
		Keep(7.4f, Porch + FVector(-392, -306, 262), Porch + FVector(-256, 62, 116), 60.f);
		return;
	}
	// thirty seconds. Behind the shed
	S.Length = 11.6f;
	const float A0 = 24.f;
	Tractor(A0, 75.f, true); Rides(TEXT("ring_drive"), 0.6f);
	const FVector At0 = Drum->GetComponentLocation();
	// tipped on its edge, over two cans
	MoSlide(S, Drum, 0.4f, 2.2f, At0, At0 + FVector(-26, 0, 30), FRotator::ZeroRotator, FRotator(66, 0, 0));
	const auto Can = [&](const FVector& Where) { USceneComponent* C0 = D.AddGroup(D.Root, Where); const FLinearColor Red(0.32f, 0.022f, 0.012f); D.Box(C0, FVector(0, 0, 17), FVector(33, 15, 34), Red); D.Box(C0, FVector(0, 0, 39), FVector(22, 2.4f, 2.4f), Red); D.Box(C0, FVector(0, 0, 35), FVector(2.4f, 2.4f, 6), Red); return C0; };
	USceneComponent* C1 = Can(At0 + FVector(-118, -6, 9)); D.Box(C1, FVector(0, 0, -4.5f), FVector(46, 26, 9), StPlank * 2.f); USceneComponent* C2 = Can(At0 + FVector(-176, 62, 0)); Show(C1, 6.4f, false); Show(C2, 6.4f, false);
	USceneComponent* Run0 = D.AddGroup(D.Root, FVector::ZeroVector); Rope(Run0, At0 + FVector(-106, 0, 66), At0 + FVector(-114, -5, 42), 0., 0.03f, FLinearColor(0.3f, 0.2f, 0.05f)); Small(Run0, 2.3f, true); Show(Run0, 6.4f, false); Sound(2.3f, TEXT("mo_spin"), 0.35f);
	if (FMoPlayer* P = Put(You, 0.f, At0 + FVector(-8, -62, 0), 90.f, TEXT("lay_place"))) { P->Keys.Last().Rate = 0.5f; }
	if (L != You) { Put(L, 0.f, At0 + FVector(-124, 44, 0), -88.f, TEXT("kneel_work")); }
	Onlookers(0.f, { At0 + FVector(-150, 200, 0), At0 + FVector(50, -140, 0), At0 + FVector(-230, 190, 0), At0 + FVector(-10, -200, 0) }, Round(200, 0), { You, L });
	Still(0.f, At0 + FVector(-330, -170, 96), At0 + FVector(-88, 4, 74), 62.f);
	// she cannot stop. She can look back
	USceneComponent* Lies = D.AddGroup(D.Root, At0); (void)Lies;
	MoSlide(S, Drum, 6.4f, 6.42f, At0 + FVector(-40, -30, 32), At0 + FVector(-40, -30, 32), FRotator(90, 40, 0), FRotator(90, 40, 0));
	D.AddShape(D.Root, D.Sphere, At0 + FVector(-96, 14, 5), FRotator(0, 20, 0), FVector(0.9f, 0.6f, 0.1f), FLinearColor(0.02f, 0.016f, 0.012f), false, false)->SetVisibility(true);
	MoCue(S, 6.4f, [Base0 = TWeakObjectPtr<USceneComponent>(Part(TEXT("rider_base"))), Mv = M.Find(TEXT("ring_back"))]() { if (USkeletalMeshComponent* Rider0 = Cast<USkeletalMeshComponent>(Base0.Get())) { FWRMoveState St; St.Move = Mv; St.MoveTime = 1.6f; St.MoveWeight = 1.f; if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Rider0->GetAnimInstance())) { A->Set(St); } } });
	if (FMoPlayer* P = M.Player(TEXT("ring_tractor"))) { const float A1 = 137.f; TArray<FVector2D> Way; for (int32 i = 1; i < 220; ++i) { Way.Add(MoFlat(Round(A1 + 8. * i, 0))); } MoPlace(*P, 6.4f, MoFlat(Round(A1, 0)), A1 + 90.f); MoGo(*P, 6.4f, Way, 75.f); }
	TArray<FString> Who = All();
	for (int32 i = 0; i < Who.Num(); ++i) { const FVector From = Here(250 + 46 * i, 60 + 40 * (i % 3)); if (FMoPlayer* P = Put(Who[i], 6.4f, From, 214.f)) { if (i < 2) { D.HoldProp(P, FMoProp::Can, 6.4f); } MoGo(*P, 6.4f + 0.2f * i, { MoFlat(From + FVector(-330, -190 + 12 * i, 0)) }, 74.f + 4.f * i); } }
	Keep(6.4f, At0 + FVector(-196, 40, 92), Round(216, 0, 84), 58.f);
}

// ------------------------------------------------------------------ under the floor: a tidy room, and a light between the boards

/** The room stands in the yard, on its own floor. Places are given in it: how far in from its middle, how far to the right, how high over its boards. The door is in the wall on the left. */
void FWRStopE::CabinSet()
{
	USceneComponent* G = Part(TEXT("room"), Rm(0, 0));
	const FLinearColor Log(0.13f, 0.078f, 0.04f), Floor(0.19f, 0.125f, 0.07f), Paint(0.2f, 0.23f, 0.19f);
	for (int32 i = 0; i < 19; ++i) { D.Box(G, FVector(0, -234 + 26 * i, -2), FVector(500, 25.2f, 4), Floor * (0.82f + 0.09f * ((i * 5) % 4))); } D.Box(G, FVector(0, 0, -14), FVector(500, 494, 18), StBlack);
	for (int32 k = 0; k < 11; ++k)
	{
		const float Z0 = 12.f + 24.f * k, Tone = 0.85f + 0.1f * ((k * 3) % 4);
		D.Box(G, FVector(254, 0, Z0), FVector(16, 510, 23), Log * Tone); D.Box(G, FVector(0, 254, Z0), FVector(510, 16, 23), Log * Tone); D.Box(G, FVector(-254, 0, Z0), FVector(16, 510, 23), Log * Tone);
		if (k < 8) { D.Box(G, FVector(-160, -254, Z0), FVector(190, 16, 23), Log * Tone); D.Box(G, FVector(145, -254, Z0), FVector(220, 16, 23), Log * Tone); } else { D.Box(G, FVector(0, -254, Z0), FVector(510, 16, 23), Log * Tone); }
	}
	D.Box(G, FVector(0, 0, 270), FVector(520, 520, 8), Log * 0.8f); for (int32 i = 0; i < 4; ++i) { D.Box(G, FVector(-190 + 126 * i, 0, 256), FVector(14, 500, 16), Log * 0.7f); }
	for (const float X : { -64.f, 34.f }) { D.Box(G, FVector(X, -252, 98), FVector(8, 24, 196), StPlank * 2.f); } D.Box(G, FVector(-15, -252, 196), FVector(106, 24, 8), StPlank * 2.f);
	D.Box(G, FVector(-60, -300, 96), FVector(5, 92, 192), StPlank * 1.6f, FRotator(0, 8, 0)); // the door, open to the outside
	// the table with the tape player on it, two small chairs
	USceneComponent* Table = D.AddGroup(G, FVector(166, -96, 0)); D.Box(Table, FVector(0, 0, 72), FVector(86, 124, 5), Floor * 1.3f); for (const float X : { -36.f, 36.f }) { for (const float Y : { -54.f, 54.f }) { D.Box(Table, FVector(X, Y, 35), FVector(6, 6, 70), Floor); } }
	for (const float Y : { -34.f, 30.f }) { USceneComponent* Seat0 = D.AddGroup(G, FVector(98, -96 + Y, 0), FRotator(0, Y > 0 ? 9 : -5, 0)); D.Box(Seat0, FVector(0, 0, 38), FVector(30, 30, 4), Paint); D.Box(Seat0, FVector(-14, 0, 58), FVector(3, 30, 36), Paint); for (const float X : { -12.f, 12.f }) { for (const float Q : { -12.f, 12.f }) { D.Box(Seat0, FVector(X, Q, 18), FVector(3, 3, 36), Paint); } } }
	USceneComponent* Tape = D.AddGroup(Table, FVector(-8, 14, 75), FRotator(0, 8, 0)); D.SeqNamed.Add(TEXT("tape"), Tape);
	D.Box(Tape, FVector(0, 0, 10), FVector(17, 42, 20), FLinearColor(0.12f, 0.125f, 0.13f)); D.Box(Tape, FVector(-9, 0, 12), FVector(1.5f, 17, 11), StBlack); D.Box(Tape, FVector(0, 0, 25), FVector(3, 34, 2), StIron); for (const float Y : { -16.f, 16.f }) { D.Box(Tape, FVector(0, Y, 22), FVector(3, 2, 7), StIron); D.AddShape(Tape, D.Cylinder, FVector(-9, Y * 0.88f, 10), FRotator(90, 0, 0), FVector(0.12f, 0.12f, 0.015f), StIron); }
	for (int32 i = 0; i < 5; ++i) { USceneComponent* Key = D.AddGroup(Tape, FVector(-6, -8 + 4 * i, 20.5f)); D.Box(Key, FVector::ZeroVector, FVector(5, 3.2f, 2), StTin); if (i == 2) { D.SeqNamed.Add(TEXT("key"), Key); } }
	for (int32 i = 0; i < 2; ++i) { USceneComponent* Reel = D.AddGroup(Tape, FVector(-10, i ? 4.f : -4.f, 12)); D.SeqNamed.Add(i ? TEXT("reel1") : TEXT("reel0"), Reel); D.AddShape(Reel, D.Cylinder, FVector::ZeroVector, FRotator(90, 0, 0), FVector(0.055f, 0.055f, 0.01f), StPaper * 0.7f); for (int32 k = 0; k < 3; ++k) { D.Box(Reel, FVector(-0.8f, 0, 0), FVector(0.6f, 5, 0.9f), StBlack, FRotator(0, 0, 60 * k)); } }
	D.AddShape(Tape, D.Sphere, FVector(-9.6f, 18, 17.5f), FRotator::ZeroRotator, FVector(0.02f), FLinearColor(1.f, 0.05f, 0.02f) * 12.f, true, false);
	for (int32 i = 0; i < 2; ++i) { D.AddShape(Table, D.Cylinder, FVector(-22 + 4 * i, -40 + 18 * i, 79), FRotator::ZeroRotator, FVector(0.08f, 0.08f, 0.09f), i ? FLinearColor(0.1f, 0.2f, 0.32f) : FLinearColor(0.4f, 0.12f, 0.1f)); } // two cups, washed
	// the kitchen, along the wall on the right
	USceneComponent* K = D.AddGroup(G, FVector(0, 222, 0)); D.Box(K, FVector(0, 0, 44), FVector(340, 50, 88), Paint); D.Box(K, FVector(0, -2, 90), FVector(346, 56, 4), Floor * 1.3f); for (int32 i = 0; i < 5; ++i) { D.Box(K, FVector(-136 + 68 * i, -26, 44), FVector(62, 2, 76), Paint * 1.25f); D.Box(K, FVector(-136 + 68 * i, -28, 66), FVector(12, 2, 2), StTin); }
	D.Box(K, FVector(0, 22, 160), FVector(300, 4, 84), StBlack); for (const float Z0 : { 120.f, 158.f, 200.f }) { D.Box(K, FVector(0, 8, Z0), FVector(300, 32, 3), Paint); } for (int32 i = 0; i < 4; ++i) { D.Box(K, FVector(-150 + 100 * i, 8, 160), FVector(3, 32, 82), Paint); }
	for (int32 i = 0; i < 12; ++i)
	{
		USceneComponent* Food = D.AddGroup(K, FVector(-136 + 25 * (i % 6) + (i % 6 > 2 ? 28 : 0), 4, i < 6 ? 121.5f : 159.5f)); D.SeqNamed.Add(FString::Printf(TEXT("food%d"), i), Food);
		if (i % 3 == 2) { D.Box(Food, FVector(0, 0, 12), FVector(17, 9, 24), i == 5 ? FLinearColor(0.42f, 0.28f, 0.07f) : FLinearColor(0.34f, 0.1f, 0.05f)); } else { Tin(Food, FVector(0, 0, 6), i, true); Tin(Food, FVector(1, 1, 17.5f), i + 1, true); }
	}
	for (int32 i = 0; i < 3; ++i) { USceneComponent* Wing = D.AddGroup(K, FVector(-148 + 100 * i, -9, 160)); D.SeqNamed.Add(FString::Printf(TEXT("wing%d"), i), Wing); D.Box(Wing, FVector(48, 0, 0), FVector(95, 2.4f, 82), Paint * 1.25f); D.Box(Wing, FVector(88, -2.4f, -20), FVector(3, 3, 12), StTin); }
	D.AddShape(K, D.Cylinder, FVector(116, -4, 104), FRotator::ZeroRotator, FVector(0.2f, 0.2f, 0.22f), FLinearColor(0.35f, 0.36f, 0.38f)); // the kettle
	// two pairs of boots beside the door. Small ones
	for (int32 i = 0; i < 4; ++i) { const float Size = i < 2 ? 1.f : 0.72f; const FVector P0(56 + 13 * i + (i > 1 ? 6 : 0), -226, 0); const FLinearColor Gum = i < 2 ? FLinearColor(0.05f, 0.09f, 0.22f) : FLinearColor(0.42f, 0.05f, 0.05f); D.AddShape(G, D.Cylinder, P0 + FVector(0, 0, 11 * Size), FRotator::ZeroRotator, FVector(0.085f, 0.09f, 0.2f) * Size, Gum); D.AddShape(G, D.Sphere, P0 + FVector(0, 6, 4) * Size, FRotator::ZeroRotator, FVector(0.085f, 0.19f, 0.09f) * Size, Gum); }
	// the trapdoor: a warm line all round it. Somebody has a candle down there
	USceneComponent* Hatch = Part(TEXT("hatch"), Rm(-20, 40)); D.Box(Hatch, FVector(0, 0, 0.2f), FVector(98, 88, 0.6f), StBlack);
	D.Box(Hatch, FVector(0, 0, 0.5f), FVector(89, 79, 0.5f), StGlow * 0.8f, FRotator::ZeroRotator, true);
	USceneComponent* Lid = D.AddGroup(Hatch, FVector(43, 0, 2)); D.SeqNamed.Add(TEXT("trap"), Lid); for (int32 i = 0; i < 4; ++i) { D.Box(Lid, FVector(-43, -28.5f + 19 * i, 0), FVector(85, 18.2f, 3.4f), Floor * (0.7f + 0.08f * (i % 3))); } for (const float X : { -70.f, -16.f }) { D.Box(Lid, FVector(X, 0, 2.2f), FVector(7, 74, 1.6f), Floor * 0.55f); }
	for (int32 i = 0; i < 8; ++i) { const float A = 45.f * i; D.Box(Lid, FVector(-76 + 5 * FMath::Cos(FMath::DegreesToRadians(A)), 5 * FMath::Sin(FMath::DegreesToRadians(A)), 3), FVector(1.4f, 4.4f, 1.4f), StIron, FRotator(0, A, 0)); }
	D.AddPointLight(Hatch, FVector(-46, 0, 7), StGlow, 1.6f, 190.f, false);
	// the rug: over it, and thrown back
	const FLinearColor Wool(0.22f, 0.035f, 0.03f);
	USceneComponent* Flat = Part(TEXT("rugon"), Rm(-26, 40)); D.Box(Flat, FVector(0, 0, 4.6f), FVector(156, 206, 1.6f), Wool); for (const float X : { -62.f, 62.f }) { D.Box(Flat, FVector(X, 0, 5.2f), FVector(9, 200, 1.2f), StPaper * 0.6f); } D.Box(Flat, FVector(0, 0, 5.2f), FVector(52, 70, 1.2f), StPaper * 0.4f);
	USceneComponent* Off = Part(TEXT("rugoff"), Rm(74, 44)); D.AddShape(Off, D.Cylinder, FVector(0, 0, 9), FRotator(0, 4, 90), FVector(0.2f, 0.17f, 2.06f), Wool); D.Box(Off, FVector(16, 3, 2), FVector(34, 206, 2), Wool * 0.8f, FRotator(0, 4, 0)); D.Box(Off, FVector(30, 3, 3.4f), FVector(7, 204, 1), StPaper * 0.6f, FRotator(0, 4, 0));
	// the lamp over the table, and the day in the door
	D.AddShape(G, D.Cone, FVector(150, -70, 214), FRotator::ZeroRotator, FVector(0.4f, 0.4f, 0.22f), FLinearColor(0.1f, 0.15f, 0.12f)); D.AddShape(G, D.Sphere, FVector(150, -70, 203), FRotator::ZeroRotator, FVector(0.1f), MoWarm * 8.f, true, false); D.AddShape(G, D.Cylinder, FVector(150, -70, 244), FRotator::ZeroRotator, FVector(0.014f, 0.014f, 0.5f), StBlack);
	D.AddPointLight(G, FVector(140, -66, 190), MoWarm, 14.f, 800.f, true); D.AddPointLight(G, FVector(-120, 60, 220), MoWarm, 4.f, 560.f, false);
	D.AddPointLight(G, FVector(-20, -400, 220), FLinearColor(0.58f, 0.7f, 1.f), 14.f, 900.f, true);
}

/** Whoever stands in the room stands on its boards, whoever waits outside in the snow. */
void FWRStopE::Boards()
{
	for (const FString& Who : All())
	{
		FMoPlayer* P = D.BorrowPlayer(Who); if (!P) { continue; }
		bool bIn = false; for (const FMoKey& K : P->Keys) { if (K.Kind == FMoKey::Place) { bIn = K.Path[0].Y > Rm(0, -262).Y; break; } }
		P->Z = (float)O.Z + (bIn ? 24.f : 0.f);
	}
}

/** The tape goes round. */
void FWRStopE::Reels(float Stops)
{
	Each([A = TWeakObjectPtr<USceneComponent>(Part(TEXT("reel0"))), B = TWeakObjectPtr<USceneComponent>(Part(TEXT("reel1"))), Stops](float T) { const float Q = (T > Stops ? (T < Stops + 1.2f ? Stops : Stops - (T - Stops - 1.2f)) : T) * 90.f; for (const TWeakObjectPtr<USceneComponent>& R : { A, B }) { if (R.IsValid()) { R->SetRelativeRotation(FRotator(0, 0, FMath::Fmod(Q, 360.f))); } } });
}

void FWRStopE::Under(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	USceneComponent* Lid = Part(TEXT("trap")); if (!Lid) { return; }
	Show(TEXT("rugon"), 0.f, false); Show(TEXT("rugoff"), 0.f, true);
	const FVector Trap = Rm(-20, 40), Hinge = Lid->GetComponentLocation();
	const TArray<FVector> Wait = { Rm(-8, -190), Rm(-150, -120), Rm(-20, -300), Rm(20, -370), Rm(-40, -430) };
	if (ChoiceId == TEXT("feed"))
	{
		S.Length = 13.f;
		// the last one of three goes down beside the others
		const FVector Row = Trap + FVector(-62, -26, 0);
		USceneComponent* Cans[3]; for (int32 i = 0; i < 3; ++i) { Cans[i] = D.AddGroup(D.Root, Row + FVector(0, 24 * i, 0)); Tin(Cans[i], FVector(0, 0, 6), i, true); }
		// on one knee, facing us
		if (Put(You, 0.f, Row + FVector(-44, 57, 0), 0.f, TEXT("kneel_by"))) { Small(Cans[2], 2.9f, true); USceneComponent* H = D.AddGroup(D.Root, Row); Tin(H, FVector(0, 0, -8), 2, true); Show(H, 2.9f, false); Each([X = TWeakObjectPtr<USceneComponent>(H), Where = HandOf(You, true)](float) { if (X.IsValid()) { X->SetWorldLocation(Where()); } }); }
		Sound(2.9f, TEXT("click"), 0.5f);
		Onlookers(0.f, Wait, Trap, { You }); Boards();
		Still(0.f, Trap + FVector(166, 66, 88), Trap + FVector(-66, 0, 74), 76.f);
		// they have been told to count. It opens as wide as a hand
		const FVector T0 = Hinge; MoSlide(S, Lid, 6.6f, 7.8f, T0, T0, FRotator::ZeroRotator, FRotator(-9, 0, 0)); MoSlide(S, Lid, 11.2f, 12.2f, T0, T0, FRotator(-9, 0, 0), FRotator(-1.2f, 0, 0)); Sound(6.6f, TEXT("mo_scratch"), 0.3f);
		USceneComponent* Hand = D.AddGroup(D.Root, Trap); const FLinearColor Skin(0.5f, 0.33f, 0.24f);
		D.AddShape(Hand, D.Cylinder, FVector(16, 0, 0), FRotator(88, 0, 0), FVector(0.045f, 0.042f, 0.3f), FLinearColor(0.12f, 0.18f, 0.3f)); D.AddShape(Hand, D.Sphere, FVector(-2, 0, 0), FRotator::ZeroRotator, FVector(0.075f, 0.055f, 0.032f), Skin); for (int32 i = 0; i < 4; ++i) { D.AddShape(Hand, D.Sphere, FVector(-8, -2.7f + 1.8f * i, -0.5f), FRotator(-14, 5 * i - 8, 0), FVector(0.062f, 0.015f, 0.015f), Skin); } D.AddShape(Hand, D.Sphere, FVector(-4, 3.6f, 0), FRotator(0, -34, 0), FVector(0.05f, 0.017f, 0.017f), Skin);
		const FVector In0 = Trap + FVector(-22, -26, -6), Out0 = Row + FVector(12, 0, 7);
		Small(Hand, 7.6f, true); Along(Hand, { 7.8f, 9.1f, 9.7f, 11.f }, { In0, Out0, Out0, In0 }); Small(Hand, 11.2f, false);
		MoSlide(S, Cans[0], 9.7f, 11.f, Row, Trap + FVector(-34, -26, -12), FRotator::ZeroRotator, FRotator(12, 0, 0)); Small(Cans[0], 11.1f, false);
		Put(You, 4.3f, Trap + FVector(-120, 118, 0), -40.f, TEXT("kneel_warm"));
		Keep(4.3f, Trap + FVector(-168, -92, 34), Trap + FVector(-50, 0, 12), 44.f);
		return;
	}
	if (ChoiceId == TEXT("ask"))
	{
		S.Length = 13.f;
		// down on the boards, with an ear to them
		Put(You, 0.f, Trap + FVector(-134, 0, 0), 0.f, TEXT("flat")); if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().Rate = 0.25f; }
		TArray<FVector> Stood = Wait; Stood[0] = Rm(20, -150); Onlookers(0.f, Stood, Trap, { You }); Boards();
		Still(0.f, Trap + FVector(116, 136, 116), Trap + FVector(-54, -12, 24), 58.f);
		// a jug by the rug, and nobody in the room. The light under the lid is still on
		USceneComponent* Jug = D.AddGroup(D.Root, Trap + FVector(-30, -66, 0)); D.AddShape(Jug, D.Cylinder, FVector(0, 0, 15), FRotator::ZeroRotator, FVector(0.18f, 0.18f, 0.3f), FLinearColor(0.2f, 0.32f, 0.42f)); D.AddShape(Jug, D.Sphere, FVector(0, 0, 30), FRotator::ZeroRotator, FVector(0.17f, 0.17f, 0.1f), FLinearColor(0.2f, 0.32f, 0.42f)); D.AddShape(Jug, D.Cylinder, FVector(0, 0, 36), FRotator::ZeroRotator, FVector(0.06f, 0.06f, 0.05f), FLinearColor(0.05f, 0.12f, 0.3f));
		Later(Jug, 5.8f);
		TArray<FString> Who = All();
		for (int32 i = 0; i < Who.Num(); ++i) { const FVector P0 = Rm(-26 + 24 * (i % 2), -296 - 56 * i); if (FMoPlayer* P = Put(Who[i], 5.8f, P0, -90.f)) { MoGo(*P, 5.9f + 0.1f * i, { MoFlat(P0 + FVector(-60, -500, 0)) }, 66.f); } High(Who[i], 0., 5.8f); }
		if (USceneComponent* Boot = D.AddGroup(D.Root, FVector::ZeroVector)) { (void)Boot; }
		Keep(5.8f, Rm(150, 170, 104), Rm(-30, -30, 60), 72.f);
		return;
	}
	if (ChoiceId == TEXT("neighbor"))
	{
		S.Length = 13.f;
		// at the open door: there is a light, a long way off, and then there are two
		USceneComponent* Far = D.AddGroup(D.Root, Rm(40, -1180)); D.Box(Far, FVector(0, 0, 120), FVector(300, 240, 210), StPlank * 0.7f); D.Box(Far, FVector(0, 0, 240), FVector(330, 270, 30), StSnow); Pane0(Far, FVector(-60, 122, 120), FVector(56, 4, 56), MoWarm * 3.f); D.AddPointLight(Far, FVector(-60, 190, 130), MoWarm, 10.f, 700.f, false);
		FMoPlayer* She = Guest(TEXT("lanternwoman"), true, Rm(20, -1000), 90.f);
		USceneComponent* Lamp = D.AddGroup(D.Root, Rm(20, -1000, 80)); D.AddShape(Lamp, D.Cylinder, FVector(-5, 0, -5), FRotator::ZeroRotator, FVector(0.012f, 0.012f, 0.1f), StIron); D.AddShape(Lamp, D.Cylinder, FVector(5, 0, -5), FRotator::ZeroRotator, FVector(0.012f, 0.012f, 0.1f), StIron); D.Box(Lamp, FVector::ZeroVector, FVector(12, 2, 1.4f), StIron);
		{ FMoProp Held; Held.Kind = FMoProp::Jar; Held.G = Lamp; She->Props.Add(Held); } // in her hand, behind the text too
		D.Box(Lamp, FVector(0, 0, -20), FVector(11, 11, 17), MoWarm * 7.f, FRotator::ZeroRotator, true); D.Box(Lamp, FVector(0, 0, -30), FVector(14, 14, 3), StIron); D.Box(Lamp, FVector(0, 0, -10), FVector(14, 14, 3), StIron); D.AddPointLight(Lamp, FVector(0, 16, -14), MoWarm, 20.f, 1100.f, true);
		// what she has on: a nightgown down to the boots
		{ USceneComponent* Gown = D.AddGroup(She->Fig.Get(), FVector(0, 0, 0)); D.AddShape(Gown, D.Cone, FVector(0, 0, 74), FRotator::ZeroRotator, FVector(0.5f, 0.54f, 1.02f), FLinearColor(0.5f, 0.48f, 0.45f)); }
		She->Keys.Reset(); MoPlace(*She, 0.f, MoFlat(Rm(30, -1010)), 90.f); MoGo(*She, 0.4f, { MoFlat(Rm(-20, -620)) }, 150.f, true);
		if (FMoPlayer* P = Reach(L, 0.f, Rm(30, -240), -90.f, TEXT("hand_on"), 50., -14.)) { P->Keys.Last().bMirror = true; }
		if (L != You) { Put(You, 0.f, Rm(-116, -134), -62.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoStop(*P, 0.f); MoFace(*P, 2.4f, -40.f, 0.9f); } }
		Onlookers(0.f, { Rm(-170, -40), Rm(90, -130), Rm(-200, 60), Rm(160, 20) }, Rm(-14, -300), { L, You }); Boards();
		Still(0.f, Rm(-58, 150, 150), Rm(-16, -240, 118), 62.f);
		// she is running, and she has no coat on
		MoPlace(*She, 5.6f, MoFlat(Rm(640, -1660)), 121.f); MoGo(*She, 5.6f, { MoFlat(Rm(-20, -560)) }, 92.f, true); // and she still is behind the text
		const TArray<FVector> Out0 = { Rm(112, -540), Rm(196, -470), Rm(150, -400), Rm(240, -560), Rm(250, -380), Rm(100, -330) };
		Onlookers(5.6f, Out0, Rm(40, -900)); for (const FString& Who : All()) { High(Who, 0., 5.6f); }
		Keep(5.6f, Rm(-176, -236 - 26, 146), Rm(30, -760, 112), 56.f);
		return;
	}
	// very quietly. One after the other, and no lid may click
	S.Length = 13.f;
	const auto Opens = [&](int32 i, float T, float Till) { if (USceneComponent* Wing = Part(*FString::Printf(TEXT("wing%d"), i))) { const FVector A = Wing->GetComponentLocation(); MoSlide(S, Wing, T, Till, A, A, FRotator::ZeroRotator, FRotator(0, -104, 0)); } };
	Opens(0, 0.f, 0.02f); Opens(1, 6.2f, 6.22f); Opens(2, 6.2f, 6.22f);
	const FVector Shelf = Rm(-90, 224);
	Reach(L, 0.f, Shelf + FVector(8, -6, 0), 90.f, TEXT("pull_down"), 34., 8., 0.62f);
	for (int32 i = 0; i < 12; ++i) { Show(*FString::Printf(TEXT("food%d"), i), i % 6 < 3 ? (i < 2 ? 1.5f + 3.6f * i : i == 5 ? 100.f : 6.2f) : 6.2f, false); }
	const FString H = Other();
	if (H != L) { if (FMoPlayer* P = Put(H, 0.f, Rm(-160, 118), 62.f, TEXT("coats"))) { D.HoldProp(P, FMoProp::Crate); } }
	Onlookers(0.f, { Rm(-8, -170), Rm(-150, -120), Rm(-20, -300), Rm(20, -370) }, Shelf, { L, H }); Boards();
	Still(0.f, Rm(70, 60, 158), Rm(-104, 186, 140), 58.f);
	// it comes to its end, and turns over by itself
	Reels(8.4f); Sound(8.4f, TEXT("click"), 1.f); if (USceneComponent* Key = Part(TEXT("key"))) { const FVector A = Key->GetComponentLocation(); MoSlide(S, Key, 8.36f, 8.42f, A, A - FVector(0, 0, 1.6), Key->GetComponentRotation(), Key->GetComponentRotation()); }
	TArray<FString> Who = All();
	const FVector Creep[6] = { Rm(22, -76), Rm(16, -180), Rm(-62, -130), Rm(-10, -300), Rm(-20, -370), Rm(-30, -440) };
	for (int32 i = 0; i < Who.Num() && i < 6; ++i) { FMoPlayer* P = Put(Who[i], 6.2f, Creep[i] + FVector(-40, 0, 0), -90.f, i == 0 ? TEXT("coats") : nullptr); if (!P) { continue; } if (i == 0) { USceneComponent* Load = D.AddGroup(P->Fig.Get(), FVector(36, 0, 106)); D.Box(Load, FVector(8, 0, 2), FVector(32, 38, 22), StPlank * 1.4f); for (int32 k = 0; k < 6; ++k) { Tin(Load, FVector(2 + 13 * (k / 3), -11 + 11 * (k % 3), 17), k, true); } Small(Load, 6.2f, true); MoFace(*P, 8.8f, -4.f, 0.7f); } else { MoStop(*P, 6.2f); MoFace(*P, 8.7f + 0.12f * i, MoYaw(MoFlat(Creep[i]), MoFlat(Rm(158, -82))), 0.6f); } }
	Keep(6.2f, Rm(66, 176, 138), Rm(48, -120, 106), 76.f);
}

// ------------------------------------------------------------------ forty yards out: the lake lies where there are no trees, away from the house

USceneComponent* FWRStopE::Cargo(USceneComponent* On, const FVector& Where, float Yaw, bool bHalf)
{
	USceneComponent* G = D.AddGroup(On, Where, FRotator(0, Yaw, 0));
	for (const float Y : { -24.f, 24.f }) { D.Box(G, FVector(0, Y, 5), FVector(176, 5, 4), StPlank * 2.f); D.Box(G, FVector(92, Y, 11), FVector(22, 5, 4), StPlank * 2.f, FRotator(38, 0, 0)); for (const float X : { -60.f, 0.f, 60.f }) { D.Box(G, FVector(X, Y, 13), FVector(5, 5, 14), StPlank * 2.f); } }
	D.Box(G, FVector(0, 0, 21), FVector(170, 58, 4), StPlank * 2.4f);
	D.Box(G, FVector(-52, 0, 40), FVector(50, 46, 34), FLinearColor(0.15f, 0.09f, 0.045f)); D.Box(G, FVector(-52, 0, 58), FVector(54, 50, 3), FLinearColor(0.12f, 0.07f, 0.035f));
	const FLinearColor Red(0.32f, 0.022f, 0.012f); D.Box(G, FVector(0, -12, 40), FVector(34, 16, 34), Red); D.Box(G, FVector(0, -12, 61), FVector(22, 2.4f, 2.4f), Red); D.Box(G, FVector(0, -12, 58), FVector(2.4f, 2.4f, 5), Red);
	if (!bHalf) { D.Box(G, FVector(2, 12, 40), FVector(34, 16, 34), Red); D.Box(G, FVector(2, 12, 61), FVector(22, 2.4f, 2.4f), Red); D.AddShape(G, D.Sphere, FVector(52, 0, 42), FRotator(0, 20, 0), FVector(0.6f, 0.5f, 0.44f), FLinearColor(0.05f, 0.075f, 0.05f)); Sack0(G, FVector(-50, 2, 58), 1); }
	for (const float X : { -40.f, 26.f }) { Rope(G, FVector(X, -29, 22), FVector(X + 8, 0, 66), 0., 0.016f); Rope(G, FVector(X, 29, 22), FVector(X + 8, 0, 66), 0., 0.016f); }
	return G;
}

void FWRStopE::LakeSet()
{
	const float Yaw = LakeYaw;
	const FLinearColor Ice(0.44f, 0.5f, 0.58f), Wet(0.05f, 0.075f, 0.1f);
	USceneComponent* G = Part(TEXT("lake"), Ic(3150, 0), Yaw);
	D.AddShape(G, D.Cylinder, FVector(0, 0, 0.6f), FRotator::ZeroRotator, FVector(35.f, 9.6f, 0.02f), Ice);
	for (int32 i = 0; i < 16; ++i) { D.AddShape(G, D.Sphere, FVector(-1500 + 197 * i, (i * 137) % 640 - 320, 1.4f), FRotator(0, 23 * i, 0), FVector(2.4f + 0.5f * (i % 3), 1.1f + 0.3f * (i % 4), 0.02f), i % 3 ? StSnow : Ice * 0.62f, false, false); } // blown snow, and bare places
	for (int32 i = 0; i < 9; ++i) { D.Box(G, FVector(-1300 + 290 * i, (i * 211) % 560 - 280, 1.7f), FVector(230 + 40 * (i % 3), 2, 0.5f), Wet * 2.f, FRotator(0, 37 * i, 0)); } // cracks that have been there longer
	for (int32 i = 0; i < 44; ++i) { const double A = i * 2. * PI / 44; D.AddShape(G, D.Sphere, FVector(1770 * FMath::Cos(A), 494 * FMath::Sin(A), 0), FRotator(0, 31 * i, 0), FVector(2.6f, 1.2f + 0.2f * (i % 3), 0.34f + 0.07f * ((i * 3) % 4)), StSnow); }
	for (int32 i = 0; i < 26; ++i) { D.Box(D.Root, Ic(1424 + 13 * ((i * 7) % 9), (i % 2 ? 250 : -330) + 9 * i - 90, 42 + 3 * (i % 5)), FVector(1.6f, 1.6f, 84 + 6 * (i % 5)), FLinearColor(0.2f, 0.15f, 0.07f), FRotator(4 * (i % 5) - 8, 0, 3 * (i % 4) - 5)); } // reeds
	// the machine. Its nose is a hand lower than its tail, and it is wet round it
	D.AddShape(D.Root, D.Sphere, Ic(4080, 4, 1.6), FRotator(0, Yaw, 0), FVector(4.6f, 2.5f, 0.02f), Wet, false, false);
	USceneComponent* B = Part(TEXT("mobile"), Ic(4100, 0, -3), Yaw); B->SetRelativeRotation(FRotator(-6, Yaw, 3));
	const FLinearColor Paint(0.02f, 0.045f, 0.085f);
	D.Box(B, FVector(-10, 0, 22), FVector(190, 40, 24), StIron * 0.5f); D.Box(B, FVector(-46, 0, 52), FVector(104, 32, 26), StBlack); D.AddShape(B, D.Sphere, FVector(48, 0, 46), FRotator(-10, 0, 0), FVector(1.1f, 0.68f, 0.5f), Paint); D.Box(B, FVector(36, 0, 82), FVector(3, 46, 32), FLinearColor(0.03f, 0.035f, 0.04f), FRotator(34, 0, 0));
	D.Box(B, FVector(12, 0, 84), FVector(4, 66, 4), StIron); D.AddShape(B, D.Sphere, FVector(-52, 0, 67), FRotator::ZeroRotator, FVector(1.f, 0.34f, 0.12f), StSnow); D.AddShape(B, D.Sphere, FVector(60, 0, 68), FRotator(-10, 0, 0), FVector(0.6f, 0.5f, 0.12f), StSnow);
	for (const float Y : { -40.f, 40.f }) { D.Box(B, FVector(84, Y, 6), FVector(104, 12, 3), Paint * 2.f); D.Box(B, FVector(138, Y, 12), FVector(18, 12, 3), Paint * 2.f, FRotator(36, 0, 0)); D.Box(B, FVector(74, Y * 0.7f, 20), FVector(8, 24, 5), StIron, FRotator(0, 0, Y > 0 ? -34 : 34)); }
	D.SeqNamed.Add(TEXT("cargo"), Cargo(D.Root, Ic(3880, 0, 1), Yaw, false));
	Rope(Part(TEXT("hitch"), FVector::ZeroVector), Ic(3984, 0, 18), Ic(4002, 0, 22), 0., 0.05f, StIron);
	D.AddPointLight(D.Root, Ic(1500, -260, 320), FLinearColor(0.58f, 0.7f, 1.f), 26.f, 1500.f, true);
	D.AddPointLight(D.Root, Ic(3760, -300, 330), FLinearColor(0.62f, 0.74f, 1.f), 10.f, 1400.f, true);
}

/** A hole, black, with pieces of ice lying in it. */
USceneComponent* FWRStopE::Hole(double Out0, double Aside0, float Size)
{
	USceneComponent* G = D.AddGroup(D.Root, Ic(Out0, Aside0), FRotator(0, LakeYaw, 0));
	D.AddShape(G, D.Sphere, FVector(0, 0, 2.6f), FRotator::ZeroRotator, FVector(1.9f, 1.6f, 0.012f) * Size, StBlack, false, false); D.AddShape(G, D.Sphere, FVector(-50, 34, 2.5f) * Size, FRotator(0, 40, 0), FVector(1.3f, 0.9f, 0.012f) * Size, StBlack, false, false);
	for (int32 i = 0; i < 7; ++i) { const float A = 52.f * i + 20; D.Box(G, FRotator(0, A, 0).RotateVector(FVector(88 * Size, 0, 0)) + FVector(0, 0, 4), FVector(44 + 9 * (i % 3), 34 + 11 * (i % 2), 6) * Size, FLinearColor(0.5f, 0.58f, 0.68f), FRotator(i % 2 ? 9 : -12, A + 20 * (i % 3), i % 3 ? 8 : -7)); }
	for (int32 i = 0; i < 5; ++i) { const float A = 74.f * i; D.Box(G, FRotator(0, A, 0).RotateVector(FVector(190 * Size, 0, 0)) + FVector(0, 0, 2.2f), FVector(210 * Size, 2.4f, 0.6f), FLinearColor(0.03f, 0.05f, 0.07f), FRotator(0, A + 9, 0)); }
	return G;
}

void FWRStopE::Lake(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	const float Out0 = LakeYaw, Home = LakeYaw + 180.f;
	USceneComponent* Load = Part(TEXT("cargo")); USceneComponent* Mobile = Part(TEXT("mobile")); if (!Load || !Mobile) { return; }
	for (const FString& Who : All()) { High(Who, 0.); }
	const TArray<FVector> Shore = { Ic(1330, 90), Ic(1290, -60), Ic(1300, 200), Ic(1250, 20), Ic(1340, -170), Ic(1240, 280) };
	if (ChoiceId == TEXT("cross") && !Text.Contains(TEXT("opens")))
	{
		S.Length = 13.f;
		// out: every step is a print, and there is only the one line
		D.AddTracks({ Ic(1400, 0), Ic(3180, 0) });
		if (FMoPlayer* P = Put(L, 0.f, Ic(3180, 0), Out0)) { MoGo(*P, 0.1f, { MoFlat(Ic(3540, 0)) }, 62.f); }
		for (int32 i = 0; i < 6; ++i) { Prints(0.9f + 0.8f * i, { Ic(3180 + 62 * i, 0), Ic(3241 + 62 * i, 0) }); }
		Sound(1.6f, TEXT("shot"), 0.28f); Sound(4.4f, TEXT("shot"), 0.22f);
		Onlookers(0.f, Shore, Ic(3000, 0), { L });
		Still(0.f, Ic(3830, -230, 124), Ic(3400, 14, 92), 50.f);
		// and back in it, with the sled
		Show(Load, 5.8f, false); Show(TEXT("hitch"), 5.8f, false);
		Prints(5.8f, { Ic(3550, 0), Ic(3800, 0) });
		if (FMoPlayer* P = Put(L, 5.8f, Ic(2270, 0), Home)) { MoGo(*P, 5.8f, { MoFlat(Ic(1690, 0)) }, 64.f); USceneComponent* Tow = Cargo(P->Fig.Get(), FVector(-236, 0, 1), 0.f, false); Rope(Tow, FVector(98, -20, 16), FVector(226, -12, 112), 0., 0.026f); Rope(Tow, FVector(98, 20, 16), FVector(226, 12, 112), 0., 0.026f); Small(Tow, 5.8f, true); }
		Onlookers(5.8f, { Ic(1500, 176), Ic(1450, 262), Ic(1380, 172), Ic(1560, 280), Ic(1400, 330) }, Ic(1900, 0), { L });
		Keep(5.8f, Ic(1290, -130, 128), Ic(2000, 62, 92), 46.f);
		return;
	}
	if (ChoiceId == TEXT("cross"))
	{
		S.Length = 13.f;
		const float Goes = 3.1f; const double At0 = 2872.;
		D.AddTracks({ Ic(1400, 0), Ic(2640, 0) });
		if (FMoPlayer* P = Put(L, 0.f, Ic(2640, 0), Out0)) { MoGo(*P, 0.1f, { MoFlat(Ic(At0, 0)) }, 80.f); MoAct(M, *P, Goes, TEXT("loft_fall"), true, 0.1f); MoAct(M, *P, Goes + 0.55f, TEXT("sled_cling"), true, 0.4f); }
		Each([Dir = &D, Who = L, Goes, Floor = (float)O.Z](float T) { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr) { const float A = FMath::Max(0.f, T - Goes); Q->Z = T < 6.2f ? Floor - FMath::Min(118.f, 420.f * A * A) : Floor; } });
		USceneComponent* Open0 = Hole(At0 + 12, 0, 0.8f); Small(Open0, Goes, true);
		Sound(1.7f, TEXT("shot"), 0.35f); Sound(Goes - 0.1f, TEXT("crash"), 0.8f);
		Onlookers(0.f, Shore, Ic(2800, 0), { L });
		Still(0.f, Ic(2690, -440, 130), Ic(2820, 10, 92), 56.f);
		// out again, on the belly, by both hands. It has let go of them, and it runs off them
		const FLinearColor Wet(0.03f, 0.045f, 0.06f);
		USceneComponent* Trail = D.AddGroup(D.Root, Ic(2745, 0, 2.2), FRotator(0, Out0, 0)); D.AddShape(Trail, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(2.3f, 0.86f, 0.012f), Wet, false, false); D.AddShape(Trail, D.Sphere, FVector(-90, 6, 0.2f), FRotator::ZeroRotator, FVector(1.3f, 1.1f, 0.012f), Wet, false, false); Later(Trail, 6.2f); // the legs are still in it
		Put(L, 6.2f, Ic(2832, 0), Home, TEXT("sled_out"));
		if (L != You) { Put(You, 6.2f, Ic(2590, 0), Out0, TEXT("sled_grip")); }
		Onlookers(6.2f, { Ic(2330, 90), Ic(2280, -40), Ic(2230, 150), Ic(2190, 30) }, Ic(2700, 0), { L, You });
		if (Party.Num() > 1) { USceneComponent* Line = Rope(D.Root, Ic(2550, 0, 14), Ic(2360, 72, 92), 6., 0.028f); Later(Line, 6.2f); }
		Keep(6.2f, Ic(2650, -290, 128), Ic(2700, 10, 32), 62.f);
		return;
	}
	if (ChoiceId == TEXT("crawl"))
	{
		S.Length = 13.f;
		// a hand's breadth at a time
		FMoPlayer* P = D.BorrowPlayer(L); if (!P) { return; }
		P->Keys.Reset(); MoAct(M, *P, 0.f, TEXT("sled_crawl"), true, 0.f); P->Yaw = Out0;
		Each([Dir = &D, Who = L, A = Ic(3230, 0), B = Ic(3230 + 21 * 6.0, 0)](float T) { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr) { if (T < 6.f) { Q->At = MoFlat(A + (B - A) * (T / 6.f)); } } });
		USceneComponent* Line = Rope(P->Fig.Get(), FVector(-46, 0, 8), FVector(-1860, 40, 3), 0., 0.03f, FLinearColor(0.42f, 0.32f, 0.16f)); Show(Line, 6.f, false);
		Sound(2.4f, TEXT("shot"), 0.24f);
		Onlookers(0.f, Shore, Ic(3000, 0), { L });
		Still(0.f, Ic(3560, -176, 58), Ic(3350, 6, 24), 50.f);
		// a hand on the runner. The rope goes all the way back to the others
		MoPlace(*P, 6.f, MoFlat(Ic(3712, -58)), Out0); MoAct(M, *P, 6.f, TEXT("sled_crawl"), true, 0.f, 0.22f);
		USceneComponent* Back0 = Rope(D.Root, Ic(3664, -58, 8), Ic(1420, 70, 6), 0., 0.03f, FLinearColor(0.42f, 0.32f, 0.16f)); Later(Back0, 6.f);
		if (Party.Num()) { if (FMoPlayer* Q = Put(You, 6.f, Ic(1390, 70), Out0, TEXT("sled_haul"))) { Q->Keys.Last().Rate = 0.4f; } }
		Onlookers(6.f, { Ic(1350, -40), Ic(1330, 170), Ic(1300, 20), Ic(1360, -130) }, Ic(3000, 0), { L, You });
		Keep(6.f, Ic(3990, -250, 112), Ic(3770, -40, 34), 56.f);
		return;
	}
	if (ChoiceId == TEXT("hook"))
	{
		S.Length = 14.5f;
		// the third try
		const FVector Toe = Ic(1400, 20); const FLinearColor Hemp(0.42f, 0.32f, 0.16f);
		FMoPlayer* P = Put(L, 0.f, Toe, Out0, TEXT("sled_throw"));
		USceneComponent* Claw = D.AddGroup(D.Root, Toe); for (int32 i = 0; i < 3; ++i) { D.Box(Claw, FRotator(0, 120 * i, 0).RotateVector(FVector(5, 0, 3)), FVector(11, 2, 2), StIron, FRotator(38, 120 * i, 0)); } D.AddShape(Claw, D.Cylinder, FVector(0, 0, 8), FRotator::ZeroRotator, FVector(0.03f, 0.03f, 0.18f), StIron);
		Each([Dir = &D, Who = L, X = TWeakObjectPtr<USceneComponent>(Claw), A = Ic(1446, 38, 160), B = Ic(3860, 10, 40)](float T) { const FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr; if (!Q || !X.IsValid()) { return; } const double K = FMath::Clamp((T - 1.3f) / 1.7f, 0.f, 1.f); X->SetWorldLocation(T < 1.3f ? MoHand(*Q, false, false) - FVector(0, 0, 10) : A + (B - A) * K + FVector(0, 0, 4. * 330. * K * (1. - K))); });
		(void)P;
		for (int32 i = 0; i < 5; ++i) { D.AddShape(D.Root, D.Sphere, Toe + FVector(-16 + 7 * i, 34 + 5 * (i % 2), 5 + i), FRotator(0, 40 * i, 0), FVector(0.5f, 0.44f, 0.03f), Hemp, false, false); } // the coil
		Onlookers(0.f, { Ic(1470, -190), Ic(1330, -230), Ic(1240, -120), Ic(1540, -300), Ic(1400, -340) }, Ic(3800, 0), { L });
		Cord(0.f, 3.2f, HandOf(L), On(Claw, FVector(0, 0, 17)));
		Still(0.f, Ic(1170, 230, 130), Ic(1560, -30, 176), 62.f);
		// it comes loose. What it was tied to does not
		const FVector L0 = Load->GetComponentLocation(), M0 = Mobile->GetComponentLocation(); const FRotator R0 = Load->GetComponentRotation(), RM = Mobile->GetComponentRotation();
		Show(TEXT("hitch"), 3.4f, false); Show(Claw, 4.f, false);
		MoSlide(S, Load, 4.0f, 9.2f, L0, Ic(3290, 6, 1), R0, R0);
		USceneComponent* Taut = Rope(D.Root, Ic(3790, 0, 22), Ic(1500, 10, 90), 0., 0.026f, Hemp); Later(Taut, 3.2f); Show(Taut, 4.0f, false); USceneComponent* Pull = Rope(Load, FVector(-98, 0, 16), FVector(-1900, 0, 60), 0., 0.026f, Hemp); Small(Pull, 4.0f, true); Show(Pull, 9.2f, false);
		USceneComponent* Open0 = Hole(4110, 0, 1.25f); Small(Open0, 5.6f, true); Sound(5.5f, TEXT("crash"), 0.7f);
		MoSlide(S, Mobile, 5.6f, 6.6f, M0, M0 + FVector(0, 0, -34), RM, FRotator(-30, RM.Yaw, 8)); MoSlide(S, Mobile, 6.6f, 9.1f, M0 + FVector(0, 0, -34), M0 + FVector(0, 0, -260), FRotator(-30, RM.Yaw, 8), FRotator(-64, RM.Yaw, 14));
		Still(3.2f, Ic(3420, -330, 150), Ic(3960, 40, 28), 50.f);
		// everybody pulls
		MoSlide(S, Load, 9.2f, 9.22f, Ic(1830, 6, 1), Ic(1830, 6, 1), FRotator(0, Out0, 0), FRotator(0, Out0, 0)); MoSlide(S, Load, 9.22f, 13.6f, Ic(1830, 6, 1), Ic(1650, 6, 1), FRotator(0, Out0, 0), FRotator(0, Out0, 0));
		Cord(9.2f, 1000.f, On(Load, FVector(-98, 0, 16)), HandOf(L)); if (L != You) { Cord(9.2f, 1000.f, HandOf(L), HandOf(You)); }
				if (FMoPlayer* Q = Put(L, 9.2f, Ic(1392, 6), Out0, TEXT("sled_haul"))) { Q->Keys.Last().Rate = 0.8f; MoAct(M, *Q, 13.9f, TEXT("sled_haul"), true, 0.5f, 0.01f); } // behind the text they only hold it: the line does not move there
		if (L != You) { if (FMoPlayer* Q = Put(You, 9.2f, Ic(1312, 22), Out0 + 3.f, TEXT("sled_haul"))) { Q->Keys.Last().Rate = 0.72f; MoAct(M, *Q, 13.85f, TEXT("sled_haul"), true, 0.5f, 0.01f); } }
		Onlookers(9.2f, { Ic(1480, 210), Ic(1400, 290), Ic(1340, 190), Ic(1530, 300) }, Ic(1700, 0), { L, You });
		Keep(9.2f, Ic(1720, -250, 134), Ic(1520, 40, 88), 66.f);
		return;
	}
	// two went out to it
	S.Length = 12.5f;
	D.AddTracks({ Ic(1400, -34), Ic(3800, -60) }); D.AddTracks({ Ic(1420, 44), Ic(3820, 40) });
	Put(L, 0.f, Ic(1440, 118), Out0 + 4.f, TEXT("look_down"));
	Onlookers(0.f, { Ic(1330, 150), Ic(1360, 230), Ic(1290, 110), Ic(1310, 290), Ic(1260, 190) }, Ic(2000, 20), { L });
	Still(0.f, Ic(1960, -140, 176), Ic(1500, 80, 88), 56.f);
	TArray<FString> Who = All();
	for (int32 i = 0; i < Who.Num(); ++i) { const FVector P0 = Ic(1120 - 40 * i, 130 + 60 * (i % 3)); if (FMoPlayer* P = Put(Who[i], 5.4f, P0, Home)) { MoGo(*P, 5.4f, { MoFlat(P0 + (Ic(0, 0) - Ic(700, 0))) }, 80.f); } }
	Sound(8.6f, TEXT("shot"), 0.3f);
	{ const FVector M0 = Mobile->GetComponentLocation(); const FRotator RM = Mobile->GetComponentRotation(); MoSlide(S, Mobile, 8.6f, 9.4f, M0, M0 - FVector(0, 0, 9), RM, FRotator(RM.Pitch - 6, RM.Yaw, RM.Roll)); }
	Keep(5.4f, Ic(1280, 6, 168), Ic(3300, 0, 34), 34.f);
}

// ------------------------------------------------------------------ somebody has been stacking: the porch, the windows, the door

USceneComponent* FWRStopE::Log(USceneComponent* On, const FVector& Where, int32 i, bool bAlongY)
{
	static const FLinearColor Cut[4] = { FLinearColor(0.3f, 0.2f, 0.11f), FLinearColor(0.23f, 0.145f, 0.075f), FLinearColor(0.34f, 0.24f, 0.14f), FLinearColor(0.17f, 0.1f, 0.055f) };
	return D.AddShape(On, D.Cylinder, Where, bAlongY ? FRotator(0, 0, 90) : FRotator(90, 0, 0), FVector(0.185f + 0.012f * (i % 3), 0.185f + 0.01f * ((i + 1) % 3), 0.5f), Cut[(i * 7 + i / 5) % 4]);
}

void FWRStopE::WoodSet()
{
	USceneComponent* G = Part(TEXT("cabin"), Here(0, 0));
	const FLinearColor Wall(0.085f, 0.055f, 0.034f);
	// x: 0 is the face of the stack, 58 the front wall, 400 the back. y: 190 to either side
	D.Box(G, FVector(28, 0, 11), FVector(76, 400, 22), StPlank * 1.3f); D.Box(G, FVector(-28, 110, 10), FVector(42, 150, 20), StPlank * 1.7f); D.Box(G, FVector(230, 0, 8), FVector(340, 380, 26), StPlank * 1.2f);
	D.Box(G, FVector(62, -124, 126), FVector(10, 134, 210), Wall); D.Box(G, FVector(62, 112, 126), FVector(10, 158, 210), Wall); D.Box(G, FVector(62, -12, 222), FVector(10, 92, 24), Wall); D.Box(G, FVector(400, 0, 126), FVector(10, 390, 210), Wall);
	for (const float Y : { -190.f, 190.f }) { D.Box(G, FVector(231, Y, 126), FVector(346, 10, 210), Wall); }
	D.Box(G, FVector(231, 0, 234), FVector(346, 390, 6), Wall * 0.6f);
	for (const float Y : { -1.f, 1.f }) { D.Box(G, FVector(200, Y * 108, 298), FVector(470, 256, 8), StPlank * 0.8f, FRotator(0, 0, Y * -30.f)); D.Box(G, FVector(200, Y * 109, 311), FVector(480, 258, 18), StSnow, FRotator(0, 0, Y * -30.f)); D.Box(G, FVector(-14, Y * 190, 126), FVector(10, 10, 230), StPlank * 1.5f); }
	for (int32 i = 0; i < 5; ++i) { D.Box(G, FVector(8, 0, 249 + 20 * i), FVector(5, 380 - 72 * i, 20), Wall * 1.3f); } D.Box(G, FVector(-10, 0, 240), FVector(16, 400, 10), StPlank * 1.5f);
	// split, stacked, squared off. What is in front of the door can go
	D.Box(G, FVector(46, -118, 126), FVector(20, 136, 206), StBlack); D.Box(G, FVector(46, 108, 126), FVector(20, 152, 206), StBlack);
	for (int32 r = 0; r < 11; ++r)
	{
		USceneComponent* Row = D.AddGroup(G, FVector::ZeroVector); D.SeqNamed.Add(FString::Printf(TEXT("gap%d"), r), Row);
		for (int32 c = 0; c < 19; ++c) { const float Y = -180.f + 20.f * c + (r % 2 ? 6 : 0); const bool bDoor = Y > -60 && Y < 36; if (Y > 184) { continue; } Log(bDoor ? Row : G, FVector(26 + (c * 5 + r * 3) % 4 - 1, Y, 32 + 19.2f * r), c * 3 + r * 5, false); }
	}
	// over the window in the side: a strip of glass is left of it
	D.Box(G, FVector(214, -197, 160), FVector(112, 6, 92), StPlank * 2.2f); D.Box(G, FVector(214, -199, 160), FVector(98, 6, 78), FLinearColor(0.012f, 0.016f, 0.022f));
	D.Box(G, FVector(214, -208, 88), FVector(240, 16, 160), StBlack);
	for (int32 r = 0; r < 8; ++r) { for (int32 c = 0; c < 13; ++c) { if (r == 7 && c > 9) { continue; } Log(G, FVector(92 + 20 * c + (r % 2 ? 7 : 0), -222, 10 + 19.2f * r), c + r * 4, true); } } D.AddShape(G, D.Sphere, FVector(200, -222, 158), FRotator::ZeroRotator, FVector(2.2f, 0.5f, 0.12f), StSnow);
	// the block, the axe in it, and what is still to be split
	USceneComponent* Block = Part(TEXT("block"), Here(80, -262)); D.AddShape(Block, D.Cylinder, FVector(0, 0, 25), FRotator::ZeroRotator, FVector(0.52f, 0.52f, 0.5f), FLinearColor(0.15f, 0.095f, 0.05f)); D.AddShape(Block, D.Cylinder, FVector(0, 0, 50.4f), FRotator::ZeroRotator, FVector(0.47f, 0.47f, 0.01f), FLinearColor(0.33f, 0.23f, 0.13f));
	for (int32 i = 0; i < 9; ++i) { D.Box(D.Root, Here(104 - 34 * (i % 4), -306 + 23 * ((i * 5) % 7), 4 + (i % 3)), FVector(8, 6, 2.6f), FLinearColor(0.42f, 0.31f, 0.18f), FRotator(12 * (i % 3), 47 * i, 0)); }
	USceneComponent* Axe0 = Axe(D.Root); D.SeqNamed.Add(TEXT("axe"), Axe0); Axe0->SetWorldLocationAndRotation(AxeAt(), FRotator(-35, 0, 0));
	D.AddShape(G, D.Cylinder, FVector(138, -140, 322), FRotator::ZeroRotator, FVector(0.18f, 0.18f, 0.9f), StIron); // no smoke
	for (int32 i = 0; i < 2; ++i) { D.SeqNamed.Add(i ? TEXT("jar1") : TEXT("jar0"), Jar(G, FVector(-28, 84 + 22 * i, 20), i)); }
	Light(10.);
	D.AddPointLight(D.Root, Here(250, 120, 250), FLinearColor(0.58f, 0.7f, 1.f), 5.f, 900.f, false);
}

/** Its origin is where a right hand holds it, the head 44 further along. */
USceneComponent* FWRStopE::Axe(USceneComponent* On)
{
	USceneComponent* G = D.AddGroup(On, FVector::ZeroVector);
	D.AddShape(G, D.Cylinder, FVector(12, 0, 0), FRotator(90, 0, 0), FVector(0.032f, 0.036f, 0.78f), FLinearColor(0.3f, 0.19f, 0.09f)); D.Box(G, FVector(45, 0, -2), FVector(9, 3.4f, 13), StIron); D.Box(G, FVector(45, 0, -11), FVector(13, 1.8f, 8), FLinearColor(0.5f, 0.53f, 0.57f));
	return G;
}

void FWRStopE::Wood(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	USceneComponent* G = Part(TEXT("cabin")); USceneComponent* Axe0 = Part(TEXT("axe")); if (!G || !Axe0) { return; }
	const FVector C0 = Here(0, 0);
	for (const FString& Who : All()) { High(Who, 0.); }
	if (ChoiceId == TEXT("move"))
	{
		S.Length = 13.f;
		// off with it, two at a time. It is dark behind it
		for (int32 r = 8; r < 11; ++r) { Show(*FString::Printf(TEXT("gap%d"), r), 0.f, false); }
		USceneComponent* Night = D.Box(G, FVector(66, -12, 118), FVector(2, 90, 190), StBlack); Show(Night, 6.2f, false);
		const float Rate = 0.9f;
		if (FMoPlayer* P = Reach(L, 0.f, C0 + FVector(2, -12, 0), 0.f, TEXT("wood_take"), 52., 0.)) { P->Keys.Last().Rate = Rate; }
		for (int32 r = 0; r < 2; ++r)
		{
			const float T = r * 2.8f / Rate; Show(*FString::Printf(TEXT("gap%d"), 7 - r), T + 0.95f / Rate, false);
			for (int32 k = 0; k < 2; ++k) { USceneComponent* One = D.AddGroup(D.Root, C0); Log(One, FVector::ZeroVector, 3 * k + r, false); Small(One, T + 0.95f / Rate, true); const FVector A = C0 + FVector(-4, -24 + 24 * k, 136), B = C0 + FVector(-26 - 26 * k, -100, 76), E0 = C0 + FVector(-34 + 6 * r, -108 - 22 * k, 10 + 18 * r); Along(One, { T + 0.95f / Rate, T + 1.85f / Rate, T + 2.3f / Rate }, { A, B, E0 }, FRotator::ZeroRotator, FRotator(0, 40 + 12 * k, 0)); } Sound(T + 2.3f / Rate, TEXT("mo_pat"), 0.7f);
		}
		if (L != You) { if (FMoPlayer* P = Put(You, 0.f, C0 + FVector(-128, 92, 0), 34.f, TEXT("coats"))) { USceneComponent* Arms = D.AddGroup(P->Fig.Get(), FVector(36, 0, 110)); for (int32 i = 0; i < 4; ++i) { Log(Arms, FVector(-6 + 18 * (i % 2), 0, 17 * (i / 2)), i, true); } Small(Arms, 0.f, true); Show(Arms, 6.2f, false); } }
		Onlookers(0.f, { C0 + FVector(-170, -70, 0), C0 + FVector(-200, 60, 0), C0 + FVector(-190, 190, 0), C0 + FVector(-250, 0, 0) }, C0, { L, You });
		Still(0.f, C0 + FVector(-140, -230, 142), C0 + FVector(-26, -10, 130), 56.f);
		// all their shopping. One chair, and it looks at the door
		for (int32 r = 0; r < 8; ++r) { Show(*FString::Printf(TEXT("gap%d"), r), 6.2f, false); }
		USceneComponent* Seat0 = D.AddGroup(G, FVector(236, -14, 21)); const FLinearColor Pine(0.3f, 0.19f, 0.1f);
		D.Box(Seat0, FVector(0, 0, 45), FVector(42, 42, 4), Pine); for (const float X : { -18.f, 18.f }) { for (const float Y : { -18.f, 18.f }) { D.Box(Seat0, FVector(X, Y, 22), FVector(4, 4, 44), Pine); } } for (const float Y : { -18.f, 18.f }) { D.Box(Seat0, FVector(19, Y, 70), FVector(4, 4, 50), Pine); } for (const float Z0 : { 66.f, 88.f }) { D.Box(Seat0, FVector(19, 0, Z0), FVector(3, 38, 9), Pine); }
		for (int32 r = 0; r < 4; ++r)
		{
			D.Box(G, FVector(236, 168, 52 + 44 * r), FVector(300, 32, 3), StPlank * 2.f);
			for (int32 i = 0; i < 13; ++i) { const FVector P0(104 + 21.5f * i, 164, 54 + 44 * r); if ((i + r) % 4 == 3) { D.Box(G, P0 + FVector(0, 0, 13), FVector(17, 12, 26), r % 2 ? FLinearColor(0.4f, 0.27f, 0.07f) : FLinearColor(0.12f, 0.2f, 0.3f)); } else if (r == 2) { Jar(G, P0, i); } else { Tin(G, P0 + FVector(0, 0, 5.5), i + r, true); Tin(G, P0 + FVector(0, 0, 17), i + r, true); } }
		}
		USceneComponent* Stove = D.AddGroup(G, FVector(130, -140, 21)); D.Box(Stove, FVector(0, 0, 44), FVector(60, 56, 56), StIron * 0.7f); D.Box(Stove, FVector(31, 0, 44), FVector(2, 30, 26), StIron * 1.6f); for (const float Y : { -22.f, 22.f }) { D.Box(Stove, FVector(0, Y, 8), FVector(50, 5, 16), StIron * 0.7f); } D.AddShape(Stove, D.Cylinder, FVector(8, 0, 142), FRotator::ZeroRotator, FVector(0.14f, 0.14f, 1.4f), StIron * 0.7f);
		D.AddPointLight(G, FVector(330, 40, 206), FLinearColor(0.6f, 0.7f, 0.95f), 18.f, 520.f, false); D.AddPointLight(G, FVector(-120, -20, 190), FLinearColor(0.6f, 0.72f, 1.f), 16.f, 640.f, true);
		High(L, 22., 6.2f); Put(L, 6.2f, C0 + FVector(18, -44, 0), 6.f, TEXT("look_in"));
		if (L != You) { Put(You, 6.2f, C0 + FVector(-110, 56, 0), -12.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoStop(*P, 6.2f); } }
		Onlookers(6.2f, { C0 + FVector(-300, 32, 0), C0 + FVector(-430, 84, 0), C0 + FVector(-380, 170, 0), C0 + FVector(-440, 20, 0) }, C0, { L, You });
		Keep(6.2f, C0 + FVector(388, -72, 146), C0 + FVector(150, 2, 109), 76.f);
		return;
	}
	if (ChoiceId == TEXT("fire"))
	{
		const bool bSeen = Text.Contains(TEXT("headlights"));
		S.Length = 12.5f;
		const FVector F = Here(120, -590);
		USceneComponent* Own = D.AddGroup(D.Root, F);
		const FWRJ& Lit = D.ScenesData[TEXT("scenes")][TEXT("campfire")][TEXT("fires")][0];
		if (bReal && Lit.IsObj()) { USceneComponent* At0 = D.AddGroup(Own, FVector(-Lit[TEXT("at")][0].N(), -Lit[TEXT("at")][1].N(), 0)); D.BuildSceneFire(At0, Lit); } else { D.AddFire(Own, FVector::ZeroVector, 24.f); }
		D.SeqNamed.Add(TEXT("fire"), Own);
		for (int32 i = 0; i < 9; ++i) { const float A = 40.f * i; D.AddShape(D.Root, D.Cylinder, F + FRotator(0, A, 0).RotateVector(FVector(24, 0, 20 + 5 * (i % 3))), FRotator(52, A + 180, 0), FVector(0.13f, 0.13f, 0.66f), FLinearColor(0.1f, 0.05f, 0.025f)); }
		for (int32 i = 0; i < 7; ++i) { Log(D.Root, F + FVector(150 + 19 * (i % 4) + 9 * (i / 4), 130, 10 + 17 * (i / 4)), i, true); }
		D.AddShape(D.Root, D.Sphere, F, FRotator::ZeroRotator, FVector(2.3f, 2.3f, 0.05f), FLinearColor(0.03f, 0.027f, 0.025f), false, false); // it has melted a circle
		const float From = bSeen ? 50.f : 214.f; // the side the camera is on
		const auto P0 = [&](float Deg, double Far) { return F + FRotator(0, From + Deg, 0).RotateVector(FVector(Far, 0, 0)); };
		const float Free[6] = { 164, 208, 120, 252, 82, 288 };
		static const TCHAR* How[6] = { TEXT("ground_sit"), TEXT("ground_nod"), TEXT("ground_sit"), TEXT("ground_sit"), TEXT("ground_turn"), TEXT("ground_sit") };
		const TArray<FString> Who = All();
		if (!bSeen)
		{
			// another armful
			Put(L, 0.f, P0(150, 104), From + 330.f, TEXT("feed_fire"));
			if (FMoPlayer* P = D.BorrowPlayer(L)) { USceneComponent* Arms = D.AddGroup(P->Fig.Get(), FVector(33, 0, 104)); for (int32 i = 0; i < 3; ++i) { Log(Arms, FVector(-4 + 15 * (i % 2), 0, 15 * (i / 2)), i, true); } Small(Arms, 0.f, true); Show(Arms, 1.3f, false); for (int32 i = 0; i < 3; ++i) { USceneComponent* One = D.AddGroup(D.Root, F); Log(One, FVector::ZeroVector, i, true); Small(One, 1.3f, true); MoSlide(S, One, 1.3f, 1.75f, P0(150, 64) + FVector(0, 0, 62 + 12 * i), P0(150 - 60 * i, 12) + FVector(0, 0, 36 + 9 * i), FRotator(0, From + 330, 0), FRotator(8 * i, From + 300 + 50 * i, 0)); } Sound(1.7f, TEXT("mo_pat"), 0.7f); }
			Onlookers(0.f, { P0(214, 170), P0(96, 180), P0(250, 190), P0(182, 220), P0(66, 190) }, F, { L });
			Still(0.f, P0(28, 330) + FVector(0, 0, 122), P0(170, 40) + FVector(0, 0, 92), 54.f);
			for (int32 i = 0; i < Who.Num() && i < 6; ++i) { if (FMoPlayer* P = Put(Who[i], 5.f, P0(Free[i], 126), From + Free[i] + 180.f, How[i])) { P->Keys.Last().Rate = 0.8f + 0.09f * i; } }
			// boots, all round it, steaming
			Keep(5.f, P0(4, 262) + FVector(0, 0, 66), P0(180, 60) + FVector(0, 0, 50), 60.f);
			return;
		}
		for (int32 i = 0; i < Who.Num() && i < 6; ++i) { if (FMoPlayer* P = Put(Who[i], 0.f, P0(Free[i], 126), From + Free[i] + 180.f, How[i])) { P->Keys.Last().Rate = 0.8f + 0.09f * i; if (i) { MoAct(M, *P, 3.2f + 0.3f * i, TEXT("ground_turn"), true, 0.4f, 1.f, i % 2 == 0); } } }
		Still(0.f, P0(12, 290) + FVector(0, 0, 104), P0(180, 50) + FVector(0, 0, 60), 52.f);
		// it has been there since this was lit
		const FVector Far = O + FVector(-330, -1240, 0); const FVector Way = (Far - F).GetSafeNormal2D(), Side0(-Way.Y, Way.X, 0);
		USceneComponent* Truck1 = D.AddSeqVehicle(bReal, TEXT("pickup"), Far, (float)(-Way).Rotation().Yaw, FLinearColor(0.02f, 0.02f, 0.024f), 40.f); if (Truck1) { D.SeqNamed.Add(TEXT("truck"), Truck1); }
		const double Off[6] = { -76, 96, 176, -170, 250, -240 };
		for (int32 i = 0; i < Who.Num() && i < 6; ++i) { const FVector At0 = F + Side0 * Off[i] + Way * (i == 0 ? -56 : -30. + 34 * (i % 3)); FMoPlayer* P = Put(Who[i], 5.4f, At0, MoYaw(MoFlat(At0), MoFlat(i ? Far : F)) + (i ? (Off[i] > 0 ? 24.f : -24.f) : 0.f), i == 0 ? TEXT("stamp") : i == 2 ? TEXT("kid_cold") : nullptr); if (P && i && i != 2) { MoStop(*P, 5.4f); } }
		Keep(5.4f, F - Way * 430 - Side0 * 6 + FVector(0, 0, 142), F + Way * 300 + FVector(0, 0, 92), 54.f);
		return;
	}
	if (ChoiceId == TEXT("axe"))
	{
		S.Length = 13.f;
		// it sits deep, and it comes out bright
		Reach(L, 0.f, AxeAt(), 0.f, TEXT("wood_axe"), 50., 5., 0.72f);
		InHand(L, Axe0, 2.f, 3.5f, FRotator(-35, 0, 0), FRotator(38, -24, 0)); Sound(2.1f, TEXT("mo_scratch"), 0.7f);
		Onlookers(0.f, { Here(220, -420), Here(120, -400), Here(30, -400), Here(200, -470), Here(80, -470) }, Here(80, -262), { L });
		Still(0.f, Here(-176, -350, 134), Here(130, -262, 102), 56.f);
		// and from under the porch, a roll with everything in its place
		if (L != You) { Put(L, 5.6f, C0 + FVector(-152, -8, 0), 40.f); if (FMoPlayer* P = D.BorrowPlayer(L)) { MoStop(*P, 5.6f); } USceneComponent* Own = Axe(D.Root); Later(Own, 5.6f); Show(Axe0, 5.6f, false); InHand(L, Own, 0.f, 1.f, FRotator(-66, 0, 0), FRotator(-66, 0, 0)); }
		else { Axe0 = Axe(D.Root); Axe0->SetWorldLocationAndRotation(C0 + FVector(-46, 176, 46), FRotator(58, 0, 0)); Later(Axe0, 5.6f); Show(Part(TEXT("axe")), 5.6f, false); }
		Put(You, 5.6f, C0 + FVector(-84, 66, 0), 0.f, TEXT("kneel_work")); if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().Rate = 0.6f; }
		const FLinearColor Hide(0.14f, 0.085f, 0.04f); const FVector Lies = C0 + FVector(-34, 66, 21);
		Show(TEXT("jar0"), 5.6f, false); Show(TEXT("jar1"), 5.6f, false);
		USceneComponent* Shut = D.AddGroup(D.Root, Lies); D.AddShape(Shut, D.Cylinder, FVector(0, 0, 8), FRotator(0, 0, 90), FVector(0.16f, 0.16f, 0.46f), Hide); for (const float Y : { -11.f, 11.f }) { D.AddShape(Shut, D.Cylinder, FVector(0, Y, 8), FRotator(0, 0, 90), FVector(0.17f, 0.17f, 0.03f), StBlack); } Small(Shut, 5.6f, true); MoSlide(S, Shut, 5.7f, 7.f, C0 + FVector(-60, 40, 2), Lies, FRotator(0, 24, 0), FRotator::ZeroRotator); Small(Shut, 8.f, false);
		USceneComponent* Wide = D.AddGroup(D.Root, Lies); D.Box(Wide, FVector(0, 6, 1), FVector(38, 116, 1.6f), Hide); D.Box(Wide, FVector(10, 6, 2.2f), FVector(14, 114, 1), Hide * 0.7f);
		for (int32 i = 0; i < 9; ++i) { const float Y = -44 + 12.5f * i; D.AddShape(Wide, D.Cylinder, FVector(6, Y, 4), FRotator(90, 0, 0), FVector(0.034f, 0.034f, 0.13f), i % 2 ? FLinearColor(0.34f, 0.2f, 0.09f) : StRed); D.Box(Wide, FVector(-8, Y, 4), FVector(15, i % 3 ? 2.2f : 5.f, 1.4f), FLinearColor(0.42f, 0.44f, 0.47f)); } Small(Wide, 8.f, true); Sound(8.f, TEXT("click"), 0.6f);
		Onlookers(5.6f, { C0 + FVector(-262, 0, 0), C0 + FVector(-90, -150, 0), C0 + FVector(-320, 50, 0), C0 + FVector(-250, -130, 0) }, Lies, { L, You });
		Keep(5.6f, C0 + FVector(-122, 322, 190), C0 + FVector(-72, 52, 98), 82.f);
		return;
	}
	// an ear to it first
	S.Length = 13.f;
	const bool bCan = Text.Contains(TEXT("gas can"));
	USceneComponent* Can = D.AddGroup(G, FVector(-28, 160, 20)); { const FLinearColor Red(0.32f, 0.022f, 0.012f); D.Box(Can, FVector(0, 0, 17), FVector(15, 33, 34), Red); D.Box(Can, FVector(0, 0, 39), FVector(2.4f, 22, 2.4f), Red); D.Box(Can, FVector(0, 0, 35), FVector(2.4f, 2.4f, 6), Red); } if (!bCan) { Show(Can, 0.f, false); }
	USceneComponent* Jar0 = Part(TEXT("jar0")); USceneComponent* Jar1 = Part(TEXT("jar1"));
	const FVector Ear = C0 + FVector(-38, -70, 0);
	if (FMoPlayer* P = Put(L, 0.f, Ear, bCan ? 90.f : -90.f, TEXT("wood_ear"))) { P->Keys.Last().bMirror = bCan; }
	const FVector Kneel0 = C0 + FVector(-74, 84 + 9, 0);
	const auto Takes = [&](const FString& Who, float T, USceneComponent* What) { if (FMoPlayer* P = Put(Who, T, Kneel0, 0.f, TEXT("kneel_by"))) { MoAct(M, *P, T + 3.1f, TEXT("kneel_work"), true, 0.7f, 0.3f); USceneComponent* One = Jar(P->Fig.Get(), FVector(43, 0, 50), 0); Small(One, T + 3.5f, true); } Show(What, T + 2.9f, false); };
	if (!bCan)
	{
		Onlookers(0.f, { C0 + FVector(-190, 40, 0), C0 + FVector(-210, -30, 0), C0 + FVector(-170, 120, 0), C0 + FVector(-250, 90, 0), C0 + FVector(-270, 0, 0) }, Ear, { L });
		Still(0.f, C0 + FVector(-176, -290, 152), C0 + FVector(-40, -62, 126), 46.f); D.AddPointLight(G, FVector(-150, -230, 176), FLinearColor(0.62f, 0.74f, 1.f), 6.f, 420.f, false);
		// two jars. Behind them, one of the logs comes out a little way, by itself
		Takes(You, 5.4f, Jar0);
		USceneComponent* One = D.AddGroup(D.Root, C0); Log(One, FVector::ZeroVector, 2, false); const FVector A = C0 + FVector(23, -20, 109); MoSlide(S, One, 10.6f, 12.4f, A, A + FVector(-13, 0, 0), FRotator::ZeroRotator, FRotator::ZeroRotator); One->SetWorldLocation(A); Sound(10.7f, TEXT("mo_scratch"), 0.3f);
		if (L != You) { Put(L, 5.4f, C0 + FVector(-140, -60, 0), 40.f); if (FMoPlayer* P = D.BorrowPlayer(L)) { MoStop(*P, 5.4f); } }
		Onlookers(5.4f, { C0 + FVector(-206, -170, 0), C0 + FVector(-90, -160, 0), C0 + FVector(-250, -60, 0), C0 + FVector(-170, -190, 0) }, C0, { L, You });
		Keep(5.4f, C0 + FVector(-74, 346, 100), C0 + FVector(-66, 40, 98), 60.f);
		return;
	}
	Onlookers(0.f, { C0 + FVector(-84, -236, 0), C0 + FVector(-130, -330, 0), C0 + FVector(-40, -340, 0), C0 + FVector(-190, -300, 0), C0 + FVector(-90, -400, 0) }, Ear, { L });
	Still(0.f, C0 + FVector(-210, 130, 146), C0 + FVector(-50, -74, 136), 56.f);
	// nothing. Nothing is good
	Takes(You, 5.4f, Jar0); Show(Jar1, 5.4f + 2.9f, false);
	if (L != You) { if (FMoPlayer* P = Put(L, 5.4f, C0 + FVector(-58, 196, 0), -9.f, TEXT("pick_up"))) { MoFace(*P, 8.6f, 150.f, 1.2f); D.HoldProp(P, FMoProp::Can, 7.f); } Show(Can, 7.f, false); } else { Show(Can, 9.4f, true); }
	Onlookers(5.4f, { C0 + FVector(-120, -40, 0), C0 + FVector(-170, -120, 0), C0 + FVector(-190, 10, 0), C0 + FVector(-230, -70, 0) }, C0 + FVector(-30, 110, 0), { L, You });
	Keep(5.4f, C0 + FVector(-300, 440, 136), C0 + FVector(-62, 110, 116), 56.f);
}

// ------------------------------------------------------------------ how they begin, and what came of it

void FWRStopE::Intro(const FString& Id)
{
	if (Id == TEXT("s_loft"))
	{
		S.Name = TEXT("the loft");
		BarnSet();
		Onlookers(0.f, { Here(100, 90), Here(70, 190), Here(130, -40), Here(170, 150), Here(160, 250), Here(190, 30) }, Here(-200, 50)); LookUp(0.f, {}, Here(-200, 50));
		Still(0.f, Here(880, 470, 150), Here(-160, 56, 300), 66.f);
		// from under it: between the boards it is light
		Still(4.4f, Here(-150, -150, 92), Here(-300, 70, 300), 66.f);
		// and from up there
		Sack0(Part(TEXT("barn")), FVector(222, -112, 289), 2, 1.1f);
		Keep(7.8f, Here(-436, 98, 432), Here(60, 92, 232), 76.f);
	}
	else if (Id == TEXT("s_ring"))
	{
		S.Name = TEXT("round and round");
		RingSet(); Tractor(196.f, 75.f, true); Rides(TEXT("ring_drive"), 0.6f);
		Onlookers(0.f, { Here(70, 90), Here(120, 180), Here(130, 10), Here(180, 110), Here(170, 250), Here(200, 40) }, Round(210, 0));
		Still(0.f, Here(700, -470, 560), Round(200, -330, 30), 66.f);
		// the blade is down
		Still(4.6f, Round(331, 178, 108), Round(266, 10, 78), 52.f);
		// all of it, with her on it. Nobody has stepped over the line
		{ FMoPlayer* P = M.Player(TEXT("ring_tractor")); TArray<FVector2D> Way; for (int32 i = 1; i < 220; ++i) { Way.Add(MoFlat(Round(222. + 8. * i, 0))); } MoPlace(*P, 8.4f, MoFlat(Round(222, 0)), 312.f); MoGo(*P, 8.4f, Way, 75.f); }
		Keep(8.4f, Here(170, -480, 340), Here(-130, 250, 74), 74.f);
	}
	else if (Id == TEXT("s_under"))
	{
		S.Name = TEXT("under the floor");
		CabinSet(); Reels();
		Show(TEXT("rugoff"), 0.f, false); Show(TEXT("rugoff"), 8.2f, true); Show(TEXT("rugon"), 8.2f, false);
		const FString L = Lead(); const FVector Trap = Rm(-20, 40);
		// somebody lives here, and has gone out for a moment
		Onlookers(0.f, { Rm(-26, -186), Rm(-24, -290), Rm(54, -150), Rm(10, -370), Rm(-50, -420), Rm(0, -480) }, Rm(60, 0)); Boards();
		Still(0.f, Rm(-226, 176, 158), Rm(60, -70, 82), 74.f);
		// a story for children, with nobody to hear it
		Still(4.4f, Rm(74, -30, 112), Rm(160, -88, 88), 46.f);
		// it came from under the rug
		Put(You, 8.2f, Trap + FVector(-92, -34, 0), 14.f, TEXT("kneel_work")); if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().Rate = 0.25f; }
		if (L != You) { Put(L, 8.2f, Trap + FVector(-104, 60, 0), -16.f, TEXT("look_down")); }
		Onlookers(8.2f, { Rm(-200, -64), Rm(-150, 168), Rm(-110, -170), Rm(-24, -300) }, Trap, { You, L });
		Keep(8.2f, Trap + FVector(252, 0, 146), Trap + FVector(-60, 2, 72), 84.f);
	}
	else if (Id == TEXT("s_sled"))
	{
		S.Name = TEXT("forty yards out");
		LakeSet();
		Onlookers(0.f, { Ic(1310, 40), Ic(1270, 130), Ic(1290, -70), Ic(1230, 230), Ic(1210, 30), Ic(1220, -150) }, Ic(3900, 0));
		Still(0.f, Ic(860, -260, 190), Ic(2500, 60, 60), 50.f);
		// one end of it is a little lower
		Sound(5.4f, TEXT("shot"), 0.26f);
		Still(4.4f, Ic(3500, -300, 116), Ic(3990, 14, 34), 44.f);
		Sound(9.8f, TEXT("shot"), 0.34f);
		Keep(8.2f, Ic(4600, -84, 160), Ic(3600, 6, 90), 36.f);
	}
	else if (Id == TEXT("s_wood"))
	{
		S.Name = TEXT("somebody's stacking");
		WoodSet();
		Onlookers(0.f, { Here(200, -40), Here(190, 80), Here(190, -230), Here(300, -4), Here(230, -20), Here(270, -330) }, Here(0, 0));
		Still(0.f, Here(470, -520, 146), Here(-90, -90, 128), 58.f);
		// it has not been there long
		Still(4.4f, Here(262, -396, 104), Here(50, -240, 66), 46.f);
		Keep(8.f, Here(74, 290, 152), Here(172, -60, 112), 66.f);
	}
}

void FWRStopE::Outcome(const FString& Id, const FString& ChoiceId, const FString& Text)
{
	if (Id == TEXT("s_loft")) { Loft(ChoiceId, Text); }
	else if (Id == TEXT("s_ring")) { RingTalk(ChoiceId, Text); }
	else if (Id == TEXT("s_under")) { Under(ChoiceId, Text); }
	else if (Id == TEXT("s_sled")) { Lake(ChoiceId, Text); }
	else if (Id == TEXT("s_wood")) { Wood(ChoiceId, Text); }
}
