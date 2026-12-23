#pragma once

#include "CoreMinimal.h"
#include "WRJson.h"

/** What the profile keeps of one finished run. Game::summary() in the reference. */
struct FWRRunSummary
{
	FString Opening, Result, Place;
	int64 Seed = 0;
	int32 Day = 0, Ledger = 0, Fever = 0;
	bool bEmptyTank = false;
	TArray<FString> Alive;
	/** The events it showed, for Recent(). Empty in runs saved before this was kept. */
	TArray<FString> Events;
	/** People who walked to the sea, people called back from it, and the pages of 1911 found. Counted when the run is recorded, not kept in the list of runs. */
	int32 Walked = 0, Woken = 0;
	TArray<FString> Pages;
	/** The day it was played, 2026-12-21. Only for the history list; no rule reads it. */
	FString Date;
};

/** What the next run is weighed by. */
struct FWRPast
{
	/** How many runs ago each event was last seen, 0 for the last run. */
	TMap<FString, int32> Ago;
	/** The endings that have happened. */
	TArray<FString> Found;
};

/** What the next run may use: what is still locked, as kind:id, and the pages of 1911 found so far. */
struct FWRKept
{
	TArray<FString> Locked, Pages;
};

struct FWROpeningStats
{
	int32 Plays = 0, Arrived = 0, Best = 0;
};

/**
 * What is kept between runs: which openings are unlocked, totals, and the last runs.
 * The rules are a port of reference/profile.js and live in data/unlocks.json; WRCheck compares the two.
 * Reading and writing the save file is only here.
 */
class WHITEOUTROAD_API FWRProfile
{
public:
	/** Rules is unlocks.json, Openings every opening file that is present. Both must outlive the profile. */
	void Init(const FWRJ& InRules, const TMap<FString, FWRJ>& InOpenings);

	/** Adds a finished run. Returns the openings it unlocked. */
	TArray<FString> Record(const FWRRunSummary& S);
	/** A random unlocked opening, Roll in [0, 1): never the one just played unless it is the only one; less played is likelier. */
	FString PickRandom(double Roll) const;
	/** What the next run is weighed by. False before the first run. */
	bool Recent(FWRPast& Out) const;
	/** What the next run may use. */
	FWRKept Kept() const;
	/** What the last recorded run added to the pools: ids of unlocks.json "pools". */
	const TArray<FString>& GetNews() const { return News; }
	const FWRJ& Pool(const FString& Id) const { return (*Rules)[TEXT("pools")].FindId(Id); }
	const TArray<FString>& GetPages() const { return Pages; }
	/** How many of the ways a run can end have happened, and how many there are. */
	int32 EndingsFound() const;
	int32 EndingsAll() const { return (*Rules)[TEXT("results")].Keys.Num(); }
	bool IsUnlocked(const FString& Id) const { return Unlocked.Contains(Id); }
	/** How a locked opening is opened. */
	FString Hint(const FString& Id) const;
	/** One line of the run history. */
	FString Line(const FWRRunSummary& S) const;
	/** The openings that are present, in the order of unlocks.json. */
	TArray<FString> Ids() const;
	FString Title(const FString& Id) const;
	FString Card(const FString& Id) const { return Rule(Id)[TEXT("card")].S(); }
	const FWRJ& GetRules() const { return *Rules; }
	int32 Total(const FString& Counter) const { return Totals.FindRef(Counter); }
	FWROpeningStats Stats(const FString& Id) const { return Openings.FindRef(Id); }
	/** Oldest first. */
	const TArray<FWRRunSummary>& GetHistory() const { return History; }
	/** The same text as describe() in the reference. */
	FString Describe(const FWRRunSummary& S, const TArray<FString>& Won, double Roll) const;

	// ----- the save file
	/** <Project>/Saved/SaveGames/WhiteoutRoad.json */
	static FString DefaultPath();
	FString ToJson() const;
	/** False, and nothing changed, if the text is not a save file. */
	bool FromJson(const FString& Text);
	/** Reads the file, or its backup if the file is damaged. False if there was nothing to read. */
	bool Load(const FString& Path);
	/** Writes a new file next to the old one, then swaps them, keeping the old one as the backup. */
	bool Save(const FString& Path) const;

private:
	const FWRJ* Rules = nullptr;
	const TMap<FString, FWRJ>* Files = nullptr;
	TArray<FString> Unlocked;
	TMap<FString, int32> Totals;
	TMap<FString, FWROpeningStats> Openings;
	TArray<FWRRunSummary> History;
	/** The endings that have happened, in the order they did. */
	TArray<FString> Found;
	/** What widens the pools and is open, what the last refresh opened, and the pages of 1911. */
	TArray<FString> Opened, News, Pages;

	const FWRJ& Rule(const FString& Id) const { return (*Rules)[TEXT("openings")].FindId(Id); }
	bool Met(const FWRJ& R) const;
	TArray<FString> Refresh();
};
