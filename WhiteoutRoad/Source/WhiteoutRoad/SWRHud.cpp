#include "SWRHud.h"
#include "WRDirector.h"
#include "WRGame.h"
#include "WRAudio.h"
#include "HAL/PlatformMisc.h"
#include "Misc/ConfigCacheIni.h"
#include "Brushes/SlateColorBrush.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Styling/SlateTypes.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SExpandableArea.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	const FLinearColor ColText(0.86f, 0.88f, 0.92f);
	const FLinearColor ColDim(0.50f, 0.54f, 0.60f);
	const FLinearColor ColAmber(1.0f, 0.66f, 0.22f);
	const FLinearColor ColRed(1.0f, 0.32f, 0.26f);
	const FLinearColor ColGood(0.55f, 0.85f, 0.60f);
	const FLinearColor ColPanel(0.0f, 0.005f, 0.012f, 0.80f);

	FSlateFontInfo Font(int32 Size, const TCHAR* Face = TEXT("Regular"))
	{
		return FCoreStyle::GetDefaultFontStyle(Face, Size);
	}
	/** With a dark edge, so that it can be read over snow. */
	FSlateFontInfo Outlined(int32 Size)
	{
		FSlateFontInfo F = Font(Size);
		F.OutlineSettings = FFontOutlineSettings(2, FLinearColor(0.f, 0.f, 0.f, 0.85f));
		return F;
	}
	const FSlateBrush* White()
	{
		return FCoreStyle::Get().GetBrush("WhiteBrush");
	}
	FButtonStyle MakeStyle(const FLinearColor& Normal, const FLinearColor& Hover, const FLinearColor& Pressed)
	{
		FButtonStyle S;
		S.SetNormal(FSlateColorBrush(Normal));
		S.SetHovered(FSlateColorBrush(Hover));
		S.SetPressed(FSlateColorBrush(Pressed));
		S.SetDisabled(FSlateColorBrush(FLinearColor(0.03f, 0.03f, 0.035f, 0.85f)));
		S.SetNormalPadding(FMargin(16, 9));
		S.SetPressedPadding(FMargin(16, 10, 16, 8));
		return S;
	}
	const FButtonStyle& ChoiceStyle()
	{
		static const FButtonStyle S = MakeStyle(FLinearColor(0.07f, 0.09f, 0.13f, 0.95f), FLinearColor(0.16f, 0.22f, 0.32f, 1.f), FLinearColor(0.28f, 0.36f, 0.50f, 1.f));
		return S;
	}
	const FButtonStyle& OnStyle()
	{
		static const FButtonStyle S = MakeStyle(FLinearColor(0.42f, 0.24f, 0.05f, 1.f), FLinearColor(0.55f, 0.32f, 0.08f, 1.f), FLinearColor(0.65f, 0.40f, 0.12f, 1.f));
		return S;
	}
	const FButtonStyle& GoStyle()
	{
		static const FButtonStyle S = MakeStyle(FLinearColor(0.10f, 0.22f, 0.16f, 0.98f), FLinearColor(0.16f, 0.36f, 0.25f, 1.f), FLinearColor(0.24f, 0.50f, 0.34f, 1.f));
		return S;
	}

	TSharedRef<STextBlock> Text(const FString& S, int32 Size, const FLinearColor& Color = ColText, const TCHAR* Face = TEXT("Regular"), bool bWrap = true)
	{
		return SNew(STextBlock).Text(FText::FromString(S)).Font(Font(Size, Face)).ColorAndOpacity(Color).AutoWrapText(bWrap);
	}
	FSimpleDelegate HoverCue(TWeakObjectPtr<AWRDirector> Dir)
	{
		return FSimpleDelegate::CreateLambda([Dir]() { if (AWRDirector* D = Dir.Get()) { if (D->GetAudio()) { D->GetAudio()->PlayOnce(TEXT("hover"), 0.35f); } } });
	}
	/** Opens the debug menu, as F8 does. Not there if data/debug.json has "button" off. */
	TSharedRef<SWidget> DebugButton(TWeakObjectPtr<AWRDirector> Dir, int32 Size, const FLinearColor& Color)
	{
		if (!Dir.IsValid() || !Dir->GetTuning().HasButton()) { return SNullWidget::NullWidget; }
		return SNew(SButton).IsFocusable(false).ButtonStyle(&ChoiceStyle())
			.OnClicked_Lambda([Dir]() { if (AWRDirector* D = Dir.Get()) { D->ToggleDebug(); } return FReply::Handled(); })
			[Text(TEXT("Debug (F8)"), Size, Color, TEXT("Bold"), false)];
	}
	/** What you did that led to this scene: an amber edge and one line, above the text. */
	TSharedRef<SWidget> Reminder(const FString& S, int32 Size)
	{
		return SNew(SBox).Padding(FMargin(0, 2, 0, 10))
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(3)[SNew(SImage).Image(White()).ColorAndOpacity(ColAmber)]]
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(10, 0, 0, 0)[Text(S, Size)]
		];
	}
	const TCHAR* HudSection = TEXT("WhiteoutRoad.Subtitles");

	TSharedRef<SWidget> Panel(const TSharedRef<SWidget>& Content, const FMargin& Padding = FMargin(28, 20), const FLinearColor& Color = ColPanel)
	{
		return SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Color).Padding(Padding)[Content];
	}
	FString HungerWord(int32 Hunger, int32 WeakAt, int32 DeathAt)
	{
		if (Hunger >= DeathAt) { return TEXT("starving"); }
		if (Hunger >= WeakAt) { return TEXT("weak with hunger"); }
		if (Hunger >= 2) { return TEXT("hungry"); }
		return TEXT("fed");
	}
}

// ================================================================== map

void SWRMap::Construct(const FArguments& InArgs)
{
	Director = InArgs._Director;
}

int32 SWRMap::OnPaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& MyCullingRect, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const
{
	const AWRDirector* Dir = Director.Get();
	const UWRGame* G = Dir ? Dir->GetGame() : nullptr;
	if (!G) { return LayerId; }
	const FVector2D Size = Geo.GetLocalSize();
	const FVector2D Pad(52, 24);
	auto ToLocal = [&](float X, float Y) { return FVector2D(Pad.X + (Size.X - 2 * Pad.X) * X / 100.f, Pad.Y + (Size.Y - 2 * Pad.Y - 14) * Y / 100.f); };

	const TArray<FWRMapNode> Nodes = G->GetMapNodes();
	TMap<FString, const FWRMapNode*> ById;
	FString Current;
	for (const FWRMapNode& N : Nodes) { ById.Add(N.Id, &N); if (N.bCurrent) { Current = N.Id; } }

	for (const TPair<FString, FString>& E : G->GetMapEdges())
	{
		const FWRMapNode* A = ById.FindRef(E.Key);
		const FWRMapNode* B = ById.FindRef(E.Value);
		if (!A || !B) { continue; }
		const bool bOpen = A->bCurrent && B->bReachable;
		const bool bDriven = A->bVisited && B->bVisited;
		TArray<FVector2D> Pts;
		Pts.Add(ToLocal(A->X, A->Y));
		Pts.Add(ToLocal(B->X, B->Y));
		FSlateDrawElement::MakeLines(Out, LayerId, Geo.ToPaintGeometry(), Pts, ESlateDrawEffect::None,
			bOpen ? FLinearColor(1.f, 0.85f, 0.5f, 0.95f) : (bDriven ? FLinearColor(0.55f, 0.7f, 1.f, 0.8f) : FLinearColor(0.4f, 0.44f, 0.5f, 0.45f)), true, bOpen ? 2.5f : 1.5f);
	}
	const FSlateFontInfo Small = Font(12);
	TArray<FBox2D> Written; // two names never on top of each other
	for (const FWRMapNode& N : Nodes)
	{
		const FVector2D P = ToLocal(N.X, N.Y);
		const float S = N.bCurrent ? 16.f : (N.bReachable ? 12.f : 9.f);
		const FLinearColor C = N.bCurrent ? ColAmber : (N.bReachable ? FLinearColor::White : (N.bVisited ? FLinearColor(0.55f, 0.7f, 1.f) : FLinearColor(0.42f, 0.46f, 0.52f)));
		FSlateDrawElement::MakeBox(Out, LayerId + 1, Geo.ToPaintGeometry(FVector2D(S, S), FSlateLayoutTransform(P - FVector2D(S * 0.5f, S * 0.5f))), White(), ESlateDrawEffect::None, C);
		const float LabelW = N.Name.Len() * 7.f;
		FVector2D At(FMath::Clamp(P.X - LabelW * 0.5f, 2.f, Size.X - LabelW - 4.f), P.Y + S * 0.5f + 2);
		const FVector2D Room(LabelW, 17);
		if (Written.ContainsByPredicate([&At, &Room](const FBox2D& B) { return B.Intersect(FBox2D(At, At + Room)); })) { At.Y = P.Y - S * 0.5f - 20; }
		Written.Add(FBox2D(At, At + Room));
		FSlateDrawElement::MakeText(Out, LayerId + 2, Geo.ToPaintGeometry(FVector2D(LabelW + 10, 19), FSlateLayoutTransform(At)),
			N.Name, Small, ESlateDrawEffect::None, N.bCurrent || N.bReachable ? ColText : ColDim);
	}
	return LayerId + 3;
}

// ================================================================== the walk

void SWRWalk::Construct(const FArguments& InArgs)
{
	Director = InArgs._Director;
	SetVisibility(EVisibility::HitTestInvisible);
}

int32 SWRWalk::OnPaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& MyCullingRect, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const
{
	const AWRDirector* Dir = Director.Get();
	if (!Dir || !Dir->IsWalking()) { return LayerId; }
	const FWRWalkHud& W = Dir->GetWalkHud();
	const FVector2D Size = Geo.GetLocalSize();
	const float Scale = FMath::Max(0.01f, Geo.Scale);
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();

	// Text centred on a point, on a dark plate so it reads against snow.
	auto Label = [&](const FVector2D& Centre, const FString& Str, const FSlateFontInfo& F, FLinearColor Color, float Alpha, bool bPlate)
	{
		if (Str.IsEmpty()) { return; }
		const FVector2D TextSize = Measure->Measure(Str, F);
		const FVector2D At(FMath::Clamp(Centre.X - TextSize.X * 0.5f, 8.f, FMath::Max(8.f, Size.X - TextSize.X - 8.f)), Centre.Y - TextSize.Y * 0.5f);
		if (bPlate)
		{
			FSlateDrawElement::MakeBox(Out, LayerId, Geo.ToPaintGeometry(TextSize + FVector2D(20, 8), FSlateLayoutTransform(At - FVector2D(10, 4))), White(), ESlateDrawEffect::None, FLinearColor(0.f, 0.005f, 0.012f, 0.72f * Alpha));
		}
		Color.A *= Alpha;
		FSlateDrawElement::MakeText(Out, LayerId + 1, Geo.ToPaintGeometry(TextSize + FVector2D(4, 2), FSlateLayoutTransform(At)), Str, F, ESlateDrawEffect::None, Color);
	};

	// labels floating over what is lying around
	for (const FWRWalkLabel& L : W.Labels) { Label(L.Screen / Scale, L.Text, Font(13, TEXT("Bold")), ColText, L.Alpha, true); }

	// a dot to aim with, and what E would do
	FSlateDrawElement::MakeBox(Out, LayerId + 1, Geo.ToPaintGeometry(FVector2D(5, 5), FSlateLayoutTransform(Size * 0.5f - FVector2D(2.5f, 2.5f))), White(), ESlateDrawEffect::None, FLinearColor(1, 1, 1, 0.8f));
	Label(Size * 0.5f + FVector2D(0, 58), W.Prompt, Font(18, TEXT("Bold")), ColAmber, 1.f, true);

	if (W.bWatch)
	{
		// how far along whatever is being done, under what it is
		if (W.Doing > 0.f)
		{
			FSlateDrawElement::MakeBox(Out, LayerId + 1, Geo.ToPaintGeometry(FVector2D(220.f * W.Doing, 5), FSlateLayoutTransform(Size * 0.5f + FVector2D(-110, 82))), White(), ESlateDrawEffect::None, ColAmber);
		}
		const auto Bar = [&](int32 Place, const FString& Name, float Much, const FLinearColor& Color)
		{
			const FVector2D At(Size.X * 0.5f + (Place - 1) * 270.f - 120.f, Size.Y - 96.f);
			const bool bLittle = Much < 0.25f;
			Label(At + FVector2D(120, -18), Name, Font(12, TEXT("Bold")), bLittle ? ColRed : ColText, 1.f, true);
			FSlateDrawElement::MakeBox(Out, LayerId, Geo.ToPaintGeometry(FVector2D(246, 16), FSlateLayoutTransform(At - FVector2D(3, 3))), White(), ESlateDrawEffect::None, FLinearColor(0.f, 0.005f, 0.012f, 0.8f));
			FSlateDrawElement::MakeBox(Out, LayerId + 1, Geo.ToPaintGeometry(FVector2D(240.f * FMath::Clamp(Much, 0.f, 1.f), 10), FSlateLayoutTransform(At)), White(), ESlateDrawEffect::None, bLittle ? ColRed : Color);
		};
		Bar(0, TEXT("YOUR WARMTH"), W.Warmth, FLinearColor(0.55f, 0.7f, 0.85f));
		if (W.Fire >= 0.f) { Bar(1, W.FireName, W.Fire, ColAmber); }
		Bar(2, TEXT("FLASHLIGHT (F)"), W.Torch, FLinearColor(0.85f, 0.85f, 0.75f));
		Label(FVector2D(Size.X * 0.5f, 172), W.Warning, Font(17, TEXT("Bold")), ColRed, 1.f, true);
		Label(FVector2D(Size.X * 0.5f, 116), W.Hour, Font(15, TEXT("Bold")), ColText, 1.f, true);
		Label(FVector2D(Size.X * 0.5f, Size.Y - 44), W.Hint, Font(12), ColDim, 1.f, true);
		Label(FVector2D(160, 116), W.SiteLabel.ToUpper(), Font(12, TEXT("Bold")), ColDim, 1.f, true);
		return LayerId + 2;
	}

	// light left
	const bool bLow = W.TimeLeft < 15.f;
	const float BarW = 460.f, BarY = 132.f;
	const float Frac = FMath::Clamp(W.TimeLeft / FMath::Max(1.f, W.TimeTotal), 0.f, 1.f);
	const int32 Secs = FMath::CeilToInt32(W.TimeLeft);
	Label(FVector2D(Size.X * 0.5f, BarY - 20), FString::Printf(TEXT("LIGHT LEFT   %d:%02d"), Secs / 60, Secs % 60), Font(13, TEXT("Bold")), bLow ? ColRed : ColText, 1.f, true);
	FSlateDrawElement::MakeBox(Out, LayerId, Geo.ToPaintGeometry(FVector2D(BarW + 6, 18), FSlateLayoutTransform(FVector2D(Size.X * 0.5f - BarW * 0.5f - 3, BarY - 3))), White(), ESlateDrawEffect::None, FLinearColor(0.f, 0.005f, 0.012f, 0.8f));
	FSlateDrawElement::MakeBox(Out, LayerId + 1, Geo.ToPaintGeometry(FVector2D(BarW * Frac, 12), FSlateLayoutTransform(FVector2D(Size.X * 0.5f - BarW * 0.5f, BarY))), White(), ESlateDrawEffect::None, bLow ? ColRed : ColAmber);
	if (bLow) { Label(FVector2D(Size.X * 0.5f, BarY + 42), TEXT("It is getting dark. Get back to the car."), Font(17, TEXT("Bold")), ColRed, 1.f, true); }

	Label(FVector2D(Size.X * 0.5f, Size.Y - 86), W.CarriedText, Font(16, TEXT("Bold")), W.Carried >= W.CarryLimit ? ColAmber : ColText, 1.f, true);
	Label(FVector2D(Size.X * 0.5f, Size.Y - 44), W.Hint, Font(12), ColDim, 1.f, true);
	Label(FVector2D(120, 116), W.SiteLabel.ToUpper(), Font(12, TEXT("Bold")), ColDim, 1.f, true);
	return LayerId + 2;
}

// ================================================================== hud

namespace
{
	TArray<FString> SplitLetters(const FString& S)
	{
		TArray<FString> Out;
		for (int32 i = 0; i < S.Len(); ++i) { Out.Add(S.Mid(i, 1)); }
		return Out;
	}

	/** The dark of the car around the rear-view mirror: black everywhere but a wide strip of glass. */
	class SWRMirror : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SWRMirror) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&) { SetVisibility(EVisibility::HitTestInvisible); }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1280, 720); }
		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle&, bool) const override
		{
			const FVector2D Size = Geo.GetLocalSize();
			const FVector2D A(Size.X * 0.25f, Size.Y * 0.2f), B(Size.X * 0.75f, Size.Y * 0.44f);
			auto Fill = [&](const FVector2D& P, const FVector2D& S, const FLinearColor& C, int32 Layer)
			{
				FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(S, FSlateLayoutTransform(P)), White(), ESlateDrawEffect::None, C);
			};
			const FLinearColor Dark(0.004f, 0.004f, 0.006f, 1.f), Rim(0.09f, 0.09f, 0.1f, 1.f);
			Fill(FVector2D(0, 0), FVector2D(Size.X, A.Y), Dark, LayerId);
			Fill(FVector2D(0, B.Y), FVector2D(Size.X, Size.Y - B.Y), Dark, LayerId);
			Fill(FVector2D(0, A.Y), FVector2D(A.X, B.Y - A.Y), Dark, LayerId);
			Fill(FVector2D(B.X, A.Y), FVector2D(Size.X - B.X, B.Y - A.Y), Dark, LayerId);
			const float R = 7.f;
			Fill(A - FVector2D(R, R), FVector2D(B.X - A.X + 2 * R, R), Rim, LayerId + 1);
			Fill(FVector2D(A.X - R, B.Y), FVector2D(B.X - A.X + 2 * R, R), Rim, LayerId + 1);
			Fill(A - FVector2D(R, 0), FVector2D(R, B.Y - A.Y), Rim, LayerId + 1);
			Fill(FVector2D(B.X, A.Y), FVector2D(R, B.Y - A.Y), Rim, LayerId + 1);
			Fill(FVector2D(Size.X * 0.5f - 14.f, 0), FVector2D(28.f, A.Y - R), Rim, LayerId + 1); // the stalk it hangs on
			return LayerId + 1;
		}
	};
}

void SWRHud::Construct(const FArguments& InArgs)
{
	Director = InArgs._Director;
	GConfig->GetInt(HudSection, TEXT("Size"), SubSize, GGameUserSettingsIni);
	GConfig->GetBool(HudSection, TEXT("On"), bSubtitles, GGameUserSettingsIni);
	SetVisibility(EVisibility::SelfHitTestInvisible);
	Rebuild();
}

void SWRHud::QueueEnding(int32 Step)
{
	EndQueue.Reset(); EndIdx = 0; EndLeft = 0.f; bEndVoiced = false;
	UWRGame* G = Game();
	AWRDirector* D = Director.Get();
	if (!G || !D) { return; }
	for (const FString& P : WRLines::EndingParas(G->GetScreen(), Step)) { EndQueue.Append(WRLines::Split(P, G->FindTemplate(P), D->GetNameMap())); }
}

FString SWRHud::Readable(const FString& Text) const
{
	const AWRDirector* Dir = Director.Get();
	return Dir ? Dir->GetReadable(Text) : Text;
}

UWRGame* SWRHud::Game() const
{
	const AWRDirector* Dir = Director.Get();
	return Dir ? Dir->GetGame() : nullptr;
}

void SWRHud::OnNewScreen()
{
	Picked.Reset();
	RationLevels.Reset();
	Revealed = 0;
	RevealClock = 0.f;
	ScrollFrames = 0;
	KeepOffset = -1.f; bToRoad = false;
	EndScroll.Reset(); RoadHeading.Reset();
	if (UWRGame* G = Game())
	{
		const FWRScreen& S = G->GetScreen();
		AWRDirector* D = Director.Get();
		Lines.Reset();
		LineIdx = 0; LineClock = 0.f; DoneClock = 0.f; bLineStarted = false; bSkipped = bAlreadySaid = false; bLogOpen = false;
		const bool bWalk = D && (D->IsWalking() || D->IsMenu());
		if (D && D->IsMenu()) { History.Reset(); } // the log is of one run
		if (D && S.Type != EWRScreenType::Ending && !bWalk)
		{
			for (const FString& P : D->GetPageParas()) { Lines.Append(WRLines::Split(P, G->FindTemplate(P), D->GetNameMap())); }
			if (!D->IsSequencePlaying() && !D->IsLeading())
			{
				History.Add(TEXT("\u2014 ") + S.Title.ToUpper() + TEXT(" \u2014"));
				if (!S.Because.IsEmpty()) { History.Add(TEXT("\u2014 ") + S.Because); } // set apart in the log, like a heading
				for (const FString& P : S.Paras) { History.Add(D->GetReadable(P)); }
				if (S.Notes.Num()) { History.Add(FString::Join(S.Notes, TEXT("   \u00B7   "))); }
				while (History.Num() > 160) { History.RemoveAt(0); }
			}
		}
		bTextDone = Lines.Num() == 0;
		EndQueue.Reset(); EndIdx = 0; EndLeft = 0.f; bEndVoiced = false;
		if (S.Type == EWRScreenType::Ending) { QueueEnding(0); }
		// a staged sequence that already spoke this screen's text: go straight to the choices
		if (D && !D->IsSequencePlaying() && D->ConsumeTextShown()) { bTextDone = true; bSkipped = D->WasTextCut(); bAlreadySaid = !bSkipped; DoneClock = bSkipped ? 0.25f : 0.f; EndQueue.Reset(); }
		bWasBusy = D && D->IsBusy();
		if (S.Type == EWRScreenType::Ration)
		{
			// Start from the most generous split the stock can pay for.
			const TArray<FString> Order = { TEXT("full"), TEXT("half"), TEXT("none") };
			for (const FWRRationPerson& P : S.People) { RationLevels.Add(P.Id, S.Levels.Num() ? S.Levels[0].Id : FString(TEXT("none"))); }
			for (int32 Pass = 1; Pass < S.Levels.Num(); ++Pass)
			{
				for (int32 i = S.People.Num() - 1; i >= 0; --i)
				{
					int32 F = 0, W = 0;
					G->RationCost(RationLevels, F, W);
					if (F <= S.StockFood && W <= S.StockWater) { break; }
					RationLevels.Add(S.People[i].Id, S.Levels[Pass].Id);
				}
			}
		}
	}
	Rebuild();
}

void SWRHud::Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime)
{
	SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
	UWRGame* G = Game();
	ViewHeight = AllottedGeometry.GetLocalSize().Y;
	AWRDirector* D = Director.Get();
	const bool bBusy = D && D->IsBusy();
	if (bBusy != bWasBusy) { bWasBusy = bBusy; Rebuild(); }
	if (D && G && !bBusy && !D->IsFrozen() && !D->IsWalking() && !D->IsMenu() && G->GetScreen().Type != EWRScreenType::Ending)
	{
		if (!bTextDone && !bLogOpen && !bSettingsOpen && Lines.IsValidIndex(LineIdx))
		{
			const bool bReminded = LineIdx > 0 || D->IsLeading() || G->GetScreen().Because.IsEmpty() || LineClock >= 0.5f; // the reminder is there a moment before the first words
			if (!bLineStarted && bReminded)
			{
				bLineStarted = true;
				LineClock = 0.f;
				const float Voice = D->StartLine(Lines[LineIdx]);
				bLineVoiced = Voice > 0.f;
				// with a voice file the line lasts as long as the voice; without one it is timed by its length
				LineLength = bLineVoiced ? Voice + D->Tune(TEXT("pace.pause"), 0.35f) : (1.6f + Lines[LineIdx].Text.Len() * 0.062f) * D->Tune(TEXT("pace.text"), 1.f);
				LineLength += D->GetLineHold();
				Rebuild();
			}
			LineClock += InDeltaTime;
			if (bLineStarted && LineClock >= LineLength)
			{
				if (LineIdx + 1 < Lines.Num()) { ++LineIdx; bLineStarted = false; }
				else { FinishText(false); }
			}
		}
		else if (bTextDone) { DoneClock += InDeltaTime; }
	}
	// choices come up a beat after the last line
	if (BodyBox.IsValid()) { BodyBox->SetRenderOpacity(FMath::Clamp((DoneClock - 0.25f) / 0.6f, 0.f, 1.f)); }
	// The list is rebuilt for each new name; nudge it to the bottom once it has been laid out.
	if (ScrollFrames > 0)
	{
		--ScrollFrames;
		if (EndScroll.IsValid())
		{
			if (KeepOffset >= 0.f) { EndScroll->SetScrollOffset(KeepOffset); }
			else if (bToRoad && RoadHeading.IsValid()) { EndScroll->ScrollDescendantIntoView(RoadHeading, false, EDescendantScrollDestination::TopOrLeft); }
			else { EndScroll->ScrollToEnd(); }
		}
	}
	if (G && G->GetScreen().Type == EWRScreenType::Ending && Revealed < RevealTotal && !(D && D->IsFrozen()))
	{
		// read aloud first: the next piece waits for the voice, and then only a breath
		if (EndLeft > 0.f) { EndLeft -= InDeltaTime; }
		else if (D && !bBusy && EndQueue.IsValidIndex(EndIdx))
		{
			const float Voice = D->StartLine(EndQueue[EndIdx++]);
			if (Voice > 0.f) { EndLeft = Voice + 0.4f; bEndVoiced = true; }
		}
		const bool bSpeaking = EndLeft > 0.f || EndQueue.IsValidIndex(EndIdx);
		if (!bSpeaking) { RevealClock += InDeltaTime; }
		// the ledger is read slowly, one name at a time; the epilogues get longer still
		const int32 LedgerEnd = G->GetScreen().Ledger.Num() + 1;
		const int32 RoadStart = LedgerEnd + (G->GetScreen().Epilogues.Num() ? 1 + G->GetScreen().Epilogues.Num() : 0) + (G->GetScreen().PlayerText.IsEmpty() ? 0 : 1);
		const TArray<FWRRoadEntry>& Road = G->GetScreen().Road;
		const int32 RoadIdx = Revealed - RoadStart - 2; // after the heading of the last page
		const TArray<FWRLedgerEntry>& Gone = G->GetScreen().Ledger;
		float Silent = Revealed <= LedgerEnd ? 2.6f : 5.f;
		if (Gone.IsValidIndex(Revealed - 2)) { Silent = FMath::Clamp(1.6f + 0.055f * (Gone[Revealed - 2].Name.Len() + Gone[Revealed - 2].Line.Len()), 2.6f, 8.f); }
		if (Road.IsValidIndex(RoadIdx)) { Silent = FMath::Clamp(1.5f + 0.055f * (Road[RoadIdx].Text.Len() + Road[RoadIdx].Came.Len()), 4.f, 10.f); }
		else if (Road.Num() && RoadIdx == -1) { Silent = 1.5f; }
		const float Wait = bEndVoiced ? 0.9f : ((bBusy || Revealed == 0) ? 4.5f : Silent);
		if (bBusy) { RevealClock = 0.f; }
		if (RevealClock >= Wait)
		{
			RevealClock = 0.f;
			++Revealed;
			if (D) { D->OnEndingReveal(Revealed); }
			QueueEnding(Revealed);
			// follow the text down, unless the player has scrolled back up to read something again
			KeepOffset = -1.f;
			if (EndScroll.IsValid() && EndScroll->GetScrollOffset() < EndScroll->GetScrollOffsetOfEnd() - 40.f) { KeepOffset = EndScroll->GetScrollOffset(); }
			Rebuild();
			ScrollFrames = 4;
		}
	}
}

/** This is rebuilt while it is being drawn, too late for this frame's layout: without this the new widgets have no size yet, and
    whatever takes its colour from a function is bright pink for one frame. */
void SWRHud::SettleNew()
{
	SlatePrepass(GetPrepassLayoutScaleMultiplier());
}

void SWRHud::Rebuild()
{
	UWRGame* G = Game();
	if (!G || !G->GetData())
	{
		ChildSlot[SNullWidget::NullWidget];
		return;
	}
	const FWRScreen& S = G->GetScreen();
	const bool bEnding = S.Type == EWRScreenType::Ending;
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const bool bBusy = Dir.IsValid() && Dir->IsBusy();
	BodyBox.Reset();

	TSharedRef<SOverlay> Root = SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible);

	// letterbox bars for the scenes that are staged as cinematics
	{
		// 2.39:1 bars that slide in for the staged moments (on a 16:9 screen each bar is about an eighth of the height)
		auto Bar = [this, Dir]() { const AWRDirector* D = Dir.Get(); return FOptionalSize((D ? D->GetLetterbox() : 0.f) * 0.128f * ViewHeight); };
		Root->AddSlot().VAlign(VAlign_Top)[SNew(SBox).HeightOverride_Lambda(Bar).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(White()).ColorAndOpacity(FLinearColor::Black)]];
		Root->AddSlot().VAlign(VAlign_Bottom)[SNew(SBox).HeightOverride_Lambda(Bar).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(White()).ColorAndOpacity(FLinearColor::Black)]];
	}
	// the last look is seen in the rear-view mirror: everything but the glass is the dark of the car
	if (Dir.IsValid() && Dir->IsMirrorShot() && !bBusy) { Root->AddSlot()[SNew(SWRMirror)]; }
	// fade used for cuts between stages and for deaths
	Root->AddSlot()
	[
		SNew(SImage).Image(White()).Visibility(EVisibility::HitTestInvisible)
		.ColorAndOpacity_Lambda([Dir]() { const AWRDirector* D = Dir.Get(); return FSlateColor(FLinearColor(0, 0, 0, D ? D->GetFadeAlpha() : 0.f)); })
	];

	if (bBusy)
	{
		// a title card or a staged sequence: nothing on screen but the picture and its words
		Root->AddSlot().VAlign(VAlign_Center).HAlign(HAlign_Center)
		[
			SNew(STextBlock).Font(Font(44, TEXT("Light"))).Visibility(EVisibility::HitTestInvisible)
			.Text_Lambda([Dir]() { const AWRDirector* D = Dir.Get(); return FText::FromString(D ? FString::Join(SplitLetters(D->GetCardText()), TEXT(" ")) : FString()); })
			.ColorAndOpacity_Lambda([Dir]() { const AWRDirector* D = Dir.Get(); return FSlateColor(FLinearColor(0.9f, 0.92f, 0.96f, D ? D->GetCardAlpha() : 0.f)); })
		];
		const int32 SeqSize = 20 + SubSize * 4;
		// on the black bar under the picture, never over a face
		Root->AddSlot().VAlign(VAlign_Bottom).HAlign(HAlign_Center)
		[
			SNew(SBox).WidthOverride(1150).VAlign(VAlign_Center).MinDesiredHeight_Lambda([this]() { return FOptionalSize(0.128f * ViewHeight); }).Visibility(EVisibility::HitTestInvisible)
			[
				SNew(STextBlock).Font(Outlined(SeqSize)).AutoWrapText(true).Justification(ETextJustify::Center)
				.ShadowOffset(FVector2D(1.5f, 2.f)).ShadowColorAndOpacity(FLinearColor(0, 0, 0, 0.9f)).ColorAndOpacity(ColText)
				.Text_Lambda([this, Dir]() { const AWRDirector* D = Dir.Get(); return FText::FromString(D ? D->GetSeqSubtitle(bSubtitles) : FString()); })
			]
		];
		if (Dir->IsSequencePlaying())
		{
			Root->AddSlot().VAlign(VAlign_Bottom).HAlign(HAlign_Right).Padding(0, 0, 34, 26)
			[
				// fades out gently after the opening seconds
				SNew(STextBlock).Font(Font(17, TEXT("Regular"))).Visibility(EVisibility::HitTestInvisible)
				.Text(FText::FromString(TEXT("right-click to skip")))
				.ColorAndOpacity_Lambda([Dir]()
				{
					const float T = Dir.IsValid() ? Dir->GetSequenceTime() : 99.f;
					const float A = 1.f - FMath::SmoothStep(3.5f, 5.5f, T);
					return FSlateColor(FLinearColor(ColDim.R, ColDim.G, ColDim.B, ColDim.A * A));
				})
			];
		}
		ChildSlot[Root];
		SettleNew();
		return;
	}
	if (Dir.IsValid() && Dir->IsMenu())
	{
		Root->AddSlot().VAlign(VAlign_Center).HAlign(HAlign_Center)[BuildMenu()];
		if (bSettingsOpen) { Root->AddSlot().VAlign(VAlign_Center).HAlign(HAlign_Center)[BuildSettings()]; }
		ChildSlot[Root];
		return;
	}
	Root->AddSlot().VAlign(VAlign_Top).HAlign(HAlign_Fill)[BuildStatus()];
	if (Dir.IsValid() && Dir->IsWalking())
	{
		// on foot: nothing to click, everything is drawn by the walk overlay
		Root->AddSlot()[SNew(SWRWalk).Director(Director)];
	}
	else if (!bEnding)
	{
		// only when the way is chosen: on every other screen it would lie over somebody's face
		if (G->GetDay() > 0 && G->GetScreen().bMap) { Root->AddSlot().VAlign(VAlign_Top).HAlign(HAlign_Right).Padding(0, 86, 24, 0)[BuildMap()]; }
		Root->AddSlot().VAlign(VAlign_Bottom).HAlign(HAlign_Center).Padding(0, 0, 0, 30)[bTextDone ? BuildPanel() : BuildLinePanel()];
		if (bLogOpen) { Root->AddSlot().VAlign(VAlign_Center).HAlign(HAlign_Center)[BuildLog()]; }
		if (bSettingsOpen) { Root->AddSlot().VAlign(VAlign_Center).HAlign(HAlign_Center)[BuildSettings()]; }
	}
	else
	{
		Root->AddSlot().VAlign(VAlign_Fill).HAlign(HAlign_Right).Padding(0, 86, 28, 28)[BuildEnding()];
	}
	ChildSlot[Root];
	SettleNew();
}

// ------------------------------------------------------------------ status strip

TSharedRef<SWidget> SWRHud::BuildStatus()
{
	UWRGame* G = Game();
	TSharedRef<SHorizontalBox> Row1 = SNew(SHorizontalBox);
	auto Stat = [&](const FString& Label, const FString& Value, const FLinearColor& Color = ColText)
	{
		Row1->AddSlot().AutoWidth().Padding(0, 0, 26, 0)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 6, 0)[Text(Label.ToUpper(), 12, ColDim, TEXT("Bold"), false)]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Text(Value, 17, Color, TEXT("Bold"), false)]
		];
	};
	auto Low = [](int32 V, int32 Warn) { return V <= 0 ? ColRed : (V <= Warn ? ColAmber : ColText); };

	Stat(TEXT("Day"), G->GetDay() > 0 ? FString::FromInt(G->GetDay()) : FString(TEXT("0")));
	if (G->GetHoursLeft() >= 0)
	{
		const int32 Spare = G->GetHoursSpare();
		Stat(G->IsInland() ? TEXT("Road closes in") : TEXT("Harbor freezes in"), FString::Printf(TEXT("%d h"), G->GetHoursLeft()), Spare < 0 ? ColRed : (Spare < 4 ? ColAmber : ColText));
	}
	Stat(TEXT("Weather"), G->GetWeatherLabel());
	const FWRJ& ResList = G->GetData()->Config[TEXT("resources")];
	for (const FWRJ& R : ResList.Arr)
	{
		const int32 V = G->GetRes(R[TEXT("id")].S());
		Stat(R[TEXT("label")].S(), FString::FromInt(V), Low(V, 2));
	}
	Stat(TEXT("Morale"), FString::Printf(TEXT("%d/%d"), G->GetMorale(), G->GetMoraleMax()), Low(G->GetMorale(), 2));
	if (G->HasCar())
	{
		Stat(G->GetCarLabel(), FString::Printf(TEXT("condition %d/%d"), G->GetCarCondition(), G->GetCarConditionMax()), Low(G->GetCarCondition(), 1));
		Stat(TEXT("Trunk"), FString::Printf(TEXT("%d/%d"), G->GetCargoUsed(), G->GetCargoCap()));
	}
	const TArray<FString> Items = G->GetItemLabels();
	Stat(TEXT("Items"), Items.Num() ? FString::Join(Items, TEXT(", ")) : FString(TEXT("none")));

	TSharedRef<SHorizontalBox> Row2 = SNew(SHorizontalBox);
	for (const FWRPersonStatus& P : G->GetPeopleStatus())
	{
		const bool bFine = P.Condition == TEXT("fine");
		const bool bBad = P.Condition.Contains(TEXT("critical")) || P.Condition.Contains(TEXT("weak"));
		TSharedRef<SHorizontalBox> Chip = SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Text(P.Name, 15, FLinearColor::White, TEXT("Bold"), false)];
		if (!P.Skill.IsEmpty())
		{
			Chip->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(7, 0, 0, 0)[Text(P.Skill + TEXT(" / ") + P.Flaw, 13, ColDim, TEXT("Regular"), false)];
		}
		Chip->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(7, 0, 0, 0)[Text(P.Condition, 14, bFine ? ColGood : (bBad ? ColRed : ColAmber), TEXT("Regular"), false)];
		Row2->AddSlot().AutoWidth().Padding(0, 0, 12, 0)
		[
			SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.08f, 0.10f, 0.14f, 0.9f)).Padding(FMargin(10, 4))[Chip]
		];
	}

	return Panel(
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Row1]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 7, 0, 0)[Row2],
		FMargin(24, 9), FLinearColor(0.f, 0.004f, 0.01f, 0.84f));
}

TSharedRef<SWidget> SWRHud::BuildMap()
{
	return SNew(SBox).WidthOverride(580).HeightOverride(340)
	[
		Panel(
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()[Text(TEXT("THE ROAD TO PORT ANSEL"), 12, ColDim, TEXT("Bold"))]
			+ SVerticalBox::Slot().FillHeight(1.f)[SNew(SWRMap).Director(Director)],
			FMargin(10, 8), FLinearColor(0.f, 0.004f, 0.01f, 0.72f))
	];
}

// ------------------------------------------------------------------ lower third

TSharedRef<SWidget> SWRHud::BuildPanel()
{
	UWRGame* G = Game();
	const FWRScreen& S = G->GetScreen();

	if (bAlreadySaid && S.Type == EWRScreenType::Scene && S.Choices.Num() == 1 && !S.Notes.Num() && S.Because.IsEmpty() && S.Choices[0].Hint.IsEmpty())
	{
		// nothing left to read and one way on: a low strip, so the people of the acted scene stay in sight
		TWeakObjectPtr<AWRDirector> Dir = Director;
		const FString Id = S.Choices[0].Id;
		TSharedRef<SBox> Go = SNew(SBox).Visibility(this, &SWRHud::BodyShown)
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&GoStyle()).IsEnabled(!S.Choices[0].bLocked)
			.OnClicked_Lambda([Dir, Id]() { if (AWRDirector* D = Dir.Get()) { D->Choose(Id); } return FReply::Handled(); })
			[Text(S.Choices[0].Label, 17, FLinearColor::White, TEXT("Bold"), false)]
		];
		Go->SetRenderOpacity(FMath::Clamp((DoneClock - 0.25f) / 0.6f, 0.f, 1.f));
		BodyBox = Go;
		return Panel(
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 28, 0)[Text(S.Title.ToUpper(), 14, ColDim, TEXT("Bold"), false)]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 28, 0)[Go]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[BuildCorner()],
			FMargin(18, 8), FLinearColor(0.f, 0.004f, 0.01f, 0.66f));
	}

	TSharedRef<SScrollBox> Paras = SNew(SScrollBox);
	if (bAlreadySaid) {} // the acted scene said it: only what to do next
	else if (bSkipped || !Lines.Num())
	{
		for (const FString& P : Director.IsValid() ? Director->GetPageParas() : S.Paras) { Paras->AddSlot().Padding(0, 0, 14, 9)[Text(Readable(P), 17)]; }
	}
	else
	{
		// read through line by line: keep only the last thing said on screen; the Log has the rest
		const FWRLine& Last = Lines.Last();
		const FString Who = Last.bDialogue && !Last.Text.StartsWith(TEXT("\"")) && Director.IsValid() ? Director->GetSpeakerLabel(Last.Speaker) : FString();
		Paras->AddSlot().Padding(0, 0, 14, 9)[Text(Who.IsEmpty() ? Last.Text : Who + TEXT(": ") + Last.Text, 15 + SubSize * 2, Last.bDialogue ? FLinearColor::White : ColText, Last.bDialogue ? TEXT("Regular") : TEXT("Italic"))];
	}
	if (S.Notes.Num())
	{
		Paras->AddSlot().Padding(0, 2, 14, 6)[Text(FString::Join(S.Notes, TEXT("   \u00B7   ")), 15, ColAmber, TEXT("Bold"))];
	}

	TSharedRef<SWidget> Why = SNullWidget::NullWidget;
	if (!S.Because.IsEmpty()) { Why = Reminder(S.Because, 16 + SubSize * 2); }

	TSharedRef<SWidget> Body = S.Type == EWRScreenType::Pick ? BuildPickBody() : (S.Type == EWRScreenType::Ration ? BuildRationBody() : (S.Type == EWRScreenType::Scavenge ? BuildScavengeBody() : BuildSceneBody()));

	TSharedRef<SBox> Fading = SNew(SBox).Visibility(this, &SWRHud::BodyShown)[Body];
	Fading->SetRenderOpacity(FMath::Clamp((DoneClock - 0.25f) / 0.6f, 0.f, 1.f));
	BodyBox = Fading;
	return SNew(SBox).WidthOverride(1360)
	[
		Panel(
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 10)
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)[Text(S.Title, 26, FLinearColor::White, TEXT("Bold"))]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[BuildCorner()]
			]
			+ SVerticalBox::Slot().AutoHeight()[Why]
			+ SVerticalBox::Slot().AutoHeight().MaxHeight(300)[Paras]
			+ SVerticalBox::Slot().AutoHeight().MaxHeight(330).Padding(0, 10, 0, 0)[Fading])
	];
}

// ------------------------------------------------------------------ subtitles, log, settings

void SWRHud::Advance()
{
	if (bTextDone || bLogOpen || bSettingsOpen || !bLineStarted || !Lines.IsValidIndex(LineIdx)) { return; }
	const float Typed = Lines[LineIdx].Text.Len() / 55.f;
	if (LineClock < Typed) { LineClock = Typed; return; } // first click finishes the typing
	if (LineIdx + 1 < Lines.Num()) { ++LineIdx; bLineStarted = false; }
	else { FinishText(false); }
}

void SWRHud::SkipText()
{
	if (bLogOpen || bSettingsOpen) { bLogOpen = bSettingsOpen = false; Rebuild(); return; }
	if (!bTextDone) { FinishText(true); }
}

EVisibility SWRHud::BodyShown() const
{
	// what can hardly be seen yet takes no clicks: whoever clicks through the lines quickly must not pick a choice with the last click
	const AWRDirector* D = Director.Get();
	return DoneClock < 0.7f && !(D && D->IsFrozen()) ? EVisibility::HitTestInvisible : EVisibility::SelfHitTestInvisible;
}

void SWRHud::FinishText(bool bBySkip)
{
	bTextDone = true;
	bSkipped = bBySkip;
	DoneClock = bBySkip ? 0.25f : 0.f; // after a skip they fade in at once, but nobody clicks what they have not seen
	if (AWRDirector* D = Director.Get())
	{
		if (bBySkip)
		{
			if (D->GetAudio()) { D->GetAudio()->StopVoice(); }
			TArray<FString> Rest;
			for (int32 i = FMath::Max(LineIdx, 0); i < Lines.Num(); ++i) { Rest.Add(Lines[i].Text); }
			D->SoundSkipLines(Rest);
		}
		D->EndLines(bBySkip);
		if (D->IsLeading()) { D->OnLeadSaid(); return; } // on to what happens there
	}
	Rebuild();
}

TSharedRef<SWidget> SWRHud::BuildCorner()
{
	return SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().Padding(0, 0, 6, 0)
		[
			SNew(SButton).ButtonStyle(&ChoiceStyle())
			.OnClicked_Lambda([this]() { bLogOpen = !bLogOpen; bSettingsOpen = false; Rebuild(); return FReply::Handled(); })
			[Text(TEXT("Log"), 12, ColDim, TEXT("Bold"), false)]
		]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SButton).ButtonStyle(&ChoiceStyle())
			.OnClicked_Lambda([this]() { bSettingsOpen = !bSettingsOpen; bLogOpen = false; Rebuild(); return FReply::Handled(); })
			[Text(TEXT("Settings"), 12, ColDim, TEXT("Bold"), false)]
		]
		+ SHorizontalBox::Slot().AutoWidth().Padding(6, 0, 0, 0)[DebugButton(Director, 12, ColDim)];
}

TSharedRef<SWidget> SWRHud::BuildLinePanel()
{
	const FWRScreen& S = Game()->GetScreen();
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const FWRLine Line = Lines.IsValidIndex(LineIdx) ? Lines[LineIdx] : FWRLine();
	const FString Who = Dir.IsValid() ? Dir->GetSpeakerLabel(Line.Speaker) : FString();
	const FLinearColor WhoColor = Dir.IsValid() ? Dir->GetSpeakerColor(Line.Speaker) : ColText;
	const bool bHide = !bSubtitles && bLineVoiced;
	const int32 Size = 18 + SubSize * 3;
	const bool bOnTheWay = Dir.IsValid() && Dir->IsLeading(); // still driving: neither the name of what is ahead nor why it happens is shown yet
	const bool bBecause = !bOnTheWay && !S.Because.IsEmpty();

	TSharedRef<SVerticalBox> Col = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 8)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)[Text(bOnTheWay ? FString() : S.Title.ToUpper(), 14, ColDim, TEXT("Bold"), false)]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[BuildCorner()]
		];
	if (bBecause) { Col->AddSlot().AutoHeight()[Reminder(S.Because, 16 + SubSize * 2)]; }
	if (!Who.IsEmpty()) { Col->AddSlot().AutoHeight().Padding(0, 0, 0, 3)[Text(Who.ToUpper(), 13, WhoColor, TEXT("Bold"), false)]; }
	Col->AddSlot().AutoHeight()
	[
		SNew(SBox).MinDesiredHeight(Size * 3.2f)
		[
			SNew(STextBlock).Font(Font(Size, Line.bDialogue ? TEXT("Regular") : TEXT("Italic"))).AutoWrapText(true)
			.ColorAndOpacity(Line.bDialogue ? FLinearColor::White : ColText)
			.Text_Lambda([this, Line, bHide]()
			{
				// typed out at about 55 letters a second
				return FText::FromString(bHide || !bLineStarted ? FString() : Line.Text.Left(FMath::Max(1, (int32)(LineClock * 55.f))));
			})
		]
	];
	Col->AddSlot().AutoHeight().Padding(0, 6, 0, 0).HAlign(HAlign_Right)
		[Text(FString::Printf(TEXT("%d / %d      click or Space: next      right-click: skip"), LineIdx + 1, Lines.Num()), 13, ColDim, TEXT("Regular"), false)];
	return SNew(SBox).WidthOverride(1100)[Panel(Col, FMargin(26, 16), FLinearColor(0.f, 0.004f, 0.01f, bBecause ? 0.80f : 0.66f))];
}

TSharedRef<SWidget> SWRHud::BuildLog()
{
	TSharedRef<SScrollBox> Box = SNew(SScrollBox);
	for (const FString& Entry : History)
	{
		const bool bHead = Entry.StartsWith(TEXT("\u2014"));
		Box->AddSlot().Padding(0, bHead ? 12 : 0, 16, 7)[Text(Entry, bHead ? 13 : 16, bHead ? ColAmber : ColText, bHead ? TEXT("Bold") : TEXT("Regular"))];
	}
	EndScroll = Box;
	ScrollFrames = 4;
	return SNew(SBox).WidthOverride(1000).HeightOverride(620)
	[
		Panel(
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 8)[Text(TEXT("WHAT HAS BEEN SAID"), 14, ColDim, TEXT("Bold"), false)]
			+ SVerticalBox::Slot().FillHeight(1.f)[Box]
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right).Padding(0, 10, 0, 0)
			[
				SNew(SButton).ButtonStyle(&GoStyle())
				.OnClicked_Lambda([this]() { bLogOpen = false; Rebuild(); return FReply::Handled(); })
				[Text(TEXT("Close"), 15, FLinearColor::White, TEXT("Bold"), false)]
			],
			FMargin(28, 22), FLinearColor(0.f, 0.004f, 0.01f, 0.95f))
	];
}

TSharedRef<SWidget> SWRHud::BuildSettings()
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	UWRAudio* Audio = Dir.IsValid() ? Dir->GetAudio() : nullptr;
	TSharedRef<SVerticalBox> Col = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 12)[Text(TEXT("SETTINGS"), 14, ColDim, TEXT("Bold"), false)];
	auto Row = [&](const FString& Label, const FString& Value, TFunction<void(int32)> Change)
	{
		Col->AddSlot().AutoHeight().Padding(0, 0, 0, 7)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(210)[Text(Label, 16, FLinearColor::White, TEXT("Bold"), false)]]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
			[
				SNew(SButton).ButtonStyle(&ChoiceStyle())
				.OnClicked_Lambda([this, Change]() { Change(-1); Rebuild(); return FReply::Handled(); })
				[Text(TEXT("  \u2212  "), 16, FLinearColor::White, TEXT("Bold"), false)]
			]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(120).HAlign(HAlign_Center)[Text(Value, 16, ColAmber, TEXT("Bold"), false)]]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
			[
				SNew(SButton).ButtonStyle(&ChoiceStyle())
				.OnClicked_Lambda([this, Change]() { Change(1); Rebuild(); return FReply::Handled(); })
				[Text(TEXT("  +  "), 16, FLinearColor::White, TEXT("Bold"), false)]
			]
		];
	};
	static const TCHAR* BusNames[] = { TEXT("Overall volume"), TEXT("Music"), TEXT("Sound effects"), TEXT("Voices") };
	for (int32 Bus = 0; Bus < 4 && Audio; ++Bus)
	{
		Row(BusNames[Bus], FString::Printf(TEXT("%d%%"), FMath::RoundToInt32(Audio->GetBus(Bus) * 100.f)), [Dir, Bus](int32 Step)
		{
			if (AWRDirector* D = Dir.Get()) { D->GetAudio()->SetBus(Bus, FMath::Clamp(FMath::RoundToFloat(D->GetAudio()->GetBus(Bus) * 10.f + Step) / 10.f, 0.f, 1.f)); }
		});
	}
	static const TCHAR* Sizes[] = { TEXT("Small"), TEXT("Medium"), TEXT("Large") };
	Row(TEXT("Subtitle size"), Sizes[FMath::Clamp(SubSize, 0, 2)], [this](int32 Step)
	{
		SubSize = FMath::Clamp(SubSize + Step, 0, 2);
		GConfig->SetInt(HudSection, TEXT("Size"), SubSize, GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni);
	});
	Row(TEXT("Subtitles"), bSubtitles ? TEXT("On") : TEXT("Off"), [this](int32)
	{
		bSubtitles = !bSubtitles;
		GConfig->SetBool(HudSection, TEXT("On"), bSubtitles, GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni);
	});
	Col->AddSlot().AutoHeight().Padding(0, 2, 0, 0)[Text(TEXT("Subtitles off only hides lines that have a recorded voice."), 12, ColDim, TEXT("Italic"), false)];
	if (Dir.IsValid())
	{
		Col->AddSlot().AutoHeight().Padding(0, 14, 0, 8)[Text(TEXT("GRAPHICS"), 13, ColDim, TEXT("Bold"), false)];
		static const int32 FpsOptions[] = { 30, 60, 120, 0 };
		const int32 CurFps = Dir->GetFrameRateLimit();
		int32 FpsIdx = 1;
		for (int32 i = 0; i < UE_ARRAY_COUNT(FpsOptions); ++i)
		{
			if (FpsOptions[i] == CurFps) { FpsIdx = i; break; }
		}
		const FString FpsLabel = CurFps > 0 ? FString::Printf(TEXT("%d FPS"), CurFps) : FString(TEXT("Uncapped"));
		Row(TEXT("Frame rate limit"), FpsLabel, [Dir, FpsIdx](int32 Step)
		{
			if (AWRDirector* D = Dir.Get())
			{
				const int32 NextIdx = FMath::Clamp(FpsIdx + Step, 0, (int32)UE_ARRAY_COUNT(FpsOptions) - 1);
				D->SetFrameRateLimit(FpsOptions[NextIdx]);
			}
		});
		const bool bVSyncOn = Dir->GetVSync();
		Row(TEXT("VSync"), bVSyncOn ? TEXT("On") : TEXT("Off"), [Dir, bVSyncOn](int32)
		{
			if (AWRDirector* D = Dir.Get()) { D->SetVSync(!bVSyncOn); }
		});
		Col->AddSlot().AutoHeight().Padding(0, 2, 0, 0)[Text(TEXT("Default is 60 FPS to keep graphics card power and heat down."), 12, ColDim, TEXT("Italic"), false)];
	}
	if (Dir.IsValid() && !Dir->IsMenu())
	{
		Col->AddSlot().AutoHeight().HAlign(HAlign_Left).Padding(0, 14, 0, 0)
		[
			SNew(SButton).IsFocusable(false).ButtonStyle(&ChoiceStyle())
			.OnClicked_Lambda([this, Dir]() { bSettingsOpen = false; if (AWRDirector* D = Dir.Get()) { D->OpenMenu(); } return FReply::Handled(); })
			[Text(TEXT("Leave this run (it will not be saved)"), 14, ColText, TEXT("Bold"), false)]
		];
	}
	Col->AddSlot().AutoHeight().HAlign(HAlign_Right).Padding(0, 12, 0, 0)
	[
		SNew(SButton).ButtonStyle(&GoStyle())
		.OnClicked_Lambda([this]() { bSettingsOpen = false; Rebuild(); return FReply::Handled(); })
		[Text(TEXT("Close"), 15, FLinearColor::White, TEXT("Bold"), false)]
	];
	return SNew(SBox).WidthOverride(560)[Panel(Col, FMargin(28, 22), FLinearColor(0.f, 0.004f, 0.01f, 0.95f))];
}

TSharedRef<SWidget> SWRHud::BuildScavengeBody()
{
	const FWRScreen& S = Game()->GetScreen();
	TWeakObjectPtr<AWRDirector> Dir = Director;
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 10)
		[
			Text(FString::Printf(TEXT("%d seconds of light.   You can carry %d things between you."), S.TimeLimit, S.CarryLimit) + (S.bGlow ? TEXT("   Your scout has a good eye: what is worth taking stands out.") : TEXT("")), 15, ColAmber, TEXT("Bold"))
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left)
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&GoStyle())
			.OnClicked_Lambda([Dir]() { if (AWRDirector* D = Dir.Get()) { D->BeginWalk(); } return FReply::Handled(); })
			[Text(TEXT("Get out of the car"), 17, FLinearColor::White, TEXT("Bold"), false)]
		];
}

TSharedRef<SWidget> SWRHud::BuildSceneBody()
{
	const FWRScreen& S = Game()->GetScreen();
	TWeakObjectPtr<AWRDirector> Dir = Director;
	TSharedRef<SScrollBox> List = SNew(SScrollBox);
	const bool bSingle = S.Choices.Num() == 1;
	for (const FWRChoice& C : S.Choices)
	{
		const FString Id = C.Id;
		TSharedRef<SVerticalBox> Content = SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()[Text(C.Label, 17, C.bLocked ? ColDim : FLinearColor::White, TEXT("Bold"))];
		if (!C.Hint.IsEmpty())
		{
			Content->AddSlot().AutoHeight().Padding(0, 2, 0, 0)[Text(C.Hint.TrimStartAndEnd(), 13, C.bLocked ? ColAmber * 0.8f : ColDim, TEXT("Italic"))];
		}
		List->AddSlot().Padding(0, 0, 14, 6).HAlign(bSingle ? HAlign_Right : HAlign_Fill)
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(bSingle ? &GoStyle() : &ChoiceStyle()).IsEnabled(!C.bLocked)
			.OnClicked_Lambda([Dir, Id]() { if (AWRDirector* D = Dir.Get()) { D->Choose(Id); } return FReply::Handled(); })
			[Content]
		];
	}
	return List;
}

TSharedRef<SWidget> SWRHud::BuildPickBody()
{
	const FWRScreen& S = Game()->GetScreen();
	TWeakObjectPtr<AWRDirector> Dir = Director;
	TSharedRef<SScrollBox> List = SNew(SScrollBox);
	for (const FWRPickOption& O : S.Options)
	{
		const FString Id = O.Id;
		const bool bOn = Picked.Contains(Id);
		const bool bFull = !bOn && Picked.Num() >= S.Max;
		List->AddSlot().Padding(0, 0, 14, 6)
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(bOn ? &OnStyle() : &ChoiceStyle()).IsEnabled(!bFull)
			.OnClicked_Lambda([this, Id]()
			{
				if (Picked.Contains(Id)) { Picked.Remove(Id); } else { Picked.Add(Id); }
				Rebuild();
				return FReply::Handled();
			})
			[Text((bOn ? TEXT("\u25A0  ") : TEXT("\u25A1  ")) + O.Label, 17, bFull ? ColDim : FLinearColor::White, TEXT("Bold"))]
		];
	}
	const TArray<FString> Chosen = Picked;
	const bool bEnough = Chosen.Num() >= S.Min;
	List->AddSlot().Padding(0, 6, 14, 0).HAlign(HAlign_Right)
	[
		SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&GoStyle()).IsEnabled(bEnough)
		.OnClicked_Lambda([Dir, Chosen]() { if (AWRDirector* D = Dir.Get()) { D->PickPeople(Chosen); } return FReply::Handled(); })
		[Text(Chosen.Num() ? FString::Printf(TEXT("%s (%d of %d)"), *S.Confirm, Chosen.Num(), S.Max) : S.None, 17, FLinearColor::White, TEXT("Bold"))]
	];
	return List;
}

TSharedRef<SWidget> SWRHud::BuildRationBody()
{
	UWRGame* G = Game();
	const FWRScreen& S = G->GetScreen();
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const FWRJ& Rc = G->GetData()->Config[TEXT("rations")];
	const int32 WeakAt = Rc[TEXT("weakAt")].I(), DeathAt = Rc[TEXT("deathAt")].I();

	TSharedRef<SScrollBox> List = SNew(SScrollBox);
	for (const FWRRationPerson& P : S.People)
	{
		const FString Pid = P.Id;
		const FString Cur = RationLevels.FindRef(Pid);
		int32 After = P.Hunger;
		TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(150)[Text(P.Name, 17, FLinearColor::White, TEXT("Bold"))]];
		TSharedRef<SHorizontalBox> Buttons = SNew(SHorizontalBox);
		for (const FWRRationLevel& L : S.Levels)
		{
			const FString Lid = L.Id;
			const bool bOn = Cur == Lid;
			if (bOn) { After = FMath::Max(0, P.Hunger + L.Hunger); }
			Buttons->AddSlot().AutoWidth().Padding(0, 0, 6, 0)
			[
				SNew(SBox).WidthOverride(170)
				[
					SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(bOn ? &OnStyle() : &ChoiceStyle()).HAlign(HAlign_Center)
					.OnClicked_Lambda([this, Pid, Lid]() { RationLevels.Add(Pid, Lid); Rebuild(); return FReply::Handled(); })
					[Text(FString::Printf(TEXT("%s  (%d food, %d water)"), *L.Label, L.Food, L.Water), 13, FLinearColor::White, TEXT("Bold"))]
				]
			];
		}
		const FString Now = HungerWord(P.Hunger, WeakAt, DeathAt), Then = HungerWord(After, WeakAt, DeathAt);
		Row->AddSlot().AutoWidth().VAlign(VAlign_Center)[Buttons];
		Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(12, 0, 0, 0)
			[Text(FString::Printf(TEXT("now %s  \u2192  %s"), *Now, *Then), 14, After >= DeathAt ? ColRed : (After >= WeakAt ? ColAmber : (After >= 2 ? ColText : ColGood)))];
		List->AddSlot().Padding(0, 0, 14, 6)[Row];
	}

	int32 Food = 0, Water = 0;
	G->RationCost(RationLevels, Food, Water);
	const bool bCan = Food <= S.StockFood && Water <= S.StockWater;
	const TMap<FString, FString> Levels = RationLevels;
	List->AddSlot().Padding(0, 8, 14, 0)
	[
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
		[
			Text(FString::Printf(TEXT("This takes %d food and %d water. You have %d food and %d water.%s"), Food, Water, S.StockFood, S.StockWater, bCan ? TEXT("") : TEXT("  Not enough.")),
				16, bCan ? ColAmber : ColRed, TEXT("Bold"))
		]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&GoStyle()).IsEnabled(bCan)
			.OnClicked_Lambda([Dir, Levels]() { if (AWRDirector* D = Dir.Get()) { D->GiveRations(Levels); } return FReply::Handled(); })
			[Text(TEXT("Hand them out"), 17, FLinearColor::White, TEXT("Bold"))]
		]
	];
	return List;
}

// ------------------------------------------------------------------ the start screen

TSharedRef<SWidget> SWRHud::BuildMenu()
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const FWRProfile& Pr = Dir->GetProfile();
	const FWRJ& Random = Pr.GetRules()[TEXT("random")];

	TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
	int32 Open = 0;
	for (const FString& Id : Pr.Ids())
	{
		const bool bOpen = Pr.IsUnlocked(Id);
		const FWROpeningStats St = Pr.Stats(Id);
		if (bOpen) { ++Open; }
		FString Side = TEXT("LOCKED");
		if (bOpen && !St.Plays) { Side = TEXT("NEW"); }
		else if (bOpen) { Side = FString::Printf(TEXT("%d of %d reached the coast"), St.Arrived, St.Plays); }
		List->AddSlot().AutoHeight().Padding(0, 0, 0, 7)
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&ChoiceStyle()).IsEnabled(bOpen)
			.OnClicked_Lambda([this, Dir, Id]() { bSettingsOpen = false; if (AWRDirector* D = Dir.Get()) { D->StartRun(Id); } return FReply::Handled(); })
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)[Text(Pr.Title(Id), 18, bOpen ? FLinearColor::White : ColDim, TEXT("Bold"), false)]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Text(Side, 12, bOpen && !St.Plays ? ColAmber : ColDim, TEXT("Bold"), false)]
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 0)[Text(bOpen ? Pr.Card(Id) : Pr.Hint(Id) + TEXT("."), 14, bOpen ? ColText : ColDim, bOpen ? TEXT("Regular") : TEXT("Italic"))]
			]
		];
	}
	if (Open > 1)
	{
		List->AddSlot().AutoHeight().Padding(0, 5, 0, 0)
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&GoStyle())
			.OnClicked_Lambda([this, Dir]() { bSettingsOpen = false; if (AWRDirector* D = Dir.Get()) { D->StartRandomRun(); } return FReply::Handled(); })
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()[Text(Random[TEXT("label")].S(), 18, FLinearColor::White, TEXT("Bold"), false)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 0)[Text(Random[TEXT("hint")].S(), 13, ColText)]
			]
		];
	}

	TSharedRef<SHorizontalBox> Foot = SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().Padding(0, 0, 8, 0)
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&ChoiceStyle())
			.OnClicked_Lambda([this]() { bSettingsOpen = !bSettingsOpen; Rebuild(); return FReply::Handled(); })
			[Text(TEXT("Settings"), 14, ColText, TEXT("Bold"), false)]
		]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&ChoiceStyle())
			.OnClicked_Lambda([]() { FPlatformMisc::RequestExit(false); return FReply::Handled(); })
			[Text(TEXT("Quit"), 14, ColText, TEXT("Bold"), false)]
		]
		+ SHorizontalBox::Slot().AutoWidth().Padding(8, 0, 0, 0)[DebugButton(Director, 14, ColDim)];

	TSharedRef<SHorizontalBox> Columns = SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(700)[List]];
	// nothing to show on the right until a run has been finished
	if (Pr.GetHistory().Num())
	{
		Columns->AddSlot().AutoWidth().Padding(30, 0, 0, 0)[SNew(SBox).WidthOverride(470).MaxDesiredHeight(560)[BuildRunHistory()]];
	}
	return Panel(
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Text(TEXT("WHITEOUT ROAD"), 38, FLinearColor::White, TEXT("Light"), false)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 18)[Text(TEXT("Five nights to the ferry at Port Ansel. How does it start?"), 15, ColDim, TEXT("Italic"), false)]
		+ SVerticalBox::Slot().AutoHeight()[Columns]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 16, 0, 0)[Foot],
		FMargin(36, 26), FLinearColor(0.f, 0.004f, 0.01f, 0.82f));
}

TSharedRef<SWidget> SWRHud::BuildRunHistory()
{
	const FWRProfile& Pr = Director->GetProfile();
	const int32 Runs = Pr.Total(TEXT("runs"));
	TSharedRef<SScrollBox> Box = SNew(SScrollBox);
	if (const UWRGame* G = Pr.GetPages().Num() ? Game() : nullptr)
	{
		// the pages of 1911 found so far, to read again
		const FWRJ& Letters = G->GetData()->Names1911[TEXT("pages")];
		Box->AddSlot().Padding(0, 0, 14, 6)[Text(FString::Printf(TEXT("PAGES FROM 1911: %d OF %d"), Pr.GetPages().Num(), Letters.Len()), 12, ColAmber, TEXT("Bold"))];
		for (const FWRJ& Pg : Letters.Arr)
		{
			if (!Pr.GetPages().Contains(Pg[TEXT("id")].S())) { continue; }
			Box->AddSlot().Padding(0, 0, 14, 2)
			[
				SNew(SExpandableArea).InitiallyCollapsed(true).BorderBackgroundColor(FLinearColor::Transparent)
				.HeaderContent()[Text(Pg[TEXT("title")].S(), 15, FLinearColor::White, TEXT("Bold"))]
				.BodyContent()
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight()[Text(FString::Join(Pg[TEXT("letter")].Strings(), TEXT("\n")), 13, ColText)]
					+ SVerticalBox::Slot().AutoHeight()[Text(FString::Join(Pg[TEXT("names")].Strings(), TEXT(". ")) + TEXT("."), 13, ColDim, TEXT("Italic"))]
				]
			];
		}
	}
	const TArray<FWRRunSummary>& All = Pr.GetHistory();
	for (int32 i = All.Num() - 1; i >= 0; --i)
	{
		const FWRRunSummary& S = All[i];
		// the oldest runs drop off the list, but they keep their number
		const int32 Number = Runs - (All.Num() - 1 - i);
		Box->AddSlot().Padding(0, 0, 14, 10)
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()[Text(FString::Printf(TEXT("%d.  %s"), Number, *Pr.Title(S.Opening)), 15, FLinearColor::White, TEXT("Bold"))]
			+ SVerticalBox::Slot().AutoHeight()[Text(Pr.Line(S), 13, ColText)]
			+ SVerticalBox::Slot().AutoHeight()[Text(FString::Printf(TEXT("%s   \u00B7   seed %lld"), *S.Date, S.Seed), 11, ColDim)]
		];
	}
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Text(TEXT("YOUR RUNS"), 14, ColAmber, TEXT("Bold"), false)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 4, 0, 12)
		[
			Text(FString::Printf(TEXT("%d finished, %d reached the coast. %d people brought to the ferry, %d names in the ledger. %d of %d endings found."),
				Runs, Pr.Total(TEXT("arrived")), Pr.Total(TEXT("saved")), Pr.Total(TEXT("ledger")), Pr.EndingsFound(), Pr.EndingsAll()), 14, ColDim)
		]
		+ SVerticalBox::Slot().FillHeight(1.f)[Box];
}

// ------------------------------------------------------------------ ending

/** Everything at once, starting at what it came to: the voice stops, and the picture comes back if the ledger had it black. */
void SWRHud::ShowAllEnding()
{
	Revealed = RevealTotal;
	EndQueue.Reset(); EndIdx = 0; EndLeft = 0.f;
	if (AWRDirector* D = Director.Get())
	{
		if (D->GetAudio()) { D->GetAudio()->StopVoice(); }
		D->OnEndingReveal(Revealed);
	}
	const UWRGame* G = Game();
	bToRoad = G && G->GetScreen().Road.Num() > 0;
	KeepOffset = !bToRoad && EndScroll.IsValid() ? EndScroll->GetScrollOffset() : -1.f;
	Rebuild();
	ScrollFrames = 4;
}

TSharedRef<SWidget> SWRHud::BuildEnding()
{
	UWRGame* G = Game();
	const FWRScreen& S = G->GetScreen();
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const bool bArrived = S.Result == TEXT("arrived");

	TSharedRef<SScrollBox> Box = SNew(SScrollBox);
	Box->AddSlot().Padding(0, 0, 16, 12)[Text(S.Title, 36, FLinearColor::White, TEXT("Bold"))];
	for (const FString& P : S.Paras) { Box->AddSlot().Padding(0, 0, 16, 10)[Text(Readable(P), 17)]; }
	for (const FString& P : S.BadParas) { Box->AddSlot().Padding(0, 0, 16, 10)[Text(Readable(P), 17, FLinearColor(0.9f, 0.78f, 0.74f))]; }

	// Everything below arrives one piece at a time.
	TArray<TSharedRef<SWidget>> Timed;
	Timed.Add(SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 16, 0, 2)[Text(S.LedgerTitle.ToUpper(), 22, ColAmber, TEXT("Bold"))]
		+ SVerticalBox::Slot().AutoHeight()[Text(Readable(S.LedgerIntro), 15, ColDim, TEXT("Italic"))]);
	for (const FWRLedgerEntry& L : S.Ledger)
	{
		Timed.Add(SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 0)[Text(L.Name, 18, FLinearColor::White, TEXT("Bold"))]
			+ SVerticalBox::Slot().AutoHeight()[Text(L.Line, 15, ColText)]);
	}
	if (S.Epilogues.Num())
	{
		const FString After = G->GetData()->Ending[TEXT("epiloguesTitle")].S();
		Timed.Add(SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().Padding(0, 18, 0, 0)[Text(After.ToUpper(), 22, ColAmber, TEXT("Bold"))]);
		for (const FWREpilogue& E : S.Epilogues)
		{
			Timed.Add(SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 0)[Text(E.Name, 18, FLinearColor::White, TEXT("Bold"))]
				+ SVerticalBox::Slot().AutoHeight()[Text(Readable(E.Text), 15, ColText)]);
		}
	}
	if (!S.PlayerText.IsEmpty())
	{
		Timed.Add(SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().Padding(0, 18, 0, 0)[Text(Readable(S.PlayerText), 17, FLinearColor::White)]);
	}
	if (S.Road.Num())
	{
		// the last page: what you did on the road that led to something, and what came of it
		RoadHeading = SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().Padding(0, 18, 0, 0)[Text(G->GetData()->Ending[TEXT("road")][TEXT("title")].S().ToUpper(), 22, ColAmber, TEXT("Bold"))];
		Timed.Add(RoadHeading.ToSharedRef());
		for (const FWRRoadEntry& R : S.Road)
		{
			Timed.Add(SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 0)[Text(R.Day > 0 ? FString::Printf(TEXT("Day %d. %s"), R.Day, *R.Text) : R.Text, 15, FLinearColor::White, TEXT("Bold"))]
				+ SVerticalBox::Slot().AutoHeight().Padding(18, 2, 0, 0)[Text(R.Came, 15, ColAmber)]);
		}
	}
	const TCHAR* Closing = G->GetData()->Unlocks[TEXT("inland")].Includes(S.Result) && S.Stage != TEXT("coast") ? TEXT("You found somewhere to stay.") : bArrived || S.Result == TEXT("what_you_ate") || S.Result == TEXT("one_over") || S.Result == TEXT("one_short") || S.Result == TEXT("save_a_seat") || S.Result == TEXT("everybody_answers") ? TEXT("You reached the coast.") : (S.Result == TEXT("you_stayed") ? TEXT("They reached the coast.") : TEXT("The road ends here."));
	Timed.Add(SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 18, 0, 0)
		[
			Text(FString::Printf(TEXT("%s   \u00B7   Seed %lld"), Closing, S.Seed), 13, ColDim)
		]);
	if (Dir.IsValid())
	{
		for (const FString& Id : Dir->GetNewlyUnlocked())
		{
			Timed.Add(SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 14, 0, 0)[Text(TEXT("NEW OPENING"), 12, ColAmber, TEXT("Bold"))]
				+ SVerticalBox::Slot().AutoHeight()[Text(Dir->GetProfile().Title(Id), 20, FLinearColor::White, TEXT("Bold"))]
				+ SVerticalBox::Slot().AutoHeight()[Text(Dir->GetProfile().Card(Id), 15, ColText)]);
		}
		for (const FString& Id : Dir->GetNewInPools())
		{
			const FWRJ& New = Dir->GetProfile().Pool(Id);
			Timed.Add(SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 14, 0, 0)[Text(TEXT("NEW ON THE ROAD"), 12, ColAmber, TEXT("Bold"))]
				+ SVerticalBox::Slot().AutoHeight()[Text(New[TEXT("title")].S(), 20, FLinearColor::White, TEXT("Bold"))]
				+ SVerticalBox::Slot().AutoHeight()[Text(New[TEXT("card")].S(), 15, ColText)]);
		}
	}
	RevealTotal = Timed.Num();
	const int32 Shown = FMath::Min(Revealed, RevealTotal);
	for (int32 i = 0; i < Shown; ++i) { Box->AddSlot().Padding(0, 0, 16, 0)[Timed[i]]; }
	EndScroll = Box;

	const bool bAll = Shown >= RevealTotal;
	return SNew(SBox).WidthOverride(840)
	[
		Panel(
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().FillHeight(1.f)[Box]
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 12, 0, 0)
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().FillWidth(1.f)[SNew(SSpacer)]
				+ SHorizontalBox::Slot().AutoWidth().Padding(0, 0, 8, 0)
				[
					SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&ChoiceStyle()).Visibility(bAll ? EVisibility::Collapsed : EVisibility::Visible)
					.OnClicked_Lambda([this]() { ShowAllEnding(); return FReply::Handled(); })
					[Text(TEXT("Show all"), 15, ColText, TEXT("Bold"))]
				]
				+ SHorizontalBox::Slot().AutoWidth()
				[
					SNew(SButton).IsFocusable(false).OnHovered(HoverCue(Director)).ButtonStyle(&GoStyle())
					.OnClicked_Lambda([Dir]() { if (AWRDirector* D = Dir.Get()) { D->OpenMenu(); } return FReply::Handled(); })
					[Text(TEXT("New run"), 17, FLinearColor::White, TEXT("Bold"))]
				]
			],
			FMargin(30, 24), FLinearColor(0.f, 0.004f, 0.01f, 0.86f))
	];
}
