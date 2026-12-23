// More of the stops of events_more.json: s_machines, s_pawn, s_bell, s_vault. Included by WRStops.inl, whose FWRStop has the places, the light and the onlookers. docs/moments.md, "The stops".

namespace
{
	const FLinearColor DvSnow(0.7f, 0.75f, 0.82f), DvWax(0.62f, 0.56f, 0.42f), DvSteel(0.2f, 0.21f, 0.22f), DvCan(0.32f, 0.022f, 0.012f), DvBoard(0.17f, 0.12f, 0.075f), DvSoot(0.006f, 0.006f, 0.007f);
}

/** Each of the four is a small building of its own. Places in it: how deep, how far to the right, how high, for somebody who comes in at the front. In town it stands on the empty lot across the street. */
struct FWRStopD : FWRStop
{
	FVector Spot;
	float Turn = 0.f;
	USceneComponent* Hut = nullptr;

	FWRStopD(AWRDirector& InD, FWRSequence& InS, const FString& EventId) : FWRStop(InD, InS, EventId), Spot(Site)
	{
		if (EventId != TEXT("s_machines")) { Spot = O + FVector(1400, -930, 0); Turn = -90.f; }
		Hut = Part(TEXT("hut"));
	}
	/** Which of them have scenes of their own. */
	static bool Has(const FString& Id)
	{
		for (const TCHAR* X : { TEXT("s_machines"), TEXT("s_pawn"), TEXT("s_bell"), TEXT("s_vault") }) { if (Id == X) { return true; } }
		return false;
	}
	void Intro(const FString& Id);
	void Outcome(const FString& Id, const FString& ChoiceId, const FString& Text);

	FVector Rm(double Deep, double Right, double High = 0.) const { return Spot + FRotator(0, Turn, 0).RotateVector(FVector(Deep, Right, High)); }
	FVector Rm(const FVector& P) const { return Rm(P.X, P.Y, P.Z); }
	/** 0: into it. 180: out at the door. */
	float Yw(float Deg) const { return Turn + Deg; }
	void Film(float T, bool bKeep, const FVector& Eye, const FVector& Look, float FOV) { if (bKeep) { Keep(T, Rm(Eye), Rm(Look), FOV); } else { Still(T, Rm(Eye), Rm(Look), FOV); } }
	/** A piece of the building with a name. */
	USceneComponent* Bit(const TCHAR* Name, const FVector& Where, const FRotator& Rot = FRotator::ZeroRotator, USceneComponent* On = nullptr) { USceneComponent* G = D.AddGroup(On ? On : Hut, Where, Rot); D.SeqNamed.Add(Name, G); return G; }
	/** It goes from here to there, both as seen in the building. */
	void Push(USceneComponent* P, float T0, float T1, const FVector& A, const FVector& B, const FRotator& RA = FRotator::ZeroRotator, const FRotator& RB = FRotator::ZeroRotator)
	{
		MoSlide(S, P, T0, T1, Rm(A), Rm(B), FRotator(RA.Pitch, RA.Yaw + Turn, RA.Roll), FRotator(RB.Pitch, RB.Yaw + Turn, RB.Roll));
	}
	FMoPlayer* Go(const FString& Who, float T, double Deep, double Right, float Yaw, const TCHAR* Act = nullptr, float Rate = 1.f, bool bMirror = false)
	{
		FMoPlayer* P = Put(Who, T, Rm(Deep, Right), Yw(Yaw));
		if (P && Act) { MoAct(M, *P, T, Act, true, 0.f, Rate, bMirror); }
		return P;
	}
	FMoPlayer* Grab(const FString& Who, float T, double Deep, double Right, float Yaw, const TCHAR* Act, double Ahead, double Side, float Rate = 1.f) { return Reach(Who, T, Rm(Deep, Right), Yw(Yaw), Act, Ahead, Side, Rate); }
	void Watch(float T, const TArray<FVector>& Places, const FVector& Look, const TArray<FString>& But = {})
	{
		TArray<FVector> W2; for (const FVector& P : Places) { W2.Add(Rm(P)); }
		Onlookers(T, W2, Rm(Look), But);
		// whoever finds no place in it waits round the corner
		TArray<FString> All = Party; All.Insert(You, 0); int32 n = 0;
		for (const FString& Who : All) { if (!But.Contains(Who) && n++ >= Places.Num()) { const double k = n - Places.Num(); if (FMoPlayer* P = Go(Who, T, Turn == 0.f ? -330 - 50 * k : -150 - 50 * k, 330 + 60 * k, 40)) { MoStop(*P, T); } } }
	}
	/** Something that hangs on somebody from T on. */
	USceneComponent* On(FMoPlayer* P, const FVector& Where, float T)
	{
		if (!P) { return D.AddGroup(D.Root, O - FVector(0, 0, 900)); }
		USceneComponent* G = D.AddGroup(P->Fig.Get(), Where); Small(G, T, true); return G;
	}
	USceneComponent* Bit(const FString& Name) const { return D.SeqNamed.FindRef(Name).Get(); }
	void Candle(const FVector& Where, float High, float Cd = 0.f, bool bShadow = false)
	{
		D.AddShape(Hut, D.Cylinder, Where + FVector(0, 0, High * 0.5f), FRotator::ZeroRotator, FVector(0.045f, 0.045f, High / 100.f), DvWax);
		D.AddShape(Hut, D.Sphere, Where + FVector(0, 0, High + 3), FRotator::ZeroRotator, FVector(0.018f, 0.018f, 0.045f), MoWarm * 16.f, true, false);
		if (Cd > 0.f) { D.AddPointLight(Hut, Where + FVector(0, 0, High + 14), MoWarm, Cd, 760.f, bShadow); }
	}
	void Bottle(USceneComponent* Top, const FVector& Where, const FLinearColor& Color, float High = 22.f)
	{
		D.AddShape(Top, D.Cylinder, Where + FVector(0, 0, High * 0.4f), FRotator::ZeroRotator, FVector(High * 0.0032f, High * 0.0032f, High * 0.008f), Color); D.AddShape(Top, D.Cylinder, Where + FVector(0, 0, High * 0.9f), FRotator::ZeroRotator, FVector(High * 0.0015f, High * 0.0015f, High * 0.002f), Color * 0.5f);
	}
	void Chair(USceneComponent* G)
	{
		D.Box(G, FVector(0, 0, 45), FVector(42, 42, 3), DvSteel); D.Box(G, FVector(-20, 0, 78), FVector(2, 42, 20), DvSteel, FRotator(8, 0, 0));
		for (const float Y : { -20.f, 20.f }) { D.Box(G, FVector(0, Y, 23), FVector(2.4f, 2.4f, 58), DvSteel * 0.6f, FRotator(38, 0, 0)); D.Box(G, FVector(0, Y, 23), FVector(2.4f, 2.4f, 58), DvSteel * 0.6f, FRotator(-38, 0, 0)); D.Box(G, FVector(-21, Y, 66), FVector(2.4f, 2.4f, 46), DvSteel * 0.6f, FRotator(6, 0, 0)); }
	}

	/** Whoever this place belongs to. They face the door. */
	FMoPlayer* AddMan(const TCHAR* Who, const FVector& Where, const FLinearColor& Coat, float Scale = 1.f) { return D.AddPlayer(bReal, Who, Who, TEXT("stranger_male"), Rm(Where), Yw(180), Coat, Scale); }

	void MachineSet();
	void Machines(const FString& ChoiceId, const FString& Text);
	void PawnSet();
	void Pawn(const FString& ChoiceId, const FString& Text);
	void BellSet();
	/** What the hands of the man at the bell pull on moves with them, and the rags stay on his hands. */
	void Peal(const TArray<float>& Pulls, bool bAlone = false, float From = 0.f);
	void Bell(const FString& ChoiceId, const FString& Text);
	void VaultSet();
	/** The door is never quite still. */
	void Draft(float Deg, float Wide);
	void Vault(const FString& ChoiceId, const FString& Text);
};

// ------------------------------------------------------------------ three machines in a way through between two walls, and they are on

void FWRStopD::MachineSet()
{
	Hut = Part(TEXT("hut"), Spot, Turn);
	const FLinearColor Brick(0.11f, 0.06f, 0.045f);
	D.Box(Hut, FVector(85, 0, 1.5f), FVector(340, 470, 3), FLinearColor(0.15f, 0.15f, 0.15f)); // swept
	for (const float Y : { -438.f, 438.f }) { D.Box(Hut, FVector(240, Y, 135), FVector(560, 406, 270), Brick); }
	D.Box(Hut, FVector(212, -66, 135), FVector(12, 338, 270), Brick * 0.8f);
	D.Box(Hut, FVector(220, 0, 278), FVector(620, 1320, 16), FLinearColor(0.09f, 0.09f, 0.09f)); D.Box(Hut, FVector(220, 0, 297), FVector(630, 1330, 22), DvSnow);
	static const FLinearColor Paint[3] = { FLinearColor(0.3f, 0.02f, 0.02f), FLinearColor(0.05f, 0.06f, 0.075f), FLinearColor(0.02f, 0.07f, 0.24f) };
	static const FLinearColor Wrap[6] = { FLinearColor(0.75f, 0.36f, 0.03f), FLinearColor(0.6f, 0.04f, 0.03f), FLinearColor(0.7f, 0.6f, 0.12f), FLinearColor(0.08f, 0.3f, 0.12f), FLinearColor(0.1f, 0.2f, 0.5f), FLinearColor(0.5f, 0.42f, 0.34f) };
	for (int32 i = 0; i < 3; ++i)
	{
		const FString N = FString::Printf(TEXT("%d"), i);
		USceneComponent* G = Bit(*(FString(TEXT("mach")) + N), FVector(110, -178 + 112 * i, 0));
		for (const float Y : { -51.f, 51.f }) { D.Box(G, FVector(43, Y, 92), FVector(84, 3, 184), Paint[i]); }
		D.Box(G, FVector(43, 0, 183), FVector(84, 104, 3), Paint[i]); D.Box(G, FVector(43, 0, 20), FVector(84, 100, 36), DvSoot); D.Box(G, FVector(86, 0, 92), FVector(2, 104, 184), Paint[i] * 0.5f); D.Box(G, FVector(43, 33, 96), FVector(80, 2, 120), DvSoot);
		// what is on, and goes out
		USceneComponent* Glow = Bit(*(FString(TEXT("glow")) + N), FVector::ZeroVector, FRotator::ZeroRotator, G);
		D.Box(Glow, FVector(83, -9, 100), FVector(1.5f, 82, 122), FLinearColor(0.75f, 0.9f, 1.f) * 1.1f, FRotator::ZeroRotator, true);
		D.AddPointLight(Glow, FVector(-34, -8, 128), FLinearColor(0.75f, 0.88f, 1.f), i == 1 ? 13.f : 7.f, 760.f, i == 1);
		// the shelves, and what is on them, in two halves
		USceneComponent* Tray = Bit(*(FString(TEXT("tray")) + N), FVector::ZeroVector, FRotator::ZeroRotator, G);
		USceneComponent* Half[2] = { Bit(*(FString(TEXT("low")) + N), FVector::ZeroVector, FRotator::ZeroRotator, G), Bit(*(FString(TEXT("high")) + N), FVector::ZeroVector, FRotator::ZeroRotator, G) };
		for (int32 r = 0; r < 5; ++r)
		{
			const float Z = 46.f + 24.f * r;
			D.Box(r > 1 ? Tray : G, FVector(42, -9, Z), FVector(56, 82, 1.6f), DvSteel);
			for (int32 k = 0; k < 6; ++k)
			{
				if (i == 1 && r == 2 && k == 3) { continue; } // the one that is paid for
				const FVector P(18, -43 + 13.4f * k, Z + 1);
				if (i == 1) { D.Box(Half[r > 2], P + FVector(0, 0, 9), FVector(6, 11, 17), Wrap[(k + 2 * r) % 6], FRotator(-6, 0, 0)); D.Box(Half[r > 2], P + FVector(14, 0, 9), FVector(6, 11, 17), Wrap[(k + 2 * r) % 6] * 0.6f); }
				else { D.AddShape(Half[r > 2], D.Cylinder, P + FVector(0, 0, 8), FRotator::ZeroRotator, FVector(0.075f, 0.075f, 0.15f), Wrap[(i + r) % 6]); }
			}
		}
		// the front is a door, hung on the left
		USceneComponent* Face = Bit(*(FString(TEXT("face")) + N), FVector(0, -52, 0), FRotator::ZeroRotator, G);
		D.Box(Face, FVector(-1, 52, 24), FVector(4, 104, 40), Paint[i]); D.Box(Face, FVector(-3.6f, 43, 30), FVector(1.4f, 62, 15), DvSoot); D.Box(Face, FVector(-1, 3, 104), FVector(4, 6, 120), Paint[i]); D.Box(Face, FVector(-1, 86, 104), FVector(4, 36, 120), Paint[i]); D.Box(Face, FVector(-1, 52, 163), FVector(4, 104, 6), Paint[i]);
		D.Box(Face, FVector(-4, 87, 106), FVector(2.4f, 11, 15), DvSteel); D.Box(Face, FVector(-5.4f, 87, 109), FVector(0.6f, 1.2f, 5), DvSoot); for (int32 k = 0; k < 9; ++k) { D.Box(Face, FVector(-3.6f, 81 + 6 * (k % 3), 124 + 6 * (k / 3)), FVector(1, 4, 4), DvWax); }
		USceneComponent* Top = Bit(*(FString(TEXT("head")) + N), FVector::ZeroVector, FRotator::ZeroRotator, Face);
		D.Box(Top, FVector(-1, 52, 174), FVector(4, 100, 15), i == 1 ? FLinearColor(0.9f, 0.85f, 0.7f) : Paint[i] * 5.f, FRotator::ZeroRotator, true);
		// light on the glass: all there is to be seen of it
		USceneComponent* Pane = Bit(*(FString(TEXT("pane")) + N), FVector::ZeroVector, FRotator::ZeroRotator, Face);
		for (int32 k = 0; k < 2; ++k) { D.Box(Pane, FVector(-1.4f, 26 + 11 * k, 118), FVector(0.4f, 1.6f - k, 74), FLinearColor(0.5f, 0.6f, 0.65f), FRotator(0, 0, 24)); }
	}
	USceneComponent* Pack = Bit(TEXT("pack"), FVector(128, -68.8f, 95)); D.Box(Pack, FVector(0, 0, 9), FVector(6, 11, 17), Wrap[0]); D.Box(Pack, FVector(-3.3f, 0, 9), FVector(0.4f, 8, 6), DvWax);
	// behind the building, out of the wind: somebody's place
	USceneComponent* Gen = Bit(TEXT("gen"), FVector(350, 60, 0));
	D.Box(Gen, FVector(0, 0, 25), FVector(44, 60, 32), FLinearColor(0.05f, 0.05f, 0.055f)); D.Box(Gen, FVector(0, 0, 48), FVector(36, 46, 13), DvCan); D.AddShape(Gen, D.Cylinder, FVector(0, 6, 56), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.04f), DvSoot); for (const float Y : { -31.f, 31.f }) { D.Box(Gen, FVector(0, Y, 30), FVector(48, 3, 58), DvSteel); } D.Box(Gen, FVector(-23, -8, 28), FVector(2, 26, 18), DvSteel * 1.6f);
	D.AddShape(Hut, D.Cylinder, FVector(284, 40, 4), FRotator(90, 10, 0), FVector(0.03f, 0.03f, 1.3f), DvSoot);
	USceneComponent* Bulb = Bit(TEXT("bulb"), FVector(224, 10, 196)); D.AddShape(Bulb, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.08f), MoWarm * 10.f, true, false); D.AddPointLight(Bulb, FVector(16, 0, -8), MoWarm, 17.f, 800.f, true);
	Chair(Bit(TEXT("chair"), FVector(330, -62, 0), FRotator(0, 24, 0)));
	USceneComponent* Book = Bit(TEXT("book"), FVector(334, -60, 47), FRotator(0, 40, 0)); // face down, open where they stopped
	D.Box(Book, FVector(0, -6, 3), FVector(17, 13, 1.4f), FLinearColor(0.45f, 0.12f, 0.03f), FRotator(0, 0, 24)); D.Box(Book, FVector(0, 6, 3), FVector(17, 13, 1.4f), FLinearColor(0.45f, 0.12f, 0.03f), FRotator(0, 0, -24)); D.Box(Book, FVector(0, 0, 2), FVector(16, 20, 1.6f), StPaper);
	D.AddTracks({ Rm(60, 196), Rm(-120, 236), Rm(-420, 330), Rm(-900, 700) }); // one pair of boots, out of the way through and off across the snow
	Light(7.);
}

void FWRStopD::Machines(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead(), H = Other();
	const TCHAR* Mine[3] = { TEXT("glow0"), TEXT("glow1"), TEXT("glow2") };
	if (!Hut || !Bit(TEXT("face1")) || !Bit(TEXT("pack"))) { return; }
	const auto Shards = [&](float T, bool bIn)
	{
		for (int32 i = 0; i < 16; ++i)
		{
			USceneComponent* G = D.AddGroup(Hut, FVector(108, -108 + 9 * (i % 6), 74 + 26 * (i / 6))); D.Box(G, FVector::ZeroVector, FVector(9 + 3 * (i % 3), 6 + 2 * (i % 2), 0.6f), FLinearColor(0.4f, 0.5f, 0.54f));
			Later(G, T);
			const bool bBack = bIn ? i % 4 != 0 : i % 5 == 0;
			const FVector A(108, -108 + 9 * (i % 6), 74 + 26 * (i / 6)), B = bBack ? FVector(118 + 4 * (i % 4), A.Y, 96.5f + 24 * (i % 2)) : FVector(100 - 13 * (i % 7), A.Y - 10 + 17 * (i % 5), 4);
			Push(G, T, T + 0.22f + 0.05f * (i % 4), A, B, FRotator(80, 20 * i, 0), FRotator(3, 50 * i, 0));
			if (!bIn && bBack) { Show(G, 4.6f, false); }
		}
		// what is left of it stays in the frame, all round
		USceneComponent* Edge = D.AddGroup(Hut, FVector(108, -82, 104));
		for (int32 i = 0; i < 14; ++i) { const float A = FMath::DegreesToRadians(26.f * i); const FVector E(0, FMath::Clamp(44.f * FMath::Sin(A), -28.f, 28.f), FMath::Clamp(76.f * FMath::Cos(A), -54.f, 52.f)); D.Box(Edge, E, FVector(0.6f, 19 + 9 * (i % 3), 18 + 6 * (i % 2)), FLinearColor(0.045f, 0.065f, 0.08f), FRotator(0, 0, 45 + 17 * (i % 5))); }
		Later(Edge, T + 0.05f); if (!bIn) { Show(Edge, 4.6f, false); } // the next picture is from in there
		Show(TEXT("pane1"), T, false); Sound(T, TEXT("crash"), 0.55f);
	};
	if (ChoiceId == TEXT("smash"))
	{
		if (!Text.Contains(TEXT("arm with it")))
		{
			S.Length = 12.f;
			if (FMoPlayer* P = Go(L, 0.f, 48, -76, 0)) { MoAct(M, *P, 0.8f, TEXT("machines_kick"), true, 0.2f); }
			Shards(1.77f, false);
			Watch(0.f, { FVector(0, -196, 0), FVector(-90, -140, 0), FVector(-50, -214, 0), FVector(-170, -100, 0), FVector(-150, -190, 0) }, FVector(100, -80, 0), { L });
			Film(0.f, false, FVector(-130, 156, 124), FVector(80, -88, 96), 60.f);
			Film(3.f, false, FVector(-66, -8, 54), FVector(56, -92, 14), 58.f); // the glass, and boots in it
			// from where the crackers were
			Show(TEXT("tray1"), 4.6f, false); Show(TEXT("low1"), 7.1f, false); Show(TEXT("pack"), 4.6f, false); Show(TEXT("high1"), 4.6f, false);
			for (int32 i = 0; i < 4; ++i) { USceneComponent* G = D.AddGroup(Hut, FVector(126 + 3 * (i % 2), -112 + 21 * i, 100), FRotator(0, 180 + 9 * i, 0)); if (!i) { D.Box(G, FVector(-14, -31, 0), FVector(40, 82, 1.6f), DvSteel, FRotator(0, 0, 0)); } D.Box(G, FVector(0, 0, 9.5f), FVector(6, 12, 17), i % 2 ? FLinearColor(0.75f, 0.36f, 0.03f) : FLinearColor(0.6f, 0.04f, 0.03f)); D.Box(G, FVector(3.3f, 0, 10), FVector(0.4f, 9, 6), DvWax); Later(G, 4.6f); if (i == 1) { Show(G, 7.f, false); } if (i == 2) { Show(G, 9.6f, false); } }
			FMoPlayer* Taker = Grab(L, 4.6f, 110, -103, 6, TEXT("take_out"), 58, 8, 0.85f);
			for (int32 i = 0; i < 2; ++i) { D.Box(On(Taker, FVector(46 + 5 * i, -19 + 7 * i, 110 + 5 * i), i ? 9.6f : 7.f), FVector::ZeroVector, FVector(6, 11, 17), i ? FLinearColor(0.6f, 0.04f, 0.03f) : FLinearColor(0.75f, 0.36f, 0.03f), FRotator(-12, 30 * i, 14)); }
			if (FMoPlayer* P = L != You ? Go(You, 4.6f, 30, -50, -14, TEXT("tie_bag")) : nullptr)
			{
				// what comes out goes from hand to hand
				for (int32 i = 0; i < 4; ++i) { USceneComponent* G = On(P, FVector(39 + 3 * (i % 2), -9 + 6 * i, 105 + 4 * (i % 2)), i < 2 ? 4.6f : i == 2 ? 7.4f : 10.f); D.Box(G, FVector::ZeroVector, FVector(6, 11, 17), i % 2 ? FLinearColor(0.75f, 0.36f, 0.03f) : FLinearColor(0.6f, 0.04f, 0.03f), FRotator(-14, 24 * i - 30, 20 * i - 30)); }
			}
			Watch(4.6f, { FVector(-60, -150, 0), FVector(-90, -20, 0), FVector(-150, -90, 0), FVector(-140, 60, 0) }, FVector(100, -80, 0), { L, You });
			Film(4.6f, true, FVector(176, -81, 124), FVector(40, -81, 139), 92.f);
			return;
		}
		S.Length = 12.f;
		if (FMoPlayer* P = Go(L, 0.f, 68, -66, 0)) { MoAct(M, *P, 0.9f, TEXT("hand_on"), true, 0.2f, 1.5f, true); }
		Shards(1.55f, true);
		Watch(0.f, { FVector(20, 70, 0), FVector(-60, -10, 0), FVector(-50, 130, 0), FVector(-130, 40, 0), FVector(-120, 180, 0) }, FVector(100, -80, 0), { L });
		Film(0.f, false, FVector(-40, -224, 146), FVector(94, -78, 126), 58.f);
		// up, over the heart, and kept there
		FMoPlayer* Cut = Go(L, 4.6f, 0, 36, -90, TEXT("machines_aloft"), 1.f, true);
		// the sleeve is dark and wet from the wrist down, and there is a cloth round the hand
		USceneComponent* Wet = On(Cut, FVector(13, -28, 183), 4.6f); const FLinearColor Dark1(0.13f, 0.006f, 0.005f);
		D.AddShape(Wet, D.Cylinder, FVector(-1, 1, -8), FRotator(4, 0, 6), FVector(0.125f, 0.125f, 0.2f), Dark1); D.AddShape(Wet, D.Sphere, FVector(1, -1, 12), FRotator::ZeroRotator, FVector(0.14f, 0.14f, 0.16f), FLinearColor(0.62f, 0.6f, 0.55f)); D.AddShape(Wet, D.Sphere, FVector(4, -3, 9), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.12f), Dark1 * 2.f);
		if (L != You) { Go(You, 4.6f, 64, 28, 178, TEXT("machines_prop")); }
		Watch(4.6f, { FVector(-150, 120, 0), FVector(-40, 160, 0), FVector(-90, 206, 0), FVector(30, 200, 0) }, FVector(-20, 30, 0), { L, You });
		Film(4.6f, true, FVector(-130, -206, 128), FVector(34, 0, 146), 66.f);
		return;
	}
	if (ChoiceId == TEXT("coins"))
	{
		S.Length = 12.f;
		FMoPlayer* P = Grab(You, 0.f, 104, -31, 0, TEXT("hall_give"), 40, 4, 0.8f);
		USceneComponent* Coin = On(P, FVector(41, 4, 107), 0.f); D.AddShape(Coin, D.Cylinder, FVector::ZeroVector, FRotator(90, 90, 0), FVector(0.024f, 0.024f, 0.003f), DvSteel * 2.f);
		Small(Coin, 1.7f, false);
		Sound(1.7f, TEXT("click"), 0.8f); Sound(3.1f, TEXT("mo_pat"), 0.5f);
		// forward off its shelf, and down
		if (USceneComponent* K = Bit(TEXT("pack"))) { Push(K, 2.2f, 2.8f, FVector(128, -68.8f, 95), FVector(114, -68.8f, 95)); Push(K, 2.8f, 3.1f, FVector(114, -68.8f, 95), FVector(114, -68.8f, 42), FRotator::ZeroRotator, FRotator(-40, 0, 0)); Show(K, 4.9f, false); }
		Watch(0.f, { FVector(-40, 60, 0), FVector(20, 150, 0), FVector(-110, -20, 0), FVector(-90, 160, 0), FVector(-150, 80, 0) }, FVector(100, -70, 0), { You });
		Film(0.f, false, FVector(-30, -224, 138), FVector(100, -50, 122), 62.f);
		FMoPlayer* Q = Go(You, 4.9f, 30, -30, 168, TEXT("tie_bag"), 0.5f);
		D.Box(On(Q, FVector(39, 0, 102), 4.9f), FVector::ZeroVector, FVector(6, 11, 17), FLinearColor(0.75f, 0.36f, 0.03f), FRotator(-30, 0, 0));
		if (H != You) { Go(H, 4.9f, 4, 118, 214, TEXT("stand_laugh")); }
		Sound(5.6f, TEXT("di_laugh"), 0.5f);
		Watch(4.9f, { FVector(44, -150, 0), FVector(60, 196, 0), FVector(-30, -150, 0), FVector(-70, 206, 0) }, FVector(-20, -20, 0), { You, H });
		Film(4.9f, true, FVector(-290, 96, 142), FVector(60, 18, 124), 52.f);
		return;
	}
	if (ChoiceId == TEXT("open"))
	{
		S.Length = 13.f;
		USceneComponent* Face = Bit(TEXT("face1"));
		const FVector Hinge(110, -118, 0);
		Grab(L, 0.f, 104, -17, -44, TEXT("write_on"), 38, 7);
		for (int32 i = 0; i < 4; ++i) { USceneComponent* G = D.AddGroup(Hut, FVector(106, -20, 100 + 5 * i)); D.AddShape(G, D.Cylinder, FVector::ZeroVector, FRotator(90, 0, 0), FVector(0.03f, 0.03f, 0.02f), DvSteel * 2.f); Show(G, 0.8f + 0.5f * i, false); }
		Sound(2.7f, TEXT("click"), 0.9f); Push(Face, 3.f, 4.3f, Hinge, Hinge, FRotator::ZeroRotator, FRotator(0, 108, 0)); Sound(3.f, TEXT("door"), 0.35f);
		Watch(0.f, { FVector(40, 150, 0), FVector(-90, 150, 0), FVector(-20, 200, 0), FVector(-130, -190, 0), FVector(-130, 200, 0) }, FVector(100, -60, 0), { L });
		Film(0.f, false, FVector(-190, -40, 150), FVector(100, -36, 114), 56.f);
		// the drinks came first: they stand on a crate already, and that machine is empty
		USceneComponent* Row = D.AddGroup(Hut, FVector(40, 98, 0)); D.Box(Row, FVector(0, 0, 32), FVector(46, 84, 58), StPlank); for (int32 i = 0; i < 12; ++i) { Bottle(Row, FVector(-13 + 13 * (i / 5), -33 + 16 * (i % 5) + 4 * (i / 5), 61), i % 3 ? FLinearColor(0.12f, 0.3f, 0.5f) : FLinearColor(0.5f, 0.1f, 0.03f)); }
		Later(Row, 5.4f); Show(TEXT("low2"), 5.4f, false); Show(TEXT("high2"), 5.4f, false);
		Show(TEXT("high1"), 6.9f, false); Show(TEXT("low1"), 9.4f, false); Show(TEXT("pack"), 6.9f, false);
		Grab(L, 5.4f, 122, -92, 24, TEXT("take_out"), 58, 8, 0.86f);
		if (H != L) { if (FMoPlayer* P = Go(H, 5.4f, -30, -168, 190, TEXT("coats"))) { D.HoldProp(P, FMoProp::Crate, 5.4f); } }
		Watch(5.4f, { FVector(80, 170, 0), FVector(-70, -120, 0), FVector(-130, -190, 0), FVector(20, 205, 0) }, FVector(60, 0, 0), { L, H });
		Film(5.4f, true, FVector(-196, 140, 150), FVector(90, -44, 112), 60.f);
		return;
	}
	// it is running, and it is full. Then it is neither
	S.Length = 13.5f;
	Go(L, 0.f, 352, 144, -92, TEXT("kneel_work"));
	if (H != L) { if (FMoPlayer* P = Go(H, 0.f, 420, 170, 214)) { D.HoldProp(P, FMoProp::Can, 0.f, 8.2f, O - FVector(0, 0, 600)); } }
	Show(TEXT("bulb"), 3.7f, false); Sound(3.6f, TEXT("click"), 0.9f);
	Film(0.f, false, FVector(470, -216, 134), FVector(330, 20, 84), 60.f);
	for (int32 i = 0; i < 3; ++i) { const float T = 5.5f + 0.45f * i; Show(Mine[2 - i], T, false); Show(*FString::Printf(TEXT("head%d"), 2 - i), T, false); Sound(T, TEXT("click"), 0.5f); }
	Watch(4.2f, { FVector(30, 40, 0), FVector(-20, 130, 0), FVector(40, 165, 0), FVector(-70, 60, 0) }, FVector(100, -90, 0), { L, H });
	Film(4.2f, false, FVector(-160, -205, 140), FVector(90, 0, 120), 68.f);
	// a book, face down on the seat. Whoever reads it has gone out for a minute
	USceneComponent* Torch = D.AddGroup(Hut, FVector(420, -150, 170)); D.AddPointLight(Torch, FVector::ZeroVector, FLinearColor(0.85f, 0.92f, 1.f), 22.f, 700.f, true); Later(Torch, 8.2f);
	if (FMoPlayer* P = Go(L, 8.2f, 398, 74, 244)) { D.HoldProp(P, FMoProp::Can, 8.2f); MoStop(*P, 8.2f); }
	if (H != L) { if (FMoPlayer* P = Go(H, 8.2f, 456, 152, 236)) { MoStop(*P, 8.2f); } }
	Film(8.2f, true, FVector(478, -236, 98), FVector(352, -6, 98), 66.f);
}

// ------------------------------------------------------------------ the pawnshop: nineteen cans, and a case with other people's things

void FWRStopD::PawnSet()
{
	Hut = Part(TEXT("hut"), Spot, Turn);
	const FLinearColor Green(0.03f, 0.065f, 0.05f), Wall(0.15f, 0.11f, 0.07f);
	D.Box(Hut, FVector(275, 0, 1), FVector(590, 610, 2), DvBoard * 0.6f);
	// the front, with a window and a door
	D.Box(Hut, FVector(-6, -225, 225), FVector(12, 150, 450), Green); D.Box(Hut, FVector(-6, -40, 225), FVector(12, 40, 450), Green); D.Box(Hut, FVector(-6, 85, 40), FVector(12, 210, 80), Green); D.Box(Hut, FVector(-6, 245, 225), FVector(12, 110, 450), Green);
	D.Box(Hut, FVector(-6, -105, 333), FVector(12, 90, 234), Green); D.Box(Hut, FVector(-6, 85, 328), FVector(12, 210, 244), Green); D.Box(Hut, FVector(-14, 85, 78), FVector(26, 222, 6), DvSnow); D.Box(Hut, FVector(-4, 85, 143), FVector(4, 4, 126), Green); D.Box(Hut, FVector(-8, 0, 458), FVector(60, 620, 22), DvSnow);
	D.Box(Hut, FVector(-16, 85, 236), FVector(5, 214, 36), StPaper * 0.5f);
	for (int32 i = 0; i < 3; ++i) { D.AddShape(Hut, D.Sphere, FVector(-52, -190 + 13 * (i - 1) * (i < 3), i == 1 ? 250 : 264), FRotator::ZeroRotator, FVector(0.19f), FLinearColor(0.5f, 0.32f, 0.05f)); } D.Box(Hut, FVector(-32, -190, 278), FVector(52, 3, 3), MoDark); // the three balls
	D.Box(Hut, FVector(48, -152, 106), FVector(92, 5, 212), Green * 1.4f); // the street door, open
	for (const float Y : { -303.f, 303.f }) { D.Box(Hut, FVector(275, Y, 225), FVector(570, 8, 450), Wall); } D.Box(Hut, FVector(566, 0, 225), FVector(8, 610, 450), Wall); D.Box(Hut, FVector(280, 0, 296), FVector(590, 610, 8), Wall * 0.6f); D.Box(Hut, FVector(275, 0, 456), FVector(560, 600, 20), DvSnow);
	// the counter, the wire over it, and the slot
	D.Box(Hut, FVector(290, 95, 42), FVector(44, 408, 84), DvBoard); D.Box(Hut, FVector(290, 95, 86), FVector(58, 410, 4), DvBoard * 1.5f);
	const FLinearColor Wire(0.2f, 0.19f, 0.16f);
	D.Box(Hut, FVector(290, -66, 96), FVector(2, 84, 16), DvBoard); D.Box(Hut, FVector(290, 162, 96), FVector(2, 276, 16), DvBoard); D.Box(Hut, FVector(290, 95, 105), FVector(3, 410, 3), Wire); D.Box(Hut, FVector(290, -108, 160), FVector(6, 6, 146), DvBoard); D.Box(Hut, FVector(290, 0, 236), FVector(6, 606, 6), DvBoard);
	USceneComponent* Net = Bit(TEXT("net"), FVector(290, -56, 105)); // the piece that will give
	for (int32 i = 0; i < 7; ++i) { D.Box(Net, FVector(0, -42 + 14 * i, 64), FVector(0.8f, 0.8f, 128), Wire); } for (int32 i = 1; i < 10; ++i) { D.Box(Net, FVector(0, 0, 13 * i), FVector(0.8f, 98, 0.8f), Wire); }
	for (int32 i = 0; i < 21; ++i) { D.Box(Hut, FVector(290, 7 + 14 * i, 169), FVector(0.8f, 0.8f, 128), Wire); } for (int32 i = 1; i < 10; ++i) { D.Box(Hut, FVector(290, 147, 105 + 13 * i), FVector(0.8f, 296, 0.8f), Wire); }
	USceneComponent* Gate = Bit(TEXT("gate"), FVector(290, -298, 0)); // and the door in it
	for (int32 i = 0; i < 14; ++i) { D.Box(Gate, FVector(0, 6 + 13.4f * i, 116), FVector(0.8f, 0.8f, 220), Wire); } for (int32 i = 0; i < 16; ++i) { D.Box(Gate, FVector(0, 93, 12 + 14 * i), FVector(0.8f, 182, 0.8f), Wire); } for (const float Y : { 3.f, 184.f }) { D.Box(Gate, FVector(0, Y, 116), FVector(5, 5, 230), DvBoard); } D.Box(Gate, FVector(0, 93, 3), FVector(5, 184, 5), DvBoard); D.Box(Gate, FVector(0, 93, 104), FVector(5, 184, 5), DvBoard);
	// nineteen cans
	for (int32 r = 0; r < 3; ++r) { D.Box(Hut, FVector(534, -96, 26 + 62 * r), FVector(44, 360, 4), DvBoard); } for (const float Y : { -278.f, 86.f }) { D.Box(Hut, FVector(534, Y, 100), FVector(44, 5, 200), DvBoard); }
	for (int32 i = 0; i < 19; ++i)
	{
		USceneComponent* G = Bit(*FString::Printf(TEXT("can%d"), i), FVector(530, -250 + 51 * (i % 7), 28 + 62 * (i / 7)), FRotator(0, 90 + 4 * (i % 3) - 4, 0));
		D.Box(G, FVector(0, 0, 17), FVector(33, 15, 34), i % 6 == 4 ? FLinearColor(0.05f, 0.09f, 0.04f) : DvCan * (0.8f + 0.1f * (i % 4))); D.Box(G, FVector(0, 0, 39), FVector(22, 2.4f, 2.4f), DvCan); for (const float X : { -10.f, 10.f }) { D.Box(G, FVector(X, 0, 36), FVector(2.4f, 2.4f, 6), DvCan); }
	}
	// the case: a ring, a watch, a medal, each with its slip of paper
	USceneComponent* Case = Bit(TEXT("case"), FVector(470, 214, 0));
	D.Box(Case, FVector(0, 0, 40), FVector(66, 150, 80), DvBoard * 0.8f); D.Box(Case, FVector(4, 0, 86), FVector(56, 142, 4), FLinearColor(0.09f, 0.012f, 0.02f), FRotator(10, 0, 0)); for (const float X : { -32.f, 32.f }) { for (const float Y : { -74.f, 74.f }) { D.Box(Case, FVector(X, Y, 101), FVector(2.4f, 2.4f, 44), DvWax * 0.6f); } D.Box(Case, FVector(X, 0, 123), FVector(2.4f, 150, 2.4f), DvWax * 0.6f); }
	for (int32 i = 0; i < 21; ++i)
	{
		const FVector P(-16 + 17 * (i / 7), -60 + 20 * (i % 7), 86 + 3.f * (i / 7)); const FLinearColor Gold = i % 3 ? FLinearColor(0.7f, 0.45f, 0.1f) : FLinearColor(0.6f, 0.6f, 0.62f);
		D.Box(Case, P + FVector(-6, 0, 0.6f), FVector(5, 9, 0.5f), StPaper * 1.2f, FRotator(10, 5 * (i % 3), 0));
		if (i % 4 == 1) { D.AddShape(Case, D.Cylinder, P + FVector(2, 0, 2), FRotator(10, 0, 0), FVector(0.055f, 0.055f, 0.015f), Gold); D.Box(Case, P + FVector(2, 0, 1.4f), FVector(2, 15, 0.7f), StPlank, FRotator(10, 0, 0)); } else { D.AddShape(Case, D.Sphere, P + FVector(2, 0, 3), FRotator::ZeroRotator, FVector(0.032f, 0.032f, 0.032f), Gold, false, false); }
	}
	Candle(FVector(286, 150, 88), 17, 9.f, true); Candle(FVector(294, 163, 88), 9); Candle(FVector(534, -20, 152), 14); Candle(FVector(440, 292 - 34, 124), 12, 7.f); Candle(FVector(530, 60, 152), 20, 12.f);
	for (int32 i = 0; i < 4; ++i) { D.Box(Hut, FVector(60 + 30 * i, 282, 100), FVector(24, 30, 4), DvBoard); Candle(FVector(60 + 30 * i, 280, 102), 10 + 5 * (i % 3), i == 1 ? 11.f : 0.f); }
	for (int32 i = 0; i < 3; ++i) { Candle(FVector(-4, 20 + 62 * i, 81), 14 + 6 * (i % 2), i == 1 ? 7.f : 0.f); } // in the window
	Candle(FVector(270, -290, 114), 14, 6.f); D.Box(Hut, FVector(270, -290, 112), FVector(26, 24, 4), DvBoard);
	D.AddPointLight(Hut, FVector(-330, -160, 380), FLinearColor(0.58f, 0.7f, 1.f), 16.f, 1300.f, true);
}

void FWRStopD::Pawn(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead(), H = Other(), He(TEXT("pawn"));
	FMoPlayer* Man = M.Player(He); USceneComponent* Gate = Bit(TEXT("gate")); USceneComponent* Net = Bit(TEXT("net"));
	if (!Man || !Gate || !Net) { return; }
	Man->Keys.Reset();
	const auto Ajar = [&](float T) { const FVector A(290, -298, 0); Push(Gate, T - 0.01f, T, A, A, FRotator::ZeroRotator, FRotator(0, -84, 0)); };
	const auto Gone = [&](int32 i, float T) { Show(Bit(FString::Printf(TEXT("can%d"), i)), T, false); };
	const auto CanAt = [&](const FVector& P, float Yaw) { USceneComponent* G = D.AddGroup(Hut, P, FRotator(0, Yaw, 0)); D.Box(G, FVector(0, 0, 17), FVector(33, 15, 34), DvCan); D.Box(G, FVector(0, 0, 39), FVector(22, 2.4f, 2.4f), DvCan); for (const float X : { -10.f, 10.f }) { D.Box(G, FVector(X, 0, 36), FVector(2.4f, 2.4f, 6), DvCan); } return G; };
	if (ChoiceId == TEXT("ring"))
	{
		S.Length = 14.f;
		// laid down on this side of the wire, picked up on the other
		USceneComponent* Ring1 = D.AddGroup(Hut, FVector(268, 0, 89)); D.AddShape(Ring1, D.Cylinder, FVector(0, 0, 0.5f), FRotator(12, 0, 0), FVector(0.045f, 0.045f, 0.012f), FLinearColor(1.f, 0.62f, 0.14f)); D.AddShape(Ring1, D.Sphere, FVector(-2, 0, 1.6f), FRotator::ZeroRotator, FVector(0.013f), FLinearColor(1.f, 0.95f, 0.8f) * 3.f, true, false);
		if (FMoPlayer* P = Grab(L, 0.f, 262, 0, 0, TEXT("lay_place"), 53, 12, 0.7f)) { MoStop(*P, 3.4f); }
		Small(Ring1, 1.7f, true); Push(Ring1, 1.8f, 2.5f, FVector(268, 0, 89), FVector(306, 0, 89));
		if (FMoPlayer* P = Grab(He, 0.f, 308, 0, 180, TEXT("lay_place"), 53, 12, 0.7f)) { P->Keys.Last().T = 2.4f; P->Keys.Last().In = 0.4f; } Show(Ring1, 4.1f, false);
		Watch(0.f, { FVector(110, -70, 0), FVector(120, 50, 0), FVector(60, -10, 0), FVector(50, 100, 0), FVector(40, 50, 0) }, FVector(290, 0, 0), { L });
		Film(0.f, false, FVector(196, 196, 164), FVector(284, -8, 120), 66.f);
		// three cans, by the door
		Ajar(5.6f); for (int32 i = 4; i < 7; ++i) { Gone(i, 5.6f); }
		Later(CanAt(FVector(214, -246, 0), 12), 5.6f); Later(CanAt(FVector(222, -204, 0), -8), 5.6f);
		Grab(He, 5.6f, 226, -164, 180, TEXT("set_can"), 26, 26); D.HoldProp(Man, FMoProp::Can, 5.6f, 7.4f, Rm(226, -164, 41), Yw(4)); Sound(7.4f, TEXT("mo_pat"), 0.5f);
		if (FMoPlayer* P = Go(L, 5.6f, 128, -150, 34)) { MoStop(*P, 5.6f); }
		// and then he has to look at it again, against the candle
		MoFace(*Man, 9.2f, Yw(-142), 1.f); MoAct(M, *Man, 9.7f, TEXT("pawn_look"), true, 0.4f);
		USceneComponent* Held1 = On(Man, FVector(42, 10, 154), 10.4f);
		for (int32 i = 0; i < 12; ++i) { const float A = FMath::DegreesToRadians(30.f * i); D.Box(Held1, FVector(2.6f * FMath::Cos(A), 0, 2.6f * FMath::Sin(A)), FVector(1.5f, 1, 0.8f), FLinearColor(1.f, 0.62f, 0.14f) * 1.5f, FRotator(30.f * i + 90, 0, 0), true); } D.AddShape(Held1, D.Sphere, FVector(0, 0, 3.6f), FRotator::ZeroRotator, FVector(0.018f), FLinearColor(1.f, 0.95f, 0.8f) * 6.f, true, false);
		Watch(5.6f, { FVector(236, 90, 0), FVector(180, 180, 0), FVector(110, 200, 0), FVector(240, 130, 0) }, FVector(230, -170, 0), { L });
		Film(5.6f, true, FVector(24, 112, 142), FVector(208, -164, 115), 58.f);
		return;
	}
	if (ChoiceId == TEXT("trade"))
	{
		const bool bWool = Text.Contains(TEXT("wool"));
		S.Length = 13.f;
		USceneComponent* Dose = D.AddGroup(Hut, FVector(268, 0, 88)); for (int32 i = 0; i < 2; ++i) { D.AddShape(Dose, D.Cylinder, FVector(2 * i, -5 + 9 * i, 4.5f), FRotator::ZeroRotator, FVector(0.05f, 0.05f, 0.09f), FLinearColor(0.7f, 0.68f, 0.6f)); D.AddShape(Dose, D.Cylinder, FVector(2 * i, -5 + 9 * i, 10), FRotator::ZeroRotator, FVector(0.052f, 0.052f, 0.02f), FLinearColor(0.35f, 0.02f, 0.015f)); }
		if (FMoPlayer* P = Grab(You, 0.f, 262, 0, 0, TEXT("lay_place"), 53, 12, 0.7f)) { MoStop(*P, 3.4f); }
		Small(Dose, 1.7f, true); Push(Dose, 1.8f, 2.5f, FVector(268, 0, 88), FVector(306, 0, 88)); Show(Dose, 4.1f, false);
		if (FMoPlayer* P = Grab(He, 0.f, 308, 0, 180, TEXT("lay_place"), 53, 12, 0.7f)) { P->Keys.Last().T = 2.4f; P->Keys.Last().In = 0.4f; }
		// the big flashlight stands there too. Nobody touches it
		USceneComponent* Big = D.AddGroup(Hut, FVector(272, 46, 88)); D.AddShape(Big, D.Cylinder, FVector(0, 0, 13), FRotator::ZeroRotator, FVector(0.055f, 0.055f, 0.26f), MoDark); D.AddShape(Big, D.Cylinder, FVector(0, 0, 29), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.08f), DvSteel); D.AddShape(Big, D.Cylinder, FVector(0, 0, 33.4f), FRotator::ZeroRotator, FVector(0.085f, 0.085f, 0.006f), FLinearColor(0.3f, 0.3f, 0.28f));
		Watch(0.f, { FVector(130, -90, 0), FVector(140, 110, 0), FVector(70, -30, 0), FVector(80, 60, 0), FVector(60, 180, 0) }, FVector(290, 0, 0), { You });
		Film(0.f, false, FVector(326, 152, 150), FVector(284, -12, 118), 68.f);
		Ajar(5.4f);
		if (bWool)
		{
			FMoPlayer* P = Go(You, 5.4f, 176, -150, 40, TEXT("coats"));
			USceneComponent* Wool = On(P, FVector(37, 0, 108), 7.6f); const FLinearColor Cloth[2] = { FLinearColor(0.3f, 0.05f, 0.035f), FLinearColor(0.1f, 0.13f, 0.2f) };
			USceneComponent* Same = D.AddGroup(Man->Fig.Get(), FVector(37, 0, 108)); Small(Same, 5.4f, true); Small(Same, 7.6f, false);
			for (USceneComponent* G : { Wool, Same }) { for (int32 i = 0; i < 4; ++i) { D.Box(G, FVector(0, 0, 5 + 9 * i), FVector(30, 46 - i, 8), Cloth[i / 2] * (1.f + 0.25f * (i % 2)), FRotator(2 * (i % 2), 3 * i - 4, 0)); D.AddShape(G, D.Cylinder, FVector(-15, 0, 5 + 9 * i), FRotator(0, 0, 90), FVector(0.085f, 0.085f, 0.45f), Cloth[i / 2] * (1.f + 0.25f * (i % 2))); } }
			// from arm to arm, and his are empty
			Go(He, 5.4f, 236, -100, 220, TEXT("coats")); MoStop(*Man, 7.7f);
			Watch(5.4f, { FVector(140, 190, 0), FVector(214, 110, 0), FVector(120, 230, 0), FVector(200, 220, 0) }, FVector(200, -120, 0), { You });
			Film(5.4f, true, FVector(24, 160, 146), FVector(212, -120, 122), 54.f);
			return;
		}
		Gone(5, 5.4f); Gone(6, 5.4f);
		if (FMoPlayer* P = Go(You, 5.4f, 168, -206, 6, TEXT("hall_give"))) { D.HoldProp(P, FMoProp::Can, 7.6f); }
		Go(He, 5.4f, 246, -196, 186, TEXT("hall_give")); D.HoldProp(Man, FMoProp::Can, 5.4f, 7.6f, O - FVector(0, 0, 600)); MoStop(*Man, 7.9f);
		USceneComponent* First = CanAt(FVector(160, -262, 0), 20); Later(First, 5.4f);
		Watch(5.4f, { FVector(60, 40, 0), FVector(232, 60, 0), FVector(50, -40, 0), FVector(240, 140, 0) }, FVector(200, -200, 0), { You });
		Film(5.4f, true, FVector(130, 128, 144), FVector(206, -200, 118), 62.f);
		return;
	}
	if (ChoiceId == TEXT("haggle"))
	{
		S.Length = 14.f;
		// he looks at them, and they look at him
		Go(He, 0.f, 344, 4, 176); MoFace(*Man, 2.f, Yw(190), 1.4f);
		Go(L, 0.f, 222, 6, 0, TEXT("open_hands"));
		Watch(0.f, { FVector(130, -80, 0), FVector(150, 100, 0), FVector(80, 20, 0), FVector(70, 160, 0), FVector(60, -60, 0) }, FVector(290, 0, 0), { L });
		Film(0.f, false, FVector(226, 62, 152), FVector(344, -4, 154), 54.f);
		if (FMoPlayer* P = D.BorrowPlayer(L)) { MoStop(*P, 5.4f); }
		Film(3.6f, false, FVector(372, -76, 152), FVector(222, 16, 146), 58.f);
		// two cans walk out, and his hand is on the wire
		Gone(5, 7.2f); Gone(6, 7.2f);
		if (FMoPlayer* P = Grab(He, 7.2f, 288, 14, 180, TEXT("palm_high"), 48, 16)) { P->Keys.Last().T = 9.2f; P->Keys.Last().In = 0.3f; }
		const auto Off = [&](const FString& Who, float R0, float R1, float T) { if (FMoPlayer* P = Go(Who, 7.2f, 236, R0, 200)) { D.HoldProp(P, FMoProp::Can, 7.2f); MoGo(*P, T, { MoFlat(Rm(180, R1)) }, 72.f); } };
		Off(L, -48, -58, 7.4f); if (H != L) { Off(H, 86, 104, 8.f); } else { USceneComponent* G = CanAt(FVector::ZeroVector, 0); if (FMoPlayer* P = D.BorrowPlayer(L)) { G->AttachToComponent(P->Fig.Get(), FAttachmentTransformRules::KeepRelativeTransform); G->SetRelativeLocation(FVector(4, -28, 46)); } Later(G, 7.2f); } // one in each hand
		Watch(7.2f, { FVector(120, 200, 0), FVector(180, -170, 0), FVector(190, 210, 0), FVector(120, -210, 0) }, FVector(20, 0, 0), { L, H });
		Film(7.2f, true, FVector(-130, 40, 150), FVector(280, 10, 104), 58.f);
		return;
	}
	// round the wire. It is the only rule he has
	S.Length = 14.f;
	Go(He, 0.f, 384, 40, 196, TEXT("open_hands"));
	if (FMoPlayer* P = Grab(You, 0.f, 290, -56, 0, TEXT("pawn_bend"), 58, 0)) { P->Keys.Last().T = 0.f; }
	Push(Net, 1.4f, 2.6f, FVector(290, -56, 105), FVector(290, -56, 105), FRotator::ZeroRotator, FRotator(44, 0, 0)); Sound(1.6f, TEXT("crash"), 0.3f);
	Watch(0.f, { FVector(170, 60, 0), FVector(140, -160, 0), FVector(100, 0, 0), FVector(80, 130, 0), FVector(90, -90, 0) }, FVector(290, -40, 0), { You });
	Film(0.f, false, FVector(470, -160, 152), FVector(286, -36, 138), 58.f);
	// he does not stand in front of the gas
	Ajar(5.f);
	Go(He, 5.f, 446, 118, -98, TEXT("open_hands"));
	for (int32 i = 0; i < 4; ++i) { Gone(i < 2 ? 17 + i : 10 + i, i < 2 ? 5.f : 6.4f + 1.5f * (i - 2)); }
	if (FMoPlayer* P = Go(You, 5.f, 470, -66, 12, TEXT("pull_down"), 0.62f)) { MoStop(*P, 8.4f); }
	if (L != You) { if (FMoPlayer* P = Go(L, 5.f, 366, 196, 200)) { D.HoldProp(P, FMoProp::Can, 5.f); MoStop(*P, 5.f); MoFace(*P, 6.6f, Yw(262), 1.f); } }
	Watch(5.f, { FVector(214, -190, 0), FVector(200, 60, 0), FVector(170, -110, 0), FVector(180, 130, 0) }, FVector(446, 118, 0), { You, L });
	Film(5.f, false, FVector(336, -232, 152), FVector(450, 54, 122), 64.f);
	// they have gone, and he still stands there. There is a gap on the shelf, and nothing is missing from the case
	Watch(8.8f, { FVector(200, -90, 0), FVector(150, -150, 0), FVector(180, 10, 0), FVector(110, -60, 0), FVector(120, 60, 0), FVector(60, -20, 0) }, FVector(0, -105, 0));
	D.HoldProp(D.BorrowPlayer(You), FMoProp::Can, 8.8f);
	Film(8.8f, true, FVector(334, -150, 146), FVector(466, 122, 114), 56.f);
}

// ------------------------------------------------------------------ the church porch: one a minute, so that they can find the town

void FWRStopD::BellSet()
{
	Hut = Part(TEXT("hut"), Spot, Turn);
	const FLinearColor White(0.36f, 0.36f, 0.34f), Inside(0.2f, 0.17f, 0.12f);
	D.Box(Hut, FVector(240, 0, 1), FVector(510, 520, 2), DvBoard * 0.7f);
	for (const float Y : { -167.f, 167.f }) { D.Box(Hut, FVector(-6, Y, 230), FVector(12, 184, 460), White); } D.Box(Hut, FVector(-6, 0, 346), FVector(12, 150, 228), White); D.Box(Hut, FVector(-13, 0, 238), FVector(4, 172, 10), White * 1.3f); for (const float Y : { -80.f, 80.f }) { D.Box(Hut, FVector(-13, Y, 118), FVector(4, 10, 236), White * 1.3f); }
	for (const float Y : { -176.f, 176.f }) { D.Box(Hut, FVector(-13, Y, 190), FVector(4, 46, 150), DvSoot); D.AddShape(Hut, D.Cylinder, FVector(-13, Y, 265), FRotator(90, 0, 0), FVector(0.46f, 0.46f, 0.04f), DvSoot); D.Box(Hut, FVector(-16, Y, 112), FVector(10, 60, 6), DvSnow); } D.AddShape(Hut, D.Cylinder, FVector(-13, 0, 330), FRotator(90, 0, 0), FVector(0.8f, 0.8f, 0.04f), DvSoot);
	for (const float Y : { -1.f, 1.f }) { D.Box(Hut, FVector(240, Y * 140, 520), FVector(560, 330, 14), DvSnow, FRotator(0, 0, Y * 28.f)); }
	D.Box(Hut, FVector(130, 0, 640), FVector(240, 240, 420), White); D.AddShape(Hut, D.Cone, FVector(130, 0, 1010), FRotator::ZeroRotator, FVector(3.2f, 3.2f, 3.4f), FLinearColor(0.1f, 0.11f, 0.12f)); D.Box(Hut, FVector(8, 0, 760), FVector(4, 110, 120), DvSoot);
	for (const float Y : { -78.f, 78.f }) { D.Box(Hut, FVector(Y < 0 ? 40 : 36, Y, 115), FVector(76, 5, 228), FLinearColor(0.12f, 0.03f, 0.02f)); } // both leaves of the door, open
	for (const float Y : { -252.f, 252.f }) { D.Box(Hut, FVector(240, Y, 200), FVector(490, 8, 400), Inside); } D.Box(Hut, FVector(486, 0, 200), FVector(8, 510, 400), Inside); D.Box(Hut, FVector(240, 0, 334), FVector(490, 510, 8), Inside * 0.7f); D.Box(Hut, FVector(250, 0, 329), FVector(30, 30, 3), DvSoot);
	// the rope: marked where it is held, so that it can be seen to move
	USceneComponent* Rope = Bit(TEXT("rope"), FVector(250, 0, 0));
	D.AddShape(Rope, D.Cylinder, FVector(0, 0, 220), FRotator::ZeroRotator, FVector(0.036f, 0.036f, 4.1f), FLinearColor(0.32f, 0.24f, 0.13f)); for (int32 i = 0; i < 5; ++i) { D.AddShape(Rope, D.Cylinder, FVector(0, 0, 204 + 11 * i), FRotator::ZeroRotator, FVector(0.058f, 0.058f, 0.055f), i % 2 ? FLinearColor(0.5f, 0.45f, 0.35f) : FLinearColor(0.3f, 0.04f, 0.03f)); }
	for (int32 i = 0; i < 10; ++i) { D.AddShape(Hut, D.Sphere, FVector(250 + 20 * FMath::Cos(i * 0.63f), 20 * FMath::Sin(i * 0.63f), 4), FRotator(0, 36 * i + 90, 0), FVector(0.17f, 0.045f, 0.045f), FLinearColor(0.32f, 0.24f, 0.13f)); }
	// the pantry behind him, in two halves
	for (int32 r = 0; r < 3; ++r) { D.Box(Hut, FVector(456, -90, 60 + 44 * r), FVector(40, 300, 4), DvBoard); } for (const float Y : { -240.f, -90.f, 60.f }) { D.Box(Hut, FVector(456, Y, 90), FVector(40, 5, 180), DvBoard); }
	for (int32 h = 0; h < 2; ++h)
	{
		USceneComponent* Half = Bit(h ? TEXT("shelfb") : TEXT("shelfa"), FVector::ZeroVector);
		for (int32 r = 0; r < 3; ++r) { for (int32 k = 0; k < 7; ++k) { const FVector P(446, -226 + 150 * h + 20 * k, 62 + 44 * r); if ((k + r) % 3 == 2) { Bottle(Half, P, FLinearColor(0.2f, 0.32f, 0.42f), 28); } else if ((k + r) % 3 == 1) { Tin(Half, P + FVector(0, 0, 6), k + r, true); } else { Jar(Half, P, k + r); } } }
	}
	// a table with a lamp, and coffee cans under it
	D.Box(Hut, FVector(180, -196, 74), FVector(130, 80, 4), DvBoard * 1.3f); for (const float X : { 122.f, 238.f }) { for (const float Y : { -164.f, -228.f }) { D.Box(Hut, FVector(X, Y, 36), FVector(6, 6, 72), DvBoard); } }
	USceneComponent* Tins = Bit(TEXT("tins"), FVector(196, -186, 2)); for (int32 i = 0; i < 4; ++i) { D.AddShape(Tins, D.Cylinder, FVector(-33 + 22 * i, 6 * (i % 2), 10), FRotator::ZeroRotator, FVector(0.18f, 0.18f, 0.2f), i % 2 ? FLinearColor(0.36f, 0.03f, 0.02f) : FLinearColor(0.05f, 0.12f, 0.24f)); D.AddShape(Tins, D.Cylinder, FVector(-33 + 22 * i, 6 * (i % 2), 20.6f), FRotator::ZeroRotator, FVector(0.185f, 0.185f, 0.014f), StPaper); }
	D.AddShape(Hut, D.Cylinder, FVector(130, -212, 82), FRotator::ZeroRotator, FVector(0.13f, 0.13f, 0.12f), DvSteel); D.AddShape(Hut, D.Cylinder, FVector(130, -212, 97), FRotator::ZeroRotator, FVector(0.07f, 0.07f, 0.17f), MoWarm * 5.f, true, false); D.AddPointLight(Hut, FVector(136, -196, 128), MoWarm, 17.f, 900.f, true);
	// a pew along the other wall
	D.Box(Hut, FVector(300, 196, 42), FVector(210, 44, 5), DvBoard); D.Box(Hut, FVector(300, 221, 70), FVector(210, 5, 74), DvBoard); for (const float X : { 196.f, 404.f }) { D.Box(Hut, FVector(X, 200, 40), FVector(6, 50, 80), DvBoard); }
	D.AddShape(Hut, D.Sphere, FVector(400, 120, 246), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.13f), MoWarm * 8.f, true, false); D.Box(Hut, FVector(400, 120, 292), FVector(1.2f, 1.2f, 78), MoDark); D.AddPointLight(Hut, FVector(394, 114, 226), MoWarm, 15.f, 900.f, true);
	D.AddPointLight(Hut, FVector(-300, -190, 360), FLinearColor(0.58f, 0.7f, 1.f), 18.f, 1400.f, true);
	for (int32 i = 0; i < 6; ++i) { D.AddShape(Hut, D.Sphere, FVector(6 + 14 * (i % 3), -60 + 24 * i, 1), FRotator(0, 30 * i, 0), FVector(0.5f, 0.36f, 0.05f), DvSnow); }
	D.AddPointLight(Hut, FVector(130, 40, 262), MoWarm, 8.f, 520.f, false); // so that whoever faces the door has a face // what comes in as long as the door is open
}

void FWRStopD::Peal(const TArray<float>& Pulls, bool bAlone, float From)
{
	AWRDirector* Dir = &D;
	const FMoMove Haul = M.Find(TEXT("bell_haul")); const FMoMove Run = M.Find(TEXT("run"));
	TWeakObjectPtr<USceneComponent> Rope = Bit(TEXT("rope")), Crank = Bit(TEXT("crank"));
	TWeakObjectPtr<USceneComponent> Rag[2] = { Bit(TEXT("ragr")), Bit(TEXT("ragl")) };
	const FVector Home = Rm(250, 0);
	const float End = S.Length;
	const auto Move = [Dir, Haul, Run, Rope, Crank, Rag0 = Rag[0], Rag1 = Rag[1], Home, Pulls, bAlone, From](float T)
	{
		double Down = 0.;
		if (bAlone) { if (T > From) { const float A = (T - From) * 2.f * PI / 2.6f; Down = -20. * (1. - FMath::Cos(A)); if (Crank.IsValid()) { Crank->SetRelativeRotation(FRotator(FMath::RadiansToDegrees(A), 0, 0)); } } }
		else { for (const float P : Pulls) { const float U = T - P; if (Haul.IsValid() && U > 0.7f && U < 2.5f) { Down = FMath::Min(0., Haul->At(FWRMove::HandR, U).Z - 188.); } } }
		if (Rope.IsValid()) { Rope->SetWorldLocation(Home + FVector(0, 0, Down)); }
		FMoPlayer* Man = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("ringer")) : nullptr;
		if (!Man) { return; }
		// where his hands are
		FVector2D Pos; float Yaw, Gone; FWRMoveState St;
		MoStateAt(*Man, T, Run, Pos, Yaw, Gone, St);
		for (int32 i = 0; i < 2; ++i)
		{
			USceneComponent* G = i ? Rag1.Get() : Rag0.Get(); if (!G) { continue; }
			FVector P(i ? 23 : -23, 8, 90);
			if (St.Move.IsValid()) { FVector Q = St.Move->At((i == 1) != St.bMirror ? FWRMove::HandL : FWRMove::HandR, St.MoveTime); if (St.bMirror) { Q.X = -Q.X; } P = P + (Q - P) * St.MoveWeight; }
			G->SetRelativeLocation(FVector(P.Y, -P.X, P.Z));
		}
	};
	S.Tick = Move;
	MoCue(S, End - 0.001f, [Move, End, bAlone, From]() { Move(bAlone ? From + 2.6f * (float)FMath::FloorToInt32((End - From) / 2.6f) : End); });
	if (bAlone) { for (float T = From + 1.3f; T < End - 0.5f; T += 2.6f) { Sound(T, TEXT("diner_bell"), 0.4f); } } else { for (const float P : Pulls) { Sound(P + 1.6f, TEXT("diner_bell"), 0.75f); } }
}

void FWRStopD::Bell(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead(), H = Other(), He(TEXT("ringer"));
	FMoPlayer* Man = M.Player(He);
	USceneComponent* RagR = Bit(TEXT("ragr")); USceneComponent* RagL = Bit(TEXT("ragl"));
	if (!Man || !RagR || !RagL || !Bit(TEXT("rope"))) { return; }
	Man->Keys.Reset();
	const auto Pull = [&](FMoPlayer* P, float T) { if (P) { MoAct(M, *P, T, TEXT("bell_haul"), true, 0.f); MoAct(M, *P, T + 3.2f, TEXT("bell_wait"), true, 0.f); } };
	if (ChoiceId == TEXT("help"))
	{
		S.Length = 14.5f;
		// other hands on it, over his. Then his come off, one at a time
		Go(He, 0.f, 280, 0, 180, TEXT("bell_wait")); MoStop(*Man, 3.1f); MoFace(*Man, 3.6f, Yw(118), 1.2f);
		if (FMoPlayer* P = Go(L, 0.f, 221, 0, 0)) { MoAct(M, *P, 1.2f, TEXT("bell_wait"), true, 0.8f); }
		Watch(0.f, { FVector(60, 40, 0), FVector(90, 120, 0), FVector(30, -20, 0), FVector(150, 160, 0), FVector(130, 90, 0) }, FVector(250, 0, 0), { L });
		Film(0.f, false, FVector(244, -222, 150), FVector(250, 4, 136), 58.f);
		Dark(5.8f, 0.7f);
		Go(He, 5.8f, 318, 194, -84, TEXT("kid_sleep"));
		FMoPlayer* P = Go(L, 5.8f, 221, 0, 0, TEXT("bell_wait")); Pull(P, 7.4f);
		Peal({ 7.4f });
		if (L != You) { Go(You, 5.8f, 206, 128, 40, TEXT("kid_cold")); }
		Watch(5.8f, { FVector(120, 90, 0), FVector(50, 52, 0), FVector(150, 150, 0), FVector(130, 200, 0) }, FVector(300, 160, 0), { L, You });
		Film(5.8f, true, FVector(464, 22, 140), FVector(240, 96, 108), 76.f);
		return;
	}
	if (ChoiceId == TEXT("treat"))
	{
		S.Length = 15.f;
		const auto White1 = [&](const TCHAR* Old, const TCHAR* New, float T) { Small(Bit(Old), T, false); Small(Bit(New), T, true); };
		FMoPlayer* P = Go(You, 0.f, 189, -20, 0, TEXT("tie_bag"));
		USceneComponent* Roll = On(P, FVector(38, -6, 104), 0.f); D.AddShape(Roll, D.Cylinder, FVector::ZeroVector, FRotator(0, 0, 90), FVector(0.07f, 0.07f, 0.06f), FLinearColor(0.75f, 0.73f, 0.68f));
		Small(Roll, 5.2f, false); White1(TEXT("oldr"), TEXT("newr"), 3.4f); White1(TEXT("oldl"), TEXT("newl"), 11.6f);
		Go(He, 0.f, 280, 0, 180, TEXT("bell_give"));
		Watch(0.f, { FVector(110, 70, 0), FVector(70, -20, 0), FVector(150, 150, 0), FVector(50, 60, 0), FVector(90, 170, 0) }, FVector(250, 0, 0), { You });
		Film(0.f, false, FVector(206, -226, 142), FVector(236, -8, 128), 56.f);
		// one ring. Then the other hand
		Go(He, 5.2f, 280, 0, 180, TEXT("bell_wait")); Pull(Man, 5.8f); MoAct(M, *Man, 9.2f, TEXT("bell_give"), true, 0.5f, 1.f, true);
		Peal({ 5.8f });
		if (P) { Go(You, 5.2f, 184, 20, 0); MoAct(M, *P, 9.4f, TEXT("tie_bag"), true, 0.5f); }
		if (USceneComponent* G = Bit(TEXT("tins"))) { Push(G, 8.f, 8.9f, FVector(196, -186, 2), FVector(196, -186, 77)); }
		if (L != You) { if (FMoPlayer* Q = Go(L, 5.2f, 282, -186, 180)) { MoAct(M, *Q, 6.6f, TEXT("pick_up"), true, 0.3f); MoGo(*Q, 9.8f, { MoFlat(Rm(392, -140)) }, 70.f); } }
		Watch(5.2f, { FVector(80, -110, 0), FVector(60, -30, 0), FVector(410, 60, 0), FVector(420, 120, 0) }, FVector(250, 0, 0), { You, L });
		Film(5.2f, true, FVector(236, 236, 152), FVector(230, -50, 124), 74.f);
		return;
	}
	if (ChoiceId == TEXT("rig"))
	{
		S.Length = 14.5f;
		// a wiper motor, a car battery and a belt
		USceneComponent* Rig = D.AddGroup(Hut, FVector(250, 34, 0));
		D.Box(Rig, FVector(0, 24, 26), FVector(44, 60, 48), StPlank); D.Box(Rig, FVector(4, 36, 60), FVector(20, 28, 20), MoDark); for (const float Y : { 28.f, 44.f }) { D.AddShape(Rig, D.Cylinder, FVector(4, Y, 71), FRotator::ZeroRotator, FVector(0.03f, 0.03f, 0.03f), Y < 30 ? StRed : DvSteel); } D.AddShape(Rig, D.Cylinder, FVector(0, 8, 60), FRotator(0, 0, 90), FVector(0.13f, 0.13f, 0.16f), DvSteel);
		USceneComponent* Crank = Bit(TEXT("crank"), FVector(0, -4, 60), FRotator::ZeroRotator, Rig); D.Box(Crank, FVector(0, 0, 9), FVector(5, 3, 24), DvSteel * 2.f); D.AddShape(Crank, D.Sphere, FVector(0, -2, 19), FRotator::ZeroRotator, FVector(0.05f), StRed);
		for (int32 i = 0; i < 2; ++i) { D.AddShape(Rig, D.Cylinder, FVector(-6 + 9 * i, 20, 72 - 3 * i), FRotator(0, 20 * i, 84), FVector(0.012f, 0.012f, 0.26f), i ? StRed : MoDark); }
		USceneComponent* Belt = D.AddGroup(Bit(TEXT("rope")), FVector::ZeroVector); D.Box(Belt, FVector(0, 15, 90), FVector(4, 1.2f, 40), MoDark, FRotator(0, 0, -46)); D.Box(Belt, FVector(0, 0, 104), FVector(6, 6, 7), MoDark);
		if (FMoPlayer* P = Go(L, 0.f, 252, 106, -90, TEXT("kneel_work"))) { MoStop(*P, 3.2f); }
		Go(He, 0.f, 280, 0, 180, TEXT("bell_wait"));
		Peal({}, true, 3.4f); Sound(3.3f, TEXT("click"), 0.8f);
		Watch(0.f, { FVector(110, 60, 0), FVector(90, 140, 0), FVector(60, -20, 0), FVector(150, 190, 0), FVector(50, 100, 0) }, FVector(250, 30, 0), { L });
		Film(0.f, false, FVector(140, -78, 128), FVector(256, 48, 88), 62.f);
		// it goes up and down by itself. His hands do not believe it
		Go(He, 6.4f, 348, 14, 176, TEXT("bell_let"));
		Go(L, 6.4f, 366, 112, 262, TEXT("hall_give"), 0.8f);
		if (L != You) { if (FMoPlayer* P = Go(You, 6.4f, 290, -126, 40)) { MoStop(*P, 6.4f); } }
		Watch(6.4f, { FVector(388, -150, 0), FVector(410, -70, 0), FVector(20, -40, 0), FVector(30, -110, 0) }, FVector(320, 0, 0), { L, You });
		Film(6.4f, true, FVector(56, 104, 100), FVector(330, 6, 112), 72.f);
		return;
	}
	// he can say what he likes. He cannot let go
	S.Length = 13.5f;
	Go(He, 0.f, 280, 0, 180, TEXT("bell_wait")); Pull(Man, 0.5f);
	Show(TEXT("shelfa"), 3.4f, false); Show(TEXT("shelfb"), 6.f, false);
	if (FMoPlayer* P = Go(You, 0.f, 396, -152, 0, TEXT("take_out"), 0.8f)) { D.HoldProp(P, FMoProp::Bag, 6.f); }
	if (L != You) { if (FMoPlayer* P = Go(L, 0.f, 376, -70, 170, TEXT("coats"))) { D.HoldProp(P, FMoProp::Crate, 0.f); } }
	Watch(0.f, { FVector(50, 120, 0), FVector(-60, 30, 0), FVector(90, 160, 0), FVector(-90, -40, 0) }, FVector(300, 0, 0), { L, You });
	Film(0.f, false, FVector(84, -134, 150), FVector(400, -20, 124), 66.f);
	// out past him. The shelves are bare, and it does not miss
	Go(He, 6.f, 280, 0, 180, TEXT("bell_wait")); Pull(Man, 7.8f); Peal({ 0.5f, 7.8f });
	const auto Out1 = [&](const FString& Who, double R0, double R1, float T) { if (FMoPlayer* P = Go(Who, 6.f, 196, R0, 180)) { MoGo(*P, T, { MoFlat(Rm(24, R1)), MoFlat(Rm(-26, R1 - 18)), MoFlat(Rm(-60, -230)), MoFlat(Rm(-120, -420)) }, 84.f); } };
	Out1(You, -66, -38, 6.1f);
	if (L != You) { if (FMoPlayer* P = Go(L, 6.f, 60, 48, 172, TEXT("coats"))) { (void)P; } }
	Watch(6.f, { FVector(-60, 150, 0), FVector(-110, 210, 0), FVector(-170, 250, 0), FVector(-50, 230, 0) }, FVector(100, 0, 0), { L, You });
	Film(6.f, true, FVector(-270, 26, 146), FVector(200, -8, 124), 40.f);
}

// ------------------------------------------------------------------ the bank: two feet of steel on a slope

void FWRStopD::VaultSet()
{
	Hut = Part(TEXT("hut"), Spot, Turn);
	const FLinearColor Stone(0.24f, 0.23f, 0.2f), Marble(0.3f, 0.29f, 0.27f), Brass(0.42f, 0.28f, 0.08f);
	D.Box(Hut, FVector(390, 0, 1), FVector(800, 600, 2), Marble * 0.6f); for (int32 i = 0; i < 4; ++i) { D.Box(Hut, FVector(50 + 100 * i, 0, 2.1f), FVector(2, 600, 0.3f), MoDark); D.Box(Hut, FVector(200, -240 + 120 * i, 2.1f), FVector(400, 2, 0.3f), MoDark); }
	for (const float Y : { -190.f, 190.f }) { D.Box(Hut, FVector(-10, Y, 240), FVector(20, 230, 480), Stone); D.AddShape(Hut, D.Cylinder, FVector(-40, Y * 0.52f, 150), FRotator::ZeroRotator, FVector(0.4f, 0.4f, 3.f), Stone * 1.3f); } D.Box(Hut, FVector(-10, 0, 365), FVector(20, 150, 230), Stone); D.Box(Hut, FVector(-30, 0, 318), FVector(80, 620, 36), Stone * 1.2f); D.Box(Hut, FVector(-30, 0, 344), FVector(90, 630, 16), DvSnow);
	for (const float Y : { -304.f, 304.f }) { D.Box(Hut, FVector(390, Y, 240), FVector(800, 8, 480), Stone); } D.Box(Hut, FVector(390, 0, 336), FVector(800, 610, 8), Stone * 0.7f);
	// the wall with the round hole in it
	const FVector Hole(415, 40, 104);
	D.Box(Hut, FVector(415, -183, 165), FVector(30, 234, 330), Stone * 0.7f); D.Box(Hut, FVector(415, 223, 165), FVector(30, 154, 330), Stone * 0.7f); D.Box(Hut, FVector(415, 40, 271), FVector(30, 214, 122), Stone * 0.7f);
	for (int32 i = 0; i < 4; ++i) { const float A = 45.f + 90.f * i; D.Box(Hut, Hole + FVector(0, 141 * FMath::Sin(FMath::DegreesToRadians(A)), 141 * FMath::Cos(FMath::DegreesToRadians(A))), FVector(29, 70, 66), Stone * 0.7f, FRotator(0, 0, A)); }
	for (int32 i = 0; i < 24; ++i) { const float A = 15.f * i; D.Box(Hut, Hole + FVector(-4, 114 * FMath::Sin(FMath::DegreesToRadians(A)), 114 * FMath::Cos(FMath::DegreesToRadians(A))), FVector(40, 32, 16), DvSteel * 1.6f, FRotator(0, 0, A)); }
	// the door hangs on its left edge
	USceneComponent* Door = Bit(TEXT("door"), FVector(388, -82, 104), FRotator(0, 96, 0));
	D.AddShape(Door, D.Cylinder, FVector(-34, 122, 0), FRotator(90, 0, 0), FVector(2.12f, 2.12f, 0.56f), DvSteel * 1.3f); D.AddShape(Door, D.Cylinder, FVector(-2, 122, 0), FRotator(90, 0, 0), FVector(1.86f, 1.86f, 0.1f), DvSteel * 2.f); D.AddShape(Door, D.Cylinder, FVector(-64, 122, 0), FRotator(90, 0, 0), FVector(2.2f, 2.2f, 0.06f), DvSteel * 0.9f);
	for (int32 i = 0; i < 12; ++i) { const float A = FMath::DegreesToRadians(30.f * i); D.AddShape(Door, D.Cylinder, FVector(7, 122 + 76 * FMath::Sin(A), 76 * FMath::Cos(A)), FRotator(90, 0, 0), FVector(0.1f, 0.1f, 0.14f), Brass); } D.AddShape(Door, D.Cylinder, FVector(5, 122, 0), FRotator(90, 0, 0), FVector(0.6f, 0.6f, 0.06f), Brass);
	for (int32 i = 0; i < 3; ++i) { D.Box(Door, FVector(-74, 122, 0), FVector(5, 96, 5), Brass, FRotator(0, 0, 60 * i)); } for (const float Z : { -60.f, 60.f }) { D.Box(Door, FVector(-30, 8, Z), FVector(40, 26, 22), DvSteel); }
	for (int32 i = 0; i < 9; ++i) { const float A = FMath::DegreesToRadians(20.f + 8.5f * i); D.Box(Hut, FVector(388 - 226 * FMath::Sin(A), -82 + 226 * FMath::Cos(A), 2.6f), FVector(3, 32, 0.4f), DvSteel * 0.5f, FRotator(0, -(20.f + 8.5f * i), 0)); } // it has been round here before
	// behind it: boxes from top to bottom, and a table
	D.Box(Hut, FVector(792, 0, 165), FVector(8, 600, 330), DvSteel * 0.5f);
	for (const float Y : { -150.f, 230.f }) { D.Box(Hut, FVector(610, Y, 135), FVector(350, 20, 270), DvSteel * 0.5f); }
	for (int32 r = 0; r < 6; ++r)
	{
		for (int32 k = 0; k < 9; ++k) { D.Box(Hut, FVector(786, -118 + 39 * k, 40 + 38 * r), FVector(4, 36, 35), DvSteel * (1.5f + 0.2f * ((k + r) % 3))); D.AddShape(Hut, D.Sphere, FVector(783, -118 + 39 * k, 40 + 38 * r), FRotator::ZeroRotator, FVector(0.05f), Brass); }
		for (int32 k = 0; k < 8; ++k) { for (const float Y : { -138.f, 218.f }) { D.Box(Hut, FVector(462 + 39 * k, Y, 40 + 38 * r), FVector(36, 4, 35), DvSteel * (1.5f + 0.2f * ((k + 2 * r) % 3))); D.AddShape(Hut, D.Sphere, FVector(462 + 39 * k, Y < 0 ? Y + 3 : Y - 3, 40 + 38 * r), FRotator::ZeroRotator, FVector(0.05f), Brass); } }
	}
	D.Box(Hut, FVector(630, 40, 78), FVector(76, 150, 4), DvBoard * 1.4f); D.Box(Hut, FVector(630, 40, 38), FVector(40, 100, 76), DvBoard);
	D.AddPointLight(Hut, FVector(640, 40, 262), FLinearColor(0.9f, 0.95f, 1.f), 20.f, 900.f, true); D.AddShape(Hut, D.Sphere, FVector(640, 40, 290), FRotator::ZeroRotator, FVector(0.16f, 0.16f, 0.06f), FLinearColor(0.9f, 0.95f, 1.f) * 5.f, true, false);
	// the lobby: a table with coffee on it, for customers
	D.Box(Hut, FVector(120, 206, 74), FVector(150, 74, 4), DvBoard * 1.4f); for (const float X : { 52.f, 188.f }) { for (const float Y : { 176.f, 236.f }) { D.Box(Hut, FVector(X, Y, 36), FVector(6, 6, 72), DvBoard); } }
	USceneComponent* A0 = Bit(TEXT("setta"), FVector(120, 200, 76)); USceneComponent* B0 = Bit(TEXT("settb"), FVector(120, 200, 76)); USceneComponent* C0 = Bit(TEXT("mints"), FVector(172, 194, 76));
	D.AddShape(A0, D.Cylinder, FVector(-46, 6, 20), FRotator::ZeroRotator, FVector(0.26f, 0.26f, 0.4f), DvSteel * 2.f); D.AddShape(A0, D.Cylinder, FVector(-46, 6, 43), FRotator::ZeroRotator, FVector(0.12f, 0.12f, 0.07f), MoDark); D.Box(A0, FVector(-46, -10, 9), FVector(4, 8, 4), MoDark); for (int32 i = 0; i < 3; ++i) { D.Box(A0, FVector(-20, 18 - 12 * i, 8), FVector(9, 10, 16), FLinearColor(0.28f, 0.13f, 0.04f)); }
	for (int32 i = 0; i < 3; ++i) { Jar(B0, FVector(4 + 14 * i, 14, 0), i); } for (int32 i = 0; i < 4; ++i) { D.AddShape(B0, D.Cylinder, FVector(2 + 11 * i, -10, 5), FRotator::ZeroRotator, FVector(0.08f, 0.08f, 0.1f), FLinearColor(0.62f, 0.62f, 0.58f)); }
	D.AddShape(C0, D.Sphere, FVector(0, 0, 4), FRotator::ZeroRotator, FVector(0.26f, 0.26f, 0.09f), FLinearColor(0.12f, 0.16f, 0.17f)); for (int32 i = 0; i < 12; ++i) { D.AddShape(C0, D.Sphere, FVector(7 * FMath::Cos(i * 2.4f), 7 * FMath::Sin(i * 2.4f), 9), FRotator::ZeroRotator, FVector(0.035f, 0.035f, 0.025f), i % 2 ? FLinearColor(0.75f, 0.74f, 0.7f) : FLinearColor(0.6f, 0.04f, 0.03f)); }
	for (int32 i = 0; i < 2; ++i) { D.AddShape(Hut, D.Cylinder, FVector(70 + 130 * i, -190, 46), FRotator::ZeroRotator, FVector(0.05f, 0.05f, 0.92f), Brass); D.AddShape(Hut, D.Cylinder, FVector(70 + 130 * i, -190, 3), FRotator::ZeroRotator, FVector(0.3f, 0.3f, 0.03f), Brass); } D.Box(Hut, FVector(135, -190, 82), FVector(126, 2, 4), FLinearColor(0.2f, 0.015f, 0.02f));
	D.AddPointLight(Hut, FVector(30, 60, 270), FLinearColor(0.58f, 0.7f, 1.f), 12.f, 1000.f, true); D.AddPointLight(Hut, FVector(170, 110, 230), MoWarm, 8.f, 700.f, false);
}

void FWRStopD::Draft(float Deg, float Wide)
{
	TWeakObjectPtr<USceneComponent> Door = Bit(TEXT("door"));
	const FVector At0 = Rm(388, -82, 104); const float Base1 = Turn + Deg;
	const auto Sway = [Door, At0, Base1, Wide](float T) { if (Door.IsValid()) { Door->SetWorldLocationAndRotation(At0, FRotator(0, Base1 + Wide * FMath::Sin(T * 1.15f), 0)); } };
	S.Tick = Sway; const float End = S.Length;
	MoCue(S, End - 0.001f, [Sway, End]() { Sway(End); });
}

void FWRStopD::Vault(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead(), H = Other();
	USceneComponent* Door = Bit(TEXT("door"));
	if (!Door) { return; }
	const FVector Hinge(388, -82, 104);
	const auto Swing = [&](float T0, float T1, float A, float B) { Push(Door, T0, T1, Hinge, Hinge, FRotator(0, A, 0), FRotator(0, B, 0)); };
	const auto Drawer = [&](USceneComponent* G, const FVector& P, float Yaw) { USceneComponent* B = D.AddGroup(G, P, FRotator(0, Yaw, 0)); D.Box(B, FVector(0, 0, 1), FVector(52, 26, 2), DvSteel); for (const float Y : { -13.f, 13.f }) { D.Box(B, FVector(0, Y, 7), FVector(52, 1.4f, 14), DvSteel * 1.8f); } for (const float X : { -26.f, 26.f }) { D.Box(B, FVector(X, 0, 7), FVector(1.4f, 26, 14), DvSteel * 1.8f); } return B; };
	const auto Sheets = [&](USceneComponent* G, const FVector& P, int32 n, float Wide) { for (int32 i = 0; i < n; ++i) { D.Box(G, P + FVector(Wide * (((i * 7) % 11) / 5.f - 1.f), Wide * (((i * 4) % 9) / 4.f - 1.f), 0.3f * i), FVector(28, 20, 0.4f), StPaper * (0.85f + 0.07f * (i % 4)), FRotator(2 * (i % 3) - 2, 47 * i, 0)); } };
	const auto Finds = [&](USceneComponent* G, const FVector& P) { for (int32 i = 0; i < 3; ++i) { Tin(G, P + FVector(-12 + 4 * i, -16 + 13 * i, 6), i, true); } Bottle(G, P + FVector(14, -14, 0), FLinearColor(0.2f, 0.36f, 0.46f), 28); Bottle(G, P + FVector(16, 0, 0), FLinearColor(0.2f, 0.36f, 0.46f), 28); for (int32 i = 0; i < 3; ++i) { D.AddShape(G, D.Cylinder, P + FVector(-20, -12 + 9 * i, 4.5f), FRotator::ZeroRotator, FVector(0.05f, 0.05f, 0.09f), FLinearColor(0.7f, 0.68f, 0.6f)); D.AddShape(G, D.Cylinder, P + FVector(-20, -12 + 9 * i, 10), FRotator::ZeroRotator, FVector(0.052f, 0.052f, 0.02f), StRed); } };
	if (ChoiceId == TEXT("together") && !Text.Contains(TEXT("shoulder")))
	{
		S.Length = 13.f; Draft(96.f, 3.f);
		TArray<FString> All = Party; All.Insert(You, 0);
		for (int32 i = 0; i < All.Num() && i < 3; ++i) { if (FMoPlayer* P = Go(All[i], 0.f, 268 - 74 * i, 40 + 14 * (i % 2), 0)) { MoGo(*P, 0.2f + 0.25f * i, { MoFlat(Rm(400, 40)), MoFlat(Rm(i == 2 ? 520 : 545, i % 2 ? 120 : i ? 44 : -50)) }, 128.f); } }
		for (int32 i = 3; i < All.Num(); ++i) { Go(All[i], 0.f, 80 + 25 * (i - 3), -30 - 60 * (i % 2), 10, TEXT("cold_feet")); }
		Film(0.f, false, FVector(226, 268, 144), FVector(420, 10, 116), 70.f);
		// all of it on the table and on the floor
		USceneComponent* Floor = D.AddGroup(Hut, FVector(0, 0, 3)); Sheets(Floor, FVector(560, -40, 0), 20, 52); Drawer(Floor, FVector(530, 160, 0), 30); Drawer(Floor, FVector(570, -80, 0), -20); Drawer(Floor, FVector(700, -90, 0), 70); Drawer(Floor, FVector(520, -20, 0), 100); Later(Floor, 4.6f);
		USceneComponent* Pile = D.AddGroup(Hut, FVector(630, 0, 80)); Drawer(Pile, FVector(0, -6, 0), 80); Later(Pile, 4.6f);
		USceneComponent* Got = D.AddGroup(Hut, FVector(626, 64, 80)); Finds(Got, FVector::ZeroVector); Later(Got, 6.1f);
		USceneComponent* More = D.AddGroup(Hut, FVector(616, 98, 80)); Tin(More, FVector(0, 0, 6), 2, true); Tin(More, FVector(10, 8, 6), 0, true); Bottle(More, FVector(-12, 4, 0), FLinearColor(0.2f, 0.36f, 0.46f), 28); Later(More, 8.1f);
		Grab(You, 4.6f, 600, 62, 0, TEXT("lay_place"), 54, 12, 0.62f);
		if (L != You) { Go(L, 4.6f, 640, -92, 84, TEXT("tie_bag")); }
		Watch(4.6f, { FVector(500, 140, 0), FVector(480, 10, 0), FVector(540, -90, 0), FVector(455, 90, 0) }, FVector(630, 40, 0), { You, L });
		Film(4.6f, true, FVector(772, 176, 176), FVector(590, 14, 104), 78.f);
		return;
	}
	if (ChoiceId == TEXT("together"))
	{
		S.Length = 13.f;
		// a hand in a box. Behind it, the light in the hole gets less
		USceneComponent* Box1 = D.AddGroup(Hut, FVector(0, 0, 80)); Drawer(Box1, FVector(622, 88, 0), 0); Sheets(Box1, FVector(622, 88, 5), 6, 8); Finds(Box1, FVector(620, 10, 0));
		if (FMoPlayer* P = Grab(L, 0.f, 604, 88, 0, TEXT("lay_place"), 54, 12, 0.9f)) { MoStop(*P, 2.f); MoFace(*P, 2.1f, Yw(176), 0.6f); }
		if (L != You) { Go(You, 0.f, 330, 60, 20); }
		Watch(0.f, { FVector(200, 60, 0), FVector(150, -20, 0), FVector(170, 130, 0), FVector(90, 40, 0) }, FVector(420, 40, 0), { L, You });
		Swing(1.5f, 3.6f, 96.f, 34.f); Sound(1.6f, TEXT("door"), 0.5f);
		Film(0.f, false, FVector(752, -70, 150), FVector(480, 60, 108), 58.f);
		// it stops against somebody
		const bool bTwo = L != You;
		Swing(3.7f, 4.3f, 34.f, bTwo ? 21.f : 7.f); Sound(4.3f, TEXT("crash"), 0.7f);
		if (bTwo) { Go(You, 3.7f, 368, 152, 200, TEXT("vault_brace")); }
		Go(L, 3.7f, 286, 226, 200, bTwo ? TEXT("hold_arm") : TEXT("hold_shoulder"));
		Watch(3.7f, { FVector(180, -60, 0), FVector(130, 20, 0), FVector(110, -120, 0), FVector(60, -60, 0) }, FVector(350, 120, 0), { L, You });
		Film(3.7f, true, FVector(56, 208, 148), FVector(340, 112, 124), 66.f);
		return;
	}
	if (ChoiceId == TEXT("hold"))
	{
		S.Length = 13.f; Draft(94.f, 1.2f);
		USceneComponent* Box1 = D.AddGroup(Hut, FVector(630, 30, 80)); Drawer(Box1, FVector(4, 24, 0), 90); USceneComponent* Paper = D.AddGroup(Box1, FVector(0, 24, 3)); Sheets(Paper, FVector::ZeroVector, 14, 6); USceneComponent* Aside1 = D.AddGroup(Box1, FVector(-6, -40, 0)); Sheets(Aside1, FVector::ZeroVector, 12, 11);
		Later(Aside1, 1.4f); Show(Paper, 1.4f, false); USceneComponent* Good = D.AddGroup(Box1, FVector(-4, 60, 0)); Finds(Good, FVector::ZeroVector); Later(Good, 3.9f);
		Grab(You, 0.f, 620, 54, 0, TEXT("take_out"), 58, 8, 0.8f);
		const auto Leans = [&](float T) { Go(L, T, 236, -54, 86, TEXT("vault_back")); };
		Leans(0.f);
		Watch(0.f, { FVector(110, 40, 0), FVector(140, -60, 0), FVector(80, -30, 0), FVector(90, 110, 0) }, FVector(420, 40, 0), { L, You });
		Film(0.f, false, FVector(760, -98, 158), FVector(600, 48, 112), 72.f);
		// everything they have got, against two feet of steel
		Watch(5.2f, { FVector(90, 60, 0), FVector(60, -40, 0), FVector(60, 190, 0), FVector(50, 120, 0) }, FVector(300, -20, 0), { L, You });
		Go(You, 5.2f, 556, 24, 14, TEXT("tie_bag"));
		Film(5.2f, true, FVector(116, 268, 144), FVector(330, 44, 114), 70.f);
		return;
	}
	if (ChoiceId == TEXT("wedge"))
	{
		S.Length = 13.f;
		Door->SetWorldRotation(FRotator(0, Yw(100), 0));
		// into the corner between the door and its frame
		USceneComponent* Bar = D.AddGroup(Hut, FVector(384, -64, 112), FRotator(0, 0, 0)); D.AddShape(Bar, D.Cylinder, FVector::ZeroVector, FRotator(8, 0, 6), FVector(0.032f, 0.032f, 0.95f), FLinearColor(0.02f, 0.021f, 0.024f)); Later(Bar, 1.7f);
		if (FMoPlayer* P = Grab(L, 0.f, 380, -58, -52, TEXT("hand_on"), 50, 14, 0.7f)) { P->Keys.Last().T = 0.5f; P->Keys.Last().In = 0.2f; D.HoldProp(P, FMoProp::Bar, 0.f, 1.7f, O - FVector(0, 0, 600)); MoStop(*P, 2.7f); }
		Swing(3.2f, 4.1f, 100.f, 90.f); Sound(4.1f, TEXT("crash"), 0.45f);
		Watch(0.f, { FVector(200, 60, 0), FVector(250, 120, 0), FVector(150, 0, 0), FVector(160, 150, 0), FVector(110, 80, 0) }, FVector(390, -60, 0), { L });
		Film(0.f, false, FVector(536, 86, 156), FVector(366, -58, 124), 62.f);
		// and then there is time
		USceneComponent* Got = D.AddGroup(Hut, FVector(0, 0, 80)); Finds(Got, FVector(622, 70, 0)); Drawer(Got, FVector(630, 6, 0), 84); Later(Got, 5.6f);
		Go(You, 5.6f, 712, 84, 178, TEXT("tie_bag"), 0.6f);
		if (L != You) { Go(L, 5.6f, 708, -4, 172, TEXT("write_on"), 0.6f); }
		Watch(5.6f, { FVector(520, -92, 0), FVector(230, 220, 0), FVector(120, -40, 0), FVector(90, 40, 0) }, FVector(600, 40, 0), { You, L });
		Film(5.6f, true, FVector(206, 84, 132), FVector(440, -10, 116), 66.f);
		return;
	}
	// what is on the table by the door is enough
	S.Length = 12.5f; Draft(96.f, 3.f);
	FMoPlayer* P = Grab(You, 0.f, 112, 196, 90, TEXT("take_out"), 58, 8, 0.8f);
	Show(TEXT("setta"), 0.9f, false); Show(TEXT("settb"), 3.6f, false);
	if (H != You) { if (FMoPlayer* Q = Go(H, 0.f, 50, 134, 70, TEXT("tie_bag"))) { D.HoldProp(Q, FMoProp::Bag, 0.f); } }
	Watch(0.f, { FVector(60, 50, 0), FVector(150, 20, 0), FVector(-10, 40, 0), FVector(90, -60, 0) }, FVector(120, 200, 0), { You, H });
	Film(0.f, false, FVector(286, 276, 148), FVector(100, 160, 112), 66.f);
	// nobody goes near it. It moves all the same
	Show(TEXT("mints"), 5.4f, false); USceneComponent* One = D.AddGroup(Hut, FVector(172, 180, 77)); D.AddShape(One, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.05f, 0.05f, 0.035f), FLinearColor(0.6f, 0.04f, 0.03f)); D.AddShape(One, D.Sphere, FVector(-9, 12, 0), FRotator::ZeroRotator, FVector(0.05f, 0.05f, 0.035f), FLinearColor(0.75f, 0.74f, 0.7f)); Later(One, 5.4f);
	if (P) { Go(You, 5.4f, 136, -58, 120); MoStop(*P, 5.4f); MoFace(*P, 7.2f, Yw(84), 1.4f);
		// a cloth bag, and the coffee looks out of it
		USceneComponent* Sack1 = On(P, FVector(5, -27, 86), 5.4f); const FLinearColor Cloth(0.34f, 0.29f, 0.2f);
		for (const float X : { -9.f, 9.f }) { D.Box(Sack1, FVector(X * 0.55f, 0, -5), FVector(1.6f, 3, 15), Cloth * 0.7f, FRotator(X > 0 ? 38 : -38, 0, 0)); }
		D.Box(Sack1, FVector(0, 0, -29), FVector(32, 17, 34), Cloth); D.AddShape(Sack1, D.Sphere, FVector(0, 0, -44), FRotator::ZeroRotator, FVector(0.36f, 0.22f, 0.14f), Cloth); D.Box(Sack1, FVector(8, 0, -10), FVector(9, 10, 12), FLinearColor(0.28f, 0.13f, 0.04f)); D.AddShape(Sack1, D.Cylinder, FVector(-7, 0, -9), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.12f), DvSteel * 2.f); }
	Watch(5.4f, { FVector(36, 60, 0), FVector(20, -20, 0), FVector(70, -90, 0), FVector(110, -180, 0), FVector(30, -160, 0) }, FVector(300, 0, 0), { You });
	Film(5.4f, true, FVector(8, 266, 142), FVector(260, 34, 98), 66.f);
}

// ------------------------------------------------------------------ how they begin, and what came of it

void FWRStopD::Intro(const FString& Id)
{
	if (Id == TEXT("s_machines"))
	{
		S.Name = TEXT("correct change");
		MachineSet();
		Watch(0.f, { FVector(-120, -30, 0), FVector(-136, 126, 0), FVector(-190, 60, 0), FVector(-250, -26, 0), FVector(-290, 120, 0), FVector(-240, 220, 0) }, FVector(100, -60, 0));
		Film(0.f, false, FVector(-560, -430, 145), FVector(80, 40, 134), 62.f);
		USceneComponent* Shine = Bit(TEXT("shine"), FVector(30, 10, 126)); D.AddPointLight(Shine, FVector::ZeroVector, FLinearColor(0.75f, 0.88f, 1.f), 12.f, 520.f, false); Later(Shine, 4.2f); Show(Shine, 7.8f, false); // on their faces
		Film(4.2f, false, FVector(92, 128, 146), FVector(-150, 44, 132), 60.f);
		Watch(7.8f, { FVector(24, 60, 0), FVector(-30, 130, 0), FVector(50, 160, 0), FVector(-90, 60, 0), FVector(-110, 170, 0), FVector(-60, 210, 0) }, FVector(80, -150, 0));
		Film(7.8f, true, FVector(-176, -200, 146), FVector(90, 0, 122), 66.f);
	}
	else if (Id == TEXT("s_pawn"))
	{
		S.Name = TEXT("something that matters");
		PawnSet();
		AddMan(TEXT("pawn"), FVector(352, 10, 0), FLinearColor(0.1f, 0.035f, 0.03f));
		Watch(0.f, { FVector(-120, -30, 0), FVector(-170, 70, 0), FVector(-230, 0, 0), FVector(-200, 160, 0), FVector(-290, 90, 0), FVector(-310, 190, 0) }, FVector(0, 60, 0));
		Film(0.f, false, FVector(-560, -300, 150), FVector(0, 10, 176), 54.f);
		Watch(4.4f, { FVector(226, -10, 0), FVector(160, 100, 0), FVector(150, -90, 0), FVector(90, 170, 0), FVector(80, 20, 0), FVector(60, -70, 0) }, FVector(330, 10, 0));
		Film(4.4f, false, FVector(436, 120, 150), FVector(200, -20, 128), 58.f);
		Watch(8.f, { FVector(222, -86, 0), FVector(196, 150, 0), FVector(150, -170, 0), FVector(120, 210, 0), FVector(200, 226, 0), FVector(90, -210, 0) }, FVector(330, 10, 0));
		Film(8.f, true, FVector(34, 70, 146), FVector(350, -12, 132), 66.f);
	}
	else if (Id == TEXT("s_bell"))
	{
		S.Name = TEXT("the bell");
		BellSet();
		if (FMoPlayer* Man = AddMan(TEXT("ringer"), FVector(280, 0, 0), FLinearColor(0.2f, 0.17f, 0.11f), 1.05f))
		{
			for (int32 i = 0; i < 2; ++i)
			{
				USceneComponent* G = D.AddGroup(Man->Fig.Get(), FVector(30, 0, 140)); D.SeqNamed.Add(i ? TEXT("ragl") : TEXT("ragr"), G);
				USceneComponent* Old = D.AddGroup(G, FVector::ZeroVector); USceneComponent* New = D.AddGroup(G, FVector::ZeroVector); D.SeqNamed.Add(i ? TEXT("oldl") : TEXT("oldr"), Old); D.SeqNamed.Add(i ? TEXT("newl") : TEXT("newr"), New);
				D.AddShape(Old, D.Sphere, FVector::ZeroVector, FRotator(0, 0, 10), FVector(0.12f, 0.12f, 0.115f), FLinearColor(0.3f, 0.025f, 0.018f)); D.Box(Old, FVector(-3, 2, -9), FVector(1, 4, 10), FLinearColor(0.38f, 0.2f, 0.16f), FRotator(8, 0, 12));
				D.AddShape(New, D.Sphere, FVector::ZeroVector, FRotator(0, 0, 10), FVector(0.12f, 0.12f, 0.115f), FLinearColor(0.72f, 0.7f, 0.65f)); New->SetRelativeScale3D(FVector(0.001));
			}
			MoAct(M, *Man, 0.f, TEXT("bell_wait"), true, 0.f);
			for (const float T : { 1.f, 5.f }) { MoAct(M, *Man, T, TEXT("bell_haul"), true, 0.f); MoAct(M, *Man, T + 3.2f, TEXT("bell_wait"), true, 0.f); }
			Peal({ 1.f, 5.f });
		}
		Watch(0.f, { FVector(-170, 90, 0), FVector(-210, 170, 0), FVector(-260, 60, 0), FVector(-290, 220, 0), FVector(-330, 130, 0), FVector(-180, 250, 0) }, FVector(0, 0, 0));
		Film(0.f, false, FVector(-700, -196, 150), FVector(0, 40, 250), 60.f);
		Film(4.6f, false, FVector(142, -104, 146), FVector(270, 6, 134), 66.f);
		Watch(8.4f, { FVector(96, 36, 0), FVector(120, 130, 0), FVector(40, -26, 0), FVector(16, 54, 0), FVector(170, 130, 0), FVector(100, 200, 0) }, FVector(280, 0, 0));
		Film(8.4f, true, FVector(306, -222, 148), FVector(206, 30, 126), 74.f);
	}
	else
	{
		S.Name = TEXT("the vault");
		VaultSet();
		Draft(96.f, 4.f); Sound(5.2f, TEXT("door"), 0.2f);
		Watch(0.f, { FVector(268, 196, 0), FVector(318, 236, 0), FVector(20, 60, 0), FVector(350, 170, 0), FVector(130, -240, 0), FVector(50, -110, 0) }, FVector(350, -60, 0));
		Film(0.f, false, FVector(24, 150, 156), FVector(400, 40, 118), 74.f);
		Film(4.4f, false, FVector(10, -26, 108), FVector(200, -92, 84), 56.f); // along it: the gap to the frame gets wider and narrower
		Watch(7.8f, { FVector(210, 60, 0), FVector(180, 0, 0), FVector(170, 110, 0), FVector(120, 40, 0), FVector(110, 90, 0), FVector(100, -20, 0) }, FVector(420, 0, 0));
		Film(7.8f, true, FVector(690, 60, 126), FVector(300, 30, 116), 46.f);
	}
}

void FWRStopD::Outcome(const FString& Id, const FString& ChoiceId, const FString& Text)
{
	if (Id == TEXT("s_machines")) { Machines(ChoiceId, Text); }
	else if (Id == TEXT("s_pawn")) { Pawn(ChoiceId, Text); }
	else if (Id == TEXT("s_bell")) { Bell(ChoiceId, Text); }
	else { Vault(ChoiceId, Text); }
}
