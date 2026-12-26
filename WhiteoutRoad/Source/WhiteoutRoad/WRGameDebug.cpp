// The debug menu's side of the rules: changing the run that is being played, and going straight to any part of it.
// Nothing here is used by a run that is only played, and reference/engine.js has no counterpart.
#include "WRGame.h"
#include "WhiteoutRoad.h"

namespace
{
	/** The sentence an event writes on "the road behind you" when it sets this mark. */
	FString DbMarkText(const FWRJ& J, const FString& Mark)
	{
		if (J.IsObj() && J[TEXT("op")].S() == TEXT("mark") && J[TEXT("id")].S() == Mark) { return J[TEXT("text")].S(); }
		for (const TArray<FWRJ>* List : { &J.Vals, &J.Arr })
		{
			for (const FWRJ& V : *List)
			{
				if (!V.IsObj() && !V.IsArr()) { continue; }
				const FString Found = DbMarkText(V, Mark);
				if (!Found.IsEmpty()) { return Found; }
			}
		}
		return FString();
	}
}

const FWRPerson* UWRGame::DebugPerson(const FString& Id) const { return People.Find(Id); }
bool UWRGame::DebugHasItem(const FString& Id) const { return Items.Contains(Id); }
int32 UWRGame::DebugMaxHunger() const { return D->Config[TEXT("rations")][TEXT("deathAt")].I(); }

void UWRGame::DebugRes(const FString& Id, int32 N) { Res.Add(Id, FMath::Max(0, N)); }
void UWRGame::DebugMorale(int32 N) { Morale = FMath::Clamp(N, D->Config[TEXT("morale")][TEXT("min")].I(), D->Config[TEXT("morale")][TEXT("max")].I()); }
void UWRGame::DebugCarCondition(int32 N) { CarCond = FMath::Clamp(N, 0, GetCarConditionMax()); }
void UWRGame::DebugItem(const FString& Id, bool bHave)
{
	if (!bHave) { Drop(Id); return; }
	const FWRJ& It = Cfg(TEXT("items"), Id);
	Items.Add(Id);
	if (It[TEXT("strange")].Truthy()) { Offered.Add(Id); }
	if (It[TEXT("uses")].Truthy()) { Uses.Add(Id, It[TEXT("uses")].I()); }
}
void UWRGame::DebugPages(int32 N)
{
	KeptIn.Pages.Reset(); PagesFound.Reset();
	for (const FWRJ& Pg : D->Names1911[TEXT("pages")].Arr) { if (KeptIn.Pages.Num() < N) { KeptIn.Pages.Add(Pg[TEXT("id")].S()); } }
}
void UWRGame::DebugWeather(const FString& Id) { if (!Cfg(TEXT("weather"), Id).IsNull()) { Weather = Id; } }

TArray<const FWRJ*> UWRGame::DebugCars() const
{
	TArray<const FWRJ*> Out;
	for (const FWRJ& C : OpenCars()) { Out.Add(&C); }
	for (const FWRJ& C : D->Config[TEXT("cars")].Arr)
	{
		const FString& Id = C[TEXT("id")].S();
		if (!Out.ContainsByPredicate([&Id](const FWRJ* X) { return (*X)[TEXT("id")].S() == Id; })) { Out.Add(&C); }
	}
	return Out;
}

void UWRGame::DebugCar(const FString& Id)
{
	for (const FWRJ* C : DebugCars())
	{
		if ((*C)[TEXT("id")].S() != Id) { continue; }
		Car = C;
		while (Comps().Num() > GetCarSeats()) { DebugLeave(Comps().Last()); }
	}
}

void UWRGame::DebugOver(const FString& Id)
{
	if (!Id.IsEmpty() && !Party.Contains(Id)) { return; }
	OneOver = Id;
	OverWhere = Id.IsEmpty() ? FString() : FString(TEXT("opening"));
}

void UWRGame::DebugLeave(const FString& Id)
{
	const FWRPerson* Pn = People.Find(Id);
	if (!Pn || Id == TEXT("player") || !Party.Contains(Id)) { return; }
	Party.Remove(Id);
	Guards.Remove(Id);
	if (Pn->bAlive) { Behind.AddUnique(Id); }
	Ledger.Add({ Pn->Name, Fmt(CompJ(Id)[TEXT("ledgerLeft")].S(), FWRCtx()) });
}

bool UWRGame::DebugJoin(const FString& Id)
{
	FWRPerson* Pn = People.Find(Id);
	if (!Pn || !Car || Id == TEXT("player") || Party.Contains(Id) || Comps().Num() >= GetCarSeats()) { return false; }
	if (!Pn->bAlive) { Pn->bAlive = true; Pn->Health = 0; Pn->Hunger = FMath::Min(Pn->Hunger, 2); }
	Party.Add(Id);
	Behind.Remove(Id); Left.Remove(Id); SalvLost.Remove(Id);
	RecentDead.Remove(Pn->Name);
	Doubted.Remove(Id); Pn->Flags.Remove(TEXT("putOut"));
	Ledger.RemoveAll([Pn](const FWRLedgerLine& L) { return L.Name == Pn->Name; });
	return true;
}

void UWRGame::DebugSet(const FString& Id, const FString& What, int32 N)
{
	FWRPerson* Pn = People.Find(Id);
	if (!Pn) { return; }
	const FWRJ& Bond = D->Config[TEXT("bond")];
	if (What == TEXT("trust")) { Pn->Bond = FMath::Clamp(N, Bond[TEXT("min")].I(), Bond[TEXT("max")].I()); }
	else if (What == TEXT("hunger")) { Pn->Hunger = FMath::Clamp(N, 0, DebugMaxHunger()); }
	else if (What == TEXT("health")) { Pn->Health = FMath::Clamp(N, 0, 2); }
	else if (What == TEXT("sick")) { Pn->Kind = N ? TEXT("sick") : TEXT("injured"); }
	else if (What == TEXT("tired")) { Pn->bTired = N != 0; }
	else if (What == TEXT("known")) { if (N) { Pn->Flags.Add(TEXT("known"), 1); } else { Pn->Flags.Remove(TEXT("known")); } }
}

/** Whatever state the run is in, opening or over: on the road, with a car and somebody in it. */
void UWRGame::DebugReady()
{
	const bool bOpening = Day <= 0 || !Car;
	Over.Reset(); NextEvent.Reset(); RecentDead.Reset(); ForcedBad.Reset(); bStayed = false; MutinyDay = 0;
	Ahead.Reset(); bPassed = bLooked = bAlarm = false; Side = FWRJ();
	for (const TCHAR* F : { TEXT("oneShort"), TEXT("leftAtGate"), TEXT("askedThem"), TEXT("callThem") }) { Flags.Remove(F); }
	bTalked = false; CallIds.Reset(); Returned.Reset(); CallFriend.Reset();
	Tonight.Reset(); bAbed = false; NextWeather.Reset(); LostId.Reset(); ChartDay = VaneDay = AlbumDay = CbDay = RallyDay = LostDay = 0; // what a power or a find did today or tonight
	Day = FMath::Clamp(DebugWantDay > 0 ? DebugWantDay : Day, 1, D->Config[TEXT("days")].I());
	DebugWantDay = 0;
	if (!Car) { TakeCar(OpenCars()[0]); }
	if (bOpening)
	{
		bBoardingStarted = true;
		Queue.Reset(); Left.Reset();
		for (const FWRJ& C : GetCrew().Arr)
		{
			const FString& Id = C[TEXT("id")].S();
			if (Party.Contains(Id) || SalvLost.Contains(Id)) { continue; }
			if (ClashWith(Id).IsEmpty() && DebugJoin(Id)) { continue; }
			Left.Add(Id);
			Behind.AddUnique(Id);
			Ledger.Add({ C[TEXT("name")].S(), C[TEXT("ledgerLeft")].S() });
		}
		ChooseOver();
	}
	bCounted = false; SignDay = 0;
	// a run that had ended goes on: nobody is past saving
	for (const FString& Id : Everyone())
	{
		FWRPerson& Pn = P(Id);
		if (Pn.Health > 2) { Pn.Health = 1; }
		Pn.Hunger = FMath::Min(Pn.Hunger, DebugMaxHunger() - 1);
	}
}

/** Stands at a stop of that kind, on this day if there is one, else on the next day that has one. Empty: any kind. */
void UWRGame::DebugStand(const FString& Type)
{
	Side = FWRJ();
	const auto Fits = [&Type](const FWRJ& N) { return Type.IsEmpty() ? N[TEXT("type")].S() != TEXT("goal") && N[TEXT("day")].I() > 0 : N[TEXT("type")].S() == Type; };
	if (Fits(NodeJ()) && NodeJ()[TEXT("day")].I() == Day) { return; }
	const FWRJ* Any = nullptr;
	for (const FWRJ& N : MapNodes.Arr)
	{
		if (!Fits(N)) { continue; }
		if (N[TEXT("day")].I() == Day) { Any = &N; break; }
		if (!Any || ((*Any)[TEXT("day")].I() < Day && N[TEXT("day")].I() > Day)) { Any = &N; }
	}
	if (!Any) { if (!Type.IsEmpty()) { DebugStand(FString()); } return; } // no such stop on this map at all: any stop, or there would be nothing to choose
	// no such stop on this day: then it is the day of that stop, or the road would end a day early
	if ((*Any)[TEXT("day")].I() > 0) { Day = (*Any)[TEXT("day")].I(); }
	Node = (*Any)[TEXT("id")].S();
	Visited.AddUnique(Node);
}

/** At yesterday's stop, from where today's road starts. */
void UWRGame::DebugStandBefore()
{
	Side = FWRJ();
	if (NodeJ()[TEXT("day")].I() == Day - 1) { return; }
	for (int32 i = Visited.Num() - 1; i >= 0; --i) { if (NodeJ(Visited[i])[TEXT("day")].I() == Day - 1) { Node = Visited[i]; return; } }
	for (const FWRJ& N : MapNodes.Arr) { if (N[TEXT("day")].I() == Day - 1) { Node = N[TEXT("id")].S(); Visited.AddUnique(Node); return; } }
}

/** A camp for the night, and somebody awake if the menu asks for it. */
void UWRGame::DebugCamp()
{
	const FWRJ& Camps = NodeJ()[TEXT("camps")];
	if (Camp.IsEmpty() || !Camps.Includes(Camp)) { Camp = Camps.Includes(TEXT("car")) || !Camps.Arr.Num() ? FString(TEXT("car")) : Camps[0].S(); }
	Guards.Reset(); Watch = 0; bWatchSet = true;
	for (const FString& Id : Everyone()) { P(Id).bAwake = false; }
	TArray<FString> Order = Resolve(TEXT("highBond"), FWRCtx());
	for (const FString& Id : Comps()) { Order.AddUnique(Id); }
	Order.AddUnique(TEXT("player"));
	for (const FString& Id : Order)
	{
		if (Watch >= DebugWatchers || !Able(Id)) { continue; }
		Guards.Add(Id); P(Id).bAwake = true; ++Watch;
	}
}

/** Makes the conditions of an event true, as far as that can be done. */
void UWRGame::DebugMeet(const FWRJ& E)
{
	const auto JoinSome = [this](TFunctionRef<bool(const FWRJ&)> Fits)
	{
		for (int32 Pass = 0; Pass < 2; ++Pass)
		{
			for (const FWRJ& C : GetCrew().Arr) { if (!Party.Contains(C[TEXT("id")].S()) && Fits(C) && DebugJoin(C[TEXT("id")].S())) { return true; } }
			if (Pass == 0 && Comps().Num() >= GetCarSeats()) { DebugLeave(Comps().Last()); } else { break; }
		}
		return false;
	};
	const FWRJ& If = E[TEXT("if")];
	for (int32 i = 0; i < If.Keys.Num(); ++i)
	{
		const FString& K = If.Keys[i];
		const FWRJ& V = If.Vals[i];
		if (K == TEXT("weather")) { if (!V.Includes(Weather)) { Weather = V[0].S(); } }
		else if (K == TEXT("flag")) { Flags.Add(V.S()); }
		else if (K == TEXT("noFlag")) { Flags.Remove(V.S()); }
		else if (K == TEXT("item")) { Items.Add(V.S()); }
		else if (K == TEXT("dayMin")) { if (Day < V.I()) { Day = V.I(); } }
		else if (K == TEXT("res")) { for (int32 r = 0; r < V.Keys.Num(); ++r) { int32& Have = Res.FindOrAdd(V.Keys[r]); Have = FMath::Max(Have, V.Vals[r].I()); } }
		else if (K == TEXT("moraleMax")) { Morale = FMath::Min(Morale, V.I()); }
		else if (K == TEXT("minCompanions")) { while (Comps().Num() < V.I() && JoinSome([](const FWRJ&) { return true; })) {} }
		else if (K == TEXT("camp")) { Camp = V[0].S(); }
		else if (K == TEXT("guest"))
		{
			// not met yet, whoever was drawn for this run. Somebody of this opening's own crew cannot be a guest
			const FWRJ& G = D->Config[TEXT("guest")][TEXT("people")].FindId(V.S());
			if (G.IsNull() || !GetCrew().FindId(V.S()).IsNull()) { continue; }
			if (Party.Contains(V.S())) { DebugLeave(V.S()); }
			Behind.Remove(V.S());
			if (OneOver == V.S()) { OneOver.Reset(); OverWhere.Reset(); }
			if (LeftOver == V.S()) { LeftOver.Reset(); }
			// nothing may still name somebody who is about to be taken out of the run
			const FString Old = GuestId();
			MetBehind.Reset(); Heard.Reset(); Doubted.Remove(Old); Guards.Remove(Old); Doubted.Remove(V.S()); Guards.Remove(V.S());
			if (GuestId() != V.S()) { DebugLeave(GuestId()); Behind.Remove(GuestId()); People.Remove(GuestId()); }
			SetGuest(G);
			People.Add(V.S(), NewPerson(V.S(), Guest[TEXT("short")].S(), Guest[TEXT("name")].S(), Guest[TEXT("skill")].S(), Guest[TEXT("flaw")].S()));
			const FString Name = P(V.S()).Name;
			Ledger.RemoveAll([&Name](const FWRLedgerLine& L) { return L.Name == Name; });
		}
		else if (K == TEXT("secret") && !Hidden().Num())
		{
			for (const FString& Id : Comps()) { if (CompJ(Id)[TEXT("secret")].Truthy()) { P(Id).Flags.Remove(TEXT("known")); break; } }
			if (!Hidden().Num()) { JoinSome([this](const FWRJ& C) { P(C[TEXT("id")].S()).Flags.Remove(TEXT("known")); return C[TEXT("secret")].Truthy(); }); }
		}
		else if (K == TEXT("leftBehind") && !CanReturn().Num())
		{
			// somebody who can come back has to have been left first
			const TArray<FString> In = Comps();
			for (const FWRJ& C : GetCrew().Arr)
			{
				const FString& Id = C[TEXT("id")].S();
				if (C[TEXT("noReturn")].Truthy() || In.Contains(Id)) { continue; }
				P(Id).bAlive = true; P(Id).Health = 0;
				Behind.AddUnique(Id);
				break;
			}
			for (int32 k = In.Num() - 1; k >= 0 && !CanReturn().Num(); --k) { if (!CompJ(In[k])[TEXT("noReturn")].Truthy()) { DebugLeave(In[k]); } }
		}
	}
	// and what you did that this event is the answer to
	const TArray<FWRJ>& Answers = E[TEXT("answers")].Arr;
	if (Answers.Num() && E[TEXT("deck")].S() != TEXT("special"))
	{
		const auto IsOpen = [&Answers](const FWRMark& M) { return M.Came.IsEmpty() && Answers.ContainsByPredicate([&M](const FWRJ& A) { return A[TEXT("mark")].S() == M.Id; }); };
		if (!Marks.ContainsByPredicate(IsOpen))
		{
			const FString Id = Answers[0][TEXT("mark")].S();
			Marks.RemoveAll([&Id](const FWRMark& M) { return M.Id == Id; });
			Marks.Add({ Id, FMath::Max(1, Day - 1), Fmt(DbMarkText(D->Events, Id), AboutCtx()), FString() });
			Flags.Add(Id);
		}
	}
}

bool UWRGame::DebugEvent(const FString& Id)
{
	const FWRJ* E = Event(Id);
	if (!E) { return false; }
	DebugReady();
	DebugMeet(*E);
	if ((*E)[TEXT("meets")].S() == TEXT("guest") && (*E)[TEXT("if")][TEXT("guest")].S() != GuestId()) { return false; } // one of this opening's own people
	const FString& Deck = (*E)[TEXT("deck")].S();
	const FWRJ& Types = (*E)[TEXT("if")][TEXT("nodeType")];
	const FThen ToStop = [this]() { if (!Over.IsEmpty()) { EndFail(); } else { Approach(); } };
	const FThen ToHarbour = [this]() { if (!Over.IsEmpty()) { EndFail(); } else { EndArrival(); } };

	if (Deck == TEXT("road"))
	{
		Phase = TEXT("road");
		DebugStand(FString());
		RunEvent(E, FWRCtx(), ToStop, TArray<FString>());
	}
	else if (Deck == TEXT("stop") || Deck == TEXT("twist"))
	{
		Phase = TEXT("stop");
		DebugStand(Types[0].S());
		TArray<FString> Ids;
		for (const FString& C : Comps()) { if (Ids.Num() < 2 && Able(C)) { Ids.Add(C); } }
		if (!Ids.Num()) { Ids.Add(TEXT("player")); }
		LastStopEvent = Id;
		FWRCtx Extra;
		Extra.Scav = Ids;
		RunEvent(E, Extra, [this, Ids]() { if (!Over.IsEmpty()) { EndFail(); } else { Scavenge(Ids); } }, TArray<FString>());
	}
	else if (Deck == TEXT("night"))
	{
		Phase = TEXT("night");
		DebugStand(Types.Arr.Num() ? Types[0].S() : FString());
		const FString Wanted = Camp;
		DebugCamp();
		if ((*E)[TEXT("if")][TEXT("camp")].Includes(Wanted)) { Camp = Wanted; }
		if ((*E)[TEXT("if")][TEXT("asleepBeside")].Truthy() && Guards.Num() > 1) { for (int32 i = 1; i < Guards.Num(); ++i) { P(Guards[i]).bAwake = false; } Guards.SetNum(1); Watch = 1; }
		RunEvent(E, FWRCtx(), [this]() { EndNight(); }, TArray<FString>());
	}
	else if (Id == TEXT("x_aside"))
	{
		// a word with one of them at the camp, before the night
		if (!Comps().Num()) { for (const FWRJ& C : GetCrew().Arr) { if (DebugJoin(C[TEXT("id")].S())) { break; } } }
		if (!Comps().Num()) { return false; }
		Phase = TEXT("night");
		DebugStand(FString());
		Camp.Reset();
		AsideDay = Day;
		FWRCtx Extra;
		Extra.Actor = OverAboard() ? OneOver : Comps()[0];
		RunEvent(E, Extra, [this]() { if (!Over.IsEmpty()) { EndFail(); } else { Night(TArray<FString>(), false); } }, TArray<FString>());
	}
	else if (Id == TEXT("x_kid"))
	{
		// what follows on the road when you have stopped for her
		Phase = TEXT("road");
		DebugStand(FString());
		if (!Marks.ContainsByPredicate([](const FWRMark& M) { return M.Id == TEXT("kidTaken"); })) { Marks.Add({ TEXT("kidTaken"), Day, Fmt(DbMarkText(D->Events, TEXT("kidTaken")), AboutCtx()), FString() }); Flags.Add(TEXT("kidTaken")); }
		RunEvent(E, FWRCtx(), ToStop, TArray<FString>());
	}
	else if (Id.StartsWith(TEXT("y_")))
	{
		// the end of an old road (1911), and back to the road you were on
		Phase = TEXT("road");
		DebugStandBefore();
		RunEvent(E, FWRCtx(), [this]() { if (!Over.IsEmpty()) { EndFail(); } else { Road(TArray<FString>()); } }, TArray<FString>());
	}
	else if (Id == TEXT("x_empty_tank"))
	{
		DebugStandBefore();
		Phase = TEXT("road");
		Res.Add(TEXT("fuel"), 0);
		for (const FWRJ& Edge : MapEdges.Arr) { if (Edge[0].S() == Node) { Travel(&NodeJ(Edge[1].S())); break; } }
	}
	else if (Id == TEXT("x_last_resort"))
	{
		// somebody has died in the night, and there is nothing to eat
		if (Comps().Num() < 2) { for (const FWRJ& C : GetCrew().Arr) { if (Comps().Num() < 2) { DebugJoin(C[TEXT("id")].S()); } } }
		if (Comps().Num() < 2) { return false; }
		Phase = TEXT("dawn");
		DebugStand(FString());
		Res.Add(TEXT("food"), 0);
		const FString Who = Comps().Last(), Name = P(Who).Short;
		Kill(Who, FString::Printf(TEXT("Died of an untreated wound at %s, day %d."), *NodeJ()[TEXT("name")].S(), Day), nullptr);
		RecentDead.Reset();
		FWRCtx Extra;
		Extra.DeadName = P(Who).Name; Extra.Dead = Name;
		RunEvent(E, Extra, [this]() { if (!Over.IsEmpty()) { EndFail(); } else { Morning(TArray<FString>()); } }, TArray<FString>());
	}
	else
	{
		// the last bridge, and what can follow it
		Day = D->Config[TEXT("days")].I() + 1;
		Phase = TEXT("road");
		Node = D->Map[TEXT("goal")].S();
		Visited.AddUnique(Node);
		RunEvent(E, FWRCtx(), ToHarbour, TArray<FString>());
	}
	return true;
}

bool UWRGame::DebugGo(const FString& Where)
{
	FString Kind = Where, Id;
	int32 Colon = INDEX_NONE;
	if (Where.FindChar(TEXT(':'), Colon)) { Kind = Where.Left(Colon); Id = Where.Mid(Colon + 1); }
	DebugReady();
	const auto Finish = [this]()
	{
		Day = D->Config[TEXT("days")].I() + 1;
		Node = D->Map[TEXT("goal")].S();
		Visited.AddUnique(Node);
	};
	// endings in which somebody else speaks: there has to be one
	const auto Need = [this]() { if (!Comps().Num()) { for (const FWRJ& C : GetCrew().Arr) { if (DebugJoin(C[TEXT("id")].S())) { break; } } } };
	const auto Arrive = [this, &Finish, &Need](const FString& Bad)
	{
		// with one who is over in the car every arrival is that ending, so the other two need them gone
		Finish();
		if (Bad != TEXT("none")) { Need(); }
		if (Bad == TEXT("one_over") || Bad == TEXT("save_a_seat"))
		{
			if (!OverAboard() && Comps().Num()) { DebugOver(Comps()[0]); }
			// the words are theirs: you took them aside once, kept them, and they trust you
			if (Bad == TEXT("save_a_seat") && OverAboard()) { FWRPerson& Pn = P(OneOver); Pn.Flags.Add(TEXT("aside"), 1); Pn.Bond = FMath::Max(Pn.Bond, 1); }
		}
		else if (OverAboard()) { DebugOver(FString()); }
		if (Bad == TEXT("one_short") && Comps().Num())
		{
			// somebody was named at the gate, and it was not them
			const FString Who = Comps().Last();
			FWRCtx One;
			One.Actor = Who;
			Gone(Who, Fmt(D->Ending[TEXT("arrival")][TEXT("gate")][TEXT("line")].S(), One), nullptr);
			Doubted.Add(Who);
			Flags.Add(TEXT("leftAtGate"));
		}
		if (Bad == TEXT("everybody_answers")) { Flags.Add(TEXT("askedThem")); }
		ForcedBad = Bad; bCounted = true;
		EndArrival();
	};
	if (Kind == TEXT("morning")) { DebugStandBefore(); Morning(TArray<FString>()); }
	else if (Kind == TEXT("rations")) { DebugStandBefore(); Phase = TEXT("morning"); Rations(TArray<FString>()); }
	else if (Kind == TEXT("road")) { DebugStandBefore(); Road(TArray<FString>()); }
	else if (Kind == TEXT("stop")) { DebugStand(Id); Approach(); }
	else if (Kind == TEXT("beforedark")) { DebugStand(FString()); Phase = TEXT("stop"); SideN = 0; BeforeDark(); }
	else if (Kind == TEXT("scavenge"))
	{
		DebugStand(Id);
		Phase = TEXT("stop");
		TArray<FString> Ids;
		for (const FString& C : Comps()) { if (Ids.Num() < 2 && Able(C)) { Ids.Add(C); } }
		if (!Ids.Num()) { Ids.Add(TEXT("player")); }
		Scavenge(Ids);
	}
	else if (Kind == TEXT("night")) { DebugStand(FString()); Camp.Reset(); Night(TArray<FString>()); }
	else if (Kind == TEXT("walkoff"))
	{
		// somebody gets up in the night and walks off, with you awake to see it
		DebugStand(FString()); Camp.Reset();
		Phase = TEXT("night");
		const TArray<FString> Here = Comps();
		const FString Who = !Id.IsEmpty() && Here.Contains(Id) ? Id : Here.Num() ? Here[0] : FString();
		if (Who.IsEmpty()) { return false; }
		Guards = { TEXT("player") }; P(TEXT("player")).bAwake = true;
		WalkOff(Who, TArray<FString>(), [this]() { Night(TArray<FString>()); });
	}
	else if (Kind == TEXT("watch")) // watch, watch:stray, watch:walk, watch:car (somebody walks off there), watch:cabin
	{
		DebugStand(FString());
		Phase = TEXT("night");
		const TArray<FString> Here = Comps();
		if (!Here.Num()) { return false; }
		Camp = Id == TEXT("car") ? TEXT("car_heater") : Id == TEXT("cabin") ? TEXT("cabin") : TEXT("fire");
		Guards = { TEXT("player") }; P(TEXT("player")).bAwake = true; Watch = 1; bWatchSet = true; bCandle = false;
		Tonight.Reset();
		for (const FString& C : Here) { P(C).Hold = FMath::Max(3, P(C).Hold); }
		const FString Who = Here[FMath::RandRange(0, Here.Num() - 1)];
		Book.Remove(Who);
		if (!Id.IsEmpty()) { P(Who).Hold = Id == TEXT("stray") ? 2 : 0; }
		// somebody half asleep gets up only on some nights: until it is one of them
		for (int32 i = 0; i < 60 && (i == 0 || (Id == TEXT("stray") && Screen.Type == EWRScreenType::Watch && Screen.WatchUp.IsEmpty())); ++i)
		{
			NightWatch(TArray<FString>(), [this](const TArray<FString>& Said, const FString& Reached, bool bDozed) { WatchOver(Said, Reached, bDozed); });
		}
	}
	else if (Kind == TEXT("lastleg")) { Day = D->Config[TEXT("days")].I() + 1; DebugStandBefore(); FinalLeg(TArray<FString>()); }
	else if (Kind == TEXT("fork")) { Dest.Reset(); bForked = false; Day = D->Places[TEXT("day")].I(); DebugStandBefore(); Road(TArray<FString>()); }
	else if (Kind == TEXT("place")) // place:forest/forest_spring
	{
		FString To, End;
		if (!Id.Split(TEXT("/"), &To, &End) || Way(To).IsNull()) { return false; }
		TurnInland(Way(To)); bForked = true; Finish();
		ForcedBad = End;
		EndPlace();
	}
	else if (Kind == TEXT("arrived")) { Dest.Reset(); Arrive(TEXT("none")); }
	else if (Kind == TEXT("gate"))
	{
		// whoever has put two people out is refused before the question comes
		Need(); Finish();
		Doubted.Reset();
		for (auto& Pair : People) { Pair.Value.Flags.Remove(TEXT("putOut")); }
		EndArrival();
	}
	else if (Kind == TEXT("bad") && !D->Ending[TEXT("bad")].FindId(Id).IsNull()) { Arrive(Id); }
	else if (Kind == TEXT("stayed")) { Finish(); bStayed = true; EndArrival(); }
	else if (Kind == TEXT("fail") && D->Ending[TEXT("fail")].Has(*Id))
	{
		if (D->Ending[TEXT("fail")][Id][TEXT("stage")].S() == TEXT("coast")) { Need(); Finish(); } else { DebugStand(FString()); }
		// somebody has to have come back for these two
		if (Id == TEXT("it_sleeps") || Id == TEXT("by_name")) { for (const FWRJ& C : GetCrew().Arr) { const FString& Who = C[TEXT("id")].S(); if (!Party.Contains(Who) && P(Who).bAlive) { Returned.Add(Who); Walked.Remove(Who); Behind.Remove(Who); break; } } }
		Over = Id;
		EndFail();
	}
	else { return false; }
	return true;
}
