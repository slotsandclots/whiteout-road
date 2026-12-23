#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/SLeafWidget.h"
#include "WRLines.h"

class AWRDirector;
class UWRGame;

/** The route map: nodes and edges from map.json, with the current stop and the reachable stops marked. */
class SWRMap : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SWRMap) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AWRDirector>, Director)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(560, 300); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements,
		int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	TWeakObjectPtr<AWRDirector> Director;
};

/** Everything on screen during a walk: light-left bar, what you carry, labels over the things lying around. */
class SWRWalk : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SWRWalk) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AWRDirector>, Director)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1280, 720); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements,
		int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	TWeakObjectPtr<AWRDirector> Director;
};

/**
 * The whole interface, built in code: status strip, map, the lower-third panel with text and choices,
 * the people picker, the rations screen and the ending with its ledger. Mouse only.
 */
class SWRHud : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SWRHud) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AWRDirector>, Director)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	virtual void Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime) override;

	/** Called by the director whenever the game shows a new screen. */
	void OnNewScreen();
	/** Click or Space: finish the line that is being typed, or go to the next one. */
	void Advance();
	/** Right-click or Escape: show the whole screen at once. */
	void SkipText();
	/** The numbers on screen have changed; the text goes on where it is. */
	void Refresh() { Rebuild(); }
	/** Settings and the log would hold up the text of the next screen. */
	void CloseWindows() { bLogOpen = bSettingsOpen = false; }

private:
	TWeakObjectPtr<AWRDirector> Director;

	// per-screen UI state
	TArray<FString> Picked;
	TMap<FString, FString> RationLevels;
	int32 Revealed = 0;
	int32 RevealTotal = 0;
	float RevealClock = 0.f;
	/** The ending read aloud: the lines of the piece just brought in, played one after another. */
	TArray<FWRLine> EndQueue;
	int32 EndIdx = 0;
	float EndLeft = 0.f;
	bool bEndVoiced = false;
	void ShowAllEnding();
	void QueueEnding(int32 Step);
	int32 ScrollFrames = 0;
	/** Where to scroll to once laid out: this offset if it is not negative, else the last page if asked for, else the end. */
	float KeepOffset = -1.f;
	bool bToRoad = false;
	TSharedPtr<SWidget> RoadHeading;
	TSharedPtr<class SScrollBox> EndScroll;

	// subtitles: the text of a screen arrives one line at a time
	TArray<FWRLine> Lines;
	int32 LineIdx = 0;
	float LineClock = 0.f, LineLength = 3.f, DoneClock = 0.f, ViewHeight = 1080.f;
	bool bLineStarted = false, bLineVoiced = false, bTextDone = true, bSkipped = false, bAlreadySaid = false, bWasBusy = false;
	bool bLogOpen = false, bSettingsOpen = false, bSubtitles = true;
	int32 SubSize = 1;
	TArray<FString> History;
	TSharedPtr<SWidget> BodyBox;

	void FinishText(bool bBySkip);
	EVisibility BodyShown() const;
	TSharedRef<SWidget> BuildLinePanel();
	TSharedRef<SWidget> BuildLog();
	TSharedRef<SWidget> BuildSettings();
	TSharedRef<SWidget> BuildCorner();

	UWRGame* Game() const;
	/** The words of a line as they are printed, with the name of whoever says them in front. */
	FString Readable(const FString& Text) const;
	void Rebuild();
	void SettleNew();
	TSharedRef<SWidget> BuildStatus();
	TSharedRef<SWidget> BuildMap();
	TSharedRef<SWidget> BuildPanel();
	TSharedRef<SWidget> BuildSceneBody();
	TSharedRef<SWidget> BuildPickBody();
	TSharedRef<SWidget> BuildRationBody();
	TSharedRef<SWidget> BuildScavengeBody();
	TSharedRef<SWidget> BuildEnding();
	/** The start screen: the openings, what is locked and why, and the runs so far. */
	TSharedRef<SWidget> BuildMenu();
	TSharedRef<SWidget> BuildRunHistory();
};
