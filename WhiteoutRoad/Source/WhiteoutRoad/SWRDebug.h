#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"

class AWRDirector;
class UWRGame;
class SVerticalBox;
class SScrollBox;
class SBox;
struct FWRKnob;

/**
 * The debug menu (F8): a window at the side of the screen, over the running game. The pages and most sliders come from
 * data/debug.json; what depends on the run (where to go, who is in the car, the odds of this event) is built here.
 */
class SWRDebug : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SWRDebug) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AWRDirector>, Director)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	virtual void Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime) override;
	/** For tests: turns to a page, counted from 0. */
	static void ShowTab(int32 Index) { Tab = Index; }

private:
	TWeakObjectPtr<AWRDirector> Director;
	TSharedPtr<SScrollBox> Page;
	TSharedPtr<SBox> TabBox;
	/** Kept while the game runs, so that the menu opens where it was closed. */
	static int32 Tab;
	static bool bRight;
	bool bAskReset = false, bCopied = false, bRebuild = false;
	/** What the page was built for. When it changes (another scene, another event, somebody has left), it is built again. */
	FString BuiltFor;

	UWRGame* Game() const;
	FString Signature() const;
	void BuildFrame();
	void BuildTabs();
	void BuildPage();

	// the parts of a page
	void Heading(const FString& Name, const FString& Note = FString());
	void Note(const FString& Words);
	void Slider(const FString& Label, const FString& Hint, double Min, double Max, double Step, TFunction<double()> Get, TFunction<void(double)> Set, TFunction<bool()> IsChanged = nullptr, TFunction<void()> Reset = nullptr);
	void Switch(const FString& Label, const FString& Hint, TFunction<bool()> Get, TFunction<void(bool)> Set, TFunction<bool()> IsChanged = nullptr, TFunction<void()> Reset = nullptr);
	/** Buttons side by side, as many in a row as fit. Lit: the one that is on. */
	struct FButton { FString Label; TFunction<void()> Do; TFunction<bool()> Lit; };
	void Buttons(const TArray<FButton>& List, int32 PerRow = 3);
	void Knob(const FWRKnob& K);
	/** A slider for a value of the menu's own that is not in debug.json. */
	void Value(const FString& Label, const FString& Path, double Min, double Max, double Step, double Default, const FString& Hint = FString());

	void PageGoTo();
	void PageRun();
	void PagePeople();
	void PageEvent();
	void PagePlace();
	void PageShot();
	void PageSound();
};
