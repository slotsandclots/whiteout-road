#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "WRJson.h"
#include "WRProfile.h"
#include "WRScreen.h"
#include "WRGame.generated.h"

/** All content files, parsed once and shared between runs. */
struct FWRData
{
	FWRJ Config, Companions, Map, Events, Ending, Scavenge, Unlocks;
	/** What the game builds events from (parts.json), or Null. */
	FWRJ Parts;
	/** The eight pages of 1911 and the rules of the old road (names1911.json). */
	FWRJ Names1911;
	/** The places a run can end that are not the port (places.json). */
	FWRJ Places;
	/** Every opening_<id>.json that is present, by id. */
	TMap<FString, FWRJ> Openings;
	/** Who is in each opening: its "crew" laid over companions.json, or the companions as they are. */
	TMap<FString, FWRJ> Crews;
	/** Ids of the openings that are present, in a fixed order. */
	TArray<FString> OpeningIds;

	/** Everybody who can appear in any opening, each id once: the companions first, then the new faces. */
	TArray<const FWRJ*> AllPeople() const;
};

struct FWRPerson
{
	FString Id, Short, Name, Skill, Flaw;
	int32 Bond = 0, Hunger = 0, Health = 0;
	/** How firmly they are still themselves (config.json, hold). At 0 the Sleeper has them. Never shown. */
	int32 Hold = 0;
	FString Kind = TEXT("injured");
	bool bTired = false, bTiredNight = false, bAlive = true, bAwake = false;
	TMap<FString, int32> Flags;
};

struct FWRLedgerLine
{
	FString Name, Line;
};

/** Something you did that can come back, and what came of it (empty until it does). */
struct FWRMark
{
	FString Id;
	int32 Day = 0;
	FString Text, Came;
};

/** Who is who in the event being played. Empty string means "nobody" (null in the reference). */
struct FWRCtx
{
	FString Actor, Other, Random;
	TArray<FString> Scav;
	FString Dead, DeadName, Names, Line, Inside, Outside;
	const FWRPerson* Person = nullptr;
	/** Somebody you left behind, the mark this event answers, and the name in the ledger of whoever that is. */
	FString Left, Mark, Met;
	// both point into the data files
	const FWRJ* Secret = nullptr;
	const FWRJ* Friend = nullptr;
	/** The one you left who is back got something wrong. */
	bool bOdd = false;
	/** Whose own words these are: they may speak although they are not in the car. */
	FString Own;
	/** Who speaks for the one waiting at the bridge, if it is not a companion you left. */
	FString Voice;
	/** Extra {tokens} for the sentences in config.json "lines". */
	TMap<FString, FString> Vars;
};

/** One input to the game: a choice id, a list of people, or a ration level per person. */
struct FWRInput
{
	FString Id;
	TArray<FString> Ids;
	TMap<FString, FString> Levels;
	TArray<int32> Picked;
	bool bLate = false;
	// the watch: sat still, how well the camp was kept warm (0 to 100), how whoever got up was reached, whom you sat with, whether you froze
	bool bSkip = false, bFroze = false;
	int32 Fire = 0;
	FString Found, Sat;
};

/**
 * The rules of Whiteout Road. A 1:1 port of reference/engine.js: same phases, formulas,
 * conditions, selectors, effects, text tokens and the same seeded random numbers, so a seed
 * and a list of inputs give the same run here as in the reference.
 * It shows one screen at a time (GetScreen) and takes one input (Act*).
 */
UCLASS(BlueprintType)
class WHITEOUTROAD_API UWRGame : public UObject
{
	GENERATED_BODY()

public:
	/** <Project>/Content/Data */
	static FString DefaultDataDir();
	/** Loads the JSON files. Openings that are not there are left out (the wreck must be). Returns nullptr and fills OutError on failure. */
	static TSharedPtr<const FWRData> LoadData(const FString& Dir, FString& OutError);

	/** InRecent: what the profile knows of earlier runs (FWRProfile::Recent). Events seen lately come up less, those that lead to an unseen ending more. */
	/** InKept: what the profile has opened and which pages of 1911 it has (FWRProfile::Kept). Without it everything is open and no page is known. */
	/** Starts a new run on the given data. Seed 0 is treated as 1, like the reference. An unknown opening becomes the wreck. */
	void NewRun(TSharedPtr<const FWRData> InData, uint32 InSeed, const FString& InOpening = TEXT("wreck"), const FWRPast* InRecent = nullptr, const FWRKept* InKept = nullptr);

	UFUNCTION(BlueprintCallable, Category = "Whiteout") const FWRScreen& GetScreen() const { return Screen; }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") void ActChoice(const FString& Id);
	UFUNCTION(BlueprintCallable, Category = "Whiteout") void ActPick(const TArray<FString>& Ids);
	UFUNCTION(BlueprintCallable, Category = "Whiteout") void ActRation(const TMap<FString, FString>& Levels);
	/** Ends the walk: the indexes of the pickups carried back, and whether dark fell first. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout") void ActScavenge(const TArray<int32>& Picked, bool bLate);
	/** The night watch is over. Fire: 0 to 100. Found: "back", "late" or "lost", or nothing. Sat: whom you sat with. */
	void ActWatch(int32 Fire, const FString& Found, const FString& Sat, bool bFroze);
	/** You sit still, and the night goes by. */
	void SkipWatch();
	/** What a set of ration levels would cost. Used for the live readout. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout") void RationCost(const TMap<FString, FString>& Levels, int32& OutFood, int32& OutWater) const;

	// ----- read-only state for the UI and the stage -----
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int64 GetSeed() const { return Seed; }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetDay() const { return Day; }
	/** On the way through the last night, or already there: from here on it is dark until the dawn. */
	bool IsLastLeg() const;
	/** Hours until the harbor freezes, or inland until the road closes; -1 while nobody counts them. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetHoursLeft() const { return Day > 0 && ClockOn() ? FMath::Max(0, Hours) : -1; }
	/** The road has turned away from the port (places.json). */
	UFUNCTION(BlueprintCallable, Category = "Whiteout") bool IsInland() const { return !Dest.IsEmpty(); }
	/** Hours to spare once the driving and the nights are taken off. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetHoursSpare() const { return Hours - NeedHours(); }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") FString GetPhase() const { return Phase; }
	/** Where they sleep tonight (config.json "camps"). Empty until it is chosen. */
	const FString& GetCamp() const { return Camp; }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") FString GetWeatherId() const { return Weather; }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") FString GetWeatherLabel() const;
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetRes(const FString& Id) const { return Res.FindRef(Id); }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetMorale() const { return Morale; }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetMoraleMax() const;
	UFUNCTION(BlueprintCallable, Category = "Whiteout") bool HasCar() const { return Car != nullptr; }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") FString GetCarId() const;
	UFUNCTION(BlueprintCallable, Category = "Whiteout") FString GetCarLabel() const;
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetCarSeats() const; // with the sled, if you have one
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetCarCondition() const { return CarCond; }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetCarConditionMax() const;
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetCargoUsed() const { return CargoUsed(); }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") int32 GetCargoCap() const { return Car ? CargoCap() : 0; }
	UFUNCTION(BlueprintCallable, Category = "Whiteout") TArray<FString> GetItemLabels() const;
	UFUNCTION(BlueprintCallable, Category = "Whiteout") TArray<FWRPersonStatus> GetPeopleStatus() const;
	UFUNCTION(BlueprintCallable, Category = "Whiteout") TArray<FWRMapNode> GetMapNodes() const;
	/** Pairs of node ids. */
	TArray<TPair<FString, FString>> GetMapEdges() const;
	/** Companion ids that should be visible on the set right now (at the wreck: everyone not yet left behind). */
	UFUNCTION(BlueprintCallable, Category = "Whiteout") TArray<FString> GetPresentCompanions() const;
	/** The one whose voice this event is about: somebody who was left behind. */
	const FString& GetHeard() const { return Heard; }
	/** Who turned up at the last event somebody can turn up at: the mark it answered, and for somebody left behind who that is. For the picture only. */
	const FString& GetMetMark() const { return MetMark; }
	const FString& GetMetBehind() const { return MetBehind; }
	/** The one you left is back, and does not feel the cold. */
	bool IsMetOdd() const { return bMetOdd; }
	/** Under eighteen, as "actorChild" in the rules has it: what the picture must not show happening to them. */
	bool IsChild(const FString& Id) const { return Id != TEXT("player") && CompJ(Id)[TEXT("age")].I() < 18; }
	/** Still stuck in the bus at the wreck (for the picture only; no rule reads this). */
	bool IsPinned(const FString& Id) const;
	/** For the picture only: asleep at this moment of the night. Somebody the page talks about is awake. */
	bool IsAsleep(const FString& Id) const;
	/** Living companions in the car, in boarding order. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout") TArray<FString> GetPartyIds() const { return Aboard(); }
	/** While the car is filled: whoever has been told no, and whoever still waits to be asked. */
	const TArray<FString>& GetLeftIds() const { return Left; }
	/** The dawn: who of yours is out on the ice, and who has turned around because you called them. */
	TArray<FString> GetOnIce() const { return OnIce(); }
	const TArray<FString>& GetReturned() const { return Returned; }
	/** Who is called off the ice, in this order, and who stayed on the dock with you to shout. For the staging. */
	const TArray<FString>& GetCallIds() const { return CallIds; }
	const FString& GetCallFriend() const { return CallFriend; }
	const TArray<FString>& GetQueueIds() const { return Queue; }
	/** Ids of everyone in this run's opening, in file order. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout") TArray<FString> GetAllCompanionIds() const;
	UFUNCTION(BlueprintCallable, Category = "Whiteout") FString GetNodeType() const;
	const TArray<FString>& GetSeenEvents() const { return Seen; }
	/** An event of the data files, or one built for this run. Null if there is none. */
	const FWRJ& FindEvent(const FString& Id) const { const FWRJ& E = Built.FindId(Id); return E.IsNull() ? D->Events.FindId(Id) : E; }
	/** The events built for this run. Not touched again before the next run: the rules keep pointers into them. */
	const FWRJ& GetBuiltEvents() const { return Built; }
	/** What the profile keeps of this run. Only valid on the ending screen. */
	FWRRunSummary GetSummary() const;
	const FWRData* GetData() const { return D.Get(); }
	const FString& GetOpeningId() const { return OpeningId; }
	/** In the opening: they have come to the car, and what is left is to load it and go. */
	bool IsAtCar() const { return SalvTotal > 0; }
	/** This run's opening and its crew. Only valid once a run has started. */
	const FWRJ& GetOpening() const { return *OpeningData; }
	const FWRJ& GetCrew() const { return *CrewData; }
	/** Somebody from another opening who can be met on the road in this run, or Null. */
	const FWRJ& GetGuest() const { return Guest; }
	/** The data-file wording (with its {tokens}) of a paragraph on screen, or empty if it had none to fill in. */
	FString FindTemplate(const FString& Shown) const;
	/** A text of the data files as paragraphs: who speaks is settled, a line nobody can say is left out. */
	TArray<FString> Speak(const FWRJ& Text) const { return Say(Text, AboutCtx()); }

	// ----- headless helpers -----
	/** The current screen as plain text lines; the same format as reference/trace.js. */
	FString DescribeScreen() const;
	/** Takes one input with a deterministic policy driven by its own random stream. Returns the input as text. */
	FString AutoStep(uint32& PolicyState);
	/** One step of the mulberry32 generator; shared with the policy. */
	static double Mulberry(uint32& State);

	// ----- the debug menu (WRGameDebug.cpp)
	/** Goes there at once, from anywhere: morning, rations, road, stop[:type], scavenge[:type], night, lastleg, gate, arrived, stayed, bad:<id>, fail:<id>. False if there is no such place. */
	bool DebugGo(const FString& Where);
	/** Plays an event now. What it asks for is made true first; afterwards the run goes on from there. */
	bool DebugEvent(const FString& Id);
	void DebugRes(const FString& Id, int32 N);
	void DebugHours(int32 N) { Hours = N; }
	/** The first N pages of 1911 are known, and no others. */
	void DebugPages(int32 N);
	int32 DebugGetPages() const { return PagesKnown().Num(); }
	void DebugMorale(int32 N);
	void DebugCarCondition(int32 N);
	void DebugItem(const FString& Id, bool bHave);
	bool DebugHasItem(const FString& Id) const;
	void DebugWeather(const FString& Id);
	/** The cars this run can have: its opening's own, then the usual ones. */
	TArray<const FWRJ*> DebugCars() const;
	void DebugCar(const FString& Id);
	/** Into the car, back from the dead if need be. False if it is full. */
	bool DebugJoin(const FString& Id);
	void DebugLeave(const FString& Id);
	/** Who is not who they were. Empty: nobody. */
	void DebugOver(const FString& Id);
	const FString& DebugGetOver() const { return OneOver; }
	const FWRPerson* DebugPerson(const FString& Id) const;
	/** What: trust, hunger, health, sick, tired, known. */
	void DebugSet(const FString& Id, const FString& What, int32 N);
	int32 DebugMaxHunger() const;
	/** How many are awake when the menu goes to a night event. */
	int32 DebugWatchers = 1;
	/** The day the next jump goes to. 0: the day it is. */
	int32 DebugWantDay = 0;

private:
	typedef TFunction<void()> FThen;
	typedef TFunction<void(const FWRInput&)> FHandler;

	TSharedPtr<const FWRData> D;
	// both point into D, which never changes once loaded
	const FWRJ* OpeningData = nullptr;
	const FWRJ* CrewData = nullptr;
	/** Laid together from the crew of their own opening and config.json. */
	FWRJ Guest;
	FString OpeningId;
	uint32 Seed = 1;
	uint32 RngState = 1;
	/** Everything about "one over" draws from here, never from the run's own numbers. */
	uint32 SnowState = 1;
	/** The stops and roads of this run, drawn from map.json. Not touched again before the next run: the rules keep pointers into them. */
	FWRJ MapNodes, MapEdges;
	FWRJ Built;
	bool bRecent = false;
	FWRPast Recent;
	/** What the profile had when this run began. */
	FWRKept KeptIn;
	/** Not one of the things that are still locked: "place:harlow_farm_road", "find:book", "who:bride". */
	bool IsOpen(const TCHAR* Kind, const FString& Id) const { return !KeptIn.Locked.Contains(FString(Kind) + TEXT(":") + Id); }
	void DrawMap();
	void MakeMap(uint32 State);
	void BuildEvents();
	double FreshOf(const FWRJ& E) const;
	bool TooAlike(const FWRJ& E) const;

	// ----- state (S in the reference) -----
	int32 Day = 0;
	FString Phase;
	mutable TMap<FString, FString> Templates;
	FString Node;
	FString Weather;
	TMap<FString, int32> Res;
	TSet<FString> Items;
	TSet<FString> Flags;
	int32 Morale = 0;
	const FWRJ* Car = nullptr;
	int32 CarCond = 0;
	TArray<FString> Party;
	TMap<FString, FWRPerson> People;
	TArray<FWRLedgerLine> Ledger;
	TArray<FString> Seen;
	TArray<FString> RecentDead;
	TArray<FString> Guards;
	/** The watch has been set and the night is not over: whoever is not on it sleeps. Only for what is shown. */
	bool bWatchSet = false;
	int32 Watch = 0;
	FString Camp;
	bool bRestNight = false;
	int32 PendingCost = 0;
	/** The day the others were first seen to have turned on you; they leave without you on a later one. */
	int32 MutinyDay = 0;
	FString Over;
	/** Companions lost to sickness. */
	int32 Fever = 0;
	FString LastStopEvent;
	/** The second stop of the day while you are there, otherwise null. Its names so far, and how many today. */
	FWRJ Side;
	TArray<FString> SidesSeen;
	int32 SideN = 0;
	/** Hours until the harbor freezes (config.json "clock"), and how many of its ice reports have been on the radio. */
	int32 Hours = 0, IceSaid = 0;
	/** The alarm is set for tonight. */
	bool bAlarm = false;
	/** The stop you can see but have not made out yet, and whether you drove past it today. */
	FString Ahead;
	bool bPassed = false;
	/** The hour for stopping to look has been counted. */
	bool bLooked = false;
	TArray<FString> Visited;
	TArray<FWRMark> Marks;
	FString MetMark;
	/** Left behind alive in the opening, and not met again yet. */
	TArray<FString> Behind;
	FString MetBehind;
	bool bMetOdd = false;
	/** Left behind, and heard on the radio since: the one who turns up, if anybody does. */
	FString Heard;
	/** You held the bridge and the car went on without you. */
	bool bStayed = false;
	/** One over: the companion who is not who they were, and where it happened ("opening" or "left"). Only the last page may show it. */
	FString OneOver, OverWhere;
	/** Somebody left behind who came back as one over, until they get in. */
	FString LeftOver;
	TArray<FString> SignsUsed;
	/** Everybody you put out or named at the gate. */
	TArray<FString> Doubted;
	int32 SignDay = 0, AsideDay = 0;
	/** The next of the questions at the gate. */
	int32 GateAt = 0;
	/** Your own last line in the ledger, by ending, when it was settled earlier on the road. */
	TMap<FString, FString> Fates;
	bool bBoarded = false;
	/** The marshal has asked how many you are. */
	bool bCounted = false;
	/** The event that follows the one being played. */
	FString NextEvent;
	/** Where the car is going, empty for the port. The other places in the order this run hears of them, with which of its lines; the last day one was heard of. */
	FString Dest;
	TArray<TPair<FString, int32>> Ways;
	int32 WayDay = 0;
	/** The road has split; somebody you helped told you of one more place; somebody has given you their food. */
	bool bForked = false, bShared = false, bFed = false;

	// ----- hold, and the strange finds (WRGameHold.cpp)
	/** What is left of a find, and which finds have turned up in this run. Offer: one there is no room for, until you choose. */
	TMap<FString, int32> Uses;
	TSet<FString> Offered;
	TArray<FString> Offer;
	/** How often each of the things that are said more than once has been said. */
	TMap<FString, int32> SaidN;
	/** Who wears the dry coat, has the other half of the baby monitor, and rides on the sled. */
	FString Wear, Monitor, Rider;
	TArray<FString> Book;
	bool bCandle = false;
	/** The last day the tape was played, somebody was lost, Mara checked somebody, you went back for somebody, the storm chose a road. */
	int32 TapeDay = 0, GriefDay = 0, CheckedDay = 0, FetchedDay = 0, ClosedDay = 0;
	FString ClosedRoad;
	/** Done for this one night by a power or a find, and to whom: fix, wheel, talk, dose, heat, rope, cuffs, plank, flare, names. */
	TMap<FString, FString> Tonight;
	bool bAbed = false; // from the watch until morning
	/** The last day the chart was read, the weathervane followed, the album opened, the CB used, and Conrad spoke. SecretN: how often Joss led the way. */
	int32 ChartDay = 0, VaneDay = 0, AlbumDay = 0, CbDay = 0, RallyDay = 0, SecretN = 0;
	/** Who walked off last, and on which night. NextWeather: what the snow globe has shown. */
	FString LostId, NextWeather;
	int32 LostDay = 0;
	/** Who walked to the sea, and who froze where you left them. */
	TArray<FString> Walked, Frozen;
	/** How many were called back from it. */
	int32 Woken = 0;
	/** 1911: the pages found in this run, the days with an old road, and the last day you took it. */
	TArray<FString> PagesFound;
	TArray<int32> PageDays;
	int32 PageDay = 0;
	/** What the people you left were given and told. LeaveOne: whoever speaks for them. */
	bool bGaveFood = false, bGaveBlankets = false, bKeptBlankets = false;
	FString Told, LeaveOne;
	/** Who was in the car when you told them. */
	TArray<FString> ToldBefore;
	bool bMealSaid = false;
	/** Somebody on their feet in the night: what can be said to them, and how many tries are left. */
	FString WalkId;
	TArray<FString> WalkSay;
	int32 WalkLeft = 0, WalkTries = 0;
	/** You were out there and stood beside them when it began to be talked about. */
	bool bWalkMet = false;
	/** The dock: you took somebody aside. The ice: whom you call, how far you are, who stayed to help, and who came back. */
	bool bTalked = false;
	TArray<FString> CallIds, Returned;
	int32 CallAt = 0;
	FString CallFriend;
	/** What the next page of the calling shows (FWRScreen::Act), what came of the last answer, and how many of its paragraphs belong to that. */
	FString CallAct, CallWas;
	int32 CallParas = 0;
	void ActCall(FWRScreen& S, const FString& Who) const;

	// opening
	int32 SalvLeft = 0;
	TArray<FString> SalvDone;
	bool bSalvLurched = false;
	TArray<FString> SalvFreed;
	TArray<FString> SalvLost;
	int32 SalvTotal = 0;
	int32 SalvBonus = 0;
	bool bSalvLoad = true;
	bool bBoardingStarted = false;
	TArray<FString> Left;
	TArray<FString> Queue;

	FWRScreen Screen;
	FHandler Handler;

	// ----- helpers -----
	double Rand();
	template <typename T> const T& Pick(const TArray<T>& Arr) { return Arr[FMath::FloorToInt32(Rand() * Arr.Num())]; }
	int32 Weighted(const TArray<double>& Weights);
	TArray<FString> Shuffle(const TArray<FString>& In);
	FWRPerson& P(const FString& Id) { return People.FindChecked(Id); }
	const FWRPerson& P(const FString& Id) const { return People.FindChecked(Id); }
	TArray<FString> Aboard() const;
	/** The same, but at night without whoever sleeps through it or is locked in. */
	TArray<FString> Comps() const;
	TArray<FString> Everyone() const;
	bool Able(const FString& Id) const;
	/** Without an id: where you are, which is the second stop of the day while you are there. */
	const FWRJ& NodeJ(const FString& Id = FString()) const;
	const FWRJ& Cfg(const TCHAR* List, const FString& Id) const;
	FString HasSkill(const FString& Skill, const TArray<FString>* Ids = nullptr) const;
	FString HasFlaw(const FString& Flaw, const TArray<FString>* Ids = nullptr) const;
	int32 CargoCap() const;
	int32 CargoUsed() const;
	FString Names(const TArray<FString>& Ids) const;
	FWRPerson NewPerson(const FString& Id, const FString& Short, const FString& Name, const FString& Skill, const FString& Flaw) const;
	FString StatusLine() const;
	FString ConditionOf(const FWRPerson& Pn) const;

	void Show(const FWRScreen& InScreen, FHandler InHandler);
	void Act(const FWRInput& Input);
	void Cont(FWRScreen InScreen, FThen Then, const FString& Label = TEXT("Continue"));
	static FWRScreen Scene(const FString& Title, const FString& Stage, const TArray<FString>& Paras, const FString& Cine = FString());
	static FWRChoice Choice(const FString& Id, const FString& Label, const FString& Hint = FString(), bool bLocked = false);

	bool Test(const FWRJ& Cond, const FWRCtx& Ctx, bool bSolo = false) const;
	bool IsSolo(const FWRCtx& Ctx) const;
	bool TestRes(const FWRJ& ResCond) const;
	const FWRJ& CompJ(const FString& Id) const { return !Guest.IsNull() && GuestId() == Id ? Guest : GetCrew().FindId(Id); }
	const FString& GuestId() const { return Guest[TEXT("id")].S(); }
	void DrawGuest();
	void SetGuest(const FWRJ& G);
	void Welcome(const FString& Id, TArray<FString>& Notes);
	TArray<FString> Hidden() const;
	FString ClashWith(const FString& Id) const;
	TArray<FString> CanReturn() const;
	TArray<FString> Resolve(const FString& Sel, const FWRCtx& Ctx);
	TArray<FString> Resolve1(const FString& Sel, const FWRCtx& Ctx);
	FString Fmt(const FString& Text, const FWRCtx& Ctx) const;
	TArray<FString> SayOne(const FString& Text, const FWRCtx& Ctx) const;
	TArray<FString> Say(const FWRJ& Text, const FWRCtx& Ctx) const;
	FString SayText(const FWRJ& Text, const FWRCtx& Ctx) const { return FString::Join(Say(Text, Ctx), TEXT("\n")); }
	TArray<FString> SayBoth(const FWRJ& A, const FWRJ& B, const FWRCtx& Ctx) const;
	TArray<FString> SayLine(const TCHAR* Key, const FWRCtx& Ctx) const;
	FString SpeakerOf(const FString& Who, const FWRCtx& Ctx) const;
	FWRCtx AboutCtx(const FString& Id = FString(), const TMap<FString, FString>& Vars = TMap<FString, FString>()) const;
	void ApplyOne(const FWRJ& F, const FWRCtx& Ctx, TArray<FString>& Notes);
	TArray<FString> ApplyFx(const FWRJ& Fx, const FWRCtx& Ctx);
	void Kill(const FString& Id, const FString& Line, TArray<FString>* Notes);
	void Gone(const FString& Id, const FString& Line, TArray<FString>* Notes);
	void Join(const FString& Id, TArray<FString>& Notes);
	void ReturnOdds(const FString& Id);

	// hold, and the strange finds (WRGameHold.cpp)
	const FWRJ& HoldJ() const;
	bool HoldOn() const;
	FString Pw(const TCHAR* What) const;
	bool Stormy() const;
	bool StormProof() const;
	TArray<FString> Strange() const;
	FString DrawFind();
	const FWRJ& Turn(const TCHAR* Key, const FWRJ& List);
	bool IsOver(const FString& Id) const;
	void Drop(const FString& It);
	void GainItem(const FString& Item, TArray<FString>& Notes);
	void BondBy(const FString& Id, int32 N, TArray<FString>& Notes);
	bool SaysCold(const FString& Id) const;
	TArray<FString> HoldDawn();
	TArray<FString> HoldSigns();
	void HoldTruth(FWRScreen& S, bool bThere, bool bAboard) const;

	// the dawn (ending.json, dawn and call): every ending meets it, from another place
	using FCalled = TFunction<void(bool, const TArray<FString>&)>;
	/** People of yours who are out on the ice, and those you left who got to the ferry by themselves. */
	TArray<FString> OnIce() const;
	TArray<FString> OnBoat() const;
	/** You left them with something, or with the truth. It is what they remember. */
	bool LeftWell(const FString& Id) const;
	/** A token that stands for lines of the dawn. False if it is not one. */
	bool DawnLines(const FString& Key, const FWRCtx& Ctx, TArray<FString>& Out) const;
	/** You call one person: with what matters to them, by name, or with the bell. Then: did they turn around, and what was said. */
	void CallOne(const FString& Id, const FString& Title, int32 Tries, const TArray<FString>& Lead, FCalled Then);
	void CallScreen(const FString& Title, const TArray<FString>& Paras, FCalled Then);
	void CallIce();
	/** Whoever the Sleeper has in your car walks out onto the ice; what is said as they go. */
	TArray<FString> FollowOut();
	void CallNext(TArray<FString> Lead);
	void CallEnd(const TArray<FString>& Lead);
	void GateTalk(const FString& Id);
	FString Walker() const;
	void Lose(const FString& Id, TArray<FString>& Notes);
	FString WalkTitle(const FString& Id) const;
	void CloseRoad(TArray<FString>& Paras);
	FString ClosedHint() const;
	void Fetchable(FWRScreen& S) const;
	FWRCtx LeaveCtx() const;
	bool LeaveFree() const;
	const FWRJ& LeaveLine(const FString& Key) const;

	// phases
	void Opening();
	void OpenSurvivors();
	const TArray<FWRJ>& OpenCars() const;
	void TakeCar(const FWRJ& InCar);
	void OpenDilemma();
	void OpenCar();
	void OpenSalvage(TArray<FString> Paras);
	void OpenBoarding();
	void BoardNext(TArray<FString> Paras);
	TArray<FString> RefusedWords(const FString& Id) const;
	void SeatAct(FWRScreen& S, const TCHAR* What, int32 Before);
	void LeaveOut(const FString& Id);
	/** Who got in and who was told no since the last page, for the staging. */
	TArray<FString> SeatWas;
	TArray<FString> SeatPerson(const FString& Id);
	void OpenLastLook();
	void OpenLeave();
	void LeaveGive(const TArray<FString>& Paras);
	void LeaveTell(TArray<FString> Paras);
	void OfferFind(FThen Then);
	void Finds(bool bMorning, FWRScreen& S) const;
	bool UseFind(const FString& Id, TFunction<void(const TArray<FString>&)> Back);
	/** The powers and finds that came after the first test: called by Finds and UseFind. */
	void MoreFinds(bool bMorning, FWRScreen& S) const;
	bool UseMore(const FString& Id, TFunction<void(const TArray<FString>&)> Back, TFunction<void(const TCHAR*, const TArray<FString>&, const TArray<FString>&, TFunction<void(const FString&)>)> Who);
	void BringBack(const FString& Id, TArray<FString>& Notes);
	bool Through() const;
	int32 EarlyHours() const;
	TArray<const FWRJ*> CbLeft() const;
	bool ArmyRoad(const FWRJ*& OutTo, int32& OutCost, int32& OutHours) const;
	bool IceRoad(const FWRJ*& OutTo, int32& OutCost, int32& OutHours) const;
	void Byways(FWRScreen& S) const;
	void Byway(const FString& Id);
	void SecretPlace();
	/** Reached: how you got to them on your own watch, "back" in good time or "late". bDozed: you sat still and may have missed it. */
	void WalkOff(const FString& Id, const TArray<FString>& Lead, FThen Then, const FString& Reached = FString(), bool bDozed = false);
	typedef TFunction<void(const TArray<FString>& Lead, const FString& Reached, bool bDozed)> FWatched;
	void NightWatch(const TArray<FString>& Lead, FWatched Next);
	void WatchOver(const TArray<FString>& Lead, const FString& Reached, bool bDozed);
	void DrawSay(const FString& Id);
	void WalkScreen(const TArray<FString>& Paras, FThen Then, int32 LeadParas = 0);
	void Fetch(const FString& Id);
	// 1911 (names1911.json, events_1911.json)
	void DrawPageDays();
	TArray<FString> PagesKnown() const;
	void OldRoad(FWRScreen& S) const;
	void TakeOldRoad();
	void Twist(const TArray<FString>& Ids);
	void Dawn();
	void Morning(const TArray<FString>& Report);
	void Treat(const FString& Id);
	TArray<FString> Starving();
	void Rations(const TArray<FString>& Error);
	int32 LegCost(const FWRJ& N) const;
	/** The clock runs: until the harbor freezes, or inland until the storm closes the road. HoursKey picks the words. */
	bool ClockOn() const;
	FString HoursKey(const TCHAR* Key) const { return FString(Key) + (Dest.IsEmpty() ? TEXT("") : TEXT("In")); }
	// ----- places to end up (places.json), in WRGameHold.cpp
	void DrawWays();
	const FWRJ& Way(const FString& Id) const { return D->Places[TEXT("places")].FindId(Id); }
	TArray<FString> WaysKnown() const;
	TArray<FString> HearOf();
	void Fork(const TArray<FString>& Paras);
	void TurnInland(const FWRJ& W);
	void EndPlace();
	/** The words of a run that ends before it gets anywhere; away from the sea some are others. */
	FWRJ FailJ(const FString& Id) const;
	bool UnknownOn() const;
	int32 LegHours(const FWRJ& N) const;
	int32 NeedHours() const;
	TArray<FString> HoursLine() const;
	TArray<FString> IceReport();
	FString PlaceName() const;
	FString RoadLabel(const FWRJ& N) const;
	const FWRJ* DrawStop();
	void Approach();
	void Road(const TArray<FString>& Paras);
	/** Shown: the fuel the player was told it takes, or -1 to work it out now. */
	void Travel(const FWRJ* N, int32 Shown = -1, int32 Took = -1);
	void EndNight();
	void FinalLeg(const TArray<FString>& Report);
	const FWRJ* Event(const FString& Id) const;
	const FWRJ* DrawEvent(const FString& Deck);
	FString Because(const FWRMark& M) const;
	void RunEvent(const FWRJ* Ev, FWRCtx Extra, FThen Then, const TArray<FString>& Lead);
	void Stop();
	void BeforeDark(bool bLate = false);
	void Scavenge(const TArray<FString>& Ids);
	void AfterScavenge(const TArray<FString>& Ids, const TArray<FString>& Lead, const TArray<FString>& LeadNotes, bool bLate);
	void Night(const TArray<FString>& Lead, bool bSeats = true);
	bool Mutinous() const;
	TArray<FString> Seats();
	void WatchPick(const TArray<FString>& Paras);
	const FWRJ& SecretEnd(const FString& Id) const;
	void AddRoad(FWRScreen& S, const FWRJ* Why = nullptr, const FString& Who = FString()) const;
	void EndArrival();
	void EndStayed();
	TArray<FString> ComeIn(const FWRCtx& Ctx) const;
	void Gate(TArray<FString> Lead = TArray<FString>(), bool bAgain = false);
	/** How many people you put out or named, taken back or not. */
	int32 Outs() const;
	/** The people you helped on the road who can still come: entries of ending.json "helpers". */
	TArray<const FWRJ*> Helped() const;
	/** Whoever you took aside at some point, kept, and who trusts you, the closest first. */
	TArray<FString> Kept() const;
	void Aside();
	bool OverAboard() const { return !OneOver.IsEmpty() && Party.Contains(OneOver); }
	void ChooseOver();
	TArray<FString> Signs();
	/** Whoever of these is really there to answer: not somebody the Sleeper has. */
	FWRCtx ClearCtx(FWRCtx Ctx) const;
	/** Real people who were put out or named, and never taken back. */
	TArray<FString> Wronged() const;
	/** There: somebody was at the harbor to see it. Aboard: and on the ferry. */
	void AddTruth(FWRScreen& S, bool bThere, bool bAboard) const;
	void PutOut(const FString& Id, const FString& Line, TArray<FString>& Notes);
	void EndFail();

	/** The debug menu asked for this bad arrival, or for "none". Empty: the rules decide. */
	FString ForcedBad;
	void DebugReady();
	void DebugStand(const FString& Type);
	void DebugStandBefore();
	void DebugCamp();
	void DebugMeet(const FWRJ& E);
};
