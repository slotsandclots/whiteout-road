// Hold, the strange finds, the map and the events the game builds itself. Follows reference/engine.js function by function,
// like WRGame.cpp: change a rule in both places and run tools/check/cpp-check/run.sh.
#include "WRGame.h"
#include "WhiteoutRoad.h"

namespace
{
	FString WRHHours(int32 N) { return FString::Printf(TEXT("%d %s"), N, N == 1 ? TEXT("hour") : TEXT("hours")); }
	FWRJ WRHStr(const FString& S) { FWRJ V; V.Type = FWRJ::EType::Str; V.Str = S; return V; }
	FWRJ WRHNum(double N) { FWRJ V; V.Type = FWRJ::EType::Num; V.Num = N; return V; }
	FWRJ WRHObj() { FWRJ V; V.Type = FWRJ::EType::Obj; return V; }
	FWRJ WRHArr() { FWRJ V; V.Type = FWRJ::EType::Arr; return V; }
	void WRHSet(FWRJ& O, const TCHAR* Key, const FWRJ& Val) { O.Keys.Add(Key); O.Vals.Add(Val); }
	void WRHAdd(FWRJ& O, const FWRJ& More) { for (const FWRJ& X : More.Arr) { O.Arr.Add(X); } }
	FWRJ WRHFx(const TCHAR* Op, const TCHAR* Key, const FWRJ& Val) { FWRJ F = WRHObj(); WRHSet(F, TEXT("op"), WRHStr(Op)); WRHSet(F, Key, Val); return F; }

	/** The same tree with the stranger's name and voice filled in. fill() in the reference. */
	FWRJ WRHFill(const FWRJ& X, const FWRJ& St)
	{
		FWRJ Out = X;
		Out.Str = X.Str.Replace(TEXT("@st "), *(TEXT("@") + St[TEXT("speaker")].S() + TEXT(" ")), ESearchCase::CaseSensitive).Replace(TEXT("{st}"), *St[TEXT("name")].S(), ESearchCase::CaseSensitive);
		for (FWRJ& Y : Out.Arr) { Y = WRHFill(FWRJ(Y), St); }
		for (FWRJ& Y : Out.Vals) { Y = WRHFill(FWRJ(Y), St); }
		return Out;
	}
	bool WRHFits(const TArray<const FWRJ*>& Parts)
	{
		for (const FWRJ* P : Parts) { for (const FWRJ& No : (*P)[TEXT("not")].Arr) { for (const FWRJ* Q : Parts) { if ((*Q)[TEXT("id")].S() == No.S()) { return false; } } } }
		return true;
	}
	TArray<const FWRJ*> WRHBacksOf(const FWRJ& Parts, const FWRJ& Secret, const FWRJ& Want, const TCHAR* After)
	{
		TArray<const FWRJ*> Out;
		const FWRJ& Only = Secret[TEXT("backs")][After];
		for (const FWRJ& B : Parts[TEXT("back")].Arr) { if (B[TEXT("after")].S() == After && !Want[TEXT("notBack")].Includes(B[TEXT("id")].S()) && (!Only.Truthy() || Only.Includes(B[TEXT("id")].S()))) { Out.Add(&B); } }
		return Out;
	}

	/** One meeting, the same with the question already asked, and the ways it comes back. stranger() in the reference. */
	void WRHStranger(FWRJ& Out, const FWRJ& Parts, const FWRJ& Who, const FWRJ& Want, const FWRJ& Secret, const FWRJ& Where, const TArray<const FWRJ*>& Backs)
	{
		const FString Id = TEXT("b_") + Who[TEXT("id")].S() + TEXT("_") + Want[TEXT("id")].S() + TEXT("_") + Secret[TEXT("id")].S();
		const auto Mark = [&Id](FWRJ& Fx, const FString& Then, const FWRJ& Text)
		{
			if (Then.IsEmpty()) { return; }
			FWRJ F = WRHFx(TEXT("mark"), TEXT("id"), WRHStr(Id + TEXT("_") + Then));
			WRHSet(F, TEXT("text"), WRHStr(TEXT("You ") + Text.S() + TEXT(".")));
			Fx.Arr.Add(F);
		};
		const auto Outcome = [](const FWRJ& Text, const FWRJ& Fx, const FWRJ& W, const TCHAR* Cine)
		{
			FWRJ O = WRHObj();
			WRHSet(O, TEXT("text"), Text); WRHSet(O, TEXT("fx"), Fx); WRHSet(O, TEXT("w"), W); WRHSet(O, TEXT("cine"), WRHStr(Cine));
			return O;
		};
		const auto Both = [](const FWRJ& A, const FWRJ& B) { FWRJ L = WRHArr(); WRHAdd(L, A); WRHAdd(L, B); return L; };
		const auto Option = [](const FString& OptId, const FWRJ& Label, const FWRJ& Hint, const FWRJ& Requires, const FWRJ& Outcomes)
		{
			FWRJ C = WRHObj();
			WRHSet(C, TEXT("id"), WRHStr(OptId)); WRHSet(C, TEXT("label"), Label);
			if (Hint.Truthy()) { WRHSet(C, TEXT("hint"), Hint); }
			if (Requires.Truthy()) { WRHSet(C, TEXT("requires"), Requires); }
			WRHSet(C, TEXT("outcomes"), Outcomes);
			return C;
		};
		FWRJ Act = WRHArr();
		{
			FWRJ Fx = Both(Want[TEXT("fx")], Secret[TEXT("paidFx")]), Os = WRHArr();
			Mark(Fx, Secret.Has(TEXT("after")) && Secret[TEXT("after")].IsNull() ? FString() : FString(TEXT("helped")), Want[TEXT("did")]);
			Os.Arr.Add(Outcome(Both(Want[TEXT("yes")], Secret[TEXT("paid")]), Fx, WRHNum(1), TEXT("scene")));
			Act.Arr.Add(Option(TEXT("give"), Want[TEXT("label")], Secret[TEXT("hint")].Truthy() ? Secret[TEXT("hint")] : Parts[TEXT("hint")], Want[TEXT("requires")], Os));
		}
		const FWRJ& X = Secret[TEXT("solve")];
		if (X.Truthy())
		{
			FWRJ Os = WRHArr();
			for (const FWRJ& O : X[TEXT("outcomes")].Arr) { FWRJ Fx = O[TEXT("fx")]; Mark(Fx, O[TEXT("then")].S(), X[TEXT("did")]); Os.Arr.Add(Outcome(O[TEXT("text")], Fx, O[TEXT("w")], TEXT("scene"))); }
			Act.Arr.Add(Option(X[TEXT("id")].S(), X[TEXT("label")], X[TEXT("hint")], X[TEXT("requires")], Os));
		}
		FWRJ NoFx = Secret[TEXT("refusedFx")], NoOs = WRHArr();
		Mark(NoFx, TEXT("refused"), Want[TEXT("didnt")]);
		NoOs.Arr.Add(Outcome(Both(Want[TEXT("no")], Secret[TEXT("refused")]), NoFx, WRHNum(1), TEXT("scene")));
		const FWRJ No = Option(TEXT("no"), WRHStr(TEXT("Say no")), FWRJ(), FWRJ(), NoOs);
		FWRJ AskText = WRHArr(), AskFx = WRHArr(), AskOs = WRHArr();
		AskText.Arr.Add(WRHStr(TEXT("@you Are you cold?"))); WRHAdd(AskText, Secret[TEXT("cold")].Truthy() ? Secret[TEXT("cold")] : Who[TEXT("cold")]);
		AskFx.Arr.Add(WRHFx(TEXT("next"), TEXT("event"), WRHStr(Id + TEXT("_cold"))));
		AskOs.Arr.Add(Outcome(AskText, AskFx, WRHNum(1), TEXT("vignette")));
		const FWRJ Ask = Option(TEXT("cold"), WRHStr(TEXT("Ask if they're cold")), FWRJ(), FWRJ(), AskOs);

		const auto Made = [](const FString& EvId, const FString& Deck, const FString& Title, const FWRJ& Stage, const FWRJ& If, const FWRJ& Weight, const FWRJ& See, const FWRJ& Text, const FWRJ& Choices)
		{
			FWRJ E = WRHObj();
			WRHSet(E, TEXT("id"), WRHStr(EvId)); WRHSet(E, TEXT("deck"), WRHStr(Deck)); WRHSet(E, TEXT("title"), WRHStr(Title)); WRHSet(E, TEXT("stage"), Stage); WRHSet(E, TEXT("if"), If);
			WRHSet(E, TEXT("weight"), Weight); WRHSet(E, TEXT("see"), See); WRHSet(E, TEXT("text"), Text); WRHSet(E, TEXT("choices"), Choices);
			return E;
		};
		const FString Title = TEXT("Somebody on the road");
		FWRJ Text = WRHArr(), All = Act, Again = Act;
		WRHAdd(Text, Where[TEXT("text")]); WRHAdd(Text, Who[TEXT("hello")]); Text.Arr.Add(WRHStr(TEXT("@you What do you need?"))); WRHAdd(Text, Want[TEXT("ask")]); WRHAdd(Text, Secret[TEXT("clue")]);
		All.Arr.Add(Ask); All.Arr.Add(No); Again.Arr.Add(No);
		FWRJ Then = WRHArr();
		Then.Arr.Add(WRHStr(TEXT("@you All right. Give me a second."))); Then.Arr.Add(WRHStr(TEXT("@st Take your time.")));
		TArray<FWRJ> Es;
		FWRJ Only = WRHObj(); // some of them only make sense on the way to the port
		if (Want[TEXT("port")].Truthy()) { FWRJ To = WRHArr(); To.Arr.Add(WRHStr(TEXT("port"))); WRHSet(Only, TEXT("dest"), To); }
		Es.Add(Made(Id, Where[TEXT("deck")].S(), Title, Where[TEXT("stage")], Only, Parts[TEXT("weight")][Where[TEXT("deck")].S()], Where[TEXT("see")], Text, All));
		Es.Add(Made(Id + TEXT("_cold"), TEXT("special"), Title, Where[TEXT("stage")], WRHObj(), WRHNum(1), Where[TEXT("see")], Then, Again));
		for (const FWRJ* BP : Backs)
		{
			const FWRJ& B = *BP;
			const FString MarkId = Id + TEXT("_") + B[TEXT("after")].S();
			FWRJ If = B[TEXT("if")].Truthy() ? B[TEXT("if")] : WRHObj(), Before = WRHArr(), Answer = WRHObj(), Answers = WRHArr();
			Before.Arr.Add(WRHStr(MarkId)); WRHSet(If, TEXT("markBefore"), Before);
			WRHSet(Answer, TEXT("mark"), WRHStr(MarkId)); WRHSet(Answer, TEXT("met"), Who[TEXT("name")]); Answers.Arr.Add(Answer);
			FWRJ E = Made(Id + TEXT("_") + B[TEXT("id")].S(), B[TEXT("deck")].S(), B[TEXT("title")].S(), B[TEXT("stage")], If, Parts[TEXT("weight")][TEXT("back")], B[TEXT("see")], B[TEXT("text")], B[TEXT("choices")]);
			WRHSet(E, TEXT("answers"), Answers);
			Es.Add(E);
		}
		for (const FWRJ& E : Es) { Out.Arr.Add(WRHFill(E, Who)); }
	}

	/** Something good at a stop, and what is wrong with it. twistOf() in the reference. */
	FWRJ WRHTwist(const FWRJ& Parts, const FWRJ& Good, const FWRJ& Bad)
	{
		const auto Both = [](const FWRJ& A, const FWRJ& B) { FWRJ L = WRHArr(); WRHAdd(L, A); WRHAdd(L, B); return L; };
		const auto Outcome = [](const FWRJ& Text, const FWRJ& Fx, const FWRJ& W)
		{
			FWRJ O = WRHObj();
			WRHSet(O, TEXT("text"), Text); WRHSet(O, TEXT("fx"), Fx); WRHSet(O, TEXT("w"), W); WRHSet(O, TEXT("cine"), WRHStr(TEXT("vignette")));
			return O;
		};
		const FWRJ& C = Bad[TEXT("careful")];
		FWRJ Take = WRHObj(), Careful = WRHObj(), Leave = WRHObj(), Os = WRHArr(), Os2 = WRHArr(), Os3 = WRHArr(), Choices = WRHArr();
		for (const FWRJ& O : Bad[TEXT("outcomes")].Arr) { Os.Arr.Add(Outcome(O[TEXT("text")], Both(Good[TEXT("fx")], O[TEXT("fx")]), O[TEXT("w")])); }
		WRHSet(Take, TEXT("id"), WRHStr(TEXT("take"))); WRHSet(Take, TEXT("label"), Good[TEXT("take")]); WRHSet(Take, TEXT("hint"), Bad[TEXT("hint")]); WRHSet(Take, TEXT("outcomes"), Os);
		Os2.Arr.Add(Outcome(C[TEXT("text")], Both(C[TEXT("fx")], Good[C[TEXT("half")].Truthy() ? TEXT("half") : TEXT("fx")]), WRHNum(1)));
		WRHSet(Careful, TEXT("id"), WRHStr(TEXT("careful"))); WRHSet(Careful, TEXT("label"), C[TEXT("label")]);
		if (C[TEXT("hint")].Truthy()) { WRHSet(Careful, TEXT("hint"), C[TEXT("hint")]); }
		if (C[TEXT("requires")].Truthy()) { WRHSet(Careful, TEXT("requires"), C[TEXT("requires")]); }
		WRHSet(Careful, TEXT("outcomes"), Os2);
		Os3.Arr.Add(Outcome(Parts[TEXT("leave")][(Good[TEXT("id")].S().Len() + Bad[TEXT("id")].S().Len()) % Parts[TEXT("leave")].Len()], WRHArr(), WRHNum(1)));
		WRHSet(Leave, TEXT("id"), WRHStr(TEXT("leave"))); WRHSet(Leave, TEXT("label"), WRHStr(TEXT("Leave it alone"))); WRHSet(Leave, TEXT("outcomes"), Os3);
		Choices.Arr.Add(Take); Choices.Arr.Add(Careful); Choices.Arr.Add(Leave);
		FWRJ E = WRHObj();
		WRHSet(E, TEXT("id"), WRHStr(TEXT("t_") + Good[TEXT("id")].S() + TEXT("_") + Bad[TEXT("id")].S())); WRHSet(E, TEXT("deck"), WRHStr(TEXT("twist"))); WRHSet(E, TEXT("title"), WRHStr(TEXT("Before you look around")));
		WRHSet(E, TEXT("stage"), WRHStr(TEXT("back_room"))); WRHSet(E, TEXT("if"), WRHObj()); WRHSet(E, TEXT("weight"), Parts[TEXT("weight")][TEXT("twist")]); WRHSet(E, TEXT("see"), WRHStr(TEXT("Something useful, and something wrong with it.")));
		WRHSet(E, TEXT("text"), Both(Good[TEXT("find")], Bad[TEXT("text")])); WRHSet(E, TEXT("choices"), Choices);
		return E;
	}

	/** The ways somebody met in a built stop can come back. stopBacks() in the reference. */
	TArray<const FWRJ*> WRHStopBacks(const FWRJ& Parts, const FWRJ& Here, const TCHAR* After)
	{
		TArray<const FWRJ*> Out;
		for (const FWRJ& B : Parts[TEXT("back")].Arr) { if (B[TEXT("after")].S() == After && Here[TEXT("backs")][After].Includes(B[TEXT("id")].S())) { Out.Add(&B); } }
		return Out;
	}

	FString WRHStopId(const FWRJ& Place, const FWRJ& Before, const FWRJ& Here, const FWRJ& Hidden, const FWRJ& Wrong)
	{
		return TEXT("p_") + Place[TEXT("id")].S() + TEXT("_") + Before[TEXT("id")].S() + TEXT("_") + Here[TEXT("id")].S() + TEXT("_") + Hidden[TEXT("id")].S() + TEXT("_") + Wrong[TEXT("id")].S();
	}

	/** A whole stop: a place, what happened there, who is there now, what is hidden, and what is wrong. builtStop() in the reference. */
	void WRHStop(FWRJ& Out, const FWRJ& Parts, const FWRJ& Place, const FWRJ& Before, const FWRJ& Here, const FWRJ& Hidden, const FWRJ& Wrong, const TArray<const FWRJ*>& Backs)
	{
		const FString Id = WRHStopId(Place, Before, Here, Hidden, Wrong);
		const auto Join = [](const TArray<const FWRJ*>& Lists) { FWRJ L = WRHArr(); for (const FWRJ* X : Lists) { WRHAdd(L, *X); } return L; };
		const auto Mark = [&Id](FWRJ& Fx, const TCHAR* Then, const FWRJ& Did)
		{
			if (!Did.Truthy()) { return; }
			FWRJ F = WRHFx(TEXT("mark"), TEXT("id"), WRHStr(Id + TEXT("_") + Then));
			WRHSet(F, TEXT("text"), WRHStr(TEXT("You ") + Did.S() + TEXT(".")));
			Fx.Arr.Add(F);
		};
		const auto Outcome = [](const FWRJ& Text, const FWRJ& Fx, const FWRJ& W, const TCHAR* Cine)
		{
			FWRJ O = WRHObj();
			WRHSet(O, TEXT("text"), Text); WRHSet(O, TEXT("fx"), Fx); WRHSet(O, TEXT("w"), W); WRHSet(O, TEXT("cine"), WRHStr(Cine));
			return O;
		};
		const auto Option = [](const TCHAR* Key, const FWRJ& Label, const FWRJ& Hint, const FWRJ& Requires, const FWRJ& Outcomes)
		{
			FWRJ Opt = WRHObj();
			WRHSet(Opt, TEXT("id"), WRHStr(Key)); WRHSet(Opt, TEXT("label"), Label);
			if (Hint.Truthy()) { WRHSet(Opt, TEXT("hint"), Hint); }
			if (Requires.Truthy()) { WRHSet(Opt, TEXT("requires"), Requires); }
			WRHSet(Opt, TEXT("outcomes"), Outcomes);
			return Opt;
		};
		const FWRJ& Deal = Here[TEXT("deal")];
		const FWRJ& Caught = Here[TEXT("caught")];
		const FWRJ& Answer = Wrong[TEXT("answer")];
		FWRJ Choices = WRHArr();
		if (Deal.Truthy())
		{
			FWRJ Fx = Join({ &Deal[TEXT("fx")], &Hidden[TEXT("fx")] }), Os = WRHArr();
			Mark(Fx, TEXT("helped"), Deal[TEXT("did")]);
			Os.Arr.Add(Outcome(Join({ &Deal[TEXT("text")], &Hidden[Here[TEXT("name")].Truthy() && !Deal[TEXT("finds")].Truthy() ? TEXT("told") : TEXT("find")] }), Fx, WRHNum(1), TEXT("scene")));
			Choices.Arr.Add(Option(TEXT("deal"), Deal[TEXT("label")], Deal[TEXT("hint")], Deal[TEXT("requires")], Os));
		}
		{
			FWRJ Os = WRHArr();
			for (const FWRJ& O : Wrong[TEXT("outcomes")].Arr)
			{
				FWRJ Fx = Join({ &Before[TEXT("search")][TEXT("fx")], &Hidden[TEXT("fx")], &O[TEXT("fx")], &Caught[TEXT("fx")] });
				Mark(Fx, TEXT("refused"), Caught[TEXT("did")]);
				Os.Arr.Add(Outcome(Join({ &Hidden[TEXT("find")], &O[TEXT("text")], &Caught[TEXT("text")] }), Fx, O[TEXT("w")], TEXT("scene")));
			}
			const FWRJ Hint = Caught[TEXT("hint")].Truthy() ? WRHStr(Caught[TEXT("hint")].S() + TEXT(" ") + Wrong[TEXT("hint")].S()) : Wrong[TEXT("hint")];
			Choices.Arr.Add(Option(TEXT("search"), Before[TEXT("search")][TEXT("label")], Hint, FWRJ(), Os));
		}
		{
			FWRJ Os = WRHArr();
			for (const FWRJ& O : Answer[TEXT("outcomes")].Arr) { Os.Arr.Add(Outcome(O[TEXT("text")], O[TEXT("fx")], O[TEXT("w")], TEXT("scene"))); }
			Choices.Arr.Add(Option(TEXT("answer"), Answer[TEXT("label")], Answer[TEXT("hint")], Answer[TEXT("requires")], Os));
		}
		{
			FWRJ Os = WRHArr();
			Os.Arr.Add(Outcome(Here[TEXT("leave")], WRHArr(), WRHNum(1), TEXT("vignette")));
			Choices.Arr.Add(Option(TEXT("leave"), WRHStr(TEXT("Leave it, and go back to the car")), FWRJ(), FWRJ(), Os));
		}
		FWRJ If = WRHObj(), Types = WRHArr(), E = WRHObj();
		Types.Arr.Add(Place[TEXT("type")]); WRHSet(If, TEXT("nodeType"), Types);
		if (Wrong[TEXT("from")].Truthy()) { WRHSet(If, TEXT("dayMin"), Wrong[TEXT("from")]); }
		if (Hidden[TEXT("noItem")].Truthy()) { WRHSet(If, TEXT("noItem"), Hidden[TEXT("noItem")]); }
		WRHSet(E, TEXT("id"), WRHStr(Id)); WRHSet(E, TEXT("deck"), WRHStr(TEXT("stop"))); WRHSet(E, TEXT("title"), Place[TEXT("title")]); WRHSet(E, TEXT("stage"), Place[TEXT("stage")]);
		WRHSet(E, TEXT("if"), If); WRHSet(E, TEXT("weight"), Parts[TEXT("weight")][TEXT("stop")]); WRHSet(E, TEXT("see"), Place[TEXT("see")]);
		WRHSet(E, TEXT("glimpse"), Join({ &Place[TEXT("glimpse")], &Here[TEXT("sign")] }));
		WRHSet(E, TEXT("text"), Join({ &Place[TEXT("text")], &Before[TEXT("text")], &Here[TEXT("text")], &Wrong[TEXT("text")] })); WRHSet(E, TEXT("choices"), Choices);
		Out.Arr.Add(WRHFill(E, Here));
		for (const FWRJ* BP : Backs)
		{
			const FWRJ& B = *BP;
			const FString MarkId = Id + TEXT("_") + B[TEXT("after")].S();
			FWRJ BackIf = B[TEXT("if")].Truthy() ? B[TEXT("if")] : WRHObj(), Earlier = WRHArr(), Reply = WRHObj(), Replies = WRHArr(), BackEv = WRHObj();
			Earlier.Arr.Add(WRHStr(MarkId)); WRHSet(BackIf, TEXT("markBefore"), Earlier);
			WRHSet(Reply, TEXT("mark"), WRHStr(MarkId)); WRHSet(Reply, TEXT("met"), Here[TEXT("name")]); Replies.Arr.Add(Reply);
			WRHSet(BackEv, TEXT("id"), WRHStr(Id + TEXT("_") + B[TEXT("id")].S())); WRHSet(BackEv, TEXT("deck"), B[TEXT("deck")]); WRHSet(BackEv, TEXT("title"), B[TEXT("title")]); WRHSet(BackEv, TEXT("stage"), B[TEXT("stage")]);
			WRHSet(BackEv, TEXT("if"), BackIf); WRHSet(BackEv, TEXT("weight"), Parts[TEXT("weight")][TEXT("back")]); WRHSet(BackEv, TEXT("see"), B[TEXT("see")]);
			WRHSet(BackEv, TEXT("answers"), Replies); WRHSet(BackEv, TEXT("text"), B[TEXT("text")]); WRHSet(BackEv, TEXT("choices"), B[TEXT("choices")]);
			Out.Arr.Add(WRHFill(BackEv, Here));
		}
	}

	/** Draws a part this run has not used yet, while there is one. */
	struct FWRPartHat
	{
		const FWRJ& Parts;
		uint32 State;
		TMap<FString, TArray<FString>> Used;
		/** Parts the profile has not opened yet, as key:id. */
		const TArray<FString>& Shut;
		const FWRJ& Draw(const TCHAR* Key, TFunctionRef<bool(const FWRJ&)> Ok)
		{
			TArray<FString>& U = Used.FindOrAdd(Key);
			TArray<const FWRJ*> L, Fresh;
			for (const FWRJ& X : Parts[Key].Arr) { if (!Shut.Contains(FString(Key) + TEXT(":") + X[TEXT("id")].S()) && Ok(X)) { L.Add(&X); if (!U.Contains(X[TEXT("id")].S())) { Fresh.Add(&X); } } }
			if (Fresh.Num()) { L = Fresh; }
			const FWRJ& X = *L[FMath::FloorToInt32(UWRGame::Mulberry(State) * L.Num())];
			U.Add(X[TEXT("id")].S());
			return X;
		}
	};
}

/** The events this run can meet that nobody wrote as a whole. builtEvents() in the reference. */
void UWRGame::BuildEvents()
{
	Built = WRHArr();
	const FWRJ& Parts = D->Parts;
	if (Parts.IsNull() || !HoldOn()) { return; }
	FWRPartHat Hat{ Parts, Seed ^ 0x3F1D88E5u, {}, KeptIn.Locked };
	const auto Any = [](const FWRJ&) { return true; };
	for (const TCHAR* Deck : { TEXT("road"), TEXT("night") })
	{
		for (int32 i = 0; i < Parts[TEXT("perRun")][Deck].I(); ++i)
		{
			const FWRJ& Where = Hat.Draw(TEXT("where"), [Deck](const FWRJ& X) { return X[TEXT("deck")].S() == Deck; });
			const FWRJ& Who = Hat.Draw(TEXT("who"), [&Where](const FWRJ& X) { return WRHFits({ &X, &Where }); });
			const FWRJ& Secret = Hat.Draw(TEXT("secret"), [&Who, &Where](const FWRJ& X) { return WRHFits({ &X, &Who, &Where }); });
			const FWRJ& Want = Hat.Draw(TEXT("want"), [&Who, &Secret, &Where](const FWRJ& X) { return WRHFits({ &X, &Secret, &Who, &Where }); });
			TArray<const FWRJ*> Backs;
			for (const TCHAR* After : { TEXT("helped"), TEXT("refused") })
			{
				const TArray<const FWRJ*> L = WRHBacksOf(Parts, Secret, Want, After);
				if (L.Num()) { Backs.Add(L[FMath::FloorToInt32(Mulberry(Hat.State) * L.Num())]); }
			}
			WRHStranger(Built, Parts, Who, Want, Secret, Where, Backs);
		}
	}
	for (int32 i = 0; i < Parts[TEXT("perRun")][TEXT("twist")].I(); ++i)
	{
		const FWRJ& Good = Hat.Draw(TEXT("goods"), Any);
		const FWRJ& Bad = Hat.Draw(TEXT("catch"), Any);
		const FWRJ E = WRHTwist(Parts, Good, Bad);
		if (Built.FindId(E[TEXT("id")].S()).IsNull()) { Built.Arr.Add(E); }
	}
	// so many whole stops for each kind of road
	for (int32 i = 0; i < Parts[TEXT("perRun")][TEXT("stop")].I(); ++i)
	{
		for (const TCHAR* Type : { TEXT("highway"), TEXT("town"), TEXT("backroads"), TEXT("cabin") })
		{
			const FWRJ& Place = Hat.Draw(TEXT("place"), [Type](const FWRJ& X) { return X[TEXT("type")].S() == Type; });
			const FWRJ& Here = Hat.Draw(TEXT("here"), [&](const FWRJ& X) { return WRHFits({ &X, &Place }); });
			const FWRJ& Wrong = Hat.Draw(TEXT("wrong"), [&](const FWRJ& X) { return WRHFits({ &X, &Place, &Here }); });
			const FWRJ& Before = Hat.Draw(TEXT("before"), [&](const FWRJ& X) { return WRHFits({ &X, &Place, &Here, &Wrong }); });
			const FWRJ& Hidden = Hat.Draw(TEXT("hidden"), [&](const FWRJ& X) { return WRHFits({ &X, &Place, &Here, &Wrong, &Before }); });
			TArray<const FWRJ*> Backs;
			for (const TCHAR* After : { TEXT("helped"), TEXT("refused") })
			{
				const TArray<const FWRJ*> L = WRHStopBacks(Parts, Here, After);
				if (L.Num()) { Backs.Add(L[FMath::FloorToInt32(Mulberry(Hat.State) * L.Num())]); }
			}
			if (Built.FindId(WRHStopId(Place, Before, Here, Hidden, Wrong)).IsNull()) { WRHStop(Built, Parts, Place, Before, Here, Hidden, Wrong, Backs); }
		}
	}
}

/** A map made for this run: madeMap() in the reference. No place twice, and the roads between two days never cross. */
void UWRGame::MakeMap(uint32 State)
{
	const FWRJ& M = D->Map;
	const FWRJ& G = M[TEXT("gen")];
	const auto Draw = [&State](int32 N) { return FMath::FloorToInt32(Mulberry(State) * N); };
	const int32 Days = G[TEXT("stops")].Len();
	TArray<FString> UsedIds;
	TArray<TArray<FWRJ>> Rows;
	Rows.AddDefaulted_GetRef().Add(M[TEXT("nodes")].FindId(M[TEXT("start")].S()));
	for (int32 Dy = 1; Dy <= Days; ++Dy)
	{
		const FWRJ& Counts = G[TEXT("stops")][Dy - 1];
		const int32 N = Counts[Draw(Counts.Len())].I();
		TArray<FWRJ> Row;
		while (Row.Num() < N)
		{
			TArray<const FWRJ*> Fresh, Second; // two of a kind at the most: the signs say north and south
			for (const FWRJ& Pl : M[TEXT("places")].Arr)
			{
				bool bOn = false;
				for (const FWRJ& X : Pl[TEXT("on")].Arr) { bOn = bOn || X.I() == Dy; }
				if (!bOn || !IsOpen(TEXT("place"), Pl[TEXT("id")].S()) || UsedIds.Contains(Pl[TEXT("id")].S())) { continue; }
				int32 Same = 0;
				for (const FWRJ& Q : Row) { Same += Q[TEXT("type")].S() == Pl[TEXT("type")].S() ? 1 : 0; }
				if (Same == 0) { Fresh.Add(&Pl); }
				if (Same < 2) { Second.Add(&Pl); }
			}
			const TArray<const FWRJ*>& Pool = Fresh.Num() ? Fresh : Second;
			FWRJ Node2 = *Pool[Draw(Pool.Num())];
			UsedIds.Add(Node2[TEXT("id")].S());
			WRHSet(Node2, TEXT("day"), WRHNum(Dy));
			WRHSet(Node2, TEXT("x"), WRHNum(FMath::FloorToInt32(6 + 89.0 * Dy / (Days + 1) + 0.5)));
			WRHSet(Node2, TEXT("y"), WRHNum(FMath::FloorToInt32(100.0 * (Row.Num() + 0.5) / N + (Mulberry(State) - 0.5) * G[TEXT("jitter")].N() + 0.5)));
			WRHSet(Node2, TEXT("fuel"), G[TEXT("fuel")][Node2[TEXT("type")].S()]);
			Row.Add(Node2);
		}
		Rows.Add(Row);
	}
	{
		FWRJ Goal = M[TEXT("nodes")].FindId(M[TEXT("goal")].S());
		for (int32 k = 0; k < Goal.Keys.Num(); ++k) { if (Goal.Keys[k] == TEXT("day")) { Goal.Vals[k] = WRHNum(Days + 1); } }
		Rows.AddDefaulted_GetRef().Add(Goal);
	}
	MapNodes = WRHArr(); MapEdges = WRHArr();
	const auto Road2 = [this](const FWRJ& A, const FWRJ& B) { FWRJ E = WRHArr(); E.Arr.Add(A[TEXT("id")]); E.Arr.Add(B[TEXT("id")]); MapEdges.Arr.Add(E); };
	for (int32 r = 0; r + 1 < Rows.Num(); ++r)
	{
		const TArray<FWRJ>& A = Rows[r];
		const TArray<FWRJ>& B = Rows[r + 1];
		int32 i = 0, j = 0;
		Road2(A[0], B[0]);
		while (i < A.Num() - 1 || j < B.Num() - 1)
		{
			if (i == A.Num() - 1) { ++j; }
			else if (j == B.Num() - 1) { ++i; }
			else { const double T = Mulberry(State); if (T < 0.35) { ++i; } else if (T < 0.7) { ++j; } else { ++i; ++j; } }
			Road2(A[i], B[j]);
		}
		if (B.Num() < 2) { continue; }
		for (const FWRJ& N : A)
		{
			TArray<FString> Out;
			for (const FWRJ& E : MapEdges.Arr) { if (E[0].S() == N[TEXT("id")].S()) { Out.Add(E[1].S()); } }
			if (Out.Num() > 1 || Mulberry(State) >= G[TEXT("second")].N()) { continue; }
			int32 At = 0;
			for (int32 k = 0; k < B.Num(); ++k) { if (B[k][TEXT("id")].S() == Out[0]) { At = k; } }
			Road2(N, B[At + 1 < B.Num() ? At + 1 : At - 1]);
		}
	}
	for (const TArray<FWRJ>& Row : Rows) { for (const FWRJ& N : Row) { MapNodes.Arr.Add(N); } }
}

// ================================================================== PLACES TO END UP (places.json)
// The road starts for the port. You hear of other places on the way, one morning it splits, and each place has its own last stretch.

void UWRGame::DrawWays()
{
	uint32 State = Seed ^ 0x2B1D00F5u;
	Ways.Reset();
	TArray<const FWRJ*> Open;
	for (const FWRJ& W : D->Places[TEXT("places")].Arr) { Open.Add(&W); }
	while (Open.Num())
	{
		const int32 At = FMath::FloorToInt32(Mulberry(State) * Open.Num());
		const FWRJ* W = Open[At];
		Open.RemoveAt(At);
		const int32 Heard1 = FMath::FloorToInt32(Mulberry(State) * (*W)[TEXT("hear")].Len());
		Ways.Add(TPair<FString, int32>((*W)[TEXT("id")].S(), Heard1));
	}
}

// the first of them every run; one more from somebody you helped
TArray<FString> UWRGame::WaysKnown() const
{
	TArray<FString> Out;
	const int32 N = D->Places[TEXT("known")].I() + (bShared ? 1 : 0);
	for (const TPair<FString, int32>& W : Ways) { if (Out.Num() < N) { Out.Add(W.Key); } }
	return Out;
}

TArray<FString> UWRGame::HearOf()
{
	const FWRJ& X = D->Places;
	if (Day >= X[TEXT("day")].I() || Day > X[TEXT("known")].I() || WayDay == Day || !Ways.IsValidIndex(Day - 1)) { return TArray<FString>(); }
	WayDay = Day;
	return Say(Way(Ways[Day - 1].Key)[TEXT("hear")][Ways[Day - 1].Value], AboutCtx());
}

// everybody in the car says where they would go. Whoever gets their way trusts you more, whoever does not trusts you less, and
// somebody who had stopped trusting you may take their bag
void UWRGame::Fork(const TArray<FString>& InParas)
{
	const FWRJ& X = D->Places;
	bForked = true;
	bShared = Helped().Num() > 0 && Ways.Num() > X[TEXT("known")].I();
	const TArray<FString> Known = WaysKnown();
	const TArray<FString> Cs = Comps();
	TArray<FString> Lines = InParas;
	Lines.Append(Say(X[TEXT("text")], AboutCtx()));
	if (bShared) { Lines.Append(Say(Way(Known.Last())[TEXT("tip")], AboutCtx())); }
	TMap<FString, FString> Wish;
	for (const FString& Id : Cs)
	{
		const FString& To = X[TEXT("wants")][*Id][TEXT("to")].S();
		if (To != TEXT("port") && !Known.Contains(To)) { continue; }
		Wish.Add(Id, To);
		FWRCtx Ctx = AboutCtx(Id);
		Ctx.Own = Id;
		Lines.Append(Say(X[TEXT("wants")][*Id][TEXT("text")], Ctx));
	}
	// who gets out if the road goes there. A child does not get out by the road
	const auto Quits = [this, Wish](const FString& Id, const FString& To)
	{
		return Wish.Contains(Id) && Wish.FindRef(Id) != To && P(Id).Bond <= D->Places[TEXT("leaveAt")].I() && !Book.Contains(Id) && CompJ(Id)[TEXT("age")].I() >= 18;
	};
	FWRScreen S = Scene(X[TEXT("title")].S(), TEXT("car_interior"), Lines);
	S.bMap = true;
	TArray<FString> All = Known;
	All.Insert(TEXT("port"), 0);
	for (const FString& Id : All)
	{
		const FWRJ& W = Id == TEXT("port") ? X[TEXT("port")] : Way(Id);
		TArray<FString> Fans, Lost1;
		for (const FString& C : Cs) { if (Wish.FindRef(C) == Id) { Fans.Add(C); } if (Quits(C, Id)) { Lost1.Add(C); } }
		FString Hint = W[TEXT("hint")].S();
		if (Fans.Num())
		{
			FWRCtx Ctx;
			Ctx.Names = Names(Fans);
			Hint += TEXT(" ") + Fmt(X[Fans.Num() > 1 ? TEXT("fans") : TEXT("fan")].S(), Ctx);
		}
		if (Lost1.Num())
		{
			FWRCtx Ctx;
			Ctx.Names = Names(Lost1);
			Hint += TEXT(" ") + Fmt(X[TEXT("loses")].S(), Ctx);
		}
		S.Choices.Add(Choice(TEXT("go_") + Id, W[TEXT("label")].S(), Hint));
	}
	Show(S, [this, Cs, Wish, Quits](const FWRInput& In)
	{
		const FWRJ& Xp = D->Places;
		const FString To = In.Id.Mid(3);
		const FWRJ& W = To == TEXT("port") ? Xp[TEXT("port")] : Way(To);
		TArray<FString> Said = Say(W[TEXT("go")], AboutCtx()), Notes;
		const FWRJ& Leaves = Xp[TEXT("leaves")];
		int32 Out1 = 0;
		for (const FString& Id : Cs)
		{
			if (!Wish.Contains(Id)) { continue; }
			const bool bPleased = Wish.FindRef(Id) == To;
			if (Quits(Id, To))
			{
				Said.Append(Say(Leaves[(int32(uint32(Seed) % uint32(Leaves.Len())) + Out1++) % Leaves.Len()], AboutCtx(Id)));
				Gone(Id, Fmt(Xp[TEXT("leaveLine")].S(), AboutCtx(Id)), &Notes);
				continue;
			}
			FWRJ Fx = WRHArr(), Bond = WRHFx(TEXT("bond"), TEXT("who"), WRHStr(TEXT("actor")));
			WRHSet(Bond, TEXT("n"), WRHNum(bPleased ? 1 : -1));
			Fx.Arr.Add(Bond);
			FWRCtx Ctx;
			Ctx.Actor = Id;
			Notes.Append(ApplyFx(Fx, Ctx));
		}
		if (To != TEXT("port")) { TurnInland(W); }
		FWRScreen Out = Scene(Xp[TEXT("title")].S(), TEXT("car_interior"), Said);
		Out.Notes = Notes;
		Cont(Out, [this]() { Road(TArray<FString>()); }, TEXT("Drive"));
	});
}

// the stops by the sea become others of the same kind, and the road ends somewhere else. Ids, roads and fuel stay
void UWRGame::TurnInland(const FWRJ& W)
{
	Dest = W[TEXT("id")].S();
	const auto LayOver = [](FWRJ& N, const FWRJ& New)
	{
		for (int32 i = 0; i < New.Keys.Num(); ++i)
		{
			bool bHad = false;
			for (int32 k = 0; k < N.Keys.Num(); ++k) { if (N.Keys[k].Equals(New.Keys[i], ESearchCase::CaseSensitive)) { N.Vals[k] = New.Vals[i]; bHad = true; } }
			if (!bHad) { WRHSet(N, *New.Keys[i], New.Vals[i]); }
		}
	};
	TMap<FString, int32> Used;
	for (FWRJ& N : MapNodes.Arr)
	{
		if (N[TEXT("id")].S() == D->Map[TEXT("goal")].S()) { LayOver(N, W[TEXT("goal")]); continue; }
		if (!N[TEXT("coast")].Truthy() || N[TEXT("day")].I() < Day) { continue; }
		const FString Type = N[TEXT("type")].S();
		int32& At = Used.FindOrAdd(Type);
		const FWRJ& List = D->Places[TEXT("inland")][*Type];
		if (At < List.Len()) { LayOver(N, List[At]); }
		++At;
	}
}

// the end of a road that does not go to the port
void UWRGame::EndPlace()
{
	const FWRJ& E = D->Ending;
	const FWRJ& W = Way(Dest);
	Phase = TEXT("ending");
	const TArray<FString> Cs = Comps();
	FWRCtx Ctx = AboutCtx();
	Ctx.Names = Names(Cs);
	for (const FString& Id : Cs) { if (Id != Ctx.Other) { Ctx.Random = Id; break; } }
	const FWRJ* End = &W[TEXT("ends")].Arr.Last();
	for (const FWRJ& X : W[TEXT("ends")].Arr) { if (ForcedBad.IsEmpty() ? Test(X[TEXT("if")], FWRCtx()) : X[TEXT("id")].S() == ForcedBad) { End = &X; break; } }

	FWRScreen S;
	S.Type = EWRScreenType::Ending;
	S.Result = (*End)[TEXT("id")].S();
	S.Title = (*End)[TEXT("title")].S();
	S.Stage = (*End)[TEXT("stage")].S();
	S.Paras = Say((*End)[TEXT("text")], Ctx);
	S.See = (*End)[TEXT("see")].S(); // what the cutscene shows
	const FWRJ& After = (*End)[TEXT("after")]; // you are not there anymore: what they say about you
	if (!(*End)[TEXT("noAfter")].Truthy())
	{
		int32 Low = 0, Said1 = 0;
		for (const FString& Id : Cs)
		{
			FWREpilogue Ep;
			Ep.Name = P(Id).Name;
			FWRCtx EpCtx = AboutCtx(Id);
			EpCtx.Own = Id;
			if (After.Len()) { Ep.Id = Id + TEXT("_") + S.Result; Ep.Text = SayText(After[Said1++ % After.Len()], EpCtx); }
			else if (P(Id).Bond >= 0) { Ep.Id = Id + TEXT("_") + Dest; Ep.Text = SayText(W[TEXT("people")][*Id], EpCtx); }
			else { Ep.Id = Id + TEXT("_") + Dest + TEXT("_low"); Ep.Text = SayText(W[TEXT("low")][Low++ % W[TEXT("low")].Len()], EpCtx); }
			S.Epilogues.Add(Ep);
		}
	}
	S.LedgerTitle = E[TEXT("ledger")][TEXT("title")].S();
	for (const FWRLedgerLine& L : Ledger) { FWRLedgerEntry Le; Le.Name = L.Name; Le.Line = L.Line; S.Ledger.Add(Le); }
	AddTruth(S, false, false);
	S.LedgerIntro = SayText(S.Ledger.Num() ? D->Places[TEXT("ledger")][TEXT("intro")] : E[TEXT("ledger")][TEXT("empty")], FWRCtx());
	AddRoad(S, &(*End)[TEXT("why")]);
	S.Seed = Seed;
	Show(S, nullptr);
}

FWRJ UWRGame::FailJ(const FString& Id) const
{
	FWRJ F = D->Ending[TEXT("fail")][*Id];
	if (Dest.IsEmpty()) { return F; }
	const FWRJ& Mine = D->Places[TEXT("fail")][*Id];
	for (int32 i = 0; i < Mine.Keys.Num(); ++i)
	{
		bool bHad = false;
		for (int32 k = 0; k < F.Keys.Num(); ++k) { if (F.Keys[k].Equals(Mine.Keys[i], ESearchCase::CaseSensitive)) { F.Vals[k] = Mine.Vals[i]; bHad = true; } }
		if (!bHad) { WRHSet(F, *Mine.Keys[i], Mine.Vals[i]); }
	}
	return F;
}

// ================================================================== HOLD (config.json, hold)
// How firmly everybody is still themselves, 0 to hold.max. At 0 they get up in the night and walk to the sea. The number is never
// shown. Everything here draws from SnowState, so the rest of a run stays as it is.

const FWRJ& UWRGame::HoldJ() const { return D->Config[TEXT("hold")]; }
bool UWRGame::HoldOn() const { return D.IsValid() && HoldJ()[TEXT("on")].Truthy(); }
/** Whose power it is, while they can use it. Empty: nobody. */
FString UWRGame::Pw(const TCHAR* What) const
{
	const FString& Id = HoldJ()[TEXT("power")][What].S();
	return HoldOn() && Comps().Contains(Id) && Able(Id) ? Id : FString();
}
bool UWRGame::Stormy() const { return Weather == TEXT("storm") || Weather == TEXT("whiteout"); }
bool UWRGame::StormProof() const { return (*Car)[TEXT("weatherProof")].Truthy() || Through(); }
bool UWRGame::Through() const { return !Pw(TEXT("drive")).IsEmpty() || (HoldOn() && ChartDay == Day); } // Walt, or the old chart, today: no road is too bad
/** What is taken off tonight: the alarm, or somebody who drives while you sleep. */
int32 UWRGame::EarlyHours() const { return (bAlarm ? D->Config[TEXT("clock")][TEXT("alarm")].I() : 0) + (Aboard().Contains(Tonight.FindRef(TEXT("wheel"))) ? HoldJ()[TEXT("wheel")][TEXT("hours")].I() : 0); }
TArray<FString> UWRGame::Strange() const
{
	TArray<FString> Out;
	for (const FWRJ& I : D->Config[TEXT("items")].Arr) { if (I[TEXT("strange")].Truthy() && Items.Contains(I[TEXT("id")].S())) { Out.Add(I[TEXT("id")].S()); } }
	return Out;
}
/** Said again as the run goes on, but never the same way twice until the last one. */
const FWRJ& UWRGame::Turn(const TCHAR* Key, const FWRJ& List)
{
	int32& N = SaidN.FindOrAdd(Key);
	return List[FMath::Min(N++, List.Len() - 1)];
}
/** The Sleeper has them, and they are in your car. */
bool UWRGame::IsOver(const FString& Id) const { return Id == OneOver || (HoldOn() && P(Id).Hold <= 0); }
FString UWRGame::DrawFind()
{
	TArray<FString> Pool;
	for (const FWRJ& I : D->Config[TEXT("items")].Arr) { if (I[TEXT("strange")].Truthy() && IsOpen(TEXT("find"), I[TEXT("id")].S()) && !Offered.Contains(I[TEXT("id")].S()) && !(I[TEXT("openingOnly")].Truthy() && Day)) { Pool.Add(I[TEXT("id")].S()); } }
	return Pool.Num() ? Pool[FMath::FloorToInt32(Mulberry(SnowState) * Pool.Num())] : FString();
}
void UWRGame::Drop(const FString& It)
{
	Items.Remove(It); Uses.Remove(It);
	if (It == TEXT("coat")) { Wear.Reset(); }
	if (It == TEXT("monitor")) { Monitor.Reset(); }
	if (It == TEXT("book")) { Book.Reset(); }
	if (It == TEXT("sled")) { Rider.Reset(); }
}
void UWRGame::GainItem(const FString& Item, TArray<FString>& Notes)
{
	if (Items.Contains(Item)) { return; }
	const FWRJ& It = Cfg(TEXT("items"), Item);
	if (It[TEXT("strange")].Truthy())
	{
		Offered.Add(Item);
		if (Strange().Num() >= HoldJ()[TEXT("keep")].I()) { Offer.Add(Item); Notes.Add(TEXT("Found: ") + It[TEXT("label")].S()); return; } // no room: tonight you choose
	}
	Items.Add(Item);
	if (It[TEXT("uses")].Truthy()) { Uses.Add(Item, It[TEXT("uses")].I()); }
	Notes.Add(TEXT("Got: ") + It[TEXT("label")].S());
}

// too many strange things: one of them stays by the road
void UWRGame::OfferFind(FThen Then)
{
	const FWRJ& It = Cfg(TEXT("items"), Offer[0]);
	const bool bFull = Comps().Num() > (*Car)[TEXT("seats")].I();
	FWRScreen S = Scene(TEXT("One too many"), TEXT("car_interior"), Say(HoldJ()[TEXT("offer")], AboutCtx()));
	for (const FString& Id : Strange())
	{
		const FWRJ& X = Cfg(TEXT("items"), Id);
		S.Choices.Add(Choice(TEXT("drop_") + Id, TEXT("Leave behind: ") + X[TEXT("label")].S(), X[TEXT("desc")].S(), Id == TEXT("sled") && bFull));
	}
	S.Choices.Add(Choice(TEXT("drop_new"), TEXT("Leave behind: ") + It[TEXT("label")].S(), It[TEXT("desc")].S()));
	Show(S, [this, Then](const FWRInput& In)
	{
		const FString X = Offer[0];
		Offer.RemoveAt(0);
		if (In.Id != TEXT("drop_new")) { TArray<FString> Notes; Drop(In.Id.Mid(5)); GainItem(X, Notes); }
		Then();
	});
}

// what the finds and the people can do in the morning and at night
void UWRGame::Finds(bool bMorning, FWRScreen& S) const
{
	const FWRJ& L = HoldJ()[TEXT("labels")];
	const auto Add = [&](const TCHAR* Id, const TCHAR* Key, const TMap<FString, FString>& Vars)
	{
		FWRCtx Ctx;
		Ctx.Vars = Vars;
		S.Choices.Add(Choice(Id, Fmt(L[Key][TEXT("label")].S(), Ctx), L[Key][TEXT("hint")].S()));
	};
	if (bMorning)
	{
		if (Items.Contains(TEXT("tape")) && TapeDay != Day) { Add(TEXT("tape"), TEXT("tape"), { { TEXT("n"), FString::FromInt(Uses.FindRef(TEXT("tape"))) } }); }
		if (Items.Contains(TEXT("sled")) && Comps().Num() > (*Car)[TEXT("seats")].I()) { Add(TEXT("rider"), TEXT("rider"), {}); }
		if (Items.Contains(TEXT("monitor")) && !Monitor.IsEmpty()) { Add(TEXT("monitor_off"), TEXT("monitorOff"), {}); }
	}
	else
	{
		if (Items.Contains(TEXT("candle")) && !bCandle) { Add(TEXT("candle"), TEXT("candle"), {}); }
		if (!Pw(TEXT("check")).IsEmpty() && CheckedDay != Day && Comps().Num() > 1) { Add(TEXT("check"), TEXT("check"), { { TEXT("who"), P(Pw(TEXT("check"))).Short } }); }
	}
	MoreFinds(bMorning, S);
}
bool UWRGame::UseFind(const FString& Id, TFunction<void(const TArray<FString>&)> Back)
{
	if (!HoldOn()) { return false; }
	const FWRJ& Hd = HoldJ();
	const auto Who = [this, Back](const TCHAR* Title, const TArray<FString>& Lines, const TArray<FString>& Ids, TFunction<void(const FString&)> Then)
	{
		FWRScreen S = Scene(Title, Phase == TEXT("night") ? TEXT("campfire") : TEXT("car_interior"), Lines);
		for (const FString& X : Ids) { S.Choices.Add(Choice(TEXT("who_") + X, P(X).Short)); }
		S.Choices.Add(Choice(TEXT("back"), TEXT("Nobody")));
		Show(S, [Back, Then](const FWRInput& In) { if (In.Id == TEXT("back")) { Back(TArray<FString>()); } else { Then(In.Id.Mid(4)); } });
	};
	if (Id == TEXT("tape"))
	{
		TapeDay = Day;
		int32& Left2 = Uses.FindOrAdd(TEXT("tape"));
		const bool bLast = --Left2 <= 0;
		if (bLast) { Drop(TEXT("tape")); }
		Back(Say(Hd[TEXT("tape")][bLast ? TEXT("last") : TEXT("text")], AboutCtx()));
		return true;
	}
	if (Id == TEXT("monitor_off"))
	{
		FWRCtx Ctx = AboutCtx();
		Ctx.Left = Monitor;
		Drop(TEXT("monitor"));
		Back(Say(Hd[TEXT("monitor")][TEXT("off")], Ctx));
		return true;
	}
	if (Id == TEXT("candle"))
	{
		bCandle = true;
		Drop(TEXT("candle"));
		Back(Say(Hd[TEXT("candle")], AboutCtx()));
		return true;
	}
	if (Id == TEXT("rider"))
	{
		Who(TEXT("The sled"), Say(Hd[TEXT("sled")][TEXT("who")], AboutCtx()), Comps(), [this, Back](const FString& X) { Rider = X; Back(Say(Turn(TEXT("sled"), HoldJ()[TEXT("sled")][TEXT("text")]), AboutCtx(X))); });
		return true;
	}
	if (Id == TEXT("check"))
	{
		const FString M = Hd[TEXT("power")][TEXT("check")].S();
		TArray<FString> Rest = Comps();
		Rest.Remove(M);
		Who(TEXT("A warm hand"), Say(Hd[TEXT("check")][TEXT("who")], AboutCtx(M)), Rest, [this, Back, M](const FString& X)
		{
			CheckedDay = Day;
			const int32 Now = P(X).Hold;
			FWRCtx Ctx = AboutCtx(X);
			Ctx.Other = M;
			Back(Say(HoldJ()[TEXT("check")][Now >= 3 ? TEXT("fine") : Now >= 1 ? TEXT("slipping") : TEXT("gone")], Ctx));
		});
		return true;
	}
	return UseMore(Id, Back, Who);
}
// asked if they are cold. Somebody who is still themselves is. Two people cannot be asked: one lies, and one wears the coat
bool UWRGame::SaysCold(const FString& Id) const { return Wear != Id && (Id == HoldJ()[TEXT("power")][TEXT("calm")].S() || P(Id).Hold >= 2); }

// ---------- who you leave: what they get, and what you tell them
void UWRGame::OpenLeave()
{
	if (!HoldOn() || !Left.Num()) { OpenLastLook(); return; }
	LeaveOne = Left[FMath::FloorToInt32(Mulberry(SnowState) * Left.Num())];
	for (const FString& Id : Left) { P(Id).Hold = HoldJ()[TEXT("left")][TEXT("start")].I(); }
	LeaveGive(Say(LeaveLine(TEXT("intro")), LeaveCtx()));
}
/** You had room for one more. */
bool UWRGame::LeaveFree() const { return Party.Num() < GetCarSeats(); }
/** The words for what really happened: seats left empty, or only one person standing there. */
const FWRJ& UWRGame::LeaveLine(const FString& Key) const
{
	const FWRJ& L = HoldJ()[TEXT("left")];
	if (LeaveFree() && L[*(Key + TEXT("Free"))].Truthy()) { return L[*(Key + TEXT("Free"))]; }
	if (Left.Num() == 1 && L[*(Key + TEXT("One"))].Truthy()) { return L[*(Key + TEXT("One"))]; }
	return L[*Key];
}
FWRCtx UWRGame::LeaveCtx() const
{
	FWRCtx Ctx = AboutCtx();
	Ctx.Left = LeaveOne;
	Ctx.Names = Names(Left);
	return Ctx;
}
void UWRGame::LeaveGive(const TArray<FString>& Paras)
{
	const FWRJ& L = HoldJ()[TEXT("left")];
	const FString Stage = GetOpening()[TEXT("stage")].S();
	FWRScreen S = Scene(TEXT("What you leave them"), Stage, Paras);
	SeatAct(S, TEXT("leave"), 0);
	S.ActWho = LeaveOne;
	if (!bGaveFood) { S.Choices.Add(Choice(TEXT("food"), FString::Printf(TEXT("Leave them food: %d tins"), L[TEXT("food")].I()), TEXT("They will have the strength to keep moving."), Res.FindRef(TEXT("food")) < L[TEXT("food")].I())); }
	if (Items.Contains(TEXT("blankets"))) { S.Choices.Add(Choice(TEXT("blankets"), TEXT("Leave them the blankets"), Left.Num() == 1 ? TEXT("Without them, they may not see the morning.") : TEXT("Without them, not all of them will see the morning."))); }
	if (Items.Contains(TEXT("monitor")) && Monitor.IsEmpty()) { S.Choices.Add(Choice(TEXT("monitor"), TEXT("Leave them half of the baby monitor"), TEXT("You will hear them on the road, and they will hear you."))); }
	const bool bSome = bGaveFood || bGaveBlankets || !Monitor.IsEmpty();
	S.Choices.Add(Choice(TEXT("done"), bSome ? TEXT("That's all you can leave") : TEXT("Leave them nothing")));
	Show(S, [this, Stage, bSome](const FWRInput& In)
	{
		const FWRJ& L2 = HoldJ()[TEXT("left")];
		if (In.Id == TEXT("food"))
		{
			Res.FindOrAdd(TEXT("food")) -= L2[TEXT("food")].I();
			bGaveFood = true;
			for (const FString& X : Left) { P(X).Hold += 1; }
			LeaveGive(Say(L2[TEXT("foodText")], LeaveCtx()));
			return;
		}
		if (In.Id == TEXT("blankets"))
		{
			Drop(TEXT("blankets"));
			bGaveBlankets = true;
			for (const FString& X : Left) { P(X).Hold += 1; }
			LeaveGive(Say(L2[TEXT("blanketsText")], LeaveCtx()));
			return;
		}
		if (In.Id == TEXT("monitor"))
		{
			const auto Set = [this](const FString& X)
			{
				Monitor = X;
				P(X).Hold += 1;
				FWRCtx Ctx = LeaveCtx();
				Ctx.Left = X;
				LeaveGive(Say(HoldJ()[TEXT("left")][TEXT("monitorText")], Ctx));
			};
			if (Left.Num() == 1) { Set(Left[0]); return; }
			FWRScreen S2 = Scene(TEXT("What you leave them"), Stage, Say(L2[TEXT("monitorWho")], LeaveCtx()));
			SeatAct(S2, TEXT("leave"), 0);
			for (const FString& X : Left) { S2.Choices.Add(Choice(TEXT("who_") + X, P(X).Short)); }
			Show(S2, [Set](const FWRInput& In2) { Set(In2.Id.Mid(4)); });
			return;
		}
		if (!bSome) { for (const FString& X : Left) { P(X).Hold -= 1; } }
		LeaveTell(bSome ? TArray<FString>() : Say(LeaveLine(TEXT("nothingText")), LeaveCtx()));
	});
}
void UWRGame::LeaveTell(TArray<FString> Paras)
{
	const FString Stage = GetOpening()[TEXT("stage")].S();
	Paras.Append(Say(HoldJ()[TEXT("left")][TEXT("ask")], LeaveCtx()));
	FWRScreen S = Scene(TEXT("What you tell them"), Stage, Paras);
	SeatAct(S, TEXT("tell"), 0);
	S.ActWho = LeaveOne;
	S.Choices.Add(Choice(TEXT("truth"), LeaveFree() ? TEXT("\"I'm not taking you. I'm sorry.\"") : TEXT("\"There's no room. I'm sorry.\""), TEXT("They will hold on longer. Somebody in your car may not forgive you.")));
	S.Choices.Add(Choice(TEXT("lie"), TEXT("\"We'll come back for you.\""), TEXT("They will let you go. They will wait here, and they will count the days.")));
	S.Choices.Add(Choice(TEXT("silent"), TEXT("Say nothing")));
	Show(S, [this, Stage](const FWRInput& In)
	{
		const FWRJ& L = HoldJ()[TEXT("left")];
		Told = In.Id;
		ToldBefore = Comps();
		bKeptBlankets = Items.Contains(TEXT("blankets"));
		const int32 Add = In.Id == TEXT("truth") ? L[TEXT("truth")].I() : In.Id == TEXT("lie") ? L[TEXT("lie")].I() : 0;
		const FString Calm = Pw(TEXT("calm"));
		for (const FString& X : Left) { P(X).Hold = FMath::Min(HoldJ()[TEXT("max")].I(), P(X).Hold + Add + (Calm.IsEmpty() ? 0 : 1)); }
		TArray<FString> Out = Say(LeaveLine(In.Id + TEXT("Text")), LeaveCtx()), Notes;
		if (In.Id == TEXT("truth") && Comps().Num() && Mulberry(SnowState) < L[TEXT("blame")].N())
		{
			const TArray<FString> Cs = Comps();
			const FString X = Cs[FMath::FloorToInt32(Mulberry(SnowState) * Cs.Num())];
			Out.Append(Say(L[TEXT("blameText")], AboutCtx(X)));
			BondBy(X, -1, Notes);
		}
		if (!Calm.IsEmpty())
		{
			FWRCtx Ctx = LeaveCtx();
			Ctx.Actor = Calm;
			Out.Append(Say(L[TEXT("calmText")], Ctx));
		}
		FWRScreen Next = Scene(TEXT("What you tell them"), Stage, Out);
		Next.Notes = Notes;
		SeatAct(Next, TEXT("told"), 0);
		Next.ActWho = LeaveOne;
		Cont(Next, [this]() { OpenLastLook(); }, TEXT("Drive"));
	});
}
void UWRGame::BondBy(const FString& Id, int32 N, TArray<FString>& Notes)
{
	FWRJ F = WRHFx(TEXT("bond"), TEXT("who"), WRHStr(TEXT("actor")));
	WRHSet(F, TEXT("n"), WRHNum(N));
	FWRCtx Ctx;
	Ctx.Actor = Id;
	ApplyOne(F, Ctx, Notes);
}

// ---------- every dawn: what the night did to everybody, in the car and behind you
TArray<FString> UWRGame::HoldDawn()
{
	const FWRJ& Hd = HoldJ();
	const FWRJ& Dn = Hd[TEXT("dawn")];
	const FWRJ& Lf = Hd[TEXT("left")];
	TArray<FString> Out;
	const int32 Loud = Stormy() ? 1 : 0, Last = Day - 1, MaxHold = Hd[TEXT("max")].I();
	const auto At = [Last](const FWRJ& L) { return L[FMath::Min(Last, L.Len()) - 1].I(); };
	const auto V = [&Dn](const TCHAR* Key) { return Dn[Key].I(); };
	const bool bWarm = !Camp.IsEmpty() && Cfg(TEXT("camps"), Camp)[TEXT("warm")].Truthy();
	const TArray<FString> Cs = Comps();
	const bool bTaped = TapeDay == Last, bSnug = Tonight.Contains(TEXT("fix")) || Tonight.Contains(TEXT("heat"));
	const FString Dosed = Tonight.FindRef(TEXT("dose")), Drove = Tonight.FindRef(TEXT("wheel"));
	TMap<FString, int32> Was;
	for (const FString& Id : Cs) { Was.Add(Id, P(Id).Hold); }
	if (Items.Contains(TEXT("dog")))
	{
		int32& Food = Res.FindOrAdd(TEXT("food"));
		if (Food > 0) { Food -= 1; }
		else
		{
			Drop(TEXT("dog"));
			for (const FString& Id : Cs) { P(Id).Hold = FMath::Max(0, P(Id).Hold - 1); }
			Out.Append(Say(Hd[TEXT("dog")][TEXT("gone")], AboutCtx()));
		}
	}
	FString Weakest, Beside, Wet; // whoever is closest to slipping pays for the two names in the book, and for the jar in a storm
	for (const FString& Id : Cs) { if (!Book.Contains(Id) && (Weakest.IsEmpty() || P(Id).Hold < P(Weakest).Hold)) { Weakest = Id; } }
	if (Book.ContainsByPredicate([&Cs](const FString& Id) { return Cs.Contains(Id); })) { Beside = Weakest; }
	if (Items.Contains(TEXT("jar")) && Loud && !bTaped) { Wet = Weakest; }
	const int32 Near = Loud + (VaneDay == Last ? 1 : 0);
	const FString Priest = Pw(TEXT("grief"));
	if (GriefDay == Last && !Priest.IsEmpty()) { Out.Append(Say(Turn(TEXT("grief"), Hd[TEXT("grief")]), AboutCtx(Priest))); }
	if (Loud && !bCandle && !bTaped) // the storm calls, and two of them cannot stay in the car
	{
		const auto Kept = [this, &Dosed](const FString& Id) { return Dosed == Id || Tonight.FindRef(TEXT("cuffs")) == Id || Tonight.Contains(TEXT("rope")); };
		const FString Digger = Pw(TEXT("dig")), Runner = Pw(TEXT("dark"));
		if (!Digger.IsEmpty() && !Kept(Digger)) { P(Digger).bTired = true; Out.Append(Say(Turn(TEXT("out"), Hd[TEXT("dig")][TEXT("out")]), AboutCtx(Digger))); }
		if (!Runner.IsEmpty() && !Kept(Runner) && !Watch) { Hours -= Hd[TEXT("dark")][TEXT("hours")].I(); Out.Append(Say(Turn(TEXT("ran"), Hd[TEXT("dark")][TEXT("ran")]), AboutCtx(Runner))); }
	}
	const bool bBad = !Monitor.IsEmpty() && P(Monitor).Hold <= 0;
	for (const FString& Id : Cs)
	{
		FWRPerson& Pn = P(Id);
		int32 N = 0;
		const int32 Ears = bTaped && Rider != Id ? 0 : 1;
		if (!bCandle)
		{
			N -= At(Dest.IsEmpty() ? Dn[TEXT("nightly")] : D->Places[TEXT("nightly")]) + Near * Ears * V(TEXT("loud")) * (Id == Hd[TEXT("power")][TEXT("early")].S() ? 2 : 1);
			if (Guards.Num() == 1 && Guards[0] == Id) { N -= V(TEXT("alone")); }
			if (Pn.bTired && Pn.Hunger >= 2) { N -= V(TEXT("worn")); }
			if (GriefDay == Last) { N -= V(TEXT("grief")) * (Priest.IsEmpty() ? 1 : Priest == Id ? 2 : 0); }
			if (Pn.Bond <= -1) { N -= V(TEXT("bad")); }
			if (Rider == Id) { N -= V(TEXT("outside")); }
			if (Beside == Id) { N -= V(TEXT("beside")); }
			if (Pn.Flags.Contains(TEXT("stormDrive")) && Pn.Flags[TEXT("stormDrive")] == Last) { N -= V(TEXT("drink")); }
			if (bBad) { N -= V(TEXT("voice")); }
			if (Wet == Id) { N -= V(TEXT("jar")); }
			if (Tonight.Contains(TEXT("plank"))) { N -= V(TEXT("plank")); }
			if (Drove == Id) { N -= V(TEXT("pills")); }
		}
		if (!Tonight.Contains(TEXT("out")) && (bSnug || ((bWarm || Tonight.Contains(TEXT("kept"))) && Pn.Hunger <= 1))) { N += V(TEXT("warm")); }
		if (Tonight.FindRef(TEXT("sat")) == Id) { N += Hd[TEXT("watch")][TEXT("tended")].I(); }
		if (Pn.Bond >= 1) { N += V(TEXT("trust")); }
		if (Pn.Flags.Contains(TEXT("meal")) && Pn.Flags[TEXT("meal")] == Last) { N += V(TEXT("meal")); }
		if (Wear == Id) { N += V(TEXT("coat")); }
		N = FMath::Max(V(TEXT("most")), FMath::Min(1, N));
		if (Book.Contains(Id) || Dosed == Id || (Pn.Flags.Contains(TEXT("joined")) && Pn.Flags[TEXT("joined")] == Last)) { N = FMath::Max(0, N); } // two names in the book, and the first night of somebody you let in
		Pn.Hold = FMath::Max(Was[Id] >= 2 ? 1 : 0, FMath::Min(MaxHold, Pn.Hold + N)); // nobody is gone without one evening to notice it
		if (Dosed == Id || Drove == Id) { Pn.bTired = true; }
	}
	if (Tonight.Contains(TEXT("heat")) && !bAlarm && !Tonight.Contains(TEXT("rope"))) { for (const FString& Id : Everyone()) { if (!Guards.Contains(Id) && Dosed != Id && Drove != Id) { P(Id).bTired = false; } } }
	if (Tonight.Contains(TEXT("rope"))) { for (const FString& Id : Everyone()) { P(Id).bTired = true; } }
	for (const FString& Id : TArray<FString>(Behind))
	{
		FWRPerson& Pn = P(Id);
		if (Pn.Flags.Contains(TEXT("putOut")) && Pn.Flags[TEXT("putOut")] == Last) { continue; }
		const bool bMine = Monitor == Id;
		if (Day == 2 && Left.Contains(Id) && !bGaveBlankets && Mulberry(SnowState) < Lf[TEXT("freeze")].N())
		{
			Frozen.Add(Id);
			Behind.Remove(Id);
			if (Heard == Id) { Heard.Reset(); }
			if (bMine) { Monitor.Reset(); Out.Append(Say(Hd[TEXT("monitor")][TEXT("quiet")], AboutCtx())); Drop(TEXT("monitor")); }
			continue;
		}
		const int32 N = At(Lf[TEXT("nightly")]) + Loud * (bMine && bTaped ? 0 : 1) + (Told == TEXT("lie") && Left.Contains(Id) && Day >= Lf[TEXT("lieDay")].I() ? 1 : 0) - (bMine ? 1 : 0);
		Pn.Hold = FMath::Max(0, FMath::Min(MaxHold, Tonight.Contains(TEXT("talk")) ? Pn.Hold + 1 : Pn.Hold - FMath::Max(0, N)));
		if (bMine)
		{
			FWRCtx Ctx = AboutCtx();
			Ctx.Left = Id;
			const TCHAR* How = Pn.Hold >= 3 ? TEXT("well") : Pn.Hold >= 1 ? TEXT("low") : TEXT("gone");
			Out.Append(Say(Turn(How, Hd[TEXT("monitor")][How]), Ctx));
		}
	}
	TArray<FString> WereThere; // only somebody who was in the car when you said it
	for (const FString& Id : Cs) { if (ToldBefore.Contains(Id)) { WereThere.Add(Id); } }
	if (Told == TEXT("lie") && Day == Lf[TEXT("lieDay")].I() && WereThere.Num() && Behind.ContainsByPredicate([this](const FString& Id) { return Left.Contains(Id); }))
	{
		const FString X = WereThere[FMath::FloorToInt32(Mulberry(SnowState) * WereThere.Num())];
		Out.Append(Say(Lf[TEXT("lieLater")], AboutCtx(X)));
		Morale = FMath::Max(D->Config[TEXT("morale")][TEXT("min")].I(), Morale - 1);
	}
	if (!Rider.IsEmpty() && !Cs.Contains(Rider)) { Rider.Reset(); }
	if (!Items.Contains(TEXT("sled")) || Cs.Num() <= (*Car)[TEXT("seats")].I()) { Rider.Reset(); }
	else if (Rider.IsEmpty()) { Rider = Resolve(TEXT("lowBond"), FWRCtx())[0]; Out.Append(Say(Turn(TEXT("sled"), Hd[TEXT("sled")][TEXT("text")]), AboutCtx(Rider))); }
	if (!Wear.IsEmpty() && !Cs.Contains(Wear)) { Drop(TEXT("coat")); } // gone, and the coat with them
	bCandle = false;
	Tonight.Reset();
	return Out;
}

// what you hear at camp: the same order every time, first the tune, then the slow words, then the cold that is not there
TArray<FString> UWRGame::HoldSigns()
{
	const FWRJ& Hd = HoldJ();
	TArray<FString> Out;
	int32 N = 0;
	const FString Early = Pw(TEXT("early"));
	TArray<FString> Cs = Comps();
	Cs.StableSort([this](const FString& A, const FString& B) { return P(A).Hold < P(B).Hold; });
	if (Items.Contains(TEXT("dog")) && Cs.ContainsByPredicate([this](const FString& Id) { return P(Id).Hold <= 1 || Wear == Id; })) { Out.Append(Say(Turn(TEXT("bark"), Hd[TEXT("dog")][TEXT("bark")]), AboutCtx())); }
	int32 Rings = 0;
	TArray<FString> Fine;
	for (const FString& Id : Cs) { Rings += P(Id).Hold <= 1 ? 1 : 0; if (P(Id).Hold > 2) { Fine.Add(Id); } }
	if (Items.Contains(TEXT("jar")) && Rings) { Out.Append(Say(Hd[TEXT("jar")][FMath::Min(Rings, Hd[TEXT("jar")].Len()) - 1], AboutCtx())); } // how many, and never who
	if (Items.Contains(TEXT("globe"))) // tomorrow's weather, and somebody hums who has nothing wrong with them
	{
		if (NextWeather.IsEmpty())
		{
			const FWRJ& Ws = D->Config[TEXT("weather")];
			double T = 0;
			for (const FWRJ& W : Ws.Arr) { T += W[TEXT("w")].N(); }
			T *= Mulberry(SnowState);
			for (const FWRJ& W : Ws.Arr) { T -= W[TEXT("w")].N(); if (T < 0) { NextWeather = W[TEXT("id")].S(); break; } }
			if (NextWeather.IsEmpty()) { NextWeather = Ws[0][TEXT("id")].S(); }
		}
		Out.Append(Say(Hd[TEXT("globe")][*NextWeather], AboutCtx()));
		if (Fine.Num()) { const FWRJ& Tune1 = Turn(TEXT("hum"), Hd[TEXT("globe")][TEXT("hum")]); Out.Append(Say(Tune1, AboutCtx(Fine[FMath::FloorToInt32(Mulberry(SnowState) * Fine.Num())]))); }
	}
	FString Next;
	for (const FString& Id : Cs) { if (Id != Early) { Next = Id; break; } }
	if (!Early.IsEmpty() && !Next.IsEmpty() && P(Next).Hold <= 3 && !Book.Contains(Next))
	{
		FWRCtx Ctx = AboutCtx(Next);
		Ctx.Other = Early;
		Out.Append(Say(Turn(TEXT("early"), Hd[TEXT("early")]), Ctx));
	}
	TArray<FString> Here;
	for (const FString& Id : Cs)
	{
		const int32 Now = P(Id).Hold;
		if (Now > 2 || N >= Hd[TEXT("signsPerNight")].I()) { continue; }
		const FString Key = FString::FromInt(Now);
		const FWRJ& All = Hd[TEXT("signs")][Key];
		TArray<int32> Fresh, Free;
		for (int32 i = 0; i < All.Len(); ++i)
		{
			const FString Sign = Key + TEXT("_") + FString::FromInt(i);
			if (Here.Contains(Sign)) { continue; } // never the same words from two people on one screen
			Fresh.Add(i);
			if (!SignsUsed.Contains(Sign)) { Free.Add(i); }
		}
		if (!Free.Num()) { Free = Fresh; }
		if (!Free.Num()) { continue; }
		const int32 At = Free[FMath::FloorToInt32(Mulberry(SnowState) * Free.Num())];
		Here.Add(Key + TEXT("_") + FString::FromInt(At));
		SignsUsed.Add(Here.Last());
		++N;
		Out.Append(Say(All[At], AboutCtx(Id)));
	}
	return Out;
}

// ---------- somebody gets up in the night
FString UWRGame::Walker() const
{
	if (!HoldOn() || bCandle) { return FString(); }
	for (const FString& Id : Comps()) { if (P(Id).Hold <= 0 && !Book.Contains(Id) && Tonight.FindRef(TEXT("dose")) != Id && Tonight.FindRef(TEXT("cuffs")) != Id) { return Id; } }
	return FString();
}
void UWRGame::Lose(const FString& Id, TArray<FString>& Notes)
{
	FWRCtx Ctx;
	Ctx.Actor = Id;
	Gone(Id, Fmt(HoldJ()[TEXT("walk")][TEXT("line")].S(), Ctx), &Notes);
	Walked.Add(Id);
	LostId = Id; LostDay = Day;
	Morale = FMath::Max(D->Config[TEXT("morale")][TEXT("min")].I(), Morale - 1);
}
FString UWRGame::WalkTitle(const FString& Id) const
{
	FWRCtx Ctx;
	Ctx.Actor = Id;
	return Fmt(HoldJ()[TEXT("walk")][TEXT("title")].S(), Ctx);
}
/** What would bring this person back, among two things somebody else would come back for. */
void UWRGame::DrawSay(const FString& Id)
{
	TArray<FString> Rest;
	for (const FWRJ& C : GetCrew().Arr) { if (C[TEXT("matters")].Truthy() && C[TEXT("id")].S() != Id) { Rest.Add(C[TEXT("id")].S()); } }
	if (!Guest.IsNull() && Guest[TEXT("matters")].Truthy() && GuestId() != Id) { Rest.Add(GuestId()); }
	WalkSay.Add(Id);
	while (WalkSay.Num() < 3 && Rest.Num()) { const int32 At = FMath::FloorToInt32(Mulberry(SnowState) * Rest.Num()); WalkSay.Add(Rest[At]); Rest.RemoveAt(At); }
	for (int32 i = WalkSay.Num() - 1; i > 0; --i) { WalkSay.Swap(i, FMath::FloorToInt32(Mulberry(SnowState) * (i + 1))); }
}
void UWRGame::WalkOff(const FString& Id, const TArray<FString>& Lead, FThen Then, const FString& Reached, bool bDozed)
{
	const FWRJ& W = HoldJ()[TEXT("walk")];
	const bool bAwake = Guards.ContainsByPredicate([this, &Id](const FString& X) { return X != Id && P(X).bAwake; }) && !(bDozed && Mulberry(SnowState) < HoldJ()[TEXT("watch")][TEXT("doze")].N());
	TArray<FString> Paras = Lead;
	if (Reached.IsEmpty() && !bAwake && !Items.Contains(TEXT("dog")) && !Tonight.Contains(TEXT("rope")) && Mulberry(SnowState) < W[TEXT("missed")].N())
	{
		TArray<FString> Notes;
		Lose(Id, Notes);
		Paras.Append(Say(W[TEXT("missedText")], AboutCtx(Id)));
		FWRScreen Out = Scene(WalkTitle(Id), TEXT("campfire"), Paras, TEXT("vignette"));
		Out.Act = TEXT("h_walk/missed"); Out.ActWho = Id; Out.LeadParas = Lead.Num();
		Cont(Out, Then);
		return;
	}
	// what would bring them back is one of these; the others are what somebody else would come back for
	WalkId = Id; WalkSay.Reset();
	WalkLeft = WalkTries = W[TEXT("tries")].I() + (Reached == TEXT("back") ? 1 : Reached == TEXT("late") ? -1 : 0);
	if (CompJ(Id)[TEXT("matters")].Truthy()) { DrawSay(Id); }
	Paras.Append(Say(Reached == TEXT("late") ? HoldJ()[TEXT("watch")][TEXT("late")] : W[TEXT("text")], AboutCtx(Id)));
	bWalkMet = !Reached.IsEmpty();
	WalkScreen(Paras, Then, Lead.Num());
}
void UWRGame::WalkScreen(const TArray<FString>& Paras, FThen Then, int32 LeadParas)
{
	const FWRJ& W = HoldJ()[TEXT("walk")];
	const FString Id = WalkId;
	FWRCtx Name;
	Name.Actor = Id;
	FWRScreen S = Scene(WalkTitle(Id), TEXT("campfire"), Paras, TEXT("scene"));
	S.Act = WalkLeft < WalkTries ? TEXT("h_walk/again") : bWalkMet ? TEXT("h_walk/met") : TEXT("h_walk"); S.ActWho = Id; S.LeadParas = LeadParas;
	for (const FString& X : WalkSay) { S.Choices.Add(Choice(TEXT("say_") + X, CompJ(X)[TEXT("matters")][TEXT("label")].S(), X == Id && P(Id).Flags.FindRef(TEXT("knows")) ? Fmt(W[TEXT("told")].S(), Name) : FString())); }
	if (!CompJ(Id)[TEXT("matters")].Truthy()) { S.Choices.Add(Choice(TEXT("name"), Fmt(W[TEXT("name")].S(), Name), TEXT("It only helps if they trust you."))); }
	if (Items.Contains(TEXT("bell")))
	{
		FWRCtx Ring;
		Ring.Vars.Add(TEXT("n"), FString::FromInt(Uses.FindRef(TEXT("bell"))));
		S.Choices.Add(Choice(TEXT("bell"), Fmt(W[TEXT("bell")][TEXT("label")].S(), Ring), W[TEXT("bell")][TEXT("hint")].S()));
	}
	S.Choices.Add(Choice(TEXT("grab"), W[TEXT("grab")][TEXT("label")].S(), W[TEXT("grab")][TEXT("hint")].S()));
	S.Choices.Add(Choice(TEXT("let"), W[TEXT("let")][TEXT("label")].S()));
	Show(S, [this, Id, Then](const FWRInput& In)
	{
		const FWRJ& W2 = HoldJ()[TEXT("walk")];
		const FString Ch = In.Id;
		FWRPerson& Pn = P(Id);
		const FWRCtx About = AboutCtx(Id);
		const auto End = [this, Id, Then](const TCHAR* How, const TArray<FString>& Lines, const TArray<FString>& Notes)
		{
			WalkId.Reset(); WalkSay.Reset();
			FWRScreen Out = Scene(WalkTitle(Id), TEXT("campfire"), Lines, TEXT("scene"));
			Out.Notes = Notes;
			Out.Act = FString(TEXT("h_walk/")) + How; Out.ActWho = Id;
			Cont(Out, Then);
		};
		const auto Back = [this, &Pn, &End, Id](const TCHAR* How, int32 Hold, int32 Bond, const TArray<FString>& Lines)
		{
			Pn.Hold = Hold; Pn.bTired = true; Pn.bTiredNight = true;
			++Woken;
			TArray<FString> Notes;
			BondBy(Id, Bond, Notes);
			End(How, Lines, Notes);
		};
		TArray<FString> Notes;
		if (Ch == TEXT("let")) { Lose(Id, Notes); End(TEXT("let"), Say(W2[TEXT("let")][TEXT("text")], About), Notes); return; }
		if (Ch == TEXT("bell"))
		{
			Flags.Add(TEXT("marked"));
			ApplyOne(WRHFx(TEXT("use"), TEXT("item"), WRHStr(TEXT("bell"))), FWRCtx(), Notes);
			Back(TEXT("bell"), 2, 0, Say(W2[TEXT("bell")][TEXT("text")], About));
			return;
		}
		if (Ch == TEXT("grab"))
		{
			if (Mulberry(SnowState) < (Tonight.Contains(TEXT("rope")) ? 1.0 : W2[TEXT("grab")][TEXT("chance")].N())) { Back(TEXT("grab"), 1, -1, Say(W2[TEXT("grab")][TEXT("text")], About)); return; }
			Lose(Id, Notes);
			End(TEXT("torn"), Say(W2[TEXT("grab")][TEXT("lost")], About), Notes);
			return;
		}
		const bool bName = Ch == TEXT("name"), bRight = Ch == TEXT("say_") + Id;
		const bool bBack = bName ? Pn.Bond >= 1 || Mulberry(SnowState) < W2[TEXT("nameChance")].N() : bRight && (Pn.Bond >= 0 || Mulberry(SnowState) < W2[TEXT("doubt")].N());
		if (bBack)
		{
			FWRCtx Own = About;
			Own.Own = Id;
			Back(bName ? TEXT("name") : TEXT("back"), 3, 1, Say(bName ? W2[TEXT("nameBack")] : CompJ(Id)[TEXT("matters")][TEXT("back")], Own));
			return;
		}
		WalkLeft -= 1;
		if (!bRight && !bName) { WalkSay.Remove(Ch.Mid(4)); }
		const FWRJ& Said = W2[bName || bRight ? TEXT("notYou") : TEXT("wrong")];
		TArray<FString> Lines = Say(Said[FMath::Min(WalkTries - WalkLeft, Said.Len()) - 1], About);
		if (WalkLeft > 0) { WalkScreen(Lines, Then); return; }
		Lose(Id, Notes);
		Lines.Append(Say(W2[TEXT("lost")], About));
		End(TEXT("lost"), Lines, Notes);
	});
}

// ---------- your own watch, on foot (config.json, hold.watch). WRWatch.cpp plays it; what you did there comes back as numbers
void UWRGame::NightWatch(const TArray<FString>& Lead, FWatched Next)
{
	const FWRJ& W = HoldJ()[TEXT("watch")];
	const TArray<FString> Cs = Comps();
	if (!HoldOn() || !W[TEXT("on")].Truthy() || !Cs.Num() || Tonight.Contains(TEXT("rope")) || !Guards.Contains(TEXT("player")) || !P(TEXT("player")).bAwake) { Next(Lead, FString(), false); return; }
	const FString Up = Walker();
	TArray<FString> Low;
	for (const FString& Id : Cs) { if (P(Id).Hold <= 2) { Low.Add(Id); } }
	Low.StableSort([this](const FString& A, const FString& B) { return P(A).Hold < P(B).Hold; });
	const FString* Roams = Low.FindByPredicate([this](const FString& Id) { return !Book.Contains(Id) && Tonight.FindRef(TEXT("dose")) != Id && Tonight.FindRef(TEXT("cuffs")) != Id && !Guards.Contains(Id); });
	const FString Stray = Up.IsEmpty() && !bCandle && Roams && Mulberry(SnowState) < W[TEXT("stray")].N() ? *Roams : FString();

	FWRScreen S;
	S.Type = EWRScreenType::Watch;
	S.Title = FString::Printf(TEXT("Night %d: your watch"), Day);
	S.Stage = TEXT("campfire");
	for (const FString& Id : Guards) { if (S.WatchHelper.IsEmpty() && Id != TEXT("player") && Id != Up && P(Id).bAwake) { S.WatchHelper = Id; } }
	S.WatchMode = Tonight.Contains(TEXT("fix")) || Tonight.Contains(TEXT("heat")) ? TEXT("none") : Camp == TEXT("car_heater") ? TEXT("pipe") : Camp == TEXT("car") ? TEXT("none") : TEXT("fire");
	S.WatchSeed = FMath::FloorToInt32(Mulberry(SnowState) * 1e6);
	S.WatchUp = Up.IsEmpty() ? Stray : Up; S.bWatchStray = !Stray.IsEmpty();
	S.WatchLow = Low;
	for (const FString& Id : Cs) { if (Id != S.WatchHelper) { S.WatchSleepers.Add(Id); } }
	S.WatchWind = Stormy() ? 2 : GetWeatherId() == TEXT("clear") ? 0 : 1;
	S.bWatchDog = Items.Contains(TEXT("dog"));
	S.Paras = Lead;
	S.Paras.Append(Say(Turn(TEXT("watch"), W[TEXT("intro")]), AboutCtx()));
	S.Choices.Add(Choice(TEXT("go"), W[TEXT("go")].S(), W[TEXT("goHint")].S()));
	S.Choices.Add(Choice(TEXT("sit"), W[TEXT("sit")].S(), W[TEXT("sitHint")].S()));
	const FString Mode = S.WatchMode;
	Show(S, [this, Next, Up, Stray, Low, Mode](const FWRInput& In)
	{
		if (In.bSkip) { Next(TArray<FString>(), FString(), true); return; }
		const FWRJ& W2 = HoldJ()[TEXT("watch")];
		TArray<FString> Out, Notes;
		FWRPerson& You = P(TEXT("player"));
		const int32 Min = D->Config[TEXT("morale")][TEXT("min")].I();
		const bool bBack = In.Found == TEXT("back"), bLate = In.Found == TEXT("late");
		const FWRCtx Near = AboutCtx(Up.IsEmpty() ? Stray : Up); // whoever is out there says nothing about the camp
		const FString Alone = Near.Other.IsEmpty() ? TEXT("Alone") : TEXT("");
		if (Low.Contains(In.Sat) && !(In.Sat == Up && !bBack))
		{
			Tonight.Add(TEXT("sat"), In.Sat);
			Out.Append(Say(Turn(TEXT("sat"), W2[TEXT("sat")]), AboutCtx(In.Sat)));
		}
		if (Mode != TEXT("none") && In.Fire < W2[TEXT("fireLow")].I())
		{
			Tonight.Add(TEXT("out"), TEXT("1"));
			Morale = FMath::Max(Min, Morale - 1);
			Out.Append(Say(W2[TEXT("out")][*(Mode + Alone)], Near));
		}
		else if (Mode == TEXT("fire") && In.Fire >= W2[TEXT("fireGood")].I()) { Tonight.Add(TEXT("kept"), TEXT("1")); }
		if (In.bFroze)
		{
			You.bTired = true; You.bTiredNight = true;
			if (You.Health < 1) { You.Health = 1; You.Kind = TEXT("sick"); }
			Out.Append(Say(W2[*(TEXT("froze") + Alone)], Near));
		}
		if (!Up.IsEmpty() && !bBack && !bLate) // somebody else will say whose watch it was
		{
			Lose(Up, Notes);
			FWRCtx About = AboutCtx(Up);
			About.Other.Reset();
			for (const FString& Id : Resolve(TEXT("lowBond"), FWRCtx())) { About.Other = Id; }
			if (!About.Other.IsEmpty()) { BondBy(About.Other, -1, Notes); }
			const int32 Before = Out.Num();
			Out.Append(Say(W2[In.Found == TEXT("lost") ? TEXT("lost") : TEXT("unseen")], About));
			FWRScreen Gone1 = Scene(WalkTitle(Up), TEXT("campfire"), Out, TEXT("vignette"));
			Gone1.Notes = Notes;
			Gone1.Act = TEXT("h_walk/missed"); Gone1.ActWho = Up; Gone1.LeadParas = Before;
			Cont(Gone1, [Next]() { Next(TArray<FString>(), TEXT("lost"), false); });
			return;
		}
		if (!Stray.IsEmpty())
		{
			FWRPerson& Pn = P(Stray);
			if (bBack) { Pn.Hold = FMath::Min(HoldJ()[TEXT("max")].I(), Pn.Hold + 1); }
			else { Pn.Hold = FMath::Max(1, Pn.Hold - 1); Pn.bTired = true; Pn.bTiredNight = true; }
			const TCHAR* Key = bBack ? TEXT("strayBack") : TEXT("strayGone");
			Out.Append(Say(Turn(Key, W2[Key]), AboutCtx(Stray)));
		}
		Next(Out, Up.IsEmpty() ? FString() : In.Found, false);
	});
}

// ---------- the storm on one of today's roads, and going back for somebody
void UWRGame::CloseRoad(TArray<FString>& Paras)
{
	if (!HoldOn() || ClosedDay == Day) { return; } // it never moves toward you, and there is always another way
	ClosedDay = Day;
	ClosedRoad.Reset();
	TArray<FString> Next;
	for (const FWRJ& E : MapEdges.Arr) { if (E[0].S() == Node) { Next.Add(E[1].S()); } }
	const FWRJ& C = HoldJ()[TEXT("closed")];
	if (Next.Num() > 1 && Mulberry(SnowState) < C[Stormy() ? TEXT("storm") : TEXT("calm")].N()) { ClosedRoad = Next[FMath::FloorToInt32(Mulberry(SnowState) * Next.Num())]; }
	if (!ClosedRoad.IsEmpty()) { Paras.Append(Say(Turn(TEXT("closed"), C[TEXT("text")]), AboutCtx())); }
}
FString UWRGame::ClosedHint() const
{
	FWRCtx Ctx;
	Ctx.Actor = HoldJ()[TEXT("power")][TEXT("drive")].S();
	return FString(TEXT(" The storm is sitting on it.")) + (Pw(TEXT("drive")).IsEmpty() ? (Through() ? TEXT(" ") + HoldJ()[TEXT("chart")][TEXT("through")].S() : FString()) : TEXT(" ") + Fmt(HoldJ()[TEXT("closed")][TEXT("through")].S(), Ctx));
}
// a tracker finds anybody, the baby monitor tells you where one of them is
void UWRGame::Fetchable(FWRScreen& S) const
{
	const FWRJ& F = HoldJ()[TEXT("fetch")];
	if (FetchedDay == Day || Day < 2 || bStayed || Comps().Num() >= GetCarSeats()) { return; }
	int32 N = 0;
	for (const FString& Id : CanReturn())
	{
		if (Pw(TEXT("track")).IsEmpty() && AlbumDay != Day && Id != Monitor) { continue; }
		if (++N > 2) { break; }
		S.Choices.Add(Choice(TEXT("fetch_") + Id, FString::Printf(TEXT("Go back for %s: %d fuel%s"), *P(Id).Short, F[TEXT("fuel")].I(), ClockOn() ? *(TEXT(", ") + WRHHours(F[TEXT("hours")].I())) : TEXT("")),
			F[Monitor == Id ? TEXT("heard") : AlbumDay == Day ? TEXT("seen") : TEXT("tracks")].S(), Res.FindRef(TEXT("fuel")) < F[TEXT("fuel")].I()));
	}
}
void UWRGame::Fetch(const FString& Id)
{
	const FWRJ& F = HoldJ()[TEXT("fetch")];
	FetchedDay = Day;
	Res.FindOrAdd(TEXT("fuel")) -= F[TEXT("fuel")].I();
	Hours -= F[TEXT("hours")].I();
	Heard = Id;
	if (Monitor != Id && AlbumDay != Day) { FWRPerson& Pn = P(HoldJ()[TEXT("power")][TEXT("track")].S()); Pn.bTired = true; Pn.bTiredNight = true; }
	RunEvent(Event(TEXT("x_found")), FWRCtx(), [this]() { if (!Over.IsEmpty()) { EndFail(); } else { Road(TArray<FString>()); } }, TArray<FString>());
}

// ---------- 1911: some days there is an old road, with one of Cora Dahl's pages at the end of it (names1911.json, events_1911.json).
// The pages come in order, one a day at the most, and stay with the profile when the run is over
/** Draws from its own numbers, never from the run's. */
void UWRGame::DrawPageDays()
{
	const FWRJ& N = D->Names1911;
	uint32 State = Seed ^ 0x19110109u;
	PageDays.Reset();
	TArray<int32> DaysLeft;
	for (const FWRJ& X : N[TEXT("days")].Arr) { DaysLeft.Add(X.I()); }
	while (DaysLeft.Num() && PageDays.Num() < N[TEXT("perRun")].I())
	{
		const int32 At = FMath::FloorToInt32(Mulberry(State) * DaysLeft.Num());
		PageDays.Add(DaysLeft[At]);
		DaysLeft.RemoveAt(At);
	}
}
TArray<FString> UWRGame::PagesKnown() const
{
	TArray<FString> Out;
	for (const FWRJ& Pg : D->Names1911[TEXT("pages")].Arr)
	{
		const FString& Id = Pg[TEXT("id")].S();
		if (KeptIn.Pages.Contains(Id) || PagesFound.Contains(Id)) { Out.Add(Id); }
	}
	return Out;
}
void UWRGame::OldRoad(FWRScreen& S) const
{
	const FWRJ& N = D->Names1911;
	const int32 Have = PagesKnown().Num();
	if (!N[TEXT("on")].Truthy() || Have == N[TEXT("pages")].Len() || PageDay == Day || !PageDays.Contains(Day)) { return; }
	const int32 Fuel = N[TEXT("fuel")].I();
	S.Choices.Add(Choice(TEXT("old_road"), FString::Printf(TEXT("%s: %d fuel%s"), *N[TEXT("label")].S(), Fuel, ClockOn() ? *(TEXT(", ") + WRHHours(N[TEXT("hours")].I())) : TEXT("")),
		N[Have ? TEXT("more") : TEXT("first")].S(), Res.FindRef(TEXT("fuel")) < Fuel));
}
void UWRGame::TakeOldRoad()
{
	const FWRJ& N = D->Names1911;
	const TArray<FString> Have = PagesKnown();
	PageDay = Day;
	Res.FindOrAdd(TEXT("fuel")) -= N[TEXT("fuel")].I();
	Hours -= N[TEXT("hours")].I();
	for (const FWRJ& Pg : N[TEXT("pages")].Arr)
	{
		if (Have.Contains(Pg[TEXT("id")].S())) { continue; }
		RunEvent(Event(Pg[TEXT("event")].S()), FWRCtx(), [this]() { if (!Over.IsEmpty()) { EndFail(); } else { Road(TArray<FString>()); } }, TArray<FString>());
		return;
	}
}

// ---------- something about the place itself, now and then, before anybody starts to search it
void UWRGame::Twist(const TArray<FString>& Ids)
{
	TArray<FString> Live;
	for (const FString& Id : Ids) { if (Id == TEXT("player") || Party.Contains(Id)) { Live.Add(Id); } }
	if (!HoldOn() || !Live.Num() || Mulberry(SnowState) >= HoldJ()[TEXT("twist")].N()) { Scavenge(Ids); return; }
	const FWRJ* Ev = DrawEvent(TEXT("twist"));
	if (!Ev) { Scavenge(Ids); return; }
	FWRCtx Extra;
	Extra.Scav = Live;
	RunEvent(Ev, Extra, [this, Ids]() { if (!Over.IsEmpty()) { EndFail(); } else { Scavenge(Ids); } }, TArray<FString>());
}

// the last page: what became of everybody you left, lost or put out. bThere: somebody was at the harbor to see it
void UWRGame::HoldTruth(FWRScreen& S, bool bThere, bool bAboard) const
{
	const FWRJ& E = HoldJ()[TEXT("end")];
	const auto Add = [this, &S](const FString& Id, const FString& Line)
	{
		FWRLedgerEntry* Le = S.Ledger.FindByPredicate([this, &Id](const FWRLedgerEntry& X) { return X.Name == P(Id).Name; });
		if (Le) { Le->Line += TEXT(" ") + Line; return; }
		FWRLedgerEntry New;
		New.Name = P(Id).Name; New.Line = Line;
		S.Ledger.Add(New);
	};
	for (const FString& Id : Frozen) { Add(Id, E[TEXT("frozen")].S()); if (bKeptBlankets) { Add(Id, E[TEXT("kept")].S()); } }
	for (const FString& Id : Doubted) { const int32* Was = P(Id).Flags.Find(TEXT("putHold")); if (Was && !Party.Contains(Id)) { Add(Id, E[*Was > 0 ? TEXT("wronged") : TEXT("right")].S()); } }
	if (bThere) { for (const FString& Id : Behind) { Add(Id, E[P(Id).Hold > 0 ? TEXT("ferry") : TEXT("ice")].S()); } }
	if (bThere) { for (const FString& Id : Walked) { Add(Id, E[TEXT("ice")].S()); } }
	if (!bAboard) { return; }
	if (!OneOver.IsEmpty() && !S.Ledger.ContainsByPredicate([this](const FWRLedgerEntry& X) { return X.Name == P(OneOver).Name; })) { Add(OneOver, E[TEXT("aboard")].S()); }
	for (const FString& Id : Comps()) { if (Id != OneOver && IsOver(Id)) { Add(Id, E[TEXT("aboard")].S()); } }
}

// ---------- the dawn (ending.json, dawn and call): every ending meets it, from another place
TArray<FString> UWRGame::OnIce() const
{
	if (!HoldOn()) { return TArray<FString>(); }
	TArray<FString> Out = Walked;
	for (const FString& Id : Behind) { if (P(Id).Hold <= 0) { Out.AddUnique(Id); } }
	for (const FString& Id : Doubted)
	{
		const int32* Was = P(Id).Flags.Find(TEXT("putHold"));
		if (Was && *Was <= 0 && !Party.Contains(Id)) { Out.AddUnique(Id); }
	}
	return Out;
}
TArray<FString> UWRGame::OnBoat() const
{
	TArray<FString> Out;
	if (HoldOn()) { for (const FString& Id : Behind) { if (P(Id).Hold > 0) { Out.Add(Id); } } }
	return Out;
}
bool UWRGame::LeftWell(const FString& Id) const
{
	return Left.Contains(Id) && Told != TEXT("lie") && (bGaveFood || bGaveBlankets || Monitor == Id || Told == TEXT("truth"));
}
bool UWRGame::DawnLines(const FString& Key, const FWRCtx& Ctx, TArray<FString>& Out) const
{
	const FWRJ& E = D->Ending;
	const FWRJ& W = E[TEXT("dawn")];
	const auto Each = [this, &W, &Out](const TArray<FString>& Ids, const TCHAR* Most, TFunctionRef<const FWRJ&(const FWRJ&, const FString&, int32)> Lines)
	{
		for (int32 i = 0; i < FMath::Min(Ids.Num(), W[Most].I()); ++i)
		{
			FWRCtx Theirs = AboutCtx(Ids[i]);
			Theirs.Own = Ids[i];
			Out.Append(Say(Lines(W[TEXT("people")][Ids[i]], Ids[i], i), Theirs));
		}
	};
	if (Key == TEXT("iceSeen")) { Each(OnIce(), TEXT("seen"), [](const FWRJ& Q, const FString&, int32) -> const FWRJ& { return Q[TEXT("seen")]; }); return true; }
	if (Key == TEXT("iceMet")) { Each(OnIce(), TEXT("met"), [](const FWRJ& Q, const FString&, int32) -> const FWRJ& { return Q[TEXT("ice")]; }); return true; }
	if (Key == TEXT("boat"))
	{
		Each(OnBoat(), TEXT("boat"), [this, &W](const FWRJ& Q, const FString& Id, int32 i) -> const FWRJ&
		{
			if (P(Id).Flags.FindRef(TEXT("putOut"))) { return W[TEXT("putOut")][i % W[TEXT("putOut")].Len()]; }
			if (Left.Contains(Id) && Told == TEXT("lie")) { return W[TEXT("lied")][i % W[TEXT("lied")].Len()]; }
			return Q[LeftWell(Id) ? TEXT("kind") : TEXT("cold")];
		});
		return true;
	}
	if (Key == TEXT("riseFar") || Key == TEXT("riseNear"))
	{
		const FWRJ& Rise = W[Key == TEXT("riseFar") ? TEXT("far") : TEXT("near")];
		Out = Say(Rise[static_cast<int32>(Seed % static_cast<uint32>(Rise.Len()))], Ctx);
		return true;
	}
	if (Key == TEXT("cold")) // what each of them says when the marshal asks
	{
		TMap<FString, int32> N;
		for (const FString& Id : Comps())
		{
			const FString Kind = SaysCold(Id) ? TEXT("cold") : Wear == Id ? TEXT("coat") : P(Id).Hold > 0 ? TEXT("unsure") : TEXT("no");
			const FWRJ& Lines = E[TEXT("arrival")][TEXT("gate")][TEXT("cold")][Kind];
			const int32 At = ++N.FindOrAdd(Kind);
			Out.Append(Say(Lines[static_cast<int32>((static_cast<int64>(Seed) + At) % Lines.Len())], AboutCtx(Id)));
		}
		return true;
	}
	if (Key == TEXT("callers"))
	{
		const TArray<const FWRJ*> Hs = Helped();
		for (int32 i = 0; i < FMath::Min(2, Hs.Num()); ++i) { Out.Append(Say((*Hs[i])[TEXT("says")], Ctx)); }
		return true;
	}
	const FWRJ& View = W[TEXT("views")][Key];
	if (!View.Truthy()) { return false; }
	Out = Say(View, Ctx);
	return true;
}
void UWRGame::CallOne(const FString& Id, const FString& Title, int32 Tries, const TArray<FString>& Lead, FCalled Then)
{
	WalkId = Id; WalkSay.Reset(); WalkLeft = Tries;
	if (CompJ(Id)[TEXT("matters")].Truthy()) { DrawSay(Id); } // one of these is theirs
	CallScreen(Title, Lead, Then);
}
// The calling is acted out page by page (WRDawn.inl). The talk in front of the ferry has the same questions and is only read: CallAct is empty there.
void UWRGame::ActCall(FWRScreen& S, const FString& Who) const
{
	if (CallAct.IsEmpty()) { return; }
	S.Act = TEXT("h_call/") + CallAct; S.ActWho = Who; S.ActParas = CallParas;
	if (!CallWas.IsEmpty()) { S.ActWas.Add(CallWas); }
}
void UWRGame::CallScreen(const FString& Title, const TArray<FString>& Paras, FCalled Then)
{
	const FWRJ& C = D->Ending[TEXT("call")];
	const FWRJ& W = HoldJ()[TEXT("walk")];
	const FString Id = WalkId;
	const FWRJ& Mine = CompJ(Id)[TEXT("matters")];
	FWRCtx Name;
	Name.Actor = Id;
	FWRScreen S = Scene(Title, D->Ending[TEXT("arrival")][TEXT("stage")].S(), Paras, TEXT("scene"));
	ActCall(S, Id);
	for (const FString& X : WalkSay) { S.Choices.Add(Choice(TEXT("say_") + X, CompJ(X)[TEXT("matters")][TEXT("label")].S(), X == Id && P(Id).Flags.FindRef(TEXT("knows")) ? Fmt(W[TEXT("told")].S(), Name) : FString())); }
	if (!Mine.Truthy()) { S.Choices.Add(Choice(TEXT("name"), Fmt(W[TEXT("name")].S(), Name), TEXT("It only helps if they trust you."))); }
	if (Items.Contains(TEXT("bell")))
	{
		FWRCtx Ring;
		Ring.Vars.Add(TEXT("n"), FString::FromInt(Uses.FindRef(TEXT("bell"))));
		S.Choices.Add(Choice(TEXT("bell"), Fmt(W[TEXT("bell")][TEXT("label")].S(), Ring), C[TEXT("bellHint")].S()));
	}
	Show(S, [this, Id, Title, Then](const FWRInput& In)
	{
		const FWRJ& C2 = D->Ending[TEXT("call")];
		const FWRJ& W2 = HoldJ()[TEXT("walk")];
		const FString Ch = In.Id;
		const FCalled Next = Then; // showing the next screen lets go of this one
		FWRCtx Own = AboutCtx(Id);
		Own.Own = Id;
		const auto Back = [this, &Next, &Own](const FWRJ& Lines) { WalkId.Reset(); WalkSay.Reset(); Next(true, Say(Lines, Own)); };
		if (Ch == TEXT("bell"))
		{
			TArray<FString> Notes;
			ApplyOne(WRHFx(TEXT("use"), TEXT("item"), WRHStr(TEXT("bell"))), FWRCtx(), Notes);
			CallWas = TEXT("bell:") + Id;
			Back(Turn(TEXT("callBell"), C2[TEXT("bell")]));
			return;
		}
		const bool bRight = Ch == TEXT("say_") + Id;
		const bool bCalled = bRight || Ch == TEXT("name");
		const int32 Bond = P(Id).Bond;
		const bool bTrust = Bond >= 1 || (bRight && Bond >= 0 && (Party.Contains(Id) || Walked.Contains(Id) || LeftWell(Id)));
		if (bCalled && (bTrust || Mulberry(SnowState) < W2[bRight ? TEXT("doubt") : TEXT("nameChance")].N()))
		{
			const FWRJ& Mine2 = D->Ending[TEXT("dawn")][TEXT("people")][Id][TEXT("back")];
			CallWas = TEXT("back:") + Id;
			Back(bRight && Mine2.Truthy() ? Mine2 : Turn(TEXT("callBack"), C2[TEXT("back")]));
			return;
		}
		--WalkLeft;
		if (!bRight) { WalkSay.Remove(Ch.Mid(4)); }
		TArray<FString> Said = Say(bCalled ? Turn(TEXT("callNotYou"), C2[TEXT("notYou")]) : Turn(TEXT("callWrong"), C2[TEXT("wrong")]), Own);
		CallWas = (WalkLeft > 0 ? TEXT("wrong:") : TEXT("lost:")) + Id;
		if (WalkLeft > 0)
		{
			if (!CallAct.IsEmpty()) { CallAct = TEXT("again"); CallParas = Said.Num(); }
			CallScreen(Title, Said, Next);
			return;
		}
		WalkId.Reset(); WalkSay.Reset();
		Said.Append(Say(C2[TEXT("lost")], Own));
		Next(false, Said);
	});
}
// one last try to reach somebody before the ferry leaves. If it does not work, they walk
void UWRGame::GateTalk(const FString& InId)
{
	const FString Id = InId;
	const FWRJ& T = D->Ending[TEXT("arrival")][TEXT("gate")][TEXT("talk")];
	bTalked = true;
	CallAct.Reset();
	if (P(Id).Hold >= 2) { Gate(Say(T[Wear == Id ? TEXT("coat") : TEXT("fine")], AboutCtx(Id)), true); return; } // there was nothing wrong with them
	CallOne(Id, T[TEXT("title")].S(), T[TEXT("tries")].I(), Say(T[TEXT("text")], AboutCtx(Id)), [this, Id](bool bBack, const TArray<FString>& Paras)
	{
		const FWRJ& T2 = D->Ending[TEXT("arrival")][TEXT("gate")][TEXT("talk")];
		if (bBack) { TArray<FString> Notes; P(Id).Hold = 3; BondBy(Id, 1, Notes); }
		else { Gone(Id, T2[TEXT("line")].S(), nullptr); Walked.Add(Id); }
		OneOver.Reset();
		for (const FString& X : Comps()) { if (P(X).Hold <= 0) { OneOver = X; break; } }
		Cont(Scene(T2[TEXT("title")].S(), D->Ending[TEXT("arrival")][TEXT("stage")].S(), Paras, TEXT("scene")), [this]() { Gate(TArray<FString>(), true); });
	});
}
// whoever the Sleeper has in your car does not take the ferry. Said before they are gone; the last ones are the first you call
TArray<FString> UWRGame::FollowOut()
{
	TArray<FString> Out;
	if (!HoldOn()) { return Out; }
	const FWRJ& L = D->Ending[TEXT("call")][TEXT("leave")];
	int32 N = 0;
	for (const FString& Id : Comps())
	{
		if (P(Id).Hold > 0) { continue; }
		Out.Append(Say(L[N++ % L.Len()], AboutCtx(Id)));
		Gone(Id, D->Ending[TEXT("arrival")][TEXT("gate")][TEXT("talk")][TEXT("line")].S(), nullptr);
		TArray<FString> First = { Id };
		First.Append(Walked);
		Walked = First;
		OneOver.Reset();
	}
	return Out;
}
// you let the ferry go and call the people you lost, one by one. Whoever trusts you in the car stays and helps
void UWRGame::CallIce()
{
	const FWRJ& C = D->Ending[TEXT("call")];
	TArray<FString> Lead = FollowOut();
	const TArray<FString> Best = Resolve(TEXT("highBond"), FWRCtx());
	CallFriend = Best.Num() && P(Best[0]).Bond >= 2 && !IsOver(Best[0]) ? Best[0] : FString();
	CallIds = OnIce();
	CallIds.SetNum(FMath::Min(CallIds.Num(), C[TEXT("most")].I()));
	CallAt = 0;
	Lead.Append(Say(C[TEXT("open")], AboutCtx(CallFriend)));
	CallWas = TEXT("open:");
	CallNext(Lead);
}
void UWRGame::CallNext(TArray<FString> Lead)
{
	const FWRJ& C = D->Ending[TEXT("call")];
	CallParas = Lead.Num();
	if (!CallIds.IsValidIndex(CallAt)) { CallAct = TEXT("end"); CallEnd(Lead); return; }
	CallAct = TEXT("next");
	const FString Id = CallIds[CallAt];
	FWRCtx Own = AboutCtx(Id);
	Lead.Append(Say(C[TEXT("hail")], Own));
	Own.Own = Id;
	Lead.Append(Say(D->Ending[TEXT("dawn")][TEXT("people")][Id][TEXT("ice")], Own));
	const int32 Tries = C[TEXT("tries")].I() + (CallFriend.IsEmpty() ? 0 : C[TEXT("friendTries")].I()) + (P(Id).Flags.FindRef(TEXT("knows")) ? 1 : 0);
	CallOne(Id, C[TEXT("title")].S(), Tries, Lead, [this, Id](bool bBack, const TArray<FString>& Lines)
	{
		if (bBack)
		{
			Returned.Add(Id);
			Walked.Remove(Id); Behind.Remove(Id); Doubted.Remove(Id);
			const FString& Line = D->Ending[TEXT("call")][TEXT("line")].S();
			FWRLedgerLine* L = Ledger.FindByPredicate([this, &Id](const FWRLedgerLine& X) { return X.Name == P(Id).Name; });
			if (L) { L->Line += TEXT(" ") + Line; }
			else { Ledger.Add({ P(Id).Name, Line }); }
		}
		++CallAt;
		CallNext(Lines);
	});
}
// whoever knows every name of 1911 goes on with those. If not: it needs them there. Half of yours have to turn, and there have to be enough of you shouting for the rest to hear
void UWRGame::CallEnd(const TArray<FString>& Lead)
{
	const FWRJ& C = D->Ending[TEXT("call")];
	const int32 N = Returned.Num();
	const bool bHeard = N * 2 >= CallIds.Num() && N + Helped().Num() + (CallFriend.IsEmpty() ? 0 : 1) >= C[TEXT("voices")].I();
	Over = PagesKnown().Num() == D->Names1911[TEXT("pages")].Len() ? TEXT("the_names") : !N ? TEXT("the_ice") : bHeard ? TEXT("it_sleeps") : TEXT("by_name");
	FWRScreen S = Scene(C[TEXT("title")].S(), D->Ending[TEXT("arrival")][TEXT("stage")].S(), Lead, TEXT("scene"));
	ActCall(S, FString());
	CallAct.Reset();
	Cont(S, [this]() { EndFail(); });
}

// ================================================================== the other eleven, and the finds that came with them
// The powers and finds after the first six and eight. The same choices, in the same order, as finds(), useFind() and byways() in the reference.

TArray<const FWRJ*> UWRGame::CbLeft() const // every voice once
{
	TArray<const FWRJ*> Out;
	for (const FWRJ& C : HoldJ()[TEXT("cb")][TEXT("calls")].Arr) { if (!SignsUsed.Contains(TEXT("cb_") + C[TEXT("id")].S())) { Out.Add(&C); } }
	return Out;
}
void UWRGame::MoreFinds(bool bMorning, FWRScreen& S) const
{
	const FWRJ& Hd = HoldJ();
	const auto Add = [&](const TCHAR* Id, const TCHAR* Key, const TMap<FString, FString>& Vars)
	{
		const FWRJ& L = Hd[TEXT("labels")][Key];
		FWRCtx Ctx;
		Ctx.Vars = Vars;
		S.Choices.Add(Choice(Id, Fmt(L[TEXT("label")].S(), Ctx), L[TEXT("hint")].S()));
	};
	const auto Num = [](const FString& N) { TMap<FString, FString> V; V.Add(TEXT("n"), N); return V; };
	const auto Can = [this](const TCHAR* What) { return !Pw(What).IsEmpty() && !Tonight.Contains(What); };
	const int32 People1 = Comps().Num();
	if (bMorning)
	{
		if (Items.Contains(TEXT("album")) && AlbumDay != Day && CanReturn().Num()) { Add(TEXT("album"), TEXT("album"), {}); }
		if (!Pw(TEXT("dig")).IsEmpty() && !LostId.IsEmpty() && LostDay == Day - 1)
		{
			TMap<FString, FString> V = Num(WRHHours(Hd[TEXT("dig")][TEXT("hours")].I()));
			V.Add(TEXT("who"), P(LostId).Short);
			Add(TEXT("dig"), TEXT("dig"), V);
		}
		return;
	}
	const int32 Med = Res.FindRef(TEXT("med"));
	const FString Driver = Pw(TEXT("wheel")), Drives = Tonight.FindRef(TEXT("wheel")), Nurse = Pw(TEXT("dose"));
	const auto Someone = [this, &Drives](const FString& But) { return Comps().ContainsByPredicate([&](const FString& X) { return X != But && X != Drives; }); };
	if (Can(TEXT("fix"))) { Add(TEXT("fix"), TEXT("fix"), Num(WRHHours(Hd[TEXT("fix")][TEXT("hours")].I()))); }
	if (ClockOn() && Can(TEXT("wheel")) && !bAlarm && Tonight.FindRef(TEXT("dose")) != Driver && Tonight.FindRef(TEXT("cuffs")) != Driver && Med >= Hd[TEXT("wheel")][TEXT("med")].I()) { Add(TEXT("wheel"), TEXT("wheel"), Num(WRHHours(Hd[TEXT("wheel")][TEXT("hours")].I()))); }
	if (Can(TEXT("talk")) && CanReturn().Num()) { Add(TEXT("talk"), Items.Contains(TEXT("cb")) ? TEXT("talkFree") : TEXT("talk"), {}); }
	if (Can(TEXT("dose")) && Med >= Hd[TEXT("dose")][TEXT("med")].I() && Someone(Nurse)) { Add(TEXT("dose"), TEXT("dose"), {}); }
	if (!Pw(TEXT("rally")).IsEmpty() && People1 > 1 && (!RallyDay || Day >= RallyDay + Hd[TEXT("rally")][TEXT("every")].I())) { Add(TEXT("rally"), P(Pw(TEXT("rally"))).Bond >= 1 ? TEXT("rallyYours") : TEXT("rally"), {}); }
	if (Items.Contains(TEXT("heater")) && !Tonight.Contains(TEXT("heat")) && Res.FindRef(TEXT("fuel")) >= Hd[TEXT("heat")][TEXT("fuel")].I()) { Add(TEXT("heat"), TEXT("heat"), {}); }
	if (Items.Contains(TEXT("rope")) && !Tonight.Contains(TEXT("rope")) && People1) { Add(TEXT("rope"), TEXT("rope"), {}); }
	if (Items.Contains(TEXT("cuffs")) && !Tonight.Contains(TEXT("cuffs")) && Someone(FString())) { Add(TEXT("cuffs"), TEXT("cuffs"), {}); }
	if (Items.Contains(TEXT("plank")) && !Tonight.Contains(TEXT("plank")) && !Tonight.Contains(TEXT("flare"))) { Add(TEXT("plank"), TEXT("plank"), {}); }
	if (Items.Contains(TEXT("flare")) && !Tonight.Contains(TEXT("flare")) && !Tonight.Contains(TEXT("plank")) && Day >= 2 && CanReturn().Num()) { Add(TEXT("flare"), TEXT("flare"), Num(FString::FromInt(Uses.FindRef(TEXT("flare"))))); }
	if (Items.Contains(TEXT("cb")) && CbDay != Day && CbLeft().Num()) { Add(TEXT("cb"), TEXT("cb"), {}); }
	if (Items.Contains(TEXT("wallets")) && !Tonight.Contains(TEXT("names"))) { Add(TEXT("names"), TEXT("names"), Num(FString::FromInt(Uses.FindRef(TEXT("wallets"))))); }
}
bool UWRGame::UseMore(const FString& Id, TFunction<void(const TArray<FString>&)> Back, TFunction<void(const TCHAR*, const TArray<FString>&, const TArray<FString>&, TFunction<void(const FString&)>)> Who)
{
	const FWRJ& Hd = HoldJ();
	const FString One = TEXT("1");
	const auto Pay = [this](const TCHAR* What, int32 N) { Res.FindOrAdd(What) -= N; };
	const auto WearOut = [this](const FString& X) { FWRPerson& Pn = P(X); Pn.bTired = true; Pn.bTiredNight = true; };
	const auto Told1 = [Back](TArray<FString> Lines, const TArray<FString>& Notes)
	{
		if (Notes.Num()) { Lines.Add(TEXT("[") + FString::Join(Notes, TEXT(" \u00B7 ")) + TEXT("]")); }
		Back(Lines);
	};
	// an effect with a number, on one person
	const auto Give = [this](const TCHAR* Op, const FString& X, int32 N, TArray<FString>& Notes)
	{
		FWRJ F = WRHFx(Op, TEXT("who"), WRHStr(TEXT("actor")));
		WRHSet(F, TEXT("n"), WRHNum(N));
		FWRCtx Ctx;
		Ctx.Actor = X;
		ApplyOne(F, Ctx, Notes);
	};
	const FString M = Hd[TEXT("power")][*Id].S();
	TArray<FString> Notes;
	if (Id == TEXT("fix"))
	{
		Tonight.Add(TEXT("fix"), M);
		Hours -= Hd[TEXT("fix")][TEXT("hours")].I();
		WearOut(M);
		Back(Say(Turn(TEXT("fix"), Hd[TEXT("fix")][TEXT("text")]), AboutCtx(M)));
		return true;
	}
	if (Id == TEXT("wheel"))
	{
		Tonight.Add(TEXT("wheel"), M);
		Pay(TEXT("med"), Hd[TEXT("wheel")][TEXT("med")].I());
		Back(Say(Turn(TEXT("wheel"), Hd[TEXT("wheel")][TEXT("text")]), AboutCtx(M)));
		return true;
	}
	if (Id == TEXT("talk")) // his voice, all over the map. It costs him, unless the CB carries it for him
	{
		Tonight.Add(TEXT("talk"), M);
		TArray<FString> Lines = Say(Turn(TEXT("talk"), Hd[TEXT("talk")][TEXT("text")]), AboutCtx(M));
		if (!Items.Contains(TEXT("cb")))
		{
			if (P(M).bTired)
			{
				FWRJ F = WRHFx(TEXT("hurt"), TEXT("who"), WRHStr(TEXT("actor")));
				WRHSet(F, TEXT("kind"), WRHStr(TEXT("sick")));
				FWRCtx Ctx;
				Ctx.Actor = M;
				ApplyOne(F, Ctx, Notes);
				Lines.Append(Say(Hd[TEXT("talk")][TEXT("sick")], AboutCtx(M)));
			}
			WearOut(M);
		}
		Told1(Lines, Notes);
		return true;
	}
	if (Id == TEXT("dose"))
	{
		TArray<FString> Rest = Comps();
		Rest.Remove(M);
		Rest.Remove(Tonight.FindRef(TEXT("wheel")));
		Who(TEXT("Something to sleep"), Say(Hd[TEXT("dose")][TEXT("who")], AboutCtx(M)), Rest, [this, Back, M](const FString& X)
		{
			Tonight.Add(TEXT("dose"), X);
			Res.FindOrAdd(TEXT("med")) -= HoldJ()[TEXT("dose")][TEXT("med")].I();
			FWRCtx Ctx = AboutCtx(X);
			Ctx.Other = M;
			Back(Say(Turn(TEXT("dose"), HoldJ()[TEXT("dose")][TEXT("text")]), Ctx));
		});
		return true;
	}
	if (Id == TEXT("rally")) // everybody holds on. If he does not trust you, they end up trusting him and not you
	{
		RallyDay = Day;
		const bool bYours = P(M).Bond >= 1;
		for (const FString& X : Comps())
		{
			if (X == M) { continue; }
			Give(TEXT("hold"), X, 1, Notes);
			if (!bYours) { Give(TEXT("bond"), X, -1, Notes); }
		}
		Told1(Say(bYours ? Hd[TEXT("rally")][TEXT("yours")] : Turn(TEXT("rally"), Hd[TEXT("rally")][TEXT("his")]), AboutCtx(M)), Notes);
		return true;
	}
	if (Id == TEXT("dig")) // out after somebody who walked off last night
	{
		const FString X = LostId;
		LostId.Reset();
		Hours -= Hd[TEXT("dig")][TEXT("hours")].I();
		WearOut(M);
		FWRCtx Ctx = AboutCtx(M);
		Ctx.Left = X;
		if (Mulberry(SnowState) >= Hd[TEXT("dig")][TEXT("chance")].N())
		{
			Give(TEXT("hold"), M, -1, Notes);
			Told1(Say(Hd[TEXT("dig")][TEXT("nothing")], Ctx), Notes);
			return true;
		}
		BringBack(X, Notes);
		Told1(Say(Hd[TEXT("dig")][TEXT("found")], Ctx), Notes);
		return true;
	}
	if (Id == TEXT("heat"))
	{
		Tonight.Add(TEXT("heat"), One);
		Pay(TEXT("fuel"), Hd[TEXT("heat")][TEXT("fuel")].I());
		Back(Say(Turn(TEXT("heat"), Hd[TEXT("heat")][TEXT("text")]), AboutCtx()));
		return true;
	}
	if (Id == TEXT("rope")) { Tonight.Add(TEXT("rope"), One); Back(Say(Turn(TEXT("rope"), Hd[TEXT("rope")][TEXT("text")]), AboutCtx())); return true; }
	if (Id == TEXT("plank")) { Tonight.Add(TEXT("plank"), One); Back(Say(Turn(TEXT("plank"), Hd[TEXT("plank")][TEXT("text")]), AboutCtx())); return true; }
	if (Id == TEXT("cuffs"))
	{
		TArray<FString> Rest = Comps();
		Rest.Remove(Tonight.FindRef(TEXT("wheel")));
		Who(TEXT("The handcuffs"), Say(Hd[TEXT("cuffs")][TEXT("who")], AboutCtx()), Rest, [this, Told1](const FString& X)
		{
			Tonight.Add(TEXT("cuffs"), X);
			const TArray<FString> Lines = Say(Turn(TEXT("cuffs"), HoldJ()[TEXT("cuffs")][TEXT("text")]), AboutCtx(X));
			TArray<FString> Notes2;
			BondBy(X, -1, Notes2);
			Told1(Lines, Notes2);
		});
		return true;
	}
	if (Id == TEXT("flare"))
	{
		Tonight.Add(TEXT("flare"), One);
		Flags.Add(TEXT("marked"));
		ApplyOne(WRHFx(TEXT("use"), TEXT("item"), WRHStr(TEXT("flare"))), FWRCtx(), Notes);
		Back(Say(Hd[TEXT("flare")][TEXT("text")], AboutCtx()));
		return true;
	}
	if (Id == TEXT("cb"))
	{
		CbDay = Day;
		const TArray<const FWRJ*> L = CbLeft();
		double T = 0;
		for (const FWRJ* C : L) { T += (*C)[TEXT("w")].N(); }
		T *= Mulberry(SnowState);
		const FWRJ* Call = nullptr;
		for (const FWRJ* C : L) { T -= (*C)[TEXT("w")].N(); if (T < 0) { Call = C; break; } }
		if (!Call) { Call = L.Last(); }
		SignsUsed.Add(TEXT("cb_") + (*Call)[TEXT("id")].S());
		const TArray<FString> Cs = Comps();
		const FWRCtx Ctx = AboutCtx(Cs.Num() ? Cs[FMath::FloorToInt32(Mulberry(SnowState) * Cs.Num())] : FString());
		const TArray<FString> Lines = Say((*Call)[TEXT("text")], Ctx);
		Told1(Lines, ApplyFx((*Call)[TEXT("fx")], Ctx));
		return true;
	}
	if (Id == TEXT("names")) // a name read out loud in the dark. The last one is somebody you know
	{
		Tonight.Add(TEXT("names"), One);
		Flags.Add(TEXT("marked"));
		const FWRJ& Call = Turn(TEXT("names"), Hd[TEXT("names")][TEXT("calls")]);
		FWRCtx Ctx = AboutCtx();
		const TArray<FString> Far = CanReturn();
		if (Far.Num()) { Ctx.Left = Far[0]; }
		const TArray<FString> Lines = Say(Call[TEXT("text")], Ctx);
		Notes = ApplyFx(Call[TEXT("fx")], Ctx);
		ApplyOne(WRHFx(TEXT("use"), TEXT("item"), WRHStr(TEXT("wallets"))), Ctx, Notes);
		Told1(Lines, Notes);
		return true;
	}
	if (Id == TEXT("album")) // the last page: whoever you left, and where they are
	{
		AlbumDay = Day;
		TArray<FString> Lines = Say(Turn(TEXT("album"), Hd[TEXT("album")][TEXT("open")]), AboutCtx());
		TMap<FString, int32> Page; // a different sentence for each, up to four in the same state
		for (const FString& X : CanReturn())
		{
			FWRCtx Ctx = AboutCtx();
			Ctx.Left = X;
			const FString How = P(X).Hold >= 3 ? TEXT("well") : P(X).Hold >= 1 ? TEXT("low") : TEXT("gone");
			const int32 N = ++Page.FindOrAdd(How);
			const FWRJ& L = Hd[TEXT("album")][*How];
			Lines.Append(Say(L[(Day + N) % L.Len()], Ctx));
		}
		ApplyOne(WRHFx(TEXT("morale"), TEXT("n"), WRHNum(-1)), FWRCtx(), Notes);
		Told1(Lines, Notes);
		return true;
	}
	if (Id == TEXT("vane")) { VaneDay = Day; Back(Say(Turn(TEXT("vane"), Hd[TEXT("vane")][TEXT("text")]), AboutCtx())); return true; }
	if (Id == TEXT("chart"))
	{
		Who(TEXT("The harbor chart"), Say(Hd[TEXT("chart")][TEXT("who")], AboutCtx()), Comps(), [this, Back, Give](const FString& X)
		{
			ChartDay = Day;
			TArray<FString> Notes2;
			Give(TEXT("hold"), X, -1, Notes2);
			Back(Say(Turn(TEXT("chart"), HoldJ()[TEXT("chart")][TEXT("text")]), AboutCtx(X)));
		});
		return true;
	}
	return false;
}
/** Found again after walking off: back in the car, and off the ledger. */
void UWRGame::BringBack(const FString& Id, TArray<FString>& Notes)
{
	FWRPerson& Pn = P(Id);
	Pn.bAlive = true;
	Party.Add(Id);
	Walked.Remove(Id);
	Ledger.RemoveAll([&Pn](const FWRLedgerLine& L) { return L.Name == Pn.Name; });
	Pn.Hold = 1; Pn.bTired = true; Pn.bTiredNight = true;
	Notes.Add(Pn.Short + TEXT(" is in the car"));
	BondBy(Id, 1, Notes);
	ApplyOne(WRHFx(TEXT("morale"), TEXT("n"), WRHNum(1)), FWRCtx(), Notes);
}

// ways that are not on the map of the roads: the army's, for somebody who knows the codes, and over the ice, for somebody who can read it
bool UWRGame::ArmyRoad(const FWRJ*& OutTo, int32& OutCost, int32& OutHours) const
{
	if (Pw(TEXT("codes")).IsEmpty()) { return false; }
	const FWRJ& C = D->Config[TEXT("car")];
	for (const FWRJ& N : MapNodes.Arr)
	{
		if (N[TEXT("day")].I() != Day || MapEdges.Arr.ContainsByPredicate([this, &N](const FWRJ& E) { return E[0].S() == Node && E[1].S() == N[TEXT("id")].S(); })) { continue; }
		OutTo = &N;
		OutCost = N[TEXT("fuel")].I() + (*Car)[TEXT("fuelMod")].I() + (CarCond <= C[TEXT("limpAt")].I() ? C[TEXT("limpFuel")].I() : 0);
		OutHours = D->Config[TEXT("clock")][TEXT("drive")].I() + N[TEXT("fuel")].I();
		return true;
	}
	return false;
}
bool UWRGame::IceRoad(const FWRJ*& OutTo, int32& OutCost, int32& OutHours) const
{
	if (Pw(TEXT("ice")).IsEmpty() || Weather == TEXT("whiteout")) { return false; }
	const FWRJ& I = HoldJ()[TEXT("ice")];
	OutTo = nullptr;
	for (const FWRJ& E : MapEdges.Arr)
	{
		if (E[0].S() != Node) { continue; }
		const FWRJ& N = NodeJ(E[1].S());
		if (!OutTo || LegHours(*OutTo) < LegHours(N)) { OutTo = &N; }
	}
	if (!OutTo) { return false; }
	OutCost = FMath::Max(1, LegCost(*OutTo) - I[TEXT("fuel")].I());
	OutHours = FMath::Max(1, LegHours(*OutTo) - I[TEXT("hours")].I());
	return true;
}
void UWRGame::Byways(FWRScreen& S) const
{
	const FWRJ& Hd = HoldJ();
	const FWRJ* To = nullptr;
	int32 Cost = 0, Long = 0;
	const auto Way = [&](const TCHAR* Key)
	{
		const FWRJ& L = Hd[TEXT("labels")][Key];
		S.Choices.Add(Choice(FString(Key) + TEXT("_") + (*To)[TEXT("id")].S(), FString::Printf(TEXT("%s: %d fuel%s"), *L[TEXT("label")].S(), Cost, ClockOn() ? *(TEXT(", ") + WRHHours(Long)) : TEXT("")),
			Hd[TEXT("army")][TEXT("to")][*(*To)[TEXT("type")].S()].S() + TEXT(" ") + L[TEXT("hint")].S(), Cost > Res.FindRef(TEXT("fuel"))));
	};
	const auto Plain = [&](const TCHAR* Key) { const FWRJ& L = Hd[TEXT("labels")][Key]; S.Choices.Add(Choice(Key, L[TEXT("label")].S(), L[TEXT("hint")].S())); };
	if (ArmyRoad(To, Cost, Long)) { Way(TEXT("army")); }
	if (IceRoad(To, Cost, Long)) { Way(TEXT("ice")); }
	if (Items.Contains(TEXT("chart")) && !StormProof() && Comps().Num() && (!ClosedRoad.IsEmpty() || Stormy())) { Plain(TEXT("chart")); }
	if (Items.Contains(TEXT("vane")) && VaneDay != Day && ClockOn()) { Plain(TEXT("vane")); }
}
void UWRGame::Byway(const FString& Id)
{
	const FWRJ& Hd = HoldJ();
	const bool bArmy = Id.StartsWith(TEXT("army_"));
	const FWRJ* To = nullptr;
	int32 Cost = 0, Long = 0;
	if (bArmy) { ArmyRoad(To, Cost, Long); } else { IceRoad(To, Cost, Long); }
	const FString M = Hd[TEXT("power")][bArmy ? TEXT("codes") : TEXT("ice")].S();
	TArray<FString> Lines, Notes;
	FWRCtx Ctx = AboutCtx(M);
	if (bArmy)
	{
		Lines = Say(Turn(TEXT("army"), Hd[TEXT("army")][TEXT("text")]), Ctx);
		FWRJ F = WRHFx(TEXT("hold"), TEXT("who"), WRHStr(TEXT("actor")));
		WRHSet(F, TEXT("n"), WRHNum(-1));
		ApplyOne(F, Ctx, Notes);
	}
	else
	{
		TArray<FString> Rest = Comps();
		Rest.Remove(M);
		Ctx.Other = Rest.Num() ? Rest[FMath::FloorToInt32(Mulberry(SnowState) * Rest.Num())] : FString();
		Lines = Say(Turn(TEXT("ice"), Hd[TEXT("ice")][TEXT("text")]), Ctx);
		if (Rest.Num()) { BondBy(Ctx.Other, -1, Notes); }
		if (Mulberry(SnowState) < Hd[TEXT("ice")][TEXT("crack")].N())
		{
			Lines.Append(Say(Hd[TEXT("ice")][TEXT("cracks")], AboutCtx(M)));
			ApplyOne(WRHFx(TEXT("car"), TEXT("n"), WRHNum(-1)), FWRCtx(), Notes);
		}
	}
	FWRScreen S = Scene(bArmy ? TEXT("The army road") : TEXT("Over the ice"), TEXT("car_interior"), Lines);
	S.Notes = Notes;
	Cont(S, [this, To, Cost, Long]() { Travel(To, Cost, Long); }, TEXT("Drive"));
}
/** A place that is on no map, if it is there at all. */
void UWRGame::SecretPlace()
{
	const FWRJ& X = HoldJ()[TEXT("secret")];
	const FString M = HoldJ()[TEXT("power")][TEXT("secret")].S();
	++SecretN;
	++SideN;
	Res.FindOrAdd(TEXT("fuel")) -= D->Config[TEXT("side")][TEXT("fuel")].I();
	Hours -= D->Config[TEXT("clock")][TEXT("side")].I();
	const FString It = Mulberry(SnowState) < X[P(M).Bond >= 1 ? TEXT("trusted") : TEXT("chance")].N() ? DrawFind() : FString();
	TArray<FString> Lines, Notes;
	if (!It.IsEmpty()) { GainItem(It, Notes); }
	Lines = Say(It.IsEmpty() ? Turn(TEXT("noSecret"), X[TEXT("nothing")]) : Turn(TEXT("secret"), X[TEXT("found")]), AboutCtx(M));
	if (!It.IsEmpty()) { Lines.Append(Say(Cfg(TEXT("items"), It)[TEXT("later")], AboutCtx(M))); }
	FWRScreen S = Scene(TEXT("Off the map"), TEXT("roadside"), Lines);
	S.Notes = Notes;
	Cont(S, [this]() { Night(TArray<FString>()); });
}
