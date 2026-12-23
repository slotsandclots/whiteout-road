// The big scenes of the Sleeper story. Included by WRMoments.cpp after the nights, whose FWRNight they use. How they are staged and filmed: docs/big-scenes.md.
// Somebody gets up in the night and walks to the sea (h_walk): the rules decide it (UWRGame::WalkOff) and say what it was in Act.
// Who gets a seat (h_seat): every page from the first question to the last look, in all the openings, beside whatever car it is (UWRGame::BoardNext, OpenLeave, OpenLastLook).

FString AWRDirector::ActWho() const { return Game->GetScreen().ActWho; }
FString AWRDirector::ActHow() const { const FString& A = Game->GetScreen().Act; int32 At = INDEX_NONE; return A.FindChar(TEXT('/'), At) ? A.Mid(At + 1) : FString(); }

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

// ------------------------------------------------------------------ who gets a seat
// Everything is measured from the car, so it works in every opening. You stand with your back to its door, and whoever asks has to ask you.
// Whoever is told no goes back to the others and stays in the picture until the car has gone.

/** Their place among the ones who wait. It stays theirs from the first page to the last. */
FVector FWRNight::Waits(const FString& Id) const
{
	static const float Places[8][2] = { { 60, 500 }, { -80, 545 }, { 175, 585 }, { -205, 490 }, { -5, 650 }, { 250, 500 }, { 110, 690 }, { -150, 660 } };
	const float* P = Places[FMath::Max(0, D.Game->GetAllCompanionIds().IndexOfByKey(Id)) % 8];
	return G(P[0], P[1] + (bTall ? 70. : 0.));
}

FMoPlayer* FWRNight::InSeat(const FString& Id, int32 Place, float T)
{
	const FVector Seat0 = D.CarSeat(Place);
	FMoPlayer* P = Put(Id, T, FVector(Seat0.X, Seat0.Y, 0), 0.f, TEXT("ride"));
	if (!P) { return nullptr; }
	const auto Set = [](FMoPlayer& Q, const FVector& At) { Q.bOnCar = true; Q.Z = (float)At.Z - 56.f; };
	if (T <= 0.f) { Set(*P, Seat0); return P; }
	AWRDirector* Dir = &D;
	MoCue(S, T, [Dir, Id, Seat0, Set]() { if (FMoPlayer* Q = Dir->Moment.IsValid() ? Dir->Moment->Player(Id) : nullptr) { Set(*Q, Seat0); } });
	return P;
}

/** Everybody who is not in the car, each in their place, looking at you. */
void FWRNight::Outside(float T, const FString& But)
{
	TArray<FString> All = D.Game->GetQueueIds(); All.Append(D.Game->GetLeftIds());
	for (const FString& Id : All) { if (Id != But) { const FVector A = Waits(Id); Put(Id, T, A, GYaw(A, G(0, 150))); } }
}

/** You, whoever asks, the lit car on one side and the others in the dark on the other: what the choice is about, in one picture. */
void FWRNight::SeatPicture(float T, bool bKeep)
{
	const double Out0 = bTall ? 70. : 0.;
	const FVector Eye = G(Front + 290., 262. + Out0, 150), Look = G(-60, 306. + Out0, 116);
	if (bKeep) { Keep(T, Eye, Look, 46.f); } else { Still(T, Eye, Look, 46.f); }
}

/** Somebody's face from where you stand. */
void FWRNight::SeatFace(const FString& Id, float T, const FVector& At_, float FOV)
{
	const FVector To = (G(10, 60) - At_).GetSafeNormal2D(), R(-To.Y, To.X, 0);
	const double High = 156.;
	Still(T, At_ + To * 186. + R * SeatSide * 66. + FVector(0, 0, High + 5.), At_ + R * SeatSide * -10. + FVector(0, 0, High), FOV);
}

void FWRNight::SeatPage(const FString& How)
{
	const FString You = TEXT("player"), Asks = D.ActWho();
	const FWRScreen& Page = D.Game->GetScreen();
	const TArray<FString> In = D.Game->GetPartyIds(), Left = D.Game->GetLeftIds();
	// the side the others are on in this opening
	FVector Mean(0, 0, 0);
	for (const FVector& P : D.Stages[Stage].Spots) { Mean += Car.InverseTransformPosition(O + P); }
	SeatSide = Mean.Y < 0. ? -1. : 1.;
	S.Name = TEXT("who gets a seat: ") + How;
	const double Out0 = bTall ? 70. : 0.;
	const FVector Mine = G(-10, 142. + Out0), Ask = G(-14, 268. + Out0), Door = G(-70, 128. + Out0);
	S.During.bSeated = false; S.During.bOut = false;
	for (int32 i = 0; i < In.Num(); ++i) // whoever has just been let in still has to get there
	{
		if (!Page.ActWas.Contains(TEXT("in:") + In[i])) { InSeat(In[i], i + 1, 0.f); }
		else { const FVector A = Waits(In[i]); Put(In[i], 0.f, A, GYaw(A, Mine)); }
	}
	Put(You, 0.f, Mine, GYaw(Mine, Ask));
	Outside(0.f, How == TEXT("ask") ? Asks : FString());
	if (How == TEXT("gone")) { SeatGone(); return; }

	// ---------- what the last answer led to
	float T = 0.f;
	const float Said = D.SayLength(0, How == TEXT("ask") ? Page.ActParas : 99);
	if (Asks.Len() && How == TEXT("ask")) { const FVector A = Waits(Asks); Put(Asks, 0.f, A, GYaw(A, Mine)); }
	for (const FString& Was : Page.ActWas)
	{
		const bool bIn = Was.StartsWith(TEXT("in:"));
		const FString Id = Was.Mid(bIn ? 3 : 4);
		if (bIn)
		{
			// past you, to the door. Then their face behind the glass, beside whoever already sits there
			if (FMoPlayer* P = Put(Id, T, Ask, GYaw(Ask, Mine))) { MoGo(*P, T + 0.35f, { MoFlat(G(-62, 214. + Out0)), MoFlat(Door) }, 95.f); }
			if (FMoPlayer* P = Put(You, T, G(38, 142. + Out0), GYaw(G(38, 142. + Out0), Ask))) { MoFace(*P, T + 0.8f, GYaw(G(38, 142. + Out0), Door)); }
			SeatPicture(T, false);
			T += 2.2f;
			InSeat(Id, FMath::Max(0, In.IndexOfByKey(Id)) + 1, T);
			{
				// across the car, so that nobody in front of them is in the way
				const FVector At_ = D.CarSeat(FMath::Max(0, In.IndexOfByKey(Id)) + 1);
				const double Off = At_.X > Seat.X - 40. ? At_.Y * 0.4 : At_.Y > 20. ? -34. : At_.Y < -20. ? 34. : 0.;
				Still(T, W(Front + 40, Off, Seat.Z + 80), W(At_.X, At_.Y * 0.7, Seat.Z + 58), 40.f);
			}
			T += FMath::Max(2.8f, Page.ActWas.Num() > 1 ? 0.f : Said - 1.2f);
		}
		else
		{
			// they are told, and you have to look at it. Then the way back
			FMoPlayer* P = Put(Id, T, Ask, GYaw(Ask, Mine), TEXT("stand_dead"));
			Put(You, T, Mine, GYaw(Mine, Ask));
			SeatFace(Id, T, Ask, 34.f);
			if (P && Id == TEXT("toby")) { MoFace(*P, T + 0.9f, GYaw(Ask, G(-60, 60))); } // but there is a seat right there
			T += FMath::Max(2.6f, Said + 0.7f);
			if (P) { MoPlace(*P, T, MoFlat(Ask), GYaw(Ask, Mine)); MoFace(*P, T + 0.2f, GYaw(Ask, Waits(Id))); MoGo(*P, T + 0.7f, { MoFlat(Waits(Id)) }, 72.f); }
			SeatPicture(T, false);
			T += 2.6f;
		}
	}

	if (How == TEXT("ask"))
	{
		// the next one comes up to you
		Outside(T, Asks);
		const FVector From = FMath::Lerp(Ask, Waits(Asks), 0.8);
		if (FMoPlayer* P = Put(Asks, T, From, GYaw(From, Ask))) { MoGo(*P, T + 0.05f, { MoFlat(Ask) }, 88.f); MoFace(*P, T + 2.7f, GYaw(Ask, Mine)); }
		Put(You, T, Mine, GYaw(Mine, Ask));
		SeatFace(Asks, T, Ask, 40.f);
		if (Page.ActParas > 0) { S.LateFrom = Page.ActParas; S.LateAt = T + 0.9f; }
		const float All = T + FMath::Max(3.4f, 1.f + D.SayLength(Page.ActParas, Page.Paras.Num() - 1));
		Put(Asks, All, Ask, GYaw(Ask, Mine));
		SeatPicture(All, true);
		S.Length = All + 2.4f;
		return;
	}

	// ---------- nobody else gets in. From here on you look at the ones who are staying
	Outside(T);
	const FVector Eye = G(18, 168. + Out0, 156), Wide = G(8, 540. + Out0, 118);
	const FString First = Left.Contains(Asks) ? Asks : Left.Num() ? Left[0] : FString();
	if (!Left.Num()) { SeatPicture(T, true); S.Length = T + 3.f; return; }
	Put(You, T, G(150, 142. + Out0), GYaw(G(150, 142. + Out0), G(20, 540. + Out0)));
	if (How == TEXT("told"))
	{
		// one face after the other, and none of them says it
		Outside(T);
		for (int32 i = 0; i < FMath::Min(3, Left.Num()); ++i)
		{
			const FString& Id = Left[(i + FMath::Max(0, Left.IndexOfByKey(First))) % Left.Num()];
			if (FMoPlayer* P = Put(Id, T, Waits(Id), GYaw(Waits(Id), Eye))) { MoAct(M, *P, T, TEXT("stand_dead"), true, 0.f, 0.8f + 0.1f * i); }
			SeatFace(Id, T, Waits(Id), 32.f);
			T += FMath::Max(2.4f, Said / FMath::Min(3, Left.Num()));
		}
	}
	else if (How == TEXT("tell"))
	{
		SeatFace(First, T, Waits(First), 34.f);
		T += FMath::Max(2.4f, Said);
	}
	Keep(T, Eye, Wide, 58.f);
	S.Length = T + (How == TEXT("told") ? 2.2f : 3.f);
}

/** The last look. The car goes, and they get smaller; then they start to walk, the same way. */
void FWRNight::SeatGone()
{
	const TArray<FString> Left = D.Game->GetLeftIds();
	InSeat(TEXT("player"), 0, 0.f);
	FVector Way; bool bBack = false;
	TArray<FVector> Road;
	if (Stage == TEXT("cabin") || Stage == TEXT("town_street")) { Road = Lane(Way, bBack); }
	else { Way = (W(100, 0) - W(0, 0)).GetSafeNormal2D(); const FVector A = Car.GetLocation(); Road = { A, A + Way * 400., A + Way * 1200., A + Way * 2400., A + Way * 5000. }; }
	const FVector Begin = Road[2] - Way * 700., Base0 = bBack ? Begin : Car.GetLocation(), Side(-Way.Y, Way.X, 0);
	const bool bWreck = Stage == TEXT("bus_wreck"); // there is room behind them there; elsewhere there are walls and trees
	const bool bThree = !bBack && (Left.Num() || bWreck);
	const float Away = bBack ? 6.4f : 5.6f, Walk = bThree ? 10.6f : Away;
	S.Length = Walk + 6.4f;
	S.After.bCar = true; S.After.CarAt = Car.GetLocation() + Way * 9000. - O; S.After.CarYaw = D.Stages[Stage].CarYaw; S.After.bSeated = true;

	// 0: from behind them. They stand against its lights, and then its lights go
	if (bWreck) { Still(0.f, G(-30, 1010, 152), G(40, 80, 104), 50.f); }
	else { Still(0.f, G(Front + 330., 420, 150), G(-60, 330, 108), 54.f); }
	if (!bBack) { MoDrive(S, D.CarRoot, 1.4f, S.Length - 0.05f, Road); }
	else
	{
		MoDrive(S, D.CarRoot, 1.4f, Away, { Road[0], Road[0] + (Road[1] - Road[0]) * 0.5, Road[1], FMath::Lerp(Road[1], Road[2], 0.35) }, true);
		TWeakObjectPtr<USceneComponent> Goes = D.CarRoot.Get(); const FVector There = Begin + Way * 500.; const FRotator Round(0, (float)Way.Rotation().Yaw, 0);
		MoCue(S, Away, [Goes, There, Round]() { if (Goes.IsValid()) { Goes->SetWorldLocationAndRotation(There, Round); } }); // on the cut
		MoDrive(S, D.CarRoot, Away, S.Length - 0.05f, { There, There + Way * 500., There + Way * 1300., There + Way * 4000. });
	}
	if (!Left.Num())
	{
		// nobody was left. But somebody is out there, in no coat for it, and does not turn round
		const FVector Far = G(500, 3300), On = G(2600, 5200);
		if (!bWreck) {}
		else if (FMoPlayer* P = Guest(TEXT("woman"), true, Far, GYaw(Far, On))) { P->Gait = M.Find(TEXT("called_walk")); P->Stride = (float)M.Moves[TEXT("called_walk")][TEXT("stride")].N(); MoGo(*P, 0.1f, { MoFlat(On) }, 46.f); }
		if (bWreck) { Still(Away, G(60, 210, 150), Far + (On - Far).GetSafeNormal2D() * 460. + FVector(0, 0, 100), 15.f); }
		Keep(Walk, Base0 + Way * 60. + FVector(0, 0, 150), Base0 + Way * 3000. + FVector(0, 0, 70), 46.f);
		return;
	}
	// 1: out of the back of the car, red on the snow
	if (bThree) { FWRSeqCam& Behind = MoCut(S, Away, FVector(Back - 70., 0, 142), FVector(Back - 70., 0, 142), FVector(Back - 1000., SeatSide * 370., 100), FVector(Back - 1000., SeatSide * 370., 100), 50.f, 0.f, true); MoStill(Behind); }
	// 2: it is quiet. Two red lights far ahead. One of them starts, and the others come after, in the tracks of the car
	int32 n = 0;
	for (const FString& Id : Left)
	{
		const FVector A = Waits(Id), Mid = Base0 + Way * (420. - 105. * n) + Side * (n % 2 ? 78. : -64.), End = Mid + Way * 4000.;
		if (FMoPlayer* P = Put(Id, 0.f, A, GYaw(A, G(0, 100)))) { MoFace(*P, 2.4f, GYaw(A, A + Way * 400.)); MoPlace(*P, Walk, MoFlat(Mid), GYaw(Mid, End)); MoGo(*P, Walk + 0.4f + 0.9f * n, { MoFlat(End) }, 78.f + 5.f * (n % 3)); }
		++n;
	}
	Keep(Walk, Base0 - Way * 420. + Side * 20. + FVector(0, 0, 156), Base0 + Way * 3000. + FVector(0, 0, 84), 44.f);
}
