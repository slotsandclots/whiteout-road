// More of the stops of events_more.json: s_cells, s_vet, s_cellar, s_table. Included by WRStops.inl, whose FWRStop has the places, the light and the onlookers. docs/moments.md, "The stops".

namespace
{
	const FLinearColor SbSnow(0.7f, 0.75f, 0.82f), SbIron(0.03f, 0.031f, 0.034f), SbBlack(0.006f, 0.006f, 0.007f), SbCold(0.58f, 0.7f, 1.f), SbWhite(0.6f, 0.6f, 0.56f);
	/** Letters out of strokes, for what somebody has painted: four numbers a stroke, from and to, across and up, 0 to 1. */
	TArray<float> SbStrokes(TCHAR C)
	{
		switch (C)
		{
		case 'A': return { 0, 0, .5f, 1, .5f, 1, 1, 0, .22f, .38f, .78f, .38f };
		case 'D': return { 0, 0, 0, 1, 0, 1, .7f, .86f, .7f, .86f, 1, .5f, 1, .5f, .7f, .1f, .7f, .1f, 0, 0 };
		case 'E': return { 0, 0, 0, 1, 0, 1, .9f, 1, 0, .52f, .7f, .52f, 0, 0, .95f, 0 };
		case 'F': return { 0, 0, 0, 1, 0, 1, .9f, 1, 0, .52f, .7f, .52f };
		case 'H': return { 0, 0, 0, 1, 1, 0, 1, 1, 0, .5f, 1, .5f };
		case 'I': return { .5f, 0, .5f, 1 };
		case 'K': return { 0, 0, 0, 1, 0, .45f, .9f, 1, .25f, .6f, 1, 0 };
		case 'L': return { 0, 1, 0, 0, 0, 0, .9f, 0 };
		case 'N': return { 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1 };
		case 'O': return { .5f, 1, 0, .6f, 0, .6f, .1f, .15f, .1f, .15f, .6f, 0, .6f, 0, 1, .4f, 1, .4f, .85f, .85f, .85f, .85f, .5f, 1 };
		case 'R': return { 0, 0, 0, 1, 0, 1, .85f, .8f, .85f, .8f, 0, .5f, .3f, .5f, 1, 0 };
		case 'S': return { .9f, .9f, .1f, .85f, .1f, .85f, .15f, .55f, .15f, .55f, .9f, .4f, .9f, .4f, .8f, .05f, .8f, .05f, 0, .05f };
		case 'T': return { .5f, 0, .5f, 1, 0, 1, 1, 1 };
		default: return { .4f, 1, .3f, .7f }; // the apostrophe
		}
	}
}

struct FWRStopB : FWRStop
{
	using FWRStop::FWRStop;
	/** Which of them have scenes of their own. */
	static bool Has(const FString& Id)
	{
		for (const TCHAR* X : { TEXT("s_cells"), TEXT("s_vet"), TEXT("s_cellar"), TEXT("s_table") }) { if (Id == X) { return true; } }
		return false;
	}
	void Intro(const FString& Id);
	void Outcome(const FString& Id, const FString& ChoiceId, const FString& Text);

	// ---------- a room: from the middle of the wall with the front door, so far in, so far to the right, so high

	FTransform Plan;
	float Turned = 0.f;
	double Deep = 0., Half = 0., High0 = 0.;
	void Frame(const FVector& Door, float Yaw, double InDeep, double InHalf, double InHigh);
	FVector Pl(double X, double Y, double Z = 0.) const { return Plan.TransformPosition(FVector(X, Y, Z)); }
	float Tu(float Yaw) const { return Turned + Yaw; }
	static FRotator Rolled(const FRotator& R, float By) { return FRotator(R.Pitch, R.Yaw, R.Roll + By); }
	USceneComponent* Shell(double DoorY, double WinY, const FLinearColor& Wall, const FLinearColor& Floor, const FLinearColor& Outer);
	/** Something that turns about its hinge, from one angle to another, seen in the room. */
	void Swing(const TCHAR* Name, float T0, float T1, float A, float B, float Base0 = 0.f);
	void Shift(USceneComponent* P, float T0, float T1, const FVector& By);
	void Write(USceneComponent* On, const TCHAR* Word, double Y0, double Z0, double Wide, double Tall, double Thick, const FLinearColor& Paint, USceneComponent* Other0 = nullptr, double Split = 0.);
	USceneComponent* Hound(USceneComponent* On, const FVector& Where, float Yaw, int32 i, bool bSits, float Size = 1.f);
	void Barking(float From, float Until);
	TArray<FString> Everybody() const { TArray<FString> All = Party; All.Insert(You, 0); return All; }
	void Lamp(USceneComponent* On, const FVector& Where, float Cd, float Far, bool bShadow = true) { D.AddShape(On, D.Sphere, Where, FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.11f), MoWarm * 9.f, true, false); D.AddPointLight(On, Where + FVector(0, 0, -14), MoWarm, Cd, Far, bShadow); }

	void CellsSet();
	void Cells(const FString& ChoiceId);
	void VetSet();
	void Vet(const FString& ChoiceId);
	void CellarSet();
	void Rattle(const TArray<float>& Times);
	void Cellar(const FString& ChoiceId);
	void TableSet();
	void Table(const FString& ChoiceId, const FString& Text);
	int32 Places() const { return FMath::Min(Party.Num() + 1, 6); }
	FVector Seat0(int32 i) const { static const double X[6] = { 270, 270, 390, 390, 510, 510 }; return FVector(X[i], i % 2 ? 86. : -86., 0); }
};

void FWRStopB::Frame(const FVector& Door, float Yaw, double InDeep, double InHalf, double InHigh)
{
	Plan = FTransform(FRotator(0, Yaw, 0), Door); Turned = Yaw; Deep = InDeep; Half = InHalf; High0 = InHigh;
	// no snow falls in here, also behind the text
	const FVector A = Pl(-6, -Half - 6, -20), B = Pl(Deep + 6, Half + 6, High0);
	const FBox Inside0(FVector(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y), A.Z), FVector(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y), B.Z));
	if (AWRDirector::FSceneLook* Look = D.SceneLooks.Find(Stage))
	{
		const FVector Mid = Pl(Deep * 0.5, 0, 100);
		bool bThere = false;
		for (const FBox& X : Look->Dry) { bThere |= X.IsInside(Mid); }
		if (!bThere) { Look->Dry.Add(Inside0); }
	}
}

USceneComponent* FWRStopB::Shell(double DoorY, double WinY, const FLinearColor& Wall, const FLinearColor& Floor, const FLinearColor& Outer)
{
	USceneComponent* G = Part(TEXT("room"), Pl(0, 0), Turned);
	D.Box(G, FVector(Deep * 0.5, 0, -3.5), FVector(Deep, Half * 2, 8), Floor);
	D.Box(G, FVector(Deep * 0.5, 0, High0 + 4), FVector(Deep + 24, Half * 2 + 24, 8), Wall * 0.8f);
	D.Box(G, FVector(Deep + 6, 0, High0 * 0.5), FVector(12, Half * 2 + 24, High0), Wall);
	for (const float Y : { -1.f, 1.f }) { D.Box(G, FVector(Deep * 0.5, Y * (Half + 6), High0 * 0.5), FVector(Deep, 12, High0), Wall); D.Box(G, FVector(Deep * 0.5, Y * (Half - 1), 8), FVector(Deep, 2, 14), Outer * 0.5f); }
	// the front wall, in and out: a door 92 wide and a window 130 wide
	struct FHole { double A, B, Low, Top; };
	TArray<FHole> Holes; Holes.Add({ DoorY - 46, DoorY + 46, 0, 206 }); Holes.Add({ WinY - 65, WinY + 65, 92, 196 });
	if (Holes[1].A < Holes[0].A) { const FHole X = Holes[0]; Holes[0] = Holes[1]; Holes[1] = X; }
	const auto Piece = [&](double A, double B, double Low, double Top) { if (B - A > 1. && Top - Low > 1.) { D.Box(G, FVector(-3, (A + B) * 0.5, (Low + Top) * 0.5), FVector(6, B - A, Top - Low), Wall); D.Box(G, FVector(-9, (A + B) * 0.5, (Low + Top) * 0.5), FVector(6, B - A, Top - Low), Outer); } };
	double From = -Half - 12;
	for (const FHole& X : Holes)
	{
		Piece(From, X.A, 0, High0); Piece(X.A, X.B, 0, X.Low); Piece(X.A, X.B, X.Top, High0); From = X.B;
		for (const double Y : { X.A, X.B }) { D.Box(G, FVector(-7, Y, (X.Low + X.Top) * 0.5), FVector(17, 7, X.Top - X.Low + 7), Outer * 0.6f); }
		D.Box(G, FVector(-7, (X.A + X.B) * 0.5, X.Top + 3), FVector(18, X.B - X.A + 14, 7), Outer * 0.6f);
	}
	Piece(From, Half + 12, 0, High0);
	D.Box(G, FVector(-7, WinY, 90), FVector(24, 144, 6), Outer * 0.6f); D.Box(G, FVector(-7, WinY, 144), FVector(4, 4, 104), Outer * 0.6f); D.Box(G, FVector(-7, WinY, 150), FVector(4, 130, 4), Outer * 0.6f);
	D.Box(G, FVector(-13, WinY, 95), FVector(12, 140, 6), SbSnow); // snow on the sill
	// the roof hangs over a little, with snow on it
	D.Box(G, FVector(Deep * 0.5 - 20, 0, High0 + 22), FVector(Deep + 90, Half * 2 + 70, 28), SbSnow);
	D.Box(G, FVector(-44, 0, High0 + 6), FVector(70, Half * 2 + 60, 6), Outer * 0.5f);
	// the door opens outwards: its hinge is on the left of who comes in
	USceneComponent* L0 = D.AddGroup(G, FVector(-6, DoorY - 46, 0)); D.SeqNamed.Add(TEXT("leaf"), L0);
	return G;
}

void FWRStopB::Swing(const TCHAR* Name, float T0, float T1, float A, float B, float Base0)
{
	if (USceneComponent* P = Part(Name)) { const FVector X = P->GetComponentLocation(); MoSlide(S, P, T0, T1, X, X, FRotator(0, Tu(Base0 + A), 0), FRotator(0, Tu(Base0 + B), 0)); }
}

void FWRStopB::Shift(USceneComponent* P, float T0, float T1, const FVector& By)
{
	if (P) { const FVector X = P->GetComponentLocation(); const FRotator R = P->GetComponentRotation(); MoSlide(S, P, T0, T1, X, X + By, R, R); }
}

/** A word in the plane that faces whoever comes in: Y to the right, Z up. What begins right of Split hangs on something else. */
void FWRStopB::Write(USceneComponent* On, const TCHAR* Word, double Y0, double Z0, double Wide, double Tall, double Thick, const FLinearColor& Paint, USceneComponent* Other0, double Split)
{
	int32 n = 0;
	for (const TCHAR* Ch = Word; *Ch; ++Ch, ++n)
	{
		if (*Ch == ' ') { Y0 += Wide * 0.7; continue; }
		const TArray<float> St = SbStrokes(*Ch);
		const double Lift = Tall * 0.05 * ((n * 7) % 3 - 1); // in a hurry
		const double W1 = *Ch == '\'' ? Wide * 0.4 : Wide;
		for (int32 i = 0; i + 3 < St.Num(); i += 4)
		{
			const FVector A(0, Y0 + St[i] * W1, Z0 + Lift + St[i + 1] * Tall), B(0, Y0 + St[i + 2] * W1, Z0 + Lift + St[i + 3] * Tall), Way = B - A;
			USceneComponent* To = Other0 && Y0 + W1 * 0.5 > Split ? Other0 : On;
			const FVector Off = To == On ? FVector::ZeroVector : On->GetComponentTransform().InverseTransformPosition(To->GetComponentLocation());
			D.Box(To, (A + B) * 0.5 - Off, FVector(0.8f, Thick, Way.Size() + Thick * 0.7), Paint, FRotator(0, 0, FMath::RadiansToDegrees(FMath::Atan2((float)Way.Y, (float)Way.Z))));
		}
		Y0 += W1 + Wide * 0.32;
	}
}

/** A dog, not a big one. Its head is a part of its own. */
USceneComponent* FWRStopB::Hound(USceneComponent* On, const FVector& Where, float Yaw, int32 i, bool bSits, float Size)
{
	static const FLinearColor Fur[6] = { FLinearColor(0.16f, 0.09f, 0.04f), FLinearColor(0.02f, 0.02f, 0.022f), FLinearColor(0.34f, 0.27f, 0.17f), FLinearColor(0.2f, 0.2f, 0.2f), FLinearColor(0.23f, 0.09f, 0.03f), FLinearColor(0.42f, 0.4f, 0.36f) };
	const FLinearColor A = Fur[i % 6], B = Fur[(i * 5 + 2) % 6];
	USceneComponent* G = D.AddGroup(On, Where, FRotator(0, Yaw, 0)); G->SetRelativeScale3D(FVector(Size * (0.86f + 0.07f * ((i * 3) % 5))));
	D.SeqNamed.Add(FString::Printf(TEXT("hound%d"), i), G);
	const FVector Neck = bSits ? FVector(15, 0, 58) : FVector(33, 0, 60);
	if (bSits)
	{
		D.AddShape(G, D.Sphere, FVector(-3, 0, 33), FRotator(52, 0, 0), FVector(0.66f, 0.27f, 0.32f), A); D.AddShape(G, D.Sphere, FVector(-15, 0, 13), FRotator::ZeroRotator, FVector(0.44f, 0.38f, 0.26f), A);
		for (const float Y : { -6.f, 6.f }) { D.AddShape(G, D.Cylinder, FVector(15, Y, 17), FRotator(4, 0, 0), FVector(0.065f, 0.065f, 0.36f), B); }
	}
	else
	{
		D.AddShape(G, D.Sphere, FVector(0, 0, 43), FRotator::ZeroRotator, FVector(0.82f, 0.25f, 0.28f), A); D.AddShape(G, D.Sphere, FVector(22, 0, 44), FRotator::ZeroRotator, FVector(0.4f, 0.28f, 0.36f), A);
		for (const float X : { -28.f, 24.f }) { for (const float Y : { -7.f, 7.f }) { D.AddShape(G, D.Cylinder, FVector(X + (Y > 0 ? 4 : -3), Y, 18), FRotator(X < 0 ? 7 : -3, 0, 0), FVector(0.065f, 0.065f, 0.38f), B); } }
	}
	D.AddShape(G, D.Cylinder, Neck + FVector(-5, 0, -5), FRotator(-38, 0, 0), FVector(0.15f, 0.14f, 0.26f), A);
	D.AddShape(G, D.Sphere, bSits ? FVector(-36, 6, 6) : FVector(-46, 0, 46), FRotator(bSits ? 0 : (i % 2 ? 48 : -34), 20, 0), FVector(0.34f, 0.06f, 0.07f), B);
	USceneComponent* Hd = D.AddGroup(G, Neck + FVector(4, 0, 8)); D.SeqNamed.Add(FString::Printf(TEXT("muzzle%d"), i), Hd);
	D.AddShape(Hd, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.21f, 0.18f, 0.18f), A); D.AddShape(Hd, D.Sphere, FVector(12, 0, -3), FRotator(-6, 0, 0), FVector(0.19f, 0.09f, 0.09f), B); D.AddShape(Hd, D.Sphere, FVector(21, 0, -2), FRotator::ZeroRotator, FVector(0.035f), SbBlack);
	for (const float Y : { -7.f, 7.f }) { D.AddShape(Hd, i % 3 ? D.Sphere : D.Cone, FVector(-4, Y * 1.1f, i % 3 ? 3 : 11), FRotator(0, 0, i % 3 ? (Y > 0 ? -24 : 24) : 0), FVector(0.05f, 0.04f, 0.13f), B); D.AddShape(Hd, D.Sphere, FVector(8, Y * 0.6f, 3), FRotator::ZeroRotator, FVector(0.024f), FLinearColor(0.5f, 0.42f, 0.26f), false, false); }
	return G;
}

/** All of them at once, none in step. Quiet again behind the text. */
void FWRStopB::Barking(float From, float Until)
{
	TArray<TWeakObjectPtr<USceneComponent>> All;
	for (int32 i = 0; i < 19; ++i) { if (USceneComponent* X = Part(*FString::Printf(TEXT("muzzle%d"), i))) { All.Add(X); } }
	const TFunction<void(float)> Turn = [All, From, Until](float T)
	{
		for (int32 i = 0; i < All.Num(); ++i)
		{
			if (!All[i].IsValid()) { continue; }
			const float P = FMath::Fmod(T * (1.5f + 0.13f * (i % 5)) + 0.37f * i, 1.f), Up1 = T > From && T < Until && (i + (int32)(T * 0.7f)) % 4 ? FMath::Max(0.f, FMath::Sin(P * 12.566f)) * (P < 0.5f ? 1.f : 0.f) : 0.f;
			All[i]->SetRelativeRotation(FRotator(26.f * Up1, 0, 0));
		}
	};
	S.Tick = Turn;
	MoCue(S, S.Length - 0.001f, [Turn, Until]() { Turn(Until + 1.f); });
}

// ------------------------------------------------------------------ one cell locked: the sheriff's office stands in the empty lot across the street

void FWRStopB::CellsSet()
{
	const FLinearColor Wall(0.2f, 0.21f, 0.17f), Oak(0.13f, 0.07f, 0.03f);
	USceneComponent* G = Shell(60, -170, Wall, FLinearColor(0.09f, 0.085f, 0.075f), FLinearColor(0.2f, 0.075f, 0.05f));
	// the front door has a pane in its upper half
	USceneComponent* Lf = Part(TEXT("leaf"));
	D.Box(Lf, FVector(0, 46, 52), FVector(5, 90, 100), Oak); D.Box(Lf, FVector(0, 46, 197), FVector(5, 90, 14), Oak); for (const float Y : { 8.f, 84.f }) { D.Box(Lf, FVector(0, Y, 146), FVector(5, 14, 90), Oak); }
	D.Box(Lf, FVector(0, 78, 96), FVector(13, 4, 4), StTin); Lf->SetRelativeRotation(FRotator(0, 96, 0));
	USceneComponent* Sign = D.AddGroup(G, FVector(-16, -30, 226)); D.Box(Sign, FVector(0, 0, 0), FVector(4, 330, 36), FLinearColor(0.03f, 0.05f, 0.035f)); Write(Sign, TEXT("SHERIFF"), -128, -11, 26, 22, 4, StPaper);
	// three cells side by side across the back. The last one is shut
	const auto Bar = [&](USceneComponent* On, double X, double Y) { D.AddShape(On, D.Cylinder, FVector(X, Y, 128), FRotator::ZeroRotator, FVector(0.026f, 0.026f, 2.56f), SbIron * 1.6f); };
	for (int32 i = 0; i <= 40; ++i) { const double Y = -300 + 15 * i; if (Y > 133 && Y < 217) { continue; } if (Y > -240 && Y < -160) { continue; } if (Y > -40 && Y < 40) { continue; } Bar(G, 520, Y); }
	for (const double Y : { -100., 100. }) { for (int32 i = 0; i < 12; ++i) { Bar(G, 538 + 19 * i, Y); } D.Box(G, FVector(640, Y, 130), FVector(240, 5, 5), SbIron); D.Box(G, FVector(640, Y, 252), FVector(240, 5, 7), SbIron); }
	for (const double Z : { 215., 252. }) { D.Box(G, FVector(520, 0, Z), FVector(5, 600, 7), SbIron); }
	for (const double Y : { -270., -100., 80., 258. }) { D.Box(G, FVector(520, Y, 130), FVector(5, Y == -270. || Y == 258. ? 70 : 118, 5), SbIron); }
	USceneComponent* Gate = D.AddGroup(G, FVector(520, 215, 0)); D.SeqNamed.Add(TEXT("gate"), Gate);
	for (int32 i = 0; i < 6; ++i) { D.AddShape(Gate, D.Cylinder, FVector(0, -4 - 14.4f * i, 107), FRotator::ZeroRotator, FVector(0.026f, 0.026f, 2.08f), SbIron * 1.6f); }
	for (const float Z : { 5.f, 130.f, 209.f }) { D.Box(Gate, FVector(0, -40, Z), FVector(5, 80, 6), SbIron); } D.Box(Gate, FVector(0, -70, 108), FVector(9, 18, 24), StTin * 0.6f); D.Box(Gate, FVector(-5, -70, 106), FVector(1, 3, 6), SbBlack);
	for (int32 i = 0; i < 3; ++i) { const double Y = -200 + 200 * i; D.Box(G, FVector(722, Y, 44), FVector(66, 176, 8), SbIron); D.Box(G, FVector(722, Y, 52), FVector(62, 170, 9), FLinearColor(0.2f, 0.2f, 0.22f)); D.Box(G, FVector(722, Y - 62, 60), FVector(44, 34, 9), i == 2 ? StPaper * 0.6f : StPaper); }
	D.Box(G, FVector(716, 216, 59), FVector(66, 84, 7), FLinearColor(0.1f, 0.05f, 0.03f), FRotator(0, 8, 3)); // slept in
	D.AddShape(G, D.Cylinder, FVector(560, 266, 4.5), FRotator(90, 30, 0), FVector(0.08f, 0.08f, 0.1f), StTin); // a cup on its side
	// the keys, on a hook in the side wall. The coat next to them
	USceneComponent* Hoop = D.AddGroup(G, FVector(432, 291, 150)); D.SeqNamed.Add(TEXT("ring"), Hoop);
	D.Box(G, FVector(432, 297, 157), FVector(16, 3, 12), Oak); D.Box(G, FVector(432, 292, 156), FVector(2, 9, 2), StTin);
	for (int32 i = 0; i < 10; ++i) { const float A = 36.f * i, R = FMath::DegreesToRadians(A); D.Box(Hoop, FVector(6.5f * FMath::Cos(R), 0, 6.5f * FMath::Sin(R) - 2), FVector(1.1f, 1.1f, 4.4f), StTin * 1.8f, FRotator(A, 0, 0)); }
	for (int32 i = 0; i < 3; ++i) { USceneComponent* K = D.AddGroup(Hoop, FVector(-3 + 3 * i, -1 + i, -8), FRotator(12 * i - 12, 0, 0)); D.Box(K, FVector(0, 0, -7), FVector(1.8f, 1, 13), StTin * 1.8f); D.Box(K, FVector(2.4f, 0, -12), FVector(4, 1, 2), StTin * 1.8f); D.Box(K, FVector(0, 0, 0), FVector(4.6f, 1.2f, 4.6f), StTin * 1.8f, FRotator(45, 0, 0)); }
	D.Box(G, FVector(336, 297, 172), FVector(34, 3, 12), Oak); D.Box(G, FVector(336, 291, 172), FVector(3, 12, 3), StTin);
	USceneComponent* Coat = D.AddGroup(G, FVector(336, 284, 166)); D.SeqNamed.Add(TEXT("coat"), Coat);
	D.AddShape(Coat, D.Cylinder, FVector(0, 0, -5), FRotator(90, 0, 0), FVector(0.13f, 0.13f, 0.4f), FLinearColor(0.09f, 0.06f, 0.03f)); D.Box(Coat, FVector(0, 0, -50), FVector(40, 9, 88), FLinearColor(0.09f, 0.06f, 0.03f)); for (const float X : { -21.f, 21.f }) { D.Box(Coat, FVector(X, -1, -38), FVector(10, 10, 62), FLinearColor(0.075f, 0.05f, 0.025f), FRotator(X > 0 ? 5 : -5, 0, 0)); }
	// the desk of the deputy: a lamp, no coffee, a thin file. Its drawers open away from the door
	D.Box(G, FVector(205, -190, 73), FVector(74, 150, 5), Oak); D.Box(G, FVector(203, -238, 36), FVector(66, 50, 70), Oak * 0.8f); D.Box(G, FVector(203, -121, 36), FVector(64, 6, 70), Oak * 0.8f);
	for (int32 i = 0; i < 2; ++i) { USceneComponent* W1 = D.AddGroup(G, FVector(206, -238, 58 - 27 * i)); D.SeqNamed.Add(i ? TEXT("drawer1") : TEXT("drawer0"), W1); D.Box(W1, FVector(33, 0, 0), FVector(3, 46, 24), Oak * 1.3f); D.Box(W1, FVector(36, 0, 2), FVector(3, 12, 2), StTin); D.Box(W1, FVector(0, 0, -10), FVector(62, 42, 2), Oak); for (const float Y : { -21.f, 21.f }) { D.Box(W1, FVector(0, Y, -2), FVector(62, 2, 16), Oak); }
		if (!i) { for (int32 k = 0; k < 3; ++k) { USceneComponent* Bit = D.AddGroup(W1, FVector(18, -13 + 13 * k, -3)); D.SeqNamed.Add(FString::Printf(TEXT("bit%d"), k), Bit); D.Box(Bit, FVector::ZeroVector, FVector(13, 9, 9), k == 1 ? SbWhite : k ? StRed : StPaper); } } }
	D.Box(G, FVector(184, -240, 78), FVector(18, 14, 4), SbIron); D.AddShape(G, D.Cylinder, FVector(184, -240, 94), FRotator::ZeroRotator, FVector(0.025f, 0.025f, 0.34f), SbIron); D.AddShape(G, D.Cylinder, FVector(190, -236, 113), FRotator(0, 0, 90), FVector(0.13f, 0.13f, 0.3f), FLinearColor(0.02f, 0.09f, 0.04f)); D.AddShape(G, D.Cylinder, FVector(190, -236, 108), FRotator(0, 0, 90), FVector(0.09f, 0.09f, 0.27f), MoWarm * 6.f, true, false);
	D.AddPointLight(G, FVector(198, -226, 124), MoWarm, 11.f, 760.f, true);
	USceneComponent* File = D.AddGroup(G, FVector(208, -172, 76.5)); D.SeqNamed.Add(TEXT("file"), File);
	D.Box(File, FVector(0, 0, 0), FVector(32, 24, 0.8f), FLinearColor(0.3f, 0.21f, 0.1f)); D.Box(File, FVector(0, 0, 0.8f), FVector(29, 21, 0.7f), StPaper); for (int32 i = 0; i < 6; ++i) { D.Box(File, FVector(10 - 3.6f * i, 1, 1.3f), FVector(0.9f, 15 - (i % 3) * 3, 0.2f), MoDark); }
	USceneComponent* Cover = D.AddGroup(File, FVector(0, 12, 1.8f)); D.SeqNamed.Add(TEXT("cover"), Cover); D.Box(Cover, FVector(0, -12, 0), FVector(32, 24, 0.6f), FLinearColor(0.32f, 0.23f, 0.11f)); D.Box(Cover, FVector(6, -12, 0.5f), FVector(8, 14, 0.2f), StPaper);
	USceneComponent* Small0 = D.AddGroup(G, FVector(206, -170, 76.2), FRotator(0, 34, 0)); D.SeqNamed.Add(TEXT("gunkey"), Small0); D.Box(Small0, FVector(0, 0, 0), FVector(9, 1.6f, 0.8f), FLinearColor(0.5f, 0.34f, 0.08f)); D.Box(Small0, FVector(-6, 0, 0), FVector(5, 5, 0.9f), FLinearColor(0.5f, 0.34f, 0.08f)); D.Box(Small0, FVector(4, 1.8f, 0), FVector(2, 3, 0.8f), FLinearColor(0.5f, 0.34f, 0.08f)); D.Box(Small0, FVector(-15, 2, -0.2f), FVector(14, 9, 0.3f), StRed);
	// first aid on the wall, and the guns behind glass
	USceneComponent* Aid = D.AddGroup(G, FVector(392, -290, 142)); D.SeqNamed.Add(TEXT("aid"), Aid); D.Box(Aid, FVector(0, -7, 0), FVector(46, 3, 40), SbWhite * 0.6f); for (const float X : { -22.f, 22.f }) { D.Box(Aid, FVector(X, 0, 0), FVector(3, 16, 40), SbWhite); } for (const float Z : { -19.f, 19.f }) { D.Box(Aid, FVector(0, 0, Z), FVector(46, 16, 3), SbWhite); }
	for (int32 i = 0; i < 4; ++i) { USceneComponent* Roll = D.AddGroup(Aid, FVector(-14 + 9 * i, 1, -11)); D.SeqNamed.Add(FString::Printf(TEXT("roll%d"), i), Roll); D.AddShape(Roll, D.Cylinder, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.075f, 0.075f, 0.11f), i % 2 ? StPaper : StRed); }
	USceneComponent* Flap = D.AddGroup(Aid, FVector(-24, 9, 0)); D.SeqNamed.Add(TEXT("flap"), Flap); D.Box(Flap, FVector(23, 0, 0), FVector(47, 2, 40), SbWhite); D.Box(Flap, FVector(23, 1.4f, 0), FVector(20, 1, 6), StRed); D.Box(Flap, FVector(23, 1.4f, 0), FVector(6, 1, 20), StRed);
	D.Box(G, FVector(472, -284, 104), FVector(86, 26, 200), Oak * 0.7f); D.Box(G, FVector(472, -270, 112), FVector(70, 2, 160), SbBlack); for (int32 i = 0; i < 3; ++i) { D.Box(G, FVector(450 + 22 * i, -268, 108), FVector(3, 2, 120), StTin * 0.7f); D.Box(G, FVector(450 + 22 * i, -268, 58), FVector(8, 2, 34), Oak * 1.6f); }
	D.Box(G, FVector(440, -60, 0.7f), FVector(130, 6, 0.6f), StPaper * 0.5f); // a line on the floor to stand behind
	// one bulb over the cells, and the street
	D.AddShape(G, D.Sphere, FVector(480, 110, 246), FRotator::ZeroRotator, FVector(0.08f), FLinearColor(1.f, 0.9f, 0.7f) * 8.f, true, false); D.AddPointLight(G, FVector(470, 110, 232), FLinearColor(1.f, 0.86f, 0.64f), 13.f, 900.f, true);
	D.AddPointLight(G, FVector(-230, -120, 230), SbCold, 9.f, 1300.f, true);
	D.AddPointLight(G, FVector(690, -30, 200), SbCold, 1.6f, 420.f, false);
}

void FWRStopB::Cells(const FString& ChoiceId)
{
	FMoPlayer* He = M.Player(TEXT("cellman"));
	USceneComponent* Hoop = Part(TEXT("ring")); USceneComponent* File = Part(TEXT("file")); USceneComponent* G = Part(TEXT("room"));
	if (!He || !Hoop || !File || !G) { return; }
	const FString L = Lead(), H = Other();
	He->Keys.Reset();
	const auto Him = [&](float T, double X, double Y, float Yaw, const TCHAR* Act) { MoPlace(*He, T, MoFlat(Pl(X, Y)), Tu(Yaw)); if (Act) { MoAct(M, *He, T, Act, true, 0.f); } else { MoStop(*He, T); } };
	if (ChoiceId == TEXT("open"))
	{
		S.Length = 13.5f;
		// the key turns. He has stepped back from the door, and waits until it is all the way open
		Show(Hoop, 0.f, false);
		USceneComponent* Coat = Part(TEXT("coat"));
		if (FMoPlayer* P = Reach(You, 0.f, Pl(512, 148), Tu(0), TEXT("lay_place"), 50., 13., 0.5f)) { P->Keys.Last().bLoop = false; MoGo(*P, 2.9f, { MoFlat(Pl(400, 60)) }, 70.f); MoFace(*P, 4.4f, Tu(40), 0.6f); }
		Him(0.f, 650, 196, 184, nullptr);
		MoGo(*He, 3.7f, { MoFlat(Pl(560, 172)) }, 62.f);
		Sound(1.9f, TEXT("click"), 0.9f); Swing(TEXT("gate"), 2.3f, 3.5f, 0.f, -98.f); Sound(3.4f, TEXT("door"), 0.35f);
		Onlookers(0.f, { Pl(300, 20), Pl(330, 200), Pl(240, 110), Pl(230, -60), Pl(180, 190) }, Pl(600, 180), { You });
		Still(0.f, Pl(712, -66, 150), Pl(540, 156, 118), 56.f);
		// off its hook, with both hands
		Him(5.2f, 336, 240, 90, TEXT("coat_hang"));
		Show(Coat, 6.6f, false);
		D.HoldProp(He, FMoProp::Coat, 6.6f, 8.6f, O - FVector(0, 0, 900));
		MoFace(*He, 7.f, Tu(-20), 0.8f);
		Put(You, 5.2f, Pl(430, 20), Tu(110)); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoStop(*P, 5.2f); }
		Onlookers(5.2f, { Pl(180, 60), Pl(130, 170), Pl(120, -30), Pl(420, -90), Pl(330, -120) }, Pl(336, 250), { You });
		Still(5.2f, Pl(506, 92, 160), Pl(326, 236, 134), 58.f);
		// and out. Nobody has said which way
		Lamp(G, FVector(-34, 124, 212), 8.f, 520.f); // over the door
		const FVector Out0 = Pl(-90, 60);
		Him(8.6f, -60, 60, 180, nullptr);
		MoGo(*He, 8.7f, { MoFlat(Out0), MoFlat(Pl(-220, 0)), MoFlat(Pl(-900, -1000)), MoFlat(Pl(-2000, -2700)) }, 80.f);
		USceneComponent* Worn = D.AddGroup(He->Fig.Get(), FVector(11, -24, 102)); // folded over his arm
		const FLinearColor Hide0(0.13f, 0.085f, 0.045f);
		D.AddShape(Worn, D.Cylinder, FVector(0, 0, 0), FRotator(90, 0, 0), FVector(0.14f, 0.14f, 0.3f), Hide0);
		for (int32 i = 0; i < 4; ++i) { D.AddShape(Worn, D.Sphere, FVector(-10 + 7 * i, i % 2 ? 6 : -6, -20 - 5 * ((i * 3) % 4)), FRotator(4 * i - 6, 0, i % 2 ? -5 : 5), FVector(0.16f, 0.07f, 0.54f + 0.1f * ((i * 3) % 4)), Hide0 * (0.75f + 0.12f * i)); } // the folds, and one sleeve
		Small(Worn, 8.6f, true);
		Put(You, 8.6f, Pl(-46, 84), Tu(150)); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoStop(*P, 8.6f); MoFace(*P, 9.8f, Tu(206), 1.4f); }
		Onlookers(8.6f, { Pl(36, 74), Pl(120, 20), Pl(80, -170), Pl(130, -120), Pl(170, 90) }, Pl(-300, 420), { You });
		Prints(8.6f, { Pl(-100, 62), Pl(-220, 0), Pl(-450, -338) });
		D.AddPointLight(G, FVector(-520, -260, 330), SbCold, 22.f, 1000.f, true);
		Keep(8.6f, Pl(-30, 330, 158), Pl(-206, 0, 110), 60.f);
		return;
	}
	if (ChoiceId == TEXT("share"))
	{
		S.Length = 13.f;
		// under the bars: a can, a bottle, on a plate of tin
		USceneComponent* Meal = D.AddGroup(D.Root, Pl(486, 80, 2), FRotator(0, Turned, 0));
		D.Box(Meal, FVector(0, 0, 0), FVector(30, 38, 1.5f), StTin); Tin(Meal, FVector(0, 9, 6), 0, true); Tin(Meal, FVector(5, -1, 6), 1, true); D.AddShape(Meal, D.Cylinder, FVector(0, -11, 12), FRotator::ZeroRotator, FVector(0.08f, 0.08f, 0.22f), FLinearColor(0.2f, 0.32f, 0.42f));
		Shift(Meal, 1.5f, 2.6f, Pl(536, 80) - Pl(486, 80)); Sound(1.5f, TEXT("mo_scratch"), 0.35f);
		Put(You, 0.f, Pl(442, 80), Tu(0), TEXT("cells_push"));
		Him(0.f, 640, 196, 215, TEXT("kid_cold"));
		Onlookers(0.f, { Pl(300, 200), Pl(250, -10), Pl(210, 120), Pl(330, -100), Pl(170, 20) }, Pl(560, 120), { You });
		Still(0.f, Pl(712, -76, 112), Pl(500, 90, 51), 67.f);
		// the ring comes along the boards, and stops too soon
		Show(Hoop, 0.f, false);
		USceneComponent* Slid = D.AddGroup(D.Root, Pl(250, 196, 2), FRotator(0, Turned, 0));
		for (int32 i = 0; i < 10; ++i) { const float A = 36.f * i, R = FMath::DegreesToRadians(A); D.Box(Slid, FVector(6.5f * FMath::Cos(R), 6.5f * FMath::Sin(R), 0), FVector(1.2f, 4.6f, 1.2f), StTin * 2.f, FRotator(0, A, 0)); }
		for (int32 i = 0; i < 3; ++i) { D.Box(Slid, FVector(8 + 5 * i, -9 + 7 * i, 0), FVector(14, 2, 1), StTin * 2.f, FRotator(0, -34 + 30 * i, 0)); D.Box(Slid, FVector(14 + 4 * i, -13 + 10 * i, 0), FVector(3, 5, 1), StTin * 2.f, FRotator(0, -34 + 30 * i, 0)); }
		Later(Slid, 4.6f);
		const FVector Far0 = Pl(434, 176, 2);
		MoSlide(S, Slid, 5.2f, 6.5f, Pl(250, 196, 2), Far0, FRotator(0, Turned, 0), FRotator(0, Turned + 150, 0)); Sound(5.2f, TEXT("mo_scratch"), 0.6f);
		if (FMoPlayer* P = Put(You, 4.6f, Pl(206, 184), Tu(0), TEXT("bow"))) { P->Keys.Last().T = 4.6f; }
		Him(4.6f, 690, 250, 190, TEXT("look_down"));
		Onlookers(4.6f, { Pl(-40, 62), Pl(-110, 20), Pl(-160, 90), Pl(-220, 20), Pl(-260, 100) }, Pl(520, 180), { You });
		Still(4.6f, Pl(640, 120, 58), Pl(300, 182, 54), 76.f);
		// an arm's length, and it is not his arm that is too short. It is the bars
		Him(7.6f, 612, 180, 180, TEXT("cells_floor"));
		Onlookers(7.6f, { Pl(-300, 60), Pl(-360, 130), Pl(-420, 0), Pl(-340, -60), Pl(-460, 80), Pl(-500, 40) }, Pl(-900, 60));
		Swing(TEXT("leaf"), 7.6f, 7.61f, 96.f, 0.f);
		Keep(7.6f, Pl(352, 70, 52), Pl(476, 176, 16), 56.f);
		return;
	}
	if (ChoiceId == TEXT("read"))
	{
		S.Length = 12.f;
		USceneComponent* Cover = Part(TEXT("cover"));
		// thin: one page, and somebody's name on the front
		Put(L, 0.f, Pl(258, -160), Tu(180), TEXT("cells_page"));
		if (Cover) { const FVector X = Cover->GetComponentLocation(); MoSlide(S, Cover, 1.2f, 1.9f, X, X, FRotator(0, Turned, 0), FRotator(0, Turned, 176)); }
		Him(0.f, 545, 176, 176, TEXT("cells_bars"));
		Onlookers(0.f, { Pl(330, 20), Pl(360, 130), Pl(250, 190), Pl(400, 40), Pl(110, 190) }, Pl(210, -180), { L });
		Still(0.f, Pl(56, -4, 172), Pl(236, -176, 118), 58.f);
		// what lay under it. He can hear the page
		Show(File, 5.f, false);
		if (FMoPlayer* P = Put(L, 5.f, Pl(296, -196), Tu(176), TEXT("tie_bag")))
		{
			P->Keys.Last().Rate = 0.3f;
			USceneComponent* Held = D.AddGroup(P->Fig.Get(), FVector(40, 0, 104), FRotator(-52, 0, 0));
			D.Box(Held, FVector(0, 0, 0), FVector(0.8f, 44, 31), FLinearColor(0.3f, 0.21f, 0.1f)); D.Box(Held, FVector(-0.8f, 11, 0), FVector(0.5f, 20, 28), StPaper);
			Small(Held, 5.f, true);
		}
		Him(5.f, 545, 176, 186, TEXT("cells_bars"));
		Onlookers(5.f, { Pl(120, 90), Pl(190, 210), Pl(70, 130), Pl(110, 210), Pl(50, 20) }, Pl(300, -190), { L });
		Keep(5.f, Pl(26, -238, 132), Pl(312, -122, 101), 70.f);
		return;
	}
	// the drawer, the white box on the wall. He is watching you do it
	S.Length = 12.5f;
	Shift(Part(TEXT("drawer0")), 0.7f, 1.3f, Pl(30, 0) - Pl(0, 0)); Sound(0.8f, TEXT("mo_scratch"), 0.4f);
	Reach(You, 0.f, Pl(254, -238), Tu(180), TEXT("kneel_work"), 43., 0., 0.8f); // down to it, both hands in
	for (int32 k = 0; k < 2; ++k) { if (USceneComponent* X = Part(*FString::Printf(TEXT("bit%d"), k))) { Show(X, 1.5f + 2.8f * k, false); } }
	if (H != You) { Reach(H, 0.f, Pl(394, -284), Tu(-90), TEXT("take_out"), 50., 10., 0.9f); Swing(TEXT("flap"), 0.f, 0.01f, 0.f, 118.f); for (int32 k = 0; k < 3; ++k) { if (USceneComponent* X = Part(*FString::Printf(TEXT("roll%d"), 3 - k))) { Show(X, 1.1f + 1.3f * k, false); } } }
	else { Swing(TEXT("flap"), 0.f, 0.01f, 0.f, 118.f); for (int32 k = 0; k < 4; ++k) { if (USceneComponent* X = Part(*FString::Printf(TEXT("roll%d"), k))) { Show(X, 0.f, false); } } }
	Him(0.f, 545, 170, 200, TEXT("cells_bars"));
	Onlookers(0.f, { Pl(130, 60), Pl(90, -40), Pl(120, 170), Pl(60, 220), Pl(60, -110) }, Pl(540, 180), { You, H });
	Still(0.f, Pl(296, 150, 172), Pl(330, -240, 100), 52.f);
	// through the pane of the door, when it is shut
	Onlookers(5.4f, { Pl(-520, -60), Pl(-560, 60), Pl(-600, -160), Pl(-640, 0), Pl(-560, 160), Pl(-700, 80) }, Pl(-1500, 0));
	Him(5.4f, 545, 188, 180, TEXT("cells_bars"));
	Swing(TEXT("leaf"), 6.1f, 7.7f, 96.f, 0.f); Sound(7.6f, TEXT("door"), 0.8f);
	Keep(5.4f, Pl(-190, 24, 152), Pl(200, 112, 136), 46.f);
}

// ------------------------------------------------------------------ the animal clinic

void FWRStopB::VetSet()
{
	const FLinearColor Wall(0.24f, 0.29f, 0.27f), Steel(0.24f, 0.25f, 0.26f);
	USceneComponent* G = Shell(60, -170, Wall, FLinearColor(0.12f, 0.13f, 0.12f), FLinearColor(0.3f, 0.3f, 0.27f));
	USceneComponent* Lf = Part(TEXT("leaf")); D.Box(Lf, FVector(0, 46, 102), FVector(5, 90, 202), FLinearColor(0.05f, 0.12f, 0.11f)); D.Box(Lf, FVector(0, 80, 100), FVector(13, 4, 4), StTin); Lf->SetRelativeRotation(FRotator(0, 104, 0));
	// two rows of cages along the left wall and two across the back. Every one of them has somebody in it
	int32 n = 0;
	const auto Cage = [&](const FVector& Where, float Yaw, double Wide, bool bLow)
	{
		USceneComponent* K = D.AddGroup(G, Where, FRotator(0, Yaw, 0)); D.SeqNamed.Add(FString::Printf(TEXT("cage%d"), n), K); // its front looks along +X
		D.Box(K, FVector(-40, 0, 0), FVector(84, Wide, 5), Steel); D.Box(K, FVector(-40, 0, 88), FVector(84, Wide, 5), Steel); D.Box(K, FVector(-80, 0, 44), FVector(3, Wide, 88), Steel * 0.35f); D.Box(K, FVector(-40, Wide * 0.5, 44), FVector(84, 3, 88), Steel * 0.6f); D.Box(K, FVector(-40, -Wide * 0.5, 44), FVector(84, 3, 88), Steel * 0.6f);
		USceneComponent* Dr = D.AddGroup(K, FVector(2, -Wide * 0.5 + 3, 0)); D.SeqNamed.Add(FString::Printf(TEXT("cagedoor%d"), n), Dr);
		const int32 Bars = 8; for (int32 i = 0; i <= Bars; ++i) { D.AddShape(Dr, D.Cylinder, FVector(0, (Wide - 6) * i / Bars, 44), FRotator::ZeroRotator, FVector(0.013f, 0.013f, 0.82f), Steel * 1.7f); } for (const float Z : { 5.f, 44.f, 83.f }) { D.Box(Dr, FVector(0, (Wide - 6) * 0.5, Z), FVector(2, Wide - 6, 2), Steel * 1.5f); }
		Hound(K, FVector(-40, 0, 2.5), -26.f + 17.f * (n % 4), n, n % 3 != 1, 0.94f);
		if (bLow || n % 2) { USceneComponent* Dish = D.AddGroup(K, FVector(-12, Wide * 0.32, 3)); D.AddShape(Dish, D.Cylinder, FVector(0, 0, 3), FRotator::ZeroRotator, FVector(0.2f, 0.2f, 0.06f), StTin); D.AddShape(Dish, D.Cylinder, FVector(0, 0, 6.1f), FRotator::ZeroRotator, FVector(0.17f, 0.17f, 0.004f), SbBlack); USceneComponent* Full = D.AddGroup(Dish, FVector(0, 0, 6.6f)); D.SeqNamed.Add(FString::Printf(TEXT("full%d"), n), Full); D.AddShape(Full, D.Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.17f, 0.17f, 0.07f), FLinearColor(0.32f, 0.15f, 0.06f)); Full->SetRelativeScale3D(FVector(0.001)); }
		++n;
	};
	for (int32 r = 0; r < 2; ++r) { for (int32 i = 0; i < 5; ++i) { Cage(FVector(190 + 108 * i, -228, 6 + 96 * r), 90, 104, r == 0); } }
	for (int32 r = 0; r < 2; ++r) { for (int32 i = 0; i < 3; ++i) { Cage(FVector(612, -30 + 108 * i, 6 + 96 * r), 180, 104, r == 0); } }
	// three that there was no cage for
	Hound(G, FVector(84, -236, 0.5), 40, n++, true, 1.f); Hound(G, FVector(130, -130, 0.5), 20, n++, false, 0.9f); Hound(G, FVector(560, 268, 0.5), 190, n++, false, 1.05f);
	// the parrot
	USceneComponent* Par = D.AddGroup(G, FVector(120, 262, 168)); for (int32 i = 0; i < 9; ++i) { const float A = FMath::DegreesToRadians(40.f * i); D.AddShape(Par, D.Cylinder, FVector(17 * FMath::Cos(A), 17 * FMath::Sin(A), 0), FRotator::ZeroRotator, FVector(0.01f, 0.01f, 0.52f), StTin * 1.6f); } D.AddShape(Par, D.Cylinder, FVector(0, 0, -27), FRotator::ZeroRotator, FVector(0.38f, 0.38f, 0.03f), StTin); D.AddShape(Par, D.Cone, FVector(0, 0, 33), FRotator::ZeroRotator, FVector(0.38f, 0.38f, 0.14f), StTin); D.AddShape(Par, D.Cylinder, FVector(0, 0, 58), FRotator::ZeroRotator, FVector(0.01f, 0.01f, 0.5f), StTin);
	D.AddShape(Par, D.Sphere, FVector(0, 0, -6), FRotator(68, -120, 0), FVector(0.24f, 0.11f, 0.11f), FLinearColor(0.02f, 0.34f, 0.06f)); D.AddShape(Par, D.Sphere, FVector(-1, -2, 8), FRotator::ZeroRotator, FVector(0.1f), FLinearColor(0.5f, 0.06f, 0.02f));
	// the table, the lamp over it, buckets
	USceneComponent* Slab = D.AddGroup(G, FVector(390, 90, 0)); D.SeqNamed.Add(TEXT("slab"), Slab);
	D.Box(Slab, FVector(0, 0, 87), FVector(150, 62, 4), Steel * 1.7f); D.Box(Slab, FVector(0, 0, 44), FVector(26, 26, 84), Steel); D.Box(Slab, FVector(0, 0, 3), FVector(90, 46, 5), Steel);
	D.AddShape(G, D.Cylinder, FVector(390, 70, 236), FRotator::ZeroRotator, FVector(0.02f, 0.02f, 0.56f), SbIron); D.AddShape(G, D.Cone, FVector(390, 70, 206), FRotator::ZeroRotator, FVector(0.5f, 0.5f, 0.18f), Steel); D.AddShape(G, D.Sphere, FVector(390, 70, 197), FRotator::ZeroRotator, FVector(0.14f, 0.14f, 0.08f), FLinearColor(1.f, 0.93f, 0.8f) * 9.f, true, false);
	D.AddPointLight(G, FVector(390, 70, 184), FLinearColor(1.f, 0.9f, 0.74f), 20.f, 950.f, true);
	for (int32 i = 0; i < 3; ++i) { USceneComponent* B = D.AddGroup(G, FVector(230 + 34 * i, 278 - 6 * i, 0)); D.AddShape(B, D.Cylinder, FVector(0, 0, 15), FRotator::ZeroRotator, FVector(0.28f, 0.28f, 0.3f), i == 1 ? FLinearColor(0.05f, 0.12f, 0.24f) : StTin); D.AddShape(B, D.Cylinder, FVector(0, 0, 30.2f), FRotator::ZeroRotator, FVector(0.25f, 0.25f, 0.004f), FLinearColor(0.08f, 0.09f, 0.08f)); }
	// the cabinet, on the right wall: two shelves of it, already thin
	USceneComponent* Cab = D.AddGroup(G, FVector(330, Half - 2, 128)); D.SeqNamed.Add(TEXT("cabinet"), Cab);
	D.Box(Cab, FVector(0, -2, 0), FVector(110, 3, 92), SbWhite * 0.45f); for (const float X : { -54.f, 54.f }) { D.Box(Cab, FVector(X, -13, 0), FVector(3, 26, 92), SbWhite); } for (const float Z : { -45.f, 0.f, 45.f }) { D.Box(Cab, FVector(0, -13, Z), FVector(110, 26, 3), SbWhite); }
	for (int32 i = 0; i < 9; ++i) { USceneComponent* V = D.AddGroup(Cab, FVector(-42 + 21 * (i % 5) + (i > 4 ? 8 : 0), -15, i > 4 ? 2 : -43)); D.SeqNamed.Add(FString::Printf(TEXT("vial%d"), i), V); if (i % 3 == 2) { D.Box(V, FVector(0, 0, 9), FVector(15, 9, 18), i % 2 ? StPaper : StRed); } else { D.AddShape(V, D.Cylinder, FVector(0, 0, 9), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.18f), i % 2 ? FLinearColor(0.3f, 0.12f, 0.02f) : FLinearColor(0.5f, 0.5f, 0.46f)); D.AddShape(V, D.Cylinder, FVector(0, 0, 20), FRotator::ZeroRotator, FVector(0.06f, 0.06f, 0.05f), SbIron); } }
	for (int32 i = 0; i < 2; ++i) { USceneComponent* Dr = D.AddGroup(Cab, FVector(i ? 54 : -54, -27, 0)); D.SeqNamed.Add(i ? TEXT("cab1") : TEXT("cab0"), Dr); D.Box(Dr, FVector(i ? -27 : 27, 0, 0), FVector(53, 2, 90), SbWhite); D.Box(Dr, FVector(i ? -48 : 48, -2, 0), FVector(2, 3, 12), StTin); }
	D.AddPointLight(G, FVector(-230, -120, 230), SbCold, 9.f, 1300.f, true);
	D.AddPointLight(G, FVector(150, 40, 220), FLinearColor(1.f, 0.88f, 0.7f), 7.f, 620.f, false);
}

void FWRStopB::Vet(const FString& ChoiceId)
{
	FMoPlayer* She = M.Player(TEXT("vet"));
	USceneComponent* G = Part(TEXT("room"));
	if (!She || !G) { return; }
	const FString L = Lead(), H = Other();
	She->Keys.Reset();
	const auto Her = [&](float T, double X, double Y, float Yaw, const TCHAR* Act, float Rate = 1.f) { MoPlace(*She, T, MoFlat(Pl(X, Y)), Tu(Yaw)); if (Act) { MoAct(M, *She, T, Act, true, 0.f, Rate); } else { MoStop(*She, T); } };
	const auto Filled = [&](int32 i, float T) { if (USceneComponent* X = Part(*FString::Printf(TEXT("full%d"), i))) { Small(X, T, true); } };
	if (ChoiceId == TEXT("help"))
	{
		S.Length = 12.5f;
		// the lower row, one after the other: a door open, a bowl filled
		Swing(TEXT("cagedoor1"), 0.f, 0.01f, 0.f, 100.f, 90.f);
		if (FMoPlayer* P = Put(You, 0.f, Pl(332, -150), Tu(-122), TEXT("kneel_work"))) { P->Keys.Last().Rate = 0.8f; USceneComponent* Sack0 = D.AddGroup(P->Fig.Get(), FVector(42, 0, 40), FRotator(-16, 0, 0)); D.AddShape(Sack0, D.Cylinder, FVector(0, 0, 12), FRotator::ZeroRotator, FVector(0.27f, 0.27f, 0.24f), StTin * 1.5f); D.AddShape(Sack0, D.Cylinder, FVector(0, 0, 24), FRotator::ZeroRotator, FVector(0.29f, 0.29f, 0.02f), StTin); D.AddShape(Sack0, D.Sphere, FVector(0, 0, 23), FRotator::ZeroRotator, FVector(0.25f, 0.25f, 0.08f), FLinearColor(0.32f, 0.15f, 0.06f)); Small(Sack0, 5.f, false); }
		Filled(0, 0.f); Filled(1, 2.2f); Filled(2, 5.f); Filled(3, 5.f); Filled(4, 5.f); Filled(7, 5.f); Filled(9, 5.f); Filled(5, 5.f);
		Her(0.f, 520, -170, -90, TEXT("take_out"), 0.7f);
		Onlookers(0.f, { Pl(150, 40), Pl(250, 60), Pl(120, 160), Pl(210, 190), Pl(90, -40) }, Pl(320, -240), { You });
		Still(0.f, Pl(96, -96, 138), Pl(330, -186, 84), 62.f);
		// that one does not let anybody touch her
		const FVector Stood = Pl(250, -70);
		USceneComponent* Lean = Part(TEXT("hound17"));
		Reach(L, 5.f, Pl(250, -70), Tu(76), TEXT("vet_pet"), 0., 0.);
		if (Lean) { const FVector Side0 = FRotator(0, Tu(76), 0).RotateVector(FVector(6, 40, 0)); const FVector To = Stood + Side0; Lean->SetWorldScale3D(FVector(1.12)); MoSlide(S, Lean, 5.f, 5.01f, To + FRotator(0, Tu(76), 0).RotateVector(FVector(-2, 13, 0)), To + FRotator(0, Tu(76), 0).RotateVector(FVector(-2, 13, 0)), FRotator(0, Tu(48), 0), FRotator(0, Tu(48), 0)); MoSlide(S, Lean, 6.6f, 7.8f, To + FRotator(0, Tu(76), 0).RotateVector(FVector(-2, 13, 0)), To, FRotator(0, Tu(48), 0), FRotator(0, Tu(48), -9)); }
		Her(5.f, 400, -140, 160, TEXT("open_hands"));
		if (L != You) { Put(You, 5.f, Pl(150, -110), Tu(20)); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoStop(*P, 5.f); } }
		Onlookers(5.f, { Pl(478, -104), Pl(86, -40), Pl(560, -70), Pl(540, -150), Pl(60, -110) }, Stood, { You, L });
		Swing(TEXT("cagedoor1"), 5.f, 5.01f, 100.f, 0.f, 90.f);
		Keep(5.f, Pl(196, 292, 130), Pl(280, -70, 102), 62.f);
		return;
	}
	if (ChoiceId == TEXT("treat"))
	{
		S.Length = 13.f;
		const FString Ill = Hurt();
		FMoPlayer* P = Put(Ill, 0.f, Pl(376, 104), Tu(-90), TEXT("vet_sits"));
		if (P) { P->Z = (float)O.Z + 42.f; } // the table is higher than a chair
		Her(0.f, 394, 24, 90, TEXT("vet_stitch"));
		USceneComponent* Bound = P ? D.AddGroup(P->Fig.Get(), FVector(33, 23, 85), FRotator(-6, -14, 0)) : nullptr;
		if (Bound) { D.AddShape(Bound, D.Cylinder, FVector::ZeroVector, FRotator(90, 0, 0), FVector(0.13f, 0.13f, 0.2f), SbWhite * 1.2f); D.Box(Bound, FVector(3, 0, 7), FVector(4, 4, 1.5f), SbWhite); Small(Bound, 6.f, true); }
		USceneComponent* Bowl0 = D.AddGroup(G, FVector(438, 82, 89)); D.AddShape(Bowl0, D.Cylinder, FVector(0, 0, 3), FRotator::ZeroRotator, FVector(0.2f, 0.2f, 0.06f), StTin); for (int32 i = 0; i < 3; ++i) { D.AddShape(Bowl0, D.Sphere, FVector(-4 + 4 * i, 3 * (i % 2), 7), FRotator::ZeroRotator, FVector(0.07f), i == 1 ? FLinearColor(0.32f, 0.1f, 0.08f) : SbWhite); }
		Onlookers(0.f, { Pl(500, 120), Pl(530, 20), Pl(520, 200), Pl(560, -40), Pl(440, 236) }, Pl(390, 90), { Ill });
		Still(0.f, Pl(130, 24, 158), Pl(392, 62, 124), 54.f);
		// bound, and the price of it: two cans, on the floor
		Her(6.f, 486, -32, 196, TEXT("kneel_work"), 0.6f);
		USceneComponent* Paid = D.AddGroup(G, FVector(420, -60, 0.5)); for (int32 i = 0; i < 2; ++i) { D.AddShape(Paid, D.Cylinder, FVector(-6, -34 + 68 * i, 3), FRotator::ZeroRotator, FVector(0.24f, 0.24f, 0.06f), StTin); D.AddShape(Paid, D.Sphere, FVector(-6, -34 + 68 * i, 6), FRotator::ZeroRotator, FVector(0.2f, 0.2f, 0.07f), FLinearColor(0.32f, 0.15f, 0.06f)); Tin(Paid, FVector(22, -12 + 22 * i, 6), i, i == 0); }
		// one of them sits and waits until she has filled both. The other stands further back
		for (int32 i = 0; i < 2; ++i)
		{
			USceneComponent* X = Part(i ? TEXT("hound18") : TEXT("hound16")); if (!X) { continue; }
			const float Yw = Tu(i ? 200 : -62); const FVector To = i ? Pl(590, -120, 0.5) : Pl(384, 14, 0.5);
			MoSlide(S, X, 6.f, 6.001f, To, To, FRotator(0, Yw, 0), FRotator(0, Yw, 0));
		}
		Later(Paid, 6.f);
		Onlookers(6.f, { Pl(520, 150), Pl(560, 60), Pl(500, 240), Pl(590, 170), Pl(250, 230) }, Pl(390, 90), { Ill });
		Keep(6.f, Pl(176, -196, 138), Pl(404, 26, 89), 77.f);
		return;
	}
	if (ChoiceId == TEXT("open"))
	{
		S.Length = 13.f;
		for (int32 i = 0; i < 16; ++i) { const float T = 1.2f + 0.42f * ((i * 3) % 10); Swing(*FString::Printf(TEXT("cagedoor%d"), i), T, T + 0.5f, 0.f, 104.f, i < 10 ? 90.f : 180.f); if (i % 3 == 0) { Sound(T, TEXT("click"), 0.5f); } }
		Her(0.f, 420, -150, 176, TEXT("take_out"), 0.8f);
		Onlookers(0.f, { Pl(140, 30), Pl(170, 140), Pl(110, -60), Pl(90, 90), Pl(230, 200), Pl(80, 180) }, Pl(420, -200));
		Still(0.f, Pl(250, 150, 146), Pl(450, -170, 92), 62.f);
		// all of them, in front of the house. One looks back
		const double Px[19][3] = { { -150, -30, 170 }, { -210, 120, 40 }, { -260, -140, 200 }, { -330, 20, 150 }, { -190, 230, 80 }, { -300, 190, 210 }, { -400, -80, 185 }, { -370, 110, 100 }, { -430, 230, 160 }, { -170, -170, 250 }, { -290, -40, 20 }, { -470, 60, 200 }, { -380, 320, 130 }, { -250, 330, 260 }, { -150, 330, 190 }, { -480, -150, 230 }, { -520, 170, 175 }, { -120, 190, 215 }, { -350, -190, 160 } };
		for (int32 i = 0; i < 19; ++i)
		{
			USceneComponent* X = Part(*FString::Printf(TEXT("hound%d"), i)); if (!X) { continue; }
			const FVector To = Pl(Px[i][0], Px[i][1], 2); const FRotator R(0, Tu((float)Px[i][2]), 0);
			MoSlide(S, X, 5.4f, 5.401f, To, To, R, R);
			if (USceneComponent* Hd = Part(*FString::Printf(TEXT("muzzle%d"), i))) { (void)Hd; if (i % 4 == 1) { MoSlide(S, X, 7.f + 0.3f * i, 8.2f + 0.3f * i, To, To, R, FRotator(0, R.Yaw + (i % 8 == 1 ? 34 : -28), 0)); } }
		}
		Her(5.4f, -60, 60, 180, TEXT("kid_cold")); Onlookers(5.4f, { Pl(-70, -110), Pl(-60, 170), Pl(-90, -230), Pl(-60, 270), Pl(-70, -330), Pl(-100, 370) }, Pl(-400, 60));
		D.AddPointLight(G, FVector(-330, 20, 330), SbCold, 16.f, 1100.f, true);
		Keep(5.4f, Pl(-810, 130, 170), Pl(-170, 76, 84), 56.f);
		return;
	}
	// one door after the other of the white cabinet, and all of them bark
	S.Length = 12.5f;
	Swing(TEXT("cab0"), 0.f, 0.01f, 0.f, -164.f); Swing(TEXT("cab1"), 0.f, 0.01f, 0.f, 164.f);
	for (int32 i = 0; i < 9; ++i) { if (USceneComponent* V = Part(*FString::Printf(TEXT("vial%d"), i))) { Show(V, i < 5 ? 0.9f + 0.72f * i : 5.f - 0.3f * (i - 5), false); } }
	Reach(L, 0.f, Pl(322, 306), Tu(90), TEXT("take_out"), 52., 10., 1.1f);
	const FString Bearer = H == L ? FString() : H;
	if (Bearer.Len()) { if (FMoPlayer* P = Put(Bearer, 0.f, Pl(226, 214), Tu(34), TEXT("coats"))) { D.HoldProp(P, FMoProp::Crate); } }
	Her(0.f, 470, 60, 120, TEXT("kid_cold"));
	Onlookers(0.f, { Pl(120, 100), Pl(150, 0), Pl(80, 190), Pl(70, 20) }, Pl(330, 260), { L, H });
	Barking(0.f, S.Length - 1.2f);
	Still(0.f, Pl(470, 104, 160), Pl(310, 274, 122), 58.f);
	// that one is his
	Her(5.4f, 540, -40, 6, TEXT("kneel_work"), 0.6f); MoFace(*She, 7.4f, Tu(-136), 1.2f);
	Swing(TEXT("cagedoor10"), 5.4f, 5.41f, 0.f, 104.f, 180.f);
	const TArray<FVector> Going = { Pl(-120, 60), Pl(-190, 130), Pl(-240, 20), Pl(-300, 90), Pl(-330, -30), Pl(-400, 60) };
	const TArray<FString> All = Everybody();
	for (int32 i = 0; i < All.Num() && i < 6; ++i) { Put(All[i], 5.4f, Going[i], Tu(180)); }
	Keep(5.4f, Pl(16, 16, 150), Pl(390, 150, 104), 70.f); // and the cabinet, with nothing in it
}

// ------------------------------------------------------------------ the cellar door

void FWRStopB::CellarSet()
{
	// a slope of boards against a bank of earth, two leaves, and a new lock where they meet
	USceneComponent* G = Part(TEXT("cellar"), Site);
	const FLinearColor Plank0(0.2f, 0.17f, 0.13f), Stone(0.2f, 0.2f, 0.2f);
	D.AddShape(G, D.Sphere, FVector(350, 0, 0), FRotator::ZeroRotator, FVector(3.7f, 5.6f, 2.1f), SbSnow);
	for (const float Y : { -124.f, 124.f }) { D.Box(G, FVector(70, Y, 52), FVector(196, 20, 14), Stone, FRotator(29, 0, 0)); D.Box(G, FVector(60, Y, 18), FVector(170, 20, 60), Stone); D.Box(G, FVector(120, Y, 50), FVector(70, 20, 80), Stone); D.Box(G, FVector(72, Y, 61), FVector(190, 21, 6), SbSnow, FRotator(29, 0, 0)); }
	D.Box(G, FVector(-16, 0, 6), FVector(16, 268, 14), Stone); D.Box(G, FVector(160, 0, 60), FVector(14, 268, 110), Stone);
	// what is under it: steps, and no light
	D.Box(G, FVector(74, 0, 2.5), FVector(170, 226, 4), SbBlack); D.Box(G, FVector(151, 0, 56), FVector(4, 228, 108), SbBlack); for (const float Y : { -112.f, 112.f }) { D.Box(G, FVector(100, Y, 40), FVector(110, 3, 78), SbBlack, FRotator(8, 0, 0)); }
	USceneComponent* Slope = D.AddGroup(G, FVector(-14, 0, 14), FRotator(-61, 0, 0)); D.SeqNamed.Add(TEXT("slope"), Slope); // its Z goes up the boards, its -X out of them
	USceneComponent* Lv[2];
	for (int32 h = 0; h < 2; ++h)
	{
		const float Sd = h ? 1.f : -1.f;
		Lv[h] = D.AddGroup(Slope, FVector(0, Sd * 112, 0)); D.SeqNamed.Add(h ? TEXT("leaf1") : TEXT("leaf0"), Lv[h]);
		for (int32 i = 0; i < 5; ++i) { D.Box(Lv[h], FVector(0, -Sd * (11.5f + 22 * i), 94), FVector(5, 21, 188), Plank0 * (0.8f + 0.12f * ((i * 3 + h) % 4))); }
		for (const float Z : { 22.f, 166.f }) { D.Box(Lv[h], FVector(-3.4f, -Sd * 50, Z), FVector(2.4f, 96, 7), SbIron); }
	}
	const FLinearColor Paint(0.5f, 0.02f, 0.012f);
	const auto Line1 = [&](const TCHAR* A, double Y0, double Z0, double Wide) { USceneComponent* On0 = D.AddGroup(Lv[0], FVector(-3.2f, 112, 0)); USceneComponent* On1 = D.AddGroup(Lv[1], FVector(-3.2f, -112, 0)); Write(On0, A, Y0, Z0, Wide, 38, 6.5, Paint, On1, 0.); };
	Line1(TEXT("DON'T"), -86, 132, 27); Line1(TEXT("TALK"), -76, 80, 28); Line1(TEXT("TO HER"), -92, 28, 23);
	for (int32 i = 0; i < 5; ++i) { D.Box(Lv[i % 2], FVector(-3.4f, (i % 2 ? -1 : 1) * (24 + 17 * i), 22 + 30 * (i % 3)), FVector(0.7f, 1.4f, 9 + 4 * i), Paint); } // it ran
	USceneComponent* Hasp = D.AddGroup(Slope, FVector(-6, 0, 70)); D.SeqNamed.Add(TEXT("hasp"), Hasp); D.Box(Hasp, FVector(0, 0, 0), FVector(3, 44, 6), StTin);
	USceneComponent* Lock = D.AddGroup(Slope, FVector(-9, 0, 62)); D.SeqNamed.Add(TEXT("lock"), Lock);
	D.Box(Lock, FVector(-3, 0, -4), FVector(8, 17, 14), FLinearColor(0.62f, 0.42f, 0.1f)); for (const float Y : { -5.f, 5.f }) { D.Box(Lock, FVector(-3, Y, 8), FVector(2.6f, 2.6f, 14), StTin * 2.4f); } D.Box(Lock, FVector(-3, 0, 14), FVector(2.6f, 12, 2.6f), StTin * 2.4f); D.Box(Lock, FVector(-7.4f, 0, -5), FVector(0.8f, 3, 5), SbBlack);
	// his house, with nobody at the window
	USceneComponent* Home = D.AddGroup(D.Root, Here(-720, 420), FRotator(0, -16, 0)); D.SeqNamed.Add(TEXT("home"), Home);
	D.Box(Home, FVector(0, 0, 150), FVector(460, 620, 300), FLinearColor(0.32f, 0.32f, 0.29f)); for (const float X : { -1.f, 1.f }) { D.Box(Home, FVector(X * 118, 0, 366), FVector(290, 680, 14), SbSnow, FRotator(X * -30.f, 0, 0)); } D.Box(Home, FVector(0, 0, 330), FVector(250, 610, 110), FLinearColor(0.3f, 0.3f, 0.27f));
	D.Box(Home, FVector(-232, -60, 104), FVector(4, 96, 208), FLinearColor(0.06f, 0.05f, 0.04f)); for (const float Y : { -210.f, 160.f }) { D.Box(Home, FVector(-232, Y, 160), FVector(4, 100, 110), Y > 0 ? FLinearColor(0.02f, 0.025f, 0.035f) : FLinearColor(0.02f, 0.025f, 0.035f)); D.Box(Home, FVector(-234, Y, 160), FVector(3, 5, 110), SbWhite * 0.6f); } D.Box(Home, FVector(-290, -60, 14), FVector(110, 170, 26), StPlank);
	// the lamp on a pole in the yard
	D.AddShape(D.Root, D.Cylinder, Here(-160, -250, 190), FRotator::ZeroRotator, FVector(0.12f, 0.12f, 3.8f), StPlank); D.AddShape(D.Root, D.Sphere, Here(-140, -236, 372), FRotator::ZeroRotator, FVector(0.16f), MoWarm * 9.f, true, false); D.AddPointLight(D.Root, Here(-110, -210, 350), MoWarm, 30.f, 1500.f, true);
	Light(10.);
}

/** The lock jumps, three times each: somebody has a hand against the boards from below. */
void FWRStopB::Rattle(const TArray<float>& Times)
{
	TWeakObjectPtr<USceneComponent> X = Part(TEXT("lock"));
	const TFunction<void(float)> Before = S.Tick;
	const TFunction<void(float)> Jump = [X, Times](float T)
	{
		float A = 0.f;
		for (const float T0 : Times) { if (T > T0 && T < T0 + 0.9f) { A = FMath::Abs(FMath::Sin((T - T0) / 0.3f * PI)) * (((int32)((T - T0) / 0.3f)) % 2 ? -1.f : 1.f); } }
		if (X.IsValid()) { X->SetRelativeLocation(FVector(-9.f - 2.5f * FMath::Abs(A), 0, 62)); X->SetRelativeRotation(FRotator(0, 0, 13.f * A)); }
	};
	S.Tick = [Before, Jump](float T) { if (Before) { Before(T); } Jump(T); };
	MoCue(S, S.Length - 0.001f, [Jump]() { Jump(-1.f); });
	for (const float T0 : Times) { Sound(T0, TEXT("mo_knock"), 0.45f); }
}

void FWRStopB::Cellar(const FString& ChoiceId)
{
	const FString L = Lead(), H = Other();
	USceneComponent* Lock = Part(TEXT("lock")); USceneComponent* L0 = Part(TEXT("leaf0")); USceneComponent* L1 = Part(TEXT("leaf1"));
	if (!Lock || !L0 || !L1) { return; }
	const FVector At0 = Lock->GetComponentLocation();
	if (ChoiceId == TEXT("open"))
	{
		S.Length = 15.5f;
		if (FMoPlayer* P = Put(You, 0.f, FVector(At0.X, At0.Y, O.Z) + FVector(-46, 0, 0), 0.f, TEXT("cellar_pry"))) { D.HoldProp(P, FMoProp::Bar, -1.e6f, 4.6f, O - FVector(0, 0, 900)); }
		MoSlide(S, Lock, 1.9f, 2.35f, At0, Here(44, 34, 5), FRotator(-61, 0, 0), FRotator(-88, 40, 60)); Sound(1.9f, TEXT("mo_spin"), 0.5f); Sound(2.3f, TEXT("click"), 1.f);
		Onlookers(0.f, { Here(20, 190), Here(110, 170), Here(60, -190), Here(150, 90), Here(-40, 210) }, Site, { You });
		Still(0.f, Here(-80, -290, 140), Here(32, 6, 84), 54.f);
		// both leaves, and then her head, and then the rest of her. No coat
		Show(TEXT("hasp"), 4.6f, false); Show(Lock, 4.6f, false);
		TWeakObjectPtr<USceneComponent> A = L0, B = L1;
		FMoPlayer* She = Guest(TEXT("cellarwoman"), true, Here(-120, 0), 180.f, 0.94f);
		AWRDirector* Dir = &D; const float Ground = (float)O.Z;
		const TFunction<void(float)> Climb = [A, B, Dir, Ground](float T)
		{
			const float Wide = 136.f * MoEase((T - 4.9f) / 1.5f);
			if (A.IsValid()) { A->SetRelativeRotation(FRotator(0, Wide, 0)); } if (B.IsValid()) { B->SetRelativeRotation(FRotator(0, -Wide, 0)); }
			if (FMoPlayer* P = Dir->Moment.IsValid() ? Dir->Moment->Player(TEXT("cellarwoman")) : nullptr) { P->Z = Ground - 176.f * (1.f - FMath::Clamp((T - 6.1f) / 3.6f, 0.f, 1.f)); }
		};
		S.Tick = Climb; MoCue(S, S.Length - 0.001f, [Climb]() { Climb(100.f); });
		She->From = 4.6f; She->Keys.Reset();
		MoPlace(*She, 4.6f, MoFlat(Here(-128, 0)), 180.f); MoGo(*She, 6.1f, { MoFlat(Here(26, 0)) }, 43.f);
		Sound(5.f, TEXT("door"), 0.7f);
		Onlookers(4.6f, { Here(60, -196), Here(80, 196), Here(150, -170), Here(170, 210), Here(-20, 230), Here(200, 130) }, Here(-40, 0));
		Still(4.6f, Here(350, 64, 142), Here(-30, 0, 98), 52.f);
		// home. She does not hurry
		MoPlace(*She, 10.2f, MoFlat(Here(84, 330)), 90.f); MoGo(*She, 10.21f, { MoFlat(Here(112, 900)), MoFlat(Here(160, 3600)) }, 62.f);
		Prints(10.2f, { Here(56, 30), Here(74, 170), Here(84, 330), Here(98, 620) }, 0.8f);
		Onlookers(10.2f, { Here(182, 110), Here(266, 124), Here(336, 100), Here(236, 250), Here(310, 250), Here(-60, 236) }, Here(-60, 800));
		D.AddPointLight(D.Root, Here(-330, 660, 330), SbCold, 26.f, 1300.f, true);
		Keep(10.2f, Here(40, -330, 176), Here(66, 420, 96), 50.f); // over the open boards. They do not take their eyes off her
		return;
	}
	if (ChoiceId == TEXT("ask"))
	{
		S.Length = 12.5f;
		// bent over it, an ear to the boards. Not a hand on them
		Put(You, 0.f, Here(48, 40), 18.f, TEXT("look_down"));
		Onlookers(0.f, { Here(20, -168), Here(-60, 178), Here(88, -124), Here(64, 192), Here(-40, -180) }, Site, { You });
		Rattle({ 2.6f, 7.8f });
		Still(0.f, Here(-280, -60, 420), Here(30, 6, 58), 70.f);
		// the lock hangs there. All of them could reach it
		Onlookers(5.8f, { Here(24, -174), Here(-90, 190), Here(100, -126), Here(-76, -184), Here(-6, 200), Here(-170, 220) }, Here(-20, 0));
		if (FMoPlayer* P = D.BorrowPlayer(You)) { MoAct(M, *P, 8.6f, TEXT("step_back"), true, 0.3f); }
		Keep(5.8f, Here(330, 150, 250), Here(-30, -6, 98), 64.f);
		return;
	}
	if (ChoiceId == TEXT("house"))
	{
		S.Length = 13.f;
		Frame(O + FVector(3200, 330, 0), 0.f, 460, 190, 250);
		const FLinearColor Wall(0.27f, 0.25f, 0.17f), Oak(0.15f, 0.09f, 0.045f);
		USceneComponent* G = Shell(-90, 90, Wall, FLinearColor(0.1f, 0.06f, 0.035f), FLinearColor(0.32f, 0.32f, 0.29f));
		USceneComponent* Lf = Part(TEXT("leaf")); D.Box(Lf, FVector(0, 46, 102), FVector(5, 90, 202), Oak); Lf->SetRelativeRotation(FRotator(0, 100, 0));
		// the table, and what he had got to
		D.Box(G, FVector(260, 0, 74), FVector(84, 150, 5), Oak); for (const float X : { 226.f, 294.f }) { for (const float Y : { -66.f, 66.f }) { D.Box(G, FVector(X, Y, 36), FVector(6, 6, 72), Oak); } }
		D.Box(G, FVector(334, 10, 44), FVector(42, 44, 5), Oak); D.Box(G, FVector(354, 10, 74), FVector(4, 44, 60), Oak); for (const float X : { 318.f, 350.f }) { for (const float Y : { -8.f, 28.f }) { D.Box(G, FVector(X, Y, 21), FVector(4, 4, 42), Oak); } }
		USceneComponent* List = D.AddGroup(G, FVector(252, -26, 77.2), FRotator(0, 12, 0)); D.Box(List, FVector::ZeroVector, FVector(40, 32, 0.5f), StPaper * 1.2f); D.Box(List, FVector(0, 0, 0.5f), FVector(36, 0.7f, 0.2f), MoDark); for (int32 i = 0; i < 9; ++i) { for (int32 k = 0; k < 2; ++k) { if (i == 8 && k) { continue; } D.Box(List, FVector(-15 + 3.6f * i, k ? 8 : -8, 0.5f), FVector(0.9f, 9 + (i * 5 + k * 3) % 5, 0.2f), MoDark); } }
		D.AddShape(G, D.Cylinder, FVector(270, -22, 78), FRotator(90, 64, 0), FVector(0.012f, 0.012f, 0.14f), FLinearColor(0.6f, 0.4f, 0.04f));
		D.AddShape(G, D.Cylinder, FVector(238, 48, 81), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.1f), SbWhite); D.AddShape(G, D.Cylinder, FVector(238, 48, 86.2f), FRotator::ZeroRotator, FVector(0.08f, 0.08f, 0.004f), FLinearColor(0.5f, 0.6f, 0.7f)); // frozen over
		// the pantry: a cupboard as wide as the wall, shut
		USceneComponent* Pan = D.AddGroup(G, FVector(456, 0, 0));
		D.Box(Pan, FVector(-2, -90, 108), FVector(3, 150, 216), SbBlack); for (const float Y : { -166.f, -14.f }) { D.Box(Pan, FVector(-18, Y, 108), FVector(36, 5, 216), Oak); } for (int32 r = 0; r < 4; ++r) { D.Box(Pan, FVector(-18, -90, 44 + 44 * r), FVector(34, 150, 3), Oak); for (int32 i = 0; i < 7; ++i) { if (r == 1 && i < 3) { continue; } Jar(Pan, FVector(-22 + 6 * (i % 2), -154 + 21 * i, 46 + 44 * r - (r == 3 ? 0 : 0)), i + r); } }
		for (int32 i = 0; i < 3; ++i) { Tin(Pan, FVector(-22, -152 + 13 * i, 95), i, true); }
		USceneComponent* Pd = D.AddGroup(Pan, FVector(-38, -166, 0)); D.SeqNamed.Add(TEXT("pantry"), Pd); D.Box(Pd, FVector(0, 76, 108), FVector(4, 150, 214), Oak * 1.4f); D.Box(Pd, FVector(-4, 140, 104), FVector(5, 4, 12), StTin);
		D.AddPointLight(G, FVector(-160, 90, 200), SbCold, 16.f, 900.f, true); D.AddPointLight(G, FVector(120, -30, 210), SbCold, 4.f, 520.f, false);
		FMoPlayer* He = Guest(TEXT("cellarman"), false, Pl(330, 10), 180.f, 1.f); He->Keys.Reset(); MoPlace(*He, 0.f, MoFlat(Pl(330, 10)), 180.f); MoAct(M, *He, 0.f, TEXT("cellar_list"), true, 0.f);
		// nobody says good evening
		const FString K = Party.Num() ? L : You;
		if (FMoPlayer* P = Put(K, 0.f, Pl(60, -90), 0.f)) { MoGo(*P, 0.6f, { MoFlat(Pl(170, -96)) }, 58.f); MoFace(*P, 2.8f, 38.f, 0.9f); }
		Onlookers(0.f, { Pl(24, -84), Pl(-70, -100), Pl(-90, -40), Pl(-150, -110), Pl(-170, -50) }, Pl(300, 10), { K });
		Still(0.f, Pl(430, 164, 146), Pl(190, -40, 102), 62.f);
		// the lamp has been put down next to it, and the cupboard is open
		USceneComponent* Lit = D.AddGroup(G, FVector(236, -62, 77)); D.AddShape(Lit, D.Cylinder, FVector(0, 0, 3), FRotator::ZeroRotator, FVector(0.12f, 0.12f, 0.06f), SbIron); D.AddShape(Lit, D.Sphere, FVector(0, 0, 13), FRotator::ZeroRotator, FVector(0.08f, 0.08f, 0.13f), MoWarm * 8.f, true, false); D.AddShape(Lit, D.Cylinder, FVector(0, 0, 21), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.03f), SbIron); Later(Lit, 5.6f);
		TWeakObjectPtr<UPointLightComponent> Glow = D.AddPointLight(G, FVector(228, -62, 118), MoWarm, 0.f, 620.f, true); MoCue(S, 5.6f, [Glow]() { if (Glow.IsValid()) { Glow->SetIntensity(11.f); } });
		Swing(TEXT("pantry"), 5.6f, 5.61f, 0.f, 96.f);
		Reach(K, 5.6f, Pl(430, -70), 0.f, TEXT("kneel_work"), 42., 0., 0.8f); // the lowest shelf, one jar after another
		TArray<USceneComponent*> Row; Pan->GetChildrenComponents(false, Row);
		int32 n = 0; for (USceneComponent* X : Row) { const FVector Q = Pan->GetComponentTransform().InverseTransformPosition(X->GetComponentLocation()); if (FMath::Abs(Q.Z - 46.) < 1. && Q.Y > -96. && Q.Y < -40.) { Show(X, 8.6f + 1.2f * n++, false); } }
		Onlookers(5.6f, { Pl(60, 140), Pl(40, 60), Pl(90, 90), Pl(-90, -60), Pl(-60, -110), Pl(-140, -90) }, Pl(320, 0), { K });
		Keep(5.6f, Pl(116, -96, 158), Pl(324, -26, 88), 62.f);
		return;
	}
	// it goes round in the yard, and she goes on talking
	S.Length = 12.5f;
	if (bDrive) { DriveOn(0.8f); }
	else { const TArray<FString> All = Everybody(); for (int32 i = 0; i < All.Num(); ++i) { if (FMoPlayer* P = Put(All[i], 0.f, Here(240 + 60 * i, -150 + 50 * (i % 3)), 220.f)) { MoGo(*P, 0.1f + 0.2f * i, { MoFlat(Here(900 + 60 * i, -420)) }, 84.f); } } }
	Still(0.f, Here(-250, 210, 190), Here(330, -190, 60), 58.f);
	Rattle({ 7.4f, 9.6f });
	Keep(6.4f, Here(176, -226, 150), Here(-26, 24, 66), 60.f);
}

// ------------------------------------------------------------------ the table is laid: a room beside the cabin, seen as the cabin

void FWRStopB::TableSet()
{
	const FLinearColor Logs(0.15f, 0.085f, 0.045f), Oak(0.17f, 0.1f, 0.05f);
	USceneComponent* G = Shell(-90, 100, Logs * 1.25f, FLinearColor(0.1f, 0.062f, 0.036f), Logs);
	for (int32 i = 0; i < 9; ++i) { D.AddShape(G, D.Cylinder, FVector(-12, Half + 14, 16 + 29 * i), FRotator(0, 0, 90), FVector(0.24f, 0.24f, 0.34f), Logs); }
	USceneComponent* Lf = Part(TEXT("leaf")); D.Box(Lf, FVector(0, 46, 102), FVector(5, 90, 202), Oak); for (const float Z : { 40.f, 160.f }) { D.Box(Lf, FVector(3, 46, Z), FVector(3, 84, 12), Oak * 0.7f); } D.Box(Lf, FVector(0, 80, 100), FVector(13, 4, 4), StTin);
	for (int32 i = 0; i < 4; ++i) { D.Box(G, FVector(90 + 170 * i, 0, High0 - 8), FVector(16, Half * 2, 16), Logs * 0.7f); }
	const int32 N = Places();
	const double Long = N > 4 ? 380. : N > 2 ? 260. : 160., Mid = 210. + Long * 0.5;
	USceneComponent* T0 = D.AddGroup(G, FVector(0, 0, 0)); D.SeqNamed.Add(TEXT("table"), T0);
	D.Box(T0, FVector(Mid, 0, 74), FVector(Long, 96, 5), Oak); D.Box(T0, FVector(Mid, 0, 76.8f), FVector(Long - 30, 40, 0.5f), FLinearColor(0.34f, 0.05f, 0.03f)); // a cloth down the middle
	for (const double X : { Mid - Long * 0.5 + 14, Mid + Long * 0.5 - 14 }) { for (const float Y : { -38.f, 38.f }) { D.Box(T0, FVector(X, Y, 36), FVector(7, 7, 72), Oak); } }
	// as many as are in the car. Not one more
	for (int32 i = 0; i < N; ++i)
	{
		const FVector P = Seat0(i); const float Sd = P.Y > 0 ? 1.f : -1.f;
		D.Box(T0, P + FVector(0, 0, 44), FVector(42, 40, 4), Oak * 0.8f); D.Box(T0, P + FVector(0, Sd * 20, 72), FVector(40, 4, 54), Oak * 0.8f); for (const float X : { -17.f, 17.f }) { D.Box(T0, P + FVector(X, Sd * 17, 21), FVector(4, 4, 42), Oak * 0.8f); D.Box(T0, P + FVector(X, Sd * -17, 21), FVector(4, 4, 42), Oak * 0.8f); }
		USceneComponent* Pt = D.AddGroup(T0, FVector(P.X, Sd * 34, 77)); D.SeqNamed.Add(FString::Printf(TEXT("plate%d"), i), Pt);
		D.AddShape(Pt, D.Cylinder, FVector(0, 0, 0.8f), FRotator::ZeroRotator, FVector(0.25f, 0.25f, 0.016f), SbWhite); D.AddShape(Pt, D.Cylinder, FVector(-Sd * 19, Sd * -12, 5), FRotator::ZeroRotator, FVector(0.075f, 0.075f, 0.1f), StTin * 1.6f); D.Box(Pt, FVector(Sd * 17, 0, 0.6f), FVector(2, 17, 0.6f), StTin * 1.8f); D.Box(Pt, FVector(-Sd * 16.5f, 4, 0.6f), FVector(1.6f, 17, 0.6f), StTin * 1.8f);
		USceneComponent* Fd = D.AddGroup(Pt, FVector(0, 0, 2)); D.SeqNamed.Add(FString::Printf(TEXT("food%d"), i), Fd); D.AddShape(Fd, D.Sphere, FVector(-3, 2, 1), FRotator::ZeroRotator, FVector(0.13f, 0.12f, 0.06f), FLinearColor(0.34f, 0.15f, 0.04f)); D.AddShape(Fd, D.Sphere, FVector(5, -3, 1), FRotator::ZeroRotator, FVector(0.09f, 0.1f, 0.05f), FLinearColor(0.6f, 0.5f, 0.26f)); D.AddShape(Fd, D.Sphere, FVector(3, 6, 1), FRotator::ZeroRotator, FVector(0.07f, 0.05f, 0.04f), FLinearColor(0.08f, 0.2f, 0.04f));
		if (USceneComponent* Steam = D.AddPuff(Fd, FVector(0, 0, 16), 13.f, 24.f, FLinearColor(0.6f, 0.6f, 0.62f), 0.14f)) { (void)Steam; }
	}
	// the pot, bread, salt, two candles
	USceneComponent* Pot0 = D.AddGroup(T0, FVector(Mid + 6, 0, 77)); D.SeqNamed.Add(TEXT("pot"), Pot0);
	D.AddShape(Pot0, D.Cylinder, FVector(0, 0, 11), FRotator::ZeroRotator, FVector(0.32f, 0.32f, 0.22f), FLinearColor(0.12f, 0.02f, 0.015f)); D.AddShape(Pot0, D.Cylinder, FVector(0, 0, 22.3f), FRotator::ZeroRotator, FVector(0.29f, 0.29f, 0.008f), FLinearColor(0.3f, 0.12f, 0.03f)); for (const float X : { -18.f, 18.f }) { D.Box(Pot0, FVector(X, 0, 17), FVector(6, 11, 3), SbIron); }
	USceneComponent* Top = D.AddGroup(Pot0, FVector(0, 0, 23)); D.SeqNamed.Add(TEXT("lid"), Top); D.AddShape(Top, D.Cylinder, FVector(0, 0, 1), FRotator::ZeroRotator, FVector(0.33f, 0.33f, 0.025f), FLinearColor(0.12f, 0.02f, 0.015f)); D.AddShape(Top, D.Sphere, FVector(0, 0, 4), FRotator::ZeroRotator, FVector(0.06f), SbIron);
	USceneComponent* Tied = D.AddGroup(Pot0, FVector(0, 0, 0)); D.SeqNamed.Add(TEXT("tied"), Tied); for (const float A : { 0.f, 90.f }) { D.Box(Tied, FVector(0, 0, 25.6f), FVector(36, 5, 1.2f), StPaper, FRotator(0, A, 0)); for (const float X : { -17.f, 17.f }) { const FVector E = FRotator(0, A, 0).RotateVector(FVector(X, 0, 12)); D.Box(Tied, E, FVector(1.2f, 5, 27), StPaper, FRotator(0, A, 0)); } } D.AddShape(Tied, D.Sphere, FVector(0, 0, 29), FRotator::ZeroRotator, FVector(0.09f, 0.07f, 0.05f), StPaper); for (const float A : { 30.f, 205.f }) { D.Box(Tied, FVector(0, 0, 31) + FRotator(0, A, 0).RotateVector(FVector(7, 0, 0)), FVector(13, 4, 1), StPaper, FRotator(24, A, 0)); }
	Top->SetRelativeScale3D(FVector(0.001)); Tied->SetRelativeScale3D(FVector(0.001));
	D.AddShape(T0, D.Cylinder, FVector(Mid - 44, 8, 81), FRotator::ZeroRotator, FVector(0.045f, 0.045f, 0.08f), SbWhite * 1.2f); D.AddShape(T0, D.Cylinder, FVector(Mid - 44, 8, 86), FRotator::ZeroRotator, FVector(0.04f, 0.04f, 0.02f), StTin); // the salt
	D.AddShape(T0, D.Sphere, FVector(Mid + 42, -4, 82), FRotator(0, 20, 0), FVector(0.3f, 0.15f, 0.12f), FLinearColor(0.3f, 0.15f, 0.05f)); 
	for (const double X : { Mid - 66., Mid + 72. }) { if (N < 3 && X > Mid) { continue; } D.AddShape(T0, D.Cylinder, FVector(X, 0, 84), FRotator::ZeroRotator, FVector(0.035f, 0.035f, 0.15f), SbWhite); D.AddShape(T0, D.Sphere, FVector(X, 0, 94), FRotator::ZeroRotator, FVector(0.022f, 0.022f, 0.05f), MoWarm * 12.f, true, false); }
	D.AddPointLight(T0, FVector(Mid - 30, 0, 128), MoWarm, 12.f, 760.f, true);
	// the stove in the corner, lit, with wood beside it
	USceneComponent* St0 = D.AddGroup(G, FVector(Deep - 60, Half - 62, 0)); D.Box(St0, FVector(0, 0, 52), FVector(60, 62, 66), SbIron); D.Box(St0, FVector(0, 0, 87), FVector(68, 70, 5), SbIron); D.AddShape(St0, D.Cylinder, FVector(12, 0, 170), FRotator::ZeroRotator, FVector(0.17f, 0.17f, 1.64f), SbIron); D.Box(St0, FVector(-31, 0, 48), FVector(2, 36, 30), FLinearColor(1.f, 0.36f, 0.08f) * 5.f, FRotator::ZeroRotator, true); for (int32 i = 0; i < 3; ++i) { D.Box(St0, FVector(-32.5f, -9 + 9 * i, 48), FVector(2, 2, 32), SbIron); } for (const float X : { -24.f, 24.f }) { for (const float Y : { -24.f, 24.f }) { D.Box(St0, FVector(X, Y, 9), FVector(6, 6, 20), SbIron); } }
	D.AddPointLight(St0, FVector(-62, -10, 58), FLinearColor(1.f, 0.5f, 0.2f), 15.f, 800.f, true);
	for (int32 i = 0; i < 6; ++i) { D.AddShape(G, D.Cylinder, FVector(Deep - 30, 52 - 13 * (i % 3) + (i > 2 ? 6 : 0), 8 + 12 * (i / 3)), FRotator(90, 0, 0), FVector(0.12f, 0.12f, 0.46f), Oak * (0.7f + 0.1f * i)); }
	// a chest of drawers with nothing on it, hooks with nothing on them, a bench by the door
	USceneComponent* Ch = D.AddGroup(G, FVector(Deep - 130, -Half + 28, 0)); D.Box(Ch, FVector(0, -24, 52), FVector(120, 4, 104), Oak * 0.6f); for (const float X : { -58.f, 58.f }) { D.Box(Ch, FVector(X, 0, 52), FVector(4, 50, 104), Oak); } D.Box(Ch, FVector(0, 0, 105), FVector(124, 54, 4), Oak);
	for (int32 i = 0; i < 4; ++i) { USceneComponent* W1 = D.AddGroup(Ch, FVector(0, 0, 17 + 24 * i)); D.SeqNamed.Add(FString::Printf(TEXT("chest%d"), i), W1); D.Box(W1, FVector(0, 26, 0), FVector(112, 3, 22), Oak * 1.3f); D.Box(W1, FVector(0, 0, -9), FVector(110, 48, 2), Oak * 0.8f); for (const float X : { -54.f, 54.f }) { D.Box(W1, FVector(X, 0, -1), FVector(2, 48, 16), Oak * 0.8f); } for (const float X : { -28.f, 28.f }) { D.AddShape(W1, D.Sphere, FVector(X, 29, 1), FRotator::ZeroRotator, FVector(0.045f), StTin); } }
	D.Box(G, FVector(110, -Half + 2, 168), FVector(130, 3, 12), Oak); for (int32 i = 0; i < 5; ++i) { D.Box(G, FVector(60 + 25 * i, -Half + 8, 167), FVector(3, 10, 3), StTin); }
	USceneComponent* Bn = D.AddGroup(G, FVector(110, -Half + 24, 0)); D.Box(Bn, FVector(0, 0, 44), FVector(130, 38, 5), Oak); for (const float X : { -56.f, 56.f }) { D.Box(Bn, FVector(X, 0, 21), FVector(5, 34, 42), Oak); }
	for (int32 i = 0; i < 2; ++i) { USceneComponent* Bl = D.AddGroup(Bn, FVector(-24 + 50 * i, 0, 47)); const FLinearColor Wool = i ? FLinearColor(0.06f, 0.1f, 0.18f) : FLinearColor(0.34f, 0.06f, 0.04f); for (int32 k = 0; k < 3; ++k) { D.Box(Bl, FVector(0, 0, 3.5f + 6 * k), FVector(42 - k, 32 - k, 5.4f), Wool * (1.f - 0.12f * k)); } D.Box(Bl, FVector(8, 0, 9), FVector(5, 33.5f, 18.4f), StPaper * 0.8f); }
	// the night outside
	D.AddPointLight(G, FVector(-190, -40, 230), SbCold, 11.f, 1100.f, true);
}

void FWRStopB::Table(const FString& ChoiceId, const FString& Text)
{
	USceneComponent* G = Part(TEXT("room")); USceneComponent* Pot0 = Part(TEXT("pot"));
	if (!G || !Pot0) { return; }
	const FString L = Lead(), H = Other();
	const TArray<FString> All = Everybody();
	const int32 N = Places();
	const double Long = N > 4 ? 380. : N > 2 ? 260. : 160., Mid = 210. + Long * 0.5;
	const auto SitAll = [&](float T, const TCHAR* Act) { for (int32 i = 0; i < All.Num() && i < 6; ++i) { const FVector P = Seat0(i); if (FMoPlayer* Q = Put(All[i], T, Pl(P.X, P.Y), Tu(P.Y > 0 ? -90.f : 90.f), Act)) { Q->Keys.Last().Rate = 0.8f + 0.09f * ((i * 3) % 5); } } };
	if (ChoiceId == TEXT("eat"))
	{
		const bool bStops = Text.Contains(TEXT("stops"));
		S.Length = 12.5f;
		SitAll(0.f, TEXT("table_eat"));
		for (int32 i = 0; i < All.Num() && i < 6; ++i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { D.HoldProp(P, FMoProp::Fork); } }
		if (!bStops)
		{
			Still(0.f, Pl(-130, 158, 152), Pl(Mid, -6, 98), 40.f); // from out there it looks like somebody's family
			for (int32 i = 0; i < N; ++i) { if (USceneComponent* X = Part(*FString::Printf(TEXT("food%d"), i))) { Small(X, 5.2f + (i % 3 == 1 ? 3.f : 0.f), false); } }
			SitAll(5.2f, TEXT("sit_cup"));
			Keep(5.2f, Pl(FMath::Min(Mid + Long * 0.5 + 190., Deep - 12.), 0, 214), Pl(N > 4 ? Mid + 20 : Mid - 20, 0, N > 4 ? 88 : 94), N > 4 ? 80.f : 57.f);
			return;
		}
		Still(0.f, Pl(Deep - 18, 24, 146), Pl(Mid - 20, -4, 92), 48.f);
		// one, and then the next. Nobody has said anything yet
		SitAll(5.f, TEXT("table_eat"));
		for (int32 i = 0; i < All.Num() && i < 6; ++i) { if (FMoPlayer* P = D.BorrowPlayer(All[i])) { MoAct(M, *P, 6.6f + 0.75f * ((i * 2) % 5) + 0.2f * i, TEXT("table_stop"), true, 0.5f); } }
		Keep(5.f, Pl(96, -20, 150), Pl(Mid + 20, 2, 84), 60.f);
		return;
	}
	if (ChoiceId == TEXT("pack"))
	{
		S.Length = 12.5f;
		USceneComponent* Top = Part(TEXT("lid")); USceneComponent* Tied = Part(TEXT("tied"));
		for (int32 i = 0; i < N; ++i) { if (USceneComponent* X = Part(*FString::Printf(TEXT("food%d"), i))) { Small(X, 0.f, false); } }
		if (Top) { Small(Top, 1.4f, true); } if (Tied) { Small(Tied, 3.f, true); } Sound(1.4f, TEXT("click"), 0.8f);
		Put(You, 0.f, Pl(Mid + 6, -64), Tu(90), TEXT("tie_bag"));
		if (L != You) { Put(L, 0.f, Pl(110, -86), Tu(170), TEXT("look_past")); }
		Onlookers(0.f, { Pl(150, 90), Pl(80, 30), Pl(70, 120), Pl(60, -20) }, Pl(-100, -90), { You, L });
		Still(0.f, Pl(Mid + 90, 180, 156), Pl(Mid - 34, -40, 110), 62.f);
		// on the back seat, like somebody. The door of the house is still open
		Measure();
		const FVector Rear = Car.TransformPosition(D.CarSeat(bTall ? 1 : 3));
		if (!bDrive) { Keep(5.2f, Pl(-300, 40, 146), Pl(60, -40, 110), 50.f); return; }
		Show(Pot0, 5.2f, false);
		// on somebody's knees, both hands round it
		if (FMoPlayer* P = Sit(L, 5.2f, TEXT("table_hold"))) { MoPlace(*P, 5.2f, MoFlat(Rear), D.Stages[Stage].CarYaw); MoAct(M, *P, 5.2f, TEXT("table_hold"), true, 0.f); }
		USceneComponent* In0 = D.AddGroup(D.Root, Rear + FRotator(0, D.Stages[Stage].CarYaw, 0).RotateVector(FVector(35, 0, 10)), FRotator(0, D.Stages[Stage].CarYaw, 0)); Later(In0, 5.2f);
		D.AddShape(In0, D.Cylinder, FVector(0, 0, 11), FRotator::ZeroRotator, FVector(0.32f, 0.32f, 0.22f), FLinearColor(0.12f, 0.02f, 0.015f)); D.AddShape(In0, D.Cylinder, FVector(0, 0, 24), FRotator::ZeroRotator, FVector(0.33f, 0.33f, 0.025f), FLinearColor(0.12f, 0.02f, 0.015f)); for (const float A : { 20.f, 110.f }) { D.Box(In0, FVector(0, 0, 25.6f), FVector(36, 5, 1.2f), StPaper, FRotator(0, A, 0)); for (const float X : { -17.f, 17.f }) { D.Box(In0, FRotator(0, A, 0).RotateVector(FVector(X, 0, 12)), FVector(1.2f, 5, 27), StPaper, FRotator(0, A, 0)); } } D.AddShape(In0, D.Sphere, FVector(0, 0, 29), FRotator::ZeroRotator, FVector(0.09f, 0.07f, 0.05f), StPaper);
		if (USceneComponent* Steam = D.AddPuff(In0, FVector(0, 0, 40), 18.f, 26.f, FLinearColor(0.6f, 0.6f, 0.62f), 0.12f)) { (void)Steam; }
		D.AddPointLight(D.Root, Rear + FVector(10, -40, 60), MoWarm, 3.f, 260.f, false);
		Onlookers(5.2f, { Pl(-210, -170), Pl(-290, -140), Pl(-160, -230), Pl(-320, -220), Pl(-240, -270), Pl(-120, 170) }, Pl(-600, -100), { L });
		// from the far side of the car, across the seat
		const FVector Local = Car.InverseTransformPosition(Rear);
		Keep(5.2f, Car.TransformPosition(FVector(Local.X + 84., bTall ? -250. : -205., Local.Z + 46.)), Car.TransformPosition(Local + FVector(26, 0, 26)), 58.f);
		return;
	}
	if (ChoiceId == TEXT("search"))
	{
		S.Length = 13.f;
		// one, and the next, and the next. Not even a button
		const FVector Out1 = Pl(0, 34) - Pl(0, 0);
		for (int32 i = 0; i < 3; ++i) { const float T = 0.8f + 1.5f * i; Shift(Part(*FString::Printf(TEXT("chest%d"), 3 - i)), T, T + 0.5f, Out1 * (1. - 0.2 * i)); Sound(T, TEXT("mo_scratch"), 0.4f); }
		Reach(L, 0.f, Pl(Deep - 130, -Half + 84), Tu(-90), TEXT("take_out"), 56., 8., 0.9f);
		Onlookers(0.f, { Pl(150, 90), Pl(90, 0), Pl(80, 140), Pl(150, -100), Pl(60, 70) }, Pl(Deep - 130, -Half), { L });
		Lamp(G, FVector(Deep - 84, -Half + 22, 116), 15.f, 620.f);
		Still(0.f, Pl(Deep - 18, 70, 166), Pl(Deep - 146, -Half + 60, 114), 70.f);
		// two of them, folded the way you leave them for somebody
		Put(You, 5.8f, Pl(46, -Half + 74), Tu(-42), TEXT("kneel_work")); if (FMoPlayer* P = D.BorrowPlayer(You)) { P->Keys.Last().Rate = 0.4f; }
		if (L != You) { Put(L, 5.8f, Pl(226, -Half + 60), Tu(-160), TEXT("hold_arm")); }
		Onlookers(5.8f, { Pl(330, 130), Pl(400, -140), Pl(430, 120), Pl(480, -150) }, Pl(110, -Half + 30), { You, L });
		D.AddPointLight(G, FVector(120, -60, 170), MoWarm, 5.f, 420.f, false);
		Keep(5.8f, Pl(190, 130, 158), Pl(122, -Half + 10, 98), 60.f);
		return;
	}
	// out, all of them. The last one has a hand on the door
	S.Length = 12.f;
	for (int32 i = 1; i < All.Num() && i < 6; ++i) { if (FMoPlayer* P = Put(All[i], 0.f, Pl(150 - 26 * i, i % 2 ? -40 : -100), Tu(196))) { MoGo(*P, 0.2f + 0.45f * ((5 - i) % 5), { MoFlat(Pl(30, -90)), MoFlat(Pl(-120, -90)), MoFlat(Pl(-420, -60 - 40 * i)) }, 96.f); } }
	if (FMoPlayer* P = Put(You, 0.f, Pl(190, -110), Tu(20))) { MoStop(*P, 0.f); MoFace(*P, 2.4f, Tu(170), 0.9f); MoGo(*P, 3.f, { MoFlat(Pl(60, -92)) }, 70.f); }
	Swing(TEXT("leaf"), 0.f, 0.01f, 104.f, 104.f);
	Still(0.f, Pl(270, 180, 156), Pl(60, -70, 112), 62.f);
	Swing(TEXT("leaf"), 6.f, 7.2f, 70.f, 0.f); Sound(7.1f, TEXT("door"), 0.8f);
	Reach(You, 5.2f, Pl(-34, -56), Tu(0), TEXT("hall_give"), 40., 4.); if (FMoPlayer* P = D.BorrowPlayer(You)) { MoGo(*P, 7.9f, { MoFlat(Pl(-160, -140)), MoFlat(Pl(-520, -330)) }, 92.f); }
	for (int32 i = 1; i < All.Num() && i < 6; ++i) { Put(All[i], 5.2f, Pl(-420 - 40 * i, -240 - 50 * (i % 3)), Tu(200)); }
	Keep(5.2f, Pl(-330, 190, 152), Pl(0, 14, 122), 54.f);
}

// ------------------------------------------------------------------ how they begin, and what came of it

void FWRStopB::Intro(const FString& Id)
{
	if (Id == TEXT("s_cells"))
	{
		S.Name = TEXT("one cell locked"); S.Length = 12.f;
		Frame(O + FVector(1450, -960, 0), -90.f, 760, 300, 262);
		CellsSet();
		FMoPlayer* He = Guest(TEXT("cellman"), false, Pl(545, 238), Tu(180)); if (!He) { return; }
		// a hand, and what it cannot get to
		MoPlace(*He, 0.f, MoFlat(Pl(545, 236)), Tu(180)); MoAct(M, *He, 0.f, TEXT("cells_reach"), true, 0.f);
		Onlookers(0.f, { Pl(-300, 40), Pl(-360, 110), Pl(-420, -20), Pl(-380, -90), Pl(-470, 60), Pl(-520, -40) }, Pl(0, 60));
		Still(0.f, Pl(356, 226, 160), Pl(482, 268, 146), 52.f);
		Still(3.8f, Pl(34, -262, 168), Pl(420, 90, 106), 62.f);
		MoAct(M, *He, 6.f, TEXT("cells_bars"), true, 0.8f);
		MoPlace(*He, 7.4f, MoFlat(Pl(545, 180)), Tu(188)); MoAct(M, *He, 7.4f, TEXT("cells_bars"), true, 0.f);
		Onlookers(7.4f, { Pl(414, 46), Pl(444, -26), Pl(364, 0), Pl(404, -74), Pl(474, -100), Pl(334, 62) }, Pl(545, 180));
		Keep(7.4f, Pl(130, 232, 156), Pl(440, 100, 118), 58.f);
	}
	else if (Id == TEXT("s_vet"))
	{
		S.Name = TEXT("the animal clinic"); S.Length = 12.f;
		Frame(O + FVector(1450, -960, 0), -90.f, 700, 320, 262);
		VetSet();
		FMoPlayer* She = Guest(TEXT("vet"), true, Pl(420, -172), Tu(-90), 0.98f); if (!She) { return; }
		MoPlace(*She, 0.f, MoFlat(Pl(530, -172)), Tu(-90)); MoAct(M, *She, 0.f, TEXT("take_out"), true, 0.f, 0.8f);
		Onlookers(0.f, { Pl(-300, 40), Pl(-360, 110), Pl(-420, -20), Pl(-380, -90), Pl(-470, 60), Pl(-520, -40) }, Pl(0, 60));
		Barking(1.f, 7.6f);
		Still(0.f, Pl(40, 250, 164), Pl(470, -120, 88), 64.f);
		Still(4.4f, Pl(382, -118, 82), Pl(408, -262, 60), 46.f);
		MoPlace(*She, 7.6f, MoFlat(Pl(470, 10)), Tu(184)); MoStop(*She, 7.6f); D.HoldProp(She, FMoProp::Can, -1.e6f, 0.f, O - FVector(0, 0, 900));
		Onlookers(7.6f, { Pl(200, 20), Pl(150, 100), Pl(170, -60), Pl(100, 30), Pl(90, 130), Pl(90, -60) }, Pl(470, 10));
		Keep(7.6f, Pl(444, 298, 154), Pl(312, 0, 112), 72.f);
	}
	else if (Id == TEXT("s_cellar"))
	{
		S.Name = TEXT("the cellar door"); S.Length = 12.f;
		CellarSet();
		USceneComponent* Lock = Part(TEXT("lock")); if (!Lock) { return; }
		const TArray<FVector> Came = { Here(124, 50), Here(184, -34), Here(100, 176), Here(192, 122), Here(184, 244), Here(30, 236) };
		Onlookers(0.f, { Here(330, 70), Here(380, 150), Here(420, 40), Here(460, 130), Here(480, 210), Here(400, 240) }, Site);
		Still(0.f, Here(560, -430, 150), Here(-120, 110, 104), 50.f);
		Rattle({ 6.2f });
		Still(4.2f, Here(170, 26, 196), Here(-34, 0, 54), 58.f);
		Onlookers(8.f, Came, Site);
		Keep(8.f, Here(64, -372, 236), Here(50, 30, 90), 69.f);
	}
	else if (Id == TEXT("s_table"))
	{
		S.Name = TEXT("the table is laid"); S.Length = 12.f;
		Frame(O + FVector(-418, 512, 0), 90.f, 720, 200, 248);
		TableSet();
		const int32 N = Places(); const double Long = N > 4 ? 380. : N > 2 ? 260. : 160., Mid = 210. + Long * 0.5;
		// it is warm in here, and the door opens
		const TArray<FString> All = Everybody();
		for (int32 i = 0; i < All.Num() && i < 6; ++i) { if (FMoPlayer* P = Put(All[i], 0.f, Pl(-90 - 70 * i, -90 + 14 * (i % 2)), Tu(0))) { MoGo(*P, 3.2f + 0.5f * i, { MoFlat(Pl(40 + 60 * (i == 0), -90)) }, 62.f); } }
		Swing(TEXT("leaf"), 2.3f, 3.4f, 0.f, 104.f); Sound(2.3f, TEXT("door"), 0.5f);
		Still(0.f, Pl(Deep - 26, 30, 146), Pl(150, -20, 92), 58.f);
		// so many plates
		Still(5.f, Pl(Mid - Long * 0.5 - 60, 70, 134), Pl(Mid + 10, -8, 76), 54.f);
		Onlookers(7.8f, { Pl(150, -70), Pl(110, 20), Pl(70, -110), Pl(150, 110), Pl(60, 60), Pl(40, -30) }, Pl(Mid, 0, 0));
		Keep(7.8f, Pl(Mid + Long * 0.5 + 60, -150, 158), Pl(170, 10, 106), 64.f);
	}
}

void FWRStopB::Outcome(const FString& Id, const FString& ChoiceId, const FString& Text)
{
	if (Id == TEXT("s_cells")) { Frame(O + FVector(1450, -960, 0), -90.f, 760, 300, 262); Cells(ChoiceId); }
	else if (Id == TEXT("s_vet")) { Frame(O + FVector(1450, -960, 0), -90.f, 700, 320, 262); Vet(ChoiceId); }
	else if (Id == TEXT("s_cellar")) { Cellar(ChoiceId); }
	else if (Id == TEXT("s_table")) { Frame(O + FVector(-418, 512, 0), 90.f, 720, 200, 248); Table(ChoiceId, Text); }
}
