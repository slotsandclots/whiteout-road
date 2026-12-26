// The dawn. Every ending meets it, from another place: the rail of the ferry, the dock, the ice, the hill road.
// Included by WREndings.inl, whose struct it belongs to. The words are data/ending.json ("dawn" and "call"), the call it gives is
// data/sound.json ("dawn"): it begins when somebody has said that it moves, and about 19 seconds later it stands.
//
// All of it is far away from the harbor, on ice of its own: X goes out to sea, Y to the right of whoever looks there, the ice is at 0.
// Nobody ever sees all of the Sleeper. The people come first: it is behind them, and it does not notice them.

/** What somebody says when they see that it moves. */
static bool DaMoves(const FWRLine& L)
{
	static const TCHAR* Words[] = { TEXT("That mountain out there"), TEXT("See that ridge"), TEXT("in front of its face"), TEXT("That mountain was lower"), TEXT("There's a light under the ice"), TEXT("That ridge just moved"), TEXT("It's standing up") };
	for (const TCHAR* W : Words) { if (L.Text.Contains(W)) { return true; } }
	return false;
}

/** The lines after which it calls, as in data/sound.json ("dawn"). */
bool FWREnding::DaCalls(const FWRLine& L)
{
	static const TCHAR* Words[] = { TEXT("It's standing up"), TEXT("That's its arm"), TEXT("in front of its face"), TEXT("That mountain was lower"), TEXT("as big as the harbor"), TEXT("right next to its arm"), TEXT("something standing up behind it"), TEXT("There's a light down here") };
	for (const TCHAR* W : Words) { if (L.Text.Contains(W)) { return true; } }
	return false;
}

/** The first line of this ending that belongs to the dawn, or -1. */
int32 FWREnding::DawnLine() const
{
	const auto First = [this](const TCHAR* Words) { for (int32 i = 0; i < Lines.Num(); ++i) { if (Lines[i].Text.Contains(Words)) { return i; } } return -1; };
	if (Id == TEXT("the_names") || Id == TEXT("the_lamplight")) { return -1; }
	if (Id == TEXT("mr_pell")) { return First(TEXT("There are so many of them")); }
	if (Id == TEXT("all_home")) { const int32 Out = First(TEXT("Somebody's shouting")), All = First(TEXT("All home.")); return Out >= 0 ? Out + 1 : All >= 0 ? All + 1 : -1; }
	return First(TEXT("wind's stopped"));
}

/** The ice, the hundreds who stand on it, and the Sleeper behind them, asleep. High: how far above the ice you are. */
void FWREnding::DawnSet(float T, double High, float Near)
{
	DawnT = T;
	USceneComponent* Ice = D.Box(D.Root, V(120000, 0, -30), FVector(320000, 320000, 60), FLinearColor(0.42f, 0.48f, 0.56f));
	D.ApplyArtSurface(Cast<UStaticMeshComponent>(Ice), TEXT("snow_ground"), 160.f);
	FRandomStream Dice(77);
	for (int32 i = 0; i < 46; ++i) // where the floes have pushed each other up
	{
		const double X = 1500. + 42000. * FMath::Square(Dice.FRand()), Y = (Dice.FRand() - 0.5) * (3000. + X * 1.5), Big = 0.6 + X / 9000.;
		if (FMath::Abs(Y) < 420. && X < 5000.) { continue; }
		UStaticMeshComponent* Floe = D.AddShape(D.Root, D.Cube, V(X, Y, 4. * Big), FRotator(Dice.FRandRange(-16.f, 16.f), Dice.FRandRange(0.f, 180.f), Dice.FRandRange(-12.f, 12.f)), FVector(1.9, 1.3, 0.34) * Big, FLinearColor(0.5f, 0.58f, 0.66f));
		D.ApplyArtSurface(Floe, TEXT("snow_ground"), 2.f);
	}
	OnIce = D.AddCrowd(V(0, 0), 520, FMath::Max(Near, 6000.f), 88000.f, 66000.f, 0.f);

	const FWRJ& Sl = D.ReadSleeper();
	const auto Vec = [](const FWRJ& J) { return FVector(J[0].N(), J[1].N(), J[2].N()); };
	Body = D.AddGroup(D.Root, V(DawnFar, DawnSide, Sl[TEXT("poses")][TEXT("asleep")][TEXT("down")].N()));
	Fingers.Reset();
	for (const TCHAR* Part : { TEXT("Body"), TEXT("Head") }) { D.SleeperPart(Body, Part, Vec(Sl[TEXT("meshes")][Part][TEXT("at")])); }
	for (int32 i = 1; i <= 9; ++i) { const FString Part = FString::Printf(TEXT("Finger_%d"), i); Fingers.Add(D.SleeperPart(Body, Part, Vec(Sl[TEXT("meshes")][Part][TEXT("at")]))); }
	Glow = D.SleeperPart(Body, TEXT("Glow"), Vec(Sl[TEXT("glow")][TEXT("at")]));
	const FWRJ& Tint = Sl[TEXT("glow")][TEXT("color")];
	Lamp = D.AddPointLight(Body, Vec(Sl[TEXT("glow")][TEXT("lamp")]), FLinearColor(Tint[0].N(), Tint[1].N(), Tint[2].N()), 0.f, (float)Sl[TEXT("glow")][TEXT("reach")].N(), false);
	SleeperArm = D.SleeperPart(D.AddGroup(D.Root, V(DawnFar * 0.42, DawnSide > 0. ? -43000. : 36000., 0), FRotator(0, DawnSide > 0. ? 122.f : -115.f, 0)), TEXT("Arm"), FVector::ZeroVector);

	// whoever is at the harbor is not here, and the other way round
	Floor = High;
	AWRDirector* Dir = &D;
	// it can be seen from two kilometers away only in clear air, and the cut to it is dark or the first picture
	Clear(T, AWRDirector::DawnFog, 0.f);
	MoCue(S, T, [Dir]() { if (Dir->Audio) { Dir->Audio->SetLoop(UWRAudio::Bed, NAME_None, 0.f); } });
	S.After.bEmpty = true; S.After.bSeated = false;
}

/** The air from T on, and on the page after it. */
void FWREnding::Clear(float T, float Fog, float Snow)
{
	AWRDirector* Dir = &D;
	MoCue(S, T, [Dir, Fog, Snow]() { Dir->AirFog = Dir->FogTarget = Dir->FogDensity = Fog; Dir->AirSnow = Dir->SnowTarget = Snow; });
}

/** It goes from one state to the next. Each: when, how far it is up (0 asleep, 1 rising, 2 on its feet), how far the hands are open (0 to 1). */
void FWREnding::Sleeper(const TArray<FVector>& Keys)
{
	struct FPose { double Down, Reach; FQuat Lean; };
	const FWRJ& Sl = D.ReadSleeper();
	const auto Quat = [](const FWRJ& J) { return FQuat(J[0].N(), J[1].N(), J[2].N(), J[3].N()); };
	TArray<FPose> Poses;
	for (const TCHAR* Name : { TEXT("asleep"), TEXT("rising"), TEXT("awake") }) { const FWRJ& P = Sl[TEXT("poses")][Name]; if (!P.IsObj()) { return; } Poses.Add({ P[TEXT("down")].N(), P[TEXT("arm")].N(), Quat(P[TEXT("lean")]) }); }
	TArray<FQuat> Open;
	for (int32 i = 1; i <= Fingers.Num(); ++i) { Open.Add(Quat(Sl[TEXT("meshes")][FString::Printf(TEXT("Finger_%d"), i)][TEXT("open")])); }
	TArray<TWeakObjectPtr<USceneComponent>> Hands; for (USceneComponent* F : Fingers) { Hands.Add(F); }
	TWeakObjectPtr<USceneComponent> B = Body, A = SleeperArm, G = Glow; TWeakObjectPtr<UPointLightComponent> L = Lamp;
	const FVector Home = V(DawnFar, DawnSide);
	const float Turn = 180.f + (float)FMath::RadiansToDegrees(FMath::Atan2(DawnSide, DawnFar)); // it faces the harbor
	const float From = DawnT;
	Run([Keys, Poses, Open, Hands, B, A, G, L, Home, Turn, From](float T)
	{
		if (T < From || !B.IsValid()) { return; }
		double Up = Keys[0].Y, Part = Keys[0].Z;
		for (int32 i = 1; i < Keys.Num(); ++i)
		{
			if (T < Keys[i - 1].X) { break; }
			const float K = MoEase((float)((T - Keys[i - 1].X) / FMath::Max(0.01, Keys[i].X - Keys[i - 1].X)));
			Up = FMath::Lerp(Keys[i - 1].Y, Keys[i].Y, (double)K); Part = FMath::Lerp(Keys[i - 1].Z, Keys[i].Z, (double)K);
		}
		const int32 i = Up < 1. ? 0 : 1; const double K = FMath::Clamp(Up - i, 0., 1.);
		const FQuat Lean = FQuat::Slerp(Poses[i].Lean, Poses[i + 1].Lean, K);
		B->SetWorldLocationAndRotation(Home + FVector(0, 0, FMath::Lerp(Poses[i].Down, Poses[i + 1].Down, K)), FRotator(0, Turn, 0).Quaternion() * Lean);
		if (A.IsValid()) { A->SetRelativeLocationAndRotation(FVector(0, 0, FMath::Lerp(Poses[i].Reach, Poses[i + 1].Reach, K)), FRotator(0, 0.8f * (float)Up, 0)); }
		for (int32 f = 0; f < Hands.Num(); ++f) { if (Hands[f].IsValid()) { Hands[f]->SetRelativeRotation(FQuat::Slerp(FQuat::Identity, Open[f], Part)); } }
		if (G.IsValid()) { G->SetRelativeScale3D(FVector(FMath::Max(0.001, Part))); }
		if (L.IsValid()) { L->SetIntensity(9000.f * (float)Part); }
	});
}

/** What some see first is a light under the ice: as big as the harbor, and then it has an edge, and looks. Only where somebody says so. */
void FWREnding::EyeOpens()
{
	float T = -1.f;
	for (const FWRSeqSub& Sub : S.Subs) { if (Sub.Line.Text.Contains(TEXT("There's a light under the ice"))) { T = Sub.T0; } }
	if (T < 0.f) { return; }
	const double X = Floor > 100. ? 21000. : 15000., Y = -5200.;
	USceneComponent* G = D.AddGroup(D.Root, V(X, Y, 1), FRotator(0, -14, 0));
	USceneComponent* Pale = D.AddShape(G, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(46, 84, 0.05f), FLinearColor(0.4f, 0.62f, 0.72f) * 0.9f, true, false);
	USceneComponent* Dark1 = D.AddShape(G, D.Sphere, FVector(-300, 200, 3), FRotator::ZeroRotator, FVector(21, 9, 0.04f), FLinearColor(0.004f, 0.01f, 0.014f), false, false);
	TWeakObjectPtr<USceneComponent> A = Pale, B = Dark1;
	// a slit first, and then as wide as it gets
	Run([A, B, T](float Now)
	{
		const float Lit = MoEase((Now - T + 2.f) / 2.5f), Open = MoEase((Now - T - 1.2f) / 5.f);
		if (A.IsValid()) { A->SetRelativeScale3D(FVector(FMath::Max(0.01f, Lit * (5.f + 41.f * Open)), FMath::Max(0.01f, 84.f * Lit), 0.05f)); }
		if (B.IsValid()) { B->SetRelativeScale3D(FVector(FMath::Max(0.001f, 21.f * Open), FMath::Max(0.001f, 9.f * Open), 0.04f)); }
	});
}

/** Somebody stands here from T on, on the floor of the dawn. Whoever is of the party may still be sitting in the car until then. */
void FWREnding::Here(const FString& Who, float T, double X, double Y, float Yaw, const TCHAR* Act, float Z, TFunction<void(FMoPlayer&, FWRMoment&)> Then)
{
	const FVector2D Spot = MoFlat(V(X, Y)); const float High = (float)O.Z + Z; const FString Does = Act ? Act : TEXT("");
	AWRDirector* Dir = &D;
	GetOut(Who, T, [T, Spot, Yaw, High, Does, Then](FMoPlayer& P, FWRMoment& Now)
	{
		P.Until = 1.e6f; P.Z = High;
		MoPlace(P, T, Spot, Yaw);
		if (Does.Len()) { MoAct(Now, P, T + 0.01f, *Does, true, 0.f); }
		if (Then) { Then(P, Now); }
	});
	Run([Dir, Who, T, High](float Now) { if (Now >= T) { if (FMoPlayer* P = Dir->Moment.IsValid() ? Dir->Moment->Player(Who) : nullptr) { P->Z = High; } } });
}

/** Everybody else of yours, and whoever was in the scene before, is not in it. */
void FWREnding::Nobody(float T, const TArray<FString>& But)
{
	for (const TSharedPtr<FMoPlayer>& P : M.Players) { if (P->Who.IsEmpty()) { P->Until = FMath::Min(P->Until, T); } }
	for (const FString& Who : Party) { if (!But.Contains(Who)) { Here(Who, T, -40000, 40000, 0.f); } }
	if (!But.Contains(TEXT("player"))) { Here(TEXT("player"), T, -40000, 40100, 0.f); }
}

/** The people of yours who are out there, close enough to be known: they stand with their backs to you, and nothing on their feet. */
TArray<FString> FWREnding::Ours(float T, double X)
{
	TArray<FString> Out;
	static const double Side[3] = { -150, 190, 420 };
	for (const FString& Who : D.Game->GetOnIce())
	{
		if (Out.Num() >= 3 || Party.Contains(Who)) { continue; }
		FMoPlayer* P = Stranger(*(TEXT("ice_") + Who), *Who, V(X + 230. * Out.Num(), Side[Out.Num()]), 0.f, TEXT("called_stand"));
		if (!P) { continue; }
		D.BareFeet(*P, true);
		P->From = T;
		Out.Add(Who);
	}
	return Out;
}

/** The rail of the ferry, turned to the sea, and the lit wall behind it. */
void FWREnding::Rail()
{
	USceneComponent* G = Deck(V(0, 0, Floor), false);
	G->SetWorldRotation(FRotator(0, 180, 0));
	D.Box(D.Root, V(-640, 0, Floor + 130), FVector(12, 1700, 270), FLinearColor(0.5f, 0.51f, 0.5f));
	D.Box(D.Root, V(-400, 0, Floor - 6), FVector(480, 1700, 12), FLinearColor(0.09f, 0.1f, 0.1f));
	for (int32 i = -4; i <= 4; ++i) { D.Box(D.Root, V(-632, i * 170 + 60, Floor + 168), FVector(4, 82, 54), FLinearColor(1.f, 0.72f, 0.42f) * 2.2f, FRotator::ZeroRotator, true); }
	D.AddPointLight(D.Root, V(-420, -60, Floor + 250), FLinearColor(1.f, 0.8f, 0.58f), 12.f, 800.f, true);
	D.Box(D.Root, V(8000, 0, 2), FVector(17000, 300000, 4), FLinearColor(0.008f, 0.014f, 0.02f)); // the water she goes through
}

/** The end of the dock: a few posts, a rope, the lamp you were told to wait under. */
void FWREnding::Dock()
{
	D.Box(D.Root, V(-1500, 0, Floor - 20), FVector(3000, 1300, 40), FLinearColor(0.1f, 0.1f, 0.105f));
	D.ApplyArtSurface(Cast<UStaticMeshComponent>(D.Box(D.Root, V(-1500, 0, Floor + 1), FVector(2980, 1240, 3), FLinearColor(0.75f, 0.8f, 0.9f))), TEXT("snow_ground"), 5.f);
	for (int32 i = -2; i <= 2; ++i) { D.AddShape(D.Root, D.Cylinder, V(-40, i * 260 + 60, Floor + 20), FRotator::ZeroRotator, FVector(0.34f, 0.34f, 0.62f), FLinearColor(0.05f, 0.045f, 0.04f)); }
	D.AddPointLight(D.Root, V(-260, -210, Floor + 330), FLinearColor(1.f, 0.78f, 0.52f), 16.f, 800.f, true);
}

/** The picture you see it in: from behind whoever stands there. In the last one the page takes the right half, so you and it are in the left. */
void FWREnding::Out(float T, bool bKeep, double Back1, float FOV)
{
	const FVector Eye = V(-Back1, 76, Floor + 184);
	const FVector Look = V(DawnFar, DawnSide + DawnFar * (bKeep ? 0.24 : 0.07), Floor + 184 + DawnFar * 0.13);
	if (bKeep) { Keep(T, Eye, Look, FOV); } else { Still(T, Eye, Look, FOV); }
}

/** The dawn itself, for whoever stands behind the rail, on the dock or on the ice with you. T: the cut to it, out of the dark. */
void FWREnding::Dawn(float T, const TArray<FString>& With)
{
	bDawn = true;
	T = FMath::Max(T, 1.f);
	Dark(T, 0.8f, 1.8f);
	S.Length = T + 8.f;
	// where you stand in it: you, and then the others to your left and right
	static const double Side[7] = { -64, -142, 34, -222, 112, 196, -304 };
	const float Speed = With.Num() ? 0.f : 1.f;
	Here(TEXT("player"), T, -52, Side[0], 0.f, nullptr, Floor);
	for (int32 i = 0; i < With.Num(); ++i) { Here(With[i], T, i < 6 ? -50 - 9 * (i % 3) : -150 - 20 * i, i < 6 ? Side[i + 1] : -60 + 70 * (i - 6), i % 2 ? 6.f : -5.f, nullptr, Floor); }
	Out(T, false);
	float Now = T + 1.6f;

	int32 Moves = Next; while (Moves < Lines.Num() && !DaMoves(Lines[Moves])) { ++Moves; }
	// what you see before it moves: at the most two lines in the first picture, the rest on the faces
	int32 n = 0;
	bool bFaces = false;
	const auto Faces = [&](float At_) { Still(At_, V(236, -150, Floor + 150), V(-40, With.Num() ? -58 : Side[0] + 6, Floor + 150), With.Num() ? 46.f : 34.f); };
	while (Next < Moves)
	{
		if (n == 2 && !bFaces) { Faces(Now); Now += 0.5f; bFaces = true; }
		Now = Say(Now) + 0.35f; ++n;
	}
	if (Moves >= Lines.Num()) { Moves = -1; }

	// it moves. It has been moving for a while before anybody says so
	const float Rise = FMath::Max(Now, T + 3.2f);
	if (bFaces) { Out(Rise, false); Now = Rise + 1.8f; }
	if (Moves >= 0) { Now = Say(FMath::Max(Now, Rise + 1.8f)) + 0.35f; }
	const int32 Left = Lines.Num() - Next;
	if (Left > 0) { Now = Say(Now + 0.4f) + 0.3f; }
	const float Stands = Tune(Now);
	Sleeper({ FVector(Rise, 0, 0), FVector(Rise + (Stands - Rise) * 0.55, 1, 0), FVector(Stands, 2, 0), FVector(Stands + 7., 2, 1) });
	if (Next < Lines.Num())
	{
		// what it does to whoever sees it
		const float Look = FMath::Max(Now, Rise + 8.f);
		Faces(Look);
		Now = Look + 0.7f;
		while (Next < Lines.Num()) { Now = Say(Now) + 0.5f; }
	}
	// and the last picture is of nothing but that
	const float Last = FMath::Min(FMath::Max(Now + 0.6f, Rise + 9.f), Stands - 4.f > Now ? Stands - 4.f : Now + 0.6f);
	Out(Last, true, 470., 70.f);
	S.Length = FMath::Max(Stands + 9.f, Last + 8.f) + Speed;
	EyeOpens();
}

// ------------------------------------------------------------------ the endings that end on the ice

/** You go a little closer. */
void FWREnding::Closer()
{
	S.Name = TEXT("a little closer");
	DawnSide = -4000.; DawnFar = 220000.;
	DawnSet(0.f, 0., 6000.f);
	Dock();
	const FString Friend = D.Game->GetCallFriend(); // whoever stayed with you to shout is the one who is left on the dock
	Nobody(0.f, { TEXT("player"), Friend });
	if (Friend.Len()) { Here(Friend, 0.f, 60, 90, -8.f, nullptr, 0.f); }
	Ours(0.f, 2350);
	CarAboard(0.001f); S.During.bCar = true; S.During.CarAt = S.After.CarAt;
	// from the end of the dock: you are down on the ice already
	Here(TEXT("player"), 0.f, 150, -40, 0.f, TEXT("call_her"), 0.f, [](FMoPlayer& P, FWRMoment&) { MoGo(P, 4.2f, { MoFlat(FVector(P.Keys[0].Path[0].X + 1500, P.Keys[0].Path[0].Y + 60, 0)) }, 74.f); });
	Still(0.f, V(-430, 120, 230), V(4000, -330, 60), 46.f);
	float T = Say(1.8f) + 1.f;
	// your face. The lamp on the dock is behind you, and it gets smaller
	const float Near = FMath::Max(T, 6.5f);
	Here(TEXT("player"), Near, 760, 0, 0.f, nullptr, 0.f, [Near](FMoPlayer& P, FWRMoment&) { const FVector2D At_ = P.Keys.Last().Path[0]; MoGo(P, Near + 0.02f, { At_ + FVector2D(1600, 0) }, 62.f); });
	Still(Near, V(1330, 120, 142), V(800, -10, 138), 32.f);
	T = Say(Near + 1.2f) + 1.2f;
	const float Cut = T;
	Dark(Cut, 0.7f, 1.6f);
	bDawn = true;
	// among them now
	for (int32 i = 0; i < 7; ++i)
	{
		static const TCHAR* Who[7] = { TEXT("hall1"), TEXT("north1"), TEXT("mourner_woman"), TEXT("roofer"), TEXT("wife"), TEXT("cellarman"), TEXT("queue_man") };
		static const double Spot[7][2] = { { 2620, -330 }, { 2790, 180 }, { 3050, -80 }, { 3120, 420 }, { 3380, -470 }, { 3600, 90 }, { 2560, 520 } };
		FMoPlayer* P = Stranger(*FString::Printf(TEXT("called%d"), i), Who[i], V(Spot[i][0], Spot[i][1]), 3.f - i, TEXT("called_stand"));
		D.BareFeet(*P, true);
	}
	Here(TEXT("player"), Cut, 2380, -70, 0.f, TEXT("stand_dead"), 0.f);
	const auto Among = [&](float At_, bool bLast) { const FVector Eye = V(1900, 60, 168), Look = V(DawnFar, DawnSide + DawnFar * (bLast ? 0.22 : 0.05), DawnFar * 0.13); if (bLast) { Keep(At_, Eye, Look, 70.f); } else { Still(At_, Eye, Look, 66.f); } };
	Among(Cut, false);
	float Now = Say(Cut + 1.5f) + 0.4f;
	const float Rise = Now;
	while (Next < Lines.Num() && !Lines[Next].Text.Contains(TEXT("I'm not cold"))) { Now = Say(Now) + 0.4f; }
	const float Stands = Tune(Now);
	Sleeper({ FVector(Rise, 0, 0), FVector(Rise + (Stands - Rise) * 0.55, 1, 0), FVector(Stands, 2, 0), FVector(Stands + 7., 2, 1) });
	const float Face1 = Now + 3.f;
	Still(Face1, V(2590, -170, 158), V(2380, -66, 158), 34.f);
	Now = Face1 + 1.2f;
	while (Next < Lines.Num()) { Now = Say(Now) + 0.6f; }
	// from the dock again: which of them was you?
	const float Last = Now + 1.4f;
	const FVector Eye = V(-430, 120, 230);
	Keep(Last, Eye, V(DawnFar, DawnSide + DawnFar * 0.22, DawnFar * 0.13), 70.f);
	S.Length = FMath::Max(Stands + 9.f, Last + 9.f);
	EyeOpens();
}

/** Two of you walk up the road, and do not turn round. */
void FWREnding::Road()
{
	S.Name = TEXT("don't look back");
	DawnSide = -2000.; DawnFar = 215000.;
	DawnSet(0.f, 0., 6000.f);
	Dock();
	const FString Mine = D.Game->GetReturned().Num() ? D.Game->GetReturned()[0] : FString(), You = TEXT("player"), Friend = D.Game->GetCallFriend();
	Nobody(0.f, { You, Friend });
	if (Friend.Len()) { Here(Friend, 0.f, 60, -140, 10.f, nullptr, 0.f); }
	CarAboard(0.001f); S.During.bCar = true; S.During.CarAt = S.After.CarAt;
	// the one who came back is not in the party: they are one more player, by their own looks
	FMoPlayer* Them = Mine.Len() ? Stranger(TEXT("back0"), *Mine, V(230, 40), 180.f, TEXT("cold_feet")) : nullptr;
	if (Them) { D.BareFeet(*Them, true); }
	Here(You, 0.f, 150, -26, 20.f, TEXT("hold_shoulder"), 0.f);
	// the two of them on the ice, and behind them everybody who did not hear you
	Still(0.f, V(-190, -90, 150), V(900, 130, 128), 44.f);
	float T = Say(1.6f) + 0.4f;
	T = Until(TEXT("wind's stopped"), T, 0.4f) + 0.6f;
	bDawn = true;
	const float Wide = T;
	Still(Wide, V(-560, 150, 190), V(DawnFar, DawnSide + DawnFar * 0.05, DawnFar * 0.13), 66.f);
	float Now = Say(Wide + 0.8f) + 0.4f;
	const float Rise = Now;
	const int32 Noise = Find(TEXT("behind us"));
	while (Next < Lines.Num() && (Noise == INDEX_NONE || Next < Noise)) { Now = Say(Now) + 0.4f; }
	const float Stands = Tune(Now);
	Sleeper({ FVector(Rise, 0, 0), FVector(Rise + (Stands - Rise) * 0.5, 1, 0), FVector(Stands, 2, 0), FVector(Stands + 7., 2, 1) });

	// the road up from the harbor. They come towards us, and it is behind them and gets bigger than the sky
	const float Up = FMath::Max(Now + 0.6f, Wide + 7.f);
	const double High = 330.;
	const FRotator Slope(-6.f, 180.f, 0.f);
	D.ApplyArtSurface(D.Box(D.Root, V(-6400, 0, High - 40), FVector(9000, 900, 80), FLinearColor(0.75f, 0.8f, 0.9f)), TEXT("snow_ground"), 14.f);
	for (int32 i = 0; i < 9; ++i) { D.Box(D.Root, V(-2300 - 520 * i, i % 2 ? 330 : -330, High + 60), FVector(9, 9, 120), FLinearColor(0.12f, 0.03f, 0.02f)); }
	const double Begin = -3300.;
	Here(You, Up, Begin, -44, 180.f, nullptr, (float)High, [Up](FMoPlayer& P, FWRMoment&) { const FVector2D A = P.Keys.Last().Path[0]; MoGo(P, Up + 0.02f, { A - FVector2D(9000, 0) }, 72.f); });
	if (Friend.Len()) { Here(Friend, Up, Begin + 90, -130, 180.f, nullptr, (float)High, [Up](FMoPlayer& P, FWRMoment&) { const FVector2D A = P.Keys.Last().Path[0]; MoGo(P, Up + 0.02f, { A - FVector2D(9000, 0) }, 72.f); }); }
	if (Them)
	{
		MoPlace(*Them, Up, MoFlat(V(Begin + 14, 34)), 180.f); MoGo(*Them, Up + 0.02f, { MoFlat(V(Begin - 9000, 34)) }, 72.f);
		const float Z0 = (float)O.Z, Z1 = Z0 + (float)High; Run([Them, Up, Z0, Z1](float A) { Them->Z = A < Up ? Z0 : Z1; });
	}
	Still(Up, V(-4100, 60, High + 138), V(DawnFar, DawnSide, DawnFar * 0.105), 40.f);
	Now = Say(Up + 0.8f) + 0.5f;
	// close: they look at the road and nowhere else
	const float Close = Now;
	const double At1 = Begin - 72. * (Close - Up);
	FWRSeqCam& Go = MoCut(S, Close, V(At1 - 250, -20, High + 150), V(At1 - 250 - 72. * 30., -20, High + 150), V(At1, 0, High + 146), V(At1 - 72. * 30., 0, High + 146), 40.f, 0.05f);
	Go.Stop = 30.f;
	while (Next < Lines.Num()) { Now = Say(Now) + 0.8f; }
	const float Last = FMath::Max(Now + 0.8f, Stands - 6.f);
	const double At2 = Begin - 72. * (Last - Up);
	D.AddPointLight(D.Root, V(At2 - 400, -60, High + 260), FLinearColor(1.f, 0.8f, 0.6f), 14.f, 700.f, true);
	S.Length = FMath::Max(Stands + 8.f, Last + 9.f);
	// they go past, and there is only the road and what is behind it
	Keep(Last, V(At2 - 620, 190, High + 132), V(DawnFar, DawnSide + DawnFar * 0.24, DawnFar * 0.13), 70.f);
	EyeOpens();
}

/** They have heard. One turns round, then whoever stands beside them, then all of them. It closes its hands and lies down. */
void FWREnding::Sleeps()
{
	S.Name = TEXT("it lies down again");
	DawnSide = 5000.; DawnFar = 225000.;
	DawnSet(0.f, 0., 6000.f);
	bDawn = true;
	Dock();
	const FString You = TEXT("player"), Friend = D.Game->GetCallFriend();
	const TArray<FString> Mine = D.Game->GetReturned();
	Nobody(0.f, { You, Friend });
	if (Friend.Len()) { Here(Friend, 0.f, 330, -190, 4.f, nullptr, 0.f); }
	CarAboard(0.001f); S.During.bCar = true; S.During.CarAt = S.After.CarAt;
	FMoPlayer* Them = Mine.Num() ? Stranger(TEXT("back0"), *Mine[0], V(330, 6), -8.f, TEXT("cold_feet")) : nullptr;
	if (Them) { D.BareFeet(*Them, true); }
	Here(You, 0.f, 300, -92, 0.f, nullptr, 0.f);
	// the ones who stand near enough to see it on their faces. In no order: each when the one beside them has said a name
	static const TCHAR* Who[8] = { TEXT("mourner_woman"), TEXT("hall1"), TEXT("roofer"), TEXT("wife"), TEXT("north1"), TEXT("queue_man"), TEXT("hall3"), TEXT("cellarman") };
	static const double Spot[8][2] = { { 1180, 60 }, { 1310, 230 }, { 1240, -190 }, { 1650, 110 }, { 1560, 420 }, { 1800, -330 }, { 2150, 260 }, { 2300, -90 } };
	for (int32 i = 0; i < 8; ++i)
	{
		FMoPlayer* P = Stranger(*FString::Printf(TEXT("turn%d"), i), Who[i], V(Spot[i][0], Spot[i][1]), 2.f * (i % 3), TEXT("called_stand"));
		D.BareFeet(*P, true);
		const float Go = 2.2f + 1.05f * i;
		MoAct(M, *P, Go, i == 0 ? TEXT("called_wake") : TEXT("stand_dead"), true, 0.7f);
		MoFace(*P, Go + (i ? 0.4f : 2.2f), i % 2 ? 178.f : -178.f, 1.3f);
		MoGo(*P, Go + (i ? 2.f : 4.2f), { MoFlat(V(500, Spot[i][1] * 0.8 + 130)), MoFlat(V(-900, 420 + 40 * i)) }, 92.f + 5.f * (i % 3));
	}
	// and then the rest of them, group after group
	for (int32 g = 0; g < OnIce.Num(); ++g)
	{
		TWeakObjectPtr<USceneComponent> C = OnIce[g]; const FVector Home = V(0, 0); const float Go = 9.f + 2.4f * g;
		Run([C, Home, Go](float T) { if (C.IsValid()) { C->SetWorldLocation(Home - FVector(95. * FMath::Max(0.f, T - Go), 0, 0)); } });
	}
	Still(0.f, V(-120, 130, 176), V(1500, -10, 118), 48.f);
	float T = Say(1.8f) + 0.8f;
	T = FMath::Max(T, 6.4f);
	Still(T, V(980, -330, 158), V(1240, 130, 146), 44.f); // among them: every one of them says a name
	T = Say(T + 0.6f) + 1.2f;
	const float Wide = T;
	Sleeper({ FVector(0, 2, 1), FVector(Wide + 1., 2, 1), FVector(Wide + 7., 2, 0), FVector(Wide + 8., 2, 0), FVector(Wide + 19., 1, 0), FVector(Wide + 31., 0, 0) });
	const FVector Eye = V(-300, 110, 190);
	Still(Wide, Eye, V(DawnFar, DawnSide + DawnFar * 0.04, DawnFar * 0.13), 68.f);
	T = Say(Wide + 2.2f) + 0.5f;
	// the two of you. It is only a ridge again, and nobody looks at it any more
	const float Two = FMath::Max(T, Wide + 13.f);
	if (Them) { MoFace(*Them, Two + 3.6f, -120.f, 1.4f); }
	Still(Two, V(590, -150, 156), V(300, -44, 150), 42.f);
	T = Two + 0.8f;
	while (Next < Lines.Num() && !Lines[Next].Text.Contains(TEXT("Come on, everybody"))) { T = Say(T) + 0.6f; }
	const float Last = FMath::Max(T + 0.3f, Wide + 22.f);
	S.Length = Last + 13.f;
	Here(You, Last, 390, 0, 172.f, TEXT("wave"), 0.f);
	if (Them) { MoPlace(*Them, Last, MoFlat(V(470, -110)), 176.f); MoGo(*Them, Last + 0.8f, { MoFlat(V(-900, -420)) }, 70.f); }
	Keep(Last, Eye, V(DawnFar, DawnSide + DawnFar * 0.2, DawnFar * 0.08), 58.f);
	while (Next < Lines.Num()) { T = Say(FMath::Max(T, Last + 0.5f)) + 0.4f; }
}

/** The harbor from the road above it. There is no water left for the ferry. */
void FWREnding::Solid()
{
	S.Name = TEXT("solid");
	DawnSide = 9000.; DawnFar = 215000.;
	const double High = 2600.;
	DawnSet(0.f, High, 15000.f);
	CarAboard(0.001f); S.During.bCar = true; S.During.CarAt = S.After.CarAt;
	Nobody(0.f, [&]() { TArray<FString> A = Party; A.Add(TEXT("player")); return A; }());
	// the road, and the rail you stand at
	D.ApplyArtSurface(D.Box(D.Root, V(-900, 0, High - 40), FVector(1800, 5000, 80), FLinearColor(0.75f, 0.8f, 0.9f)), TEXT("snow_ground"), 12.f);
	for (int32 i = -5; i <= 5; ++i) { D.Box(D.Root, V(14, i * 200, High + 30), FVector(12, 12, 70), FLinearColor(0.1f, 0.09f, 0.08f)); }
	D.Box(D.Root, V(4, 0, High + 58), FVector(6, 2200, 26), FLinearColor(0.2f, 0.2f, 0.21f));
	// the ferry, every window lit, and white all round her
	const FVector Ship = V(12500, 700);
	USceneComponent* Boat = D.AddGroup(D.Root, Ship, FRotator(0, 24, 0));
	D.Box(Boat, FVector(0, 0, 150), FVector(3600, 900, 420), FLinearColor(0.02f, 0.035f, 0.07f)); D.Box(Boat, FVector(-120, 0, 500), FVector(2700, 760, 300), FLinearColor(0.5f, 0.51f, 0.5f)); D.Box(Boat, FVector(500, 0, 740), FVector(700, 560, 190), FLinearColor(0.5f, 0.51f, 0.5f));
	for (int32 i = 0; i < 12; ++i) { D.Box(Boat, FVector(-1300 + 205 * i, -384, 520), FVector(110, 6, 80), FLinearColor(1.f, 0.72f, 0.42f) * 2.4f, FRotator::ZeroRotator, true); }
	D.AddShape(Boat, D.Cylinder, FVector(-600, 0, 800), FRotator::ZeroRotator, FVector(2.4f, 2.4f, 3.f), FLinearColor(0.3f, 0.05f, 0.03f));
	D.AddPointLight(Boat, FVector(0, -900, 500), FLinearColor(1.f, 0.76f, 0.48f), 900.f, 5000.f, false);

	static const double Side[7] = { -64, -142, 34, -222, 112, 196, -304 };
	Here(TEXT("player"), 0.f, -70, Side[0], 0.f, nullptr, (float)High);
	for (int32 i = 0; i < Party.Num(); ++i) { Here(Party[i], 0.f, -66 - 11 * (i % 3), Side[FMath::Min(i + 1, 6)] - (i > 5 ? 80 * (i - 5) : 0), i % 2 ? 7.f : -5.f, nullptr, (float)High); }
	const FVector Eye = V(-430, 96, High + 190);
	const auto Harbor = [&](float At_, bool bLast) { const FVector Look = Eye + FVector(20000, bLast ? 5600 : 700, bLast ? 1300 : -2500); if (bLast) { Keep(At_, Eye, Look, 72.f); } else { Still(At_, Eye, Look, 54.f); } };
	Harbor(0.f, false);
	float T = 1.8f;
	const int32 Stopped = Find(TEXT("wind's stopped"));
	int32 n = 0;
	while (Next < Lines.Num() && (Stopped == INDEX_NONE || Next < Stopped))
	{
		if (n == 2) { Still(T, V(250, -170, High + 150), V(-60, Party.Num() ? -58 : -60, High + 150), Party.Num() ? 46.f : 34.f); T += 0.4f; }
		if (n == 5) { Harbor(T, false); T += 0.4f; }
		T = Say(T) + 0.35f; ++n;
	}
	bDawn = true;
	Harbor(T + 0.2f, true);
	T = Say(T + 1.f) + 0.5f;
	const float Rise = T;
	const int32 Breaks = Find(TEXT("ice is breaking"));
	while (Next < Lines.Num() && (Breaks == INDEX_NONE || Next < Breaks)) { T = Say(T) + 0.4f; }
	const float Stands = Tune(T), Lift = T + 5.f;
	Sleeper({ FVector(Rise, 0, 0), FVector(Rise + (Stands - Rise) * 0.5, 1, 0), FVector(Stands, 2, 0), FVector(Stands + 7., 2, 1) });
	// its arm is under her
	{
		TWeakObjectPtr<USceneComponent> B = Boat;
		TArray<TWeakObjectPtr<USceneComponent>> Slabs;
		for (int32 i = 0; i < 7; ++i) { UStaticMeshComponent* Slab = D.Box(D.Root, Ship + FVector(-2600 + 800 * i, -500 + 330 * (i % 3), -190), FVector(1300, 1700, 260), FLinearColor(0.42f, 0.5f, 0.58f), FRotator(0, 17 * i, 0)); D.ApplyArtSurface(Slab, TEXT("snow_ground"), 6.f); Slabs.Add(Slab); }
		Run([B, Slabs, Ship, Lift](float A)
		{
			const float K = MoEase((A - Lift) / 13.f);
			if (B.IsValid()) { B->SetWorldLocationAndRotation(Ship + FVector(0, 0, 900. * K), FRotator(9.f * K, 24, -6.f * K)); }
			for (int32 i = 0; i < Slabs.Num(); ++i) { if (Slabs[i].IsValid()) { const float Q = MoEase((A - Lift + 1.f - 0.5f * i) / 12.f); Slabs[i]->SetWorldLocationAndRotation(Ship + FVector(-2600 + 800 * i, -500 + 330 * (i % 3), -190 + (560 + 70 * (i % 4)) * Q), FRotator((i % 2 ? 13.f : -10.f) * Q, 17.f * i, (i % 3 - 1) * 12.f * Q)); } }
		});
	}
	T = FMath::Max(T, Lift + 1.f);
	while (Next < Lines.Num()) { T = Say(T) + 0.6f; }
	S.Length = FMath::Max(Stands + 9.f, T + 5.f);
	EyeOpens();
}

/** What the marshal asks is asked at your window, before you are on board. Returns when it has been said, or 0: there is nothing of that in this ending. */
float FWREnding::Gate()
{
	const int32 Dawn1 = DawnLine();
	int32 Asked = -1;
	for (int32 i = Next; i < (Dawn1 < 0 ? Lines.Num() : Dawn1); ++i) { if (Lines[i].Speaker == TEXT("marshal")) { Asked = i; } }
	if (Asked < 0) { return 0.f; }
	InCar(FVector(700, -40, 0));
	FMoPlayer* Marshal = Stranger(TEXT("marshal"), TEXT("marshal"), OnCar(Seat.X + 4, 134, bTall ? 112. : 0.), -90.f, TEXT("page_read"));
	D.HoldProp(Marshal, FMoProp::Page);
	D.AddPointLight(D.Root, OnCar(Seat.X + 60, 104, Seat.Z + 62), FLinearColor(1.f, 0.86f, 0.66f), 3.5f, 480.f, true);
	Still(0.f, OnCar(Front + 215, -92, Seat.Z + 66), OnCar(Seat.X - 24, 26, Seat.Z + 44), 38.f);
	float T = 1.6f;
	bool bYou = false;
	while (Next <= Asked)
	{
		if (!bYou && Next && Lines[Next].Speaker == TEXT("player")) { Driver(T); bYou = true; }
		T = Say(T) + 0.35f;
	}
	T += 0.8f;
	Marshal->Until = T;
	Dark(T, 0.7f, 1.6f);
	return T;
}

/** The endings that are said at the rail: whoever you lost is on your mind, and then it is light. */
void FWREnding::Aboard()
{
	const bool bOver = Id == TEXT("one_over");
	S.Name = FString(TEXT("the ferry: ")) + Id;
	DawnSide = 6000.; DawnFar = 225000.;
	const float G = Gate();
	DawnSet(G, 900., 26000.f);
	Rail();
	CarAboard(G + 0.001f); if (G <= 0.f) { S.During.bCar = true; S.During.CarAt = S.After.CarAt; }
	TArray<FString> With = Party;
	FString Goes;
	if (bOver)
	{
		const int32 Leaves = Find(TEXT("Down to the others"));
		if (Leaves != INDEX_NONE) { Goes = Lines[Leaves].Speaker; With.Remove(Goes); }
	}
	TArray<FString> All = Party; All.Add(TEXT("player"));
	Nobody(G, All);
	const FVector Behind = V(-330, 150, Floor + 176);
	Here(TEXT("player"), G, -190, -64, bOver ? 40.f : 0.f, nullptr, (float)Floor);
	static const double Side[6] = { -150, 60, -240, 330, 420, -330 };
	for (int32 i = 0; i < With.Num(); ++i) { Here(With[i], G, -230 - 14 * (i % 3), Side[i % 6], bOver ? 20.f : 0.f, TEXT("coats"), (float)Floor); }
	if (Goes.Len())
	{
		// on the wrong side of the rail, with nothing on their hands. A child stands at it, on this side
		Here(Goes, G, Goes == TEXT("toby") ? -34 : 26, 150, 0.f, TEXT("called_stand"), (float)Floor);
		static const TCHAR* Who[4] = { TEXT("husband"), TEXT("mourner_man2"), TEXT("wife"), TEXT("hall3") };
		for (int32 i = 0; i < 4; ++i)
		{
			FMoPlayer* P = Stranger(*FString::Printf(TEXT("aboard%d"), i), Who[i], V(-520, -330 + 210 * i + (i == 2 ? 60 : 0), Floor), 10.f, TEXT("stand_dead"));
			const float Go = G + 11.f + 2.6f * i; const double Y = P->At.Y;
			MoGo(*P, Go, { FVector2D(O.X + DawnAt.X - 46, Y) }, 48.f); MoAct(M, *P, Go + 11.f, TEXT("rail"), true, 1.f);
		}
	}
	Still(G, V(150, -210, Floor + 156), V(-210, -30, Floor + 146), 46.f);
	const int32 Stopped = DawnLine();
	float T = G + 1.8f;
	while (Next < Lines.Num() && Next < Stopped) { T = Say(T) + 0.4f; }
	if (!bOver) { Dawn(T + 0.8f, With); MoOpen(); return; }
	bDawn = true;
	// one of yours is standing there, and does not hold on to anything
	const float There = T;
	Still(There, V(-440, -190, Floor + 172), V(160, 170, Floor + 142), 50.f);
	T = There + 0.6f;
	int32 Moves = Next; while (Moves < Lines.Num() && !DaMoves(Lines[Moves])) { ++Moves; }
	while (Next < Moves && Next < Lines.Num()) { T = Say(T) + 0.35f; }
	const float Rise = T;
	Out(Rise, false, 560.);
	T = Say(Rise + 1.4f) + 0.35f;
	T = Say(T) + 0.3f;
	const float Stands = Tune(T);
	Sleeper({ FVector(Rise - 0.5, 0, 0), FVector(Rise + (Stands - Rise) * 0.5, 1, 0), FVector(Stands, 2, 0), FVector(Stands + 7., 2, 1) });
	const float Hers1 = FMath::Max(T, Rise + 6.f);
	Still(Hers1, V(230, 20, Floor + 160), V(20, 150, Floor + 156), 40.f); // their face, and everybody who has got up behind them
	T = Hers1 + 0.5f;
	while (Next < Lines.Num()) { T = Say(T) + 0.3f; }
	Out(T + 0.6f, true, 560., 70.f);
	S.Length = FMath::Max(Stands + 9.f, T + 8.f);
	MoOpen();
}

// ------------------------------------------------------------------ calling them off the ice

/** You have let the ferry go. A page of the rules (UWRGame::CallNext): what came of the last call, and then the next name.
 * It is still snowing a little: the wind stops only when all of them have been called. */
void FWREnding::Call()
{
	const FWRScreen& Page = D.Game->GetScreen();
	const FString How = Page.Act.Mid(7), You = TEXT("player"), Friend = D.Game->GetCallFriend(), Whom = Page.ActWho;
	const TArray<FString> Out_ = D.Game->GetCallIds(), Returned = D.Game->GetReturned();
	FString Was, Of;
	for (const TCHAR* K : { TEXT("open"), TEXT("back"), TEXT("bell"), TEXT("wrong"), TEXT("lost") }) { const FString Kind(K); if (Page.ActWas.Num() && Page.ActWas[0].StartsWith(*(Kind + TEXT(":")))) { Was = Kind; Of = Page.ActWas[0].Mid(Kind.Len() + 1); } }
	int32 Before = 0; // how many lines belong to the last answer
	for (int32 i = 0; i < FMath::Min(Page.ActParas, Page.Paras.Num()); ++i) { Before += WRLines::Split(Page.Paras[i], D.Game->FindTemplate(Page.Paras[i]), D.NameToId).Num(); }
	S.Name = TEXT("calling them off the ice: ") + How;
	bDawn = true;
	DawnSide = -4000.; DawnFar = 220000.;
	DawnSet(0.f, 0., 6000.f);
	Clear(0.f, 0.004f, 0.3f);
	Dock();
	Sleeper({ FVector(0, 0, 0), FVector(1, 0, 0) }); // a mountain, so far
	Nobody(0.f, { You, Friend });
	CarAboard(0.001f); S.During.bCar = true; S.During.CarAt = S.After.CarAt;
	Air(0.f, TEXT("wind1"), 0.45f);

	// ---------- who stands where
	const double Mine[2] = { 150, -40 };
	Here(You, 0.f, Mine[0], Mine[1], 0.f, nullptr, 0.f);
	if (Friend.Len()) { Here(Friend, 0.f, 70, -150, 6.f, nullptr, 0.f); }
	static const double Spots[3][2] = { { 700, 30 }, { 830, 330 }, { 960, -130 } }, Beside[3][2] = { { 150, 262 }, { 84, 350 }, { 60, -270 } };
	TMap<FString, FMoPlayer*> Them;
	TMap<FString, FVector2D> Spot;
	const int32 Now_ = Whom.Len() ? Out_.IndexOfByKey(Whom) : Out_.Num();
	int32 n = 0;
	for (int32 i = 0; i < FMath::Min(3, Out_.Num()); ++i)
	{
		const FString& Who = Out_[i];
		const bool bHere = Returned.Contains(Who) && Who != Of, bLost = i < Now_ && !Returned.Contains(Who) && Who != Of;
		const FVector2D At_ = bHere ? FVector2D(Beside[n][0], Beside[n][1]) : FVector2D(Spots[i][0] + (bLost ? 420. : 0.), Spots[i][1]);
		if (Returned.Contains(Who)) { ++n; }
		FMoPlayer* P = Stranger(*(TEXT("ice_") + Who), *Who, V(At_.X, At_.Y), bHere ? 168.f : 0.f, bHere ? TEXT("cold_feet") : TEXT("called_stand"));
		if (!P) { continue; }
		D.BareFeet(*P, true);
		Them.Add(Who, P); Spot.Add(Who, At_);
	}
	static const TCHAR* Others[5] = { TEXT("hall1"), TEXT("mourner_woman"), TEXT("roofer"), TEXT("wife"), TEXT("north1") };
	static const double Stand[5][2] = { { 1500, -420 }, { 1720, 120 }, { 1950, 560 }, { 2100, -160 }, { 2500, 260 } };
	for (int32 i = 0; i < 5; ++i) { D.BareFeet(*Stranger(*FString::Printf(TEXT("called%d"), i), Others[i], V(Stand[i][0], Stand[i][1]), 3.f - i, TEXT("called_stand")), true); }

	// from behind you: how far it is to them. It is the picture you decide in
	const auto Far = [&](float At_, bool bKeep) { const FVector Eye = V(-270, 96, 182), Look = V(2000, bKeep ? 150 : 60, 60); if (bKeep) { Keep(At_, Eye, Look, 46.f); } else { Still(At_, Eye, Look, 46.f); } };
	// their face, from out there. Behind them, small and lit, you
	const auto Face = [&](const FString& Who, float At_) { const FVector2D P = Spot.FindRef(Who); Still(At_, V(P.X + 176, P.Y + 62, 158), V(P.X - 10, P.Y - 14, 152), 38.f); };

	float T = 0.f;
	FMoPlayer* Last = Them.FindRef(Of);
	if (Was == TEXT("open"))
	{
		FMoPlayer* Marshal = Stranger(TEXT("marshal"), TEXT("marshal"), V(-150, 210), -30.f, TEXT("page_read"));
		D.HoldProp(Marshal, FMoProp::Page);
		Still(0.f, V(470, -190, 152), V(60, -10, 134), 42.f);
		T = 1.6f;
		int32 Turn = -1; // the marshal, and what you answer. After that all of you look at the ice
		for (int32 i = Next; i < Before; ++i) { if (Lines[i].Speaker == TEXT("marshal")) { Turn = i + 2; } }
		while (Next < Before)
		{
			if (Next == Turn) { Marshal->Until = T; Far(T, false); T += 0.6f; }
			T = Say(T) + 0.45f;
		}
		Marshal->Until = FMath::Min(Marshal->Until, T);
	}
	else if (Last && (Was == TEXT("back") || Was == TEXT("bell")))
	{
		// a face that has to find out where it is. Then the way back to you, which is not far and takes long
		if (Was == TEXT("bell")) { Sound(0.4f, TEXT("handbell"), 0.9f); Sound(1.6f, TEXT("handbell"), 0.8f); }
		const FVector2D P = Spot.FindRef(Of);
		const int32 Slot = FMath::Clamp(Returned.IndexOfByKey(Of), 0, 2);
		MoAct(M, *Last, 0.6f, TEXT("called_wake"), true, 0.5f);
		Face(Of, 0.f);
		T = 2.4f;
		while (Next < Before) { const bool bTheirs = Lines[Next].Speaker == Of; T = Say(T) + 0.4f; if (bTheirs) { break; } }
		const float Cut = FMath::Max(T, 4.2f);
		const FVector Goal = V(Beside[Slot][0], Beside[Slot][1]);
		MoPlace(*Last, Cut, MoFlat(V(P.X, P.Y)), 150.f);
		MoFace(*Last, Cut + 0.01f, 180.f, 0.5f);
		MoGo(*Last, Cut + 0.5f, { MoFlat(V(P.X - 180, P.Y * 0.8)), MoFlat(Goal) }, 78.f);
		MoAct(M, *Last, Cut + 0.6f + (float)(P.X - Beside[Slot][0]) / 74.f, TEXT("cold_feet"), true, 0.6f);
		Far(Cut, false);
		T = Cut + 0.5f;
		while (Next < Before) { T = Say(T) + 0.45f; }
		T = FMath::Max(T, Cut + 1.f + (float)(P.X - Beside[Slot][0]) / 74.f);
	}
	else if (Last)
	{
		// half round, and no further
		MoFace(*Last, 0.5f, 74.f, 1.2f);
		Face(Of, 0.f);
		T = 1.5f;
		while (Next < Before) { const bool bTheirs = Lines[Next].Speaker == Of; T = Say(T) + 0.4f; if (bTheirs) { break; } }
		MoFace(*Last, T, 0.f, 1.4f);
		T += 0.9f;
		if (Was == TEXT("lost"))
		{
			Here(You, T, Mine[0], Mine[1], 0.f, TEXT("call_her"), 0.f);
			Far(T, false);
			Last->Gait = M.Find(TEXT("called_walk")); Last->Stride = (float)M.Moves[TEXT("called_walk")][TEXT("stride")].N();
			MoGo(*Last, T + 1.f, { MoFlat(V(Spot.FindRef(Of).X + 420., Spot.FindRef(Of).Y)) }, 46.f);
			T += 0.5f;
			while (Next < Before) { T = Say(T) + 0.45f; }
			T += 1.6f;
		}
	}
	while (Next < Before) { T = Say(T) + 0.4f; }

	if (How == TEXT("next") && Whom.Len())
	{
		Here(You, T, Mine[0], Mine[1], (float)FMath::RadiansToDegrees(FMath::Atan2(Spot.FindRef(Whom).Y - Mine[1], Spot.FindRef(Whom).X - Mine[0])), TEXT("call_her"), 0.f);
		Far(T, false);
		T += 0.5f;
		while (Next < Lines.Num() && Lines[Next].Speaker != Whom) { T = Say(T) + 0.4f; }
		if (Next < Lines.Num()) { Face(Whom, T); T += 0.6f; while (Next < Lines.Num()) { T = Say(T) + 0.4f; } T += 0.5f; }
	}
	while (Next < Lines.Num()) { T = Say(T) + 0.4f; }
	if (How == TEXT("end"))
	{
		// what there is of you, at the end of a dock, and the rest of them
		Keep(T, V(-620, 120, 236), V(1800, 520, 40), 52.f);
		S.Length = T + 3.4f;
	}
	else { Far(T, true); S.Length = T + 1.8f; }
	if (Was == TEXT("open")) { MoOpen(); }
}
