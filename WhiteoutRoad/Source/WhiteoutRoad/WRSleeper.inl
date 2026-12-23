// The big scenes of the Sleeper story. Included by WRMoments.cpp after the nights, whose FWRNight they use. How they are staged and filmed: docs/big-scenes.md.
// So far: somebody gets up in the night and walks to the sea (h_walk). The rules decide it (UWRGame::WalkOff) and say what it was in WalkAct.

FString AWRDirector::ActWho() const { return Game->GetScreen().ActWho; }
FString AWRDirector::ActHow() const { const FString& A = Game->GetScreen().Act; return A.StartsWith(TEXT("h_walk/")) ? A.Mid(7) : FString(); }

void AWRDirector::BareFeet(FMoPlayer& P, bool bOn) { if (USkeletalMeshComponent* Base = P.Base.Get()) { HideBoots(Base, bOn); } }

/** The way from their bed to the dark: Far from the fire, Aside of the way itself. In the camp it goes round the stone and then down the lane without trees ("clear" in data/scenes.json). */
FVector FWRNight::Path(double Far, double Aside, double Z) const { return Gone(Far, Aside + (Stage == TEXT("campfire") ? 8. - 0.34 * FMath::Max(0., Far - 430.) : -20.), Z); }

/** Boots, side by side, the toes to the fire: whoever took them off did it with care. */
USceneComponent* FWRNight::Boots(const FVector& Where, float Yaw)
{
	USceneComponent* G = D.AddGroup(D.Root, Where, FRotator(0, Yaw, 0));
	D.SeqNamed.Add(TEXT("boots"), G);
	if (D.LeftBoots(G)) { return G; }
	const FLinearColor Hide(0.055f, 0.032f, 0.018f), Sole(0.012f, 0.012f, 0.013f);
	for (const float Y : { -7.5f, 7.5f })
	{
		D.AddShape(G, D.Cylinder, FVector(-6, Y, 17), FRotator::ZeroRotator, FVector(0.105f, 0.1f, 0.26f), Hide);
		D.AddShape(G, D.Sphere, FVector(5, Y * 1.08f, 6.5f), FRotator::ZeroRotator, FVector(0.27f, 0.105f, 0.13f), Hide);
		D.Box(G, FVector(1, Y * 1.04f, 1.4f), FVector(30, 10, 2.8f), Sole);
		D.AddShape(G, D.Cylinder, FVector(-6, Y, 30.2f), FRotator::ZeroRotator, FVector(0.085f, 0.08f, 0.004f), Sole, false, false); // it is dark inside
	}
	return G;
}

/** Everybody else sleeps; the one on watch sits with the head on the knees. Nobody lies between the cameras and the way out. */
void FWRNight::Sleepers(float T, const FString& Walker)
{
	static const float Free[6] = { 252, 96, 284, 66, 310, 40 };
	int32 n = 0;
	for (const FString& Id : Party)
	{
		if (Id == Walker) { continue; }
		const float Deg = Free[n % 6];
		if (FMoPlayer* P = Put(Id, T, At(Deg, 182), In(Deg), TEXT("lie"))) { P->Keys.Last().Rate = 0.86f + 0.07f * (n % 4); }
		++n;
	}
}

/** The others the Sleeper has, a long way off, going the same way. Nobody speaks of them. They are there from the cut on, never before. */
void FWRNight::Others(float T)
{
	static const TCHAR* Who[] = { TEXT("hall1"), TEXT("north1"), TEXT("hall3"), TEXT("woman") };
	const double Far[] = { 1180., 1420., 1530., 1810. }, Aside[] = { -100., -175., -70., -190. };
	for (int32 i = 0; i < 4; ++i)
	{
		const FVector A = Path(Far[i], Aside[i]), B = Path(Far[i] + 2600., Aside[i] * 1.6);
		if (FMoPlayer* P = M.Player(Who[i])) { MoGo(*P, T - 0.6f, { MoFlat(B) }, 44.f + 3.f * i); continue; } // they never stopped
		FMoPlayer* P = Guest(Who[i], i == 3, A, MoYaw(MoFlat(A), MoFlat(B)), 0.97f + 0.02f * (i % 3));
		if (!P) { continue; }
		P->Gait = M.Find(TEXT("called_walk")); P->Stride = (float)M.Moves[TEXT("called_walk")][TEXT("stride")].N();
		P->From = T;
		MoPlace(*P, T - 6.f, MoFlat(A), MoYaw(MoFlat(A), MoFlat(B)));
		MoGo(*P, T - 5.9f, { MoFlat(B) }, 44.f + 3.f * i);
	}
}

/** Somebody the Sleeper has: how they walk, and nothing on their feet. */
FMoPlayer* FWRNight::Called(const FString& Id)
{
	FMoPlayer* P = D.BorrowPlayer(Id);
	if (!P) { return nullptr; }
	P->Gait = M.Find(TEXT("called_walk")); P->Stride = (float)M.Moves[TEXT("called_walk")][TEXT("stride")].N();
	D.BareFeet(*P, true);
	return P;
}

void FWRNight::WalkIntro()
{
	const FString Id = D.ActWho(), You = TEXT("player");
	const auto Yaw = [&](const FVector& A, const FVector& B) { return MoYaw(MoFlat(A), MoFlat(B)); };
	S.Name = TEXT("somebody walks off");
	S.Length = 25.f;
	const FVector Bed = Path(150, 24), Edge = Path(330, 0), Stop = Path(470, 0), Watch = At(146, 150);
	Sleepers(0.f, Id);
	Put(You, 0.f, Watch, In(146), TEXT("watch_doze"));
	Boots(Path(190, 26), Yaw(Bed, Fire));

	// 0: the camp from across the fire. She is already standing there, small, with her back to it, and nobody has said so
	FMoPlayer* W = Called(Id);
	if (W)
	{
		MoPlace(*W, 0.f, MoFlat(Path(384, 6)), Yaw(Bed, Stop));
		MoAct(M, *W, 0.f, TEXT("called_stand"), true, 0.f);
		MoGo(*W, 3.6f, { MoFlat(Path(760, 0)) }, 46.f);
	}
	const FWRShot V = D.PickView(Stage, S.After.bOut, { { At(5, 430, 104), Woods(190, -18, 80) }, { At(-20, 430, 104), Woods(190, -18, 80) }, { At(26, 430, 104), Woods(190, -18, 80) } }, 44.f);
	Still(0.f, V.Pos, V.Look, 44.f);

	// 1: the boots that stayed, and the feet that did not
	const float Feet = 6.4f;
	if (W) { MoPlace(*W, Feet, MoFlat(Path(272, 6)), Yaw(Bed, Stop)); MoGo(*W, Feet + 0.02f, { MoFlat(Path(760, 0)) }, 58.f); }
	Still(Feet, Path(30, 112, 25), Path(420, -46, 36), 38.f);
	Prints(Feet, { Path(214, -10), Path(268, 4) }, 0.62f);

	// 2: whoever has the watch wakes up, sees the empty place, and then her
	const float Face_ = 10.8f;
	Put(You, Face_, Watch, In(146), TEXT("watch_wake"));
	Face(Face_, 146, false, 86.f, 37.f, 24.f);

	// 3: her face, from the dark she is going to. The fire is behind her and so is the one who calls
	const float Hers_ = 14.6f;
	if (W) { MoPlace(*W, Hers_, MoFlat(Path(408, 0)), Yaw(Bed, Stop)); MoGo(*W, Hers_ + 0.02f, { MoFlat(Stop) }, 46.f); MoAct(M, *W, Hers_ + 2.f, TEXT("called_answer"), true, 0.7f); }
	if (FMoPlayer* P = Put(You, Hers_, At(158, 150), Yaw(Fire, Stop))) { MoGo(*P, Hers_ + 0.7f, { MoFlat(Woods(222, 104)) }, 62.f); }
	Still(Hers_, Path(668, 118, 152), Path(470, 30, 150), 42.f);

	// 4: what the choice is about, all in one picture: you, her, and how far the dark goes. In it, the others
	const float All = 20.2f;
	if (W) { MoPlace(*W, All, MoFlat(Stop), Yaw(Bed, Stop)); MoAct(M, *W, All, TEXT("called_stand"), true, 0.f); }
	if (FMoPlayer* P = Put(You, All, Woods(250, 128), Yaw(Woods(250, 128), Stop))) { MoAct(M, *P, All + 1.f, TEXT("call_her"), true, 0.8f); }
	Others(All);
	Choice(All, true);
	Prints(All, { Path(214, -10), Path(462, 0) }, 0.62f);
	Sound(Hers_ + 0.4f, TEXT("call_far"), 0.5f);
}

/** The picture behind the choice, and behind every answer that does not end it. */
void FWRNight::Choice(float T, bool bKeep)
{
	const FVector Eye = Woods(40, 132, 150), Look = Path(620, 30, 128);
	if (bKeep) { Keep(T, Eye, Look, 42.f); } else { Still(T, Eye, Look, 42.f); }
}

/** back, name: a word that reaches her. bell. grab: held until it lets go. torn: only the coat stays. lost, let: nobody stops her. again: not that word. missed: nobody woke up. */
void FWRNight::WalkOutcome(const FString& How)
{
	const FString Id = D.ActWho(), You = TEXT("player");
	const auto Yaw = [&](const FVector& A, const FVector& B) { return MoYaw(MoFlat(A), MoFlat(B)); };
	const FVector Bed = Path(150, 24), Stop = Path(470, 0), Near = Woods(250, 128);
	S.Name = TEXT("somebody walks off: ") + How;
	if (How == TEXT("missed"))
	{
		// nobody saw it. It is getting light, the boots are there, and one line of prints goes one way
		S.Length = 12.f;
		Sleepers(0.f, Id);
		if (FMoPlayer* W = D.BorrowPlayer(Id)) { W->Until = 0.f; }
		Boots(Path(190, 26), Yaw(Bed, Fire));
		Morning(0.f, Path(260, 0));
		Prints(0.f, { Path(214, -10), Path(1500, 0) }, 0.62f);
		Put(You, 0.f, Watch0(), In(146), TEXT("watch_wake"));
		Still(0.f, Path(30, 112, 25), Path(420, -46, 36), 38.f);
		Put(You, 5.f, Path(240, 116), Yaw(Path(240, 116), Path(900, 0)), TEXT("stand_dead"));
		Keep(5.f, Woods(20, 118, 146), Path(700, 16, 84), 42.f);
		return;
	}
	FMoPlayer* W = Called(Id);
	if (!W) { S.Length = 4.f; Choice(0.f, true); return; }
	Others(0.f);
	const float Way = Yaw(Bed, Stop);
	Prints(0.f, { Path(214, -10), Path(462, 0) }, 0.62f);
	if (How == TEXT("again"))
	{
		// three more steps. The picture does not move, she does
		S.Length = 5.f;
		const FVector2D At0 = W->At;
		MoGo(*W, 0.8f, { At0 + MoFlat((Path(900, 0) - Stop).GetSafeNormal2D() * 118.) }, 46.f);
		MoAct(M, *W, 3.6f, TEXT("called_stand"), true, 0.6f);
		Choice(0.f, true);
		return;
	}
	if (How == TEXT("torn") || How == TEXT("lost") || How == TEXT("let"))
	{
		const bool bTorn = How == TEXT("torn");
		W->Until = MoLast; // the ones who go are gone when it is over, the others stay in the picture
		S.Length = bTorn ? 17.f : 15.f;
		float T = 0.f;
		if (bTorn)
		{
			MoPlace(*W, 0.f, MoFlat(Stop), Way); MoAct(M, *W, 0.f, TEXT("called_stand"), true, 0.f, 1.6f);
			Put(You, 0.f, Path(440, 0), Way, TEXT("hold_from_behind"));
			Still(0.f, Path(600, 214, 138), Path(456, 0, 128), 46.f);
			T = 3.6f;
		}
		// she goes, and does not look round. You are the one who stays in the light
		MoPlace(*W, T, MoFlat(bTorn ? Path(590, 0) : Path(480, 0)), Way);
		MoGo(*W, T + 0.02f, { MoFlat(Path(2600, 40)) }, 78.f);
		const FVector Mine = bTorn ? Path(436, 14) : Near;
		if (FMoPlayer* P = Put(You, T, Mine, Yaw(Mine, Path(900, 0)), bTorn ? nullptr : How == TEXT("let") ? TEXT("stand_dead") : TEXT("call_her")))
		{
			if (bTorn) { MoAct(M, *P, T, TEXT("coats"), true, 0.f); D.HoldProp(P, FMoProp::Coat, T); }
			else if (How == TEXT("lost")) { MoAct(M, *P, T + 2.4f, TEXT("stand_dead"), true, 1.6f); }
		}
		const auto After = [&](float At_, bool bKeep)
		{
			if (!bTorn) { Choice(At_, bKeep); return; }
			const FVector Eye = Path(206, 0, 150), Look = Path(900, -10, 124);
			if (bKeep) { Keep(At_, Eye, Look, 42.f); } else { Still(At_, Eye, Look, 42.f); }
		};
		After(T, false);
		// your face, with the fire a long way behind it
		const float Back_ = T + 5.4f;
		Still(Back_, Mine + (Path(900, 0) - Mine).GetSafeNormal2D() * 158. + FVector(0, 0, 154) + (Woods(0, 1) - Woods(0, 0)) * 34., Mine + FVector(0, 0, 160), 36.f);
		// and what there is to see now: the prints, and nobody at the end of them
		const float End = Back_ + 3.6f;
		Prints(End, { Path(462, 0), Path(1500, 20) }, 0.62f);
		MoPlace(*W, End, MoFlat(Path(1330, 24)), Way); MoGo(*W, End + 0.02f, { MoFlat(Path(3600, 60)) }, 60.f);
		After(End, true);
		return;
	}

	// ---------- she comes back
	S.Length = 15.f;
	const bool bGrab = How == TEXT("grab"), bBell = How == TEXT("bell");
	float T = 0.f;
	MoPlace(*W, 0.f, MoFlat(Stop), Way); MoAct(M, *W, 0.f, TEXT("called_stand"), true, 0.f, bGrab ? 1.6f : 1.f);
	if (bGrab)
	{
		Put(You, 0.f, Path(440, 0), Way, TEXT("hold_from_behind"));
		Still(0.f, Path(600, 214, 138), Path(456, 0, 128), 46.f);
		T = 3.4f;
	}
	else { Put(You, 0.f, Path(330, 40), Yaw(Path(330, 40), Stop), TEXT("call_her")); }
	if (bBell) { Sound(0.7f, TEXT("handbell"), 0.9f); Sound(1.9f, TEXT("handbell"), 0.8f); }
	// from the dark again, the same picture as before, and this time something happens in the face
	MoAct(M, *W, T + 2.2f, TEXT("called_wake"), true, 0.5f);
	Still(T, Path(668, 118, 152), Path(470, 30, 148), 44.f);
	const float Down = T + 5.8f; // the knees go
	Still(Down, Path(626, 214, 92), Path(446, 0, 92), 52.f);
	if (FMoPlayer* P = Put(You, Down, Path(392, 26), Yaw(Path(392, 26), Path(470, 0)))) { MoGo(*P, Down + 0.05f, { MoFlat(Path(420, 34)) }, 95.f); MoAct(M, *P, Down + 1.0f, TEXT("kneel_by"), true, 0.6f); }
	// the two of them on the ground at the edge of the light, and the line of prints that stops there
	Keep(Down + 4.2f, Path(222, -200, 108), Path(450, 10, 84), 44.f);
}
