#pragma once

#include "CoreMinimal.h"
#include "WRScreen.generated.h"

/** What kind of input the current screen wants. */
UENUM(BlueprintType)
enum class EWRScreenType : uint8
{
	Scene,   // text + one choice out of a list
	Pick,    // choose between Min and Max people
	Ration,  // one ration level per person
	Scavenge,// walk the site and bring back pickups
	Ending,  // the run is over
	Watch    // stand the night watch on foot, or sit still
};

USTRUCT(BlueprintType)
struct FWRChoice
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Id;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Label;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Hint;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") bool bLocked = false;
};

USTRUCT(BlueprintType)
struct FWRPickOption
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Id;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Label;
};

USTRUCT(BlueprintType)
struct FWRRationPerson
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Id;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Name;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Hunger = 0;
};

USTRUCT(BlueprintType)
struct FWRRationLevel
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Id;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Label;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Food = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Water = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Hunger = 0;
};

/** One thing lying around a site. */
USTRUCT(BlueprintType)
struct FWRPickup
{
	GENERATED_BODY()
	/** A resource id (food, water, fuel, med, scrap) or "item". */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Kind;
	/** Item id when Kind is "item". */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Item;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Label;
	/** 0 near the car, 1 further in, 2 far away or inside. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Reach = 0;
};

USTRUCT(BlueprintType)
struct FWRLedgerEntry
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Name;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Line;
};

USTRUCT(BlueprintType)
struct FWREpilogue
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Name;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Id;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Text;
};

/** One line of the last page: something you did on the road, and what came of it. */
USTRUCT(BlueprintType)
struct FWRRoadEntry
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Day = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Text;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Came;
};

/** One screen of the game. The UI shows exactly this and sends back one input. */
USTRUCT(BlueprintType)
struct FWRScreen
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") EWRScreenType Type = EWRScreenType::Scene;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Title;
	/** Stage id from config.json "stages": which set the camera should be on. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Stage;
	/** "", "vignette", "scene" or "death". */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Cine;
	/** What is said, one line each. "@walt Words." is spoken by Walt, "# Words." is silent; WRLines::Unmark takes the mark off. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FString> Paras;
	/** What happens in this scene, for the staging. Never shown. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString See;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FString> Notes;
	/** Who the event is about (its "actor"), "player" when that is you. For the staging. */
	FString Lead;
	/** A page of the rules that is acted out although it is no event: "h_walk" begins it, "h_walk/back" is what came of it. ActWho: who it happens to. WRSleeper.inl. */
	FString Act, ActWho;
	/** "h_seat/ask" and the pages after it: what came of the page before, "in:toby" or "out:toby", in the order it happened, and how many paragraphs of this page still belong to that. */
	TArray<FString> ActWas;
	int32 ActParas = 0;
	/** How many of the paragraphs were said on the way here, before what this page is about. */
	int32 LeadParas = 0;
	/** The day and the thing you did that brought this scene about, or empty. Shown small, never spoken. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Because;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWRChoice> Choices;
	/** True on the screen where the next stop is chosen. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") bool bMap = false;

	// Pick
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWRPickOption> Options;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Min = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Max = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Confirm;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString None;

	// Ration
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWRRationPerson> People;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWRRationLevel> Levels;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 StockFood = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 StockWater = 0;

	// Scavenge
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWRPickup> Pickups;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 TimeLimit = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 CarryLimit = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Site;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 SiteSeed = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") bool bGlow = false;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FString> Scavengers;

	// Watch
	/** What keeps the camp warm: "fire" (wood), "pipe" (the heater, as long as the tailpipe is free of snow) or "none" (nothing you could do). */
	FString WatchMode;
	/** Who gets up during it, or nobody. bWatchStray: only half asleep; otherwise the Sleeper has them and they walk to the sea. */
	FString WatchUp;
	bool bWatchStray = false;
	/** Who stands watch with you, who does not hold on well (the worst first), and who sleeps. */
	FString WatchHelper;
	TArray<FString> WatchLow, WatchSleepers;
	/** 0 still, 1 snow, 2 a storm. */
	int32 WatchWind = 0;
	bool bWatchDog = false;
	int32 WatchSeed = 0;

	// Ending
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Result;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FString> BadParas;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString LedgerTitle;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString LedgerIntro;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWRLedgerEntry> Ledger;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWREpilogue> Epilogues;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString PlayerText;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWRRoadEntry> Road;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int64 Seed = 0;
};

/** One row of the status strip. */
USTRUCT(BlueprintType)
struct FWRPersonStatus
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Id;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Name;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Skill;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Flaw;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") int32 Bond = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Condition;
};

/** One stop on the map. */
USTRUCT(BlueprintType)
struct FWRMapNode
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Id;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Name;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Type;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") float X = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") float Y = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") bool bCurrent = false;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") bool bReachable = false;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") bool bVisited = false;
};
