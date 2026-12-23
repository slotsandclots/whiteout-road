#pragma once

#include "CoreMinimal.h"
#include "WRJson.h"

struct FWRData;

/** One control of the debug menu, a line of data/debug.json. */
struct FWRKnob
{
	FString Label, Hint;
	/** A number of a data file ("config/start/res/food", "events/r_ice/weight"), or a setting the code asks for ("look.fog"). */
	FString Path;
	double Min = 0.0, Max = 1.0, Step = 0.1, Default = 1.0;
	/** On or off instead of a slider. */
	bool bSwitch = false;
};
struct FWRKnobGroup { FString Name, Note; TArray<FWRKnob> Knobs; };
/** Panel: a part of the page that is written in code (SWRDebug.cpp), shown above the groups. */
struct FWRKnobTab { FString Name, Panel; TArray<FWRKnobGroup> Groups; };

/**
 * What was changed in the debug menu. Only the changes are kept, in a file of their own next to the saved game, so that
 * new numbers in the data files still arrive for everything that was not touched. The data files are never written to.
 *
 * A path with a "/" is a number in the data: <file>/<key>/<key>..., where a list is entered by "id" or by index. It is
 * changed in the loaded data, so the rules read it like any other number. Everything else is only stored here, and read with Get.
 */
class WHITEOUTROAD_API FWRTuning
{
public:
	/** Reads the list of controls. InData may be null; it must outlive this. */
	bool Init(const FString& KnobFile, FWRData* InData);
	const TArray<FWRKnobTab>& GetTabs() const { return Tabs; }
	bool HasButton() const { return bButton; }

	/** The changed value, or Default. */
	double Get(const FString& Path, double Default) const { const FChange* C = Changes.Find(Path); return C ? C->Value : Default; }
	/** What a control shows: the changed value, the number in the data, or the control's own default. */
	double Shown(const FWRKnob& K) const;
	/** The number in the data files as they are on disk. */
	double Original(const FString& Path, double Default) const;
	/** Whether the path leads to a number in the loaded data. */
	bool IsData(const FString& Path) const { return Find(Path) != nullptr; }
	bool IsChanged(const FString& Path) const { return Changes.Contains(Path); }
	int32 Num() const { return Changes.Num(); }
	/** Whether a number of the rules is changed, and not only how the game looks and sounds. Such a run is not recorded. */
	bool ChangesRules() const;
	/** Default: what it was without this menu. Setting it back to that takes the change off the list. */
	void Set(const FString& Path, double Value, double Default);
	void Reset(const FString& Path);
	void ResetAll();
	/** The changes as text, one a line, for somebody to put into the game: "config/start/res/food: 6 -> 9". */
	FString Describe() const;

	// ----- the file
	FString ToJson() const;
	/** False, and nothing changed, if the text is no such file. Changes whose number is gone are left out; OutLost counts them. */
	bool FromJson(const FString& Text, int32* OutLost = nullptr);
	bool Load(const FString& Path);
	bool Save(const FString& Path) const;
	/** Rounds to the steps of a control, inside its range. */
	static double Snap(double Value, double Min, double Max, double Step);

private:
	struct FChange { double Value = 0.0, Was = 0.0; };
	TArray<FWRKnobTab> Tabs;
	TMap<FString, FChange> Changes;
	FWRData* Data = nullptr;
	bool bButton = false;

	/** The number at that path, or null. */
	FWRJ* Find(const FString& Path) const;
};
