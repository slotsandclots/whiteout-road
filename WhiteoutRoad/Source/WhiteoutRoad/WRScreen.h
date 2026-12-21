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
	Ending   // the run is over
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
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FString> Paras;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FString> Notes;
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

	// Ending
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString Result;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FString> BadParas;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString LedgerTitle;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString LedgerIntro;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWRLedgerEntry> Ledger;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") TArray<FWREpilogue> Epilogues;
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout") FString PlayerText;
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
