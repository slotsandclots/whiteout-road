// The stops of events_more.json that are acted out where the road goes past: s_ambulance, s_honesty, s_mail, s_digger. Included by WRMoments.cpp after the
// nights, whose cuts, held pictures and places in the car it uses. One opening shot, the choice, a short outcome for each answer: docs/moments.md, "The stops".

namespace
{
	const FLinearColor StPaper(0.62f, 0.58f, 0.48f), StTin(0.3f, 0.32f, 0.34f), StPlank(0.12f, 0.075f, 0.04f), StRed(0.42f, 0.02f, 0.012f), StEarth(0.032f, 0.022f, 0.014f);
}

/** What they stopped for stands past the end of the parked car, beside the road. Places are given as somebody sees them who walks up to it: how far this side of it, how far to the right, how high. */
struct FWRStop : FWRNight
{
	FVector Site;
	const FString You = TEXT("player");
	bool bDrive = false;

	FWRStop(AWRDirector& InD, FWRSequence& InS, const FString& EventId) : FWRNight(InD, InS, InD.Stages[InD.MomentStage].Origin, EventId)
	{
		Site = O + FVector(640, 150, 0);
		bDrive = D.CarRoot && D.Game->HasCar();
		bFireside = bDrive; // no camera inside the parked car, see Out()
	}
	FVector Here(double Near, double Right, double High = 0.) const { return Site + FVector(-Near, Right, High); }
	/** Something of the place that the outcome comes back to. */
	USceneComponent* Part(const TCHAR* Name, const FVector& Where, float Yaw = 0.f) { USceneComponent* G = D.AddGroup(D.Root, Where, FRotator(0, Yaw, 0)); D.SeqNamed.Add(Name, G); return G; }
	USceneComponent* Part(const TCHAR* Name) const { return D.SeqNamed.FindRef(Name).Get(); }
	FString Other() const { return Mate(Lead()); }

	/** Everybody but those who do something, each in a place of their own. No two stand the same way or move at the same time: one waits, one has their arms folded, one shifts from foot to foot, one blows into their hands. */
	void Onlookers(float T, const TArray<FVector>& Places, const FVector& Look, const TArray<FString>& But = {})
	{
		static const TCHAR* Way[6] = { nullptr, TEXT("cold_feet"), TEXT("kid_cold"), nullptr, TEXT("warm_hands"), TEXT("cold_feet") };
		TArray<FString> All = Party; All.Insert(You, 0);
		int32 n = 0;
		for (const FString& Who : All)
		{
			if (But.Contains(Who) || n >= Places.Num()) { continue; }
			const float Yaw = MoYaw(MoFlat(Places[n]), MoFlat(Look)) + (n % 2 ? 9.f : -7.f) * (1 + n / 2);
			if (FMoPlayer* P = Put(Who, T, Places[n], Yaw))
			{
				const TCHAR* Act = Way[All.IndexOfByKey(Who) % 6];
				if (Act) { MoAct(M, *P, T, Act, true, 0.f, 0.86f + 0.07f * n); P->Keys.Last().T = T; } else { MoStop(*P, T); }
				if (!Act) { MoFace(*P, T + 1.3f + 0.55f * n, Yaw + (n % 2 ? -24.f : 20.f), 1.1f); }
			}
			++n;
		}
	}
	/** Somebody whose hand comes to a place: they stand so that it does. Ahead and Right: where the hand of that movement is, seen from their feet. */
	FMoPlayer* Reach(const FString& Who, float T, const FVector& To, float Yaw, const TCHAR* Act, double Ahead, double Right, float Rate = 1.f)
	{
		FMoPlayer* P = Put(Who, T, To - FRotator(0, Yaw, 0).RotateVector(FVector(Ahead, Right, 0)), Yaw, Act);
		if (P && Act) { P->Keys.Last().Rate = Rate; }
		return P;
	}
	/** From now on it is not there. By scale: showing a figure shows everything that hangs on it. */
	void Small(USceneComponent* P, float T, bool bThere)
	{
		TWeakObjectPtr<USceneComponent> X = P;
		if (bThere && P) { P->SetRelativeScale3D(FVector(0.001)); }
		MoCue(S, T, [X, bThere]() { if (X.IsValid()) { X->SetRelativeScale3D(FVector(bThere ? 1.0 : 0.001)); } });
	}
	/** The light of the place: weak and cold from the side they come from, so that faces read, and the glow of what is there. */
	void Light(double Cold = 9.) { D.AddPointLight(D.Root, Here(330, -330, 300), FLinearColor(0.58f, 0.7f, 1.f), Cold, 1500.f, true); }
	/** They get in and drive on. The party is in the car from the start. */
	void DriveOn(float T)
	{
		if (!bDrive) { return; }
		for (const TSharedPtr<FMoPlayer>& P : M.Players) { D.GiveBack(*P); } // everybody has a seat
		Measure();
		bFireside = false; // its place is free once it is gone
		const FVector From = Car.GetLocation(), Ahead = FRotator(0, D.Stages[Stage].CarYaw, 0).RotateVector(FVector(1, 0, 0));
		S.During.bSeated = S.After.bSeated = true; S.During.bOut = S.After.bOut = false;
		S.After.bCar = true; S.After.CarAt = FVector(7200, -300, 0); S.After.CarYaw = 0.f;
		MoDrive(S, D.CarRoot, T, S.Length - 0.05f, { From, From + Ahead * 260., O + FVector(330, -300, 0), O + FVector(900, -300, 0), O + FVector(4600, -300, 0) });
	}

	void AmbulanceSet();
	void Ambulance(const FString& ChoiceId, const FString& Text);
	void StandSet();
	void Honesty(const FString& ChoiceId, const FString& Text);
	void MailSet();
	void Mail(const FString& ChoiceId, const FString& Text);
	void GraveSet();
	void Digger(const FString& ChoiceId, const FString& Text);
	USceneComponent* Jar(USceneComponent* On, const FVector& Where, int32 i, bool bBad = false);
	void Letter(USceneComponent* On, const FVector& Where, float Yaw, bool bOpen);
};

// ------------------------------------------------------------------ the ambulance: its back doors are towards us, and stay shut

void FWRStop::AmbulanceSet()
{
	const bool bOwn = D.WreckArt[TEXT("vehicles")][TEXT("ambulance")][TEXT("parts")][0].S().Contains(TEXT("Amb"));
	const double Top = bOwn ? 262. : 186., Tail = 300., Half = bOwn ? 100. : 98.;
	USceneComponent* Van = D.AddSeqVehicle(bReal, TEXT("ambulance"), Here(-Tail, 0), 0.f, FLinearColor(0.62f, 0.62f, 0.6f), 0.f);
	if (!Van) { return; }
	D.SeqNamed.Add(TEXT("van"), Van);
	// the bar on the roof: two lamps, one after the other. It is on in the picture behind the text too
	USceneComponent* Bar = D.AddGroup(Van, FVector(bOwn ? 42 : 20, 0, Top + 4));
	D.Box(Bar, FVector::ZeroVector, FVector(22, 120, 5), MoDark);
	for (int32 i = 0; i < 2; ++i)
	{
		const float Y = i ? 38.f : -38.f; const FLinearColor Red(1.f, 0.05f, 0.025f);
		USceneComponent* Lamp = D.AddGroup(Bar, FVector(0, Y, 9)); D.SeqNamed.Add(i ? TEXT("flash1") : TEXT("flash0"), Lamp);
		D.AddShape(Lamp, D.Cylinder, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.17f, 0.17f, 0.13f), Red * 14.f, true, false);
		D.AddPointLight(Lamp, FVector(-30, 0, 26), Red, 34.f, 1700.f, i == 0);
	}
	// the window in the back door, whited out, with the lamp on inside
	USceneComponent* Pane = D.AddGroup(Van, FVector(-Tail - 4, 0, bOwn ? 158 : 138)); D.SeqNamed.Add(TEXT("pane"), Pane);
	for (const float Y : { -44.f, 44.f }) { D.Box(Pane, FVector(0, Y, 0), FVector(1.5f, 58, 40), FLinearColor(1.f, 0.86f, 0.62f) * 0.75f, FRotator::ZeroRotator, true); D.Box(Pane, FVector(0.5f, Y, 0), FVector(1.6f, 66, 48), MoDark); }
	D.Box(Van, FVector(-Tail - 3, 0, 108), FVector(3, 2.4f, bOwn ? 170 : 118), MoDark); // where the doors meet
	D.Box(Van, FVector(-Tail - 6, -9, 108), FVector(5, 4, 20), StTin);
	D.Box(Van, FVector(-Tail - 26, 0, 46), FVector(46, 150, 6), StTin); // the step
	D.AddPointLight(Van, FVector(-Tail - 60, 0, bOwn ? 170 : 150), FLinearColor(1.f, 0.84f, 0.6f), 3.5f, 420.f, false);
	// the hand that comes against the glass from inside
	USceneComponent* Palm = D.AddGroup(Pane, FVector(-1.6f, 40, -4)); D.SeqNamed.Add(TEXT("palm"), Palm);
	D.AddShape(Palm, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.012f, 0.09f, 0.1f), FLinearColor(0.1f, 0.04f, 0.025f), false, false);
	for (int32 i = 0; i < 5; ++i) { const float A = -42.f + 21.f * i; D.AddShape(Palm, D.Sphere, FVector(0, 9.5f * FMath::Sin(FMath::DegreesToRadians(A)), 9.5f * FMath::Cos(FMath::DegreesToRadians(A))), FRotator(0, 0, A), FVector(0.01f, 0.022f, 0.09f), FLinearColor(0.1f, 0.04f, 0.025f), false, false); }
	Palm->SetRelativeScale3D(FVector(0.001));
	// the locker, on the side of the road. Its lid hangs on the upper edge
	USceneComponent* Chest = D.AddGroup(Van, FVector(-196, -Half - 1, 104)); D.SeqNamed.Add(TEXT("chest"), Chest);
	D.Box(Chest, FVector(0, 1, 0), FVector(92, 3, 58), FLinearColor(0.012f, 0.012f, 0.013f));
	for (int32 i = 0; i < 6; ++i) { USceneComponent* Pack = D.AddGroup(Chest, FVector(-34 + 14 * i, -1.5f, -15 + 22 * (i % 2))); D.SeqNamed.Add(FString::Printf(TEXT("pack%d"), i), Pack); D.Box(Pack, FVector::ZeroVector, FVector(12, 4, 13), i % 3 ? FLinearColor(0.6f, 0.6f, 0.56f) : StRed); }
	USceneComponent* Lid = D.AddGroup(Chest, FVector(0, -4, 30)); D.SeqNamed.Add(TEXT("lid"), Lid);
	D.Box(Lid, FVector(0, 0, -30), FVector(96, 3, 60), FLinearColor(0.62f, 0.62f, 0.6f)); D.Box(Lid, FVector(0, -4, -48), FVector(22, 5, 5), StRed);
	Light();
}

void FWRStop::Ambulance(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	USceneComponent* Palm = Part(TEXT("palm")); USceneComponent* Lid = Part(TEXT("lid")); USceneComponent* Chest = Part(TEXT("chest")); USceneComponent* Pane = Part(TEXT("pane"));
	if (!Palm || !Lid || !Chest || !Pane) { return; }
	// one lamp and then the other, for as long as it is watched
	TWeakObjectPtr<USceneComponent> A = Part(TEXT("flash0")), B = Part(TEXT("flash1"));
	const auto Turn = [A, B](float T) { const bool bA = FMath::Fmod(T, 1.1f) < 0.55f; if (A.IsValid() && A->IsVisible() != bA) { A->SetVisibility(bA, true); } if (B.IsValid() && B->IsVisible() == bA) { B->SetVisibility(!bA, true); } };
	S.Tick = Turn;
	MoCue(S, S.Length - 0.001f, [Turn]() { Turn(0.f); });
	const FVector Hatch = Chest->GetComponentLocation(), Glass = Pane->GetComponentLocation();
	const FVector LidAt = Lid->GetComponentLocation();
	const auto Open = [&](float T0, float T1) { MoSlide(S, Lid, T0, T1, LidAt, LidAt, FRotator::ZeroRotator, FRotator(0, 0, 104)); };
	const TArray<FVector> Stood = { Here(250, -30), Here(330, 90), Here(300, -150), Here(410, 20), Here(400, -110), Here(420, 160) };
	Small(Palm, 0.f, false);
	if (ChoiceId == TEXT("pass_in"))
	{
		S.Length = 12.5f;
		// tins and jars on the step, set down by hand
		const FVector Step = Here(38, -8, 49);
		USceneComponent* Food = D.AddGroup(D.Root, Step);
		for (int32 i = 0; i < 3; ++i) { Tin(Food, FVector(-4 + 5 * (i % 2), 14 + 11 * i, 6), i, true); }
		Jar(Food, FVector(0, -12, 0), 1); Jar(Food, FVector(9, -3, 0), 0);
		FMoPlayer* Sets = Reach(You, 0.f, Step + FVector(-6, -12, 0), 0.f, TEXT("set_can"), 24., 26., 0.72f);
		Small(Food, 2.2f, true);
		if (Sets) // until then it is in the hand
		{
			D.HoldProp(Sets, FMoProp::Jar, 0.f, 2.2f, O - FVector(0, 0, 600));
		}
		Onlookers(0.f, { Here(300, 110), Here(330, -140), Here(410, 10), Here(420, 190), Here(430, -190) }, Glass, { You });
		Still(0.f, Here(220, 230, 122), Here(24, 0, 84), 50.f);
		// everybody has gone back. Something is unlocked, from in there
		Onlookers(5.2f, Stood, Hatch);
		Sound(6.4f, TEXT("click"), 0.9f); Open(6.9f, 7.5f); Sound(7.5f, TEXT("door"), 0.4f);
		Keep(5.2f, Hatch + FVector(250, -190, 34), Hatch + FVector(-120, 40, 4), 58.f);
		return;
	}
	if (ChoiceId == TEXT("medic"))
	{
		S.Length = 12.5f;
		// a palm on the door, and hers from the other side of the glass
		const FVector Mine = Glass + FVector(-5, 48, 0);
		Reach(L, 0.f, FVector(Mine.X, Mine.Y, O.Z), 0.f, TEXT("palm_high"), 46., 16.);
		Onlookers(0.f, { Here(210, -80), Here(300, 80), Here(320, -190), Here(390, -20), Here(420, 120) }, Glass, { L });
		Small(Palm, 4.2f, true);
		Still(0.f, Here(330, 210, 148), Here(10, -6, 122), 46.f);
		Keep(4.2f, Here(128, 176, Glass.Z - O.Z + 4), Glass + FVector(-24, 26, -4), 46.f);
		return;
	}
	if (ChoiceId == TEXT("take"))
	{
		S.Length = 11.5f;
		Lid->SetWorldRotation(FRotator(0, 0, 104));
		const bool bWet = Text.Contains(TEXT("wet"));
		const FVector At0(Hatch.X, Hatch.Y, O.Z);
		if (!bWet)
		{
			Reach(L, 0.f, At0 + FVector(-6, -8, 0), 90.f, TEXT("take_out"), 56., 8., 1.2f);
			for (int32 i = 0; i < 6; ++i) { static const int32 Next[6] = { 2, 3, 1, 4, 0, 5 }; Small(Part(*FString::Printf(TEXT("pack%d"), Next[i])), 0.62f + 1.83f * (i / 2), false); }
			const FString H = Other();
			if (H != L) { if (FMoPlayer* P = Put(H, 0.f, At0 + FVector(-84, -92, 0), 38.f, TEXT("coats"))) { D.HoldProp(P, FMoProp::Crate); } }
			Onlookers(0.f, { Here(190, -300), Here(260, -190), Here(340, -330), Here(360, -110) }, Glass, { L, H });
			Small(Palm, 5.f, true);
			Still(0.f, Hatch + FVector(210, -250, 40), Hatch + FVector(-30, -40, 0), 50.f);
			// she is right behind the door, and hears all of it
			Keep(5.f, Here(210, 92, 148), Here(-50, -92, 122), 60.f);
			return;
		}
		// what is on the handle shines in the lamp
		USceneComponent* Wet = D.AddGroup(Lid, FVector(0, -7, -48));
		for (int32 i = 0; i < 3; ++i) { D.AddShape(Wet, D.Sphere, FVector(-7 + 7 * i, 0, 3 * (i % 2) - 1), FRotator(0, 0, 20 * i), FVector(0.05f, 0.012f, 0.035f), FLinearColor(0.16f, 0.1f, 0.07f), false, false); }
		Lid->SetWorldRotation(FRotator::ZeroRotator);
		Reach(L, 0.f, At0 + FVector(0, -11, 0), 90.f, TEXT("lay_place"), 51., 12., 0.6f);
		Open(3.3f, 4.1f); Sound(3.2f, TEXT("click"), 0.7f);
		Onlookers(0.f, { Here(200, -330), Here(280, -200), Here(350, -330), Here(380, -120), Here(420, -230) }, Hatch, { L });
		Still(0.f, Hatch + FVector(-104, -74, 16), Hatch + FVector(4, -14, -12), 44.f);
		const FVector Kneels = Here(110, -330);
		Put(L, 5.4f, Kneels, 214.f, TEXT("wipe_snow"));
		Onlookers(5.4f, { Here(0, -200), Here(-120, -410), Here(-90, -230), Here(60, -170), Here(-140, -350) }, Kneels, { L });
		Keep(5.4f, Kneels + FVector(-340, -170, 74), Kneels + FVector(20, 24, 82), 53.f);
		return;
	}
	// nobody gets out again. It howls behind you for as long as you can see it
	S.Length = 12.f;

	Sound(1.4f, TEXT("siren"), 0.6f);
	Small(Palm, 6.f, true);
	DriveOn(1.6f);
	Still(0.f, Here(90, 330, 150), Here(560, -330, 90), 52.f);
	Keep(5.4f, Here(420, -40, 138), Here(-900, -150, 120), 50.f);
}

// ------------------------------------------------------------------ the honesty box: a shelf under a tin roof, and nobody

USceneComponent* FWRStop::Jar(USceneComponent* On, const FVector& Where, int32 i, bool bBad)
{
	static const FLinearColor In[4] = { FLinearColor(0.42f, 0.05f, 0.02f), FLinearColor(0.5f, 0.24f, 0.03f), FLinearColor(0.16f, 0.22f, 0.05f), FLinearColor(0.2f, 0.02f, 0.05f) };
	USceneComponent* G = D.AddGroup(On, Where);
	D.AddShape(G, D.Cylinder, FVector(0, 0, 7), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.14f), bBad ? FLinearColor(0.03f, 0.035f, 0.02f) : In[i % 4]);
	D.AddShape(G, D.Cylinder, FVector(0, 0, 15), FRotator::ZeroRotator, FVector(0.085f, 0.085f, 0.02f), StTin);
	return G;
}

void FWRStop::StandSet()
{
	USceneComponent* G = Part(TEXT("stand"), Site);
	for (const float Y : { -138.f, 138.f }) { D.Box(G, FVector(-8, Y, 104), FVector(8, 8, 208), StPlank); D.Box(G, FVector(62, Y, 92), FVector(8, 8, 184), StPlank); }
	D.Box(G, FVector(20, 0, 204), FVector(142, 316, 3), StTin, FRotator(-10, 0, 0)); // the roof falls away from the road
	D.Box(G, FVector(22, 0, 208), FVector(134, 306, 9), FLinearColor(0.7f, 0.75f, 0.82f), FRotator(-10, 0, 0)); // and the snow on it
	D.Box(G, FVector(22, 0, 86), FVector(60, 280, 4), StPlank); D.Box(G, FVector(42, 0, 126), FVector(26, 280, 4), StPlank);
	D.Box(G, FVector(56, 0, 98), FVector(3, 280, 50), StPlank * 0.7f); D.Box(G, FVector(-6, 0, 60), FVector(3, 280, 46), StPlank * 0.85f);
	// the shelf in two halves: what is taken first and what stays
	for (int32 h = 0; h < 2; ++h)
	{
		USceneComponent* Row = D.AddGroup(G, FVector::ZeroVector); D.SeqNamed.Add(h ? TEXT("rowb") : TEXT("rowa"), Row);
		for (int32 i = 0; i < 7; ++i) { Jar(Row, FVector(h ? 42 : 10, -126 + 21 * i, h ? 128 : 88), i + h); }
		for (int32 i = 0; i < 2; ++i)
		{
			// half of it is gone when they come. What fills the gaps is there already, out of sight
			if (!i) { USceneComponent* More = D.AddGroup(G, FVector::ZeroVector); D.SeqNamed.Add(h ? TEXT("moreb") : TEXT("morea"), More); More->SetRelativeScale3D(FVector(0.001)); }
			USceneComponent* More = Part(h ? TEXT("moreb") : TEXT("morea"));
			if (h) { Jar(More, FVector(42, 24 + 24 * i, 128), i); Jar(More, FVector(42, 72 + 24 * i, 128), i + 2); continue; }
			USceneComponent* Eggs = D.AddGroup(i ? More : Row, FVector(18, 34 + 36 * i, 88));
			D.Box(Eggs, FVector(0, 0, 2), FVector(26, 32, 4), FLinearColor(0.3f, 0.29f, 0.26f));
			for (int32 k = 0; k < 12; ++k) { D.AddShape(Eggs, D.Sphere, FVector(-9 + 6 * (k % 4), -10 + 10 * (k / 4), 6), FRotator::ZeroRotator, FVector(0.045f, 0.045f, 0.058f), k % 5 ? FLinearColor(0.62f, 0.46f, 0.33f) : FLinearColor(0.7f, 0.68f, 0.62f), false, false); }
		}
	}
	// the box with the slot, on the right, at the height of a hand
	USceneComponent* Slot = D.AddGroup(G, FVector(2, 116, 88)); D.SeqNamed.Add(TEXT("slot"), Slot);
	D.Box(Slot, FVector(0, 0, 6), FVector(24, 30, 12), FLinearColor(0.2f, 0.13f, 0.06f)); D.Box(Slot, FVector(0, 0, 12.4f), FVector(4, 20, 0.6f), MoDark); D.Box(Slot, FVector(-12.4f, 0, 6), FVector(0.6f, 6, 7), StTin);
	// a board with writing on it nobody has to read: two lines of paint
	D.Box(G, FVector(-14, -60, 176), FVector(2, 116, 30), StPaper); for (int32 i = 0; i < 2; ++i) { D.Box(G, FVector(-15.4f, -62 + 6 * i, 182 - 12 * i), FVector(0.6f, 92 - 14 * i, 4), MoDark); }
	// a storm lamp under the roof, lit
	D.AddShape(G, D.Sphere, FVector(6, 30, 184), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.12f), MoWarm * 9.f, true, false);
	D.AddPointLight(G, FVector(-12, 30, 178), MoWarm, 16.f, 900.f, true);
	Light(8.);
}

void FWRStop::Honesty(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	USceneComponent* RowA = Part(TEXT("rowa")); USceneComponent* RowB = Part(TEXT("rowb")); USceneComponent* MoreA = Part(TEXT("morea")); USceneComponent* MoreB = Part(TEXT("moreb")); USceneComponent* Slot = Part(TEXT("slot"));
	if (!RowA || !RowB || !Slot || !MoreA || !MoreB) { return; }
	const FVector Hole = Slot->GetComponentLocation() + FVector(0, 0, 13);
	const auto Behind = [&](float T, bool bKeep, double Right, double Look, float FOV) { const FVector Eye = Here(-150, Right, 150), To = Here(110, Look, 132); if (bKeep) { Keep(T, Eye, To, FOV); } else { Still(T, Eye, To, FOV); } };
	if (ChoiceId == TEXT("pay"))
	{
		S.Length = 11.f;
		// two parts out of a pocket, over the slot, and gone
		FMoPlayer* P = Reach(You, 0.f, Hole - FVector(2, 0, 0), 0.f, TEXT("hall_give"), 40., 4., 0.6f);
		if (P)
		{
			USceneComponent* Bolt = D.AddGroup(P->Fig.Get(), FVector(42, 4, 104));
			D.AddShape(Bolt, D.Cylinder, FVector::ZeroVector, FRotator(90, 30, 0), FVector(0.05f, 0.05f, 0.09f), StTin); D.AddShape(Bolt, D.Cylinder, FVector(3, 3, -1), FRotator(90, -40, 0), FVector(0.08f, 0.08f, 0.02f), StTin * 0.6f);
			Small(Bolt, 1.2f, true); Small(Bolt, 3.f, false); Sound(3.1f, TEXT("click"), 0.8f);
		}
		Onlookers(0.f, { Here(96, -20), Here(130, -120), Here(210, 60), Here(230, -60), Here(260, -170) }, Site, { You });
		Still(0.f, Hole + FVector(-16, -112, 36), Hole + FVector(-8, 4, 2), 46.f);
		// a slip of paper from the box, read by the lamp
		Put(You, 4.6f, Here(104, 46), 12.f, TEXT("tie_bag"));
		if (P)
		{
			USceneComponent* Note = D.AddGroup(P->Fig.Get(), FVector(39, 1, 104), FRotator(38, 0, 0));
			D.Box(Note, FVector::ZeroVector, FVector(15, 11, 0.4f), StPaper); for (int32 i = 0; i < 4; ++i) { D.Box(Note, FVector(-4.5f + 3 * i, 0, 0.4f), FVector(0.7f, 8 - i % 2 * 3, 0.2f), MoDark); }
			Small(Note, 4.6f, true);
		}
		if (L != You) { Put(L, 4.6f, Here(92, 128), -30.f); if (FMoPlayer* Q = D.BorrowPlayer(L)) { MoStop(*Q, 4.6f); MoFace(*Q, 6.4f, -52.f, 0.8f); } }
		Onlookers(4.6f, { Here(60, -140), Here(170, 150), Here(210, 60), Here(230, 200) }, Site, { You, L });
		Keep(4.6f, Here(160, -108, 160), Here(62, 40, 134), 50.f);
		return;
	}
	if (ChoiceId == TEXT("some"))
	{
		S.Length = 11.f;
		// one each: a gap for everybody in the front row, and no more
		TArray<USceneComponent*> Kids; RowA->GetChildrenComponents(false, Kids);
		Reach(You, 0.f, Here(0, -84), 0.f, TEXT("take_out"), 56., 8., 0.8f);
		if (L != You) { Reach(L, 0.f, Here(2, 0), 0.f, TEXT("lay_place"), 50., 12., 0.7f); }
		Onlookers(0.f, { Here(130, -160), Here(150, 80), Here(220, -60), Here(250, 150) }, Site, { You, L });
		Still(0.f, Here(120, 176, 142), Here(-6, -40, 104), 50.f);
		const int32 Gone1 = FMath::Min(Party.Num() + 1, 6);
		for (int32 i = 0; i < Gone1 && i < Kids.Num(); ++i) { Show(Kids[i], 4.6f, false); }
		// the rest stays in its row, and they walk away from it with one jar in one hand
		TArray<FString> All = Party; All.Insert(You, 0);
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const FVector From = Here(170 + 60 * (i % 3), 44 + 62 * i);
			if (FMoPlayer* P = Put(All[i], 4.6f, From, 180.f)) { D.HoldProp(P, FMoProp::Jar, 4.6f); MoGo(*P, 4.7f + 0.22f * i, { MoFlat(From + FVector(-560, 60, 0)) }, 78.f + 5.f * (i % 3)); }
		}
		Behind(4.6f, true, -40, 70, 60.f);
		return;
	}
	if (ChoiceId == TEXT("take"))
	{
		S.Length = 11.f;
		const bool bBad = Text.Contains(TEXT("bad"));
		// two at a time, off the shelf and back to whoever has the crate
		TArray<USceneComponent*> Jars; RowA->GetChildrenComponents(false, Jars);
		Reach(L, 0.f, Here(-2, -42), 0.f, TEXT("take_out"), 56., 8., 1.1f);
		for (int32 i = 0; i < 6 && i < Jars.Num(); ++i) { static const int32 Next[6] = { 4, 3, 5, 2, 6, 1 }; Small(Jars[Next[i]], 0.8f + 2.f * (i / 2), false); }
		Show(RowA, 4.6f, false);
		const FString H = Other();
		if (H != L) { if (FMoPlayer* P = Put(H, 0.f, Here(84, 52), -36.f, TEXT("coats"))) { D.HoldProp(P, FMoProp::Crate, 0.f, 4.6f, O - FVector(0, 0, 600)); } }
		Onlookers(0.f, { Here(170, 110), Here(210, 0), Here(250, 180), Here(290, 70) }, Site, { L, H });
		Still(0.f, Here(220, -200, 146), Here(-10, 10, 116), 52.f);
		Show(RowB, 4.6f, false);
		if (!bBad)
		{
			// bare boards, and the box open: paper, folded small, to the top
			Show(Slot, 4.6f, false);
			USceneComponent* Boxed = D.AddGroup(D.Root, Here(-6, 20, 88));
			D.Box(Boxed, FVector(0, 0, 1), FVector(24, 30, 2), FLinearColor(0.2f, 0.13f, 0.06f)); for (const float X : { -12.f, 12.f }) { D.Box(Boxed, FVector(X, 0, 11), FVector(1.6f, 30, 22), FLinearColor(0.2f, 0.13f, 0.06f)); } for (const float Y : { -15.f, 15.f }) { D.Box(Boxed, FVector(0, Y, 11), FVector(24, 1.6f, 22), FLinearColor(0.2f, 0.13f, 0.06f)); }
			for (int32 i = 0; i < 26; ++i) { D.Box(Boxed, FVector(-8 + 5.4f * (i % 4), -11 + 4.4f * (i % 6), 17 + 1.3f * (i % 5)), FVector(6.5f, 4.6f, 0.9f), StPaper * (0.8f + 0.05f * (i % 5)), FRotator(14 * (i % 3) - 14, 37 * i, 12 * (i % 4) - 18)); }
			USceneComponent* Loose = D.AddGroup(D.Root, Here(0, 0)); Later(Loose, 4.6f);
			for (int32 i = 0; i < 9; ++i) { D.Box(Loose, FVector(4 + 9 * (i % 3), -70 + 17 * i, 89), FVector(8, 6, 0.7f), StPaper, FRotator(4, 51 * i, 6)); }
			Later(Boxed, 4.6f);
			Reach(You, 4.6f, Here(-2, 50), 0.f, TEXT("write_on"), 38., 7.);
			if (L != You) { Put(L, 4.6f, Here(80, 128), -34.f); if (FMoPlayer* Q = D.BorrowPlayer(L)) { MoStop(*Q, 4.6f); MoFace(*Q, 6.2f, -52.f, 0.9f); } }
			Onlookers(4.6f, { Here(170, 190), Here(210, 90), Here(250, 240), Here(280, 150) }, Site, { You, L });
			Keep(4.6f, Here(176, -176, 160), Here(-4, 40, 124), 50.f);
			return;
		}
		// back at the car, two lids off, and whoever has eaten holds on to something
		const FVector Sick = Here(330, -120), Crate = Here(300, 30);
		USceneComponent* Low = D.AddGroup(D.Root, Crate);
		D.Box(Low, FVector(0, 0, 15), FVector(44, 62, 30), StPlank); for (int32 i = 0; i < 8; ++i) { Jar(Low, FVector(-13 + 26 * (i / 4), -22 + 15 * (i % 4), 24), i, i % 2 == 0); }
		for (int32 i = 0; i < 2; ++i) { Jar(Low, FVector(-44, -20 + 30 * i, 0), i, true); D.AddShape(Low, D.Cylinder, FVector(-60, -6 + 30 * i, 1), FRotator::ZeroRotator, FVector(0.085f, 0.085f, 0.012f), StTin); }
		Later(Low, 4.6f);
		const FString Ill = Hurt();
		Put(Ill, 4.6f, Sick, 215.f, TEXT("hold_arm"));
		const FString K = Ill == You ? (Party.Num() ? L : You) : You;
		if (K != Ill) { if (FMoPlayer* P = Put(K, 4.6f, Crate + FVector(62, 6, 0), 180.f, TEXT("kneel_work"))) { Small(Jar(P->Fig.Get(), FVector(43, 0, 45), 1, true), 4.6f, true); } }
		Onlookers(4.6f, { Here(210, 130), Here(240, 210), Here(200, -40), Here(180, 60) }, Sick, { Ill, K });
		Keep(4.6f, Here(660, 10, 128), Here(290, -50, 95), 55.f);
		return;
	}
	// nobody comes. Every head goes to the road, for one second. Then the shelf: the same picture, and no gap in it
	S.Length = 13.f;
	TArray<FString> All = Party; All.Insert(You, 0);
	const FVector Place[6] = { Here(210, 90), Here(230, 190), Here(250, -170), Here(290, 130), Here(300, 250), Here(330, 200) };
	Onlookers(0.f, { Place[0], Place[1], Place[2], Place[3], Place[4], Place[5] }, Site);
	for (int32 i = 0; i < All.Num() && i < 6; ++i)
	{
		FMoPlayer* P = D.BorrowPlayer(All[i]);
		if (!P) { continue; }
		MoStop(*P, 2.7f + 0.17f * i); MoFace(*P, 2.8f + 0.17f * i, -96.f + 7 * i, 0.5f);
		MoPlace(*P, 7.4f, MoFlat(Place[i]), -40.f + 9 * i); MoStop(*P, 7.4f); MoFace(*P, 7.7f + 0.3f * ((i * 2) % 5), 0.f + 4 * i, 0.8f);
	}
	Sound(2.6f, TEXT("mo_pat"), 0.35f);
	Still(0.f, Here(500, -96, 154), Here(-10, 22, 122), 42.f);
	Still(4.4f, Here(60, -330, 152), Here(280, 60, 138), 48.f);
	Small(MoreA, 7.4f, true); Small(MoreB, 7.4f, true);
	Keep(7.4f, Here(500, -96, 154), Here(-10, 22, 122), 42.f);
}

// ------------------------------------------------------------------ twelve mailboxes on one rail

void FWRStop::Letter(USceneComponent* On, const FVector& Where, float Yaw, bool bOpen)
{
	USceneComponent* G = D.AddGroup(On, Where, FRotator(0, Yaw, 0));
	D.Box(G, FVector::ZeroVector, bOpen ? FVector(27, 20, 0.4f) : FVector(11, 22, 0.8f), StPaper, bOpen ? FRotator(3, 0, 2) : FRotator::ZeroRotator);
	if (bOpen) { for (int32 i = 0; i < 6; ++i) { D.Box(G, FVector(-9 + 3.4f * i, 0, 0.5f), FVector(0.8f, 15 - (i % 3) * 3, 0.2f), MoDark); } } else { D.Box(G, FVector(-3, -8, 0.6f), FVector(3, 3, 0.3f), StRed); }
}

void FWRStop::MailSet()
{
	USceneComponent* G = Part(TEXT("rail"), Site);
	D.Box(G, FVector(22, 0, 96), FVector(14, 640, 8), StPlank);
	for (int32 i = 0; i < 5; ++i) { D.Box(G, FVector(22, -290 + 145 * i, 48), FVector(10, 10, 96), StPlank); }
	static const FLinearColor Paint[5] = { FLinearColor(0.25f, 0.27f, 0.29f), FLinearColor(0.05f, 0.09f, 0.16f), FLinearColor(0.28f, 0.27f, 0.23f), FLinearColor(0.06f, 0.1f, 0.06f), FLinearColor(0.2f, 0.21f, 0.23f) };
	for (int32 i = 0; i < 12; ++i)
	{
		const double Y = -291.5 + 53 * i;
		USceneComponent* B = D.AddGroup(G, FVector(22, Y, 100), FRotator(0, (i * 7) % 5 - 2, 0));
		D.Box(B, FVector(0, 0, 8), FVector(48, 18, 16), Paint[(i * 3) % 5]); D.AddShape(B, D.Cylinder, FVector(0, 0, 16), FRotator(90, 0, 0), FVector(0.18f, 0.18f, 0.48f), Paint[(i * 3) % 5]);
		D.AddShape(B, D.Sphere, FVector(2, 0, 25), FRotator::ZeroRotator, FVector(0.46f, 0.19f, 0.07f), FLinearColor(0.72f, 0.77f, 0.84f)); D.Box(B, FVector(-24.6f, 0, 13), FVector(1.2f, 15, 19), Paint[(i * 3) % 5] * 0.7f);
		// the flag turns about its foot
		USceneComponent* F = D.AddGroup(B, FVector(-8, -10.5f, 12)); D.SeqNamed.Add(FString::Printf(TEXT("flag%d"), i), F);
		D.Box(F, FVector(0, 0, 11), FVector(2, 1, 22), StRed); D.Box(F, FVector(5, 0, 19), FVector(11, 1.2f, 7), StRed);
	}
	// the lamp of the yard at the end of the dirt road, and nobody in it
	D.AddPointLight(D.Root, Here(150, 380, 260), MoWarm, 20.f, 1300.f, true);
	Light(8.);
}

void FWRStop::Mail(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	const auto BoxAt = [&](int32 i) { return Here(-22, -291.5 + 53 * i, 0); };
	if (!Part(TEXT("flag0"))) { return; }
	if (ChoiceId == TEXT("read"))
	{
		S.Length = 12.5f;
		// on the hood, by a lamp. The hood of a plow is over their heads: two crates beside it do
		Measure();
		const float Yaw = (float)D.Stages[Stage].CarYaw - (bTall ? 90.f : 0.f);
		double Hood = Seat.Z + 16.;
		if (bTall) { Hood = 104.; }
		const FTransform Edge(FRotator(0, Yaw, 0), bTall ? W(520, -190) : W(Front, 0));
		const auto H = [&](double Out0, double Along, double Z = 0.) { return Edge.TransformPosition(FVector(Out0, Along, Z)); };
		if (bTall) { for (int32 i = 0; i < 2; ++i) { D.Box(D.Root, H(-30, 4 - 6 * i, 26 + 52 * i), FVector(66, 138, 51), StPlank * (1.f - 0.2f * i), FRotator(0, Yaw + 3 * i, 0)); } }
		USceneComponent* Post = D.AddGroup(D.Root, H(-30, 0, Hood), FRotator(0, Yaw, 0));
		for (int32 i = 0; i < 9; ++i) { Letter(Post, FVector(-14 + 15 * (i % 3) + 3 * (i % 2), -50 + 13 * i, 0.4f + 0.5f * i), 180.f + 23.f * (i % 4) - 34.f, i % 3 != 2); }
		D.AddPointLight(D.Root, H(40, 40, Hood + 90), MoWarm, 7.f, 520.f, true);
		Reach(L, 0.f, H(-14, -30), Yaw + 180.f, TEXT("write_on"), 38., 7.);
		if (L != You) { Put(You, 0.f, H(38, 46), Yaw + 196.f); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoStop(*P, 0.f); MoFace(*P, 2.2f, Yaw + 224.f, 0.9f); } }
		Onlookers(0.f, { H(96, 120), H(130, 40), H(150, 190), H(190, 110) }, H(-20, 0), { L, You });
		Still(0.f, H(66, -156, Hood + 88), H(-24, 0, Hood + 24), 60.f);
		// under the third box, where it was. And what it opens
		const FVector Third = BoxAt(2);
		USceneComponent* Shed = D.AddGroup(D.Root, Here(-420, 110), FRotator(0, -24, 0));
		D.Box(Shed, FVector(0, 0, 110), FVector(240, 260, 220), StPlank * 0.8f); D.Box(Shed, FVector(0, 0, 226), FVector(270, 290, 14), FLinearColor(0.7f, 0.75f, 0.82f), FRotator(6, 0, 0));
		D.Box(Shed, FVector(-121, 10, 96), FVector(3, 92, 186), FLinearColor(0.005f, 0.005f, 0.006f)); D.Box(Shed, FVector(-160, -52, 96), FVector(86, 4, 186), StPlank, FRotator(0, 14, 0));
		D.AddPointLight(Shed, FVector(-100, 12, 150), MoWarm, 9.f, 620.f, false);
		Reach(You, 5.4f, Third + FVector(-8, 0, 0), 0.f, TEXT("lay_place"), 50., 12., 0.7f);
		Onlookers(5.4f, { Here(110, -40), Here(170, 60), Here(210, -30), Here(230, 130), Here(270, 50) }, Shed->GetComponentLocation(), { You });
		if (FMoPlayer* P = D.BorrowPlayer(You)) { USceneComponent* Key = D.AddGroup(P->Fig.Get(), FVector(52, 12, 84)); D.Box(Key, FVector(0, 0, -5), FVector(1, 1.4f, 12), StTin); D.AddShape(Key, D.Sphere, FVector(0, 0, 3), FRotator::ZeroRotator, FVector(0.012f, 0.05f, 0.05f), StTin); Small(Key, 5.4f, true); }
		Still(5.4f, Here(-120, -300, 146), Here(24, -186, 112), 48.f);
		// it fits a door a little way up the road. It is open now
		const FVector Goes = Here(-226, 98);
		Put(You, 8.6f, Goes, MoYaw(MoFlat(Goes), MoFlat(Shed->GetComponentLocation())));
		Onlookers(8.6f, { Here(-200, 258), Here(-212, 16), Here(-150, 300), Here(-160, -6), Here(-136, 30) }, Shed->GetComponentLocation(), { You });
		S.Length = 13.5f;
		Keep(8.6f, Here(20, 196, 158), Here(-314, 140, 118), 54.f);
		return;
	}
	if (ChoiceId == TEXT("parcels"))
	{
		S.Length = 11.f;
		const FVector Mid = Here(120, -30);
		USceneComponent* Mess = D.AddGroup(D.Root, Mid);
		for (int32 i = 0; i < 11; ++i) { D.Box(Mess, FVector(-60 + 23 * (i % 6), -70 + 29 * ((i * 3) % 6), 2 + i % 3), FVector(24 + 5 * (i % 3), 17, 0.7f), FLinearColor(0.24f, 0.15f, 0.075f), FRotator(9 * (i % 3) - 8, 47 * i, 12 * (i % 4) - 14)); }
		D.Box(Mess, FVector(18, -48, 9), FVector(28, 20, 17), FLinearColor(0.24f, 0.15f, 0.075f), FRotator(0, 24, 0)); D.Box(Mess, FVector(26, 44, 8), FVector(24, 24, 14), FLinearColor(0.2f, 0.03f, 0.025f), FRotator(0, -12, 0));
		for (int32 i = 0; i < 2; ++i) { D.AddShape(Mess, D.Cylinder, FVector(-2 + 9 * i, 60 + 8 * i, 5), FRotator::ZeroRotator, FVector(0.055f, 0.055f, 0.1f), FLinearColor(0.6f, 0.26f, 0.04f)); }
		const auto Tear = [&](const FString& Who, const FVector& P0, float Yaw, float Rate)
		{
			FMoPlayer* P = Put(Who, 0.f, P0, Yaw, TEXT("kneel_work")); if (!P) { return; }
			P->Keys.Last().Rate = Rate;
			USceneComponent* Pack = D.AddGroup(P->Fig.Get(), FVector(43, 0, 47)); D.Box(Pack, FVector::ZeroVector, FVector(21, 27, 13), FLinearColor(0.24f, 0.15f, 0.075f)); D.Box(Pack, FVector(-3, 5, 8), FVector(17, 14, 0.8f), FLinearColor(0.24f, 0.15f, 0.075f), FRotator(34, 12, 16)); D.Box(Pack, FVector(2, -4, 7), FVector(10, 12, 2), StPaper);
		};
		Tear(You, Mid + FVector(-76, -20, 0), 6.f, 0.9f);
		if (L != You) { Tear(L, Mid + FVector(26, 118, 0), -118.f, 1.12f); }
		Onlookers(0.f, { Here(50, -230), Here(40, 270), Here(90, 340), Here(60, -320) }, Mid, { You, L });
		Still(0.f, Mid + FVector(130, -140, 92), Mid + FVector(-56, -8, 66), 50.f);
		Keep(4.8f, Mid + FVector(-330, 210, 146), Mid + FVector(60, -20, 86), 54.f);
		return;
	}
	if (ChoiceId == TEXT("write"))
	{
		S.Length = 12.f;
		// a page out of the manual, on the lid of one of the boxes. Then it goes in with the rest
		const FString Writes = Party.Num() ? L : You;
		const FVector Desk = BoxAt(6);
		USceneComponent* Page = D.AddGroup(D.Root, FVector(Desk.X - 12, Desk.Y, O.Z + 128)); Letter(Page, FVector::ZeroVector, 180.f, true);
		Show(Page, 5.f, false);
		if (USceneComponent* F = Part(TEXT("flag6"))) { F->SetWorldRotation(FRotator(-92, F->GetComponentRotation().Yaw, 0)); }
		// the lid is higher than a table: they stand close, and their hands are on it
		if (FMoPlayer* P = Reach(Writes, 0.f, FVector(Desk.X - 12, Desk.Y, O.Z), 0.f, TEXT("write_on"), 38., 7.)) { P->Z = (float)O.Z + 14.f; MoCue(S, 5.f, [Dir = &D, Writes, Floor = (float)O.Z]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Writes) : nullptr) { Q->Z = Floor; } }); }
		D.Box(D.Root, Here(54, 26.5, 7), FVector(46, 60, 14), StPlank); // an old crate, for whoever is not tall enough
		Onlookers(0.f, { Here(120, -80), Here(150, 130), Here(220, 0), Here(240, -190), Here(270, 190) }, Desk, { Writes });
		Still(0.f, Here(-124, -42, 166), Desk + FVector(-24, 6, 145), 52.f);
		Reach(Writes, 5.f, Desk + FVector(-46, 8, 0), 0.f, TEXT("hall_give"), 40., 4., 0.8f);
		if (USceneComponent* F = Part(TEXT("flag6"))) { const FVector A = F->GetComponentLocation(); const float Y = (float)F->GetComponentRotation().Yaw; MoSlide(S, F, 7.2f, 7.7f, A, A, FRotator(-92, Y, 0), FRotator(0, Y, 0)); }
		Sound(7.2f, TEXT("click"), 0.7f);
		Onlookers(5.f, { Here(80, -120), Here(130, -210), Here(150, -70), Here(170, -290), Here(190, -150) }, Desk, { Writes });
		if (FMoPlayer* P = D.BorrowPlayer(Writes)) { USceneComponent* Mail1 = D.AddGroup(P->Fig.Get(), FVector(42, 4, 107)); Letter(Mail1, FVector::ZeroVector, 90.f, false); Small(Mail1, 5.f, true); Small(Mail1, 6.9f, false); }
		Keep(5.f, Here(150, 186, 156), Here(8, 14, 139), 54.f);
		return;
	}
	// all of it into one bag, and the flags go down one after the other
	S.Length = 13.f;
	const FString Walks = Party.Num() ? Other() : You;
	// a hand on one, further on a hand on the next. What is behind them is down, what is ahead still up
	const int32 Stops3[3] = { 2, 6, 10 };
	for (int32 k = 0; k < 3; ++k)
	{
		const int32 n = Stops3[k]; const float T = 2.2f * k; const double Right = -291.5 + 53 * n;
		if (FMoPlayer* P = Reach(Walks, T, Here(-14, Right - 10.5), 0.f, TEXT("hand_on"), 50., 14., 1.2f))
		{
			if (!k)
			{
				USceneComponent* Slung = D.AddGroup(P->Fig.Get(), FVector(4, -27, 66)); D.SeqNamed.Add(TEXT("slung"), Slung);
				D.AddShape(Slung, D.Sphere, FVector(0, 0, -6), FRotator(4, 0, 5), FVector(0.36f, 0.34f, 0.44f), FLinearColor(0.2f, 0.17f, 0.11f)); D.AddShape(Slung, D.Cylinder, FVector(0, 0, 20), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.16f), FLinearColor(0.2f, 0.17f, 0.11f));
			}
		}
		Still(T, Here(96, Right + 196, 146), Here(4, Right - 40, 128), 52.f);
		for (int32 i = k ? Stops3[k - 1] + 1 : 0; i <= n; ++i)
		{
			USceneComponent* F = Part(*FString::Printf(TEXT("flag%d"), i)); if (!F) { continue; }
			const FVector A = F->GetComponentLocation(); const float Y = (float)F->GetComponentRotation().Yaw; const float At1 = i == n ? T + 0.95f : T;
			MoSlide(S, F, At1, At1 + (i == n ? 0.35f : 0.01f), A, A, FRotator(0, Y, 0), FRotator(-92, Y, 0));
		}
		Sound(T + 1.2f, TEXT("click"), 0.5f);
	}
	if (USceneComponent* F = Part(TEXT("flag11"))) { const FVector A = F->GetComponentLocation(); const float Y = (float)F->GetComponentRotation().Yaw; MoSlide(S, F, 6.6f, 6.61f, A, A, FRotator(0, Y, 0), FRotator(-92, Y, 0)); }
	Onlookers(0.f, { Here(240, -60), Here(280, 90), Here(260, -260), Here(350, 10), Here(370, 210) }, Here(0, 60), { Walks });
	// forty-one letters, in the back
	Measure();
	const FVector Rear = Car.TransformPosition(D.CarSeat(bTall ? 1 : 3));
	USceneComponent* Sack = D.AddGroup(D.Root, Rear + FVector(6, 0, bTall ? -10 : -12));
	D.AddShape(Sack, D.Sphere, FVector(0, 0, 14), FRotator(8, 0, 6), FVector(0.44f, 0.4f, 0.42f), FLinearColor(0.2f, 0.17f, 0.11f));
	for (int32 i = 0; i < 9; ++i) { D.Box(Sack, FVector(-8 + 6 * (i % 4), -10 + 5 * (i % 5), 33 + 1.2f * (i % 4)), FVector(11, 20, 0.8f), StPaper * (0.8f + 0.06f * (i % 4)), FRotator(50 - 13 * (i % 5), 40 * i, 24 * (i % 3) - 20)); }
	D.AddPointLight(D.Root, Rear + FVector(40, 0, 62), MoWarm, 4.f, 320.f, false);
	Put(Walks, 6.6f, Here(150, 40), 160.f); if (FMoPlayer* P = D.BorrowPlayer(Walks)) { MoStop(*P, 6.6f); Small(Part(TEXT("slung")), 6.6f, false); }
	if (!bDrive) { Sack->SetVisibility(false, true); Keep(6.6f, Here(150, -420, 138), Here(-10, 60, 104), 46.f); return; }
	const double Out1 = Rear.Y > Car.GetLocation().Y ? 1. : -1.;
	Still(6.6f, Rear + FVector(bTall ? 50 : -34, Out1 * (bTall ? 180 : 150), 66), Rear + FVector(0, 0, 10), 42.f);
	Onlookers(9.4f, { Here(150, 40), Here(260, -70), Here(290, 110), Here(340, 0), Here(350, -190), Here(390, 190) }, Car.GetLocation());
	Keep(9.4f, Here(120, -430, 138), Here(-6, 70, 104), 46.f);
}

// ------------------------------------------------------------------ five are filled in. He is waist-deep in the sixth

void FWRStop::GraveSet()
{
	USceneComponent* Barn = D.AddGroup(D.Root, Here(-520, 260), FRotator(0, -14, 0)); D.SeqNamed.Add(TEXT("barn"), Barn);
	D.Box(Barn, FVector(0, 0, 210), FVector(420, 760, 420), FLinearColor(0.13f, 0.022f, 0.014f)); for (const float Y : { -1.f, 1.f }) { D.Box(Barn, FVector(0, Y * 200, 500), FVector(450, 470, 16), FLinearColor(0.7f, 0.75f, 0.82f), FRotator(0, 0, Y * 28.f)); }
	D.Box(Barn, FVector(-211, -60, 150), FVector(3, 250, 300), FLinearColor(0.006f, 0.006f, 0.007f)); D.Box(Barn, FVector(-216, 200, 150), FVector(6, 250, 300), FLinearColor(0.15f, 0.028f, 0.018f)); // the door, pushed aside
	D.AddPointLight(Barn, FVector(-260, -60, 250), MoWarm, 26.f, 1500.f, true); D.AddShape(Barn, D.Sphere, FVector(-226, -60, 316), FRotator::ZeroRotator, FVector(0.12f), MoWarm * 9.f, true, false);
	// a row of five, and what is still to come
	for (int32 i = 0; i < 5; ++i)
	{
		const FVector P = Here(-40, 130 + 128 * i);
		D.AddShape(D.Root, D.Sphere, P + FVector(0, 0, 2), FRotator(0, 3 * i - 5, 0), FVector(2.1f, 0.86f, 0.5f - 0.03f * i), StEarth * (1.f + 0.25f * i));
		D.AddShape(D.Root, D.Sphere, P + FVector(8, 3, 9), FRotator(0, 3 * i - 5, 0), FVector(1.7f, 0.66f - 0.08f * i, 0.4f), FLinearColor(0.66f, 0.71f, 0.79f)); // the older, the whiter
		D.Box(D.Root, P + FVector(112, 0, 42), FVector(5, 9, 84), StPlank, FRotator(2 * (i % 3) - 2, 0, 3 * (i % 2) - 1)); D.Box(D.Root, P + FVector(109, 0, 62), FVector(4, 44, 9), StPlank, FRotator(0, 0, 4 * (i % 3) - 4));
	}
	const FVector Pit = Here(-30, -40);
	D.Box(D.Root, Pit + FVector(0, 0, 5), FVector(210, 96, 9), FLinearColor(0.004f, 0.003f, 0.003f));
	for (int32 i = 0; i < 14; ++i) { const float A = i * 2.f * PI / 14; D.AddShape(D.Root, D.Sphere, Pit + FVector(118 * FMath::Cos(A), 62 * FMath::Sin(A), 5), FRotator(0, 40 * i, 0), FVector(0.62f, 0.44f, 0.2f + 0.04f * (i % 3)), StEarth * (1.f + 0.2f * (i % 3))); }
	D.AddShape(D.Root, D.Sphere, Pit + FVector(10, -128, 6), FRotator::ZeroRotator, FVector(2.2f, 1.1f, 0.8f), StEarth * 1.3f); // what has come out of it, on the far side from the others
	// last night's fire on the ground where the next one will be: black, and a little smoke
	D.AddShape(D.Root, D.Sphere, Here(-20, -290, 1), FRotator::ZeroRotator, FVector(1.5f, 1.f, 0.05f), FLinearColor(0.008f, 0.008f, 0.008f));
	Light(9.);
}

void FWRStop::Digger(const FString& ChoiceId, const FString& Text)
{
	const FString L = Lead();
	FMoPlayer* He = M.Player(TEXT("digger"));
	if (!He) { return; }
	const FVector Pit = Here(-30, -40), Deep(0, 0, -78);
	He->Keys.Reset();
	const auto Digs = [&](float T, float Yaw) { MoPlace(*He, T, MoFlat(Pit), Yaw); MoAct(M, *He, T, TEXT("dig"), false, 0.f, 0.92f); for (int32 i = 0; i < 4; ++i) { Sound(T + 0.75f + 3.7f * i, TEXT("mo_pat"), 0.4f); } };
	if (ChoiceId == TEXT("help"))
	{
		S.Length = 13.f;
		Digs(0.f, 0.f);
		// one at each end of it. They are not in step
		if (FMoPlayer* P = Put(L, 0.f, Pit + FVector(178, 14, 0), 180.f, TEXT("dig"))) { P->Keys.Last().Rate = 0.78f; D.HoldProp(P, FMoProp::Shovel, 0.f, 6.f, O - FVector(0, 0, 600)); }
		Onlookers(0.f, { Here(150, -90), Here(170, 50), Here(230, -190), Here(250, -20), Here(280, 130) }, Pit, { L });
		Still(0.f, Pit + FVector(40, -330, 128), Pit + FVector(60, 20, 70), 54.f);
		// soup, on the tailgate of his truck, by the barn door
		const FVector Truck1 = Here(-70, -470);
		USceneComponent* Pick = D.AddSeqVehicle(bReal, TEXT("pickup"), Truck1 + FVector(300, 0, 0), 0.f, FLinearColor(0.14f, 0.16f, 0.2f), 0.f);
		if (Pick) { D.Box(Pick, FVector(-330, 0, 78), FVector(56, 150, 5), FLinearColor(0.14f, 0.16f, 0.2f)); Later(Pick, 6.f); }
		USceneComponent* Meal = D.AddGroup(D.Root, Truck1 + FVector(-30, 0, 81));
		D.AddShape(Meal, D.Cylinder, FVector(4, 0, 13), FRotator::ZeroRotator, FVector(0.34f, 0.34f, 0.26f), FLinearColor(0.03f, 0.03f, 0.032f)); D.AddShape(Meal, D.Cylinder, FVector(4, 0, 26.4f), FRotator::ZeroRotator, FVector(0.31f, 0.31f, 0.01f), FLinearColor(0.3f, 0.1f, 0.03f));
		if (USceneComponent* Steam = D.AddPuff(Meal, FVector(4, 0, 50), 34.f, 46.f, FLinearColor(0.6f, 0.6f, 0.62f), 0.18f)) { (void)Steam; }
		for (int32 i = 0; i < 4; ++i) { D.AddShape(Meal, D.Cylinder, FVector(-14, -56 + 34 * i + (i > 1 ? 10 : 0), 4), FRotator::ZeroRotator, FVector(0.14f, 0.14f, 0.07f), FLinearColor(0.5f, 0.5f, 0.47f)); }
		D.AddPointLight(Meal, FVector(-50, -60, 110), MoWarm, 12.f, 700.f, true);
		Later(Meal, 6.f); Dark(6.f, 0.8f);
		MoPlace(*He, 6.f, MoFlat(Truck1 + FVector(-34, 128, 0)), -96.f); MoAct(M, *He, 6.f, TEXT("pot_stand"), true, 0.f);
		MoCue(S, 6.f, [Dir = &D, Floor = (float)O.Z]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("digger")) : nullptr) { Q->Z = Floor; for (FMoProp& H : Q->Props) { H.DropT = -1.f; H.DropAt = FVector(0, 0, -900); } } });
		const auto Bowl = [&](FMoPlayer* P) { if (P) { USceneComponent* G = D.AddGroup(P->Fig.Get(), FVector(37, 0, 97)); D.AddShape(G, D.Cylinder, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.14f, 0.14f, 0.07f), FLinearColor(0.5f, 0.5f, 0.47f)); D.AddShape(G, D.Cylinder, FVector(0, 0, 3.4f), FRotator::ZeroRotator, FVector(0.125f, 0.125f, 0.01f), FLinearColor(0.3f, 0.1f, 0.03f)); Small(G, 6.f, true); } };
		FMoPlayer* Eats = Put(L, 6.f, Truck1 + FVector(-104, -58, 0), 40.f, TEXT("tie_bag")); if (Eats) { Eats->Keys.Last().Rate = 0.45f; } Bowl(Eats);
		if (L != You) { FMoPlayer* P = Put(You, 6.f, Truck1 + FVector(-122, 34, 0), 4.f, TEXT("tie_bag")); if (P) { P->Keys.Last().Rate = 0.36f; } Bowl(P); }
		Onlookers(6.f, { Truck1 + FVector(-150, 150, 0), Truck1 + FVector(-90, 230, 0), Truck1 + FVector(-210, 220, 0), Truck1 + FVector(-140, 290, 0) }, Truck1, { L, You });
		Keep(6.f, Truck1 + FVector(-46, -330, 142), Truck1 + FVector(-62, 40, 118), 50.f);
		return;
	}
	if (ChoiceId == TEXT("ask"))
	{
		S.Length = 13.f;
		const bool bCounts = Text.Contains(TEXT("points"));
		const TArray<FVector> Edge = { Here(250, 60), Here(280, 170), Here(330, -10), Here(340, 110), Here(300, 270), Here(400, 40) };
		Onlookers(0.f, Edge, Pit);
		if (bCounts)
		{
			// that one, and that one. Down the row
			const auto To = [&](int32 i) { return MoYaw(MoFlat(Pit), MoFlat(Here(-40, 130 + 128 * i))); };
			MoPlace(*He, 0.f, MoFlat(Pit), To(0)); MoAct(M, *He, 0.f, TEXT("lean_shovel"), false, 0.f); MoAct(M, *He, 1.8f, TEXT("point_out"), true, 0.3f);
			MoFace(*He, 4.f, To(1) - 6.f, 0.7f); MoFace(*He, 6.2f, To(3) + 4.f, 0.9f); MoAct(M, *He, 9.6f, TEXT("lean_shovel"), false, 0.8f);
			Still(0.f, Pit + FVector(-250, -190, 134), Pit + FVector(10, 60, 62), 50.f);
			// from the other end of the row, over all of them
			Keep(4.9f, Here(-196, 470, 122), Here(-6, -30, 78), 44.f);
			return;
		}
		MoPlace(*He, 0.f, MoFlat(Pit), 180.f); MoAct(M, *He, 0.f, TEXT("lean_shovel"), false, 0.f); MoFace(*He, 1.6f, 236.f, 1.6f);
		Still(0.f, Pit + FVector(-190, -150, 118), Pit + FVector(-4, 12, 66), 38.f);
		// there were six of them. One line of prints goes from the last grave to the trees
		D.AddTracks({ Here(-60, 700), Here(-90, 900), Here(-60, 1200), Here(-160, 1700) });
		MoPlace(*He, 6.6f, MoFlat(Pit), 200.f); MoAct(M, *He, 6.6f, TEXT("dig"), false, 0.f, 0.92f);
		Sound(7.4f, TEXT("mo_pat"), 0.4f); Sound(11.1f, TEXT("mo_pat"), 0.4f);
		Keep(6.6f, Here(120, -330, 196), Here(-62, 420, 34), 50.f);
		return;
	}
	if (ChoiceId == TEXT("rob"))
	{
		S.Length = 13.f;
		Digs(0.f, 90.f);
		// out of the dark of the door with both arms full
		const FVector Door = Here(-236, 176);
		const FString H = Other();
		if (FMoPlayer* P = Put(L, 2.6f, Door, 196.f, TEXT("coats"))) { D.HoldProp(P, FMoProp::Crate); }
		if (H != L) { if (FMoPlayer* P = Put(H, 2.6f, Door + FVector(-44, -96, 0), 172.f)) { D.HoldProp(P, FMoProp::Can); MoStop(*P, 2.6f); MoFace(*P, 4.6f, 214.f, 0.7f); } }
		Onlookers(0.f, { Here(330, -260), Here(390, -120), Here(420, -300), Here(470, -190) }, Pit, { L, H });
		// the shovel goes, and nobody is behind him yet
		Put(L, 0.f, Here(-420, 200), 180.f); if (H != L) { Put(H, 0.f, Here(-430, 130), 180.f); }
		Still(0.f, Pit + FVector(-330, -40, 124), Pit + FVector(120, 50, 98), 48.f);
		Still(2.6f, Door + FVector(-300, -230, 144), Door + FVector(10, -30, 112), 50.f);
		// the shovel has stopped
		MoPlace(*He, 6.6f, MoFlat(Pit), 90.f); MoAct(M, *He, 6.6f, TEXT("lean_shovel"), false, 0.f, 0.7f); MoFace(*He, 8.f, 26.f, 1.3f);
		if (FMoPlayer* P = Put(L, 6.6f, Here(-170, 104), 200.f, TEXT("coats"))) { (void)P; }
		if (H != L) { if (FMoPlayer* P = Put(H, 6.6f, Here(-176, 0), 190.f)) { MoStop(*P, 6.6f); } }
		Keep(6.6f, Pit + FVector(-330, -40, 124), Pit + FVector(120, 50, 98), 48.f);
		return;
	}
	// he has only the one ready
	S.Length = 11.5f;
	if (bDrive) { DriveOn(0.8f); } else { TArray<FString> All = Party; All.Insert(You, 0); for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = Put(All[i], 0.f, Here(240 + 60 * i, -150 + 50 * (i % 3)), 220.f)) { MoGo(*P, 0.1f + 0.2f * i, { MoFlat(Here(900 + 60 * i, -420)) }, 84.f); } } }
	Digs(0.f, 200.f);
	Keep(0.f, Pit + FVector(250, 210, 150), Pit + FVector(-190, -120, 74), 54.f);
}

// the other stops, a handful to a file
#include "WRStopsA.inl"
#include "WRStopsB.inl"
#include "WRStopsC.inl"
#include "WRStopsD.inl"
#include "WRStopsE.inl"

namespace
{
	bool MoIsStop(const FString& Id)
	{
		for (const TCHAR* X : { TEXT("s_ambulance"), TEXT("s_honesty"), TEXT("s_mail"), TEXT("s_digger") }) { if (Id == X) { return true; } }
		return FWRStopA::Has(Id) || FWRStopB::Has(Id) || FWRStopC::Has(Id) || FWRStopD::Has(Id) || FWRStopE::Has(Id);
	}
}

// ------------------------------------------------------------------ how they begin, and what came of it

void AWRDirector::StopIntro(FWRSequence& S, const FString& EventId)
{
	if (FWRStopA::Has(EventId)) { MoFade(S, 0.f, 0.9f, 1.f, 0.f); S.Length = 12.f; FWRStopA(*this, S, EventId).Intro(EventId); return; }
	if (FWRStopB::Has(EventId)) { MoFade(S, 0.f, 0.9f, 1.f, 0.f); S.Length = 12.f; FWRStopB(*this, S, EventId).Intro(EventId); return; }
	if (FWRStopC::Has(EventId)) { MoFade(S, 0.f, 0.9f, 1.f, 0.f); S.Length = 12.f; FWRStopC(*this, S, EventId).Intro(EventId); return; }
	if (FWRStopD::Has(EventId)) { MoFade(S, 0.f, 0.9f, 1.f, 0.f); S.Length = 12.f; FWRStopD(*this, S, EventId).Intro(EventId); return; }
	if (FWRStopE::Has(EventId)) { MoFade(S, 0.f, 0.9f, 1.f, 0.f); S.Length = 12.f; FWRStopE(*this, S, EventId).Intro(EventId); return; }
	FWRStop N(*this, S, EventId);
	FWRMoment& M = *Moment;
	S.Length = 12.f;
	MoFade(S, 0.f, 0.9f, 1.f, 0.f);
	if (EventId == TEXT("s_ambulance"))
	{
		S.Name = TEXT("lights still on");
		N.AmbulanceSet();
		if (!SeqNamed.FindRef(TEXT("van")).IsValid()) { return; }
		N.Onlookers(0.f, { N.Here(230, 70), N.Here(300, 160), N.Here(320, -210), N.Here(370, 90), N.Here(390, 230), N.Here(290, 260) }, N.Here(0, 0));
		TWeakObjectPtr<USceneComponent> A = SeqNamed.FindRef(TEXT("flash0")), B = SeqNamed.FindRef(TEXT("flash1"));
		const auto Turn = [A, B](float T) { const bool bA = FMath::Fmod(T, 1.1f) < 0.55f; if (A.IsValid() && A->IsVisible() != bA) { A->SetVisibility(bA, true); } if (B.IsValid() && B->IsVisible() == bA) { B->SetVisibility(!bA, true); } };
		S.Tick = Turn; MoCue(S, S.Length - 0.001f, [Turn]() { Turn(0.f); });
		N.Still(0.f, N.Here(560, -440, 142), N.Here(-60, 30, 118), 50.f);
		// a palm against the glass, from in there. It stays
		N.Small(SeqNamed.FindRef(TEXT("palm")).Get(), 6.2f, true);
		N.Still(4.6f, N.Here(170, -46, 140), N.Here(0, 14, SeqNamed.FindRef(TEXT("pane"))->GetComponentLocation().Z - N.O.Z), 40.f);
		N.Sound(6.2f, TEXT("knock"), 0.6f);
		N.Keep(8.4f, N.Here(470, -30, 154), N.Here(0, 26, 118), 48.f);
	}
	else if (EventId == TEXT("s_honesty"))
	{
		S.Name = TEXT("the honesty box");
		N.StandSet();
		N.Onlookers(0.f, { N.Here(150, 30), N.Here(190, -110), N.Here(230, 130), N.Here(290, 0), N.Here(300, -190), N.Here(330, 200) }, N.Here(0, 0));
		N.Still(0.f, N.Here(560, -430, 146), N.Here(-60, 44, 122), 46.f);
		N.Still(4.4f, N.Here(66, -170, 124), N.Here(-14, 60, 98), 46.f);
		N.Keep(8.f, N.Here(-150, -96, 152), N.Here(150, 34, 128), 56.f);
	}
	else if (EventId == TEXT("s_mail"))
	{
		S.Name = TEXT("all the flags are up");
		N.MailSet();
		N.Onlookers(0.f, { N.Here(170, -20), N.Here(210, 110), N.Here(250, -150), N.Here(290, 40), N.Here(300, 210), N.Here(330, -70) }, N.Here(0, 0));
		N.Still(0.f, N.Here(64, -395, 132), N.Here(6, 90, 112), 42.f);
		N.Keep(5.2f, N.Here(-250, -210, 158), N.Here(130, 60, 112), 60.f);
		S.Length = 10.f;
	}
	else
	{
		S.Name = TEXT("hard ground");
		N.GraveSet();
		const FVector Pit = N.Here(-30, -40);
		FMoPlayer* He = AddPlayer(N.bReal, TEXT("digger"), TEXT("digger"), TEXT("stranger_male"), Pit - FVector(0, 0, 78), 180.f, FLinearColor(0.12f, 0.09f, 0.06f), 1.f);
		HoldProp(He, FMoProp::Shovel);
		MoAct(M, *He, 0.f, TEXT("dig"), false, 0.f, 0.92f);
		for (int32 i = 0; i < 2; ++i) { N.Sound(0.75f + 3.7f * i, TEXT("mo_pat"), 0.4f); }
		N.Onlookers(0.f, { N.Here(240, 40), N.Here(280, 150), N.Here(300, -230), N.Here(350, 70), N.Here(340, 240), N.Here(400, 160) }, Pit);
		N.Still(0.f, N.Here(600, -300, 146), N.Here(-60, 90, 112), 52.f);
		N.Still(4.6f, N.Here(-96, 800, 120), N.Here(-14, -20, 62), 36.f);
		// from behind him, up at whoever has come
		MoAct(M, *He, 8.4f, TEXT("lean_shovel"), false, 0.8f);
		N.Keep(7.8f, Pit + FVector(176, 84, 128), Pit + FVector(-160, -24, 112), 58.f);
	}
}

void AWRDirector::StopOutcome(FWRSequence& S, const FString& EventId, const FString& ChoiceId, const FString& Text)
{
	MoFade(S, 0.f, 0.5f, 1.f, 0.f);
	S.Length = 11.f;
	if (FWRStopA::Has(EventId)) { FWRStopA(*this, S, EventId).Outcome(EventId, ChoiceId, Text); return; }
	if (FWRStopB::Has(EventId)) { FWRStopB(*this, S, EventId).Outcome(EventId, ChoiceId, Text); return; }
	if (FWRStopC::Has(EventId)) { FWRStopC(*this, S, EventId).Outcome(EventId, ChoiceId, Text); return; }
	if (FWRStopD::Has(EventId)) { FWRStopD(*this, S, EventId).Outcome(EventId, ChoiceId, Text); return; }
	if (FWRStopE::Has(EventId)) { FWRStopE(*this, S, EventId).Outcome(EventId, ChoiceId, Text); return; }
	FWRStop N(*this, S, EventId);
	if (EventId == TEXT("s_ambulance")) { N.Ambulance(ChoiceId, Text); }
	else if (EventId == TEXT("s_honesty")) { N.Honesty(ChoiceId, Text); }
	else if (EventId == TEXT("s_mail")) { N.Mail(ChoiceId, Text); }
	else { N.Digger(ChoiceId, Text); }
}
