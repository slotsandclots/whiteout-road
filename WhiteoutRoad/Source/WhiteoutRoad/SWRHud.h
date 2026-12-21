#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/SLeafWidget.h"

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

private:
	TWeakObjectPtr<AWRDirector> Director;

	// per-screen UI state
	TArray<FString> Picked;
	TMap<FString, FString> RationLevels;
	int32 Revealed = 0;
	int32 RevealTotal = 0;
	float RevealClock = 0.f;
	int32 ScrollFrames = 0;
	TSharedPtr<class SScrollBox> EndScroll;

	UWRGame* Game() const;
	void Rebuild();
	TSharedRef<SWidget> BuildStatus();
	TSharedRef<SWidget> BuildMap();
	TSharedRef<SWidget> BuildPanel();
	TSharedRef<SWidget> BuildSceneBody();
	TSharedRef<SWidget> BuildPickBody();
	TSharedRef<SWidget> BuildRationBody();
	TSharedRef<SWidget> BuildScavengeBody();
	TSharedRef<SWidget> BuildEnding();
};
