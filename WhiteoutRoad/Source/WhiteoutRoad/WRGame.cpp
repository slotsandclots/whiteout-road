// The rules of Whiteout Road. This file follows reference/engine.js function by function.
// When changing a rule, change it in both places and re-run the WRCheck commandlet.
#include "WRGame.h"
#include "WhiteoutRoad.h"
#include "WRLines.h"
#include "Misc/Paths.h"

#define WR_DOT TEXT(" \u00B7 ")

// ------------------------------------------------------------------ data

FString UWRGame::DefaultDataDir()
{
	return FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Data"));
}

namespace
{
	/** Lays the fields of Over on top of Base, one level deep. */
	void WRLayOver(FWRJ& Base, const FWRJ& Over)
	{
		Base.Type = FWRJ::EType::Obj;
		for (int32 i = 0; i < Over.Keys.Num(); ++i)
		{
			int32 At = INDEX_NONE;
			for (int32 k = 0; k < Base.Keys.Num(); ++k) { if (Base.Keys[k].Equals(Over.Keys[i], ESearchCase::CaseSensitive)) { At = k; break; } }
			if (At != INDEX_NONE) { Base.Vals[At] = Over.Vals[i]; }
			else { Base.Keys.Add(Over.Keys[i]); Base.Vals.Add(Over.Vals[i]); }
		}
	}

	// An opening without a "crew" uses companions.json as it is. Otherwise each crew entry is laid over the
	// companion of the same id (one level deep), or is a whole new companion.
	FWRJ WRCrewOf(const FWRJ& Companions, const FWRJ& Opening)
	{
		const FWRJ& Crew = Opening[TEXT("crew")];
		if (!Crew.Truthy()) { return Companions; }
		FWRJ Out;
		Out.Type = FWRJ::EType::Arr;
		for (const FWRJ& C : Crew.Arr)
		{
			FWRJ Merged = Companions.FindId(C[TEXT("id")].S());
			WRLayOver(Merged, C);
			Out.Arr.Add(MoveTemp(Merged));
		}
		return Out;
	}
}

TSharedPtr<const FWRData> UWRGame::LoadData(const FString& Dir, FString& OutError)
{
	TSharedPtr<FWRData> Data = MakeShared<FWRData>();
	struct FFile { const TCHAR* Name; FWRJ* Target; };
	const FFile Files[] = {
		{ TEXT("config"), &Data->Config }, { TEXT("companions"), &Data->Companions },
		{ TEXT("map"), &Data->Map }, { TEXT("events"), &Data->Events }, { TEXT("ending"), &Data->Ending }, { TEXT("scavenge"), &Data->Scavenge }, { TEXT("unlocks"), &Data->Unlocks }, { TEXT("names1911"), &Data->Names1911 }, { TEXT("places"), &Data->Places } };
	for (const FFile& F : Files)
	{
		const FString Path = FPaths::Combine(Dir, FString(F.Name) + TEXT(".json"));
		if (!FWRJ::Load(Path, *F.Target))
		{
			OutError = FString::Printf(TEXT("Could not read or parse %s"), *Path);
			return nullptr;
		}
	}
	{
		const FString Path = FPaths::Combine(Dir, TEXT("parts.json"));
		if (FPaths::FileExists(Path) && !FWRJ::Load(Path, Data->Parts)) { OutError = FString::Printf(TEXT("Could not read or parse %s"), *Path); return nullptr; }
	}
	for (const TCHAR* Name : { TEXT("events_more.json"), TEXT("events_call.json"), TEXT("events_stops.json"), TEXT("events_1911.json"), TEXT("events_ends.json"), TEXT("events_last.json") })
	{
		// more events, in files of their own. They may be missing
		const FString Path = FPaths::Combine(Dir, Name);
		FWRJ More;
		if (FPaths::FileExists(Path))
		{
			if (!FWRJ::Load(Path, More)) { OutError = FString::Printf(TEXT("Could not read or parse %s"), *Path); return nullptr; }
			Data->Events.Arr.Append(More.Arr);
		}
	}
	// the openings: only the wreck has to be there
	for (const TCHAR* Id : { TEXT("wreck"), TEXT("avalanche"), TEXT("checkpoint"), TEXT("hospital"), TEXT("iceroad"), TEXT("funeral") })
	{
		const FString Path = FPaths::Combine(Dir, FString(TEXT("opening_")) + Id + TEXT(".json"));
		if (Data->OpeningIds.Num() && !FPaths::FileExists(Path)) { continue; }
		FWRJ O;
		if (!FWRJ::Load(Path, O))
		{
			OutError = FString::Printf(TEXT("Could not read or parse %s"), *Path);
			return nullptr;
		}
		Data->Crews.Add(Id, WRCrewOf(Data->Companions, O));
		Data->Openings.Add(Id, MoveTemp(O));
		Data->OpeningIds.Add(Id);
	}
	return Data;
}

TArray<const FWRJ*> FWRData::AllPeople() const
{
	TArray<const FWRJ*> Out;
	TSet<FString> Taken;
	auto TakeAll = [&](const FWRJ& List)
	{
		for (const FWRJ& C : List.Arr)
		{
			if (!Taken.Contains(C[TEXT("id")].S())) { Taken.Add(C[TEXT("id")].S()); Out.Add(&C); }
		}
	};
	TakeAll(Companions);
	for (const FString& Id : OpeningIds) { TakeAll(Crews.FindChecked(Id)); }
	return Out;
}

// ------------------------------------------------------------------ random numbers (mulberry32)

double UWRGame::Mulberry(uint32& State)
{
	State += 0x6D2B79F5u;
	const uint32 A = State;
	uint32 T = (A ^ (A >> 15)) * (1u | A);
	T = (T + ((T ^ (T >> 7)) * (61u | T))) ^ T;
	return (double)(T ^ (T >> 14)) / 4294967296.0;
}

double UWRGame::Rand()
{
	return Mulberry(RngState);
}

int32 UWRGame::Weighted(const TArray<double>& Weights)
{
	double Sum = 0.0;
	for (double W : Weights) { Sum += W; }
	double T = Sum * Rand();
	for (int32 i = 0; i < Weights.Num(); ++i)
	{
		T -= Weights[i];
		if (T < 0) { return i; }
	}
	return Weights.Num() - 1;
}

TArray<FString> UWRGame::Shuffle(const TArray<FString>& In)
{
	TArray<FString> A = In;
	for (int32 i = A.Num() - 1; i > 0; --i)
	{
		const int32 j = FMath::FloorToInt32(Rand() * (i + 1));
		A.Swap(i, j);
	}
	return A;
}

// ------------------------------------------------------------------ small helpers

FWRPerson UWRGame::NewPerson(const FString& Id, const FString& Short, const FString& Name, const FString& Skill, const FString& Flaw) const
{
	const FWRJ& St = D->Config[TEXT("start")];
	FWRPerson Pn;
	Pn.Id = Id; Pn.Short = Short; Pn.Name = Name; Pn.Skill = Skill; Pn.Flaw = Flaw;
	Pn.Bond = St[TEXT("bond")].I(); Pn.Hunger = St[TEXT("hunger")].I();
	Pn.Hold = FMath::Min(HoldJ()[TEXT("max")].I(), HoldJ()[TEXT("start")].I() + HoldJ()[TEXT("startFor")][Id].I());
	return Pn;
}

TArray<FString> UWRGame::Aboard() const
{
	TArray<FString> Out;
	for (const FString& Id : Party) { if (P(Id).bAlive) { Out.Add(Id); } }
	return Out;
}

TArray<FString> UWRGame::Comps() const
{
	TArray<FString> Out = Aboard();
	if (bAbed) { Out.Remove(Tonight.FindRef(TEXT("dose"))); Out.Remove(Tonight.FindRef(TEXT("cuffs"))); } // what happens in the night happens without them
	return Out;
}

TArray<FString> UWRGame::Everyone() const
{
	TArray<FString> Out;
	Out.Add(TEXT("player"));
	Out.Append(Comps());
	return Out;
}

bool UWRGame::Able(const FString& Id) const
{
	const FWRPerson& Pn = P(Id);
	return Pn.bAlive && Pn.Health < 2 && Pn.Hunger < D->Config[TEXT("rations")][TEXT("weakAt")].I();
}

const FWRJ& UWRGame::NodeJ(const FString& Id) const
{
	return Id.IsEmpty() && !Side.IsNull() ? Side : MapNodes.FindId(Id.IsEmpty() ? Node : Id);
}

const FWRJ& UWRGame::Cfg(const TCHAR* List, const FString& Id) const
{
	return D->Config[List].FindId(Id);
}

FString UWRGame::HasSkill(const FString& Skill, const TArray<FString>* Ids) const
{
	const TArray<FString> List = Ids ? *Ids : Comps();
	for (const FString& Id : List)
	{
		if (Id != TEXT("player") && P(Id).Skill == Skill && Able(Id)) { return Id; }
	}
	return FString();
}

FString UWRGame::HasFlaw(const FString& Flaw, const TArray<FString>* Ids) const
{
	const TArray<FString> List = Ids ? *Ids : Comps();
	for (const FString& Id : List)
	{
		if (Id != TEXT("player") && P(Id).Flaw == Flaw) { return Id; }
	}
	return FString();
}

int32 UWRGame::CargoCap() const
{
	return (Car ? (*Car)[TEXT("cargo")].I() : 0) - (Items.Contains(TEXT("case")) ? 6 : 0);
}

int32 UWRGame::CargoUsed() const
{
	int32 Sum = 0;
	for (const TPair<FString, int32>& R : Res) { Sum += R.Value; }
	return Sum;
}

FString UWRGame::Names(const TArray<FString>& Ids) const
{
	TArray<FString> N;
	for (const FString& Id : Ids) { N.Add(P(Id).Short); }
	if (N.Num() <= 1) { return N.Num() ? N[0] : FString(); }
	FString Out;
	for (int32 i = 0; i < N.Num() - 1; ++i) { if (i) { Out += TEXT(", "); } Out += N[i]; }
	return Out + TEXT(" and ") + N.Last();
}

void UWRGame::Show(const FWRScreen& InScreen, FHandler InHandler)
{
	Screen = InScreen;
	Handler = MoveTemp(InHandler);
}

void UWRGame::Act(const FWRInput& Input)
{
	if (!Handler) { return; }
	FHandler H = MoveTemp(Handler);
	Handler = nullptr;
	H(Input);
}

FWRScreen UWRGame::Scene(const FString& Title, const FString& Stage, const TArray<FString>& Paras, const FString& Cine)
{
	FWRScreen S;
	S.Type = EWRScreenType::Scene; S.Title = Title; S.Stage = Stage; S.Paras = Paras; S.Cine = Cine;
	return S;
}

FWRChoice UWRGame::Choice(const FString& Id, const FString& Label, const FString& Hint, bool bLocked)
{
	FWRChoice C;
	C.Id = Id; C.Label = Label; C.Hint = Hint; C.bLocked = bLocked;
	return C;
}

void UWRGame::Cont(FWRScreen InScreen, FThen Then, const FString& Label)
{
	InScreen.Type = EWRScreenType::Scene;
	InScreen.Choices.Reset();
	InScreen.Choices.Add(Choice(TEXT("continue"), Label.IsEmpty() ? FString(TEXT("Continue")) : Label));
	Show(InScreen, [Then](const FWRInput&) { Then(); });
}

void UWRGame::ActChoice(const FString& Id)
{
	if (Screen.Type != EWRScreenType::Scene) { return; }
	const FWRChoice* C = Screen.Choices.FindByPredicate([&](const FWRChoice& X) { return X.Id == Id; });
	if (!C || C->bLocked) { return; }
	FWRInput In; In.Id = Id;
	Act(In);
}

void UWRGame::ActPick(const TArray<FString>& Ids)
{
	if (Screen.Type != EWRScreenType::Pick) { return; }
	FWRInput In;
	for (const FString& Id : Ids)
	{
		const bool bKnown = Screen.Options.ContainsByPredicate([&](const FWRPickOption& O) { return O.Id == Id; });
		if (bKnown && !In.Ids.Contains(Id) && In.Ids.Num() < Screen.Max) { In.Ids.Add(Id); }
	}
	Act(In);
}

void UWRGame::ActScavenge(const TArray<int32>& Picked, bool bLate)
{
	if (Screen.Type != EWRScreenType::Scavenge) { return; }
	FWRInput In; In.Picked = Picked; In.bLate = bLate;
	Act(In);
}

void UWRGame::ActWatch(int32 Fire, const FString& Found, const FString& Sat, bool bFroze)
{
	if (Screen.Type != EWRScreenType::Watch) { return; }
	FWRInput In; In.Fire = FMath::Clamp(Fire, 0, 100); In.Found = Found; In.Sat = Sat; In.bFroze = bFroze;
	Act(In);
}

void UWRGame::SkipWatch()
{
	if (Screen.Type != EWRScreenType::Watch) { return; }
	FWRInput In; In.bSkip = true;
	Act(In);
}

void UWRGame::ActRation(const TMap<FString, FString>& Levels)
{
	if (Screen.Type != EWRScreenType::Ration) { return; }
	FWRInput In; In.Levels = Levels;
	Act(In);
}

// ------------------------------------------------------------------ conditions

bool UWRGame::TestRes(const FWRJ& ResCond) const
{
	for (int32 i = 0; i < ResCond.Keys.Num(); ++i)
	{
		if (!(Res.FindRef(ResCond.Keys[i]) >= ResCond.Vals[i].I())) { return false; }
	}
	return true;
}

bool UWRGame::Test(const FWRJ& Cond, const FWRCtx& Ctx, bool bSolo) const
{
	if (!Cond.IsObj()) { return true; }
	const TArray<FString>& Scav = Ctx.Scav;
	auto AnyBond = [this](auto Fits) { for (const FString& Id : Comps()) { if (Fits(P(Id).Bond)) { return true; } } return false; };
	for (int32 i = 0; i < Cond.Keys.Num(); ++i)
	{
		const FString& K = Cond.Keys[i];
		const FWRJ& V = Cond.Vals[i];
		bool bOk = true;
		if (K == TEXT("skill")) { bOk = !HasSkill(V.S()).IsEmpty(); }
		else if (K == TEXT("flaw")) { bOk = !HasFlaw(V.S()).IsEmpty(); }
		else if (K == TEXT("noFlaw")) { bOk = HasFlaw(V.S()).IsEmpty(); }
		else if (K == TEXT("scavSkill")) { bOk = !HasSkill(V.S(), &Scav).IsEmpty(); }
		else if (K == TEXT("scavFlaw")) { bOk = !HasFlaw(V.S(), &Scav).IsEmpty(); }
		else if (K == TEXT("noScavFlaw")) { bOk = HasFlaw(V.S(), &Scav).IsEmpty(); }
		else if (K == TEXT("actorFlaw")) { bOk = !Ctx.Actor.IsEmpty() && P(Ctx.Actor).Flaw == V.S(); }
		else if (K == TEXT("noActorFlaw")) { bOk = Ctx.Actor.IsEmpty() || P(Ctx.Actor).Flaw != V.S(); }
		else if (K == TEXT("noActorSkill")) { bOk = Ctx.Actor.IsEmpty() || P(Ctx.Actor).Skill != V.S(); }
		else if (K == TEXT("dest")) { bOk = V.Includes(Dest.IsEmpty() ? FString(TEXT("port")) : Dest); } // where the car is going
		else if (K == TEXT("flagMin") || K == TEXT("flagMax"))
		{
			int32 Set = 0;
			for (const FWRJ& Fl : V[TEXT("of")].Arr) { Set += Flags.Contains(Fl.S()) ? 1 : 0; }
			bOk = K == TEXT("flagMin") ? Set >= V[TEXT("n")].I() : Set <= V[TEXT("n")].I();
		}
		else if (K == TEXT("item")) { bOk = Items.Contains(V.S()); }
		else if (K == TEXT("noItem")) { bOk = !Items.Contains(V.S()); }
		else if (K == TEXT("res")) { bOk = TestRes(V); }
		else if (K == TEXT("resMax")) { for (int32 r = 0; r < V.Keys.Num(); ++r) { bOk = bOk && Res.FindRef(V.Keys[r]) <= V.Vals[r].I(); } }
		else if (K == TEXT("minScav")) { bOk = Scav.Num() >= V.I(); }
		else if (K == TEXT("minCompanions")) { bOk = (bSolo ? 0 : Comps().Num()) >= V.I(); }
		else if (K == TEXT("maxCompanions")) { bOk = (bSolo ? 0 : Comps().Num()) <= V.I(); }
		else if (K == TEXT("minWatch")) { bOk = Watch >= V.I(); }
		else if (K == TEXT("maxWatch")) { bOk = Watch <= V.I(); }
		else if (K == TEXT("camp")) { bOk = !Camp.IsEmpty() && V.Includes(Camp); }
		else if (K == TEXT("weather")) { bOk = V.Includes(Weather); }
		else if (K == TEXT("moraleMax")) { bOk = Morale <= V.I(); }
		else if (K == TEXT("flag")) { bOk = Flags.Contains(V.S()); }
		else if (K == TEXT("noFlag")) { bOk = !Flags.Contains(V.S()); }
		else if (K == TEXT("notStop")) { bOk = !V.Includes(LastStopEvent); }
		else if (K == TEXT("nodeType")) { bOk = V.Includes(NodeJ()[TEXT("type")].S()); }
		else if (K == TEXT("ledgerMax")) { bOk = Ledger.Num() <= V.I(); }
		else if (K == TEXT("bondMin")) { bOk = Ctx.Person && Ctx.Person->Bond >= V.I(); }
		else if (K == TEXT("bondMax")) { bOk = Ctx.Person && Ctx.Person->Bond <= V.I(); }
		// trust: how the people in the car feel about you decides what they do when it counts
		else if (K == TEXT("actorBondMin")) { bOk = !Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && P(Ctx.Actor).Bond >= V.I(); }
		else if (K == TEXT("actorBondMax")) { bOk = !Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && P(Ctx.Actor).Bond <= V.I(); }
		else if (K == TEXT("actorChild")) { bOk = (!Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && CompJ(Ctx.Actor)[TEXT("age")].I() < 18) == V.B(); }
		else if (K == TEXT("actorAwake")) { bOk = (!Ctx.Actor.IsEmpty() && P(Ctx.Actor).bAwake) == V.B(); }
		else if (K == TEXT("asleepBeside"))
		{
			// V is who is up: is there anyone else, and asleep?
			const TArray<FString> Up = const_cast<UWRGame*>(this)->Resolve(V.S(), FWRCtx()); // "highBond" and the like: draws no random number
			bOk = false;
			for (const FString& Id : Comps()) { bOk = bOk || (!Up.Contains(Id) && !P(Id).bAwake); }
		}
		else if (K == TEXT("anyBondMin")) { bOk = AnyBond([&V](int32 B) { return B >= V.I(); }); }
		else if (K == TEXT("anyBondMax")) { bOk = AnyBond([&V](int32 B) { return B <= V.I(); }); }
		else if (K == TEXT("noBondMin")) { bOk = !AnyBond([&V](int32 B) { return B >= V.I(); }); }
		else if (K == TEXT("dayMax")) { bOk = Day <= V.I(); }
		else if (K == TEXT("otherFlag")) { bOk = !Ctx.Other.IsEmpty() && P(Ctx.Other).Flags.FindRef(V.S()) != 0; }
		else if (K == TEXT("anyHurt"))
		{
			bOk = Everyone().ContainsByPredicate([this](const FString& Id) { return P(Id).Health > 0; }) == V.B();
		}
		else if (K == TEXT("markBefore")) // one of these was done on an earlier day
		{
			bOk = Marks.ContainsByPredicate([this, &V](const FWRMark& M) { return V.Includes(M.Id) && M.Day < Day; });
		}
		else if (K == TEXT("dayMin")) { bOk = Day >= V.I(); }
		else if (K == TEXT("carMin")) { bOk = CarCond >= V.I(); }
		else if (K == TEXT("carMax")) { bOk = CarCond <= V.I(); }
		else if (K == TEXT("freeSeat")) { bOk = (Aboard().Num() < GetCarSeats()) == V.B(); }
		else if (K == TEXT("left")) { bOk = Ctx.Left == V.S(); } // it is this one who has come
		else if (K == TEXT("notLeft")) { bOk = Ctx.Left != V.S(); }
		else if (K == TEXT("leftOdd")) { bOk = Ctx.bOdd == V.B(); }
		// one over: somebody in the car who is not who they were. Never shown before the last page
		else if (K == TEXT("actorHurt")) { bOk = (!Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && P(Ctx.Actor).Health > 0) == V.B(); }
		else if (K == TEXT("actorOver")) { bOk = (!Ctx.Actor.IsEmpty() && Ctx.Actor == OneOver) == V.B(); }
		else if (K == TEXT("overAboard")) { bOk = OverAboard() == V.B(); }
		else if (K == TEXT("guest")) { bOk = GuestId() == V.S() && !P(V.S()).Flags.FindRef(TEXT("met")); } // the one who can be met this time, and has not been
		else if (K == TEXT("leftBehind")) { bOk = (CanReturn().Num() > 0) == V.B(); }
		// endings: how many you put out or named, taken back or not; how many you helped can still come; one over you doubted, kept, and who trusts you
		else if (K == TEXT("putOutMin")) { bOk = Outs() >= V.I(); }
		else if (K == TEXT("putOutMax")) { bOk = Outs() <= V.I(); }
		else if (K == TEXT("helpedMin")) { bOk = Helped().Num() >= V.I(); }
		else if (K == TEXT("overKept")) { bOk = OverAboard() && Kept().Contains(OneOver) == V.B(); }
		else if (K == TEXT("aloneOrMorale")) { bOk = !Comps().Num() || Morale <= V.I(); }
		else if (K == TEXT("leftClash")) { bOk = ClashWith(Ctx.Left).IsEmpty() != V.B(); }
		else if (K == TEXT("leftRefuses")) { bOk = !Ctx.Left.IsEmpty() && CompJ(Ctx.Left)[TEXT("refuses")].Includes(ClashWith(Ctx.Left)) == V.B(); } // which of the two says no
		// hold: how firmly somebody is still themselves
		else if (K == TEXT("actorHoldMin")) { bOk = !Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && P(Ctx.Actor).Hold >= V.I(); }
		else if (K == TEXT("actorHoldMax")) { bOk = !Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && P(Ctx.Actor).Hold <= V.I(); }
		else if (K == TEXT("actorMatters")) { bOk = (!Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && CompJ(Ctx.Actor)[TEXT("matters")].Truthy()) == V.B(); } // there is something that would bring them back
		else if (K == TEXT("actorKnows")) { bOk = (!Ctx.Actor.IsEmpty() && P(Ctx.Actor).Flags.FindRef(TEXT("knows")) != 0) == V.B(); } // they have told you what matters to them
		else if (K == TEXT("actorSaysCold")) { bOk = !Ctx.Actor.IsEmpty() && SaysCold(Ctx.Actor) == V.B(); }
		else if (K == TEXT("actorWears")) { bOk = (!Ctx.Actor.IsEmpty() && Wear == Ctx.Actor) == V.B(); }
		else if (K == TEXT("actorInBook")) { bOk = (!Ctx.Actor.IsEmpty() && Book.Contains(Ctx.Actor)) == V.B(); }
		else if (K == TEXT("coatFree")) { bOk = (Items.Contains(TEXT("coat")) && Wear.IsEmpty()) == V.B(); }
		else if (K == TEXT("uses")) { for (int32 u = 0; u < V.Keys.Num(); ++u) { bOk = bOk && Items.Contains(V.Keys[u]) && Uses.FindRef(V.Keys[u]) >= V.Vals[u].I(); } }
		else if (K == TEXT("anyHoldMax")) { bOk = false; for (const FString& Id : Comps()) { bOk = bOk || P(Id).Hold <= V.I(); } }
		else if (K == TEXT("iceMin")) { bOk = OnIce().Num() >= V.I(); } // people of yours who are out on the ice at the end
		else if (K == TEXT("iceMax")) { bOk = OnIce().Num() <= V.I(); }
		else if (K == TEXT("walkedMin")) { bOk = Walked.Num() >= V.I(); }
		else if (K == TEXT("allPages")) { bOk = (PagesKnown().Num() == D->Names1911[TEXT("pages")].Len()) == V.B(); } // every name of 1911, from this run and the ones before it
		else if (K == TEXT("secret")) { bOk = (Hidden().Num() > 0) == V.B(); }
		else if (K == TEXT("pflagMin"))
		{
			bOk = Ctx.Person != nullptr;
			for (int32 j = 0; bOk && j < V.Keys.Num(); ++j)
			{
				bOk = Ctx.Person->Flags.FindRef(V.Keys[j]) >= V.Vals[j].I();
			}
		}
		else
		{
			UE_LOG(LogWhiteout, Error, TEXT("Unknown condition '%s'"), *K);
			bOk = false;
		}
		if (!bOk) { return false; }
	}
	return true;
}

// people in the car whose secret you have not found yet
TArray<FString> UWRGame::Hidden() const
{
	TArray<FString> Out;
	for (const FString& Id : Comps()) { if (CompJ(Id)[TEXT("secret")].Truthy() && !P(Id).Flags.FindRef(TEXT("known"))) { Out.Add(Id); } }
	return Out;
}

// somebody in the car who will not ride with this person, or whom this person will not ride with
FString UWRGame::ClashWith(const FString& Id) const
{
	if (Id.IsEmpty()) { return FString(); }
	for (const FString& X : Comps()) { if (CompJ(Id)[TEXT("refuses")].Includes(X) || CompJ(X)[TEXT("refuses")].Includes(Id)) { return X; } }
	return FString();
}

// people you left behind alive who could still find you
TArray<FString> UWRGame::CanReturn() const
{
	TArray<FString> Out;
	// not the night you put them out
	for (const FString& Id : Behind) { if (!CompJ(Id)[TEXT("noReturn")].Truthy() && P(Id).Flags.FindRef(TEXT("putOut")) != Day) { Out.Add(Id); } }
	return Out;
}

// ------------------------------------------------------------------ selectors

TArray<FString> UWRGame::Resolve(const FString& Sel, const FWRCtx& Ctx)
{
	TArray<FString> Parts;
	Sel.ParseIntoArray(Parts, TEXT("|"), false);
	for (const FString& Part : Parts)
	{
		TArray<FString> R = Resolve1(Part, Ctx);
		if (R.Num()) { return R; }
	}
	return TArray<FString>();
}

TArray<FString> UWRGame::Resolve1(const FString& Sel, const FWRCtx& Ctx)
{
	const TArray<FString> C = Comps();
	auto One = [](const FString& X) { TArray<FString> R; if (!X.IsEmpty()) { R.Add(X); } return R; };
	FString Kind = Sel, Arg;
	Sel.Split(TEXT(":"), &Kind, &Arg);

	if (Kind == TEXT("actor")) { return One(Ctx.Actor); }
	if (Kind == TEXT("other")) { return One(Ctx.Other); }
	if (Kind == TEXT("random")) { return One(Ctx.Random); }
	if (Kind == TEXT("player")) { return One(TEXT("player")); }
	if (Kind == TEXT("all")) { return C; }
	if (Kind == TEXT("others")) { TArray<FString> R = C; R.Remove(Ctx.Actor); return R; }
	if (Kind == TEXT("everyone")) { return Everyone(); }
	if (Kind == TEXT("secret")) { const TArray<FString> H = Hidden(); return H.Num() ? One(Pick(H)) : H; }
	if (Kind == TEXT("left")) { return One(Ctx.Left); }
	if (Kind == TEXT("clash")) { return One(ClashWith(Ctx.Left)); }
	if (Kind == TEXT("guard"))
	{
		for (const FString& Id : Guards) { if (Id != TEXT("player") && P(Id).bAlive && P(Id).bAwake) { return One(Id); } }
		return TArray<FString>();
	}
	if (Kind == TEXT("watcher"))
	{
		for (const FString& Id : Guards) { if (P(Id).bAlive && P(Id).bAwake) { return One(Id); } }
		return TArray<FString>();
	}
	if (Kind == TEXT("hurt"))
	{
		FString Best;
		for (const FString& Id : C) { if (P(Id).Health > 0 && (Best.IsEmpty() || P(Id).Health > P(Best).Health)) { Best = Id; } }
		return One(Best);
	}
	if (Kind == TEXT("lowHold"))
	{
		FString Best;
		for (const FString& Id : C) { if (Best.IsEmpty() || P(Id).Hold < P(Best).Hold) { Best = Id; } }
		return One(Best);
	}
	if (Kind == TEXT("lowBond"))
	{
		// first of a stable ascending sort = first companion with the lowest bond
		FString Best;
		for (const FString& Id : C) { if (Best.IsEmpty() || P(Id).Bond < P(Best).Bond) { Best = Id; } }
		return One(Best);
	}
	if (Kind == TEXT("highBond"))
	{
		FString Best;
		for (const FString& Id : C) { if (Best.IsEmpty() || P(Id).Bond > P(Best).Bond) { Best = Id; } }
		return One(Best);
	}
	if (Kind == TEXT("flaw")) { return One(HasFlaw(Arg)); }
	if (Kind == TEXT("skill")) { return One(HasSkill(Arg)); }
	if (Kind == TEXT("scavFlaw")) { return One(HasFlaw(Arg, &Ctx.Scav)); }
	if (Kind == TEXT("id")) { return One(C.Contains(Arg) ? Arg : FString()); }
	UE_LOG(LogWhiteout, Error, TEXT("Unknown selector '%s'"), *Sel);
	return TArray<FString>();
}

// ------------------------------------------------------------------ text

namespace
{
	bool WRIsWordChar(TCHAR C)
	{
		return (C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z') || (C >= '0' && C <= '9') || C == '_';
	}
	bool WRIsLetter(TCHAR C)
	{
		return (C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z');
	}
	bool WRIsSpace(TCHAR C)
	{
		return C == ' ' || (C >= 0x09 && C <= 0x0D) || C == 0x00A0 || C == 0x1680 || (C >= 0x2000 && C <= 0x200A)
			|| C == 0x2028 || C == 0x2029 || C == 0x202F || C == 0x205F || C == 0x3000 || C == 0xFEFF;
	}

	// JS: t.replace(/(^|[.!?]["']?\s+|^["'])(you)\b/g, (m, a) => a + 'You')
	FString WRCapitaliseYou(const FString& T)
	{
		const int32 N = T.Len();
		auto YouAt = [&](int32 Pos)
		{
			return Pos + 3 <= N && T[Pos] == 'y' && T[Pos + 1] == 'o' && T[Pos + 2] == 'u' && (Pos + 3 == N || !WRIsWordChar(T[Pos + 3]));
		};
		auto AfterSpaces = [&](int32 From) -> int32
		{
			int32 K = From;
			while (K < N && WRIsSpace(T[K])) { ++K; }
			return (K > From && YouAt(K)) ? K : -1;
		};
		FString Out;
		Out.Reserve(N);
		int32 i = 0;
		while (i < N)
		{
			int32 YouPos = -1;
			const TCHAR C = T[i];
			if (i == 0 && YouAt(0))
			{
				YouPos = 0;
			}
			else if (C == '.' || C == '!' || C == '?')
			{
				const int32 J = i + 1;
				if (J < N && (T[J] == '"' || T[J] == '\'')) { YouPos = AfterSpaces(J + 1); }
				if (YouPos < 0) { YouPos = AfterSpaces(J); }
			}
			if (YouPos < 0 && i == 0 && (C == '"' || C == '\'') && YouAt(1))
			{
				YouPos = 1;
			}
			if (YouPos >= 0)
			{
				Out.AppendChars(*T + i, YouPos - i);
				Out += TEXT("You");
				i = YouPos + 3;
			}
			else
			{
				Out.AppendChar(C);
				++i;
			}
		}
		return Out;
	}
}

FString UWRGame::Fmt(const FString& Text, const FWRCtx& Ctx) const
{
	const bool bYou = Ctx.Actor == TEXT("player");
	auto Nm = [this](const FString& Id) { return Id.IsEmpty() ? FString(TEXT("someone")) : P(Id).Short; };

	TMap<FString, FString> Map;
	Map.Add(TEXT("actor"), Nm(Ctx.Actor));
	Map.Add(TEXT("other"), Nm(Ctx.Other));
	Map.Add(TEXT("random"), Nm(Ctx.Random));
	Map.Add(TEXT("medic"), Nm(HasSkill(TEXT("medic"))));
	Map.Add(TEXT("dead"), Ctx.Dead.IsEmpty() ? FString(TEXT("someone")) : Ctx.Dead);
	Map.Add(TEXT("place"), PlaceName());
	Map.Add(TEXT("day"), FString::FromInt(Day));
	Map.Add(TEXT("names"), Ctx.Names);
	Map.Add(TEXT("line"), Ctx.Line);
	Map.Add(TEXT("left"), Nm(Ctx.Left));
	Map.Add(TEXT("leftName"), Ctx.Left.IsEmpty() ? FString() : P(Ctx.Left).Name);
	Map.Add(TEXT("clash"), Nm(ClashWith(Ctx.Left)));
	Map.Add(TEXT("met"), Ctx.Met);
	for (const TCHAR* K : { TEXT("find"), TEXT("truth"), TEXT("expose") }) { Map.Add(K, Ctx.Secret ? (*Ctx.Secret)[K].S() : FString()); }
	for (const TCHAR* K : { TEXT("stays"), TEXT("ride"), TEXT("cross"), TEXT("lost") })
	{
		Map.Add(K, Ctx.Friend ? (*Ctx.Friend)[K].S().Replace(TEXT("{left}"), *Nm(Ctx.Left), ESearchCase::CaseSensitive) : FString());
	}
	Map.Add(TEXT("lostName"), Ctx.Friend && (*Ctx.Friend)[TEXT("lostName")].Truthy() ? (*Ctx.Friend)[TEXT("lostName")].S() : Ctx.Met);
	Map.Add(TEXT("inside"), Ctx.Inside);
	Map.Add(TEXT("outside"), Ctx.Outside);
	Map.Add(TEXT("carDesc"), Car ? (*Car)[TEXT("desc")].S() : FString());
	Map.Add(TEXT("s"), bYou ? TEXT("") : TEXT("s"));
	Map.Add(TEXT("es"), bYou ? TEXT("") : TEXT("es"));
	Map.Add(TEXT("ies"), bYou ? TEXT("y") : TEXT("ies"));
	Map.Add(TEXT("is"), bYou ? TEXT("are") : TEXT("is"));
	Map.Add(TEXT("has"), bYou ? TEXT("have") : TEXT("has"));
	Map.Add(TEXT("they"), bYou ? TEXT("you") : TEXT("they"));
	Map.Add(TEXT("their"), bYou ? TEXT("your") : TEXT("their"));
	Map.Add(TEXT("them"), bYou ? TEXT("you") : TEXT("them"));
	for (const TPair<FString, FString>& V : Ctx.Vars) { Map.Add(V.Key, V.Value); }

	FString T = Text;
	if (bYou) { T = T.Replace(TEXT("{actor}'s"), TEXT("your"), ESearchCase::CaseSensitive); }

	FString Out;
	Out.Reserve(T.Len() + 32);
	const int32 N = T.Len();
	for (int32 i = 0; i < N; )
	{
		if (T[i] == '{')
		{
			int32 j = i + 1;
			while (j < N && WRIsLetter(T[j])) { ++j; }
			if (j > i + 1 && j < N && T[j] == '}')
			{
				const FString Key = T.Mid(i + 1, j - i - 1);
				if (const FString* Val = Map.Find(Key))
				{
					// TMap<FString> keys compare without case; the tokens are case-sensitive in the reference.
					bool bExact = false;
					for (const TPair<FString, FString>& Pair : Map) { if (Pair.Key.Equals(Key, ESearchCase::CaseSensitive)) { bExact = true; Val = &Pair.Value; break; } }
					if (bExact)
					{
						Out += *Val;
						i = j + 1;
						continue;
					}
				}
			}
		}
		Out.AppendChar(T[i]);
		++i;
	}
	FString Done = WRCapitaliseYou(Out);
	// remembered so a shown paragraph can be traced back to the line in the data file (voice ids are made from that)
	if (Done != Text) { Templates.Add(Done, Text); }
	return Done;
}

// ------------------------------------------------------------------ speech
// A text is a string, or an array of lines. A line that starts with "@walt " or "@other|you " is spoken: the first of those
// who can say it says it, and if nobody can, the line is left out. "# " is silent text on the screen. Both marks stay on the
// paragraph (WRLines::Unmark takes them off). Choosing a speaker never uses the run's random numbers.

FString UWRGame::FindTemplate(const FString& Shown) const
{
	FString Speaker;
	const FString* T = Templates.Find(WRLines::Unmark(Shown, Speaker));
	return T ? *T : FString();
}

// you went in by yourself and the others are waiting in the car: the words are the ones for a player with nobody left
bool UWRGame::IsSolo(const FWRCtx& Ctx) const
{
	return Ctx.Actor == TEXT("player") && Ctx.Scav.Contains(TEXT("player"));
}

FString UWRGame::SpeakerOf(const FString& Who, const FWRCtx& Ctx) const
{
	auto Mate = [this](const FString& Id) { return !Id.IsEmpty() && Id != TEXT("player") && P(Id).bAlive ? Id : FString(); };
	if (Who == TEXT("you")) { return TEXT("player"); }
	if (Who == TEXT("alone")) { return Comps().Num() && !IsSolo(Ctx) ? FString() : FString(TEXT("player")); }
	if (Who == TEXT("us")) { return Comps().Num() && Ctx.Actor != TEXT("player") ? FString(TEXT("player")) : FString(); } // said to somebody: never by a player on their own
	if (Who == TEXT("met")) { return Ctx.Voice.IsEmpty() ? Mate(Ctx.Left) : SpeakerOf(Ctx.Voice, Ctx); }
	if (Who == TEXT("own")) { return People.Contains(Ctx.Own) ? Ctx.Own : FString(); } // whoever it is about, wherever they are
	if (Who == TEXT("self")) { return Ctx.Actor == TEXT("player") ? Ctx.Actor : FString(); }
	if (Who == TEXT("actor")) { return Mate(Ctx.Actor); }
	if (Who == TEXT("other")) { return IsSolo(Ctx) ? FString() : Mate(Ctx.Other); }
	if (Who == TEXT("random")) { return IsSolo(Ctx) ? FString() : Mate(Ctx.Random); }
	if (Who == TEXT("left")) { return Mate(Ctx.Left); }
	if (Who == TEXT("clash")) { return Mate(ClashWith(Ctx.Left)); }
	if (Who == TEXT("medic")) { return HasSkill(TEXT("medic")); }
	if (People.Contains(Who)) { return Day == 0 || Ctx.Own == Who || Comps().Contains(Who) ? Who : FString(); }
	if (D->Config[TEXT("speakers")].Has(*Who)) { return Who; }
	// somebody from another opening is not here to say it; anything else is a slip in the data
	for (const FWRJ* C : D->AllPeople()) { if ((*C)[TEXT("id")].S() == Who) { return FString(); } }
	UE_LOG(LogWhiteout, Warning, TEXT("Unknown speaker @%s"), *Who);
	return FString();
}

TArray<FString> UWRGame::SayOne(const FString& Text, const FWRCtx& Ctx) const
{
	TArray<FString> Out;
	if (Text.IsEmpty()) { return Out; }
	if (Text[0] == TEXT('{') && Text.Find(TEXT("}")) == Text.Len() - 1)
	{
		// a token on its own can stand for several lines: a secret's, or a friend's at the bridge
		const FString Key = Text.Mid(1, Text.Len() - 2);
		if (Key == TEXT("recalls"))
		{
			// what they say about the first night
			const bool bOwn = !Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && CompJ(Ctx.Actor)[TEXT("recalls")].IsArr();
			return Say(bOwn ? CompJ(Ctx.Actor)[TEXT("recalls")] : D->Config[TEXT("lines")][TEXT("recalls")], Ctx);
		}
		if (Key == TEXT("home")) // what they would come back for
		{
			const bool bOwn = !Ctx.Actor.IsEmpty() && Ctx.Actor != TEXT("player") && CompJ(Ctx.Actor)[TEXT("matters")].Truthy();
			return Say((bOwn ? CompJ(Ctx.Actor)[TEXT("matters")] : HoldJ()[TEXT("matters")])[TEXT("tell")], Ctx);
		}
		if (Key == TEXT("answers")) // whoever you helped, then everybody in the car, say their own names
		{
			for (const FWRJ* Hp : Helped()) { Out.Append(Say((*Hp)[TEXT("says")], Ctx)); }
			for (const FString& Id : Comps()) { Out.Add(TEXT("@") + Id + TEXT(" ") + P(Id).Name + TEXT(".")); }
			return Out;
		}
		if (Key == TEXT("arrivals")) // who has come up the road: some you helped, some you did not
		{
			const FWRJ& L = D->Ending[TEXT("lights")];
			TArray<FString> Later; // they are waiting at the last bridge: not here as well
			if (Dest.IsEmpty() || Dest == TEXT("port")) { for (const FWRJ& A : (*Event(TEXT("x_narrows")))[TEXT("answers")].Arr) { Later.Add(A[TEXT("mark")].S()); } }
			const auto Some = [&](const FWRJ& From, int32 N, const TCHAR* What) // a few of them, others in another run
			{
				TArray<const FWRJ*> Here;
				for (const FWRJ& W : From.Arr) { if (Flags.Contains(W[TEXT("flag")].S()) && !Later.Contains(W[TEXT("flag")].S()) && Test(W[TEXT("if")], FWRCtx())) { Here.Add(&W); } }
				for (int32 i = 0; i < FMath::Min(N, Here.Num()); ++i) { Out.Append(Say((*Here[static_cast<int32>((static_cast<int64>(Seed) + i) % Here.Num())])[What], Ctx)); }
			};
			Some(D->Ending[TEXT("helpers")], L[TEXT("helped")].I(), TEXT("brings"));
			Some(L[TEXT("people")], L[TEXT("wronged")].I(), TEXT("says"));
			if (!Out.Num()) { return Say(L[TEXT("nobody")], Ctx); }
			TArray<FString> All = Say(L[TEXT("known")], Ctx);
			All.Append(Out);
			return All;
		}
		if (Key == TEXT("roll")) // everybody in the ledger who has a name, as silent text
		{
			for (const FWRLedgerLine& L : Ledger)
			{
				FString Name;
				for (const auto& Pair : People) { if (Pair.Value.Name == L.Name) { Name = L.Name; } }
				for (const FWRJ& Hp : D->Ending[TEXT("helpers")].Arr) { if (Name.IsEmpty() && (Hp[TEXT("ledger")].S() == L.Name || Hp[TEXT("lost")].S() == L.Name)) { Name = Hp[TEXT("person")].S(); } }
				if (!Name.IsEmpty()) { Out.Add(TEXT("# ") + Name + TEXT(".")); }
			}
			return Out;
		}
		if (Key == TEXT("letter")) // the page this event is about
		{
			for (const FWRJ& Pg : D->Names1911[TEXT("pages")].Arr)
			{
				if (!Seen.Num() || Pg[TEXT("event")].S() != Seen.Last()) { continue; }
				for (const FString& L : Pg[TEXT("letter")].Strings()) { Out.Add(TEXT("# ") + L); }
				Out.Add(TEXT("# ") + FString::Join(Pg[TEXT("names")].Strings(), TEXT(". ")) + TEXT("."));
			}
			return Out;
		}
		if (DawnLines(Key, Ctx, Out)) { return Out; }
		for (const FWRJ* From : { Ctx.Secret, Ctx.Friend })
		{
			if (!From || !(*From)[Key].IsArr()) { continue; }
			FWRCtx Theirs = Ctx;
			Theirs.Own = From == Ctx.Secret ? Ctx.Actor : Ctx.Left;
			return Say((*From)[Key], Theirs);
		}
	}
	if (Text.StartsWith(TEXT("# "))) { Out.Add(TEXT("# ") + Fmt(Text.Mid(2), Ctx)); return Out; }
	const int32 Space = Text[0] == TEXT('@') ? Text.Find(TEXT(" ")) : INDEX_NONE;
	if (Space == INDEX_NONE) { Out.Add(Fmt(Text, Ctx)); return Out; }
	TArray<FString> Names2;
	Text.Mid(1, Space - 1).ParseIntoArray(Names2, TEXT("|"));
	for (const FString& Who : Names2)
	{
		const FString Id = SpeakerOf(Who, Ctx);
		if (!Id.IsEmpty()) { Out.Add(TEXT("@") + Id + TEXT(" ") + Fmt(Text.Mid(Space + 1), Ctx)); break; }
	}
	return Out;
}

TArray<FString> UWRGame::Say(const FWRJ& Text, const FWRCtx& Ctx) const
{
	if (Text.IsObj()) { return Test(Text[TEXT("if")], Ctx, IsSolo(Ctx)) ? Say(Text[TEXT("text")], Ctx) : TArray<FString>(); } // said only when the condition holds
	if (!Text.IsArr()) { return SayOne(Text.S(), Ctx); }
	TArray<FString> Out;
	for (const FWRJ& T : Text.Arr) { Out.Append(Say(T, Ctx)); }
	return Out;
}

// two texts that share a paragraph while both are plain
TArray<FString> UWRGame::SayBoth(const FWRJ& A, const FWRJ& B, const FWRCtx& Ctx) const
{
	auto Plain = [](const FWRJ& T) { return !T.S().IsEmpty() && T.S()[0] != TEXT('@') && T.S()[0] != TEXT('#'); };
	TArray<FString> Out;
	if (Plain(A) && Plain(B)) { Out.Add(Fmt(A.S(), Ctx) + TEXT(" ") + Fmt(B.S(), Ctx)); return Out; }
	Out = Say(A, Ctx);
	Out.Append(Say(B, Ctx));
	return Out;
}

// a sentence of the game's own, from config.json "lines"
TArray<FString> UWRGame::SayLine(const TCHAR* Key, const FWRCtx& Ctx) const
{
	return Say(D->Config[TEXT("lines")][Key], Ctx);
}

// about one person, or nobody: "other" is somebody else in the car who can remark on it, a different one each day
FWRCtx UWRGame::AboutCtx(const FString& Id, const TMap<FString, FString>& Vars) const
{
	FWRCtx Ctx;
	Ctx.Actor = Id;
	Ctx.Vars = Vars;
	TArray<FString> Rest;
	for (const FString& X : Comps()) { if (X != Id) { Rest.Add(X); } }
	if (Rest.Num()) { Ctx.Other = Rest[Day % Rest.Num()]; }
	return Ctx;
}

// ------------------------------------------------------------------ effects

static FString HoursText(int32 N) { return FString::Printf(TEXT("%d %s"), N, N == 1 ? TEXT("hour") : TEXT("hours")); }
void UWRGame::ApplyOne(const FWRJ& F, const FWRCtx& Ctx, TArray<FString>& Notes)
{
	const FWRJ& C = D->Config;
	const FString& Op = F[TEXT("op")].S();
	auto Label = [this](const FString& R) { return Cfg(TEXT("resources"), R)[TEXT("label")].S().ToLower(); };

	TArray<FString> Who;
	if (F[TEXT("who")].Truthy())
	{
		for (const FString& Id : Resolve(F[TEXT("who")].S(), Ctx)) { if (P(Id).bAlive || Op == TEXT("join")) { Who.Add(Id); } }
	}

	if (Op == TEXT("res"))
	{
		const FString& R = F[TEXT("res")].S();
		int32 N = F[TEXT("n")].I();
		if (N > 0)
		{
			const int32 Free = FMath::Max(0, CargoCap() - CargoUsed());
			if (N > Free)
			{
				Notes.Add(FString::Printf(TEXT("Trunk full: %d %s left behind"), N - Free, *Label(R)));
				N = Free;
			}
		}
		else
		{
			N = -FMath::Min(Res.FindRef(R), -N);
		}
		Res.FindOrAdd(R) += N;
		if (N) { Notes.Add(FString::Printf(TEXT("%s%d %s"), N > 0 ? TEXT("+") : TEXT(""), N, *Label(R))); }
	}
	else if (Op == TEXT("hours")) // off the time before the harbor freezes
	{
		Hours -= F[TEXT("n")].I();
		if (ClockOn()) { Notes.Add((F[TEXT("n")].I() < 0 ? TEXT("+") : TEXT("-")) + HoursText(FMath::Abs(F[TEXT("n")].I()))); }
	}
	else if (Op == TEXT("loseHalf"))
	{
		for (const FWRJ& RJ : F[TEXT("res")].Arr)
		{
			int32& Cur = Res.FindOrAdd(RJ.S());
			const int32 N = (Cur + 1) / 2; // Math.ceil(x / 2) for x >= 0
			Cur -= N;
			if (N) { Notes.Add(FString::Printf(TEXT("-%d %s"), N, *Label(RJ.S()))); }
		}
	}
	else if (Op == TEXT("fuelToCost"))
	{
		int32& Fuel = Res.FindOrAdd(TEXT("fuel"));
		if (Fuel < PendingCost) { Fuel = PendingCost; Notes.Add(TEXT("Enough fuel for this leg")); }
	}
	else if (Op == TEXT("loseItem"))
	{
		const FString& Item = F[TEXT("item")].S();
		if (Items.Contains(Item)) { Drop(Item); Notes.Add(TEXT("Gone: ") + Cfg(TEXT("items"), Item)[TEXT("label")].S()); }
	}
	else if (Op == TEXT("item"))
	{
		GainItem(F[TEXT("item")].S(), Notes);
	}
	else if (Op == TEXT("hold")) // never said: you hear it in how they talk
	{
		for (const FString& Id : Who) { if (Id != TEXT("player")) { P(Id).Hold = FMath::Max(0, FMath::Min(HoldJ()[TEXT("max")].I(), P(Id).Hold + F[TEXT("n")].I())); } }
	}
	else if (Op == TEXT("wear")) { for (const FString& Id : Who) { Wear = Id; } }
	else if (Op == TEXT("write")) { for (const FString& Id : Who) { if (!Book.Contains(Id)) { Book.Add(Id); Uses.FindOrAdd(TEXT("book")) -= 1; P(Id).Hold = FMath::Max(1, P(Id).Hold); } } }
	else if (Op == TEXT("use"))
	{
		int32& Left2 = Uses.FindOrAdd(F[TEXT("item")].S());
		Left2 = FMath::Max(0, Left2 - 1);
		if (!Left2) { Drop(F[TEXT("item")].S()); }
	}
	else if (Op == TEXT("bond"))
	{
		const int32 N = F[TEXT("n")].I();
		for (const FString& Id : Who)
		{
			if (Id == TEXT("player")) { continue; }
			FWRPerson& Pn = P(Id);
			const int32 B = FMath::Max(C[TEXT("bond")][TEXT("min")].I(), FMath::Min(C[TEXT("bond")][TEXT("max")].I(), Pn.Bond + N));
			if (B != Pn.Bond) { Notes.Add(FString::Printf(TEXT("%s: bond %s"), *Pn.Short, N > 0 ? TEXT("up") : TEXT("down"))); }
			Pn.Bond = B;
		}
	}
	else if (Op == TEXT("morale"))
	{
		const int32 N = F[TEXT("n")].I();
		const int32 M = FMath::Max(C[TEXT("morale")][TEXT("min")].I(), FMath::Min(C[TEXT("morale")][TEXT("max")].I(), Morale + N));
		if (M != Morale) { Notes.Add(FString::Printf(TEXT("Morale %s"), N > 0 ? TEXT("up") : TEXT("down"))); }
		Morale = M;
	}
	else if (Op == TEXT("hurt"))
	{
		for (const FString& Id : Who)
		{
			FWRPerson& Pn = P(Id);
			Pn.Health = FMath::Min(2, Pn.Health + 1);
			Pn.Kind = F[TEXT("kind")].Truthy() ? F[TEXT("kind")].S() : FString(TEXT("injured"));
			const FString Subject = Id == TEXT("player") ? FString(TEXT("You are")) : Pn.Short + TEXT(" is");
			const TCHAR* State = Pn.Health == 2 ? TEXT("in a critical state") : (Pn.Kind == TEXT("sick") ? TEXT("sick") : TEXT("hurt"));
			Notes.Add(Subject + TEXT(" ") + State);
		}
	}
	else if (Op == TEXT("heal"))
	{
		for (const FString& Id : Who) { P(Id).Health = 0; }
	}
	else if (Op == TEXT("tired"))
	{
		for (const FString& Id : Who)
		{
			FWRPerson& Pn = P(Id);
			Pn.bTired = true;
			if (Phase == TEXT("night")) { Pn.bTiredNight = true; }
		}
		if (Who.Num())
		{
			FString Note = Names(Who) + TEXT(": worn out");
			if (Note.StartsWith(TEXT("you"), ESearchCase::CaseSensitive)) { Note[0] = 'Y'; }
			Notes.Add(Note);
		}
	}
	else if (Op == TEXT("hunger"))
	{
		for (const FString& Id : Who) { FWRPerson& Pn = P(Id); Pn.Hunger = FMath::Max(0, Pn.Hunger + F[TEXT("n")].I()); }
	}
	else if (Op == TEXT("kill"))
	{
		for (const FString& Id : Who) { Kill(Id, Fmt(F[TEXT("line")].S(), Ctx), &Notes); }
	}
	else if (Op == TEXT("ledger"))
	{
		// one entry a person: somebody already in it gets another line
		const FString Name = Fmt(F[TEXT("name")].S(), Ctx), Line = Fmt(F[TEXT("line")].S(), Ctx);
		if (FWRLedgerLine* L = Ledger.FindByPredicate([&Name](const FWRLedgerLine& X) { return X.Name == Name; })) { L->Line += TEXT(" ") + Line; }
		else { Ledger.Add({ Name, Line }); }
		Notes.Add(TEXT("Added to the ledger"));
	}
	else if (Op == TEXT("ledgerAmend"))
	{
		for (FWRLedgerLine& L : Ledger)
		{
			if (L.Name == Ctx.DeadName) { L.Line += F[TEXT("text")].S(); break; }
		}
	}
	else if (Op == TEXT("flag"))
	{
		Flags.Add(F[TEXT("flag")].S());
	}
	else if (Op == TEXT("unflag")) // without a flag: the mark this event answers
	{
		Flags.Remove(F[TEXT("flag")].Truthy() ? F[TEXT("flag")].S() : Ctx.Mark);
	}
	else if (Op == TEXT("fate")) // your own last line, if the run ends that way
	{
		Fates.Add(F[TEXT("ending")].S(), Fmt(F[TEXT("line")].S(), Ctx));
	}
	else if (Op == TEXT("pflag"))
	{
		for (const FString& Id : Who) { P(Id).Flags.FindOrAdd(F[TEXT("flag")].S()) += 1; }
	}
	else if (Op == TEXT("car"))
	{
		const int32 N = F[TEXT("n")].I();
		const int32 V = FMath::Max(0, FMath::Min(C[TEXT("car")][TEXT("maxCondition")].I(), CarCond + N));
		if (V != CarCond) { Notes.Add(N < 0 ? TEXT("The car is damaged") : TEXT("The car is repaired")); }
		CarCond = V;
	}
	// the road behind you: a mark is written when you do something that can come back, and closed when it does
	else if (Op == TEXT("mark"))
	{
		const FString& Id = F[TEXT("id")].S();
		Flags.Add(Id);
		if (!Marks.ContainsByPredicate([&Id](const FWRMark& M) { return M.Id == Id; })) { Marks.Add({ Id, Day, Fmt(F[TEXT("text")].S(), Ctx), FString() }); }
	}
	else if (Op == TEXT("came"))
	{
		const FString& Id = F[TEXT("id")].Truthy() ? F[TEXT("id")].S() : Ctx.Mark;
		if (FWRMark* M = Marks.FindByPredicate([&Id](const FWRMark& X) { return X.Id == Id; })) { M->Came = Fmt(F[TEXT("text")].S(), Ctx); }
	}
	else if (Op == TEXT("gone"))
	{
		for (const FString& Id : Who) { Gone(Id, Fmt(F[TEXT("line")].S(), Ctx), &Notes); if (F[TEXT("sea")].Truthy()) { Walked.Add(Id); } } // sea: they went the way the called go
	}
	else if (Op == TEXT("putOut"))
	{
		for (const FString& Id : Who) { PutOut(Id, Fmt(F[TEXT("line")].S(), Ctx), Notes); }
	}
	else if (Op == TEXT("leave")) // met on the road, and not taken along: they can still find you
	{
		for (const FString& Id : Who)
		{
			if (Party.Contains(Id)) { continue; }
			Behind.AddUnique(Id);
			Heard = Id;
			const FString Name = P(Id).Name;
			if (!Ledger.ContainsByPredicate([&Name](const auto& X) { return X.Name == Name; })) { Ledger.Add({ Name, Fmt(CompJ(Id)[TEXT("ledgerLeft")].S(), Ctx) }); }
		}
	}
	else if (Op == TEXT("lost")) // left behind, and found dead: they cannot come back
	{
		for (const FString& Id : Who) { Behind.Remove(Id); P(Id).bAlive = false; if (Heard == Id) { Heard.Reset(); } }
	}
	else if (Op == TEXT("join"))
	{
		for (const FString& Id : Who) { Join(Id, Notes); }
	}
	else if (Op == TEXT("stay"))
	{
		bStayed = true;
	}
	else if (Op == TEXT("camp")) // you moved in the night, and wake up there
	{
		Camp = F[TEXT("camp")].S();
	}
	else if (Op == TEXT("offLedger"))
	{
		const FString Name = Fmt(F[TEXT("name")].S(), Ctx);
		Ledger.RemoveAll([&Name](const FWRLedgerLine& L) { return L.Name == Name; });
	}
	else if (Op == TEXT("next"))
	{
		NextEvent = F[TEXT("event")].S(); // another event follows this one at once
	}
	else if (Op == TEXT("page"))
	{
		const FString& Page = F[TEXT("page")].S();
		if (!PagesKnown().Contains(Page))
		{
			PagesFound.Add(Page);
			Notes.Add(FString::Printf(TEXT("Page %d of %d. You keep it between runs"), PagesKnown().Num(), D->Names1911[TEXT("pages")].Len()));
		}
	}
	else if (Op == TEXT("fail"))
	{
		Over = F[TEXT("ending")].S();
	}
	else
	{
		UE_LOG(LogWhiteout, Error, TEXT("Unknown effect op '%s'"), *Op);
	}
}

TArray<FString> UWRGame::ApplyFx(const FWRJ& Fx, const FWRCtx& Ctx)
{
	TArray<FString> Notes;
	for (const FWRJ& F : Fx.Arr) { ApplyOne(F, Ctx, Notes); }
	return Notes;
}

void UWRGame::Kill(const FString& Id, const FString& Line, TArray<FString>* Notes)
{
	FWRPerson& Pn = P(Id);
	if (!Pn.bAlive) { return; }
	if (Id == TEXT("player"))
	{
		if (Over.IsEmpty()) { Over = TEXT("killed"); }
		return;
	}
	Pn.bAlive = false;
	GriefDay = Day;
	Party.Remove(Id);
	Ledger.Add({ Pn.Name, Line });
	RecentDead.Add(Pn.Name);
	if (Notes) { Notes->Add(Pn.Short + TEXT(" is dead")); }
}

// out of the car and out of the story, but not dead
void UWRGame::Gone(const FString& Id, const FString& Line, TArray<FString>* Notes)
{
	FWRPerson& Pn = P(Id);
	if (Id == TEXT("player") || !Pn.bAlive) { return; }
	Pn.bAlive = false;
	GriefDay = Day;
	Party.Remove(Id);
	Ledger.Add({ Pn.Name, Line });
	if (Notes) { Notes->Add(Pn.Short + TEXT(" is gone")); }
}

// somebody you left behind gets in after all: their name comes off the ledger
// sent out into the snow. A person can find you again; one who was over does not come back
void UWRGame::PutOut(const FString& Id, const FString& Line, TArray<FString>& Notes)
{
	if (Id == TEXT("player") || !Party.Contains(Id)) { return; }
	Gone(Id, Line, &Notes);
	Doubted.Add(Id);
	if (HoldOn()) { P(Id).Flags.Add(TEXT("putHold"), P(Id).Hold); }
	if (Id != OneOver) { Behind.Add(Id); P(Id).Flags.Add(TEXT("putOut"), Day); }
}

// ------------------------------------------------------------------ one over

// once everybody is in the car: is one of them not who they were?
void UWRGame::ChooseOver()
{
	const TArray<FString> Cs = Comps();
	bBoarded = Cs.Num() > 0;
	if (HoldOn()) { return; }
	if (Cs.Num() && Mulberry(SnowState) < D->Config[TEXT("over")][TEXT("chance")].N())
	{
		OneOver = Cs[FMath::FloorToInt32(Mulberry(SnowState) * Cs.Num())];
		OverWhere = TEXT("opening");
	}
}

// each evening somebody may say something that is not quite right. One who is over does it often, a person now and then
TArray<FString> UWRGame::Signs()
{
	const FWRJ& O = D->Config[TEXT("over")];
	TArray<FString> Out;
	if (SignDay == Day) { return Out; }
	SignDay = Day;
	if (HoldOn()) { return HoldSigns(); }
	int32 N = 0;
	for (const FString& Id : Comps())
	{
		FWRPerson& Pn = P(Id);
		// somebody you asked watches what they say, if they can
		const double Chance = (Pn.Flags.FindRef(TEXT("asked")) ? O[TEXT("asked")] : O)[Id == OneOver ? TEXT("sign") : TEXT("humanSign")].N();
		if (Mulberry(SnowState) >= Chance || N >= O[TEXT("signsPerNight")].I()) { continue; }
		TArray<const FWRJ*> Free, Fresh;
		for (const FWRJ& Sign : O[TEXT("signs")].Arr)
		{
			if (SignsUsed.Contains(Sign[TEXT("id")].S()) || Sign[TEXT("not")].Includes(Id)) { continue; }
			if (Sign[TEXT("slept")].Truthy() && (Day < 2 || P(Sign[TEXT("slept")].S() == TEXT("you") ? FString(TEXT("player")) : Id).Flags.FindRef(TEXT("watchedOn")) == Day - 1)) { continue; }
			if ((Sign[TEXT("slept")].Truthy() || Sign[TEXT("knew")].Truthy()) && Pn.Flags.FindRef(TEXT("met")) == Day) { continue; } // they only got in today
			if (Sign[TEXT("ate")].Truthy() && Pn.Flags.FindRef(TEXT("ateOn")) != Day) { continue; }
			if (Sign[TEXT("only")].Truthy() && !Sign[TEXT("only")].Includes(Id)) { continue; }
			const bool bFresh = !Pn.Flags.FindRef(TEXT("sign_") + Sign[TEXT("group")].S());
			for (int32 k = FMath::Max(1, Sign[TEXT("w")].I()); k > 0; --k) // in the hat once for every point of weight
			{
				Free.Add(&Sign);
				if (bFresh) { Fresh.Add(&Sign); }
			}
		}
		const TArray<const FWRJ*>& Pool = Fresh.Num() ? Fresh : Free;
		if (!Pool.Num()) { continue; }
		const FWRJ& Sign = *Pool[FMath::FloorToInt32(Mulberry(SnowState) * Pool.Num())];
		SignsUsed.Add(Sign[TEXT("id")].S());
		Pn.Flags.Add(TEXT("sign_") + Sign[TEXT("group")].S(), 1);
		Pn.Flags.FindOrAdd(TEXT("signs")) += 1;
		++N;
		Out.Append(Say(Sign[TEXT("text")], AboutCtx(Id)));
	}
	return Out;
}

// the last rows of the last page: whoever you doubted for nothing, and the one who was over, with where it happened. The only proof there is
FWRCtx UWRGame::ClearCtx(FWRCtx Ctx) const
{
	if (!HoldOn()) { return Ctx; }
	Ctx.Other.Reset();
	for (const FString& Id : Comps()) { if (Id != Ctx.Actor && !IsOver(Id)) { Ctx.Other = Id; break; } }
	return Ctx;
}

TArray<FString> UWRGame::Wronged() const
{
	TArray<FString> Out;
	for (const FString& Id : Doubted)
	{
		const int32* Was = P(Id).Flags.Find(TEXT("putHold"));
		if (HoldOn() ? P(Id).Hold > 0 && !(Was && *Was == 0) : Id != OneOver) { Out.Add(Id); }
	}
	return Out;
}

void UWRGame::AddTruth(FWRScreen& S, bool bThere, bool bAboard) const
{
	if (HoldOn()) { HoldTruth(S, bThere, bAboard); return; }
	const FWRJ& O = D->Ending[TEXT("over")];
	auto Row = [&S](const FString& Name, const FString& Line) { FWRLedgerEntry Le; Le.Name = Name; Le.Line = Line; S.Ledger.Add(Le); };
	for (const FString& Id : Doubted)
	{
		if (Id == OneOver) { continue; }
		FWRCtx Ctx;
		Ctx.Actor = Id;
		Row(P(Id).Name, Fmt(O[TEXT("real")].S(), Ctx));
	}
	// or somebody who came back like that and was turned away
	const FString& Who = OneOver.IsEmpty() ? LeftOver : OneOver;
	if (Who.IsEmpty())
	{
		if (bBoarded) { Row(O[TEXT("count")].S(), O[TEXT("nobody")].S()); }
		return;
	}
	Row(P(Who).Name, Who == LeftOver ? O[TEXT("left")].S() : O[TEXT("found")][Who == GuestId() ? Guest[TEXT("from")].S() : GetOpening()[TEXT("id")].S()].S());
}

/** Is whoever you left still themselves? Drawn once for each of them, the first time you hear or meet them. */
void UWRGame::ReturnOdds(const FString& Id)
{
	FWRPerson& Pn = P(Id);
	if (HoldOn() || Pn.Flags.FindRef(TEXT("drawn"))) { return; }
	Pn.Flags.Add(TEXT("drawn"), 1);
	const FWRJ& O = D->Config[TEXT("over")];
	if (OneOver.IsEmpty() && Mulberry(SnowState) < O[Pn.Flags.FindRef(TEXT("putOut")) ? TEXT("returnedPutOut") : TEXT("returned")].N()) { LeftOver = Id; }
}

// somebody you met just now: nothing to forgive. They may already not be who they were
void UWRGame::Welcome(const FString& Id, TArray<FString>& Notes)
{
	FWRPerson& Pn = P(Id);
	Party.Add(Id);
	Pn.Flags.Add(TEXT("joined"), Day);
	Pn.bTired = true; Pn.bTiredNight = true;
	bBoarded = true;
	if (!HoldOn() && OneOver.IsEmpty() && LeftOver.IsEmpty() && Mulberry(SnowState) < D->Config[TEXT("guest")][TEXT("over")].N()) { OneOver = Id; OverWhere = TEXT("road"); }
	Notes.Add(Pn.Short + TEXT(" is in the car"));
}

void UWRGame::Join(const FString& Id, TArray<FString>& Notes)
{
	if (Party.Contains(Id)) { return; }
	FWRPerson& Pn = P(Id);
	if (Pn.Flags.FindRef(TEXT("met")) == Day && Day > 0 && !Ledger.ContainsByPredicate([&Pn](const FWRLedgerLine& L) { return L.Name == Pn.Name; })) { Welcome(Id, Notes); return; }
	Party.Add(Id);
	Behind.Remove(Id);
	Ledger.RemoveAll([&Pn](const FWRLedgerLine& L) { return L.Name == Pn.Name; });
	Pn.Flags.Add(TEXT("joined"), Day);
	Pn.Bond = -1; Pn.Hunger = 3; Pn.bTired = true; Pn.bTiredNight = true;
	if (Monitor == Id) { Monitor.Reset(); }
	Doubted.Remove(Id);
	if (Id == LeftOver) { OneOver = Id; OverWhere = TEXT("left"); }
	Notes.Add(Pn.Short + TEXT(" is off the ledger"));
}

// ================================================================== NEW RUN

/** Who of config.json's guests can be met this time: nobody the crew knows already or will not ride with. Whoever was met lately
    comes up less. Draws from its own numbers, never from the run's. drawGuest() in the reference. */
void UWRGame::DrawGuest()
{
	Guest = FWRJ();
	const FWRJ& F = D->Config[TEXT("fresh")];
	TArray<const FWRJ*> Pool;
	TArray<double> Ws;
	double T = 0.0;
	for (const FWRJ& G : D->Config[TEXT("guest")][TEXT("people")].Arr)
	{
		const FString& Id = G[TEXT("id")].S();
		const FWRJ* From = D->Crews.Find(G[TEXT("from")].S());
		if (!From || !IsOpen(TEXT("guest"), Id)) { continue; }
		bool bFits = true;
		for (const FWRJ& C : GetCrew().Arr)
		{
			const FString& Other = C[TEXT("id")].S();
			if (Other == Id || C[TEXT("refuses")].Includes(Id) || From->FindId(Id)[TEXT("refuses")].Includes(Other)) { bFits = false; }
		}
		if (!bFits) { continue; }
		double W = 1.0;
		if (bRecent)
		{
			const int32* Ago = Recent.Ago.Find(TEXT("g_") + Id);
			W = !Ago ? F[TEXT("never")].N() : *Ago < F[TEXT("after")].Len() ? F[TEXT("after")][*Ago].N() : 1.0;
		}
		Pool.Add(&G);
		Ws.Add(W);
		T += W;
	}
	if (!Pool.Num()) { return; }
	uint32 State = Seed ^ 0x71A9C34Du;
	T *= Mulberry(State);
	int32 At = Pool.Num() - 1;
	for (int32 i = 0; i < Pool.Num(); ++i) { T -= Ws[i]; if (T < 0) { At = i; break; } }
	SetGuest(*Pool[At]);
}

void UWRGame::SetGuest(const FWRJ& G)
{
	Guest = D->Crews.FindChecked(G[TEXT("from")].S()).FindId(G[TEXT("id")].S());
	WRLayOver(Guest, G);
}

/** Every stop is one of the places that can stand there, and the roads are one of the shapes. mapOf() in the reference. */
void UWRGame::DrawMap()
{
	uint32 State = Seed ^ 0x2C7B91A3u;
	if (D->Map[TEXT("gen")].Truthy()) { MakeMap(State); return; }
	const FWRJ& Shapes = D->Map[TEXT("shapes")];
	MapEdges = D->Map[TEXT("edges")];
	if (Shapes.Truthy())
	{
		const int32 At = FMath::FloorToInt32(Mulberry(State) * (Shapes.Arr.Num() + 1));
		if (At > 0) { MapEdges = Shapes[At - 1]; }
	}
	MapNodes = D->Map[TEXT("nodes")];
	for (FWRJ& N : MapNodes.Arr)
	{
		const FWRJ Places = N[TEXT("places")];
		if (!Places.Truthy()) { continue; }
		const int32 At = FMath::FloorToInt32(Mulberry(State) * (Places.Arr.Num() + 1));
		if (At == 0) { continue; }
		const FWRJ& Place = Places[At - 1];
		for (int32 i = 0; i < Place.Keys.Num(); ++i)
		{
			for (int32 k = 0; k < N.Keys.Num(); ++k) { if (N.Keys[k].Equals(Place.Keys[i], ESearchCase::CaseSensitive)) { N.Vals[k] = Place.Vals[i]; } }
		}
	}
}

void UWRGame::NewRun(TSharedPtr<const FWRData> InData, uint32 InSeed, const FString& InOpening, const FWRPast* InRecent, const FWRKept* InKept)
{
	D = InData;
	check(D.IsValid());
	OpeningId = InOpening;
	if (!D->Openings.Contains(OpeningId))
	{
		if (!OpeningId.IsEmpty()) { UE_LOG(LogWhiteout, Warning, TEXT("Unknown opening '%s'; playing the wreck."), *OpeningId); }
		OpeningId = TEXT("wreck");
	}
	OpeningData = &D->Openings.FindChecked(OpeningId);
	CrewData = &D->Crews.FindChecked(OpeningId);
	Seed = InSeed ? InSeed : 1;
	RngState = Seed;
	SnowState = Seed ^ 0x5E3D1F07u;
	bRecent = InRecent != nullptr;
	Recent = InRecent ? *InRecent : FWRPast();
	KeptIn = InKept ? *InKept : FWRKept();
	PagesFound.Reset(); PageDay = Woken = 0; DrawPageDays();
	DrawMap();
	BuildEvents();
	DrawGuest();
	Dest.Reset(); WayDay = 0; bForked = bShared = bFed = false; DrawWays();
	Uses.Reset(); Offered.Reset(); Offer.Reset(); SaidN.Reset(); Wear.Reset(); Monitor.Reset(); Rider.Reset(); Book.Reset(); bCandle = false; TapeDay = GriefDay = CheckedDay = FetchedDay = ClosedDay = 0; ClosedRoad.Reset();
	Tonight.Reset(); bAbed = false; ChartDay = VaneDay = AlbumDay = CbDay = RallyDay = SecretN = LostDay = 0; LostId.Reset(); NextWeather.Reset();
	Walked.Reset(); Frozen.Reset(); bGaveFood = bGaveBlankets = bKeptBlankets = false; Told.Reset(); ToldBefore.Reset(); LeaveOne.Reset(); bMealSaid = false; WalkId.Reset(); WalkSay.Reset(); WalkLeft = 0;
	bTalked = false; CallIds.Reset(); Returned.Reset(); CallAt = 0; CallFriend.Reset();
	OneOver.Reset(); OverWhere.Reset(); LeftOver.Reset(); SignsUsed.Reset(); Doubted.Reset(); bBoarded = false; SignDay = 0; AsideDay = 0; bCounted = false; GateAt = 0; Fates.Reset();
	const FWRJ& C = D->Config;

	Day = 0; Phase = TEXT("opening"); Node = D->Map[TEXT("start")].S(); Weather = TEXT("whiteout");
	Res.Reset();
	const FWRJ& StartRes = C[TEXT("start")][TEXT("res")];
	for (int32 i = 0; i < StartRes.Keys.Num(); ++i) { Res.Add(StartRes.Keys[i], StartRes.Vals[i].I()); }
	Items.Reset(); Flags.Reset(); Morale = C[TEXT("start")][TEXT("morale")].I();
	Car = nullptr; CarCond = C[TEXT("car")][TEXT("maxCondition")].I();
	Templates.Reset();
	Party.Reset(); People.Reset(); Ledger.Reset(); Seen.Reset(); RecentDead.Reset(); Guards.Reset(); Watch = 0; bWatchSet = false;
	Camp.Reset(); bRestNight = false; PendingCost = 0; MutinyDay = 0; Over.Reset(); Fever = 0; LastStopEvent.Reset(); Side = FWRJ(); SidesSeen.Reset(); SideN = 0;
	Hours = D->Config[TEXT("clock")][TEXT("hours")].I(); IceSaid = 0; bAlarm = false; Ahead.Reset(); bPassed = bLooked = false;
	Visited.Reset(); Visited.Add(Node);
	Marks.Reset(); Behind.Reset(); MetBehind.Reset(); MetMark.Reset(); Heard.Reset(); bStayed = false; NextEvent.Reset(); ForcedBad.Reset();
	SalvLeft = 0; SalvDone.Reset(); bSalvLurched = false; SalvFreed.Reset(); SalvLost.Reset(); SalvTotal = 0; SalvBonus = 0; bSalvLoad = true; bBoardingStarted = false; Left.Reset(); Queue.Reset();

	People.Add(TEXT("player"), NewPerson(TEXT("player"), TEXT("you"), TEXT("You"), FString(), FString()));
	for (const FWRJ& Comp : GetCrew().Arr)
	{
		People.Add(Comp[TEXT("id")].S(), NewPerson(Comp[TEXT("id")].S(), Comp[TEXT("short")].S(), Comp[TEXT("name")].S(), Comp[TEXT("skill")].S(), Comp[TEXT("flaw")].S()));
	}
	if (!Guest.IsNull()) { People.Add(GuestId(), NewPerson(GuestId(), Guest[TEXT("short")].S(), Guest[TEXT("name")].S(), Guest[TEXT("skill")].S(), Guest[TEXT("flaw")].S())); }
	const FWRJ& Start = GetOpening()[TEXT("start")];
	const FWRJ& OwnRes = Start[TEXT("res")];
	for (int32 i = 0; i < OwnRes.Keys.Num(); ++i) { Res.Add(OwnRes.Keys[i], OwnRes.Vals[i].I()); }
	if (Start.Has(TEXT("morale"))) { Morale = Start[TEXT("morale")].I(); }
	for (const FWRJ& It : Start[TEXT("items")].Arr) { Items.Add(It.S()); }
	for (const FWRJ& Fl : Start[TEXT("flags")].Arr) { Flags.Add(Fl.S()); }
	Screen = FWRScreen();
	Handler = nullptr;
	Opening();
}

// ================================================================== OPENING

void UWRGame::Opening()
{
	const FWRJ& O = GetOpening();
	Cont(Scene(O[TEXT("title")].S(), O[TEXT("stage")].S(), Say(O[TEXT("cinematic")], FWRCtx()), TEXT("scene")), [this]() { OpenSurvivors(); }, O[TEXT("firstClick")].S());
}

void UWRGame::OpenSurvivors()
{
	const FWRJ& O = GetOpening();
	TArray<FString> Paras;
	Paras.Append(Say(O[TEXT("survivors")][TEXT("intro")], FWRCtx()));
	for (const FWRJ& C : GetCrew().Arr)
	{
		FWRCtx Ctx; Ctx.Actor = Ctx.Own = C[TEXT("id")].S();
		Paras.Append(Say(C[TEXT("look")], Ctx));
	}
	Paras.Append(Say(O[TEXT("survivors")][TEXT("after")], FWRCtx()));
	const FWRJ& Sv = O[TEXT("survivors")];
	Cont(Scene(Sv[TEXT("title")].Truthy() ? Sv[TEXT("title")].S() : FString(TEXT("Who's alive")), O[TEXT("stage")].S(), Paras, TEXT("scene")),
		[this]() { if (GetOpening()[TEXT("dilemma")].Truthy()) { OpenDilemma(); } else { OpenCar(); } },
		Sv[TEXT("next")].Truthy() ? Sv[TEXT("next")].S() : FString(TEXT("Go down to it")));
}

const TArray<FWRJ>& UWRGame::OpenCars() const
{
	const FWRJ& Own = GetOpening()[TEXT("cars")];
	return Own.IsArr() ? Own.Arr : D->Config[TEXT("cars")].Arr;
}

void UWRGame::TakeCar(const FWRJ& InCar)
{
	Car = &InCar;
	Res.FindOrAdd(TEXT("fuel")) += InCar[TEXT("fuel")].I();
	for (const FWRJ& It : InCar[TEXT("items")].Arr) { Items.Add(It.S()); }
}

// The opening's signature choice, on a clock. It is made before the car is loaded and can pick the car,
// free or lose people, give or cost salvage actions, and throw away the random load.
void UWRGame::OpenDilemma()
{
	const FWRJ& O = GetOpening();
	const FWRJ& Dl = O[TEXT("dilemma")];
	FWRScreen S = Scene(Dl[TEXT("title")].S(), O[TEXT("stage")].S(), Say(Dl[TEXT("text")], FWRCtx()), TEXT("scene"));
	for (const FWRJ& X : Dl[TEXT("choices")].Arr) { S.Choices.Add(Choice(X[TEXT("id")].S(), X[TEXT("label")].S(), X[TEXT("hint")].S())); }
	Show(S, [this](const FWRInput& In)
	{
		const FWRJ& Dl2 = GetOpening()[TEXT("dilemma")];
		const FWRJ& X = Dl2[TEXT("choices")].FindId(In.Id);
		if (X[TEXT("car")].Truthy())
		{
			for (const FWRJ& C : OpenCars()) { if (C[TEXT("id")].S() == X[TEXT("car")].S()) { TakeCar(C); break; } }
		}
		else { TakeCar(Pick(OpenCars())); }
		SalvFreed.Append(X[TEXT("frees")].Strings());
		SalvBonus = X[TEXT("actions")].I();
		if (X.Has(TEXT("load")) && !X[TEXT("load")].Truthy()) { bSalvLoad = false; }
		for (const FWRJ& L : X[TEXT("lost")].Arr)
		{
			SalvLost.Add(L[TEXT("id")].S());
			Ledger.Add({ GetCrew().FindId(L[TEXT("id")].S())[TEXT("name")].S(), L[TEXT("line")].S() });
		}
		const TArray<FString> Notes = ApplyFx(X[TEXT("fx")], FWRCtx());
		const TArray<FString> Paras = Say(X[TEXT("text")], FWRCtx());
		FWRScreen Next = Scene(Dl2[TEXT("title")].S(), GetOpening()[TEXT("stage")].S(), Paras, X[TEXT("cine")].Truthy() ? X[TEXT("cine")].S() : FString(TEXT("vignette")));
		Next.Notes = Notes;
		Cont(Next, [this]() { OpenCar(); });
	});
}

void UWRGame::OpenCar()
{
	const FWRJ& O = GetOpening();
	if (!Car) { TakeCar(Pick(OpenCars())); }
	TArray<FString> Paras, Notes;
	Paras.Append(Say(O[TEXT("carReveal")], FWRCtx()));
	if (O[TEXT("loads")].Truthy() && bSalvLoad)
	{
		const FWRJ& Load = Pick(O[TEXT("loads")].Arr);
		Paras.Append(Say(Load[TEXT("text")], FWRCtx()));
		Notes = ApplyFx(Load[TEXT("fx")], FWRCtx());
	}
	const FString Find = HoldOn() ? DrawFind() : FString();
	if (!Find.IsEmpty()) { Paras.Append(Say(Cfg(TEXT("items"), Find)[TEXT("found")], FWRCtx())); GainItem(Find, Notes); } // everybody starts with one strange thing
	Paras.Append(Say(O[TEXT("salvage")][TEXT("intro")], FWRCtx()));
	SalvTotal = O[TEXT("salvage")][TEXT("actions")].I() + SalvBonus;
	SalvLeft = SalvTotal;
	FWRScreen S = Scene(TEXT("The car"), O[TEXT("stage")].S(), Paras);
	S.Notes = Notes;
	Cont(S, [this]() { OpenSalvage(TArray<FString>()); });
}

void UWRGame::OpenSalvage(TArray<FString> Paras)
{
	const FWRJ& O = GetOpening()[TEXT("salvage")];
	const FString& Stage = GetOpening()[TEXT("stage")].S();
	const FString Title = O[TEXT("title")].Truthy() ? O[TEXT("title")].S() : FString(TEXT("Salvage"));
	const int32 Spent = SalvTotal - SalvLeft;
	if (!bSalvLurched && Spent >= O[TEXT("lurchAfter")].I() && SalvLeft == 1) { bSalvLurched = true; Paras.Append(Say(O[TEXT("lurch")], FWRCtx())); }

	TArray<const FWRJ*> Opts;
	for (const FWRJ& X : O[TEXT("options")].Arr)
	{
		if (X[TEXT("frees")].Truthy() && SalvLost.Contains(X[TEXT("frees")].S())) { continue; }
		if (!SalvDone.Contains(X[TEXT("id")].S()) && X[TEXT("cost")].I() <= SalvLeft) { Opts.Add(&X); }
	}
	if (!Opts.Num())
	{
		Paras.Append(O[TEXT("timeUp")].Truthy() ? Say(O[TEXT("timeUp")], FWRCtx()) : SayLine(TEXT("salvageOver"), FWRCtx()));
		Cont(Scene(Title, Stage, Paras), [this]() { OpenBoarding(); }, TEXT("Get to the car"));
		return;
	}
	FWRCtx TimeCtx;
	TimeCtx.Vars.Add(TEXT("n"), FString::FromInt(SalvLeft));
	Paras.Append(SayLine(SalvLeft > 1 ? TEXT("salvageTime") : TEXT("salvageTimeOne"), TimeCtx));
	FWRScreen S = Scene(Title, Stage, Paras);
	for (const FWRJ* X : Opts)
	{
		const int32 Cost = (*X)[TEXT("cost")].I();
		S.Choices.Add(Choice((*X)[TEXT("id")].S(), FString::Printf(TEXT("%s (%d %s)"), *(*X)[TEXT("label")].S(), Cost, Cost > 1 ? TEXT("actions") : TEXT("action"))));
	}
	S.Choices.Add(Choice(TEXT("done"), TEXT("Enough. Get to the car.")));
	Show(S, [this](const FWRInput& In)
	{
		if (In.Id == TEXT("done")) { OpenBoarding(); return; }
		const FWRJ& X = GetOpening()[TEXT("salvage")][TEXT("options")].FindId(In.Id);
		SalvLeft -= X[TEXT("cost")].I();
		SalvDone.Add(In.Id);
		if (X[TEXT("frees")].Truthy()) { SalvFreed.Add(X[TEXT("frees")].S()); }
		const TArray<FString> Notes = ApplyFx(X[TEXT("fx")], FWRCtx());
		TArray<FString> Next = Say(X[TEXT("text")], FWRCtx());
		if (Notes.Num()) { Next.Add(TEXT("[") + FString::Join(Notes, WR_DOT) + TEXT("]")); }
		OpenSalvage(Next);
	});
}

void UWRGame::OpenBoarding()
{
	bBoardingStarted = true;
	Left.Reset();
	TArray<FString> Q;
	TArray<FString> Pinned;
	for (const FWRJ& C : GetCrew().Arr)
	{
		const FString& Id = C[TEXT("id")].S();
		if (SalvLost.Contains(Id)) { continue; }
		if (C[TEXT("needsFreed")].Truthy() && !SalvFreed.Contains(Id))
		{
			Ledger.Add({ C[TEXT("name")].S(), C[TEXT("ledgerPinned")].S() });
			Pinned.Append(Say(C[TEXT("pinned")], FWRCtx()));
		}
		else { Q.Add(Id); }
	}
	Queue = Shuffle(Q);
	SeatWas.Reset();
	auto Board = [this]() { BoardNext(Say(GetOpening()[TEXT("boarding")][TEXT("intro")], FWRCtx())); };
	// the last words of whoever is still trapped get a screen of their own
	if (!Pinned.Num()) { Board(); return; }
	Cont(Scene(TEXT("No time"), GetOpening()[TEXT("stage")].S(), Pinned, TEXT("scene")), Board);
}

void UWRGame::BoardNext(TArray<FString> Paras)
{
	const FWRJ& B = GetOpening()[TEXT("boarding")];
	const FString& Stage = GetOpening()[TEXT("stage")].S();
	auto Comp = [this](const FString& Id) -> const FWRJ& { return GetCrew().FindId(Id); };
	const int32 Seats = GetCarSeats();

	if (!Queue.Num() || Party.Num() >= Seats)
	{
		if (Queue.Num()) { Paras.Append(Say(B[TEXT("full")], FWRCtx())); }
		Left.Append(Queue);
		Queue.Reset();
		if (!Paras.Num()) { OpenLeave(); return; } // nothing left to say here
		FWRScreen Full = Scene(TEXT("Who comes"), Stage, Paras);
		SeatAct(Full, TEXT("full"), 0);
		Cont(Full, [this]() { OpenLeave(); }, HoldOn() && Left.Num() ? TEXT("Continue") : TEXT("Drive"));
		return;
	}
	const FString Id = Queue[0];
	Queue.RemoveAt(0);
	const FWRJ& C = Comp(Id);
	const int32 SeatsLeft = Seats - Party.Num();
	FWRCtx InfoCtx;
	InfoCtx.Names = Names(Queue);
	InfoCtx.Vars.Add(TEXT("n"), FString::FromInt(SeatsLeft));
	InfoCtx.Vars.Add(TEXT("waiting"), B[TEXT("waiting")].Truthy() ? B[TEXT("waiting")].S() : FString(TEXT("Still on the slope")));
	const TArray<FString> Info = SayLine(Queue.Num() ? TEXT("seatsLeft") : TEXT("seatsLeftLast"), InfoCtx);

	FString Clash;
	for (const FString& X : Party)
	{
		if (C[TEXT("refuses")].Includes(X) || Comp(X)[TEXT("refuses")].Includes(Id)) { Clash = X; break; }
	}

	FWRCtx AskCtx;
	AskCtx.Actor = AskCtx.Own = Id;
	const int32 Before = Paras.Num();
	Paras.Append(Say(C[TEXT("ask")], AskCtx));
	if (!Clash.IsEmpty()) { Paras.Append(Say((C[TEXT("refuses")].Len() ? C : Comp(Clash))[TEXT("refuseText")], FWRCtx())); }
	Paras.Append(Info);
	FWRScreen S = Scene(C[TEXT("name")].S(), Stage, Paras);
	SeatAct(S, TEXT("ask"), Before);
	S.ActWho = Id;

	if (!Clash.IsEmpty())
	{
		FWRCtx T;
		T.Inside = P(Clash).Short; T.Outside = C[TEXT("short")].S();
		S.Choices.Add(Choice(TEXT("keep"), Fmt(B[TEXT("swapKeep")].S(), T)));
		S.Choices.Add(Choice(TEXT("swap"), Fmt(B[TEXT("swapOut")].S(), T)));
		Show(S, [this, Id, Clash](const FWRInput& In)
		{
			if (In.Id == TEXT("swap")) { Party.Remove(Clash); LeaveOut(Clash); TArray<FString> Said = RefusedWords(Clash); Said.Append(SeatPerson(Id)); BoardNext(Said); return; }
			LeaveOut(Id);
			BoardNext(RefusedWords(Id));
		});
		return;
	}
	if (C[TEXT("hasCase")].Truthy())
	{
		const FWRJ& CC = B[TEXT("caseChoice")];
		S.Choices.Add(Choice(TEXT("take"), CC[TEXT("take")].S()));
		S.Choices.Add(Choice(TEXT("leave"), CC[TEXT("leave")].S()));
		S.Choices.Add(Choice(TEXT("refuse"), CC[TEXT("refuse")].S()));
		Show(S, [this, Id](const FWRInput& In)
		{
			const FWRJ& CC2 = GetOpening()[TEXT("boarding")][TEXT("caseChoice")];
			if (In.Id == TEXT("refuse")) { LeaveOut(Id); BoardNext(RefusedWords(Id)); return; }
			SeatPerson(Id);
			if (In.Id == TEXT("take"))
			{
				Items.Add(TEXT("case")); Flags.Add(TEXT("case"));
				BoardNext(Say(CC2[TEXT("takeText")], FWRCtx()));
				return;
			}
			Flags.Add(TEXT("caseLeft"));
			P(Id).Bond -= 1;
			BoardNext(Say(CC2[TEXT("leaveText")], FWRCtx()));
		});
		return;
	}
	S.Choices.Add(Choice(TEXT("board"), B[TEXT("board")].S()));
	S.Choices.Add(Choice(TEXT("refuse"), B[TEXT("refuse")].S()));
	Show(S, [this, Id](const FWRInput& In)
	{
		if (In.Id == TEXT("board")) { BoardNext(SeatPerson(Id)); return; }
		LeaveOut(Id);
		BoardNext(RefusedWords(Id));
	});
}

// The pages of the boarding are acted out (WRSleeper.inl): what the last answer led to, and then what this page is.
void UWRGame::SeatAct(FWRScreen& S, const TCHAR* What, int32 Before)
{
	S.Act = FString(TEXT("h_seat/")) + What;
	S.ActWas = SeatWas;
	S.ActParas = SeatWas.Num() ? Before : 0;
	SeatWas.Reset();
}
void UWRGame::LeaveOut(const FString& Id) { Left.Add(Id); SeatWas.Add(TEXT("out:") + Id); }

// What somebody says when you tell them there is no room. Other is the first one who got in.
TArray<FString> UWRGame::RefusedWords(const FString& Id) const
{
	const FWRJ& C = GetCrew().FindId(Id);
	if (!C[TEXT("refused")].Truthy()) { return TArray<FString>(); }
	FWRCtx Ctx;
	Ctx.Actor = Ctx.Own = Id;
	if (Party.Num()) { Ctx.Other = Party[0]; }
	return Say(C[TEXT("refused")], Ctx);
}

// Somebody gets in: some of them bring trouble with them (a fever, an old grudge). Returns what to say about it.
TArray<FString> UWRGame::SeatPerson(const FString& Id)
{
	Party.Add(Id);
	SeatWas.Add(TEXT("in:") + Id);
	TArray<FString> Out;
	const FWRJ& C = GetCrew().FindId(Id);
	if (!C[TEXT("boardFx")].Truthy()) { return Out; }
	FWRCtx Ctx;
	Ctx.Actor = Ctx.Own = Id;
	const TArray<FString> Notes = ApplyFx(C[TEXT("boardFx")], Ctx);
	Out.Append(Say(C[TEXT("boardText")], Ctx));
	if (Notes.Num()) { Out.Add(TEXT("[") + FString::Join(Notes, WR_DOT) + TEXT("]")); }
	return Out;
}

void UWRGame::OpenLastLook()
{
	const FWRJ& L = GetOpening()[TEXT("lastLook")];
	for (const FString& Id : Left)
	{
		const FWRJ& C = GetCrew().FindId(Id);
		Ledger.Add({ C[TEXT("name")].S(), C[TEXT("ledgerLeft")].S() });
	}
	Behind = Left;
	FWRCtx Ctx;
	Ctx.Names = Names(Left);
	const TArray<FString> Paras = Say(!Left.Num() ? L[TEXT("noone")] : (Party.Num() ? L[TEXT("someone")] : L[TEXT("alone")]), Ctx);
	FWRScreen Look = Scene(TEXT("The last look"), GetOpening()[TEXT("stage")].S(), Paras, TEXT("scene"));
	SeatAct(Look, TEXT("gone"), 0);
	Cont(Look, [this]() { Day = 1; ChooseOver(); Dawn(); });
}

// ================================================================== DAWN

void UWRGame::Dawn()
{
	const FWRJ& C = D->Config;
	const FWRJ& R = C[TEXT("rules")];
	TArray<FString> Report;
	TMap<FString, TArray<FString>> SaidOf;
	Phase = TEXT("dawn");
	int32 Deaths = 0; // the first death of a morning is a scene; the others are a few words

	if (Day > 1)
	{
		// 1. starvation
		for (const FString& Id : Everyone())
		{
			FWRPerson& Pn = P(Id);
			if (Pn.Hunger >= C[TEXT("rations")][TEXT("deathAt")].I())
			{
				if (Id == TEXT("player"))
				{
					// once: whoever still likes you gives you theirs
					FString Friend;
					if (!bFed) { for (const FString& X : Comps()) { if (Friend.IsEmpty() && P(X).Bond >= 0 && P(X).Hunger + 2 < C[TEXT("rations")][TEXT("deathAt")].I()) { Friend = X; } } }
					if (Friend.IsEmpty()) { Over = TEXT("starved"); EndFail(); return; }
					bFed = true; Pn.Hunger = C[TEXT("rations")][TEXT("weakAt")].I() - 1; P(Friend).Hunger += 2;
					Report.Append(SayLine(TEXT("fed"), AboutCtx(Friend)));
					continue;
				}
				Report.Append(SayLine(Deaths++ ? TEXT("alsoDead") : TEXT("starved"), AboutCtx(Id)));
				Kill(Id, FString::Printf(TEXT("%s at %s, day %d."), Res.FindRef(TEXT("water")) > 0 ? TEXT("Starved") : TEXT("Died of thirst"), *PlaceName(), Day)
					+ (Pn.Flags.FindRef(TEXT("fedLess")) ? TEXT(" Others ate that morning.") : TEXT("")), nullptr);
			}
		}
		// 2. untreated injuries and sickness get worse (not after a night of real rest)
		if (!bRestNight)
		{
			TArray<FString> Hurt;
			for (const FString& Id : Everyone()) { if (P(Id).Health >= 1) { Hurt.Add(Id); } }
			Hurt.StableSort([this](const FString& A, const FString& B) { return P(A).Health > P(B).Health; });
			const FString Medic = HasSkill(TEXT("medic"));
			FString Saved;
			if (!Medic.IsEmpty())
			{
				for (const FString& Id : Hurt) { if (Id != Medic) { Saved = Id; break; } }
			}
			for (const FString& Id : Hurt)
			{
				FWRPerson& Pn = P(Id);
				if (!Saved.IsEmpty() && Id == Saved)
				{
					SaidOf.Add(Id, Say(R[TEXT("medicNight")][Id == TEXT("player") ? TEXT("textPlayer") : TEXT("text")], AboutCtx(Id)));
					Report.Append(SaidOf[Id]);
					continue;
				}
				Pn.Health += 1;
				const bool bSick = Pn.Kind == TEXT("sick");
				if (Pn.Health >= 3)
				{
					if (Id == TEXT("player")) { Over = TEXT("killed"); EndFail(); return; }
					Report.Append(SayLine(Deaths++ ? TEXT("alsoDead") : bSick ? TEXT("diedFever") : TEXT("diedWound"), AboutCtx(Id)));
					if (bSick) { Fever += 1; }
					Kill(Id, FString::Printf(TEXT("Died of %s at %s, day %d."), bSick ? TEXT("fever") : TEXT("an untreated wound"), *PlaceName(), Day), nullptr);
				}
				else
				{
					SaidOf.Add(Id, SayLine(Id == TEXT("player") ? TEXT("worseYou") : TEXT("worse"), AboutCtx(Id)));
					Report.Append(SaidOf[Id]);
				}
			}
		}
		// 3. tiredness: cleared by sleep, kept by anyone who stood watch or lost the night
		for (const FString& Id : Everyone())
		{
			FWRPerson& Pn = P(Id);
			Pn.bTired = Pn.bTiredNight || bAlarm || Guards.Contains(Id);
			Pn.bTiredNight = false;
			Pn.bAwake = false;
		}
		// 4. mutiny, then desertion
		if (Mutinous())
		{
			// never without a warning, and a whole day to do something about it
			if (MutinyDay && Day > MutinyDay) { Over = TEXT("abandoned"); EndFail(); return; }
			if (!MutinyDay) { MutinyDay = Day; Report.Append(Say(R[TEXT("mutinyWarning")], AboutCtx())); }
		}
		if (Morale <= C[TEXT("morale")][TEXT("desertAt")].I())
		{
			const TArray<FString> Low = Resolve(TEXT("lowBond"), FWRCtx());
			if (Low.Num() && !Book.Contains(Low[0]) && P(Low[0]).Bond <= C[TEXT("bond")][TEXT("desertAt")].I())
			{
				const FString Id = Low[0];
				for (const FString& L : SaidOf.FindRef(Id)) { Report.RemoveSingle(L); } // nobody is worse this morning and gone in the next line
				Report.Append(Say(R[TEXT("desertion")][TEXT("text")], AboutCtx(Id)));
				Gone(Id, Fmt(R[TEXT("desertion")][TEXT("line")].S(), FWRCtx()), nullptr);
				int32& Food = Res.FindOrAdd(TEXT("food")); Food = FMath::Max(0, Food - 2);
				int32& Water = Res.FindOrAdd(TEXT("water")); Water = FMath::Max(0, Water - 1);
			}
		}
	}
	if (Day > 1 && HoldOn()) { Report.Append(HoldDawn()); }
	Guards.Reset(); Watch = 0; bWatchSet = false; bRestNight = false; Camp.Reset(); Flags.Remove(TEXT("hosted")); LastStopEvent.Reset(); SideN = 0; bAlarm = false; Ahead.Reset(); bPassed = bLooked = false;

	// 5. weather for the day
	{
		TArray<double> Ws;
		for (const FWRJ& W : C[TEXT("weather")].Arr) { Ws.Add(W[TEXT("w")].N()); }
		Weather = C[TEXT("weather")][Weighted(Ws)][TEXT("id")].S();
		if (!NextWeather.IsEmpty()) { Weather = NextWeather; NextWeather.Reset(); } // the snow globe has shown it
	}
	const auto After = [this](const TArray<FString>& Said)
	{
		RecentDead.Reset();
		if (!Over.IsEmpty()) { EndFail(); return; }
		if (Day > D->Config[TEXT("days")].I()) { FinalLeg(Said); } else { Morning(Said); }
	};
	// 6. the last resort
	if (RecentDead.Num() && Res.FindRef(TEXT("food")) == 0 && Comps().Num() >= 1)
	{
		const FString Dead = RecentDead.Last();
		FWRCtx Extra;
		Extra.DeadName = Dead;
		int32 Space = INDEX_NONE;
		Extra.Dead = Dead.FindChar(' ', Space) ? Dead.Left(Space) : Dead;
		RunEvent(Event(TEXT("x_last_resort")), Extra, [After]() { After(TArray<FString>()); }, Report); // the report was read before it
		return;
	}
	After(Report);
}

// ================================================================== MORNING

FString UWRGame::ConditionOf(const FWRPerson& Pn) const
{
	TArray<FString> Bits;
	if (Pn.Health) { Bits.Add(Pn.Health == 2 ? TEXT("critical") : (Pn.Kind == TEXT("sick") ? TEXT("sick") : TEXT("hurt"))); }
	if (Pn.Hunger >= D->Config[TEXT("rations")][TEXT("weakAt")].I()) { Bits.Add(TEXT("weak with hunger")); }
	else if (Pn.Hunger >= 2) { Bits.Add(TEXT("hungry")); }
	if (Pn.bTired) { Bits.Add(TEXT("worn out")); }
	return Bits.Num() ? FString::Join(Bits, TEXT(", ")) : FString(TEXT("fine"));
}

FString UWRGame::StatusLine() const
{
	TArray<FString> Parts;
	for (const FString& Id : Everyone())
	{
		const FWRPerson& Pn = P(Id);
		Parts.Add((Id == TEXT("player") ? FString(TEXT("You")) : Pn.Short) + TEXT(": ") + ConditionOf(Pn));
	}
	return FString::Join(Parts, WR_DOT);
}

void UWRGame::Morning(const TArray<FString>& Report)
{
	if (Offer.Num()) { OfferFind([this, Report]() { Morning(Report); }); return; }
	const FWRJ& C = D->Config;
	Phase = TEXT("morning");
	const FWRJ& W = Cfg(TEXT("weather"), Weather);
	TArray<FString> Paras = Report;
	Paras.Append(SayLine(TEXT("weather"), AboutCtx(FString(), { { TEXT("what"), W[TEXT("label")].S() } })));
	Paras.Add(StatusLine());

	FWRScreen S = Scene(FString::Printf(TEXT("Day %d: morning"), Day), TEXT("car_interior"), Paras);
	if (Res.FindRef(TEXT("med")) > 0)
	{
		for (const FString& Id : Everyone())
		{
			if (P(Id).Health >= 1)
			{
				S.Choices.Add(Choice(TEXT("treat_") + Id, FString::Printf(TEXT("Treat %s (1 medicine)"), Id == TEXT("player") ? TEXT("yourself") : *P(Id).Short)));
			}
		}
	}
	const int32 Cost = !HasSkill(TEXT("mechanic")).IsEmpty() ? C[TEXT("car")][TEXT("mechanicRepairScrap")].I() : C[TEXT("car")][TEXT("repairScrap")].I();
	if (CarCond < C[TEXT("car")][TEXT("maxCondition")].I() && Res.FindRef(TEXT("scrap")) >= Cost)
	{
		S.Choices.Add(Choice(TEXT("repair"), FString::Printf(TEXT("Repair the car (%d scrap)"), Cost)));
	}
	if (HoldOn()) { Finds(true, S); }
	S.Choices.Add(Choice(TEXT("rations"), TEXT("Hand out the rations")));
	Show(S, [this, Cost](const FWRInput& In)
	{
		if (In.Id == TEXT("rations")) { Rations(TArray<FString>()); return; }
		if (UseFind(In.Id, [this](const TArray<FString>& Lines) { Morning(Lines); })) { return; }
		if (In.Id == TEXT("repair"))
		{
			Res.FindOrAdd(TEXT("scrap")) -= Cost;
			CarCond += 1;
			Morning(SayLine(TEXT("repaired"), AboutCtx()));
			return;
		}
		Treat(In.Id.Mid(6));
		Morning(TArray<FString>());
	});
}

void UWRGame::Treat(const FString& Id)
{
	FWRPerson& Pn = P(Id);
	Res.FindOrAdd(TEXT("med")) -= 1;
	Pn.Health = !HasSkill(TEXT("medic")).IsEmpty() ? 0 : Pn.Health - 1;
	if (Id != TEXT("player")) { Pn.Bond = FMath::Min(D->Config[TEXT("bond")][TEXT("max")].I(), Pn.Bond + 1); }
}

void UWRGame::RationCost(const TMap<FString, FString>& Levels, int32& OutFood, int32& OutWater) const
{
	const FWRJ& C = D->Config[TEXT("rations")];
	int32 Food = 0, Water = 0;
	for (const FString& Id : Everyone())
	{
		const FString* LevelId = Levels.Find(Id);
		const FWRJ& L = C[TEXT("levels")].FindId(LevelId ? *LevelId : FString(TEXT("none")));
		Food += L[TEXT("food")].I();
		Water += L[TEXT("water")].I();
		if (L[TEXT("id")].S() != TEXT("none") && P(Id).Flaw == TEXT("glutton")) { Food += 1; }
	}
	if (!HasSkill(TEXT("cook")).IsEmpty()) { Food = FMath::Max(0, Food - 2); }
	OutFood = Food; OutWater = Water;
}

// nobody starves without a warning on the morning it is decided
TArray<FString> UWRGame::Starving()
{
	const FWRJ& C = D->Config[TEXT("rations")];
	TArray<FString> Out;
	TMap<FString, int32> Asked;
	for (const FString& Id : Everyone())
	{
		// the levels go from the most food to the least: the last one that keeps them alive is what they need
		FString Need;
		for (const FWRJ& L : C[TEXT("levels")].Arr) { if (P(Id).Hunger + L[TEXT("hunger")].I() < C[TEXT("deathAt")].I()) { Need = L[TEXT("id")].S(); } }
		if (Need.IsEmpty() || Need == TEXT("none")) { continue; }
		// the first says it in full, whoever needs the same answers in a few words
		const int32 N = ++Asked.FindOrAdd(Need);
		const FWRJ& Too = C[TEXT("warn")][TEXT("too")];
		Out.Append(Say(N > 1 ? Too[FMath::Min(N - 2, Too.Len() - 1)] : C[TEXT("warn")][Id == TEXT("player") ? Need + TEXT("Player") : Need], AboutCtx(Id)));
	}
	// a share takes water as well as food
	if (Res.FindRef(TEXT("food")) > 0 && Res.FindRef(TEXT("water")) < Everyone().Num()) { Out.Append(Say(Turn(TEXT("waterShort"), D->Config[TEXT("lines")][TEXT("waterShort")]), AboutCtx())); }
	return Out;
}

void UWRGame::Rations(const TArray<FString>& Error)
{
	const FWRJ& C = D->Config[TEXT("rations")];
	FWRScreen S;
	S.Type = EWRScreenType::Ration;
	S.Title = FString::Printf(TEXT("Day %d: rations"), Day);
	S.Stage = TEXT("car_interior");
	S.Paras.Append(Say(C[TEXT("notes")], AboutCtx()));
	S.Paras.Append(Starving());
	S.Paras.Append(Error);
	for (const FString& Id : Everyone())
	{
		FWRRationPerson Rp;
		Rp.Id = Id; Rp.Name = Id == TEXT("player") ? FString(TEXT("You")) : P(Id).Short; Rp.Hunger = P(Id).Hunger;
		S.People.Add(Rp);
	}
	for (const FWRJ& L : C[TEXT("levels")].Arr)
	{
		FWRRationLevel Rl;
		Rl.Id = L[TEXT("id")].S(); Rl.Label = L[TEXT("label")].S(); Rl.Food = L[TEXT("food")].I(); Rl.Water = L[TEXT("water")].I(); Rl.Hunger = L[TEXT("hunger")].I();
		S.Levels.Add(Rl);
	}
	S.StockFood = Res.FindRef(TEXT("food"));
	S.StockWater = Res.FindRef(TEXT("water"));

	Show(S, [this](const FWRInput& In)
	{
		const FWRJ& Cfg0 = D->Config;
		const FWRJ& Rc = Cfg0[TEXT("rations")];
		const TArray<FWRJ>& LevelsJ = Rc[TEXT("levels")].Arr;
		auto LevelOf = [&](const FString& Id) -> FString { const FString* L = In.Levels.Find(Id); return L ? *L : FString(TEXT("none")); };
		auto Rank = [&](const FString& LevelId) -> int32
		{
			int32 Index = INDEX_NONE;
			for (int32 i = 0; i < LevelsJ.Num(); ++i) { if (LevelsJ[i][TEXT("id")].S() == LevelId) { Index = i; break; } }
			return LevelsJ.Num() - Index;
		};

		int32 CostFood = 0, CostWater = 0;
		RationCost(In.Levels, CostFood, CostWater);
		int32& Food = Res.FindOrAdd(TEXT("food"));
		int32& Water = Res.FindOrAdd(TEXT("water"));
		if (CostFood > Food || CostWater > Water)
		{
			Rations(SayLine(TEXT("tooMuch"), AboutCtx(FString(), { { TEXT("food"), FString::FromInt(CostFood) }, { TEXT("water"), FString::FromInt(CostWater) },
				{ TEXT("haveFood"), FString::FromInt(Food) }, { TEXT("haveWater"), FString::FromInt(Water) } })));
			return;
		}
		Food -= CostFood; Water -= CostWater;

		const TArray<FString> Ids = Everyone();
		int32 Best = MIN_int32;
		for (const FString& Id : Ids) { Best = FMath::Max(Best, Rank(LevelOf(Id))); }
		const int32 BondMin = Cfg0[TEXT("bond")][TEXT("min")].I(), BondMax = Cfg0[TEXT("bond")][TEXT("max")].I();
		TArray<FString> Notes, Less;
		for (const FString& Id : Ids)
		{
			FWRPerson& Pn = P(Id);
			const FWRJ& L = Rc[TEXT("levels")].FindId(LevelOf(Id));
			const FString& Lid = L[TEXT("id")].S();
			const bool bGives = HoldOn() && Id == HoldJ()[TEXT("power")][TEXT("meal")].S() && Lid == TEXT("half") && Ids.Num() > 2; // she gives some of hers away, and does not say so
			Pn.Hunger = FMath::Max(0, Pn.Hunger + L[TEXT("hunger")].I() + (bGives ? 1 : 0));
			if (Lid != TEXT("none")) { Pn.Flags.Add(TEXT("ateOn"), Day); }
			if (Id == TEXT("player")) { continue; }
			if (Rank(Lid) < Best)
			{
				Pn.Bond = FMath::Max(BondMin, Pn.Bond - 1);
				Pn.Flags.FindOrAdd(TEXT("fedLess")) += 1;
				Less.Add(Id);
			}
			if (Lid == TEXT("none")) { Pn.Flags.FindOrAdd(TEXT("wentHungry")) += 1; }
			if (Pn.Flags.FindRef(TEXT("promised")))
			{
				Pn.Flags.Remove(TEXT("promised"));
				if (Lid == TEXT("full"))
				{
					Pn.Flags.Add(TEXT("keptPromise"), 1);
					Pn.Bond = FMath::Min(BondMax, Pn.Bond + 1);
					Notes.Append(SayLine(TEXT("promiseKept"), AboutCtx(Id)));
				}
				else
				{
					Pn.Flags.Add(TEXT("brokenPromise"), 1);
					Pn.Bond = FMath::Max(BondMin, Pn.Bond - 2);
					Notes.Append(SayLine(TEXT("promiseBroken"), AboutCtx(Id)));
				}
			}
		}
		if (!Pw(TEXT("meal")).IsEmpty() && Comps().Num() > 1 && LevelOf(TEXT("player")) != TEXT("none") && !Ids.ContainsByPredicate([&](const FString& Id) { return LevelOf(Id) != LevelOf(TEXT("player")); }))
		{
			// the same for everybody, and hot
			for (const FString& Id : Comps()) { P(Id).Flags.Add(TEXT("meal"), Day); }
			if (!bMealSaid) { bMealSaid = true; Notes.Append(Say(HoldJ()[TEXT("meal")], AboutCtx(HoldJ()[TEXT("power")][TEXT("meal")].S()))); }
		}
		if (Less.Num())
		{
			// one of them says it
			TArray<FString> First = Less.Num() > 1 ? Say(Turn(TEXT("fedLessMore"), Cfg0[TEXT("lines")][TEXT("fedLessMore")]), AboutCtx(Less[0])) : SayLine(TEXT("fedLess"), AboutCtx(Less[0]));
			First.Append(Notes);
			Notes = First;
		}
		const TArray<FString> Cs = Comps();
		bool bAllMore = Cs.Num() > 0;
		const int32 PlayerRank = Rank(LevelOf(TEXT("player")));
		for (const FString& Id : Cs) { if (!(Rank(LevelOf(Id)) > PlayerRank)) { bAllMore = false; break; } }
		if (bAllMore)
		{
			Morale = FMath::Min(Cfg0[TEXT("morale")][TEXT("max")].I(), Morale + 1);
			Notes.Append(SayLine(TEXT("leastShare"), AboutCtx()));
		}
		if (!HasSkill(TEXT("cook")).IsEmpty() && CostFood > 0) { Notes.Append(Say(Turn(TEXT("cook"), Cfg0[TEXT("rules")][TEXT("cook")][TEXT("text")]), AboutCtx(HasSkill(TEXT("cook"))))); }
		Road(Notes);
	});
}

// ================================================================== ROAD

int32 UWRGame::LegCost(const FWRJ& N) const
{
	const FWRJ& C = D->Config;
	const FWRJ& W = Cfg(TEXT("weather"), Weather);
	return N[TEXT("fuel")].I() + (*Car)[TEXT("fuelMod")].I() + (StormProof() ? 0 : W[TEXT("fuel")].I())
		+ (CarCond <= C[TEXT("car")][TEXT("limpAt")].I() ? C[TEXT("car")][TEXT("limpFuel")].I() : 0);
}

// ---------- hours until the harbor freezes (config.json, clock) and stops you see before you know what they are (unknown)
bool UWRGame::ClockOn() const { return D.IsValid() && D->Config[TEXT("clock")][TEXT("on")].Truthy(); }
bool UWRGame::UnknownOn() const { return D.IsValid() && D->Config[TEXT("unknown")][TEXT("on")].Truthy(); }
FString UWRGame::PlaceName() const { return (bPassed && Side.IsNull() ? FString(TEXT("the roadside past ")) : FString()) + NodeJ()[TEXT("name")].S(); }
int32 UWRGame::LegHours(const FWRJ& N) const
{
	const FWRJ& C = D->Config[TEXT("clock")];
	const int32 H = (N[TEXT("type")].S() == TEXT("goal") ? C[TEXT("last")].I() : C[TEXT("drive")].I() + N[TEXT("fuel")].I()) + (Through() ? 0 : C[TEXT("weather")][*Weather].I());
	return HoldOn() && VaneDay == Day ? FMath::Max(1, H - HoldJ()[TEXT("vane")][TEXT("hours")].I()) : H;
}
// what the rest of the way takes at the least: today's road unless it is behind you, tonight, the days after, and the last leg
int32 UWRGame::NeedHours() const
{
	const FWRJ& C = D->Config[TEXT("clock")];
	const int32 DaysLeft = D->Config[TEXT("days")].I() - Day + 1;
	const FString& Goal = D->Map[TEXT("goal")].S();
	if (DaysLeft <= 0) { return Node == Goal ? 0 : LegHours(NodeJ(Goal)); }
	const bool bDriven = NodeJ()[TEXT("day")].I() == Day;
	return DaysLeft * C[TEXT("night")].I() + (DaysLeft - (bDriven ? 1 : 0)) * (C[TEXT("drive")].I() + 2) + (bDriven ? 0 : C[TEXT("weather")][*Weather].I())
		+ C[TEXT("last")].I() - EarlyHours();
}
TArray<FString> UWRGame::HoursLine() const
{
	if (!ClockOn()) { return TArray<FString>(); }
	const int32 Need = NeedHours();
	return SayLine(*HoursKey(Hours <= 0 ? TEXT("hoursLate") : Need > Hours ? TEXT("hoursShort") : TEXT("hours")),
		AboutCtx(FString(), { { TEXT("hours"), FString::FromInt(Hours) }, { TEXT("need"), FString::FromInt(Need) } }));
}
// the harbor on the radio: how far the ice has come, each report once
TArray<FString> UWRGame::IceReport()
{
	if (!ClockOn() || !Dest.IsEmpty()) { return TArray<FString>(); }
	const FWRJ& Ice = D->Config[TEXT("clock")][TEXT("ice")];
	int32 N = IceSaid;
	while (N < Ice.Arr.Num() && Hours < Ice[N][TEXT("under")].I()) { ++N; }
	if (N == IceSaid) { return TArray<FString>(); }
	IceSaid = N;
	return Say(Ice[N - 1][TEXT("text")], AboutCtx());
}
// you see which kind of road it is, not what stands on it
FString UWRGame::RoadLabel(const FWRJ& N) const
{
	const FString& Type = N[TEXT("type")].S();
	if (!UnknownOn()) { return FString::Printf(TEXT("%s (%s)"), *N[TEXT("name")].S(), *Type); }
	const FWRJ& U = D->Config[TEXT("unknown")];
	FString Out = U[TEXT("roads")][*Type].S();
	for (const FWRJ& E : MapEdges.Arr)
	{
		if (E[0].S() != Node || E[1].S() == N[TEXT("id")].S()) { continue; }
		const FWRJ& Twin = NodeJ(E[1].S());
		if (Twin[TEXT("type")].S() == Type) { Out += U[N[TEXT("y")].N() < Twin[TEXT("y")].N() ? TEXT("north") : TEXT("south")].S(); break; }
	}
	return Out;
}
void UWRGame::Road(const TArray<FString>& InParas)
{
	Phase = TEXT("road");
	if (!bForked && Day == D->Places[TEXT("day")].I()) { Fork(InParas); return; }
	TArray<FString> Paras = InParas;
	Paras.Append(HearOf());
	Paras.Append(IceReport());
	CloseRoad(Paras);
	const int32 Fuel = Res.FindRef(TEXT("fuel"));
	Paras.Append(SayLine(TEXT("whereNext"), AboutCtx(FString(), { { TEXT("fuel"), FString::FromInt(Fuel) } })));
	Paras.Append(HoursLine());
	FWRScreen S = Scene(FString::Printf(TEXT("Day %d: the road"), Day), TEXT("car_interior"), Paras);
	S.bMap = true;
	for (const FWRJ& E : MapEdges.Arr)
	{
		if (E[0].S() != Node) { continue; }
		const FWRJ& N = NodeJ(E[1].S());
		const int32 Cost = LegCost(N);
		const bool bShut = ClosedRoad == N[TEXT("id")].S();
		const FString Hint = ((Flags.Contains(TEXT("radio")) ? N[TEXT("hint")].S() : FString())
			+ (Cost > Fuel ? TEXT(" You do not have the fuel to get there.") : TEXT("")) + (bShut ? ClosedHint() : FString())).TrimStartAndEnd();
		S.Choices.Add(Choice(N[TEXT("id")].S(), FString::Printf(TEXT("%s: %d fuel%s"), *RoadLabel(N), Cost, ClockOn() ? *(TEXT(", ") + HoursText(LegHours(N))) : TEXT("")), Hint, bShut && !Through()));
	}
	if (HoldOn()) { Byways(S); Fetchable(S); OldRoad(S); }
	Show(S, [this](const FWRInput& In)
	{
		if (In.Id == TEXT("old_road")) { TakeOldRoad(); return; }
		if (In.Id.StartsWith(TEXT("fetch_"))) { Fetch(In.Id.Mid(6)); return; }
		if (In.Id.StartsWith(TEXT("army_")) || In.Id.StartsWith(TEXT("ice_"))) { Byway(In.Id); return; }
		if (!UseFind(In.Id, [this](const TArray<FString>& Lines) { Road(Lines); })) { Travel(&NodeJ(In.Id)); }
	});
}

// Shown, Took: what was said it would cost, when that is not what the road itself costs
void UWRGame::Travel(const FWRJ* N, int32 Shown, int32 Took)
{
	const int32 Cost = Shown < 0 ? LegCost(*N) : Shown;
	const bool bByway = Took >= 0;
	const int32 Long = bByway ? Took : LegHours(*N);
	FThen Go = [this, N, Cost, Long, bByway]()
	{
		if (!Over.IsEmpty()) { EndFail(); return; }
		int32& Fuel = Res.FindOrAdd(TEXT("fuel"));
		Fuel = FMath::Max(0, Fuel - Cost);
		Hours -= Long;
		TArray<FString> Paras = Say(Turn(*(TEXT("weather_") + Weather), Cfg(TEXT("weather"), Weather)[TEXT("drive")]), AboutCtx());
		const FString Wheel = Pw(TEXT("drive"));
		if (!bByway && ChartDay != Day && Stormy() && !(*Car)[TEXT("weatherProof")].Truthy() && !Wheel.IsEmpty())
		{
			FWRPerson& Pn = P(Wheel);
			Pn.bTired = true; Pn.bTiredNight = true;
			Pn.Flags.Add(TEXT("stormDrive"), Day);
			Paras.Append(Say(HoldJ()[TEXT("drive")], AboutCtx(Wheel)));
		}
		if (P(TEXT("player")).bTired && Rand() < 0.25)
		{
			CarCond = FMath::Max(0, CarCond - 1);
			Paras.Append(SayLine(TEXT("drift"), AboutCtx()));
		}
		Node = (*N)[TEXT("id")].S();
		Visited.AddUnique(Node);
		if ((*N)[TEXT("type")].S() == TEXT("goal"))
		{
			if (ClockOn() && Hours < 0)
			{
				if (Dest.IsEmpty()) { Over = TEXT("too_late"); EndFail(); return; }
				const FWRJ& Late = D->Places[TEXT("late")]; // the road is shut: you get there, and it costs you
				Paras.Append(Say(Late[TEXT("text")], AboutCtx()));
				ApplyFx(Late[TEXT("fx")], FWRCtx());
			}
			RunEvent(Event(Dest.IsEmpty() ? FString(TEXT("x_narrows")) : Way(Dest)[TEXT("start")].S()), FWRCtx(), [this]() { if (!Over.IsEmpty()) { EndFail(); } else if (!Dest.IsEmpty()) { EndPlace(); } else { EndArrival(); } }, Paras);
			return;
		}
		const FWRJ* Ev = DrawEvent(TEXT("road"));
		FThen Then = [this]() { if (!Over.IsEmpty()) { EndFail(); } else { Approach(); } };
		if (Ev) { RunEvent(Ev, FWRCtx(), Then, Paras); }
		else { Cont(Scene(TEXT("The road"), TEXT("car_interior"), Paras), Then); }
	};
	if (Res.FindRef(TEXT("fuel")) < Cost)
	{
		PendingCost = Cost;
		RunEvent(Event(TEXT("x_empty_tank")), FWRCtx(), Go, TArray<FString>());
		return;
	}
	Go();
}

bool UWRGame::IsLastLeg() const
{
	return Day > D->Config[TEXT("days")].I() || Node == D->Map[TEXT("goal")].S();
}

void UWRGame::FinalLeg(const TArray<FString>& Report)
{
	Phase = TEXT("road");
	const FWRJ* N = &NodeJ(D->Map[TEXT("goal")].S());
	TArray<FString> Paras = Report;
	if (!Dest.IsEmpty()) { Paras.Append(Say(Way(Dest)[TEXT("lastLeg")], AboutCtx())); }
	else { Paras.Append(SayLine(Res.FindRef(TEXT("food")) > 0 ? TEXT("lastLeg") : TEXT("lastLegEmpty"), AboutCtx(FString(), { { TEXT("goal"), (*N)[TEXT("name")].S() } }))); }
	Paras.Append(SayLine(TEXT("lastLegFuel"), AboutCtx(FString(), { { TEXT("fuel"), FString::FromInt(Res.FindRef(TEXT("fuel"))) }, { TEXT("cost"), FString::FromInt(LegCost(*N)) } })));
	const int32 Need = LegHours(*N), Cost = LegCost(*N);
	const int32 Saves = D->Config[TEXT("clock")][TEXT("push")][TEXT("hours")].I(), Harm = D->Config[TEXT("clock")][TEXT("push")][TEXT("car")].I();
	const bool bLost = Hours + Saves < Need; // not even flat out
	if (ClockOn())
	{
		Paras.Append(SayLine(*HoursKey(bLost ? TEXT("hoursLate") : TEXT("lastLegHours")), AboutCtx(FString(), { { TEXT("hours"), FString::FromInt(Hours) }, { TEXT("need"), FString::FromInt(Need) } })));
	}
	if (!ClockOn() || Hours >= Need)
	{
		Cont(Scene(TEXT("The last leg"), TEXT("car_interior"), Paras), [this, N]() { Travel(N); }, TEXT("Drive"));
		return;
	}
	// too slow by an hour or two: the car can still pay for it
	FWRScreen S = Scene(TEXT("The last leg"), TEXT("car_interior"), Paras);
	S.Choices.Add(Choice(TEXT("push"), TEXT("Drive it flat out: saves ") + HoursText(Saves), bLost ? TEXT("Even flat out, you would be too late.") : CarCond >= Harm ? (Dest.IsEmpty() ? TEXT("The car takes damage, and there is a bridge ahead.") : TEXT("The car takes damage.")) : TEXT("The car would not survive it."), bLost || CarCond < Harm));
	S.Choices.Add(Choice(TEXT("drive"), TEXT("Drive"), Dest.IsEmpty() ? TEXT("You will be too late.") : TEXT("The road will be shut. You would have to dig your way through.")));
	Show(S, [this, N, Saves, Harm, Cost](const FWRInput& In)
	{
		if (In.Id == TEXT("push")) { Hours += Saves; CarCond -= Harm; }
		Travel(N, Cost); // the damage comes on the way: the fuel is what was said
	});
}

// ================================================================== EVENTS

const FWRJ* UWRGame::Event(const FString& Id) const
{
	const FWRJ& E = FindEvent(Id);
	return E.IsNull() ? nullptr : &E;
}

/** How much of its weight an event keeps after recent runs showed it, and more if it leads to an ending nobody has seen yet. What answers something you did in this run is never held back. */
double UWRGame::FreshOf(const FWRJ& E) const
{
	const FWRJ& F = D->Config[TEXT("fresh")];
	if (!bRecent || E[TEXT("if")][TEXT("flag")].Truthy() || E[TEXT("if")][TEXT("leftBehind")].Truthy()) { return 1.0; }
	const FString& Id = E[TEXT("id")].S();
	double Lead = 1.0;
	for (const FString& Ending : F[TEXT("leads")][Id].Strings()) { if (!Recent.Found.Contains(Ending)) { Lead = F[TEXT("leadBoost")].N(); break; } }
	const int32* Ago = Recent.Ago.Find(Id);
	if (!Ago) { return F[TEXT("never")].N() * Lead; }
	const double K = *Ago < F[TEXT("after")].Len() ? F[TEXT("after")][*Ago].N() : 1.0;
	return (F[TEXT("core")].Includes(Id) ? FMath::Max(K, F[TEXT("coreAtLeast")].N()) : K) * Lead;
}

/** Some scenes play with the same idea: only so many of them in one run (config.json, alike). */
bool UWRGame::TooAlike(const FWRJ& E) const
{
	for (const FWRJ& G : D->Config[TEXT("alike")].Arr)
	{
		if (!G[TEXT("events")].Includes(E[TEXT("id")].S())) { continue; }
		int32 N = 0;
		for (const FString& Id : G[TEXT("events")].Strings()) { N += Seen.Contains(Id) ? 1 : 0; }
		if (N >= G[TEXT("most")].I()) { return true; }
	}
	return false;
}

const FWRJ* UWRGame::DrawEvent(const FString& Deck)
{
	TArray<const FWRJ*> Pool;
	for (const FWRJ* From : { &D->Events, static_cast<const FWRJ*>(&Built) })
	{
		for (const FWRJ& E : From->Arr) { if (E[TEXT("deck")].S() == Deck && IsOpen(TEXT("event"), E[TEXT("id")].S()) && Test(E[TEXT("if")], FWRCtx())) { Pool.Add(&E); } }
	}
	if (Deck == TEXT("night") && Day >= D->Config[TEXT("rules")][TEXT("lateNights")].I()) // the last nights are mostly for their own scenes, and for whatever answers something you did
	{
		TArray<const FWRJ*> Late;
		for (const FWRJ* E : Pool) { if ((*E)[TEXT("late")].Truthy() && !Seen.Contains((*E)[TEXT("id")].S())) { Late.Add(E); } }
		if (Late.Num() && Rand() < D->Config[TEXT("rules")][TEXT("lateChance")].N()) { Pool = Late; }
	}
	TArray<const FWRJ*> Fresh;
	for (const FWRJ* E : Pool) { if (!Seen.Contains((*E)[TEXT("id")].S()) && !TooAlike(*E)) { Fresh.Add(E); } }
	if (Fresh.Num()) { Pool = Fresh; }
	if (!Pool.Num()) { return nullptr; }
	const int32 Exposure = !Camp.IsEmpty() ? FMath::Max(0, FMath::Min(3, Cfg(TEXT("camps"), Camp)[TEXT("exposure")].I() + (bCandle ? 1 : 0)) - (Pw(TEXT("dark")).IsEmpty() ? 0 : 1)) : 0; // a candle in the window; somebody who sees in the dark picks the spot
	TArray<double> Ws;
	for (const FWRJ* EP : Pool)
	{
		const FWRJ& E = *EP;
		if (E[TEXT("meets")].S() == TEXT("guest")) { Ws.Add(D->Config[TEXT("guest")][TEXT("weight")].N()); continue; } // who it is was drawn at the start, with the last runs in mind
		double W = E[TEXT("weight")].N();
		if (E[TEXT("weightIfFlag")].Truthy() && Flags.Contains(E[TEXT("weightIfFlag")][0].S())) { W = E[TEXT("weightIfFlag")][1].N(); }
		if (E[TEXT("weightByExposure")].Truthy()) { W *= E[TEXT("weightByExposure")][Exposure].N(); }
		if (E[TEXT("markedBonus")].Truthy() && Flags.Contains(TEXT("marked"))) { W += E[TEXT("markedBonus")].N(); }
		if (E[TEXT("weightIfMoraleMax")].Truthy() && Morale <= E[TEXT("weightIfMoraleMax")][0].I()) { W = E[TEXT("weightIfMoraleMax")][1].N(); }
		Ws.Add(W * FreshOf(E));
	}
	return Pool[Weighted(Ws)];
}

FString UWRGame::Because(const FWRMark& M) const
{
	FWRCtx Ctx;
	Ctx.Line = M.Text;
	return Fmt(D->Config[TEXT("rules")][TEXT("because")].S(), Ctx).Replace(TEXT("{n}"), *FString::FromInt(M.Day), ESearchCase::CaseSensitive);
}

namespace
{
	// the staging note of an event or an outcome; without one, the words themselves say what is seen
	FString SeeOf(const FWRJ& E, const TArray<FString>& Paras)
	{
		const FWRJ& See = E[TEXT("see")];
		return !See.Truthy() ? FString::Join(Paras, TEXT(" ")) : (See.IsArr() ? FString::Join(See.Strings(), TEXT(" ")) : See.S());
	}
}

void UWRGame::RunEvent(const FWRJ* Ev, FWRCtx Extra, FThen Then, const TArray<FString>& Lead)
{
	if (!Ev) { Then(); return; }
	const FWRJ& E = *Ev;
	Seen.Add(E[TEXT("id")].S());
	const TArray<FString> Cs = Comps();
	FWRCtx Ctx = Extra;
	// who turns up depends on the newest mark this event answers; "because" reminds the player what it was
	FString Why;
	FString Also; // what else there is to see because of it
	const FWRJ* Opener = nullptr;
	if (E[TEXT("meets")].S() == TEXT("left")) { const TArray<FString> Can = CanReturn(); MetBehind = Can.Contains(Heard) ? Heard : Pick(Can); } // whoever you heard is the one who comes
	const TArray<FWRJ>& Answers = E[TEXT("answers")].Arr;
	auto AnswerTo = [&Answers](const FWRMark& M) { return Answers.FindByPredicate([&M](const FWRJ& A) { return A[TEXT("mark")].S() == M.Id; }); };
	for (int32 i = Marks.Num() - 1; i >= 0; --i)
	{
		const FWRJ* A = Marks[i].Came.IsEmpty() ? AnswerTo(Marks[i]) : nullptr;
		if (A && (*A)[TEXT("guest")].Truthy() && (GuestId().IsEmpty() || MetBehind != GuestId())) { A = nullptr; } // said by the one you met on the road, and nobody else
		if (!A || ((*A)[TEXT("chance")].Truthy() && Rand() >= (*A)[TEXT("chance")].N())) { continue; } // some of them only sometimes
		Ctx.Mark = Marks[i].Id;
		Why = Because(Marks[i]);
		Opener = &(*A)[TEXT("text")];
		Also = (*A)[TEXT("see")].S();
		Ctx.Met = Ctx.Mark.StartsWith(TEXT("left"), ESearchCase::CaseSensitive) ? P(MetBehind).Name : (*A)[TEXT("met")].S();
		Ctx.Voice = (*A)[TEXT("voice")].S();
		Ctx.Friend = (*A)[TEXT("friend")].Truthy() ? &(*A)[TEXT("friend")] : nullptr;
		for (const FWRJ& Fl : (*A)[TEXT("flags")].Arr) { Flags.Add(Fl.S()); }
		break;
	}
	if (Answers.Num()) { MetMark = Ctx.Mark; }
	FString Far; // somebody you left who is heard, from wherever they are: they can speak and be named, but they are not here
	if (E[TEXT("hears")].S() == TEXT("left"))
	{
		const TArray<FString> Can = CanReturn();
		if (Can.Num()) { Far = Can.Contains(Heard) ? Heard : Pick(Can); P(Far).bAlive = true; ReturnOdds(Far); Ctx.bOdd = HoldOn() && P(Far).Hold <= 0; }
		Heard = Far; // always the same voice
	}
	else if (E[TEXT("meets")].S() == TEXT("left"))
	{
		Behind.Remove(MetBehind);
		const FString X = ClashWith(MetBehind);
		if (!X.IsEmpty()) { Opener = &CompJ(CompJ(X)[TEXT("refuses")].Includes(MetBehind) ? X : MetBehind)[TEXT("refuseText")]; }
		const FWRJ& O = D->Config[TEXT("over")];
		FWRPerson& Pn = P(MetBehind);
		Pn.bAlive = true;
		ReturnOdds(MetBehind);
		Ctx.bOdd = HoldOn() ? Pn.Hold <= 0 : Mulberry(SnowState) < O[LeftOver == MetBehind ? TEXT("returnedOdd") : TEXT("humanSign")].N();
		bMetOdd = Ctx.bOdd;
		if (Ctx.bOdd) { Pn.Flags.FindOrAdd(TEXT("signs")) += 1; }
	}
	Ctx.Left = E[TEXT("hears")].Truthy() ? Far : MetBehind;
	if (E[TEXT("meets")].S() == TEXT("guest")) { Ctx.Left = Ctx.Own = GuestId(); P(Ctx.Left).Flags.Add(TEXT("met"), Day); }
	// at a stop, the ones who got out do the talking; whoever stayed in the car only if there is nobody else
	const bool bStop = E[TEXT("deck")].S() == TEXT("stop") || E[TEXT("deck")].S() == TEXT("twist");
	auto OnSite = [bStop, &Ctx](const TArray<FString>& L)
	{
		TArray<FString> R;
		if (bStop) { for (const FString& Id : L) { if (Ctx.Scav.Contains(Id)) { R.Add(Id); } } }
		return R.Num() ? R : L;
	};
	Ctx.Random = Cs.Num() ? Pick(OnSite(Cs)) : FString(TEXT("player"));
	if (Ctx.Actor.IsEmpty())
	{
		FString A;
		if (E[TEXT("actor")].Truthy())
		{
			const TArray<FString> R = Resolve(E[TEXT("actor")].S(), Ctx);
			if (R.Num()) { A = R[0]; }
		}
		if (A.IsEmpty() && Ctx.Scav.Num()) { A = Ctx.Scav[0]; }
		if (A.IsEmpty()) { A = Ctx.Random; }
		Ctx.Actor = A;
	}
	if (E[TEXT("actor")].S() == TEXT("secret"))
	{
		Ctx.Secret = &CompJ(Ctx.Actor)[TEXT("secret")];
		P(Ctx.Actor).Flags.Add(TEXT("known"), 1);
	}
	TArray<FString> Others;
	for (const FString& Id : Cs) { if (Id != Ctx.Actor) { Others.Add(Id); } }
	if (E[TEXT("other")].S() == TEXT("asleep"))
	{
		TArray<FString> Asleep;
		for (const FString& Id : Others) { if (!P(Id).bAwake) { Asleep.Add(Id); } }
		if (Asleep.Num()) { Others = Asleep; }
	}
	Ctx.Other = Others.Num() ? Pick(OnSite(Others)) : FString();

	auto SkillLabel = [this](const FWRJ& R) -> FString
	{
		const FString& S = R[TEXT("scavSkill")].Truthy() ? R[TEXT("scavSkill")].S() : R[TEXT("skill")].S();
		return S.IsEmpty() ? FString() : FString::Printf(TEXT("[%s] "), *Cfg(TEXT("skills"), S)[TEXT("label")].S());
	};

	TArray<FString> Paras = Lead;
	Paras.Append(Say(E[TEXT("text")], Ctx));
	if (Opener) { Paras.Append(Say(*Opener, Ctx)); }
	FWRScreen S = Scene(E[TEXT("title")].S(), E[TEXT("stage")].S(), Paras);
	S.LeadParas = Lead.Num();
	S.See = Fmt(SeeOf(E, Paras), Ctx);
	S.Lead = Ctx.Actor;
	if (!Also.IsEmpty()) { S.See += TEXT(" ") + Fmt(Also, Ctx); }
	S.Because = Why;
	for (const FWRJ& Ch : E[TEXT("choices")].Arr)
	{
		const FWRJ& R = Ch[TEXT("requires")];
		const bool bOk = Test(R, Ctx);
		if (!bOk && Ch[TEXT("hideIfLocked")].Truthy()) { continue; }
		FWRCtx LabelCtx = Ctx;
		if (Ch[TEXT("actor")].Truthy())
		{
			const TArray<FString> A = Resolve(Ch[TEXT("actor")].S(), Ctx);
			if (A.Num()) { LabelCtx.Actor = A[0]; }
		}
		const FWRJ& HintJ = Ch[TEXT("hint")];
		FString Hint = !bOk ? FString() : (HintJ.IsArr() || HintJ.IsObj() ? SayText(HintJ, LabelCtx) : HintJ.S());
		if (!bOk)
		{
			if (R[TEXT("scavSkill")].Truthy()) { Hint = FString::Printf(TEXT("Needs a %s among the scavengers."), *Cfg(TEXT("skills"), R[TEXT("scavSkill")].S())[TEXT("label")].S()); }
			else if (R[TEXT("skill")].Truthy()) { Hint = FString::Printf(TEXT("Needs a %s."), *Cfg(TEXT("skills"), R[TEXT("skill")].S())[TEXT("label")].S()); }
			else if (R[TEXT("item")].Truthy()) { Hint = FString::Printf(TEXT("Needs: %s."), *Cfg(TEXT("items"), R[TEXT("item")].S())[TEXT("label")].S()); }
			else if (R[TEXT("minWatch")].Truthy()) { Hint = TEXT("Nobody was awake on watch."); }
			else if (R[TEXT("minCompanions")].Truthy()) { Hint = TEXT("There is nobody to send."); }
			else if (R[TEXT("freeSeat")].Truthy()) { Hint = TEXT("Every seat is taken."); }
			const FWRJ& RR = R[TEXT("res")];
			if (RR.Truthy() && !TestRes(RR))
			{
				TArray<FString> Bits;
				for (int32 i = 0; i < RR.Keys.Num(); ++i)
				{
					Bits.Add(FString::Printf(TEXT("%d %s"), RR.Vals[i].I(), *Cfg(TEXT("resources"), RR.Keys[i])[TEXT("label")].S().ToLower()));
				}
				Hint = (Hint + TEXT(" Needs ") + FString::Join(Bits, TEXT(" and ")) + TEXT(".")).TrimStartAndEnd();
			}
		}
		S.Choices.Add(Choice(Ch[TEXT("id")].S(), SkillLabel(R) + (Ch[TEXT("label")].IsArr() ? SayText(Ch[TEXT("label")], LabelCtx) : Fmt(Ch[TEXT("label")].S(), LabelCtx)), Hint, !bOk));
	}

	const bool bWhy = !Why.IsEmpty();
	Show(S, [this, Ev, Ctx, Cs, bWhy, Then](const FWRInput& In)
	{
		const FWRJ& E2 = *Ev;
		const FWRJ& Ch = E2[TEXT("choices")].FindId(In.Id);
		FWRCtx CCtx = Ctx;
		const FWRJ& R = Ch[TEXT("requires")];
		if (Ch[TEXT("actor")].Truthy())
		{
			const TArray<FString> A = Resolve(Ch[TEXT("actor")].S(), Ctx);
			CCtx.Actor = A.Num() ? A[0] : Ctx.Actor;
		}
		else if (R[TEXT("scavSkill")].Truthy()) { CCtx.Actor = HasSkill(R[TEXT("scavSkill")].S(), &Ctx.Scav); }
		else if (R[TEXT("skill")].Truthy() && !Ch[TEXT("keepActor")].Truthy()) { CCtx.Actor = HasSkill(R[TEXT("skill")].S()); }

		TArray<const FWRJ*> Pool;
		for (const FWRJ& O : Ch[TEXT("outcomes")].Arr) { if (Test(O[TEXT("if")], CCtx)) { Pool.Add(&O); } }
		if (!Pool.Num()) { Pool.Add(&Ch[TEXT("outcomes")][0]); }
		TArray<double> Ws;
		// with one over in the car, the nights go wrong a little more often
		const bool bWorse = E2[TEXT("deck")].S() == TEXT("night") && OverAboard();
		for (const FWRJ* O : Pool)
		{
			const bool bHarm = bWorse && (*O)[TEXT("fx")].Arr.ContainsByPredicate([](const FWRJ& F) { const FString& Op = F[TEXT("op")].S(); return Op == TEXT("kill") || Op == TEXT("gone") || Op == TEXT("fail"); });
			Ws.Add(bHarm ? (*O)[TEXT("w")].N() * D->Config[TEXT("over")][TEXT("nights")].N() : (*O)[TEXT("w")].N());
		}
		const FWRJ& O = *Pool[Weighted(Ws)];
		if (O[TEXT("actor")].Truthy())
		{
			const TArray<FString> A = Resolve(O[TEXT("actor")].S(), CCtx);
			if (A.Num()) { CCtx.Actor = A[0]; }
		}
		// whoever the scene is about cannot also be the other person in it
		if (Ch[TEXT("actor")].Truthy() || O[TEXT("actor")].Truthy())
		{
			TArray<FString> Rest;
			for (const FString& Id : Cs) { if (Id != CCtx.Actor && P(Id).bAlive) { Rest.Add(Id); } }
			for (FString* Who : { &CCtx.Random, &CCtx.Other }) { if (*Who == CCtx.Actor && Rest.Num()) { *Who = Pick(Rest); } }
		}
		// an outcome that closes a mark of its own says which, unless the scene already did
		FString OutWhy;
		const FWRJ* Came = O[TEXT("fx")].Arr.FindByPredicate([](const FWRJ& F) { return F[TEXT("op")].S() == TEXT("came"); });
		if (Came && !bWhy)
		{
			const FWRMark* M = Marks.FindByPredicate([Came](const FWRMark& X) { return X.Id == (*Came)[TEXT("id")].S() && X.Came.IsEmpty(); });
			if (M) { OutWhy = Because(*M); }
		}
		const TArray<FString> OutParas = Say(O[TEXT("text")], CCtx);
		const TArray<FString> Notes = ApplyFx(O[TEXT("fx")], CCtx);
		FWRScreen Out = Scene(E2[TEXT("title")].S(), E2[TEXT("stage")].S(), OutParas, O[TEXT("cine")].S());
		Out.See = Fmt(SeeOf(O, OutParas), CCtx); // the staging looks for the name of whoever it is about
		Out.Lead = CCtx.Actor;
		Out.Notes = Notes;
		Out.Because = OutWhy;
		Cont(Out, [this, Then]()
		{
			if (NextEvent.IsEmpty() || !Over.IsEmpty()) { Then(); return; }
			const FWRJ* Next = Event(NextEvent);
			NextEvent.Reset();
			while (Next && !Test((*Next)[TEXT("if")], FWRCtx())) { Next = (*Next)[TEXT("skip")].Truthy() ? Event((*Next)[TEXT("skip")].S()) : nullptr; } // it does not fit: the one after it, if there is one
			if (Next) { RunEvent(Next, FWRCtx(), Then, TArray<FString>()); } else { Then(); }
		});
	});
}

// ================================================================== STOP

const FWRJ* UWRGame::DrawStop()
{
	TArray<const FWRJ*> Pool, Fresh;
	for (const FWRJ* From : { &D->Events, static_cast<const FWRJ*>(&Built) })
	{
		for (const FWRJ& E : From->Arr) { if (E[TEXT("deck")].S() == TEXT("stop") && IsOpen(TEXT("event"), E[TEXT("id")].S()) && !E[TEXT("notAt")].Includes(NodeJ()[TEXT("name")].S()) && Test(E[TEXT("if")], FWRCtx())) { Pool.Add(&E); } }
	}
	for (const FWRJ* E : Pool) { if (!Seen.Contains((*E)[TEXT("id")].S()) && !TooAlike(*E)) { Fresh.Add(E); } }
	if (Fresh.Num()) { Pool = Fresh; }
	TArray<double> Ws;
	for (const FWRJ* E : Pool) { Ws.Add((*E)[TEXT("weight")].N() * FreshOf(*E)); }
	return Pool[Weighted(Ws)];
}
// something at the roadside, before anybody knows what it is: stop, or drive on and sleep in the car
void UWRGame::Approach()
{
	if (!UnknownOn()) { Stop(); return; }
	Phase = TEXT("road"); // the car is still moving
	const FWRJ& C = D->Config[TEXT("clock")];
	const FWRJ& Ev = *DrawStop();
	Ahead = Ev[TEXT("id")].S();
	const FWRJ& U = D->Config[TEXT("unknown")];
	const FWRJ& Seen1 = Weather == TEXT("whiteout") && !U[TEXT("heard")].Includes(Ahead) ? U[TEXT("blind")]
		: Ev[TEXT("glimpse")].Truthy() ? Ev[TEXT("glimpse")] : U[TEXT("glimpse")][*NodeJ()[TEXT("type")].S()];
	FWRScreen S = Scene(TEXT("Something ahead"), TEXT("car_interior"), Say(Seen1, AboutCtx()));
	const bool bScout = !Pw(TEXT("dark")).IsEmpty(); // somebody who sees in the dark has seen it already
	const int32 Look = bScout ? 0 : C[TEXT("look")].I();
	S.Choices.Add(Choice(TEXT("pull_over"), ClockOn() && Look ? TEXT("Stop: ") + HoursText(Look) : FString(TEXT("Stop")),
		ClockOn() ? (bScout ? HoldJ()[TEXT("dark")][TEXT("look")].S() + TEXT(" ") : FString()) + HoursText(C[TEXT("inside")].I()) + (Look ? TEXT(" more") : TEXT("")) + TEXT(" if anybody goes in.") : FString()));
	S.Choices.Add(Choice(TEXT("drive_on"), TEXT("Drive on"), TEXT("You won't find out what it was. Tonight you sleep by the road.")));
	Show(S, [this, Look](const FWRInput& In)
	{
		if (In.Id == TEXT("pull_over")) { Hours -= Look; bLooked = true; Stop(); return; }
		bPassed = true; Ahead.Reset();
		Cont(Scene(TEXT("The road"), TEXT("car_interior"), SayLine(TEXT("drivenPast"), AboutCtx())), [this]() { BeforeDark(); });
	});
}
void UWRGame::Stop()
{
	Phase = TEXT("stop");
	const FWRJ& N = NodeJ();
	FWRScreen S;
	S.Type = EWRScreenType::Pick;
	S.Title = N[TEXT("name")].S();
	const FString& Type = N[TEXT("type")].S();
	S.Stage = Type == TEXT("town") ? TEXT("town_street") : (Type == TEXT("cabin") ? TEXT("cabin") : TEXT("roadside"));
	S.Paras.Append(Say(N[TEXT("desc")], AboutCtx()));
	S.Paras.Append(SayLine(TEXT("whoGoes"), AboutCtx()));
	for (const FString& Id : Comps())
	{
		if (!Able(Id)) { continue; }
		const FWRPerson& Pn = P(Id);
		FWRPickOption O;
		O.Id = Id;
		O.Label = FString::Printf(TEXT("%s (%s, %s)%s"), *Pn.Short, *Cfg(TEXT("skills"), Pn.Skill)[TEXT("label")].S(), *Cfg(TEXT("flaws"), Pn.Flaw)[TEXT("label")].S(), Pn.bTired ? TEXT(", worn out") : TEXT(""));
		S.Options.Add(O);
	}
	if (!S.Options.Num())
	{
		FWRPickOption O; O.Id = TEXT("player"); O.Label = TEXT("Go yourself");
		S.Options.Add(O);
	}
	S.Min = 0; S.Max = 2; S.Confirm = TEXT("Send them"); S.None = TEXT("Nobody goes. Stay with the car.");

	Show(S, [this](const FWRInput& In)
	{
		const TArray<FString> Ids = In.Ids;
		const FWRJ& N2 = NodeJ();
		if (!Ids.Num())
		{
			if (Side.IsNull() && !Ahead.IsEmpty()) { LastStopEvent = Ahead; } // whoever lives there still has not let you in
			Cont(Scene(N2[TEXT("name")].S(), TEXT("car_interior"), SayLine(TEXT("nobodyGoes"), AboutCtx())), [this]() { BeforeDark(); });
			return;
		}
		const FWRJ* Ev = Ahead.IsEmpty() ? DrawStop() : Event(Ahead);
		Ahead.Reset();
		if (Side.IsNull()) { const FWRJ& C = D->Config[TEXT("clock")]; Hours -= C[TEXT("inside")].I() + (bLooked ? 0 : C[TEXT("look")].I()); }
		if (Side.IsNull()) { LastStopEvent = (*Ev)[TEXT("id")].S(); } // it decides whether you can sleep there
		FWRCtx Extra;
		Extra.Scav = Ids;
		const bool bWhole = (*Ev)[TEXT("id")].S().StartsWith(TEXT("p_"), ESearchCase::CaseSensitive);
		// a place that is one building cannot have another one inside it: then this is next door
		const FWRJ& Own = NodeJ()[TEXT("own")];
		const TArray<FString> NextDoor = Own.Truthy() && !bWhole && !Own.Includes((*Ev)[TEXT("id")].S()) ? Say(D->Config[TEXT("lines")][TEXT("nextDoor")][*NodeJ()[TEXT("type")].S()], AboutCtx()) : TArray<FString>();
		RunEvent(Ev, Extra, [this, Ids, bWhole]() { if (!Over.IsEmpty()) { EndFail(); } else if (bWhole) { Scavenge(Ids); } else { Twist(Ids); } }, NextDoor); // a built stop has its surprise already
	});
}

// once a day there may be light left for a second place. It costs fuel, and whoever goes in is worn out by the night
void UWRGame::BeforeDark(bool bLate)
{
	const FWRJ& C = D->Config[TEXT("side")];
	const int32 Takes = D->Config[TEXT("clock")][TEXT("side")].I();
	Side = FWRJ(); Ahead.Reset();
	const int32 Cost = C[TEXT("fuel")].I(), Fuel = Res.FindRef(TEXT("fuel"));
	TArray<FWRJ> Free, Other, Two;
	for (const FWRJ& N : D->Map[TEXT("sides")].Arr) { if (!SidesSeen.Contains(N[TEXT("name")].S())) { Free.Add(N); } }
	if (bLate || SideN >= C[TEXT("perDay")].I() || Fuel < Cost || !Free.Num()) { Night(TArray<FString>()); return; }
	Two.Add(Pick(Free));
	for (const FWRJ& N : Free) { if (N[TEXT("type")].S() != Two[0][TEXT("type")].S()) { Other.Add(N); } }
	if (Other.Num()) { Two.Add(Pick(Other)); }

	TArray<FString> Paras = SayLine(TEXT("beforeDark"), AboutCtx(FString(), { { TEXT("fuel"), FString::FromInt(Fuel) } }));
	Paras.Add(StatusLine());
	FWRScreen S = Scene(FString::Printf(TEXT("Day %d: before dark"), Day), TEXT("car_interior"), Paras);
	for (int32 i = 0; i < Two.Num(); ++i)
	{
		const FWRJ& N = Two[i];
		S.Choices.Add(Choice(FString::Printf(TEXT("side_%d"), i), FString::Printf(TEXT("%s: %d fuel%s"), UnknownOn() ? *N[TEXT("shape")].S() : *FString::Printf(TEXT("%s (%s)"), *N[TEXT("name")].S(), *N[TEXT("type")].S()), Cost, ClockOn() ? *(TEXT(", ") + HoursText(Takes)) : TEXT("")),
			UnknownOn() ? FString() : N[TEXT("hint")].S()));
	}
	if (!Pw(TEXT("secret")).IsEmpty() && SecretN < HoldJ()[TEXT("secret")][TEXT("most")].I())
	{
		const FWRJ& L = HoldJ()[TEXT("labels")][TEXT("secret")];
		S.Choices.Add(Choice(TEXT("secret"), FString::Printf(TEXT("%s: %d fuel%s"), *L[TEXT("label")].S(), Cost, ClockOn() ? *(TEXT(", ") + HoursText(Takes)) : TEXT("")), L[P(Pw(TEXT("secret"))).Bond >= 1 ? TEXT("sure") : TEXT("hint")].S()));
	}
	S.Choices.Add(Choice(TEXT("camp"), TEXT("Stop for the night")));
	Show(S, [this, Two, Cost, Takes](const FWRInput& In)
	{
		if (In.Id == TEXT("camp")) { Night(TArray<FString>()); return; }
		if (In.Id == TEXT("secret")) { SecretPlace(); return; }
		Side = Two[In.Id == TEXT("side_1") ? 1 : 0];
		SidesSeen.Add(Side[TEXT("name")].S());
		++SideN;
		Res.FindOrAdd(TEXT("fuel")) -= Cost;
		Hours -= Takes;
		Stop();
	});
}

namespace
{
	FWRJ WRJStr(const FString& S) { FWRJ V; V.Type = FWRJ::EType::Str; V.Str = S; return V; }
	FWRJ WRJNum(double N) { FWRJ V; V.Type = FWRJ::EType::Num; V.Num = N; return V; }
	// A small effect object, like the literals the reference passes to applyFx.
	FWRJ WRFx(const TCHAR* Op, const TCHAR* Key, const FWRJ& Val, const TCHAR* Key2 = nullptr, const FWRJ& Val2 = FWRJ())
	{
		FWRJ F; F.Type = FWRJ::EType::Obj;
		F.Keys.Add(TEXT("op")); F.Vals.Add(WRJStr(Op));
		F.Keys.Add(Key); F.Vals.Add(Val);
		if (Key2) { F.Keys.Add(Key2); F.Vals.Add(Val2); }
		return F;
	}
}

// ---------- hands-on scavenging: the site is generated here, walked in the game, and the haul comes back as input
void UWRGame::Scavenge(const TArray<FString>& Ids)
{
	const FWRJ& V = D->Scavenge;
	const FWRJ& N = NodeJ();
	const FString& NodeType = N[TEXT("type")].S();
	const FString SiteId = V[TEXT("sites")].Has(*NodeType) ? NodeType : V[TEXT("defaultSite")].S();
	const FWRJ& Site = V[TEXT("sites")][SiteId];
	TArray<FString> Live;
	for (const FString& Id : Ids) { if (P(Id).bAlive) { Live.Add(Id); } }

	const FWRJ& Loot = Site[TEXT("loot")];
	TArray<double> LootW;
	for (const FWRJ& W : Loot.Vals) { LootW.Add(W.N()); }
	const int32 Lo = Site[TEXT("pickups")][0].I(), Hi = Site[TEXT("pickups")][1].I();
	int32 Count = Lo + FMath::FloorToInt32(Rand() * (Hi - Lo + 1));
	const FWRJ& Skills = V[TEXT("skills")];
	for (int32 i = 0; i < Skills.Keys.Num(); ++i)
	{
		if (Skills.Vals[i][TEXT("pickups")].Truthy() && !HasSkill(Skills.Keys[i], &Live).IsEmpty()) { Count += Skills.Vals[i][TEXT("pickups")].I(); }
	}
	TArray<FWRPickup> Pickups;
	auto AddKind = [&Pickups](const FString& Kind, const FString& Item) { FWRPickup Pk; Pk.Kind = Kind; Pk.Item = Item; Pickups.Add(Pk); };
	for (int32 i = 0; i < Count; ++i) { AddKind(Loot.Keys[Weighted(LootW)], FString()); }
	for (int32 i = 0; i < Skills.Keys.Num(); ++i)
	{
		const FWRJ& Extra = Skills.Vals[i][TEXT("extra")];
		if (Extra.Truthy() && !HasSkill(Skills.Keys[i], &Live).IsEmpty())
		{
			for (int32 k = 0; k < Extra.Keys.Num(); ++k) { for (int32 c = 0; c < Extra.Vals[k].I(); ++c) { AddKind(Extra.Keys[k], FString()); } }
		}
	}
	for (const FWRJ& Rr : V[TEXT("rare")].Arr)
	{
		const FString& Item = Rr[TEXT("item")].S();
		if (Items.Contains(Item) || Flags.Contains(TEXT("spawned_") + Item)) { continue; }
		if (Rr[TEXT("sites")].Truthy() && !Rr[TEXT("sites")].Includes(SiteId)) { continue; }
		if (Rand() < Rr[TEXT("chance")].N())
		{
			AddKind(TEXT("item"), Item);
			if (Rr[TEXT("once")].Truthy()) { Flags.Add(TEXT("spawned_") + Item); }
		}
	}
	if (HoldOn() && Mulberry(SnowState) < HoldJ()[TEXT("findChance")].N())
	{
		const FString Find = DrawFind();
		if (!Find.IsEmpty()) { AddKind(TEXT("item"), Find); Offered.Add(Find); }
	}
	// the better finds sit further from the car: 0 near, 1 middle, 2 far or inside
	TArray<double> Score;
	for (const FWRPickup& Pk : Pickups) { Score.Add(V[TEXT("value")][Pk.Kind].N() + Rand() * V[TEXT("valueJitter")].N()); }
	TArray<int32> Order;
	for (int32 i = 0; i < Pickups.Num(); ++i) { Order.Add(i); }
	Order.StableSort([&Score](int32 A, int32 B) { return Score[A] > Score[B]; });
	const int32 Far = FMath::FloorToInt32((double)Pickups.Num() * V[TEXT("farShare")].N() + 0.5);
	const int32 Mid = FMath::FloorToInt32((double)Pickups.Num() * V[TEXT("midShare")].N() + 0.5);
	for (int32 Rank = 0; Rank < Order.Num(); ++Rank) { Pickups[Order[Rank]].Reach = Rank < Far ? 2 : (Rank < Far + Mid ? 1 : 0); }
	for (FWRPickup& Pk : Pickups)
	{
		Pk.Label = Pk.Kind == TEXT("item") ? Cfg(TEXT("items"), Pk.Item)[TEXT("label")].S() : V[TEXT("visuals")][Pk.Kind][TEXT("label")].S();
	}
	const bool bScout = !HasSkill(V[TEXT("glowSkill")].S(), &Live).IsEmpty();

	FWRScreen S;
	S.Type = EWRScreenType::Scavenge;
	S.Title = N[TEXT("name")].S();
	S.Stage = NodeType == TEXT("town") ? TEXT("town_street") : (NodeType == TEXT("cabin") ? TEXT("cabin") : TEXT("roadside"));
	const FWRCtx SeenCtx = AboutCtx(Live.Num() ? Live[0] : FString());
	S.Paras.Append(Say(Turn(TEXT("scavIntro"), V[TEXT("text")][TEXT("intro")]), SeenCtx));
	S.Paras.Append(Say(V[TEXT("text")][TEXT("hint")], SeenCtx));
	S.Pickups = Pickups;
	S.TimeLimit = V[TEXT("timer")][TEXT("base")].I() + (Side.IsNull() ? 0 : D->Config[TEXT("side")][TEXT("light")].I()) + V[TEXT("timer")][TEXT("weather")][Weather].I() + (bScout ? V[TEXT("timer")][TEXT("scoutBonus")].I() : 0);
	S.CarryLimit = V[TEXT("carryPerScavenger")].I() * FMath::Max(1, Live.Num());
	S.SiteSeed = (int32)(int64)FMath::FloorToDouble(Rand() * 2147483647.0);
	S.Site = SiteId;
	S.bGlow = bScout;
	S.Scavengers = Live;
	const int32 CarryLimit = S.CarryLimit;

	Show(S, [this, Ids, Pickups, CarryLimit, SeenCtx](const FWRInput& In)
	{
		const FWRJ& V2 = D->Scavenge;
		TArray<int32> Picked;
		for (int32 i : In.Picked) { if (Pickups.IsValidIndex(i) && !Picked.Contains(i)) { Picked.Add(i); } }
		if (Picked.Num() > CarryLimit) { Picked.SetNum(CarryLimit); }
		TArray<FString> Paras, Notes;
		if (In.bLate)
		{
			const int32 Drop = FMath::CeilToInt32((double)Picked.Num() * V2[TEXT("late")][TEXT("dropFraction")].N());
			for (int32 i = Picked.Num() - 1; i > 0; --i) { Picked.Swap(i, FMath::FloorToInt32(Rand() * (i + 1))); }
			Picked.RemoveAt(0, FMath::Min(Drop, Picked.Num()));
			Paras.Append(Say(V2[TEXT("late")][TEXT("text")], SeenCtx));
			if (Drop) { Notes.Add(FString::Printf(TEXT("Dropped in the dark: %d"), Drop)); }
			for (const FString& Id : Ids) { if (P(Id).bAlive) { P(Id).bTired = true; } }
			ApplyOne(WRFx(TEXT("morale"), TEXT("n"), WRJNum(V2[TEXT("late")][TEXT("morale")].N())), FWRCtx(), Notes);
		}
		TMap<FString, int32> Got;
		TArray<FString> GotItems;
		for (int32 i : Picked)
		{
			const FWRPickup& Pk = Pickups[i];
			if (Pk.Kind == TEXT("item")) { GotItems.Add(Pk.Item); } else { Got.FindOrAdd(Pk.Kind) += 1; }
		}
		for (const FWRJ& R : D->Config[TEXT("resources")].Arr)
		{
			const int32 Num = Got.FindRef(R[TEXT("id")].S());
			if (Num) { ApplyOne(WRFx(TEXT("res"), TEXT("res"), WRJStr(R[TEXT("id")].S()), TEXT("n"), WRJNum(Num)), FWRCtx(), Notes); }
		}
		for (const FString& It : GotItems)
		{
			ApplyOne(WRFx(TEXT("item"), TEXT("item"), WRJStr(It)), FWRCtx(), Notes);
			const FWRJ& Later = Cfg(TEXT("items"), It)[TEXT("later")];
			if (Later.Truthy()) { Paras.Append(Say(Later, SeenCtx)); }
		}
		TArray<FString> Back = Say(Picked.Num() ? Turn(TEXT("scavBack"), V2[TEXT("text")][TEXT("back")]) : V2[TEXT("text")][TEXT("backEmpty")], SeenCtx);
		Back.Append(Paras);
		AfterScavenge(Ids, Back, Notes, In.bLate);
	});
}

void UWRGame::AfterScavenge(const TArray<FString>& Ids, const TArray<FString>& Lead, const TArray<FString>& LeadNotes, bool bLate)
{
	const FWRJ& R = D->Config[TEXT("rules")];
	TArray<FString> Paras = Lead, Notes = LeadNotes;
	for (const FString& Id : Ids)
	{
		if (Id == TEXT("player") || !P(Id).bAlive) { continue; }
		FWRCtx Ctx;
		Ctx.Actor = Id; Ctx.Scav = Ids;
		const FWRJ& Hook = Cfg(TEXT("flaws"), P(Id).Flaw)[TEXT("hook")];
		if (Hook.Truthy() && Hook[TEXT("when")].S() == TEXT("afterScavenge") && Test(Hook[TEXT("if")], Ctx) && Rand() < Hook[TEXT("chance")].N())
		{
			const bool bText = Hook[TEXT("text")].Truthy();
			if (bText)
			{
				FWRCtx HookCtx = AboutCtx(Id);
				HookCtx.Scav = Ids;
				Paras.Append(Say(Turn(*(TEXT("flaw_") + P(Id).Flaw), Hook[TEXT("text")]), HookCtx));
			}
			const TArray<FString> N = ApplyFx(Hook[TEXT("fx")], Ctx);
			if (bText) { Notes.Append(N); }
		}
	}
	if (Weather == TEXT("storm") || Weather == TEXT("whiteout"))
	{
		TArray<FString> Live;
		for (const FString& Id : Ids) { if (P(Id).bAlive) { Live.Add(Id); } }
		if (Live.Num())
		{
			Paras.Append(Say(Turn(TEXT("stormScavenge"), R[TEXT("stormScavenge")][TEXT("text")]), AboutCtx(Live[0])));
			for (const FString& Id : Live) { P(Id).bTired = true; }
		}
	}
	if (!Side.IsNull()) { for (const FString& Id : Ids) { if (P(Id).bAlive) { P(Id).bTired = true; } } }
	if (!Paras.Num()) { BeforeDark(bLate); return; }
	FWRScreen S = Scene(TEXT("Back at the car"), TEXT("car_interior"), Paras);
	S.Notes = Notes;
	Cont(S, [this, bLate]() { BeforeDark(bLate); });
}

// ================================================================== NIGHT

// once a night, from the second: ask one of them, or put them out
void UWRGame::Aside()
{
	FWRScreen S = Scene(FString::Printf(TEXT("Night %d: aside"), Day), TEXT("campfire"), SayLine(TEXT("aside"), AboutCtx()));
	for (const FString& Id : Comps()) { if (Id != Tonight.FindRef(TEXT("dose"))) { S.Choices.Add(Choice(TEXT("aside_") + Id, P(Id).Short)); } }
	S.Choices.Add(Choice(TEXT("back"), TEXT("Nobody")));
	Show(S, [this](const FWRInput& In)
	{
		if (In.Id == TEXT("back")) { Night(TArray<FString>(), false); return; }
		AsideDay = Day;
		P(In.Id.Mid(6)).Flags.Add(TEXT("aside"), 1);
		FWRCtx Ctx;
		Ctx.Actor = In.Id.Mid(6);
		RunEvent(Event(TEXT("x_aside")), Ctx, [this]() { if (!Over.IsEmpty()) { EndFail(); } else { Night(TArray<FString>(), false); } }, TArray<FString>());
	});
}

void UWRGame::Night(const TArray<FString>& Lead, bool bSeats)
{
	if (Offer.Num()) { OfferFind([this, Lead, bSeats]() { Night(Lead, bSeats); }); return; }
	Phase = TEXT("night");
	Side = FWRJ();
	const FWRJ& N = NodeJ();
	TArray<FString> Paras = Lead;
	Paras.Append(SayLine(bPassed ? TEXT("whereSleepRoad") : TEXT("whereSleep"), AboutCtx()));
	Paras.Append(HoursLine());
	Paras.Add(StatusLine());
	if (bSeats) { Paras.Append(Seats()); }
	Paras.Append(Signs());
	FWRScreen S = Scene(FString::Printf(TEXT("Night %d: camp"), Day), TEXT("campfire"), Paras);
	for (const FWRJ& IdJ : N[TEXT("camps")].Arr)
	{
		const FString& Id = IdJ.S();
		if (bPassed && !D->Config[TEXT("unknown")][TEXT("camps")].Includes(Id)) { continue; } // you drove past the roof
		const FWRJ& CampJ = Cfg(TEXT("camps"), Id);
		if (Id == TEXT("cabin") && LastStopEvent == TEXT("s_host") && !Flags.Contains(TEXT("hosted"))) { continue; } // she did not let you in
		S.Choices.Add(Choice(Id, CampJ[TEXT("label")].S(), CampJ[TEXT("desc")].S(), !TestRes(CampJ[TEXT("cost")])));
	}
	if (Res.FindRef(TEXT("med")) > 0)
	{
		for (const FString& Id : Everyone())
		{
			if (P(Id).Health >= 1)
			{
				S.Choices.Add(Choice(TEXT("treat_") + Id, FString::Printf(TEXT("Treat %s (1 medicine)"), Id == TEXT("player") ? TEXT("yourself") : *P(Id).Short)));
			}
		}
	}
	if (Day >= 2 && Comps().ContainsByPredicate([this](const FString& X) { return X != Tonight.FindRef(TEXT("dose")); }) && AsideDay != Day) { S.Choices.Add(Choice(TEXT("aside"), TEXT("Take somebody aside"))); }
	if (ClockOn() && !bAlarm && !Tonight.Contains(TEXT("wheel"))) { S.Choices.Add(Choice(TEXT("alarm"), TEXT("Set the alarm: saves ") + HoursText(D->Config[TEXT("clock")][TEXT("alarm")].I()), TEXT("Everybody is worn out tomorrow, and morale drops."))); }
	if (HoldOn()) { Finds(false, S); }
	Show(S, [this](const FWRInput& In)
	{
		const FWRJ& C = D->Config;
		if (In.Id == TEXT("aside")) { Aside(); return; }
		if (UseFind(In.Id, [this](const TArray<FString>& Lines) { Night(Lines, false); })) { return; }
		if (In.Id == TEXT("alarm")) { bAlarm = true; Morale = FMath::Max(D->Config[TEXT("morale")][TEXT("min")].I(), Morale - D->Config[TEXT("clock")][TEXT("alarmMorale")].I()); Night(SayLine(TEXT("alarmSet"), AboutCtx()), false); return; }
		if (In.Id.StartsWith(TEXT("treat_"), ESearchCase::CaseSensitive)) { Treat(In.Id.Mid(6)); Night(TArray<FString>(), false); return; }
		const FWRJ& CampJ = Cfg(TEXT("camps"), In.Id);
		Camp = In.Id;
		TArray<FString> Paras2;
		const FWRJ& Cost = CampJ[TEXT("cost")];
		for (int32 i = 0; i < Cost.Keys.Num(); ++i) { Res.FindOrAdd(Cost.Keys[i]) -= Cost.Vals[i].I(); }
		const int32 MMin = C[TEXT("morale")][TEXT("min")].I(), MMax = C[TEXT("morale")][TEXT("max")].I();
		Morale = FMath::Max(MMin, FMath::Min(MMax, Morale + CampJ[TEXT("morale")].I()));
		const bool bSnug = Tonight.Contains(TEXT("fix")) || Tonight.Contains(TEXT("heat"));
		bRestNight = CampJ[TEXT("rest")].Truthy() || bSnug;
		if (!CampJ[TEXT("warm")].Truthy() && !bSnug && !Items.Contains(TEXT("blankets")))
		{
			Paras2.Append(Say(Turn(TEXT("coldNight"), C[TEXT("rules")][TEXT("coldNight")][TEXT("text")]), AboutCtx()));
			Morale = FMath::Max(MMin, Morale - 1);
			const FString Frail = HasFlaw(TEXT("frail"));
			if (!Frail.IsEmpty() && Rand() < 0.5)
			{
				FWRPerson& Pn = P(Frail);
				Pn.Health = FMath::Min(2, Pn.Health + 1);
				Pn.Kind = TEXT("sick");
				Paras2.Append(SayLine(TEXT("frailSick"), AboutCtx(Frail)));
			}
		}
		WatchPick(Paras2);
	});
}

bool UWRGame::Mutinous() const
{
	const TArray<FString> Cs = Comps();
	if (Morale > D->Config[TEXT("morale")][TEXT("mutinyAt")].I() || Cs.Num() < 2) { return false; }
	for (const FString& Id : Cs) { if (P(Id).Bond > -1) { return false; } }
	return true;
}

// the only trust meter in the game: who sits near you at camp, and who does not
TArray<FString> UWRGame::Seats()
{
	const FWRJ& R = D->Config[TEXT("rules")];
	const FWRJ& T = R[TEXT("trust")];
	TArray<FString> Out;
	if (Mutinous())
	{
		if (!MutinyDay) { MutinyDay = Day + 1; }
		return Say(R[TEXT("mutinyWarning")], AboutCtx());
	}
	FWRCtx Near, Far;
	for (const FString& Id : Resolve(TEXT("highBond"), FWRCtx())) { Near.Actor = Id; }
	for (const FString& Id : Resolve(TEXT("lowBond"), FWRCtx())) { Far.Actor = Id; }
	if (!Near.Actor.IsEmpty() && P(Near.Actor).Bond >= T[TEXT("nearAt")].I()) { Out.Append(Say(Turn(TEXT("near"), T[TEXT("near")]), AboutCtx(Near.Actor))); }
	if (!Far.Actor.IsEmpty() && P(Far.Actor).Bond <= T[TEXT("apartAt")].I()) { Out.Append(Say(Turn(TEXT("apart"), T[TEXT("apart")]), AboutCtx(Far.Actor))); }
	return Out;
}

void UWRGame::EndNight()
{
	bAbed = false;
	if (!Over.IsEmpty()) { EndFail(); return; }
	const FWRJ& C = D->Config[TEXT("clock")];
	Hours -= C[TEXT("night")].I() - EarlyHours();
	Day += 1;
	Dawn();
}
void UWRGame::WatchPick(const TArray<FString>& InParas)
{
	bAbed = true; // whoever is asleep or locked in is out of it until morning
	FWRScreen S;
	S.Type = EWRScreenType::Pick;
	S.Title = FString::Printf(TEXT("Night %d: the watch"), Day);
	S.Stage = TEXT("campfire");
	S.Paras = InParas;
	S.Paras.Append(SayLine(TEXT("whoWatches"), AboutCtx()));
	for (const FString& Id : Everyone())
	{
		if (!Able(Id) || P(Id).Flaw == TEXT("coward") || Tonight.FindRef(TEXT("wheel")) == Id) { continue; }
		FWRPickOption O;
		O.Id = Id;
		O.Label = (Id == TEXT("player") ? FString(TEXT("You")) : P(Id).Short) + (P(Id).bTired ? TEXT(" (worn out: may fall asleep)") : TEXT(""));
		S.Options.Add(O);
	}
	S.Min = 0; S.Max = 2; S.Confirm = TEXT("Set the watch"); S.None = TEXT("Nobody. Everyone sleeps.");
	Show(S, [this](const FWRInput& In)
	{
		const FWRJ& R = D->Config[TEXT("rules")];
		Guards = In.Ids; Watch = 0; bWatchSet = true;
		TArray<FString> Lead;
		for (const FString& Id : In.Ids)
		{
			FWRPerson& Pn = P(Id);
			Pn.Flags.FindOrAdd(TEXT("stoodWatch")) += 1;
			Pn.Flags.Add(TEXT("watchedOn"), Day);
			if (Pn.bTired && Rand() < 0.5)
			{
				Pn.bAwake = false;
				if (Id != TEXT("player")) { Pn.Bond = FMath::Max(D->Config[TEXT("bond")][TEXT("min")].I(), Pn.Bond - 1); }
				Lead.Append(Say(R[TEXT("asleepOnWatch")][Id == TEXT("player") ? TEXT("textPlayer") : TEXT("text")], AboutCtx(Id)));
			}
			else { Pn.bAwake = true; Watch += 1; }
		}
		NightWatch(Lead, [this](const TArray<FString>& Said, const FString& Reached, bool bDozed) { WatchOver(Said, Reached, bDozed); });
	});
}
/** What the night brings once the watch has been stood: somebody on their feet, somebody at the fire, or an event. */
void UWRGame::WatchOver(const TArray<FString>& InLead, const FString& Reached, bool bDozed)
{
	const auto Saw = [this]() -> const FWRJ* { return Tonight.Contains(TEXT("flare")) && CanReturn().Num() ? Event(TEXT("n_left")) : nullptr; }; // whoever saw the flare
	const auto After = [this, Saw]()
	{
		const FWRJ* Came = Over.IsEmpty() ? Saw() : nullptr;
		if (Came) { RunEvent(Came, FWRCtx(), [this]() { EndNight(); }, TArray<FString>()); } else { EndNight(); }
	};
	if (Reached == TEXT("lost")) { After(); return; }
	const FString Up = Walker();
	if (!Up.IsEmpty()) { WalkOff(Up, InLead, After, Reached, bDozed); return; } // somebody is already on their feet
	if (Tonight.Contains(TEXT("plank"))) // nobody finds the car, good or bad
	{
		TArray<FString> Lead = InLead;
		Lead.Append(Say(Turn(TEXT("unseen"), HoldJ()[TEXT("plank")][TEXT("night")]), AboutCtx()));
		Cont(Scene(FString::Printf(TEXT("Night %d"), Day), TEXT("campfire"), Lead), [this]() { EndNight(); });
		return;
	}
	const FWRJ* Ev = Saw();
	if (!Ev) { Ev = DrawEvent(TEXT("night")); }
	RunEvent(Ev, FWRCtx(), [this]() { EndNight(); }, InLead);
}

// ================================================================== ENDINGS

// what became of a secret you kept, or told
const FWRJ& UWRGame::SecretEnd(const FString& Id) const
{
	const FWRJ& Sc = CompJ(Id)[TEXT("secret")];
	const FWRPerson& Pn = P(Id);
	if (!Sc.Truthy()) { return FWRJ::Null(); }
	if (Pn.Flags.FindRef(TEXT("kept")) && Pn.Bond >= 0) { return Sc[TEXT("kept")]; }
	if (Pn.Flags.FindRef(TEXT("told")) && Pn.Bond <= 0) { return Sc[TEXT("told")]; }
	return FWRJ::Null();
}

// "What it came to": the marks of the run that led to something, and what
// Why: what brought an ending about, when no mark says it
void UWRGame::AddRoad(FWRScreen& S, const FWRJ* Why, const FString& Who) const
{
	for (const FWRMark& M : Marks)
	{
		if (M.Came.IsEmpty()) { continue; }
		FWRRoadEntry R;
		R.Day = M.Day; R.Text = M.Text; R.Came = M.Came;
		S.Road.Add(R);
	}
	if (Why && Why->IsObj())
	{
		FWRCtx Ctx;
		Ctx.Actor = Who;
		FWRRoadEntry R;
		R.Text = Fmt((*Why)[TEXT("text")].S(), Ctx); R.Came = (*Why)[TEXT("came")].S();
		S.Road.Add(R);
	}
}

TArray<FString> UWRGame::ComeIn(const FWRCtx& Ctx) const
{
	const FWRJ& A = D->Ending[TEXT("arrival")];
	TArray<FString> Out = Say(A[TEXT("open")], Ctx);
	// an opening's own car brings its own arrival line
	const FWRJ& CarLine = (*Car)[TEXT("arrival")].Truthy() ? (*Car)[TEXT("arrival")] : A[TEXT("car")][(*Car)[TEXT("id")].S()];
	Out.Append(SayBoth(CarLine, A[TEXT("condition")][CarCond], Ctx));
	return Out;
}

// the last count: how many are you? Whoever you name stays on the dock, and says the same whoever they are
void UWRGame::Gate(TArray<FString> Lead, bool bAgain)
{
	const FWRJ& A = D->Ending[TEXT("arrival")];
	const FWRJ& G = A[TEXT("gate")];
	const TArray<FString> Cs = Comps();
	FWRCtx Ctx = AboutCtx();
	Ctx.Names = Names(Cs);
	if (!bCounted) { bCounted = true; GateAt = 0; Lead = ComeIn(Ctx); }
	const auto AsChoice = [this](const FWRJ& C) { return Choice(C[TEXT("id")].S(), C[TEXT("label")].S(), SayText(C[TEXT("hint")], FWRCtx())); }; // a hint can be a list with conditions
	// first what somebody already has you down for, one question at a time
	while (GateAt < G[TEXT("first")].Arr.Num())
	{
		const FWRJ& Q = G[TEXT("first")].Arr[GateAt++];
		if (!Test(Q[TEXT("if")], FWRCtx())) { continue; }
		Lead.Append(Say(Q[TEXT("ask")], Ctx));
		FWRScreen S = Scene(TEXT("Port Ansel"), A[TEXT("stage")].S(), Lead);
		for (const FWRJ& C : Q[TEXT("choices")].Arr) { S.Choices.Add(AsChoice(C)); }
		const FWRJ* Asked = &Q;
		Show(S, [this, Asked](const FWRInput& In)
		{
			const FWRJ& C = (*Asked)[TEXT("choices")].FindId(In.Id);
			ApplyFx(C[TEXT("fx")], FWRCtx());
			if (!Over.IsEmpty()) { EndFail(); return; }
			Gate(Say(C[TEXT("text")], AboutCtx()));
		});
		return;
	}
	// then the count, with what you have earned
	const bool bAlone = !Cs.Num();
	Lead.Append(Say(G[bAgain ? TEXT("again") : bAlone ? TEXT("askAlone") : TEXT("ask")], AboutCtx()));
	FWRScreen S = Scene(TEXT("Port Ansel"), A[TEXT("stage")].S(), Lead);
	S.Choices.Add(bAlone ? Choice(TEXT("gate_all"), G[TEXT("allAlone")].S()) : Choice(TEXT("gate_all"), G[TEXT("all")].S(), G[TEXT("allHint")].S()));
	const bool bTwice = Test(G[TEXT("twice")][TEXT("if")], FWRCtx());
	for (const FString& Id : Cs)
	{
		FWRCtx One;
		One.Actor = Id;
		S.Choices.Add(Choice(TEXT("gate_") + Id, Fmt(G[TEXT("one")].S(), One), bTwice ? G[TEXT("twice")][TEXT("hint")].S() : G[TEXT("oneHint")].S()));
	}
	if (HoldOn() && !bTalked)
	{
		// whoever does not say yes
		for (const FString& Id : Cs)
		{
			if (SaysCold(Id)) { continue; }
			FWRCtx One;
			One.Actor = Id;
			S.Choices.Add(Choice(TEXT("talk_") + Id, Fmt(G[TEXT("talk")][TEXT("label")].S(), One), G[TEXT("talk")][TEXT("hint")].S()));
		}
	}
	for (const FWRJ& C : G[TEXT("more")].Arr) { if (Test(C[TEXT("if")], FWRCtx())) { S.Choices.Add(AsChoice(C)); } }
	Show(S, [this](const FWRInput& In)
	{
		if (In.Id.StartsWith(TEXT("talk_"))) { GateTalk(In.Id.Mid(5)); return; }
		const FWRJ& A2 = D->Ending[TEXT("arrival")];
		const FWRJ& C = A2[TEXT("gate")][TEXT("more")].FindId(In.Id);
		if (C.IsObj()) { ApplyFx(C[TEXT("fx")], FWRCtx()); }
		if (!Over.IsEmpty()) { EndFail(); return; }
		if (Flags.Contains(TEXT("callThem"))) { CallIce(); return; }
		if (In.Id == TEXT("gate_all")) { Flags.Add(TEXT("saidAll")); }
		if (C.IsObj() || In.Id == TEXT("gate_all")) { EndArrival(); return; }
		const FString Who = In.Id.Mid(5);
		const TArray<FString> Paras2 = Say(A2[TEXT("gate")][TEXT("wait")], AboutCtx(Who));
		FWRCtx One;
		One.Actor = Who;
		Gone(Who, Fmt(A2[TEXT("gate")][TEXT("line")].S(), One), nullptr);
		Doubted.Add(Who);
		if (HoldOn()) { P(Who).Flags.Add(TEXT("putHold"), P(Who).Hold); }
		if (!IsOver(Who)) { Flags.Add(TEXT("leftAtGate")); }
		if (HoldOn()) { for (const FString& Id : Comps()) { if (P(Id).Hold <= 0) { OneOver = Id; break; } } } // you may have named one of two
		if (Test(A2[TEXT("refused")][TEXT("if")], FWRCtx())) { EndArrival(); return; } // nobody waits to hear them out
		Cont(Scene(TEXT("Port Ansel"), A2[TEXT("stage")].S(), Paras2, TEXT("scene")), [this]() { EndArrival(); });
	});
}

TArray<const FWRJ*> UWRGame::Helped() const
{
	TArray<const FWRJ*> Out;
	for (const FWRJ& Hp : D->Ending[TEXT("helpers")].Arr) { if (Flags.Contains(Hp[TEXT("flag")].S())) { Out.Add(&Hp); } }
	return Out;
}

int32 UWRGame::Outs() const
{
	int32 N = 0;
	for (const auto& Pair : People) { if (Doubted.Contains(Pair.Key) || Pair.Value.Flags.FindRef(TEXT("putOut")) != 0) { ++N; } }
	return N;
}

TArray<FString> UWRGame::Kept() const
{
	TArray<FString> Out;
	for (const FString& Id : Comps()) { if (P(Id).Flags.FindRef(TEXT("aside")) != 0 && P(Id).Bond >= 1) { Out.Add(Id); } }
	Out.StableSort([this](const FString& X, const FString& Y) { return P(X).Bond > P(Y).Bond; });
	return Out;
}

void UWRGame::EndArrival()
{
	if (HoldOn() && !bCounted)
	{
		// the Sleeper has somebody in your car
		OneOver.Reset();
		for (const FString& Id : Comps()) { if (P(Id).Hold <= 0) { OneOver = Id; break; } }
	}
	if (bStayed) { EndStayed(); return; }
	if (ForcedBad.IsEmpty())
	{
		// the car speaks for itself
		const FWRJ& Arr = D->Ending[TEXT("arrival")];
		if (Test(Arr[TEXT("refused")][TEXT("if")], FWRCtx())) { Over = Arr[TEXT("refused")][TEXT("ending")].S(); EndFail(); return; }
		bool bGate = Comps().Num() > 0;
		for (const TCHAR* Part : { TEXT("first"), TEXT("more") }) { for (const FWRJ& C : Arr[TEXT("gate")][Part].Arr) { bGate = bGate || Test(C[TEXT("if")], FWRCtx()); } }
		if (!bCounted && bGate) { Gate(); return; }
	}
	const FWRJ& E = D->Ending;
	const FWRJ& A = E[TEXT("arrival")];
	Phase = TEXT("ending");
	const TArray<FString> Cs = Comps();
	FWRCtx NamesCtx = AboutCtx();
	NamesCtx.Names = Names(Cs);
	const FWRJ& Seat = A[TEXT("seats")][!Cs.Num() ? TEXT("alone") : (Cs.Num() >= GetCarSeats() ? TEXT("full") : TEXT("few"))];

	FWRScreen S;
	S.Type = EWRScreenType::Ending;
	if (!bCounted) { S.Paras.Append(ComeIn(NamesCtx)); }
	const bool bAsked = Flags.Contains(TEXT("askedThem"));
	if (!bAsked) { S.Paras.Append(Say(Seat, NamesCtx)); }
	if (Flags.Contains(TEXT("promisedDriver")) && !Flags.Contains(TEXT("askedThem"))) { S.Paras.Append(Say(A[TEXT("promisedDriver")], NamesCtx)); }
	if (bAsked)
	{
		// they came down the hill: they are not missing any more
		for (const FWRJ* Hp : Helped())
		{
			const FString& Who = (*Hp)[TEXT("ledger")].S();
			Ledger.RemoveAll([&Who](const FWRLedgerLine& L) { return L.Name == Who; });
			const FString& Id = (*Hp)[TEXT("flag")].S();
			FWRMark* M = Marks.FindByPredicate([&Id](const FWRMark& X) { return X.Id == Id; });
			if (M && M->Came.IsEmpty()) { M->Came = E[TEXT("helpersCame")].S(); }
		}
	}
	else { S.Paras.Append(Say(A[TEXT("close")], NamesCtx)); }

	if (Wronged().Num()) { Flags.Add(TEXT("oneShort")); }
	const FWRJ* Bad = nullptr;
	for (const FWRJ& B : E[TEXT("bad")].Arr) { if (ForcedBad.IsEmpty() ? Test(B[TEXT("if")], FWRCtx()) : B[TEXT("id")].S() == ForcedBad) { Bad = &B; break; } }
	const TArray<FString> Trusted = Kept();
	if (!Bad && Trusted.Num())
	{
		FWRCtx KeptCtx = AboutCtx(Trusted[0]);
		KeptCtx.Names = NamesCtx.Names;
		S.Paras.Append(Say(A[TEXT("glove")], KeptCtx));
	}
	if (!Bad) { S.Paras.Append(Say(A[TEXT("dawn")], NamesCtx)); }
	if (!(Bad && (*Bad)[TEXT("replacesEpilogues")].Truthy()))
	{
		for (const FString& Id : Cs)
		{
			if (IsOver(Id)) { continue; }
			const FWRJ& C = CompJ(Id);
			FWRCtx PCtx;
			PCtx.Person = &P(Id);
			for (const FWRJ& Ep : C[TEXT("epilogues")].Arr)
			{
				if (Test(Ep[TEXT("if")], PCtx))
				{
					FWREpilogue Out;
					Out.Name = C[TEXT("name")].S(); Out.Id = Ep[TEXT("id")].S(); 
					FWRCtx EpCtx = AboutCtx(Id); EpCtx.Own = Id;
					Out.Text = FString::Join(SayBoth(Ep[TEXT("text")], SecretEnd(Id), EpCtx), TEXT("\n"));
					S.Epilogues.Add(Out);
					break;
				}
			}
		}
	}
	for (const FWRJ& Pl : E[TEXT("player")].Arr) { if (Bad && (*Bad)[TEXT("replacesPlayer")].Truthy()) { break; } if (Test(Pl[TEXT("if")], FWRCtx())) { S.PlayerText = SayText(Pl[TEXT("text")], NamesCtx); break; } }

	S.Result = Bad ? (*Bad)[TEXT("id")].S() : FString(TEXT("arrived"));
	S.Title = Bad ? (*Bad)[TEXT("title")].S() : FString(TEXT("Port Ansel"));
	S.Stage = A[TEXT("stage")].S();
	if (Bad)
	{
		FWRCtx BadCtx = ClearCtx(S.Result == TEXT("save_a_seat") || S.Result == TEXT("one_over") ? AboutCtx(OneOver) : NamesCtx);
		BadCtx.Names = NamesCtx.Names;
		const TArray<FString> Out = Wronged();
		if (S.Result == TEXT("one_short") && Out.Num()) { BadCtx.Own = Out[0]; }
		S.BadParas = Say((*Bad)[TEXT("text")], BadCtx);
		S.See = (*Bad)[TEXT("see")].S(); // what the cutscene shows
	}
	S.LedgerTitle = E[TEXT("ledger")][TEXT("title")].S();
	S.LedgerIntro = SayText(E[TEXT("ledger")][Ledger.Num() || !OneOver.IsEmpty() ? TEXT("intro") : TEXT("empty")], FWRCtx());
	for (const FWRLedgerLine& L : Ledger) { FWRLedgerEntry Le; Le.Name = L.Name; Le.Line = L.Line; S.Ledger.Add(Le); }
	AddTruth(S, true, true);
	AddRoad(S, Bad ? &(*Bad)[TEXT("why")] : nullptr, S.Result == TEXT("save_a_seat") ? OneOver : FString());
	S.Seed = Seed;
	Show(S, nullptr);
}

// you held the bridge and the car went on without you: they arrive, you do not
void UWRGame::EndStayed()
{
	const FWRJ& E = D->Ending;
	const FWRJ& X = E[TEXT("stayed")];
	Phase = TEXT("ending");
	const TArray<FString> Cs = Comps();
	FWRCtx Ctx = AboutCtx();
	Ctx.Names = Names(Cs);

	FWRScreen S;
	S.Type = EWRScreenType::Ending;
	S.Result = TEXT("you_stayed");
	S.Title = X[TEXT("title")].S();
	S.Stage = X[TEXT("stage")].S();
	S.Paras = Say(X[TEXT("text")], Ctx);
	S.LedgerTitle = E[TEXT("ledger")][TEXT("title")].S();
	S.LedgerIntro = SayText(E[TEXT("ledger")][TEXT("intro")], FWRCtx());
	for (const FWRLedgerLine& L : Ledger) { FWRLedgerEntry Le; Le.Name = L.Name; Le.Line = L.Line; S.Ledger.Add(Le); }
	FWRLedgerEntry You;
	You.Name = TEXT("You"); You.Line = Fmt(X[TEXT("line")].S(), Ctx);
	S.Ledger.Add(You);
	// each has their own line; those who had stopped trusting you share a list, and no line is used twice
	int32 Low = 0;
	for (const FString& Id : Cs)
	{
		FWREpilogue Ep;
		Ep.Name = P(Id).Name;
		FWRCtx EpCtx = AboutCtx(Id);
		EpCtx.Own = Id; EpCtx.Names = Ctx.Names;
		if (IsOver(Id)) { Ep.Id = Id + TEXT("_over"); Ep.Text = SayText(X[TEXT("over")], AboutCtx(Id)); }
		else if (P(Id).Bond >= 0) { Ep.Id = Id + TEXT("_stayed"); Ep.Text = SayText(CompJ(Id)[TEXT("stayed")], EpCtx); }
		else { Ep.Id = Id + TEXT("_stayed_low"); Ep.Text = SayText(X[TEXT("low")][Low++], EpCtx); }
		S.Epilogues.Add(Ep);
	}
	AddTruth(S, true, false); // you were not on the ferry to see who left it
	AddRoad(S);
	S.Seed = Seed;
	Show(S, nullptr);
}

void UWRGame::EndFail()
{
	const FWRJ& E = D->Ending;
	const FWRJ F = FailJ(Over);
	Phase = TEXT("ending");
	const TArray<FString> Best = Resolve(TEXT("highBond"), FWRCtx());
	FWRCtx Ctx = AboutCtx(Best.Num() ? Best[0] : FString());
	Ctx.Names = Best.Num() ? P(Best[0]).Short : FString(TEXT("nobody"));
	if (Returned.Num()) { Ctx.Own = Returned[0]; Ctx.Vars.Add(TEXT("returned"), P(Returned[0]).Short); }

	FWRScreen S;
	S.Type = EWRScreenType::Ending;
	S.Result = Over;
	S.Title = F[TEXT("title")].S();
	S.Stage = F[TEXT("stage")].S();
	S.Paras = Say(F[TEXT("text")], Ctx);
	if (F[TEXT("ferry")].Truthy()) { FollowOut(); }
	S.See = F[TEXT("see")].S(); // what the cutscene shows
	S.LedgerTitle = E[TEXT("ledger")][TEXT("title")].S();
	S.LedgerIntro = SayText(Dest.IsEmpty() ? E[TEXT("ledger")][TEXT("intro")] : D->Places[TEXT("ledger")][TEXT("intro")], FWRCtx());
	for (const FWRLedgerLine& L : Ledger) { FWRLedgerEntry Le; Le.Name = L.Name; Le.Line = L.Line; S.Ledger.Add(Le); }
	if (F[TEXT("others")].Truthy())
	{
		// they were in the car
		for (const FString& Id : Comps()) { FWRLedgerEntry Le; Le.Name = P(Id).Name; Le.Line = Fmt(F[TEXT("others")].S(), Ctx); S.Ledger.Add(Le); }
	}
	FWRLedgerEntry You;
	You.Name = TEXT("You"); You.Line = Fates.Contains(Over) ? Fates[Over] : Fmt(F[TEXT("line")].S(), Ctx);
	S.Ledger.Add(You);
	AddTruth(S, F[TEXT("there")].Truthy(), false);
	if (F[TEXT("wakes")].Truthy() && HoldOn())
	{
		// it lets go of them
		for (const FString& Id : OnIce())
		{
			for (FWRLedgerEntry& Le : S.Ledger) { if (Le.Name == P(Id).Name) { Le.Line += TEXT(" ") + F[TEXT("wakes")].S(); break; } }
		}
	}
	if (F[TEXT("after")].Truthy()) { You.Line = F[TEXT("after")].S(); S.Ledger.Add(You); }
	// the others got on the boat without you
	if (F[TEXT("ferry")].Truthy())
	{
		for (const FString& Id : Comps()) { FWREpilogue Ep; Ep.Name = P(Id).Name; Ep.Id = Id + TEXT("_ferry"); Ep.Text = SayText(CallFriend == Id ? E[TEXT("call")][TEXT("stayed")] : F[TEXT("ferry")], FWRCtx()); S.Epilogues.Add(Ep); }
	}
	AddRoad(S, &F[TEXT("why")]);
	S.Seed = Seed;
	Show(S, nullptr);
}

FWRRunSummary UWRGame::GetSummary() const
{
	FWRRunSummary S;
	S.Opening = OpeningId; S.Seed = Seed; S.Result = Screen.Result; S.Day = Day; S.Place = NodeJ()[TEXT("name")].S();
	for (const FString& Id : Comps()) { S.Alive.Add(P(Id).Short); }
	S.Ledger = Ledger.Num(); S.Fever = Fever; S.bEmptyTank = Seen.Contains(TEXT("x_empty_tank")); S.Events = Seen;
	S.Walked = Walked.Num(); S.Woken = Woken; S.Pages = PagesFound;
	return S;
}

// ================================================================== UI state

FString UWRGame::GetWeatherLabel() const { return D.IsValid() ? Cfg(TEXT("weather"), Weather)[TEXT("label")].S() : FString(); }
int32 UWRGame::GetMoraleMax() const { return D.IsValid() ? D->Config[TEXT("morale")][TEXT("max")].I() : 0; }
FString UWRGame::GetCarId() const { return Car ? (*Car)[TEXT("id")].S() : FString(); }
FString UWRGame::GetCarLabel() const { return Car ? (*Car)[TEXT("label")].S() : FString(); }
int32 UWRGame::GetCarSeats() const { return Car ? (*Car)[TEXT("seats")].I() + (Items.Contains(TEXT("sled")) ? 1 : 0) : 0; }
int32 UWRGame::GetCarConditionMax() const { return D.IsValid() ? D->Config[TEXT("car")][TEXT("maxCondition")].I() : 0; }
FString UWRGame::GetNodeType() const { return D.IsValid() ? NodeJ()[TEXT("type")].S() : FString(); }

TArray<FString> UWRGame::GetItemLabels() const
{
	TArray<FString> Out;
	if (!D.IsValid()) { return Out; }
	for (const FWRJ& It : D->Config[TEXT("items")].Arr)
	{
		if (Items.Contains(It[TEXT("id")].S())) { Out.Add(It[TEXT("label")].S()); }
	}
	return Out;
}

TArray<FWRPersonStatus> UWRGame::GetPeopleStatus() const
{
	TArray<FWRPersonStatus> Out;
	if (!D.IsValid()) { return Out; }
	for (const FString& Id : Everyone())
	{
		const FWRPerson& Pn = P(Id);
		FWRPersonStatus St;
		St.Id = Id;
		St.Name = Id == TEXT("player") ? FString(TEXT("You")) : Pn.Short;
		St.Skill = Pn.Skill.IsEmpty() ? FString() : Cfg(TEXT("skills"), Pn.Skill)[TEXT("label")].S();
		St.Flaw = Pn.Flaw.IsEmpty() ? FString() : Cfg(TEXT("flaws"), Pn.Flaw)[TEXT("label")].S();
		St.Bond = Pn.Bond;
		St.Condition = ConditionOf(Pn);
		Out.Add(St);
	}
	return Out;
}

TArray<FWRMapNode> UWRGame::GetMapNodes() const
{
	TArray<FWRMapNode> Out;
	if (!D.IsValid()) { return Out; }
	TSet<FString> Reach;
	for (const FWRJ& E : MapEdges.Arr) { if (E[0].S() == Node) { Reach.Add(E[1].S()); } }
	for (const FWRJ& N : MapNodes.Arr)
	{
		FWRMapNode M;
		M.Id = N[TEXT("id")].S(); // a place has no name on the map until you have been there
		M.Name = !UnknownOn() || Visited.Contains(M.Id) || M.Id == Node || N[TEXT("type")].S() == TEXT("goal") || N[TEXT("type")].S() == TEXT("start") ? N[TEXT("name")].S() : FString(TEXT("?")); M.Type = N[TEXT("type")].S();
		M.X = (float)N[TEXT("x")].N(); M.Y = (float)N[TEXT("y")].N();
		M.bCurrent = M.Id == Node; M.bReachable = Reach.Contains(M.Id); M.bVisited = Visited.Contains(M.Id);
		Out.Add(M);
	}
	return Out;
}

TArray<TPair<FString, FString>> UWRGame::GetMapEdges() const
{
	TArray<TPair<FString, FString>> Out;
	if (!D.IsValid()) { return Out; }
	for (const FWRJ& E : MapEdges.Arr) { Out.Emplace(E[0].S(), E[1].S()); }
	return Out;
}

TArray<FString> UWRGame::GetAllCompanionIds() const
{
	TArray<FString> Out;
	if (!D.IsValid()) { return Out; }
	for (const FWRJ& C : GetCrew().Arr) { Out.Add(C[TEXT("id")].S()); }
	if (!Guest.IsNull() && P(GuestId()).Flags.FindRef(TEXT("met"))) { Out.Add(GuestId()); } // nobody knows them before that
	return Out;
}

TArray<FString> UWRGame::GetPresentCompanions() const
{
	if (!D.IsValid()) { return TArray<FString>(); }
	if (Day > 0 || Phase == TEXT("ending")) { return Aboard(); }
	// In the opening: everyone who has not been refused or lost, and (once boarding starts) is not still trapped.
	TArray<FString> Out;
	for (const FWRJ& C : GetCrew().Arr)
	{
		const FString& Id = C[TEXT("id")].S();
		if (Left.Contains(Id) || SalvLost.Contains(Id)) { continue; }
		if (bBoardingStarted && C[TEXT("needsFreed")].Truthy() && !SalvFreed.Contains(Id)) { continue; }
		Out.Add(Id);
	}
	return Out;
}

bool UWRGame::IsAsleep(const FString& Id) const
{
	const FWRPerson* Pn = People.Find(Id);
	if (!Pn || !Pn->bAlive) { return false; }
	// the words come first: whoever is said to be asleep is, also while something out there speaks with their voice
	for (const FString& Para : Screen.Paras)
	{
		for (const TCHAR* Says : { TEXT("'s asleep"), TEXT(" is asleep"), TEXT(" is still asleep") }) { if (Para.Contains(Pn->Short + Says, ESearchCase::CaseSensitive)) { return true; } }
	}
	if (!bWatchSet || Phase != TEXT("night") || Id == TEXT("player")) { return false; }
	if (Guards.Contains(Id) && Pn->bAwake) { return false; }
	for (const FString& Para : Screen.Paras)
	{
		FString Speaker;
		if (WRLines::Unmark(Para, Speaker).Contains(Pn->Short, ESearchCase::CaseSensitive) || Speaker == Id) { return false; }
	}
	return true;
}

bool UWRGame::IsPinned(const FString& Id) const
{
	return D.IsValid() && Day <= 0 && Phase != TEXT("ending") && GetCrew().FindId(Id)[TEXT("needsFreed")].Truthy() && !SalvFreed.Contains(Id);
}

// ================================================================== headless helpers

FString UWRGame::DescribeScreen() const
{
	const FWRScreen& S = Screen;
	static const TCHAR* TypeNames[] = { TEXT("scene"), TEXT("pick"), TEXT("ration"), TEXT("scavenge"), TEXT("ending"), TEXT("watch") };
	FString Out = FString::Printf(TEXT("#%s|%s|%s|%s|%d\n"), TypeNames[(int32)S.Type], *S.Title, *S.Stage, *S.Cine, S.bMap ? 1 : 0);
	for (const FString& Pa : S.Paras) { Out += TEXT("P:") + Pa + TEXT("\n"); }
	if (!S.Because.IsEmpty()) { Out += TEXT("BC:") + S.Because + TEXT("\n"); }
	for (const FString& N : S.Notes) { Out += TEXT("N:") + N + TEXT("\n"); }
	for (const FWRChoice& C : S.Choices) { Out += FString::Printf(TEXT("C:%s|%s|%d|%s\n"), *C.Id, *C.Label, C.bLocked ? 1 : 0, *C.Hint); }
	if (S.Type == EWRScreenType::Pick)
	{
		for (const FWRPickOption& O : S.Options) { Out += FString::Printf(TEXT("O:%s|%s\n"), *O.Id, *O.Label); }
		Out += FString::Printf(TEXT("M:%d|%d|%s|%s\n"), S.Min, S.Max, *S.Confirm, *S.None);
	}
	else if (S.Type == EWRScreenType::Ration)
	{
		for (const FWRRationPerson& R : S.People) { Out += FString::Printf(TEXT("R:%s|%s|%d\n"), *R.Id, *R.Name, R.Hunger); }
		Out += FString::Printf(TEXT("K:%d|%d\n"), S.StockFood, S.StockWater);
	}
	else if (S.Type == EWRScreenType::Scavenge)
	{
		for (const FWRPickup& Pk : S.Pickups) { Out += FString::Printf(TEXT("U:%s|%s|%s|%d\n"), *Pk.Kind, *Pk.Item, *Pk.Label, Pk.Reach); }
		Out += FString::Printf(TEXT("T:%d|%d|%s|%d|%d|%s\n"), S.TimeLimit, S.CarryLimit, *S.Site, S.SiteSeed, S.bGlow ? 1 : 0, *FString::Join(S.Scavengers, TEXT(",")));
	}
	else if (S.Type == EWRScreenType::Watch)
	{
		Out += FString::Printf(TEXT("W:%s|%s|%d|%s|%s|%s|%d|%d|%d\n"), *S.WatchMode, *S.WatchUp, S.bWatchStray ? 1 : 0, *S.WatchHelper, *FString::Join(S.WatchLow, TEXT(",")), *FString::Join(S.WatchSleepers, TEXT(",")), S.WatchWind, S.bWatchDog ? 1 : 0, S.WatchSeed);
	}
	else if (S.Type == EWRScreenType::Ending)
	{
		Out += FString::Printf(TEXT("E:%s|%lld\n"), *S.Result, S.Seed);
		for (const FString& B : S.BadParas) { Out += TEXT("B:") + B + TEXT("\n"); }
		Out += TEXT("LT:") + S.LedgerTitle + TEXT("\n");
		Out += TEXT("LI:") + S.LedgerIntro + TEXT("\n");
		for (const FWRLedgerEntry& L : S.Ledger) { Out += FString::Printf(TEXT("L:%s|%s\n"), *L.Name, *L.Line); }
		for (const FWREpilogue& Ep : S.Epilogues) { Out += FString::Printf(TEXT("EP:%s|%s|%s\n"), *Ep.Name, *Ep.Id, *Ep.Text); }
		for (const FWRRoadEntry& R : S.Road) { Out += FString::Printf(TEXT("RD:%d|%s|%s\n"), R.Day, *R.Text, *R.Came); }
		Out += TEXT("PL:") + S.PlayerText + TEXT("\n");
	}
	return Out;
}

FString UWRGame::AutoStep(uint32& PolicyState)
{
	const FWRScreen S = Screen;
	if (S.Type == EWRScreenType::Scene)
	{
		TArray<FString> Open;
		for (const FWRChoice& C : S.Choices) { if (!C.bLocked) { Open.Add(C.Id); } }
		if (!Open.Num()) { return TEXT("> !no open choice"); }
		const FString Id = Open[FMath::FloorToInt32(Mulberry(PolicyState) * Open.Num())];
		ActChoice(Id);
		return TEXT("> ") + Id;
	}
	if (S.Type == EWRScreenType::Pick)
	{
		TArray<FString> Ids;
		for (const FWRPickOption& O : S.Options) { Ids.Add(O.Id); }
		const int32 N = FMath::FloorToInt32(Mulberry(PolicyState) * (FMath::Min(S.Max, Ids.Num()) + 1));
		for (int32 k = 0; k < N; ++k)
		{
			const int32 j = k + FMath::FloorToInt32(Mulberry(PolicyState) * (Ids.Num() - k));
			Ids.Swap(k, j);
		}
		Ids.SetNum(N);
		ActPick(Ids);
		return TEXT("> ") + FString::Join(Ids, TEXT(","));
	}
	if (S.Type == EWRScreenType::Ration)
	{
		TMap<FString, FString> Lv;
		for (const FWRRationPerson& R : S.People)
		{
			Lv.Add(R.Id, S.Levels[FMath::FloorToInt32(Mulberry(PolicyState) * S.Levels.Num())].Id);
		}
		int32 Food = 0, Water = 0;
		RationCost(Lv, Food, Water);
		if (Food > S.StockFood || Water > S.StockWater)
		{
			for (const FWRRationPerson& R : S.People) { Lv.Add(R.Id, TEXT("none")); }
		}
		TArray<FString> Bits;
		for (const FWRRationPerson& R : S.People) { Bits.Add(R.Id + TEXT("=") + Lv[R.Id]); }
		ActRation(Lv);
		return TEXT("> ") + FString::Join(Bits, TEXT(","));
	}
	if (S.Type == EWRScreenType::Scavenge)
	{
		TArray<int32> Picked;
		TArray<FString> Bits;
		for (int32 i = 0; i < S.Pickups.Num(); ++i)
		{
			if (Mulberry(PolicyState) < 0.7 && Picked.Num() < S.CarryLimit) { Picked.Add(i); Bits.Add(FString::FromInt(i)); }
		}
		const bool bLate = Mulberry(PolicyState) < 0.1;
		ActScavenge(Picked, bLate);
		return TEXT("> ") + FString::Join(Bits, TEXT(",")) + (bLate ? TEXT("|late") : TEXT("|in time"));
	}
	if (S.Type == EWRScreenType::Watch)
	{
		const bool bSkip = Mulberry(PolicyState) < 0.2;
		const int32 Fire = FMath::FloorToInt32(Mulberry(PolicyState) * 101), Way = FMath::FloorToInt32(Mulberry(PolicyState) * 4);
		FString Sat, Found;
		if (Mulberry(PolicyState) < 0.5 && S.WatchLow.Num()) { Sat = S.WatchLow[FMath::FloorToInt32(Mulberry(PolicyState) * S.WatchLow.Num())]; }
		const bool bFroze = Mulberry(PolicyState) < 0.1;
		if (!S.WatchUp.IsEmpty()) { Found = S.bWatchStray ? (Way ? TEXT("back") : TEXT("")) : Way == 0 ? TEXT("back") : Way == 1 ? TEXT("late") : Way == 2 ? TEXT("lost") : TEXT(""); }
		if (bSkip) { SkipWatch(); return TEXT("> sit"); }
		ActWatch(Fire, Found, Sat, bFroze);
		return FString::Printf(TEXT("> %d|%s|%s|%d"), Fire, *Found, *Sat, bFroze ? 1 : 0);
	}
	return TEXT("> !ending");
}
